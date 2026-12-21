"""Independent gross refund oracles. Synthetic events only, no model calls or persistence."""
from dataclasses import replace
from datetime import timedelta
from types import SimpleNamespace

import pytest

from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.customer_balance import customer_balance
from backend.financial_intelligence.engine import evaluate
from backend.financial_intelligence.matching import build_index
from backend.financial_intelligence.refund_review import refund_risk
from backend.governance.approval import approval_requirement
from backend.governance.refund import checked_refund, refundable_transactions
from backend.policy_catalog import build_policy
from backend.shared_state.errors import VersionConflict

from .helpers import AS_OF, RECEIVED, REPO

MID, ORDER = 'MCH-901', 'ORD-80008'


@pytest.fixture(scope='module')
def source():
    package = ingest_package(REPO / 'datasets/merchant-scenarios/package', 'refund-matrix', RECEIVED)
    snapshot = package.snapshots[MID]
    return EvaluationContext(snapshot, build_policy(snapshot), AS_OF)


def test_split_tender_excess_survives_permuted_rows_and_renamed_references(source):
    # Reverse identifier order too. Only the third capture exceeds the invoice.
    changes = {f'{prefix}-8000{n}': f'{prefix}-99{99-n}' for prefix in ('PAY', 'TXN') for n in (12, 13, 14)}

    def remap(row):
        key = changes.get(row.key, row.key)
        fields = {k: changes.get(v, v) if isinstance(v, str) else v for k, v in row.fields.items()}
        return replace(row, key=key, fields=fields, ref=replace(row.ref, key=key))

    snapshot = replace(source.snapshot, collections={
        name: tuple(remap(r) for r in reversed(rows)) for name, rows in source.snapshot.collections.items()})
    ix = build_index(snapshot, frozenset(c.provider_code for c in source.policy.contracts), source.engine_config)
    result = customer_balance(replace(source, snapshot=snapshot), ix, 'ORD-80006')
    assert result.original_vnd == result.remaining_vnd == 500_000
    charge, = result.allocations
    assert (charge['payment_id'], charge['provider_txn_id']) == ('PAY-9985', 'TXN-9985')


def test_excess_capture_repriced_at_its_own_date_never_reduces_customer_gross(source):
    from backend.financial_intelligence.forecast import charge_terms

    rows = source.snapshot.collections
    first, second = [p for p in rows['payments'] if p.get('order_id') == ORDER]
    change = first.get('completed_at').date() + timedelta(days=1)
    prior = next(c for c in source.policy.contracts if c.provider_code == 'VNPAY')
    policy = replace(source.policy, contracts=tuple(c for c in source.policy.contracts if c != prior) + (
        replace(prior, effective_to=change - timedelta(days=1)),
        replace(prior, contract_id='TEST-NEW', percent_bps=100, effective_from=change)))
    shifted = replace(second, fields=dict(second.fields, completed_at=second.get('completed_at') + timedelta(days=1),
                                           initiated_at=second.get('initiated_at') + timedelta(days=1),
                                           fee_vnd=9310, net_vnd=921690))
    refunds = tuple(replace(r, fields={k: v + timedelta(days=1) if k in ('requested_at', 'completed_at') else v
                                        for k, v in r.fields.items()}) if r.get('order_id') == ORDER else r
                    for r in rows['refunds'])
    payments = tuple(shifted if p.key == second.key else p for p in reversed(rows['payments']))
    snap = replace(source.snapshot, collections=dict(rows, payments=payments, refunds=refunds))
    ix = build_index(snap, frozenset(c.provider_code for c in policy.contracts), source.engine_config)
    prices = charge_terms(ix, policy, ix.orders[ORDER])
    assert [prices[k]['contractual_fee_vnd'] for k in (first.key, second.key)] == [8193, 9310]
    assert [prices[k]['contract_id'] for k in (first.key, second.key)] == [prior.contract_id, 'TEST-NEW']
    balance = customer_balance(replace(source, snapshot=snap, policy=policy), ix, ORDER)
    assert (balance.original_vnd, balance.settled_vnd, balance.remaining_vnd) == (931000, 300000, 631000)
    assert balance.allocations[0]['payment_id'] == second.key
    assert source.policy.resolve(MID, prior.provider_code, prior.method_code, change).candidates == (prior,)


# Explicit per-charge entitlements, independent of the engine's chronological allocation algorithm.
# Each tuple gives the captured gross, the fee withheld by the provider and the refundable portion.
LAYOUTS = {
    'full-then-two-extras': [(931000, 8193, 0), (400000, 3520, 400000), (600000, 5280, 600000)],
    'split-crossing-invoice': [(420000, 0, 0), (931000, 8193, 420000), (580001, 5104, 580001)],
    'cancelled-split-tender': [(300001, 2640, 300001), (630999, 5553, 630999)],
}
EVENTS = ('none', 'failed', 'pending', 'settled', 'partial-replay', 'pending-to-settled', 'partial-and-pending')


def scenario(ctx, layout, events):
    rows = dict(ctx.snapshot.collections)
    rows['sales_orders'] = tuple(
        replace(o, fields=dict(o.fields, fulfillment_status='cancelled'))
        if o.key == ORDER and layout == 'cancelled-split-tender' else o for o in rows['sales_orders'])
    # Use an unsettled order here. Fee and deduction corroboration on the actual batch is tested separately.
    rows['settlement_lines'] = tuple(r for r in rows['settlement_lines'] if r.get('settlement_id') != 'STL-80009')
    template = next(p for p in rows['payments'] if p.get('order_id') == ORDER)
    receipt = next(r for r in rows['refunds'] if r.get('order_id') == ORDER)
    charges, refunds, expected = [], [], []

    def notify(payment, status, value, ref):
        key = f'REF-MATRIX-{len(refunds)}'
        fields = dict(receipt.fields, refund_id=key, payment_id=payment, provider_refund_id=payment + ref,
                      amount_vnd=value, status=status,
                      completed_at=receipt.get('completed_at') if status == 'completed' else None)
        refunds.append(replace(receipt, key=key, fields=fields, ref=replace(receipt.ref, key=key)))

    for index, (amount, fee, gross) in enumerate(LAYOUTS[layout]):
        pid, txn = f'PAY-MATRIX-{index}', f'TXN-MATRIX-{index}'
        fields = dict(template.fields, payment_id=pid, provider_txn_id=txn, amount_vnd=amount, fee_vnd=fee,
                      net_vnd=amount-fee, completed_at=template.get('completed_at') + timedelta(minutes=index))
        charges.append(replace(template, key=pid, fields=fields, ref=replace(template.ref, key=pid)))
        if not gross:
            continue
        event = events[len(expected)]
        paid = held = 0
        if event == 'failed':
            notify(pid, 'failed', gross, 'A')
        elif event == 'pending':
            notify(pid, 'pending', gross, 'A')
            held = gross
        elif event == 'settled':
            notify(pid, 'completed', gross, 'A')
            paid = gross
        elif event == 'partial-replay':
            paid = gross - 1
            notify(pid, 'completed', paid, 'A')
            notify(pid, 'completed', paid, 'A')
        elif event == 'pending-to-settled':
            paid = 1
            notify(pid, 'pending', paid, 'A')
            notify(pid, 'completed', paid, 'A')
        elif event == 'partial-and-pending':
            paid, held = 100000, 190000
            notify(pid, 'completed', paid, 'A')
            notify(pid, 'pending', held, 'B')
        expected.append((pid, txn, gross, paid, held, gross-paid))
    for name, records in [('payments', charges), ('refunds', refunds)]:
        rows[name] = tuple(r for r in rows[name] if r.get('order_id') != ORDER) + tuple(reversed(records))
    return replace(ctx, snapshot=replace(ctx.snapshot, collections=rows)), expected


@pytest.mark.parametrize('layout', LAYOUTS)
@pytest.mark.parametrize('first', EVENTS)
@pytest.mark.parametrize('second', EVENTS)
def test_distinct_two_charge_histories(source, layout, first, second):
    ctx, expected = scenario(source, layout, (first, second))
    ix = build_index(ctx.snapshot, frozenset(c.provider_code for c in ctx.policy.contracts), ctx.engine_config)
    result = customer_balance(ctx, ix, ORDER)
    assert result.conflict is None
    keys = ('payment_id', 'provider_txn_id', 'original_vnd', 'settled_vnd', 'pending_vnd', 'remaining_vnd')
    assert [tuple(row[k] for k in keys) for row in result.allocations] == expected
    remaining = sum(row[-1] for row in expected)
    pending = sum(row[-2] for row in expected)
    limit = 0 if pending else remaining
    assert (result.remaining_vnd, result.pending_vnd, result.max_new_request_vnd) == (remaining, pending, limit)
    code = 'CANCEL_NOT_REFUNDED' if layout == 'cancelled-split-tender' else 'DUPLICATE_CAPTURE'
    assert refund_risk(ctx, [ORDER], code, limit + 1)
    if limit:
        assert refund_risk(ctx, [ORDER], code, limit) is None
    transactions = [dict(payment_id=p, provider_txn_id=t, amount_vnd=n)
                    for p, t, _, _, _, n in expected if n and not pending]
    assert refundable_transactions(result.details()) == transactions
    order = SimpleNamespace(order_id=ORDER, merchant_id=MID, refund_balance=result.details(),
                            customer_refund_gross_vnd=remaining)
    release = SimpleNamespace(orders=[order], may_activate=True, merchant_id=MID, release_id='R')
    allocations = [dict(payment_id=p, original_vnd=g, remaining_vnd=n) for p, _, g, _, _, n in expected]
    plan = dict(case_key=ORDER, release_id='R', obligation_kind='refund_customer', amount_basis='gross',
                recoverable_vnd=remaining, refund_remaining_vnd=remaining, refund_allocations=allocations)
    proof = dict(reference='TS-001', release_id='R', transactions=transactions)
    if not limit:
        with pytest.raises(VersionConflict):
            checked_refund(MID, plan, release, proof)
        return
    assert checked_refund(MID, plan, release, proof) == proof
    with pytest.raises(ValueError):
        checked_refund(MID, plan, release, dict(proof, transactions=transactions + transactions[:1]))
    # A correct aggregate still cannot move a single đồng to another charge.
    moved = [dict(txn, amount_vnd=txn['amount_vnd'] + (1 if i == 0 else -1))
             for i, txn in enumerate(transactions)]
    with pytest.raises(ValueError):
        checked_refund(MID, plan, release, dict(proof, transactions=moved))


@pytest.mark.parametrize('fault', [
    'wrong-charge', 'wrong-order', 'zero', 'negative', 'over-by-one', 'missing-reference',
    'future', 'before-request', 'unknown-status', 'conflicting-replay', 'fee-net-as-receipt', 'wrong-sign',
])
def test_ambiguous_evidence_never_creates_an_executable_refund(source, fault):
    rows = dict(source.snapshot.collections)
    receipt = next(r for r in rows['refunds'] if r.get('order_id') == ORDER)
    patches = {
        'wrong-charge': dict(payment_id='PAY-800017'), 'wrong-order': dict(order_id='ORD-80007'),
        'zero': dict(amount_vnd=0), 'negative': dict(amount_vnd=-1), 'over-by-one': dict(amount_vnd=931001),
        'missing-reference': dict(provider_refund_id=None), 'future': dict(completed_at=AS_OF + timedelta(seconds=1)),
        'before-request': dict(completed_at=receipt.get('requested_at') - timedelta(seconds=1)),
        'unknown-status': dict(status='disputed'),
    }
    if fault == 'conflicting-replay':
        key = 'REF-CONFLICT'
        rows['refunds'] += (replace(receipt, key=key, ref=replace(receipt.ref, key=key),
                                    fields=dict(receipt.fields, refund_id=key, amount_vnd=300001)),)
    elif fault in ('fee-net-as-receipt', 'wrong-sign'):
        amount = -291807 if fault == 'fee-net-as-receipt' else 300000
        rows['settlement_lines'] = tuple(replace(r, fields=dict(r.fields, amount_vnd=amount))
                                         if r.key == 'STL-80009-005' else r for r in rows['settlement_lines'])
    else:
        rows['refunds'] = tuple(replace(r, fields=dict(r.fields, **patches[fault])) if r == receipt else r
                                for r in rows['refunds'])
    ctx = replace(source, snapshot=replace(source.snapshot, collections=rows))
    release = evaluate(ctx)
    order = next(o for o in release.orders if o.order_id == ORDER)
    assert order.money_state == 'unknown'
    assert not refundable_transactions(order.refund_balance)
    assert refund_risk(ctx, [ORDER], 'DUPLICATE_CAPTURE', 1) == 'refund_unverified'
    assert not [item for item in release.obligations if item.kind == 'refund_customer'
                and set(item.finding_keys).intersection(order.finding_keys)]


@pytest.mark.parametrize('amount,required', [(999999, 1), (1000000, 1), (1000001, 2)])
@pytest.mark.parametrize('books', [False, True])
def test_exact_threshold_never_overrides_books_requirement(amount, required, books):
    proposal = SimpleNamespace(action_kind='refund', recoverable_vnd=amount, involves_books=books)
    assert approval_requirement(proposal)['approvers_required'] == (2 if books else required)


@pytest.mark.parametrize('replay', ['identical', 'pending', 'refund-uses-alias', 'conflicting-amount', 'conflicting-status'])
def test_one_provider_charge_with_two_payment_notifications(source, replay):
    rows = dict(source.snapshot.collections)
    original = next(p for p in rows['payments'] if p.key == 'PAY-800018')
    alias = 'PAY-REPLAY'
    fields = dict(original.fields, payment_id=alias)
    if replay == 'conflicting-amount':
        fields.update(amount_vnd=931001)
    elif replay == 'conflicting-status':
        fields.update(status='failed')
    elif replay == 'pending':
        fields.update(status='pending', completed_at=None)
    elif replay == 'refund-uses-alias':
        rows['refunds'] = tuple(replace(r, fields=dict(r.fields, payment_id=alias))
                                if r.get('order_id') == ORDER else r for r in rows['refunds'])
    rows['payments'] = (replace(original, key=alias, fields=fields, ref=replace(original.ref, key=alias)), *rows['payments'])
    ctx = replace(source, snapshot=replace(source.snapshot, collections=rows))
    release = evaluate(ctx)
    order = next(o for o in release.orders if o.order_id == ORDER)
    if replay.startswith('conflicting'):
        assert order.money_state == 'unknown'
        assert not refundable_transactions(order.refund_balance)
        assert refund_risk(ctx, [ORDER], 'DUPLICATE_CAPTURE', 1) == 'refund_unverified'
    else:
        # The second 931,000 capture owes 631,000 after one 300,000 refund.
        # Neither the 8,193 processing fee nor the settlement deduction reduces it again.
        assert order.customer_refund_gross_vnd == 631000
        assert refundable_transactions(order.refund_balance) == [
            dict(payment_id='PAY-800018', provider_txn_id='TXN-800018', amount_vnd=631000)]
        assert refund_risk(ctx, [ORDER], 'DUPLICATE_CAPTURE', 631001) == 'refund_already_paid'
