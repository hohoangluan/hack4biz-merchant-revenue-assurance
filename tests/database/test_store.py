"""The embedded store on a temporary SQLite file."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pytest

from backend.shared_state.errors import VersionConflict
from database.store import Store


@pytest.fixture()
def db(tmp_path):
    store = Store(tmp_path / "finora.sqlite")
    yield store
    store.close()


def test_health_and_missing_records(db):
    assert db.health() == {"status": "ok"}
    assert db.get_snapshot("MCH-001") is db.get_release("REL-0") is db.get_view("MCH-404") is None


def test_snapshot_versions_only_when_digest_changes(db):
    snap = {"snapshot_digest": "d1", "semantic_digest": "s1", "payload": {"rows": [1]}}
    assert db.put_snapshot("MCH-001", snap) == {"merchant_id": "MCH-001", "snapshot_version": 1, "created": True}
    assert db.put_snapshot("MCH-001", snap)["created"] is False
    second = db.put_snapshot("MCH-001", {**snap, "snapshot_digest": "d2"})
    assert (second["snapshot_version"], second["created"]) == (2, True)
    head = db.get_snapshot("MCH-001")
    assert head["snapshot_digest"] == "d2" and head["base_version"] == 1 and head["payload"] == {"rows": [1]}
    assert db.get_snapshot("MCH-001", version=1)["snapshot_digest"] == "d1"
    with pytest.raises(KeyError):
        db.put_snapshot("MCH-001", {"snapshot_digest": "x"})


def test_release_is_idempotent_and_immutable(db):
    rel = {"merchant_id": "MCH-001", "run_mode": "current", "may_activate": True, "as_of": "2026-12-02",
           "snapshot_digest": "d1", "payload": {"findings": [], "by_day": {2: "b", 10: "a"}}}
    assert db.put_release("REL-1", rel)["created"] is True
    assert db.put_release("REL-1", {**rel, "payload": {"findings": (), "by_day": {"10": "a", "2": "b"}}})["created"] is False
    with pytest.raises(VersionConflict):
        db.put_release("REL-1", {**rel, "payload": {"findings": [1]}})
    got = db.get_release("REL-1")
    assert got["payload"] == {"findings": [], "by_day": {"2": "b", "10": "a"}} and got["may_activate"] is True


def test_latest_view_follows_active_release(db):
    base = {"snapshot_digest": "d1", "engine_version": "e1"}
    db.put_view("MCH-002", {**base, "release_id": "REL-a", "payload": {"n": 1}})
    db.put_view("MCH-001", {**base, "release_id": "REL-b", "payload": {"n": 2}})
    db.put_view("MCH-002", {**base, "release_id": "REL-c", "payload": {"n": 3}})
    assert db.get_view("MCH-002")["payload"] == {"n": 3}
    assert [(v["merchant_id"], v["release_id"]) for v in db.list_views()] == [("MCH-001", "REL-b"), ("MCH-002", "REL-c")]


def test_account_memberships_are_replaced_and_validated(db):
    assert db.get_account("ACC-1") is None
    body = {"name": "A", "email": "a@merchant.example",
            "merchants": [{"merchant_id": "MCH-002", "access": "owner"}, {"merchant_id": "MCH-001", "access": "manager"}]}
    db.put_account("ACC-1", body)
    assert db.get_account("ACC-1") == {"account_id": "ACC-1", **body}
    db.put_account("ACC-1", {**body, "merchants": body["merchants"][:1]})
    assert db.get_account("ACC-1")["merchants"] == body["merchants"][:1]
    for members in ([{"merchant_id": "MCH-001", "access": "admin"}], [body["merchants"][0]] * 2, "MCH-001"):
        with pytest.raises(ValueError):
            db.put_account("ACC-1", {**body, "merchants": members})
    assert db.get_account("ACC-1")["merchants"] == body["merchants"][:1]


def test_contact_override_round_trip(db):
    assert db.get_contact("MCH-001") is None
    body = {"contact_email": "x@y.vn", "address": "Số 1, Hà Nội"}
    db.put_contact("MCH-001", body)
    got = db.get_contact("MCH-001")
    assert {k: got[k] for k in body} == body and got["merchant_id"] == "MCH-001" and got["updated_at"]


def test_stored_records_do_not_share_objects_with_the_caller(db):
    detail = {"rows": [1]}
    record = db.append_audit(dict(merchant_id="MCH-001", actor="a", action="x", subject_ref="s", detail=detail))
    detail["rows"].append(2)
    assert record["detail"] == {"rows": [1]} == db.list_audit("MCH-001")[0]["detail"]


def test_concurrent_reads_never_return_partial_rows(db):
    """All request threads share one SQLite connection, so reads must not interleave on it."""
    members = [{"merchant_id": f"MCH-{i:03d}", "access": "owner"} for i in range(40)]
    db.put_account("ACC-1", {"name": "A", "email": "a@merchant.example", "merchants": members})
    with ThreadPoolExecutor(16) as pool:
        sizes = set(pool.map(lambda _: len((db.get_account("ACC-1") or {}).get("merchants", ())), range(4000)))
    assert sizes == {40}
