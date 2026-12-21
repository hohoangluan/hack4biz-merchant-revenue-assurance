"""Check the plan, batched C12 reads, follow-up limit, review and publication together."""
from copy import deepcopy
import json

import pytest

from backend.agents.fake import ScriptedLLM
from backend.governance import output_guard
from backend.orchestrator.prevention_evidence import policy_reader
from backend.prevention.api import recommend
from backend.prevention.owner import verified_plan
from backend.shared_state.zones import InMemoryZoneStore
from submission import KEEP, SHIPPING, submit
from test_prevention_baseline import demo_releases


def ask(questions, extra=()):
    data = dict(questions=list(questions), follow_up=list(extra))
    return dict(tool_calls=[dict(id='consult', type='function',
                                 function=dict(name='ask_policy', arguments=json.dumps(data)))])


def query(topic, partner='ONEPAY', **trigger):
    return dict(topic=topic, partner=partner, question='Điều kiện nào áp dụng cho nhóm đơn này?', **trigger)


@pytest.fixture
def run(demo_releases, monkeypatch):
    ctx, release = next(r for r in demo_releases if r[0].merchant_id == 'MCH-018')
    monkeypatch.setenv('FINORA_AI_MODE', 'cached')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')

    def execute(plan, *, correction=None, verified=False, malformed=False):
        batches, reviews = [], []

        def read(facts, questions):
            assert facts['focus'] == dict(partner='ONEPAY', method='CARD')
            batches.append(questions)
            answers = policy_reader(ctx, release)(facts, questions)
            if verified:
                for answer in answers:
                    answer.update(status='verified')
            return answers[:-1] if malformed else answers

        def gate(data, questions):
            if 'policy_fit' in questions:
                reviews.append(json.loads(data))
            return dict.fromkeys(questions, .01)

        monkeypatch.setattr(output_guard, '_score', gate)
        marks = [dict(field='current_title', text='chuyển thiếu phí giao hàng', style='highlight'),
                 dict(field='owner', text='invented', style='strong')]
        reply = dict(SHIPPING, plan_vi=dict(SHIPPING['plan_vi'], emphasis=marks))
        model = ScriptedLLM({'prevention_policy': [plan, correction or plan],
                             'prevention': [submit(**KEEP), submit(**reply)]})
        _, web = recommend(InMemoryZoneStore(), ctx, release, model, ask_policy=read)
        return model, web, batches, reviews
    return execute


def test_agent_plans_once_and_only_follows_unresolved_questions(run):
    primary = [query('agreement_conditions'), query('processing_fee'), query('bank_capability', 'VPBANK')]
    follow = [query('switch_cost', when_topic='agreement_conditions', when_partner='ONEPAY')]
    model, web, batches, reviews = run(ask(primary, follow))
    assert [c['tools'][0]['function']['name'] for c in model.calls] == [
        'submit_improvement', 'ask_policy', 'submit_improvement']
    assert batches == [primary, [query('switch_cost')]]
    request = json.loads(model.calls[-1]['messages'][-1]['content'])
    assert request['policy_answers'] == reviews[0]['facts']['policy_answers']
    assert request['policy_answers'][-1]['status'] == 'unknown'
    assert request['policy_answers'][2]['product'] == 'EcomPay'
    assert web['trace']['policy_consultation']['rounds'] == 2
    plan = verified_plan(web)
    assert plan['emphasis'] == [dict(field='current_title', text='chuyển thiếu phí giao hàng', style='highlight')]
    altered = deepcopy(web)
    altered['plan_vi']['emphasis'][0]['text'] = 'OnePay'
    assert not verified_plan(altered)
    _, complete, queries, _ = run(ask(primary, follow), verified=True)
    assert queries == [primary] and complete['trace']['policy_consultation']['rounds'] == 1


@pytest.mark.parametrize('questions', [
    [query('processing_fee')], [query('agreement_conditions', 'GHTK')],
    [query('agreement_conditions')] * 2, [query('bank_capability')],
])
def test_incomplete_or_out_of_scope_plan_cannot_reach_the_writer(run, questions):
    model, web, batches, reviews = run(ask(questions))
    assert not batches and not reviews
    attempts = 1 if questions[0]['partner'] == 'GHTK' else 2
    assert [c['agent'] for c in model.calls] == ['prevention'] + ['prevention_policy'] * attempts
    if attempts == 2:
        assert web['trace']['stop_reason'] == 'invalid_policy_plan'
    assert web['decision'] is None and not verified_plan(web)


def test_fix_an_incomplete_plan_before_the_first_policy_lookup(run):
    required = [query('agreement_conditions'), query('bank_capability', 'VPBANK')]
    model, web, batches, reviews = run(ask(required[:1]), correction=ask(required))
    repair = json.loads(model.calls[2]['messages'][-1]['content'])['correction']
    assert repair['errors'] == {'missing_from_initial_batch': [dict(topic='bank_capability', partner='VPBANK')]}
    assert batches == [required] and len(reviews) == 1 and verified_plan(web)
    trace = web['trace']['policy_consultation']
    assert trace['plan_attempts'] == 2 and trace['rounds'] == 1


def test_missing_answer_is_not_a_verified_term(run):
    model, web, batches, reviews = run(ask([query('agreement_conditions'), query('bank_capability', 'VPBANK')]), malformed=True)
    assert len(model.calls) == 2 and len(batches) == 1 and not reviews
    assert web['trace']['stop_reason'] == 'policy_unavailable' and web['decision'] is None


def test_repeated_questions_and_conditional_loops_make_one_lookup_per_topic(run):
    term = query('agreement_conditions')
    bank = query('bank_capability', 'VPBANK')
    follow = query('agreement_conditions', when_topic='bank_capability', when_partner='VPBANK')
    _, web, batches, _ = run(ask([term, bank, term], [follow]))
    assert batches == [[term, bank]] and web['trace']['policy_consultation']['rounds'] == 1
