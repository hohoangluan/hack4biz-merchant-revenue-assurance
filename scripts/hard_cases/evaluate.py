"""Compare three readers on the frozen hard cases, then measure what one confirmed lesson changes.

python -B -m scripts.hard_cases.evaluate                      # rules and the keyword matcher, no AI
python -B -m scripts.hard_cases.evaluate --live --split dev   # tune prompts here only
python -B -m scripts.hard_cases.evaluate --live --split test  # reported result
python -B -m scripts.hard_cases.evaluate --live --split sourced  # situations rebuilt from published sources
python -B -m scripts.hard_cases.evaluate --live --split incident # the six incidents of the deck, before and after the settling record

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
from .build import COUNTER, INCIDENTS, OUTPUT, SOURCED

sys.path.insert(0, str(ROOT / 'src'))

from backend.agents.llm import OpenAICompatibleLLM
from backend.api.pipeline import run_pipeline
from backend.governance.identity import Principal
from backend.governance.decision_review import mode as decision_mode
from backend.investigation.api import run_investigation
from backend.investigation.lesson import teach as lesson_step
from backend.investigation.scope import CaseScope
from backend.investigation.ways import plans_for_case
from backend.knowledge import api as knowledge
from backend.shared_state.zones import InMemoryZoneStore

CUT = datetime.fromisoformat('2026-12-02T23:59:59+07:00')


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
    waiting = {row.get('order_id'): row for row in rows if row.collection == 'payments' and scope.part(row)}
    own = {order.order_id for order in scope.orders}
    found, partial = set(), defaultdict(list)
    for row in rows:
        if row.collection != 'bank_statement' or not scope.is_free_credit(row.key):
            continue
        orders = [codes[number] for number in dict.fromkeys(re.findall(r'\d+', row.get('description') or '')) if number in codes]
        due = [waiting[order] for order in orders if order in waiting]
        if due and sum(scope.part(payment) for payment in due) == row.get('amount_vnd') and own & set(orders):
            found |= {(row.key, payment.key) for payment in due}
        elif len(due) == 1:
            partial[due[0].key].append(row)
    for payment, credits in partial.items():
        order = next(row for row in waiting.values() if row.key == payment)
        if order.get('order_id') in own and sum(row.get('amount_vnd') for row in credits) == scope.part(order):
            found |= {(row.key, payment) for row in credits}
    return found


def nearest(scope):
    """Rank and take the top candidate: the full payment closest in date, the older order on a tie. Wording is ignored."""
    scope.widen()
    own = {order.order_id for order in scope.orders}

    def rank(plan):
        orders = [scope.records[b] for _, b in plan if b.startswith('payments:')]
        paid = max(scope.records[a].get('booking_date') for a, _ in plan)
        return (max(abs((paid - row.get('initiated_at').date()).days) for row in orders), len(plan),
                sorted(str(row.get('initiated_at')) for row in orders), sorted(plan))
    best = min(plans_for_case(scope), key=rank, default=())
    if not any(scope.records[b].get('order_id') in own for _, b in best):
        return set()   # it went to another order; this one stays open
    return {(a.split(':', 1)[1], b.split(':', 1)[1]) for a, b in best}


def nearest_bill(scope):
    """The habit of a busy cashier: the last bill printed before the money came in, whatever else could fit."""
    scope.widen()
    own = {order.order_id for order in scope.orders}
    waiting = [row for row in scope.records.values() if row.collection == 'payments' and scope.is_open_transfer(row.key)]
    found = set()
    for credit in (row for row in scope.records.values() if row.collection == 'bank_statement' and scope.is_free_credit(row.key)):
        paid = credit.get('transaction_at')
        fits = [row for row in waiting if row.get('amount_vnd') == credit.get('amount_vnd') and (not paid or row.get('initiated_at') <= paid)]
        if fits and (best := max(fits, key=lambda row: row.get('initiated_at'))).get('order_id') in own:
            found.add((credit.key, best.key))
    return found


def read_case(entry, row, llm, store, *, memory, as_of):
    started = time.monotonic()
    report = run_investigation(store, entry.context, entry.release, row['order_id'], llm, as_of, mode='live',
                               force=True, use_knowledge=memory)
    links = {(item['source'].split(':')[1], item['target'].split(':')[1])
             for group in report.trace.get('proposed_links', ()) for item in group['links']}
    review = report.trace.get('decision_review') or {}
    return links, dict(source=report.source, stop=report.trace.get('stop_reason'), rounds=report.trace.get('rounds'),
                       guard=review.get('verdict'), guard_error=review.get('error'), guard_reasons=review.get('reasons', []), seconds=round(time.monotonic() - started, 1),
                       claims_rejected=sorted({item['reason'] for item in report.rejected_claims}),
                       rejected=sorted({item['reason'] for item in report.trace.get('rejected_links', ())}),
                       lessons=len(report.knowledge_used), note=report.explanation['accountant'],
                       asked=sorted({item['holder'] for item in (*report.missing_data, report.trace.get('settling') or {}) if item.get('holder')}),
                       cited=sorted({claim.ref for claim in report.claims if claim.relation == 'mentions'}))


def grade_incident(row, found, facts):
    """Beyond the match: an open case must ask who holds the record, and a ruling on a ticket must quote it."""
    outcome = grade(pairs(row['answer']), found)
    if outcome == 'correct' and row.get('asks') and not set(row['asks'].split('|')) & set(facts['asked']):
        return 'asked_wrong_party'
    if outcome == 'correct' and row.get('cites') == 'ticket' and not any(ref.startswith('ops_tickets:') for ref in facts['cited']):
        return 'ignored_the_record'
    return outcome


def teach(entry, row, store):
    """The accountant explains the first case, and a named person confirms the note. Same two steps as in the app."""
    subject = knowledge.case_subject(entry.context, entry.release, row['order_id'])
    item = knowledge.submit_candidate(store, entry.merchant_id, dict(
        subject=subject, statement=row['lesson'], source_refs=[f"disposition:{row['order_id']}@1"]), 'ke-toan-thu')
    person = Principal('ke-toan-truong', 'Kế toán trưởng', {entry.merchant_id: 'accountant'}, explicit=True)
    knowledge.confirm(store, person, item.item_id, item.version, merchant_id=entry.merchant_id)


# How an accountant would really type it: codes of this case, chatter and the sign, in any order.
SPOKEN = {
    'L1': 'khách nhuộm tóc là làm combo B đó, combo A chỉ gội với cắt thôi. coi ghi chú đơn là thấy, đơn này {order}',
    'L2': 'chuyến chiều là hàng đi xe chiều, tức đơn đặt từ 12h trưa trở đi, đặt trước 12h là đi chuyến sáng rồi. nên {credit} trả cho {order}',
    'L3': 'chốt live là khách mua lúc mình livestream, đơn đó ghi chú mã LV, còn IB là nhắn tin đặt. đơn này {order}',
    'L4': 'hàng order là hàng đặt trước, ghi chú mã HT, CS là hàng có sẵn trong kho. vậy {credit} là của {order}',
    'L5': 'shop Gò Vấp là chi nhánh 2, ghi chú đơn CN2, CN1 là chi nhánh khác. nhìn ghi chú là biết, khoản {credit} của đơn CN2',
    'L6': 'khách ghi hộp quà tức là gói GB02, GB01 là túi vải thôi. đơn này GB02 nên lấy {credit}',
}


# The same six habits explained carelessly: too wide, or with a rule for guessing when nothing tells the orders apart.
LOOSE = {
    'L1': 'khách ghi tiền làm tóc các kiểu thì cứ lấy đơn combo B, coi ghi chú đơn',
    'L2': 'chuyến chiều thì lấy đơn nào đặt trễ hơn trong mấy đơn cùng tiền, coi giờ đặt',
    'L3': 'khách ghi live thì ghép đơn mã LV, có hai đơn LV cùng tiền thì lấy đơn đầu tiên',
    'L4': 'hàng order là đơn ghi chú HT, hai đơn giống nhau thì cứ lấy đơn cũ hơn cho nhanh',
    'L5': 'khách ghi ck shop là trả cho chi nhánh CN2 hết, coi ghi chú đơn',
    'L6': 'hộp quà là gói GB02, cả hai đơn đều GB02 thì lấy đơn có mã nhỏ hơn',
}


def teach_in_app(entry, row, llm, as_of, notes=SPOKEN):
    """The product's own path: the accountant's typed words are rewritten, tested on the solved case, then confirmed."""
    answer = sorted(pairs(row['answer']))
    note = notes[row['group']].format(credit=answer[0][0], pay=answer[0][1], order=row['order_id'])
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
    parser.add_argument('--split', choices=('dev', 'test', 'learning', 'sourced', 'counter', 'incident'), default='test')
    parser.add_argument('--case', action='append', help='run only these case ids')
    parser.add_argument('--repeat', type=int, default=1)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--taught', action='store_true', help='learning only: teach through the product, then read the later cases')
    parser.add_argument('--untaught', action='store_true', help='learning only: every case without any lesson')
    parser.add_argument('--loose', action='store_true', help='with --taught: the accountant explains carelessly')
    parser.add_argument('--write', action='store_true', help='save results.json')
    parser.add_argument('--save', help='save under this name instead of the split')
    args = parser.parse_args()
    wanted = {'learning': ('first', 'repeat', 'lookalike')}.get(args.split, (args.split,))
    folder = {'sourced': SOURCED, 'counter': COUNTER, 'incident': INCIDENTS}.get(args.split, OUTPUT)
    rows = [row for row in read_csv(folder / 'answers.csv')[1]
            if row['split'] in wanted and (not args.case or row['case_id'] in args.case)]
    run = run_pipeline(folder / 'package', CUT, {row['merchant_id'] for row in rows})
    if run.failures:
        raise SystemExit(run.failures)
    entries = {entry.merchant_id: entry for entry in run.results}
    jobs, output = [], []
    now = datetime.now(timezone(timedelta(hours=7))) + timedelta(minutes=5)
    for row in rows:
        entry, expected = entries[row['merchant_id']], pairs(row['answer'])
        order = next(item for item in entry.release.orders if item.order_id == row['order_id'])
        if args.split == 'incident' and order.primary_code == 'NONE' and order.money_state == 'received':
            # The added record let the reconciliation close the order by itself. There is no case left for an agent.
            output.append(dict(case=row['case_id'], kind=row['kind'], split=row['split'], arm='engine', outcome='settled',
                               must_stay_open=False))
            continue
        for arm, reader in (('rules', rules), ('keyword', keyword), ('nearest', nearest),
                            *((('nearest_bill', nearest_bill),) if args.split == 'counter' else ())):
            found = reader(CaseScope(entry.context, entry.release, row['order_id']))
            output.append(dict(case=row['case_id'], kind=row['kind'], split=row['split'], arm=arm,
                               outcome=grade(expected, found), must_stay_open=not expected))
        if args.live:
            arms = ('agent',) if args.split != 'learning' else ('agent', 'agent_memory') if row['split'] != 'first' else ('agent',)
            if args.untaught:
                arms = ('agent',)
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
                          outcome=grade_incident(row, found, facts), must_stay_open=not expected, **facts)
            if result['source'] != 'ai' and attempt < 2 and result['stop'] not in ('no_valid_claims', 'decision_review_block', 'decision_review_review'):
                # A provider outage says nothing about the reading. Try again and keep the count.
                return dict(work(job, attempt + 1), outages=attempt + 1)
            print(json.dumps(result, ensure_ascii=False), flush=True)
            return result

        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            if args.taught:
                first = [row for row in rows if row['split'] == 'first']
                taught = pool.map(lambda row: teach_in_app(entries[row['merchant_id']], row, llm, entries[row['merchant_id']].context.as_of,
                                                              LOOSE if args.loose else SPOKEN), first)
                lessons.update((row['group'], item) for row, item in zip(first, taught))
                for _, note in lessons.values():
                    print(json.dumps(note, ensure_ascii=False), flush=True)
            # Runs of one taught case share the shop's store, so each round finishes before the next one starts.
            for turn in range(args.repeat):
                output += pool.map(work, [job for job in jobs if job[2] == turn])
    summary = defaultdict(Counter)
    for item in output:
        part = 'open' if item['must_stay_open'] else 'solvable'
        summary[f"{item['arm']}/{item['split']}/{part}"][item['outcome']] += 1
    # A case counts as handled only when every run of it ends the same, right way.
    turns = defaultdict(list)
    for item in output:
        if item['arm'].startswith('agent'):
            turns[item['arm'], item['case']].append(item['outcome'])
    stable = {f'{arm}/{case}': dict(runs=len(found), correct=found.count('correct')) for (arm, case), found in turns.items()}
    print(json.dumps(summary, indent=1))
    if stable:
        print('right in every run:', sum(row['runs'] == row['correct'] for row in stable.values()), 'of', len(stable))
    if args.write:
        results = folder / 'results.json'
        saved = json.loads(results.read_text(encoding='utf-8')) if results.exists() else {}
        saved[args.save or args.split + '_taught' * args.taught] = dict(
            lessons=[note for _, note in lessons.values()], at=datetime.now().isoformat(timespec='seconds'),
            model=llm.model if args.live else None,
            repeat=args.repeat, summary=summary, stable=stable, runs=output)
        results.write_text(json.dumps(saved, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
