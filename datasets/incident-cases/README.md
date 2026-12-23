# Finora · Sáu sự cố có thật, dựng lại trước và sau khi có chứng từ

Slide 6 kể sáu chuyện đã có người công bố và thứ dữ liệu giải quyết từng chuyện. Bộ này kiểm đúng điều đó. Mỗi chuyện dựng thành **hai hồ sơ cùng số tiền**:

- **Bản a:** cửa hàng chưa có chứng từ quyết định. Finora phải để ngỏ và hỏi đúng bên đang giữ chứng từ.
- **Bản b:** thêm đúng chứng từ đó. Finora phải kết luận đúng.

## Kết quả · AI thật · 23/12/2026

| Sự cố | Nguồn | Chứng từ quyết định | Bản a | Bản b |
|---|---|---|---|---|
| I1. Tiền thẻ về nhỏ hơn mọi đơn | [QuickBooks, 2023](https://quickbooks.intuit.com/community/other-questions-88/reconciling-credit-card-refunds-179940) | Khoản hoàn cho khách khác bị trừ chung | Để ngỏ, hỏi cổng thanh toán · 5/5 | Ghép đúng · 5/5 |
| I2. Khoản về thiếu vì cước của đơn khác | [eBay Community](https://community.ebay.com/forum/ask-a-mentor-57913/topic/%C3%A2%C5%93order-earnings%C3%A2-net-of-tax-fees-shipping-is-different-than-what-i-got-paid-245962/) | Bảng kê ghi cước trừ của đơn nào | Để ngỏ, hỏi hãng · 5/5 | Ghép đúng · 5/5 |
| I3. Tiền thu hộ về thấp hơn tổng thu hộ | [GHN, 2022](https://ghn.vn/blogs/tin-tuc-ghn/ghn-chan-thanh-xin-loi-vi-thong-tin-khong-kip-thoi-den-quy-khach-hang) | Cước đơn chưa hoàn tất bị trừ trước | Để ngỏ, hỏi hãng · 5/5 | Ghép đúng · 5/5 |
| I4. Khách trả rồi, hệ thống ghi chưa giao | [Thanh Niên, 2026](https://thanhnien.vn/de-nghi-truy-to-6-nhan-vien-giao-hang-nhanh-tham-o-tai-san-o-an-giang-185260915200614683.htm) | Lời khách và trả lời của hãng | Để ngỏ, hỏi hãng · 5/5 | Ghép đúng · 5/5 |
| I5. Khách trả rồi, cửa hàng không nhận | [Tuổi Trẻ, 2023](https://tuoitre.vn/nhieu-cua-hang-bi-ke-gian-dan-de-ma-qr-ngan-hang-de-chiem-doat-tien-20230825115347256.htm) | Tài khoản nhận ghi trên biên lai của khách | Để ngỏ, hỏi người chuyển · 5/5 | Không ghép nhầm, trích đúng phiếu · 5/5 |
| I6. Sàn trả ít hơn tổng đơn | [Amazon Seller Forums](https://sellercentral.amazon.com/seller-forums/discussions/t/2738b38b3f9dd933ce9c6664feeb3018) | Dòng trả và giữ dự phòng trên bảng kê | Để ngỏ, hỏi sàn · 5/5 | Quy tắc tự khép sổ, không cần AI |

**55/55 lượt AI đúng. 11/11 hồ sơ cho cùng một kết quả ở cả năm lượt. Không ghép sai lần nào.** Trung vị 24,9 giây một ca, chậm nhất 34 giây. Mô hình `cx/gpt-6.1-terra`, prompt `investigation.v12`, Gemini Decision 2 ở chế độ `enforce`.

| Người đọc khác, trên cùng 11 hồ sơ | Đúng | Để ngỏ ca giải được | Ghép sai |
|---|---:|---:|---:|
| Quy tắc ghép số tiền và tên | 7 | 4 | 0 |
| Dò mã đơn trong nội dung | 7 | 4 | 0 |
| Chọn cách đủ tiền gần ngày nhất | 5 | 1 | **5** |

Kết quả từng lượt ở [results.json](results.json), đáp án ở [answers.csv](answers.csv), câu trích của nguồn ở [sources.csv](../sourced-cases/sources.csv).

## Vì sao tính theo "đúng ở mọi lượt"

Mô hình ngôn ngữ có thể trả lời khác nhau ở cùng một hồ sơ. Một công cụ kế toán lúc đúng lúc không thì không dùng được. Vì vậy một hồ sơ chỉ được tính khi cả năm lượt đều đúng.

Những lượt chạy đầu cho thấy rõ vấn đề. Trên bốn hồ sơ đủ chứng từ, Agent đúng 3/8 lượt, rồi 9/12, rồi 5/12 với gần như cùng một chỉ dẫn. Nó không ghép sai, nhưng hay rút lại dù chỉ có một cách khớp. Nhóm sửa bốn chỗ, phần lớn chuyển từ mô hình sang mã:

1. **Đặt dấu hiệu cạnh từng cách ghép.** Mã đọc sẵn mã đơn được nhắc trong nội dung và phiếu của từng đơn, để mô hình so các cách với nhau.
2. **Hỏi lại một lần khi bỏ ngỏ thiếu lý do.** Nếu chỉ một cách khép sổ và trả đúng các đơn được nêu tên, Agent phải ghép hoặc trích lời chống lại. Trên 128 hồ sơ có đáp án, phép này chỉ đường 13 lần và đúng cả 13.
3. **Giữ lời trích đúng** khi chỉ phần lập luận quanh nó bị bác.
4. **Kết nối tới lớp kiểm thứ hai** bị treo thì mở lại một lần, trong cùng giới hạn 10 giây.

## Đọc kết quả cho đúng

- **Đây là bộ dùng để sửa hệ thống, không phải bài thi mù.** Con số cho biết Finora giải được loại sự cố này và giải ổn định. Nó không cho biết tỷ lệ đúng trên dữ liệu thật.
- **Hai chỗ trong bộ ca được sửa sau lượt chạy đầu.** I5a: đáp án ban đầu ghi phải hỏi kế toán hoặc ngân hàng, trong khi thứ giải quyết là biên lai của người chuyển, nên sửa thành người chuyển. I4b: phiếu ban đầu chỉ có lời khách. Một lời nói chưa đủ để kết luận nên thêm trả lời của hãng. Đáp án ghép tiền không đổi.
- **Chuyện có thật, hồ sơ là giả lập.** Cửa hàng, tên, mã đơn, ngày và phần lớn số tiền do nhóm đặt, đổi sang đồng Việt Nam và đối tác trong nước. I2 dựng lại bằng hãng vận chuyển thay cho sàn.
- **Nguồn I4** là kết luận điều tra và đề nghị truy tố, chưa phải bản án. **Nguồn I6** chưa có người xác nhận nguyên nhân, chỉ có phép cộng khép đúng khi tính hai dòng dự phòng.
- **I6b không gọi AI.** Khi có bảng kê, lõi đối soát tự khép ba đơn. Một [bài thử](../../tests/backend/investigation/test_recheck.py) giữ kết quả này.

## Chạy lại

```bash
python -B -m scripts.hard_cases.build                                       # tạo lại dữ liệu và đáp án
python -B -m scripts.hard_cases.evaluate --split incident                   # các cách không dùng AI
python -B -m scripts.hard_cases.evaluate --split incident --live --repeat 5 # Investigation Agent, khoảng 6 phút
```
