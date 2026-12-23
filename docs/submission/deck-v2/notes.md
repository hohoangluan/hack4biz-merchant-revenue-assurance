# Sources for the 10 slides

The slide deck is available in two versions with the same content: [Vietnamese](finora-deck-v2-vi.html) and [English](finora-deck-v2.html). This table lists the sources of the figures and quotations on the slides. Section titles follow the English version. The presentation script and likely questions are in [script.md](script.md) for the English version and [script-vi.md](script-vi.md) for the Vietnamese version.

| Slide | Figures or content | Source |
|---|---|---|
| 1 | ORD-00373, VND 931,000 | Simulated data from the organisers. The calculation is in the [README](../../../README.md) |
| 2 | 42% and 53% | [Hoàng Thị Kim Ưng et al., Mar 2026, Table 2](https://tapchikhoahoctaichinhnganhang.vn/uploads/images/newspaper/huyhoang/2026/04/06/lan-2-26-3-maquette-tap-chi-ngan-hang-so-17-nam-2026-1775485543.pdf#page=28), a sample of 80 businesses surveyed in 2024. Full citation in the [BRD](../../brd/brd.md), section 1.1 and reference [14] |
| 2 | Around 60% of customer transfers are not yet matched automatically | [MISA Store, guide to matching orders](https://helpamis.misa.vn/misa-store/kb/huong-dan-nvkd-csm-cung-cap-bang-chung-thanh-toan-cua-kh-va-ke-toan-thuc-hien-ghep-don-hang/), 6 Nov 2025. This figure is for one software store, not the market as a whole |
| 3 | How products handle unmatched payments | [Gaps in current products](../../brd/research/investigation-gap.md), with quotations and links |
| 3 | Who VPBank has partnered with | [BRD](../../brd/brd.md), sections 11.4 and F.1.5 and Appendix D |
| 4 | Signatory, VND 1 million threshold | Case brief from the organisers, section 6.4, BRD, section 9.3 |
| 5 | Architecture | [System overview](../../finora-system-overview.md), [original diagram](../../architecture/finora-system-architecture.pdf), [mapping to the code](../../architecture/implementation-map.md) |
| 6 | The VND 450,000 payment and two orders for the same amount, the transfer notes, the 5/5 result and "CK" (bank transfer) left open | [Simulated case and actual AI results](../../../datasets/slide-case/README.md), run on 23 Dec 2026 |
| 6 | Quotation: "There are two payments for the same amount, and it is unclear which table each is for" | [nhahangdep.vn, 12 Oct 2026](http://nhahangdep.vn/thu-chuyen-khoan-khong-lech-quy-nha-hang-khach-san-nho.html), accessed again on 23 Dec 2026 |
| 9 | One FTE per 102 shops on Basic, 56 with the AI | 1,760 ÷ 17.28 = 101.9 and 1,760 ÷ 31.68 = 55.6, rounded up to whole shops. Hours per shop are team assumptions, BRD section F.11.3, Table 124. The 1,760 hours are from Appendix B of the case brief |
| 9 | Denim Dust: refunds of VND 1,854,000 = 931,000 (ORD-00373, charged twice) + 923,000 (ORD-00700, cancelled order) and VND 1,723,585 in COD (ORD-00985). Góc Bếp: VND 1,567,890 and VND 70,000 | Simulated data from the organisers, calculated using Finora’s rules as at 2 Dec 2026 |
| 9 | VND 432,950 = 378,000 + 86,400 + 39,204 − 70,654 | [Growth plan](../../quality/growth-plans.md), the team’s assumptions |
| Q&A | 0 to 12 of 12 later orders | [Measuring how the AI learns from accountants](../../../datasets/hard-cases/README.md): 12 orders across six simulated stores, before and after a single explanation from an accountant. Five actual AI runs per order: 0/60 runs before teaching, 60/60 runs after teaching |
| 7 | Order of investigation steps | [Investigation code](../../../src/backend/investigation/) |
| 8 | Sequence diagram | [Diagrams with API calls](../diagrams/index.html) |
| 9, 10 | Staff hours, balances, NPV, ROI | [Financial model](../financial-model.xlsx), BRD Chapter 11 and Appendix E, [growth plan](../../quality/growth-plans.md) |

All cases on the slides use simulated data. The financial figures are the team's assumptions, except for the parameters in Appendix B of the case brief.

## Notes removed from the slides

Use these when judges ask questions.

- Slide 2: Hoàng Thị Kim Ưng et al., 2026, Table 2 (SMEs surveyed in 2024). MISA Store help page, 6 Nov 2025. Finora BRD, §1.1, §1.2, §1.4, §1.6 and §2.3. Personas built by the team, no user interviews yet.
- Slide 3: VPBank services named: NeoBiz (MISA help page on the VPBank link), account Open API (SePay VPBank guide), EcomPay (VPBank and Haravan programme, 2023); NeoBiz, EcomPay and VietQR with Finora are the proposed combination. Public pages of MISA AMIS (marketplace sync, VPBank e-banking link), SePay (bank transaction matching) and Haravan (carrier reconciliation, VPBank EcomPay), read 23 Dec 2026; "Not seen" means not seen, not proven absent. Free AI for shops receiving sales money at VPBank is the offer in BRD F.11.5.3; dispute requests with codes and documents are BRD F.1.7.2.
- Slide 4: Hack4Biz Topic 2, §6.4. Finora BRD, §3.3, §8.8 and §9.3.
- Slide 5: How the Investigation Agent performs and learns: slides 6 and 7. Security mapped to ISO/IEC 27001:2022; self-assessed, not certified.
- Slide 6: A simulated shop (datasets/slide-case): two bills of VND 450,000 one minute apart, the till marked neither paid, one transfer whose note names the goods. Rules compare amount and time and leave it open. The agent proposed the right bill in 5 of 5 live runs on 23 Dec 2026; with a note that only says "CK" it left the money open in 5 of 5. The accountant still confirms. The case was built to show the idea, so it is not a measure of accuracy. The quote is from a restaurant guide and shows that same-amount transfers happen.
- Slide 7: Steps 7 to 9 of slide 5, zoomed in. “55 of 55 runs” means 11 cases from the six rebuilt incidents (datasets/incident-cases), five live runs each. A twelfth case is closed by the rules without AI. The team used that set to improve the system, so it is not a blind test, and accuracy on real shop records is not measured. It is not a comparison with other products. A match is proposed only if the books close on a copy; a second model then scores it.
- Slide 8: A claim that needs action. Money not yet due is only scheduled for a recheck and stops before signing. The partner step is simulated; money moves outside Finora. API-level diagrams: docs/submission/diagrams.
- Slide 9: Finora BRD, §10.4–10.5, §11.3–11.5, Appendix D.8 and E. Amounts in VND. Shops are simulated, cut-off 2 Dec 2026; a VPBank quote is still needed. Time valued at VND 100,000 an hour, not a payroll saving. Bank figures use growth-plan team assumptions: 45% move payouts, 42M added balance, 2% margin.
- Slide 10: Finora BRD, §11.5, §11.7 and Appendix E; docs/quality/growth-plans.md. Growth plan: 100 accounting firms instead of 50, and free AI for merchants paid at VPBank. No firm has signed yet: with none, NPV is −697M in the growth plan and −643.69M in the base plan, and the base plan breaks even at 1,932 businesses brought by partners. Also, the effect of the offer (+10 points) is untested. Recovered money is not counted. Discount rate and adoption follow the case. Commercial rates are team assumptions.
