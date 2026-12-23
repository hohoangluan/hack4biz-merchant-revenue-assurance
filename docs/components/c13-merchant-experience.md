# C13 · Merchant Experience

## Purpose

Each role opens Finora to answer a different question. The accountant asks: "Which items need attention today and why?" The business owner asks: "Where is the money, what do I need to sign, and which channel should I change?" C13 displays the finalised data and captures users' decisions.

Source code: the interface is in [`src/frontend/public/`](../../src/frontend/public/), the API in [`src/backend/api/`](../../src/backend/api/), and the code that prepares screen data in [`src/backend/presentation/`](../../src/backend/presentation/).

## What it decides and what it does not decide

| Decides | Does not decide |
|---|---|
| Order, wording and level of detail on screen | Amounts and causes (C02) |
| Login sessions and errors shown to users | Permissions and number of signatures ([C11](c11-trust-governance.md)) |
| Contents of exported cases | Proposed action ([C05](c05-recovery-agent.md)) |

## Inputs and outputs

- The browser calls `/api/*` on port 8080. [`server.mjs`](../../src/frontend/server.mjs) forwards requests to the backend on port 8000.
- `presentation/accountant.py`, `owner.py`, `owner_position.py`, `owner_work.py`, `journey.py`, `evidence.py` prepare the data for each screen from the finalised snapshot and Shared State.
- `case_note`: a short note written by AI for a case.
- `GET .../export`: case in XLSX or ZIP format.
- The business owner's goals and limits are stored in Z8.

## Rules

Requirements [US-H1](../brd/brd.md#us-h1), [US-H2](../brd/brd.md#us-h2), [US-H4](../brd/brd.md#us-h4), [US-V1](../brd/brd.md#us-v1), [BR-08](../brd/brd.md#br-08).

**Accountant screens**

| Screen | What the user does |
|---|---|
| Tổng quan (Overview) | See what needs attention today and check the cash position |
| Đối soát (Reconciliation) | Open individual orders to review amounts, evidence, investigation results, assessments and proposed actions, then sign and hand off |
| Theo dõi (Follow-up) | Record partner responses and see when to check again |
| Nguồn dữ liệu (Data sources) | Import files, read contracts and view versions of the terms |
| Cải tiến vận hành (Operational improvements) | Review recurring errors and assigned tasks |

**Business owner screens**

| Screen | What the user does |
|---|---|
| Tổng quan (Overview) | See amounts received, in transit and still missing by store and channel. Classify bank credits whose source is unclear |
| Hộp duyệt (Approval inbox) | Read the supporting evidence and sign or reject proposed actions |
| Tiến độ xử lý (Case progress) | Track cases after signing |
| Phân tích cửa hàng (Store analysis) | Compare stores |
| Cải tiến vận hành (Operational improvements) | Answer questions about channels, review recommendations and assign tasks |
| Nguồn dữ liệu (Data sources) | Read and approve terms |
| Quyền dữ liệu (Data permissions) | Grant and withdraw consent and preview data fields |
| Permissions dialogue on the toolbar | Grant or revoke accountant access by store |

1. **The source can be opened for every figure.** Each metric shows its numerator, denominator, exclusions and order list (AC-H1.1). If the denominator is empty, the screen shows "chưa tính được" (cannot yet be calculated).
2. **One label per status.** The screen distinguishes between received, in transit, missing, refund due to the customer, lost, ledger mismatch, and undetermined.
3. **Clearly label AI-written content.** If AI output is held back or the AI does not respond, the screen uses content from the rules.
4. **Short notes.** Figures and dates in the note must match the data, and the note must then pass Decision 2. If it fails or takes more than 30 seconds, the screen shows the first two facts from the case.
5. **Evidence requests** specify the evidence, what it needs to prove, the deadline and a value of VND 0 (AC-V1.1).
6. **The copy for the partner** can only be created once enough valid signatures are in place. Finora does not send it automatically.
7. **Trial book corrections.** The demo lets users apply four types of corrections to fees, commissions and deductions to a new copy of Finora's data after two signatures. The actual ledger is unchanged.

**Sessions.** Users select one demo account: there are two accountant accounts and one business owner account. The cookie is HMAC-signed, uses `HttpOnly` and `SameSite=Strict`, and expires after 8 hours. Store-level permissions are checked on every request, so revocations take effect immediately.

## Errors and fallback

| Code | When it occurs | What the user sees |
|---|---|---|
| 400 | Invalid input | A message saying the input is invalid |
| 401 | No active session | The account selection screen |
| 403 | Insufficient permissions or a second attempt to sign | The reason for rejection |
| 409 | The version on screen is out of date, confirmation is required or Decision 2 has blocked the action | A prompt to reload or check again |
| 503 | The data store is inaccessible | A prompt to try again, with no provisional figures shown |

Read-only screens remain available while the AI is running. `GET .../ai-progress` shows the current step.

## Testing

- Interface: [`tests/frontend/`](../../tests/frontend/). Files matching `*.test.mjs`, such as `accountant.test.mjs`, `owner.test.mjs` and `agent-text.test.mjs`, test the logic. Files matching `*-browser.py`, such as `approval-browser.py`, `owner-browser.py` and `session-browser.py`, open a real browser.
- [`tests/backend/presentation/`](../../tests/backend/presentation/): `test_finding_vi.py`, `test_order_journey.py`, `test_owner_channels.py`, `test_owner_position.py`, `test_plain.py`.
- [`tests/backend/api/`](../../tests/backend/api/): `test_api.py`, `test_order_status.py`, `test_dossier_export.py`, `test_book_adjustment.py`, `test_owner_results.py`, `test_store_access.py`.

## Limitations

- Users select a demo account instead of signing in. There is no multi-factor authentication yet.
- Channel operations staff do not yet have accounts. The accountant enters their responses.
- The "manager" role exists in the code with read-only access, but is not yet in the BRD.

## Change history

- 22 Dec 2026: rewritten to reflect the current accountant and business owner screens.
