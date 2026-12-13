"""Evaluate positive C02 evidence; progress notes cannot settle a case."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Literal

from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.model import FinancialStateRelease

Attribution = Literal['self_arrived', 'after_intervention', 'attributed_recovery']


@dataclass(frozen=True)
class VerifiedOutcome:
    amount_vnd: int
    effective_at: datetime | None
    request_ref: str | None = None
    scope_key: str | None = None
    simulated: bool = False
    evidence_refs: tuple[str, ...] = ()
    upper_bound: datetime | None = None


def classify(outcome: VerifiedOutcome, handoff: dict | None) -> Attribution | None:
    if handoff is None:
        return 'self_arrived'
    handed_at = datetime.fromisoformat(handoff['at'])
    if outcome.effective_at is None:
        return 'self_arrived' if outcome.upper_bound and outcome.upper_bound <= handed_at else None
    if outcome.effective_at <= handed_at:
        return 'self_arrived'
    if (outcome.request_ref and outcome.request_ref == handoff['handoff_id']
            or outcome.scope_key and outcome.scope_key == handoff['scope_key']):
        return 'attributed_recovery'
    return 'after_intervention'


def recheck_due(status: str, recheck_on: str | None, as_of: date) -> bool:
    return status in {'watching', 'no_action'} and bool(recheck_on and date.fromisoformat(recheck_on) <= as_of)


def verified_outcome(release: FinancialStateRelease, case: dict, proposal: dict, *,
                     ctx: EvaluationContext | None = None) -> VerifiedOutcome | None:
    """Use explicit exact-binding evaluations or positive, settled bank allocations."""
    case_ref = case['case_ref']
    if case_ref['merchant_id'] != release.merchant_id:
        raise PermissionError('outcome outside merchant scope')
    order_ids = set(case['order_ids'])
    obligation_ids = set(proposal.get('obligation_ids', case_ref['obligation_ids']))
    cut = datetime.fromisoformat(release.as_of)
    if (not release.may_activate or release.release_id == case_ref['release_id']
            or cut < datetime.fromisoformat(proposal.get('release_as_of', release.as_of))):
        return None
    if any(item.obligation_id in obligation_ids and item.status == 'open' and item.amount_vnd != 0
           and item.kind != 'watch' for item in release.obligations):
        return None
    for event in release.event_intents:
        if (event.get('event') != 'OutcomeVerified' or event.get('merchant_id') != release.merchant_id
                or event.get('release_id') != release.release_id or event.get('case_key') != case_ref['case_key']
                or set(event.get('obligation_ids', ())) != obligation_ids or event.get('remaining_vnd') != 0
                or not event.get('evidence_refs') or type(event.get('amount_vnd')) is not int
                or event['amount_vnd'] < proposal.get('recoverable_vnd', 0)):
            continue
        try:
            effective = datetime.fromisoformat(event['effective_at']) if event.get('effective_at') else None
        except (TypeError, ValueError):
            continue
        if effective is None or effective.tzinfo is None or effective > cut:
            continue
        return VerifiedOutcome(event['amount_vnd'], effective, event.get('request_ref'), event.get('scope_key'),
                               bool(event.get('simulated')), tuple(event['evidence_refs']), cut)
    if proposal.get('obligation_kind') not in {'collect_from_partner', 'watch'} or len(order_ids) != 1:
        return None
    if proposal.get('action_kind') not in {'wait_and_recheck', 'no_action', 'claim'}:
        return None
    state = next((item for item in release.orders if item.order_id in order_ids), None)
    if state is None or state.merchant_id != release.merchant_id or state.money_state != 'received':
        return None
    minimum = proposal.get('recoverable_vnd') or case_ref['amount_at_stake_vnd']
    if not minimum or state.attributed_receipt_vnd is None or state.attributed_receipt_vnd < minimum:
        return None
    direct = {item.source.key for item in release.allocations if item.layer == 'bank->order'
              and item.target and item.target.collection == 'sales_orders' and item.target.key in order_ids
              and item.source.collection == 'bank_statement' and item.amount_vnd > 0}
    dates: set[date] = set()
    if ctx is not None:
        line_keys = {item.source.key for item in release.allocations if item.layer == 'settlement->order'
                     and item.target and item.target.collection == 'sales_orders' and item.target.key in order_ids}
        settlement_ids = {row.get('settlement_id') for row in ctx.snapshot.records('settlement_lines')
                          if row.key in line_keys and row.merchant_id == release.merchant_id}
        direct |= {item.source.key for item in release.allocations if item.layer == 'bank->settlement'
                   and item.target and item.target.key in settlement_ids and item.amount_vnd > 0}
        dates = {row.get('booking_date') for row in ctx.snapshot.records('bank_statement')
                 if row.key in direct and row.merchant_id == release.merchant_id and row.get('booking_date')}
    if not direct and ctx is not None:
        return None
    refs = tuple(f'bank_statement:{key}' for key in sorted(direct)) or (f'release:{release.release_id}',)
    upper = min(cut, datetime.combine(max(dates) + timedelta(days=1), time.min, cut.tzinfo)) if dates else cut
    return VerifiedOutcome(minimum, None, evidence_refs=refs, upper_bound=upper)
