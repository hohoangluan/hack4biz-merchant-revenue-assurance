"""Time-fenced merchant-local knowledge and nearest cases."""
from collections import Counter
from collections.abc import Mapping

from backend.contracts import CaseRef, PatternAlert, SimilarCase
from backend.shared_state.zones import ZoneStore

from .settings import parameter
from .storage import AsOf, ZONE, at_time, expired_at, instant, public, starts_after

_TIER_RANK = {"verified": 0, "policy": 1, "observed": 2}
_WEIGHTS = {"code": 35, "partner": 20, "channel": 15, "step": 15, "amount_band": 10, "payout_day": 5}


def search_knowledge(store: ZoneStore, merchant_id: str, subject: Mapping[str, str | None],
                     as_of: AsOf, limit: int) -> list[dict]:
    """Return usable items only; artifacts are context, never claim evidence."""
    return _search(store, merchant_id, subject, as_of, limit, usable_only=True)


def list_items(store: ZoneStore, merchant_id: str, as_of: AsOf, *, status: str | None = None,
               tier: str | None = None) -> list[dict]:
    return _search(store, merchant_id, {}, as_of, None, status=status, tier=tier)


def _search(store: ZoneStore, merchant_id: str, subject: Mapping, as_of: AsOf, limit: int | None, *,
            usable_only: bool = False, status: str | None = None, tier: str | None = None) -> list[dict]:
    cutoff = instant(as_of)
    ranked = []
    requested = {key: value for key, value in subject.items() if value is not None}
    if 'step' not in requested and 'first_divergence_step' in requested:
        requested['step'] = requested.pop('first_divergence_step')
    feedback = Counter(entry["payload"]["item_id"] for entry in store.list(ZONE, "negative_transfer", merchant_id)
                       if instant(entry["payload"]["_effective_at"]) <= cutoff)
    for entry in store.list(ZONE, "item", merchant_id):
        item = at_time(store, "item", merchant_id, entry["key"], cutoff, entry)
        if not item or item["merchant_id"] != merchant_id or starts_after(item["valid_from"], cutoff):
            continue
        if expired_at(item.get("valid_to"), cutoff) and item["status"] == "active":
            item = {**item, "status": "expired", "invalidated_by": "valid_to"}
        if (status and item["status"] != status) or (tier and item["tier"] != tier):
            continue
        usable = item["status"] == "active" and item["tier"] in _TIER_RANK
        if usable_only and not usable:
            continue
        fields = item["subject"]
        common = {key for key in requested if fields.get(key) is not None}
        if requested and (not common or any(requested[key] != fields[key] for key in common)):
            continue
        output = {**public(item), "usable_as_context": usable, "needs_review": feedback[item["item_id"]] > 0,
                  "negative_transfer_count": feedback[item["item_id"]]}
        ranked.append((_TIER_RANK.get(item["tier"], len(_TIER_RANK)), -len(common), item["item_id"], output))
    return [row[-1] for row in sorted(ranked)][:None if limit is None else max(0, limit)]


def _amount_band(amount: int | None) -> int | None:
    if amount is None:
        return None
    return sum(amount >= edge for edge in (1, 100_000, 500_000, 1_000_000, 5_000_000))


def _features(row: dict) -> dict:
    return {**row, "amount_band": _amount_band(row.get("amount_vnd"))}


def find_similar_cases(store: ZoneStore, merchant_id: str, case_ref: CaseRef | str,
                       as_of: AsOf, k: int | None = None) -> list[SimilarCase]:
    """Rank prior cases by weighted exact matches, never across merchants."""
    if isinstance(case_ref, CaseRef) and case_ref.merchant_id != merchant_id:
        return []
    k = int(parameter("similar_case_k")["value"]) if k is None else k
    view = at_time(store, "release_view", merchant_id, "current", as_of)
    if k <= 0 or not view:
        return []
    key = case_ref.case_key if isinstance(case_ref, CaseRef) else case_ref
    current = [row for row in view["cases"] if row["case_key"] == key]
    if not current:
        return []
    if isinstance(case_ref, CaseRef) and case_ref.release_id != view["release_id"]:
        return []
    target_days = [row["day"] for row in current]
    target = [_features(row) for row in current]
    ranked: dict[str, SimilarCase] = {}
    outcomes = {(row["case_key"], row["order_id"], row["code"]): row for row in view["historical_cases"]}
    for row in view["cases"]:
        if row["is_exception"]:
            outcomes.setdefault((row["case_key"], row["order_id"], row["code"]), {
                **row, "outcome": {"kind": "still_open", "days_to_resolve": None,
                                   "observed_by_as_of": instant(view["_effective_at"]).date().isoformat(),
                                   "source_refs": row["source_refs"], "resolution_proven": False},
            })
    for candidate in outcomes.values():
        case_key = candidate["case_key"]
        if case_key == key or candidate["day"] >= min(target_days):
            continue
        features = _features(candidate)
        matches = [([name for name in _WEIGHTS if features.get(name) is not None
                     and features.get(name) == row.get(name)]) for row in target]
        matched = max(matches, key=lambda fields: sum(_WEIGHTS[field] for field in fields))
        score = sum(_WEIGHTS[field] for field in matched) / sum(_WEIGHTS.values())
        if score and (case_key not in ranked or score > ranked[case_key].score):
            ranked[case_key] = SimilarCase(case_key, score, matched, candidate["outcome"])
    return sorted(ranked.values(), key=lambda row: (-row.score, row.case_key))[:k]


def list_alerts(store: ZoneStore, merchant_id: str, as_of: AsOf) -> list[PatternAlert]:
    view = at_time(store, "release_view", merchant_id, "current", as_of)
    if not view:
        return []
    alerts = []
    for row in view["alerts"]:
        escalation = at_time(store, "alert_escalation", merchant_id, row["alert_id"], as_of)
        alerts.append(PatternAlert.from_dict({**row, "escalated_to_owner_by": escalation["actor"] if escalation else None}))
    return alerts


def profile_at(store: ZoneStore, merchant_id: str, as_of: AsOf) -> dict | None:
    view = at_time(store, "release_view", merchant_id, "current", as_of)
    if not view:
        return None
    return {**view["profile"], "version": view["version"]}
