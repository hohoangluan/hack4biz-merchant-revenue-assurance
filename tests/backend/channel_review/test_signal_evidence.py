"""Financial evidence used to describe recurring causes to the channel review."""
import json
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import pytest

from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.policy_catalog import build_policy
from backend.presentation.owner import channels
from backend.channel_review.api import channel_metrics
from backend.channel_review.rules import group_segments
from backend.channel_review.signals import attach_signals, channel_summary


@pytest.fixture(scope="module")
def snapshots():
    root = (Path(__file__).resolve().parents[3] / "H4B S1_Round 2_Topic 2_dataset"
            / "ai-merchant-revenue-assurance")
    if not root.is_dir():
        pytest.skip("BTC dataset is not present")
    cutoff = datetime.fromisoformat("2026-12-02T23:59:59+07:00")
    data = ingest_package(root, "signals", cutoff)
    return {mid: EvaluationContext(s, build_policy(s), cutoff) for mid, s in data.snapshots.items()}


def segments_for(ctx):
    release = evaluate(ctx)
    segments = channel_metrics(ctx, release)["segments"]
    attach_signals(ctx, release, segments)
    return group_segments(segments)


def signal_for(ctx, channel, method, partner):
    return next(row for row in segments_for(ctx)[channel] if (row["channel"], row["method"], row["partner"])
                == (channel, method, partner)).get("signal")


def test_every_signal_matches_the_owner_channel_projection(snapshots):
    segment_count = primary_count = signal_count = channel_count = 0
    for ctx in snapshots.values():
        release = evaluate(ctx)
        segments = channel_metrics(ctx, release)["segments"]
        attach_signals(ctx, release, segments)
        owner_channels = channels(release, ctx)["channels"]
        groups = group_segments(segments)
        for ch in owner_channels:
            channel_count += 1
            summary = channel_summary(groups[ch["channel"]])
            assert summary["sales_revenue_vnd"] == ch["sales_vnd"]
            assert summary["order_count"] == ch["order_count"]
            assert summary["exception_orders"] == ch["exception_orders"]
            assert len(summary["partners"]) == len(ch["rails"])
            serialized = json.dumps(summary)
            assert not any(key in serialized for key in ("order_refs", "batch_ids", "contract_ids", "ORD-", "STL-"))
        rails = {(ch["channel"], r["method"], r["partner"]): r
                 for ch in owner_channels for r in ch["rails"]}
        assert len(rails) == len(segments)
        for segment in segments:
            segment_count += 1
            rail = rails[segment["channel"], segment["method"], segment["partner"]]
            assert rail["metrics"]["order_count"] == segment["metrics"]["order_count"]
            assert rail["causes"] == segment["causes"]
            assert rail["timing"] == segment["timing"]
            if segment["signals"]:
                primary_count += 1
                assert segment["signal"] == segment["signals"][0]
            for signal in segment["signals"]:
                signal_count += 1
                assert signal["total"] == rail["metrics"]["order_count"]["value"]
                assert any(cause.items() <= signal.items() for cause in rail["causes"])
    assert (len(snapshots), channel_count, segment_count, primary_count, signal_count) == (40, 99, 474, 21, 24)


def test_channel_includes_singletons_and_multiple_recurring_causes_without_recounting_an_order(snapshots):
    ctx = snapshots["MCH-018"]
    original = segments_for(ctx)["WEB"]
    onepay = next(row for row in original if row["partner"] == "ONEPAY")
    assert [(c["code"], c["affected"], c["amount_vnd"]) for c in onepay["causes"]] == [
        ("SHIPPING_OMITTED", 2, 70_000), ("FEE_NOT_ACCRUED", 1, 2_042)]
    assert [s["code"] for s in onepay["signals"]] == ["SHIPPING_OMITTED"]
    # A second unbooked fee concerns a sale already missing its shipping amount.
    ledger = tuple(replace(r, fields={**r.fields, "fee_booked_vnd": 0}) if r.get("order_id") == "ORD-00394" else r
                   for r in ctx.snapshot.records("ar_subledger"))
    snapshot = replace(ctx.snapshot, collections={**ctx.snapshot.collections, "ar_subledger": ledger})
    rows = segments_for(replace(ctx, snapshot=snapshot))["WEB"]
    changed = next(row for row in rows if row["partner"] == "ONEPAY")
    assert {s["code"]: s["affected"] for s in changed["signals"]} == {"FEE_NOT_ACCRUED": 2, "SHIPPING_OMITTED": 2}
    assert channel_summary([changed])["exception_orders"] == 3
    assert channel_summary(original)["exception_orders"] == channel_summary(rows)["exception_orders"] == 8


def test_cod_replay_compares_identical_orders_separately_from_observed_receipts(snapshots):
    summary = channel_summary(segments_for(snapshots["MCH-033"])["WEB"])
    assert (summary["order_count"], summary["sales_revenue_vnd"], summary["exception_orders"]) == (16, 7_676_000, 3)
    cod = {p["partner"]: p for p in summary["partners"] if p["method"] == "COD"}
    assert {k: (p["timing"]["full_on_time_orders"], p["timing"]["due_orders"]) for k, p in cod.items()} == {
        "GHTK": (1, 3), "GHN": (2, 2), "JNT": (1, 1)}
    assert cod["GHTK"]["timing"]["no_receipt_orders"] == 2
    assert cod["GHTK"]["observed_fee_vnd"] == 21_695 and cod["GHTK"]["fee_sample_size"] == 1
    switches = [s for s in summary["switches"] if s["from_partner"] == "GHTK"]
    assert {s["to_partner"] for s in switches} == {"GHN", "JNT"}
    for s in switches:
        # Each contract charges 1.5% of collected COD plus 11,000 VND per shipment.
        assert s["base_vnd"] == 713_000 + 1_195_000 + 106_000
        assert s["from_fee_vnd"] == s["to_fee_vnd"] == 21_695 + 28_925 + 12_590
        assert s["count"] == s["same_day_orders"] == 3
        assert s["earlier_orders"] == s["later_orders"] == s["saving_vnd"] == 0


def test_missing_fee_sample_is_unknown_and_unrelated_channels_cannot_be_combined(snapshots):
    groups = segments_for(snapshots["MCH-018"])
    summary = channel_summary(groups["WEB"])
    ghtk = next(p for p in summary["partners"] if p["partner"] == "GHTK")
    assert ghtk["fee_sample_size"] == 0
    assert ghtk["observed_fee_vnd"] is ghtk["observed_fee_base_vnd"] is ghtk["effective_fee_bps"] is None
    with pytest.raises(ValueError):
        channel_summary(groups["WEB"] + groups["POS"])


def test_carrier_collected_is_a_full_customer_payment_even_if_merchant_payout_is_missing(snapshots):
    signal = signal_for(snapshots["MCH-033"], "WEB", "COD", "GHTK")
    assert signal["code"] == "COD_NOT_REMITTED"
    assert (signal["events"], signal["affected"], signal["total"]) == (2, 2, 3)
    # Verify independently against the collected amounts and fees on both shipment records.
    assert signal["amount_vnd"] == (1_195_000 - 28_925) + (106_000 - 12_590)
    assert signal["diagnosis"]["customer_payments_matching_order_total"] == 2
    assert signal["diagnosis"]["obligations"] == ["collect_from_partner"]


def test_duplicate_capture_is_not_an_exact_match_to_the_order_total(snapshots):
    ctx = snapshots["MCH-018"]
    payments = ctx.snapshot.records("payments")
    original = next(p for p in payments if p.get("order_id") == "ORD-00394")
    duplicate = replace(original, key="SECOND-PAYMENT",
                        fields={**original.fields, "provider_txn_id": "SECOND-TRANSACTION"})
    snapshot = replace(ctx.snapshot, collections={**ctx.snapshot.collections, "payments": (*payments, duplicate)})
    signal = signal_for(replace(ctx, snapshot=snapshot), "WEB", "CARD", "ONEPAY")
    assert signal["code"] == "SHIPPING_OMITTED" and signal["affected"] == 2
    assert signal["diagnosis"]["customer_payments_matching_order_total"] == 1


def test_only_the_batch_for_the_affected_component_counts(snapshots):
    ctx = snapshots["MCH-005"]
    # The sale and commission for this order are in different batches.
    lines = tuple(replace(line, fields={**line.fields, "settlement_id": "STL-00955"})
                  if line.key == "STL-00777-001" else line
                  for line in ctx.snapshot.records("settlement_lines"))
    snapshot = replace(ctx.snapshot, collections={**ctx.snapshot.collections, "settlement_lines": lines})
    signal = signal_for(replace(ctx, snapshot=snapshot), "SFOOD", "ESCROW", "SHOPEEFOOD")
    assert signal["code"] == "COMMISSION_NOT_ACCRUED"
    assert signal["batch_ids"] == ["STL-00777", "STL-00955", "STL-01528"]
    assert signal["events"] == 3 and signal["amount_vnd"] == 42_640 + 21_525 + 15_785


def test_distinct_refund_batches_count_even_when_sales_settled_earlier(snapshots):
    signal = signal_for(snapshots["MCH-037"], "POS", "VIETQR", "VIETQR")
    assert signal["code"] == "REFUND_NOT_SYNCED" and signal["dimension"] == "accounting_adjustment"
    assert signal["amount_vnd"] == 236_000 + 42_000 and signal["total"] == 9
    assert signal["batch_ids"] == ["STL-00169", "STL-01359"]
    assert "refunds" in signal["diagnosis"]["records"]


@pytest.mark.parametrize("change", [{"amount_vnd": 180_000}, {"completed_at": None}])
def test_unconfirmed_refund_amount_or_date_cannot_support_a_recurring_book_error(snapshots, change):
    ctx = snapshots["MCH-037"]
    refunds = tuple(replace(row, fields={**row.fields, **change}) if row.get("order_id") == "ORD-00018" else row
                    for row in ctx.snapshot.records("refunds"))
    snapshot = replace(ctx.snapshot, collections={**ctx.snapshot.collections, "refunds": refunds})
    assert signal_for(replace(ctx, snapshot=snapshot), "POS", "VIETQR", "VIETQR") is None
