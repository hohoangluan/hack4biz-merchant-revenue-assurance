"""Case release, terms, dates and the model boundary for the local S08 flow."""
from dataclasses import replace
from datetime import datetime
import json

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.governance import output_guard
from backend.investigation.policy_agent import explain_policy, resolve_policy


pytestmark = pytest.mark.dataset


@pytest.fixture(scope='module')
def btc():
    time = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
    data = run_pipeline(DEFAULT_DATASET, time, {'MCH-011', 'MCH-018'})
    return {entry.merchant_id: entry for entry in data.results}


def _agreement(**updates):
    fields = dict(agreement_id='A1', merchant_id='MCH-011', contract_id='CTR-0128', code='PAYOUT_NETTING',
                  status='approved', version=1, approved_at='2026-12-17T11:00:00+07:00',
                  effective_from='2026-09-01', effective_to=None, document='Phụ lục nội bộ',
                  reference='Điều a', excerpt='Trích đoạn riêng của cửa hàng', penalty_basis='handover',
                  deadline_event='settlement_date', deadline_days=7, day_type='business',
                  contact='Đối soát miền Nam', evidence=['Phiếu xuất kho có ký nhận'])
    return {**fields, **updates}


def _explain(btc, key='ORD-00655', mid='MCH-011', *, amendments=(), **opts):
    entry = btc[mid]
    return explain_policy(entry.context, entry.release, key, mode='live' if opts else 'off',
                          amendments=amendments, **opts)


def _claims(answer):
    return {c['topic']: c for c in answer['claims']}


def test_observed_penalty_is_not_an_entitlement(btc):
    answer = _explain(btc)
    assert answer['source'] == 'fallback' and answer['trace']['stop_reason'] == 'disabled'
    assert answer['guard'] is None
    assert answer['contracts'][0]['transaction_date'] == '2026-09-25'
    claims = _claims(answer)
    assert claims['fee']['sources'][0]['reference'] == 'CTR-0128'
    assert '1,50%' in claims['fee']['answer'] and '8,50%' in claims['fee']['answer']
    assert all(value in claims['deduction']['answer'] for value in ('15.000', '146.100', '131.100'))
    assert [s['reference'] for s in claims['deduction']['sources']] == ['STL-00513-006', 'ORD-00655']
    assert '10:31' in claims['deduction']['sources'][1]['excerpt']
    assert claims['right']['status'] == claims['deadline']['status'] == 'insufficient'
    assert all(c['missing'] and c['sources'] for c in (claims['right'], claims['deadline']))
    path, = answer['resolution_paths']
    assert path['deadline'] is None and path['reminder_on'] == '2026-12-02'
    assert not path['agreement_ids']
    assert path['decision']['allowed_actions'] == ['request_evidence']
    assert path['decision']['excluded_actions'] == [
        dict(action_code='dispute_penalty', reasons=['verify_penalty_basis', 'verify_penalty_deadline'])]
    json.dumps(answer, allow_nan=False)


def test_cod_net_holiday_and_grace_are_distinct_from_claim_deadline(btc):
    result = _explain(btc, 'ORD-00047', 'MCH-018')
    claims = _claims(result)
    assert result['contracts'][0]['contract_id'] == 'CTR-0211'
    assert all(value in claims['fee']['answer'] for value in ('436.000', '17.540', '418.460'))
    assert all(value in claims['settlement']['answer'] for value in ('03/09/2026', '14/09/2026', '15/09/2026'))
    assert claims['settlement']['sources'][-1]['reference'] == 'JNT|COD'
    assert result['resolution_paths'][0]['deadline'] is None
    waiting = _explain(btc, 'ORD-02186', 'MCH-018')['resolution_paths'][0]
    assert waiting['code'] == 'IN_TRANSIT' and waiting['reminder_on'] == '2026-12-04'
    assert waiting['deadline_status'] == 'not_applicable'


def test_customer_money_and_books_are_not_disputes(btc):
    path, = _explain(btc, 'ORD-00373')['resolution_paths']
    assert path['deadline_status'] == 'not_applicable'
    assert 'từng lần thu' in path['next_step'] and 'hoàn' in path['next_step']
    books = _explain(btc, 'BOOKS-STALE_FEE_SCHEDULE')
    change, = books['changes']
    assert change['previous']['reference'] == 'CTR-0118' and change['current']['reference'] == 'CTR-0119'
    assert change['differences'] == ['Phí xử lý từ 1,10% sang 1,50%']
    assert all(item['contract_id'] == 'CTR-0119' for item in books['contracts'])


@pytest.mark.parametrize('update', [
    {'status': 'draft'}, {'status': 'revoked'}, {'status': 'pending'}, {'approved_at': None},
    {'version': True}, {'merchant_id': 'MCH-018'}, {'contract_id': 'CTR-0129'}, {'code': 'CHARGEBACK'},
    {'provider_code': 'OTHER'}, {'effective_to': '2026-09-24'}, {'effective_from': '2026-09-26'},
    {'effective_from': 'bad date'}, {'reference': ''}, {'excerpt': ''},
])
def test_wrong_scope_unapproved_or_inapplicable_source_is_never_returned(btc, update):
    assert _explain(btc, amendments=[_agreement(**update)]) == _explain(btc)


def test_published_later_can_explain_historical_transaction_without_rewriting_money(btc):
    original = _explain(btc)
    addendum = _agreement(effective_from='2026-09-25', effective_to='2026-09-25')
    answer = _explain(btc, amendments=[addendum])
    assert answer['policy_id'] == original['policy_id'] and answer['release_id'] == original['release_id']
    assert answer['contracts'] == original['contracts']
    claims = _claims(answer)
    for topic in ('fee', 'deduction', 'settlement'):
        assert claims[topic] == _claims(original)[topic]
    assert claims['right']['status'] == 'insufficient' and 'bàn giao' in claims['right']['missing'][0]
    assert claims['deadline']['status'] == 'resolved'
    assert claims['deadline']['sources'][1]['reference'] == 'STL-00513'
    path, = answer['resolution_paths']
    assert path['deadline'] == '2026-10-08' and path['deadline_state'] == 'past'
    assert path['agreement_ids'] == ['A1'] and path['agreement_status'] == 'resolved'
    assert path['contact'] == addendum['contact'] and addendum['evidence'][0] in path['evidence']
    assert path['reminder_on'] == answer['as_of'] and 'ngoại lệ' in path['next_step']
    assert _explain(btc) == original


@pytest.mark.parametrize('event,days,expected,state', [
    ('settlement_date', 0, '2026-09-29', 'past'), ('delivered_at', 2, '2026-09-27', 'past'),
    ('expected_payout_date', 64, '2026-12-02', 'open'), ('due_with_grace', 64, '2026-12-03', 'open'),
    ('unverified', 10, None, 'unknown'), ('settlement_date', -1, None, 'unknown'),
    ('settlement_date', True, None, 'unknown'), (None, None, None, 'unknown'),
])
def test_calendar_inclusive_at_cutoff_and_no_invented_deadline(btc, event, days, expected, state):
    addendum = _agreement(deadline_event=event, deadline_days=days, day_type='calendar', penalty_basis='delivery')
    result = _explain(btc, amendments=[addendum])
    path, = result['resolution_paths']
    assert path['deadline'] == expected and path['deadline_state'] == state
    assert _claims(result)['right']['status'] == 'resolved'
    expected_action = 'dispute_penalty' if state == 'open' else 'request_evidence'
    assert path['decision']['allowed_actions'] == [expected_action]


def test_missing_trigger_does_not_start_a_clock(btc):
    addendum = _agreement(code='COD_NOT_REMITTED', merchant_id='MCH-018', contract_id='CTR-0211', penalty_basis=None)
    result = _explain(btc, 'ORD-00047', 'MCH-018', amendments=[addendum])
    assert _claims(result)['deadline']['status'] == 'insufficient'
    assert 'ngày lập bảng kê' in _claims(result)['deadline']['missing'][0]
    assert result['resolution_paths'][0]['deadline'] is None


def test_penalty_needs_a_documented_trigger_even_with_approved_delivery_terms(btc, monkeypatch):
    from backend.policy_agent import service as policy_agent

    original = policy_agent._order
    monkeypatch.setattr(policy_agent, '_order', lambda *args: replace(original(*args), statements=()))
    clause = _agreement(penalty_basis='delivery', deadline_days=90, day_type='calendar')
    path, = _explain(btc, amendments=[clause])['resolution_paths']
    decision = path['decision']
    assert path['deadline_start_missing'] and decision['deadline'] is None
    assert decision['allowed_actions'] == ['request_evidence']
    assert decision['excluded_actions'][0]['reasons'] == ['verify_deadline_start']
    assert any('ngày lập bảng kê' in item for item in decision['checklist'])


def test_conflicts_are_per_topic_and_independent_of_order(btc):
    a = _agreement()
    b = _agreement(agreement_id='A2', penalty_basis='delivery')
    result = _explain(btc, amendments=[a, b])
    assert result == _explain(btc, amendments=[b, a])
    assert _claims(result)['right']['status'] == 'conflict'
    assert _claims(result)['deadline']['status'] == 'resolved'
    assert result['resolution_paths'][0]['agreement_status'] == 'conflict'
    assert result['resolution_paths'][0]['decision']['allowed_actions'] == ['request_evidence']
    conflict = _explain(btc, amendments=[a, {**b, 'deadline_days': 8}])
    assert _claims(conflict)['deadline']['status'] == 'conflict'
    assert conflict['resolution_paths'][0]['deadline'] is None
    assert _claims(conflict)['fee']['status'] == 'resolved'


def test_comparison_includes_only_approved_same_contract_history(btc):
    old = _agreement(agreement_id='prior', effective_from='2026-01-01', effective_to='2026-08-31',
                     penalty_basis='delivery', deadline_days=3)
    draft = _agreement(agreement_id='private-draft', status='draft', deadline_days=4)
    result = _explain(btc, amendments=[old, _agreement(), draft])
    change, = result['changes']
    assert change['previous']['locator'] == 'prior' and change['current']['locator'] == 'A1'
    assert len(change['differences']) == 2
    assert 'private-draft' not in json.dumps(result)


def test_access_and_release_pins_are_checked_before_the_model(btc):
    entry = btc['MCH-011']
    llm = ScriptedLLM({})
    with pytest.raises(PermissionError):
        explain_policy(entry.context, btc['MCH-018'].release, 'ORD-00047', llm=llm)
    with pytest.raises(ValueError):
        resolve_policy(entry.context, replace(entry.release, may_activate=False), 'ORD-00655')
    with pytest.raises(ValueError):
        explain_policy(entry.context, replace(entry.release, input_versions={}), 'ORD-00655', llm=llm)
    with pytest.raises(KeyError):
        explain_policy(entry.context, entry.release, 'ORD-00047', llm=llm)
    assert not llm.calls


@pytest.mark.parametrize('score,source', [(0.0, 'ai'), (1.0, 'fallback')])
def test_ai_and_guard_receive_only_anonymous_facts(btc, monkeypatch, score, source):
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
    transmitted = []

    def score_output(data, questions):
        transmitted.append(data)
        return {key: score for key in questions}

    monkeypatch.setattr(output_guard, '_score', score_output)
    reply = {'summary': 'Cần xác minh giờ bàn giao cho hãng. Hãy kiểm tra xem có ngoại lệ về hạn tiếp nhận không.',
             'topics': ['right', 'deadline']}
    llm = ScriptedLLM({'policy': [reply]})
    addendum = _agreement()
    answer = _explain(btc, amendments=[addendum], llm=llm)
    assert len(llm.calls) == len(transmitted) == 1
    sent = json.dumps(llm.calls, ensure_ascii=False) + transmitted[0]
    for value in ('MCH-011', 'ORD-00655', 'CTR-0128', '15000', '15.000', '2026-09', 'SHOPEE',
                  addendum['document'], addendum['excerpt'], addendum['contact'], addendum['evidence'][0]):
        assert value not in sent
    assert answer['source'] == source
    assert answer['guard']['blocking'] == (source == 'fallback')
    assert answer['summary'] == (reply['summary'] if source == 'ai' else answer['fallback_summary'])
    assert answer['claims'] == _explain(btc, amendments=[addendum])['claims']


@pytest.mark.parametrize('reply,reason', [
    (TimeoutError(), 'timeout'), ({'claims': []}, 'validation_failed'),
    ({'summary': 'Hạn gửi khiếu nại là 18/12/2026.', 'topics': ['deadline']}, 'unsupported_claim'),
    ({'summary': 'Đơn này chắc chắn được bồi thường.', 'topics': ['right']}, 'unsupported_claim'),
    ({'summary': 'Khách nhận sớm nên sàn phạt sai và có nghĩa vụ hoàn tiền.', 'topics': ['right']}, 'unsupported_claim'),
    ({'summary': 'Khoản phạt hoàn toàn hợp lệ theo giờ giao khách.', 'topics': ['deduction']}, 'unsupported_claim'),
    ({'summary': 'Kiểm tra khoản tiền đã được hoàn.', 'topics': ['refund']}, 'validation_failed'),
])
def test_model_cannot_change_a_pin_invent_terms_or_expose_rejected_text(btc, reply, reason):
    llm = ScriptedLLM({'policy': [reply]})
    result = _explain(btc, llm=llm)
    assert result['source'] == 'fallback' and result['guard'] is None
    assert result['trace']['stop_reason'] == reason and len(llm.calls) == 1
    assert result['summary'] == result['fallback_summary']
    assert _claims(result) == _claims(_explain(btc))
