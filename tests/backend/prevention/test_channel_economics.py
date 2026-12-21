import json
from copy import deepcopy
from dataclasses import replace
from datetime import date

import pytest

from backend.agents.fake import ScriptedLLM
from backend.common.canonical import digest
from backend.financial_intelligence.engine import evaluate
from backend.policy_catalog import build_policy
from backend.prevention.api import apply_owner_context, recommend
from backend.prevention.economics import alternatives, best_switch, fee_comparisons
from backend.prevention.owner import verified_plan
from backend.prevention.recommend import candidates
from backend.prevention.signals import attach_signals, channel_summary
from backend.presentation.owner import recommendations
from backend.shared_state.zones import InMemoryZoneStore
from submission import KEEP, SWITCH, submit
from test_prevention_baseline import demo_releases


def with_contracts(ctx, records):
    snapshot = replace(ctx.snapshot, reference_inputs={
        **ctx.snapshot.reference_inputs, 'merchant_provider_contracts': tuple(records)})
    return replace(ctx, snapshot=snapshot, policy=build_policy(snapshot))


@pytest.mark.parametrize('cost,permission,choice', [(2000, True, 'keep'), (1622, True, 'keep'),
                                                   (1000, False, 'keep'), (1000, True, 'change_provider')])
def test_provider_repriced_on_same_orders_and_requires_positive_net(demo_releases, monkeypatch, cost, permission, choice):
    monkeypatch.setenv('FINORA_AI_MODE', 'cached')
    ctx, release = next(r for r in demo_releases if r[0].merchant_id == 'MCH-018')
    store = InMemoryZoneStore()
    inputs = dict(release_id=release.release_id, switching_cost_vnd=cost, equivalent_service=True)
    apply_owner_context(store, ctx.merchant_id, {'POS': dict(goal='lower_fees', allow_provider_change=permission,
                                                            economics=inputs)})
    # Eligibility comes from the observed transactions and costs. Only the agent chooses.
    model = ScriptedLLM({'prevention': [submit(**(KEEP if choice == 'keep' else SWITCH)), submit(**KEEP)]})
    rows = recommend(store, ctx, release, model)
    assert ('change_provider' in rows[0]['valid_actions']) == (choice == 'change_provider')
    pos = next(row for row in recommendations(store, release)['items'] if row['channel'] == 'POS')
    change = next(row for row in pos['alternatives'] if row['decision'] == 'change_provider')
    assert (change['from_partner'], change['to_partner'], change['count']) == ('MOMO', 'ZALOPAY', 6)
    assert (change['from_fee_vnd'], change['to_fee_vnd'], change['base_vnd']) == (17_870, 16_248, 1_354_000)
    assert change['same_day_orders'] == 6 and change['basis'] == 'owner_scenario'
    assert change['requirements']['allow_provider_change'] is permission
    assert not any({'summary', 'condition', 'contract_ids'} & set(a) for a in pos['alternatives'])
    assert change['net_benefit_vnd'] == 1622 - cost
    assert pos['channel_decision'] == choice
    if choice != 'keep':
        assert pos['focus_segment'] == dict(method='EWALLET', partner='MOMO')
        assert pos['verified_plan']['owner'] == SWITCH['plan_vi']['owner']
        assert pos['verified_plan']['measure'] == SWITCH['plan_vi']['measure']


def test_slower_proposed_schedule_is_visible_but_does_not_unlock_a_switch(demo_releases):
    ctx, release = next(r for r in demo_releases if r[0].merchant_id == 'MCH-018')
    rows = deepcopy([s for s in release.metrics['channel_baseline']['segments']
                     if s['channel'] == 'POS' and s['partner'] == 'MOMO'])
    slower = with_contracts(ctx, (
        replace(c, fields={**c.fields, 'sla_business_days': c.get('sla_business_days') + 3})
        if c.get('provider_code') == 'ZALOPAY' else c
        for c in ctx.snapshot.reference_inputs['merchant_provider_contracts']))
    attach_signals(slower, evaluate(slower), rows)
    change, = channel_summary(rows)['switches']
    assert change['saving_vnd'] == 1_622 and change['later_orders'] == change['count'] == 6
    assert change['same_day_orders'] == change['earlier_orders'] == 0
    assert best_switch(rows) is None


def test_one_order_alone_cannot_unlock_a_provider_change():
    replay = dict(from_partner='X', to_partner='Y', method='EWALLET', count=1, later_orders=0,
                  from_fee_vnd=800, to_fee_vnd=100, saving_vnd=700, pricing_basis='same_orders_contract_replay')
    assert best_switch([dict(switches=[replay])]) is None
    assert not fee_comparisons(dict(switches=[replay]), dict(method='EWALLET', partner='X'))


def test_repricing_requires_complete_unambiguous_contract_coverage(demo_releases):
    ctx, release = next(r for r in demo_releases if r[0].merchant_id == 'MCH-018')
    rows = deepcopy([s for s in release.metrics['channel_baseline']['segments']
                     if s['channel'] == 'POS' and s['partner'] == 'MOMO'])
    attach_signals(ctx, release, rows)
    assert len(channel_summary(rows)['switches']) == 1
    # A second ZaloPay contract on the same rail and date makes the price ambiguous.
    duplicate = next(c for c in ctx.policy.contracts if c.provider_code == 'ZALOPAY')
    conflicting = replace(ctx, policy=replace(ctx.policy, contracts=(*ctx.policy.contracts, duplicate)))
    attach_signals(conflicting, release, rows)
    assert not channel_summary(rows)['switches'] and best_switch(rows) is None


def test_display_reference_binds_exact_amounts_provider_method_and_order_count(demo_releases):
    ctx, release = next(r for r in demo_releases if r[0].merchant_id == 'MCH-018')
    rows = deepcopy([s for s in release.metrics['channel_baseline']['segments'] if s['channel'] == 'POS'])
    attach_signals(ctx, release, rows)
    summary = channel_summary(rows)
    focus = dict(method='EWALLET', partner='MOMO')
    expected = dict(from_partner='MOMO', to_partner='ZALOPAY', method='EWALLET', count=6,
                    from_fee_vnd=17_870, to_fee_vnd=16_248, pricing_basis='same_orders_contract_replay',
                    source='Hợp đồng thanh toán của cửa hàng')
    key = 'fee_' + digest(expected)[:12]
    assert fee_comparisons(summary, focus) == {key: expected}
    assert not fee_comparisons(summary, dict(focus, method='CARD'))
    assert not fee_comparisons(summary, dict(focus, partner='ONEPAY'))
    assert not fee_comparisons(None, focus)
    assert not fee_comparisons(summary, None)
    for invalid in [dict(count=1), dict(count=True), dict(from_fee_vnd=-1), dict(to_fee_vnd=None),
                    dict(to_fee_vnd=False), dict(pricing_basis='public_reference'), dict(to_partner='MOMO')]:
        assert not fee_comparisons(dict(switches=[dict(expected, **invalid)]), focus)
    for fee in (0, 17_870, 22_000):
        changed = dict(expected, to_fee_vnd=fee)
        options = fee_comparisons(dict(switches=[changed]), focus)
        assert key not in options and list(options.values()) == [changed]


@pytest.mark.parametrize('submitted_scope', ['POS', 'WEB', 'unknown', 'corrected'])
def test_agent_selected_fee_must_match_review_and_owner_evidence(demo_releases, monkeypatch, submitted_scope):
    monkeypatch.setenv('FINORA_AI_MODE', 'cached')
    ctx, release = next(r for r in demo_releases if r[0].merchant_id == 'MCH-018')
    store = InMemoryZoneStore()
    inputs = dict(release_id=release.release_id, switching_cost_vnd=1_000, equivalent_service=True)
    apply_owner_context(store, ctx.merchant_id, {'POS': dict(
        goal='lower_fees', allow_provider_change=True, economics=inputs)})
    segments = deepcopy(release.metrics['channel_baseline']['segments'])
    attach_signals(ctx, release, segments)
    focus = dict(method='EWALLET', partner='MOMO')

    def comparison_for(channel):
        summary = channel_summary([s for s in segments if s['channel'] == channel])
        item, = fee_comparisons(summary, focus).items()
        return item

    pos_key, expected = comparison_for('POS')
    # The wallet pair also has a different group on WEB. Its reference cannot authorize POS.
    key = comparison_for(submitted_scope)[0] if submitted_scope in ('POS', 'WEB') else 'fee_000000000000'
    reply = dict(SWITCH, plan_vi=dict(SWITCH['plan_vi'], fee_comparison_id=key))
    responses = [submit(**reply)]
    if submitted_scope == 'corrected':
        responses.append(submit(**dict(SWITCH, plan_vi=dict(SWITCH['plan_vi'], fee_comparison_id=pos_key))))
    elif submitted_scope != 'POS':
        responses.append(submit(**reply))
    model = ScriptedLLM({'prevention': [*responses, submit(**KEEP)]})
    raw = next(row for row in recommend(store, ctx, release, model) if row['channel'] == 'POS')
    sent = json.loads(model.calls[0]['messages'][-1]['content'])
    assert sent['fee_comparisons'][pos_key] == expected
    assert 'contract_ids' not in str(sent) and 'CTR-' not in str(sent)
    item = next(row for row in recommendations(store, release)['items'] if row['channel'] == 'POS')
    if submitted_scope != 'POS':
        assert key != pos_key
        assert 'wrong_comparison_scope' in raw['trace']['attempts'][0]['issues']
    if submitted_scope in ('WEB', 'unknown'):
        assert item['verified_plan'] is None and item['decision'] is None
        return
    assert raw['trace']['decision_review']['fee_comparison_in_scope'] is True
    assert item['verified_plan']['fee_comparison'] == expected
    assert item['verified_plan']['impact'] == reply['plan_vi']['impact']
    stale = deepcopy(raw)
    chosen = next(s for s in stale['channel_summary']['switches'] if s['from_partner'] == 'MOMO')
    chosen['to_fee_vnd'] += 1
    assert verified_plan(stale) is None


def test_vpbank_requires_real_same_merchant_method_terms_for_every_order(demo_releases):
    ctx, _ = next(r for r in demo_releases if r[0].merchant_id == 'MCH-018')
    original = ctx.snapshot.reference_inputs['merchant_provider_contracts']
    qr = next(c for c in original if c.get('provider_code') == 'VIETQR')
    offer = replace(qr, key='TEST-VPB', fields={**qr.fields, 'contract_id': 'TEST-VPB', 'provider_code': 'VPBANK'})
    focus = dict(method='VIETQR', partner='VIETQR')

    def prices(agreements):
        scenario = with_contracts(ctx, agreements)
        state = evaluate(scenario)
        rows = deepcopy([s for s in state.metrics['channel_baseline']['segments'] if s['channel'] == 'POS'])
        attach_signals(scenario, state, rows)
        return fee_comparisons(channel_summary(rows), focus)

    assert prices(original) == {}
    # Synthetic signed merchant terms only. A zero or tied fee is valid evidence.
    result, = prices((*original, offer)).values()
    assert result['to_partner'] == 'VPBANK' and result['count'] == 6
    assert result['from_fee_vnd'] == result['to_fee_vnd'] == 0
    for invalid in [dict(method_code='QR_GATEWAY'), dict(effective_from=date(2026, 12, 1)),
                    dict(percent_bps=None), dict(cutoff_hour=None), dict(sla_business_days=None)]:
        assert not prices((*original, replace(offer, fields={**offer.fields, **invalid})))
    assert not prices((*original, replace(offer, merchant_id='MCH-OTHER',
                                          fields={**offer.fields, 'merchant_id': 'MCH-OTHER'})))


def test_unsupported_or_unconfirmed_economics_remain_explicitly_unknown(demo_releases):
    ctx, release = next(r for r in demo_releases if r[0].merchant_id == 'MCH-018')
    rows = deepcopy([s for s in release.metrics['channel_baseline']['segments'] if s['channel'] == 'POS'])
    attach_signals(ctx, release, rows)
    choices = {a['decision']: a for a in alternatives(rows, {}, release.release_id)}
    switch = choices['change_provider']
    assert switch['benefit_vnd'] == 1_622 and switch['basis'] == 'incomplete'
    assert switch['cost_vnd'] is switch['net_benefit_vnd'] is None
    assert switch['requirements']['equivalent_service'] is switch['requirements']['allow_provider_change'] is None
    assert {key for key, choice in choices.items() if choice['eligible']} == {'keep'}
    assert not any({'summary', 'condition', 'contract_ids'} & set(a) for a in choices.values())


def test_add_drop_require_incremental_margin_and_clear_obligations(demo_releases):
    release = demo_releases[0][1]
    row = deepcopy(next(r for r in release.metrics['channel_baseline']['segments'] if r['method'] == 'EWALLET'))
    row.update(transit_vnd=0, exposure_unknown_orders=0)
    for key in ('open_shortfall_vnd', 'open_excess_vnd'):
        row['metrics'][key]['value'] = 0
    row['metrics']['exception_rate']['numerator'] = 0
    context = dict(allow_drop=True, replacement_confirmed=True, allow_new_channel=True,
                   economics=dict(release_id=release.release_id, unmet_demand_confirmed=True, exit_clear=True,
                                  incremental_margin_vnd=200000, added_cost_vnd=150000,
                                  avoidable_cost_vnd=200000, lost_margin_and_exit_cost_vnd=100000))

    def decisions():
        return [o.decision for o in candidates([row], context, release.release_id)]

    assert decisions() == ['keep', 'add', 'drop']
    row['transit_vnd'] = 1
    assert decisions() == ['keep', 'add']
    context['economics']['release_id'] = 'old'
    assert decisions() == ['keep']


@pytest.mark.parametrize('bad', [-1, False, '100', 1.5])
def test_economics_rejects_invalid_money(bad):
    from backend.prevention.owner import validate_owner_context
    with pytest.raises(ValueError):
        validate_owner_context({'POS': {'economics': dict(release_id='REL-' + 'a' * 24, switching_cost_vnd=bad)}})
