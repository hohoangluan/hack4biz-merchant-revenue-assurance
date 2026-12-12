"""In-memory evidence persistence."""
from __future__ import annotations

from backend.data_integration.evidence import EvidenceCandidate, EvidenceRef
from backend.data_integration.models import EventIntent


class InMemoryEvidenceStore:
    """C09 Z1 evidence zone stand-in: idempotent on evidence identity; intents after commit only."""

    def __init__(self) -> None:
        self.items: dict[str, EvidenceRef] = {}
        self.outbox: list[EventIntent] = []

    def commit(self, cand: EvidenceCandidate) -> bool:
        if cand.evidence.evidence_id in self.items:
            return False
        self.items[cand.evidence.evidence_id] = cand.evidence
        self.outbox.extend(cand.intents)
        return True
