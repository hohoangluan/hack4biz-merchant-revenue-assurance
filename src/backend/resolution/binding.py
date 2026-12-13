"""Bind Z6 to exact active Z5 proposals and track open action scope."""
from backend.contracts import CaseRef, ResolutionProposal
from backend.shared_state.zones import ActiveGuard, ZoneStore

from .lifecycle import CASE_KIND, InvalidTransition, advance, open_case

PROPOSAL_KIND = 'proposal'
MONITORING = frozenset({'sent_simulated', 'handed_off', 'awaiting_response'})
OPEN_ACTION = MONITORING | {'proposed', 'awaiting_approval', 'approved'}


def proposal_guard(key: str, version: int) -> ActiveGuard:
    return dict(zone='Z5', kind=PROPOSAL_KIND, key=key, version=version)


def blocked_scopes(store: ZoneStore, merchant_id: str, replacing_case_key: str) -> set[tuple[str, str]]:
    blocked = set()
    for entry in store.list('Z6', CASE_KIND, merchant_id):
        case, key = entry['payload'], entry['key']
        if key == replacing_case_key and case['status'] not in MONITORING and not case['handoff_id']:
            continue
        if case['status'] not in OPEN_ACTION and not case['handoff_id']:
            continue
        version = case['proposal_version']
        if case['handoff_id']:
            handoff = store.get('Z6', 'HandoffRecord', merchant_id, case['handoff_id'])
            version = handoff['proposal_version'] if handoff else version
        proposal = store.get('Z5', PROPOSAL_KIND, merchant_id, key, version) if version else None
        if proposal and proposal['action_kind'] not in {'no_action', 'wait_and_recheck'}:
            blocked.update((proposal['family'], subject) for subject in proposal['scope_subjects'])
    return blocked


def ensure_can_propose(store: ZoneStore, ref: CaseRef) -> None:
    active = store.get('Z6', CASE_KIND, ref.merchant_id, ref.case_key)
    if active and active['status'] in MONITORING | {'resolved'}:
        raise InvalidTransition(f"cannot replace a {active['status']} case without a recheck")


def bind_proposal(store: ZoneStore, ref: CaseRef, order_ids: list[str], payload: dict, actor: str) -> dict:
    proposal = ResolutionProposal.from_dict(payload)
    current = open_case(store, ref, order_ids)
    guard = proposal_guard(ref.case_key, proposal.version)
    if current['payload']['proposal_version'] != proposal.version:
        current = advance(store, current, 'proposed', actor, guard=guard, changes=dict(
            case_ref=ref.to_dict(), order_ids=order_ids, proposal_version=proposal.version, release_id=ref.release_id,
            deadline=payload['deadline'], deadline_risk=payload['deadline_risk'], recheck_on=proposal.recheck_on,
            outcome=None, outcome_attribution=None))
    if current['payload']['status'] == 'proposed':
        target = {'wait_and_recheck': 'watching', 'no_action': 'no_action'}.get(proposal.action_kind,
                                                                             'awaiting_approval')
        current = advance(store, current, target, actor, guard=guard)
    return current
