"""Verify bounded agent choices without granting authority to model text."""
from backend.governance.validation import validate_amounts

from .actions import Option

RATIONALES = {
    'customer_first': 'Protect the customer before recovering merchant funds.',
    'inside_window': 'The payout remains within its verified window; recheck instead of chasing.',
    'observed_arrival': 'Comparable verified independent arrivals support one short recheck, not a new payout deadline.',
    'evidence_ready': 'Use the verified obligation and evidence available for this action.',
    'deadline_risk': 'Prioritize review of the response window and available evidence.',
    'missing_evidence': 'Collect the missing evidence before taking a financial action.',
    'no_action': 'No new executable action is supported by the current evidence.',
}


def unique_options(options: list[Option]) -> list[Option]:
    return list({option.selection_id(): option for option in options}.values())


def reasons_for(option: Option) -> list[str]:
    kind = option.action.kind
    if kind == 'refund':
        return ['customer_first']
    if kind == 'wait_and_recheck':
        return ['observed_arrival'] if 'historical_recheck' in option.preconditions else ['inside_window']
    if kind == 'no_action':
        return ['no_action']
    if kind == 'request_data':
        return ['missing_evidence', 'deadline_risk'] if option.deadline_risk else ['missing_evidence']
    return ['deadline_risk', 'evidence_ready'] if option.deadline_risk else ['evidence_ready']


def verify(candidate: dict, options: list[Option], knowledge_ids: set[str], release_id: str = '') -> Option | None:
    selected_id = candidate.get('option_id')
    matches = [item for item in options if item.action.code == candidate.get('action_code') and
               (selected_id is None or item.selection_id(release_id) == selected_id)]
    option = matches[0] if len(matches) == 1 else None
    if (option is None or candidate['amount_basis'] != option.action.basis
            or not validate_amounts({'recoverable_vnd': candidate['recoverable_vnd']},
                                    {'recoverable_vnd': option.amount_vnd})
            or candidate['rationale'] not in reasons_for(option)
            or not set(candidate['knowledge_cited']) <= knowledge_ids):
        return None
    return option
