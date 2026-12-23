"""Owner rail evidence is an aggregate view of C02, never a second baseline."""
from copy import deepcopy
from dataclasses import replace
from datetime import date, timedelta

import pytest

from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.financial_intelligence.owner_metrics import channel_summary
from backend.policy_catalog import build_policy

from .helpers import AS_OF, PKG, RECEIVED

pytestmark = pytest.mark.dataset


@pytest.fixture(scope='module')
def bindings():
    package = ingest_package(PKG, 'rail-projection', RECEIVED,
                             merchants={'MCH-005', 'MCH-011', 'MCH-015', 'MCH-018', 'MCH-033'})
    results = {}
    for mid, snapshot in package.snapshots.items():
        ctx = EvaluationContext(snapshot, build_policy(snapshot), AS_OF)
        results[mid] = evaluate(ctx), ctx
    return results


def rail(release, ctx=None, partner='ONEPAY', channel='WEB'):
    rows = channel_summary(release, ctx)['channels']
    return next(r for row in rows if row['channel'] == channel for r in row['rails'] if r['partner'] == partner)


def test_partial_is_not_late_and_accounting_is_not_missing_cash(bindings):
    release, ctx = bindings['MCH-018']
    before = deepcopy(release.metrics)
    row = rail(release, ctx)
    assert row['timing'] == dict(due_orders=8, first_on_time_orders=8, first_late_orders=0,
                                 no_receipt_orders=0, full_on_time_orders=6, late_events=0)
    assert row['causes'] == [
        dict(code='SHIPPING_OMITTED', dimension='merchant_cash_shortfall', amount_vnd=70_000,
             affected=2, events=2, event_unit='lô đối soát'),
        dict(code='FEE_NOT_ACCRUED', dimension='accounting_adjustment', amount_vnd=2_042,
             affected=1, events=1, event_unit='lô đối soát')]
    observed = dict(sla_on_time_rate=.75, partial_receipt_orders=2, receipts_vnd=2_037_283,
                    sales_revenue_vnd=1_947_000)
    for key, value in observed.items():
        assert row['metrics'][key]['basis'] == 'observed'
        assert row['metrics'][key]['value'] == value
    row['metrics']['receipts_vnd']['value'] = 0
    assert release.metrics == before


def test_unpaid_does_not_mean_received_late_and_refunds_are_separate(bindings):
    release, ctx = bindings['MCH-011']
    assert rail(release, ctx, 'JNT')['timing'] == dict(
        due_orders=2, first_on_time_orders=1, first_late_orders=0, no_receipt_orders=1,
        full_on_time_orders=1, late_events=0)
    momo = rail(release, ctx, 'MOMO')
    assert momo['timing']['full_on_time_orders'] == momo['timing']['due_orders'] == 7
    assert momo['causes'] == [dict(code='STALE_FEE_SCHEDULE', dimension='accounting_adjustment',
                                   amount_vnd=4_264, affected=2, events=2, event_unit='lô đối soát')]
    duplicate = rail(release, ctx, 'VNPAY')
    assert duplicate['timing']['due_orders'] == 0
    assert duplicate['timing']['no_receipt_orders'] is None
    assert [(c['dimension'], c['amount_vnd'], c['events']) for c in duplicate['causes']] == [
        ('customer_refund_gross', 931_000, 1), ('merchant_cash_excess', 922_807, 1)]


@pytest.mark.parametrize('mid, channel, partner, code, unit', [
    ('MCH-005', 'POS', 'BANK_TRANSFER', 'TRANSFER_UNMATCHED', 'dòng ghi có'),
    ('MCH-015', 'POS', 'ONEPAY', 'CHARGEBACK', 'dòng ghi nợ'),
    ('MCH-033', 'WEB', 'GHTK', 'COD_NOT_REMITTED', 'vận đơn'),
])
def test_independent_non_batch_events(bindings, mid, channel, partner, code, unit):
    causes = rail(*bindings[mid], partner, channel)['causes']
    cause = next(c for c in causes if c['code'] == code)
    assert (cause['events'], cause['event_unit'], cause['affected']) == (2, unit, 2)


def test_one_late_batch_in_grace_is_two_late_orders_but_only_one_event(bindings):
    _, ctx = bindings['MCH-018']
    # This credit settles a short order and a fully paid one, both due on Oct 14.
    rows = tuple(replace(row, fields=dict(row.fields, booking_date=date(2026, 10, 15)))
                 if row.key == 'BNK-000882' else row for row in ctx.snapshot.records('bank_statement'))
    snapshot = replace(ctx.snapshot, collections=dict(ctx.snapshot.collections, bank_statement=rows))
    changed = replace(ctx, snapshot=snapshot)
    assert rail(evaluate(changed), changed)['timing'] == dict(
        due_orders=8, first_on_time_orders=6, first_late_orders=2, no_receipt_orders=0,
        full_on_time_orders=5, late_events=1)


@pytest.mark.parametrize('code', ['SHIPPING_OMITTED', 'DUPLICATE_CAPTURE', 'CANCEL_NOT_REFUNDED'])
def test_same_batch_and_replayed_links_do_not_establish_recurrence(bindings, code):
    release, ctx = bindings['MCH-018']
    # Give both members of a real shared batch distinct synthetic findings.
    original = next(f for f in release.findings if f.scope_id == 'ORD-01107')
    leg = next(i for i in release.impact_items if i.impact_key in original.impact_keys)
    first = replace(original, code=code, impact_keys=original.impact_keys * 2)
    second = replace(first, finding_key='other', scope_id='ORD-01135', impact_keys=('other-leg',),
                     evidence=('settlement_lines:STL-00877-003', 'settlement_lines:STL-00877-004'))
    orders = [replace(o, finding_keys=('other', 'other')) if o.order_id == second.scope_id else o
              for o in release.orders]
    other = replace(leg, impact_key='other-leg', order_id=second.scope_id, refs=second.evidence)
    altered = replace(release, findings=[first, second], impact_items=[leg, other], orders=orders)
    [cause] = rail(altered, ctx)['causes']
    assert (cause['code'], cause['affected'], cause['amount_vnd'], cause['events']) == (code, 2, 70_000, 1)


def test_unattributed_foreign_or_unverified_amounts_are_never_assigned(bindings):
    release, ctx = bindings['MCH-018']
    f = next(f for f in release.findings if f.scope_id == 'ORD-01107')
    leg = next(i for i in release.impact_items if i.impact_key in f.impact_keys)
    for invalid in [replace(leg, order_id=None), replace(leg, order_id='ORD-00047'),
                    replace(leg, merchant_id='MCH-011'), replace(leg, certainty='assumed')]:
        assert rail(replace(release, findings=[f], impact_items=[invalid]), ctx)['causes'] == []
    assert rail(replace(release, findings=[replace(f, verification_status='provisional')]), ctx)['causes'] == []


def test_ambiguous_source_cannot_create_a_repeat_or_reassign_money(bindings):
    release, ctx = bindings['MCH-018']
    f = next(f for f in release.findings if f.scope_id == 'ORD-01107')
    ambiguous = replace(f, evidence=f.evidence + ('settlement_lines:unbound',))
    [cause] = rail(replace(release, findings=[ambiguous]), ctx)['causes']
    assert (cause['events'], cause['affected']) == (0, 1)
    conflicting = replace(f, finding_key='conflict', code='FEE_OVERCHARGE')
    orders = [replace(o, finding_keys=(*o.finding_keys, 'conflict')) if o.order_id == f.scope_id else o
              for o in release.orders]
    assert rail(replace(release, orders=orders, findings=[f, conflicting]), ctx)['causes'] == []


def test_unknown_evidence_or_wrong_cut_is_never_treated_as_zero(bindings):
    release, ctx = bindings['MCH-018']
    partial = replace(release, capabilities=dict(release.capabilities, payout_absence=dict(available=False)))
    assert not rail(release)['causes']
    for row in (rail(release), rail(partial, ctx)):
        assert row['timing'] == dict(due_orders=8, full_on_time_orders=6, first_on_time_orders=None,
                                     first_late_orders=None, no_receipt_orders=None, late_events=None)
    with pytest.raises(PermissionError):
        rail(release, bindings['MCH-011'][1])
    with pytest.raises(ValueError):
        rail(release, replace(ctx, as_of=AS_OF - timedelta(days=1)))


def test_both_match_rates_and_the_excluded_orders_agree_with_the_brd(bindings):
    """AC-H1.1: 22/26 orders paid in full, 20/28 fully matched, and why two orders are left out."""
    def web(mid):
        return next(row['matching'] for row in channel_summary(*bindings[mid])['channels'] if row['channel'] == 'WEB')
    denim, organic = web('MCH-011'), web('MCH-018')
    assert denim['received'] == dict(numerator=22, denominator=26)
    assert (denim['matched'], denim['total']) == (20, 28)
    assert denim['excluded'] == [dict(order_id='ORD-00373', reason='charged_twice'),
                                 dict(order_id='ORD-00481', reason='partial_payment')]
    assert {'ORD-01255', 'ORD-01666'} <= set(denim['unmatched'])   # paid in full, the books still differ
    assert (organic['received']['numerator'], organic['received']['denominator']) == (23, 30)
    assert (organic['matched'], organic['total']) == (22, 32)
    for release, ctx in bindings.values():
        for row in channel_summary(release, ctx)['channels']:
            part = row['matching']
            assert part['received']['denominator'] + len(part['excluded']) == part['total'] == row['order_count']
            assert part['matched'] + len(part['unmatched']) == part['total']
    assert all('matching' not in row for row in channel_summary(bindings['MCH-011'][0])['channels'])


def test_an_order_with_an_unread_finding_is_not_fully_matched(bindings):
    release, ctx = bindings['MCH-011']
    [row] = [r for r in channel_summary(replace(release, findings=[]), ctx)['channels'] if r['channel'] == 'WEB']
    assert row['matching']['matched'] == 20
