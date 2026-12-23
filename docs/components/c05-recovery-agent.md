# C05 · Recovery Agent

## Purpose

Answers the accountant's question: "What should I do now, who with, how much money is involved, and what supporting documents do I need?" The Recovery Agent is Finora's second Agent. The code builds a list of permitted options with their amounts. The Agent chooses an option, explains it and drafts text for the accountant to edit.

Source code: [`src/backend/recovery/`](../../src/backend/recovery/), prompt: [`recovery.v6.md`](../../src/backend/agents/prompts/recovery.v6.md), model: `cx/gpt-6.1-terra`.

## What it decides and what it does not decide

| What the code decides | What the Agent does | What no one in C05 can do |
|---|---|---|
| Which actions are eligible | Choose an option by its short code `OPT-n-xxxxxx` | Sign or reduce the number of signatures required |
| Amount, recipient, deadline and supporting documents | Explain the choice, compare options and draft a message | Send a request, transfer money or post a ledger entry |

## Inputs and outputs

- `propose(...) -> ResolutionProposal`: reads the finalised version from C02, the C03 report, the C04 assessment, the C12 policy and past experience from C14.
- `revise(...)`: the accountant edits the text, creating a new version.
- Each proposal is stored in Z5 with an `RPL-…` code and a version number. The `source` field indicates whether the text came from `ai` or `fallback`.
- API: `POST .../propose`, `POST .../revise`. Event: `ResolutionPlanProposed`.

## Rules

Requirements [BR-03](../brd/brd.md#br-03), [BR-04](../brd/brd.md#br-04), [BR-11](../brd/brd.md#br-11), and rules R13.2 and R13.3.

**Action catalogue** ([`actions.py`](../../src/backend/policy_catalog/actions.py)):

| Group | Action | Amount |
|---|---|---|
| Claims against partners | `claim_cod`, `claim_payout`, `dispute_penalty`, `chargeback_response` | Net shortfall |
| Customer | `refund_customer`, `collect_customer_balance` | Amount the customer paid or still owes |
| Books | `correct_books`, `adjust_invoice` | Difference in the books |
| Checks | `request_evidence`, `provide_hold_evidence`, `investigate_pos` | No request for money |
| Send nothing | `wait_and_recheck`, `no_action` | VND 0 |

1. **Only a `verified` cause allows a proposal involving money.** If the cause is suspected or unclear, the only options are to request evidence or schedule a recheck (AC-M9.2).
2. **Handle customer money first.** If a refund instruction is still pending, the only option is to recheck on the next business day (AC-M8.2).
3. **Wait if the due date has not passed.** The case gets `wait_and_recheck` with a recheck date. ORD-02186 is due for recheck on 4 Dec 2026 (AC-M6.1).
4. **Marketplace penalties require a C12 decision.** If the terms or deadline are unclear, request evidence with an amount of VND 0. This applies to ORD-00655.
5. **One obligation, one course of action.** An open action on the same obligation blocks duplicate actions.
6. **The carrier reports that it has transferred the money, or the accountant disputes the finding.** Only `request_evidence` remains available, at VND 0.
7. **Past experience is only a guide.** When C14 has enough observations on when money arrives, the code adds an option to recheck in one business day. The claim option remains available.
8. **Check the Agent's choice.** `verify` checks the option code, action, amount, basis and citations. If any check fails, use the option set by the rules.
9. **The code writes the amount block in the message.** The accountant can edit the wording, up to 2,000 characters. The new version does not carry over previous signatures.

Decision 2 scores each version before signing. The number of signatures and the meaning of the score are set out in [C11](c11-trust-governance.md). An option can be drafted before the accountant confirms the cause, but cannot yet be signed ([C04](c04-human-verification.md)). Requesting evidence at VND 0, scheduling a recheck and taking no action do not require that confirmation.

## Errors and fallback

- If the model fails, times out, selects the wrong code or cites the wrong evidence, `fallback` selects an option in a fixed order and uses template wording. The amount stays the same.
- If AI text is withheld for lack of evidence, the screen shows the rules-based wording and the reason it was withheld.
- If the finalised version changes during drafting, the system returns a version error and does not save the outdated proposal.
- If the button is clicked twice for the same case, the second request is rejected because drafting is already in progress.

## Testing

- [`tests/backend/recovery/`](../../tests/backend/recovery/): `test_proposals.py`, `test_evidence_gate.py`, `test_review_guards.py`, `test_decision_review.py`, `test_advisory.py`, `test_business_owner.py`, `test_case_language.py`, `test_routes.py`, `test_service_promotion.py`.
- [`test_recommendation_board.py`](../../tests/backend/test_recommendation_board.py): structure of the option comparison table.
- **Live AI, 22 Dec 2026, four demo cases, `recovery.v6`:** 4/4 had `source=ai`, 4/4 kept the correct amount from C02, 4 calls, p50 16.3 seconds, p95 20.2 seconds. ORD-00655 shows rules-based wording instead of AI text because penalties are a sensitive category.

## Limitations

- Each case has one active option at a time. The other options appear in the list of remaining options.
- Official request templates for individual partners are not yet available. The accountant must check the text before sending it outside Finora.
- Partner contacts and dispute deadlines in the data package are marked "chưa biết" (unknown) unless there is an approved appendix.

## Change history

- 22 Dec 2026: rewritten to reflect the code currently in use.
