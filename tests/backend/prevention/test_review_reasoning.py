import pytest

from backend.agents.fake import ScriptedLLM
from backend.agents.prompts import load_prompt
from backend.prevention.agent import choose
from backend.prevention.api import PROMPT_VERSION
from backend.prevention.recommend import Candidate
from backend.prevention.vpbank import comparison
from backend.shared_state.zones import InMemoryZoneStore
from submission import KEEP, SHIPPING, submit


FOCUS = dict(method='CARD', partner='ONEPAY')
SCOPE = dict(channel='WEB', release_id='release', focus_by_decision=dict(keep=FOCUS, process_change=FOCUS),
             summary=dict(order_count=11, sales_revenue_vnd=500000, exception_orders=3,
                          partners=[dict(FOCUS, order_count=11, sales_revenue_vnd=500000, exception_orders=3)]))
BASELINE = dict(channel='WEB', **FOCUS, signal={'code': 'SHIPPING_OMITTED', 'affected': 2, 'total': 8, 'amount_vnd': 70000}, metrics={})


def test_identifiable_rail_keeps_vpbank_candidate_with_unknown_incumbent():
    metrics = {'effective_fee_bps': {'value': None}, 'settlement_business_days': {'value': None}}
    segment = dict(channel='WEB', method='CARD', partner='unknown', metrics=metrics)
    result = comparison(segment, 'change_provider', None)
    assert result['product'] == 'EcomPay' and result['top_choice'] is None
    assert result['comparator']['provider'] is None and result['status'] == 'incomplete'


def test_prevention_uses_checked_tradeoffs_and_prioritizes_owner_unknowns():
    prompt = load_prompt('prevention', PROMPT_VERSION)
    options = [Candidate('keep'), Candidate('process_change')]
    baseline = {**BASELINE, 'metrics': {'match_rate': {'numerator': 8, 'denominator': 11, 'unit': 'fraction', 'value': 0.7273},
                            'effective_fee_bps': {'value': 150, 'unit': 'bps'}}}
    evidence = dict(**SCOPE, confirmed={'goal': 'reconciliation'}, alerts=[{'type': 'recurring'}],
                    comparisons=[{**FOCUS, 'channel': 'WEB', 'product': 'EcomPay',
                                  'sources': [{'observed_on': '2026-12-07'}]}])
    explanation = 'Có 8/11 đơn khớp và phí hiện tại là 1,5%; kiểm tra bảng kê trước khi đổi cách thu.'
    question = 'Cửa hàng có thể xuất bảng kê kèm mã đơn không?'
    llm = ScriptedLLM({'prevention': [submit(decision='process_change', rationale_vi=explanation, plan_vi=SHIPPING['plan_vi'],
        tradeoffs_vi=['Ghi nhận ngày 07/12/2026.', 'Tốn thêm 25.000 VND.', 'Sẽ kiểm tra ngày 09/12/2026.',
                      'Finora đã đổi nhà cung cấp.'], questions_for_owner_vi=[question],
        vpbank_note_vi='EcomPay có phí 150 bps và là lựa chọn tốt nhất.')]})
    store = InMemoryZoneStore()
    selected, rationale, result = choose(store, 'shop', prompt, options, [baseline], 'reconciliation',
                                         'input', 'policy', llm, 'live', **evidence)
    assert selected.decision == 'process_change' and result.source == 'ai'
    assert rationale == explanation and result.payload['questions_for_owner_vi'] == [question]
    assert result.payload['tradeoffs_vi'] == ['Ghi nhận ngày 07/12/2026.']
    trace = result.trace['narrative']
    assert trace['tradeoffs_vi.0']['source'] == 'ai'
    assert [result.trace['omitted'][f'tradeoffs_vi.{index}']['reason'] for index in range(1, 4)] == [
        'ungrounded_number', 'ungrounded_date', 'asserts_action_taken']
    assert trace['vpbank_note_vi']['source'] == 'fallback'
    assert result.payload['vpbank_note_vi'] is None
    default, _, fallback = choose(store, 'shop', prompt, options, [baseline], 'reconciliation',
                                   'input', 'policy', None, 'off', **evidence)
    assert default is None and fallback.payload == {}
    assert fallback.trace['stop_reason'] == 'disabled'


def test_action_plan_is_scoped_and_each_step_requires_independent_review():
    options = [Candidate('keep'), Candidate('process_change')]
    plan = dict(SHIPPING['plan_vi'], owner='Đổi sau 9 ngày.', measure='Xem https://example.com')
    llm = ScriptedLLM({'prevention': [submit(**dict(SHIPPING, plan_vi=plan))] * 2})
    selected, rationale, result = choose(InMemoryZoneStore(), 'shop', load_prompt('prevention', PROMPT_VERSION),
                                         options, [BASELINE], None, 'input', 'policy', llm, 'live', **SCOPE)
    assert selected is None and not rationale and result.payload == {}
    assert result.trace['attempts'][0]['stop_reason'] == 'incomplete_plan'
    assert result.trace['stop_reason'] == 'repeated_submission'
    trace = result.trace['narrative']
    assert trace['plan_vi.owner']['source'] == trace['plan_vi.measure']['source'] == 'fallback'
    assert trace['plan_vi.accountant']['source'] == 'ai'


def test_keep_never_carries_an_unrelated_change():
    llm = ScriptedLLM({'prevention': [submit(**KEEP, plan_vi=SHIPPING['plan_vi'])]})
    selected, _, result = choose(InMemoryZoneStore(), 'shop', load_prompt('prevention', PROMPT_VERSION),
                                 [Candidate('keep')], [BASELINE], None, 'input', 'policy', llm, 'live', **SCOPE)
    assert selected.decision == 'keep' and not result.payload.get('plan_vi')
    assert result.trace['decision_review']['rationale_hash']
    assert not result.trace['decision_review'].get('plan_hash')


@pytest.mark.parametrize('field,text', [
    ('rationale_vi', 'Quy trình hiện tại: kiểm tra dữ liệu và đưa ra đề xuất.'),
    ('title', 'Financial Intelligence xác định vấn đề'),
    ('owner', 'AI Prevention đọc bằng chứng và đề xuất giải pháp.'),
    ('impact', 'Gemini kiểm tra giải pháp.'),
    ('measure', 'Giao diện hiển thị trực tiếp đề xuất AI đã duyệt.'),
])
def test_internal_workflow_description_is_not_a_merchant_recommendation(field, text):
    body = dict(SHIPPING, plan_vi=dict(SHIPPING['plan_vi']))
    section = body if field == 'rationale_vi' else body['plan_vi']
    section[field] = text
    llm = ScriptedLLM({'prevention': [submit(**body)]})
    selected, rationale, result = choose(InMemoryZoneStore(), 'shop', load_prompt('prevention', PROMPT_VERSION),
                                         [Candidate('process_change')], [BASELINE], None, 'input', 'policy',
                                         llm, 'live', **SCOPE)
    assert selected is None and not rationale and result.source == 'fallback'
    assert result.payload == {} and 'decision_review' not in result.trace
    slot = field if field == 'rationale_vi' else f'plan_vi.{field}'
    reason = 'internal_workflow'
    assert result.trace['narrative'][slot]['reason'] == reason


def test_invented_ratio_is_not_treated_as_a_grounded_count():
    options = [Candidate('keep')]
    baseline = {**BASELINE, 'metrics': {'match_rate': {'numerator': 8, 'denominator': 11, 'unit': 'fraction'}}}
    llm = ScriptedLLM({'prevention': [submit(decision='keep', rationale_vi='Có 9/11 đơn khớp.')]})
    selected, rationale, result = choose(InMemoryZoneStore(), 'shop', load_prompt('prevention', PROMPT_VERSION),
                                         options, [baseline], None, 'input', 'policy', llm, 'live', **SCOPE)
    assert selected is None and not rationale and result.source == 'fallback'
    assert result.trace['narrative']['rationale_vi']['reason'] == 'ungrounded_number'
