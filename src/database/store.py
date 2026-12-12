"""SQLite access for the database service. Payloads are opaque JSON: this tier stores, versions and serves them."""
from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Conflict(Exception):
    """A write disagrees with what is already stored under the same identity."""


class Store:
    def __init__(self, path: str | Path) -> None:
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(path), check_same_thread=False, isolation_level=None)
        if str(path) != ":memory:":
            self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        self._lock = threading.Lock()

    def close(self) -> None:
        self._conn.close()

    def _tx(self, fn):
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                out = fn(self._conn)
                self._conn.execute("COMMIT")
                return out
            except BaseException:
                self._conn.execute("ROLLBACK")
                raise

    def _rows(self, sql: str, args: tuple = ()) -> list:
        # Request threads share one connection and its statement cache: an unlocked read can be reset mid-fetch.
        with self._lock:
            return self._conn.execute(sql, args).fetchall()

    def _row(self, sql: str, args: tuple = ()):
        rows = self._rows(sql, args)
        return rows[0] if rows else None

    # ---------------------------------------------------------------------------------------------- snapshots
    def put_snapshot(self, mid: str, snapshot_digest: str, semantic_digest: str, payload) -> dict:
        def run(c):
            head = c.execute("SELECT snapshot_version, snapshot_digest FROM source_snapshots WHERE merchant_id=? "
                             "ORDER BY snapshot_version DESC LIMIT 1", (mid,)).fetchone()
            if head and head[1] == snapshot_digest:
                return {"merchant_id": mid, "snapshot_version": head[0], "created": False}
            version = (head[0] if head else 0) + 1
            c.execute("INSERT INTO source_snapshots (merchant_id, snapshot_version, snapshot_digest, semantic_digest, "
                      "base_version, payload_json, created_at) VALUES (?,?,?,?,?,?,?)",
                      (mid, version, snapshot_digest, semantic_digest, head[0] if head else None,
                       json.dumps(payload, ensure_ascii=False, separators=(",", ":")), _now()))
            return {"merchant_id": mid, "snapshot_version": version, "created": True}
        return self._tx(run)

    def get_snapshot(self, mid: str, with_payload: bool = False) -> dict | None:
        row = self._row(
            "SELECT snapshot_version, snapshot_digest, semantic_digest, base_version, created_at, payload_json "
            "FROM source_snapshots WHERE merchant_id=? ORDER BY snapshot_version DESC LIMIT 1", (mid,))
        if row is None:
            return None
        out = {"merchant_id": mid, "snapshot_version": row[0], "snapshot_digest": row[1], "semantic_digest": row[2],
               "base_version": row[3], "created_at": row[4]}
        if with_payload:
            out["payload"] = json.loads(row[5])
        return out

    # ----------------------------------------------------------------------------------------------- releases
    def put_release(self, release_id: str, body: dict) -> dict:
        payload = json.dumps(body["payload"], ensure_ascii=False, separators=(",", ":"), sort_keys=True)

        def run(c):
            row = c.execute("SELECT payload_json FROM financial_releases WHERE release_id=?", (release_id,)).fetchone()
            if row is not None:
                if row[0] != payload:
                    raise Conflict(f"release {release_id} already stored with different content")
                return {"release_id": release_id, "created": False}
            c.execute("INSERT INTO financial_releases (release_id, merchant_id, run_mode, may_activate, as_of, "
                      "snapshot_digest, payload_json) VALUES (?,?,?,?,?,?,?)",
                      (release_id, body["merchant_id"], body["run_mode"], int(bool(body["may_activate"])),
                       body["as_of"], body["snapshot_digest"], payload))
            return {"release_id": release_id, "created": True}
        return self._tx(run)

    def get_release(self, release_id: str) -> dict | None:
        row = self._row("SELECT merchant_id, run_mode, may_activate, as_of, snapshot_digest, payload_json "
                        "FROM financial_releases WHERE release_id=?", (release_id,))
        if row is None:
            return None
        return {"release_id": release_id, "merchant_id": row[0], "run_mode": row[1], "may_activate": bool(row[2]),
                "as_of": row[3], "snapshot_digest": row[4], "payload": json.loads(row[5])}

    # ---------------------------------------------------------------------------------------------- accounts
    def put_account(self, account_id: str, body: dict) -> dict:
        def run(c):
            c.execute("INSERT INTO accounts (account_id, name, email) VALUES (?,?,?) "
                      "ON CONFLICT (account_id) DO UPDATE SET name=excluded.name, email=excluded.email",
                      (account_id, body["name"], body["email"]))
            c.execute("DELETE FROM account_merchants WHERE account_id=?", (account_id,))
            c.executemany("INSERT INTO account_merchants (account_id, merchant_id, access, position) VALUES (?,?,?,?)",
                          [(account_id, m["merchant_id"], m["access"], i) for i, m in enumerate(body["merchants"])])
            return {"account_id": account_id}
        return self._tx(run)

    def get_account(self, account_id: str) -> dict | None:
        row = self._row("SELECT name, email FROM accounts WHERE account_id=?", (account_id,))
        if row is None:
            return None
        members = self._rows("SELECT merchant_id, access FROM account_merchants WHERE account_id=? "
                             "ORDER BY position", (account_id,))
        return {"account_id": account_id, "name": row[0], "email": row[1],
                "merchants": [{"merchant_id": m, "access": a} for m, a in members]}

    # ---------------------------------------------------------------------------------------------- contacts
    def put_contact(self, mid: str, body: dict) -> dict:
        def run(c):
            c.execute("INSERT INTO merchant_contacts (merchant_id, contact_email, address, updated_at) VALUES (?,?,?,?) "
                      "ON CONFLICT (merchant_id) DO UPDATE SET contact_email=excluded.contact_email, "
                      "address=excluded.address, updated_at=excluded.updated_at",
                      (mid, body["contact_email"], body["address"], _now()))
            return {"merchant_id": mid}
        return self._tx(run)

    def get_contact(self, mid: str) -> dict | None:
        row = self._row("SELECT contact_email, address, updated_at FROM merchant_contacts WHERE merchant_id=?", (mid,))
        if row is None:
            return None
        return {"merchant_id": mid, "contact_email": row[0], "address": row[1], "updated_at": row[2]}

    # ------------------------------------------------------------------------------------------------- views
    def put_view(self, mid: str, body: dict) -> dict:
        payload = json.dumps(body["payload"], ensure_ascii=False, separators=(",", ":"))

        def run(c):
            created = c.execute(
                "INSERT INTO ui_views (merchant_id, release_id, snapshot_digest, engine_version, payload_json, created_at) "
                "VALUES (?,?,?,?,?,?) ON CONFLICT (merchant_id, release_id) DO UPDATE SET payload_json=excluded.payload_json",
                (mid, body["release_id"], body["snapshot_digest"], body["engine_version"], payload, _now())).rowcount
            rev = c.execute("SELECT revision FROM active_release WHERE merchant_id=?", (mid,)).fetchone()
            c.execute("INSERT INTO active_release (merchant_id, release_id, revision) VALUES (?,?,?) "
                      "ON CONFLICT (merchant_id) DO UPDATE SET release_id=excluded.release_id, revision=excluded.revision",
                      (mid, body["release_id"], (rev[0] if rev else 0) + 1))
            return {"merchant_id": mid, "release_id": body["release_id"], "created": bool(created)}
        return self._tx(run)

    def get_view(self, mid: str) -> dict | None:
        row = self._row(
            "SELECT v.release_id, v.snapshot_digest, v.engine_version, v.created_at, v.payload_json FROM ui_views v "
            "JOIN active_release a ON a.merchant_id=v.merchant_id AND a.release_id=v.release_id WHERE v.merchant_id=?",
            (mid,))
        if row is None:
            return None
        return {"merchant_id": mid, "release_id": row[0], "snapshot_digest": row[1], "engine_version": row[2],
                "created_at": row[3], "payload": json.loads(row[4])}

    def list_views(self) -> list[dict]:
        rows = self._rows(
            "SELECT v.merchant_id, v.release_id, v.snapshot_digest, v.engine_version, v.created_at FROM ui_views v "
            "JOIN active_release a ON a.merchant_id=v.merchant_id AND a.release_id=v.release_id ORDER BY v.merchant_id")
        return [{"merchant_id": r[0], "release_id": r[1], "snapshot_digest": r[2], "engine_version": r[3],
                 "created_at": r[4]} for r in rows]
