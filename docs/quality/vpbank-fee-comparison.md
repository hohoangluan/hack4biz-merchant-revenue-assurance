# What would the retailer gain by switching to VPBank?

**Checked on 20 Dec 2026.** Simulated data as at 2 Dec 2026. Short answer: on the 8 OnePay card transactions for `MCH-018`, fees could be VND 17,653 lower or VND 9,411–13,715 higher, depending on the types of card customers used. The card mix is unknown, so Finora does not recommend switching payment gateways. An actual quote is needed before making a decision.

The channel review ([`channel_review`](../../src/backend/channel_review/rules.py)) uses rules and does not call an AI model.

## When does Finora suggest a change?

- **Change a process.** The same cause occurs independently at least twice on the same channel, with the same payment method and partner. Two orders in one batch count as one occurrence.
- **Switch or add a channel.** The retailer has confirmed the terms and costs of the option, and the net benefit is positive. The option with the highest net benefit is selected.
- **Published fees alone are not enough to recommend switching payment gateways.** The fee schedule appears only in the comparison section for the business owner's reference.

| Retailer and channel | Figures | Rules-based result |
| --- | --- | --- |
| `MCH-018` · website, OnePay cards | Payments arrived on time for 8/8 orders and in full for 6/8. Batches `STL-00295` and `STL-00877` were each missing VND 35,000 in delivery fees paid by customers | Keep the channel. Check delivery fees separately before finalising the payout statement |
| `MCH-011` · website, MoMo wallet | The books used an outdated fee schedule, resulting in a VND 4,264 difference across 2/7 orders | Keep the channel. Update the fee schedule according to its effective date |
| `MCH-011` · Shopee | One order was VND 15,000 short. This has not recurred | Keep the channel. EcomPay accepts payments on the retailer's own website. It does not replace the marketplace's role in holding and paying out funds |

## Card fees with EcomPay

![Comparison of OnePay and EcomPay card fees on 8 transactions](screens/vpbank-web-card.png)

The calculation covers 8 card transactions totalling VND 2,152,000. The assumed saving is not added to the VND 70,000 shortfall above. [View on mobile](screens/vpbank-web-card-mobile.png).

| Calculation basis | Transaction fees | Compared with the current VND 44,717 |
| --- | ---: | ---: |
| Recorded by OnePay | VND 44,717 | Baseline |
| All Napas debit cards, 0.7% plus VND 1,500 per transaction | VND 27,064 | VND 17,653 lower |
| All international cards in Vietnam, 1.4–1.6% plus VND 3,000 per transaction | VND 54,128–58,432 | VND 9,411–13,715 higher |

The comparison covers transaction fees only, with the total rounded to the nearest dong. It excludes tax, maintenance fees, terminal rental, card token storage and switching costs. Under the Napas assumption, additional costs of VND 17,653 or more would wipe out the saving for the period. The payout schedule, customer payment success rate and ability to match order IDs also need to be confirmed.

The screen shows the lowest-fee scenario only if its fees are lower than the current fees. If the fee ranges overlap, the screen draws no conclusion about savings. **Xem cách tính và biểu phí** (View calculations and fee schedule) opens each scenario. [Screenshot of a sample calculation for one transaction](screens/vpbank-fees.png).

## Scope of each source

- [VPBank fee schedule for online card payments, page 2](https://www.vpbank.com.vn/-/media/vpbank-latest/tai-lieu-bieu-mau/bieu-mau/sme/bieu-phi-cac-dich-vu-chap-nhan-thanh-toan-the.pdf#page=2) took effect on 1 Aug 2024. The example is for standard merchants with fewer than 10,000 transactions per month in Vietnam. The international card maintenance fee is VND 700,000 per merchant ID per month. Above this threshold, the international card processing fee is VND 2,000 per transaction. Check with the bank if the volume is exactly at the threshold.
- [Fee schedule for in-person payments, page 1](https://www.vpbank.com.vn/-/media/vpbank-latest/tai-lieu-bieu-mau/bieu-mau/sme/bieu-phi-cac-dich-vu-chap-nhan-thanh-toan-the.pdf#page=1) lists transaction fees and terminal rental separately. POS terminal fees are not included for website orders.
- [SePay's announcement of 6 Nov 2025](https://sepay.vn/blog/sepay-hop-tac-cung-vpbank-tich-hop-cong-thanh-toan-ecompay/) describes the international card package offered through SePay. T+1 applies only to this package. It is not a commitment by VPBank to credit the account directly.
- [The 2026 QR Payment programme](https://www.vpbank.com.vn/uu-dai/sme/mot-ma-qr-quan-ly-da-phuong-thuc-thanh-toan) is a conditional offer. Do not assume that cash on delivery (COD), bank transfers and all types of wallet are fee-free.

## Rechecking

- `python -B -m pytest -q tests/backend/channel_review tests/backend/financial_intelligence/test_rail_evidence.py tests/backend/recovery/test_service_promotion.py` checks the selection rules, the fee schedule and whether trace request letters are free of advertising for banking services.
- `node --test tests/frontend/bank-reference.test.mjs` checks the fee calculations in the user interface.
- When a source changes, update [`channel_review/vpbank.py`](../../src/backend/channel_review/vpbank.py), then run `python -B scripts/export_bank_references.py`.
