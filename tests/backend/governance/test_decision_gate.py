from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from backend.contracts import CaseRef, ResolutionProposal
from backend.governance import decision_review
from backend.governance.approval import list_approvals
from backend.governance.identity import Principal
from backend.resolution import api
from backend.resolution.binding import bind_proposal
from backend.resolution.lifecycle import InvalidTransition
from backend.shared_state.errors import VersionConflict
from backend.shared_state.zones import InMemoryZoneStore

MID, KEY = 'merchant', 'case'
ACCOUNTANT = Principal('a', 'Mai', {MID: 'accountant'})
OWNER = Principal('b', 'Ha', {MID: 'owner'})
RELEASE = SimpleNamespace(merchant_id=MID, release_id='release', may_activate=True,
                          as_of='2026-01-01T00:00:00+07:00')


def publish(store, version):
    ref = CaseRef(KEY, MID, RELEASE.release_id, [], [], 'COD_NOT_REMITTED', 'verified',
                  'short', 1_000_001, False, False)
    proposal = ResolutionProposal('proposal', KEY, version, 'claim_cod', 'claim', None, '', [], 'carrier',
                                  [], 1_000_001, 'net', 1, [], {}, {'message': f'draft {version}'},
                                  'fallback', ['claim_cod'])
    payload = dict(proposal.to_dict(), release_id=RELEASE.release_id, deadline=None, deadline_risk=False,
                   scope_key='scope', handoff_mode='send', finding_basis='facts',
                   decision_review=None)
    if version == 1:
        store.put('Z4b', 'HumanDisposition', MID, KEY,
                  dict(disposition='confirmed', actor=ACCOUNTANT.account_id, role='accountant', at=RELEASE.as_of,
                       finding_basis='facts'), 'investigation', 0)
    store.put('Z5', 'proposal', MID, KEY, payload, 'recovery', version - 1)
    bind_proposal(store, ref, [KEY], payload, ACCOUNTANT.account_id)
    return payload


@pytest.fixture
def gate(monkeypatch):
    check = Mock(return_value=False)
    monkeypatch.setattr(decision_review, 'blocks', check)
    return check


@pytest.mark.parametrize('step', [1, 2])
def test_enabling_review_prevents_each_unreviewed_signature_but_permits_rejection(monkeypatch, step):
    store = InMemoryZoneStore()
    publish(store, 1)
    if step == 2:
        monkeypatch.setattr(decision_review, 'mode', lambda: 'off')
        api.approve(store, MID, ACCOUNTANT, KEY, 1)
    monkeypatch.setattr(decision_review, 'mode', lambda: 'enforce')

    def decide(decision):
        if step == 2:
            return api.decide_step_two(store, RELEASE, OWNER, KEY, 'proposal', 1, decision, '')
        command = api.approve if decision == 'approve' else api.reject
        return command(store, MID, ACCOUNTANT, KEY, 1)

    with pytest.raises(VersionConflict, match='decision review'):
        decide('approve')
    assert len(list_approvals(store, MID, ACCOUNTANT, KEY, 1)) == step - 1
    assert len(store.outbox(MID, 'ApprovalRecorded')) == step - 1
    assert api.get_case(store, MID, KEY)['status'] == 'awaiting_approval'
    assert decide('reject').decision == 'reject'
    assert api.get_case(store, MID, KEY)['status'] == 'rejected'


def test_revised_draft_gets_its_own_review_and_independent_signatures(gate):
    store = InMemoryZoneStore()
    publish(store, 1)
    api.approve(store, MID, ACCOUNTANT, KEY, 1)
    revised = publish(store, 2)
    gate.return_value = True
    with pytest.raises(VersionConflict, match='decision review'):
        api.approve(store, MID, ACCOUNTANT, KEY, 2)
    gate.assert_called_with(revised)
    gate.return_value = False
    with pytest.raises(VersionConflict):
        api.approve(store, MID, OWNER, KEY, 1)
    with pytest.raises(PermissionError):
        api.approve(store, MID, OWNER, KEY, 2)
    assert api.approve(store, MID, ACCOUNTANT, KEY, 2).step == 1
    with pytest.raises(PermissionError):
        api.approve(store, MID, ACCOUNTANT, KEY, 2)
    with pytest.raises(InvalidTransition):
        api.handoff(store, MID, ACCOUNTANT, KEY, RELEASE)
    assert api.approve(store, MID, OWNER, KEY, 2).step == 2


def test_delayed_handoff_cannot_use_a_fully_signed_replacement(gate):
    store = InMemoryZoneStore()
    for version in (1, 2):
        publish(store, version)
        api.approve(store, MID, ACCOUNTANT, KEY, version)
        api.decide_step_two(store, RELEASE, OWNER, KEY, 'proposal', version, 'approve', '')
        assert api.get_case(store, MID, KEY)['status'] == 'approved'

    def send(expected):
        return api.handoff(store, MID, OWNER, KEY, RELEASE, expected_proposal=expected)

    for stale in (('proposal', 1), ('other', 2)):
        with pytest.raises(VersionConflict):
            send(stale)
    assert not store.list('Z6', 'HandoffRecord', MID)
    assert not store.outbox(MID, 'HandoffRecorded')
    receipt = send(('proposal', 2))
    assert receipt.simulated and receipt.proposal_version == 2
    assert receipt.package['message'] == 'draft 2'
    assert send(('proposal', 2)) == receipt
    with pytest.raises(VersionConflict):
        send(('proposal', 1))
    assert len(store.outbox(MID, 'HandoffRecorded')) == 1


@pytest.mark.parametrize('interrupted', [False, True])
def test_first_handoff_rechecks_review_and_an_interrupted_one_leaves_no_receipt(gate, monkeypatch, interrupted):
    store = InMemoryZoneStore()
    payload = publish(store, 1)
    api.approve(store, MID, ACCOUNTANT, KEY, 1)
    api.approve(store, MID, OWNER, KEY, 1)
    gate.reset_mock()
    gate.return_value = True
    with pytest.raises(VersionConflict, match='decision review'):
        api.handoff(store, MID, ACCOUNTANT, KEY, RELEASE)
    gate.assert_called_once_with(payload)
    assert api.get_case(store, MID, KEY)['status'] == 'approved'
    assert not store.list('Z6', 'HandoffRecord', MID)
    assert not store.outbox(MID, 'HandoffRecorded')

    gate.return_value = False
    if interrupted:
        with monkeypatch.context() as patch:
            patch.setattr(api, 'advance', Mock(side_effect=RuntimeError('interrupted')))
            with pytest.raises(RuntimeError, match='interrupted'):
                api.handoff(store, MID, ACCOUNTANT, KEY, RELEASE)
        # The receipt is rolled back with the transition, so a retry is a first handoff again.
        assert api.get_case(store, MID, KEY)['status'] == 'approved'
        assert not store.list('Z6', 'HandoffRecord', MID)
    api.handoff(store, MID, ACCOUNTANT, KEY, RELEASE)
    [entry] = store.list('Z6', 'HandoffRecord', MID)
    gate.reset_mock()
    gate.return_value = True
    assert api.handoff(store, MID, ACCOUNTANT, KEY, RELEASE).to_dict() == entry['payload']
    gate.assert_not_called()
    assert api.get_case(store, MID, KEY)['status'] == 'sent_simulated'
    assert len(store.outbox(MID, 'HandoffRecorded')) == 1
