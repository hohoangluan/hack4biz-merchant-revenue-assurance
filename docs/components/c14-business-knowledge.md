# C14 · Business Knowledge

## Purpose

Answers the questions: "Has our business seen this error before? How does this partner usually pay?". C14 retains each business's own experience so it can check more quickly next time. **Knowledge is context, not evidence.** It does not replace supporting documents for a new case.

Source code: [`src/backend/knowledge/`](../../src/backend/knowledge/).

## What it decides and what it does not decide

| Decides | Does not decide |
|---|---|
| Which knowledge entries are still usable | Cause and amount (C02) |
| Which past cases are similar to the open case | How to handle the new case (C05) |
| When to flag recurring errors, concentrations and large amounts | Whether the knowledge is correct. A named person confirms it |

## Inputs and outputs

- `build_knowledge`: runs after each financial close and derives observations and proposals from stored data.
- `submit_candidate`, `add_business_note`: add entries pending confirmation.
- `confirm`, `reject`, `revise`, `withdraw`: user decisions.
- `search_knowledge`: returns entries usable at a given point in time. `current_knowledge` is used by agents and screens: it reads lessons as of now, and terms and observations as of the data cut-off date.
- `memory_lines`: lessons loaded into the Investigation Agent's system prompt, with compression when full.
- `record_review`, `ai_record`: the outcome of an accountant's review of a case investigated by AI.
- `find_similar_cases -> SimilarCase`, `list_alerts -> PatternAlert`, `escalate`.
- Stores records in Z11. Emits the `KnowledgeUpdated` event.
- API: `GET .../knowledge`, `POST .../knowledge/{id}/{confirm|reject|revise|withdraw}`, `GET .../alerts`, `GET .../similar`.

## Rules

Requirements [BR-09](../brd/brd.md#br-09), [US-K3](../brd/brd.md#us-k3), BRD section 8.9.

**Lifecycle of an entry**

| Level | Source | When usable |
|---|---|---|
| `hypothesis` | Proposed by AI or a person | Not yet usable, pending confirmation |
| `verified` | Confirmed by a named person | Not expired or superseded |
| `policy` | Approved terms | The terms are still in effect |
| `observed` | Statistics from closed data | Still within the observation period |

1. **Every proposal starts as pending.** Only named accounts can confirm, revise, reject or withdraw a proposal.
2. **Split confirmation rights.** Accountants confirm operational experience. The business owner confirms business context, goals, limits and channel decisions.
3. **Require a source and an expiry date.** Each entry must cite its source, be no longer than 4,000 characters and mask personal data. Expired entries are not used.
4. **Do not store consent here.** Data permissions are held only in [C11](c11-trust-governance.md).
5. **Review entries if they may be wrong.** If a user reports that an entry was applied incorrectly, or the terms change, the entry is marked for review or set to expired.
6. **Case closure outcomes** become knowledge only when supported by evidence and not simulated.

**Accountant feedback gives lessons credit** ([`feedback.py`](../../src/backend/knowledge/feedback.py)). Feedback only counts if AI wrote the report.

| Accountant action | Conclusion | Effect |
|---|---|---|
| Confirms the cause | AI interpreted the case correctly | The lesson cited by AI is credited with one case and ranked higher |
| Changes the cause to one AI already identified | AI interpreted the case correctly | As above |
| Changes the cause to a different one, or rejects it | AI interpreted the case incorrectly | The lesson cited by AI is suspended until someone corrects and reconfirms it |
| Confirms when AI also identified another cause and the carrier reports having transferred the COD funds | Inconclusive | Does not count |

Each case counts only once. A later review replaces the earlier one. Accountant feedback does not go straight into memory. It is rewritten, retested if there is a possible payment match to check against, and confirmed in [C03](c03-ai-verification.md#learning-from-the-accountant).

**Confirmed approaches** (`proven_ways`). Each time an accountant confirms or rejects an AI conclusion, Z11 records three additional details: the cause type, the payment matching pattern (one bank credit pays for one order, one pays for several orders, or several pay for one order) and the type of clue used (`order_code`, `goods`, `buyer_name`, `order_note`, `ticket`). It does not retain wording, order codes, amounts or people's names. Up to 4 approaches with more correct than incorrect outcomes go into the briefing for the Agent to try first. Correctly leaving a case open does not count as an approach because nothing has been resolved yet.

**Memory compression** ([`digest.py`](../../src/backend/knowledge/digest.py)). If the lessons for a case type total less than 3,000 characters, they are loaded verbatim. If they exceed the threshold, the model condenses them. The condensed version is used only if the code checks that every lesson, every clue in quotation marks and every number is present on the correct line, and Decision 2 finds that the meaning has not changed. If these checks fail, the lessons with the most correct cases are kept verbatim and the rest can be looked up with `search_knowledge`. The original is always retained. If a lesson changes, the old condensed version is no longer used.

**Similar cases.** Searches only within the same business. Cases must match on cause, partner, channel, step, store, method and whether customer funds are involved. They are then ranked by score:

| Criterion | Points |
|---|---|
| Cause | 35 |
| Partner | 20 |
| Channel | 15 |
| Processing step | 15 |
| Amount range | 10 |
| Payment date | 5 |

Displays up to 5 cases. The team assumes these weights.

**Three types of alert.** Threshold values are in [C12](c12-policy-engine.md#parameters).

| Alert | Condition |
|---|---|
| Recurring error | At least 2 independent events in 30 days (D−29 to D) with the same cause, responsible party and step. Orders in the same batch count once |
| Channel concentration | A group of at least 10 orders where the Wilson lower bound is higher than the overall rate |
| Large amount | VND 1,000,000 or more, or customer funds are involved |

Accountants pass alerts to the business owner using `escalate`. The "chờ thêm" (wait longer) suggestion appears only if funds arrived without intervention on at least 3 independent, dated occasions.

Z11 also stores labels for bank credits with an unknown source and each user's working preferences, including the amount they want to be alerted about and the level of detail they prefer to see.

## Errors and fallback

- If reading or building knowledge fails, mark the knowledge section as missing. The financial close report is still issued.
- If a record is corrupt, skip it and do not pass it to the agent.
- If a user edits an old version, reject the edit and ask them to reload.

## Testing

- [`test_feedback.py`](../../tests/backend/knowledge/test_feedback.py), [`test_digest.py`](../../tests/backend/knowledge/test_digest.py), [`test_lesson.py`](../../tests/backend/investigation/test_lesson.py), [`test_lessons.py`](../../tests/backend/api/test_lessons.py): the feedback loop, compression and learning from accountants.
- **Real AI, 22 Dec 2026:** 40 simulated lessons, compressed from 6,090 to 1,726 characters, with all 40 retained. The first run took 36 seconds, and the result was reused after that.
- [`tests/backend/knowledge/`](../../tests/backend/knowledge/): `test_domain.py` (alert thresholds, similar cases), `test_lifecycle.py` (confirmation, expiry), `test_routes.py`, `test_cod_repeat.py`.
- [`test_owner_bank_credits.py`](../../tests/backend/api/test_owner_bank_credits.py), [`test_work_preferences.py`](../../tests/backend/api/test_work_preferences.py).
- [`store-memory-browser.py`](../../tests/frontend/store-memory-browser.py).

## Limitations

- BRD section 8.9 counts only verified cases. The recurrence alert currently counts detected exceptions by order date. The alert is therefore a sign to investigate, not yet a precedent.
- The demo has a short history, so most entries are observations or are awaiting confirmation.

## Change history

- 22 Dec 2026: Added `proven_ways` and the `way` field to the evaluation record. C03 reads them for the briefing.
- 22 Dec 2026: Added lesson credit based on the accountant's evaluation, memory compression and `current_knowledge`.
- 22 Dec 2026: Rewrote this to reflect zone Z11 and the three active alert types.
