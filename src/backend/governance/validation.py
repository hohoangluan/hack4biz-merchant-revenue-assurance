"""Verify model claims against allowed records and engine facts."""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import date, datetime

from backend.contracts import CauseStatus, Claim


def _temporal(value: object) -> date | datetime:
    if isinstance(value, date):
        return value
    if not isinstance(value, str):
        raise ValueError('ISO date or time required')
    return date.fromisoformat(value) if len(value) == 10 else datetime.fromisoformat(value)


def _matches(actual: object, relation: str, value: object) -> bool:
    if relation == 'missing':
        return actual is None
    if relation == 'present':
        return actual is not None
    if actual is None:
        return False
    if relation == 'eq':
        return type(actual) is type(value) and actual == value
    if relation in ('gt', 'lt') and type(actual) in (int, float) and type(value) in (int, float):
        return actual > value if relation == 'gt' else actual < value
    if relation in ('before', 'after'):
        left, right = _temporal(actual), _temporal(value)
        return left < right if relation == 'before' else left > right
    return False


def validate_claims(claims: Iterable[Claim], allowed_records: Mapping[str, Mapping[str, object]]) -> tuple[
        list[Claim], list[dict]]:
    accepted, rejected = [], []
    for claim in claims:
        record = allowed_records.get(claim.ref)
        reason = 'ref_not_allowed' if record is None else 'field_not_allowed'
        if record is not None and claim.field in record:
            reason = 'relation_not_supported'
            try:
                if claim.stance in ('supporting', 'contradicting') and _matches(
                        record[claim.field], claim.relation, claim.value):
                    accepted.append(claim)
                    continue
            except (TypeError, ValueError):
                pass
        rejected.append({'claim': claim.to_dict(), 'reason': reason})
    return accepted, rejected


def validate_amounts(claimed: Mapping[str, int | None], engine_amounts: Mapping[str, int | None]) -> bool:
    return all(key in engine_amounts and type(value) in (int, type(None)) and value == engine_amounts[key]
               for key, value in claimed.items())


def no_status_upgrade(engine_status: CauseStatus, proposed_status: CauseStatus) -> bool:
    rank = {'unknown': 0, 'suspected': 1, 'verified': 2}
    return engine_status in rank and proposed_status in rank and rank[proposed_status] <= rank[engine_status]
