"""Database service over real HTTP on an ephemeral port with a temporary SQLite file."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

import pytest

from database.server import serve


@pytest.fixture()
def db(tmp_path):
    httpd = serve(0, tmp_path / "finora.sqlite", quiet=True)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()
    httpd.server_close()
    httpd.store.close()


def call(base, method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(base + path, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def test_health_and_unknown_routes(db):
    assert call(db, "GET", "/health") == (200, {"status": "ok", "service": "database"})
    assert call(db, "GET", "/nope")[0] == 404
    assert call(db, "PUT", "/health", {})[0] == 405
    assert call(db, "GET", "/snapshots/MCH-001")[0] == 404


def test_snapshot_versions_only_when_digest_changes(db):
    snap = {"snapshot_digest": "d1", "semantic_digest": "s1", "payload": {"rows": [1]}}
    assert call(db, "PUT", "/snapshots/MCH-001", snap)[1] == {"merchant_id": "MCH-001", "snapshot_version": 1, "created": True}
    assert call(db, "PUT", "/snapshots/MCH-001", snap)[1]["created"] is False
    status, v2 = call(db, "PUT", "/snapshots/MCH-001", {**snap, "snapshot_digest": "d2"})
    assert (status, v2["snapshot_version"], v2["created"]) == (200, 2, True)
    status, head = call(db, "GET", "/snapshots/MCH-001")
    assert head["snapshot_digest"] == "d2" and head["base_version"] == 1 and "payload" not in head
    assert call(db, "GET", "/snapshots/MCH-001?payload=1")[1]["payload"] == {"rows": [1]}
    assert call(db, "PUT", "/snapshots/MCH-001", {"snapshot_digest": "x"})[0] == 400


def test_release_is_idempotent_and_immutable(db):
    rel = {"merchant_id": "MCH-001", "run_mode": "current", "may_activate": True, "as_of": "2026-12-02",
           "snapshot_digest": "d1", "payload": {"findings": []}}
    assert call(db, "PUT", "/releases/REL-1", rel)[1]["created"] is True
    assert call(db, "PUT", "/releases/REL-1", rel)[1]["created"] is False
    assert call(db, "PUT", "/releases/REL-1", {**rel, "payload": {"findings": [1]}})[0] == 409
    status, got = call(db, "GET", "/releases/REL-1")
    assert status == 200 and got["payload"] == {"findings": []} and got["may_activate"] is True


def test_latest_view_follows_active_release(db):
    base = {"snapshot_digest": "d1", "engine_version": "e1"}
    call(db, "PUT", "/views/MCH-002", {**base, "release_id": "REL-a", "payload": {"n": 1}})
    call(db, "PUT", "/views/MCH-001", {**base, "release_id": "REL-b", "payload": {"n": 2}})
    call(db, "PUT", "/views/MCH-002", {**base, "release_id": "REL-c", "payload": {"n": 3}})
    assert call(db, "GET", "/views/MCH-002")[1]["payload"] == {"n": 3}
    views = call(db, "GET", "/views")[1]["views"]
    assert [(v["merchant_id"], v["release_id"]) for v in views] == [("MCH-001", "REL-b"), ("MCH-002", "REL-c")]
    assert call(db, "GET", "/views/MCH-404")[0] == 404
