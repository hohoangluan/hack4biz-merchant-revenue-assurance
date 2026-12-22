# C07 · Channel Review

## Mục đích

Trả lời câu hỏi của chủ cửa hàng: "Kênh thu tiền này nên giữ, đổi, thêm hay bỏ? Phương án VPBank gần nhất khác ở đâu?". C07 tính hoàn toàn bằng quy tắc, không gọi mô hình AI. Cùng dữ liệu và cùng câu trả lời của chủ luôn cho cùng khuyến nghị.

Mã nguồn: [`src/backend/channel_review/`](../../src/backend/channel_review/), quy tắc chọn ở [`rules.py`](../../src/backend/channel_review/rules.py), phép tính lợi ích ở [`economics.py`](../../src/backend/channel_review/economics.py).

## Quyết định gì, không quyết định gì

| Quyết định | Không quyết định |
|---|---|
| Khuyến nghị cho từng kênh kèm lý do và điểm cần sửa | Việc đổi kênh thật. Chủ là người chọn |
| Phương án VPBank gần nhất theo phương thức | Phí hoặc SLA VPBank khi chưa có báo giá |
| Lỗi nào lặp lại đủ để đề nghị sửa quy trình | Nguyên nhân và số tiền của từng đơn (C02) |

## Đầu vào và đầu ra

- `recommend(store, ctx, release, dataset=...) -> list[dict]`: một dòng cho mỗi kênh. Chỉ chạy trên bản chốt đang dùng và đã qua tự kiểm.
- Đọc `channel_baseline` của C02, câu trả lời của chủ, hợp đồng của cửa hàng và hồ sơ dịch vụ VPBank trong gói BTC.
- Mỗi dòng có `decision`, `rationale`, `plan` hoặc `keep_review`, `vpbank_alternative`, `related_issues` và câu hỏi cho chủ.
- Lưu ở Z7a. Phiên bản chỉ tăng khi nội dung đổi. Kết quả đo sau thay đổi lưu ở Z7b.
- API: `GET .../channels`, `GET .../recommendations`, `POST .../recommendations/suggest`, `POST .../recommendations/assign`.

## Quy tắc

Yêu cầu [BR-07](../brd/brd.md#br-07), [US-H3](../brd/brd.md#us-h3), quy tắc R11.

**Năm kết luận.** Giữ, đổi nhà cung cấp, thêm, bỏ, và giữ nhưng sửa quy trình.

| Phương án | Điều kiện để được xét |
|---|---|
| Giữ | Luôn được xét, trừ khi chủ đã loại |
| Đổi nhà cung cấp | Tính lại cùng nhóm đơn theo hợp đồng khác của chính cửa hàng, ít nhất 2 đơn, không đơn nào về muộn hơn. Chủ cho phép, dịch vụ tương đương, có chi phí chuyển đổi |
| Thêm | Chủ cho phép, đã xác nhận nhu cầu chưa phục vụ, có lãi gộp tăng thêm và chi phí thêm |
| Bỏ | Chủ cho phép, không còn khoản mở, đã có kênh thay thế, đã rõ việc chấm dứt |
| Sửa quy trình | Cùng nguyên nhân lặp ở từ 2 sự kiện độc lập và chủ cho phép đổi quy trình |

1. **Lợi ích ròng phải lớn hơn 0.** Bằng 0 là chưa đạt (AC-H3.2). Lợi ích ròng = lợi ích − chi phí tăng thêm.
2. **Chọn phương án.** Lấy lợi ích ròng cao nhất. Bằng nhau thì chọn chi phí thấp hơn, rồi phương án dễ quay lại hơn.
3. **Thiếu số thì giữ có điều kiện.** Khuyến nghị nêu một điểm yếu cần sửa, việc cần làm, điều kiện giữ và ngày xem lại (AC-H3.1).
4. **Điểm yếu ưu tiên tiền thừa có thể là của khách**, rồi tiền thiếu, tiền về trễ, lỗi lặp, ngoại lệ khác. Khi tiền thừa đứng đầu, khuyến nghị vẫn nêu khoản thiếu lớn nhất của kênh và việc cần làm.
5. **Loại hết phương án.** Kênh ở trạng thái `blocked`, không có khuyến nghị. Màn hình đề nghị chủ nới một giới hạn.
6. **Câu trả lời của chủ gắn với bản chốt.** Số nhập cho bản cũ không dùng để tính bản mới.

**So với VPBank (BRD mục 10.4).**

| Cách thu hiện tại | Phương án gần nhất | Ghi chú |
|---|---|---|
| VietQR, chuyển khoản | MerchantQR | So trực tiếp |
| Thẻ tại quầy | POS/SmartPOS | So trực tiếp |
| Thẻ, ví, QR cổng trên web | EcomPay | So trực tiếp |
| COD | EcomPay (web) hoặc MerchantQR | Chỉ cho khách chịu trả trước, không thay thu hộ |
| Thu qua sàn | Không có phương án thay thế trực tiếp | Cổng web không thay việc sàn giữ tiền |
| Tiền mặt | Không áp dụng | |

Phí và SLA của VPBank để trống khi chưa có báo giá. Biểu phí công khai chỉ hiện như ví dụ có ngày và nguồn. Finora tính mức phí hòa vốn từ hợp đồng hiện tại để chủ mang đi hỏi giá.

## Lỗi và dự phòng

- Thiếu tài liệu VPBank: ghi rõ "chưa xác minh", vẫn trả khuyến nghị.
- Hồ sơ đang bị kế toán phản đối không được tính vào lỗi lặp.
- Bản chốt đã đổi: từ chối lưu và yêu cầu tải lại.

## Kiểm thử

- [`tests/backend/channel_review/`](../../tests/backend/channel_review/): `test_rules.py`, `test_channel_economics.py`, `test_review.py`, `test_templates.py`, `test_signal_evidence.py`, `test_channel_baseline.py`, `test_vpbank_public_terms.py`. `test_review.py` kiểm rằng không bước nào chạm tới mô hình.
- [`test_boundaries.py`](../../tests/backend/architecture/test_boundaries.py): cấm package này nhập mã gọi mô hình.
- [`test_owner_channels.py`](../../tests/backend/presentation/test_owner_channels.py), [`test_improvement_suggestions.py`](../../tests/backend/api/test_improvement_suggestions.py).

## Giới hạn

- Kết quả phụ thuộc số do chủ nhập về chi phí chuyển đổi, nhu cầu và lãi gộp. Hệ thống ghi đây là ước tính.
- Chưa tính tỷ lệ khách bỏ thanh toán, thuế và phí duy trì khi so với biểu phí công khai.
- Quy tắc chỉ yêu cầu lợi ích ròng lớn hơn 0. Một phương án lợi rất ít vẫn có thể được khuyến nghị nếu đủ mọi điều kiện. Màn hình nêu số tiền ước tính để chủ tự cân nhắc có đáng đổi hay không.

## Lịch sử thay đổi

- 22/12/2026: viết lại theo bộ quy tắc `channel-review.v1`, rồi lên `v2`: khoản thiếu lớn nhất luôn được nêu cạnh tiền thừa của khách.
