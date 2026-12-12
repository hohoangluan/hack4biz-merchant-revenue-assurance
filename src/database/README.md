# Finora database service

A separate server that owns the SQLite file. Only the backend calls it over HTTP JSON, and the frontend never reaches it. Payloads are opaque JSON: this tier stores, versions and serves them, and makes no business decisions.

```sh
PYTHONPATH=src python -B -m database.server   # FINORA_DB_PORT=8100, FINORA_DB_PATH=var/finora.sqlite
```

| File | Responsibility |
|---|---|
| `schema.sql` | Tables: `source_snapshots`, `financial_releases`, `active_release`, `ui_views`, `intake_receipts`, `evidence_refs`, `outbox`, `accounts`, `account_merchants`, `merchant_contacts`. |
| `store.py` | SQLite access. Each write runs in one `BEGIN IMMEDIATE` transaction. |
| `server.py` | HTTP routes. |

## API

| Method | Path | Meaning |
|---|---|---|
| GET | `/health` | Liveness. |
| PUT / GET | `/snapshots/{mid}` | Stores a new version only when `snapshot_digest` changes. GET returns the head; add `?payload=1` to include the payload. |
| PUT / GET | `/releases/{release_id}` | Immutable. Repeating the same content is a no-op; different content returns 409. |
| PUT / GET | `/views/{mid}` | Screen view model of a release. PUT also makes it the merchant's active release. |
| GET | `/views` | Active view per merchant (metadata only). |
| PUT / GET | `/accounts/{account_id}` | User account with the stores it owns or manages. PUT replaces the memberships. |
| PUT / GET | `/contacts/{mid}` | Contact email and address edited in the app. Source snapshots are not changed. |

Errors use JSON `{"error": ...}` with status 400 (bad body), 404, 405, 409 or 413.

The backend's `shared_state/sqlite_store.py` uses the same `schema.sql` for in-process tests and the CLI. The service stores snapshots as canonical JSON. Rebuilding a typed snapshot from that JSON is not implemented yet, so the engine evaluates the snapshot produced by ingest.
