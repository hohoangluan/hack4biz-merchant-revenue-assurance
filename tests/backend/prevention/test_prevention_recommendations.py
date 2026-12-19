from types import SimpleNamespace

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.routes.prevention import routes
from backend.common.canonical import digest
from backend.governance.identity import Principal
from backend.prevention.api import apply_owner_context, get_recommendations, recommend
from backend.prevention.owner import owner_context, recommendation_version
from backend.shared_state import zones
from backend.shared_state.zones import InMemoryZoneStore

from test_prevention_baseline import demo_releases


@pytest.fixture(autouse=True)
def cached_mode(monkeypatch):
    monkeypatch.setenv("FINORA_AI_MODE", "cached")


def test_default_channel_comparisons_and_web_break_even(demo_releases):
    for ctx, release in demo_releases:
        store = InMemoryZoneStore()
        rows = recommend(store, ctx, release, ScriptedLLM({}))
        for row in rows:
            assert row['channel_decision'] == 'keep'
            choices = {item['decision']: item for item in row['alternatives']}
            assert set(choices) == {'keep', 'add', 'change_provider', 'drop'}
            assert choices['keep']['net_benefit_vnd'] == 0
            assert all(item['owner_decides'] for item in choices.values())
            assert all(not item['eligible'] for k, item in choices.items() if k != 'keep')
            if row['channel'] == 'WEB':
                gateway = [c for c in row['vpbank_comparisons'] if c['product'] == 'EcomPay']
                assert gateway
                for c in gateway:
                    threshold = c['break_even']
                    assert (threshold['count'], threshold['fee_vnd'], threshold['base_vnd']) == {
                        'MCH-018': (16, 65485, 3969000), 'MCH-011': (13, 167899, 10181000)
                    }[ctx.merchant_id]
                    assert '1,65%' in ' '.join(c['when_better'])
                    assert c['vpbank_fee_bps']['value'] is None


def test_demo_coverage_fallback_and_idempotence(demo_releases):
    store = InMemoryZoneStore()
    for ctx, release in demo_releases:
        channels = {row.channel_code for row in release.orders}
        llm = ScriptedLLM({"prevention": [{"decision": "execute"}] * len(channels)})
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
    rationale = "Giữ phương thức thu hiện tại trong lúc kiểm tra chất lượng bảng kê."
    options = [{"decision": "keep", "rationale_vi": rationale}] * len({row.channel_code for row in release.orders})
    llm = ScriptedLLM({"prevention": options})
    rows = recommend(InMemoryZoneStore(), ctx, release, llm)
    assert all(row["decision"] == "keep" and row["source"] == "ai" and row["rationale"] == rationale for row in rows)
    assert all(not call["tools"] and ctx.merchant_id not in call["messages"][-1]["content"] for call in llm.calls)


def test_legacy_run_and_constraints_survive_rename_without_resetting_strategy_version(monkeypatch, demo_releases):
    ctx, release = demo_releases[0]
    mid = ctx.merchant_id
    store = InMemoryZoneStore()
    channel = release.orders[0].channel_code
    constraints = {channel: {"allow_drop": False}}
    row = {"channel": channel, "release_id": release.release_id, "decision": "keep", "input_key": "old"}
    old_writer = "optimization"
    with monkeypatch.context() as old:
        old.setattr(zones, "ZONE_OWNERS", {**zones.ZONE_OWNERS, "Z7a": old_writer})
        store.put("Z7a", "OptimizationContext", mid, "owner", constraints, old_writer)
        store.put("Z7a", "StrategyRecommendation", mid, channel, row, old_writer)
        run = dict(owner_context_digest=digest(constraints), recommendation_refs=[
            dict(zone="Z7a", kind="StrategyRecommendation", key=channel, version=1)])
        for key in ("old", "last"):
            store.put("Z7a", "OptimizationRun", mid, "current", dict(run, input_key=key), old_writer)

    assert get_recommendations(store, mid) == [row]
    assert not get_recommendations(store, "other") and not owner_context(store, "other")
    assert recommendation_version(store, mid) == 2
    assert not store.history("Z7a", "PreventionRun", mid, "current")
    with pytest.raises(PermissionError):
        store.put("Z7a", "PreventionRun", mid, "current", {}, old_writer)
    apply_owner_context(store, mid, {channel: {"goal": "continuity"}})
    assert owner_context(store, mid)[channel] == {"allow_drop": False, "goal": "continuity"}
    assert get_recommendations(store, mid)[0]["freshness"] == "needs_recheck"
    assert store.get("Z7a", "OptimizationContext", mid, "owner") == constraints
    updated = recommend(store, ctx, release, ScriptedLLM({}))
    assert updated == get_recommendations(store, mid)
    assert store.get_entry("Z7a", "PreventionRun", mid, "current")["author"] == "prevention"
    assert recommendation_version(store, mid) == 3


def test_routes_enforce_principal_scope_and_run_advice(monkeypatch, demo_releases):
    ctx, release = demo_releases[0]
    db = InMemoryZoneStore()._db
    monkeypatch.setenv("FINORA_AI_MODE", "cached")
    api = SimpleNamespace(db=db, dataset=None, binding=lambda _: (ctx, release),
                          workflow=SimpleNamespace(llm=ScriptedLLM({})))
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
