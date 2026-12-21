"""Maintain the prevention projection of owner-confirmed context."""
import re

from backend.common.canonical import digest
from backend.governance.output_guard import verified_improvement, verified_rationale
from backend.policy_catalog.vpbank import future_qr_reference

from backend.shared_state.zones import VersionConflict, ZoneStore

from .agent import OWNER_FIELDS, OUTPUT_TOOL
from .artifacts import LEGACY_RUN_KIND, RUN_KEY, RUN_KIND
from .economics import fee_comparisons
from .recommend import DECISIONS, GOALS, candidates, group_segments


def recommendation_options(store, release, rows=None, context=None):
    from .api import get_recommendations

    mid = release.merchant_id
    groups = group_segments(release.metrics['channel_baseline']['segments'])
    if context is None:
        context = owner_context(store, mid)
    if rows is None:
        rows = get_recommendations(store, mid)
    return {row['channel']: [option.decision for option in candidates(
                row.get('segments') or groups[row['channel']], context.get(row['channel'], {}), release.release_id)]
            if row['release_id'] == release.release_id and row.get('freshness') != 'needs_recheck' and row['channel'] in groups
            else [] for row in rows}


def recommendation_version(store, mid):
    # Keep C10's strategy revision monotonic when the first new run starts at version 1.
    return sum(entry['version'] for kind in (LEGACY_RUN_KIND, RUN_KIND)
               if (entry := store.get_entry('Z7a', kind, mid, RUN_KEY)) is not None)


_BOOLEANS = frozenset({"allow_process_changes", "allow_provider_change", "allow_new_channel",
                      "allow_drop", "replacement_confirmed"})
CONTEXT_KIND = "PreventionContext"
CONTEXT_KEY = "owner"


def _context_entry(store: ZoneStore, merchant_id: str) -> dict | None:
    return (store.get_entry("Z7a", CONTEXT_KIND, merchant_id, CONTEXT_KEY)
            or store.get_entry("Z7a", "OptimizationContext", merchant_id, CONTEXT_KEY))


def owner_context(store: ZoneStore, merchant_id: str) -> dict:
    entry = _context_entry(store, merchant_id)
    return entry["payload"] if entry else {}


def validate_owner_context(answers: dict[str, dict]) -> dict:
    if not isinstance(answers, dict):
        raise ValueError("answers must map channels to their confirmed answers")
    patches = {}
    for channel, patch in answers.items():
        if not isinstance(channel, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,29}", channel):
            raise ValueError("invalid channel code")
        if not isinstance(patch, dict) or set(patch) - (_BOOLEANS | {"goal", "rejected_decisions", "economics"}):
            raise ValueError("unknown owner context field")
        if "economics" in patch:
            values = patch["economics"]
            amounts = {"switching_cost_vnd", "incremental_margin_vnd", "added_cost_vnd",
                       "avoidable_cost_vnd", "lost_margin_and_exit_cost_vnd"}
            checks = {"equivalent_service", "unmet_demand_confirmed", "exit_clear"}
            if (not isinstance(values, dict) or set(values) - amounts - checks - {"release_id"}
                    or not isinstance(values.get("release_id"), str)
                    or not re.fullmatch(r"REL-[a-f0-9]{24}", values["release_id"])
                    or any(type(values[k]) is not int or not 0 <= values[k] < 10**15 for k in amounts & values.keys())
                    or any(type(values[k]) is not bool for k in checks & values.keys())):
                raise ValueError("invalid release-bound channel economics")
        if "goal" in patch and patch["goal"] not in GOALS + (None,):
            raise ValueError("invalid prevention goal")
        if any(type(patch[key]) is not bool for key in patch.keys() & _BOOLEANS):
            raise ValueError("owner constraints must be boolean")
        normalized = dict(patch)
        if "rejected_decisions" in patch:
            rejected = patch["rejected_decisions"]
            if not isinstance(rejected, list) or any(item not in DECISIONS for item in rejected):
                raise ValueError("invalid rejected decision")
            normalized["rejected_decisions"] = sorted(set(rejected))
        if normalized:
            patches[channel] = normalized
    return patches

def apply_owner_context(store: ZoneStore, merchant_id: str, answers: dict[str, dict]) -> dict:
    """Apply a structured channel patch after P2 authorizes the owner command."""
    patches = validate_owner_context(answers)
    for _attempt in range(3):
        entry = _context_entry(store, merchant_id)
        before = entry["payload"] if entry else {}
        updated = {**before, **{channel: {**before.get(channel, {}), **patch} for channel, patch in patches.items()}}
        if updated == before:
            return updated
        try:
            store.put("Z7a", CONTEXT_KIND, merchant_id, CONTEXT_KEY, updated, "prevention",
                      expected_version=entry["version"] if entry and entry["kind"] == CONTEXT_KIND else 0)
            return updated
        except VersionConflict:
            continue
    raise VersionConflict("owner context changed during update")


def review_tasks(row, settings):
    """Order work by the owner's goal and observations, independent of generated prose or AI choice."""
    tasks = []
    for segment in row.get('segments', ()):
        if segment['channel'] != row['channel']:
            continue
        partner, method = segment['partner'], segment['method']
        metrics = segment['metrics']
        signal = segment.get('signal') or {}
        short = metrics.get('open_shortfall_vnd', {}).get('value')
        if short and short > 0:
            repeated = signal.get('dimension') == 'merchant_cash_shortfall' and signal.get('amount_vnd') == short
            tasks.append(dict(kind='shortfall', partner=partner, method=method, amount_vnd=short,
                              total=metrics['order_count']['value'], action='Khoản còn thiếu', recurring=repeated,
                              batch_ids=signal.get('batch_ids', []) if repeated else [],
                              affected=sum(segment.get('shortfall_ageing_counts', {}).values()) or None))
        if signal.get('dimension') in ('accounting_adjustment', 'unapplied'):
            tasks.append(dict(kind=signal['dimension'], partner=partner, method=method,
                              amount_vnd=signal['amount_vnd'], recurring=True,
                              action='Sai lệch sổ sách' if signal['dimension'] == 'accounting_adjustment' else 'Tiền chưa phân bổ',
                              batch_ids=signal.get('batch_ids', []), affected=signal['affected'], total=signal['total']))
    books_first = settings.get('goal') == 'reconciliation'
    for task in tasks:
        task.update(channel=row['channel'])
        task['task_id'] = digest([row['channel'], task['kind'], task['method'], task['partner']])[:24]
    return sorted(tasks, key=lambda task: (not task['recurring'] if books_first else task['kind'] != 'shortfall',
                                            -task['amount_vnd'], task['method'], task['partner']))


def plan_task(row):
    """Turn the checked option into a review request, never permission to execute it."""
    focus = row['focus_segment']
    plan = verified_plan(row, include_accountant=True)
    action = (plan or {}).get('accountant') or 'Số liệu theo phương thức thanh toán'
    return dict(channel=row['channel'], kind='plan', method=focus['method'], partner=focus['partner'],
                decision=row['decision'], action=action,
                task_id=digest([row['channel'], 'plan'])[:24])


def approved_rationale(row):
    """Read only a current, tool-submitted explanation verified against its review receipt."""
    trace = row.get('trace') or {}
    if (row.get('source') != 'ai' or row.get('freshness') == 'needs_recheck'
            or row.get('decision') not in row.get('valid_actions', ())
            or trace.get('tools') != [dict(tool=OUTPUT_TOOL, ref=None, status='ok')]
            or trace.get('narrative', {}).get('rationale_vi', {}).get('source') != 'ai'):
        return None
    if verified_rationale(trace.get('decision_review'), row['release_id'], row['channel'],
                          row['decision'], row.get('focus_segment'), row.get('rationale')):
        return row['rationale']
    return None


def verified_plan(row, *, include_accountant=False):
    """Expose only the fields C07 submitted and C11 checked for this exact selection."""
    if not approved_rationale(row) or row['decision'] == 'keep':
        return None
    trace, focus = row['trace'], row['focus_segment']
    if not focus:
        return None
    decision = row['decision']
    expected = dict(channel=row['channel'], method=focus['method'], partner=focus['partner'], code=None)
    if decision == 'process_change':
        trial = row.get('process_trial') or {}
        if (not trial.get('recommended') or not trial.get('code')
                or any(trial.get(k) != focus[k] for k in ('method', 'partner'))):
            return None
        expected['code'] = trial['code']
        matches = [signal for s in row.get('segments', ())
                   if all(s.get(k) == expected[k] for k in ('channel', 'method', 'partner'))
                   for signal in (s.get('signals') or [s.get('signal')]) if signal and signal['code'] == expected['code']]
        if len(matches) != 1 or not matches[0] or any(trial.get(k) != matches[0].get(k)
                for k in ('code', 'dimension', 'events', 'affected', 'total', 'amount_vnd')):
            return None
    elif not any(a['decision'] == decision and a['eligible'] and (a['net_benefit_vnd'] or 0) > 0
                 for a in row.get('alternatives', ())):
        return None
    if trace.get('plan_scope') != expected:
        return None
    scope = dict(expected, release_id=row['release_id'], decision=decision)
    plan = row.get('plan_vi') or {}
    if not verified_improvement(trace.get('decision_review'), scope, plan):
        return None
    fields = OWNER_FIELDS + (('vpbank',) if plan.get('vpbank') else ()) + (('accountant',) if include_accountant and plan.get('accountant') else ())
    if any(trace['narrative'].get('plan_vi.' + k, {}).get('source') != 'ai' for k in fields):
        return None
    result = {**expected, **{k: plan[k] for k in fields}}
    marks = [m for m in plan.get('emphasis', ()) if m['field'] in fields]
    if marks:
        result['emphasis'] = marks
    service = trace.get('service_reference') or {}
    if plan.get('vpbank') and service.get('fit') == 'different_payment_flow':
        reference = future_qr_reference(expected['channel'], expected['method'])
        if (not reference or expected['code'] != 'FEE_NOT_ACCRUED'
                or any(service.get(k) != reference[k] for k in (
                    'channel', 'method', 'source', 'as_of', 'product', 'fit', 'alternative_method', 'scope'))):
            return None
        result['vpbank_reference'] = {k: reference[k] for k in ('product', 'source', 'as_of', 'fit', 'alternative_method')}
    if fee_id := plan.get('fee_comparison_id'):
        fee = fee_comparisons(row.get('channel_summary', {}), focus).get(fee_id)
        if not fee:
            return None
        result['fee_comparison'] = fee
    return result


def display_fields(row, *, current, include_accountant=False):
    """Use the same publication gate for the owner and accountant APIs."""
    explanation = approved_rationale(row) if current else None
    plan = verified_plan(row, include_accountant=include_accountant) if explanation else None
    if not explanation or (row['decision'] != 'keep' and not plan):
        return dict(source='fallback', decision=None, channel_decision=None, approved_rationale=None,
                    verified_plan=None, rationale='', plan_vi={}, benefit=None, drawback=None,
                    tradeoffs_vi=[], vpbank_note_vi=None, unknowns_for_owner=[])
    return dict(source='ai', decision=row['decision'], channel_decision=row.get('channel_decision'),
                approved_rationale=explanation, verified_plan=plan, rationale=explanation,
                plan_vi={k: v for k, v in (plan or {}).items() if k in (*OWNER_FIELDS, 'accountant', 'vpbank')},
                benefit=(plan or {}).get('impact'), drawback=row.get('drawback'),
                tradeoffs_vi=row.get('tradeoffs_vi', []), vpbank_note_vi=row.get('vpbank_note_vi'),
                unknowns_for_owner=row.get('unknowns_for_owner', []))


def issue_plans(row, *, current, include_accountant=False):
    """Multiple cause-specific cards can share a channel, but never a verdict."""
    if not current or not row.get('channel') or row.get('freshness') == 'needs_recheck':
        return []
    cards = []
    for issue in [row, *row.get('related_issues', ())]:
        if (issue.get('channel') != row['channel'] or issue.get('release_id') != row['release_id']
                or issue.get('decision') != 'process_change'):
            continue
        bound = dict(issue, segments=row['segments'], channel_summary=row.get('channel_summary', {}))
        plan = verified_plan(bound, include_accountant=include_accountant)
        if not plan:
            continue
        trial = {k: v for k, v in issue['process_trial'].items() if k not in ('order_refs', 'batch_ids')}
        cards.append(dict(channel=issue['channel'], decision=issue['decision'], source='ai',
                          focus_segment=issue['focus_segment'], process_trial=trial, verified_plan=plan,
                          approved_rationale=issue['rationale'], stale=False))
    return cards
