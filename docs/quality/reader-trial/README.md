# Measuring the impact of reconciliation suggestions on accountants’ decisions

**No measurements from real accountants yet.** Two agents acted as independent readers. Each received a form with the mode hidden and had not seen the answers. Both scored 10/10 cases against three criteria: action, amount and evidence. Across the six comparison scenarios, both modes scored 6/6, a difference of **0 percentage points**. This result does not yet show that AI helps accountants work faster or more accurately.

## Evidence to date

| Case group | Reader A | Reader B | Total correct responses |
| --- | ---: | ---: | ---: |
| AI on, including parts that fell back to rule-based explanations | 3/3 | 3/3 | 6/6 |
| AI off, with data and rule-based explanations still available | 3/3 | 3/3 | 6/6 |
| Controls for penalties based on handoff time | 2/2 | 2/2 | 4/4 |
| Controls for matched transactions | 2/2 | 2/2 | 4/4 |

Each comparison scenario appeared once in each mode, with the same data and evidence. The six scenarios covered two overpayments, two overdue COD shipments and two pending refund requests. The four controls on each form were scored separately. There were no serious errors, as defined below, in the two simulated reader runs. No estimates of seconds saved, questions asked or corrections made by people were drawn from those runs.

The simulated dataset was finalised on 2 Dec 2026. The [facilitator’s answer key](facilitator.json) records 51 model responses received while generating the six AI-on cases. This is a technical response count. All six cases passed two independent checks. The final version retains the model’s C03 investigation explanation in 4/6 cases and its C05 rationale for the recommendation in 5/6 cases. Parts replaced with facts or existing templates remain in the AI-on group to reflect the actual experience.

**Changes after the simulated reader runs.** The readers flagged a risk that cancelled orders might be mistaken for orders that still require payment collection. The released forms use the label “Giá trị đơn ban đầu” (Original order value), explain the terms `pending`, `remitted_at` and `trace`, and distinguish pending refund requests from COD payments still pending after the grace period. A COD trace request only verifies the amount net of fees. There is no payment instruction. The evidence, suggestions, grouping and order are unchanged. The 10/10 results above came from the runs before the label change. Browser automation was used to check that readers could open evidence, answer all 20 questions, and download and score both forms using the existing answers. The effectiveness of the new wording still needs to be assessed by real users.

## Running a trial with real participants

1. Separate participants who are new to reconciliation from those with reconciliation experience. Within each group, randomly assign A and B in pairs to balance participant numbers. Each participant completes **one** form. Form B reverses the order and switches the mode of each comparison case, helping to limit recall of answers.
2. Give each participant only one file, [form A](form-A.html) or [form B](form-B.html), to open in a browser. Do not send the folder, scoring instructions or answer key. Do not disclose the mode, prompt participants with answers or use real customer evidence. Participants can stop by closing the page.
3. Let participants review the case on their own and select the action, the new amount and the evidence they opened that supports their decision. The observer records each instance of the participant asking for information already provided in the case and each instance of a recommendation needing correction to match the evidence. Record 0 if none. Enter both counts after the participant finalises their choices and before moving to the next case. If the session is interrupted, report this separately because the timer does not pause.
4. After completing all ten cases, the participant selects **Tải kết quả** (Download results). Save each anonymised JSON file in a dedicated local folder for the trial. The page does not send data out. Do not combine simulated results or automated test data with results from real participants.
5. Run the command below from the project root. Place the response JSON files in `.cache/reader-responses/`. The scoring command reads the saved forms and answer key without calling the model.

```powershell
$env:PYTHONPATH = 'src'
$responses = (Get-ChildItem -File .cache/reader-responses/*.json).FullName
python -B -m scripts.merchant_scenarios.reader_trial --output docs/quality/reader-trial --score $responses
```

## Interpreting the scores

- `responses` counts submitted forms in each experience group, `forms` breaks down the form counts by A and B, and `n` counts case reviews. Report `new` and `experienced` separately. Check `both_forms` before interpreting differences. A true value confirms that both forms are represented but does not guarantee balanced participant numbers.
- `action_ok` requires the correct action and amount. `exact` also requires the correct evidence code. `serious` counts refund or trace recommendations with the wrong action, amount or supporting evidence. This is a narrow definition. Missing a refund that is due still reduces the accuracy score.
- `found` counts case reviews in which the target evidence was opened. `median_find` is the median time to first open it among reviews in which it was found. `median_total` measures the time from when the case is displayed to the last change to any of the three answers. Both use seconds and exclude time spent on model calls. `repeated`, `edits` and `held` count repeat questions, corrections needed and blocked cases, respectively.
- `median_seconds_saved` subtracts the median time with AI on from the median time with AI off. `exact_delta_pp` and `serious_delta_pp` subtract the AI-off rate from the AI-on rate and multiply by 100. Positive values mean faster performance, higher accuracy or more serious errors, respectively. The figures are aggregated by case review and describe only the sample collected.
- The program rejects forms with missing or repeated cases, duplicate submissions, evidence codes outside the case, unopened evidence, implausible timestamps, and negative or fractional amounts. Data in local files can be edited manually, so trials need to be supervised.
