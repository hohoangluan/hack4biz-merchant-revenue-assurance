# Giao việc 04 · Trụ Prevention & Improvement · M4 Improvement

**Đầu ra:** `docs/components-v2/m4-improvement.md` · Effort gợi ý `high` · Đọc trước [hướng dẫn chung](00-subagent-guide.md).

## Mục tiêu

Giúp chủ doanh nghiệp quyết định **sửa khâu nào để kỳ sau ít lỗi hơn** và biết chắc thay đổi có hiệu quả thật hay không. M4 gộp Prevention & Improvement Agent (C07) và mô phỏng (C08). Giao diện gọi là **Cải tiến vận hành**.

## Tình huống thật cần phục vụ

- Tệp đối soát shop xuất mất số 0 đầu mã kiện, hãng gán nhầm khoản giữ lại.
- Mã chuyển khoản không phân biệt được nhiều đơn, kế toán phải ghép tay.
- Hoàn tiền chồng giữa hai ca làm việc.
- COD trễ vì bàn giao sau giờ chốt của hãng.
- Đề bài yêu cầu đánh giá từng kênh, lựa chọn giữ, đổi, thêm, bỏ, và so phương án VPBank phù hợp (UC-F).
- Số đơn giảm cùng lúc với thay đổi quy trình.

## Bất biến không thương lượng

Truy được về sự cố đã quan sát. Có mẫu số và nhóm đối chứng. Chủ quyết định. Chọn thử khác đã áp dụng. Chỉ đo sau khi có xác nhận áp dụng và đủ dữ liệu. Mô phỏng không phải hiệu quả thật. Không tư vấn kinh doanh chung. Không gán giá sandbox cho VPBank.

## Câu hỏi khó bản thiết kế phải trả lời

- Phát hiện cơ chế gây lỗi lặp thay vì tương quan: mẫu số, đếm sự cố độc lập, dòng không lỗi để đối chứng.
- Thiết kế thử nhỏ: phạm vi, người làm, chi phí, rủi ro, điều kiện dừng, đường quay lại.
- Đo trước và sau khi có thay đổi cơ cấu, nhiễu, mẫu nhỏ. Khi nào kết luận "chưa đủ căn cứ".
- So kênh và VPBank đúng phương thức, để trống giá chưa biết.
- Lưu cả thử thất bại vào M5 để lần sau không đề xuất lại khi điều kiện không đổi.

## Hiện trạng cần biết

Mã: `src/backend/prevention/` (api, recommend, owner, simulation, vpbank), `src/backend/orchestrator/strategy.py`. Prompt tư vấn chủ `owner_advice.v2` còn phạm vi rộng. Chưa có `RecordRollout`. L2 cũ: `c07-prevention-improvement-agent.md`, `c08-strategy-simulation.md`. Yêu cầu: [six-core-values §7](../2026-12-15-six-core-values-spec.md).

## Xong khi

Một chủ doanh nghiệp nhỏ hiểu đề xuất trong một phút, biết rủi ro và cách quay lại. Một người phân tích dữ liệu đồng ý cách đo không tự lừa. Có phép thử cho cả kết quả xấu và "chưa đo được".
