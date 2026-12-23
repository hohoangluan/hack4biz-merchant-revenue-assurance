# C04 · Human Verification

## Purpose

Answers the question: "Who reviewed this cause, and what did they conclude?" The accountant reads the finding and chooses to confirm, correct or reject it. This is where a person takes responsibility before any proposal is signed.

Source code: [`investigation/human.py`](../../src/backend/investigation/human.py), with the blocking check in [`governance/evidence.py`](../../src/backend/governance/evidence.py).

## What it decides and what it does not decide

| Decides | Does not decide |
|---|---|
| Whether the cause was accepted, corrected or rejected | The amount. Changing it requires new evidence so C02 can recalculate it |
| Whether a person reviewed the original evidence | The action and the signatory (C05, C11) |
| Whether to save the note as a lesson pending approval | Automatically adding the note to confirmed knowledge (C14) |

## Inputs and outputs

- `record_disposition(store, principal, case_key, disposition, ...) -> HumanDisposition`, stored in Z4b. The record includes who made the decision, when, the data version and the reason.
- `get_questions(scope, report)` combines C02's verification checks with the Agent's suggestions.
- `finding_basis(ctx, release, case)` generates a hash of the facts reviewed.
- API: `GET .../questions`, `POST .../disposition`.
- Event: `HumanDispositionRecorded`.

## Rules

Requirement [US-M9](../brd/brd.md#us-m9), rule R13.

| Choice | Condition | Result |
|---|---|---|
| `confirmed` | Accountant role | Allows signing once the other conditions are met (AC-M9.1) |
| `corrected` | A reason and a valid cause code | The case remains disputed. The only option left is to request evidence for VND 0. The evidence list and the team responsible are determined by the corrected cause (AC-M9.3) |
| `rejected` | A reason | As above, with the case referred for manual review |

1. **A decision without a reason is rejected.** Correcting or rejecting a finding without entering a reason returns `ReasonRequired` (AC-M9.4).
2. **Confirmation is tied to the facts.** Confirmation remains valid if a new data version contains the same facts. A further review is required if the facts change or the partner rejects a request that has already been sent.
3. **No signing without confirmation.** Recovery can draft a proposal in advance. Signing or handing off without confirmation returns HTTP 409 `confirmation_required`. The check runs in the same transaction that records the signature.
4. **When confirmation is not required.** Scheduling a further review, taking no action and requesting evidence for VND 0 do not affect the books.
5. **The carrier reports that it has transferred the money.** The accountant records `reported_remittance` when rejecting a COD finding. The case moves to requesting the settlement batch ID and destination account details rather than claiming the money (AC-M5.2).
6. **Removing a hold.** Someone must confirm that they reviewed the original evidence (`reviewed_original`) and add a note.

## Errors and fallback

- If the case version has changed, the system returns `stale_version`. The user reloads the case before deciding.
- If AI is not running, the accountant can still assess the case because the finding, evidence and questions come from C02.
- Notes are limited to 2,000 characters. Personal information is masked before they are saved.
- When an action is blocked for lack of confirmation, the system logs `finding_confirmation_required`.

## Testing

- [`test_finding_confirmation.py`](../../tests/backend/api/test_finding_confirmation.py): blocking signing and handoff, and confirmation remaining valid across data versions.
- [`test_evidence_gate.py`](../../tests/backend/recovery/test_evidence_gate.py), [`test_review_guards.py`](../../tests/backend/recovery/test_review_guards.py): cases that are still disputed or on hold.
- [`test_review_work.py`](../../tests/backend/api/test_review_work.py): assigning review work based on a channel recommendation.

## Limitations

- When the accountant corrects a cause code, the system saves the new code and the reason but does not yet draft a recovery proposal automatically based on that code. New evidence is required.
- There is not yet a separate queue for each verification question. Questions appear in the case.
- The demo uses an existing account and does not yet verify the identity of the person using it.

## Change history

- 22 Dec 2026: rewritten to reflect the code currently running, with a mandatory confirmation step before signing.
