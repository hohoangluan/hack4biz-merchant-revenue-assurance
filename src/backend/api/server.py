"""Backend service: HTTP JSON API for the frontend. Reads and writes state only through the database service.

Run:  python -B -m backend.api.server
Env:  FINORA_API_PORT=8000  FINORA_DB_URL=http://127.0.0.1:8100  FINORA_DATASET=<package dir>
      FINORA_AS_OF=2026-12-02T23:59:59+07:00  FINORA_REFRESH=1 (recompute on start even if views are current)
      FINORA_FEATURED=<comma-separated merchant ids listed first in the picker>
      FINORA_ACCOUNT_STORES=<id:owner,id:manager,…> stores of the demo account (seeded once)
"""
from __future__ import annotations

import json
import os
import sys
import threading
import traceback
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from backend.cli import DEFAULT_AS_OF
from backend.governance.authz import require
from backend.governance.identity import PRINCIPAL_HEADER, Principal, resolve_principal
from backend.presentation.view_model import SCHEMA, merchant_order
from backend.orchestrator.service import Orchestrator
from backend.financial_intelligence.context import EvaluationContext
from backend.policy_catalog import build_policy

from .account import ACCOUNT_ID, DEMO_PROFILES, DEMO_STORES, clean_contact, parse_stores
from .db_client import DatabaseClient, DatabaseUnavailable, VersionConflict
from .pipeline import (DEFAULT_DATASET, ENGINE_VERSION, committed_snapshot, evaluate_snapshot, release_body,
                       run_pipeline, snapshot_body, view_body)
from .routes import HttpError, load_routes

ORDER_FIELDS = ("id", "date", "time", "summary", "method", "payable", "moneyState", "booksState", "primaryCode",
                "received", "caseId")
MAX_PAGE_SIZE = 200
MAX_BODY = 64 * 1024


class FinoraApi:
    """Application service behind the HTTP handler; usable in-process by tests."""

    def __init__(self, db: DatabaseClient, dataset: str | Path = DEFAULT_DATASET, as_of: str = DEFAULT_AS_OF,
                 featured: tuple[str, ...] = (), account_stores: tuple[tuple[str, str], ...] = (), *,
                 llm=None, demo: bool = False) -> None:
        self.db = db
        self.account_stores = tuple(account_stores)
        self.featured = tuple(featured)
        self.dataset = Path(dataset)
        self.as_of = datetime.fromisoformat(as_of)
        self._lock = threading.RLock()
        self._identity_lock = threading.Lock()
        self._identity_seeded = False
        self._index: dict[str, dict] = {}
        self._releases = {}
        self.demo = demo
        self.workflow = Orchestrator(db, self.dataset, llm, demo=demo)
        self.last_run: dict = {}

    # ------------------------------------------------------------------------------------------- lifecycle
    def sync(self, force: bool = False) -> dict:
        """Use the views in the database when they are current for this engine, otherwise recompute them."""
        with self._lock:
            views = self.db.list_views()
            current = views and all(v["engine_version"] == ENGINE_VERSION for v in views)
            if force or not current or (self.demo and not self._releases):
                return self._refresh_locked()
            index = {}
            for v in views:
                payload = self.db.get_view(v["merchant_id"])["payload"]
                if "profile" not in payload["store"]:      # stored before the profile screen existed
                    return self._refresh_locked()
                index[v["merchant_id"]] = self._entry(payload)
            self._releases = {mid: entry for mid, entry in self._releases.items()
                              if mid in index and entry.release.release_id == index[mid]['releaseId']}
            self._index = index
            self.last_run = {"mode": "loaded", "merchants": len(self._index)}
            return self.last_run

    def refresh(self) -> dict:
        with self._lock:
            return self._refresh_locked()

    def _refresh_locked(self) -> dict:
        if not self.dataset.exists():
            raise HttpError(503, f"dataset not found: {self.dataset}")
        run = run_pipeline(self.dataset, self.as_of)
        created = 0
        index = {}
        entries = {}
        for r in run.results:
            created += bool(self.db.put_snapshot(r.merchant_id, snapshot_body(r.snapshot))["created"])
            self.db.put_release(r.release.release_id, release_body(r.release))
            self.db.put_view(r.merchant_id, view_body(r))
            index[r.merchant_id] = self._entry(r.view)
            entries[r.merchant_id] = r
        self._releases = entries
        self._index = index
        if self.demo:
            for mid in sorted(self.principal().roles.keys() & entries.keys()):
                self.workflow.publish(entries[mid])
        self.last_run = {"mode": "computed", "merchants": len(index), "new_snapshots": created,
                         "integrity_failures": sorted(run.failures)}
        return self.last_run

    def binding(self, mid: str):
        self._ready()
        with self._lock:
            entry = self._releases.get(mid)
            if entry is None:
                if mid not in self._index:
                    raise HttpError(404, 'resource_not_found')
                expected = self._index[mid]['releaseId']
                source, committed = self.db.get_snapshot(mid), self.db.get_release(expected)
                if not source or not committed or committed['payload']['input_versions']['snapshot_digest'] != source['snapshot_digest']:
                    raise HttpError(409, 'stale_version')
                snapshot = committed_snapshot(source['payload'])
                cutoff = datetime.fromisoformat(committed['payload']['as_of'])
                entry = evaluate_snapshot(EvaluationContext(snapshot, build_policy(snapshot), cutoff))
                if entry.release.release_id != expected:
                    raise HttpError(409, 'stale_version')
                self._releases[mid] = entry
            return entry.context, entry.release

    @staticmethod
    def _entry(view: dict) -> dict:
        s = view["store"]
        return {"id": view["merchant_id"], "name": s["name"], "location": s["location"], "releaseId": view["release_id"]}

    def _ready(self) -> None:
        if not self._index:
            self.sync()

    # ---------------------------------------------------------------------------------------------- reads
    def health(self) -> dict:
        try:
            db = self.db.health()["status"]
        except DatabaseUnavailable:
            db = "unavailable"
        return {"status": "ok" if db == "ok" else "degraded", "service": "backend", "database": db,
                "engine_version": ENGINE_VERSION, "merchants": len(self._index), "last_run": self.last_run}

    def merchants(self) -> dict:
        self._ready()
        return {"merchants": [self._index[m] for m in merchant_order(self._index, self.featured)]}

    def _view(self, mid: str) -> dict:
        self._ready()
        if mid not in self._index:
            raise HttpError(404, f"unknown merchant {mid}")
        if mid in self._releases:
            return self._releases[mid].view
        got = self.db.get_view(mid)
        if got is None:
            raise HttpError(404, f"no view stored for {mid}")
        return got["payload"]

    def view(self, mid: str, principal: Principal | None = None) -> dict:
        """Frontend bundle (schema finora-ui/2) holding one merchant; orders are served by ``orders``."""
        self._access(mid, principal)
        v = self._view(mid)
        store = {k: val for k, val in v["store"].items() if k not in ("orders", "profile")}
        store["orderCount"] = len(v["store"].get("orders", ()))
        return {"schema": SCHEMA, "as_of": v["as_of"], "engine_version": v["engine_version"],
                "source": "backend API · database view", "merchants": merchant_order(self._index, self.featured),
                "directory": self.account(principal)["stores"], "releases": {mid: v["release_id"]},
                "stores": {mid: store}, "cases": v["cases"], "flows": v["flows"], "bills": v["bills"]}

    # ------------------------------------------------------------------------------------- account and profile
    def seed_identities(self) -> None:
        with self._identity_lock:
            if self._identity_seeded:
                return
            owner = self.db.get_account(ACCOUNT_ID)
            stores = ([(item['merchant_id'], item['access']) for item in owner['merchants']]
                      if owner is not None else self.account_stores or DEMO_STORES)
            for account_id, profile in DEMO_PROFILES.items():
                if (owner if account_id == ACCOUNT_ID else self.db.get_account(account_id)) is None:
                    self.db.put_account(account_id, {**profile, 'merchants': [
                        {'merchant_id': mid, 'access': access if account_id == ACCOUNT_ID else 'accountant'}
                        for mid, access in stores]})
                elif self.demo and not self.account_stores:
                    record = self.db.get_account(account_id)
                    existing = {row['merchant_id']: row['access'] for row in record['merchants']}
                    additions = {mid: role if account_id == ACCOUNT_ID else 'accountant' for mid, role in DEMO_STORES
                                 if mid in self.workflow.cases and mid not in existing}
                    if additions:
                        self.db.put_account(account_id, {**profile, 'merchants': [
                            {'merchant_id': mid, 'access': role} for mid, role in (existing | additions).items()]})
            self._identity_seeded = True

    def principal(self, header: str | None = None) -> Principal:
        self.seed_identities()
        return resolve_principal(self.db, header, ACCOUNT_ID)

    @staticmethod
    def _principal_view(principal: Principal) -> dict:
        role = next((role for role in ('owner', 'accountant', 'manager') if role in principal.roles.values()), None)
        return {**principal.to_dict(), 'role': role}

    def principals(self) -> dict:
        return {'principals': [self._principal_view(self.principal(account_id)) for account_id in DEMO_PROFILES]}

    def account(self, principal: Principal | None = None) -> dict:
        self._ready()
        principal = principal or self.principal()
        record = self.db.get_account(principal.account_id)
        stores = [{**self._index[mid], 'access': role} for mid, role in principal.roles.items() if mid in self._index]
        identity = self._principal_view(principal)
        return {"account": {"id": record["account_id"], "name": record["name"], "email": record["email"]},
                "stores": stores, 'role': identity['role'], 'principal': identity}

    def _access(self, mid: str, principal: Principal | None = None) -> str:
        self._ready()
        if mid not in self._index:
            raise HttpError(404, f"unknown merchant {mid}")
        return require(principal or self.principal(), mid, 'read')

    def profile(self, mid: str, principal: Principal | None = None) -> dict:
        access = self._access(mid, principal)
        profile = dict(self._view(mid)["store"]["profile"])
        contact = self.db.get_contact(mid)
        if contact:
            profile.update(contactEmail=contact["contact_email"], address=contact["address"])
        return {"merchant_id": mid, "access": access, "profile": profile,
                "contactUpdatedAt": contact["updated_at"] if contact else None}

    def update_contact(self, mid: str, body: dict, principal: Principal | None = None) -> dict:
        principal = principal or self.principal()
        self._access(mid, principal)
        require(principal, mid, 'set_context')
        try:
            contact = clean_contact(body)
        except ValueError as exc:
            raise HttpError(400, str(exc)) from exc
        self.db.put_contact(mid, {"contact_email": contact["contactEmail"], "address": contact["address"]})
        return self.profile(mid, principal)

    def orders(self, mid: str, q: str = "", state: str = "", page: int = 1, size: int = 20, *,
               principal: Principal | None = None) -> dict:
        self._access(mid, principal)
        rows = [dict(zip(ORDER_FIELDS, r)) for r in self._view(mid)["store"].get("orders", ())]
        needle = q.strip().casefold()
        if needle:
            rows = [r for r in rows if needle in f"{r['id']} {r['summary']} {r['method']} {r['primaryCode']}".casefold()]
        if state == "case":
            rows = [r for r in rows if r["caseId"]]
        elif state:
            rows = [r for r in rows if r["moneyState"] == state]
        size = max(1, min(size, MAX_PAGE_SIZE))
        pages = max(1, -(-len(rows) // size))
        page = max(1, min(page, pages))
        shown = rows[(page - 1) * size: page * size]
        forecasts = {row.order_id: row.expected for row in self.binding(mid)[1].orders}
        for row in shown:
            expected = forecasts.get(row['id'])
            row['contractual_net_vnd'] = expected.contractual_net_vnd if expected else None
            payout = expected.expected_payout_date if expected else None
            row['expected_payout_date'] = payout.isoformat() if payout else None
        return {"merchant_id": mid, "total": len(rows), "page": page, "pages": pages, "size": size,
                "rows": shown}


    def refresh_for(self, principal: Principal | None = None) -> dict:
        principal = principal or self.principal()
        if not principal.explicit or principal.account_id != ACCOUNT_ID or 'owner' not in principal.roles.values():
            raise PermissionError('only the demo owner can refresh shared views')
        return self.refresh()


def make_handler(api: FinoraApi, quiet: bool = False):
    routes = load_routes(api)

    class Handler(BaseHTTPRequestHandler):
        server_version = "FinoraAPI/1"

        def log_message(self, fmt, *args):  # noqa: N802 - stdlib name
            if not quiet:
                sys.stderr.write(f'[backend] {self.command} request completed\n')

        def _send(self, status: int, body: dict) -> None:
            data = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
                pass   # client went away; nothing to answer

        def _json_body(self) -> dict:
            try:
                size = int(self.headers.get("Content-Length") or 0)
            except ValueError as exc:
                raise HttpError(400, "invalid Content-Length") from exc
            if not 0 <= size <= MAX_BODY:
                raise HttpError(413, "body too large")
            if not size and self.command != 'PUT':
                return {}
            # JSON only: a cross-origin form cannot send this type without a preflight this server never grants.
            if (self.headers.get("Content-Type") or "").split(";")[0].strip().lower() != "application/json":
                raise HttpError(415, "Content-Type must be application/json")
            raw = self.rfile.read(size)
            try:
                body = json.loads(raw or b"{}")
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                raise HttpError(400, "invalid JSON") from exc
            if not isinstance(body, dict):
                raise HttpError(400, "body must be a JSON object")
            return body

        def _dispatch(self, method: str) -> None:
            url = urlsplit(self.path)
            try:
                known = False
                for verb, pattern, fn in routes:
                    m = pattern.fullmatch(url.path)
                    if m:
                        known = True
                        if verb == method:
                            header = self.headers.get(PRINCIPAL_HEADER)
                            principal = None if url.path == '/api/health' and header is None else api.principal(header)
                            body = self._json_body() if method in ('PUT', 'POST', 'PATCH', 'DELETE') else {}
                            with api._lock:
                                result = fn(tuple(unquote(part) for part in m.groups()), parse_qs(url.query), body, principal)
                            return self._send(200, result)
                raise HttpError(405 if known else 404, "method not allowed" if known else "not found")
            except HttpError as exc:
                code = {400: 'invalid_input', 409: 'stale_version', 503: 'unavailable'}.get(exc.status, str(exc))
                self._send(exc.status, {"error": code})
            except PermissionError as exc:
                self._send(403, {'error': 'forbidden'})
            except VersionConflict as exc:
                self._send(409, {'error': 'stale_version'})
            except DatabaseUnavailable as exc:
                self._send(503, {"error": "unavailable"})
            except Exception as exc:  # pragma: no cover - last-resort guard, keeps the service up
                if not quiet:
                    frame = traceback.extract_tb(exc.__traceback__)[-1]
                    sys.stderr.write(f'[backend] {type(exc).__name__} in {Path(frame.filename).name}:{frame.lineno}\n')
                self._send(500, {"error": "internal_error"})

        def do_GET(self):  # noqa: N802
            self._dispatch("GET")

        def do_PUT(self):  # noqa: N802
            self._dispatch("PUT")

        def do_POST(self):  # noqa: N802
            self._dispatch("POST")

        def do_PATCH(self):
            self._dispatch('PATCH')

        def do_DELETE(self):
            self._dispatch('DELETE')

    return Handler


def serve(api: FinoraApi, port: int, host: str = "127.0.0.1", quiet: bool = False) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(api, quiet))


def main() -> None:
    api = FinoraApi(DatabaseClient(os.environ.get("FINORA_DB_URL", "http://127.0.0.1:8100")),
                    os.environ.get("FINORA_DATASET", str(DEFAULT_DATASET)), os.environ.get("FINORA_AS_OF", DEFAULT_AS_OF),
                    tuple(m for m in os.environ.get("FINORA_FEATURED", "").split(",") if m),
                    account_stores=parse_stores(os.environ.get("FINORA_ACCOUNT_STORES", "")),
                    demo=os.environ.get('FINORA_DEMO') == '1')
    try:   # sync before binding the port, so "listening" means ready to answer
        api.seed_identities()
        print(f"[backend] sync: {api.sync(force=os.environ.get('FINORA_REFRESH') == '1')}", flush=True)
    except (DatabaseUnavailable, HttpError) as exc:
        print(f"[backend] sync deferred: {exc}", flush=True)
    httpd = serve(api, int(os.environ.get("FINORA_API_PORT", "8000")))
    print(f"[backend] listening on http://127.0.0.1:{httpd.server_address[1]}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
