"""End-to-end money checks, independent of proposal scoring and the agent layer."""
from collections import Counter
from dataclasses import replace
from datetime import date

import pytest

from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.financial_intelligence.model import Dim
from backend.financial_intelligence.refund_review import refund_risk
from backend.policy_catalog import build_policy
from backend.presentation.journey import OrderBook

from .helpers import AS_OF, RECEIVED, REPO, findings_of, read_rows

FIXTURE = REPO / "datasets" / "merchant-scenarios"
INDEX = {r["case_id"]: r for r in read_rows(FIXTURE / "index.csv")[1]}


@pytest.fixture(scope="module")
def contexts():
    package = ingest_package(FIXTURE / "package", "test-reconciliation", RECEIVED)
    return {mid: EvaluationContext(snapshot, build_policy(snapshot), AS_OF)
            for mid, snapshot in package.snapshots.items()}


@pytest.fixture(scope="module")
def releases(contexts):
    return {mid: evaluate(ctx) for mid, ctx in contexts.items()}


def subject(releases, case):
    index = INDEX[case]
    release = releases[index["merchant_id"]]
    orders = [state for state in release.orders if state.order_id in index["order_ids"].split("|")]
    return release, orders


def modify(ctx, collection, transform):
    collections = dict(ctx.snapshot.collections)
    collections[collection] = tuple(transform(row) for row in collections[collection])
    return replace(ctx, snapshot=replace(ctx.snapshot, collections=collections))


@pytest.mark.parametrize(("case", "received"), [
    ("P01", 600_000), ("P02", 889_440), ("P03", 750_000), ("P04", 530_000), ("P05", 480_000),
    ("R03", 914_614), ("R04", 914_614), ("R12", 0), ("B04", 780_000), ("B09", 640_000),
])
def test_settled_without_another_payment_or_refund(releases, case, received):
    release, [state] = subject(releases, case)
    assert state.attributed_receipt_vnd == received
    assert state.customer_refund_gross_vnd == state.open_exposure_vnd == 0
    assert state.money_state == "received" and not findings_of(release, state.order_id)
    if case == "P02":
        assert state.expected.contractual_net_vnd == received
        parts = state.expected.capture_schedule
        assert [p["paid_amount_vnd"] for p in parts] == [300_000, 600_000]
        assert [p["payment_fee_vnd"] for p in parts] == [0, 10_560]
        assert len({p["contract_id"] for p in parts}) == 2
        assert all(isinstance(p["due_with_grace"], date) for p in parts)


@pytest.mark.parametrize(("case", "original", "settled", "pending", "remaining", "limit"), [
    ("P06", 500_000, 0, 0, 500_000, 500_000),
    ("R01", 931_000, 0, 0, 931_000, 931_000),
    ("R02", 931_000, 300_000, 0, 631_000, 631_000),
    ("R05", 931_000, 0, 931_000, 931_000, 0),
    ("R06", 931_000, 0, 0, 931_000, 931_000),
    ("R07", 931_000, 310_000, 0, 621_000, 621_000),
    ("R08", 923_000, 300_000, 0, 623_000, 623_000),
    ("R09", 923_000, 600_000, 0, 323_000, 323_000),
    ("R10", 923_000, 0, 923_000, 923_000, 0),
    ("R11", 923_000, 200_000, 0, 723_000, 723_000),
])
def test_customer_gross_and_new_request_are_independent(contexts, releases, case, original, settled, pending,
                                                        remaining, limit):
    release, [state] = subject(releases, case)
    ctx = contexts[release.merchant_id]
    [finding] = findings_of(release, state.order_id)
    [item] = [o for o in release.obligations if o.obligation_id in finding.obligation_ids]
    assert item.kind == "refund_customer" and item.version
    assert item.amount_vnd == remaining == state.customer_refund_gross_vnd
    assert (item.original_vnd, item.settled_vnd, item.pending_vnd) == (original, settled, pending)
    assert item.max_new_request_vnd == limit
    assert sum(p["remaining_vnd"] for p in finding.details["refund_allocations"]) == remaining
    assert bool(finding.details["failed_refund_ids"]) == (case in {"R06", "R11"})
    assert refund_risk(ctx, [state.order_id], finding.code, remaining) == ("refund_pending" if pending else None)
    assert refund_risk(ctx, [state.order_id], finding.code, remaining + 1)


def test_replay_conflict_does_not_authorize_refund(contexts, releases):
    rel, [order] = subject(releases, "R07")
    ctx = contexts[rel.merchant_id]
    rows = [r for r in ctx.snapshot.records("refunds") if r.get("order_id") == order.order_id]
    assert len(rows) == 2
    altered = modify(ctx, "refunds", lambda r: replace(r, fields=dict(r.fields, amount_vnd=1))
                     if r == rows[0] else r)
    [state] = [s for s in evaluate(altered).orders if s.order_id == order.order_id]
    assert state.money_state == "unknown" and state.open_exposure_vnd is None
    assert refund_risk(altered, [order.order_id], order.primary_code, 1) == "refund_unverified"


def test_partial_refund_cannot_offset_another_charge(contexts, releases):
    rel, [order] = subject(releases, "R02")
    ctx = contexts[rel.merchant_id]
    captures = [p for p in ctx.snapshot.records("payments") if p.get("order_id") == order.order_id]
    first = min(captures, key=lambda p: p.get("completed_at"))
    altered = modify(ctx, "refunds", lambda r: replace(r, fields=dict(r.fields, payment_id=first.key))
                     if r.get("order_id") == order.order_id else r)
    assert refund_risk(altered, [order.order_id], order.primary_code, 1) == "refund_unverified"
    assert all(not f.obligation_ids for f in findings_of(evaluate(altered), order.order_id))


def test_pending_then_failed_changes_version_but_not_customer_debt(contexts, releases):
    rel, [order] = subject(releases, "R05")
    ctx = contexts[rel.merchant_id]
    altered = modify(ctx, "refunds", lambda r: replace(r, fields=dict(r.fields, status="failed"))
                     if r.get("order_id") == order.order_id else r)
    after = evaluate(altered)
    [before_item] = [o for o in rel.obligations if set(order.finding_keys).intersection(o.finding_keys)]
    [after_item] = [o for o in after.obligations if o.obligation_id == before_item.obligation_id]
    assert after_item.version != before_item.version
    assert before_item.max_new_request_vnd == 0
    assert after_item.max_new_request_vnd == after_item.amount_vnd == before_item.amount_vnd


def test_order_journey_shows_only_effective_refunds_and_pending_is_not_a_second_request(contexts, releases):
    release, [state] = subject(releases, "R07")
    book = OrderBook(contexts[release.merchant_id], release)
    info = book.info(state.order_id)
    assert len(info["refunds"]) == 1 and info["refund_balance"]["settled_vnd"] == 310_000
    [step] = [s for s in book.traces[state.order_id] if s.step == "refund"]
    assert (step.expected_vnd, step.actual_vnd) == (931_000, 310_000)
    [step] = [s for s in book.journey(state.order_id) if s["step"] == "refund"]
    assert "310.000" in step["note"] and "621.000" in step["note"]
    for case in ("R05", "R10"):
        [step] = [s for s in book.journey(INDEX[case]["order_ids"]) if s["step"] == "refund"]
        assert step["status"] == "wait" and "chưa lập lệnh mới" in step["note"]
    [step] = [s for s in book.journey(INDEX["R03"]["order_ids"]) if s["step"] == "refund"]
    assert step["status"] == "ok" and "Đã hoàn đủ" in step["note"]
    assert len(book.info(INDEX["P05"]["order_ids"])["payments"]) == 1


def test_reordered_payment_and_refund_notifications_do_not_change_conclusions(contexts, releases):
    release, _ = subject(releases, "R07")
    ctx = contexts[release.merchant_id]
    rows = {name: tuple(reversed(records)) for name, records in ctx.snapshot.collections.items()}
    changed = evaluate(replace(ctx, snapshot=replace(ctx.snapshot, collections=rows)))
    assert release.obligations == changed.obligations
    assert release.findings == changed.findings
    assert release.orders == changed.orders
    assert release.allocations == changed.allocations


@pytest.mark.parametrize(("case", "signed"), [
    ("B01", [1_000]), ("B02", [-12_000]), ("B03", [6_000]), ("B05", [30_000]),
    ("B06", [27_000]), ("B10", [-10_000, 10_000]), ("C09", [100_000]),
])
def test_batch_differences_stay_signed_and_are_not_assigned_to_orders(releases, case, signed):
    release, orders = subject(releases, case)
    sid = INDEX[case]["settlement_ids"]
    findings = [f for f in release.findings if f.scope_type == "settlement" and f.scope_id == sid]
    assert sorted(f.exposure_vnd for f in findings if f.is_exception) == signed
    assert all(o.open_exposure_vnd == 0 and o.money_state == "batch_review" for o in orders)
    for f in findings:
        d = f.details
        assert set(d["order_ids"]) == {o.order_id for o in orders}
        assert f.exposure_vnd == {"detail_minus_header": d["lines_vnd"] - d["header_vnd"],
                                  "header_minus_bank": d["header_vnd"] - d["bank_vnd"]}[d["stage"]]
        assert any(k.startswith("bank_statement:") for k in f.evidence)
    if case == "B06":
        assert len(orders) == 2 and all(o.attributed_receipt_vnd is None for o in orders)
    if case == "B05":
        assert orders[0].attributed_receipt_vnd == 750_000


def test_signed_reversals_do_not_create_a_second_debit_or_payout(releases):
    for case, expected in [("B08", [-640_000, 640_000]), ("B09", [-640_000, 640_000, 640_000])]:
        release, [order] = subject(releases, case)
        sid = INDEX[case]["settlement_ids"]
        amounts = [a.amount_vnd for a in release.allocations if a.layer == "bank->settlement" and a.target.key == sid]
        assert sorted(amounts) == expected
        assert order.attributed_receipt_vnd == sum(expected)
        assert order.open_exposure_vnd == 640_000 - sum(expected)
        assert [f.code for f in findings_of(release, order.order_id)] == (["ENG_PAYOUT_REVERSAL"] if case == "B08" else [])


def test_independent_fees_drawer_and_missing_subsidy(releases):
    rel, [order] = subject(releases, "F03")
    assert Counter(o.amount_vnd for o in rel.obligations if set(o.finding_keys).intersection(order.finding_keys)) == {
        20_000: 1, 2_000: 1}
    for case, expected in [("F04", -20_000), ("F05", 15_000), ("M03", 50_000), ("M04", 0)]:
        rel, [order] = subject(releases, case)
        assert order.open_exposure_vnd == expected
        if case == "M03":
            [f] = findings_of(rel, order.order_id)
            assert f.is_exception and f.verification_status == "provisional"
            assert any(t.target == "sales_orders:" + order.order_id for t in rel.verification_tasks)


def test_one_ledger_correction_has_two_opposite_entries(btc_releases):
    release = btc_releases["MCH-025"]
    pair = [f for f in release.findings if "payments:PAY-002053" in f.evidence and f.code == "ORDER_MAPPING_ERROR"]
    assert {f.scope_id for f in pair} == {"ORD-02056", "ORD-02057"}
    [item] = [o for o in release.obligations if o.obligation_id in {i for f in pair for i in f.obligation_ids}]
    assert item.involves_books and item.amount_vnd == 64_000 and item.kind == "correct_books"
    entries = [i for i in release.impact_items if i.impact_key in item.impact_keys]
    assert all(i.dimension == Dim.ALLOCATION for i in entries)
    assert sorted(i.amount_vnd for i in entries) == [-64_000, 64_000]
