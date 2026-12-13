"""Z11 identity, time fences and compare-and-swap helpers."""
from datetime import date, datetime, time, timezone

from backend.common.canonical import digest
from backend.shared_state.zones import ZoneStore

ZONE = "Z11"
AUTHOR = "knowledge"
AsOf = str | date | datetime


def instant(value: AsOf) -> datetime:
    if isinstance(value, str):
        value = date.fromisoformat(value) if len(value) == 10 else datetime.fromisoformat(value)
    if not isinstance(value, datetime):
        return datetime.combine(value, time.max, timezone.utc)
    if value.tzinfo is None:
        raise ValueError("as_of must be offset-aware")
    return value


def starts_after(value: str, cutoff: datetime) -> bool:
    return date.fromisoformat(value) > cutoff.date() if len(value) == 10 else instant(value) > cutoff


def expired_at(value: str | None, cutoff: datetime) -> bool:
    if value is None:
        return False
    return date.fromisoformat(value) < cutoff.date() if len(value) == 10 else instant(value) <= cutoff


def identity(prefix: str, *parts: object) -> str:
    return f"{prefix}-{digest(parts)[:24]}"


def save(store: ZoneStore, kind: str, merchant_id: str, key: str, payload: dict,
         expected: int | None = None) -> dict:
    entry = store.get_entry(ZONE, kind, merchant_id, key)
    version = entry["version"] if entry else 0
    previous = entry["payload"] if entry else None
    if expected is None and previous is not None and all(previous.get(name) == value for name, value in payload.items()):
        return previous
    return _write(store, kind, merchant_id, key, payload, version if expected is None else expected)


def _write(store: ZoneStore, kind: str, merchant_id: str, key: str, payload: dict, version: int) -> dict:
    payload = {**payload, "version": version + 1}
    store.put(ZONE, kind, merchant_id, key, payload, AUTHOR, expected_version=version)
    return payload


def at_time(store: ZoneStore, kind: str, merchant_id: str, key: str, as_of: AsOf,
            entry: dict | None = None) -> dict | None:
    cutoff = instant(as_of)
    active = entry or store.get_entry(ZONE, kind, merchant_id, key)
    if active is None:
        return None
    if instant(active["payload"]["_effective_at"]) <= cutoff:
        return active["payload"]
    return next((row["payload"] for row in reversed(store.history(ZONE, kind, merchant_id, key))
                 if instant(row["payload"]["_effective_at"]) <= cutoff), None)


def public(payload: dict) -> dict:
    return {name: value for name, value in payload.items() if not name.startswith("_")}
