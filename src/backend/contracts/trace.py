"""Locate divergences along channel routes without reclassifying findings."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from backend.data_integration.models import Record
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.matching import CAPTURE_OK
from backend.financial_intelligence.model import FinancialStateRelease, OrderState, Ref

from .models import TraceStep

_DEDUCTIONS = {'payment_fee', 'commission', 'withholding', 'shipping_fee', 'penalty'}


def _refs(records: Iterable[Record]) -> list[str]:
    return sorted({f'{record.collection}:{record.key}' for record in records})


def _sum(records: Iterable[Record]) -> int | None:
    amounts = [record.get('amount_vnd') for record in records]
    return sum(amounts) if amounts and None not in amounts else None


def _step(name: str, expected: int | None, actual: int | None, refs: list[str], *,
          pending: bool = False, diverged: bool = False, deduction: int | None = None) -> TraceStep:
    status = ('diverged' if diverged else 'pending' if pending else 'missing' if actual is None else
              'diverged' if expected is not None and expected != actual else 'ok')
    return TraceStep(name, expected, actual, deduction, refs, status)


def _order_steps(state: OrderState, order: Record, payments: list[Record], lines: list[Record],
                 bank_refs: list[str], ledger: Record | None, observed_refs: list[str]) -> list[TraceStep]:
    payable = order.get('customer_payable_vnd')
    expected = state.expected
    net = expected.contractual_net_vnd
    pending = state.money_state == 'in_transit'
    captures = [record for record in payments if record.get('status') in CAPTURE_OK]
    rails = {(record.get('provider_code'), record.get('method_code')) for record in captures}
    method = next(iter(rails))[1] if len(rails) == 1 else None
    payment = _sum(captures)
    settlement = _sum(lines)
    deduction = _sum(item for item in lines if item.get('line_type') in _DEDUCTIONS)
    expected_fee = (sum(value for field, value in expected.components.items() if field in _DEDUCTIONS)
                    if expected.components is not None else None)
    steps = [_step('order', payable, payable, _refs([order]))]
    documented_collection = 0 if payments and not captures else payment
    if method == 'COD' or expected.capture_basis == 'carrier_collected':
        steps += [_step('carrier_collection', payable, documented_collection, _refs(payments) + observed_refs),
                  _step('carrier_fee', expected_fee, deduction, _refs(lines), pending=pending and deduction is None,
                        deduction=-deduction if deduction is not None else None),
                  _step('carrier_remittance', net, settlement, _refs(lines) + observed_refs,
                        pending=pending and settlement is None,
                        diverged=state.money_state == 'short' and settlement is None and bool(captures))]
    elif method == 'ESCROW':
        steps.append(_step('platform_settlement', net, settlement, _refs(lines), pending=pending and settlement is None,
                           deduction=-deduction if deduction is not None else None))
    else:
        steps.append(_step('payment', payable, documented_collection, _refs(payments),
                           diverged=state.primary_code == 'FALSE_PAYMENT_SUCCESS'))
        if method not in {'CASH', 'TRANSFER', 'VIETQR'} or lines:
            steps.append(_step('settlement', net, settlement, _refs(lines), pending=pending and settlement is None,
                               deduction=-deduction if deduction is not None else None))
    if method != 'CASH':
        receipt = state.attributed_receipt_vnd
        steps.append(_step('bank', net, receipt if bank_refs or state.money_state in {'short', 'realized'} else None,
                           bank_refs, pending=pending and not bank_refs))
    booked_parts = [ledger.get(field) for field in ('bank_booked_vnd', 'cash_booked_vnd')] if ledger else []
    booked = sum(booked_parts) if booked_parts and None not in booked_parts else None
    steps.append(_step('books', None, booked, _refs([ledger]) if ledger else [],
                       pending=state.books_state == 'pending_expected', diverged=state.books_state == 'mismatch'))
    return steps


def trace_orders(ctx: EvaluationContext, release: FinancialStateRelease) -> dict[str, list[TraceStep]]:
    if (ctx.merchant_id != release.merchant_id or
            ctx.snapshot.snapshot_digest != release.input_versions.get('snapshot_digest')):
        raise ValueError('trace context does not match release')
    snap = ctx.snapshot
    records = {Ref(record.collection, record.key): record for name in
               ('sales_orders', 'payments', 'settlement_lines', 'ar_subledger', 'cod_shipments')
               for record in snap.records(name) if record.merchant_id == release.merchant_id}
    linked: dict[Ref, list[Record]] = defaultdict(list)
    banks: dict[Ref, list[str]] = defaultdict(list)
    settlements: dict[str, list[str]] = defaultdict(list)
    ledgers = {record.get('order_id'): record for record in snap.records('ar_subledger')}
    shipments: dict[str, list[Record]] = defaultdict(list)
    for record in snap.records('cod_shipments'):
        shipments[record.get('order_id')].append(record)
    for link in release.links:
        if link.status == 'confirmed' and link.relation in {'line->order', 'payment->order'} and link.source in records:
            linked[link.target].append(records[link.source])
    for item in release.allocations:
        if item.target and item.layer == 'bank->order':
            banks[item.target].append(str(item.source))
        if item.target and item.layer == 'bank->settlement':
            settlements[item.target.key].append(str(item.source))
    result = {}
    for state in release.orders:
        ref = Ref('sales_orders', state.order_id)
        if ref not in records:
            continue
        payments = [record for record in linked[ref] if record.collection == 'payments']
        lines = [record for record in linked[ref] if record.collection == 'settlement_lines']
        bank_refs = set(banks[ref]).union(*(settlements[line.get('settlement_id')] for line in lines))
        result[state.order_id] = _order_steps(state, records[ref], payments, lines, sorted(bank_refs),
                                              ledgers.get(state.order_id), _refs(shipments[state.order_id]))
    return result


def case_trace(ctx: EvaluationContext, release: FinancialStateRelease, case_key: str) -> list[TraceStep]:
    """Return an ordered trace; grouped cases show each member's route."""
    from .cases import case_refs

    cases = {case.case_key: case for case in case_refs(release)}
    case = cases.get(case_key)
    if case is None:
        return []
    traces = trace_orders(ctx, release)
    if not case_key.startswith('BOOKS-'):
        return traces.get(case_key, [])
    order_ids = {item.scope_id for item in release.findings if item.finding_key in case.finding_keys}
    return [step for oid in sorted(order_ids) for step in traces.get(oid, ())]
