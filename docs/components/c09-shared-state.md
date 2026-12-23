# C09 · Shared State

## 1. Purpose

Answers the question: "Which version did this figure and signature come from, who recorded them, and when?" C09 stores every result by version in SQLite embedded directly in the backend process. There is no separate database server.

Source code: [`src/database/store.py`](../../src/database/store.py) and [`shared_state/zones.py`](../../src/backend/shared_state/zones.py). The default data file is `var/finora.sqlite`.

## 2. What it decides and what it does not

| Decides | Does not decide |
|---|---|
| Who can write to each zone | The business content of records |
| Which version is current and which versions are outdated | Who is authorised to do what (C11) |
| Whether to write everything or nothing | When to recalculate (C10) |

## 3. Inputs, outputs and write permissions

### 3.1 Interface

- `ZoneStore`: `put`, `get`, `get_entry`, `list`, `history`, `emit`, `outbox`, `audit`, `audit_trail`, `transaction`, `require_active_release`.
- `Store` in `store.py` adds `publish`, `store_access`, accounts and store contacts.
- `InMemoryZoneStore` is used instead in tests.

### 3.2 Main tables

`source_snapshots`, `intake_receipts`, `evidence_refs`, `financial_releases`, `active_release`, `ui_views`, `artifacts`, `active_pointers`, `outbox`, `audit_log`, `accounts`, `account_merchants`, `store_access_versions`, `merchant_contacts`.

### 3.3 Ownership: one writer per zone

| Zone | Content | Package | Writing component |
|---|---|---|---|
| Z1 | Source snapshots, import receipts | `data_integration` | C01 |
| Z2 | Policy versions pinned to the close version | `policy_catalog` | C12 |
| Z3 | Financial close version | `financial_intelligence` | C02 |
| Z4a | Investigation reports | `investigation` | C03 |
| Z4b | Accountant assessments | `investigation` | C04 |
| Z5 | Proposed actions | `recovery` | C05 |
| Z6 | Case status, handoff receipts, assignments | `resolution` | C06 |
| Z7a | Channel recommendations, business owner responses | `channel_review` | C07 |
| Z7b | Measurement results after changes | `channel_review` | C07 |
| Z7c | Business owner choices, trials, assigned tasks | `orchestrator` | C10 |
| Z8 | Goals and limits entered by the business owner | `orchestrator` | C13 |
| Z9 | Signatures, consent, appendices and policy sources | `governance` | C11 |
| Z10 | Event receipts, processing milestones | `orchestrator` | C10 |
| Z11 | Lessons learned, business profiles, display preferences | `knowledge` | C14 |

C13 owns the content of Z8, and C10 writes it on its behalf. The internal `AI` zone is a cache for `agents`, not business data. [`test_boundaries.py`](../../tests/backend/architecture/test_boundaries.py) checks this table against the code.

### 3.4 Storage rules

Requirements [BR-08](../brd/brd.md#br-08), [US-H5](../brd/brd.md#us-h5) and rule R09.

1. **One writer per zone.** `validate_artifact_write` rejects writes from other packages.
2. **Separate data by store.** Every read and write includes `merchant_id`. Content containing another store's ID is rejected (AC-H5.1).
3. **No overwrites.** Each write adds a version. A pointer identifies the current version.
4. **Check the version on write.** The caller sends `expected_version`. If the version has changed, the caller receives `VersionConflict`.
5. **Link to the close version.** Z4a, Z5, Z7a and Z7b automatically link to the current close version. If the close version has changed, old results cannot be written.
6. **Write atomically.** The snapshot, close version, screen data, receipts, logs and events are written in the same transaction. The same applies to signatures and case status.
7. **Lock by store.** The `merchant_lock` is acquired before the transaction so that two users' writes cannot interleave.
8. **Append-only log.** It records who acted, what they did, what they acted on and when. Personal information is masked.

## 4. Errors and fallback

- `VersionConflict` returns HTTP 409 `stale_version`. The user reloads without losing the saved version.
- `DatabaseUnavailable` returns HTTP 503. Temporary data is not used as a substitute.
- An error during a transaction rolls back everything, including nested transactions.
- SQLite runs in WAL mode with one write connection. When the process restarts, it resumes reading from the file.

## 5. Testing

- [`tests/database/`](../../tests/database/): `test_store.py`, `test_artifacts.py`, `test_membership_transactions.py`.
- [`test_zones.py`](../../tests/backend/shared_state/test_zones.py): write permissions, versioning and nested transactions.
- [`test_store_access.py`](../../tests/backend/api/test_store_access.py): granting and revoking accountant access by store.

## 6. Limitations

- Designed for one backend process. Running on multiple machines requires a different database and distributed locking.
- The SQLite file is not yet encrypted. Store isolation is enforced at the application layer, not yet at the database layer.
- There is no policy yet for automatically deleting old versions. Encrypted backups are run manually using [`backup_store.py`](../../scripts/backup_store.py). There is no automatic schedule yet.

## 7. Revision History

- 22 Dec 2026: rewritten to reflect the use of embedded SQLite. Updated the write permissions table.
- 22 Dec 2026: added the `audit_chain` table. Each audit log entry is sealed with SHA-256 in the same transaction. The database rejects updates and deletions, and `verify_audit()` checks the entire chain. An existing store is sealed once when opened. The `append_audit` and `list_audit` contracts are unchanged, so callers do not need to change.
