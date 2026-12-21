"""Merchant-scoped channel metrics and versioned advisory recommendations."""
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from copy import deepcopy
from pathlib import Path

from backend.agents.llm import AiMode, LLM, OpenAICompatibleLLM, ai_mode
from backend.agents.prompts import Prompt, load_prompt
from backend.common.canonical import digest
from backend.contracts import ChannelRecommendation
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.model import FinancialStateRelease
from backend.governance.evidence import prevention_stamp
from backend.governance.output_guard import guard_version
from backend.knowledge.retrieval import list_alerts
from backend.policy_catalog.vpbank import VPBankProfile, load_vpbank_profiles
from backend.shared_state.locking import merchant_lock
from backend.shared_state.zones import VersionConflict, ZoneStore

from .agent import choose, submission_schema
from .economics import alternatives, best_switch
from .artifacts import RECOMMENDATION_KIND, RUN_KEY, RUN_KIND, artifact_ref, latest_run, publish, read_run
from . import policy_questions
from .owner import CONTEXT_KEY, CONTEXT_KIND, _context_entry, apply_owner_context, owner_context
from .recommend import DECISIONS, candidates, group_segments, process_segment
from .signals import attach_signals, channel_summary, trial
from .simulation import DEFAULT_CAPITAL_RATE, simulate
from .vpbank import comparison, focused_comparison, product_fit, service_guidance

PROMPT_VERSION = 14


def _prompt_digest(prompt=None):
    # The owner endpoint can return a saved run before calling recommend().
    # Bind that fast path to the actual writing and research contracts too.
    writer = prompt or load_prompt('prevention', PROMPT_VERSION)
    planner = load_prompt('prevention_policy', policy_questions.PROMPT_VERSION)
    return digest([writer.system, planner.system, submission_schema(DECISIONS)])


# Separate from the HTTP transport pool. Each task runs its own evidence and
# semantic checks. Never fan out into a model call for a cached channel.
_CHANNELS = ThreadPoolExecutor(max_workers=3, thread_name_prefix='finora-c07')


def retryable(row):
    return any(retryable(child) for child in row.get('related_issues', ())) or (row.get('source') == 'fallback' and row.get('trace', {}).get('stop_reason') in
            {'invalid_policy_plan', 'policy_unavailable', 'timeout', 'model_or_tool_unavailable', 'model_unavailable',
             'decision_review_unavailable',
             'invalid_response', 'validation_failed', 'invalid_rationale', 'incomplete_plan', 'mismatched_cause',
             'decision_review_block', 'decision_review_review', 'incomplete_review', 'repeated_submission'})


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
                     prompt: Prompt, llm: LLM | None, mode: AiMode, alerts: list[dict] | None = None,
                     *, preview=False, ask_policy=None) -> dict:
    options = candidates(segments, context, release_id)
    primary = segments[0]
    common = dict(input_key=key, merchant_id=mid, release_id=release_id, channel=channel,
                  channel_summary=channel_summary(segments), alternatives=alternatives(segments, context, release_id),
                  valid_actions=[option.decision for option in options], segments=segments,
                  primary_segment={field: primary[field] for field in ("partner", "method")}, window=window)
    if not options:
        return dict(**common, status="blocked", decision=None, source="fallback", scenarios=[], scenario_refs=[],
                    rationale="Không còn phương án phù hợp với các giới hạn và lựa chọn đã xác nhận.",
                    vpbank_alternative=None, vpbank_comparisons=[], comparison_refs=[],
                    unknowns_for_owner=[], conditions=[])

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
    services = service_guidance(possible_comparisons, profiles)
    case_evidence = process_focus.get('signal', {}).get('case_evidence', {}) if 'process_change' in common['valid_actions'] else {}
    selected, rationale, agent = choose(store, mid, prompt, options, segments, context.get('goal'), key, policy_id,
                                        llm, mode, confirmed={k: v for k, v in context.items() if k != 'economics'},
                                        alerts=alerts, comparisons=possible_comparisons,
                                        services=services, summary=common['channel_summary'],
                                        investigation_evidence=case_evidence, ask_policy=ask_policy,
                                        scenarios=scenarios_by_decision, window=window, channel=channel,
                                        focus_by_decision=focus_by_decision, release_id=release_id,
                                        economics=common["alternatives"])
    decision = selected.decision if selected else None
    # When no model reply passed review, show only a measured cohort. Never
    # promote an eligible option to a recommendation by its position.
    focus = targets.get(decision, primary) if decision else process_focus
    common["channel_decision"] = 'keep' if decision == 'process_change' else decision
    common["process_trial"] = None
    if common["channel_decision"] in (None, "keep") and "process_change" in common["valid_actions"]:
        common["process_trial"] = dict(trial(process_focus["signal"]), method=process_focus["method"],
                                        partner=process_focus["partner"], recommended=decision == "process_change")
    common["focus_segment"] = {field: focus[field] for field in ("partner", "method")}
    if decision == "process_change" and focus["method"] in {"VIETQR", "TRANSFER", "QR_GATEWAY"}:
        common["strategy_sources"] = ["Hack4Biz Topic 2 Case, Appendix C: banking practice notes"]
    scenarios = (scenarios_by_decision[decision] if decision else
                 simulate(focus['metrics'], window['calendar_days']))
    scope = dict(release_id=release_id, channel=channel, method=focus["method"], partner=focus["partner"],
                 window_start=window["start"], window_end=window["end"])
    scenario_refs = []
    if not preview:
        # Retrying the same channel input can select a different payment cohort.
        scenario_key = digest([key, decision, scope])
        for scenario in scenarios:
            entry = publish(store, mid, "Z7b", "ScenarioResult", f"{channel}:{scenario_key}:{scenario['name']}",
                            dict(input_key=scenario_key, **scope, **scenario))
            scenario_refs.append(artifact_ref(entry))
    comparisons, comparison_refs = [], []
    for segment in [focus, *(row for row in segments if row is not focus)]:
        product, _direct = product_fit(channel, segment["method"])
        result = comparison(segment, decision, profiles.get(product), peers=segments)
        if result is not None:
            comparisons.append(result)
            if preview:
                continue
            comparison_key = digest([key, segment["method"], segment["partner"], decision])
            entry = publish(store, mid, "Z7b", "VPBankComparison", f"{channel}:{comparison_key}",
                            dict(input_key=comparison_key, release_id=release_id, window=window, **result))
            comparison_refs.append(artifact_ref(entry))
    # A channel decision and the plans for recurring issues have different scopes.
    # Keep the existing channel decision for manual strategy selection. Review
    # each other (method, partner, cause) independently against the whole channel.
    related = []
    if not preview and mode != 'off' and 'process_change' in common['valid_actions']:
        for segment in segments:
            for signal in segment.get('signals', ()):
                if (segment is process_focus and signal['code'] == process_focus['signal']['code']
                        and decision in (None, 'keep', 'process_change')):
                    continue
                scope = dict(method=segment['method'], partner=segment['partner'])
                issue_key = digest([key, scope, signal['code']])
                scoped_segments = [dict(s, signal=signal) if s is segment else s for s in segments]
                eligible = [o for o in options if o.decision in ('keep', 'process_change')]
                choice, reason, report = choose(
                    store, mid, prompt, eligible, scoped_segments, context.get('goal'), issue_key, policy_id,
                    llm, mode, confirmed={k: v for k, v in context.items() if k != 'economics'},
                    alerts=alerts, comparisons=possible_comparisons, services=services, window=window,
                    channel=channel, focus_by_decision={o.decision: scope for o in eligible},
                    release_id=release_id, summary=common['channel_summary'],
                    investigation_evidence=signal.get('case_evidence', {}), ask_policy=ask_policy)
                issue_decision = choice.decision if choice else None
                related.append(dict(channel=channel, release_id=release_id, valid_actions=[o.decision for o in eligible],
                                    decision=issue_decision, focus_segment=scope, rationale=reason, source=report.source,
                                    process_trial=dict(trial(signal), **scope, recommended=issue_decision=='process_change'),
                                    plan_vi=report.payload.get('plan_vi', {}), trace=report.trace))
    common['related_issues'] = related
    payload = agent.payload
    plan = payload.get('plan_vi', {})
    tradeoffs = payload.get('tradeoffs_vi', [])
    recommendation = ChannelRecommendation(mid, channel, decision, rationale, focus["metrics"],
                                           [], payload.get('questions_for_owner_vi', []),
                                           focused_comparison(comparisons, channel, focus), scenarios)
    return dict(common, **recommendation.to_dict(), status="advisory" if decision else "observations",
                source=agent.source, model=agent.model, prompt_version=agent.prompt_version,
                cache_key=agent.cache_key, trace=agent.trace,
                benefit=plan.get('impact'), drawback=tradeoffs[0] if tradeoffs else None, scenario_refs=scenario_refs,
                vpbank_comparisons=comparisons, comparison_refs=comparison_refs, board=None,
                plan_vi=plan, tradeoffs_vi=tradeoffs, vpbank_note_vi=payload.get('vpbank_note_vi'))


def _recommend(store: ZoneStore, ctx: EvaluationContext, release: FinancialStateRelease,
               llm: LLM | None, profiles: dict[str, VPBankProfile], *, preview=False, retry=False, collect=None, ask_policy=None) -> list[dict]:
    baseline = channel_metrics(ctx, release)
    if not release.may_activate or release.integrity.get("status") != "passed":
        raise ValueError("only current, integrity-checked releases support recommendations")
    mid, release_id, policy_id = ctx.merchant_id, release.release_id, ctx.policy.policy_id
    prompt = load_prompt("prevention", version=PROMPT_VERSION)
    state = _context_entry(store, mid)
    context = state['payload'] if state else {}
    guard_context = dict(zone='Z7a', kind=CONTEXT_KIND, key=CONTEXT_KEY,
                         version=state['version'] if state and state['kind']==CONTEXT_KIND else 0)
    window = baseline["window"]
    attach_signals(ctx, release, baseline["segments"])
    groups = group_segments(baseline["segments"])
    if preview:
        # A read-only snapshot. No proposal, artifact, cache or strategy version is written.
        return [_channel_payload(store, mid, release_id, channel, segments, context.get(channel, {}),
                                 window, profiles, digest([release_id, channel, context.get(channel)]),
                                 policy_id, prompt, None, 'off', preview=True)
                for channel, segments in groups.items()]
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
    case_keys = set()
    if collect and mode != 'off':
        targets = {ch: rows for ch, rows in groups.items()
                   if any(o.decision == 'process_change' for o in candidates(rows, context[ch], release_id))}
        evidence = collect(store, ctx, release, llm, targets, mode=mode, retry=retry) if targets else {}
        for channel, segments in targets.items():
            for segment in segments:
                for signal in segment.get('signals', ()):
                    scope = (channel, segment['method'], segment['partner'], signal['code'])
                    signal['case_evidence'] = evidence.get(scope, {})
                    if signal['case_evidence']:
                        case_keys.update(signal.get('order_refs', ()))
                        case_keys.add('BOOKS-' + signal['code'])
                # An objection must be resolved before attributing a recurring cause.
                segment['signals'] = [s for s in segment.get('signals', ())
                                      if not s['case_evidence'].get('investigation', {}).get('disputed')]
                if segment['signals']:
                    segment['signal'] = segment['signals'][0]
                else:
                    segment.pop('signal', None)
    stamp = prevention_stamp(store, mid, case_keys)
    model = llm.model if llm is not None else None
    guard = guard_version()
    contract = _prompt_digest(prompt)
    settings = ["scoped-trials.v4", contract, bool(ask_policy),
                guard, release_id, policy_id, prompt.prompt_version, model, mode,
                window, profiles, str(DEFAULT_CAPITAL_RATE)]
    run_key = digest([settings, groups, context, by_channel, stamp])
    previous = latest_run(store, mid)
    if previous and previous["input_key"] == run_key and not (retry and previous.get('retryable')):
        return read_run(store, mid, previous)

    def for_channel(channel):
        segments = groups[channel]
        key = digest([settings, segments, context[channel], by_channel[channel]])
        active = store.get_entry("Z7a", RECOMMENDATION_KIND, mid, channel)
        same = active and active["payload"]["input_key"] == key
        if same and not (retry and retryable(active['payload'])):
            return active
        payload = _channel_payload(store, mid, release_id, channel, segments, context[channel], window,
                                   profiles, key, policy_id, prompt, llm, mode, by_channel[channel], ask_policy=ask_policy)
        return publish(store, mid, "Z7a", RECOMMENDATION_KIND, channel, payload,
                       context_guard=guard_context, replace_version=active['version'] if same else None)

    if mode=='live' and llm and len(groups)>1:
        jobs = [_CHANNELS.submit(copy_context().run, for_channel, channel) for channel in groups]
        entries = [job.result() for job in jobs]
    else:
        entries = [for_channel(channel) for channel in groups]
    refs = [artifact_ref(row) for row in entries]
    # Serialize only publication with owner commands. No model work holds this lock.
    with merchant_lock(mid):
        store.require_active_release(mid, release_id)
        current = _context_entry(store, mid)
        if (current and (current['kind'], current['version'])) != (state and (state['kind'], state['version'])):
            raise VersionConflict("owner context changed during recommendation run")
        if stamp != prevention_stamp(store, mid, case_keys):
            raise VersionConflict('investigation or policy changed during recommendation run')
        if guard != guard_version() or contract != _prompt_digest():
            raise VersionConflict('review policy changed during recommendation run')
        entry = publish(store, mid, "Z7a", RUN_KIND, RUN_KEY, dict(input_key=run_key, release_id=release_id, guard_version=guard,
                        owner_context_digest=digest(context), recommendation_refs=refs, mode=mode,
                        prompt_version=PROMPT_VERSION, prompt_digest=contract,
                        evidence_stamp=stamp, evidence_keys=sorted(case_keys),
                        retryable=any(retryable(row['payload']) for row in entries)),
                        same_input='recommendation_refs' if retry and groups else 'input_key', context_guard=guard_context)
    return read_run(store, mid, entry["payload"])


def recommend(store: ZoneStore, ctx: EvaluationContext, release: FinancialStateRelease,
              llm: LLM | None, *, dataset: str | Path | None = None, preview=False, retry=False, collect=None, ask_policy=None) -> list[dict]:
    """Produce advisory recommendations from one checked C02 release."""
    try:
        profiles = load_vpbank_profiles(dataset)
    except (OSError, ValueError):
        profiles = {}
    return _recommend(store, ctx, release, llm, profiles, preview=preview, retry=retry, collect=collect, ask_policy=ask_policy)


def current_evidence(store, mid, run):
    return (run.get('prompt_digest') == _prompt_digest()
            and run.get('evidence_stamp') == prevention_stamp(store, mid, run.get('evidence_keys')))


def get_recommendations(store: ZoneStore, merchant_id: str) -> list[dict]:
    """Read the last completed merchant run, not partially written channels."""
    run = latest_run(store, merchant_id)
    if run is None:
        return []
    rows = read_run(store, merchant_id, run)
    outdated = (run.get("guard_version") != guard_version() or run.get("prompt_version") != PROMPT_VERSION
                or not current_evidence(store, merchant_id, run))
    if outdated and any(issue.get("source") == "ai" for row in rows for issue in [row, *row.get("related_issues", ())]):
        return [dict(channel=row["channel"], release_id=row["release_id"], freshness="needs_recheck",
                     decision=None, source="fallback", status="blocked", rationale="Cần kiểm tra lại đề xuất.",
                     conditions=[], scenarios=[], valid_actions=[], vpbank_alternative=None)
                for row in rows]
    context = owner_context(store, merchant_id)
    if digest({row["channel"]: context.get(row["channel"], {}) for row in rows}) != run["owner_context_digest"]:
        return [{**row, "freshness": "needs_recheck"} for row in rows]
    return rows
