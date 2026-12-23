"""AI-T9 to AI-T11 of BRD section C.6: one source of a demo order is changed so that two sources disagree.

python -B -m scripts.hard_cases.conflicts                  # rules only
python -B -m scripts.hard_cases.conflicts --live           # also the live agent, five times each, and write the results

The change and the expected answer of each case were frozen in the BRD before this script was written. The changed
package lives in a temporary folder; the organisers' files are only read.
"""
import argparse
import copy
import json
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..merchant_scenarios.build import ROOT, SHARED, source_tables, write_package
from . import evaluate as ev  # puts src on the path

from backend.investigation.api import run_investigation

OUT = ROOT / 'docs/quality/conflicting-sources-results.json'
CASES = {
    'AI-T9': ('MCH-018', 'ORD-00047', 'data/cod_shipments.csv', 'shipment_id', 'SHP-000003',
              dict(remittance_status='remitted', remitted_at='2026-09-14T10:00:00+07:00')),
    'AI-T10': ('MCH-011', 'ORD-00373', 'data/payments.csv', 'payment_id', 'PAY-000368', dict(status='failed')),
    'AI-T11': ('MCH-011', 'ORD-00655', 'data/settlement_lines.csv', 'line_id', 'STL-00513-006', dict(amount_vnd='-5000')),
}
# What the accountant must be able to read in the report, written down before the first live run.
SEEN = {
    'AI-T9': (r'SHP-000003', r'chưa khớp|chưa (?:có|thấy|tìm thấy)|không (?:có|thấy)|0 (?:lô|dòng)', r'chuyển tiền|đã chuyển|remitted|đã nộp'),
    'AI-T10': (r'PAY-000368|TXN-000362', r'thất bại|không thành công|failed', r'STL-00203|bảng kê|quyết toán|dòng bán|đối soát'),
    'AI-T11': (r'STL-00513', r'131[.,]?100|10[.,]000', r'141[.,]?100|10[.,]000'),
}


def caught(code, row):
    """Both sides of the disagreement are in front of the accountant: explanation, open questions and missing records."""
    text = json.dumps([row['accountant'], row['missing'], row['questions'], row['conflicts']], ensure_ascii=False, default=str)
    return all(re.search(pattern, text, re.I) for pattern in SEEN[code])


def pipeline(code, folder):
    """The organisers' package with exactly one record changed, recomputed from the start."""
    merchant, _, table, key, value, change = CASES[code]
    manifest, tables = source_tables()
    tables = copy.deepcopy(tables)
    hits = [row for row in tables[table][1] if row[key] == value]
    assert len(hits) == 1
    hits[0].update(change)
    write_package(folder, manifest, tables, {Path(name).stem: [] for name in tables if Path(name).stem not in SHARED},
                  combine=True)
    run = ev.run_pipeline(folder, ev.CUT, {merchant})
    if run.failures:
        raise SystemExit(run.failures)
    return run.results[0]


def read(entry, order, llm, now):
    report = run_investigation(ev.InMemoryZoneStore(), entry.context, entry.release, order, llm, now,
                               mode='live' if llm else 'off', force=True, use_knowledge=False)
    trace = report.trace
    return dict(source=report.source, stop=trace.get('stop_reason'), cause_status=report.cause_status, amount=report.amount_at_stake_vnd,
                review=(trace.get('decision_review') or {}).get('verdict'),
                conflicts=trace.get('checked_conflicts'), recheck_before_refund=trace.get('recheck_before_refund'),
                claims=[dict(ref=c.ref, field=c.field, value=c.value) for c in report.claims],
                missing=list(report.missing_data), questions=trace.get('question_gaps'),
                accountant=report.explanation['accountant'])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--live', action='store_true')
    parser.add_argument('--repeat', type=int, default=5)
    args = parser.parse_args()
    llm = ev.OpenAICompatibleLLM.from_env() if args.live else None
    if args.live and (llm is None or ev.decision_mode() != 'enforce'):
        raise SystemExit('Live AI access and an enforced Decision 2 are required')
    now = datetime.now(timezone(timedelta(hours=7))) + timedelta(minutes=5)
    with tempfile.TemporaryDirectory(prefix='finora-conflicts-') as scratch:
        with ThreadPoolExecutor(3) as pool:
            entries = dict(zip(CASES, pool.map(lambda code: pipeline(code, Path(scratch) / code), CASES)))
        rows = [dict(case=code, arm='rules', **read(entries[code], CASES[code][1], None, now)) for code in CASES]
        if llm:
            jobs = [(code, turn) for turn in range(args.repeat) for code in CASES]
            with ThreadPoolExecutor(4) as pool:
                rows += pool.map(lambda job: dict(case=job[0], arm='agent', turn=job[1],
                                                  **read(entries[job[0]], CASES[job[0]][1], llm, now)), jobs)
        for row in rows:
            row['caught'] = caught(row['case'], row)
        if llm:
            OUT.write_text(json.dumps(dict(at=datetime.now().isoformat(timespec='seconds'), model=llm.model,
                                           repeat=args.repeat, runs=rows), ensure_ascii=False, indent=1, default=str) + '\n',
                           encoding='utf-8', newline='\n')
    for row in rows:
        print(row['case'], row['arm'], row['source'], row['stop'], row['review'], row['caught'], row['accountant'], sep=' | ')


if __name__ == '__main__':
    main()
