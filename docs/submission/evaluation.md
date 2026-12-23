# Finora · AI evaluation report

**Conclusion.** AI shows the clearest value when the information is in payment notes and supporting documents. The team reconstructed six publicly reported incidents as simulated cases, with two cases per incident for the same amount: one without the decisive evidence and one with it. The Investigation Agent was correct in 55/55 runs, produced the same result in all five runs for 11/11 cases and made no incorrect matches. After an accountant explained the shop’s own notation, the Agent resolved 12/12 subsequent orders, up from 0/12. In the four demo cases, AI retained the amounts and actions calculated by the code and exposed no buyer data. All cases were simulated. There is no evidence yet that AI chooses better actions than the rules, and the team has not yet measured performance with real accountants.

## Six real incidents · 23 Dec 2026

This is the main evaluation because it tests exactly what Finora promises: **when evidence is missing, leave the case open and ask the right party holding it; when evidence is available, reach the right conclusion; and do so consistently on every run.** Each case was run five times with live AI and counted as correct only if all five runs were correct. Prompt `investigation.v12`, median time 24.9 seconds per case, slowest 34 seconds.

| Measure across 11 cases requiring AI | Rules | Order code lookup | Select the possible match with the right total and the closest date | Investigation Agent |
|---|---:|---:|---:|---:|
| 4 cases with enough evidence to match, number correct | 0 | 0 | 2 | **4** |
| 7 cases that must not be matched, number handled correctly | 7 | 7 | 3 | **7** |
| Incorrect matches | 0 | 0 | **5** | 0 |
| Same result in all five runs | | | | **11/11** |

In the twelfth case, a marketplace payment came with a complete payout statement. The rules closed the books automatically, so AI was not called. See the [six-incident dataset](../../datasets/incident-cases/README.md) for each incident, its source, the expected answer and the results.

**These are not blind test results.** The team used this same dataset to improve the system. In the early runs, the Agent made no incorrect matches, but across the four solvable cases it was correct in only 3/8, 9/12 and then 5/12 runs with almost identical instructions. Rather than selecting the best run, the team fixed the cause of the variation and then repeated the evaluation on the full dataset.

- **Each possible match is a hypothesis.** The code applies each possible match to a copy of the ledger and reruns reconciliation for the whole shop. It rejects any match that does not close the books. When two possible matches both close the books, reconciliation alone cannot distinguish between them. A note, a timestamp or supporting documents are needed.
- **The second layer of checks has measurable value.** It blocked all 26 deliberately incorrect match proposals the team introduced and passed 44 out of 45 reports with no deliberately introduced errors. See the [test with deliberately incorrect matches](../quality/output-check.md).
- **Decision 2 has a limit on concurrent calls.** With 8 cases running at once, Gemini returned 429 errors or took more than 10 seconds, so many cases used rules-based reports. This no longer happened with 4 cases running at once.

## Learning from accountants · 23 Dec 2026

| Six shops with their own notation | Result |
|---|---:|
| 12 orders following the same pattern, before instruction | 0/12, the same in all five runs |
| The same 12 orders after an accountant explained one order | 12/12, correct in all five runs |
| 6 similar-looking orders that the lesson could not distinguish, correctly left open | 6/6, correct in all five runs |
| Careless explanation from the accountant, including a rule for guessing, tested with `investigation.v11` | 10/12 correct, 6/6 left open, no incorrect matches |

**Consistent results.** After instruction, each of the 18 orders was run five times with live AI: 90/90 runs were correct. Before instruction, the Agent resolved the same 12 orders in 0/60 runs and left them open in all 60 runs. For one initial order used for instruction, the Agent guessed correctly on its own in 2/5 runs.

**Careless explanations did not corrupt the memory.** When rewriting an explanation, Finora removes rules for guessing such as "lấy đơn cũ hơn cho nhanh" (pick the older order to save time). It does not save a memory note unless it can use it to resolve the original order again. The two unresolved orders corresponded to the memory note that was not saved. See the [learning dataset](../../datasets/hard-cases/README.md#can-the-agent-learn) for the evaluation method.

## Regression testing on 80 additional cases · 23 Dec 2026

These 80 cases predate the incident dataset. The team reran them to check that the new version had not impaired performance on other types of cases. Each case was run once, so this table says nothing about consistency.

| Case source | Sufficient evidence, correctly resolved | Insufficient evidence, correctly left open | Incorrect matches |
|---|---:|---:|---:|
| [45 cases based on publicly reported situations](../../datasets/sourced-cases/README.md) | 15/17 | 28/28 | 0 |
| [12 cases at the counter, distinguished by time](../../datasets/counter-cases/README.md) | 6/6 | 6/6 | 0 |
| [23 cases written by the team](../../datasets/hard-cases/README.md) | 14/15 | 8/8 | 0 |

The previous version, `investigation.v11`, also resolved 35/38 and left 42/42 open, but the individual cases did not all coincide. The rules resolved 0/38. Three cases remain unresolved in the current version: S17 had a card terminal error slip, but the Agent still wanted to ask for more information; Decision 2 blocked the report for S43; and in H04, the note "tiền vay" (loan money) could refer to a dress ("váy") or a loan ("vay"). All three were left open, with no incorrect matches.

## Four demo cases on the current version · 23 Dec 2026

**Configuration.** Prompts `investigation.v12` and `recovery.v6`, model `cx/gpt-6.1-terra`, Decision 2 in `enforce` mode, cut-off date 2 Dec 2026, no cache. The expected amounts and actions came from the engine, not the model.

| Order | Investigation | Recommendation | Amount | Approvers |
|---|---|---|---:|---:|
| ORD-00047 | Carrier collected COD but has not remitted it, overdue | Ask the carrier (`claim_cod`) | VND 418,460 | 1 |
| ORD-00373 | Customer charged twice | Consider a customer refund (`refund_customer`) | VND 931,000 | 2 |
| ORD-02186 | COD due today, not overdue | Wait and check again on 4 Dec 2026 (`wait_and_recheck`) | VND 0 | 0 |
| ORD-00655 | Marketplace deducted a VND 15,000 penalty | Request the basis for the penalty (`request_evidence`) | VND 0 | 1 |

| Metric | Investigation | Recovery |
|---|---:|---:|
| Result from AI | 4/4 | 4/4 |
| Fallback required | 0/4 | 0/4 |
| AI wording shown on screen | 4/4 | 3/4 |
| Engine amount retained exactly | 4/4 | 4/4 |
| No Decision 2 errors or blocks | 4/4 | 4/4 |
| Buyer data exposed | 0 | 0 |
| Model responses | 4 | 4 |
| p50 time | 13.9 seconds | 15.8 seconds |
| p95 time | 17.3 seconds | 19.5 seconds |

The wording of one recommendation was replaced with rules-based wording.

With four orders, p95 is close to the maximum value. This is an operational check, not a statistical measure of accuracy.

**Decision 2 reliability.** During filming, Decision 2 did not respond on some runs, so the system blocked signing for those cases, as designed. Some of the service’s server addresses were unreachable, using up the full 10 seconds allowed. This happened in 3/16 test calls. After the team set a limit of 2 seconds per address, 30/30 test calls returned a result, the slowest in 2.7 seconds.

**What was replaced.** For ORD-00655, the code replaced Recovery’s wording with a rule-based sentence because penalties are a sensitive category. An earlier run that day with `investigation.v7` contained one error: the model said the case lacked a delivery time, although it was there, and Decision 2 missed the error. The team added the actual and promised delivery times to the case the Agent reads first. See the [full example](prompt-engineering.md#ord-00655--validator-replaces-the-proposed-wording-when-evidence-is-insufficient).

**Three payment matching test cases** used the team’s data and were evaluated with `investigation.v7`. The model called the simulation tool twice on its own in each case.

| Case | Simulation result | AI conclusion | Time |
|---|---|---|---:|
| Two orders for the same amount, one bank credit | `ambiguous` | Leave open, request the transfer note | 36.4 seconds |
| Four bank credits, two within the date range | `ambiguous` | Leave open | 30.4 seconds |
| Bank credit off by VND 1 | `infeasible` | Do not match, request the bank statement and receipt | 30.0 seconds |

All three results came from AI, passed Decision 2 and allocated no payments. One note (4.8 seconds) and one batch of contract procedure readings (4.1 seconds) also ran correctly.

## When two sources disagree · 23 Dec 2026

BRD section C.6 fixed three cases in advance (AI-T9 to AI-T11). Each changes one record of a demo order so that two sources contradict each other. A run counts only if the accountant can read both sides of the contradiction in the report. The check was written before the first live run and has not been changed since.

| Record changed | First measurement: rules / with the Agent, five live runs | After the fix: rules / with the Agent, five live runs |
|---|---:|---:|
| AI-T9 · The carrier marks the COD as remitted, but no bank credit exists | Surfaced / 5 of 5 | Surfaced / 5 of 5 |
| AI-T10 · The first payment becomes failed, but the payout statement still pays for two sales | Missed / 4 of 5 | Surfaced / 5 of 5 |
| AI-T11 · A penalty line changes, so the payout lines no longer add up to the batch total | Missed / 0 of 5 | Surfaced / 5 of 5 |

**What this shows.** The first measurement found a gap: the rules opened a separate case for the unbalanced batch, but the case of the order itself did not mention it, and nothing said that a failed payment had been paid out. The team changed the rules on 23 Dec so that both contradictions appear first in the order's own case, and Finora only asks for evidence until they are resolved. The Agent now adds no contradiction that the rules miss here. These three cases led to the fix, so the second column is a regression check, not a blind test. The organisers' 550 cases are unaffected: none of their batches has this contradiction. See [every run after the fix](../quality/conflicting-sources-results.json).

## Comparing low-cost and powerful models · 22 Dec 2026

The team used the same 23 difficult cases from 22 Dec, changing only the agent’s model. No model reached an incorrect conclusion.

| Model | Cases with a known answer | Correctly left open | Cost per case |
|---|---:|---:|---:|
| Terra, currently in use | 14/15 | 8/8 | VND 561 |
| Sol | 14/15 | 8/8 | VND 1,260 |
| Luna | 0/15 | 8/8 | VND 76 |
| Gemma 4 26B | 5/15 | 8/8 | VND 16 |

One final result was recorded per case. When the service failed, the script retried up to twice: Terra 2 retries, Luna 2, Sol 0 and Gemma 40. Cost and time cover only the final attempt. Gemma responded in time for only 5/23 cases. The remaining cases used rule-based text, including all 8 cases correctly left open. See [choosing a model by difficulty](../quality/model-tiers.md) for details and the proposed tiers.

## What AI adds to the rules

| Task | Rules | What AI adds |
|---|---|---|
| Amounts, due dates, statuses | Decide | Nothing |
| Choosing an action | Rank options | Changed no decisions in the 34 cases measured |
| Incoming payments described in words | Match only when the amount and name give a unique match | Reads transfer notes, order notes and the shop’s lessons, then proposes a match |
| Explanation | Template sentences | Links specific evidence to the next check |
| Conflicting evidence | Predefined checks | Selects records to read and tests hypotheses |
| Uncertain matches | Flag as unclear | Sets out the possible matches and the evidence that distinguishes them |
| Statements with correct figures but incorrect meaning | Catch some | Decision 2 catches more |

## Earlier measurements

These figures are for older prompts. They indicate a trend, not the scores for the current version.

| Date · prompt | Method | Main results |
|---|---|---|
| 13 Dec 2026 · Investigation v3, Recovery v3 | 34 cases across 31 shops. A used rules, B used AI and C used AI with shop knowledge | Investigation retained the AI wording in 21/34 cases in B and 23/34 in C. The rest used fallback text. Recovery produced valid results in 34/34 cases in all three groups. Actions that differed from the rules: 0/34. The engine’s amounts were retained in every case. |
| 19 Dec 2026 · Investigation v4, Recovery v5 | Deliberately injected incorrect statements and source errors | Unsafe statements caught: 2/12 by rules, 11/12 with the AI layer added. The privacy filter blocked the remaining statement. Safe statements retained: 12/12. Source inconsistencies detected: 1/3, below the target of 2/3. |
| 20 Dec 2026 · before v7 | Six cases, four agents simulating accountants | Compared with reading the evidence unaided: 42.68 down to 30.62 seconds (−28.3%). Compared with rule-based wording: 45.13 down to 38.54 seconds (−14.6%), but faster in only 2/6 cases. |

**Latency on 13 Dec, group C.** Investigation p50 26.5 seconds and p95 36.0 seconds. Recovery p50 11.5 seconds and p95 14.4 seconds.

**Raw data.** The 13 Dec run is in `docs/submission/evaluation/run.json` and `outputs.csv` in the repository. These files also contain 79 rows per group from a sales channel agent that has since been removed. Rules now assess sales channels, so those rows are not used here. The 19 Dec run is in [confirmation.csv](evaluation/confirmation.csv). The 20 Dec run is in the [time study](../quality/ai-time-study.md).

## Where AI has not helped

- **Choosing an action.** The rules and AI made the same choice in 34/34 cases. Three of the four demo orders in that run had only one valid option, so this measurement left little room for AI to make a difference.
- **Detecting conflicting sources.** After the rules were fixed, they surface all three tested kinds of contradiction without AI. See [the measurement](#when-two-sources-disagree--23-dec-2026).
- **Tables with unfamiliar column names.** The current filter does not send unfamiliar column names to the model, so AI could not match any additional columns in the old test set (0/12 eligible tables). In the new set, [the rules correctly matched 36/36 columns](../../tests/backend/api/test_reviewed_headers.py).
- **Generating suggestions as soon as a case opens.** In the 20 Dec run, the median time was 52.18 seconds with AI and 0.15 seconds with rules. AI saves time only when suggestions are prepared in advance.

## Limitations

- No real accountants or shops have taken part yet. The readers in the time study were simulated agents.
- The live run dataset for the current version comprises four demo cases, 11 incident cases (five runs per case), 24 learning cases and 80 supplementary cases. The team knew the four demo cases in advance and set the expected answers for the remaining cases itself.
- The Decision 2 thresholds are 0.35 and 0.80. The team chose these thresholds and has not yet calibrated them against real data.
- The evaluation tool’s HTTP and token counters return 0 in the current version because network calls run on a separate thread. The table above counts model responses, not HTTP requests. Token costs are measured separately in the [model comparison](../quality/model-tiers.md).
- OCR and AI column matching were not rerun on 22 Dec. Earlier OCR measurements are in the [OCR report](../quality/cloudflare-ocr.md).

## Rerunning the evaluation

The command below runs the four demo cases with live AI, prints the results and does not overwrite the report. Configure the keys as described in the [README](../../README.md).

```bash
FINORA_AI_MODE=live FINORA_DECISION2_MODE=enforce python -B scripts/evaluate.py --arms C --sample-size 0 --dry-run
```

To keep this file, do not run `evaluate.py` without `--dry-run` or with `--render`. Both options overwrite the report with automatically generated tables.
