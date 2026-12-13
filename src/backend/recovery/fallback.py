"""Select a safe and repeatable option from the filtered playbook."""
from .actions import Option
from .checks import reasons_for


def fallback(options: list[Option]) -> dict:
    ranks = {'refund': 0, 'wait_and_recheck': 1, 'chargeback_response': 2, 'claim': 3,
             'book_correction': 4, 'request_data': 5, 'no_action': 6}
    option = min(options, key=lambda item: (ranks[item.action.kind], not item.deadline_risk,
                                           -item.amount_vnd, item.action.code))
    return dict(action_code=option.action.code, recoverable_vnd=option.amount_vnd,
                amount_basis=option.action.basis, rationale=reasons_for(option)[0], knowledge_cited=[])
