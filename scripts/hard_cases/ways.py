"""Do ways of working an accountant accepted help, or push the agent into guessing?

python -B -m scripts.hard_cases.ways --live
The accepted readings come from the nine dev cases. Every test case is then read by a shop that starts with those reviews.
Compare with the plain test run in results.json. Only kinds of sign and counts carry over, never text or codes.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json

from .evaluate import CUT, OUTPUT, PACKAGE, RESULTS, InMemoryZoneStore, OpenAICompatibleLLM, grade, pairs, read_case, read_csv, run_pipeline

from backend.investigation.api import get_report
from backend.knowledge import api as knowledge


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--live', action='store_true', required=True)
    parser.add_argument('--workers', type=int, default=5)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    rows = [row for row in read_csv(OUTPUT / 'answers.csv')[1] if row['split'] in ('dev', 'test')]
    entries = {entry.merchant_id: entry for entry in run_pipeline(PACKAGE, CUT, {row['merchant_id'] for row in rows}).results}
    llm = OpenAICompatibleLLM.from_env()

    def read(row, store):
        entry = entries[row['merchant_id']]
        links, facts = read_case(entry, row, llm, store, memory=True, as_of=entry.context.as_of)
        expected = pairs(row['answer'])
        result = dict(case=row['case_id'], kind=row['kind'], outcome=grade(expected, links), must_stay_open=not expected, **facts)
        print(json.dumps({key: result[key] for key in ('case', 'outcome', 'must_stay_open', 'source', 'seconds')}), flush=True)
        return result

    def accept(row):
        store = InMemoryZoneStore()
        return get_report(store, row['merchant_id'], row['order_id']).to_dict() if read(row, store)['outcome'] == 'correct' else None

    def shop(mid):
        store, at = InMemoryZoneStore(), datetime.now().astimezone().isoformat()
        for report in reports:
            knowledge.record_review(store, mid, dict(case_key=report['case_key'], disposition='confirmed', corrected_code=None,
                                    note='', actor='ke-toan-thu', at=at, save_as_knowledge=False), report)
        return store

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        reports = [report for report in pool.map(accept, (row for row in rows if row['split'] == 'dev')) if report]
        codes = {code for report in reports for code in report['cause_codes']}
        ways = knowledge.proven_ways(shop('MCH-0'), 'MCH-0', datetime.now().astimezone(), codes)
        print(json.dumps(ways, ensure_ascii=False), flush=True)
        runs = list(pool.map(lambda row: read(row, shop(row['merchant_id'])), (row for row in rows if row['split'] == 'test')))
    summary = defaultdict(Counter)
    for run in runs:
        summary['open' if run['must_stay_open'] else 'solvable'][run['outcome']] += 1
    print(json.dumps(summary, indent=1))
    if args.write:
        saved = json.loads(RESULTS.read_text(encoding='utf-8'))
        saved['ways'] = dict(at=datetime.now().isoformat(timespec='seconds'), model=llm.model, accepted=len(reports), ways=ways,
                             summary=summary, runs=runs)
        RESULTS.write_text(json.dumps(saved, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
