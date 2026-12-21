"""A successful retry must preserve evidence for both recommendation versions."""
from backend.agents.fake import ScriptedLLM
from backend.prevention.api import apply_owner_context, recommend
from backend.shared_state.zones import InMemoryZoneStore
from submission import KEEP, SHIPPING, SWITCH, submit
from test_prevention_baseline import demo_releases


def test_saved_cards_require_the_current_planning_and_writing_prompts(demo_releases, monkeypatch):
    from dataclasses import replace
    from backend.prevention import api

    monkeypatch.setenv('FINORA_AI_MODE', 'cached')
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == 'MCH-018')
    store = InMemoryZoneStore()
    model = ScriptedLLM({'prevention': [submit(**KEEP), submit(**SHIPPING)]})
    recommend(store, ctx, release, model)
    run = api.latest_run(store, ctx.merchant_id)
    assert api.current_evidence(store, ctx.merchant_id, run)
    original = api.load_prompt
    for change in ('prevention', 'prevention_policy'):
        def updated(agent, version):
            prompt = original(agent, version)
            return replace(prompt, system=prompt.system + ' New requirement') if agent == change else prompt
        monkeypatch.setattr(api, 'load_prompt', updated)
        assert not api.current_evidence(store, ctx.merchant_id, run)
        assert all(row['freshness'] == 'needs_recheck' and not row.get('plan_vi')
                   for row in api.get_recommendations(store, ctx.merchant_id))


def test_retry_changing_focus_keeps_scenarios_bound_to_each_decision(demo_releases, monkeypatch):
    monkeypatch.setenv("FINORA_AI_MODE", "cached")
    monkeypatch.setenv("FINORA_DECISION2_MODE", "enforce")
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == "MCH-018")
    store = InMemoryZoneStore()
    economics = dict(release_id=release.release_id, switching_cost_vnd=1000, equivalent_service=True)
    apply_owner_context(store, ctx.merchant_id, {
        "POS": dict(goal="lower_fees", allow_provider_change=True, economics=economics)
    })

    initial = recommend(store, ctx, release, ScriptedLLM({}))
    recovered = ScriptedLLM({"prevention": [submit(**SWITCH), submit(**KEEP)]})
    retried = recommend(store, ctx, release, recovered, retry=True)
    before, after = (next(row for row in rows if row["channel"] == "POS") for rows in (initial, retried))
    assert before["input_key"] == after["input_key"]
    assert (before["source"], before["decision"]) == ("fallback", None)
    assert (after["source"], after["decision"]) == ("ai", "change_provider")
    assert before["focus_segment"] != after["focus_segment"]
    assert before["scenarios"] != after["scenarios"]
    for row in (before, after):
        for scenario, ref in zip(row["scenarios"], row["scenario_refs"], strict=True):
            entry = store.get_entry("Z7b", "ScenarioResult", ctx.merchant_id, ref["key"], ref["version"])
            assert entry["digest"] == ref["digest"]
            payload = entry["payload"]
            assert {k: payload[k] for k in ("method", "partner")} == row["focus_segment"]
            assert {k: payload[k] for k in scenario} == scenario


def test_retry_does_not_reuse_an_unreviewable_submission(demo_releases, monkeypatch):
    monkeypatch.setenv("FINORA_AI_MODE", "cached")
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == "MCH-018")
    store = InMemoryZoneStore()
    wrong = dict(SHIPPING, plan_vi=dict(SHIPPING['plan_vi'], cause_code='STALE_FEE_SCHEDULE'))
    model = ScriptedLLM({"prevention": [submit(**KEEP), submit(**wrong), submit(**SHIPPING)]})
    pos, web = recommend(store, ctx, release, model)
    assert web['decision'] is None and web['trace']['stop_reason'] == 'mismatched_cause'
    same_pos, new_web = recommend(store, ctx, release, model, retry=True)
    assert same_pos == pos and len(model.calls) == 3
    assert new_web['source'] == 'ai' and new_web['plan_vi']['owner'] == SHIPPING['plan_vi']['owner']
