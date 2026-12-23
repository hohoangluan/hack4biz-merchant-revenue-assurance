# Nguồn của 10 slide

Slide có hai bản cùng nội dung: [tiếng Việt](finora-deck-v2-vi.html) và [tiếng Anh](finora-deck-v2.html). Bảng này cho biết số và câu trích trên slide lấy từ đâu, tên mục ghi theo bản tiếng Anh. Lời nói và câu hỏi dễ gặp ở [script.md](script.md).

| Slide | Số hoặc nội dung | Nguồn |
|---|---|---|
| 1 | ORD-00373, 931.000 đồng | Dữ liệu mô phỏng của Ban tổ chức. Cách tính ở [README](../../../README.md) |
| 2 | 42% và 53% | [Hoàng Thị Kim Ưng và cộng sự, 03/2026, Bảng 2](https://tapchikhoahoctaichinhnganhang.vn/uploads/images/newspaper/huyhoang/2026/04/06/lan-2-26-3-maquette-tap-chi-ngan-hang-so-17-nam-2026-1775485543.pdf#page=28), mẫu 80 doanh nghiệp, khảo sát năm 2024. Trích đầy đủ ở [BRD](../../brd/brd.md) mục 1.1 và nguồn [14] |
| 2 | Khoảng 60% khoản khách chuyển chưa tự ghép | [MISA Store, hướng dẫn ghép đơn hàng](https://helpamis.misa.vn/misa-store/kb/huong-dan-nvkd-csm-cung-cap-bang-chung-thanh-toan-cua-kh-va-ke-toan-thuc-hien-ghep-don-hang/), 06/11/2025. Đây là số của một cửa hàng phần mềm, không phải tỷ lệ thị trường |
| 3 | Cách các sản phẩm xử lý khoản không khớp | [Khoảng trống của sản phẩm hiện nay](../../brd/research/investigation-gap.md), có câu trích và đường dẫn |
| 3 | VPBank đã kết hợp với ai | [BRD](../../brd/brd.md) mục 11.4, F.1.5 và Phụ lục D |
| 4 | Người ký, ngưỡng 1 triệu đồng | [Đề](../../competition/H4B%20S1_Round%202_Topic%202_Case.md) mục 6.4, BRD mục 9.3 |
| 5 | Kiến trúc | [Tổng quan hệ thống](../../finora-system-overview.md), [sơ đồ gốc](../../architecture/finora-system-architecture.pdf), [đối chiếu với mã](../../architecture/implementation-map.md) |
| 6 | Sáu chuyện đã công bố và dữ liệu phân định | [Nguồn và câu trích](../../../datasets/sourced-cases/sources.csv) |
| 6 | Hai cột "Without it", "With it" và "55 of 55 right, 0 wrong matches" | [Sáu sự cố dựng lại trên dữ liệu giả lập](../../../datasets/incident-cases/README.md), chạy ngày 23/12/2026 |
| 7 | 55 of 55 right, the same answer each run | Cùng bộ trên: 11 hồ sơ, mỗi hồ sơ 5 lượt AI thật |
| 7 | 0 to 12 of 12 later orders | [Phép đo học từ kế toán](../../../datasets/hard-cases/README.md): 12 đơn ở sáu cửa hàng giả lập, trước và sau một lần kế toán giải thích. Mỗi đơn chạy năm lượt AI thật: trước khi dạy 0/60 lượt, sau khi dạy 60/60 lượt |
| 7 | Thứ tự điều tra | [Mã điều tra](../../../src/backend/investigation/) |
| 8 | Sequence diagram | [Bộ sơ đồ có lời gọi API](../diagrams/index.html) |
| 9, 10 | Giờ công, số dư, NPV, ROI | [Mô hình tài chính](../financial-model.xlsx), BRD chương 11 và Phụ lục E, [kế hoạch tăng trưởng](../../quality/growth-plans.md) |

Mọi hồ sơ trên slide là dữ liệu mô phỏng. Số tài chính là giả định của nhóm, trừ các tham số trong Phụ lục B của đề.

## Chú thích đã gỡ khỏi slide

Dùng khi giám khảo hỏi.

- Slide 2: Hoàng Thị Kim Ưng et al., 2026, Table 2 (SMEs surveyed in 2024). MISA Store help page, 6 Nov 2025. Finora BRD, §1.1, §1.2, §1.4, §1.6 and §2.3. Personas built by the team, no user interviews yet.
- Slide 3: Public pages of MISA, SePay, Haravan and VPBank, read 23 Dec 2026; not seen does not mean absent. MISA lets users match the rest by hand. VPBank + Finora is a proposal.
- Slide 4: Hack4Biz Topic 2, §6.4. Finora BRD, §3.3, §8.8 and §9.3.
- Slide 5: How the Investigation Agent performs and learns: slides 6 and 7. Security mapped to ISO/IEC 27001:2022; self-assessed, not certified.
- Slide 6: Published incidents, translated and shortened; links in datasets/sourced-cases/sources.csv. Each was rebuilt by the team as two simulated shop records with the same money, without and with the deciding document. 11 of the 12 records need the AI; each ran 5 times with live AI and gave the right result every time. The last one is settled by rules alone. The team used this set to improve the system, so it is not a blind test. The refund, carrier and QR amounts were changed to VND. Results: datasets/incident-cases.
- Slide 7: Steps 7 to 9 of slide 5, zoomed in. “Accurate and Stable” means the 55 live runs on the rebuilt incidents of slide 6. The team used that set to improve the system, so it is not a blind test, and accuracy on real shop records is not measured. It is not a comparison with other products. A match is proposed only if the books close on a copy; a second model then scores it.
- Slide 8: A claim that needs action. Money not yet due is only scheduled for a recheck and stops before signing. The partner step is simulated; money moves outside Finora. API-level diagrams: docs/submission/diagrams.
- Slide 9: Finora BRD, §10.4–10.5, §11.3–11.5, Appendix D.8 and E. Amounts in VND. Shops are simulated, cut-off 2 Dec 2026; a VPBank quote is still needed. Time valued at VND 100,000 an hour, not a payroll saving. Bank figures use growth-plan team assumptions: 45% move payouts, 42M added balance, 2% margin.
- Slide 10: Finora BRD, §11.5, §11.7 and Appendix E; docs/quality/growth-plans.md. Growth plan: 100 accounting firms instead of 50, and free AI for merchants paid at VPBank. No firm has signed yet and the effect of the offer (+10 points) is untested. Recovered money is not counted. Discount rate and adoption follow the case. Commercial rates are team assumptions.
