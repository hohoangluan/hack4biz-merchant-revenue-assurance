"""Verify the same frozen scenario oracle with live plans and mandatory AI review.

Run python -B -m scripts.merchant_scenarios.verify_ai --live. Uses synthetic data,
an in-memory store, the local configured LLM and Gemini Decision. No dataset writes.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os

from . import evaluate as benchmark
from backend.agents.llm import ai_mode, OpenAICompatibleLLM
from backend.governance.decision_review import mode
from backend.recovery.api import PROPOSAL_KIND


def check_merchant(entry):
    store = benchmark.InMemoryZoneStore()
    observed = benchmark.observe(entry, store, benchmark.PACKAGE)
    records = []
    for _, plan in observed[1]:
        receipt = plan.decision_review or {}
        if receipt.get('mode') != 'enforce' or receipt.get('model') != 'gemini-decision-2':
            raise RuntimeError('Expected an enforced Decision 2 receipt on each plan')
        if (receipt.get('verdict') != 'pass') != bool(receipt.get('blocking')):
            raise RuntimeError('Receipt does not enforce the recorded decision')
        row = store.get('Z5', PROPOSAL_KIND, entry.merchant_id, plan.case_key, plan.version)
        reason = row['trace'].get('stop_reason') if plan.source == 'fallback' else None
        records.append(dict(case=plan.case_key, source=plan.source, action=plan.action_kind, fallback_reason=reason,
                            amount=plan.recoverable_vnd, guard=receipt['verdict'],
                            error=receipt.get('error'), rule=receipt.get('rule')))
    print(json.dumps(dict(merchant=entry.merchant_id, plans=records)), flush=True)
    return entry.merchant_id, observed, records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true', required=True, help='Call configured AI providers')
    parser.parse_args()
    os.environ['FINORA_AI_MODE'] = 'live'
    if ai_mode() != 'live' or mode() != 'enforce' or not OpenAICompatibleLLM.from_env():
        raise SystemExit('Live AI access and an enforced guard are required')
    index = benchmark.keyed(benchmark.OUTPUT / 'index.csv')
    expected = benchmark.keyed(benchmark.OUTPUT / 'expected.csv')
    if index.keys() != expected.keys():
        raise ValueError('Fixture and expected IDs differ')
    run = benchmark.run_pipeline(benchmark.PACKAGE, benchmark.CUT,
                                 merchants={row['merchant_id'] for row in index.values()})
    if run.failures:
        raise RuntimeError('Dataset integrity failed')
    observations, plans = {}, []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for mid, observed, records in pool.map(check_merchant, run.results):
            observations[mid] = observed
            plans.extend(records)
    totals = benchmark.batch_totals(benchmark.PACKAGE)
    results = [benchmark.compare({**row, **expected[k]}, observations[row['merchant_id']], totals)
               for k, row in index.items()]
    print(json.dumps(dict(scenarios=Counter(r['status'] for r in results),
                          failed=[r['case_id'] for r in results if r['status'] != 'PASS'],
                          plans=len(plans), sources=Counter(p['source'] for p in plans),
                          fallback_reasons=Counter(p['fallback_reason'] for p in plans if p['fallback_reason']),
                          decisions=Counter(p['guard'] for p in plans))))
    if not plans or not any(p['source'] == 'ai' for p in plans) or any(p['error'] for p in plans):
        raise SystemExit('Incomplete live verification. Inspect the plan diagnostics.')
    if any(result['status'] != 'PASS' for result in results):
        raise SystemExit('Scenario mismatch')


if __name__ == '__main__':
    main()
