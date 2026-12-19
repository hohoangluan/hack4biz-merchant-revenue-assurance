from copy import deepcopy

import pytest

from backend.agents.fake import ScriptedLLM
from backend.prevention.api import apply_owner_context, recommend
from backend.prevention.recommend import candidates
from backend.presentation.owner import recommendations
from backend.shared_state.zones import InMemoryZoneStore
from test_prevention_baseline import demo_releases


@pytest.mark.parametrize('cost,permission,choice', [(2000, True, 'keep'), (1622, True, 'keep'),
                                                   (1000, False, 'keep'), (1000, True, 'change_provider')])
def test_provider_repriced_on_same_orders_and_requires_positive_net(demo_releases, monkeypatch, cost, permission, choice):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    ctx, release = next(r for r in demo_releases if r[0].merchant_id == 'MCH-018')
    store = InMemoryZoneStore()
    inputs = dict(release_id=release.release_id, switching_cost_vnd=cost, equivalent_service=True)
    apply_owner_context(store, ctx.merchant_id, {'POS': dict(goal='lower_fees', allow_provider_change=permission,
                                                            economics=inputs)})
    recommend(store, ctx, release, ScriptedLLM({}))
    pos = next(row for row in recommendations(store, release)['items'] if row['channel'] == 'POS')
    change = next(row for row in pos['alternatives'] if row['decision'] == 'change_provider')
    assert (change['from_partner'], change['to_partner'], change['count']) == ('MOMO', 'ZALOPAY', 6)
    assert change['net_benefit_vnd'] == 1622 - cost
    assert pos['channel_decision'] == choice
    if choice != 'keep':
        assert pos['focus_segment'] == dict(method='EWALLET', partner='MOMO')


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

    assert decisions()[0] == 'drop' and 'add' in decisions()
    row['transit_vnd'] = 1
    assert decisions()[0] == 'add' and 'drop' not in decisions()
    context['economics']['release_id'] = 'old'
    assert decisions() == ['keep']


@pytest.mark.parametrize('bad', [-1, False, '100', 1.5])
def test_economics_rejects_invalid_money(bad):
    from backend.prevention.owner import validate_owner_context
    with pytest.raises(ValueError):
        validate_owner_context({'POS': {'economics': dict(release_id='REL-' + 'a' * 24, switching_cost_vnd=bad)}})
