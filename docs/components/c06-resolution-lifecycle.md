# C06 · Resolution Lifecycle

## Purpose

Answers the question: "What stage is the case at, what should be done first, and when can it be closed?" C06 maintains case status, orders the queue, creates simulated handoff receipts, tracks responses and closes cases when there is evidence.

Source code: [`src/backend/resolution/`](../../src/backend/resolution/), transition table in [`lifecycle.py`](../../src/backend/resolution/lifecycle.py), periodic checks in [`api/case_monitor.py`](../../src/backend/api/case_monitor.py).

## What it decides and what it does not decide

| Decides | Does not decide |
|---|---|
| Valid next step, queue order | Amount still open (C02) |
| Close or reopen based on evidence | Who can sign and how many signatures are required (C11) |
| Assign work and hand off cases between accountants | Send requests to partners |

## Inputs and outputs

- `sync_cases`, `queue`, `approve`, `reject`, `handoff`, `report_progress`, `evaluate_outcomes`. Status is stored in Z6.
- `HandoffRecord` has a `HOF-…` code and a simulation label. It states explicitly that Finora does not actually send the request.
- API: `GET .../queue`, `POST .../approve`, `/reject`, `/handoff`, `/progress`, `GET .../audit`.
- Events: `HandoffRecorded`, `CaseReopened`, `CaseOutcomeRecorded`.

## Rules

Requirements [BR-11](../brd/brd.md#br-11), [US-M4](../brd/brd.md#us-m4), [US-M10](../brd/brd.md#us-m10), and rules R07 and R13.

### States and transitions

| From | To |
|---|---|
| `open` | `proposed`, `resolved` |
| `proposed` | `awaiting_confirmation`, `awaiting_approval`, `watching`, `no_action`, `resolved`, `reopened` |
| `awaiting_confirmation` | `awaiting_approval`, `proposed`, `resolved`, `reopened` |
| `awaiting_approval` | `approved`, `rejected`, `proposed`, `resolved`, `reopened` |
| `approved` | `sent_simulated`, `handed_off`, `awaiting_approval`, `proposed`, `resolved`, `reopened` |
| `sent_simulated`, `handed_off` | `awaiting_response`, `resolved`, `reopened` |
| `awaiting_response` | `resolved`, `reopened` |
| `watching`, `no_action` | `proposed`, `resolved`, `reopened` |
| `rejected` | `proposed`, `resolved`, `reopened` |
| `resolved` | `reopened` |
| `reopened` | `proposed`, `resolved` |

A transition not listed in the table throws `InvalidTransition`. `awaiting_confirmation` means the proposed action has been drafted but the accountant has not yet confirmed the cause.

### Queue (R07)

Group 1 covers customer funds of any amount. Group 2 covers marketplace penalties and card disputes with an unknown due date or no more than 2 business days remaining. Group 3 covers everything else. Within each group, unknown due dates come first, then earlier due dates, then larger amounts, and finally case ID.

### Handoff and responses

1. **One request, one receipt.** Calling again with the same request returns the same code (AC-H2.6).
2. **Recheck before handoff:** cause confirmation, signatures, signatory roles, data version, terms, Decision 2 and deadline.
3. **Six responses are recorded by the accountant:** `submitted`, `partner_acknowledged`, `partner_requested_evidence`, `partner_declined`, `partner_reported_paid`, `no_response`. Responses do not reduce the amount still open.
4. **Partial payment.** The amount still open is reduced by the allocated bank credit. The case stays open (AC-M10.1).
5. **The partner declines.** The case returns to investigation. The amount still open and the previous handoff are retained. The accountant must review and reconfirm the cause before signing a new request (AC-M10.2). A customer refund request is only considered failed if there is a record of a failed refund.
6. **The partner does not respond.** After 5 business days from handoff, or on the contractual due date if earlier, the case returns to the to-do list with the title “Nhắc đối tác” (Remind partner) and the name of the person it is escalated to (AC-M10.3). Finora does not send messages automatically.

### Closing and reopening

- A case is closed only when C02 finds sufficient evidence that the action was carried out. A simulated receipt does not count as a recovery. The demo's evidence replay button can close a case with a simulation label and a recovered amount of 0.
- The outcome is recorded as one of three types: funds received without intervention, funds received after intervention, or directly linked recovery.
- A case is reopened when the obligation reappears, the transaction is reversed (AC-M10.4), a refund fails, the review date is reached, the data version for the proposed action changes, or the assessment of the cause changes.

### Periodic checks

The backend process runs every `FINORA_MONITOR_SECONDS` seconds. The default is 300, and 0 disables it. Each run checks cases due for review, closes them when there is evidence, reschedules the review if the grace period has not expired, and reopens them if there is a reversal. The business date is based on data coverage, not the system clock. The run does not call a model, sign or hand off cases.

## Errors and fallback

- If two people act at the same time, the older version is rejected. Nothing is overwritten.
- Signatures, status, log entries and events are written in a single transaction. If an error occurs partway through, nothing is saved.
- If a periodic check fails, the retry interval backs off by 1, 2, 4, then 8 runs. The failure is visible to the user, not hidden.

## Testing

- [`test_resolution_domain.py`](../../tests/backend/resolution/test_resolution_domain.py): transition table and reopening.
- [`test_partner_response.py`](../../tests/backend/recovery/test_partner_response.py): partner refusal, no response, and cause corrections by the accountant.
- [`tests/backend/api/`](../../tests/backend/api/): `test_case_flow.py`, `test_case_monitor.py`, `test_handoff_audit_matrix.py`, `test_receipt_recovery.py`, `test_daily_work.py`, `test_owner_results.py`.
- [`test_demo_workflow.py`](../../tests/backend/e2e/test_demo_workflow.py): four end-to-end demo cases.

## Limitations

- There is no combined carry-forward report for multiple cases yet (AC-K2.2). Cases are currently exported individually and tasks are assigned to individuals.
- Handoff is always simulated. An authorised person carries out the action outside Finora.

## Change history

- 22 Dec 2026: added a return to investigation when the partner declines and a reminder after 5 business days. The queue is ordered by actual due dates.
- 22 Dec 2026: rewrote the document to reflect the running code, adding `awaiting_confirmation` and periodic checks.
