from dataclasses import replace
from datetime import datetime
from pathlib import Path

import pytest

from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.channel_review.simulation import simulate
from backend.policy_catalog import build_policy


@pytest.fixture(scope="module")
def demo_releases():
    root = (Path(__file__).resolve().parents[3] / "H4B S1_Round 2_Topic 2_dataset"
            / "ai-merchant-revenue-assurance")
    if not root.is_dir():
        pytest.skip("BTC dataset is not present")
    as_of = datetime.fromisoformat("2026-12-02T23:59:59+07:00")
    data = ingest_package(root, "P1D", as_of, merchants={"MCH-018", "MCH-011"})
    results = []
    for snapshot in data.snapshots.values():
        ctx = EvaluationContext(snapshot, build_policy(snapshot), as_of)
        results.append((ctx, evaluate(ctx)))
    return results


def test_observed_baselines(demo_releases):
    non_sales = set()
    for _, release in demo_releases:
        baseline = release.metrics["channel_baseline"]
        assert {row["channel"] for row in baseline["segments"]} == {row.channel_code for row in release.orders}
        for row in baseline["segments"]:
            metrics = row["metrics"]
            for key in ("match_rate", "effective_fee_bps", "sla_on_time_rate", "exception_rate"):
                assert {"numerator", "denominator", "sample_size"} <= metrics[key].keys()
                assert metrics[key]["basis"] == "observed"
            assert sum(week["receipts_vnd"] for week in row["trend"]) == metrics["receipts_vnd"]["value"]
            assert sum(row["ageing_vnd"].values()) == metrics["open_exposure_vnd"]["value"]
        non_sales.update(baseline["non_sales_credits"])
    assert {"owner_funding", "bank_interest"} <= non_sales


def test_unassigned_credit_does_not_become_sales(demo_releases):
    ctx, original = demo_releases[0]
    bank = ctx.snapshot.records("bank_statement")
    credit = replace(bank[0], key="UNASSIGNED", fields={
        **bank[0].fields, "amount_vnd": 123, "counterparty": "Unrelated source",
        "end_to_end_id": None, "bank_ref": None, "description": None,
    }, tokens=())
    snapshot = replace(ctx.snapshot, collections={**ctx.snapshot.collections, "bank_statement": (*bank, credit)})
    release = evaluate(replace(ctx, snapshot=snapshot))
    baseline = release.metrics["channel_baseline"]
    assert baseline["non_sales_credits"]["unidentified_credit"]["amount_vnd"] == 123
    assert baseline["segments"] == original.metrics["channel_baseline"]["segments"]


def test_simulation_units_and_unknowns():
    metrics = {"daily_receipts_vnd": {"value": 100_000}, "settlement_calendar_days": {"value": 4},
               "sales_revenue_vnd": {"value": 3_650_000}, "processing_volume_vnd": {"value": 2_000_000},
               "effective_fee_bps": {"value": 200}}
    cases = simulate(metrics, 365)
    assert [case["name"] for case in cases] == ["low", "base", "high"]
    base = cases[1]["metrics"]
    reduction = base["days_faster"]["value"]
    assert base["working_capital_released_vnd"]["value"] == 100_000 * reduction
    assert base["annual_capital_cost_benefit_vnd"]["value"] == 12_000 * reduction
    assert base["annual_fee_savings_vnd"]["value"] == 200 * base["fee_delta_bps"]["value"]
    assert simulate({**metrics, 'processing_volume_vnd': {'value': None}}, 365)[1]['metrics'][
        'annual_fee_savings_vnd']['value'] is None
    assert all(metric["basis"] in {"observed", "assumed"} for case in cases for metric in case["metrics"].values())
    assert simulate({}, None)[1]["metrics"]["annual_fee_savings_vnd"]["value"] is None
