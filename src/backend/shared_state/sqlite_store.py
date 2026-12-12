"""SQLite snapshot persistence using the schema in src/database/schema.sql."""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass, replace

from backend.common.canonical import canonical_json, digest
from backend.data_integration.models import NormalizedDataSnapshot

from .snapshot_store import CommitReceipt, RevisionConflict, snapshot_events

_SELECT = (
    "SELECT merchant_id, snapshot_version, snapshot_digest, semantic_digest, base_version, payload_json, "
    "created_at FROM source_snapshots WHERE merchant_id = ?"
)


@dataclass(frozen=True)
class StoredSnapshot:
    merchant_id: str
    snapshot_version: int
    snapshot_digest: str
    semantic_digest: str
    base_version: int | None
    payload_json: str
    created_at: str | None


class SqliteSnapshotStore:
    """Use an initialized connection; commit owns its SQLite transaction."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def head(self, merchant_id: str) -> StoredSnapshot | None:
        row = self._connection.execute(
            _SELECT + " ORDER BY snapshot_version DESC LIMIT 1", (merchant_id,),
        ).fetchone()
        return StoredSnapshot(*row) if row is not None else None

    def get(self, merchant_id: str, version: int) -> StoredSnapshot:
        row = self._connection.execute(_SELECT + " AND snapshot_version = ?", (merchant_id, version)).fetchone()
        if row is None:
            raise IndexError((merchant_id, version))
        return StoredSnapshot(*row)

    def _record_receipts(self, snap: NormalizedDataSnapshot, receipt_ids: tuple[str, ...]) -> None:
        for receipt_id in dict.fromkeys(receipt_ids):
            artifacts = [(artifact.sha256, artifact.received_at.isoformat()) for artifact in snap.artifacts
                         if artifact.receipt_id == receipt_id]
            self._connection.executemany(
                "INSERT INTO intake_receipts (receipt_id, merchant_id, artifact_sha256, received_at) "
                "VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING",
                [(receipt_id, snap.merchant_id, sha256, received_at)
                 for sha256, received_at in (artifacts or [(None, None)])],
            )

    def commit(self, snap: NormalizedDataSnapshot, base_version: int | None,
               receipt_ids: tuple[str, ...] = ()) -> CommitReceipt:
        conn = self._connection
        conn.execute("BEGIN IMMEDIATE")
        try:
            receipt = self._commit(snap, base_version, receipt_ids)
            conn.execute("COMMIT")
        except BaseException:
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            raise
        if receipt.created:
            snap.snapshot_version = receipt.snapshot_version
            snap.base_version = base_version
        return receipt

    def _commit(self, snap: NormalizedDataSnapshot, base_version: int | None,
                receipt_ids: tuple[str, ...]) -> CommitReceipt:
        head = self.head(snap.merchant_id)
        if head is not None and head.snapshot_digest == snap.snapshot_digest:
            self._record_receipts(snap, receipt_ids)
            return CommitReceipt(head.merchant_id, head.snapshot_version, head.snapshot_digest,
                                 head.semantic_digest, False, ())
        head_version = head.snapshot_version if head else None
        if head_version != base_version:
            raise RevisionConflict(f"{snap.merchant_id}: base {base_version} != head {head_version}")

        version = (head_version or 0) + 1
        committed = replace(snap, snapshot_version=version, base_version=head_version)
        latest_receipt = max((artifact.received_at for artifact in snap.artifacts), default=None)
        committed_at = latest_receipt.isoformat() if latest_receipt is not None else None
        self._connection.execute(
            "INSERT INTO source_snapshots (merchant_id, snapshot_version, snapshot_digest, semantic_digest, "
            "base_version, payload_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (snap.merchant_id, version, snap.snapshot_digest, snap.semantic_digest,
             head_version, canonical_json(committed), committed_at),
        )
        self._record_receipts(snap, receipt_ids)
        events = snapshot_events(committed, head.semantic_digest if head else None)
        for event in events:
            self._connection.execute(
                "INSERT INTO outbox (event_id, event, merchant_id, subject_refs_json, attributes_json, committed_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (digest(event), event.event, event.merchant_id, canonical_json(event.subject_refs),
                 canonical_json(event.attributes), committed_at),
            )
        return CommitReceipt(snap.merchant_id, version, snap.snapshot_digest, snap.semantic_digest, True, events)
