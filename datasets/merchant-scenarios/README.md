# Finora · Extended reconciliation scenarios

**The current code matched 52/52 fixed expected results with AI off in the rerun on 22 Dec 2026.** The first run on 14 Dec 2026 matched only 25/52. The remaining 27 cases revealed business logic errors that the team has since fixed. Use `python -B -m scripts.merchant_scenarios.verify_ai --live` to test with the configured model. This command does not overwrite `results.csv`.

**52 scenarios, 56 orders, 4 simulated shops.** This dataset tests decisions that could lead accountants to issue an incorrect refund, claim money twice, overlook money already collected or wrongly attribute a difference to an order. The cut-off is 23:59:59 on 2 Dec 2026, Vietnam time. Amounts in the CSV files are in whole VND.

Open [results.csv](results.csv). Each row lists the scenario, order ID, batch ID, expected result, observed result, recommendation and figures from the supporting documents. To see directly where the money came from, open the [settlement lines](package/data/settlement_lines.csv), [batches](package/data/settlements.csv) and [bank statement](package/data/bank_statement.csv). Join records within the same shop using `settlement_id`, then match `bank_reference` to `end_to_end_id`.

## Five cases to review first

| Case | Evidence and independent calculation | First run on 14 Dec 2026 | Current result |
|---|---|---|---|
| P01 · ORD-80001 | Two QR transactions with different IDs, VND 240,000 + 360,000 = VND 600,000, exactly the order value. | Incorrectly recommended a refund of VND 360,000. | Matched both payments and recommended no refund. |
| R02 · ORD-80008 | The customer was overcharged VND 931,000. A refund of VND 300,000 was applied to the correct payment, leaving VND 631,000. | Still recommended VND 931,000. | Recommended a refund of VND 631,000. |
| R08 · ORD-80014 | VND 923,000 was collected on a cancelled order and VND 300,000 refunded. The remaining obligation to the customer is VND 623,000. | No longer recommended a refund. | Recommended a refund of VND 623,000. |
| B06 · STL-80025 | Two orders for VND 420,000 and VND 180,000. Only VND 573,000 was received for the VND 600,000 batch. The VND 27,000 difference needs checking at batch level. | Did not identify the batch-level difference. | Recorded a batch difference of VND 27,000 without allocating it to any order. |
| C03 and C04 · ORD-80034 and ORD-80035 | Both tickets are closed. C03 received VND 501,200 on 5 Nov. C04 has still not received VND 511,050. | Distinguished the two correctly. | Distinguished the two correctly. There is no evidence yet that any action led to payment. |

## Coverage measured from supporting documents

[coverage.csv](coverage.csv) gives separate counts for the organisers’ package and the additional data. Among the metrics measured, **16 conditions previously had a count of 0**. Conditions can occur together on a single order. For example, an order may be cancelled and have two refunds. This dataset includes 28 challenge cases, 16 control or boundary cases, 5 historical cases and 3 baseline cases. Some cases deliberately repeat existing behaviour to detect regressions after fixes.

| Group | Purpose | Cases | Passed on first run, 14 Dec | Passing now |
|---|---|---:|---:|---:|
| P01–P06 | Partial payments, multiple payment methods, repeated notifications, overcharges | 6 | 2 | 6 |
| R01–R12 | Customers charged twice, order cancellations, refunds in instalments, pending and failed refunds, full offset | 12 | 2 | 12 |
| B01–B11 | Bank credit shortfalls or excesses, split payments, transaction reversals, shared period items | 11 | 2 | 11 |
| C01–C10 | Cash on delivery (COD), payment deadlines, tickets, history and period fees | 10 | 9 | 10 |
| F01–F07 | Fee schedule changes, double fees, cash surpluses, stocktake discrepancies, two equally ranked orders | 7 | 5 | 7 |
| M01–M04 | Marketplace penalties, commissions, fees and subsidies | 4 | 3 | 4 |
| A01–A02 | One and two approvers at the VND 1,000,000 threshold | 2 | 2 | 2 |
| **Total** | | **52** | **25** | **52** |

These are targeted tests of C02, C05 recommendations, approval requirements and C14 history, with AI off. They do not establish system-wide accuracy, real-world frequency or recovery effectiveness. C14 was tested using historical records from 31 Oct checked against records from 2 Dec. Only history from the same shop is used to suggest supporting documents and checks. Neither a closed ticket nor a late payment proves that an intervention was effective.

- **PASS** when the result meets the specific criteria in [expected.csv](expected.csv). For example, F03 measures two obligations in C02. The first C05 recommendation may address only one of them.
- **REVIEW** when the output differs from the expected result, including cases such as B08 where the amount is correct but the explanation is wrong. Check the business logic and assumptions before making changes.
- **GAP** when no finding yet captures the batch-level differences. The evaluator’s own subtraction result is recorded separately in `observed`.

## How to read the expected results

The [index](index.csv) maps cases to orders and batches. The [expected results](expected.csv) were written independently of the Finora code. The [results](results.csv) combine these two files with the system output. All three are outside the [input package](package/data/_manifest.json). IDs are separated by `|`. Each triplet in `evidence_lines_header_bank` gives the line total, batch header amount and net amount on the bank statement, in that order.

| `check` | `expected_vnd` | `secondary_vnd` if applicable |
|---|---|---|
| receipt, late_receipt | Net amount received | |
| refund, pending | Remaining obligation to the customer after successful refunds | For pending, the permitted additional refund recommendation is 0 |
| netted, balanced | Remaining difference | |
| batch | Header amount less net amount on the bank statement | Line total less header amount |
| reversal, claim_payout, claim_cod, open_history, wait | Amount to check, trace or await according to the criteria | |
| period | Shared costs for the period | Total order value before shared costs |
| fee | Contractual amount after fees | Processing fee |
| shipping_fee, penalty_fee | Delivery payment shortfall or penalty to verify | Excess fee charged |
| drawer, drawer_tie | Expected cash balance less actual count. A negative value means a surplus | |
| commission | Commission to record in the books | Penalty to verify |
| subsidy | Subsidy not yet evident in the settlement | |
| one_approver, two_approvers | Amount subject to approval | |

Do not add up these columns to report losses. Some amounts are due to customers. Others are payments in transit, amounts to record in the books or amounts to verify.

## Rerun from the root directory

The small package is already available. Python 3.11 or later can run the evaluator without starting the application. The evaluator uses temporary memory, disables the model and overwrites `results.csv`.

```powershell
python -B -m scripts.merchant_scenarios.evaluate
python -B -m pytest -q tests/backend/evaluation/test_merchant_scenarios.py
```

To regenerate the data and the combined package, extract the organisers’ package as described in the [project README](../../README.md). The following command checks the row counts and MD5 checksums of 18 source CSV files. Omit `--combined` to regenerate only the small package.

```powershell
python -B -m scripts.merchant_scenarios.build --combined
python -B -m scripts.merchant_scenarios.coverage
python -B -m scripts.merchant_scenarios.evaluate
$env:PYTHONPATH = "src"
python -B -m backend.cli run --data var/merchant-scenarios/combined --out var/merchant-scenarios/analysis
```

The combined dataset contains 2,456 orders and 44 stores in `var/merchant-scenarios/combined`, a temporary directory ignored by Git. Read `analysis/summary.json` and `analysis/releases/MCH-901.json` in the same parent directory. The 40 original stores were checked before and after the merge. Order statuses, findings, obligations, bank statement classifications, allocations and verification tasks all remained unchanged. Demo mode and existing store access permissions retain their previous configuration. Use the original dataset when reporting the results required by the organisers.

## Sources and assumptions

The rules in [sections 4–5 of the case brief](../../docs/competition/H4B%20S1_Round%202_Topic%202_Case.pdf) allow additional simulated scenarios if the sources and purpose are stated. The mechanisms described in the references below informed the choice of cases. The references were accessed on 14 Dec 2026.

- [Square on split payments](https://developer.squareup.com/docs/commerce/scenarios/split-online-payment) informed P01–P03. [Stripe on duplicate events](https://docs.stripe.com/webhooks) informed P05 and R07.
- [Stripe on the refund lifecycle](https://docs.stripe.com/refunds) informed R02–R12. [Stripe’s payout reconciliation report](https://docs.stripe.com/reports/payout-reconciliation) provided the basis for matching batch details against transfers. The team simulated the size of the mismatches, the number of transfers and the reversals in B01–B10.
- [GHN on COD reconciliation](https://ghn.vn/blogs/thong-tin-giao-hang/doi-soat-van-chuyen-la-gi-giai-dap-thac-mac-ve-doi-soat-cod) informed the decision to separate COD amounts, deductions and funds received. Fees and scheduled payment dates come from the sandbox contracts.

All additional transactions were simulated by [catalog.py](../../scripts/merchant_scenarios/catalog.py). Provider names are sandbox labels only. The new account files, tax identification numbers and customer names are fictitious. The [generator](../../scripts/merchant_scenarios/build.py) uses the organisers’ schema and three shared reference tables, the relevant contract rows from MCH-010 with new contract and store IDs, and the existing VPBank service summary. The new package contains only household businesses. Appendix A and the sandbox contracts govern fee calculations, business days, subsidies and grace periods. Cases A01–A02 test Finora’s internal approval rule C11.

The following additional assumptions apply only to this test suite.

- Transactions with the same store, provider and transaction ID represent a single charge. The same applies to refund IDs. Refunds are linked to the correct final charge. Only the `completed` status reduces the obligation. For `pending`, wait or verify before creating a new request. The original charge fee remains unchanged.
- R12 has a settled batch with a net total of 0. The bank transfer reference and time are blank. Reversals use the same reference as the original transfer but have distinct bank statement line IDs. Cases B03 and B10 deliberately include incorrect totals in the headers. F05 deliberately includes an error in the cash difference column.
- The simulated accounting ledger records entries based on settlement details. Batch-level differences, shared expenses and cash surpluses await separate verification. They are not automatically assigned to customers. Unresolved customer overpayments are tracked in account 3387. This is a sandbox testing convention.
- When adding cases, edit [catalog.py](../../scripts/merchant_scenarios/catalog.py) and [expected.csv](expected.csv) independently, preserve the order of existing cases, rerun the commands above and update the count tests. Do not let the Agent see the answers in advance or read the results during measurement.
