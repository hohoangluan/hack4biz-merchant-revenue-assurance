"""Dashboard amounts span two separate scopes: period activity and open financial items."""
import json
from dataclasses import replace
from datetime import date, datetime, timedelta
from types import SimpleNamespace

import pytest

from backend.common.paths import DEFAULT_DATASET
from backend.data_integration.models import CoverageStatus
from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.policy_catalog import build_policy
from backend.presentation.owner import channels, dashboard, recommendations
from backend.prevention.api import apply_owner_context, recommend
from backend.agents.fake import ScriptedLLM
from backend.presentation.owner_position import cash_position, previous_period
from backend.resolution import api as resolution
from backend.shared_state.zones import InMemoryZoneStore


@pytest.fixture(scope='module')
def demo():
    if not DEFAULT_DATASET.is_dir():
        pytest.skip('BTC package unavailable')
    cut = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
    package = ingest_package(DEFAULT_DATASET, 'RCPT-OWNER', cut + timedelta(hours=8),
                             merchants={'MCH-018', 'MCH-011'})
    bindings = {}
    store = InMemoryZoneStore()
    for mid, snapshot in package.snapshots.items():
        ctx = EvaluationContext(snapshot, build_policy(snapshot), cut)
        release = evaluate(ctx)
        resolution.sync_cases(store, release)
        bindings[mid] = ctx, release
    return SimpleNamespace(as_of=cut, binding=bindings.__getitem__, workflow=SimpleNamespace(store=store))


def test_open_cash_survives_period_change_and_is_scoped_to_selected_stores(demo, monkeypatch):
    calls = []
    queue = resolution.queue
    monkeypatch.setattr(resolution, 'queue', lambda store, mid, **options: calls.append(mid) or queue(store, mid, **options))
    shops = [{'id': 'MCH-018'}, {'id': 'MCH-011'}]
    long = dashboard(demo, shops, shops[:1], '28d', None)
    short = dashboard(demo, shops, shops[:1], '1d', None)
    assert calls == ['MCH-018', 'MCH-018']
    position = long['position']
    assert short['position'] == position and short['totals'] != long['totals']
    assert long['totals']['overdue_vnd'] == 0
    assert position['short_count'] == 7 and position['short_vnd'] == 1_853_890
    assert position['transit_count'] == 6 and position['transit_vnd'] == 1_511_869
    assert position['refund_vnd'] == 0
    assert 'ORD-' not in json.dumps(position) and 'MCH-011' not in json.dumps(position)
    cod = next(group for group in position['groups'] if group['cause'] == 'COD_NOT_REMITTED')
    assert cod['order_count'] == 2
    detail = next(item for item in cod['stores'] if item['partner'] == 'J&T')
    assert detail['payout_due'] and detail['payout_due'] < long['end']
    assert detail['proposal_id'] is None and detail['proposal_version'] is None
    assert {'merchant_id': 'MCH-018', 'partner': 'J&T', 'channel': 'WEB', 'status': 'open',
            'deadline': None, 'assignee': None, 'order_count': 1, 'amount_vnd': 418_460}.items() <= detail.items()
    assert [(day['date'], day['order_count'], day['amount_vnd']) for day in position['schedule']] == [
        ('2026-12-01', 2, 600_225), ('2026-12-02', 3, 720_554), ('2026-12-03', 1, 191_090)]

    combined = dashboard(demo, shops, shops, '3d', None)['position']
    duplicate = next(group for group in combined['groups'] if group['cause'] == 'DUPLICATE_CAPTURE')
    assert duplicate['kind'] == 'refund' and duplicate['amount_vnd'] == 931_000
    for kind in ('refund', 'short', 'transit'):
        assert combined[kind + '_vnd'] == sum(shop[kind + '_vnd'] for shop in combined['stores'])
        assert combined[kind + '_count'] == sum(shop[kind + '_count'] for shop in combined['stores'])
    assert combined['transit_vnd'] == sum(day['amount_vnd'] for day in combined['schedule'])


def test_statement_and_old_cod_stay_separate_from_the_order_cohort(demo):
    shops = [{'id': 'MCH-018'}]
    for period, numbers in [('28d', (3326000, 3391067, 1802268, 1511869)),
                            ('7d', (1374000, 1390879, 240175, 1390879)), ('1d', (0, 0, 0, 0)),
                            ('28d', (3326000, 3391067, 1802268, 1511869))]:
        data = dashboard(demo, shops, shops, period, None)
        totals = data['totals']
        assert tuple(totals[k] for k in ('sales_vnd', 'due_vnd', 'received_vnd', 'within_vnd')) == numbers
        assert totals['overdue_vnd'] == 0
        cod = next(group for group in data['position']['groups'] if group['cause'] == 'COD_NOT_REMITTED')
        jt = next(item for item in cod['stores'] if item['partner'] == 'J&T')
        assert jt['ordered_on'] == '2026-09-02' and jt['amount_vnd'] == 418460
        statement = data['bank_credits']
        assert statement['total_vnd'] == sum(statement[k] for k in ('sales_credits_vnd', 'non_sales_vnd', 'unidentified_vnd'))
        assert all(data['start'] <= row['day'] <= data['end'] for row in statement['items'])
        if period == '7d':
            assert statement['total_vnd'] == 320175 and statement['non_sales_vnd'] == 80000
            interest, receipt = statement['items']
            assert interest['statement_id'] == 'BNK-000902' and interest['source'] == 'bank_interest'
            assert receipt['statement_id'] == 'BNK-000901' and receipt['amount_vnd'] == 240175
            assert not any(row['editable'] for row in statement['items'])
        if period == '1d':
            assert not statement['items'] and not statement['total_vnd']


def test_rail_mix_reconciles_to_each_store_and_excludes_transit_and_refunds(demo):
    shops = [{'id': 'MCH-018'}, {'id': 'MCH-011'}]
    for period in ('28d', '7d', '3d', '1d'):
        data = dashboard(demo, shops, shops, period, None)
        for shop, cash in zip(data['stores'], data['position']['stores']):
            assert cash['merchant_id'] == shop['id']
            assert sum(row['sales_vnd'] for row in shop['sales_mix']) == shop['sales_vnd']
            assert sum(row['amount_vnd'] for row in cash['short_mix']) == cash['short_vnd']
        denim = data['position']['stores'][1]
        assert denim['transit_vnd'] > 0 and denim['refund_vnd'] > 0
        assert {(r['method'], r['partner']): r['amount_vnd'] for r in denim['short_mix']} == {
            ('COD', 'JNT'): 1_723_585, ('VIETQR', 'VIETQR'): 100_000, ('ESCROW', 'SHOPEE'): 15_000,
        }
    assert data['stores'][0]['sales_mix'] == []


def test_method_samples_and_priority_do_not_depend_on_model_choice(demo, monkeypatch, scripted_guard):
    ctx, release = demo.binding('MCH-018')
    web = next(row for row in channels(release, ctx)['channels'] if row['channel'] == 'WEB')
    card = next(rail for rail in web['rails'] if rail['partner'] == 'ONEPAY')
    metrics = card['metrics']
    assert (card['start'], card['end']) == ('2026-09-12', '2026-11-12')
    assert (metrics['match_rate']['numerator'], metrics['match_rate']['denominator']) == (6, 8)
    fee = metrics['effective_fee_bps']
    assert (fee['numerator'], fee['denominator'], fee['sample_size']) == (44717, 2152000, 8)
    assert metrics['settlement_business_days']['sample_size'] == 6
    assert metrics['settlement_business_days']['value'] == 2 and metrics['settlement_business_days_p90']['value'] == 3
    assert card['over_20_vnd'] == 70000
    assert next(rail for rail in web['rails'] if rail['partner'] == 'GHTK')['metrics']['effective_fee_bps']['value'] is None
    with pytest.raises(PermissionError):
        channels(release, demo.binding('MCH-011')[0])

    ctx, release = demo.binding('MCH-011')
    for goal in ('reconciliation', 'faster_receipts'):
        results = []
        for mode in ('off', 'cached'):
            monkeypatch.setenv('FINORA_AI_MODE', mode)
            store = InMemoryZoneStore()
            apply_owner_context(store, 'MCH-011', {'WEB': {'goal': goal}})
            choice = dict(type='function', function=dict(name='submit_improvement',
                          arguments='{"decision":"keep","rationale_vi":"Chưa đủ căn cứ để đổi cách thu."}'))
            llm = ScriptedLLM({'prevention':[{'tool_calls': [choice]}] * 4})
            recommend(store, ctx, release, llm)
            web = next(row for row in recommendations(store, release)['items'] if row['channel'] == 'WEB')
            assert (web['source'] == 'ai') == (mode == 'cached')
            results.append(web['review_priorities'])
        assert results[0] == results[1]
        checkout = [(task['partner'], task['amount_vnd'], task['affected']) for task in results[0] if task['method'] != 'COD']
        expected = [('VIETQR', 100000, 1), ('MOMO', 4264, 2)]
        assert checkout == (expected if goal == 'faster_receipts' else expected[::-1])


def test_unlinked_payment_does_not_assign_shortfall_to_a_provider(demo):
    mid = 'MCH-011'
    ctx, release = demo.binding(mid)
    data = cash_position([({'id': mid}, ctx, replace(release, links=[]))], {}, [])
    assert {r['partner'] for r in data['stores'][0]['short_mix']} == {'unknown'}


def test_only_exact_evidenced_outcome_can_close_an_obligation(demo):
    mid = 'MCH-011'
    ctx, release = demo.binding(mid)
    bindings = [({'id': mid}, ctx, release)]
    refund = next(f for f in release.findings if f.code == 'DUPLICATE_CAPTURE')
    event = dict(release_id=release.release_id, obligation_ids=refund.obligation_ids,
                 evidence_refs=['refunds:REF'], amount_vnd=931_000, simulated=False)
    original = cash_position(bindings, {mid: []}, [])
    for overrides in [dict(simulated=True), dict(evidence_refs=[]), dict(release_id='other'),
                      dict(amount_vnd=922_807), dict(remaining_vnd=100), dict(obligation_ids=['other'])]:
        assert cash_position(bindings, {mid: []},
                             [dict(merchant_id=mid, attributes=event | overrides)]) == original
    resolved = cash_position(bindings, {mid: []}, [dict(merchant_id=mid, attributes=event)] * 2)
    assert resolved['refund_vnd'] == original['refund_vnd'] - 931_000
    assert resolved['refund_count'] == original['refund_count'] - 1
    assert resolved['short_vnd'] == original['short_vnd']


def test_unverified_impacts_are_excluded_and_missing_payout_day_stays_unknown(demo):
    mid = 'MCH-018'
    ctx, release = demo.binding(mid)
    findings = [replace(f, verification_status='assumed') if f.code == 'COD_NOT_REMITTED' else f
                for f in release.findings]
    orders = [replace(row, expected=replace(row.expected, expected_payout_date=None))
              if row.order_id == 'ORD-02186' else row for row in release.orders]
    changed = replace(release, findings=findings, orders=orders)
    position = cash_position([({'id': mid}, ctx, changed)], {mid: []}, [])
    assert position['short_count'] == 5 and 'COD_NOT_REMITTED' not in json.dumps(position)
    assert position['schedule'][-1] == dict(date=None, order_count=1, amount_vnd=120_990,
                                            stores=[dict(merchant_id=mid, order_count=1, amount_vnd=120_990)])


def test_multiple_fee_components_count_one_order_and_stale_workflow_is_not_shown(demo):
    mid = 'MCH-011'
    ctx, release = demo.binding(mid)
    finding = next(row for row in release.findings if row.code == 'PAYOUT_NETTING')
    impact = next(row for row in release.impact_items if row.impact_key in finding.impact_keys)
    extra = replace(impact, impact_key='additional-component', amount_vnd=3_000)
    obligation = next(row for row in release.obligations if row.obligation_id in finding.obligation_ids)
    keys = (impact.impact_key, extra.impact_key)
    changed = replace(release, findings=[replace(finding, impact_keys=keys)], impact_items=[impact, extra],
                      obligations=[replace(obligation, impact_keys=keys, amount_vnd=18_000)])
    rows = resolution.queue(demo.workflow.store, mid)
    row = next(row for row in rows if row['case_ref']['case_key'] == finding.scope_id)
    stale = dict(row, release_id='older', status='approved', deadline='2026-11-04')
    position = cash_position([({'id': mid}, ctx, changed)], {mid: [stale]}, [])
    assert position['short_count'] == 1 and position['short_vnd'] == 18_000
    detail, = position['groups'][0]['stores']
    assert detail['order_count'] == 1 and detail['amount_vnd'] == 18_000
    assert detail['deadline'] is None and detail['status'] is None
    with pytest.raises(PermissionError):
        cash_position([({'id': 'other'}, ctx, changed)], {}, [])


def test_comparison_windows_use_coverage_not_first_or_last_sale(demo):
    mid = 'MCH-018'
    ctx, release = demo.binding(mid)
    cut = demo.as_of.date()
    start = date(2026, 11, 5)
    bindings = [({'id': mid}, ctx, release)]
    prior = previous_period(bindings, start, cut)
    assert prior['start'] == '2026-10-08' and prior['end'] == '2026-11-04'
    daily = release.metrics['channel_baseline']['daily']
    for key in ('received_vnd', 'sales_vnd'):
        assert prior[key] == sum(row.get(key, 0) for row in daily if prior['start'] <= row['day'] <= prior['end'])
    assert previous_period(bindings, cut, cut)['start'] == '2026-12-01'
    assert previous_period(bindings, date(2026, 10, 1), cut) is None
    coverage = dict(ctx.snapshot.coverage)
    coverage['bank_statement'] = replace(coverage['bank_statement'], status=CoverageStatus.PARTIAL)
    limited = replace(ctx, snapshot=replace(ctx.snapshot, coverage=coverage))
    assert previous_period([({'id': mid}, limited, release)], start, cut) is None
