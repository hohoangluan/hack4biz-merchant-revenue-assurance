from dataclasses import replace
from datetime import date, datetime

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.db_client import VersionConflict
from backend.contracts.cases import case_refs
from backend.governance.identity import Principal
from backend.recovery import api as recovery
from backend.recovery.context import bind_context
from backend.resolution import api as resolution
from backend.resolution.handoff import SIMULATION_LABEL
from backend.resolution.lifecycle import InvalidTransition
from backend.shared_state.zones import InMemoryZoneStore


def test_cod_overdue_uses_net_obligation(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    result = recovery.propose(store, ctx, release, 'ORD-00047', None, ctx.as_of)
    obligation = next(item for item in bind_context(ctx, release, 'ORD-00047').obligations
                      if item.kind == 'collect_from_partner')
    assert result.action_kind == 'claim' and result.amount_basis == 'net'
    assert result.recoverable_vnd == obligation.amount_vnd == 418_460
    assert result.responsible_party == obligation.counterparty
    assert result.approval_requirement['approvers_required'] == 1
    assert resolution.get_case(store, ctx.merchant_id, result.case_key)['status'] == 'awaiting_approval'
    assert len(store.outbox(ctx.merchant_id, 'ResolutionPlanProposed')) == 1


def test_duplicate_capture_uses_customer_gross_and_tops_queue(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-011']
    resolution.sync_cases(store, release)
    result = recovery.propose(store, ctx, release, 'ORD-00373', None, ctx.as_of)
    assert (result.action_kind, result.amount_basis, result.recoverable_vnd) == ('refund', 'gross', 931_000)
    assert result.priority_rank == 1
    assert resolution.queue(store, ctx.merchant_id)[0]['case_ref']['customer_money'] is True


def test_in_transit_no_chase_or_approval(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    result = recovery.propose(store, ctx, release, 'ORD-02186', None, ctx.as_of)
    assert result.action_kind == 'wait_and_recheck'
    assert set(result.valid_actions) <= {'wait_and_recheck', 'no_action'}
    assert date.fromisoformat(result.recheck_on) == date(2026, 12, 4)
    assert result.recoverable_vnd == result.approval_requirement['approvers_required'] == 0
    assert resolution.get_case(store, ctx.merchant_id, result.case_key)['status'] == 'watching'


@pytest.mark.parametrize(('invalid_action', 'amount'), [(True, 418_460), (False, 1)])
def test_agent_cannot_select_unlisted_action_or_change_amount(demo, monkeypatch, invalid_action, amount):
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    baseline = recovery.propose(store, ctx, release, 'ORD-00047', ScriptedLLM({}), ctx.as_of)
    output = dict(action_code='invalid' if invalid_action else baseline.action_code,
                  recoverable_vnd=amount, amount_basis='net', rationale='evidence_ready',
                  knowledge_cited=[])
    llm = ScriptedLLM({'recovery': [output]})
    result = recovery.propose(store, ctx, release, 'ORD-00047', llm, ctx.as_of)
    assert len(llm.calls) == 1
    assert result.source == 'fallback'
    assert result.action_code == baseline.action_code and result.recoverable_vnd == 418_460
    assert result.version == baseline.version + 1
    assert len(resolution.queue(store, ctx.merchant_id)) == 1


def test_exact_active_version_two_distinct_signers_and_simulated_progress(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    mid, key = ctx.merchant_id, 'ORD-00047'
    ids = {item.obligation_id for item in bind_context(ctx, release, key).obligations
           if item.kind == 'collect_from_partner'}
    release = replace(release, obligations=[replace(item, amount_vnd=1_000_001) if item.obligation_id in ids else item
                                           for item in release.obligations])
    maker = Principal('acc-first', 'First Accountant', {mid: 'accountant'})
    owner = Principal('acc-owner', 'Owner', {mid: 'owner'})
    other = Principal('acc-other', 'Other Store', {'elsewhere': 'accountant'})
    first = recovery.propose(store, ctx, release, key, None, ctx.as_of)
    assert first.approval_requirement['approvers_required'] == 2
    resolution.approve(store, mid, maker, key, first.version)
    second = recovery.propose(store, ctx, release, key, None, ctx.as_of)
    with pytest.raises(VersionConflict):
        resolution.approve(store, mid, maker, key, first.version)
    with pytest.raises(PermissionError):
        resolution.approve(store, mid, other, key, second.version)
    with pytest.raises(PermissionError):
        resolution.approve(store, mid, owner, key, second.version)
    resolution.approve(store, mid, maker, key, second.version)
    with pytest.raises(PermissionError):
        resolution.approve(store, mid, maker, key, second.version)
    with pytest.raises(InvalidTransition):
        resolution.handoff(store, mid, maker, key, release)
    resolution.approve(store, mid, owner, key, second.version)
    sent = resolution.handoff(store, mid, maker, key, release)
    assert sent.mode == 'sent_simulated' and sent.simulated and sent.label == SIMULATION_LABEL
    assert resolution.handoff(store, mid, maker, key, release) == sent
    assert len(store.outbox(mid, 'HandoffRecorded')) == 1
    reported = resolution.report_progress(store, mid, maker, key, 'partner_reported_paid', 'buyer identity')
    assert reported['simulated'] and 'buyer identity' not in reported['note']
    case = resolution.get_case(store, mid, key, maker)
    assert case['status'] == 'awaiting_response' and len(case['approvals']) == 2 and case['outcome'] is None


def test_receipt_before_handoff_is_not_recovery(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    mid, key = ctx.merchant_id, 'ORD-00047'
    maker = Principal('acc', 'Accountant', {mid: 'accountant'})
    proposal = recovery.propose(store, ctx, release, key, None, ctx.as_of)
    resolution.approve(store, mid, maker, key, proposal.version)
    handed = resolution.handoff(store, mid, maker, key, release,
                                at=datetime.fromisoformat('2026-12-05T10:00:00+07:00'))
    selected = store.get('Z5', 'proposal', mid, key)
    obligations = selected['obligation_ids']
    event = dict(event='OutcomeVerified', merchant_id=mid, release_id='follow-up', case_key=key,
                 obligation_ids=obligations, amount_vnd=proposal.recoverable_vnd, remaining_vnd=0,
                 evidence_refs=['bank_statement:credit'], effective_at='2026-12-04T14:00:00+07:00',
                 request_ref=handed.handoff_id, simulated=True)
    newer = replace(release, release_id='follow-up', as_of='2026-12-06T23:59:59+07:00', event_intents=[event],
                    obligations=[item for item in release.obligations if item.obligation_id not in obligations])
    [case] = resolution.evaluate_outcomes(store, newer)
    assert case['status'] == 'resolved' and case['outcome_attribution'] == 'self_arrived'
    assert case['outcome']['recovered_vnd'] == 0 and case['outcome']['simulated']
    assert resolution.evaluate_outcomes(store, newer) == []
    assert len(store.outbox(mid, 'CaseOutcomeRecorded')) == 1


def test_book_correction_requires_two_signers_even_below_threshold(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-011']
    cases = [item for item in case_refs(release) if item.money_state == 'books_only']
    for ref in cases:
        result = recovery.propose(store, ctx, release, ref.case_key, None, ctx.as_of)
        if result.action_kind == 'book_correction' and result.recoverable_vnd <= 1_000_000:
            assert result.involves_books
            assert result.approval_requirement == {'approvers_required': 2, 'reason': 'books_change'}
            return
    pytest.fail('expected a record-backed sub-threshold book correction')


def test_due_watch_reopens_without_recording_a_recovery(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    key = 'ORD-02186'
    recovery.propose(store, ctx, release, key, None, ctx.as_of)
    newer = replace(release, release_id='later-cut', as_of='2026-12-04T23:59:59+07:00')
    [case] = resolution.evaluate_outcomes(store, newer)
    assert case['status'] == 'reopened' and case['outcome'] is None
    assert not store.outbox(ctx.merchant_id, 'CaseOutcomeRecorded')
