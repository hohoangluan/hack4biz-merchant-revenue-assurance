import json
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

from submission import KEEP, SHIPPING, submit
from test_prevention_baseline import demo_releases


@pytest.fixture(autouse=True)
def cached_mode(monkeypatch):
    monkeypatch.setenv("FINORA_AI_MODE", "cached")


def test_default_channel_comparisons_and_web_break_even(demo_releases):
    for ctx, release in demo_releases:
        store = InMemoryZoneStore()
        rows = recommend(store, ctx, release, ScriptedLLM({}))
        for row in rows:
            assert row['channel_decision'] is row['decision'] is None
            assert not row['rationale'] and not row['plan_vi']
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
        llm = ScriptedLLM({"prevention": [submit(decision="execute", rationale_vi="Không được phép.")] * len(channels)})
        result = recommend(store, ctx, release, llm)
        assert {row["channel"] for row in result} == channels
        assert all(row["source"] == "fallback" for row in result)
        assert len(llm.calls) == len(channels)
        assert all(row["unknowns_for_owner"] == row["conditions"] == [] for row in result)
        assert all(row["decision"] is row["channel_decision"] is None and not row["rationale"] for row in result)
        assert all(not row["plan_vi"] and not (row.get("process_trial") or {}).get("recommended") for row in result)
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
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == "MCH-018")
    store = InMemoryZoneStore()
    llm = ScriptedLLM({"prevention": [submit(**KEEP), submit(**KEEP), submit(**KEEP),
                                       submit(**SHIPPING), submit(**KEEP)]})
    initial = recommend(store, ctx, release, llm)
    available = next(row for row in initial if "process_change" in row["valid_actions"])
    channel = available["channel"]
    apply_owner_context(store, ctx.merchant_id, {channel: {"goal": "continuity"}})
    unchanged = {row["channel"]: row for row in recommend(store, ctx, release, llm)}[channel]
    assert unchanged["decision"] == "keep"
    assert json.loads(llm.calls[-1]["messages"][-1]["content"])["owner_goal"] == "continuity"
    apply_owner_context(store, ctx.merchant_id, {channel: {"goal": "reconciliation"}})
    assert all(row["freshness"] == "needs_recheck" for row in get_recommendations(store, ctx.merchant_id))
    changed = {row["channel"]: row for row in recommend(store, ctx, release, llm)}[channel]
    assert changed["decision"] == "process_change"
    assert json.loads(llm.calls[-1]["messages"][-1]["content"])["owner_goal"] == "reconciliation"
    apply_owner_context(store, ctx.merchant_id, {channel: {"rejected_decisions": ["process_change"]}})
    apply_owner_context(store, ctx.merchant_id, {channel: {"goal": "reconciliation"}})
    rejected = {row["channel"]: row for row in recommend(store, ctx, release, llm)}[channel]
    assert rejected["decision"] == "keep"
    assert "process_change" not in rejected["valid_actions"]
    assert "process_change" not in json.loads(llm.calls[-1]["messages"][-1]["content"])["options"]


def test_bank_policy_is_advisory_and_bound_to_the_actual_method(demo_releases):
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == 'MCH-018')
    ai = ScriptedLLM({'prevention':[submit(**KEEP), submit(**SHIPPING,
                        vpbank_note_vi='VPBank miễn phí và hoàn lại phần thiếu.')]})
    result = recommend(InMemoryZoneStore(), ctx, release, ai)
    messages = [json.loads(c['messages'][-1]['content']) for c in ai.calls]
    web = next(m for m in messages if m['channel']=='WEB')
    services = {s['method']:s for s in web['vpbank_services']}
    assert 'COD' not in services and 'CASH' not in services
    assert services['CARD']['basis']=='reference_only' and services['CARD']['product']=='EcomPay'
    assert 'NAPAS' in str(services['CARD']['public_reference']['conditions'])
    assert 'public_reference' not in services['EWALLET']
    assert 'settlement_sla' in services['CARD']['unknowns']
    assert 'ORD-' not in str(web) and 'STL-' not in str(web)
    item = next(i for i in result if i['channel']=='WEB')
    assert 'service_reference' not in item['trace']  # no VPBank claim in the accepted plan
    assert item['trace']['narrative']['vpbank_note_vi']['source']=='fallback'
    assert item['vpbank_alternative']['vpbank_fee_bps']['value'] is None
    assert not item['vpbank_note_vi']
    assert item['plan_vi']['owner'] == SHIPPING['plan_vi']['owner']


def test_valid_ai_choice_uses_vetted_explanation(demo_releases):
    ctx, release = demo_releases[0]
    rationale = "Giữ phương thức thu hiện tại trong lúc kiểm tra chất lượng bảng kê."
    options = [submit(decision="keep", rationale_vi=rationale)] * len({row.channel_code for row in release.orders})
    llm = ScriptedLLM({"prevention": options})
    rows = recommend(InMemoryZoneStore(), ctx, release, llm)
    assert all(row["decision"] == "keep" and row["source"] == "ai" and row["rationale"] == rationale for row in rows)
    assert all([t["function"]["name"] for t in call["tools"]] == ["submit_improvement"]
               and ctx.merchant_id not in call["messages"][-1]["content"] for call in llm.calls)
    assert all(row["trace"]["tools"] == [dict(tool="submit_improvement", ref=None, status="ok")] for row in rows)


@pytest.mark.parametrize("reply", [KEEP, submit(decision="keep"), submit(decision="keep", rationale_vi=" ")])
def test_missing_submission_or_reason_cannot_publish_a_decision(demo_releases, reply):
    ctx, release = demo_releases[0]
    store = InMemoryZoneStore()
    rows = recommend(store, ctx, release, ScriptedLLM({"prevention": [reply] * len(release.orders)}))
    assert all(row['source'] == 'fallback' and row['decision'] is row['channel_decision'] is None
               and not row['rationale'] and not row['plan_vi'] for row in rows)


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
    endpoints = {pattern.rsplit('/', 1)[-1]: handler for _, pattern, handler in routes(api)}
    channels, listing, run = endpoints['channels$'], endpoints['recommendations$'], endpoints['run$']
    owner = Principal("owner", "Test Owner", {ctx.merchant_id: "owner"})
    manager = Principal("manager", "Test Manager", {ctx.merchant_id: "manager"})
    outsider = Principal("other", "Other Owner", {"another-merchant": "owner"})
    args = (ctx.merchant_id,), {}, {}
    with pytest.raises(PermissionError):
        channels(*args, outsider)
    with pytest.raises(PermissionError):
        run(*args, manager)
    with pytest.raises(PermissionError):
        endpoints['assign$'](*args, manager)
    assert channels(*args, owner)["segments"]
    assert not listing(*args, owner)["recommendations"]
    assert run(*args, owner)["recommendations"] == listing(*args, owner)["recommendations"]
    assert db.audit_log[-1]["actor"] == owner.account_id


def test_disputed_case_retires_both_the_published_plan_and_the_affected_candidate(demo_releases, scripted_guard):
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == 'MCH-018')
    mid = ctx.merchant_id
    store = InMemoryZoneStore()
    scope = ('WEB', 'CARD', 'ONEPAY', 'SHIPPING_OMITTED')

    def collect(*args, **kwargs):
        objection = store.get('Z4b', 'HumanDisposition', mid, 'ORD-00394')
        return {scope: dict(investigation=dict(reviewed=1, disputed=int(bool(objection))))}

    llm = ScriptedLLM({'prevention': [submit(**KEEP), submit(**SHIPPING), submit(**KEEP)]})
    first = recommend(store, ctx, release, llm, collect=collect)
    assert first[1]['decision'] == 'process_change'
    assert get_recommendations(store, mid) == first
    store.put('Z4b', 'HumanDisposition', mid, 'ORD-00394',
              dict(disposition='rejected', evidence_status='disputed'), 'investigation')
    assert all(row['freshness'] == 'needs_recheck' for row in get_recommendations(store, mid))
    web = recommend(store, ctx, release, llm, collect=collect)[1]
    assert 'process_change' not in web['valid_actions'] and web['process_trial'] is None
