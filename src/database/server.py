"""Database service: HTTP JSON API over the SQLite store. Only the backend calls it.

Run:  python -B -m database.server        (env FINORA_DB_PORT=8100, FINORA_DB_PATH=var/finora.sqlite)
"""
from __future__ import annotations

import json
import hmac
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from .store import Conflict, Store

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "var" / "finora.sqlite"
MAX_BODY = 64 * 1024 * 1024
ID = r"([A-Za-z0-9_.:-]+)"


class HttpError(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status


def _routes(store: Store):
    def need(body: dict, *fields: str) -> dict:
        missing = [f for f in fields if f not in body]
        if missing:
            raise HttpError(400, f"missing fields: {', '.join(missing)}")
        return body

    def found(value):
        if value is None:
            raise HttpError(404, "not found")
        return value

    def account(body: dict) -> dict:
        need(body, "name", "email", "merchants")
        members = body["merchants"]
        if not isinstance(members, list) or not all(
                isinstance(m, dict) and isinstance(m.get("merchant_id"), str)
                and m.get("access") in ("owner", "manager", "accountant") for m in members):
            raise HttpError(400, "merchants must be a list of {merchant_id, access: owner|manager|accountant}")
        if len({m["merchant_id"] for m in members}) != len(members):
            raise HttpError(400, "duplicate merchant_id")
        return body

    def param(query: dict, name: str, default: str | None = None) -> str | None:
        return query.get(name, [default])[0]

    def required(query: dict, name: str) -> str:
        value = param(query, name)
        if not value:
            raise HttpError(400, f'{name} is required')
        return value

    def artifacts(query: dict) -> dict:
        scope = tuple(required(query, key) for key in ('merchant_id', 'zone', 'kind'))
        key = param(query, 'key')
        return {'artifacts': store.artifact_history(*scope, key) if key is not None else
                store.list_artifacts(*scope, param(query, 'prefix', ''))}

    artifact = r'/artifacts/([^/]+)/([^/]+)/([^/]+)/([^/]+)'
    return [
        ('PUT', artifact, lambda m, q, b: store.put_artifact(*m, need(b, 'author', 'payload'))),
        ('GET', artifact, lambda m, q, b: found(store.get_artifact(
            *m, int(required(q, 'version')) if 'version' in q else None))),
        ('GET', r'/artifacts', lambda m, q, b: artifacts(q)),
        ('POST', r'/audit', lambda m, q, b: store.append_audit(
            need(b, 'merchant_id', 'actor', 'action', 'subject_ref', 'detail'))),
        ('GET', rf'/audit/{ID}', lambda m, q, b: {'audit': store.list_audit(m[0], param(q, 'subject_ref'))}),
        ('POST', r'/outbox', lambda m, q, b: store.append_outbox(
            need(b, 'merchant_id', 'event', 'subject_refs', 'attributes'))),
        ('GET', r'/outbox', lambda m, q, b: {'events': store.list_outbox(
            required(q, 'merchant_id'), param(q, 'event'))}),
        ("GET", r"/health", lambda m, q, b: {"status": "ok", "service": "database"}),
        ("GET", rf"/active/{ID}", lambda m, q, b: found(store.active_release(m[0]))),
        ("POST", rf"/publications/{ID}", lambda m, q, b: store.publish(
            m[0], need(b, "expected", "snapshot", "release", "view"))),
        ("GET", rf"/snapshots/{ID}", lambda m, q, b: found(store.get_snapshot(
            m[0], q.get("payload") == ["1"], int(required(q, 'version')) if 'version' in q else None))),
        ("PUT", rf"/snapshots/{ID}", lambda m, q, b: store.put_snapshot(
            m[0], *(need(b, "snapshot_digest", "semantic_digest", "payload")[k]
                    for k in ("snapshot_digest", "semantic_digest", "payload")))),
        ("GET", rf"/releases/{ID}", lambda m, q, b: found(store.get_release(m[0]))),
        ("PUT", rf"/releases/{ID}", lambda m, q, b: store.put_release(
            m[0], need(b, "merchant_id", "run_mode", "may_activate", "as_of", "snapshot_digest", "payload"))),
        ("GET", rf"/accounts/{ID}", lambda m, q, b: found(store.get_account(m[0]))),
        ("PUT", rf"/accounts/{ID}", lambda m, q, b: store.put_account(m[0], account(b))),
        ('GET', rf'/accounts/{ID}/store-access', lambda m, q, b: store.store_access(m[0], q.get('accountant', []))),
        ('POST', rf'/accounts/{ID}/store-access', lambda m, q, b: store.store_access(m[0], q.get('accountant', []), b)),
        ("GET", rf"/contacts/{ID}", lambda m, q, b: found(store.get_contact(m[0]))),
        ("PUT", rf"/contacts/{ID}", lambda m, q, b: store.put_contact(m[0], need(b, "contact_email", "address"))),
        ("GET", r"/views", lambda m, q, b: {"views": store.list_views()}),
        ("GET", rf"/views/{ID}", lambda m, q, b: found(store.get_view(m[0]))),
        ("PUT", rf"/views/{ID}", lambda m, q, b: store.put_view(
            m[0], need(b, "release_id", "snapshot_digest", "engine_version", "payload"))),
    ]


def make_handler(store: Store, quiet: bool = False, *, token: str | None = None):
    token = token or os.environ.get('FINORA_DB_TOKEN')
    if not token:
        raise ValueError('FINORA_DB_TOKEN is required for the database service')
    routes = [(method, re.compile(pattern + "$"), fn) for method, pattern, fn in _routes(store)]

    class Handler(BaseHTTPRequestHandler):
        server_version = "FinoraDB/1"

        def log_message(self, fmt, *args):  # noqa: N802 - stdlib name
            if not quiet:
                method = self.command if self.command in {'GET', 'POST', 'PUT', 'DELETE', 'PATCH'} else 'OTHER'
                status = args[1] if len(args) == 3 and str(args[1]).isdigit() else '-'
                sys.stderr.write(f"[database] {method} {status}\n")

        def _send(self, status: int, body: dict) -> None:
            data = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
                pass   # client went away; nothing to answer

        def _dispatch(self, method: str) -> None:
            url = urlsplit(self.path)
            try:
                supplied = self.headers.get('Authorization', '')
                if not hmac.compare_digest(supplied.encode(), f'Bearer {token}'.encode()):
                    raise HttpError(401, 'internal service authentication required')
                body = {}
                if method in ('PUT', 'POST'):
                    size = int(self.headers.get("Content-Length") or 0)
                    if size < 0:
                        raise HttpError(400, 'invalid Content-Length')
                    if size > MAX_BODY:
                        raise HttpError(413, "body too large")
                    try:
                        body = json.loads(self.rfile.read(size) or b"{}")
                    except json.JSONDecodeError as exc:
                        raise HttpError(400, f"invalid JSON: {exc.msg}") from exc
                    if not isinstance(body, dict):
                        raise HttpError(400, "body must be a JSON object")
                matched_path = False
                for verb, pattern, fn in routes:
                    m = pattern.match(url.path)
                    if not m:
                        continue
                    matched_path = True
                    if verb == method:
                        parts = tuple(map(unquote, m.groups()))
                        if verb in ('PUT', 'POST') and url.path.startswith(('/artifacts/', '/publications/')):
                            if self.headers.get('X-Finora-Merchant') != parts[0]:
                                raise HttpError(403, 'artifact outside request merchant scope')
                        if verb == 'POST' and url.path.startswith('/accounts/') and url.path.endswith('/store-access'):
                            if self.headers.get('X-Finora-Merchant') != body.get('store_id'):
                                raise HttpError(403, 'assignment outside request merchant scope')
                        return self._send(200, fn(parts, parse_qs(url.query), body))
                raise HttpError(405 if matched_path else 404, "method not allowed" if matched_path else "not found")
            except HttpError as exc:
                self._send(exc.status, {"error": str(exc)})
            except Conflict as exc:
                self._send(409, {"error": str(exc)})
            except PermissionError:
                self._send(403, {'error': 'artifact write is not authorized'})
            except (ValueError, TypeError, KeyError):
                self._send(400, {'error': 'invalid request data'})
            except Exception:  # pragma: no cover - last-resort guard, keeps the service up
                self._send(500, {"error": "internal database error"})

        def do_GET(self):  # noqa: N802
            self._dispatch("GET")

        def do_PUT(self):  # noqa: N802
            self._dispatch("PUT")

        def do_POST(self):
            self._dispatch('POST')

    return Handler


def serve(port: int, path: str | Path, host: str = "127.0.0.1", quiet: bool = False, *,
          token: str | None = None) -> ThreadingHTTPServer:
    if host != '127.0.0.1':
        raise ValueError('the database service must bind to 127.0.0.1')
    token = token or os.environ.get('FINORA_DB_TOKEN')
    if not token:
        raise ValueError('FINORA_DB_TOKEN is required for the database service')
    store = Store(path)
    httpd = ThreadingHTTPServer((host, port), make_handler(store, quiet, token=token))
    httpd.store = store
    return httpd


def main() -> None:
    port = int(os.environ.get("FINORA_DB_PORT", "8100"))
    path = os.environ.get("FINORA_DB_PATH", str(DEFAULT_PATH))
    httpd = serve(port, path)
    print(f"[database] listening on http://127.0.0.1:{httpd.server_address[1]} ({path})", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
        httpd.store.close()


if __name__ == "__main__":
    main()
