# C11 · Trust & Governance

## Purpose

Answers the questions: "Who can do this? How many signatures are needed? Is AI exceeding its authority?" C11 checks permissions, signatures, consent and AI content, and handles audit logging. **This is the only place that defines the rules for the number of signatures.** Other documents refer here.

Source code: [`src/backend/governance/`](../../src/backend/governance/).

## What it decides and what it does not decide

| Decides | Does not decide |
|---|---|
| Whether to allow or deny an operation | Amount and cause (C02) |
| How many signatures are needed and whether they are still valid | Which option to choose (C05) |
| Whether AI content can be displayed, must be reviewed or is withheld | Acting in place of the person who signs off |

## Inputs and outputs

- `require(principal, merchant_id, permission) -> Role`.
- `approval_requirement`, `requirement_for`, `record_approval -> ApprovalRecord`.
- `grant_consent`, `revoke_consent`, `require_active`.
- `review` ([`decision_review.py`](../../src/backend/governance/decision_review.py)), `review_output` ([`output_guard.py`](../../src/backend/governance/output_guard.py)).
- `record_audit`. Data is stored in Z9 and in the C09 log.

## Rules for the number of signatures (R08)

Requirements: [BR-06](../brd/brd.md#br-06), [US-H2](../brd/brd.md#us-h2). Code: [`approval.py`](../../src/backend/governance/approval.py).

| Action value | No book correction | With book correction |
|---|---|---|
| Up to VND 1,000,000 (including exactly VND 1,000,000) | 1 | 2 |
| VND 1,000,001 or more | 2 | 2 |
| Undetermined | Block | Block |

1. **Add up related amounts.** The action and recipient must be the same, and the amounts must relate to the same case or obligation. Include amounts already handed off if the handoff is still valid, as well as the remaining amount. Do not count an obligation twice. Exclude failed or completed handoffs. A total above VND 1,000,000 requires two signatures (AC-H2.4).
2. **Two signatures.** An accountant signs first. The owner or another accountant signs second. Using the same account twice is rejected with `DuplicateSigner` (AC-H2.2, AC-H2.3).
3. **A request for supporting documents at VND 0** requires one signature. Scheduling a recheck requires none.
4. **Customer refunds.** The first signer enters a verified reference code that matches the original transaction.
5. **Sign again.** Existing signatures become invalid if the amount, action, recipient, supporting documents, terms, finalised version or signer's permissions change (AC-H2.5).
6. **Before signing**, an accountant must confirm the cause ([C04](c04-human-verification.md)) and Decision 2 must return a pass. Requesting supporting documents at VND 0, scheduling a recheck and taking no action do not require confirmation of the cause (R13).

Example ORD-00373: a refund of VND 931,000 is below the threshold but changes the books, so it requires two signatures.

## Permissions by role

| Permissions in code | Owner | Accountant | Manager |
|---|---|---|---|
| View | Yes | Yes | Yes |
| Investigate, assess, prepare options, sign and hand off | Yes | Yes | No |
| Confirm the cause, record partner feedback and sign first when two signatures are required | No | Yes | No |
| Select channels and grant data access | Yes | No | No |

Permissions are specific to each store. The log is append-only, masks personal information and also records significant denials.

**Consent (R09).** There are two separate purposes: `financing_share` and `bank_service_offer`. Consent is not granted by default. The owner grants and withdraws consent by version. `require_active` checks it again immediately before use (AC-H4.1, AC-H4.2).

## AI content checks

`gemini-decision-2` scores risk from 0 to 1. The highest score determines the outcome.

| Score | Outcome |
|---|---|
| Below 0.35 | Can be sent for human review if all rules have been met |
| 0.35 to below 0.80 | Stop signing. Review and prepare another version |
| 0.80 or above, missing score or no response | Block |

- **Proposed option:** score the evidence, reasoning, authority and action. If the option includes a refund, also score the refund risk.
- **Investigation reports, notes and suggested column names:** score before display. If the content does not pass, use rule-based content.
- Hard rules still block the action even if the score is 0, for example if a refund instruction is still pending.
- The result applies to the specific version and content. If the content changes, score it again. A low score does not replace a signature.
- `FINORA_DECISION2_MODE` defaults to `enforce`. `audit` and `off` are used only for comparison.

## Errors and fallback

- Insufficient permissions return HTTP 403. An outdated version returns 409 `stale_version`. A Decision 2 block returns 409 `review_blocked`.
- Decision 2 skips any server address it cannot connect to within 2 seconds and uses the next address. If the connection drops mid-request or stays silent for more than 4 seconds, it reconnects once within the same deadline of 10 seconds, then blocks. If the service reports an overload (429), it waits 1, 2 and then 3 seconds before retrying, within the deadline of 10 seconds. The accountant can still view the amount and supporting documents.
- If the first signer loses permission, the second signature is rejected and the original signature remains in the log.

## Testing

- [`tests/backend/governance/`](../../tests/backend/governance/): `test_governance.py` (exactly VND 1,000,000, with and without a book correction), `test_decision_gate.py`, `test_output_guard.py`, `test_policy_gate.py`.
- [`test_refund_matrix.py`](../../tests/backend/financial_intelligence/test_refund_matrix.py): VND 999,999, VND 1,000,000 and VND 1,000,001.
- [`test_approval_membership.py`](../../tests/backend/api/test_approval_membership.py), [`test_trust.py`](../../tests/backend/api/test_trust.py), [`test_decision_review.py`](../../tests/backend/recovery/test_decision_review.py).

## Limitations

- The demo lets users select from existing accounts and does not yet use real sign-in. The system distinguishes between accounts but does not yet detect when one person uses two accounts.
- The team chose the two thresholds, 0.35 and 0.80. They have not been calibrated to error probabilities.

## Change history

- 23 Dec 2026: in `agent-output.v8`, the `match` question now accepts indicators for each possible match. It also accepts a combined payment if only one possible match accounts for the full amount and the content mentions part of that match. Separate reconciliation code closes the books. A connection that is silent for more than 4 seconds is reopened once.
- 23 Dec 2026: in `agent-output.v7`, the `match` question accepts the invoice time and the time the money arrived as evidence, along with the result of rerunning reconciliation.
- 23 Dec 2026: the `agent-output.v6` question set adds a `match` question for investigation reports. Retry when the service reports overload.
- 22 Dec 2026: rewrote the document and brought the rules for the number of signatures together in one place.
