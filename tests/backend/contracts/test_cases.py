from datetime import datetime

import pytest

from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.contracts import CaseRef, Claim, InvestigationReport, SimilarCase
from backend.contracts.cases import case_refs, case_trace
from backend.financial_intelligence.context import EvaluationContext
from backend.policy_catalog import build_policy


@pytest.fixture(scope='module')
def selected_releases():
    as_of = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
    return {item.merchant_id: (item, EvaluationContext(item.snapshot, build_policy(item.snapshot), as_of))
            for item in run_pipeline(DEFAULT_DATASET, as_of, {'MCH-018', 'MCH-011'}).results}


@pytest.mark.dataset
@pytest.mark.parametrize('mid,key,code,step,amount', [
    ('MCH-018', 'ORD-00047', 'COD_NOT_REMITTED', 'carrier_remittance', 418460),
    ('MCH-011', 'ORD-00373', 'DUPLICATE_CAPTURE', 'payment', 931000),
    ('MCH-018', 'ORD-02186', 'IN_TRANSIT', None, 120990),
])
def test_btc_case_routes(selected_releases, mid, key, code, step, amount):
    result, ctx = selected_releases[mid]
    cases = {case.case_key: case for case in case_refs(result.release, ctx)}
    assert set(cases) == set(result.view['cases'])
    case = cases[key]
    assert CaseRef.from_dict(case.to_dict()) == case
    assert (case.primary_code, case.first_divergence_step, case.amount_at_stake_vnd) == (code, step, amount)
    trace = case_trace(ctx, result.release, key)
    assert trace[0].step == 'order' and trace[-1].step == 'books'
    if code == 'IN_TRANSIT':
        assert case.money_state == 'in_transit' and not case.customer_money
        assert any(item.status == 'pending' for item in trace)
        assert not any(item.status == 'diverged' for item in trace)
    if code == 'DUPLICATE_CAPTURE':
        assert case.customer_money and trace[1].actual_vnd == 2 * amount


def test_nested_contract_round_trip():
    claim = Claim('amount', 'orders:1', 'amount', 'eq', 10, 'supporting')
    similar = SimilarCase('case-2', 0.7, ['channel'], {'kind': 'self_arrived'})
    report = InvestigationReport('report', 'case', 'shop', 'release', [], 'unknown', 'insufficient', {}, [claim],
                                 [], [], None, None, [], [similar], [], [], 'fallback', None, 'v1', None, {})
    assert InvestigationReport.from_dict(report.to_dict()) == report
