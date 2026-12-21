"""Publish versioned, merchant-scoped prevention artifacts."""
from backend.shared_state.zones import VersionConflict, ZoneStore

RUN_KIND = "PreventionRun"
RECOMMENDATION_KIND = "StrategyRecommendation"
RUN_KEY = "current"
# Read-only identities used before the C07 rename. New writes have their own CAS counters.
LEGACY_RUN_KIND = "OptimizationRun"


def latest_run(store: ZoneStore, merchant_id: str) -> dict | None:
    current = store.get("Z7a", RUN_KIND, merchant_id, RUN_KEY)
    if current is None:
        return store.get("Z7a", LEGACY_RUN_KIND, merchant_id, RUN_KEY)
    return current


def publish(store: ZoneStore, merchant_id: str, zone: str, kind: str, key: str,
            payload: dict, same_input: str = "input_key", *, context_guard=None,
            replace_version: int | None = None) -> dict:
    """Reuse same-input results, or append with optimistic concurrency."""
    for _attempt in range(3):
        entry = store.get_entry(zone, kind, merchant_id, key)
        if (entry and entry["payload"].get(same_input) == payload[same_input]
                and entry["version"] != replace_version):
            return entry
        try:
            receipt = store.put(zone, kind, merchant_id, key, payload, "prevention",
                                expected_version=entry["version"] if entry else 0,
                                active_guard=context_guard, expected_release_id=payload.get('release_id'))
        except VersionConflict:
            continue
        saved = store.get_entry(zone, kind, merchant_id, key, receipt["version"])
        if saved is None:
            raise RuntimeError("saved prevention artifact is missing")
        return saved
    raise VersionConflict("prevention artifact changed during publication")


def artifact_ref(entry: dict) -> dict:
    return {key: entry[key] for key in ("zone", "kind", "key", "version", "digest")}


def read_run(store: ZoneStore, merchant_id: str, run: dict) -> list[dict]:
    rows = []
    for ref in run["recommendation_refs"]:
        payload = store.get(ref["zone"], ref["kind"], merchant_id, ref["key"], ref["version"])
        if payload is None:
            raise RuntimeError("prevention run references a missing recommendation")
        rows.append(payload)
    return rows
