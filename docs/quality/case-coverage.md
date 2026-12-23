# Every case has an action, a responsible team and an approval level

**Conclusion.** The organisers’ 2,400 orders generated 550 cases. All 550 cases have a rule-based action, a responsible team and a required number of signatures. In 219 cases, payment is not yet due, so only a follow-up check is scheduled. The remaining 331 cases require a trace request, a customer refund, a book correction, a request for supporting documents or a reminder to a customer who still owes a balance.

## From order to recommendation

| Step | Result |
|---|---:|
| Orders with an expected payment amount and receipt date | 2,318/2,400 |
| Orders for which a forecast is not yet possible, with reasons recorded | 82/2,400 |
| Orders with conclusions on payment and the books, and a cause code | 2,400/2,400 |
| Cases with an action, a responsible team and an approval level | 550/550 |
| Stores with recommendations for every channel and an answer to the question about VPBank | 40/40 |
| Sales channels reviewed | 99 |

## By action

| Rule-based action | Cases | Proposed amount, VND | 0 signatures | 1 signature | 2 signatures |
|---|---:|---:|---:|---:|---:|
| Submit a trace request to the partner | 50 | 29,400,557 | 0 | 41 | 9 |
| Remind the customer to pay the balance | 18 | 1,894,000 | 0 | 18 | 0 |
| Refund the customer | 30 | 17,890,000 | 0 | 0 | 30 |
| Correct the books | 128 | 38,745,642 | 0 | 0 | 128 |
| Request supporting documents, VND 0 | 105 | 0 | 0 | 105 | 0 |
| Schedule a follow-up check | 219 | 0 | 219 | 0 | 0 |

The amount for book corrections is the value of the entries to be corrected, not money recovered. Cases requiring supporting documents carry a value of VND 0 because there is not yet enough evidence to claim or pay any money. When new supporting documents are uploaded, the rules reassess which action to take.

## By cause

| Primary code | Cases | Action |
|---|---:|---|
| `IN_TRANSIT` | 219 | Schedule a follow-up check 219 |
| `COD_NOT_REMITTED` | 25 | Submit a trace request to the partner 25 |
| `SETTLEMENT_LATE` | 25 | Submit a trace request to the partner 25 |
| `FEE_NOT_ACCRUED` | 24 | Correct the books 24 |
| `COMMISSION_NOT_ACCRUED` | 20 | Correct the books 20 |
| `TRANSFER_UNMATCHED` | 20 | Correct the books 20 |
| `PARTIAL_PAYMENT` | 18 | Remind the customer to pay the balance 18 |
| `REFUND_NOT_SYNCED` | 18 | Correct the books 18 |
| `CANCEL_NOT_REFUNDED` | 15 | Refund the customer 15 |
| `CASH_DRAWER_SHORT` | 15 | Request supporting documents, VND 0: 15 |
| `CHARGEBACK` | 15 | Request supporting documents, VND 0: 15 |
| `DUPLICATE_CAPTURE` | 15 | Refund the customer 15 |
| `FALSE_PAYMENT_SUCCESS` | 15 | Request supporting documents, VND 0: 15 |
| `FEE_OVERCHARGE` | 15 | Request supporting documents, VND 0: 15 |
| `PAYOUT_NETTING` | 15 | Request supporting documents, VND 0: 15 |
| `PLATFORM_SUBSIDY_MISSING` | 15 | Correct the books 15 |
| `PROVIDER_HOLD` | 15 | Request supporting documents, VND 0: 15 |
| `SHIPPING_OMITTED` | 15 | Request supporting documents, VND 0: 15 |
| `STALE_FEE_SCHEDULE` | 13 | Correct the books 13 |
| `WITHHOLDING_NOT_ACCRUED` | 10 | Correct the books 10 |
| `ORDER_MAPPING_ERROR` | 8 | Correct the books 8 |

## Scope of the check

- The table shows the actions selected by the **rules** at the cut-off date of 2 Dec 2026. These are also the fallback actions if the AI fails.
- The table does not prove that both AI Agents ran on every case. Results from runs with real AI are in the [evaluation report](../submission/evaluation.md).
- The number of signatures is calculated per case. When the combined value of related cases exceeds VND 1,000,000, the system requires two people to sign (R08).
- A signature is recorded only after the named approver gives approval. No case in the table is considered approved, and no payment is considered collected.

List of 550 cases: [case-coverage.csv](case-coverage.csv). To rerun: `python -B scripts/case_coverage.py --write`.
