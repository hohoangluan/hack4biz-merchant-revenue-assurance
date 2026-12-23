# Measuring reconciliation time with Finora suggestions

20 Dec 2026 · Six simulated cases · Four agents acting as accountants · 24 processing runs

The investigation prompt used in the study predates v7, the version currently in use. Results for the current version are in the [evaluation report](../submission/evaluation.md).

**With suggestions already available, handling time across six cases fell by 12.07 seconds compared with reviewing supporting documents alone, a reduction of 28.3%.** Both methods produced 6/6 correct answers. If readers have to wait for Finora to generate suggestions on demand, system processing time exceeds the handling time saved. These measurements are for simulated agents. No measurements are available yet for practising accountants.

For pair C/D, average handling time per case was **30.62 seconds divided by 6, or 5.10 seconds** with suggestions already available, compared with **7.11 seconds** when reviewing supporting documents alone (42.68 seconds for six cases).

## Separating the benefits of suggestions from those of AI alone

Each pair worked on the same six cases. Each reader received three cases with AI enabled and three control cases. For each case, the two readers used different modes. A and B used Finora’s rules-based explanations as the comparison. C and D used a screen showing only order details and a list of supporting documents. Both pairs used the same six AI-enabled results.

| Pair and mode | Handling time for 6 cases | Document opens | Median time to request the correct document | Correct on all 3 criteria |
| --- | ---: | ---: | ---: | ---: |
| C/D · Documents only | 42.68 seconds | 9 | 3.04 seconds | 6/6 |
| C/D · AI suggestions | 30.62 seconds | 6 | 2.50 seconds | 6/6 |
| A/B · Rules-based explanations | 45.13 seconds | 8 | 3.07 seconds | 6/6 |
| A/B · AI suggestions | 38.54 seconds | 7 | 2.94 seconds | 6/6 |

**Compared with the original supporting documents**, the median paired reduction was 1.07 seconds. All six differences were positive, but the difference for R05 was only 0.004 seconds, effectively a tie. When each case was excluded in turn, the reduction in total time for the remaining five cases ranged from 18.7% to 32.3%.

**Compared with rules**, total time fell by 6.59 seconds, or 14.6%. Only 2/6 cases were faster, and the median paired difference was negative 0.23 seconds. Excluding P06 alone, the remaining five cases took 9.1% longer with AI enabled. It is too early to conclude that AI consistently makes processing faster than rules. The 28.3% reduction also includes the benefit of Finora bringing the data together.

## Individual cases

Times are in seconds. The two C/D columns show one comparison pair. The two A/B columns show the other. The final column measures the time the system took to generate the AI-enabled result, including the wait for the provider.

| Case | Business scenario | C/D documents only | C/D with AI | A/B rules-based | A/B with AI | AI suggestion generation |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| P06 | Repeat QR scan after payment in full | 11.099 | 4.927 | 14.286 | 4.880 | 49.427 |
| C08 | COD just past the grace period | 5.207 | 4.850 | 5.522 | 5.917 | 54.130 |
| R05 | Duplicate charge being refunded | 5.366 | 5.362 | 5.817 | 5.242 | 51.869 |
| R01 | Charged twice, not yet refunded | 8.658 | 5.257 | 6.686 | 8.619 | 52.490 |
| C06 | Overdue COD | 6.433 | 4.837 | 6.525 | 6.592 | 59.623 |
| R10 | Order cancelled, refund instruction pending | 5.922 | 5.383 | 6.297 | 7.292 | 51.099 |

In P06, for example, two payments of VND 300,000 and VND 500,000 already covered the full order value. Transaction PAY-800014 collected an additional VND 500,000. Both readers who received AI suggestions opened the correct transaction, PAY-800014, once. Both control readers opened all three transactions. The time difference was largely down to the number of additional documents to review. Before signing, the signer still needs to check that the correct transaction has been selected for the refund request.

## System processing time and accuracy

The median time to generate C03 and C05 suggestions in two independent runs was 52.18 and 50.90 seconds per case. The 30.62 seconds reported above measures handling time across six cases with suggestions already available.

- The system was rerun on simulated data for MCH-901 and MCH-902 as at 2 Dec 2026. Each run used a separate in-memory state store. Timing covered case creation, knowledge loading and the C03 investigation, ending when the C05 proposal was ready and the explanation appeared on screen. It excluded the creation of shared financial data. Two tasks ran in parallel in each batch. The AI-disabled group was timed first, followed by the AI-enabled group.
- With Terra `cx/gpt-6.1-terra` and Gemini `gemini-decision-2` in mandatory verification mode, there were **49 responses** across six cases. All six passed both checks. The final version retained the AI’s C03 explanation verbatim in 4/6 cases, used rules-based facts for R05 and R10, and retained the AI’s C05 rationale in 6/6 cases. The control group with the models disabled had 0 responses. This was a new run, separate from the [earlier ten-case reading trial](reader-trial/README.md).
- Median generation time per case was **52.18 seconds with AI enabled** and **0.15 seconds with AI disabled**. The median paired increase was 52.01 seconds. This measurement includes processing within Finora and the wait for the model. It does not isolate the provider’s inference time.
- If readers have to wait for each case to finish generating before they can read it, adding system processing time to handling time for each run gives **349.25 seconds versus 42.68 seconds** for C/D and **357.18 seconds versus 46.02 seconds** for A/B. These totals sum the time spent on individual cases. They are not the elapsed time for a batch running in parallel. The documents-only mode has no suggestion generation step.
- The [business answer key](../../datasets/merchant-scenarios/expected.csv) and [target document IDs](../../scripts/merchant_scenarios/reader_trial.py) were in place before the timing run. A result counted as correct only if the action, amount and document opened all matched. R05 and R10 required a decision to wait, with a new proposed amount of VND 0. [Independent tests](../../tests/backend/evaluation/test_time_study.py) checked the action, amount and number of approvers required for the system’s proposal. No automatic signing or transfer of funds took place.

## Timing method and limitations

The agents read independently using the same command-line program. They received neither mode labels nor the answer key. Readers could recognise a case sheet containing only supporting documents. Each reader saw each case once. The order was fixed in advance, with modes alternating and the order varying between readers. There were no artificial delays. Readers were asked to open as few documents as needed to reach a decision. They had to open the documents on which they based their decision.

The monotonic clock `perf_counter_ns` ran from the point when the program was about to display the case until it received a valid submission command. This included the time the agent spent reading, choosing commands, calling tools and starting processes. Timing for document retrieval stopped when the program first received a command to open the target ID. Scheduling variability may exceed the smaller differences. The study did not measure typing time, approval signing time, partner response time or the time staff took to perform the task on the web interface.

The percentage reduction is the total control time minus the total time with AI, divided by the total control time. The calculation uses unrounded figures and includes all runs. The difference is exactly 0 percentage points for both pairs. The sample is small, the runs share the same data and each mode was read only once per case in each pair. Do not translate the results into staff hours, ROI or commitments to retailers. The next validation step is to assign A/B sheets to practising accountants following the [measurement procedure for participants](reader-trial/README.md).

## Repeat the validation

Open the [inputs and validation status](ai-time-study/generation.json), the anonymised answers [A](ai-time-study/answers-A.json), [B](ai-time-study/answers-B.json), [C](ai-time-study/answers-C.json), [D](ai-time-study/answers-D.json) and the [results for each pair](ai-time-study/results.json). Run the two commands below from the root directory to rescore the answers. No model connection is required.

```powershell
python -B -m scripts.merchant_scenarios.time_study --folder docs/quality/ai-time-study --score
python -B -m pytest -q tests/backend/evaluation/test_time_study.py
```

To repeat the reading exercise with the same prompts, create a new directory and copy only the inputs. Assign an independent reader to each letter A, B, C, D. Each reader runs only their own command. Use `open CODE` to open a supporting document and `submit ACTION AMOUNT CODE` to submit the answer and receive the next case. Choose `refund` for a refund submitted for approval, `claim` for overdue COD using the amount net of fees, `wait` for a pending refund, `clear` for a match and `verify` when a penalty needs verification. Enter the amount in whole VND without separators. Enter 0 when waiting or only verifying.

```powershell
$trial = New-Item -ItemType Directory -Path ".cache/timing-$([guid]::NewGuid())"
Copy-Item docs/quality/ai-time-study/generation.json $trial.FullName
python -B -m scripts.merchant_scenarios.time_study --folder $trial.FullName --prepare
python -B scripts/merchant_scenarios/timed_reader.py --folder $trial.FullName A start
# Continue with A open CODE, then A submit ACTION AMOUNT CODE. Repeat separately for sheets B, C and D.
python -B -m scripts.merchant_scenarios.time_study --folder $trial.FullName --score
```

To remeasure the generation time as well, choose another empty directory and use `--measure-live` instead of the two steps of copying the inputs and running `--prepare`. This command calls the two configured providers using simulated data. It may incur costs and return different results. Once all four sheets are complete, use the `--export` option with the path to a new directory to save the evidence with internal clock timestamps removed.
