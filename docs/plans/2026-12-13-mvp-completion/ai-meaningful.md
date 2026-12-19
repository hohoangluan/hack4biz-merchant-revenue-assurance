# Meaningful AI — Finora

Finora để engine xác lập số tiền, trạng thái và hành động hợp lệ. AI giúp kế toán và chủ cửa hàng quyết định **làm gì tiếp theo và vì sao**, không chỉ đọc lại báo cáo lệch. Mọi đề xuất vẫn cần người có thẩm quyền quyết định; Finora không gửi yêu cầu, hoàn tiền, sửa sổ hay đổi nhà cung cấp thật.

| Agent | AI đóng góp ngoài engine | Ví dụ |
|---|---|---|
| Investigation (C03) | Nối chứng từ đã che PII thành lời giải thích, chỉ ra bằng chứng trái chiều và gợi ý kiểm tra có thể xác minh. | Phân biệt giao dịch đang chuyển theo lịch với khoản quá hạn, chỉ rõ chứng từ còn thiếu. |
| Recovery (C05) | So sánh phương án hợp lệ trong bối cảnh điều tra, tri thức và kết quả của hồ sơ tương tự; viết lý do, lý giải từng phương án không chọn, đề xuất chứng từ cần bổ sung và soạn nháp theo đối tác. | `ORD-00047`: hỏi JNT về chứng từ chuyển tiền theo mã vận đơn; `ORD-02186`: chờ mốc kiểm tra lại thay vì khiếu nại; `ORD-00373`: xử lý quyền lợi khách trước. |
| Prevention & Improvement (C07) | Cân nhắc ràng buộc chủ cửa hàng, cảnh báo, dữ liệu đã quan sát và giả định mô phỏng; chỉ ra điều phải đánh đổi, đặt câu hỏi có thể làm đổi quyết định, và giải thích điều kiện thử VPBank. | Shopee: cải thiện đối soát trên cơ chế thu hiện tại; thanh toán trên web riêng không tự động thay được cơ chế giữ tiền của sàn. Yêu cầu báo giá và bảng kê mẫu trước khi so phí hoặc đổi kênh. |

## Guardrails

- **C05:** engine giữ quyền quyết định tập phương án, nghĩa vụ, số tiền, cơ sở ròng/gộp, hạn có nguồn, lịch kiểm tra và chữ ký. Sai ID, số tiền/cơ sở, hoặc trích dẫn không thuộc phương án làm rơi toàn bộ kết quả AI. Câu hỏi chứng từ và bản nháp chỉ là phần bổ sung, không sửa checklist bắt buộc hoặc phát sinh bằng chứng.
- **C07/C08:** engine kiểm phương án theo ràng buộc đã xác nhận, tính baseline và kịch bản, và xuất so sánh VPBank; AI không sửa các giá trị hoặc cấp quyền đổi kênh. Báo giá VPBank chưa xác minh; không dùng phí của nhà cung cấp hiện tại như phí VPBank hoặc xếp VPBank hạng nhất vì ưu tiên thương hiệu.
- **C11 S02:** từng đoạn tiếng Việt có kiểm tra số/ngày theo dữ kiện đã cấp, PII, lời khẳng định đã thực hiện, và xung đột với trạng thái tiền. Đoạn bị chặn thay bằng văn bản quy tắc; các đoạn khác vẫn dùng được. UI gắn nhãn **AI** hoặc **Quy tắc** đến từng đoạn; trace lưu mã lý do, không ghi lại nội dung bị loại. Kiểm tra này không phải kiểm chứng ngữ nghĩa hoàn chỉnh: người duyệt vẫn phải đọc chứng từ trước khi hành động.
- **Hạn chưa biết:** `ORD-00655` được đề xuất khiếu nại khoản phạt 15.000 VND với một người duyệt; không tự đặt ngày hết hạn. `deadline_basis=review` yêu cầu xác nhận thời hạn với sàn và được xếp nhóm cần xử lý sớm. Hạn đã biết và đã qua vẫn chặn; hồ sơ phản hồi chargeback vẫn phải có sao kê ngân hàng.

## Chẩn đoán và kiểm tra

- Hai lượt Recovery v2 rơi về `recovery_validation_failed`: cả `ORD-00047` và tình huống cũ `ORD-00784` trả khóa `gap:cod_shipments:…:remitted_at` khi danh sách gap hợp lệ rỗng. v3 dùng đề nghị kiểm tra dạng văn bản, tách khỏi lựa chọn bắt buộc; không cấp quyền cho ID không tồn tại. Các khóa điều khiển và trích dẫn vẫn được kiểm tra cứng.
- C07 phân biệt tỷ lệ đếm `8/11 đơn` có đúng tử/mẫu với ngày `08/11`; các ngày thật vẫn phải khớp cửa sổ dữ liệu hoặc ngày nguồn. Tỷ lệ phần trăm có thể dùng giá trị tỷ lệ hoặc bps đã quy đổi. Không đưa tuổi khoản thiếu tự suy diễn vào tập dữ kiện.
- Prompt thực thi: `src/backend/agents/prompts/investigation.v3.md`, `src/backend/agents/prompts/recovery.v3.md`, `src/backend/agents/prompts/prevention.v3.md`. Kiểm thử ScriptedLLM không dùng mạng. Mẫu riêng từ model thật: [ai-live-samples.md](ai-live-samples.md).
