"""In-memory snapshot persistence and commit contract."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from backend.data_integration.models import CoverageStatus, EventIntent, NormalizedDataSnapshot


class RevisionConflict(Exception):
    pass


@dataclass(frozen=True)
class CommitReceipt:
    merchant_id: str
    snapshot_version: int
    snapshot_digest: str
    semantic_digest: str
    created: bool
    events: tuple[EventIntent, ...]


def snapshot_events(snap: NormalizedDataSnapshot, previous_semantic_digest: str | None) -> tuple[EventIntent, ...]:
    if previous_semantic_digest == snap.semantic_digest:
        return ()
    partial = any(cov.expected and cov.status is not CoverageStatus.COMPLETE for cov in snap.coverage.values())
    return (EventIntent("DataSnapshotReady", snap.merchant_id,
                        (f"snapshot:{snap.merchant_id}:v{snap.snapshot_version}",),
                        {"snapshot_digest": snap.snapshot_digest, "partial": partial}),)


class InMemorySnapshotStore:
    """Minimal stand-in for C09 Shared State (Z1 source snapshots).

    * compare-and-set on ``base_version`` (C01 A05.3)
    * same ``snapshot_digest`` -> returns the existing revision, no event
    * event intents are released only after a successful commit
    """

    def __init__(self) -> None:
        self._versions: dict[str, list[NormalizedDataSnapshot]] = defaultdict(list)
        self.receipt_log: dict[str, list[str]] = defaultdict(list)
        self.outbox: list[EventIntent] = []

    def head(self, merchant_id: str) -> NormalizedDataSnapshot | None:
        v = self._versions.get(merchant_id)
        return v[-1] if v else None

    def get(self, merchant_id: str, version: int) -> NormalizedDataSnapshot:
        return self._versions[merchant_id][version - 1]

    def versions(self, merchant_id: str) -> list[NormalizedDataSnapshot]:
        return list(self._versions.get(merchant_id, []))

    def commit(self, snap: NormalizedDataSnapshot, base_version: int | None,
               receipt_ids: tuple[str, ...] = ()) -> CommitReceipt:
        head = self.head(snap.merchant_id)
        head_version = head.snapshot_version if head else None
        same_digest = head is not None and head.snapshot_digest == snap.snapshot_digest
        if not same_digest and head_version != base_version:
            raise RevisionConflict(f"{snap.merchant_id}: base {base_version} != head {head_version}")
        for rid in receipt_ids:
            if rid not in self.receipt_log[snap.merchant_id]:
                self.receipt_log[snap.merchant_id].append(rid)
        if same_digest:
            return CommitReceipt(snap.merchant_id, head.snapshot_version, head.snapshot_digest, head.semantic_digest,
                                 False, ())
        snap.snapshot_version = (head_version or 0) + 1
        snap.base_version = head_version
        self._versions[snap.merchant_id].append(snap)
        events = snapshot_events(snap, head.semantic_digest if head else None)
        self.outbox.extend(events)
        return CommitReceipt(snap.merchant_id, snap.snapshot_version, snap.snapshot_digest, snap.semantic_digest,
                             True, events)
