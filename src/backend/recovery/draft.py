"""Render a simulated package from verified evidence slots."""
from collections.abc import Iterable

from backend.agents.pii import mask_pii
from backend.common.canonical import digest

from .actions import Disposition, Option
from .context import RecoveryContext


def render(context: RecoveryContext, option: Option, known_pii: Iterable[str]) -> dict[str, str] | None:
    action = option.action
    if action.kind in Disposition:
        return None
    subject = {'claim': 'Request for reconciliation', 'refund': 'Customer refund review for KH-••••',
               'book_correction': 'Book correction review', 'chargeback_response': 'Dispute evidence review',
               'request_data': 'Evidence request'}[action.kind]
    amount = f'Amount for review: {option.amount_vnd:,} VND ({action.basis}).' if action.basis != 'none' else ''
    identifiers = '; '.join(f'{field}: {value}' for field, value in option.identifiers)
    body = '\n'.join(item for item in [subject, f'Case: {context.ref.case_key}.', amount, identifiers,
                     f'Counterparty: {option.responsible_party}.' if option.responsible_party else '',
                     f'Please verify: {"; ".join(option.checklist)}.' if option.checklist else '',
                     f'Evidence references: {", ".join(option.evidence_refs)}.' if option.evidence_refs else '',
                     'Please verify the evidence and advise the next step. No action has been executed.'] if item)
    return mask_pii(dict(subject=subject, recipient=option.responsible_party or 'merchant_finance',
                         channel=option.contact or 'not specified in sandbox', body=body), known_values=known_pii)


def scopes(context: RecoveryContext, option: Option) -> tuple[list[str], str]:
    subjects = sorted(item.obligation_id for item in option.obligations) or [context.ref.case_key]
    return subjects, digest([context.ref.merchant_id, option.action.family, option.responsible_party, subjects])
