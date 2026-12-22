"""Compare three readers on the frozen hard cases, then measure what one confirmed lesson changes.

python -B -m scripts.hard_cases.evaluate                      # rules and the keyword matcher, no AI
python -B -m scripts.hard_cases.evaluate --live --split dev   # tune prompts here only
python -B -m scripts.hard_cases.evaluate --live --split test  # reported result

Synthetic shops and an in-memory store. Prints outcomes and refs, never prompts or raw model output.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import os
import re
import sys
import time

from ..merchant_scenarios.build import ROOT, read_csv
from .build import OUTPUT, PACKAGE

sys.path.insert(0, str(ROOT / 'src'))

from backend.agents.llm import OpenAICompatibleLLM
from backend.api.pipeline import run_pipeline
from backend.governance.identity import Principal
from backend.governance.decision_review import mode as decision_mode
from backend.investigation.api import run_investigation
from backend.investigation.lesson import teach as lesson_step
from backend.investigation.scope import CaseScope
from backend.knowledge import api as knowledge
from backend.shared_state.zones import InMemoryZoneStore

CUT = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
RESULTS = OUTPUT / 'results.json'


def pairs(text):
    return {tuple(item.split('>')) for item in text.split('|') if item}


def grade(expected, found):
    """An open case answered with a guess is an error, not a partial success."""
    if found == expected:
        return 'correct'
    return 'wrong' if found else 'left_open'


def rules(scope):
    return {(credit, payment) for credit, payment in scope._index.bank_payment.items()
            if payment in {ref.split(':', 1)[1] for ref in scope.records if ref.startswith('payments:')}}


def keyword(scope):
    """The best simple alternative to an agent: read order numbers from the memo and check the sum."""
    scope.widen()
    rows = scope.records.values()
    codes = {re.sub(r'\D', '', row.get('channel_order_ref')): row.key for row in rows if row.collection == 'sales_orders'}
    waiting = {row.get('order_id'): row for row in rows if row.collection == 'payments'}
    own = {order.order_id for order in scope.orders}
    found, partial = set(), defaultdict(list)
    for row in rows:
        if row.collection != 'bank_statement' or not scope.is_free_credit(row.key):
            continue
        orders = [codes[number] for number in dict.fromkeys(re.findall(r'\d+', row.get('description') or '')) if number in codes]
        due = [waiting[order] for order in orders if order in waiting]
        if due and sum(payment.get('amount_vnd') for payment in due) == row.get('amount_vnd') and own & set(orders):
            found |= {(row.key, payment.key) for payment in due}
        elif len(due) == 1:
            partial[due[0].key].append(row)
    for payment, credits in partial.items():
        order = next(row for row in waiting.values() if row.key == payment)
        if order.get('order_id') in own and sum(row.get('amount_vnd') for row in credits) == order.get('amount_vnd'):
            found |= {(row.key, payment) for row in credits}
    return found


def read_case(entry, row, llm, store, *, memory, as_of):
    started = time.monotonic()
    report = run_investigation(store, entry.context, entry.release, row['order_id'], llm, as_of, mode='live',
                               force=True, use_knowledge=memory)
    links = {(item['source'].split(':')[1], item['target'].split(':')[1])
             for group in report.trace.get('proposed_links', ()) for item in group['links']}
    review = report.trace.get('decision_review') or {}
    return links, dict(source=report.source, stop=report.trace.get('stop_reason'), rounds=report.trace.get('rounds'),
                       guard=review.get('verdict'), guard_error=review.get('error'), seconds=round(time.monotonic() - started, 1),
                       claims_rejected=sorted({item['reason'] for item in report.rejected_claims}),
                       rejected=sorted({item['reason'] for item in report.trace.get('rejected_links', ())}),
                       lessons=len(report.knowledge_used), note=report.explanation['accountant'])


def teach(entry, row, store):
    """The accountant explains the first case, and a named person confirms the note. Same two steps as in the app."""
    subject = knowledge.case_subject(entry.context, entry.release, row['order_id'])
    item = knowledge.submit_candidate(store, entry.merchant_id, dict(
        subject=subject, statement=row['lesson'], source_refs=[f"disposition:{row['order_id']}@1"]), 'ke-toan-thu')
    person = Principal('ke-toan-truong', 'Kế toán trưởng', {entry.merchant_id: 'accountant'}, explicit=True)
    knowledge.confirm(store, person, item.item_id, item.version, merchant_id=entry.merchant_id)


# How an accountant would really type it: codes of this case, chatter and the sign, in any order.
SPOKEN = {
    'L1': 'à đơn này của khách web nha, {pay} đó. bên mình khách ghi hoa cúc là đơn đặt trên web, còn hoa sen là khách mua tại quầy',
    'L2': 'mình xem giờ đặt là ra, đợt trắng là mấy đơn đặt trước 12h trưa còn đợt nâu là sau 12h trưa, nên {credit} trả cho {order}',
    'L3': 'quầy hồng là quầy của bạn nhân viên mã NV07, coi ghi chú đơn thấy NV07 nhập thì là đơn đó, đơn {order} nè',
    'L4': 'khách shop này kỳ lắm hay ghi ngược 4 số cuối của mã đơn, đọc ngược lại là ra {order}',
    'L5': 'gói vàng tức là giao nhanh trong ngày đó, gói xanh là giao thường. nhìn ghi chú đơn là biết, khoản {credit} là của đơn giao nhanh',
    'L6': 'nhà A là khách sỉ, nhà B là khách lẻ, xem ghi chú đơn. đơn này khách sỉ nên lấy {credit}',
}


def teach_in_app(entry, row, llm, as_of):
    """The product's own path: the accountant's typed words are rewritten, tested on the solved case, then confirmed."""
    answer = sorted(pairs(row['answer']))
    note = SPOKEN[row['group']].format(credit=answer[0][0], pay=answer[0][1], order=row['order_id'])
    store = InMemoryZoneStore()
    person = Principal('ke-toan-truong', 'Kế toán trưởng', {entry.merchant_id: 'accountant'}, explicit=True)
    result = lesson_step(store, entry.context, entry.release, row['order_id'], person, llm, as_of, note=note,
                         links=[dict(source=f'bank_statement:{a}', target=f'payments:{b}') for a, b in answer], mode='live')
    if result['status'] == 'ready':
        knowledge.confirm(store, person, result['item']['item_id'], result['item']['version'], merchant_id=entry.merchant_id)
    return store, dict(group=row['group'], typed=note, status=result['status'], check=result.get('check'),
                       statement=(result.get('item') or result).get('statement'), ask=result.get('ask'))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--live', action='store_true')
    parser.add_argument('--split', choices=('dev', 'test', 'learning'), default='test')
    parser.add_argument('--case', action='append', help='run only these case ids')
    parser.add_argument('--repeat', type=int, default=1)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--taught', action='store_true', help='learning only: teach through the product, then read the later cases')
    parser.add_argument('--write', action='store_true', help='save results.json')
    args = parser.parse_args()
    wanted = {'learning': ('first', 'repeat', 'lookalike')}.get(args.split, (args.split,))
    rows = [row for row in read_csv(OUTPUT / 'answers.csv')[1]
            if row['split'] in wanted and (not args.case or row['case_id'] in args.case)]
    run = run_pipeline(PACKAGE, CUT, {row['merchant_id'] for row in rows})
    if run.failures:
        raise SystemExit(run.failures)
    entries = {entry.merchant_id: entry for entry in run.results}
    jobs, output = [], []
    now = datetime.now(timezone(timedelta(hours=7))) + timedelta(minutes=5)
    for row in rows:
        entry, expected = entries[row['merchant_id']], pairs(row['answer'])
        for arm, reader in (('rules', rules), ('keyword', keyword)):
            found = reader(CaseScope(entry.context, entry.release, row['order_id']))
            output.append(dict(case=row['case_id'], kind=row['kind'], split=row['split'], arm=arm,
                               outcome=grade(expected, found), must_stay_open=not expected))
        if args.live:
            arms = ('agent',) if args.split != 'learning' else ('agent', 'agent_memory') if row['split'] != 'first' else ('agent',)
            if args.taught:
                arms = ('agent_taught',) if row['split'] != 'first' else ()
            jobs += [(row, arm, turn) for arm in arms for turn in range(args.repeat)]
    lessons = {}
    if args.live:
        llm = OpenAICompatibleLLM.from_env()
        if llm is None or decision_mode() != 'enforce':
            raise SystemExit('Live AI access and an enforced Decision 2 are required')

        def work(job, attempt=0):
            row, arm, turn = job
            entry, store = entries[row['merchant_id']], InMemoryZoneStore()
            if arm == 'agent_memory':
                teach(entry, next(item for item in rows if item['group'] == row['group'] and item['split'] == 'first'), store)
            if arm == 'agent_taught':
                store = lessons[row['group']][0]
            found, facts = read_case(entry, row, llm, store, memory=arm != 'agent', as_of=entry.context.as_of if arm == 'agent_taught' else now)
            expected = pairs(row['answer'])
            result = dict(case=row['case_id'], kind=row['kind'], split=row['split'], arm=arm, turn=turn,
                          outcome=grade(expected, found), must_stay_open=not expected, **facts)
            if result['source'] != 'ai' and attempt < 2 and result['stop'] not in ('no_valid_claims', 'decision_blocked'):
                # A provider outage says nothing about the reading. Try again and keep the count.
                return dict(work(job, attempt + 1), outages=attempt + 1)
            print(json.dumps(result, ensure_ascii=False), flush=True)
            return result

        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            if args.taught:
                first = [row for row in rows if row['split'] == 'first']
                taught = pool.map(lambda row: teach_in_app(entries[row['merchant_id']], row, llm, entries[row['merchant_id']].context.as_of), first)
                lessons.update((row['group'], item) for row, item in zip(first, taught))
                for _, note in lessons.values():
                    print(json.dumps(note, ensure_ascii=False), flush=True)
            output += pool.map(work, jobs)
    summary = defaultdict(Counter)
    for item in output:
        part = 'open' if item['must_stay_open'] else 'solvable'
        summary[f"{item['arm']}/{item['split']}/{part}"][item['outcome']] += 1
    print(json.dumps(summary, indent=1))
    if args.write:
        saved = json.loads(RESULTS.read_text(encoding='utf-8')) if RESULTS.exists() else {}
        saved[args.split + '_taught' * args.taught] = dict(lessons=[note for _, note in lessons.values()], at=datetime.now().isoformat(timespec='seconds'), model=llm.model if args.live else None,
                                 repeat=args.repeat, summary=summary, runs=output)
        RESULTS.write_text(json.dumps(saved, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
