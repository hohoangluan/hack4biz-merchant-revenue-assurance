"""In-process C14 interface for the orchestrator and merchant services."""
from backend.contracts import KnowledgeItem
from backend.shared_state.zones import ZoneStore

from .alerts import escalate
from .build import build_knowledge
from .lifecycle import add_business_note, confirm, reject, submit_candidate
from .retrieval import find_similar_cases, list_alerts, profile_at, search_knowledge
from .storage import AsOf, ZONE, identity, save


def profile(store: ZoneStore, merchant_id: str, as_of: AsOf | None = None) -> dict | None:
    if as_of is not None:
        return profile_at(store, merchant_id, as_of)
    view = store.get(ZONE, "release_view", merchant_id, "current")
    return {**view["profile"], "version": view["version"]} if view else None


def record_case_outcome(store: ZoneStore, mid: str, key: str, fields: dict) -> None:
    if fields['simulated']:
        return
    item_id = identity('KNW', 'outcome', mid, key, fields['release_id'])
    item = KnowledgeItem(item_id, mid, 'observed', {'topic': 'case_outcome'},
                         f"Verified case outcome: {fields['attribution']}.", 'record_backed',
                         fields['evidence_refs'], 'resolution', None, 'active', 0, fields['as_of'])
    save(store, 'item', mid, item_id, item.to_dict())


__all__ = ["add_business_note", "build_knowledge", "confirm", "escalate", "find_similar_cases", "list_alerts",
           "profile", "reject", "search_knowledge", "submit_candidate"]
