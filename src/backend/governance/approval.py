"""Approve only the exact, active proposal with independent signers."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Callable, Literal

from backend.agents.pii import mask_narrative
from backend.shared_state.errors import VersionConflict
from backend.contracts import ApprovalRecord, ResolutionProposal
from backend.shared_state.zones import ZoneStore

from . import agreements, decision_review
from .audit import record_audit
from .authz import require
from .identity import Principal
from .lineage import proposal_links, signers
from .refund import checked_refund

_TWO_APPROVER_THRESHOLD_VND = 1_000_000


class DuplicateSigner(PermissionError):
    """One account cannot occupy both steps."""


def check_obligations(mid, payload, release):
    """Reconcile the full selected group, including non-netted legs, before signing or handing off."""
    if release is None or 'obligation_ids' not in payload:
        return  # Legacy isolated contracts without a financial binding.
    ids = payload['obligation_ids']
    items = [o for o in release.obligations if o.obligation_id in ids and o.merchant_id == mid]
    if (release.merchant_id != mid or release.release_id != payload['release_id']
            or len(items) != len(ids) or {o.obligation_id: o.version for o in items} != payload['obligation_versions']
            or (any(o.involves_books for o in items) and not payload['involves_books'])):
        raise VersionConflict('obligation binding changed')
    amount = 0 if payload['amount_basis'] == 'none' else sum(abs(o.amount_vnd or 0) for o in items)
    if amount != payload['recoverable_vnd']:
        raise VersionConflict('amount does not match complete obligations')
    if payload.get('scoped_options') and not any(
            item['option_id'] == payload.get('selected_option_id') and item['action_code'] == payload['action_code']
            and item['amount_vnd'] == amount and sorted(item['obligation_ids']) == sorted(ids)
            for item in payload['scoped_options']):
        raise VersionConflict('proposal does not match a complete released option')


def approval_requirement(proposal: ResolutionProposal) -> dict:
    if type(proposal.recoverable_vnd) is not int or proposal.recoverable_vnd < 0:
        raise ValueError('recoverable_vnd must be nonnegative integer VND')
    if proposal.involves_books or proposal.action_kind == 'book_correction':
        return {'approvers_required': 2, 'reason': 'books_change'}
    if proposal.recoverable_vnd > _TWO_APPROVER_THRESHOLD_VND:
        return {'approvers_required': 2, 'reason': 'amount_above_threshold'}
    return {'approvers_required': 1, 'reason': 'named_approver_required'}


def list_approvals(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str,
                   proposal_version: int) -> list[ApprovalRecord]:
    require(principal, merchant_id, 'read')
    payload = store.get('Z9', 'approvals', merchant_id, f'{proposal_version}:{case_key}') or {}
    return [ApprovalRecord.from_dict(record) for record in payload.get('records', ())]


def record_approval(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str,
                    proposal_version: int, decision: Literal['approve', 'reject'], note: str = '', *,
                    at: str | None = None, release=None,
                    resolve_approver: Callable[[str], Principal] | None = None,
                    refund_verification: dict | None = None) -> ApprovalRecord:
    role = require(principal, merchant_id, 'approve_1')
    if type(proposal_version) is not int or proposal_version < 1 or decision not in ('approve', 'reject'):
        raise ValueError('invalid approval decision or proposal version')
    active = store.get_entry('Z5', 'proposal', merchant_id, case_key)
    if active is None or active['version'] != proposal_version:
        raise VersionConflict('proposal version is not active')
    proposal = ResolutionProposal.from_dict(active['payload'])
    if proposal.case_key != case_key or proposal.version != proposal_version:
        raise VersionConflict('proposal does not match active binding')
    needed = approval_requirement(proposal)['approvers_required']
    key = f'{proposal_version}:{case_key}'
    entry = store.get_entry('Z9', 'approvals', merchant_id, key)
    records = entry['payload']['records'] if entry else []
    if len(records) >= needed or any(record['decision'] == 'reject' for record in records):
        raise VersionConflict('proposal version is already decided')
    if any(record['actor'] == principal.account_id for record in records):
        raise DuplicateSigner('second approver must be a different person')
    step: Literal[1, 2] = 2 if records else 1
    if needed == 2 and step == 1 and role != 'accountant':
        raise PermissionError('first approval requires an accountant')
    if step == 2:
        require(principal, merchant_id, 'approve_2')
        if decision == 'approve' and resolve_approver is not None:
            first = records[0]
            try:
                previous = resolve_approver(first['actor'])
                if (previous.account_id != first['actor'] or
                        require(previous, merchant_id, 'approve_1') != first['role']):
                    raise PermissionError('assignment changed')
            except PermissionError as exc:
                # Keep the original signature as history. A rejection is still allowed.
                record_audit(store, merchant_id, principal, 'approval_assignment_changed', case_key,
                             dict(proposal_version=proposal_version, first_actor=first['actor']))
                raise VersionConflict('Quyền của người ký đầu đã thay đổi. Trả lại hồ sơ để lập bản mới.') from exc
    if decision == 'approve':
        check_obligations(merchant_id, active['payload'], release)
        store.require_active_release(merchant_id, active['payload'].get('release_id'))
        agreements.require_current(store, merchant_id, active['payload'])
    if decision == 'approve' and decision_review.blocks(active['payload']):
        raise decision_review.ReviewBlocked('decision review blocks approval of this proposal version')
    refund = decision == 'approve' and proposal.action_kind == 'refund'
    if refund_verification is not None and (not refund or step != 1):
        raise ValueError('only the first refund signer supplies verification')
    if refund:
        if step == 1:
            refund_verification = checked_refund(merchant_id, active['payload'], release, refund_verification)
        else:
            checked_refund(merchant_id, active['payload'], release, records[0].get('refund_verification'))
    record = ApprovalRecord(proposal.proposal_id, proposal_version, principal.account_id, role, decision,
                            mask_narrative(note), at or datetime.now(timezone.utc).isoformat(), step, refund_verification)
    store.put('Z9', 'approvals', merchant_id, key, {'records': records + [dict(record.to_dict(), actor_name=principal.name)]}, 'governance',
              entry['version'] if entry else 0,
              expected_release_id=active['payload'].get('release_id') if decision == 'approve' else None,
              active_guard=dict(zone='Z5', kind='proposal', key=case_key, version=proposal_version))
    publish_approval(store, merchant_id, principal, case_key, record)
    return record

def publish_approval(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str,
                     record: ApprovalRecord) -> None:
    details = {'proposal_id': record.proposal_id, 'proposal_version': record.proposal_version,
               'step': record.step, 'decision': record.decision, 'role': record.role}
    details.update(proposal_links(store, merchant_id, case_key, record.proposal_version))
    records = signers(store, merchant_id, case_key, record.proposal_version, record.proposal_id)
    details.update(actor_name=principal.name, signers=records,
                   approver_names=[r['name'] for r in records if r['decision'] == 'approve'])
    if not any(row['action'] == 'approval_recorded' and row['actor'] == record.actor
               and row['detail'].get('proposal_version') == record.proposal_version
               and row['detail'].get('step') == record.step
               for row in store.audit_trail(merchant_id, case_key)):
        record_audit(store, merchant_id, principal, 'approval_recorded', case_key, details)
    refs = [case_key, record.proposal_id]
    attrs = {key: details[key] for key in ('proposal_version', 'step', 'decision')}
    if not any(row['subject_refs'] == refs and row['attributes'] == attrs
               for row in store.outbox(merchant_id, 'ApprovalRecorded')):
        store.emit('ApprovalRecorded', merchant_id, refs, attrs)
