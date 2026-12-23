# Finora · Difficult cases reconstructed from real situations

Business owners, accountants, carriers and marketplaces described these cases on forums, in the press and on guidance pages. The team kept the links and verbatim quotations, then reconstructed the situations as retail orders and bank statements to test the Investigation Agent. **This is a regression test suite.** The main evaluation, repeated over five runs, is in [six reconstructed incidents](../incident-cases/README.md). On this suite, the Agent resolved 15/17 cases with sufficient evidence, left open 28/28 cases with insufficient evidence and made no incorrect matches. The first run, after the answers were locked, scored 14/17 and 28/28.

## Results

| Method | 17 cases with sufficient evidence | 28 cases with insufficient evidence that must be left open | Incorrect matches |
|---|---:|---:|---:|
| Finora’s rules | 0 | 28 | 0 |
| Search the transfer note for the order ID | 3 | 28 | 0 |
| Choose the possible match with the full amount and the closest date | 3 | 13 | **16** |
| Investigation Agent, first run | 14 | 28 | 0 |
| Investigation Agent, `investigation.v11` | 16 | 28 | 0 |
| Investigation Agent, current version | **15** | **28** | **0** |

Run on 23 Dec 2026 with `cx/gpt-6.1-terra`, prompt `investigation.v12` and Gemini Decision 2 in `enforce` mode, with one run per case. The median time was 22 seconds and the slowest was 52 seconds. Results for each case are in [results.json](results.json) under `sourced_v12`, with the previous version under `sourced`. The first run used `investigation.v10` and is under `sourced_first_run`. The two non-AI comparison methods are under `baselines`.

**Two unresolved cases.**

- **S17.** The customer made another transfer because the card terminal failed, just as the support ticket stated. The Agent cited the ticket but still wanted to ask for more information.
- **S43.** Decision 2 withheld the Agent’s report, so the accountant saw the rules-based report and the payment was left open. The previous version resolved this case. One run is not enough to say which cases yield consistent results.

**Two cases unresolved on the first run but now resolved:**

- **S11.** The order ID was truncated to "DH64", which matched only one order. On the first run, the Agent still asked for the full ID.
- **S13.** This was a Finora error, not a model error. The name-masking filter interpreted "phan tien hang" (phần tiền hàng, the portion covering the goods) as a person with the surname Phan and blocked the report. S30 and S33 were also blocked because of "phan con lai" (the remaining portion). After the fix, all three cases gave the correct results when rerun, under `sourced_after_filter_fix`.

## What the 45 cases cover

| Group | Number of cases | Example |
|---|---:|---|
| Bank transfers, QR codes, card terminals | 21 | Two payments of VND 250,000, three orders each awaiting VND 250,000 |
| Cash on delivery (COD) carriers | 15 | Carrier deducts return shipping charges for another order, delivery worker keeps the money, transfer goes to the wrong account |
| Shopee and TikTok Shop marketplaces | 9 | Refund for an earlier order deducted from a new payout, marketplace withholds part of the payout |

Only situations involving retailers selling to consumers were included, in line with the target customer group in BRD section 1.4. The team read more than 60 pages and excluded business-to-business cases such as amounts owed under contracts and dealer bonuses.

## What a pair of cases looks like

A seller on the eBay forum: *"They held the cost of shipping on the second item out of my first payout."* The shipping fee for the second order was deducted from the payout for the first.

GHN transfers VND 199,600. Two orders each have net proceeds of VND 245,100 and two returned orders each have shipping charges of VND 45,500, so **four possible matches give the exact amount down to the last đồng**.

| Case | Transfer note | Expected answer |
|---|---|---|
| [S38](cases.md#s38) | "GHN COD tru cuoc don hoan" (GHN COD less shipping charges for a returned order) | Leave open and request GHN’s payout statement |
| [S39](cases.md#s39) | "GHN COD don 8901 tru cuoc don 8904" (GHN COD for one order less shipping charges for another) | Payment for order 8901 less shipping charges for order 8904 |

## Files

| File | Contents |
|---|---|
| [cases.md](cases.md) | Each case: quotation, reconstructed evidence, expected answer and Agent’s response |
| [sources.csv](sources.csv) | 30 situations on 28 pages: links, access dates and quotations |
| [provenance.csv](provenance.csv) | For each case, what came from the source, what the team added and the basis for the expected answer |
| [answers.csv](answers.csv) | Expected answers, locked before running the AI |
| [package](package/data) | Orders, payments, waybills, refunds, support tickets and bank statements |

## How to interpret the results

- **Names, IDs, dates and most amounts are simulated.** Only the situations and quotations are real.
- **The team added details to create pairs of cases.** 22 cases are variants devised by the team, 11 have causes confirmed by the source and in 12 the source itself states that the evidence is insufficient.
- **The 21 bank transfer cases were run during development.** The prompt was not adjusted for those individual cases. The 24 carrier and marketplace cases had never been run before the first run described above: 9/9 resolved, 15/15 left open.
- **The current version’s results are not blind test results.** The team reviewed the errors from the first run before making changes.
- **The team set the expected answers.** No independent accountant has reassessed them.
- **Some sources are articles by service providers,** not accounts from individual retailers.
- **The sample is small,** with one run per case. These rates do not predict accuracy on real data.
- **The Agent does not learn from this suite.** Learning is measured separately in the [cases written by the team](../hard-cases/README.md#can-the-agent-learn).

## Verify and rerun

```bash
python -B -m scripts.hard_cases.build                                   # regenerate the data and expected answers
python -B -m scripts.hard_cases.provenance --check                      # reopen each page and find the quotation
python -B -m scripts.hard_cases.evaluate --split sourced                # non-AI methods
python -B -m scripts.hard_cases.evaluate --split sourced --live         # include the Investigation Agent
```

The check on 23 Dec 2026 found the quotations in 28/30 sources. IN07 and IN08 block automated access, so they must be opened in a browser.
