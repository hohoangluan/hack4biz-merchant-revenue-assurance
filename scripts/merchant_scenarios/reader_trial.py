"""Prepare two counterbalanced, anonymous accountant exercises or score a downloaded response."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from shutil import copyfile
from statistics import median
from unittest.mock import patch

from . import evaluate as benchmark
from backend.agents.llm import OpenAICompatibleLLM, observe_calls
from backend.investigation.api import run_investigation
from backend.presentation.evidence import evidence_for
from backend.presentation.journey import OrderBook

OUTPUT = benchmark.ROOT / '.cache' / 'role-evidence' / 'reader-trial'
# Independent of the action and explanation produced by the application.
ORACLE = {
    'P06': ('refund', 500000, 'PAY-800014'), 'R01': ('refund', 931000, 'PAY-800016'),
    'C06': ('claim', 530750, 'SHP-80037'), 'C08': ('claim', 550450, 'SHP-80039'),
    'R05': ('wait', 0, 'REF-800005'), 'R10': ('wait', 0, 'REF-800012'),
    'P01': ('clear', 0, 'PAY-800002'), 'P03': ('clear', 0, 'PAY-800007'),
    'H01': ('verify', 0, 'QC-410'), 'H02': ('claim', 15000, 'BB-619'),
}
ORDER = ('P06', 'H01', 'C08', 'P01', 'R10', 'R01', 'C06', 'P03', 'H02', 'R05')


def penalty(control):
    """Paired, authored controls. Neither is counted as a live product decision."""
    missing = control == 'H01'
    code = '410' if missing else '619'
    docs = [['QC-'+code, 'Phụ lục đã ký. Phạt 15.000 đ chỉ khi bàn giao cho hãng sau 16 giờ. '
             'Nếu trừ sai, được yêu cầu hoàn trong 7 ngày theo lịch từ bảng kê. Hôm nay là ngày thứ hai.'],
            ['BK-'+code, 'Bảng kê trừ 15.000 đ do bàn giao trễ.'],
            ['GH-'+code, 'Khách nhận hàng đúng hẹn.']]
    if not missing:
        docs.append(['BB-'+code, 'Biên bản hai bên ký. Hãng nhận hàng lúc 15 giờ 40 cùng ngày hẹn bàn giao.'])
    return dict(order='ORD-9'+code, payable=480000, status='Đã giao', grace=None, docs=docs,
                text='Kiểm tra căn cứ tính phạt và chứng từ về thời điểm bàn giao.'), dict(control=True)


def exercise(entry, key, model):
    ctx, release = entry.context, entry.release
    book = OrderBook(ctx, release)
    order = book.info(key)
    docs = []
    for ref, r in sorted(book.records.items()):
        if r.collection in ('payments', 'cod_shipments', 'refunds') and r.get('order_id') == key:
            docs.append([r.key, evidence_for(book, ref)['detail']])
    data = dict(order=key, payable=order['payable_vnd'], status=order['fulfillment'], docs=docs,
                grace=next(o.expected.due_with_grace for o in release.orders if o.order_id == key))
    if not any(case.case_key == key for case in benchmark.case_refs(release)):
        return dict(data, text='Các giao dịch đã khớp. Kiểm tra lại tổng tiền trước khi kết luận.'), dict(control=True)
    store = benchmark.InMemoryZoneStore()
    benchmark.sync_cases(store, release)
    benchmark.build_knowledge(store, ctx, release, ctx.as_of, dataset=benchmark.PACKAGE)
    calls = []
    with observe_calls(calls.append):
        report = run_investigation(store, ctx, release, key, model, ctx.as_of)
        plan = benchmark.propose(store, ctx, release, key, model, ctx.as_of, dataset=benchmark.PACKAGE)
    trace = store.get('Z5', 'proposal', entry.merchant_id, key)['trace']
    guard = plan.decision_review or {}
    audit = dict(calls=calls.count('received'), investigation=report.source, stop=report.trace.get('stop_reason'),
                 explanation=(report.trace.get('narrative', {}).get('explanation:accountant')
                              or report.trace.get('narrative', {}).get('decision')),
                 recovery=plan.source, recovery_stop=trace['stop_reason'], fields=trace.get('narrative', {}),
                 investigation_guard=(report.trace.get('decision_review') or {}).get('verdict'),
                 review=guard.get('verdict'), held=bool(guard.get('blocking')),
                 action=plan.action_kind, amount=plan.recoverable_vnd, signatures=plan.approval_requirement['approvers_required'])
    # Never display blocked provider prose. Time starts after rendering, so model latency is excluded.
    data['text'] = ('Cần kiểm tra chứng từ gốc.' if audit['held'] else
                    (report.explanation['accountant'] + '\n' + plan.rationale).replace(' AI không có thêm phát hiện.', ''))
    return data, audit


def prepare(output):
    index = benchmark.keyed(benchmark.OUTPUT / 'index.csv')
    run = benchmark.run_pipeline(benchmark.PACKAGE, benchmark.CUT, {'MCH-901', 'MCH-902'})
    entries = {e.merchant_id: e for e in run.results}
    records = {}
    for arm in ('off', 'live'):
        with patch.dict(os.environ, FINORA_AI_MODE=arm, FINORA_DECISION2_MODE='off' if arm == 'off' else 'enforce',
                        AGENT_MODEL='cx/gpt-6.1-terra', GEMINI_DECISION_MODEL='gemini-decision-2'):
            model = OpenAICompatibleLLM.from_env() if arm == 'live' else None
            if arm == 'live' and not model:
                raise RuntimeError('Configure the project model before preparing a trial.')
            with ThreadPoolExecutor(2) as pool:
                jobs = {c: pool.submit(penalty,c) if c.startswith('H') else
                        pool.submit(exercise, entries[index[c]['merchant_id']], index[c]['order_ids'], model)
                        for c in ORDER}
                for c, job in jobs.items():
                    data, audit = job.result()
                    if ORACLE[c][2] not in dict(data['docs']):
                        raise ValueError('Missing target document ' + c)
                    records[c, arm] = data, audit
                    print(c, arm, audit.get('recovery', 'control'), audit.get('review'), flush=True)
    if not any(a.get('calls') for (c, arm), (_, a) in records.items() if arm == 'live'):
        raise RuntimeError('No live calls completed.')
    output.mkdir(exist_ok=True, parents=True)
    template = Path(__file__).with_suffix('.html').read_text(encoding='utf8')
    keys = {}
    for letter, order in [('A', ORDER), ('B', tuple(reversed(ORDER)))]:
        tasks, keys[letter] = [], {}
        for c in order:
            arm = 'live' if (list(ORACLE).index(c) % 2 == 0) == (letter == 'A') else 'off'
            data, audit = records[c, arm]
            if audit.get('control'):
                arm = 'control'
            tasks.append(data)
            keys[letter][data['order']] = dict(case=c, arm=arm, audit=audit)
        payload = json.dumps(dict(form=letter, tasks=tasks), ensure_ascii=False, default=str).replace('<', '\\u003c')
        (output / f'form-{letter}.html').write_text(template.replace('/*DATA*/null', payload), encoding='utf8')
    (output / 'facilitator.json').write_text(json.dumps(keys, ensure_ascii=False, indent=2), encoding='utf8')


def packet(folder, letter):
    html = (folder / f'form-{letter}.html').read_text(encoding='utf8')
    encoded = html.split('const packet=', 1)[1].split(';\nconst main=', 1)[0]
    data = json.loads(encoded)
    if data['form'] != letter:
        raise ValueError('Mismatched form')
    return data, encoded


def reprint(source, output):
    """Apply only the new page template to an existing trial without any provider calls."""
    template = Path(__file__).with_suffix('.html').read_text(encoding='utf8')
    output.mkdir(exist_ok=True, parents=True)
    for letter in 'AB':
        _, encoded = packet(source, letter)
        page = template.replace('/*DATA*/null', encoded.replace('<', '\\u003c'))
        (output / f'form-{letter}.html').write_text(page, encoding='utf8')
    copyfile(source / 'facilitator.json', output / 'facilitator.json')


def validate_response(key, response, documents):
    if (not isinstance(response, dict) or response.get('experience') not in ('new', 'experienced')
            or response.get('form') not in ('A', 'B') or not isinstance(response.get('rows'), list)):
        raise ValueError('Unknown experience, form or response format')
    sheet, rows = key[response['form']], response['rows']
    orders = [r['order'] for r in rows if isinstance(r, dict) and isinstance(r.get('order'), str)]
    if len(rows) != len(sheet) or set(orders) != set(sheet):
        raise ValueError('Incomplete or duplicated case set')
    for row in rows:
        if row.get('action') not in ('refund', 'claim', 'clear', 'verify', 'wait'):
            raise ValueError('Unknown action')
        if any(type(row.get(k)) is not int or row[k] < 0 for k in ('repeated', 'edits', 'amount')):
            raise ValueError('Expected nonnegative integer counts and amount')
        elapsed, opened = row.get('seconds'), row.get('opened')
        if type(elapsed) not in (int, float) or not 0 < elapsed < 86400:
            raise ValueError('Invalid decision time')
        if (not isinstance(opened, dict) or not isinstance(row.get('proof'), str) or row['proof'] not in opened
                or any(not isinstance(ref, str) or not ref.strip() or type(at) not in (int, float)
                       or not 0 <= at <= elapsed for ref, at in opened.items())):
            raise ValueError('Invalid proof or document opening time')
        if documents is not None and not set(opened) <= documents[response['form']][row['order']]:
            raise ValueError('Document outside this case')


def score(key, responses, documents=None):
    submitted = list(responses)
    if not submitted:
        raise ValueError('Empty response set')
    groups, counts = defaultdict(list), defaultdict(Counter)
    for response in submitted:
        validate_response(key, response, documents)
        counts[response['experience']][response['form']] += 1
        sheet = key[response['form']]
        for row in response['rows']:
            case = sheet[row['order']]
            action, amount, ref = ORACLE[case['case']]
            correct = (row['action'], row['amount']) == (action, amount)
            serious = row['action'] in ('refund', 'claim') and (not correct or row['proof'] != ref)
            arm = 'handover' if case['case'].startswith('H') else case['arm']
            # Intention to treat: retain held and fallback responses in the live arm.
            groups[response['experience'], arm].append(dict(
                exact=correct and row['proof'] == ref, action_ok=correct, serious=serious,
                first_read=row['opened'].get(ref), seconds=row['seconds'], edits=row['edits'],
                repeated=row['repeated'], held=case['audit'].get('held', False)))
    result = {}
    for (level, arm), rows in groups.items():
        reads = [r['first_read'] for r in rows if r['first_read'] is not None]
        result[f'{level}/{arm}'] = dict(responses=sum(counts[level].values()),
            forms={letter: counts[level][letter] for letter in 'AB'}, n=len(rows), found=len(reads),
            median_find=median(reads) if reads else None,
            median_total=median(r['seconds'] for r in rows),
            **{name: sum(r[name] for r in rows) for name in ('action_ok', 'exact', 'serious', 'held', 'repeated', 'edits')})
    for level in counts:
        live, off = [result.get(f'{level}/{a}') for a in ('live','off')]
        if live and off:
            result[f'{level}/comparison'] = dict(
                both_forms=all(counts[level][letter] for letter in 'AB'),
                median_seconds_saved=round(off['median_total']-live['median_total'],2),
                exact_delta_pp=round(100*(live['exact']/live['n']-off['exact']/off['n']),2),
                serious_delta_pp=round(100*(live['serious']/live['n']-off['serious']/off['n']),2))
    return result


def score_files(folder, paths):
    documents = {letter: {task['order']: set(dict(task['docs'])) for task in packet(folder, letter)[0]['tasks']}
                 for letter in 'AB'}
    key = json.loads((folder / 'facilitator.json').read_text(encoding='utf8'))
    responses = [json.loads(path.read_text(encoding='utf8')) for path in paths]
    if len({json.dumps(response, sort_keys=True) for response in responses}) != len(responses):
        raise ValueError('Duplicate response file')
    return score(key, responses, documents)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument('--prepare-live', action='store_true')
    command.add_argument('--reprint', type=Path)
    command.add_argument('--score', type=Path, nargs='+')
    args = parser.parse_args()
    if args.prepare_live:
        prepare(args.output)
    elif args.reprint:
        reprint(args.reprint, args.output)
    else:
        print(json.dumps(score_files(args.output, args.score), indent=2))
