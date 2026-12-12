"""Backend service: HTTP JSON API for the frontend. Reads and writes state only through the database service.

Run:  python -B -m backend.api.server
Env:  FINORA_API_PORT=8000  FINORA_DB_URL=http://127.0.0.1:8100  FINORA_DATASET=<package dir>
      FINORA_AS_OF=2026-12-02T23:59:59+07:00  FINORA_REFRESH=1 (recompute on start even if views are current)
      FINORA_FEATURED=<comma-separated merchant ids listed first in the picker>
"""
from __future__ import annotations

import json
import os
import re
import sys
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from backend.cli import DEFAULT_AS_OF
from backend.presentation.view_model import SCHEMA, merchant_order

from .db_client import DatabaseClient, DatabaseUnavailable
from .pipeline import DEFAULT_DATASET, ENGINE_VERSION, release_body, run_pipeline, snapshot_body, view_body

ORDER_FIELDS = ("id", "date", "time", "summary", "method", "payable", "moneyState", "booksState", "primaryCode",
                "received", "caseId")
MAX_PAGE_SIZE = 200


class HttpError(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status


class FinoraApi:
    """Application service behind the HTTP handler; usable in-process by tests."""

    def __init__(self, db: DatabaseClient, dataset: str | Path = DEFAULT_DATASET, as_of: str = DEFAULT_AS_OF,
                 featured: tuple[str, ...] = ()) -> None:
        self.db = db
        self.featured = tuple(featured)
        self.dataset = Path(dataset)
        self.as_of = datetime.fromisoformat(as_of)
        self._lock = threading.Lock()
        self._index: dict[str, dict] = {}
        self.last_run: dict = {}

    # ------------------------------------------------------------------------------------------- lifecycle
    def sync(self, force: bool = False) -> dict:
        """Use the views in the database when they are current for this engine, otherwise recompute them."""
        with self._lock:
            views = self.db.list_views()
            current = views and all(v["engine_version"] == ENGINE_VERSION for v in views)
            if force or not current:
                return self._refresh_locked()
            self._index = {}
            for v in views:
                payload = self.db.get_view(v["merchant_id"])["payload"]
                self._index[v["merchant_id"]] = self._entry(payload)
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
        for r in run.results:
            created += bool(self.db.put_snapshot(r.merchant_id, snapshot_body(r.snapshot))["created"])
            self.db.put_release(r.release.release_id, release_body(r.release))
            self.db.put_view(r.merchant_id, view_body(r))
            index[r.merchant_id] = self._entry(r.view)
        self._index = index
        self.last_run = {"mode": "computed", "merchants": len(index), "new_snapshots": created,
                         "integrity_failures": sorted(run.failures)}
        return self.last_run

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
        got = self.db.get_view(mid)
        if got is None:
            raise HttpError(404, f"no view stored for {mid}")
        return got["payload"]

    def view(self, mid: str) -> dict:
        """Frontend bundle (schema finora-ui/2) holding one merchant; orders are served by ``orders``."""
        v = self._view(mid)
        store = {k: val for k, val in v["store"].items() if k != "orders"}
        store["orderCount"] = len(v["store"].get("orders", ()))
        return {"schema": SCHEMA, "as_of": v["as_of"], "engine_version": v["engine_version"],
                "source": "backend API · database view", "merchants": merchant_order(self._index, self.featured),
                "directory": self.merchants()["merchants"], "releases": {mid: v["release_id"]},
                "stores": {mid: store}, "cases": v["cases"], "flows": v["flows"], "bills": v["bills"]}

    def orders(self, mid: str, q: str = "", state: str = "", page: int = 1, size: int = 20) -> dict:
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
        return {"merchant_id": mid, "total": len(rows), "page": page, "pages": pages, "size": size,
                "rows": rows[(page - 1) * size: page * size]}


def _int(q: dict, name: str, default: int) -> int:
    try:
        return int(q.get(name, [default])[0])
    except ValueError as exc:
        raise HttpError(400, f"{name} must be an integer") from exc


def make_handler(api: FinoraApi, quiet: bool = False):
    mid = r"(MCH-[A-Za-z0-9_-]+)"
    routes = [
        ("GET", r"/api/health", lambda m, q: api.health()),
        ("GET", r"/api/merchants", lambda m, q: api.merchants()),
        ("GET", rf"/api/merchants/{mid}/view", lambda m, q: api.view(m[0])),
        ("GET", rf"/api/merchants/{mid}/orders", lambda m, q: api.orders(
            m[0], q.get("q", [""])[0], q.get("state", [""])[0], _int(q, "page", 1), _int(q, "size", 20))),
        ("POST", r"/api/refresh", lambda m, q: api.refresh()),
    ]
    routes = [(verb, re.compile(p + "$"), fn) for verb, p, fn in routes]

    class Handler(BaseHTTPRequestHandler):
        server_version = "FinoraAPI/1"

        def log_message(self, fmt, *args):  # noqa: N802 - stdlib name
            if not quiet:
                sys.stderr.write("[backend] " + fmt % args + "\n")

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

        def _dispatch(self, method: str) -> None:
            url = urlsplit(self.path)
            try:
                known = False
                for verb, pattern, fn in routes:
                    m = pattern.match(url.path)
                    if m:
                        known = True
                        if verb == method:
                            return self._send(200, fn(m.groups(), parse_qs(url.query)))
                raise HttpError(405 if known else 404, "method not allowed" if known else "not found")
            except HttpError as exc:
                self._send(exc.status, {"error": str(exc)})
            except DatabaseUnavailable as exc:
                self._send(503, {"error": "database unavailable", "detail": str(exc)})
            except Exception as exc:  # pragma: no cover - last-resort guard, keeps the service up
                self._send(500, {"error": f"{type(exc).__name__}: {exc}"})

        def do_GET(self):  # noqa: N802
            self._dispatch("GET")

        def do_POST(self):  # noqa: N802
            self._dispatch("POST")

    return Handler


def serve(api: FinoraApi, port: int, host: str = "127.0.0.1", quiet: bool = False) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(api, quiet))


def main() -> None:
    api = FinoraApi(DatabaseClient(os.environ.get("FINORA_DB_URL", "http://127.0.0.1:8100")),
                    os.environ.get("FINORA_DATASET", str(DEFAULT_DATASET)), os.environ.get("FINORA_AS_OF", DEFAULT_AS_OF),
                    tuple(m for m in os.environ.get("FINORA_FEATURED", "").split(",") if m))
    try:   # sync before binding the port, so "listening" means ready to answer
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
