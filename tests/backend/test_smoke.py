import sqlite3
from dataclasses import replace
from datetime import date, datetime
from importlib import import_module
from pathlib import Path
from pkgutil import walk_packages

import pytest

import backend
from backend.common.canonical import canonical_json
from backend.data_integration.intake import capture_artifact
from backend.data_integration.models import NormalizedDataSnapshot, Severity
from backend.data_integration.service import ingest_package
from backend.shared_state.snapshot_store import InMemorySnapshotStore, RevisionConflict


def test_import_all_modules():
    for module in walk_packages(backend.__path__, prefix="backend."):
        import_module(module.name)


@pytest.mark.dataset
def test_btc_package():
    root = (Path(__file__).resolve().parents[2] / "H4B S1_Round 2_Topic 2_dataset"
            / "ai-merchant-revenue-assurance")
    if not root.is_dir():
        pytest.skip("BTC dataset is not present")
    result = ingest_package(root, "smoke-intake", datetime.fromisoformat("2026-12-12T09:00:00+07:00"))
    assert len(result.snapshots) == 40
    assert sum(len(snapshot.records("sales_orders")) for snapshot in result.snapshots.values()) == 2400
    assert not [issue for issue in result.issues if issue.severity is Severity.BLOCKING]
    store = InMemorySnapshotStore()
    snapshot = next(iter(result.snapshots.values()))
    assert store.commit(snapshot, None).created
    assert not store.commit(snapshot, None).created


def test_sqlite_snapshot_commit():
    from backend.shared_state.sqlite_store import SqliteSnapshotStore

    schema = Path(__file__).resolve().parents[2] / "src" / "database" / "schema.sql"
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript(schema.read_text(encoding="utf-8"))
        store = SqliteSnapshotStore(conn)
        received_at = datetime.fromisoformat("2026-12-12T09:00:00+07:00")
        artifact = capture_artifact("source.csv", b"source", "first", received_at)
        snapshot = NormalizedDataSnapshot(
            merchant_id="tenant", profile_id="test", profile_version="1", source_cutoff=date(2026, 12, 12),
            timezone="+07:00", collections={}, reference_inputs={}, coverage={}, issues=(), artifacts=(artifact,),
            snapshot_digest="snapshot-first", semantic_digest="semantic-first",
        )
        assert store.head("tenant") is None
        first = store.commit(snapshot, None, ("first",))
        assert first.created and first.snapshot_version == 1 and len(first.events) == 1
        repeat = store.commit(snapshot, None, ("first", "retry"))
        assert not repeat.created and repeat.snapshot_version == 1 and not repeat.events
        changed = replace(snapshot, snapshot_digest="snapshot-second")
        with pytest.raises(RevisionConflict):
            store.commit(changed, None, ("stale",))
        second = store.commit(changed, 1)
        assert second.created and second.snapshot_version == 2 and not second.events
        assert store.head("tenant").snapshot_digest == "snapshot-second"
        stored = store.get("tenant", 1)
        assert stored.payload_json == canonical_json(replace(snapshot, snapshot_version=1, base_version=None))
        assert conn.execute("SELECT receipt_id, artifact_sha256, received_at FROM intake_receipts "
                            "ORDER BY receipt_id").fetchall() == [
            ("first", artifact.sha256, received_at.isoformat()), ("retry", None, None),
        ]
        assert conn.execute("SELECT event, committed_at FROM outbox").fetchall() == [
            ("DataSnapshotReady", received_at.isoformat()),
        ]
    finally:
        conn.close()
