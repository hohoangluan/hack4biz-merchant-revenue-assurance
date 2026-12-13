"""Approve only the exact, active proposal with independent signers."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from backend.agents.pii import mask_narrative
from backend.shared_state.errors import VersionConflict
from backend.contracts import ApprovalRecord, ResolutionProposal
from backend.shared_state.zones import ZoneStore

from .audit import record_audit
from .authz import require
from .identity import Principal

_TWO_APPROVER_THRESHOLD_VND = 1_000_000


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
                    at: str | None = None) -> ApprovalRecord:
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
        raise PermissionError('second approver must be a different person')
    step: Literal[1, 2] = 2 if records else 1
    if needed == 2 and step == 1 and role != 'accountant':
        raise PermissionError('first approval requires an accountant')
    if step == 2:
        require(principal, merchant_id, 'approve_2')
    record = ApprovalRecord(proposal.proposal_id, proposal_version, principal.account_id, role, decision,
                            mask_narrative(note), at or datetime.now(timezone.utc).isoformat(), step)
    store.put('Z9', 'approvals', merchant_id, key, {'records': records + [record.to_dict()]}, 'governance',
              entry['version'] if entry else 0, active_guard=dict(zone='Z5', kind='proposal', key=case_key,
                                                                  version=proposal_version))
    publish_approval(store, merchant_id, principal, case_key, record)
    return record

def publish_approval(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str,
                     record: ApprovalRecord) -> None:
    details = {'proposal_id': record.proposal_id, 'proposal_version': record.proposal_version,
               'step': record.step, 'decision': record.decision, 'role': record.role}
    if not any(row['action'] == 'approval_recorded' and row['actor'] == record.actor and row['detail'] == details
               for row in store.audit_trail(merchant_id, case_key)):
        record_audit(store, merchant_id, principal, 'approval_recorded', case_key, details)
    refs = [case_key, record.proposal_id]
    attrs = {key: details[key] for key in ('proposal_version', 'step', 'decision')}
    if not any(row['subject_refs'] == refs and row['attributes'] == attrs
               for row in store.outbox(merchant_id, 'ApprovalRecorded')):
        store.emit('ApprovalRecorded', merchant_id, refs, attrs)
