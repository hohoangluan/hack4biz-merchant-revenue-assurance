"""Publish versioned, merchant-scoped optimization artifacts."""
from backend.shared_state.zones import VersionConflict, ZoneStore

RUN_KIND = "OptimizationRun"
RECOMMENDATION_KIND = "StrategyRecommendation"
RUN_KEY = "current"


def publish(store: ZoneStore, merchant_id: str, zone: str, kind: str, key: str,
            payload: dict, same_input: str = "input_key") -> dict:
    """Reuse same-input results, or append with optimistic concurrency."""
    for _attempt in range(3):
        entry = store.get_entry(zone, kind, merchant_id, key)
        if entry and entry["payload"].get(same_input) == payload[same_input]:
            return entry
        try:
            receipt = store.put(zone, kind, merchant_id, key, payload, "optimization",
                                expected_version=entry["version"] if entry else 0)
        except VersionConflict:
            continue
        saved = store.get_entry(zone, kind, merchant_id, key, receipt["version"])
        if saved is None:
            raise RuntimeError("saved optimization artifact is missing")
        return saved
    raise VersionConflict("optimization artifact changed during publication")


def artifact_ref(entry: dict) -> dict:
    return {key: entry[key] for key in ("zone", "kind", "key", "version", "digest")}


def read_run(store: ZoneStore, merchant_id: str, run: dict) -> list[dict]:
    rows = []
    for ref in run["recommendation_refs"]:
        payload = store.get(ref["zone"], ref["kind"], merchant_id, ref["key"], ref["version"])
        if payload is None:
            raise RuntimeError("optimization run references a missing recommendation")
        rows.append(payload)
    return rows
