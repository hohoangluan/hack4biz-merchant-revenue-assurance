"""Policy Engine lookups: scope, version in force on the event date, conflicts and unknown deadlines."""
from dataclasses import replace
from datetime import date, datetime
import json
import socket

import pytest

from backend.agents import gemini_decision
from backend.agents.llm import OpenAICompatibleLLM
from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.contracts.cases import case_refs
from backend.policy_catalog.resolver import LOOKUPS
from backend.policy_engine import service
from backend.policy_engine.service import resolve_policy
from backend.shared_state.zones import InMemoryZoneStore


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


def _resolve(btc, key='ORD-00655', mid='MCH-011', *, amendments=()):
    entry = btc[mid]
    return resolve_policy(entry.context, entry.release, key, amendments=amendments)


def _claims(answer):
    return {c['topic']: c for c in answer['claims']}


def test_observed_penalty_is_not_an_entitlement(btc):
    answer = _resolve(btc)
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
    result = _resolve(btc, 'ORD-00047', 'MCH-018')
    claims = _claims(result)
    assert result['contracts'][0]['contract_id'] == 'CTR-0211'
    assert all(value in claims['fee']['answer'] for value in ('436.000', '17.540', '418.460'))
    assert all(value in claims['settlement']['answer'] for value in ('03/09/2026', '14/09/2026', '15/09/2026'))
    assert claims['settlement']['sources'][-1]['reference'] == 'JNT|COD'
    assert result['resolution_paths'][0]['deadline'] is None
    waiting = _resolve(btc, 'ORD-02186', 'MCH-018')['resolution_paths'][0]
    assert waiting['code'] == 'IN_TRANSIT' and waiting['reminder_on'] == '2026-12-04'
    assert waiting['deadline_status'] == 'not_applicable'


def test_customer_money_and_books_are_not_disputes(btc):
    path, = _resolve(btc, 'ORD-00373')['resolution_paths']
    assert path['deadline_status'] == 'not_applicable'
    assert 'từng lần thu' in path['next_step'] and 'hoàn' in path['next_step']
    books = _resolve(btc, 'BOOKS-STALE_FEE_SCHEDULE')
    change, = books['changes']
    assert change['previous']['reference'] == 'CTR-0118' and change['current']['reference'] == 'CTR-0119'
    assert change['differences'] == ['Phí xử lý từ 1,10% sang 1,50%']
    assert all(item['contract_id'] == 'CTR-0119' for item in books['contracts'])


@pytest.mark.parametrize('update', [
    {'status': 'draft'}, {'status': 'revoked'}, {'status': 'pending'}, {'approved_at': None},
    {'version': True}, {'merchant_id': 'MCH-018'}, {'contract_id': 'CTR-0129'}, {'code': 'CHARGEBACK'},
    {'provider_code': 'OTHER'}, {'effective_from': 'bad date'}, {'reference': ''}, {'excerpt': ''},
])
def test_wrong_scope_unapproved_or_inapplicable_source_is_never_returned(btc, update):
    assert _resolve(btc, amendments=[_agreement(**update)]) == _resolve(btc)


def test_published_later_can_explain_historical_transaction_without_rewriting_money(btc):
    original = _resolve(btc)
    addendum = _agreement(effective_from='2026-09-25', effective_to='2026-09-25')
    answer = _resolve(btc, amendments=[addendum])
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
    assert _resolve(btc) == original


@pytest.mark.parametrize('event,days,expected,state', [
    ('settlement_date', 0, '2026-09-29', 'past'), ('delivered_at', 2, '2026-09-27', 'past'),
    ('expected_payout_date', 64, '2026-12-02', 'open'), ('due_with_grace', 64, '2026-12-03', 'open'),
    ('unverified', 10, None, 'unknown'), ('settlement_date', -1, None, 'unknown'),
    ('settlement_date', True, None, 'unknown'), (None, None, None, 'unknown'),
])
def test_calendar_inclusive_at_cutoff_and_no_invented_deadline(btc, event, days, expected, state):
    addendum = _agreement(deadline_event=event, deadline_days=days, day_type='calendar', penalty_basis='delivery')
    result = _resolve(btc, amendments=[addendum])
    path, = result['resolution_paths']
    assert path['deadline'] == expected and path['deadline_state'] == state
    assert _claims(result)['right']['status'] == 'resolved'
    expected_action = 'dispute_penalty' if state == 'open' else 'request_evidence'
    assert path['decision']['allowed_actions'] == [expected_action]


def test_missing_trigger_does_not_start_a_clock(btc):
    addendum = _agreement(code='COD_NOT_REMITTED', merchant_id='MCH-018', contract_id='CTR-0211', penalty_basis=None)
    result = _resolve(btc, 'ORD-00047', 'MCH-018', amendments=[addendum])
    assert _claims(result)['deadline']['status'] == 'insufficient'
    assert 'ngày lập bảng kê' in _claims(result)['deadline']['missing'][0]
    assert result['resolution_paths'][0]['deadline'] is None


def test_penalty_needs_a_documented_trigger_even_with_approved_delivery_terms(btc, monkeypatch):
    original = service._order
    monkeypatch.setattr(service, '_order', lambda *args: replace(original(*args), statements=()))
    clause = _agreement(penalty_basis='delivery', deadline_days=90, day_type='calendar')
    path, = _resolve(btc, amendments=[clause])['resolution_paths']
    decision = path['decision']
    assert path['deadline_start_missing'] and decision['deadline'] is None
    assert decision['allowed_actions'] == ['request_evidence']
    assert decision['excluded_actions'][0]['reasons'] == ['verify_deadline_start']
    assert any('ngày lập bảng kê' in item for item in decision['checklist'])


def test_conflicts_are_per_topic_and_independent_of_order(btc):
    a = _agreement()
    b = _agreement(agreement_id='A2', penalty_basis='delivery')
    result = _resolve(btc, amendments=[a, b])
    assert result == _resolve(btc, amendments=[b, a])
    assert _claims(result)['right']['status'] == 'conflict'
    assert _claims(result)['deadline']['status'] == 'resolved'
    assert result['resolution_paths'][0]['agreement_status'] == 'conflict'
    assert result['resolution_paths'][0]['decision']['allowed_actions'] == ['request_evidence']
    conflict = _resolve(btc, amendments=[a, {**b, 'deadline_days': 8}])
    assert _claims(conflict)['deadline']['status'] == 'conflict'
    assert conflict['resolution_paths'][0]['deadline'] is None
    assert _claims(conflict)['fee']['status'] == 'resolved'


def test_comparison_includes_only_approved_same_contract_history(btc):
    old = _agreement(agreement_id='prior', effective_from='2026-01-01', effective_to='2026-08-31',
                     penalty_basis='delivery', deadline_days=3)
    draft = _agreement(agreement_id='private-draft', status='draft', deadline_days=4)
    result = _resolve(btc, amendments=[old, _agreement(), draft])
    change, = result['changes']
    assert change['previous']['locator'] == 'prior' and change['current']['locator'] == 'A1'
    assert len(change['differences']) == 2
    assert 'private-draft' not in json.dumps(result)


def test_access_and_release_pins_are_checked_before_any_lookup(btc):
    entry = btc['MCH-011']
    with pytest.raises(PermissionError):
        resolve_policy(entry.context, btc['MCH-018'].release, 'ORD-00047')
    with pytest.raises(ValueError):
        resolve_policy(entry.context, replace(entry.release, may_activate=False), 'ORD-00655')
    with pytest.raises(ValueError):
        resolve_policy(entry.context, replace(entry.release, input_versions={}), 'ORD-00655')
    with pytest.raises(KeyError):
        resolve_policy(entry.context, entry.release, 'ORD-00047')


def _with_terms(entry, change):
    """The same released case under other contract rows. The policy id stays, so the release pin still holds."""
    policy = replace(entry.context.policy, contracts=tuple(change(entry.context.policy.contracts)))
    return replace(entry.context, policy=policy)


def _versions(**dates):
    return lambda rows: [replace(t, **dates) if t.contract_id == 'CTR-0128' else t for t in rows]


@pytest.mark.parametrize('dates', [
    dict(effective_from=date(2026, 9, 25)), dict(effective_to=date(2026, 9, 25)),
    dict(effective_from=date(2026, 9, 25), effective_to=date(2026, 9, 25)),
])
def test_first_and_last_effective_days_are_inside_the_contract(btc, dates):
    entry = btc['MCH-011']
    answer = resolve_policy(_with_terms(entry, _versions(**dates)), entry.release, 'ORD-00655')
    fee = _claims(answer)['fee']
    assert fee['lookup'] == fee['status'] == 'resolved'
    term = fee['sources'][0]
    assert term['reference'] == 'CTR-0128' and term['version'] and term['locator']
    assert term['effective_from'] == dates.get('effective_from', date(2026, 1, 1)).isoformat()
    assert term['effective_to'] == ('2026-09-25' if 'effective_to' in dates else None)


@pytest.mark.parametrize('change,lookup,text', [
    (_versions(effective_to=date(2026, 9, 24)), 'expired', 'hết hiệu lực sau ngày 24/09/2026'),
    (_versions(effective_from=date(2026, 9, 26)), 'not_effective', 'có hiệu lực từ ngày 26/09/2026'),
    (lambda rows: [t for t in rows if t.contract_id != 'CTR-0128'], 'not_found', 'Chưa có biểu phí'),
    (lambda rows: [*rows, *(replace(t, contract_id='CTR-NEW', effective_from=date(2026, 9, 1))
                            for t in rows if t.contract_id == 'CTR-0128')], 'conflict', 'cùng hiệu lực'),
])
def test_no_single_version_on_the_event_date_is_reported_and_never_priced(btc, change, lookup, text):
    entry = btc['MCH-011']
    answer = resolve_policy(_with_terms(entry, change), entry.release, 'ORD-00655', amendments=[_agreement()])
    fee = _claims(answer)['fee']
    assert fee['lookup'] == lookup and fee['status'] != 'resolved' and fee['missing'] and text in fee['answer']
    assert not answer['contracts'] and 'settlement' not in _claims(answer)
    # Without a contract on that date, its addendum cannot supply a right or a deadline either.
    path, = answer['resolution_paths']
    assert not path['agreement_ids'] and path['agreement_lookup'] == 'unknown'
    assert path['deadline'] is None and path['deadline_state'] == 'unknown'
    assert path['decision']['allowed_actions'] == ['request_evidence']


def test_version_lookup_uses_the_date_the_route_and_the_merchant(btc):
    policy = btc['MCH-011'].context.policy
    term = next(t for t in policy.contracts if t.contract_id == 'CTR-0128')
    old = replace(term, contract_id='OLD', effective_from=date(2026, 1, 1), effective_to=date(2026, 3, 31))
    new = replace(term, contract_id='NEW', effective_from=date(2026, 5, 1), effective_to=None)
    foreign = replace(term, contract_id='FOREIGN', merchant_id='MCH-018', effective_from=date(2026, 1, 1))
    policy = replace(policy, contracts=(new, foreign, old))

    def find(day, mid='MCH-011', provider=term.provider_code):
        found = policy.resolve(mid, provider, term.method_code, day)
        return found.status, [t.contract_id for t in found.candidates], [t.contract_id for t in found.nearest]

    assert find(date(2026, 3, 31)) == ('resolved', ['OLD'], [])
    assert find(date(2026, 5, 1)) == ('resolved', ['NEW'], [])
    for gap in (date(2026, 4, 1), date(2026, 4, 30)):
        assert find(gap) == ('expired', [], ['OLD'])
    assert find(date(2025, 12, 31)) == ('not_effective', [], ['OLD'])
    assert find(date(2026, 3, 31), provider='OTHER') == ('not_found', [], [])
    assert find(date(2026, 3, 31), mid='MCH-999') == ('not_found', [], [])


@pytest.mark.parametrize('dates,lookup', [
    (dict(effective_to='2026-09-24'), 'expired'), (dict(effective_from='2026-09-26'), 'not_effective')])
def test_addendum_outside_the_event_date_is_named_as_such_and_not_applied(btc, dates, lookup):
    answer, plain = _resolve(btc, amendments=[_agreement(**dates)]), _resolve(btc)
    assert _claims(answer)['right']['lookup'] == lookup and _claims(plain)['right']['lookup'] == 'not_found'
    path, base = answer['resolution_paths'][0], plain['resolution_paths'][0]
    assert dict(path, agreement_lookup='not_found') == base
    assert 'Đối soát miền Nam' not in json.dumps(answer, ensure_ascii=False)


@pytest.mark.parametrize('dates', [dict(effective_to='2026-09-25'), dict(effective_from='2026-09-25')])
def test_addendum_applies_on_its_first_and_last_day(btc, dates):
    answer = _resolve(btc, amendments=[_agreement(**dates)])
    assert _claims(answer)['right']['lookup'] == 'resolved' and _claims(answer)['deadline']['lookup'] == 'resolved'
    source = answer['resolution_paths'][0]['sources'][0]
    assert source['reference'] == 'Điều a' and source['version'] == '1'
    assert {k: source[k] for k in dates} == dates


def test_missing_or_conflicting_deadline_stays_unknown(btc):
    without = _agreement(deadline_event=None, deadline_days=None)
    claim = _claims(_resolve(btc, amendments=[without]))['deadline']
    assert claim['lookup'] == 'unknown' and claim['missing'] and 'Hạn đến' not in claim['answer']
    pair = [_agreement(), _agreement(agreement_id='A2', deadline_days=9)]
    path, = _resolve(btc, amendments=pair)['resolution_paths']
    assert path['deadline'] is None and path['deadline_state'] == 'unknown'
    assert path['agreement_lookup'] == path['deadline_status'] == 'conflict'


def test_contract_and_settlement_table_that_disagree_are_both_reported(btc):
    entry = btc['MCH-018']
    policy = entry.context.policy
    contracts = tuple(replace(t, sla_business_days=t.sla_business_days - 2) if t.contract_id == 'CTR-0211' else t
                      for t in policy.contracts)
    ctx = replace(entry.context, policy=replace(policy, contracts=contracts))
    claim = _claims(resolve_policy(ctx, entry.release, 'ORD-00047'))['settlement']
    assert claim['status'] == claim['lookup'] == 'conflict' and claim['missing']
    assert {'CTR-0211', 'JNT|COD'} <= {source['reference'] for source in claim['sources']}
    assert _claims(_resolve(btc, 'ORD-00047', 'MCH-018'))['settlement']['lookup'] == 'resolved'


def test_every_lookup_works_with_no_model_and_no_network(btc, monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError('the engine must not leave the process')

    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
    monkeypatch.setattr(OpenAICompatibleLLM, 'complete', refuse)
    monkeypatch.setattr(gemini_decision, 'score_checks', refuse)
    monkeypatch.setattr(socket, 'socket', refuse)
    entry, store = btc['MCH-011'], InMemoryZoneStore()
    for case in case_refs(entry.release, entry.context):
        claims = resolve_policy(entry.context, entry.release, case.case_key)['claims']
        assert claims and {claim['lookup'] for claim in claims} <= set(LOOKUPS)
    answer = resolve_policy(entry.context, entry.release, 'ORD-00655', amendments=[_agreement()])
    assert {claim['lookup'] for claim in answer['claims']} <= set(LOOKUPS)
    assert service.test_hypothesis(store, entry.context, entry.release, 'ORD-00655')['hypothesis_tests']
    route, = service.query_recovery_policy(store, entry.context, entry.release, 'ORD-00655')['resolution_paths']
    assert route['decision']['allowed_actions'] == ['request_evidence']
