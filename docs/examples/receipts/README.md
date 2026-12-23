# Importing refund receipts into Finora

The three files in this folder are **simulated supporting documents for testing**. Use them only with a temporary database. Confirming the import saves the supporting documents and recalculates balances. It does not issue a refund instruction for the customer.

## Testing on localhost

Install the libraries as described in the [project README](../../../README.md). Open a new PowerShell window in the project folder. Use two separate ports and a new SQLite file to avoid changing the current session.

```powershell
$env:FINORA_DB_PATH = Join-Path $env:TEMP ("finora-receipts-" + [guid]::NewGuid() + ".sqlite")
$env:FINORA_API_PORT = "18000"
$env:FINORA_WEB_PORT = "18080"
$env:FINORA_AI_MODE = "off"
$env:FINORA_DECISION2_MODE = 'enforce'
& .\.venv\Scripts\python.exe -B scripts/run_services.py
```

When you see `Finora ready`, open `http://127.0.0.1:18080/`, sign in as Nguyễn Thu Mai (ACC-MAI) and select store MCH-011. Find order `ORD-00373`. Both successful transactions charged VND 931,000 each. The second transaction `PAY-000369` resulted in an overpayment.

Select **Nhập biên nhận hoàn** (Import refund receipts), select each file in the order shown in the table, then click **Xem trước** (Preview). Check the balances before and after the import. Click **Xác nhận cập nhật** (Confirm update) only if they are correct. Reopen the list before importing the next file.

| Step | Refunded | Outstanding refund | Pending | Available for a new request |
|---|---:|---:|---:|---:|
| Before import | 0 | 931,000 | 0 | 931,000 |
| [01-partial.csv](01-partial.csv) · partial refund completed in month 9 | 300,000 | 631,000 | 0 | 631,000 |
| [02-pending.csv](02-pending.csv) · request submitted for the remaining amount in month 11 | 300,000 | 631,000 | 631,000 | 0 |
| [03-completed.csv](03-completed.csv) · outcome received in month 12 | 931,000 | 0 | 0 | 0 |
| Reimport file 03 | 931,000 | 0 | 0 | 0 |

Amounts in the table are in VND. Files 02 and 03 use the same partner refund ID. File 03 updates the status of that request. The pending amount remains part of the outstanding refund. The limit on new requests reflects only the financial obligation. Approval and handoff rights also depend on Finora’s control procedures.

## CSV specifications

Save the file in UTF-8 with a maximum size of 48 KiB. A BOM is optional. Use semicolons or commas to separate columns. Use only the seven columns shown in the sample files. Do not add customer names, account numbers or contact details.

| Column | What to enter |
|---|---|
| Store ID | Must match the store currently open and the importing user’s permissions. |
| Order ID | The ID of the order that gave rise to the refund obligation. |
| Payment ID | The exact original transaction for which a refund is due on this order. |
| Refund ID | The partner’s refund ID. Keep the same ID when updating a pending request. |
| Amount | A positive integer in VND, for example `300000` or `300.000`. |
| Status | `Đã hoàn` (Refunded), `Đang chờ` (Pending) or `Thất bại` (Failed). |
| Timestamp | The time the status took effect, for example `16/09/2026 14:30` in Vietnam time or an ISO 8601 timestamp with a time zone. |

One invalid row blocks the entire file. Identical rows count only once. To update the outcome, keep the transaction and amount unchanged and use a timestamp at or after the time of the request. You cannot use this file to change a final outcome, replace a transaction ID or delete an existing receipt. If IDs conflict, check them against the partner’s original records before proceeding.

Receipts add evidence only within the current reconciliation period, which by default runs until the end of 2 Dec 2026. Importing a file does not extend the data period or provide confirmation in place of a missing source. Refreshing with the original source package preserves previous imports. If you change the source package, use a separate data store to avoid mixing data.

## Testing via the API

Send `POST /api/session` with `{"account_id":"ACC-MAI"}` and `Content-Type: application/json`. Retain the session cookie for all subsequent steps. Write requests use JSON. Simulated accounts on localhost are not a substitute for real user authentication.

1. Read `release_id` from `GET /api/merchants/{mid}/workspace`.
2. Send `POST /api/merchants/{mid}/receipts/preview` with `{csv, release_id}`. Check `rows`, `changes` and `can_apply`. This step does not yet save the supporting documents.
3. After the user confirms, send `POST /api/merchants/{mid}/receipts/apply` with the same `csv` and `release_id`, adding the `preview_id` just received and setting `confirm` to `true`. If you receive HTTP 409, reload the case and preview the import again. If `projection_pending` is `true`, the supporting documents have been saved and you need to reload the case to synchronise it.

Finora stores the CSV file by its SHA-256 hash in the store’s dedicated repository, along with the identity of the user who confirmed the import, the time the system received it, the source version and the balance changes. The organisers’ original files remain unchanged. The import workflow performs the calculations using business logic code and does not need to call an AI model.

Run the standalone test suite in the venv using `python -B -m pytest tests/backend/api/test_refund_receipts.py -q`.
