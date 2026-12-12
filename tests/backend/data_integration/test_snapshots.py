import sqlite3
from contextlib import closing
from copy import deepcopy
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from backend.data_integration.models import CoverageStatus, IngestionMode, Window
from backend.data_integration.service import apply_batch
from backend.shared_state.snapshot_store import InMemorySnapshotStore, RevisionConflict
from backend.shared_state.sqlite_store import SqliteSnapshotStore

MERCHANT = "tenant-a"


@pytest.fixture
def payment_batches(package):
    def row(number, day):
        return {"merchant_id": MERCHANT, "payment_id": f"payment-{number}",
                "initiated_at": f"2026-09-{day:02d}T12:00:00+07:00"}

    package.write("payments", [row(number, 4 if number < 400 else 3) for number in range(1000)])
    package.manifest()
    result = package.ingest()
    package.write("payments", [row(number, 4) for number in range(1000, 1200)])
    package.manifest()
    return result.snapshots[MERCHANT], result.registry, list(package.ingest().snapshots[MERCHANT].records("payments"))


def check_counts(snapshot, seen, accepted, duplicate=0, quarantined=0):
    cov = snapshot.coverage["payments"]
    assert (cov.rows_seen, cov.rows_accepted, cov.rows_duplicate, cov.rows_quarantined, cov.rows_out_of_scope) == (
        seen, accepted, duplicate, quarantined, 0,
    )


def test_window_replacement_only_removes_absent_records_inside_window(payment_batches):
    base, registry, incoming = payment_batches
    original = deepcopy(base)
    day = date(2026, 9, 4)
    window = Window(day, day)
    snapshot, issues = apply_batch(base, "payments", incoming, IngestionMode.FULL_REPLACE, registry,
                                   export_window=window)
    assert not issues
    assert {record.key for record in snapshot.records("payments")} == {
        f"payment-{number}" for number in range(400, 1200)
    }
    check_counts(snapshot, 200, 200)
    assert base == original
    with pytest.raises(ValueError, match="window"):
        apply_batch(base, "payments", incoming, IngestionMode.FULL_REPLACE, registry)
    with pytest.raises(ValueError, match="outside"):
        apply_batch(base, "payments", [base.records("payments")[-1]], IngestionMode.FULL_REPLACE, registry,
                    export_window=window)


def test_append_adds_new_rows_without_deletions(payment_batches):
    base, registry, incoming = payment_batches
    snapshot, issues = apply_batch(base, "payments", incoming, IngestionMode.APPEND, registry)
    assert not issues and len(snapshot.records("payments")) == 1200
    assert len(base.records("payments")) == 1000
    check_counts(snapshot, 200, 200)


def test_append_quarantines_conflicting_incoming_identity(payment_batches):
    base, registry, incoming = payment_batches
    first = incoming[0]
    conflict = replace(first, fields={**first.fields, "amount_vnd": 88})
    for records in ([first, conflict], [conflict, first]):
        snapshot, issues = apply_batch(base, "payments", records, IngestionMode.APPEND, registry)
        assert snapshot.records("payments") == base.records("payments")
        assert [issue.code for issue in issues] == ["IDENTITY_CONFLICT", "IDENTITY_CONFLICT"]
        check_counts(snapshot, 2, 0, quarantined=2)


def test_batch_does_not_widen_previous_coverage(package):
    package.write("payments", [{"merchant_id": MERCHANT, "payment_id": "before"}])
    package.manifest()
    day = date(2026, 9, 4)
    window = Window(day, day)
    result = package.ingest(export_windows={"payments": window})
    base = result.snapshots[MERCHANT]
    snapshot, _ = apply_batch(base, "payments", list(base.records("payments")), IngestionMode.APPEND, result.registry)
    cov = snapshot.coverage["payments"]
    assert cov.status is CoverageStatus.PARTIAL and cov.usable_window == window
    check_counts(snapshot, 1, 0, duplicate=1)
    assert snapshot.semantic_digest == base.semantic_digest


def test_upsert_requires_strictly_newer_source_version_for_replacements(payment_batches):
    base, registry, incoming = payment_batches
    newest, same, stale = base.records("payments")[:3]
    new = replace(newest, fields={**newest.fields, "initiated_at": incoming[0].get("initiated_at").replace(day=6)})
    equal = replace(same, fields={**same.fields, "amount_vnd": 999})
    older = replace(stale, fields={**stale.fields, "initiated_at": stale.get("initiated_at").replace(day=1)})
    snap, issues = apply_batch(base, "payments", [new, equal, older], IngestionMode.UPSERT,
                               registry, version_field="initiated_at")
    assert [issue.code for issue in issues] == ["UPSERT_NOT_NEWER", "UPSERT_NOT_NEWER"]
    assert snap.records("payments")[:3] == (replace(new, revision=2), same, stale)
    assert len(snap.records("payments")) == 1000
    check_counts(snap, 3, 1, quarantined=2)


def test_correction_requires_existing_identity(payment_batches):
    base, registry, incoming = payment_batches
    old = base.records("payments")[0]
    fixed = replace(old, fields={**old.fields, "amount_vnd": 77})
    snapshot, issues = apply_batch(base, "payments", [fixed, incoming[0]], IngestionMode.CORRECTION, registry)
    assert [issue.code for issue in issues] == ["CORRECTION_TARGET_NOT_FOUND"]
    assert snapshot.records("payments")[0] == replace(fixed, revision=2)
    assert len(snapshot.records("payments")) == 1000 and base.records("payments")[0] == old
    check_counts(snapshot, 2, 1, quarantined=1)


def test_evidence_only_cannot_change_transactions(payment_batches):
    base, registry, incoming = payment_batches
    with pytest.raises(ValueError, match="EVIDENCE_ONLY"):
        apply_batch(base, "payments", incoming, IngestionMode.EVIDENCE_ONLY, registry)


def test_batch_cannot_publish_foreign_lineage(payment_batches):
    base, registry, incoming = payment_batches
    forged = replace(incoming[0], ref=replace(incoming[0].ref, merchant_id="tenant-b"))
    with pytest.raises(ValueError, match="merchant scope"):
        apply_batch(base, "payments", [forged], IngestionMode.APPEND, registry)


@pytest.mark.parametrize("backend", ["memory", "sqlite"])
def test_identity_commit_cas_and_outbox(package, tmp_path, backend):
    rows = [{"merchant_id": MERCHANT, "payment_id": key} for key in ("first", "second")]
    package.write("payments", rows)
    package.manifest()
    initial = package.ingest("original").snapshots[MERCHANT]
    retry = package.ingest("new-receipt").snapshots[MERCHANT]
    package.write("payments", rows[::-1], newline="\r\n")
    package.manifest()
    rewritten = package.ingest("provenance").snapshots[MERCHANT]
    package.write("payments", [{**rows[0], "amount_vnd": "200"}, rows[1]])
    package.manifest()
    changed = package.ingest("business-change").snapshots[MERCHANT]
    assert initial.semantic_digest == retry.semantic_digest == rewritten.semantic_digest != changed.semantic_digest
    assert initial.snapshot_digest == retry.snapshot_digest != rewritten.snapshot_digest
    assert rewritten.snapshot_digest != changed.snapshot_digest

    schema = Path(__file__).resolve().parents[3] / "src" / "database" / "schema.sql"
    db_path = tmp_path / "test.sqlite"
    with closing(sqlite3.connect(db_path)) as writer, closing(sqlite3.connect(db_path)) as reader:
        if backend == "memory":
            store = InMemorySnapshotStore()

            def events():
                return [entry.event for entry in store.outbox]
        else:
            writer.executescript(schema.read_text(encoding="utf-8"))
            store = SqliteSnapshotStore(writer)

            def events():
                return [row[0] for row in reader.execute("SELECT event FROM outbox")]

        assert store.head(MERCHANT) is None and events() == []
        first = store.commit(initial, None, ("original",))
        assert first.created and first.snapshot_version == 1
        assert [event.event for event in first.events] == ["DataSnapshotReady"]
        assert events() == ["DataSnapshotReady"]
        repeat = store.commit(retry, None, ("new-receipt",))
        assert not repeat.created and repeat.snapshot_version == 1 and not repeat.events
        provenance = store.commit(rewritten, 1)
        assert provenance.created and provenance.snapshot_version == 2 and not provenance.events
        with pytest.raises(RevisionConflict):
            store.commit(changed, 1)
        assert store.head(MERCHANT).snapshot_digest == rewritten.snapshot_digest
        assert events() == ["DataSnapshotReady"]
        business = store.commit(changed, 2)
        assert business.created and business.snapshot_version == 3
        assert [event.event for event in business.events] == ["DataSnapshotReady"]
        assert events() == ["DataSnapshotReady", "DataSnapshotReady"]
        assert store.head(MERCHANT).snapshot_digest == changed.snapshot_digest
