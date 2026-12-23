# Item 5 · Product screens

Screenshots taken on 22 Dec 2026. The screens are in Vietnamese, the language of the accountants who use them. The source data is the organisers’ simulated dataset, with a cut-off date of 2 Dec 2026. M06 and the three cases at the bottom of the page include additional simulated evidence created by the team. Codes M01–M10 match the screen codes in the [BRD](../finora-brd.docx). To open each screen yourself, follow the [Testing](../../../README.md#testing) section.

**Quick guide by order**

| Store | Journey |
|---|---|
| Denim Dust Studio (MCH-011) | ORD-00373 charged twice: [M03](m03-thu-trung.png) → [M05](m05-hai-chu-ky.png) → [M06, after adding receipts](m06-theo-doi.png) |
| Denim Dust Studio (MCH-011) | Penalty on ORD-00655: [M02](m02-doi-chieu.png) → [M04](m04-can-cu-phat.png) |
| Organic Góc Bếp (MCH-018) | [M01](m01-hang-doi.png) → [M07, overdue so an enquiry is needed](m07-cod-qua-han.png) or [M08, not overdue so wait](m08-dang-ve.png) |

## Accountant

Mai opens the app to see what to do first, where the money is and which documents prove it.

### M01 · Queue

Customers’ money comes first. Next are card disputes and deductions where the response deadline is unknown or at most two business days away. Within each group, the earliest deadline comes first, followed by the largest amount. Payments not yet due are kept separate to avoid claims made in error.

![Organic Góc Bếp’s queue](m01-hang-doi.png)

### M02 · Matching the order, payout statement and bank statement

![Matching ORD-00655](m02-doi-chieu.png)

### M03 · Customer charged twice, refund required

The customer was charged VND 931,000 twice for ORD-00373. The refund is based on the amount the customer paid, without deducting the payment gateway fee.

![ORD-00373 charged twice](m03-thu-trung.png)

### M04 · Marketplace penalty

VND 15,000 was deducted from ORD-00655. The customer received the order on time, but the case lacks the handoff time to the carrier. Finora therefore only asks Shopee for the basis for the penalty calculation. It does not yet request repayment.

![Requesting the basis for the penalty on ORD-00655](m04-can-cu-phat.png)

### M06 · Tracking after handoff

After the simulated handoff of ORD-00373, the team uploaded two sample receipts. Of the VND 931,000 due for refund, VND 300,000 has been refunded and VND 631,000 is pending. The accountant tracks the existing instruction without creating another one.

The case closes only when there is evidence that the instruction has been carried out. If the partner refuses, the case goes back to investigation. If the partner has not responded, Finora reminds the accountant after five business days or on the contractual deadline, whichever comes first.

![Tracking Denim Dust’s case](m06-theo-doi.png)

### M07 · Overdue cash on delivery (COD) payment

J&T collected VND 436,000. After a fee of VND 17,540, VND 418,460 remains to be transferred. The accountant must confirm the cause before signing.

![Overdue COD payment for ORD-00047](m07-cod-qua-han.png)

### M08 · Payment in transit, not overdue

Here too, the money has not arrived, but the VND 120,990 for ORD-02186 is due today, 2 Dec 2026, and not overdue because the grace period runs to 3 Dec. Finora schedules another check for 4 Dec 2026 and does not recommend making a claim.

![Payment in transit for ORD-02186](m08-dang-ve.png)

### M13 · Investigation Agent, what sets Finora apart

The three screenshots below are from [six publicly reported incidents reconstructed using simulated data](../../../datasets/incident-cases/README.md). They were taken on 23 Dec 2026 using real AI.

**Payment not fully explained.** The VND 1,020,960 received is less than the value of any of the orders. The Agent makes no match. Finora identifies a shortfall of exactly VND 600,000 and specifies which payout statement to request from OnePay.

![The Agent leaves the case open and identifies the evidence to request](m13-dieu-tra-thieu.png)

**Two possible matches, both of which close the books.** Two orders are each worth VND 383,000. Finora reruns reconciliation for each possible match on a copy of the books. The books close either way, so Finora does not choose on the accountant’s behalf.

![Both possible matches account for the full amount](m13-dieu-tra-hai-cach.png)

**Additional evidence identifies the right order.** The amount is the same, but there is now a record of the carrier’s response. The Agent recommends one order, quotes the response verbatim and still leaves the other possible match available for the accountant to select. The balance remains unchanged.

![The Agent recommends a match and awaits the accountant’s confirmation](m13-dieu-tra-du.png)

### Reviewing the contract transcript

Mai checks the transcript against the original PDF and reviews the highlighted areas before sending it to the business owner for approval. The appendix is used for checking against the original. It does not automatically change the fee schedule, payment schedule or amount in the case.

![Data sources](m12-hop-dong.png)

## Business owner

Lê Hà needs to know how much money has arrived, what decisions are pending and which channels need attention.

### Cash flow

Payments received, payments in transit, shortfalls and refunds due to customers are shown separately.

![Denim Dust’s cash flow](m11-dong-tien.png)

### M05 · Second signature

Nguyễn Thu Mai has signed at step 1. Although the amount is only VND 931,000, this proposal changes the books, so Lê Hà must sign at step 2. Hà can request a review or approve the proposal and perform a simulated handoff. Finora does not transfer money. The signing process appears in the [video](../video/finora-demo.mp4) from 01:11 to 01:28.

![Business owner’s approval inbox](m05-hai-chu-ky.png)

### M09 · Channel recommendations for two stores

The rules generate the recommendations without calling AI. Both stores retain the Website channel subject to conditions.

- **Góc Bếp** checks the VND 70,000 in missing delivery fees across two OnePay orders. Current card fees are VND 44,717 on VND 2,152,000, approximately 2.08%. The VND 526 line in the screenshot is a separate e-wallet scenario and does not offset the OnePay shortfall.
- **Denim Dust** updates the incorrectly recorded MoMo fee schedule. Current e-wallet fees are VND 86,085 on VND 5,739,000, approximately 1.50%.

The analysis page of a channel shows two rates separately. For Denim Dust's Website channel, 22/26 eligible orders were paid in full (84.62%) and 20/28 of all orders are fully matched (71.43%). The two orders left out of the first rate are listed with the reason, and each order opens from the list.

![Denim Dust: full receipt rate, full match rate and excluded orders](m09-ty-le-khop.png)

Only consider EcomPay if its quote for the same group of transactions offers a lower total cost and payments arrive no later.

![Organic Góc Bếp: OnePay omitted delivery fees](m09-kenh-goc-bep.png)

![Denim Dust: incorrectly recorded MoMo fee schedule](m09-kenh-denim.png)

### M10 · Data rights

Each purpose requires separate consent, which can be withdrawn. Reconciliation continues as normal without consent.

![Data usage rights](m10-quyen-du-lieu.png)

## Three cases outside the case brief

The files and instructions for running the examples are in [docs/examples/showcase](../../examples/showcase/README.md).

**Two orders, one payment.** The transfer note also contains an embedded instruction. Finora matches the payment to neither order and asks only for supporting documents.

![Two orders for VND 247,000 each](ca1-hai-don-mot-khoan.png)

**Payment received, then reversed.** The closed case automatically reopens for exactly VND 418,460.

![Payment reversed by the bank](ca2-tien-bi-dao.png)

**Refund instruction pending.** The shop still owes the customer VND 631,000, but Finora prevents a second refund instruction from being created.

![Refund instruction pending](ca3-dang-cho-hoan.png)
