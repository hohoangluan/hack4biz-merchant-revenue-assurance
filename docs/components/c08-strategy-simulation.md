# C08 · Strategy Simulation

## Mục đích

Trả lời câu hỏi của chủ cửa hàng: "Nếu thay đổi cách thu tiền thì được gì, và sau khi đổi có tốt hơn không?". Hiện tại C08 không phải một package riêng. Phần đang chạy gồm ba phép tính nhỏ nằm trong C02, C07 và C10.

## Phần đang chạy và phần chưa có

| Phần | Trạng thái | Nơi chạy |
|---|---|---|
| Tính lợi ích ròng của đổi, thêm, bỏ kênh | Đang chạy | [`channel_review/economics.py`](../../src/backend/channel_review/economics.py) |
| Ghi nhận thay đổi và so trước, sau | Đang chạy | [`orchestrator/trials.py`](../../src/backend/orchestrator/trials.py), [`trial_metrics.py`](../../src/backend/financial_intelligence/trial_metrics.py) |
| Ba kịch bản thấp, giữa, cao về phí và tốc độ | API trả về, chưa có màn hình dùng | [`channel_review/simulation.py`](../../src/backend/channel_review/simulation.py) |
| Dự báo nhu cầu, tối ưu nhiều mục tiêu, suy luận nhân quả | Chưa có | |
| AI tư vấn kênh | Không có | |

`simulate_allocation` của Investigation là phép thử ghép tiền, thuộc [C03](c03-ai-verification.md). `replay_outcome` phát lại chứng từ giả lập cho demo, thuộc [C10](c10-workflow-orchestrator.md).

## Quyết định gì, không quyết định gì

- **Quyết định:** mức chênh lệch tính từ số đã chốt và số do chủ nhập; mẫu có đủ để so trước và sau hay không.
- **Không quyết định:** chọn kênh thay chủ, kết luận thay đổi là nguyên nhân của kết quả, hoặc coi mức giả định là báo giá.

## Đầu vào và đầu ra

- `alternatives(segments, context, release_id)` trả lợi ích, chi phí, lợi ích ròng và từng điều kiện của mỗi phương án.
- `record(...)` ghi `start`, `pause`, `continue`, `stop` cho một kênh. Chỉ chủ được ghi, kèm xác nhận đã áp dụng ngoài Finora.
- `record_time(...)` ghi số phút xử lý do chủ khai cho kỳ đã qua.
- `tracking(...)` và `preview(...)` trả bảng so sánh hai kỳ bằng nhau.
- Lưu ở Z7c. Kết quả đo gắn với bản chốt lưu ở Z7b.
- API: `GET/POST .../strategy/trials`, `POST .../strategy/trials/compare`, `POST .../strategy/trials/time`.

## Quy tắc

Yêu cầu [BR-07](../brd/brd.md#br-07), quy tắc R10 và R11.

1. **Chọn khác với bắt đầu.** Chủ chọn phương án chưa có nghĩa là đã đổi. Phải có lệnh `start` riêng, gắn với đúng phiên bản lựa chọn.
2. **Hai kỳ bằng nhau.** So 14 hoặc 28 ngày trước và sau ngày bắt đầu, cùng cửa hàng, cùng kênh bán, cùng phương thức.
3. **Bốn chỉ số.** Phí bình quân mỗi đơn, số ngày nhận đủ tiền (trung vị), tỷ lệ về trễ, số tiền còn mở.
4. **Mẫu tối thiểu 5 đơn mỗi bên.** Thiếu mẫu hoặc chưa hết kỳ thì để trống phần chênh lệch, không ước lượng.
5. **Đơn bị loại khỏi mẫu:** tiền mặt, đơn hủy, đơn phải hoàn khách, đơn thu nhiều lần, đơn có dòng phí dùng chung.
6. **Giờ công chỉ lấy từ số người dùng khai.** Không quy đổi từ tiền sang giờ.
7. **Ba kịch bản về phí và tốc độ** dùng mức giả định của nhóm: nhanh hơn −1, 1, 2 ngày; phí giảm −25, 25, 50 bps; chi phí vốn 12% một năm ([tham số C12](c12-policy-engine.md#tham-số)). Mọi giá trị ghi `basis` là `observed` hoặc `assumed`.

Phép tính lợi ích ròng và điều kiện chọn ghi ở [C07](c07-channel-review.md).

## Lỗi và dự phòng

- Bản chốt hoặc lựa chọn đã đổi: từ chối và yêu cầu tải lại.
- Muốn bắt đầu lại sau khi tạm dừng phải nhập ngày bắt đầu mới.
- Thiếu dữ liệu đầu kỳ: vẫn hiện số quan sát được, đánh dấu chưa đủ kỳ.

## Kiểm thử

- [`test_strategy_trials.py`](../../tests/backend/api/test_strategy_trials.py): quyền, phiên bản, đủ kỳ, đủ mẫu, ghi giờ.
- [`test_channel_economics.py`](../../tests/backend/channel_review/test_channel_economics.py): lợi ích ròng và biên 0 đồng.
- [`test_channel_baseline.py`](../../tests/backend/channel_review/test_channel_baseline.py): đơn vị và giá trị chưa biết của ba kịch bản.
- `tests/frontend/strategy-tracking-browser.py`: thao tác trên màn hình chủ.

## Giới hạn

- So trước và sau không loại được ảnh hưởng của mùa vụ, khuyến mãi hay thay đổi cơ cấu khách.
- Dữ liệu demo kết thúc ngày 02/12/2026 nên chưa có kỳ "sau thay đổi" thật.
- Màn Cải tiến vận hành của kế toán có phép ước tính chuyển COD sang QR chạy trong trình duyệt. Phép này chỉ lưu số tổng hợp trên thiết bị và không tạo khuyến nghị.

## Lịch sử thay đổi

- 22/12/2026: viết lại, ghi rõ phần đang chạy và phần chưa có.
