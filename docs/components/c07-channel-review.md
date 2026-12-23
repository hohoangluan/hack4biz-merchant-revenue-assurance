# C07 · Channel Review

## Purpose

Answers the business owner's question: "Should I keep, switch, add or drop this payment channel? How does the closest VPBank option differ?" C07 uses only rules and does not call an AI model. The same data and the same answers from the owner always produce the same recommendation.

Source code: [`src/backend/channel_review/`](../../src/backend/channel_review/), selection rules in [`rules.py`](../../src/backend/channel_review/rules.py), benefit calculations in [`economics.py`](../../src/backend/channel_review/economics.py).

## What it decides and what it does not decide

| Decides | Does not decide |
|---|---|
| A recommendation for each channel, with reasons and an issue to address | Actually changing the channel. The owner decides |
| The closest VPBank option by payment method | VPBank fees or SLAs when no quote is available |
| Which errors recur often enough to warrant a process change | The cause and amount for each order (C02) |

## Inputs and outputs

- `recommend(store, ctx, release, dataset=...) -> list[dict]`: one row per channel. Runs only on the current finalised version, after it has passed its self-checks.
- Reads C02's `channel_baseline`, the owner's answers, the store's contracts and the VPBank service documents in the organisers' package.
- Each row contains `decision`, `rationale`, `plan` or `keep_review`, `vpbank_alternative`, `related_issues` and a question for the owner.
- Results are stored in Z7a. The version number increases only when the content changes. Measurements taken after the change are stored in Z7b.
- API: `GET .../channels`, `GET .../recommendations`, `POST .../recommendations/suggest`, `POST .../recommendations/assign`.

## Rules

Requirements [BR-07](../brd/brd.md#br-07) and [US-H3](../brd/brd.md#us-h3), rule R11.

**Five outcomes.** Keep, switch provider, add, drop, or keep but change the process.

| Option | Eligibility criteria |
|---|---|
| Keep | Always considered unless the owner has ruled it out |
| Switch provider | Recalculate for the same group of orders using another of the store's own contracts. At least 2 orders, with payment arriving no later for any order. The owner allows the switch, the service is equivalent and switching costs are available |
| Add | The owner allows it, unmet demand has been confirmed, and incremental gross profit and additional costs are available |
| Drop | The owner allows it, no items remain open, a replacement channel is already in place and the termination arrangements are clear |
| Change the process | The same cause recurs in at least 2 independent events and the owner allows a process change |

1. **Net benefit must be greater than 0.** A value of 0 does not qualify (AC-H3.2). Net benefit = benefit − additional cost.
2. **Select an option.** Choose the highest net benefit. In a tie, choose the lower-cost option, then the option that is easier to reverse.
3. **If figures are missing, recommend keeping the channel subject to conditions.** The recommendation specifies one issue to address, the action to take, the condition for keeping the channel and a review date (AC-H3.1).
4. **Give first priority to excess funds that may belong to customers**, followed by shortfalls, late payments, recurring errors and other exceptions. When excess funds take priority, the recommendation still states the channel's largest shortfall and what to do about it.
5. **If all options are ruled out.** The channel has the status `blocked`, with no recommendation. The screen asks the owner to relax one constraint.
6. **The owner's answers are tied to the finalised version.** Figures entered for an older version are not used to calculate results for a new one.

**Comparison with VPBank (BRD section 10.4).**

| Current payment method | Closest option | Notes |
|---|---|---|
| VietQR, bank transfer | MerchantQR | Direct comparison |
| In-store card payments | POS/SmartPOS | Direct comparison |
| Online gateway payments by card, wallet or QR | EcomPay | Direct comparison |
| COD | EcomPay (web) or MerchantQR | Only for customers willing to pay upfront. Does not replace cash on delivery |
| Marketplace payments | No direct replacement | A web payment gateway does not replace the marketplace's role in holding funds |
| Cash | Not applicable | |

VPBank fees and SLAs are left blank until a quote is available. Published fee schedules are shown only as examples, with a date and source. Finora calculates the break-even fee from the current contract so the owner can use it when requesting a quote.

## Errors and fallback

- If VPBank documentation is missing, explicitly mark it as "not verified" and still return a recommendation.
- Cases currently disputed by an accountant do not count towards recurring errors.
- If the finalised version has changed, reject the save and ask the user to reload.

## Testing

- [`tests/backend/channel_review/`](../../tests/backend/channel_review/): `test_rules.py`, `test_channel_economics.py`, `test_review.py`, `test_templates.py`, `test_signal_evidence.py`, `test_channel_baseline.py`, `test_vpbank_public_terms.py`. `test_review.py` checks that no step reaches the model.
- [`test_boundaries.py`](../../tests/backend/architecture/test_boundaries.py): prevents this package from importing code that calls the model.
- [`test_owner_channels.py`](../../tests/backend/presentation/test_owner_channels.py), [`test_improvement_suggestions.py`](../../tests/backend/api/test_improvement_suggestions.py).

## Limitations

- Results depend on the figures the owner enters for switching costs, demand and gross profit. The system labels the results as estimates.
- Comparisons with published fee schedules do not yet account for the rate at which customers abandon payment, taxes or ongoing fees.
- The rules only require a net benefit greater than 0. An option with a very small benefit can still be recommended if it meets all the conditions. The screen shows the estimated amount so the owner can decide whether the change is worthwhile.

## Change history

- 22 Dec 2026: rewritten using the `channel-review.v1` rules engine, then upgraded to `v2`: the largest shortfall is always shown alongside excess customer funds.
