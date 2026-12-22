import json

import pytest

from backend.agents.fake import ScriptedLLM
from backend.agents.prompts import Prompt
from backend.agents.runner import MAX_ROUNDS, ReadTool, run_agent

PROMPT = Prompt('test', 'v1', 'Return an object.')
SCHEMA = {'type': 'object', 'properties': {'status': {'type': 'string'}}, 'required': ['status']}
ARGS = {'type': 'object', 'properties': {'ref': {'type': 'string'}, 'merchant_id': {'type': 'string'}},
        'required': ['ref'], 'additionalProperties': False}


def tool_call(args, name='read_record'):
    return {'tool_calls': [{'id': 'call-1', 'function': {'name': name, 'arguments': json.dumps(args)}}]}


def execute(llm, *, tools=(), context=None):
    return run_agent(PROMPT, merchant_id='MCH-018', context=context or {}, schema=SCHEMA, mode='live',
                     fallback=lambda reason: {'status': reason}, tools=tools, llm=llm)


def test_buyer_pii_never_reaches_initial_or_follow_up_messages():
    context = {'customer_name': 'Nguyen Test', 'customer_phone_masked': '098***1234',
               'customer_email': 'buyer@example.test', 'customer_address': '123 Secret Street',
               'buyer': {'name': 'Nested Buyer'}, 'repeated': 'Nguyen Test at 123 Secret Street; Nested Buyer',
               'knowledge': [{'statement': 'Test Person lives at 44 Hidden Lane'}],
               'explanation': {'owner': 'Another Person lives at 89 Private Road'}}
    response = {'customer_name': 'Tool Buyer', 'summary': 'Tool Buyer, +84990123456',
                'narrative': ['Unlisted Buyer lives at 23 Fictional Court']}
    tool = ReadTool('read_record', 'Read a record', ARGS, lambda mid, args: response, frozenset({'PAY-1'}))
    llm = ScriptedLLM({'test': [tool_call({'ref': 'PAY-1'}), {'status': 'ok'}]})
    assert execute(llm, tools=[tool], context=context).source == 'ai'
    assert len(llm.calls) == 2
    assert llm.calls[0]['tools'][0]['function']['description'] == 'Read a record'
    messages = json.dumps(llm.calls, ensure_ascii=False)
    for value in (*list(context.values())[:4], 'Tool Buyer', 'Nested Buyer', '+84990123456',
                  'Test Person', 'Hidden Lane', 'Private Road', 'Fictional Court'):
        assert value not in messages
    assert '[redacted]' in messages


@pytest.mark.parametrize(('name', 'args'), [
    ('read_record', {'ref': 'PAY-1', 'merchant_id': 'MCH-011'}),
    ('read_record', {'ref': 'FOREIGN-REF'}), ('unknown_tool', {'ref': 'PAY-1'}),
])
def test_denied_tool_never_executes(name, args):
    def forbidden_read(mid, args):
        pytest.fail('out-of-scope tool executed')

    tool = ReadTool('read_record', 'Read a record', ARGS, forbidden_read, frozenset({'PAY-1'}))
    llm = ScriptedLLM({'test': [tool_call(args, name)]})
    result = execute(llm, tools=[tool])
    assert result.source == 'fallback' and result.trace['stop_reason'] == 'scope_denied'
    assert result.trace['tools'][0]['status'] == 'denied'


def test_tool_round_limit_uses_fallback_and_skips_final_read():
    reads = []
    tool = ReadTool('read_record', 'Read a record', ARGS, lambda mid, args: reads.append(mid), frozenset({'PAY-1'}))
    llm = ScriptedLLM({'test': [tool_call({'ref': 'PAY-1'})] * (MAX_ROUNDS + 1)})
    result = execute(llm, tools=[tool])
    assert MAX_ROUNDS == len(llm.calls) == result.trace['rounds'] == 6
    assert len(reads) == MAX_ROUNDS - 1
    assert result.source == 'fallback' and result.payload == {'status': 'round_limit'}


@pytest.mark.parametrize('bad', [{'status': 7}, {'note': 'bí mật'}, 'not json'])
def test_one_format_mistake_gets_one_correction_without_quoting_the_answer(bad):
    llm = ScriptedLLM({'test': [bad, {'status': 'ok'}]})
    result = execute(llm)
    assert result.source == 'ai' and result.payload == {'status': 'ok'}
    assert result.trace['rounds'] == 2 and len(result.trace['format_issues']) == 1
    repair = llm.calls[1]['messages'][-1]['content']
    assert result.trace['format_issues'][0] in repair and 'bí mật' not in repair

    twice = execute(ScriptedLLM({'test': [bad, bad, {'status': 'ok'}]}))
    assert twice.source == 'fallback' and twice.trace['rounds'] == 2
