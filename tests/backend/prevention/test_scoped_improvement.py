from dataclasses import replace

from backend.agents.fake import ScriptedLLM
from backend.governance import output_guard
from backend.presentation.owner import recommendations
from backend.prevention.api import apply_owner_context, get_recommendations, recommend
from backend.prevention.vpbank import focused_comparison
from backend.shared_state.zones import InMemoryZoneStore
from test_prevention_baseline import demo_releases


def test_cash_and_each_incumbent_stay_separate(demo_releases, monkeypatch):
    monkeypatch.setenv("FINORA_AI_MODE", "off")
    for ctx, release in demo_releases:
        store = InMemoryZoneStore()
        rows = recommend(store, ctx, release, None)
        view = recommendations(store, release)["items"]
        for row, item in zip(rows, view, strict=True):
            expected = {(s["method"], s["partner"]) for s in row["segments"]
                        if s["method"] not in {"unknown", "CASH"} and s["partner"] != "VPBANK"}
            assert {(c["method"], c["partner"]) for c in item["vpbank_comparisons"]} == expected
            assert item["channel_decision"] == "keep"
            if item["vpbank"]:
                assert all(item["vpbank"][k] == item["focus_segment"][k] for k in ("method", "partner"))
            if ctx.merchant_id == "MCH-018" and item["channel"] == "POS":
                assert item["focus_segment"]["method"] == "CASH" and item["metrics"]["order_count"]["value"] == 9
                assert item["vpbank"] is item["vpbank_note_vi"] is item["process_trial"] is None
                assert "process_change" not in item["options"]
                momo = next(c for c in item["vpbank_comparisons"] if c["partner"] == "MOMO")
                assert momo["order_count"] == 6 and momo["status"] == "no_direct_equivalent"
                assert not focused_comparison([momo], "WEB", momo)
                assert not focused_comparison([momo], "POS", dict(method=momo["method"], partner="ZALOPAY"))


def test_trial_counts_same_cause_once_per_batch_and_separates_books(demo_releases, monkeypatch):
    monkeypatch.setenv("FINORA_AI_MODE", "off")
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == "MCH-018")
    store = InMemoryZoneStore()
    web = next(row for row in recommend(store, ctx, release, None) if row["channel"] == "WEB")
    trial = web["process_trial"]
    assert (trial["affected"], trial["total"], trial["other_orders"], trial["events"]) == (2, 8, 6, 2)
    assert trial["order_refs"] == ["ORD-00394", "ORD-01107"]
    assert trial["amount_vnd"] == 70000 and "phí vận chuyển" in trial["accountant"]
    assert web["metrics"]["exception_rate"]["numerator"] == 3
    assert web["channel_decision"] == "keep" and "process_change" in web["valid_actions"]
    assert web["vpbank_alternative"]["product"] == "EcomPay"
    assert "order_refs" not in str(recommendations(store, release))
    apply_owner_context(store, ctx.merchant_id, {"WEB": {"allow_process_changes": False}})
    assert not next(row for row in recommend(store, ctx, release, None) if row["channel"] == "WEB")["process_trial"]

    # One payout covering two orders gives only one observed incident.
    lines = ctx.snapshot.records("settlement_lines")
    merged = tuple(replace(row, fields={**row.fields, "settlement_id": "STL-00295"})
                   if row.get("settlement_id") == "STL-00877" else row for row in lines)
    snapshot = replace(ctx.snapshot, collections={**ctx.snapshot.collections, "settlement_lines": merged})
    rows = recommend(InMemoryZoneStore(), replace(ctx, snapshot=snapshot), release, None)
    assert not next(row for row in rows if row["channel"] == "WEB")["process_trial"]


def test_blocked_explanation_rebuilds_decision_and_cache_cannot_cross_guard_modes(demo_releases, monkeypatch):
    monkeypatch.setenv("FINORA_AI_MODE", "cached")
    monkeypatch.setenv("FINORA_DECISION2_MODE", "enforce")
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == "MCH-018")
    store = InMemoryZoneStore()
    def block(data, questions):
        assert "ORD-" not in data
        return dict.fromkeys(questions, 0.99)
    monkeypatch.setattr(output_guard, "_score", block)
    ai = ScriptedLLM({"prevention": [dict(decision="keep", rationale_vi="Đề xuất thử riêng.")] * 4})
    rows = recommend(store, ctx, release, ai)
    assert all(row["source"] == "fallback" and row["trace"]["decision_review"]["blocking"] for row in rows)
    assert "Đề xuất thử riêng" not in str(rows)
    assert next(row for row in rows if row["channel"] == "WEB")["decision"] == "process_change"
    monkeypatch.setenv("FINORA_DECISION2_MODE", "off")
    assert all(row["source"] == "ai" for row in recommend(store, ctx, release, ai))
    monkeypatch.setenv("FINORA_DECISION2_MODE", "enforce")
    cached = get_recommendations(store, ctx.merchant_id)
    assert all(row["freshness"] == "needs_recheck" for row in cached)
    assert "Đề xuất thử riêng" not in str(cached)
