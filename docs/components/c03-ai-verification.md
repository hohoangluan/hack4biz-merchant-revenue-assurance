# C03 · AI Verification: Investigation Agent and Simulation Tool

## Purpose

Answers the accountant's question: "Why is there a mismatch on this order, what evidence shows it, and what is still missing?" The Investigation Agent is one of Finora's two agents. It reads the evidence and presents hypotheses and counter-evidence. C02 still determines the amount and the level of certainty.

Source code: [`src/backend/investigation/`](../../src/backend/investigation/), prompt: [`investigation.v12.md`](../../src/backend/agents/prompts/investigation.v12.md), model: `cx/gpt-6.1-terra`.

## What it decides and what it does not decide

| What the Agent can do | What the Agent cannot do |
|---|---|
| Choose which evidence to read and which tests to run | Change amounts, dates, cause codes or levels of certainty |
| Present findings with supporting evidence, counter-evidence and gaps | Use test results as evidence |
| Draft questions for the person verifying the case | Choose an action, approve it or send it |
| Suggest which payments belong to which orders when the wording of the evidence indicates a match | Record the match. The accountant decides |

## Inputs and outputs

- `run_investigation(store, ctx, release, case_key, llm, as_of, mode=...) -> InvestigationReport`, stored in Z4a.
- `get_report` returns `None` if the finalised version, the objection or human verification status, or the terms have changed. The old report must not be reused. If the same facts are reconfirmed, the report remains valid.
- Each report records `source` (`ai` or `fallback`), the number of tool calls and `trace.stop_reason`.
- API: `GET .../investigation`, `POST .../investigation/run`.

**Nine read-only tools:** `read_trace`, `read_records`, `search_link_candidates`, `read_contract`, `read_playbook`, `search_knowledge`, `find_similar_cases`, `list_alerts`, `simulate_allocation`.

**Three layers of information are preloaded so the Agent does not have to look them up:**

| Layer | Content | Location |
|---|---|---|
| Accounting briefing | Lessons confirmed by accountants, terms applicable to the order, and how to investigate this type of mismatch | End of the system prompt, [`briefing.py`](../../src/backend/investigation/briefing.py) |
| Case | Supporting documents for the order, unallocated bank credits, other orders awaiting the same payment, and support tickets, with verbatim text except for replaced names. Up to 32 records and 14,000 bytes. Evidence not included here may still exist. The Agent can read more using the tools | [`case_file.py`](../../src/backend/investigation/case_file.py) |
| Payment trail | Each stage, with expected and actual amounts | `read_trace` |

## Rules

Requirements [BR-05](../brd/brd.md#br-05) and [US-M7](../brd/brd.md#us-m7), rule R09.

1. **Run limits.** Up to 8 tool calls, including the initial read and the test. Up to 6 rounds, with a default time limit of 75 seconds. This limit applies to a single run. A reconsideration run has its own limit. Duplicate calls are not rerun or counted again.
2. **Replace names before sending.** Names become "Người A" (Person A), "Người B" (Person B), and so on. The labels stay consistent within each case so the Agent can recognise someone paying on another person's behalf. Letters used by customers in their own wording, such as "nhà A" (household A), are not used as labels. Phone numbers, addresses, email addresses and account numbers are removed (AC-H5.2). Only the store's accountant can see the table mapping labels to names.
3. **Check again in code.** `checked_report` retains only findings that cite lines the Agent actually read. Amounts, codes and levels of certainty must match C02. If they do not, all AI-written content is discarded (AC-M7.2).
4. **Check with a second model.** Decision 2 scores the content before it is displayed. It receives the findings, quotations, up to 12 possible matches and the store's lessons. Findings that appear to contain personal information are not sent. For the rationale, see [output-check](../quality/output-check.md). Thresholds are documented in [C11](c11-trust-governance.md).
5. **Proposed payment matches** (`proposed_links`) are retained only if the payment is still unallocated, the order is still awaiting payment, the totals match exactly to the dong, **reconciliation does not report a failure** (`fails`), and there is either a verbatim quotation or a transaction time. The status always remains pending accountant review. If the store has no contract terms yet, reconciliation cannot be rerun. The result is `not_possible` with the reason `no_contract_terms`. The proposal is still retained and that reason is shown on screen.
6. **Insufficient evidence.** The report says "chưa đủ căn cứ" (insufficient evidence) and lists the supporting documents to obtain (AC-M7.1).

### Payments from carriers and marketplaces

Carriers and marketplaces combine multiple orders in one payout, deducting fees as well as refunds or return shipping charges for other orders. When there is no payout statement yet, [`scope.py`](../../src/backend/investigation/scope.py) tells the Agent how much each supporting document contributes to the incoming payment:

| Supporting document | Contribution to incoming payment | Field the Agent sees |
|---|---|---|
| Order awaiting a bank transfer | Order amount | `amount_vnd` |
| Order for which a carrier collects COD or a marketplace holds the funds | Net amount after fees | `due_vnd` |
| Completed refund on another order | Deduct the amount refunded | `taken_off_vnd` |
| Returned COD order | Deduct the carrier's shipping charge | `taken_off_vnd` |

- Only a payment that names the correct partner can settle these orders. Otherwise, the proposal is rejected with the reason `payer_does_not_fit`.
- The Agent must include all orders and deductions in the proposal. If even one dong of the difference is unsupported, leave the match open and request the payout statement.
- A refund already included in a previous payout statement must not be deducted again.

### If no match can be chosen, say what evidence is needed

When a match is left open, [`settle.py`](../../src/backend/investigation/settle.py) adds `trace.settling` to the report. This runs in code. It does not call the model or choose a match on the user's behalf.

| Field | Content |
|---|---|
| `ways` | Each possible match that accounts for the full amount: the orders paid, the deductions and the code that would appear on the evidence if the match were correct (`tell`) |
| `gap` | If no match accounts for the full amount: the closest possible match and the remaining shortfall not supported by evidence |
| `holder`, `ask` | Who holds the evidence (the sender, carrier or marketplace) and what to ask |

For example, GHN transfers VND 199,600. Two orders each have a net amount received of VND 245,100, and two returned orders each incur a shipping charge of VND 45,500. The screen shows four possible matches and the request "Xin GHN bảng kê của khoản VND 199,600" (Ask GHN for the payout statement for that payment). This is what sets Finora apart, based on the [gap in current products](../brd/research/investigation-gap.md).

### The Agent's knowledge base

Each store has its own knowledge base, stored in [C14](c14-business-knowledge.md). The model retains nothing between runs, so the code loads the knowledge base into the system prompt for each order ([`briefing.py`](../../src/backend/investigation/briefing.py)).

| Layer | Source | How the Agent uses it |
|---|---|---|
| Lesson | The accountant's explanation, confirmed by a person. A lesson on matching payments must first solve the original case again | Understand the shop's own recording conventions. Include the case numbers where the lesson helped get the right answer |
| Confirmed approach | Recorded automatically when the accountant accepts or rejects a conclusion: type of mismatch, match pattern and clues used (order ID, product name, note, slip, time) | Try this approach first. Load it only if it has been right more often than wrong |
| Similar case | Previous cases from the same shop | Look up as needed via `find_similar_cases` |
| Terms and handbook | Contracts approved by the business owner and the list of causes | Identify fees, deadlines and supporting documents to request |

The knowledge store only points to where to look. The conclusion still needs evidence from the order under review, and the possible match must still be reconciled again. If the accountant rejects the conclusion, the lesson used is temporarily suspended.

### Learning from the accountant

The accountant resolves an order the AI could not resolve, or corrects or rejects the cause and explains why. [`lesson.py`](../../src/backend/investigation/lesson.py) processes that explanation via the `POST .../lesson` API:

1. **Rewrite** as a general rule: the clue, where to find it and what it means (`lesson.v3.md`, one call, no tools). If the Agent has already worked on this order, its earlier reasoning is placed alongside the accountant's explanation to identify what the Agent missed (`missed`).
2. **Filter.** If the explanation contains an order ID, an amount or a person's name, ask what the clue was. If it duplicates an existing lesson, do not save another copy. If it contradicts an existing lesson, let the accountant choose. If a clue is not in the accountant's explanation or the evidence, use the accountant's exact wording.
3. **Solve again** using only this lesson on the same order, with the answer hidden. The Agent must produce the same match as the accountant. If it produces a different match or still leaves the order open, do not save the lesson (`not_helpful`). If the AI does not respond, report that the lesson has not been checked and do not save it either (`not_tested`).
4. **The accountant confirms.** The lesson then appears in the system prompt for orders of the same type and can be withdrawn.

When the cause of an order is corrected, there is no payment match to compare against, so the lesson is sent for confirmation with `check: unchecked`.

**Do not save rules for guessing.** Phrases such as "lấy đơn cũ hơn" (take the older order) or "ghép đại" (pick a match at random) are not clues. `lesson.v3` removes that part and adds "If two orders have this clue, leave the case open". The model is not retrained: what changes is the lesson.

**Why there is no practice step on simulated orders.** The previous version had the Agent practise on eight orders it generated itself. In a comparison run where the accountant explicitly stated the clue, the Agent got 12/12 orders of the same type and 6/6 easily confused orders right, both with and without this step. The step did not change the results, so it was removed.

When the accountant confirms a cause, that also counts as feedback. The lesson used gets credit. The approach used is recorded, and the briefing for the next order of the same type includes a section titled "Cách làm kế toán đã xác nhận đúng, thử trước" (Approaches the accountant confirmed were correct: try these first). This is the order in which to try approaches, not evidence. The conclusion still needs a quote from the evidence for the order under review. The rules for assigning credit are in [C14](c14-business-knowledge.md).

### Simulation Tool: each possible match is a hypothesis

Matching the total is not enough to show the match is correct. [`recheck.py`](../../src/backend/investigation/recheck.py) applies the possible match to a copy of the shop's ledger and **reruns the full C02 reconciliation**. Carrier and marketplace payments are modelled as payout statements based on the contracts so fees can be checked. A run takes about 1 millisecond on the set of difficult cases.

| Result is `closes` when | Reason for rejection (`problems`) |
|---|---|
| Each order receives exactly the expected additional amount and its payment status can be determined | `order_still_open` |
| The totals on both sides match to the dong | `totals_differ` |
| Fees match the carrier and marketplace contracts | `payout_differs_from_contract` |
| The outstanding amount does not increase on any other order | `other_order_worse` |
| The ledger integrity checks still pass | `books_do_not_balance` |

Missing contract terms (`no_contract_terms`) return `not_possible`: the match has not been checked, rather than rejected.

Checks run at four points:

1. **Before reasoning.** The code finds all possible matches that add up to the required amount within the limits below, reconciles each one (up to 300) and passes them to the Agent. If there are more than 12 possible matches, the list is shortened and the number of remaining matches is stated explicitly (`also_possible`), so the Agent does not mistake it for the full list.
2. **When the Agent tests a match.** `simulate_allocation` takes a hypothesis with up to 8 pairs and returns an additional `reconciliation` section.
3. **When the Agent proposes a match.** A possible match that does not close the books is rejected with the reason `does_not_reconcile`. If all proposals are rejected, the Agent can reconsider once and is given the reasons.
4. **When the Agent leaves the case open** and no proposal has been rejected. The code checks up to 300 possible matches. If only one of the matches that close the books correctly pays every order whose ID is mentioned in the payment description, the code prompts the Agent once more (`left_open`): make the match or quote counter-evidence. The code does not make the match itself. The Agent can still leave the case open.

Each possible match in the list includes clues extracted by the code so the Agent can compare matches: order IDs mentioned in the description that this match pays (`named`), order IDs mentioned that it does not pay (`named_elsewhere`), and the slips for each order (`tickets`). The code only recognises an ID if the description contains its entire numeric part, which must be at least three digits long. The Agent reads abbreviated IDs. The second verification layer receives up to 12 possible matches with these clues, in a separate list prepared for it by the code.

The results are in `checks.recheck`: `status`, the orders that changed, `others_tried` and `others_close` for the number of other matches tried and the number that also close the books, and `others_left` for the number not yet tried. The screen shows this on the "Đối soát lại" (Recheck reconciliation) row.

**Reconciliation can rule out a wrong match, but it cannot choose between two matches that both close the books.** On the test cases, all correct answers closed the books, and so did many other matches. In that situation, the wording in the evidence, the sender or the transaction time must determine the match. If none does, leave the case open.

- If no hypothesis is supplied, the tool automatically lists combined payments (one payment, up to three orders), split payments (up to three payments, one order), and carrier and marketplace payments after fees, with up to two deductions for refunds or return shipping charges. The code is in [`ways.py`](../../src/backend/investigation/ways.py).
- Enumeration results: `confirmed`, `unique`, `ambiguous`, `infeasible`, `no_candidate`. If the search limit is exceeded, record `truncated`.
- Approximate hints (30 days, VND 10,000) only guide further searching. They are not tolerances.
- The test runs in memory. It does not write to the data store or publish anything, and it is not evidence. `checked_report` rejects the finding that prompted the test.

**Accountants see the alternatives, not just the match the AI chose.** The "Các cách ghép đủ tiền" (Matches that account for the full amount) panel shows each possible match with its reconciliation recheck result, even when the AI has already made a proposal. If there is only one possible match and the AI has chosen it, the panel is not needed. Each alternative has a "Chọn cách này thay" (Choose this match instead) button. The reason entered by the accountant goes through the learning steps above. The panel shows 6 matches by default. Click to see up to 30. The panel states how many matches are not shown. It covers only one group of payments in the case. A test with 17 invoices for the same amount checks that no possible match disappears.

### Comparing receipt print times with payment receipt times

Customers at the till often enter only "CK" (bank transfer). When several receipts are for the same amount, [`timing.py`](../../src/backend/investigation/timing.py) compares the time each receipt was created (`initiated_at`) with the transaction time on the bank statement (`transaction_at`):

| Rule | Meaning |
|---|---|
| The receipt was printed more than 2 minutes after the payment arrived | Rule it out: no one pays a bill that does not yet exist |
| The receipt has been outstanding longer than any payment the shop has previously received through the same channel | Rule it out provisionally, and only if at least 20 payments are available for comparison. If exactly one receipt remains, the Agent can propose it even if the transfer note is blank. This is an indication, not evidence. A customer can still pay unusually late, so the excluded receipt remains visible and the accountant can select it |
| Across the group of payments for the same amount, only one possible receipt remains for this payment | Propose the match for the accountant to confirm |
| This payment could still match two or more receipts | Leave the match open rather than choosing the receipt closest in time |

This check does not run if the bank statement has no transaction times. If the timing and the text conflict, leave the match open.

## Errors and fallback

- If the model is off, times out, returns the wrong structure or runs out of rounds, the `fallback` report uses the C02 results and states why the process stopped (AC-M7.3). The accountant can still see the amounts and evidence.
- If Decision 2 assigns a risk score from 0.35 to below 0.80 (`review`), the Agent gets one retry with feedback. If it still does not pass, use the rules-based report. A score of 0.80 or higher triggers an immediate block with no retry.
- Three `FINORA_AI_MODE` modes: `live`, `cached` (default), `off`.

## Testing

- [`tests/backend/investigation/`](../../tests/backend/investigation/): `test_investigation.py`, `test_first_reads.py`, `test_simulation.py`, `test_counterevidence.py`, `test_validate_narrative.py`, `test_ways.py`, `test_lesson.py`, `test_recheck.py`, `test_timing.py`.
- [`tests/frontend/settle-browser.py`](../../tests/frontend/settle-browser.py): the "Các cách ghép đủ tiền" (Matches that account for the full amount) panel on screen at 1366 and 390 px.
- [`tests/backend/agents/`](../../tests/backend/agents/): `test_runner.py`, `test_gemini_decision.py`.
- **Live AI, 23 Dec 2026, four demo cases, `investigation.v12`:** AI-generated results in 4/4, agreement with the calculation engine in 4/4, and Decision 2 passes in 4/4. Median: 13.9 seconds. p95: 17.3 seconds.
- **Live AI, 80 difficult cases, 23 Dec 2026, `investigation.v12`, one run:** 35/38 cases with an answer, 42/42 cases that had to be left open, and no incorrect matches. The set includes [45 sourced cases](../../datasets/sourced-cases/README.md) (15/17 and 28/28), [12 till cases](../../datasets/counter-cases/README.md) (6/6 and 6/6), and [23 cases written by the team](../../datasets/hard-cases/README.md) (14/15 and 8/8).
- **Learning from an accountant:** 0/12 orders of the same type matched before teaching, 12/12 after the accountant explained one order, and 6/6 similar-looking orders were left open. Across five repeat runs: 0/60 before teaching, 60/60 after teaching, and 30/30 similar-looking orders correctly left open. With a careless explanation that included a guesswork rule such as “lấy đơn cũ hơn cho nhanh” (pick the older order to save time): 10/12 matched, 6/6 left open, and no incorrect matches. Finora drops guesswork rules when rewriting the lesson and does not save a payment-matching lesson unless it can solve the original order again.

## Limitations

- The live AI evaluation sample is still small and is not sufficient to infer an accuracy rate beyond the four demo cases.
- Basic matching checks one incoming amount against one payment. Combined payments, payments made in instalments and amounts net of fees are reconciled again when the Agent proposes a hypothesis with multiple pairings or when the tool enumerates the possibilities itself, up to three orders and two deductions.
- Rechecking reconciliation cannot distinguish between two matches that both close the books.
- The tool does not enumerate matches if a payment covers more than three orders or includes more than two deductions. A payout statement from the partner is needed in that case.
- The Agent only reads data that has already been entered. It does not contact partners itself.

## Change history

- 23 Dec 2026, `counterevidence-v4`: the case of an order shows first when the lines of its payout batch do not add up to the batch total (`batch`), and when a failed payment is still paid out in a statement (`failed_but_paid`). Both come from rules. Added because AI-T10 and AI-T11 of the BRD were missed.
- 23 Dec 2026, `investigation.v12`, `recheck-v4`, `case-file-v2`: the aim is for every run on the same case to produce the same result. Added indicators beside each possible match, records for all orders competing for the same payment, and a follow-up question when a case is left open without sufficient reason (`left_open`). A verbatim quote can still serve as evidence for a match if only the reasoning around it is rejected. The on-screen "Còn thiếu" (Still missing) list identifies in Vietnamese who holds the missing evidence.
- 23 Dec 2026, `briefing-v4`: the playbook sent to the Agent separates `evidence_on_file` (already in the case, with references but no values) from `evidence_checklist` (still to be requested). Previously, the Agent saw that the checklist required `tracking_no` but was not given that field. It therefore asked J&T for a tracking number that was already available for ORD-00047. The mapping table is in [C12](c12-policy-engine.md#playbook).
- 23 Dec 2026: the reasoning sent to Decision 2 includes the comparison (`relation`) alongside the value. Previously, for "giao trước 10:51" (delivered before that time), only 10:51 was sent. The verification layer interpreted this as an incorrect delivery time and wrongly held back the correct report for ORD-00655.
- 23 Dec 2026: `checks.payer` was renamed to `checks.name_check`. The old name matched a buyer data masking rule, so the field was masked on output. This prevented the evidence page from opening when a match was proposed. The deduction appears on the "Trừ của" (Deducted from) line, separate from "Trả cho" (Paid to).
- 23 Dec 2026, `investigation.v11`, `recheck-v3`, `settle-v2`, `timing-v1`, `lesson.v3`: each possible match is a hypothesis that must be checked by reconciling the entire shop again on a copy. Added a comparison of receipt times and payment receipt times. Removed practice cases, `practice.v1` and `refine.v1`. The `POST .../lesson` response no longer includes `learned` or `practice` and now includes `not_tested`. The older entries below describe previous versions.
- 23 Dec 2026, `settle-v1`: when no match can be chosen yet, the report puts all matches that account for the full amount side by side and identifies the evidence that would distinguish them and who currently holds it (`trace.settling`). The sourced case set was expanded to 45 cases and restricted to retail shops.
- 23 Dec 2026, `investigation.v10`, `ways-v2`: can propose matches for both COD and marketplace payments after fees, including combined payments with deductions for refunds and return shipping on other orders. Decision 2 now takes reasoning and a `match` question as additional inputs. We tested a second pass without showing the model its previous proposals. It caught no additional errors and missed cases the first pass had solved correctly, so we dropped it.
- 23 Dec 2026: added a practice step before saving a lesson (`practice.v1`, `refine.v1`), with `lesson.v2` compared against the previous reasoning. The `POST .../lesson` response now includes `learned`, `practice` and `missed`. Fixed the name filter that mistook "ghi chú Combo B" (Combo B note) for a person's name. Measured additional cases constructed from published sources.
- 22 Dec 2026: added a section on confirmed methods to the briefing. Each proposed payment match records the types of clues used in `clues`.
- 22 Dec 2026, `investigation.v9`: moved lessons, terms and the handbook into the system prompt. Added a step for learning from accountants. Fixed a bug that prevented lessons confirmed after the data cut-off date from reaching the Agent.
- 22 Dec 2026, `investigation.v8`: added cases with verbatim text, labels for people and proposed payment matches.
- 22 Dec 2026: rewrote the documentation to reflect the code currently running and added the Simulation Tool.
