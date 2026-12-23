# Finora | MVP API specification

Finora has an HTTP API that returns JSON. Accountants and business owners use the same API via the web. The system calculates amounts using reconciliation rules. AI only investigates and prepares drafts. Every proposal must be signed by a person before handoff. Proposals involving money or book corrections also require an accountant to confirm the cause. Handoff to partners is simulated: the API does not transfer money, submit disputes or post entries to external ledgers.

| Case brief requirement | Relevant sections |
|---|---|
| Interfaces used in the MVP | [Fourteen operations](#one-page-summary), [catalogue of 95 operations](#route-catalogue) |
| Inputs, outputs | [Summary table](#one-page-summary), [JSON examples](#json-examples-for-the-main-workflow), [reference by group](#reference-by-group) |
| Errors | [Error table](#errors) |

To open the specification in Swagger Editor or Postman, use [openapi.yaml](openapi.yaml), which follows the OpenAPI 3.1 standard. This file describes the fourteen main operations. An automated test checks their HTTP methods and paths against the code.

The [one-page summary](#one-page-summary) is enough to understand the main flow. The next three sections are for reference: [JSON examples](#json-examples-for-the-main-workflow), [route catalogue](#route-catalogue) and [reference by group](#reference-by-group). The [sequence diagram](diagrams/index.html#sequence-recovery) shows the API call flow.

## One-page summary

### Conventions

| Topic | Rule |
|---|---|
| Address | The browser calls `/api/*` on web port 8080. The [web server](../../src/frontend/server.mjs) forwards requests to the [Python API](../../src/backend/api/server.py) on port 8000 |
| Format | The request body is a JSON object with `Content-Type: application/json` |
| Money, time | Amounts are integers in VND. Timestamps follow ISO 8601 |
| Abbreviations | `M` stands for `/api/merchants/{merchant_id}`, `K` for `M/cases/{case_key}`, `P` for `M/proposals/{proposal_id}` |
| Overwrite protection | `release_id` identifies the data snapshot, and `version` is the proposal or record version. Use the values from the latest response. Stale values are rejected with 409 |
| Repeat calls | Repeating a handoff for the same proposal returns the original ID. Recording the same evidence again returns `duplicate` without counting the amount twice |
| Limits | 1,200 requests per session and 60 login attempts per address per minute. Exceeding these limits returns 429. The maximum body size is 64 KiB, 3 MiB for policy documents and 8 MiB for source data files |

### Sessions

`POST /api/session` accepts a demo account ID and sets the `finora_session` cookie (HttpOnly, SameSite=Strict, maximum lifetime of 8 hours). Set `FINORA_COOKIE_SECURE=1` when running behind HTTPS to add the `Secure` flag to the cookie. The demo has no passwords and is for local use only. See [information security](../quality/security.md) for other safeguards. On each call, the API checks the account’s role again for the specific store.

### Fourteen operations in the main user journey

ACC stands for accountant and OWNER for business owner.

| # | Operation | Caller | Input | Output | Specific errors |
|---|---|---|---|---|---|
| 1 | `POST /api/session` | Everyone | `account_id` | `principal` and cookie | 403 unknown account |
| 2 | `GET M/workspace` | ACC, OWNER | None | `queue[]`, `closed[]`, `alerts[]`, `release_id` | 403 |
| 3 | `GET K/workspace` | ACC, OWNER | None | `case`, `trace`, `evidence`, `report`, `confirmation`, `proposal`, `status` | 404 |
| 4 | `GET K/policy` | ACC, OWNER | None | `claims[].lookup`, `contracts`, `resolution_paths` | 404 |
| 5 | `POST K/investigation/run` | ACC, OWNER | `{}` | `report` with `source` set to `ai` or `fallback` | 400, 404 |
| 6 | `POST K/disposition` | ACC confirms | `disposition`, `release_id`, `note` | `disposition`, `cause_status` | 400 `reason_required`, 403, 409 |
| 7 | `POST K/propose` | ACC, OWNER | `{}` | `proposal` containing the action, amount and `decision_review` | 400, 404, 409 |
| 8 | `POST P/approve` | ACC, OWNER. If two signatures are required, ACC signs first | `version`, `note`. The signer at step 1 of a refund proposal also sends `refund_verification` | `approval` | 400, 404, 409 `confirmation_required`, `review_blocked`; 403 `duplicate_signer` |
| 9 | `GET /api/owner/approvals` | OWNER | Optional `merchant_id` | `items[]`, `amendments[]` | 403 |
| 10 | `POST K/approvals/step-2` | OWNER | `proposal_id`, `proposal_version`, `decision`, `note` | `status`, `approval` | 400, 403, 409 |
| 11 | `POST K/handoff` | ACC, OWNER | `proposal_id`, `version` | `handoff` with `simulated: true` | 409 `approval_required` |
| 12 | `POST K/progress` | ACC | `status`, `partner_reference` | `progress` | 403, 409 if handoff has not taken place |
| 13 | `POST M/receipts/preview` | ACC, OWNER | `release_id`, `csv` | `changes[]`, `can_apply`, `preview_id` | 400, 409, 413 |
| 14 | `POST M/receipts/apply` | ACC, OWNER | As in step 13, plus `preview_id`, `confirm` | `applied`, new `release_id` | 400, 409, 413 |

### Errors

Every error response contains an `error` field. Clients should use the HTTP status codes and `error` values below.

| HTTP | `error` | Meaning and action |
|---|---|---|
| 400 | `invalid_input` | Invalid field, type or JSON. Correct the request. |
| 400 | `reason_required` | The cause was amended or rejected without a reason. |
| 401 | `unauthenticated` | Session missing or expired. Log in again. |
| 403 | `forbidden` | No permission to access the store or perform the operation. |
| 403 | `duplicate_signer` | The same person cannot sign at both steps. |
| 403 | `consent_required` | The business owner has not given consent or has withdrawn consent for this purpose. |
| 404, 405 | Descriptive string | Resource not found or incorrect method. |
| 409 | `confirmation_required` | The accountant has not confirmed the cause (R13). Includes `message`. |
| 409 | `review_blocked` | The independent review (Decision 2) blocked the proposal. See `proposal.decision_review.reasons` for the reasons. |
| 409 | `approval_required` | Not enough signatures. Includes `signed`, `required`, `next_role`. |
| 409 | `stale_version` | The version is stale or the case status does not allow the operation. Retrieve the case again. |
| 413, 415 | Descriptive string | The body is too large or is not JSON. |
| 429 | `too_many_requests` | Requests are too frequent. Wait for the number of seconds specified in `Retry-After`. |
| 500, 503 | `internal_error`, `unavailable` | Server error or a dependency is not ready. |

## JSON examples for the main workflow

These examples come from a local run on 22 Dec 2026 using case ORD-00373 for MCH-011: the customer was charged twice and is due a refund of VND 931,000. For this run, AI was disabled and Decision 2 was set to log-only mode (`audit`) to complete the entire workflow. When the product runs, Decision 2 is in `enforce` mode. The `…` symbol marks omitted content. Responses contain no buyer names or phone numbers.

### `GET K/workspace`

Retrieve a case.

```json
{
  "case": {
    "case_key": "ORD-00373", "primary_code": "DUPLICATE_CAPTURE", "title": "Charged twice",
    "money_state": "excess", "amount_at_stake_vnd": 931000, "cause_status": "verified", "partner_name": "VNPAY"
  },
  "status": "awaiting_confirmation",
  "confirmation": {"state": "missing", "required": true},
  "approvers_required": 2,
  "proposal": {
    "proposal_id": "RPL-3971f6fb22527b2f42deccb0", "version": 1, "action_code": "refund_customer",
    "action_kind": "refund", "recoverable_vnd": 931000, "amount_basis": "gross"
  }
}
```

The response also includes `trace`, `evidence`, `report`, `cause_options`, `approvals`, `handoff`, `progress`, `outcome`, `proposal_history`, `similar_cases` and `ai_progress`. A proposal can be drafted before the cause is confirmed, but cannot yet be signed or handed off.

### `POST K/investigation/run`

Run an investigation. Send `{}`. Add `?mode=fallback` to use rules only.

```json
{
  "report": {
    "report_id": "INV-983d2c2a0d184afa9897f3ea99ec0ec8", "case_key": "ORD-00373",
    "cause_codes": ["DUPLICATE_CAPTURE"], "cause_status": "verified", "ai_assessment": "insufficient",
    "explanation": {"accountant": "The original refund amount was VND 931,000…", "owner": "…"},
    "claims": [], "missing_data": [], "amount_at_stake_vnd": 931000,
    "source": "fallback", "model": null, "prompt_version": "v7",
    "trace": {"rounds": 0, "stop_reason": "disabled"}
  }
}
```

`source` indicates where the content came from. When AI runs and passes the checks, the value is `ai`, `model` gives the model name and `claims[]` contains assessments with evidence IDs. If the model fails or is blocked, the API still returns 200 with a rules-based report.

### `POST K/disposition`

The accountant confirms the cause.

```json
{"disposition": "confirmed", "release_id": "REL-84e110266ae73a48a4c672cb", "note": "Checked both transaction IDs against the payment gateway records."}
```

```json
{
  "disposition": {
    "case_key": "ORD-00373", "disposition": "confirmed", "corrected_code": null,
    "note": "Checked both transaction IDs against the payment gateway records.", "actor": "ACC-MAI",
    "at": "2026-12-22T02:44:14.557896+00:00", "save_as_knowledge": false
  },
  "cause_status": "verified"
}
```

`disposition` accepts `confirmed`, `corrected` (with `corrected_code`) or `rejected`. The last two values require `note`. Confirmation without `release_id` returns 400, an outdated release returns 409 and confirmation by the business owner on behalf of the accountant returns 403.

### `POST P/approve`

Sign at step 1, or at step 2 as a different accountant. Only the step 1 signatory for a refund proposal sends `refund_verification`: the trace request reference and the original transaction the signatory checked. The step 2 signatory does not resend this field. The server rechecks the evidence for the first signature. Omitting the field or sending it at the wrong step returns 400 `invalid_input`. If the proposal is not found, the API returns 404.

```json
{
  "version": 1, "note": "",
  "refund_verification": {
    "release_id": "REL-84e110266ae73a48a4c672cb", "reference": "TS-363",
    "transactions": [{"payment_id": "PAY-000369", "provider_txn_id": "TXN-000363", "amount_vnd": 931000}]
  }
}
```

```json
{"approval": {"proposal_id": "RPL-3971f6fb22527b2f42deccb0", "proposal_version": 1, "actor": "ACC-MAI", "role": "accountant", "decision": "approve", "step": 1, "…": "…"}}
```

If the accountant has not yet confirmed the cause, the same request returns 409:

```json
{"error": "confirmation_required", "message": "The accountant must confirm the cause before this proposal can be signed or handed off."}
```

[Trust & Governance](../components/c11-trust-governance.md) calculates the number of signatures required. Two different people must sign if the related proposals total more than VND 1,000,000 or involve a change to the books. Exactly VND 1,000,000 with no change to the books requires one signatory. Pending cases require no signature.

### `POST K/approvals/step-2`

The business owner signs at step 2. Another accountant with the necessary permissions signs at step 2 using `POST P/approve`.

```json
{"proposal_id": "RPL-3971f6fb22527b2f42deccb0", "proposal_version": 1, "decision": "approve", "note": ""}
```

```json
{"status": "approved", "approval": {"actor": "ACC-LEHA", "role": "owner", "decision": "approve", "step": 2, "refund_verification": null, "…": "…"}}
```

`decision` is either `approve` or `reject`. Sending a proposal back requires `note`.

### `POST K/handoff`

Simulated handoff.

```json
{"proposal_id": "RPL-3971f6fb22527b2f42deccb0", "version": 1}
```

```json
{"handoff": {"handoff_id": "HOF-813cb207429c17b3aca99830", "actor": "ACC-MAI", "mode": "handed_off", "label": "SIMULATION — Finora does not actually send anything", "simulated": true, "package": {"…": "…"}}}
```

Repeating the call for the same proposal returns the original `handoff_id`. If only one person has signed, the API returns 409:

```json
{"error": "approval_required", "signed": 1, "required": 2, "next_role": "owner_or_accountant"}
```

### `POST M/receipts/preview` and `POST M/receipts/apply`

Record new refund evidence and rerun reconciliation. `csv` has a maximum size of 48 KiB and contains seven columns: Mã cửa hàng (Store ID), Mã đơn (Order ID), Mã thanh toán (Payment ID), Mã hoàn (Refund ID), Số tiền (Amount), Trạng thái (Status), Thời điểm (Timestamp). The preview step writes no data.

```json
{
  "preview_id": "…", "can_apply": true, "applied": false, "duplicate": false,
  "rows": [{"action": "add", "order_id": "ORD-00373", "payment_id": "PAY-000369", "refund_id": "RF-DEMO-01", "amount_vnd": 931000, "status": "completed", "…": "…"}],
  "changes": [{"order_id": "ORD-00373", "before": {"remaining_vnd": 931000, "…": "…"}, "after": {"settled_vnd": 931000, "remaining_vnd": 0, "…": "…"}}]
}
```

Resend the same `csv` and `release_id`, adding `preview_id` and `"confirm": true`:

```json
{"applied": true, "duplicate": false, "release_id": "REL-bb9a44a74e866356f1144c03", "projection_pending": false, "…": "…"}
```

The new release moves the case to `resolved`. Resubmitting returns `applied: false, duplicate: true` and does not count the amount twice. At preview, an unmatched row returns HTTP 200 with `can_apply: false`, `rows[].unlinked: true` and `rows[].verify_charges[]`. If an attempt is still made to record an invalid batch with a matching preview ID, the API returns 400 `invalid_input`. A mismatched preview ID returns 409 `stale_version`.

## Route catalogue

Demo mode has **89 path patterns and 95 HTTP operations**. Disabling demo mode leaves **91 HTTP operations**: it removes both `/api/account/store-access` operations, `GET K/capture-replay` and `POST /api/demo/post-cutoff`. Both `K/book-adjustment` operations remain registered but return 403 outside demo mode. The [registry](../../src/backend/api/routes/__init__.py) loads the groups below, except for `session`, which the [server](../../src/backend/api/server.py) handles. The Group column lists file names in the [routes directory](../../src/backend/api/routes/).

| Method | Path | Group |
|---|---|---|
| GET | `K/book-adjustment` | book_adjustment |
| POST | `K/book-adjustment` | book_adjustment |
| POST | `/api/demo/post-cutoff` | demo |
| GET | `K/capture-replay` | demo |
| GET | `K/export` | exports |
| GET | `K/investigation` | investigation |
| POST | `K/investigation/run` | investigation |
| GET | `K/questions` | investigation |
| POST | `K/lesson` | investigation |
| POST | `K/disposition` | investigation |
| GET | `K/trace` | investigation |
| GET | `M/knowledge` | knowledge |
| POST | `M/knowledge/{id}/confirm` | knowledge |
| POST | `M/knowledge/{id}/reject` | knowledge |
| POST | `M/knowledge/{id}/revise` | knowledge |
| POST | `M/knowledge/{id}/withdraw` | knowledge |
| POST | `M/knowledge/notes` | knowledge |
| GET | `M/alerts` | knowledge |
| POST | `M/alerts/{id}/escalate` | knowledge |
| GET | `K/similar` | knowledge |
| GET | `M/business-profile` | knowledge |
| GET | `/api/health` | legacy |
| GET | `/api/account` | legacy |
| GET | `/api/account/store-access` | store_access |
| POST | `/api/account/store-access` | store_access |
| GET | `/api/principals` | legacy |
| GET | `/api/merchants` | legacy |
| GET | `M/view` | legacy |
| GET | `M/profile` | legacy |
| PUT | `M/contact` | legacy |
| GET | `M/orders` | legacy |
| POST | `/api/refresh` | legacy |
| POST | `M/bank-credits/{statement_id}/source` | owner |
| GET | `/api/owner/dashboard` | owner |
| GET | `/api/owner/approvals` | owner |
| GET | `M/owner-history` | owner |
| POST | `K/approvals/step-2` | owner |
| POST | `M/context` | owner |
| POST | `M/strategy/select` | owner |
| POST | `M/consent/preview` | owner |
| GET | `M/consent` | owner |
| POST | `M/consent` | owner |
| GET | `K/policy` | policy |
| POST | `K/policy/amendments` | policy |
| GET | `M/policy/amendments` | policy |
| POST | `M/policy/amendments/{id}/decision` | policy |
| POST | `K/policy/extract` | policy |
| GET | `M/policy/sources` | policy_sources |
| POST | `M/policy/sources` | policy_sources |
| GET | `M/policy/sources/{id}/original` | policy_sources |
| POST | `M/recommendations/assign` | channel_review |
| POST | `M/recommendations/suggest` | channel_review |
| GET | `M/policy/sources/{id}/transcript` | policy_sources |
| GET | `M/policy/sources/{id}/versions/{id}` | policy_sources |
| POST | `M/policy/sources/{id}/draft` | policy_sources |
| GET | `M/policy/sources/{id}/pages/{id}` | policy_sources |
| POST | `M/policy/sources/{id}/compare` | policy_sources |
| POST | `M/policy/sources/{id}/corrections` | policy_sources |
| POST | `M/policy/sources/{id}/review` | policy_sources |
| GET | `M/work-preferences` | preferences |
| POST | `M/work-preferences` | preferences |
| GET | `M/channels` | channel_review |
| GET | `M/recommendations` | channel_review |
| POST | `M/receipts/preview` | receipts |
| POST | `M/receipts/apply` | receipts |
| POST | `K/propose` | recovery |
| GET | `M/queue` | resolution |
| GET | `K` | resolution |
| POST | `P/approve` | resolution |
| POST | `P/reject` | resolution |
| POST | `K/handoff` | resolution |
| POST | `K/progress` | resolution |
| GET | `K/audit` | resolution |
| GET | `M/source-import/files` | source_files |
| POST | `M/source-import/files` | source_files |
| GET | `M/source-import/files/{id}` | source_files |
| GET | `M/source-import/catalog` | source_import |
| POST | `M/source-import/inspect` | source_import |
| POST | `M/source-import/preview` | source_import |
| POST | `M/source-import/apply` | source_import |
| GET | `M/strategy/trials` | strategy_tracking |
| POST | `M/strategy/trials/compare` | strategy_tracking |
| POST | `M/strategy/trials/time` | strategy_tracking |
| POST | `M/strategy/trials` | strategy_tracking |
| GET | `M/ai-progress` | workspace |
| GET | `K/note` | workspace |
| POST | `K/revise` | workspace |
| POST | `M/assignments` | workspace |
| GET | `M/assignments/{id}` | workspace |
| GET | `M/workspace` | workspace |
| GET | `K/workspace` | workspace |
| GET | `/api/session/accounts` | session |
| POST | `/api/session` | session |
| DELETE | `/api/session` | session |
| GET | `/api/session` | session |

## Reference by group

This section covers only details not given above. For paths containing `{id}`, use the value from the corresponding response. Permission key: **READ** includes the store’s owner, managers and accountants. **ACT** includes the owner and accountants. **ACC** is for accountants only. **OWNER** is for the business owner only. The full permissions table is in [authz.py](../../src/backend/governance/authz.py). Across all groups, insufficient permissions return 403, a missing record returns 404 and an outdated version returns 409.

### Sessions, accounts and services

Code: [server.py](../../src/backend/api/server.py), [legacy.py](../../src/backend/api/routes/legacy.py), [store_access.py](../../src/backend/api/routes/store_access.py).

| Operation | Inputs, outputs and errors |
|---|---|
| `GET /api/session/accounts` | No session required. Returns `accounts[]` with `account_id`, `name`, `role`, `role_label` for the three demo accounts. |
| `GET /api/session`, `DELETE /api/session` | GET returns `principal` or 401. DELETE clears the cookie and returns 204 with no body. |
| `GET /api/health` | Returns `status`, `service`, `database`, `engine_version`, `monitoring`. |
| `GET /api/account`, `GET /api/principals`, `GET /api/merchants` | The signed-in account, the list of demo accounts and the assigned stores. |
| `GET M/view`, `GET M/profile` | **READ.** Screen data and contact profile for a store. `view` includes `stores[mid].orderFacts[case].refund_balance` to retrieve the transaction to be refunded. |
| `PUT M/contact` | Owner or manager. Send exactly `contactEmail` and `address`. Invalid formatting returns 400. |
| `POST /api/refresh` | Demo owner. Recalculates the screen data from the data already loaded. Returns `mode`, `merchants`, `new_snapshots`, `integrity_failures`. |
| `GET /api/account/store-access` | Business owner, demo only. Returns `version`, `stores[]`, `accountants[]`. |
| `POST /api/account/store-access` | Send `account_id`, `store_id`, `granted`, `expected_version` to grant or revoke access to a store. The change takes effect on the next call. |

### Cases, investigation and confirmation

Code: [workspace.py](../../src/backend/api/routes/workspace.py), [investigation.py](../../src/backend/api/routes/investigation.py), [resolution.py](../../src/backend/api/routes/resolution.py), [recovery.py](../../src/backend/api/routes/recovery.py).

| Operation | Inputs, outputs and errors |
|---|---|
| `GET M/workspace` | **ACT.** Add `?work=1` to receive `work`, which includes assignments, improvement tasks and recipients. |
| `GET M/queue`, `GET K` | **READ.** Queue and lifecycle state: `status`, `deadline`, `proposal`, `approvals`, `handoff`, `progress`, `outcome`. |
| `GET M/ai-progress` | **ACT.** Returns `pending`, `failed`, `ai`, `rules`, `review.passed`, `review.held` and `monitoring`. Periodic monitoring only reruns reconciliation. It does not call the model. |
| `GET K/investigation` | **READ.** Existing report and confirmations. Each proposed payment match includes `checks.recheck` (reconciliation rerun result and number of alternative matches tested) and `checks.clock` when the transaction time is available. Returns 404 if there is no report yet for this snapshot. |
| `GET K/questions`, `GET K/trace` | **READ.** Questions for the accountant and a trace from order through payment collection, batch, bank and ledger, with supporting document IDs. |
| `POST K/disposition` | Optional fields: `corrected_code`, `note` of up to 2,000 characters, `save_as_knowledge`, `evidence_status` (`reported_remittance`, `reviewed_original`), `reviewed_version`. |
| `POST K/lesson` | **ACT.** A named accountant teaches the agent how to solve a case it could not resolve. Send `release_id`, `note` describing the identifying signs, `links[]` listing the matched payments and transactions, and `reach` specifying the scope of application. Returns `status`: `ready` (with `item` awaiting confirmation), `needs_sign` (with `ask`), `duplicate`, `conflict`, `not_helpful` (the agent still could not reproduce the accountant’s answer on a rerun), `not_tested` (the AI did not respond, so the lesson could not be tested and was not saved) or `already_solved`. `missed` describes what the agent overlooked. The lesson is used only after a call to `POST M/knowledge/{id}/confirm`. 400 `invalid_lesson`, 409 if the snapshot has changed. |
| `GET K/note` | **ACT.** Short note: `pending`, `confirmed`, `review`, `degraded`, `note`, `source`. |
| `POST K/propose` | **ACT.** The request body must be empty because the amount comes from the snapshot. `proposal` includes `action_code`, `action_kind`, `recoverable_vnd`, `amount_basis`, `rationale`, `evidence_checklist`, `draft_package`, `valid_actions`, `approval_requirement`, `decision_review`. |
| `POST K/revise` | **ACT.** Send `version`, `message` to revise the draft letter. This creates a new version that must be checked and signed again. |
| `POST P/reject` | **ACT.** Send `version`, `note`. Returns `approval` with `decision: "reject"`. |
| `POST K/progress` | `status` accepts `submitted`, `partner_acknowledged`, `partner_requested_evidence`, `partner_declined`, `partner_reported_paid`, `no_response`. Optionally add `handoff_id` and `release_id`, with `credit_ref` to identify a credit entry. A report from the partner does not close the case. |
| `GET K/audit` | **READ.** Use `?version=1` to filter by proposal version. Each row contains `actor`, `action`, `subject_ref`, `detail`, `at`. |
| `GET K/similar` | **READ.** `?k=` ranges from 1 to 50. Returns `similar_cases[]` as context, not evidence. |
| `POST M/assignments`, `GET M/assignments/{id}` | An accountant assigns a case or shift to another accountant at the same store. Send `release_id`, `version`, `recipient`, `note` of up to 350 characters, `case_key`. For a case, add `case_version`, `due`. For a shift (`case_key` is `shift`), add `start`, `end`, `basis`, `group`. GET returns `history`. |

Three types of proposal outcome, all from the run above:

| Case | `status` | Action | Amount to claim or refund | Signatures |
|---|---|---|---|---|
| ORD-02186 | `watching` | `wait_and_recheck`, scheduled for 4 Dec 2026 | VND 0 | 0 |
| ORD-00655 | `awaiting_approval` | `request_evidence`, scheduled for 3 Dec 2026 | VND 0 | 1 |
| ORD-00047 | `awaiting_confirmation` | `claim_cod` | VND 418,460 | 1 |

### `GET K/export`

**ACT.** Exports an internal copy without sending it. Code: [exports.py](../../src/backend/api/routes/exports.py). All five parameters are required: `format`, `release_id`, `version`, `status`, `signatures`. `version` is the proposal version (0 if there is no proposal yet), and `signatures` is the number of signatures currently displayed.

| `format` | Response |
|---|---|
| `print` | `html` for printing |
| `xlsx`, `zip` | `filename` and Base64-encoded `content` |
| `partner` | Package for the partner, with signatures, ledger and internal notes removed. Export is available only when all required signatures are in place. |

Returns 400 if a parameter is missing. Returns 409 if the status or signatures have changed.

### Source data import

**ACT.** Code: [source_files.py](../../src/backend/api/routes/source_files.py), [source_import.py](../../src/backend/api/routes/source_import.py). Accepts `.xlsx` or UTF-8 CSV files up to 2 MiB after decoding. Errors in the file return **HTTP 200** with `errors[]`, so the client must read `errors` and `can_apply`.

| Operation | Inputs, outputs and errors |
|---|---|
| `POST M/source-import/files` | `filename` and `file.data` (Base64). Saves the table for reference without changing the reconciliation figures. Returns `file`, `duplicate`. |
| `GET M/source-import/files`, `…/files/{id}` | List of tables and an individual table paginated at 20 rows per page, with `q`, `column`, `sort`, `dir`, `page`. |
| `GET M/source-import/catalog` | Source types and required fields. |
| `POST M/source-import/inspect` | Automatic: `{"auto": true, "file": {"data": "…"}}`. Returns `source`, `mapping`, `count`, `cutoff`, `release_id`. Manual: `file` contains `source`, `data` and optionally `sheet`. |
| `POST M/source-import/preview` | Automatic: add `release_id`. Manual: `release_id`, `cutoff`, `files[]` with `mapping`. Returns `summary`, `changes`, `errors`, `can_apply`, `preview_id`. |
| `POST M/source-import/apply` | Same as preview, with `preview_id` added. For manual imports, also add `confirm: true`. Returns `applied`, the new `release_id`, `projection_pending`. |

Automatic mode only appends new rows. It does not overwrite existing rows. Column matching uses rules. For manual imports, send `suggest: true` to have the model suggest matches for unmatched columns. The model receives only column names from the catalogue, not row data. For refund evidence, use `M/receipts/*` in the examples section.

### Orders, payment channels and improvements

Code: [channel_review.py](../../src/backend/api/routes/channel_review.py), [strategy_tracking.py](../../src/backend/api/routes/strategy_tracking.py), [owner.py](../../src/backend/api/routes/owner.py). Payment channel reviews run entirely on rules (`source: "rules"`, `rule_version: "channel-review.v2"`).

| Operation | Inputs, outputs and errors |
|---|---|
| `GET M/orders` | **READ.** Filters: `q`, `state`, `channel`, `cause`; pagination: `page`, `size` up to 200; `view=ledger`; `sort` is `expected`, `received` or `books`. Returns `total`, `pages`, `rows[]`. |
| `GET M/channels` | **READ.** Metrics by channel, data coverage and non-sales bank credits. `?view=owner` returns a summary, including `matching` for each channel: `received` (full receipt rate), `matched`/`total` (full match rate), `excluded[]` (`order_id`, `reason`) and `unmatched[]`. |
| `GET M/recommendations` | **READ.** `recommendations[]` and `suggestions[]`. `?view=owner` returns `items[]` with `decision`, `rationale`, `metrics`, `scenarios`, `options`, `questions`, plus `version`. |
| `POST M/recommendations/suggest` | ACC sends a suggestion (`action: "send"`, `id`, `release_id`, `note` up to 500 characters). The business owner marks it as seen (`action: "seen"`, `id`, `release_id`). |
| `POST M/recommendations/assign` | OWNER assigns a task: `task_id`, `expected_version`, `release_id`, `recipient`, `due`, `version`. |
| `POST M/context` | OWNER saves the store's goals and conditions: `expected_version`, `answers`. Returns `status`, `version`. |
| `POST M/strategy/select` | OWNER selects a decision still listed in the channel's `options`: `expected_version`, `channel`, `decision`. This only records the decision. It does not change the live channel. |
| `GET M/strategy/trials`, `POST …/trials/compare` | **ACT.** Retrieve pilots or compare two periods using `release_id`, `channel`, `method`, `days`, `start`. Returns `metrics.before`, `metrics.after`, `metrics.complete`. |
| `POST M/strategy/trials` | OWNER starts, pauses, resumes or stops a pilot: `release_id`, `version`, `action`, `channel`, `confirmed: true`. To start a pilot, also include `method`, `start`, `days`, `selection_version`. |
| `POST M/strategy/trials/time` | OWNER sends `release_id`, `version`, `channel`, `confirmed: true` and `minutes` containing `before`, `after` or both, in whole minutes. Returns `options[]`, `trials[]`, `release_id`, `as_of`. |

### Business owner dashboard and consent

Code: [owner.py](../../src/backend/api/routes/owner.py). All endpoints are **OWNER**.

| Operation | Inputs, outputs and errors |
|---|---|
| `GET /api/owner/dashboard` | `merchant_id` is optional. `period` accepts `28d` (default), `90d`, `7d`, `3d`, `1d`. Returns `totals`, `channels`, `position`, `discrepancies`, `issues`, `recovered`, `bank_credits`. `position` is calculated as at the cut-off date, regardless of the period. |
| `GET /api/owner/approvals` | Proposals awaiting a second signature and amendments awaiting approval. Each item contains `amount_vnd`, `confirmation`, `first` (the signatory at step 1), `evidence_refs`, `decision_review`. |
| `GET M/owner-history` | Recent decisions, including `title`, `actor`, `at`. |
| `POST M/bank-credits/{statement_id}/source` | Classify a bank credit entry: `release_id`, `expected_version`, `source` set to `owner_funding` or `unidentified_credit`. |
| `GET M/consent` | `purposes[]` with the current version and record, plus `history[]`. |
| `POST M/consent` | `purpose` is `financing_share` or `bank_service_offer`, `action` is `grant` or `revoke`, `expected_version`. Returns the new `version` and `record`. A version mismatch returns 409. |
| `POST M/consent/preview` | `purpose`, `expected_version`, `release_id`. Returns 403 `consent_required` if consent has not been granted or has been withdrawn. |

The sharing preview lists field names only. It does not send any data externally:

```json
{"purpose": "financing_share", "version": 1, "fields": ["merchant_id", "as_of", "verified_revenue_vnd"], "shared": false, "simulated": true, "…": "…"}
```

### Policies and amendments by case

**ACT.** Code: [policy.py](../../src/backend/api/routes/policy.py). The [Policy Engine](../components/c12-policy-engine.md) uses rules to perform lookups.

| Operation | Inputs, outputs and errors |
|---|---|
| `GET K/policy` | Each item in `claims[]` contains `title`, `answer`, `sources`, `missing`, `status`, `lookup`. `lookup` is `resolved`, `not_found`, `expired`, `not_effective`, `conflict` or `unknown`. Also includes `policy_citations`, `amendments`, `references`. |
| `POST K/policy/extract` | `release_id`, `source_kind`, `format`, `content`. Returns `candidates[]`, `skipped`, `warnings`. Does not save the source. |
| `POST K/policy/amendments` | Submit an amendment: `release_id`, `contract_id`, `document`, `reference`, `excerpt`, `effective_from` and at least one condition. Returns an `amendment` awaiting approval. Add `reference_only: true` to save the citation for reference only. |
| `GET M/policy/amendments` | List of amendments and the scope of their impact. |
| `POST M/policy/amendments/{id}/decision` | `version`, `decision` set to `approve`, `reject` or `retire`, `note`. Returns 403 if the author tries to approve their own amendment. |

### Policy sources for a store

**ACT**, except for approval, which is **OWNER**. Code: [policy_sources.py](../../src/backend/api/routes/policy_sources.py). Requires a named user session and accepts no query parameters. Approved documents are used for citations. Changes to conditions, rights or amounts still require a separate amendment.

| Operation | Inputs, outputs and errors |
|---|---|
| `GET M/policy/sources` | `contracts`, `sources`, `external_sources`, `can_review`, `without_reviewer` and three availability flags: `remote_available`, `vision_available`, `cloudflare_ocr`. |
| `POST M/policy/sources` | One of the three formats below. Returns `source`, `duplicate`. |
| `GET …/sources/{id}/original` | `filename`, `sha256`, Base64-encoded `content`. Returns 409 `original_mismatch` if the stored copy does not match the hash. |
| `GET …/{id}/transcript`, `GET …/{id}/versions/{id}` | Text by page and region, with coordinates. The current version also includes a history and a draft for the editor. |
| `GET …/{id}/pages/{id}` | Image of a single page. Page numbering starts at 1. |
| `POST …/{id}/draft` | Save a draft correction without applying it. Send `sha256`, `version`, `release_id`, `draft_version` (0 for a new draft) and `regions` for each page. Optionally include `contract_id` and `reason` (up to 300 characters). Returns `draft_version`, `actor`, `at`. |
| `POST …/{id}/compare` | Reread a clause (`clause_id`) or a scanned region (`region`, `sha256`) for comparison. Include `release_id`, `version`. Returns `second_read`. Does not apply corrections automatically. |
| `POST …/{id}/corrections` | Apply a correction: `version`, `sha256`, `release_id`, `regions` or `texts`, `contract_id`, `compared: true`. Increments the version and awaits reapproval. |
| `POST …/{id}/review` | Review the full document: `release_id`, `version`, `sha256`, `decision` set to `approve_document` or `return_document`, `compared`, `checked`, `note`. Review a single passage: `clause_id` with `approve` or `reject`. The approver must be different from both the uploader and the editor. |

Three forms of `POST M/policy/sources`:

1. Internal PDF: `release_id`, `filename`, Base64-encoded `content`. The API automatically matches the document to a contract. If no match is found, `contract_id` is `null` and the document is not yet used as evidence.
2. Registered public page: `release_id`, `contract_id`, `external_id`. Arbitrary URLs are not accepted.
3. Manual entry: `release_id`, `contract_id`, `title`, `source_kind` (`private_contract`, `public_policy`), `format` (`text`, `pdf`, `xlsx`), `content`, `allow_remote`.

**Limits.** Maximum per file: 2,000,000 bytes, 50 pages, of which up to 10 require OCR, 200,000 characters and 40 passages. The model checks up to 12 procedural passages selected by filtering and does not receive the entire file. Set `FINORA_POLICY_PROCEDURE_CHECKS=0` to disable this check. Rereading a region using an external service is described in [cloudflare-ocr.md](../quality/cloudflare-ocr.md).

**Specific errors.** 400 `no_readable_text` or `no_clauses` for manual entry. 502 `source_unavailable` if the public page cannot be read. 503 `unavailable` if the reader is busy or not yet configured.

### Business memory notes, alerts and preferences

Code: [knowledge.py](../../src/backend/api/routes/knowledge.py), [preferences.py](../../src/backend/api/routes/preferences.py). Memory notes provide context, not a substitute for evidence.

| Operation | Inputs, outputs and errors |
|---|---|
| `GET M/knowledge`, `GET M/business-profile` | **READ.** Filter by `status`, `tier`, `as_of`. Returns `items`, `degraded`, or `profile`. |
| `POST M/knowledge/notes` | **ACT.** `statement`, optional `valid_to`, plus `case_key` or `subject`. Returns `item`. |
| `POST M/knowledge/{id}/…` | **ACT.** `confirm`, `revise` (requires `edits`), `reject` (`reason`) or `withdraw`, all with `version`. |
| `GET M/alerts` | **READ.** Accountants see all alerts. Business owners see only escalated alerts or major incidents involving customer funds. |
| `POST M/alerts/{id}/escalate` | The accountant escalates an alert to the business owner. |
| `GET` and `POST M/work-preferences` | Preferences for the current account. Accountants send `reading` (`standard`, `guided`, `proof`), business owners send `alert_vnd`. Both include `version`. |

### Demo-only operations

| Operation | Inputs, outputs and errors |
|---|---|
| `GET K/capture-replay` | **ACT.** Replay payment captures for an order. For ORD-00373: TXN-000362 matches the order, TXN-000363 is an excess payment of VND 931,000. |
| `POST /api/demo/post-cutoff` | **ACT.** `merchant_id`, `case_key`. Returns `simulated: true` and a hypothetical `outcome` after the cut-off date. |
| `GET K/book-adjustment` | **ACT.** Preview a book adjustment in Finora: `available`, `can_apply`, `reason`, `rows[]`. |
| `POST K/book-adjustment` | For the accountant who signed at step 1, once both signatures are in place. Send `version`, `release_id`. Creates a new demo snapshot without writing to external accounting software. |

## Scope of verification

- The [inventory test](../../tests/backend/acceptance/test_api_inventory.py) checks the routing table against the live registry.
- The JSON examples come from the local run described above. The version using real AI is evaluated separately in [evaluation.md](evaluation.md).
- PDF reading, OCR, successful file import and `POST K/book-adjustment` are described based on the source code. They were not rerun this time.
