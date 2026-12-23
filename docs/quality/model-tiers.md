# Choosing a model by task difficulty

**Conclusion.** The low-cost model can handle routine cases but not difficult ones. We recommend three tiers: rules first, a low-cost model for routine cases and a powerful model for payments not yet matched to orders. If 80% of cases are routine, AI costs fall to about VND 175 per case, a reduction of 66%.

This is a **proposal**. The competition version still uses a single model, Terra, for both agents.

## Results measured on 22 Dec 2026

All models received the same cases, prompt, tools and validation step. Only the model name changed. The team wrote 23 difficult cases: 15 could be solved and 8 had insufficient evidence and therefore had to be left open. The test used the `investigation.v9` prompt and the case set dated 22 Dec.

| Model | Solved correctly | Incorrect conclusions | Correctly left open | AI responses within the time limit | Median | Cost per difficult case |
|---|---:|---:|---:|---:|---:|---:|
| **Terra** (currently in use) | **14/15** | 0 | 8/8 | 23/23 | 28 seconds | VND 561 |
| Sol (more powerful) | 14/15 | 0 | 8/8 | 23/23 | 39 seconds | VND 1,260 |
| Luna (low-cost) | 0/15 | 0 | 8/8 | 22/23 | 34 seconds | VND 76 |
| Gemma 4 26B (Cloudflare) | 5/15 | 0 | 8/8 | 5/23 | 45 seconds | VND 16 |

- **Sol is not worth the cost.** It costs more than twice as much as Terra for the same results.
- **Luna is safe but stops early.** It reached no incorrect conclusions. It simply failed to find the answers.
- **Gemma was correct on all five occasions when it responded within the time limit.** In the remaining 18 cases, it timed out or produced no valid conclusion, so Finora used rules-based text. It needs to be tested again on a faster server before being ruled out.

**Four demo orders.** Terra, Sol and Luna all chose the correct action for all four orders: claim COD funds, wait, issue a refund and request supporting documents. Gemma timed out on all four, so the rules selected the actions.

| Model | Cost per demo case, both agents combined |
|---|---:|
| Terra | VND 507 |
| Sol | VND 1,438 |
| Luna | VND 78 |

## Proposed three-tier approach

| Tier | Task | Model | Rationale |
|---|---|---|---|
| 0 | Calculate amounts, dates and fees, look up contracts, set priorities and recommend channels | No AI | The rules give correct results at no cost |
| 1 | Cases where the amounts and order IDs are clear: explain the cause and draft a request | Luna | Chose the correct action in 4/4 demo cases at one-sixth the cost of Terra |
| 2 | Payments not yet matched to orders, multiple orders for the same amount, conflicting evidence | Terra | Lowest cost among the models that solved 14/15 cases |

**Who selects the tier?** The rules select the tier based on the reconciliation results. If any payments remain unmatched to orders, the case goes to tier 2. AI is not asked to judge whether the task is difficult or easy. If tier 1 produces no valid conclusion, the case moves to tier 2. All tiers go through the same validation step and Gemini Decision 2.

| Proportion of routine cases | Average cost per case | Compared with Terra alone |
|---:|---:|---:|
| 90% | VND 126 | −75% |
| 80% | VND 174 | −66% |
| 60% | VND 271 | −49% |

The proportion of routine cases is an assumption. It has not been measured in real shops. The [financial plan](growth-plans.md) allocates VND 1,000 per case, so both Terra alone and the three-tier approach are within budget.

## Before enabling this in the product

1. Measure Luna’s performance on at least 50 routine cases. So far, there have been only four.
2. Rerun all 23 difficult cases through the tier selector. There must be no incorrect conclusions.
3. Record the name of the model used in each case log. This is already in place.

## Limitations of the measurements

- One final result was recorded per case. When the service failed, the test script retried up to twice: Terra 2 retries, Luna 2, Sol 0 and Gemma 40. Cost and time cover only the final run. In all 8 cases correctly left open with Gemma, the outcome came from rules-based text. Three Terra cases were interrupted by an AI gateway outage and were rerun.
- The team wrote the difficult cases and tuned the prompt for Terra. Other models might perform better with prompts tuned specifically for them.
- Costs are based on list prices as at 22 Dec 2026 and an exchange rate of VND 26,250. They exclude caching discounts and Gemini Decision 2 fees.
- Testing on Cloudflare is incomplete for GLM 4.7 Flash (only 7 cases so far, with only one response within the time limit), GPT-OSS 20B and 120B, and Qwen 3.8. DeepSeek V4.1 Flash, Inkling 2 Small and GLM 5.3 require a paid plan.

Gemma and GPT-OSS are open models. In future, they could be hosted on servers in Vietnam to keep data within the country.

## Rerunning the evaluation

```bash
python -B -m scripts.hard_cases.tiers --models luna terra --write
```

Results by case: [model-tiers-results.json](model-tiers-results.json).
