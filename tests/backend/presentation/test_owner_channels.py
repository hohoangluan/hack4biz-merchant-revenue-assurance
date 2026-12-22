from types import SimpleNamespace

from backend.channel_review.owner import validate_owner_context
from backend.channel_review.rules import GOALS
from backend.channel_review.simulation import simulate
from backend.financial_intelligence.owner_metrics import channel_summary
from backend.presentation import owner


def segment(channel, count, total, days):
    return dict(channel=channel, metrics=dict(
        effective_fee_bps=dict(numerator=20, denominator=1000, sample_size=1),
        sales_revenue_vnd=dict(value=1000), receipts_vnd=dict(value=980),
        exception_rate=dict(numerator=1, denominator=total + 1),
        sla_on_time_rate=dict(numerator=count, denominator=total),
        settlement_business_days=dict(value=days, sample_size=total)))


def test_channel_comparison_preserves_eligible_counts_and_range_of_medians():
    segments = [segment('POS', 0, 0, None), segment('WEB', 1, 2, 0),
                segment('WEB', 7, 8, 3), segment('WEB', 0, 0, None)]
    baseline = dict(segments=segments, window=dict(start='2026-10-01', end='2026-12-02'))
    release = SimpleNamespace(merchant_id='shop', metrics=dict(channel_baseline=baseline))
    pos, web = channel_summary(release)['channels']
    assert (web['on_time_count'], web['on_time_samples']) == (8, 10)
    assert (web['exception_orders'], web['order_count']) == (3, 13)
    assert (web['settlement_min_bd'], web['settlement_max_bd'], web['settlement_samples']) == (0, 3, 10)
    assert (pos['settlement_min_bd'], pos['settlement_max_bd'], pos['on_time_samples']) == (None, None, 0)
    assert (web['fee_bps'], web['sales_vnd']) == (200, 3000)


def test_owner_can_select_every_supported_goal_and_reset_their_preference(monkeypatch):
    store = SimpleNamespace(list=lambda *_: [])
    release = SimpleNamespace(merchant_id='shop', release_id='v1', as_of='2026-12-02T12:00:00+07:00')
    row = dict(channel='WEB', release_id='v1', status='blocked', decision=None, channel_decision=None, source='rules',
               rule_version='v', rationale='Hãy nới một giới hạn.', plan=None, keep_review=None, vpbank_note=None,
               questions=[], related_issues=[], channel_summary={}, alternatives=[], process_trial=None,
               valid_actions=[], vpbank_comparisons=[], vpbank_alternative=None)
    monkeypatch.setattr(owner, 'owner_context', lambda *_: {'WEB': {'goal': 'faster_receipts'}})
    model = owner.recommendations(store, release, [row])
    assert model['as_of'] == '2026-12-02'
    questions = model['items'][0]['questions']
    goal = next(q for q in questions if q['field'] == 'goal')
    assert goal['answer'] == 'faster_receipts'
    choices = {choice['value'] for choice in goal['choices']}
    assert choices == {*GOALS, None}
    for value in choices:
        body = {'WEB': {'goal': value}}
        assert validate_owner_context(body) == body
    item, = model['items']
    assert item['options'] == [] and item['selected'] is item['approved_rationale'] is item['focus_segment'] is None
    assert item['rationale'] and item['scenarios'] == []


def test_strategy_evidence_keeps_observed_counts_and_conditional_estimates_separate():
    metrics = dict(match_rate=dict(value=.75, numerator=6, denominator=8, basis='observed', sample_size=8),
                   daily_eligible_receipts_vnd=dict(value=20289), settlement_calendar_days=dict(value=2),
                   processing_volume_vnd=dict(value=1907000), effective_fee_bps=dict(value=211.8773))
    row = dict(status='advisory', metrics=metrics, scenarios=simulate(metrics, 92), segments=[],
               focus_segment=dict(method='CARD', partner='ONEPAY'))
    evidence = owner._strategy_evidence(row)
    assert not evidence['stale']
    assert evidence['focus_segment'] == dict(method='CARD', partner='ONEPAY')
    assert evidence['metrics']['match_rate'] == metrics['match_rate']
    assert 'daily_eligible_receipts_vnd' not in evidence['metrics']
    assert [case['name'] for case in evidence['scenarios']] == ['low', 'base', 'high']
    for case, original in zip(evidence['scenarios'], row['scenarios']):
        assert case['status'] == 'conditional' and case['conditions'] == original['conditions']
        assert set(case['metrics']) == {'annual_fee_savings_vnd', 'working_capital_released_vnd',
                                       'annual_capital_cost_benefit_vnd', 'fee_delta_bps', 'days_faster',
                                       'capital_rate', 'calendar_days_observed', 'baseline_fee_bps'}
        assert all(value == original['metrics'][key] for key, value in case['metrics'].items())
    assert evidence['scenarios'][0]['metrics']['working_capital_released_vnd']['value'] == -20289
    assert evidence['scenarios'][1]['metrics']['annual_fee_savings_vnd']['value'] == 18915

    row['scenarios'] = simulate({}, 92)
    assert owner._strategy_evidence(row)['scenarios'] == []
    assert owner._strategy_evidence(dict(status='blocked')) == dict(
        stale=False, focus_segment=None, metrics={}, scenarios=[])
