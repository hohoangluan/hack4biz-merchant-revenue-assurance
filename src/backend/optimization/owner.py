"""Maintain the optimization projection of owner-confirmed context."""
import re

from backend.shared_state.zones import VersionConflict, ZoneStore

from .recommend import DECISIONS, GOALS

_BOOLEANS = frozenset({"allow_process_changes", "allow_provider_change", "allow_new_channel",
                      "allow_drop", "replacement_confirmed"})
CONTEXT_KIND = "OptimizationContext"
CONTEXT_KEY = "owner"


def owner_context(store: ZoneStore, merchant_id: str) -> dict:
    return store.get("Z7a", CONTEXT_KIND, merchant_id, CONTEXT_KEY) or {}


def apply_owner_context(store: ZoneStore, merchant_id: str, answers: dict[str, dict]) -> dict:
    """Apply a structured channel patch after P2 authorizes the owner command."""
    if not isinstance(answers, dict):
        raise ValueError("answers must map channels to their confirmed answers")
    patches = {}
    for channel, patch in answers.items():
        if not isinstance(channel, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,29}", channel):
            raise ValueError("invalid channel code")
        if not isinstance(patch, dict) or set(patch) - (_BOOLEANS | {"goal", "rejected_decisions"}):
            raise ValueError("unknown owner context field")
        if "goal" in patch and patch["goal"] not in GOALS + (None,):
            raise ValueError("invalid optimization goal")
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

    for _attempt in range(3):
        entry = store.get_entry("Z7a", CONTEXT_KIND, merchant_id, CONTEXT_KEY)
        before = entry["payload"] if entry else {}
        updated = {**before, **{channel: {**before.get(channel, {}), **patch} for channel, patch in patches.items()}}
        if updated == before:
            return updated
        try:
            store.put("Z7a", CONTEXT_KIND, merchant_id, CONTEXT_KEY, updated, "optimization",
                      expected_version=entry["version"] if entry else 0)
            return updated
        except VersionConflict:
            continue
    raise VersionConflict("owner context changed during update")
