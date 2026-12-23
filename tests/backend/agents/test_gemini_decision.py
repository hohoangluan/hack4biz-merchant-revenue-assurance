"""Exercise the Decisions wire contract without credentials or network access."""
import io
import json
from threading import Event

import pytest

from backend.agents import gemini_decision as gd

ANSWER = {'type': 'noul', 'noul': 0.004, 'confidence': 0.996}
OK = {'answers': {'paid': ANSWER}}
QUESTIONS = {'paid': 'Was the order paid?'}


@pytest.fixture
def wire(monkeypatch, tmp_path):
    monkeypatch.setattr(gd, 'ENV_PATH', tmp_path / 'test-config')
    for name in gd._CONFIG:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv('GEMINI_API_KEY', 'test.only-primary')
    replies, calls = [], []

    class Connection:
        def __init__(self, host, timeout):
            assert host == 'generativelanguage.googleapis.com'
            self.connect_timeout, self.timeout = timeout, None
            self.closed = False

        def connect(self):
            self.sock = self

        def settimeout(self, value):
            self.timeout = value

        def request(self, method, path, body, headers):
            assert (method, path) == ('POST', '/v1beta/decisions')
            calls.append((self, json.loads(body), headers))

        def getresponse(self):
            reply = replies.pop(0)
            if isinstance(reply, Exception):
                raise reply
            status, body, *headers = reply
            response = io.BytesIO(body if isinstance(body, bytes) else json.dumps(body).encode())
            response.status = status
            response.headers = headers[0] if headers else {}
            return response

        def close(self):
            self.closed = True

    monkeypatch.setattr(gd, 'HTTPSConnection', Connection)
    return replies, calls


def test_one_batch_matches_reordered_ids_and_uses_yes_probability(wire):
    replies, calls = wire
    replies.append((200, {'answers': {'q-2': ANSWER, 'q_1': {'type': 'noul', 'noul': 1}}}))
    questions = {'q_1': 'Đã thu tiền?', 'q-2': 'Đã hoàn tiền?'}
    assert gd.get_model() == 'gemini-decision-2'
    assert gd.score_checks('Đã thu, đang chờ hoàn.', questions) == {'q_1': 1.0, 'q-2': 0.004}
    (conn, body, headers), = calls
    assert conn.closed and 0 < conn.timeout <= 10
    assert headers == {'Content-Type': 'application/json', 'x-goog-api-key': 'test.only-primary'}
    assert body == {'model': 'gemini-decision-2', 'input': 'Đã thu, đang chờ hoàn.',
                    'questions': {k: {'type': 'noul', 'instructions': q} for k, q in questions.items()}}


def test_dotenv_and_environment_precedence(wire, monkeypatch):
    replies, calls = wire
    gd.ENV_PATH.write_text('export GEMINI_API_KEY="test-only"\nGEMINI_DECISION_MODEL=other\n',
                           encoding='utf-8-sig')
    with pytest.raises(gd.DecisionError, match='invalid_model'):
        gd.score_checks('x', QUESTIONS)
    assert not calls
    monkeypatch.setenv('GEMINI_DECISION_MODEL', 'gemini-decision-2')
    monkeypatch.delenv('GEMINI_API_KEY')
    replies.extend([(200, OK), (200, OK)])
    gd.score_checks('x', QUESTIONS)
    monkeypatch.setenv('GEMINI_API_KEY', 'env-key')
    gd.score_checks('x', QUESTIONS)
    assert [c[2]['x-goog-api-key'] for c in calls] == ['test-only', 'env-key']


@pytest.mark.parametrize('body', [
    b'{', b'\xff', b'{"answers":{"paid":null,"paid":{"type":"noul","noul":1}}}',
    b'{"answers":{"paid":{"type":"noul","noul":0}},"x":NaN}',
    pytest.param(b' ' * (gd._MAX_RESPONSE + 1), id='oversized'),
    [], {}, {'answers': []}, {'answers': {'other': ANSWER}}, {'answers': {'paid': ANSWER, 'other': ANSWER}},
    {'answers': {'paid': None}}, {'answers': {'paid': {'type': 'choice', 'noul': 1}}},
    {'answers': {'paid': {'type': 'noul'}}}, {'answers': {'paid': {**ANSWER, 'confidence': -1}}},
    {**OK, 'model': 'other'}, {**OK, 'error': {}},
    *({'answers': {'paid': {**ANSWER, 'noul': val}}} for val in
      (False, True, '0.1', -0.1, 1.1, float('nan'), float('inf'), None)),
])
def test_malformed_or_mismatched_answers_fail_the_entire_batch(wire, body):
    replies, calls = wire
    replies.append((200, body))
    with pytest.raises(gd.DecisionError, match='invalid_response'):
        gd.score_checks('x', QUESTIONS)
    assert len(calls) == 1 and calls[0][0].closed


@pytest.mark.parametrize('questions', [{}, {'bad id': '?'}, {'x'*65: '?'}, {'x': ' '}, {'x': 12},
                                       {str(i): '?' for i in range(1001)}])
def test_invalid_question_batch_never_sent(wire, questions):
    with pytest.raises(gd.DecisionError, match='invalid_request'):
        gd.score_checks('x', questions)
    assert not wire[1]


@pytest.mark.parametrize('timeout', [0, -1, True, float('inf'), float('nan')])
def test_invalid_timeout_never_sent(wire, timeout):
    with pytest.raises(gd.DecisionError, match='timeout'):
        gd.score_checks('x', QUESTIONS, timeout=timeout)
    assert not wire[1]


@pytest.mark.parametrize('response', [
    (401, {}), (400, {'error': {'details': [{'reason': 'API_KEY_INVALID'}]}}),
    (403, {'error': {'details': [{'reason': 'API_KEY_EXPIRED'}]}}),
])
def test_alternate_key_only_after_auth_failure_and_with_remaining_budget(wire, monkeypatch, response):
    replies, calls = wire
    monkeypatch.setenv('GEMINI_API_KEY_BACKUP', 'backup-key')
    replies.extend([response, (200, OK)])
    assert gd.score_checks('x', QUESTIONS, timeout=3) == {'paid': 0.004}
    assert [c[2]['x-goog-api-key'] for c in calls] == ['test.only-primary', 'backup-key']
    assert calls[0][1] == calls[1][1]
    assert 0 < calls[1][0].timeout <= calls[0][0].timeout <= 3


@pytest.mark.parametrize('reply,code', [
    ((302, {}), 'http_302'), ((307, {}), 'http_307'),
    ((400, {'error': {'code': 'safety'}}), 'http_400'), ((403, {}), 'http_403'),
    ((500, {'detail': 'test.only-primary'}), 'http_500'), ((200, b'not json'), 'invalid_response'),
    (OSError('test.only-primary'), 'transport'),
])
def test_no_redirect_no_general_retry_and_no_sensitive_error(wire, monkeypatch, reply, code):
    replies, calls = wire
    monkeypatch.setenv('GEMINI_API_KEY_BACKUP', 'backup-key')
    replies.append(reply)
    with pytest.raises(gd.DecisionError) as exc:
        gd.score_checks('sensitive context', QUESTIONS)
    assert str(exc.value) == exc.value.code == code
    assert len(calls) == 1 and calls[0][0].closed


def test_a_busy_service_is_asked_again_inside_the_same_budget(wire, monkeypatch):
    replies, calls = wire
    waits = []
    monkeypatch.setattr(gd, 'sleep', waits.append)
    replies.extend([(429, {}), (429, {}), (200, OK)])
    assert gd.score_checks('x', QUESTIONS) == {'paid': 0.004} and waits == [1.0, 2.0]
    assert calls[0][1] == calls[1][1] == calls[2][1] and len(calls) == 3
    replies.extend([(429, {})] * 4)
    with pytest.raises(gd.DecisionError, match='http_429'):
        gd.score_checks('x', QUESTIONS)
    with pytest.raises(gd.DecisionError, match='http_429'):   # no time left to wait
        replies.append((429, {}))
        gd.score_checks('x', QUESTIONS, timeout=0.9)


@pytest.mark.parametrize('reply', [
    (502, {}), (503, {}), (504, {}), ConnectionResetError(), ConnectionAbortedError(), TimeoutError(),
])
def test_transient_disconnect_or_gateway_failure_retries_identical_batch_once(wire, monkeypatch, reply):
    replies, calls = wire
    monkeypatch.setenv('GEMINI_API_KEY_BACKUP', 'backup-key')
    replies.extend([reply, (200, OK)])
    assert gd.score_checks('x', QUESTIONS, timeout=3) == {'paid': 0.004}
    assert len(calls) == 2 and all(c[0].closed for c in calls)
    assert calls[0][1:] == calls[1][1:]
    assert 0 < calls[1][0].timeout < calls[0][0].timeout <= 3


def test_retry_budget_shared_across_credentials_and_errors_fail_closed(wire, monkeypatch):
    replies, calls = wire
    monkeypatch.setenv('GEMINI_API_KEY_BACKUP', 'backup-key')
    replies.extend([(503, {}), (401, {}), (502, {}), (200, OK)])
    with pytest.raises(gd.DecisionError, match='http_502'):
        gd.score_checks('x', QUESTIONS)
    assert [c[2]['x-goog-api-key'] for c in calls] == ['test.only-primary', 'test.only-primary', 'backup-key']
    assert all(c[0].closed for c in calls)


@pytest.mark.parametrize('headers,timeout', [({'Retry-After': '30'}, 10), ({}, 0.1)])
def test_transient_response_respects_server_backoff_and_total_budget(wire, headers, timeout):
    replies, calls = wire
    replies.extend([(503, {}, headers), (200, OK)])
    with pytest.raises(gd.DecisionError, match='http_503'):
        gd.score_checks('x', QUESTIONS, timeout=timeout)
    assert len(calls) == 1 and calls[0][0].closed


def test_dead_address_leaves_time_for_the_next_one(wire):
    # The host has several addresses, tried in turn, each with the full connect timeout.
    replies, calls = wire
    replies.append((200, OK))
    assert gd.score_checks('x', QUESTIONS) == {'paid': 0.004}
    (conn, *_), = calls
    assert conn.connect_timeout <= 2 < conn.timeout <= 4   # a silent connection leaves time for a second one


def test_a_connection_that_stays_silent_twice_fails_closed_without_leaking(wire):
    replies, calls = wire
    replies.extend([TimeoutError('test.only-primary')] * 2)
    with pytest.raises(gd.DecisionError) as exc:
        gd.score_checks('sensitive context', QUESTIONS)
    assert str(exc.value) == 'timeout' and len(calls) == 2 and all(c[0].closed for c in calls)


def test_no_duplicate_credentials_or_header_injection(wire, monkeypatch):
    replies, calls = wire
    monkeypatch.setenv('GEMINI_API_KEY_BACKUP', 'test.only-primary')
    replies.append((401, {}))
    with pytest.raises(gd.DecisionError, match='invalid_key'):
        gd.score_checks('x', QUESTIONS)
    monkeypatch.setenv('GEMINI_API_KEY', 'token\r\nInjected: test')
    monkeypatch.delenv('GEMINI_API_KEY_BACKUP')
    with pytest.raises(gd.DecisionError, match='missing_key'):
        gd.score_checks('x', QUESTIONS)
    assert len(calls) == 1


def test_stalled_transport_cannot_hold_caller_past_total_timeout(wire, monkeypatch):
    release = Event()
    monkeypatch.setattr(gd, '_request', lambda *args: release.wait(2))
    try:
        with pytest.raises(gd.DecisionError, match='timeout'):
            gd.score_checks('x', QUESTIONS, timeout=0.02)
    finally:
        release.set()
