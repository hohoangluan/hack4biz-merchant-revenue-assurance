from backend.recovery.context import bind_context
from backend.recovery.policy import options_for


def test_verification_keeps_source_and_team(demo):
    ctx, release = demo['MCH-018']
    case = bind_context(ctx, release, 'ORD-00085')
    [option] = options_for(ctx, case, set())
    assert case.ref.amount_at_stake_vnd == 263000
    assert option.action.kind == 'request_data' and option.amount_vnd == 0
    assert option.workflow_owner == 'payment_ops'
    assert 'payments:PAY-000082' in option.evidence_refs
    assert set(option.evidence_refs) <= set(case.findings[0].evidence)
    assert option.steps and option.checklist


def test_assumed_fees_have_no_claim_in_legacy_or_current_views():
    from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
    from backend.presentation.journey import OrderBook, case_detail
    from backend.presentation.view_model import merchant_bundle
    from datetime import datetime

    cut = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
    [entry] = run_pipeline(DEFAULT_DATASET, cut, {'MCH-028'}).results
    ctx, release = entry.context, entry.release
    key = 'ORD-00223'
    case = bind_context(ctx, release, key)
    [option] = options_for(ctx, case, set())
    assert option.action.kind == 'request_data' and not option.amount_vnd and option.workflow_owner == 'payment_ops'
    assert any(ref.startswith('settlement_lines:') for ref in option.evidence_refs)
    legacy = merchant_bundle(ctx, release)['cases'][key]
    assert 'Giả định' in legacy['description'] and len(legacy['choices']) == 1
    detail = case_detail(OrderBook(ctx, release), release, dict(case.ref.to_dict(), partner='ONEPAY'), None)
    assert detail['orders'][0]['expected_net_vnd'] == 280966
    assert 'xác nhận loại thẻ' in detail['form']['message']
    assert 'hoàn phần chênh' not in detail['form']['message']
