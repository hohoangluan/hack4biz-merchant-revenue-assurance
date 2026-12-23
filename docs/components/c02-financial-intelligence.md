# C02 · Financial Intelligence

## Purpose

Answers three questions for accountants: "How much should we receive for each order, and on what date? How much have we received? What caused the difference?" This is Finora's core financial calculation engine. It runs entirely in code and does not call an AI model. The same input always produces the same result.

Source code: [`src/backend/financial_intelligence/`](../../src/backend/financial_intelligence/). The main function is in [`engine.py`](../../src/backend/financial_intelligence/engine.py).

## What it decides and what it does not decide

| Decides | Does not decide |
|---|---|
| Net amount, due date, grace period, overdue status | What action to take (C05) |
| Matching transactions, payout statement lines, settlement batches and bank statements | Who approves (C11) |
| Findings, obligations and causes with sufficient evidence | Hypothetical scenarios (C08) |
| Metrics by channel | Channel recommendations (C07) |

## Inputs and outputs

`evaluate(ctx: EvaluationContext) -> FinancialStateRelease`. `EvaluationContext` includes the C01 snapshot, the C12 `PolicySnapshot` and the cut-off date. The function does not read the clock or access the network.

`FinancialStateRelease` contains:

- `OrderState`: the amount due, the amount received, the amount still open and the payment status for each order.
- `Finding`: a finding, its cause code and supporting evidence.
- `Obligation`: who owes whom and how much.
- `ImpactItem`: amounts by category, such as store shortfalls, refunds due to customers, funds in transit and ledger mismatches. Amounts from different categories must not be added together.
- `Allocation`: which amounts have been assigned to which orders.
- `VerificationTask`, `metrics`, coverage and self-check results.

Only a `current` run can become the active release. `replay` and `restatement` are for review only.

## Rules

Requirements: [BR-01](../brd/brd.md#br-01), [BR-02](../brd/brd.md#br-02), [BR-03](../brd/brd.md#br-03), [BR-04](../brd/brd.md#br-04).

| Code | How the code calculates it |
|---|---|
| R02 | Net amount = sales base + shipping paid by the customer + marketplace subsidy − processing fee − commission − deductions − shipping paid by the store. Fees in bps are rounded up at half a dong for each component separately: `(amount × bps + 5000) // 10000`. |
| R03 | Business days are Monday to Friday, except 2 Sep 2026. Transactions at or after the cut-off time are moved once to the next business day. For COD, add 7 business days from the time the order was placed. The grace period is 1 business day. A payment is overdue only if the cut-off date is after the grace period ends. Recheck on the next calendar day. |
| R04 | Tolerance is VND 0. Direct bank transfers are considered only if the bank date falls between D and D+5 and the match is unique in both directions. The payer's name only narrows down the candidates. If several possible matches fit, create a verification task. Each payment line is allocated only once. If a transfer could match several orders awaiting payment, open an `ENG_AMBIGUOUS_MATCH` case for each order, mark it as suspected and allocate the transfer to none of them. |
| R05 (books) | Check the receivables subledger against the general ledger (`BK-GL-01`). If the subledger is correct but the entry has the wrong amount or account, open an `ENG_BOOKS_MISMATCH` case for a book correction. Do not claim more money (AC-K1.2). Skip the check if the subledger was updated after the last entry. |
| R05 | The amount still due to the customer = the excess amount collected − completed refunds, calculated separately for each charge. A pending refund instruction does not reduce this obligation. If a refund instruction is still pending or the evidence conflicts, the new proposed refund amount is 0. |
| R06 | 22 codes from `reference/root_causes.csv` and `ENG_*` codes for missing sources or cases that cannot yet be explained. Certainty levels: `verified`, `suspected`, `unknown`. |
| R10 | Full receipt rate, full match rate with the orders left out of the receipt rate (`rail_evidence.py: channel_matching`), effective fee, P50 and P90 payment speed, on-time performance, and ageing of open amounts in bands of 0–5, 6–20 and over 20 business days after the grace period. Payment speed is measured from the starting date after adjustment under R03. |

**Examples that can be checked by hand** (observed in the organisers' data):

- ORD-00047: The carrier collected VND 436,000. Fees were VND 6,540 + VND 11,000 = VND 17,540, leaving VND 418,460. Due on 14 Sep, with the grace period ending on 15 Sep. Overdue.
- ORD-02186: VND 134,000 − VND 13,010 = VND 120,990. Due on 2 Dec, with the grace period ending on 3 Dec. Not yet overdue. Recheck on 4 Dec.
- ORD-00373: The customer was charged twice and is due a refund of VND 931,000, with no deduction for the payment gateway fee.

**Cases.** `case_refs` groups findings into cases. The key is the order ID, `BOOKS-<mã>` for a group of ledger mismatches, or `BATCH-<phiên>` for a settlement batch.

**Cards not yet identified as domestic or international.** The code tries to identify the payment route by matching the fee. If there is no match, it uses the domestic fee schedule in Appendix A of the case brief and explicitly records this as an assumption.

**Trial reconciliation.** The Investigation Agent proposes a possible payment match. C02 reruns reconciliation on a copy using the `assumed` parameter of [`matching.build_index`](../../src/backend/financial_intelligence/matching.py). Releases never use this parameter, so trial results do not enter the books or change the baseline. See [C03](c03-ai-verification.md) for how to use it.

## Errors and fallback

- If a source is missing or does not cover the full period, the result is "unknown" (`null`), not 0.
- `check_integrity` checks for duplicate allocations, incorrect totals and amounts with no source. If a check fails, it raises `IntegrityFailure`. The new release is not published, and the previous release remains active.
- If two sources conflict, retain evidence from both and lower the certainty level to `suspected`.

## Testing

- [`tests/backend/financial_intelligence/`](../../tests/backend/financial_intelligence/): `test_demo_situations.py`, `test_forecast_practice.py` (the organisers' practice set), `test_full_dataset_invariants.py`, `test_metamorphic.py`, `test_refund_matrix.py`, `test_rail_evidence.py`, `test_degradation.py`, `test_customer_and_settlement.py`, `test_run_modes.py`, `test_contract_metrics.py`, `test_general_ledger.py`, `test_review_analytics.py` and `worked_examples/`.
- [`test_recheck.py`](../../tests/backend/investigation/test_recheck.py): tests when the books close and when they stay open in a trial reconciliation, and checks that the release does not change.
- [`test_cases.py`](../../tests/backend/contracts/test_cases.py): case grouping and certainty levels.

## Limitations

- The holiday calendar contains only 2 Sep 2026, as specified in the case brief. Production use requires a full calendar.
- The primary case code is selected in a fixed order in `EngineConfig`, with no reordering by deadline or amount.

## Change history

- 23 Dec 2026: Added `matching` to each channel of the owner summary: the full match rate over all orders, the full receipt rate, and the excluded and unmatched orders. It is computed when the summary is read. The release data contract is unchanged.
- 23 Dec 2026: Added the `assumed` parameter for C03 trial reconciliation. The release data contract is unchanged.
- 22 Dec 2026: Corrected the R05 description to match `customer_balance.py`. A pending refund instruction blocks a new proposal but does not reduce the amount still due to the customer. The data contract is unchanged.
- 22 Dec 2026, engine `c02-core-0.5.0`: added DX-TRF-03. Opens a case when a delivered order is still awaiting a bank transfer and there is a nearby unallocated bank credit. If only one credit matches the amount but it names someone else, the engine does not match it automatically.
- 22 Dec 2026, engine `c02-core-0.4.0`: added checks against the ledger and cases for transfers received against multiple orders. Settlement speed is measured from the original date under R03.
- 22 Dec 2026: rewrote the document to reflect the code currently running and merged the L3 documentation with the verification plan.
