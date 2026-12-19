"""Merchant-scoped channel metrics and versioned advisory recommendations."""
from copy import deepcopy
from pathlib import Path

from backend.agents.board import VERSION, board_prompt
from backend.agents.llm import AiMode, LLM, OpenAICompatibleLLM, ai_mode
from backend.agents.prompts import Prompt, load_prompt
from backend.common.canonical import digest
from backend.contracts import ChannelRecommendation
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.model import FinancialStateRelease
from backend.governance.output_guard import guard_version
from backend.knowledge.retrieval import list_alerts
from backend.policy_catalog.vpbank import VPBankProfile, load_vpbank_profiles
from backend.shared_state.zones import VersionConflict, ZoneStore

from .agent import choose
from .economics import alternatives, best_switch
from .artifacts import RECOMMENDATION_KIND, RUN_KEY, RUN_KIND, artifact_ref, latest_run, publish, read_run
from .owner import apply_owner_context, owner_context
from .recommend import candidates, group_segments, owner_questions, process_segment
from .signals import attach_signals, trial
from .simulation import DEFAULT_CAPITAL_RATE, simulate
from .vpbank import comparison, focused_comparison, product_fit


def channel_metrics(ctx: EvaluationContext, release: FinancialStateRelease) -> dict:
    """Read the C02 baseline bound to this evaluation context."""
    if release.merchant_id != ctx.merchant_id:
        raise PermissionError("release belongs to another merchant")
    if (release.input_versions.get("snapshot_digest") != ctx.snapshot.snapshot_digest
            or release.input_versions.get("policy_id") != ctx.policy.policy_id
            or release.as_of != ctx.as_of.isoformat()):
        raise ValueError("release does not match the evaluation context")
    baseline = release.metrics.get("channel_baseline")
    if baseline is None:
        raise ValueError("release predates the prevention baseline")
    return dict(merchant_id=release.merchant_id, release_id=release.release_id, as_of=release.as_of,
                coverage=deepcopy(release.coverage), **deepcopy(baseline))


def _channel_payload(store: ZoneStore, mid: str, release_id: str, channel: str, segments: list[dict],
                     context: dict, window: dict, profiles: dict[str, VPBankProfile], key: str, policy_id: str,
                     prompt: Prompt, llm: LLM | None, mode: AiMode, alerts: list[dict] | None = None) -> dict:
    options = candidates(segments, context, release_id)
    primary = segments[0]
    questions = owner_questions(primary["method"])
    common = dict(input_key=key, merchant_id=mid, release_id=release_id, channel=channel,
                  alternatives=alternatives(segments, context, release_id),
                  valid_actions=[option.decision for option in options], segments=segments,
                  primary_segment={field: primary[field] for field in ("partner", "method")}, window=window)
    if not options:
        return dict(**common, status="blocked", decision=None, source="fallback", scenarios=[], scenario_refs=[],
                    rationale="Không còn phương án phù hợp với các giới hạn và lựa chọn đã xác nhận.",
                    vpbank_alternative=None, vpbank_comparisons=[], comparison_refs=[],
                    unknowns_for_owner=questions, conditions=["Xem lại các giới hạn trước khi đề xuất phương án khác."])

    possible_comparisons = [result for segment in segments if (result := comparison(
        segment, 'unranked', profiles.get(product_fit(channel, segment['method'])[0]), peers=segments)) is not None]
    process_focus = process_segment(segments)
    switch = best_switch(segments)
    provider_focus = next((row for row in segments if switch and row['partner'] == switch['from_partner']
                           and row['method'] == switch['method']), primary)
    targets = {'process_change': process_focus, 'change_provider': provider_focus}
    focus_by_decision = {}
    scenarios_by_decision = {}
    for option in options:
        row = targets.get(option.decision, primary)
        focus_by_decision[option.decision] = dict(method=row['method'], partner=row['partner'])
        scenarios_by_decision[option.decision] = simulate(row['metrics'], window['calendar_days'])
    selected, rationale, agent = choose(store, mid, prompt, options, segments, context.get('goal'), key, policy_id,
                                        llm, mode, confirmed={k: v for k, v in context.items() if k != 'economics'},
                                        alerts=alerts, comparisons=possible_comparisons,
                                        scenarios=scenarios_by_decision, window=window, channel=channel,
                                        focus_by_decision=focus_by_decision)
    focus = targets.get(selected.decision, primary)
    common["channel_decision"] = 'keep' if selected.decision == 'process_change' else selected.decision
    common["process_trial"] = None
    if common["channel_decision"] == "keep" and "process_change" in common["valid_actions"]:
        common["process_trial"] = dict(trial(process_focus["signal"]), method=process_focus["method"],
                                        partner=process_focus["partner"], recommended=selected.decision == "process_change")
    common["focus_segment"] = {field: focus[field] for field in ("partner", "method")}
    if selected.decision == "process_change" and focus["method"] in {"VIETQR", "TRANSFER", "QR_GATEWAY"}:
        common["strategy_sources"] = ["Hack4Biz Topic 2 Case, Appendix C: banking practice notes"]
    scenarios = scenarios_by_decision[selected.decision]
    scope = dict(release_id=release_id, channel=channel, method=focus["method"], partner=focus["partner"],
                 window_start=window["start"], window_end=window["end"])
    scenario_refs = [artifact_ref(publish(store, mid, "Z7b", "ScenarioResult", f"{channel}:{key}:{scenario['name']}",
                                         dict(input_key=key, **scope, **scenario))) for scenario in scenarios]
    comparisons, comparison_refs = [], []
    for segment in [focus, *(row for row in segments if row is not focus)]:
        product, _direct = product_fit(channel, segment["method"])
        result = comparison(segment, selected.decision, profiles.get(product), peers=segments)
        if result is not None:
            comparisons.append(result)
            comparison_key = digest([key, segment["method"], segment["partner"], selected.decision])
            entry = publish(store, mid, "Z7b", "VPBankComparison", f"{channel}:{comparison_key}",
                            dict(input_key=comparison_key, release_id=release_id, window=window, **result))
            comparison_refs.append(artifact_ref(entry))
    recommendation = ChannelRecommendation(mid, channel, selected.decision, rationale, focus["metrics"],
                                           [selected.condition], agent.payload['questions_for_owner_vi'],
                                           focused_comparison(comparisons, channel, focus), scenarios)
    return dict(common, **recommendation.to_dict(), status="advisory", source=agent.source, model=agent.model,
                prompt_version=agent.prompt_version, cache_key=agent.cache_key, trace=agent.trace,
                benefit=selected.benefit, drawback=selected.drawback, scenario_refs=scenario_refs,
                vpbank_comparisons=comparisons, comparison_refs=comparison_refs,
                board=agent.payload['board'], plan_vi=agent.payload['plan_vi'], tradeoffs_vi=agent.payload['tradeoffs_vi'],
                vpbank_note_vi=agent.payload['vpbank_note_vi'])


def _recommend(store: ZoneStore, ctx: EvaluationContext, release: FinancialStateRelease,
               llm: LLM | None, profiles: dict[str, VPBankProfile]) -> list[dict]:
    baseline = channel_metrics(ctx, release)
    if not release.may_activate or release.integrity.get("status") != "passed":
        raise ValueError("only current, integrity-checked releases support recommendations")
    mid, release_id, policy_id = ctx.merchant_id, release.release_id, ctx.policy.policy_id
    prompt = load_prompt("prevention", version=6)
    context = owner_context(store, mid)
    window = baseline["window"]
    attach_signals(ctx, release, baseline["segments"])
    groups = group_segments(baseline["segments"])
    alerts = [item.to_dict() for item in list_alerts(store, mid, ctx.as_of)]
    by_channel = {channel: [item for item in alerts if item['subject'].get('channel') == channel or
                  (item['subject'].get('responsible_party') and item['subject']['responsible_party'] in
                   {segment['partner'] for segment in segments})] for channel, segments in groups.items()}
    context = {channel: context.get(channel, {}) for channel in groups}
    try:
        mode = ai_mode()
        if mode != "off" and llm is None:
            llm = OpenAICompatibleLLM.from_env()
    except (OSError, ValueError):
        mode = "off"
    model = llm.model if llm is not None else None
    guard = guard_version()
    settings = ["scoped-trials.v2", VERSION, digest(board_prompt(prompt, channel=True).system),
                guard, release_id, policy_id, prompt.prompt_version, model, mode,
                window, profiles, str(DEFAULT_CAPITAL_RATE)]
    run_key = digest([settings, groups, context, by_channel])
    previous = latest_run(store, mid)
    if previous and previous["input_key"] == run_key:
        return read_run(store, mid, previous)

    refs = []
    for channel, segments in groups.items():
        key = digest([settings, segments, context[channel], by_channel[channel]])
        active = store.get_entry("Z7a", RECOMMENDATION_KIND, mid, channel)
        if active and active["payload"]["input_key"] == key:
            refs.append(artifact_ref(active))
            continue
        payload = _channel_payload(store, mid, release_id, channel, segments, context[channel], window,
                                   profiles, key, policy_id, prompt, llm, mode, by_channel[channel])
        entry = publish(store, mid, "Z7a", RECOMMENDATION_KIND, channel, payload)
        refs.append(artifact_ref(entry))
    current = owner_context(store, mid)
    if {channel: current.get(channel, {}) for channel in groups} != context:
        raise VersionConflict("owner context changed during recommendation run")
    entry = publish(store, mid, "Z7a", RUN_KIND, RUN_KEY, dict(input_key=run_key, release_id=release_id, guard_version=guard,
                    owner_context_digest=digest(context), recommendation_refs=refs))
    return read_run(store, mid, entry["payload"])


def recommend(store: ZoneStore, ctx: EvaluationContext, release: FinancialStateRelease,
              llm: LLM | None, *, dataset: str | Path | None = None) -> list[dict]:
    """Produce advisory recommendations from one checked C02 release."""
    try:
        profiles = load_vpbank_profiles(dataset)
    except (OSError, ValueError):
        profiles = {}
    return _recommend(store, ctx, release, llm, profiles)


def get_recommendations(store: ZoneStore, merchant_id: str) -> list[dict]:
    """Read the last completed merchant run, not partially written channels."""
    run = latest_run(store, merchant_id)
    if run is None:
        return []
    rows = read_run(store, merchant_id, run)
    if run.get("guard_version") != guard_version() and any(row.get("source") == "ai" for row in rows):
        return [dict(channel=row["channel"], release_id=row["release_id"], freshness="needs_recheck",
                     decision=None, source="fallback", status="blocked", rationale="Cần kiểm tra lại đề xuất.",
                     conditions=[], scenarios=[], valid_actions=[], vpbank_alternative=None)
                for row in rows]
    context = owner_context(store, merchant_id)
    if digest({row["channel"]: context.get(row["channel"], {}) for row in rows}) != run["owner_context_digest"]:
        return [{**row, "freshness": "needs_recheck"} for row in rows]
    return rows
