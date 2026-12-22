from dataclasses import replace

import pytest

from backend.shared_state.errors import VersionConflict
from backend.contracts import Claim, ResolutionProposal
from backend.governance.approval import approval_requirement, list_approvals, record_approval, requirement_for
from backend.governance.authz import require
from backend.governance.consent import get_consent, grant_consent, revoke_consent
from backend.governance.identity import Principal
from backend.governance.validation import no_status_upgrade, validate_amounts, validate_claims
from backend.shared_state.zones import InMemoryZoneStore

MERCHANT = 'MCH-018'
CASE = 'ORD-TEST'
ACCOUNTANT = Principal('ACC-MAI', 'Mai', {MERCHANT: 'accountant'})
SECOND_ACCOUNTANT = Principal('ACC-KHOA', 'Khoa', {MERCHANT: 'accountant'})
OWNER = Principal('ACC-LEHA', 'Ha', {MERCHANT: 'owner'})
MANAGER = Principal('ACC-MANAGER', 'Manager', {MERCHANT: 'manager'})


def proposal(version: int = 1) -> ResolutionProposal:
    return ResolutionProposal('PROP-TEST', CASE, version, 'CLAIM', 'claim', None, '', [], 'partner', [],
                              1_000_001, 'net', 1, [], {}, None, 'fallback', ['CLAIM'])


@pytest.fixture
def store(monkeypatch):
    # Raw proposals with a recorded confirmation exercise approval roles and versions in isolation.
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    store = InMemoryZoneStore()
    store.put('Z5', 'proposal', MERCHANT, CASE, dict(proposal().to_dict(), finding_basis='facts'), 'recovery', 0)
    store.put('Z4b', 'HumanDisposition', MERCHANT, CASE, dict(
        disposition='confirmed', role='accountant', actor='ACC-MAI', at='2026-12-02T10:00:00+07:00',
        finding_basis='facts'), 'investigation', 0)
    return store


def test_cross_merchant_read_and_approval_denied(store):
    foreign = 'MCH-011'
    with pytest.raises(PermissionError):
        require(ACCOUNTANT, foreign, 'read')
    with pytest.raises(PermissionError):
        record_approval(store, foreign, ACCOUNTANT, CASE, 1, 'approve')


@pytest.mark.parametrize('principal', [OWNER, MANAGER])
def test_wrong_role_cannot_fill_first_of_two_slots(store, principal):
    with pytest.raises(PermissionError):
        record_approval(store, MERCHANT, principal, CASE, 1, 'approve')
    assert list_approvals(store, MERCHANT, ACCOUNTANT, CASE, 1) == []


@pytest.mark.parametrize('second', [OWNER, SECOND_ACCOUNTANT])
def test_signers_must_be_distinct_and_decision_is_final(store, second):
    first = record_approval(store, MERCHANT, ACCOUNTANT, CASE, 1, 'approve')
    with pytest.raises(PermissionError, match='different person'):
        record_approval(store, MERCHANT, replace(ACCOUNTANT, name='Renamed'), CASE, 1, 'approve')
    final = record_approval(store, MERCHANT, second, CASE, 1, 'approve')
    assert (first.step, final.step) == (1, 2)
    assert [row['action'] for row in store.audit_trail(MERCHANT, CASE)] == ['approval_recorded'] * 2
    with pytest.raises(VersionConflict, match='already decided'):
        record_approval(store, MERCHANT, SECOND_ACCOUNTANT if second == OWNER else OWNER, CASE, 1, 'approve')


def test_stale_approval_does_not_publish_to_the_new_version(store):
    record_approval(store, MERCHANT, ACCOUNTANT, CASE, 1, 'approve')
    store.put('Z5', 'proposal', MERCHANT, CASE, proposal(2).to_dict(), 'recovery', 1)
    with pytest.raises(VersionConflict, match='not active'):
        record_approval(store, MERCHANT, OWNER, CASE, 1, 'approve')
    assert list_approvals(store, MERCHANT, ACCOUNTANT, CASE, 2) == []


@pytest.mark.parametrize('purpose', ['financing_share', 'bank_service_offer'])
def test_only_owner_can_grant_and_revoke_consent(store, purpose):
    with pytest.raises(PermissionError):
        grant_consent(store, MERCHANT, ACCOUNTANT, purpose)
    assert get_consent(store, MERCHANT, OWNER, purpose) is None
    grant_consent(store, MERCHANT, OWNER, purpose)
    with pytest.raises(PermissionError):
        revoke_consent(store, MERCHANT, ACCOUNTANT, purpose)
    assert revoke_consent(store, MERCHANT, OWNER, purpose).revoked_at is not None


def test_approval_threshold_and_engine_authority():
    boundary = replace(proposal(), recoverable_vnd=1_000_000)
    assert approval_requirement(boundary)['approvers_required'] == 1
    assert approval_requirement(replace(boundary, involves_books=True))['approvers_required'] == 2
    assert approval_requirement(replace(boundary, action_kind='book_correction'))['approvers_required'] == 2
    # A document request moves no money and writes no entry, so one signer is enough even on a books obligation.
    question = replace(boundary, action_kind='request_data', recoverable_vnd=0, involves_books=True)
    assert approval_requirement(question)['approvers_required'] == 1
    assert approval_requirement(replace(question, recoverable_vnd=1))['approvers_required'] == 2
    claim = Claim('Engine amount is 100', 'PAY-TEST', 'amount', 'eq', 100, 'supporting')
    accepted, rejected = validate_claims([claim, replace(claim, value=101), replace(claim, ref='OTHER')],
                                         {'PAY-TEST': {'amount': 100}})
    assert accepted == [claim]
    assert [item['reason'] for item in rejected] == ['relation_not_supported', 'ref_not_allowed']

def test_default_demo_principal_cannot_approve_or_consent(store):
    from backend.governance.identity import resolve_principal

    class Accounts:
        def get_account(self, account_id):
            return dict(account_id=account_id, name='Demo owner', merchants=[
                dict(merchant_id=MERCHANT, access='owner')])

    with pytest.raises(PermissionError):
        resolve_principal(Accounts(), None)
    implicit = Principal('owner', 'Demo owner', {MERCHANT: 'owner'}, explicit=False)
    with pytest.raises(PermissionError, match='explicit demo'):
        grant_consent(store, MERCHANT, implicit, 'financing_share')
    with pytest.raises(PermissionError, match='explicit demo'):
        record_approval(store, MERCHANT, implicit, CASE, 1, 'approve')
    assert grant_consent(store, MERCHANT, resolve_principal(Accounts(), 'owner'), 'financing_share')

def test_approval_narrative_never_reaches_storage(store):
    note = 'Avery Example lives at 41 Private Grove'
    record = record_approval(store, MERCHANT, ACCOUNTANT, CASE, 1, 'approve', note)
    assert record.note == '[redacted]'
    assert 'Private Grove' not in str(store.list('Z9', 'approvals', MERCHANT))
    assert validate_amounts({'amount': 100}, {'amount': 100})
    assert not validate_amounts({'amount': 101}, {'amount': 100})
    assert not no_status_upgrade('suspected', 'verified')


def test_threshold_uses_whole_obligation_and_distinct_parts(store):
    from backend.recovery.actions import Action, Option
    from backend.financial_intelligence.model import Obligation
    from types import SimpleNamespace

    def required(amount, books=False):
        return approval_requirement(replace(proposal(), recoverable_vnd=amount,
                                            involves_books=books))['approvers_required']

    assert required(1_000_000) == 1
    assert required(1_000_001) == required(0, True) == 2
    first = Obligation('A', MERCHANT, 'claim', 'partner', 600000, 'net', (), (), False, False)
    second = replace(first, obligation_id='B', amount_vnd=400001)
    option = Option(Action('CLAIM', 'claim', 'claim', 'net', False), (first, second))
    assert required(option.amount_vnd) == 2
    full = replace(first, amount_vnd=1_200_000)
    release = SimpleNamespace(merchant_id=MERCHANT, release_id='R', obligations=(full,))
    split = dict(replace(proposal(2), recoverable_vnd=600000).to_dict(),
                 release_id='R', obligation_ids=['A'], obligation_versions={'A': full.version}, finding_basis='facts')
    store.put('Z5', 'proposal', MERCHANT, CASE, split, 'recovery', 1)
    with pytest.raises(VersionConflict, match='complete obligations'):
        record_approval(store, MERCHANT, ACCOUNTANT, CASE, 2, 'approve', release=release)


def test_parts_of_one_case_or_obligation_share_the_two_signer_threshold(store):
    def part(version, amount, oid, **changes):
        return dict(replace(proposal(version), recoverable_vnd=amount, responsible_party='JNT').to_dict(),
                    obligation_ids=[oid], finding_basis='facts', **changes)

    def required(plan):
        rule = requirement_for(store, MERCHANT, plan)
        return rule['approvers_required'], rule['reason'], rule.get('total_vnd')

    single = part(3, 600_000, 'B')
    assert required(single)[0] == 1
    # A sibling part the case still offers counts, another action or partner does not.
    offer = dict(option_id='o', action_code=single['action_code'], counterparty='JNT', amount_vnd=400_001,
                 obligation_ids=['A'])
    assert required(dict(single, scoped_options=[offer])) == (2, 'related_total_above_threshold', 1_000_001)
    assert required(dict(single, scoped_options=[dict(offer, amount_vnd=400_000)]))[0] == 1
    assert required(dict(single, scoped_options=[dict(offer, counterparty='GHN')]))[0] == 1
    # So does a part already handed off, until that handoff is known to have failed.
    store.put('Z5', 'proposal', MERCHANT, CASE, part(2, 500_000, 'A'), 'recovery', 1)
    store.put('Z6', 'HandoffRecord', MERCHANT, 'H', dict(handoff_id='H', case_key=CASE, proposal_version=2),
              'resolution', 0)
    assert required(single) == (2, 'related_total_above_threshold', 1_100_000)
    assert required(dict(single, scoped_options=[offer]))[2] == 1_100_000  # the same part is not counted twice
    store.put('Z5', 'proposal', MERCHANT, CASE, single, 'recovery', 2)
    first = record_approval(store, MERCHANT, ACCOUNTANT, CASE, 3, 'approve')
    assert first.step == 1
    with pytest.raises(PermissionError):
        record_approval(store, MERCHANT, ACCOUNTANT, CASE, 3, 'approve')
    store.put('Z6', 'CaseLifecycle', MERCHANT, CASE, dict(prior_handoffs=['H'], live_handoffs=['H']),
              'resolution', 0)
    assert required(single)[2] == 1_100_000  # The case reopened, but nobody knows that this part failed.
    store.put('Z6', 'CaseLifecycle', MERCHANT, CASE, dict(prior_handoffs=['H']), 'resolution', 1)
    assert required(single)[0] == 1
