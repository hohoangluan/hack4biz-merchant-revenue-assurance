"""Deterministic C06 state transitions and audited commits."""
from __future__ import annotations

from threading import RLock
from typing import Literal, TypedDict

from backend.contracts import CaseLifecycle, CaseRef
from backend.shared_state.zones import ActiveGuard, ZoneStore

Status = Literal['open', 'proposed', 'awaiting_approval', 'approved', 'sent_simulated', 'handed_off',
                 'awaiting_response', 'resolved', 'reopened', 'rejected', 'watching', 'no_action']

CASE_KIND = 'CaseLifecycle'
HANDOFF_KIND = 'HandoffRecord'
_LOCKS = tuple(RLock() for _ in range(32))
_TRANSITIONS = {
    'open': {'proposed', 'resolved'},
    'proposed': {'awaiting_approval', 'watching', 'no_action', 'resolved', 'reopened'},
    'awaiting_approval': {'approved', 'rejected', 'proposed', 'resolved', 'reopened'},
    'approved': {'sent_simulated', 'handed_off', 'awaiting_approval', 'proposed', 'resolved', 'reopened'},
    'sent_simulated': {'awaiting_response', 'resolved', 'reopened'},
    'handed_off': {'awaiting_response', 'resolved', 'reopened'},
    'awaiting_response': {'resolved', 'reopened'},
    'resolved': {'reopened'},
    'reopened': {'proposed', 'resolved'},
    'rejected': {'proposed', 'resolved', 'reopened'},
    'watching': {'reopened', 'proposed', 'resolved'},
    'no_action': {'reopened', 'proposed', 'resolved'},
}


class InvalidTransition(ValueError):
    """The requested workflow change is not allowed."""


class CasePayload(TypedDict):
    case_ref: dict
    status: Status
    outcome_attribution: str | None
    proposal_version: int | None
    release_id: str
    order_ids: list[str]
    deadline: str | None
    deadline_risk: bool
    recheck_on: str | None
    handoff_id: str | None
    outcome: dict | None


def merchant_lock(merchant_id: str) -> RLock:
    return _LOCKS[hash(merchant_id) % len(_LOCKS)]


def transition(current: Status, target: Status) -> Status:
    if target not in _TRANSITIONS[current]:
        raise InvalidTransition(f'cannot transition from {current} to {target}')
    return target


def open_case(store: ZoneStore, case_ref: CaseRef, order_ids: list[str], *, deadline: str | None = None,
              deadline_risk: bool = False) -> dict:
    mid, key = case_ref.merchant_id, case_ref.case_key
    entry = store.get_entry('Z6', CASE_KIND, mid, key)
    if entry is not None:
        return entry
    payload: CasePayload = dict(case_ref=case_ref.to_dict(), **CaseLifecycle('open').to_dict(),
                                proposal_version=None, release_id=case_ref.release_id, order_ids=order_ids,
                                deadline=deadline, deadline_risk=deadline_risk, recheck_on=None, handoff_id=None,
                                outcome=None)
    store.put('Z6', CASE_KIND, mid, key, dict(payload), 'resolution', expected_version=0)
    store.audit(mid, 'resolution', 'case_opened', key, {'status': 'open', 'release_id': case_ref.release_id})
    return store.get_entry('Z6', CASE_KIND, mid, key)


def advance(store: ZoneStore, entry: dict, target: Status, actor: str, *, guard: ActiveGuard | None = None,
            changes: dict | None = None) -> dict:
    mid, key = entry['merchant_id'], entry['key']
    current = entry['payload']['status']
    payload = {**entry['payload'], **(changes or {}), 'status': transition(current, target)}
    receipt = store.put('Z6', CASE_KIND, mid, key, payload, 'resolution', expected_version=entry['version'],
                        active_guard=guard)
    store.audit(mid, actor, 'case_transition', key,
                {'from': current, 'to': target, 'proposal_version': payload['proposal_version'],
                 'release_id': payload['release_id']})
    return {**entry, **receipt, 'payload': payload}
