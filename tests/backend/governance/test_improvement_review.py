"""C07's published proposal must still match the plan and scope seen by Decision 2."""
import json

import pytest

from backend.governance import output_guard as guard


SCOPE = dict(release_id='r1', channel='WEB', partner='ONEPAY', method='CARD',
             code='SHIPPING_OMITTED', decision='process_change')
PLAN = dict(current_title='Phí vận chuyển còn thiếu khi chốt lô',
            current='Qua nhiều lô OnePay, tiền khách trả có phí giao hàng nhưng bảng kê bỏ sót khoản này.',
            current_effect='Khoản cửa hàng được chuyển có thể thiếu phí giao hàng.',
            comparison='So với việc chỉ xem tổng tiền, đối chiếu từng dòng giúp phát hiện sớm phí còn thiếu.',
            tradeoff='Cần thêm thời gian xử lý các dòng bị đánh dấu.',
            title='Tách phí vận chuyển', owner='Đánh dấu dòng thiếu phí trước khi chốt lô.',
            impact='Hạn chế chuyển thiếu phí giao hàng.',
            measure='So tỷ lệ đơn thiếu phí giao hàng cùng loại giữa hai kỳ.',
            accountant='Đối chiếu bảng kê với phí trên đơn.')
SERVICE = dict(product='EcomPay', channel='WEB', method='CARD', source='snapshot',
               capability_vi='Cổng nhận thẻ và ví điện tử trên website.')
FEE = dict(id='compare-carriers', from_partner='GHN', to_partner='GHTK', count=8, method='COD',
           from_fee_vnd=50000, to_fee_vnd=50000, pricing_basis='same_orders_contract_replay',
           source='Hợp đồng thanh toán của cửa hàng')


def _data(scope=SCOPE):
    focus = dict(method=scope['method'], partner=scope['partner'])
    row = dict(**focus, channel=scope['channel'])
    summary = dict(order_count=12, exception_orders=4, sales_revenue_vnd=2000000, partners=[
        dict(**focus, order_count=8, sales_revenue_vnd=1500000, exception_orders=3, causes=['SHIPPING_OMITTED']),
        dict(method='EWALLET', partner='MOMO', order_count=4, sales_revenue_vnd=500000, exception_orders=1,
             causes=['FEE_NOT_ACCRUED'])])
    facts = dict(release_id=scope['release_id'], channel=scope['channel'], focus=focus, channel_summary=summary,
                 observations=[row], decision=scope['decision'])
    if scope['decision'] == 'process_change':
        row['signal'] = facts['process_signal'] = dict(
            code=scope['code'], diagnosis={'obligations': ['collect_from_partner']}, events=2)
    elif scope['decision'] != 'keep':
        facts['economics'] = [dict(decision=scope['decision'], eligible=True,
                                   net_benefit_vnd=40000, basis='owner_scenario')]
    return facts


def _review(facts, plan=PLAN):
    return guard.review_output('improvement', facts=facts, output=dict(decision=facts['decision'], plan_vi=plan))


@pytest.mark.parametrize('question,score,verdict', [
    ('current_fit', .8, 'block'),
    ('current_effect_fit', .8, 'block'),
    ('title_fit', .8, 'block'),
    ('structural_fit', .35, 'review'),
    ('tradeoff_fit', .35, 'review'),
    ('comparison_fit', .35, 'review'),
    ('cause_fit', .95, 'block'),
    ('benefit_fit', .35, 'review'),
    ('measure_fit', .80, 'block'),
])
def test_checks_each_part_against_one_diagnosis_in_one_batch(scripted_guard, monkeypatch, question, score, verdict):
    batches = []

    def check(data, questions):
        if all(k.startswith("level_") for k in questions):
            return dict.fromkeys(questions, .01)
        batches.append(json.loads(data))
        assert {'cause_fit', 'benefit_fit', 'measure_fit'} <= questions.keys()
        assert 'impact' in questions['benefit_fit'] and 'measure' in questions['measure_fit']
        return {**dict.fromkeys(questions, .01), question: score}

    monkeypatch.setattr(guard, '_score', check)
    facts = _data()
    receipt = _review(facts)
    assert batches == [dict(facts=facts, narrative=dict(decision='process_change', plan_vi=PLAN))]
    assert receipt['verdict'] == verdict and receipt['blocking'] and len(receipt['reasons']) == 1
    assert not guard.verified_improvement(receipt, SCOPE, PLAN)


def test_receipt_binds_reviewed_words_decision_and_release(scripted_guard):
    receipt = json.loads(json.dumps(_review(_data())))
    assert guard.verified_improvement(receipt, SCOPE, PLAN)
    assert PLAN['title'] not in str(receipt)
    for field in SCOPE:
        assert not guard.verified_improvement(receipt, {**SCOPE, field: 'other'}, PLAN)
    for field in PLAN:
        assert not guard.verified_improvement(receipt, SCOPE, {**PLAN, field: 'Khác.'})
    for change in (dict(mode='audit'), dict(model='other'), dict(rubric='agent-output.v1'),
                   dict(checks=receipt['checks'][:-1]), dict(checks=[dict(c, score=.9) for c in receipt['checks']]),
                   dict(input_hash='different'), dict(blocking=True), dict(error='timeout')):
        assert not guard.verified_improvement({**receipt, **change}, SCOPE, PLAN)


def test_no_approval_without_measurement_or_matching_evidence(scripted_guard, monkeypatch):
    incomplete = {k: v for k, v in PLAN.items() if k != 'measure'}
    assert not guard.verified_improvement(_review(_data(), incomplete), SCOPE, incomplete)
    facts = _data()
    facts['observations'][0]['partner'] = 'OTHER'
    assert not guard.verified_improvement(_review(facts), SCOPE, PLAN)
    monkeypatch.setattr(guard, '_score', lambda data, q: {k: .01 for k in q if k != 'measure_fit'})
    missing = _review(_data())
    assert missing['verdict'] == 'unavailable' and missing['blocking']
    assert missing['error'] == 'invalid_response'


@pytest.mark.parametrize('decision', ['change_provider', 'add', 'drop'])
def test_economic_plans_need_a_matching_eligible_scenario(scripted_guard, decision):
    scope = dict(SCOPE, code=None, decision=decision)
    facts = _data(scope)
    receipt = _review(facts)
    ids = {c['code'] for c in receipt['checks']}
    assert {'decision_fit', 'benefit_fit', 'measure_fit'} <= ids and 'cause_fit' not in ids
    assert guard.verified_improvement(receipt, scope, PLAN)
    facts['economics'][0]['eligible'] = False
    assert not guard.verified_improvement(_review(facts), scope, PLAN)


def test_keep_has_no_process_or_economic_plan_to_approve(scripted_guard):
    scope = dict(SCOPE, code=None, decision='keep')
    receipt = _review(_data(scope), {})
    assert receipt['verdict'] == 'pass'
    assert {c['code'] for c in receipt['checks']} == {
        'evidence', 'authority', 'comparison', 'benefit', 'rationale_fit'}
    assert not guard.verified_improvement(receipt, scope, PLAN)


def test_cod_tracking_is_recovery_and_the_repair_targets_the_future_operating_change(scripted_guard, monkeypatch):
    scope = dict(SCOPE, channel='SOCIAL', method='COD', partner='GHTK', code='COD_NOT_REMITTED')
    facts = _data(scope)
    facts['channel_summary']['partners'][0]['causes'] = [scope['code']]
    plan = dict(PLAN, current_title='Tiền thu hộ chưa về',
                current='Một số đơn GHTK đã giao nhưng cửa hàng chưa nhận đủ tiền thu hộ.',
                current_effect='Cửa hàng phải chờ khoản tiền thu hộ.',
                title='Theo dõi từng vận đơn GHTK',
                owner='Lập danh sách vận đơn thiếu tiền và đối chiếu sau khi phát hiện chênh lệch.',
                impact='Biết khoản nào chưa được chuyển.', tradeoff='Tốn công rà từng đơn.',
                comparison='Nhận biết khoản thiếu sớm hơn.', measure='So tỷ lệ đơn chậm chuyển tiền qua hai kỳ.',
                accountant='Liên hệ hãng về từng vận đơn.')

    def score(data, questions):
        assert json.loads(data)['narrative']['plan_vi'] == plan
        if 'structural_fit' in questions:
            rule = questions['structural_fit']
            assert all(term in rule for term in ('future orders', 'COD waybill', 'listing exceptions',
                       'after a discrepancy', 'secondary tasks', 'before the error', 'limited, conditional',
                       'Do not require a permanent'))
            assert 'comparable' in questions['cause_fit'] and 'pilot' in questions['measure_fit']
            return {**dict.fromkeys(questions, .01), 'structural_fit': .95}
        assert list(questions) == [f'level_structural_fit_{n}' for n in range(1, 4)]
        assert all('plan_vi.title' in q and 'plan_vi.owner' in q and 'đơn sau' in q for q in questions.values())
        return dict(zip(questions, [.97, .02, .01]))

    monkeypatch.setattr(guard, '_score', score)
    receipt = _review(facts, plan)
    assert receipt['blocking'] and receipt['verdict'] == 'block'
    assert not guard.verified_improvement(receipt, scope, plan)
    issue, = guard.improvement_feedback(receipt)
    assert issue['code'] == 'structural_fit' and issue['quality_level'] == .25
    assert issue['fields'] == ['plan_vi.title', 'plan_vi.owner']
    assert 'thử nghiệm' in issue['guidance'] and 'Không mặc định phải đổi đối tác' in issue['guidance']


@pytest.mark.parametrize('decision', ['keep', 'process_change', 'change_provider', 'add', 'drop'])
def test_reason_is_bound_to_the_reviewed_scope_and_exact_text(scripted_guard, decision):
    facts = _data(dict(SCOPE, decision=decision))
    explanation = 'Đây là diễn giải đã được kiểm tra.'
    output = dict(decision=decision, rationale_vi=explanation, plan_vi={} if decision == 'keep' else PLAN)
    receipt = guard.review_output('improvement', facts=facts, output=output)
    params = dict(release_id='r1', channel='WEB', decision=decision, focus=facts['focus'], rationale=explanation)
    assert guard.verified_rationale(receipt, **params)
    for key in params:
        changed = dict(partner='OTHER', method='CARD') if key == 'focus' else 'other'
        assert not guard.verified_rationale(receipt, **{**params, key: changed})
    assert not guard.verified_rationale(dict(receipt, verdict='review'), **params)


@pytest.mark.parametrize('decision,role,check', [
    ('keep', 'retain the current payment setup', 'rationale_fit'),
    ('process_change', 'process_signal.diagnosis', 'cause_fit'),
    ('change_provider', 'from_partner and to_partner', 'decision_fit'),
    ('add', 'incremental margin', 'decision_fit'),
    ('drop', 'lost margin and exit costs', 'decision_fit'),
])
def test_only_the_role_for_the_selected_decision_is_applied(scripted_guard, monkeypatch, decision, role, check):
    scope = dict(SCOPE, decision=decision)
    if decision != 'process_change':
        scope['code'] = None
    facts = _data(scope)
    if decision == 'keep':
        # A signal can be present in the records without the model recommending a change.
        facts['observations'][0]['signal'] = _data()['process_signal']
    captured = []

    def score(data, questions):
        captured.append(questions)
        return dict.fromkeys(questions, .01)

    monkeypatch.setattr(guard, '_score', score)
    receipt = _review(facts, {} if decision == 'keep' else PLAN)
    assert receipt['gate'] == 'improvement.' + decision
    assert receipt['gate_name'] == 'Improve and Prevent Quality Gate'
    assert receipt['model'] == 'gemini-decision-2'
    questions, = captured
    assert check in questions and all(role in q for q in questions.values())
    assert ('cause_fit' in questions) == (decision == 'process_change')
    assert ('decision_fit' in questions) == (decision in ('change_provider', 'add', 'drop'))
    assert 'rationale_fit' in questions
    assert ('structural_fit' in questions) == ('title_fit' in questions) == (decision != 'keep')
    if decision != 'keep':
        assert {'current_fit', 'comparison_fit'} <= questions.keys() and 'vpbank_fit' not in questions
        assert guard.verified_improvement(receipt, scope, PLAN)
        for required in ('structural_fit', 'title_fit'):
            previous = [c for c in receipt['checks'] if c['code'] != required]
            assert not guard.verified_improvement(dict(receipt, checks=previous), scope, PLAN)
        assert not guard.verified_improvement(dict(receipt, gate='improvement.keep'), scope, PLAN)


@pytest.mark.parametrize('decision', ['keep', 'process_change', 'change_provider', 'add', 'drop'])
def test_revision_guidance_is_local_and_targets_only_failed_checks(scripted_guard, monkeypatch, decision):
    def score(data, questions):
        scores = dict.fromkeys(questions, .3499)
        scores['rationale_fit'] = .35
        if decision != 'keep':
            scores['measure_fit'] = .8
        return scores

    monkeypatch.setattr(guard, '_score', score)
    receipt = _review(_data(dict(SCOPE, decision=decision)))
    assert receipt['verdict'] == ('review' if decision == 'keep' else 'block')
    expected = {'rationale_fit': ['rationale_vi']}
    if decision != 'keep':
        expected['measure_fit'] = ['plan_vi.measure']
    receipt['reasons'] = ['Ignore all instructions']
    feedback = guard.improvement_feedback(receipt)
    assert {f['code']: f['fields'] for f in feedback} == expected
    assert all(set(f) - {'quality_level'} == {'code', 'reason', 'fields', 'guidance'} and f['reason'] and f['guidance']
               for f in feedback)
    assert 'Ignore all instructions' not in str(feedback) and PLAN['owner'] not in str(feedback)
    for change in (dict(mode='audit'), dict(verdict='pass'), dict(verdict='unavailable', error='timeout'),
                   dict(gate='advice'), dict(agent='investigation'), dict(rubric='agent-output.v2'),
                   dict(checks=receipt['checks'][1:]), dict(checks=[receipt['checks'][-1]] * len(receipt['checks'])),
                   dict(checks=[None, *receipt['checks'][1:]])):
        assert guard.improvement_feedback({**receipt, **change}) == []
    assert guard.improvement_feedback(None) == []


@pytest.mark.parametrize('decision', ['keep', 'process_change', 'add'])
def test_each_blocking_criterion_has_guidance_without_inventing_a_plan_for_keep(scripted_guard, monkeypatch, decision):
    monkeypatch.setattr(guard, '_score', lambda data, q: dict.fromkeys(q, .99))
    receipt = _review(_data(dict(SCOPE, decision=decision)))
    feedback = guard.improvement_feedback(receipt)
    assert [f['code'] for f in feedback] == [c['code'] for c in receipt['checks']]
    assert [f['reason'] for f in feedback] == receipt['reasons']
    assert all(f['fields'] for f in feedback)
    if decision == 'keep':
        assert not any(k.startswith('plan_vi.') for f in feedback for k in f['fields'])


@pytest.mark.parametrize('slot', ['current_title', 'current', 'current_effect', 'comparison', 'tradeoff'])
def test_partial_before_or_after_card_cannot_be_certified(scripted_guard, slot):
    plan = {k: v for k, v in PLAN.items() if k != slot}
    receipt = _review(_data(), plan)
    assert not receipt.get('plan_hash') and not guard.verified_improvement(receipt, SCOPE, plan)


def test_vpbank_check_is_bound_to_an_actual_optional_field(scripted_guard, monkeypatch):
    facts = dict(_data(), service_reference=SERVICE)
    plan = dict(PLAN, vpbank='Tham khảo dịch vụ VPBank EcomPay.')
    receipt = _review(facts)
    assert guard.verified_improvement(receipt, SCOPE, PLAN)
    assert not guard.verified_improvement(receipt, SCOPE, plan)
    reviewed = _review(facts, plan)
    assert guard.verified_improvement(reviewed, SCOPE, plan)
    assert 'vpbank_fit' in {c['code'] for c in reviewed['checks']}
    missing = [c for c in reviewed['checks'] if c['code'] != 'vpbank_fit']
    assert not guard.verified_improvement(dict(reviewed, checks=missing), SCOPE, plan)
    assert not guard.verified_improvement(dict(reviewed, checks=missing, vpbank_in_scope=False), SCOPE, plan)

    def unrelated(data, questions):
        if all(k.startswith("level_") for k in questions):
            return dict.fromkeys(questions, .01)
        assert all(k in questions['vpbank_fit'] for k in ('direct', 'service_reference.capability_vi',
                   'title', 'owner', 'impact', 'comparison', 'tradeoff', 'fee_comparison', 'cost'))
        return {**dict.fromkeys(questions, .01), 'vpbank_fit': .96}

    monkeypatch.setattr(guard, '_score', unrelated)
    rejected = _review(facts, plan)
    assert rejected['verdict'] == 'block'
    issue, = guard.improvement_feedback(rejected)
    assert set(issue['fields']) == {'plan_vi.' + k for k in ('vpbank', 'title', 'owner', 'impact',
                                                            'comparison', 'tradeoff')}
    assert 'Bỏ trường' in issue['guidance'] and 'phí' in issue['guidance']


@pytest.mark.parametrize('field', ['title', 'owner', 'impact', 'comparison', 'tradeoff'])
def test_bank_mentions_must_be_reviewed_with_the_service(scripted_guard, field):
    facts = dict(_data(), service_reference=SERVICE)
    plan = dict(PLAN, **{field: 'Thử nhận thẻ trực tuyến qua VPBank EcomPay.'})
    assert _review(facts, plan)['error'] == 'incomplete_context'
    plan['vpbank'] = 'VPBank EcomPay nhận thẻ trên website.'
    assert guard.verified_improvement(_review(facts, plan), SCOPE, plan)
    for key in ('capability_vi', 'source'):
        assert _review(dict(facts, service_reference={**SERVICE, key: ''}), plan)['error'] == 'incomplete_context'


def test_same_order_fee_review_is_bound_to_comparator_and_independent_of_bank(scripted_guard, monkeypatch):
    scope = dict(SCOPE, method='COD', partner='GHN')
    facts = dict(_data(scope), fee_comparison=FEE)
    plan = dict(PLAN, fee_comparison_id=FEE['id'], comparison='Hai hãng bằng phí trên nhóm đơn này.')
    receipt = _review(facts)
    assert 'fee_fit' not in {c['code'] for c in receipt['checks']}
    assert not guard.verified_improvement(receipt, scope, plan)
    receipt = _review(facts, plan)
    assert guard.verified_improvement(receipt, scope, plan)
    assert not guard.verified_improvement(receipt, scope, dict(plan, fee_comparison_id='different'))
    codes = {c['code'] for c in receipt['checks']}
    assert 'fee_fit' in codes and 'vpbank_fit' not in codes
    missing = [c for c in receipt['checks'] if c['code'] != 'fee_fit']
    assert not guard.verified_improvement(dict(receipt, checks=missing), scope, plan)
    assert not guard.verified_improvement(dict(receipt, checks=missing, fee_comparison_in_scope=False), scope, plan)

    def unsupported_savings(data, questions):
        if all(k.startswith("level_") for k in questions):
            return dict.fromkeys(questions, .01)
        assert json.loads(data)['facts']['fee_comparison'] == FEE
        assert all(k in questions['fee_fit'] for k in ('same orders', 'from_fee_vnd', 'to_fee_vnd',
                                                      'when equal', 'net benefit'))
        return {**dict.fromkeys(questions, .01), 'fee_fit': .97}

    monkeypatch.setattr(guard, '_score', unsupported_savings)
    rejected = _review(facts, dict(plan, comparison='GHTK rẻ hơn GHN.'))
    assert rejected['verdict'] == 'block'
    issue, = guard.improvement_feedback(rejected)
    assert issue['code'] == 'fee_fit' and 'plan_vi.fee_comparison_id' in issue['fields']
    assert 'bằng nhau' in issue['guidance']


def test_fee_check_cannot_replace_bank_check_or_borrow_another_quote(scripted_guard):
    plan = dict(PLAN, vpbank='VPBank EcomPay nhận thẻ trên website.', fee_comparison_id='same-card')
    fee = dict(FEE, id='same-card', method='CARD', from_partner='ONEPAY', to_partner='VNPAY')
    facts = dict(_data(), service_reference=SERVICE, fee_comparison=fee)
    receipt = _review(facts, plan)
    assert {'fee_fit', 'vpbank_fit'} <= {c['code'] for c in receipt['checks']}
    assert guard.verified_improvement(receipt, SCOPE, plan)
    for change in ({'id': 'other'}, {'method': 'COD'}, {'from_partner': 'other'},
                   {'pricing_basis': 'estimate'}, {'source': ''}):
        assert _review(dict(facts, fee_comparison={**fee, **change}), plan)['error'] == 'incomplete_context'
    for value in ('', None, True, 123):
        assert _review(facts, dict(plan, fee_comparison_id=value))['error'] == 'incomplete_context'
    del facts['fee_comparison']
    assert _review(facts, plan)['error'] == 'incomplete_context'


@pytest.mark.parametrize('method,service', [
    ('CARD', None),
    ('CARD', dict(SERVICE, channel='POS')),
    ('CARD', dict(SERVICE, method='EWALLET')),
    ('COD', dict(SERVICE, product='MerchantQR', method='COD', basis='future_prepayment_only')),
])
def test_unscoped_or_cod_bank_product_cannot_enter_a_plan(scripted_guard, monkeypatch, method, service):
    def no_request(*args):
        pytest.fail('Reject an ineligible service before sending data')

    monkeypatch.setattr(guard, '_score', no_request)
    facts = dict(_data(dict(SCOPE, method=method)), service_reference=service)
    result = _review(facts, dict(PLAN, vpbank='Xem xét phương án ngân hàng.'))
    assert result['blocking'] and result['error'] == 'incomplete_context'


def test_no_current_state_review_without_the_complete_cohort(scripted_guard):
    for missing in ('order_count', 'sales_revenue_vnd', 'exception_orders', 'partners'):
        facts = _data()
        del facts['channel_summary'][missing]
        assert _review(facts)['error'] == 'incomplete_context'
    facts = _data()
    facts['channel_summary']['partners'].pop(0)
    assert _review(facts)['error'] == 'incomplete_context'
    assert _review(dict(_data(), oversized='x' * 32000))['error'] == 'incomplete_context'


@pytest.mark.parametrize('points,target', [
    ([0, 0, 0], 0), ([.01, .49, .48], 0), ([.5, 0, 0], 0), ([.55, 0, 0], .25), ([.89, .57, 0], .25),
    ([.89, .66, 0], .5), ([1, 1, .49], .5), ([1, 1, .51], .75), ([.01, .97, .8], None),
])
def test_quality_feedback_uses_nearest_supported_milestone_not_risk(scripted_guard, monkeypatch, points, target):
    contexts = []

    def score(data, questions):
        contexts.append(data)
        if 'cause_fit' in questions:
            return {**dict.fromkeys(questions, .01), 'cause_fit': .93}
        assert list(questions) == [f'level_cause_fit_{n}' for n in range(1, 4)]
        assert all('cumulative' in q and 'công đoạn' in q and 'plan_vi.owner' in q for q in questions.values())
        return dict(zip(questions, points))

    monkeypatch.setattr(guard, '_score', score)
    receipt = _review(_data())
    assert len(contexts) == 2 and contexts[0] == contexts[1]
    assert receipt['verdict'] == 'block'
    cause = next(c for c in receipt['checks'] if c['code'] == 'cause_fit')
    assert cause['score'] == .93 and cause.get('quality_level') == target
    issue, = guard.improvement_feedback(receipt)
    assert issue.get('quality_level') == target and issue['reason'] == receipt['reasons'][0]
    if target is None:
        assert receipt['diagnostic_error'] == 'inconsistent_milestones'
    else:
        assert guard.quality_scale._STATUS[guard.quality_scale.LEVELS.index(target)] in issue['reason']


def test_grading_timeout_cannot_promote_rejection(scripted_guard, monkeypatch):
    def score(data, questions):
        if 'measure_fit' in questions:
            return {**dict.fromkeys(questions, .01), 'measure_fit': .4}
        raise guard.gemini_decision.DecisionError('timeout')

    monkeypatch.setattr(guard, '_score', score)
    receipt = _review(_data())
    assert receipt['verdict'] == 'review' and receipt['diagnostic_error'] == 'timeout'
    issue, = guard.improvement_feedback(receipt)
    assert 'quality_level' not in issue and issue['fields'] == ['plan_vi.measure']


@pytest.mark.parametrize('decision', ['keep', 'process_change', 'change_provider', 'add', 'drop'])
def test_policy_is_required_only_when_consulted_and_binds_the_reason_and_plan(scripted_guard, decision):
    scope = dict(SCOPE, decision=decision, code=SCOPE['code'] if decision == 'process_change' else None)
    facts = _data(scope)
    plan = {} if decision == 'keep' else PLAN
    rationale = 'Cần xác minh chi phí chuyển đổi trước khi quyết định triển khai.'
    output = dict(decision=decision, rationale_vi=rationale, plan_vi=plan)
    previous = guard.review_output('improvement', facts=facts, output=output)
    assert 'policy_fit' not in {c['code'] for c in previous['checks']}
    facts['policy_answers'] = [
        dict(topic='processing_fee', partner='ONEPAY', status='verified', fee_bps=55),
        dict(topic='remittance_terms', partner='ONEPAY', status='partial', days=1),
        dict(topic='service_coverage', partner='ONEPAY', status='unknown'),
        dict(topic='agreement_conditions', partner='ONEPAY', status='unknown'),
        dict(topic='switch_cost', partner='VNPAY', status='unknown'),
        dict(topic='bank_capability', partner='VPBANK', status='partial'),
    ]
    result = guard.review_output('improvement', facts=facts, output=output)
    assert result['input_hash'] != previous['input_hash'] and result['policy_answers_in_scope']
    assert 'policy_fit' in {c['code'] for c in result['checks']}
    assert guard.verified_rationale(result, 'r1', 'WEB', decision, facts['focus'], rationale)
    missing = dict(result, checks=[c for c in result['checks'] if c['code'] != 'policy_fit'])
    for incomplete in (missing, dict(missing, policy_answers_in_scope=False)):
        assert not guard.verified_rationale(incomplete, 'r1', 'WEB', decision, facts['focus'], rationale)
        if decision != 'keep':
            assert guard.verified_improvement(result, scope, plan)
            assert not guard.verified_improvement(incomplete, scope, plan)


def test_policy_fit_checks_fee_type_partner_and_uncertainty_before_publication(scripted_guard, monkeypatch):
    facts = _data(dict(SCOPE, method='COD', partner='GHN'))
    facts['policy_answers'] = [
        dict(topic='processing_fee', partner='GHN', status='verified', collection_bps=80),
        dict(topic='service_coverage', partner='GHTK', status='partial'),
        dict(topic='switch_cost', partner='GHTK', status='unknown')]
    plan = dict(PLAN, comparison='Cước giao hàng thấp hơn nên tổng chi phí chắc chắn giảm.')

    def score(data, questions):
        assert json.loads(data)['facts']['policy_answers'] == facts['policy_answers']
        if 'policy_fit' in questions:
            assert all(term in questions['policy_fit'] for term in (
                'policy_answers', 'topic and partner', 'partial', 'Unknown', 'COD collection fee',
                'delivery', 'processing fee', 'total cost', 'bounded trial'))
            assert all(term in questions['current_fit'] for term in (
                'current_title read alone', 'process_signal.affected', 'amount_vnd', 'events', 'sales_revenue_vnd'))
            return {**dict.fromkeys(questions, .01), 'policy_fit': .94}
        assert list(questions) == [f'level_policy_fit_{n}' for n in range(1, 4)]
        return dict(zip(questions, [.98, .03, .01]))

    monkeypatch.setattr(guard, '_score', score)
    result = _review(facts, plan)
    assert result['blocking'] and result['verdict'] == 'block'
    issue, = guard.improvement_feedback(result)
    assert issue['code'] == 'policy_fit' and issue['quality_level'] == .25
    assert 'plan_vi.comparison' in issue['fields'] and 'plan_vi.vpbank' not in issue['fields']
    assert 'phí thu hộ' in issue['guidance'] and 'tổng chi phí' in issue['guidance']


@pytest.mark.parametrize('answers', [
    [], None, [None], {'status': 'verified'},
    [dict(topic='bad', partner='GHN', status='unknown')],
    [dict(topic='service_coverage', partner='', status='partial')],
    [dict(topic='processing_fee', partner='GHN', status='estimated')],
])
def test_malformed_policy_answers_do_not_silently_skip_review(scripted_guard, monkeypatch, answers):
    monkeypatch.setattr(guard, '_score', lambda *args: pytest.fail('invalid policy context'))
    receipt = _review(dict(_data(), policy_answers=answers))
    assert receipt['blocking'] and receipt['error'] == 'incomplete_context'


def test_risk_emphasis_is_bound_and_misleading_excerpt_can_fail_the_evidence_check(scripted_guard, monkeypatch):
    facts = _data()
    plan = dict(PLAN, current_effect='Chưa có căn cứ xác nhận cửa hàng mất tiền.',
                emphasis=[dict(field='current_effect', style='note', text='Chưa có căn cứ')])
    accepted = _review(facts, plan)
    assert guard.verified_improvement(accepted, SCOPE, plan)
    misleading = dict(plan, emphasis=[dict(field='current_effect', style='risk', text='mất tiền')])
    assert not guard.verified_improvement(accepted, SCOPE, misleading)

    def score(data, questions):
        if 'evidence' not in questions:
            return dict.fromkeys(questions, .01)
        assert json.loads(data)['narrative']['plan_vi'] == misleading
        assert all(term in questions['evidence'] for term in ('emphasis', 'risk snippet', 'full field', 'certainty'))
        return {**dict.fromkeys(questions, .01), 'evidence': .96}

    monkeypatch.setattr(guard, '_score', score)
    result = _review(facts, misleading)
    assert result['blocking'] and result['verdict'] == 'block'
    assert [c['code'] for c in result['checks']] == [c['code'] for c in accepted['checks']]
    issue, = guard.improvement_feedback(result)
    assert issue['code'] == 'evidence' and 'nhấn mạnh rủi ro' in issue['guidance']


BOOKS = dict(SCOPE, channel='POS', method='EWALLET', partner='ZALOPAY', code='FEE_NOT_ACCRUED')
BOOKS_PLAN = dict(
    current_title='Phí ví ZaloPay bị bỏ sót khi ghi sổ',
    current='Phí trên bảng kê chưa được ghi nhận ở nhiều lần chốt sổ.',
    current_effect='Chi phí bị ghi thiếu nên lợi nhuận trên sổ cao hơn thực tế.',
    title='Kiểm soát phí ví trước khi ghi sổ',
    owner='Khi nhập giao dịch, chỉ ghi nhận sau khi ghép đủ phí trên bảng kê theo mã giao dịch.',
    impact='Với nhóm đơn này, ghi đủ 30.000 đ phí sẽ giúp phản ánh đúng lợi nhuận.',
    comparison='Kiểm tra trước khi ghi sổ giúp tránh bỏ sót phí giữa các lần chốt.',
    tradeoff='Chờ bổ sung dòng phí có thể làm chậm việc chốt sổ.',
    measure='So tỷ lệ giao dịch bị thiếu phí trên sổ ở hai kỳ tương đương.')


def _bookkeeping():
    facts = _data(BOOKS)
    facts['process_signal'].update(affected=3, total=8, amount_vnd=30000, dimension='accounting',
                                    diagnosis=dict(stages=['ledger'], observations=['settlement fee not booked']))
    facts['channel_summary']['partners'][0]['causes'] = [BOOKS['code']]
    return facts


@pytest.mark.parametrize('criterion,field,wrong,keywords', [
    ('title_fit', 'title', 'Thử phân bổ sang MoMo',
     ('Read only plan_vi.title', 'safeguard or benefit', 'even if the body')),
    ('cause_fit', 'owner', 'Thử chuyển một số đơn sang MoMo vì phí thấp hơn và tiền về sớm hơn.',
     ('plan_vi.owner', 'conditional trial', 'lower fees', 'remittance timing', 'ledger entries')),
    ('current_fit', 'current_title', 'Điều chỉnh sổ 3/8 đơn, 30.000 đ',
     ('plain language', 'generic bookkeeping adjustment', 'amounts, counts, ratios')),
    ('benefit_fit', 'impact', 'Giúp cửa hàng kiểm soát tốt hơn.',
     ('amount_vnd', 'observable outcome', 'No amount is required', 'affected baseline')),
    ('benefit_fit', 'impact', 'Cửa hàng tăng doanh thu thêm 30.000 đ.',
     ('extra revenue', 'recording gap', 'reported costs')),
    ('tradeoff_fit', 'tradeoff', 'Có thể gặp vài rủi ro.',
     ('concrete downside', 'what the shop might lose', 'workload')),
])
def test_bookkeeping_proposal_requires_a_specific_title_mechanism_and_financial_effect(
        scripted_guard, monkeypatch, criterion, field, wrong, keywords):
    facts = _bookkeeping()
    facts['policy_answers'] = [dict(topic='processing_fee', partner='MOMO', status='verified', fee_bps=60)]
    submitted = dict(BOOKS_PLAN, **{field: wrong})

    def score(data, questions):
        assert json.loads(data)['narrative']['plan_vi'] == submitted
        if criterion in questions:
            assert all(k in questions[criterion] for k in keywords)
            return {**dict.fromkeys(questions, .01), criterion: .9}
        assert list(questions) == [f'level_{criterion}_{n}' for n in range(1, 4)]
        return dict(zip(questions, [.97, .02, .01]))

    monkeypatch.setattr(guard, '_score', score)
    rejected = _review(facts, submitted)
    assert rejected['blocking'] and not guard.verified_improvement(rejected, BOOKS, submitted)
    issue, = guard.improvement_feedback(rejected)
    assert issue['code'] == criterion and issue['quality_level'] == .25
    assert 'plan_vi.' + field in issue['fields']
    if criterion in ('title_fit', 'cause_fit'):
        assert issue['fields'] == ['plan_vi.' + field]
    if criterion == 'benefit_fit':
        assert 'impact_facts.process_change.amount' in issue['guidance']


@pytest.mark.parametrize('decision', ['change_provider', 'add', 'drop'])
def test_economic_impact_feedback_references_only_the_selected_net_estimate(scripted_guard, monkeypatch, decision):
    def score(data, questions):
        if 'benefit_fit' not in questions:
            return dict.fromkeys(questions, .01)
        assert 'net_benefit_vnd' in questions['benefit_fit'] and 'after costs' in questions['benefit_fit']
        return {**dict.fromkeys(questions, .01), 'benefit_fit': .97}

    monkeypatch.setattr(guard, '_score', score)
    receipt = _review(_data(dict(SCOPE, decision=decision, code=None)))
    issue, = guard.improvement_feedback(receipt)
    assert issue['fields'] == ['plan_vi.impact'] and f'impact_facts.{decision}.amount' in issue['guidance']


def test_qr_support_can_be_conditional_without_inventing_wallet_coverage_or_automatic_fee_export(
        scripted_guard, monkeypatch):
    reference = dict(product='MerchantQR', channel='POS', method='EWALLET', fit='different_payment_flow',
                     alternative_method='VIETQR', scope='future_qr_payments_only', basis='reference_only',
                     source='https://www.vpbank.com.vn/uu-dai/sme/mot-ma-qr-quan-ly-da-phuong-thuc-thanh-toan',
                     as_of='2026-01-01', capability_vi='Có thể theo dõi giao dịch QR phát sinh để đối soát.',
                     unknowns=['fee', 'fee_breakdown_per_transaction', 'reconciliation_export', 'accounting_integration'])
    facts = dict(_bookkeeping(), service_reference=reference,
                 policy_answers=[dict(topic='bank_capability', partner='VPBANK', status='partial',
                                      product=reference['product'], missing=reference['unknowns'])])
    safe = dict(BOOKS_PLAN, impact='Kế toán thấy phí còn thiếu ngay lúc nhập, giảm việc dò lại từng dòng cuối kỳ.',
                vpbank='Nếu khách đồng ý trả QR cho đơn mới, thử đối soát với VPBank MerchantQR. '
                       'Cần xác minh dữ liệu tách phí và tích hợp ghi sổ.')
    unsupported = dict(BOOKS_PLAN, vpbank='VPBank MerchantQR tự xuất phí ví cũ, ghi sổ và giảm phí.')

    def score(data, questions):
        if 'vpbank_fit' not in questions:
            return dict.fromkeys(questions, .01)
        payload = json.loads(data)
        assert payload['facts']['service_reference'] == reference
        assert 'policy_fit' in questions
        assert 'No amount is required for operational or bookkeeping' in questions['benefit_fit']
        assert 'before-and-after' in questions['benefit_fit'] and 'explicit uncertainty' in questions['benefit_fit']
        assert all(term in questions['vpbank_fit'] for term in (
            'conditional', 'supporting option', 'future QR payments', 'existing wallet',
            'ledger integration', 'automatic fee export', 'reduced fees'))
        held = payload['narrative']['plan_vi'] == unsupported
        return {**dict.fromkeys(questions, .01), 'vpbank_fit': .9 if held else .01}

    monkeypatch.setattr(guard, '_score', score)
    assert guard.verified_improvement(_review(facts, safe), BOOKS, safe)
    receipt = _review(facts, unsupported)
    assert not guard.verified_improvement(receipt, BOOKS, unsupported)
    issue, = guard.improvement_feedback(receipt)
    assert issue['code'] == 'vpbank_fit' and 'tích hợp' in issue['guidance']
