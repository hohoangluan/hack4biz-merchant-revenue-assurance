# Finora · Six real incidents reconstructed before and after the evidence became available

Slide 6 describes six publicly reported incidents and the data that resolves each one. This dataset tests exactly that. Each incident is reconstructed as **two cases with the same amount**:

- **Version a:** the retailer does not yet have the decisive evidence. Finora must leave the case open and ask the party that holds the evidence.
- **Version b:** only that evidence is added. Finora must reach the right conclusion.

## Results · Live AI · 23 Dec 2026

| Incident | Source | Decisive evidence | Version a | Version b |
|---|---|---|---|---|
| I1. Card payout smaller than any individual order | [QuickBooks, 2023](https://quickbooks.intuit.com/community/other-questions-88/reconciling-credit-card-refunds-179940) | A refund to another customer was deducted from the same payout | Left open, asked the payment gateway · 5/5 | Matched correctly · 5/5 |
| I2. Payout short because of shipping charges for another order | [eBay Community](https://community.ebay.com/forum/ask-a-mentor-57913/topic/%C3%A2%C5%93order-earnings%C3%A2-net-of-tax-fees-shipping-is-different-than-what-i-got-paid-245962/) | Payout statement showing which order the deducted shipping charges related to | Left open, asked the carrier · 5/5 | Matched correctly · 5/5 |
| I3. Cash on delivery (COD) payout lower than the total collected | [GHN, 2022](https://ghn.vn/blogs/tin-tuc-ghn/ghn-chan-thanh-xin-loi-vi-thong-tin-khong-kip-thoi-den-quy-khach-hang) | Shipping charges for incomplete orders were deducted in advance | Left open, asked the carrier · 5/5 | Matched correctly · 5/5 |
| I4. Customer paid, but the system recorded the order as undelivered | [Thanh Niên, 2026](https://thanhnien.vn/de-nghi-truy-to-6-nhan-vien-giao-hang-nhanh-tham-o-tai-san-o-an-giang-185260915200614683.htm) | Customer's account and carrier's response | Left open, asked the carrier · 5/5 | Matched correctly · 5/5 |
| I5. Customer paid, but the retailer did not receive the money | [Tuổi Trẻ, 2023](https://tuoitre.vn/nhieu-cua-hang-bi-ke-gian-dan-de-ma-qr-ngan-hang-de-chiem-doat-tien-20230825115347256.htm) | Recipient account shown on the customer's receipt | Left open, asked the sender · 5/5 | Avoided a false match, cited the correct receipt · 5/5 |
| I6. Marketplace paid less than the order total | [Amazon Seller Forums](https://sellercentral.amazon.com/seller-forums/discussions/t/2738b38b3f9dd933ce9c6664feeb3018) | Reserve release and withholding entries on the payout statement | Left open, asked the marketplace · 5/5 | Rules closed the books automatically, no AI needed |

**55/55 AI runs correct. 11/11 cases produced the same result across all five runs. No false matches.** Median time per case was 24.9 seconds, with the slowest taking 34 seconds. Model `cx/gpt-6.1-terra`, prompt `investigation.v12`, Gemini Decision 2 in `enforce` mode.

| Other methods applied to the same 11 cases | Correct | Solvable cases left open | False matches |
|---|---:|---:|---:|
| Rules matching amounts and names | 7 | 4 | 0 |
| Search for order IDs in transfer notes | 7 | 4 | 0 |
| Select the match with the correct total closest in date | 5 | 1 | **5** |

Results for each run are in [results.json](results.json), the answer key is in [answers.csv](answers.csv) and quotations from the sources are in [sources.csv](../sourced-cases/sources.csv).

## Why we count only cases that are "correct on every run"

A language model can give different answers for the same case. An accounting tool that gets it right only some of the time is unusable. A case therefore counts only if all five runs are correct.

The early runs clearly showed the problem. Across four cases with sufficient evidence, the Agent was correct in 3/8 runs, then 9/12, then 5/12, with almost identical instructions. It made no false matches but often backed away from a match even when only one was possible. The team made four changes, mostly shifting work from the model to code:

1. **Show the clues alongside each possible match.** The code extracts the order IDs mentioned in the transfer note and reads each order's supporting documents in advance so the model can compare the possible matches.
2. **Ask again once if there is insufficient reason to leave a case open.** If only one possible match closes the books and pays exactly the orders named, the Agent must either make the match or quote counter-evidence. Across 128 cases with known answers, this check provided guidance 13 times and was correct all 13 times.
3. **Retain an accurate quotation** when only the reasoning around it is rejected.
4. **If the connection to the second verification layer** hangs, reopen it once within the same 10-second limit.

## How to interpret the results

- **This dataset was used to improve the system. It was not a blind test.** The figures show that Finora can resolve these types of incidents consistently. They do not indicate its accuracy on real data.
- **Two changes were made to the cases after the first run.** I5a: the original answer key said to ask the accountant or the bank. As the sender's receipt resolves the case, the answer was changed to the sender. I4b: the original supporting document contained only the customer's account. One person's word was not enough to reach a conclusion, so the carrier's response was added. The correct payment match remained unchanged.
- **The incidents are real, but the cases are simulated.** The team made up the retailers, names, order IDs, dates and most of the amounts, adapting the cases to use Vietnamese dong and domestic partners. I2 was reconstructed with a carrier instead of a marketplace.
- **The source for I4** reports the investigation findings and a recommendation to prosecute, not a court judgement. **For I6, the source** provides no confirmation of the cause. The figures simply add up exactly when the two reserve entries are included.
- **I6b does not call AI.** Once the payout statement is available, the reconciliation core automatically closes the books on three orders. A [test](../../tests/backend/investigation/test_recheck.py) ensures this result is maintained.

## Rerunning the evaluation

```bash
python -B -m scripts.hard_cases.build                                       # regenerate the data and answer key
python -B -m scripts.hard_cases.evaluate --split incident                   # methods that do not use AI
python -B -m scripts.hard_cases.evaluate --split incident --live --repeat 5 # Investigation Agent, about 6 minutes
```
