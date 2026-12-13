"""Merchant-scoped C06 lifecycle commands and projections."""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timezone
from typing import Literal

from backend.agents.pii import mask_pii
from backend.api.db_client import VersionConflict
from backend.contracts import ApprovalRecord, CaseRef, ResolutionProposal
from backend.contracts.cases import case_refs
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.model import FinancialStateRelease
from backend.governance.approval import approval_requirement, list_approvals, record_approval
from backend.governance.authz import require
from backend.governance.identity import Principal
from backend.recovery.context import case_order_ids
from backend.recovery.policy import response_deadline
from backend.recovery.priority import priority_key
from backend.shared_state.zones import ZoneStore

from .binding import MONITORING, PROPOSAL_KIND, proposal_guard
from .handoff import SIMULATION_LABEL, HandoffRecord, handoff_id
from .lifecycle import CASE_KIND, HANDOFF_KIND, InvalidTransition, advance, merchant_lock, open_case
from .outcome import classify, recheck_due, verified_outcome


def sync_cases(store: ZoneStore, release: FinancialStateRelease) -> list[dict]:
    """Register each current C02 exception once before exposing the queue."""
    if not release.may_activate:
        return []
    by_key = {item.finding_key: item for item in release.findings}
    rows = []
    with merchant_lock(release.merchant_id):
        for ref in case_refs(release):
            if not (ref.finding_keys or ref.obligation_ids):
                continue
            deadline, tracked = response_deadline(tuple(by_key[key] for key in ref.finding_keys))
            rows.append(open_case(store, ref, case_order_ids(ref, release),
                                  deadline=deadline.isoformat() if deadline else None,
                                  deadline_risk=tracked)['payload'])
    return rows


def queue(store: ZoneStore, merchant_id: str) -> list[dict]:
    rows = [item['payload'] for item in store.list('Z6', CASE_KIND, merchant_id)]
    return sorted((row for row in rows if row['status'] != 'resolved'), key=lambda row: priority_key(
        CaseRef.from_dict(row['case_ref']), row['deadline'], row['deadline_risk']))


def _case(store: ZoneStore, merchant_id: str, case_key: str) -> dict:
    entry = store.get_entry('Z6', CASE_KIND, merchant_id, case_key)
    if entry is None:
        raise KeyError('unknown case')
    return entry


def get_case(store: ZoneStore, merchant_id: str, case_key: str, principal: Principal | None = None) -> dict | None:
    if principal is not None:
        require(principal, merchant_id, 'read')
    case = store.get('Z6', CASE_KIND, merchant_id, case_key)
    if case is None:
        return None
    version = case['proposal_version']
    case['proposal'] = store.get('Z5', PROPOSAL_KIND, merchant_id, case_key, version) if version else None
    case['approvals'] = ([item.to_dict() for item in list_approvals(store, merchant_id, principal, case_key, version)]
                         if principal is not None and version else [])
    case['handoff'] = store.get('Z6', HANDOFF_KIND, merchant_id, case['handoff_id']) if case['handoff_id'] else None
    case['progress'] = [entry['payload'] for entry in store.history('Z6', 'ProgressRecord', merchant_id, case_key)]
    return case


def _active_proposal(store: ZoneStore, case: dict, version: int | None = None) -> ResolutionProposal:
    bound = case['payload']['proposal_version']
    entry = store.get_entry('Z5', PROPOSAL_KIND, case['merchant_id'], case['key'])
    if entry is None or entry['version'] != bound or (version is not None and version != bound):
        raise VersionConflict('proposal version is not active for this case')
    return ResolutionProposal.from_dict(entry['payload'])


def _approval_count(store: ZoneStore, mid: str, principal: Principal, proposal: ResolutionProposal) -> int:
    records = list_approvals(store, mid, principal, proposal.case_key, proposal.version)
    if any(item.decision == 'reject' for item in records):
        return 0
    return len({item.actor for item in records if item.decision == 'approve' and
                item.proposal_id == proposal.proposal_id and item.proposal_version == proposal.version})


def _decide(store: ZoneStore, mid: str, principal: Principal, case_key: str, version: int,
            decision: Literal['approve', 'reject'], note: str) -> ApprovalRecord:
    require(principal, mid, 'approve_1')
    if type(version) is not int or version < 1:
        raise ValueError('valid proposal version required')
    with merchant_lock(mid):
        case = _case(store, mid, case_key)
        proposal = _active_proposal(store, case, version)
        if case['payload']['status'] != 'awaiting_approval':
            raise InvalidTransition('case is not awaiting approval')
        record = record_approval(store, mid, principal, case_key, version, decision, note)
        enough = _approval_count(store, mid, principal, proposal) >= approval_requirement(proposal)['approvers_required']
        if decision == 'reject' or enough:
            advance(store, case, 'rejected' if decision == 'reject' else 'approved', principal.account_id,
                    guard=proposal_guard(case_key, version))
        return record


def approve(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str, version: int,
            note: str = '') -> ApprovalRecord:
    return _decide(store, merchant_id, principal, case_key, version, 'approve', note)


def reject(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str, version: int,
           note: str = '') -> ApprovalRecord:
    return _decide(store, merchant_id, principal, case_key, version, 'reject', note)


def handoff(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str,
            release: FinancialStateRelease, *, at: datetime | None = None,
            resolve_approver: Callable[[str], Principal] | None = None) -> HandoffRecord:
    require(principal, merchant_id, 'handoff')
    if release.merchant_id != merchant_id:
        raise PermissionError('release outside merchant scope')
    with merchant_lock(merchant_id):
        case = _case(store, merchant_id, case_key)
        state = case['payload']
        proposal = _active_proposal(store, case)
        if state['release_id'] != release.release_id or not release.may_activate:
            raise VersionConflict('refresh the proposal against the current release before handoff')
        if state['status'] not in {'approved', *MONITORING}:
            raise InvalidTransition('handoff requires an approved proposal')
        required = approval_requirement(proposal)['approvers_required']
        if _approval_count(store, merchant_id, principal, proposal) < required:
            raise InvalidTransition('handoff requires all named approvals')
        identity = handoff_id(merchant_id, proposal)
        existing = store.get('Z6', HANDOFF_KIND, merchant_id, identity)
        if existing and state['handoff_id'] == identity:
            return HandoffRecord.from_dict(existing)
        if state['status'] != 'approved' or not proposal.draft_package:
            raise InvalidTransition('no approved draft available for handoff')
        if resolve_approver is not None:
            for approval in list_approvals(store, merchant_id, principal, case_key, proposal.version):
                approver = resolve_approver(approval.actor)
                role = require(approver, merchant_id, f'approve_{approval.step}')
                if approver.account_id != approval.actor or role != approval.role:
                    raise PermissionError('approval assignment has changed; re-propose before handoff')
        payload = store.get('Z5', PROPOSAL_KIND, merchant_id, case_key, proposal.version)
        instant = at or datetime.now(timezone.utc)
        if instant.tzinfo is None or instant < datetime.fromisoformat(release.as_of):
            raise ValueError('handoff time must follow the financial cut')
        if (state['deadline'] and instant.astimezone(datetime.fromisoformat(release.as_of).tzinfo).date().isoformat()
                > state['deadline']):
            raise InvalidTransition('the documented response deadline has elapsed')
        mode = 'sent_simulated' if payload['handoff_mode'] == 'send' else 'handed_off'
        record = HandoffRecord(identity, merchant_id, case_key, proposal.proposal_id, proposal.version,
                               payload['scope_key'], principal.account_id, instant.isoformat(), mode,
                               SIMULATION_LABEL, True, mask_pii(proposal.draft_package))
        guard = proposal_guard(case_key, proposal.version)
        if existing:
            record = HandoffRecord.from_dict(existing)
            mode = record.mode
        else:
            store.put('Z6', HANDOFF_KIND, merchant_id, identity, record.to_dict(), 'resolution', expected_version=0,
                      active_guard=guard)
        advance(store, case, mode, principal.account_id, guard=guard, changes={'handoff_id': identity})
        store.emit('HandoffRecorded', merchant_id, [case_key, identity],
                   {'proposal_version': proposal.version, 'mode': mode, 'simulated': True})
        return record


def report_progress(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str,
                    status: str, note: str = '') -> dict:
    if require(principal, merchant_id, 'handoff') != 'accountant':
        raise PermissionError('partner progress requires an accountant')
    if status not in {'submitted', 'partner_acknowledged', 'partner_requested_evidence',
                      'partner_declined', 'partner_reported_paid', 'no_response'}:
        raise ValueError('unknown progress status')
    with merchant_lock(merchant_id):
        case = _case(store, merchant_id, case_key)
        state = case['payload']
        if state['status'] not in MONITORING or not state['handoff_id']:
            raise InvalidTransition('progress requires a recorded handoff')
        record = dict(status=status, note=mask_pii({'note': note})['note'], actor=principal.account_id,
                      handoff_id=state['handoff_id'], at=datetime.now(timezone.utc).isoformat(), simulated=True,
                      label=SIMULATION_LABEL)
        store.put('Z6', 'ProgressRecord', merchant_id, case_key, record, 'resolution')
        if state['status'] != 'awaiting_response':
            advance(store, case, 'awaiting_response', principal.account_id)
        store.audit(merchant_id, principal.account_id, 'progress_reported', case_key,
                    {'status': status, 'handoff_id': state['handoff_id'], 'simulated': True})
        return record


def evaluate_outcomes(store: ZoneStore, release: FinancialStateRelease, *,
                      ctx: EvaluationContext | None = None) -> list[dict]:
    """Resolve only on engine evidence or reopen due watches for replanning."""
    if not release.may_activate:
        return []
    if ctx is not None and (ctx.merchant_id != release.merchant_id or
                            ctx.snapshot.snapshot_digest != release.input_versions.get('snapshot_digest')):
        raise ValueError('outcome context does not match the release')
    mid, updated = release.merchant_id, []
    cut = datetime.fromisoformat(release.as_of)
    open_obligations = {item.obligation_id for item in release.obligations if item.status == 'open'
                        and item.kind != 'watch' and item.amount_vnd not in (None, 0)}
    with merchant_lock(mid):
        for entry in store.list('Z6', CASE_KIND, mid):
            state, key = entry['payload'], entry['key']
            version = state['proposal_version']
            if version is None:
                continue
            proposal = store.get('Z5', PROPOSAL_KIND, mid, key, version)
            if (not proposal or release.release_id == state['release_id'] or
                    cut < datetime.fromisoformat(proposal['release_as_of'])):
                continue
            if state['status'] == 'resolved':
                if (cut > datetime.fromisoformat(state['outcome']['as_of']) and
                        open_obligations.intersection(proposal['obligation_ids'])):
                    updated.append(advance(store, entry, 'reopened', 'resolution', changes={
                        'outcome': None, 'outcome_attribution': None})['payload'])
                    store.emit('CaseReopened', mid, [key], {'release_id': release.release_id,
                                                           'reason': 'obligation_reappeared'})
                continue
            verified = verified_outcome(release, state, proposal, ctx=ctx)
            if verified:
                handoff_record = store.get('Z6', HANDOFF_KIND, mid, state['handoff_id']) if state['handoff_id'] else None
                attribution = classify(verified, handoff_record)
                outcome = dict(case_key=key, release_id=release.release_id, as_of=release.as_of, attribution=attribution,
                               amount_vnd=verified.amount_vnd,
                               recovered_vnd=verified.amount_vnd if attribution == 'attributed_recovery'
                               and proposal['obligation_kind'] in {'collect_from_partner', 'dispute_debit'} else 0,
                               evidence_refs=list(verified.evidence_refs), simulated=verified.simulated or bool(
                                   handoff_record and handoff_record['simulated'] and attribution != 'self_arrived'),
                               effective_at=verified.effective_at.isoformat() if verified.effective_at else None)
                updated.append(advance(store, entry, 'resolved', 'resolution', changes={
                    'outcome': outcome, 'outcome_attribution': attribution})['payload'])
                store.emit('CaseOutcomeRecorded', mid, [key], outcome)
            elif recheck_due(state['status'], state['recheck_on'], cut.date()):
                updated.append(advance(store, entry, 'reopened', 'resolution', changes={'recheck_on': None})['payload'])
                store.emit('CaseReopened', mid, [key], {'release_id': release.release_id, 'reason': 'recheck_due'})
            elif state['status'] in {'proposed', 'awaiting_approval', 'approved'}:
                updated.append(advance(store, entry, 'reopened', 'resolution')['payload'])
                store.emit('CaseReopened', mid, [key], {'release_id': release.release_id,
                                                       'reason': 'proposal_release_changed'})
    return updated
