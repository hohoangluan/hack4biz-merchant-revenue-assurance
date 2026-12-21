"""HTTP client for the database service. The backend never opens the SQLite file itself."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from urllib.parse import quote, urlencode


from backend.shared_state.errors import DatabaseUnavailable, VersionConflict


class DatabaseClient:
    def __init__(self, base_url: str, timeout: float = 30.0, *, token: str | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._token = token or os.environ.get('FINORA_DB_TOKEN')

    def _call(self, method: str, path: str, body: dict | None = None, *, merchant: str | None = None):
        data = None if body is None else json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        req = urllib.request.Request(self.base_url + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        if self._token:
            req.add_unredirected_header('Authorization', f'Bearer {self._token}')
        if merchant is not None:
            req.add_unredirected_header('X-Finora-Merchant', merchant)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            if exc.code == 409:
                raise VersionConflict('database version conflict') from exc
            if exc.code == 403 and path.startswith(('/publications/', '/accounts/')):
                raise PermissionError('not authorized for this merchant') from exc
            if exc.code in (401, 403):
                raise DatabaseUnavailable('database authentication failed') from exc
            detail = exc.read().decode("utf-8", "replace")
            if exc.code >= 500:
                raise DatabaseUnavailable(f"{method} {path}: {exc.code} {detail}") from exc
            raise ValueError(f"{method} {path}: {exc.code} {detail}") from exc
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            raise DatabaseUnavailable(f"{method} {path}: {exc}") from exc

    def health(self) -> dict:
        return self._call("GET", "/health")

    def active_release(self, mid: str) -> dict | None:
        return self._call('GET', f'/active/{quote(mid)}')

    def publish(self, mid: str, body: dict) -> dict:
        return self._call('POST', f'/publications/{quote(mid)}', body, merchant=mid)

    def put_snapshot(self, mid: str, body: dict) -> dict:
        return self._call("PUT", f"/snapshots/{quote(mid)}", body)

    def get_snapshot(self, mid: str, version: int | None = None) -> dict | None:
        query = {'payload': 1}
        if version is not None:
            query['version'] = version
        return self._call('GET', f'/snapshots/{quote(mid)}?' + urlencode(query))

    def put_release(self, release_id: str, body: dict) -> dict:
        return self._call("PUT", f"/releases/{quote(release_id)}", body)

    def get_release(self, release_id: str) -> dict | None:
        return self._call("GET", f"/releases/{quote(release_id)}")

    def put_view(self, mid: str, body: dict) -> dict:
        return self._call("PUT", f"/views/{quote(mid)}", body)

    def get_view(self, mid: str) -> dict | None:
        return self._call("GET", f"/views/{quote(mid)}")

    def put_account(self, account_id: str, body: dict) -> dict:
        return self._call("PUT", f"/accounts/{quote(account_id)}", body)

    def get_account(self, account_id: str) -> dict | None:
        return self._call("GET", f"/accounts/{quote(account_id)}")

    def store_access(self, owner_id: str, accountants: tuple[str, ...], change: dict | None = None) -> dict:
        query = urlencode({'accountant': accountants}, doseq=True)
        path = f'/accounts/{quote(owner_id, safe="")}/store-access?{query}'
        result = self._call('GET' if change is None else 'POST', path, change,
                            merchant=change['store_id'] if change is not None else None)
        if result is None:
            raise DatabaseUnavailable('store access unavailable')
        return result

    def put_contact(self, mid: str, body: dict) -> dict:
        return self._call("PUT", f"/contacts/{quote(mid)}", body)

    def get_contact(self, mid: str) -> dict | None:
        return self._call("GET", f"/contacts/{quote(mid)}")

    def list_views(self) -> list[dict]:
        return (self._call("GET", "/views") or {}).get("views", [])

    @staticmethod
    def _artifact_path(mid: str, zone: str, kind: str, key: str) -> str:
        return '/artifacts/' + '/'.join(quote(part, safe='') for part in (mid, zone, kind, key))

    def put_artifact(self, mid: str, zone: str, kind: str, key: str, body: dict) -> dict:
        # Pin model outputs in SQLite's insert transaction, including C03 and
        # individual C07 channels (the final run pointer alone is insufficient).
        if zone in {'Z4a', 'Z5', 'Z7a', 'Z7b'}:
            release_id = body['payload'].get('release_id')
            if release_id and body.get('expected_release_id') is None:
                body = dict(body, expected_release_id=release_id)
        return self._call('PUT', self._artifact_path(mid, zone, kind, key), body, merchant=mid)

    def get_artifact(self, mid: str, zone: str, kind: str, key: str, version: int | None = None) -> dict | None:
        suffix = '' if version is None else '?' + urlencode({'version': version})
        return self._call('GET', self._artifact_path(mid, zone, kind, key) + suffix)

    def list_artifacts(self, mid: str, zone: str, kind: str, prefix: str = '', *, key: str | None = None) -> list[dict]:
        query = {'merchant_id': mid, 'zone': zone, 'kind': kind, 'prefix': prefix}
        if key is not None:
            query['key'] = key
        return self._call('GET', '/artifacts?' + urlencode(query))['artifacts']

    def append_audit(self, body: dict) -> dict:
        return self._call('POST', '/audit', body)

    def list_audit(self, mid: str, subject_ref: str | None = None) -> list[dict]:
        suffix = '' if subject_ref is None else '?' + urlencode({'subject_ref': subject_ref})
        return self._call('GET', '/audit/' + quote(mid, safe='') + suffix)['audit']

    def append_outbox(self, body: dict) -> dict:
        return self._call('POST', '/outbox', body)

    def list_outbox(self, mid: str, event: str | None = None) -> list[dict]:
        query = {'merchant_id': mid} if event is None else {'merchant_id': mid, 'event': event}
        return self._call('GET', '/outbox?' + urlencode(query))['events']
