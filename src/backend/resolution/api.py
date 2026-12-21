"""Merchant-scoped C06 lifecycle commands and projections."""
from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime, timezone
from typing import Literal

from backend.agents.pii import looks_personal, mask_narrative, mask_pii
from backend.contracts import ApprovalRecord, CaseRef, ResolutionProposal
from backend.contracts.cases import case_order_ids, case_refs
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.model import FinancialStateRelease
from backend.financial_intelligence.receipt_evidence import batch_credits
from backend.governance import agreements, decision_review
from backend.governance.approval import DuplicateSigner, check_obligations
from backend.governance.approval import approval_requirement, list_approvals, publish_approval, record_approval
from backend.governance.authz import require
from backend.governance.identity import Principal
from backend.governance.lineage import finding_links, proposal_links, signers
from backend.governance.refund import checked_refund
from backend.policy_catalog.case_priority import priority_key, response_deadline
from backend.shared_state.errors import VersionConflict
from backend.shared_state.locking import merchant_lock
from backend.shared_state.zones import ZoneStore

from .binding import PROPOSAL_KIND, bind_proposal, proposal_guard
from .queries import MONITORING
from .handoff import SIMULATION_LABEL, HandoffRecord, handoff_id
from .lifecycle import CASE_KIND, HANDOFF_KIND, InvalidTransition, advance, open_case, repair_transition_audit
from .outcome import classify, recheck_due, verified_outcome
from .progress import attach_progress, binding_digest, group_refs, progress_groups, selected_groups


def consume_plan_proposed(store: ZoneStore, merchant_id: str, event: dict) -> None:
    key, proposal_id = event['subject_refs']
    fields = event['attributes']
    with merchant_lock(merchant_id):
        current = store.get_entry('Z5', PROPOSAL_KIND, merchant_id, key)
        if not current or current['version'] != fields['version']:
            return
        payload = current['payload']
        if payload['proposal_id'] != proposal_id or payload['release_id'] != fields['release_id']:
            raise VersionConflict('proposal event does not match the committed plan')
        if 'case_ref' not in fields:
            case = store.get('Z6', CASE_KIND, merchant_id, key)
            if case and case['proposal_version'] == current['version']:
                return
            raise VersionConflict('legacy proposal event has no case binding')
        ref = CaseRef.from_dict(fields['case_ref'])
        if (ref.merchant_id, ref.case_key, ref.release_id) != (merchant_id, key, fields['release_id']):
            raise VersionConflict('proposal event does not match the case scope')
        bind_proposal(store, ref, fields['order_ids'], payload, fields['actor'])


def _batch_shortfall(release, ref, findings):
    """A positive bank shortfall is distinct from a discrepancy in the payout detail."""
    if (not ref.case_key.startswith('BATCH-') or ref.primary_code != 'ENG_BATCH_BANK_GAP'
            or len(ref.finding_keys) != 1 or len(ref.obligation_ids) != 1):
        return None
    finding = findings[ref.finding_keys[0]]
    facts = finding.details
    sid = finding.scope_id
    if (not all(type(facts.get(key)) is int for key in ('lines_vnd', 'header_vnd', 'bank_vnd'))
            or facts['lines_vnd'] != facts['header_vnd'] or not 0 < facts['bank_vnd'] < facts['header_vnd']):
        return None
    credits = batch_credits(release, sid)
    lines = {item.source.key: item.amount_vnd for item in release.allocations
             if item.layer.startswith('settlement->') and str(item.source) in finding.evidence}
    if (sum(credits.values()) != facts['bank_vnd'] or not all(type(value) is int for value in lines.values())
            or sum(lines.values()) != facts['header_vnd']):
        return None
    obligation = next(item for item in release.obligations if item.obligation_id == ref.obligation_ids[0])
    return dict(release_id=release.release_id, release_as_of=release.as_of, obligation_ids=ref.obligation_ids,
                obligation_kind='verify_settlement', responsible_party=obligation.counterparty,
                settlement_id=sid, credits=credits, line_amounts=lines, header_vnd=facts['header_vnd'],
                recoverable_vnd=finding.exposure_vnd)


def _cod_continuation(store, release, order_ids, batch):
    """Keep one already-submitted COD case on the desk. Never apportion a pooled payout."""
    if not batch or len(order_ids) != 1:
        return None
    key, = order_ids
    order = next(item for item in release.orders if item.order_id == key)
    if (order.money_state != 'batch_review' or order.attributed_receipt_vnd != sum(batch['credits'].values())
            or order.expected.investigation_net_vnd != batch['header_vnd']):
        return None
    prior = store.get('Z6', CASE_KIND, release.merchant_id, key)
    if (not prior or prior['status'] not in MONITORING or not prior['handoff_id']
            or prior['case_ref']['primary_code'] != 'COD_NOT_REMITTED'):
        return None
    plan = store.get('Z5', PROPOSAL_KIND, release.merchant_id, key, prior['proposal_version'])
    if (plan and plan.get('action_code') == 'claim_cod'
            and plan.get('responsible_party') == batch['responsible_party']
            and plan.get('recoverable_vnd') == batch['header_vnd']):
        return key
    return None


def sync_cases(store: ZoneStore, release: FinancialStateRelease) -> list[dict]:
    """Refresh the financial projection without overwriting the proposal binding."""
    if not release.may_activate:
        return []
    by_key = {item.finding_key: item for item in release.findings}
    rows = []
    current_keys = set()
    balances = {o.order_id: o.refund_balance for o in release.orders if o.refund_balance}
    cut = datetime.fromisoformat(release.as_of)
    with merchant_lock(release.merchant_id):
        refs = case_refs(release)
        active = {item.case_key for item in refs}
        for ref in refs:
            if not (ref.finding_keys or ref.obligation_ids):
                continue
            deadline, tracked = response_deadline(tuple(by_key[key] for key in ref.finding_keys))
            order_ids = case_order_ids(ref, release)
            batch = _batch_shortfall(release, ref, by_key)
            cod = _cod_continuation(store, release, order_ids, batch)
            if cod and cod not in active:
                ref = replace(ref, case_key=cod, money_state='batch_review')
                batch = None
            current_keys.add(ref.case_key)
            due = deadline.isoformat() if deadline else None
            entry = open_case(store, ref, order_ids, deadline=due, deadline_risk=tracked,
                              lineage=finding_links(by_key[k] for k in ref.finding_keys))
            plan = entry['payload']
            if batch and not plan.get('batch_origin'):
                plan = dict(plan, batch_origin=batch)
                receipt = store.put('Z6', CASE_KIND, release.merchant_id, ref.case_key, plan, 'resolution',
                                    entry['version'])
                entry = {**entry, **receipt, 'payload': plan}
            balance = balances.get(ref.case_key)
            if (balance and balance.get('refund_allocations') and ref.customer_money
                    and not plan.get('refund_origin') and not plan.get('proposal_version')):
                # Positive receipts can arrive before anyone drafts a plan. Preserve the charge identity.
                plan = dict(plan, refund_origin=dict(release_id=release.release_id, release_as_of=release.as_of,
                            obligation_kind='refund_customer', obligation_ids=ref.obligation_ids,
                            refund_remaining_vnd=balance['remaining_vnd'],
                            refund_allocations=[{k: part[k] for k in ('payment_id', 'original_vnd', 'remaining_vnd')}
                                                for part in balance['refund_allocations']]))
                receipt = store.put('Z6', CASE_KIND, release.merchant_id, ref.case_key, plan, 'resolution',
                                    entry['version'])
                entry = {**entry, **receipt, 'payload': plan}
            if plan.get('proposal_version') and plan['release_id'] == release.release_id and plan.get('deadline'):
                due = min(due or plan['deadline'], plan['deadline'])
                tracked = tracked or plan.get('deadline_risk', False)
            current = dict(case_ref=ref.to_dict(), order_ids=order_ids, deadline=due, deadline_risk=tracked)
            rows.append(_refresh_projection(store, entry, cut, current))
        for entry in store.list('Z6', CASE_KIND, release.merchant_id):
            if entry['key'] not in current_keys:
                _refresh_projection(store, entry, cut, None)
    return rows


def _refresh_projection(store: ZoneStore, entry: dict, cut: datetime, current: dict | None) -> dict:
    state = entry['payload']
    if state.get('financial_as_of') and cut < datetime.fromisoformat(state['financial_as_of']):
        return state
    payload = {**state, 'financial_as_of': cut.isoformat(), 'current_financial': current}
    if payload != state:
        store.put('Z6', CASE_KIND, entry['merchant_id'], entry['key'], payload, 'resolution', entry['version'])
    return payload

def queue(store: ZoneStore, merchant_id: str, *, include_closed=False) -> list[dict]:
    rows = [item['payload'] for item in store.list('Z6', CASE_KIND, merchant_id)]
    live = [{**row, **(row.get('current_financial') or {}), 'binding_release_id': row['release_id']}
            for row in rows if (include_closed and row['status'] == 'resolved') or
            (row['status'] != 'resolved' and row.get('current_financial', True) is not None)]
    return sorted(live, key=lambda row: priority_key(
        CaseRef.from_dict(row['case_ref']), row['deadline'], row['deadline_risk']))


def _case(store: ZoneStore, merchant_id: str, case_key: str) -> dict:
    entry = store.get_entry('Z6', CASE_KIND, merchant_id, case_key)
    if entry is None:
        raise KeyError('unknown case')
    return entry


def get_case(store: ZoneStore, merchant_id: str, case_key: str, principal: Principal | None = None, *,
             ctx: EvaluationContext | None = None, release: FinancialStateRelease | None = None) -> dict | None:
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
    if ctx is not None and release is not None:
        attach_progress(ctx, release, case)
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
            decision: Literal['approve', 'reject'], note: str, *, release: FinancialStateRelease | None = None,
            resolve_approver: Callable[[str], Principal] | None = None,
            refund_verification: dict | None = None) -> ApprovalRecord:
    require(principal, mid, 'approve_1')
    if type(version) is not int or version < 1:
        raise ValueError('valid proposal version required')
    with merchant_lock(mid):
        case = _case(store, mid, case_key)
        proposal = _active_proposal(store, case, version)
        if decision == 'approve':
            store.require_active_release(mid, case['payload']['release_id'])
        existing = next((record for record in list_approvals(store, mid, principal, case_key, version)
                         if record.actor == principal.account_id and record.decision == decision
                         and record.note == mask_narrative(note)
                         and record.refund_verification == refund_verification), None)
        if existing is not None:
            if decision == 'approve' and proposal.action_kind == 'refund' and existing.step == 1:
                checked_refund(mid, store.get('Z5', PROPOSAL_KIND, mid, case_key, version), release, refund_verification)
            completed = any(row['subject_refs'] == [case_key, proposal.proposal_id]
                            and row['attributes'].get('proposal_version') == version
                            and row['attributes'].get('step') == existing.step
                            for row in store.outbox(mid, 'ApprovalRecorded'))
            if (completed and case['payload']['status'] == 'awaiting_approval' and decision == 'approve'
                    and _approval_count(store, mid, principal, proposal) < approval_requirement(proposal)['approvers_required']):
                raise DuplicateSigner('second approver must be a different person')
            publish_approval(store, mid, principal, case_key, existing)
            if case['payload']['status'] in {'approved', 'rejected'}:
                repair_transition_audit(store, case)
                return existing
        if case['payload']['status'] != 'awaiting_approval':
            raise InvalidTransition('case is not awaiting approval')
        record = existing or record_approval(store, mid, principal, case_key, version, decision, note,
                                             resolve_approver=resolve_approver,
                                             release=release, refund_verification=refund_verification)
        enough = _approval_count(store, mid, principal, proposal) >= approval_requirement(proposal)['approvers_required']
        if decision == 'reject' or enough:
            advance(store, case, 'rejected' if decision == 'reject' else 'approved', principal.account_id,
                    guard=proposal_guard(case_key, version))
        return record


def approve(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str, version: int,
            note: str = '', *, release: FinancialStateRelease | None = None,
            resolve_approver: Callable[[str], Principal] | None = None,
            refund_verification: dict | None = None) -> ApprovalRecord:
    return _decide(store, merchant_id, principal, case_key, version, 'approve', note, release=release,
                   resolve_approver=resolve_approver,
                   refund_verification=refund_verification)


def reject(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str, version: int,
           note: str = '') -> ApprovalRecord:
    return _decide(store, merchant_id, principal, case_key, version, 'reject', note)


def consume_approval_recorded(store: ZoneStore, mid: str, event: dict) -> None:
    key, proposal_id = event['subject_refs']
    with merchant_lock(mid):
        case = store.get_entry('Z6', CASE_KIND, mid, key)
        version = event['attributes']['proposal_version']
        if not case or case['payload']['status'] != 'awaiting_approval' or case['payload']['proposal_version'] != version:
            return
        try:
            proposal = _active_proposal(store, case, version)
        except VersionConflict:
            return
        if proposal.proposal_id != proposal_id:
            return
        approvals = store.get('Z9', 'approvals', mid, f'{version}:{key}') or {}
        records = [record for record in approvals.get('records', ())
                   if record['proposal_id'] == proposal_id and record['proposal_version'] == version]
        matched = next((record for record in records if record['step'] == event['attributes']['step'] and
                        record['decision'] == event['attributes']['decision']), None)
        if matched is None:
            return
        rejected = next((record for record in records if record['decision'] == 'reject'), None)
        if rejected or len({record['actor'] for record in records if record['decision'] == 'approve'}) >= approval_requirement(proposal)['approvers_required']:
            advance(store, case, 'rejected' if rejected else 'approved', (rejected or matched)['actor'],
                    guard=proposal_guard(key, version))


def decide_step_two(store: ZoneStore, release: FinancialStateRelease, principal: Principal, key: str,
                    proposal_id: str, version: int, decision: Literal['approve', 'reject'], note: str, *,
                    resolve_approver: Callable[[str], Principal] | None = None) -> ApprovalRecord:
    mid = release.merchant_id
    require(principal, mid, 'approve_2')
    with merchant_lock(mid):
        case = _case(store, mid, key)
        proposal = _active_proposal(store, case, version)
        approvals = list_approvals(store, mid, principal, key, version)
        if (proposal.proposal_id != proposal_id or case['payload']['release_id'] != release.release_id or
                case['payload']['status'] != 'awaiting_approval' or
                approval_requirement(proposal)['approvers_required'] != 2 or len(approvals) != 1 or
                approvals[0].decision != 'approve'):
            raise VersionConflict('approval state changed')
        return _decide(store, mid, principal, key, version, decision, note, release=release,
                       resolve_approver=resolve_approver)


def record_simulated_outcome(store, mid, key, outcome, expected_version):
    with merchant_lock(mid):
        entry = _case(store, mid, key)
        if entry['version'] != expected_version:
            raise VersionConflict('case changed during simulation')
        advance(store, entry, 'resolved', 'resolution', changes={
            'outcome': outcome, 'outcome_attribution': outcome['attribution']})
        store.emit('CaseOutcomeRecorded', mid, [key], outcome)


class ApprovalRequired(InvalidTransition):
    def __init__(self, signed, required):
        super().__init__('handoff requires all named approvals')
        self.signed, self.required = signed, required


def handoff(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str,
            release: FinancialStateRelease, *, at: datetime | None = None,
            expected_proposal: tuple[str, int] | None = None,
            resolve_approver: Callable[[str], Principal] | None = None) -> HandoffRecord:
    require(principal, merchant_id, 'handoff')
    if release.merchant_id != merchant_id:
        raise PermissionError('release outside merchant scope')
    with merchant_lock(merchant_id):
        case = _case(store, merchant_id, case_key)
        state = case['payload']
        proposal = _active_proposal(store, case)
        # A delayed request must not pick up a replacement that has since been signed.
        # Check before returning any existing receipt, including idempotent retries.
        if (proposal.case_key != case_key or proposal.version != state['proposal_version']
                or (expected_proposal is not None and expected_proposal != (proposal.proposal_id, proposal.version))):
            raise VersionConflict('handoff does not match the active proposal')
        if state['release_id'] != release.release_id or not release.may_activate:
            raise VersionConflict('refresh the proposal against the current release before handoff')
        required = approval_requirement(proposal)['approvers_required']
        signed = _approval_count(store, merchant_id, principal, proposal)
        if state['status'] in {'awaiting_approval', 'approved', *MONITORING} and signed < required:
            raise ApprovalRequired(signed, required)
        if state['status'] not in {'approved', *MONITORING}:
            raise InvalidTransition('handoff requires an approved proposal')
        identity = handoff_id(merchant_id, proposal)
        existing = store.get('Z6', HANDOFF_KIND, merchant_id, identity)
        if existing and state['handoff_id'] == identity:
            repair_transition_audit(store, case)
            _publish_handoff(store, merchant_id, case_key, HandoffRecord.from_dict(existing))
            return HandoffRecord.from_dict(existing)
        if state['status'] != 'approved' or not proposal.draft_package:
            raise InvalidTransition('no approved draft available for handoff')
        approvals = list_approvals(store, merchant_id, principal, case_key, proposal.version)
        if resolve_approver is not None:
            for approval in approvals:
                approver = resolve_approver(approval.actor)
                role = require(approver, merchant_id, f'approve_{approval.step}')
                if approver.account_id != approval.actor or role != approval.role:
                    raise PermissionError('approval assignment has changed; re-propose before handoff')
        payload = store.get('Z5', PROPOSAL_KIND, merchant_id, case_key, proposal.version)
        # An existing receipt may still need its lifecycle transition replayed.
        if existing is None:
            check_obligations(merchant_id, payload, release)
            store.require_active_release(merchant_id, release.release_id)
            agreements.require_current(store, merchant_id, payload)
        if existing is None and decision_review.blocks(payload):
            raise decision_review.ReviewBlocked('decision review blocks handoff of this proposal version')
        package = mask_pii(proposal.draft_package)
        if existing is None and proposal.action_kind == 'refund':
            package['refund_verification'] = checked_refund(merchant_id, payload, release,
                                                             approvals[0].refund_verification)
        instant = datetime.fromisoformat(existing['at']) if existing else at or datetime.now(timezone.utc)
        if instant.tzinfo is None or instant < datetime.fromisoformat(release.as_of):
            raise ValueError('handoff time must follow the financial cut')
        if proposal.action_kind == 'chargeback_response' and not payload.get('deadline'):
            raise InvalidTransition('chargeback response requires a documented deadline')
        # The expired date is evidence for this inquiry. It still bars the underlying claim.
        late_inquiry = (proposal.action_kind == 'request_data' and proposal.action_code == 'request_evidence'
                        and 'check_late_exception' in proposal.preconditions and proposal.amount_basis == 'none'
                        and proposal.recoverable_vnd == 0 and not proposal.involves_books
                        and not payload['obligation_ids'] and payload['handoff_mode'] == 'do_elsewhere')
        if (payload.get('deadline') and not late_inquiry
                and instant.astimezone(datetime.fromisoformat(release.as_of).tzinfo).date().isoformat()
                > payload['deadline']):
            raise InvalidTransition('the documented response deadline has elapsed')
        mode = 'sent_simulated' if payload['handoff_mode'] == 'send' else 'handed_off'
        record = HandoffRecord(identity, merchant_id, case_key, proposal.proposal_id, proposal.version,
                               payload['scope_key'], principal.account_id, instant.isoformat(), mode,
                               SIMULATION_LABEL, True, package)
        guard = proposal_guard(case_key, proposal.version)
        if existing:
            record = HandoffRecord.from_dict(existing)
            mode = record.mode
        else:
            store.put('Z6', HANDOFF_KIND, merchant_id, identity, record.to_dict(), 'resolution', expected_version=0,
                      active_guard=guard, expected_release_id=release.release_id)
        advance(store, case, mode, principal.account_id, guard=guard, changes={'handoff_id': identity})
        _publish_handoff(store, merchant_id, case_key, record)
        return record

def _publish_handoff(store: ZoneStore, merchant_id: str, case_key: str, record: HandoffRecord) -> None:
    if not any(row['action'] == 'handoff_recorded' and row['detail'].get('handoff_id') == record.handoff_id
               for row in store.audit_trail(merchant_id, case_key)):
        details = proposal_links(store, merchant_id, case_key, record.proposal_version)
        records = signers(store, merchant_id, case_key, record.proposal_version, record.proposal_id)
        details.update(handoff_id=record.handoff_id, simulated=True, signers=records,
                       approver_names=[r['name'] for r in records if r['decision'] == 'approve'])
        store.audit(merchant_id, record.actor, 'handoff_recorded', case_key, details)
    refs = [case_key, record.handoff_id]
    if not any(row['subject_refs'] == refs for row in store.outbox(merchant_id, 'HandoffRecorded')):
        store.emit('HandoffRecorded', merchant_id, refs,
                   {'proposal_version': record.proposal_version, 'mode': record.mode, 'simulated': True})


def report_progress(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str,
                    status: str, note: str = '', *, partner_reference: str | None = None,
                    ctx: EvaluationContext | None = None, release: FinancialStateRelease | None = None,
                    observed: tuple[str, str] | None = None, credit_ref: str | None = None) -> dict:
    if require(principal, merchant_id, 'handoff') != 'accountant':
        raise PermissionError('partner progress requires an accountant')
    if status not in {'submitted', 'partner_acknowledged', 'partner_requested_evidence',
                      'partner_declined', 'partner_reported_paid', 'no_response'}:
        raise ValueError('unknown progress status')
    if partner_reference is not None and (
            not isinstance(partner_reference, str)
            or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{2,63}', partner_reference)
            or not re.search('[0-9]', partner_reference)
            or re.search('[0-9]{9}', partner_reference.replace('-', '').replace('_', ''))
            or looks_personal(partner_reference)):
        raise ValueError('invalid partner reference')
    with merchant_lock(merchant_id):
        case = _case(store, merchant_id, case_key)
        state = case['payload']
        if state['status'] not in MONITORING or not state['handoff_id']:
            raise InvalidTransition('progress requires a recorded handoff')
        if observed is not None and (not release or observed != (state['handoff_id'], release.release_id)):
            raise VersionConflict('progress refers to a different handoff or release')
        binding = {}
        if ctx and release:
            plan = store.get('Z5', PROPOSAL_KIND, merchant_id, case_key, state['proposal_version'])
            handoff_record = store.get('Z6', HANDOFF_KIND, merchant_id, state['handoff_id'])
            if (not plan or not handoff_record or handoff_record['case_key'] != case_key
                    or handoff_record['proposal_id'] != plan['proposal_id']
                    or handoff_record['proposal_version'] != state['proposal_version']):
                raise VersionConflict('progress requires the handed-off proposal')
            groups = selected_groups(progress_groups(ctx, release, state, plan), credit_ref)
            binding = dict(observed_release_id=release.release_id, at_report_refs=list(group_refs(groups)))
            if credit_ref is not None:
                if not observed or len(groups) != 1:
                    raise ValueError('credit not allocated to this case')
                binding.update(credit_ref=credit_ref, binding_digest=binding_digest(ctx, groups))
        elif credit_ref is not None:
            raise ValueError('a credit requires current evidence')
        record = dict(status=status, note=mask_narrative(note), actor=principal.account_id,
                      partner_reference=partner_reference,
                      handoff_id=state['handoff_id'], at=datetime.now(timezone.utc).isoformat(), simulated=True,
                      label=SIMULATION_LABEL, proposal_version=state['proposal_version'], **binding)
        store.put('Z6', 'ProgressRecord', merchant_id, case_key, record, 'resolution',
                  active_guard=dict(zone='Z6', kind=CASE_KIND, key=case_key, version=case['version']),
                  expected_release_id=binding.get('observed_release_id'))
        if state['status'] != 'awaiting_response':
            advance(store, case, 'awaiting_response', principal.account_id)
        store.audit(merchant_id, principal.account_id, 'progress_reported', case_key,
                    {'status': status, 'handoff_id': state['handoff_id'], 'simulated': True,
                     'partner_reference': partner_reference,
                     'proposal_version': state['proposal_version'], **binding})
        return record


def _follow_refund(store, entry, ctx, release, proposal):
    """Track the exact pending receipts. Retrying a failed attempt requires a fresh, signed plan."""
    state, key, mid = entry['payload'], entry['key'], entry['merchant_id']
    balance = next((o.refund_balance for o in release.orders if o.order_id == key and o.merchant_id == mid), None)
    if not balance or not balance.get('remaining_vnd'):
        return None
    expected = {r['payment_id']: r['original_vnd'] for r in proposal.get('refund_allocations', ())}
    if not expected or expected != {r['payment_id']: r['original_vnd'] for r in balance['refund_allocations']}:
        return None
    receipts = {rid for part in balance['refund_allocations'] for rid in part['refund_ids']}
    statuses = {r.key: r.get('status') for r in ctx.snapshot.records('refunds')
                if r.merchant_id == mid and r.key in receipts and r.get('order_id') == key}
    pending = sorted(rid for rid, status in statuses.items() if status == 'pending')
    # One handoff may have several receipts whose final results arrive in different imports.
    tracked = set(state.get('tracked_refund_ids', state.get('pending_refund_ids', ())))
    failed = tracked.intersection(balance['failed_refund_ids'])
    if (failed and not pending and all(statuses.get(rid) in ('completed', 'failed') for rid in tracked) and
            balance['max_new_request_vnd'] == balance['remaining_vnd']):
        changes = dict(handoff_id=None, pending_refund_ids=[], tracked_refund_ids=[], recheck_on=None,
                       prior_handoffs=[*state.get('prior_handoffs', []), state['handoff_id']])
        result = advance(store, entry, 'reopened', 'resolution', changes=changes)
        store.emit('CaseReopened', mid, [key], dict(release_id=release.release_id,
                   reason='refund_failed', failed_ids=sorted(failed), prior_handoff_id=state['handoff_id']))
        return result['payload']
    due = state.get('recheck_on') or ctx.policy.calendar.next_business_day(ctx.as_of_date).isoformat()
    refreshed = dict(state, pending_refund_ids=pending, tracked_refund_ids=sorted(tracked.union(pending)),
                     recheck_on=due, follow_up_owner='accountant')
    if refreshed != state:
        store.put('Z6', CASE_KIND, mid, key, refreshed, 'resolution', entry['version'])
    return None


def evaluate_outcomes(store: ZoneStore, release: FinancialStateRelease, *,
                      ctx: EvaluationContext | None = None, receipt: dict | None = None) -> list[dict]:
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
    pending_refunds = {o.order_id for o in release.orders if (o.refund_balance or {}).get('pending_vnd')}
    with merchant_lock(mid):
        for entry in store.list('Z6', CASE_KIND, mid):
            state, key = entry['payload'], entry['key']
            version = state['proposal_version']
            # A request for documents may have a zero payable amount. The
            # positive bank reconciliation still belongs to the original batch.
            proposal = state.get('batch_origin') or (store.get('Z5', PROPOSAL_KIND, mid, key, version) if version
                                                      else state.get('refund_origin'))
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
                               origin_as_of=proposal['release_as_of'], origin_code=state['case_ref']['primary_code'],
                               obligation_ids=proposal['obligation_ids'],
                               amount_vnd=verified.amount_vnd,
                               recovered_vnd=verified.amount_vnd if attribution == 'attributed_recovery'
                               and not verified.simulated and not (handoff_record or {}).get('simulated')
                               and proposal['obligation_kind'] in {'collect_from_partner', 'dispute_debit'} else 0,
                               evidence_refs=list(verified.evidence_refs), simulated=verified.simulated or bool(
                                   handoff_record and handoff_record['simulated'] and attribution != 'self_arrived'),
                               effective_at=verified.effective_at.isoformat() if verified.effective_at else None)
                if receipt:
                    outcome.update(receipt_id=receipt['receipt_id'], confirmed_by=receipt['actor'],
                                   base_release_id=receipt['base_release_id'])
                updated.append(advance(store, entry, 'resolved', 'resolution', changes={
                    'outcome': outcome, 'outcome_attribution': attribution, 'recheck_on': None,
                    'pending_refund_ids': [], 'tracked_refund_ids': []})['payload'])
                store.emit('CaseOutcomeRecorded', mid, [key], outcome)
            elif (ctx and state['status'] in MONITORING and state.get('handoff_id')
                  and proposal.get('obligation_kind') == 'refund_customer'):
                reopened = _follow_refund(store, entry, ctx, release, proposal)
                if reopened:
                    updated.append(reopened)
            elif (recheck_due(state['status'], state['recheck_on'], cut.date()) or
                  state['status'] == 'watching' and key not in pending_refunds and any(
                      ref.case_key == key and ref.money_state != 'in_transit' for ref in case_refs(release))):
                updated.append(advance(store, entry, 'reopened', 'resolution', changes={'recheck_on': None})['payload'])
                store.emit('CaseReopened', mid, [key], {'release_id': release.release_id, 'reason': 'recheck_due'})
            elif state['status'] in {'proposed', 'awaiting_approval', 'approved'}:
                updated.append(advance(store, entry, 'reopened', 'resolution')['payload'])
                store.emit('CaseReopened', mid, [key], {'release_id': release.release_id,
                                                       'reason': 'proposal_release_changed'})
    return updated
