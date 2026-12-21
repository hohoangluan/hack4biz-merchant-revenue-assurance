"""A required recommendation is a single structured submission, never a read or an execution."""
import json

import pytest

from backend.agents.cache import AgentCache
from backend.agents.fake import ScriptedLLM
from backend.agents.llm import OpenAICompatibleLLM
from backend.agents.prompts import Prompt
from backend.agents.runner import run_agent
from backend.shared_state.zones import InMemoryZoneStore


NAME = 'submit_improvement'
PROMPT = Prompt('prevention', 'test', 'Submit a recommendation.')
SCHEMA = {'type': 'object', 'required': ['decision'], 'properties': {
    'decision': {'type': 'string', 'enum': ['process_change', 'keep']}, 'plan_vi': {'type': 'object'}}}
PLAN = dict(decision='process_change', plan_vi={'owner': 'So phí vận chuyển với bảng kê.'})


def _call(args=PLAN, *, name=NAME, kind='function'):
    return dict(id='call-1', type=kind, function=dict(name=name, arguments=json.dumps(args)))


def _run(model, *, tool=NAME, cache=None):
    return run_agent(PROMPT, merchant_id='MCH-018', context={'customer_name': 'Private Buyer'},
                     schema=SCHEMA, output_tool=tool, llm=model, case_version='same',
                     mode='cached' if cache else 'live', cache=cache, fallback=lambda reason: dict(reason=reason))


def test_submission_is_final_checked_and_masked_in_one_turn():
    proposal = dict(PLAN, plan_vi=dict(owner='Private Buyer'))
    model = ScriptedLLM({'prevention': [dict(tool_calls=[_call(proposal)], content='Ignored')]})
    result = _run(model)
    assert len(model.calls) == result.trace['rounds'] == 1
    tool, = model.calls[0]['tools']
    assert tool['type'] == 'function' and tool['function']['name'] == NAME
    assert tool['function']['parameters'] == SCHEMA
    assert result.source == 'ai' and result.trace['stop_reason'] == 'completed'
    assert result.payload == dict(decision='process_change', plan_vi={'owner': '[redacted]'})
    assert result.trace['tools'] == [dict(tool=NAME, ref=None, status='ok')]
    assert 'Private Buyer' not in str((model.calls, result))


@pytest.mark.parametrize('reply', [
    PLAN, dict(content=json.dumps(PLAN), tool_calls=[]), dict(tool_calls=[_call(name='foreign')]),
    dict(tool_calls=[_call(kind='custom')]), dict(tool_calls=[_call(), _call()]),
    dict(tool_calls=[_call({})]), dict(tool_calls=[_call([])]), dict(tool_calls=[_call({'decision': 'drop'})]),
    dict(tool_calls=[_call(dict(PLAN, plan_vi={'merchant_id': 'MCH-019'}))]),
    dict(tool_calls=[dict(type='function', function=dict(name=NAME, arguments='{bad'))]),
])
def test_cannot_bypass_required_submission_or_scope(reply):
    model = ScriptedLLM({'prevention': [reply]})
    result = _run(model)
    assert len(model.calls) == 1
    assert result.source == 'fallback' and result.trace['stop_reason'] in ('validation_failed', 'invalid_response')
    assert not result.trace['tools']


def test_cache_cannot_supply_legacy_plain_json_in_submission_mode():
    cache = AgentCache(InMemoryZoneStore())
    model = ScriptedLLM({'prevention': [dict(decision='keep'), dict(tool_calls=[_call()])]})
    old = _run(model, cache=cache, tool=None)
    submitted = _run(model, cache=cache)
    cached = _run(model, cache=cache)
    assert old.cache_key != submitted.cache_key == cached.cache_key
    assert submitted.payload == cached.payload == PLAN
    assert cached.trace['stop_reason'] == 'cache_hit'
    assert cached.trace['tools'] == submitted.trace['tools'] and len(model.calls) == 2


@pytest.mark.parametrize('agent,name,required', [
    ('prevention', NAME, True), ('prevention', 'read_record', False),
    ('prevention', None, False), ('other', NAME, False),
])
def test_only_prevention_submission_forces_the_function(agent, name, required, monkeypatch):
    model = OpenAICompatibleLLM('https://unreachable.invalid', 'test', 'stub')
    monkeypatch.setattr(model, '_send', lambda body, deadline: body)
    tools = [dict(type='function', function=dict(name=name, parameters=SCHEMA))] if name else []
    body = model.complete(agent, [], tools, timeout=2)
    if required:
        assert body['tool_choice'] == {'type': 'function', 'function': {'name': NAME}}
        assert 'response_format' not in body and body['tools'] == tools
    else:
        assert 'tool_choice' not in body and body['response_format'] == {'type': 'json_object'}
