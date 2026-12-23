# C12 · Policy Engine

## Purpose

Answers the questions: "Which contract applied to this order on that date? What do the terms say? What evidence is still missing before we can make a claim?". C12 uses rules to look up the answers, with sources and effective dates. The lookup does not call an AI model.

Source code: [`policy_engine/`](../../src/backend/policy_engine/) (entry point), [`policy_catalog/`](../../src/backend/policy_catalog/) (rules, parameters, playbooks), [`policy_intake/`](../../src/backend/policy_intake/) (document reading).

## What it decides and what it does not decide

| Decides | Does not decide |
|---|---|
| Applicable contract version and settlement schedule | Amount receivable and fees calculated (C02) |
| Permitted and excluded steps, with reasons | Final course of action (C05 and the signatory) |
| Whether terms read from a file are eligible for use | Right to dispute when the terms are unclear |

## Inputs and outputs

- `build_policy(snapshot) -> PolicySnapshot`: contracts, SLAs, causes and the business-day calendar for the data package.
- `PolicySnapshot.resolve(merchant, provider, method, on) -> Resolution`.
- `resolve_policy(ctx, release, case_key, amendments=...)`: answers on fees, settlement, deductions, rights, deadlines and procedures. Each answer includes the file, line ID, version, quotation and effective date.
- `test_hypothesis` provides a test for [C03](c03-ai-verification.md). `query_recovery_policy` provides permitted steps to [C05](c05-recovery-agent.md) without sending the full text of the terms.
- Stored in Z9 of [C09](c09-shared-state.md).

## Rules

Requirements [BR-11](../brd/brd.md#br-11), [US-V1](../brd/brd.md#us-v1), [US-M9](../brd/brd.md#us-m9), and rules R06 and R13.3.

**Lookup by event date.** The event date is the date the transaction was completed. If unavailable, use the initiation date. For COD, use the date the order was placed.

| Status | Meaning | How to use it |
|---|---|---|
| `resolved` | Exactly one version is in effect | May be used with a quotation |
| `not_found` | No applicable contract | Request additional information |
| `expired`, `not_effective` | A nearest version exists but applies at a different time | Name that version only. Do not apply it |
| `conflict` | Two versions are in effect | An authorised person determines which takes precedence |
| `unknown` | Not enough information | Do not substitute a guess |

**Marketplace penalties.** `penalty_decision` allows `dispute_penalty` only if all conditions are met: the penalty is based on the time of delivery to the customer, the right to dispute is clear, the deadline has not passed and the penalty line is linked to the correct order. If any condition is not met, it allows only `request_evidence` and lists the supporting documents to obtain. Deadlines within the next 2 business days are marked urgent. For example, ORD-00655 stops at requesting evidence, with a proposed amount of VND 0 (AC-M9.2).

**Contract addenda entered by accountants** ([`agreements.py`](../../src/backend/governance/agreements.py)):

1. The submitter is named and authorised to prepare the proposal. The owner approves it. Submitters cannot approve their own proposals.
2. The effective date falls within the contract term. If signed after the start date, the retroactivity clause must be cited.
3. Quotations are limited to 1,600 characters. Content containing personal data is rejected.
4. An approved addendum does not alter the finalised financial record. Earlier proposals based on the previous terms are no longer valid.

**Reading contract files.** Accepts PDF, XLSX or text files up to 2 MB. A PDF can have up to 50 pages, including 10 scanned pages. OCR runs locally. Pages with a confidence score below 0.80 cannot be applied automatically and must be checked against the original.

| Passage type | Result |
|---|---|
| Procedure with a matching quotation that passes an independent check | `auto_verified`: still only a proposal |
| Procedure approved by the owner, with different people entering and approving it | `reviewed`: may be used as guidance when preparing the case |
| Amounts, deadlines and penalty levels | Excluded from automated guidance. Must be entered as an addendum and approved by the owner |
| Scan | `needs_review`: someone other than the person who entered it checks it against the original image |
| Public page or page not yet linked to a contract | `reference_only`: for reference only |

AI is used in two places: `cx/gpt-6.1-terra` checks procedure labels against quotations, and Decision 2 scores risk ([C11](c11-trust-governance.md)). Cloudflare OCR is an additional option when enabled.

**Public pages.** Reads only the six pre-registered addresses for GHN, GHTK, J&T and Shopee in [`external.py`](../../src/backend/policy_intake/external.py). Automatic periodic checks are off by default.

<a id="tham-số"></a>

## Parameters

Defined in [`parameters.py`](../../src/backend/policy_catalog/parameters.py). These are analysis thresholds, not approval rules.

| Name | Value | Rationale | Source |
|---|---|---|---|
| `recurring_min_cases` | 2 | Requires at least two independent cases with the same mechanism | BRD section 8.9, AC-K3.1 |
| `recurring_window_days` | 30 | Limits alerts to the recent operating period | BRD section 8.9, AC-K3.1 |
| `concentration_min_n` | 10 | No alerts for groups that are too small | Team assumption |
| `concentration_wilson_z` | 1.96 | Lower bound of the two-sided 95% Wilson interval | Team assumption |
| `concentration_rule` | `wilson_lower_bound_gt_overall_rate` | The lower bound must exceed the overall rate | Team assumption |
| `major_amount_vnd` | 1,000,000 | Flags large amounts for early review. See C11 for the number of signatures | Team assumption |
| `major_includes_customer_money` | Yes | Prioritises customer money regardless of the amount | Team assumption |
| `history_cutoff` | 2026-10-31 | The historical cohort does not use later data | Team assumption |
| `similar_case_k` | 5 | Limits the number of similar cases displayed | Team assumption |
| `annual_cost_of_capital` | 0.12 | Illustrative annual interest rate for scenarios, not an observed rate | Team assumption |
| `chargeback_assumed_response_business_days` | 5 | Internal reminder schedule when the bank's deadline is missing, not a partner SLA | [Playbook](#playbook), BRD section 8.10 |
| `partner_reminder_business_days` | 5 | Reminds partners who have not responded after handoff, not a partner SLA | BRD AC-M10.3 |

## Playbook

[`playbooks.py`](../../src/backend/policy_catalog/playbooks.py) maps 22 codes in `reference/root_causes.csv` to handling steps. Each playbook lists the steps, required evidence, prerequisites and prohibited actions. A code without a playbook returns `no_action`.

| Cause | Checks before acting | Step |
|---|---|---|
| `NONE` | Matched | Do not open a case |
| `IN_TRANSIT` | Still within the deadline | Schedule a recheck. Do not make a claim or record a loss |
| `SETTLEMENT_LATE` | Overdue, not on hold, and refunds and combined transfers have been checked | Submit a trace request to the partner and schedule a recheck |
| `COD_NOT_REMITTED` | Delivered, carrier has collected payment, overdue, no open request | Claim the net amount, not the gross amount |
| `PROVIDER_HOLD` | Hold notice on file | Add the documents needed to release the hold and schedule a check |
| `CHARGEBACK` | Debit and response deadline on file | Prepare a response to the dispute |
| `PAYOUT_NETTING` | Penalty trigger, penalty amount, dispute deadline | Request supporting documents and dispute only when there is sufficient evidence |
| `DUPLICATE_CAPTURE`, `CANCEL_NOT_REFUNDED` | Original charge, no refund yet | The user refunds the customer outside Finora. Do not refund twice |
| `FEE_OVERCHARGE` | Applicable terms, excess amount | Claim only the proven excess |
| `SHIPPING_OMITTED` | Customer paid the delivery fee | Claim only the missing portion of the delivery fee |
| `PARTIAL_PAYMENT` | Amount still owed by the customer | Prompt collection of the shortfall or adjust the invoice |
| `FALSE_PAYMENT_SUCCESS` | POS and partner logs | Check the logs against each other, then collect payment again or make an adjustment |
| `CASH_DRAWER_SHORT` | Cash count record | Request supporting documents, then correct the books. Do not make a claim against the partner |
| `TRANSFER_UNMATCHED` | Candidate orders | Select the order and record the payment. Do not collect it again |
| `FEE_NOT_ACCRUED`, `STALE_FEE_SCHEDULE`, `REFUND_NOT_SYNCED`, `PLATFORM_SUBSIDY_MISSING`, `COMMISSION_NOT_ACCRUED`, `WITHHOLDING_NOT_ACCRUED`, `ORDER_MAPPING_ERROR` | Payout statement and ledger entries | Propose a book correction. Do not make a claim against the partner |
| `ENG_BOOKS_MISMATCH` (engine code) | General ledger entries, receivables subledger | Propose correcting entries posted to the wrong account or with the wrong amount |

The "send" steps are simulated handoffs. Money and books are handled outside Finora.

## Errors and fallback

- If the model does not respond, retain the original. The passage is not used and can be checked again.
- If two sources conflict, exclude both from the guidance until someone resolves the conflict.
- If the public page fails or contains incorrect content, do not save a new version.

## Testing

- [`tests/backend/policy_catalog/`](../../tests/backend/policy_catalog/): `test_policy_engine.py`, `test_automatic_intake.py`, `test_contract_documents.py`, `test_contract_reader.py`, `test_extensions.py`, `test_pdf_layout.py`, `test_second_reader.py`, `test_vpbank_reference.py`.
- [`tests/backend/recovery/`](../../tests/backend/recovery/): `test_contract_import.py`, `test_contract_workflow.py`, `test_policy_library.py`, `test_policy_review.py`.
- [`test_policy_gate.py`](../../tests/backend/governance/test_policy_gate.py), [`test_policy_monitor.py`](../../tests/backend/api/test_policy_monitor.py), [`test_policy_originals.py`](../../tests/backend/api/test_policy_originals.py).

## Limitations

- The organisers' package does not include the full contract documents. There is therefore not enough evidence to establish many of the rights to raise a dispute.
- The reader recognises common wording patterns in procedures. It does not provide legal interpretation.

## Change history

- 23 Dec 2026: Added [`evidence.py`](../../src/backend/policy_catalog/evidence.py). Each evidence item in the playbook and partner case specifies the source field that supplies it, or leaves the field blank if the evidence must be requested. The test fails if a new item does not declare the field or declares a field that does not exist. C03 uses it through `policy_engine.projections.on_file`.
- 22 Dec 2026: Rewrote this to reflect the rules-based Policy Engine and added a parameter table and a playbook.
