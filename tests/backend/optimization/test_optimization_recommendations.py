from types import SimpleNamespace

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import release_body
from backend.api.routes.optimization import routes
from backend.governance.identity import Principal
from backend.optimization.api import apply_owner_context, get_recommendations, recommend
from backend.shared_state.zones import InMemoryZoneStore

from test_optimization_baseline import demo_releases


@pytest.fixture(autouse=True)
def cached_mode(monkeypatch):
    monkeypatch.setenv("FINORA_AI_MODE", "cached")


def test_demo_coverage_fallback_and_idempotence(demo_releases):
    store = InMemoryZoneStore()
    for ctx, release in demo_releases:
        channels = {row.channel_code for row in release.orders}
        llm = ScriptedLLM({"optimization": [{"decision": "execute"}] * len(channels)})
        result = recommend(store, ctx, release, llm)
        assert {row["channel"] for row in result} == channels
        assert all(row["source"] == "fallback" for row in result)
        assert len(llm.calls) == len(channels)
        assert all(row["unknowns_for_owner"] and row["conditions"] for row in result)
        comparisons = [row["vpbank_alternative"] for row in result if row["vpbank_alternative"]]
        assert comparisons
        for comparison in comparisons:
            assert comparison["sources"][0]["observed_on"] == "2026-12-07"
            assert comparison["vpbank_fee_bps"] == {"value": None, "basis": "assumed", "unit": "bps"}
            assert comparison["vpbank_settlement_days"]["value"] is None
        assert recommend(store, ctx, release, llm) == get_recommendations(store, ctx.merchant_id) == result
        assert len(llm.calls) == len(channels)
        for row in result:
            assert len(store.history("Z7a", "StrategyRecommendation", ctx.merchant_id, row["channel"])) == 1
            assert all(ref["version"] == 1 for ref in row["scenario_refs"])


def test_owner_context_changes_decision_and_keeps_rejections(demo_releases):
    ctx, release = demo_releases[0]
    store = InMemoryZoneStore()
    llm = ScriptedLLM({})
    initial = recommend(store, ctx, release, llm)
    available = next(row for row in initial if "process_change" in row["valid_actions"])
    channel = available["channel"]
    apply_owner_context(store, ctx.merchant_id, {channel: {"goal": "continuity"}})
    unchanged = {row["channel"]: row for row in recommend(store, ctx, release, llm)}[channel]
    assert unchanged["decision"] == "keep"
    apply_owner_context(store, ctx.merchant_id, {channel: {"goal": "reconciliation"}})
    assert all(row["freshness"] == "needs_recheck" for row in get_recommendations(store, ctx.merchant_id))
    changed = {row["channel"]: row for row in recommend(store, ctx, release, llm)}[channel]
    assert changed["decision"] == "process_change"
    apply_owner_context(store, ctx.merchant_id, {channel: {"rejected_decisions": ["process_change"]}})
    apply_owner_context(store, ctx.merchant_id, {channel: {"goal": "reconciliation"}})
    rejected = {row["channel"]: row for row in recommend(store, ctx, release, llm)}[channel]
    assert rejected["decision"] == "keep"
    assert "process_change" not in rejected["valid_actions"]


def test_valid_ai_choice_uses_vetted_explanation(demo_releases):
    ctx, release = demo_releases[0]
    options = [{"decision": "keep", "lead_with": "drawback"}] * len({row.channel_code for row in release.orders})
    llm = ScriptedLLM({"optimization": options})
    rows = recommend(InMemoryZoneStore(), ctx, release, llm)
    assert all(row["decision"] == "keep" and row["source"] == "ai"
               and row["rationale"].startswith(row["drawback"]) for row in rows)
    assert all(not call["tools"] and ctx.merchant_id not in call["messages"][-1]["content"] for call in llm.calls)


def test_routes_enforce_principal_scope_and_run_advice(monkeypatch, demo_releases):
    ctx, release = demo_releases[0]
    db = InMemoryZoneStore()._db
    monkeypatch.setattr(db, "get_view", lambda _: {"payload": {"release_id": release.release_id}}, raising=False)
    monkeypatch.setattr(db, "get_release", lambda _: release_body(release), raising=False)
    api = SimpleNamespace(db=db, dataset=None, as_of=ctx.as_of)
    entry = SimpleNamespace(snapshot=ctx.snapshot, release=release)
    monkeypatch.setattr("backend.api.routes.optimization.run_pipeline", lambda *_: SimpleNamespace(results=[entry]))
    llm = ScriptedLLM({})
    monkeypatch.setattr("backend.api.routes.optimization.recommend",
                        lambda store, ctx, release, _, **kwargs: recommend(store, ctx, release, llm, **kwargs))
    channels, listing, run = [handler for _, _, handler in routes(api)]
    owner = Principal("owner", "Test Owner", {ctx.merchant_id: "owner"})
    manager = Principal("manager", "Test Manager", {ctx.merchant_id: "manager"})
    outsider = Principal("other", "Other Owner", {"another-merchant": "owner"})
    args = (ctx.merchant_id,), {}, {}
    with pytest.raises(PermissionError):
        channels(*args, outsider)
    with pytest.raises(PermissionError):
        run(*args, manager)
    assert channels(*args, owner)["segments"]
    assert not listing(*args, owner)["recommendations"]
    assert run(*args, owner)["recommendations"] == listing(*args, owner)["recommendations"]
    assert db.audit_log[-1]["actor"] == owner.account_id
