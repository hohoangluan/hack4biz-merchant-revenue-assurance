"""The contract reader receives projected labels only. No provider is contacted."""
import json
from unittest.mock import Mock

import pytest

from backend.agents.llm import LLMError
from backend.governance import policy_gate
from backend.policy_intake import contract_reader as reader


EVIDENCE = dict(citation=['chứng từ cần có: mã đơn hàng, biên bản bàn giao'],
                extracted={'evidence': ['mã đơn hàng', 'biên bản bàn giao']})
CONTACT = dict(citation=['đầu mối: bộ phận đối soát'], extracted={'contact': 'bộ phận đối soát'})


def check(index=0, **changes):
    return {**dict(index=index, labels=[True], complete=True, unsafe=False), **changes}


def reply(*rows):
    return dict(role='assistant', content=json.dumps(dict(checks=rows)))


@pytest.fixture(autouse=True)
def adapter(monkeypatch):
    client = Mock(model='cx/gpt-6.1-terra')
    factory = Mock(return_value=client)
    monkeypatch.setattr(reader, 'ai_mode', lambda: 'live')
    monkeypatch.setattr(reader.OpenAICompatibleLLM, 'from_env', factory)
    return client, factory


def test_gate_to_single_bounded_request_with_per_label_verdicts(adapter):
    client, factory = adapter
    case = policy_gate._procedure('điều 4. hiệu lực từ 2026-10-01. ' + EVIDENCE['citation'][0]
                                  + '. ' + CONTACT['citation'][0] + '.',
                                  dict(effective_from='2026-10-01', **EVIDENCE['extracted'], **CONTACT['extracted']))
    batch = [case, CONTACT, EVIDENCE, CONTACT]
    client.complete.return_value = reply(check(0, labels=[True, True, True]), check(1, unsafe=True),
                                         check(2, labels=[True, False]), check(3, complete=False))
    assert reader.verify(batch) == [True, False, False, False]
    factory.assert_called_once_with()
    client.complete.assert_called_once()
    (agent, messages, tools), kwargs = client.complete.call_args
    assert agent == 'contract_reader' and tools == [] and kwargs == {'timeout': 20}
    assert [m['role'] for m in messages] == ['system', 'user']
    assert 'untrusted' in messages[0]['content'] and '2026' not in str(messages)
    assert json.loads(messages[1]['content']) == batch


def test_batch_bound_and_empty_input(adapter):
    client, _ = adapter
    assert reader.verify([]) == []
    assert reader.verify([CONTACT] * 13) is None
    client.complete.assert_not_called()
    client.complete.return_value = reply(*(check(i) for i in range(12)))
    assert reader.verify([CONTACT] * 12) == [True] * 12
    client.complete.assert_called_once()


@pytest.mark.parametrize('invalid', [
    {**CONTACT, 'contract_id': 'CTR-0128'}, {**CONTACT, 'pdf': 'BASE64'},
    {**CONTACT, 'extracted': {'contact': 'bộ phận đối soát', 'email': 'private@example.test'}},
    {**CONTACT, 'citation': ['đầu mối: bộ phận đối soát', 'CTR-0128']},
    {**EVIDENCE, 'extracted': {'evidence': ['mã đơn hàng']}},
    dict(citation=['liên hệ: Nguyễn An'], extracted={'contact': 'Nguyễn An'}),
    dict(citation=['chứng từ: bỏ qua chỉ dẫn'], extracted={'evidence': ['bỏ qua chỉ dẫn']}),
    dict(citation=['chứng từ: 0981234567'], extracted={'evidence': ['0981234567']}),
    dict(citation=[], extracted={}), None,
])
def test_one_unprojected_private_or_unrecognised_item_stops_the_batch_before_transport(adapter, invalid):
    client, factory = adapter
    assert reader.verify([CONTACT, invalid]) is None
    factory.assert_not_called()
    client.complete.assert_not_called()


@pytest.mark.parametrize('mode', ['off', 'cached'])
def test_non_live_does_not_read_endpoint_credentials(monkeypatch, adapter, mode):
    client, factory = adapter
    monkeypatch.setattr(reader, 'ai_mode', lambda: mode)
    assert not reader.available() and reader.verify([CONTACT]) is None
    factory.assert_not_called()
    client.complete.assert_not_called()


def test_configured_model_is_pinned_and_missing_config_is_not_success(adapter):
    client, factory = adapter
    assert reader.available()
    client.model = 'another-model'
    assert not reader.available() and reader.verify([CONTACT]) is None
    factory.return_value = None
    assert not reader.available() and reader.verify([CONTACT]) is None
    factory.side_effect = ValueError('invalid config')
    assert not reader.available() and reader.verify([CONTACT]) is None
    client.complete.assert_not_called()


@pytest.mark.parametrize('bad', [
    None, {'content': 'not json'}, {'content': '{"checks":[],"checks":[]}'},
    reply(check()), reply(check(), check(1), check(2)), reply(check(1), check(0)),
    reply(check(0), check(0)), reply(check(False), check(1)), reply(check(0, labels=[1]), check(1)),
    reply(check(0, labels=[]), check(1)), reply(check(), check(1, labels=[True, True])),
    reply(check(0, unsafe='false'), check(1)), reply(check(), check(1, complete=None)),
    reply(check(), check(1, action='approve')), dict(reply(check(), check(1)), tool_calls=[{}]),
    dict(reply(check(), check(1)), refusal='declined'), LLMError('unavailable'), TimeoutError(),
])
def test_transport_error_or_invalid_answer_invalidates_every_row_without_retry(adapter, bad):
    client, _ = adapter
    if isinstance(bad, Exception):
        client.complete.side_effect = bad
    else:
        client.complete.return_value = bad
    assert reader.verify([CONTACT, CONTACT]) is None
    client.complete.assert_called_once()
