"""The example on slide 6: a counter sale whose payment the till failed to record.

python -B -m scripts.hard_cases.slide                  # write the package
python -B -m scripts.hard_cases.slide --live           # also run rules and the live agent, five times each

Two bills of the same amount, one minute apart, and one transfer. In S1 the transfer note names the goods; in S2 it
only says CK and the money must stay open. Shop, goods, names and minutes are made up; answers are frozen here.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json

from ..merchant_scenarios.build import ROOT, source_tables, write_csv, write_package
from .build import STATEMENT, generate
from .catalog import C, Case, O

OUTPUT = ROOT / 'datasets/slide-case'
PACKAGE = OUTPUT / 'package'


def cases():
    for code, shop, memo, answer, why in (
            ('S1', 801, 'chuyen khoan ao mau kem size M nha', (('a', '5101'),), 'Lời chuyển khoản nêu đúng món của một đơn.'),
            ('S2', 802, 'CK', (), 'Hai đơn cùng tiền, cách một phút, lời chuyển khoản không nói gì.')):
        orders = tuple(O(key, '', 450000, '10-22', 14, 'POS', note, minute=minute) for key, note, minute in
                       (('5101', 'Ao mau kem size M', 2), ('5102', 'Ao mau den size L', 3)))
        yield Case(code, 'till_missed_it', 'slide', orders, (C('a', 'NGUYEN THU TRANG', 450000, '10-22', memo, time='14:05'),),
                   answer, why, shop=shop)


def build():
    manifest, tables = source_tables()
    fields, rows = tables[STATEMENT]
    timed = dict(tables, **{STATEMENT: ([*fields, 'transaction_at'], rows)})
    extra, index = generate(tables['reference/merchant_provider_contracts.csv'][1], list(cases()))
    write_package(PACKAGE, manifest, timed, extra)
    write_csv(OUTPUT / 'answers.csv', index[0].keys(), index)
    return index


def measure(index, repeat=5):
    from . import evaluate as ev
    from backend.investigation.settle import settling

    run = ev.run_pipeline(PACKAGE, ev.CUT, {row['merchant_id'] for row in index})
    if run.failures:
        raise SystemExit(run.failures)
    entries = {entry.merchant_id: entry for entry in run.results}
    llm = ev.OpenAICompatibleLLM.from_env()
    if llm is None or ev.decision_mode() != 'enforce':
        raise SystemExit('Live AI access and an enforced Decision 2 are required')
    now = datetime.now(timezone(timedelta(hours=7))) + timedelta(minutes=5)
    output = []
    for row in index:
        entry = entries[row['merchant_id']]
        scope = ev.CaseScope(entry.context, entry.release, row['order_id'])
        for arm, reader in (('rules', ev.rules), ('keyword', ev.keyword), ('nearest', ev.nearest)):
            found = reader(ev.CaseScope(entry.context, entry.release, row['order_id']))
            output.append(dict(case=row['case_id'], arm=arm, outcome=ev.grade(ev.pairs(row['answer']), found)))
        scope.widen()
        output.append(dict(case=row['case_id'], arm='rules_say', ask=(settling(scope) or {}).get('ask')))

    def work(job):
        row, turn = job
        entry = entries[row['merchant_id']]
        found, facts = ev.read_case(entry, row, llm, ev.InMemoryZoneStore(), memory=True, as_of=now)
        return dict(case=row['case_id'], arm='agent', turn=turn, outcome=ev.grade(ev.pairs(row['answer']), found),
                    proposed=sorted(found), **facts)

    with ThreadPoolExecutor(max_workers=4) as pool:
        output += pool.map(work, [(row, turn) for row in index for turn in range(repeat)])
    result = dict(at=datetime.now().isoformat(timespec='seconds'), model=llm.model, repeat=repeat, runs=output)
    (OUTPUT / 'results.json').write_text(json.dumps(result, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--live', action='store_true')
    args = parser.parse_args()
    index = build()
    print(f'{len(index)} cases in {OUTPUT}')
    if args.live:
        for item in measure(index):
            print(json.dumps(item, ensure_ascii=False))
