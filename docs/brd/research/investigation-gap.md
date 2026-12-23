# Investigating unmatched payments: where current products stop

**Checked on 23 Dec 2026.** The question: when a payment has several possible explanations, what do reconciliation products do today, and where should Finora do better?

**Short answer.** Finora chose two things that the team has not seen any product describe in the public documentation it reviewed:

1. State clearly that there is not enough data to choose. Show the possible matches that account for the full amount side by side, then identify **one piece of evidence** that would distinguish between them and say who holds it.
2. Before saving an accountant's lesson, require the assistant to **solve the same case again with the answer hidden**. Do not save the lesson if the assistant does not reach the same answer.

**Limitations.** The team reviewed product pages, user guides and forums. It has not tried any of the products. If a page does not mention a feature, that does not mean the product lacks it. All the quotes below were found on the cited pages on the date of the review.

## Vietnamese products

| Product | What it already does | Quote on unmatched payments |
|---|---|---|
| [MISA AMIS, AVA assistant](https://amis.misa.vn/183393/tu-dong-doi-chieu-sao-ke-ngan-hang-voi-tro-ly-so-misa-ava/) | The assistant matches bank transactions against the ledger. | “người dùng cần thực hiện đối chiếu thủ công những giao dịch này” (users need to match these transactions manually) |
| [Sapo, VietQR Pro](https://www.sapo.vn/cap-nhat-tinh-nang/lay-ma-chuyen-khoan-VietQR-Pro) | Automatically confirms payments when customers use the correct code. | “Khách nhập sai nội dung chuyển khoản, khiến hệ thống không nhận diện được, nhân viên lại phải xử lý thủ công” (If a customer enters the wrong transfer note, the system cannot recognise the payment and staff have to handle it manually) (referring to the old process, before VietQR Pro) |
| [SePay, payment codes](https://developer.sepay.vn/en/sepay-webhooks/cau-hinh-ma-thanh-toan) | Uses templates to find order codes in transfer notes. | “If no template matches, `code` stays empty.” |
| [Casso for Haravan](https://docs.casso.vn/tich-hop/haravan_v2) | Confirms orders from bank transactions. | “dựa trên mã đơn hàng và số tiền người dùng đã chuyển” (based on the order code and the amount the user transferred) |
| [FinAI](https://finai.one) | Promotes an AI reconciliation assistant that learns from users. | The team found no description of how it handles multiple matching orders. |

MISA describes how users manually match the remaining transactions. SePay leaves the code blank when the transfer note does not match a template. Sapo and Casso explain the role of payment codes. In the pages it reviewed, the team did not find how these products decide between orders for the same amount.

## International products with AI

| Product | Existing capability that Finora does not consider a differentiator | Source |
|---|---|---|
| Xero | Matches one payment to several invoices: “scenarios where a single payment covers multiple invoices” | [Xero blog](https://blog.xero.com/product-updates/auto-bank-rec-updates/) |
| HighRadius | Learns from user corrections: “captures not just the change, but also the rationale behind it” | [HighRadius blog](https://www.highradius.com/resources/blog/how-agentic-ai-improves-accuracy-and-speed-in-cash-application/) |
| Ledge | Pauses when uncertain: “it pauses and requests human input rather than guessing” | [Ledge](https://www.ledge.co/content/how-human-in-the-loop-oversight-works-in-ledge) |
| Aleph | Finds refunds deducted from a later payout: “refund to a customer from the previous week netted out of this payout” | [Aleph](https://www.getaleph.com/answers/ai-bank-reconciliation-agent) |
| Workday | Shows how many transactions a new rule could have matched: “could have automatically matched in the past 12 months with this rule” | [Workday documentation](https://doc.workday.com/admin-guide/en-us/financial-management/cash/bank-account-reconciliation-processing/augment-matching-rule-sets-with-rule-orchestrator.html) |
| Trintech | Tests rules before deployment: “walks you through test validation before deployment” | [Trintech blog](https://www.trintech.com/blog/accelerate-reconciliations-with-smarter-match-rules/) |
| BlackLine | Reads “messy, unstructured, or ambiguous” data | [BlackLine](https://www.blackline.com/transaction-matching) |

## Four gaps, ranked by priority

| # | Gap | Evidence | What Finora does |
|---|---|---|---|
| 1 | When several possible matches account for the full amount, tools rank suggestions or refer the case to a person. The team has not seen them identify evidence that would distinguish between the matches. | A Xero user reported that JAX suggests “anyone who owes the same amount” ([Xero Product Ideas](https://productideas.xero.com/forums/967136-banking-chart-of-accounts/suggestions/50728427-jax-auto-reconcile-bank-rules-only)). Workday and Ledge stop at asking for human input. | The “Các cách ghép đủ tiền” (Possible matches for the full amount) panel in the case lists every possible match that accounts for the full amount, what evidence to request and who holds it. |
| 2 | Lessons are saved, but the team has not seen a step described for solving the original case again. | Workday counts the transactions a rule *could have matched*. Trintech lets users test rules before deployment. Expensify comes closest with paired control cases, but for employee expenses ([Expensify](https://use.expensify.com/blog/ai-agent-governance-in-practice)). | The assistant solves the original case again with the answer hidden. The lesson is saved only if the assistant passes, and a named person then confirms it. |
| 3 | The Vietnamese reconciliation workflows reviewed rely on payment codes or amounts. When a code is missing or wrong, the public documentation does not show how they automatically distinguish between orders for the same amount. | The table of Vietnamese products above. | The assistant reads transfer notes, order notes and support tickets. |
| 4 | Carriers and marketplaces deduct refunds and shipping fees for other orders from a payout. | Aleph and GHN's software already handle part of this. | The matching tests cover grouped and split payments, as well as deductions for fees, refunds and return shipping. |

**Every possible match is tested by rerunning reconciliation.** Finora treats each possible match as a hypothesis. It applies the match to a copy of the ledger and reruns reconciliation for the entire shop. If the books do not close, it rejects the match. This is a design choice to maintain accuracy. The team is not claiming that other products lack it.

Gap 1 is the main selling point, with gap 2 supporting it. Addressing gaps 3 and 4 is necessary to address gap 1 with Vietnamese retail data.

## What sets Finora apart in one sentence

> When several explanations fit the amount, we do not guess. We put the explanations side by side, identify the evidence needed to distinguish between them, and only save a lesson once the Investigation Agent can solve that same case correctly on a rerun.

English wording for the slide: *When several answers fit the money, Finora does not guess.*

**Do not make** the following claims, because other products already do these things or the team has not measured them:

- “First”, “only”, “most accurate”.
- The AI can read transfer notes, provide explanations and confidence levels, and suggest multiple matches.
- The AI knows when to stop if it is unsure and can learn from accountants’ corrections.
- Finora is more accurate than a named product. The team has not run any other product on the same set of cases.

## What we measured

Six published incidents were reconstructed as simulated cases and run on 23 Dec 2026. 11 cases required AI, with five runs per case using actual AI:

| Approach | 4 cases with enough evidence to match | 7 cases that must not be matched | Incorrect matches |
|---|---|---|---|
| Finora’s Investigation Agent | 4, correct in all five runs | 7, correct in all five runs | 0 |
| Rules that match by amount and name | 0 | 7 | 0 |
| Always pick the closest candidate | 2 | 3 | 5 |

“Always pick the closest candidate” is the team’s simulation of an approach that ranks candidates and picks the top result. It does not represent any of the products mentioned above. This set was used to improve the system, so it was not a blind test. How the cases were reconstructed, the answers and the limitations: [six reconstructed incidents](../../../datasets/incident-cases/README.md).
