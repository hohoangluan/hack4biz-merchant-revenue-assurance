"""Maintain the prevention projection of owner-confirmed context."""
import re

from backend.shared_state.zones import VersionConflict, ZoneStore

from .artifacts import LEGACY_RUN_KIND, RUN_KEY, RUN_KIND
from .recommend import DECISIONS, GOALS, candidates, group_segments


def recommendation_options(store, release):
    from .api import get_recommendations

    mid = release.merchant_id
    groups = group_segments(release.metrics['channel_baseline']['segments'])
    context = owner_context(store, mid)
    return {row['channel']: [option.decision for option in candidates(
                row.get('segments') or groups[row['channel']], context.get(row['channel'], {}), release.release_id)]
            if row['release_id'] == release.release_id and row.get('freshness') != 'needs_recheck' and row['channel'] in groups
            else [] for row in get_recommendations(store, mid)}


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
