# Giao việc 02 · Trụ Investigation · M2 Investigation

**Đầu ra:** `docs/components-v2/m2-investigation.md` · Effort gợi ý `high` · Đọc trước [hướng dẫn chung](00-subagent-guide.md).

## Mục tiêu

Giúp kế toán biết **vì sao lệch, đã chứng minh được gì, còn thiếu gì** nhanh nhất có thể, và chỉ hỏi người khi câu trả lời đổi được quyết định. M2 gộp Investigation Agent (C03) và xác minh của người (C04) thành một cuộc điều tra có hai kênh bằng chứng.

**Bổ sung 19/12.** Trước khi kết luận, M2 hỏi [F2 qua F4](../../components-v2/f2-policy-grounding.md#two-consumers) về điều kiện có thể bác từng giả thuyết. M2 kiểm chứng từ độc lập. Không tự đọc kho điều khoản. M3 hỏi hướng giải quyết ở lượt riêng.

## Tình huống thật cần phục vụ

- Báo có khớp tổng nhưng một đơn trong lô bị giữ 50.000 đ vì mã khấu trừ chưa rõ áp cho kiện nào.
- Sàn trừ phạt giao trễ dù khách nhận sớm. Cần biết sàn tính theo giờ bàn giao hay giờ giao khách.
- Mười hai đơn cùng thiếu một bảng kê. Hai khoản hoàn cùng mệnh giá khác mã giao dịch.
- Kế toán lâu năm nói "tháng trước cũng vậy". Kế toán mới chưa từng chứng kiến.
- AI tắt hoặc hết ngân sách giữa chừng.

## Bất biến không thương lượng

AI đề xuất bằng chứng, M1 kiểm và tính lại. Lời kể là `attestation` có nguồn, không phải chứng từ. Tiền lệ M5 chỉ gợi chỗ tìm. Câu hỏi có lựa chọn "chưa biết". Chạy nền, không chặn UI.

## Câu hỏi khó bản thiết kế phải trả lời

- Aggregate điều tra: giả thuyết, bằng chứng ủng hộ và bác bỏ, trạng thái từng mệnh đề, khi nào kết luận, khi nào dừng.
- Kỹ năng và công cụ của Agent, ngân sách, cách đánh giá chất lượng so với đường tất định.
- Cơ chế **hỏi ít**: điều kiện tạo câu hỏi, khóa gộp giữa nhiều hồ sơ, hiệu lực câu trả lời, ai được hỏi, theo dõi câu hỏi chưa trả lời.
- Vòng lặp với M1 khi có chứng từ mới, chống vòng điều tra vô hạn.
- Dùng ngữ cảnh M5 và căn cứ F2 mà không biến chúng thành bằng chứng.

## Hiện trạng cần biết

Mã: `src/backend/investigation/` (agent, tools, validate, human). Sự kiện `EvidenceProposed`, `HumanDecisionRecorded` chưa có đường xử lý thật ([registry](../../../src/backend/orchestrator/events.py)). Đánh giá AI hiện có: `docs/submission/evaluation.md`. L2 cũ: `docs/components/c03-ai-verification.md`, `c04-human-verification.md`.

## Xong khi

Kế toán đối soát đọc ví dụ và thấy đúng cách mình điều tra, nhưng nhanh hơn. Có thước đo số câu hỏi trên 100 hồ sơ, tỷ lệ hỏi thừa, kết luận sai khi thiếu bằng chứng, và cách đo.
