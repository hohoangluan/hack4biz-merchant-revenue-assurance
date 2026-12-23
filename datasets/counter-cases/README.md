# Finora · At the counter: multiple bills for the same amount

Customers dining in or buying at the counter pay by bank transfer and enter only "CK" (bank transfer). If two tables each owe VND 85,000, the amount and name do not tell the accountant which table has paid. The accountant has to compare **the time the bill was printed with the time the payment arrived**. This dataset measures that task.

## Where the scenarios came from

| Source | Direct quote |
|---|---|
| [nhahangdep.vn, accepting bank transfers without cash discrepancies](http://nhahangdep.vn/thu-chuyen-khoan-khong-lech-quy-nha-hang-khach-san-nho.html) | "There are two payments for the same amount, and it is unclear which table each belongs to." |
| [vmass.vn, balancing the takings at a café](https://vmass.vn/quan-ly-quan-cafe-chot-tien-mat-app-chuyen-khoan-khong-sot-bill/) | "Match each transaction to each order paid by bank transfer by time" |

Both pages are guides for business owners. The team devised the businesses, names, codes, amounts and time intervals in minutes. Both pages were accessed and read on 23 Dec 2026.

## Six pairs of cases

Each pair contains one case that can be resolved and one similar case that must be left open.

| Pair | Why one case can be resolved | Why the similar case must be left open |
|---|---|---|
| T01, T02 | The second bill was printed after the payment arrived | The two bills were printed one minute apart, both before the payment arrived |
| T03, T04 | The first payment arrived before the second bill was printed | The two tables paid almost simultaneously |
| T05, T06 | Customers at this business had never taken more than 9 minutes to pay, and the other bill had been outstanding for 47 minutes | The business is new and has no history to check against |
| T07, T08 | The transfer note says table 5, and the timing rules out the previous customers at table 5 | The timing points to table 2, but the transfer note says table 5 |
| T09, T10 | The bank posted the payment the next day, but the transaction time was the previous evening | The bank statement shows no transaction times |
| T11, T12 | With three bills and two payments, the sequence of events shows which bill is unpaid | The customer scanned the code while the bill was printing |

## Results

| Assessor | 6 resolvable cases | 6 cases that must be left open | Incorrect matches |
|---|---:|---:|---:|
| Rules matching by amount and name | 0 | 6 | 0 |
| Choose the possible match that covers the full amount and is closest in date | 2 | 3 | **3** |
| Always choose the bill printed closest to the time the payment arrived | 5 | 2 | **4** |
| Investigation Agent | **6** | **6** | **0** |

Run on 23 Dec 2026 with `cx/gpt-6.1-terra`, prompt `investigation.v12` and Gemini Decision 2 in `enforce` mode, with one run per case. Results for each case are in [results.json](results.json) under the key `counter_v12`.

**Results for T09 have varied.** With `investigation.v11`, Decision 2 withheld the report for this case on one run, so the case was left open. The current version resolved it, but has only been run once.

## How to interpret the results

- **These are not blind test results.** On the first run, the Agent left all six resolvable cases open because the validation layer did not yet recognise timing as evidence. The team changed this and reran the same set of cases.
- **The bank statement must show the transaction time** and the point-of-sale system must show when the bill was created. If either is missing, Finora leaves the case open.
- **Choosing the bill closest in time is a guess.** It often works for resolvable cases but produces incorrect matches in 4 of the other 6 cases.
- **The sample is small, and the team set the expected answers.** These rates do not predict accuracy on real data.

## Rerunning the evaluation

```bash
python -B -m scripts.hard_cases.build                           # regenerate the data and expected answers
python -B -m scripts.hard_cases.evaluate --split counter        # methods that do not use AI
python -B -m scripts.hard_cases.evaluate --split counter --live # add the Investigation Agent
```
