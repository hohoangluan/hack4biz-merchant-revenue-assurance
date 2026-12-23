# C08 · Strategy Simulation

## Purpose

Answers the shop owner's question: "What would I gain by changing how I collect payments, and would things be better after the change?" C08 is not currently a separate package. The functionality in use consists of three small calculations in C02, C07 and C10.

## What is running and what is missing

| Function | Status | Where it runs |
|---|---|---|
| Calculate the net benefit of switching, adding or removing a channel | Running | [`channel_review/economics.py`](../../src/backend/channel_review/economics.py) |
| Record changes and compare before and after | Running | [`orchestrator/trials.py`](../../src/backend/orchestrator/trials.py), [`trial_metrics.py`](../../src/backend/financial_intelligence/trial_metrics.py) |
| Low, base and high scenarios for fees and speed | Returned by the API, but not yet used by any screen | [`channel_review/simulation.py`](../../src/backend/channel_review/simulation.py) |
| Demand forecasting, multi-objective optimisation and causal inference | Not yet available | |
| AI advice on channel choice | Not available | |

Investigation's `simulate_allocation` tests a possible payment match and is part of [C03](c03-ai-verification.md). `replay_outcome` replays simulated evidence for the demo and is part of [C10](c10-workflow-orchestrator.md).

## What it decides and what it does not decide

- **Decides:** the difference calculated from finalised figures and figures entered by the owner, and whether the sample is large enough for a before-and-after comparison.
- **Does not decide:** which channel the owner should choose, whether the change caused the result, or whether assumed rates can be treated as quotes.

## Inputs and outputs

- `alternatives(segments, context, release_id)` returns the benefits, costs, net benefit and individual conditions for each option.
- `record(...)` records `start`, `pause`, `continue` and `stop` for a channel. Only the owner can record these actions and must confirm that they were applied outside Finora.
- `record_time(...)` records the processing time in minutes reported by the owner for the previous period.
- `tracking(...)` and `preview(...)` return a table comparing two periods of equal length.
- Stored in Z7c. Measurement results are linked to the finalised version stored in Z7b.
- API: `GET/POST .../strategy/trials`, `POST .../strategy/trials/compare`, `POST .../strategy/trials/time`.

## Rules

Requirement [BR-07](../brd/brd.md#br-07), rules R10 and R11.

1. **Choosing is not the same as starting.** When the owner chooses an option, that does not mean the change has been made. A separate `start` command must be linked to the correct version of the selection.
2. **Two periods of equal length.** Compare the 14 or 28 days before and after the start date, using the same shop, sales channel and payment method.
3. **Four metrics.** Average fee per order, median number of days to receive payment in full, late payment rate and amount still open.
4. **At least 5 orders in each period.** If the sample is too small or the period has not ended, leave the difference blank. Do not estimate it.
5. **Orders excluded from the sample:** cash orders, cancelled orders, orders requiring a customer refund, orders with multiple collections and orders with a shared fee entry.
6. **Staff time comes only from figures reported by users.** Do not convert money into hours.
7. **Three scenarios for fees and speed** use the team's assumptions: −1, 1 and 2 days faster; fee reductions of −25, 25 and 50 bps; and an annual cost of capital of 12% ([C12 parameters](c12-policy-engine.md#parameters)). The `basis` for each value is recorded as `observed` or `assumed`.

The net benefit calculation and the conditions for choosing an option are documented in [C07](c07-channel-review.md).

## Errors and fallback

- If the finalised version or the selection has changed, reject the request and ask the user to reload.
- To restart after a pause, enter a new start date.
- If data from the start of the period is missing, still show the observed figures and flag the period as incomplete.

## Testing

- [`test_strategy_trials.py`](../../tests/backend/api/test_strategy_trials.py): permissions, versioning, period completeness, sample size and time recording.
- [`test_channel_economics.py`](../../tests/backend/channel_review/test_channel_economics.py): net benefit and the VND 0 boundary.
- [`test_channel_baseline.py`](../../tests/backend/channel_review/test_channel_baseline.py): units and unknown values for the three scenarios.
- `tests/frontend/strategy-tracking-browser.py`: actions on the owner's screen.

## Limitations

- A before-and-after comparison cannot rule out the effects of seasonality, promotions or changes in the customer mix.
- The demo data ends on 2 Dec 2026, so there is no actual "after the change" period yet.
- The accountant's Cải tiến vận hành (Operational Improvement) screen has a browser-based estimate for switching from COD to QR. It stores only aggregate figures on the device and does not generate recommendations.

## Change history

- 22 Dec 2026: rewritten to clarify what is running and what is missing.
