"""Exercise the actual submission, guard, revision and publication path without a network."""
import json

import pytest

from backend.agents import gemini_decision
from backend.agents.fake import ScriptedLLM
from backend.governance import output_guard
from backend.presentation.owner import recommendations
from backend.prevention.api import recommend
from backend.shared_state.zones import InMemoryZoneStore
from submission import KEEP, SHIPPING, submit
from test_prevention_baseline import demo_releases


def draft(**change):
    return submit(**dict(SHIPPING, plan_vi=dict(SHIPPING['plan_vi'], **change)))


@pytest.fixture
def run(demo_releases, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'cached')
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == 'MCH-018')

    def execute(responses, scores):
        seen = []

        def review(data, questions):
            if all(k.startswith('level_') for k in questions):
                return dict(zip(questions, [.96, .6, .03]))
            checked = json.loads(data)
            if checked['facts']['channel'] == 'POS':
                return dict.fromkeys(questions, .01)
            failure = scores[len(seen)]
            seen.append(checked)
            if isinstance(failure, Exception):
                raise failure
            return dict.fromkeys(questions, .01) | failure

        monkeypatch.setattr(output_guard, '_score', review)
        store = InMemoryZoneStore()
        agent = ScriptedLLM({'prevention': [submit(**KEEP), *responses]})
        pos, web = recommend(store, ctx, release, agent)
        assert pos['decision'] == 'keep'
        requests = [json.loads(call['messages'][-1]['content']) for call in agent.calls[1:]]
        for call in agent.calls[2:]:
            schema = call['tools'][0]['function']['parameters']
            assert schema['properties']['decision']['enum'] == ['process_change']
        item = recommendations(store, release)['items'][1]
        assert len(requests) == web['trace']['rounds'] == len(web['trace']['attempts'])
        assert web['trace']['revisions'] == len(requests) - 1
        return requests, seen, web, item
    return execute


def test_three_repairs_preserve_evidence_and_only_publish_the_exact_last_pass(run):
    wrong = 'So số lượt thích bài đăng.'
    drafts = [draft(owner='Thay bảng giá.', impact='Giảm phí.', measure=wrong),
              draft(impact='Giảm phí.', measure=wrong), draft(measure=wrong), draft()]
    requests, seen, row, item = run(drafts, [{'cause_fit': .95}, {'benefit_fit': .41}, {'measure_fit': .6}, {}])
    assert len(requests) == len(seen) == 4
    for n, (request, field) in enumerate(zip(requests[1:], ['plan_vi.owner', 'plan_vi.impact', 'plan_vi.measure']), 1):
        revision = request.pop('revision')
        assert request == requests[0]
        assert revision['number'] == n and revision['decision'] == 'process_change'
        issue, = revision['issues']
        assert field in issue['fields'] and issue['guidance'] and issue['reason']
        assert 'score' not in issue and issue['quality_level'] == .5
        assert revision['previous']['plan_vi']['measure'] == wrong
    assert [a['verdict'] for a in row['trace']['attempts']] == ['block', 'review', 'review', 'pass']
    assert all(d['facts'] == seen[0]['facts'] for d in seen)
    assert item['verified_plan']['measure'] == seen[-1]['narrative']['plan_vi']['measure']
    assert item['verified_plan']['measure'] == SHIPPING['plan_vi']['measure']
    assert wrong not in str(row) and wrong not in str(item)


def test_ceiling_never_uses_a_rejected_draft_as_fallback(run):
    drafts = [draft(measure='Đếm lượt ' + k) for k in ('thích', 'xem', 'bình luận', 'chia sẻ')]
    requests, seen, row, item = run([*drafts, draft()], [{'measure_fit': .95}] * 4)
    assert len(requests) == len(seen) == 4 and row['trace']['stop_reason'] == 'decision_review_block'
    assert not row['plan_vi'] and row['source'] == 'fallback' and 'Đếm lượt' not in str(row)
    assert item['decision'] is item['verified_plan'] is None and item['process_trial']['amount_vnd'] == 70000


@pytest.mark.parametrize('revision', [
    draft(measure='THEO dõi lượt thích!!!'),
    draft(measure='Theo dõi lượt thích', owner='Đổi cách đối chiếu.'),
])
def test_no_rescoring_when_flagged_measure_is_unchanged(run, revision):
    calls, seen, row, item = run([draft(measure='Theo dõi lượt thích'), revision], [{'measure_fit': .35}])
    assert len(calls) == 2 and len(seen) == 1
    assert row['trace']['stop_reason'] == 'repeated_submission' and not item['verified_plan']


def test_cannot_evade_review_by_changing_decision_or_cause(run):
    for second in (submit(**KEEP), draft(cause_code='STALE_FEE_SCHEDULE', measure='Đo tổng phí giao dịch.')):
        calls, seen, row, item = run([draft(), second], [{'measure_fit': .8}])
        assert len(calls) == 2 and len(seen) == 1
        assert not item['verified_plan'] and row['decision'] is None


def test_unavailable_reviewer_does_not_trigger_a_rewrite(run):
    calls, seen, row, item = run([draft()], [gemini_decision.DecisionError('timeout')])
    assert len(calls) == len(seen) == 1 and row['trace']['stop_reason'] == 'decision_review_unavailable'
    assert not item['verified_plan'] and not item['approved_rationale']


def test_model_must_rewrite_a_sentence_cut_off_at_the_field_limit(run):
    clipped = ('So sánh các nhóm giao dịch tương tự ' * 10)[:239]
    requests, seen, row, item = run([draft(measure=clipped), draft()], [{}])
    assert len(seen) == 1 and len(requests) == 2
    assert requests[1]['revision']['issues'][0]['code'] == 'unfinished_sentence'
    assert clipped not in str(row) and item['verified_plan']['measure'] == SHIPPING['plan_vi']['measure']


def test_money_state_repair_identifies_the_ambiguous_statement(run):
    requests, seen, _, item = run([draft(current='Khách đã trả đủ.'), draft()], [{}])
    issue, = requests[1]['revision']['issues']
    assert issue['code'] == 'contradicts_engine_money_state'
    assert issue['fields'] == ['plan_vi.current'] and 'đã trả đủ' in issue['guidance']
    assert len(seen) == 1 and item['verified_plan']['current'] == SHIPPING['plan_vi']['current']


@pytest.mark.parametrize('invalid', [
    'OnePay thiếu 70.000 đ ở 3/8 đơn', 'OnePay thiếu 700.000 đ ở 2/8 đơn',
    'OnePay thiếu 70.000 đ phí giao hàng ở 2/8 đơn', '2/8 đơn 70.000 đ',
])
def test_headline_names_the_problem_and_leaves_the_figures_to_evidence(run, invalid):
    requests, seen, row, item = run([draft(current_title=invalid), draft()], [{}])
    assert 'headline_facts' not in requests[0]
    assert requests[0]['impact_facts']['process_change']['amount'] == '70.000 đ'
    assert requests[1]['revision']['issues'][0]['fields'] == ['plan_vi.current_title']
    assert len(seen) == 1 and item['verified_plan']['current_title'] == SHIPPING['plan_vi']['current_title']


def test_impact_may_reference_only_scoped_exposure_or_describe_a_workflow(run):
    anchored = 'Lô tương tự có thể tránh khoản thiếu như 70.000 đ trong kỳ vừa rồi.'
    requests, seen, _, item = run([draft(impact='Thu thêm ngay 700.000 đ.'), draft(impact=anchored)], [{}])
    assert len(requests) == 2 and len(seen) == 1
    assert requests[1]['revision']['issues'][0]['fields'] == ['plan_vi.impact']
    assert item['verified_plan']['impact'] == anchored
    operational = 'Kế toán thấy đơn thiếu phí trước khi chốt lô, khỏi dò từng dòng sau đó.'
    _, _, _, item = run([draft(impact=operational)], [{}])
    assert item['verified_plan']['impact'] == operational


def test_observed_book_difference_is_not_a_cash_benefit():
    from backend.prevention.agent import _impact_facts

    signal = dict(dimension='accounting_adjustment', affected=2, amount_vnd=278000)
    proof = dict(reviewed=1, case_count=1, order_count=2, cause_status={'verified': 1},
                 money_states={'books_only': 1}, unavailable=0, disputed=0, broader_scope=0)
    amounts = _impact_facts(signal, [dict(decision='change_provider', eligible=True, net_benefit_vnd=622)],
                            dict(investigation=proof))
    assert amounts['process_change'] == dict(amount='278.000 đ', basis='verified_book_difference',
                                             dimension='accounting_adjustment')
    assert amounts['change_provider'] == dict(amount='622 đ', basis='scenario_net_benefit')
    for change in [dict(reviewed=0), dict(order_count=1), dict(disputed=1), dict(broader_scope=1),
                   dict(cause_status={'suspected': 1}), dict(money_states={'pending': 1})]:
        amounts = _impact_facts(signal, [], dict(investigation=dict(proof, **change)))
        assert amounts['process_change']['basis'] == 'observed_exposure_only'
