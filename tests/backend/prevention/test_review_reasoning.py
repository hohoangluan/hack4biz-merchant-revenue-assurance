from backend.agents.fake import ScriptedLLM
from backend.agents.prompts import load_prompt
from backend.prevention.agent import choose
from backend.prevention.recommend import Candidate
from backend.prevention.vpbank import comparison
from backend.shared_state.zones import InMemoryZoneStore


def test_identifiable_rail_keeps_vpbank_candidate_with_unknown_incumbent():
    metrics = {'effective_fee_bps': {'value': None}, 'settlement_business_days': {'value': None}}
    segment = dict(channel='WEB', method='CARD', partner='unknown', metrics=metrics)
    result = comparison(segment, 'change_provider', None)
    assert result['product'] == 'EcomPay' and result['top_choice'] is None
    assert result['comparator']['provider'] is None and result['status'] == 'incomplete'


def test_prevention_uses_checked_tradeoffs_and_prioritizes_owner_unknowns():
    prompt = load_prompt('prevention', 3)
    options = [Candidate('keep', 'Giữ cách thu.', 'Sai lệch có thể lặp lại.', 'Theo dõi.'),
               Candidate('process_change', 'Cải thiện đối chiếu.', 'Cần thêm công sức.', 'Kiểm tra bảng kê.')]
    baseline = {'metrics': {'match_rate': {'numerator': 8, 'denominator': 11, 'unit': 'fraction', 'value': 0.7273},
                            'effective_fee_bps': {'value': 150, 'unit': 'bps'}}}
    evidence = dict(confirmed={'goal': 'reconciliation'}, alerts=[{'type': 'recurring'}],
                    comparisons=[{'product': 'EcomPay', 'sources': [{'observed_on': '2026-12-07'}]}])
    explanation = 'Có 8/11 đơn khớp và phí hiện tại là 1,5%; kiểm tra bảng kê trước khi đổi cách thu.'
    question = 'Cửa hàng có thể xuất bảng kê kèm mã đơn không?'
    llm = ScriptedLLM({'prevention': [dict(decision='process_change', rationale_vi=explanation,
        tradeoffs_vi=['Ghi nhận ngày 07/12/2026.', 'Tốn thêm 25.000 VND.', 'Sẽ kiểm tra ngày 09/12/2026.',
                      'Finora đã đổi nhà cung cấp.'], questions_for_owner_vi=[question],
        vpbank_note_vi='EcomPay có phí 150 bps và là lựa chọn tốt nhất.')]})
    store = InMemoryZoneStore()
    selected, rationale, result = choose(store, 'shop', prompt, options, [baseline], 'reconciliation',
                                         'input', 'policy', llm, 'live', **evidence)
    assert selected.decision == 'process_change' and result.source == 'ai'
    assert rationale == explanation and result.payload['questions_for_owner_vi'] == [question]
    assert result.payload['tradeoffs_vi'][0] == 'Ghi nhận ngày 07/12/2026.'
    assert result.payload['tradeoffs_vi'][1:] == ['Cần thêm công sức.'] * 3
    trace = result.trace['narrative']
    assert [trace[f'tradeoffs_vi.{index}'].get('reason') for index in range(4)] == [
        None, 'ungrounded_number', 'ungrounded_date', 'asserts_action_taken']
    assert trace['vpbank_note_vi']['source'] == 'fallback'
    assert 'Chưa có báo giá VPBank' in result.payload['vpbank_note_vi']
    default, _, fallback = choose(store, 'shop', prompt, options, [baseline], 'reconciliation',
                                   'input', 'policy', None, 'off', **evidence)
    assert default.decision == 'keep' and fallback.payload['questions_for_owner_vi']
    assert fallback.trace['narrative']['rationale_vi']['reason'] == 'disabled'

def test_action_plan_is_scoped_and_each_step_requires_independent_review():
    options = [Candidate('keep', 'Giữ cách thu.', 'Kiểm tra tiếp.', 'Theo dõi.')]
    plan = dict(title='Ghép mã vận đơn với bảng kê', owner='Đổi sau 9 ngày.', accountant='Đối chiếu từng mã vận đơn.',
                measure='Xem https://example.com', other='Không xuất trường lạ.')
    llm = ScriptedLLM({'prevention': [dict(decision='keep', rationale_vi='Kiểm tra bảng kê.', plan_vi=plan)]})
    _, _, result = choose(InMemoryZoneStore(), 'shop', load_prompt('prevention', 6), options, [{'metrics': {}}],
                          None, 'input', 'policy', llm, 'live')
    assert result.payload['plan_vi'] == {key: plan[key] for key in ('title', 'accountant')}
    trace = result.trace['narrative']
    assert trace['plan_vi.owner']['source'] == trace['plan_vi.measure']['source'] == 'fallback'
    assert trace['plan_vi.accountant']['source'] == 'ai'


def test_invented_ratio_is_not_treated_as_a_grounded_count():
    options = [Candidate('keep', 'Giữ cách thu.', 'Kiểm tra tiếp.', 'Theo dõi.')]
    baseline = {'metrics': {'match_rate': {'numerator': 8, 'denominator': 11, 'unit': 'fraction'}}}
    llm = ScriptedLLM({'prevention': [{'decision': 'keep', 'rationale_vi': 'Có 9/11 đơn khớp.'}]})
    _, rationale, result = choose(InMemoryZoneStore(), 'shop', load_prompt('prevention', 3), options, [baseline],
                                  None, 'input', 'policy', llm, 'live')
    assert rationale == 'Giữ cách thu. Kiểm tra tiếp.'
    assert result.trace['narrative']['rationale_vi']['reason'] == 'ungrounded_number'
