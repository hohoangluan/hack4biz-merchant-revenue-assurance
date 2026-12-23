# C01 · Data Integration

## Purpose

Answers the accountant’s question: "What data has been imported, up to what date, and what is still missing?" C01 takes the shop’s files, records the source of each row and tracks coverage for each source. Later steps draw conclusions only within that coverage.

Source code: [`src/backend/data_integration/`](../../src/backend/data_integration/) and the file import section of [`api/source_import.py`](../../src/backend/api/source_import.py).

## What it decides and what it does not decide

| Decides | Does not decide |
|---|---|
| Which rows are valid, which are rejected and why | Whether an order is short of payment (C02) |
| Whether each source covers the full period, covers only part of it, is missing entirely or has unknown coverage | Which terms apply (C12) |
| Whether the new version of the data differs from the old one | Whether to change amounts in the original file |

## Inputs and outputs

- **Package from the organisers:** `ingest_package(root, receipt_id, received_at, ...)` reads CSV files, checks MD5 hashes and row counts against the manifest, and returns a `PackageResult` with one `NormalizedDataSnapshot` per merchant.
- **Shop files:** Excel or CSV, up to 2 MB per file, with 1 to 12 files per import. There are 8 source types: `bank_statement`, `sales_orders`, `payments`, `cod_shipments`, `settlements`, `settlement_lines`, `ar_subledger`, `cash_drawer_daily`. Users preview the import before applying it.
- **Refund results:** A 7-column CSV of up to 48 KB, with three statuses: `Đã hoàn` (Refunded), `Đang chờ` (Pending), `Thất bại` (Failed).
- **Evidence of the outcome:** `prepare_evidence` accepts csv, pdf, png and jpg files up to 10 MB and links them to the correct case.
- **Output:** A snapshot containing `snapshot_digest`, `Record` entries with `SourceRef` (file, row, hash), `CollectionCoverage` and a list of `IntakeIssue` entries. The snapshot is stored in area Z1 of [C09](c09-shared-state.md).

## Rules

Requirement [BR-02](../brd/brd.md#br-02), rule R01.

1. **Cut-off date.** The demo data has a cut-off of 23:59:59 on 2 Dec 2026, Vietnam time. `slice_snapshot` excludes all rows for events after the point in time being reviewed.
2. **Five coverage levels.** `complete`, `partial`, `missing`, `unknown`, `not_applicable`. A file confirmed to be empty is not the same as a file that has not been received. Only `complete` coverage allows the system to conclude that there are no rows.
3. **Required sources depend on how the shop sells.** `cash_drawer_daily` is required only if the shop takes cash. `cod_shipments` is required only if it uses COD. Support tickets are optional.
4. **Replay.** Entries with the same ID and content count only once (AC-M2.3). An entry with the same ID but different content is held back unless the user selects "đính chính" (Correction).
5. **Correct shop.** If a file contains a different merchant ID, the entire file is rejected (AC-H5.1).
6. **Column names.** The code automatically recognises familiar column names. AI can suggest mappings for the remaining columns. Suggestions are checked, and users must select them before they are applied.
7. **Five write modes.** `full_replace`, `append`, `upsert`, `correction`, `evidence_only`. The previous version is always retained.

## Errors and fallback

- An incorrect hash or row count, a missing column or incorrect character encoding stops processing for that source dataset. Error codes include `INTEGRITY_DIGEST_MISMATCH` and `SCHEMA_MISSING_COLUMN`. The system does not guess values.
- `IntakeIssue` has three severity levels: blocking, limits conclusions, and warning. Each issue states whether to retry.
- The preview is signed. If the data changes between preview and application, it must be previewed again.
- If AI cannot suggest a column mapping, users select the column themselves. Import does not depend on AI.

## Testing

- [`tests/backend/data_integration/`](../../tests/backend/data_integration/): `test_intake.py`, `test_snapshots.py`, `test_evidence.py`.
- [`test_btc_ingest.py`](../../tests/backend/acceptance/test_btc_ingest.py): tests the full package from the organisers.
- [`tests/backend/api/`](../../tests/backend/api/): `test_source_import.py`, `test_auto_source_import.py`, `test_source_files.py`, `test_reviewed_headers.py`, `test_import_examples.py`, `test_refund_receipts.py`, `test_payment_notifications.py`.

## Limitations

- There are no direct connections to banks, payment gateways, carriers or marketplaces yet. Data is imported from files.
- Coverage for shop files relies on the user confirming "đủ kỳ" (full-period coverage).
- Sample files for testing are in [`docs/examples/`](../examples/).

## Change history

- 22 Dec 2026: rewrote this document to reflect the code currently running and merged in the L3 documentation.
