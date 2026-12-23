# Điều tra khoản tiền chưa khớp: sản phẩm hiện nay dừng ở đâu

**Tra ngày 23/12/2026.** Câu hỏi: khi một khoản tiền có nhiều cách giải thích, các sản phẩm đối soát đang làm gì, và Finora nên hơn ở chỗ nào?

**Trả lời ngắn.** Finora chọn hai việc mà nhóm chưa thấy sản phẩm nào mô tả trong tài liệu công khai đã đọc:

1. Nói rõ dữ liệu chưa đủ để chọn, đặt các cách ghép cùng đủ tiền cạnh nhau, rồi nêu **một chứng từ** phân định được và ai đang giữ nó.
2. Trước khi lưu bài học của kế toán, bắt trợ lý **giải lại đúng ca đó khi đáp án được giấu**. Không ra cùng đáp án thì không lưu.

**Giới hạn.** Nhóm đọc trang sản phẩm, tài liệu hướng dẫn và diễn đàn, chưa dùng thử sản phẩm nào. Trang không nói tới một tính năng thì không có nghĩa là sản phẩm không có. Mọi câu trích dưới đây đều tìm thấy trên trang vào ngày tra.

## Sản phẩm trong nước

| Sản phẩm | Đã làm được | Câu trích khi tiền không khớp |
|---|---|---|
| [MISA AMIS, trợ lý AVA](https://amis.misa.vn/183393/tu-dong-doi-chieu-sao-ke-ngan-hang-voi-tro-ly-so-misa-ava/) | Trợ lý ghép giao dịch ngân hàng với sổ. | “người dùng cần thực hiện đối chiếu thủ công những giao dịch này” |
| [Sapo, VietQR Pro](https://www.sapo.vn/cap-nhat-tinh-nang/lay-ma-chuyen-khoan-VietQR-Pro) | Tự xác nhận khi khách chuyển đúng mã. | “Khách nhập sai nội dung chuyển khoản, khiến hệ thống không nhận diện được, nhân viên lại phải xử lý thủ công” (nói về cách cũ, trước VietQR Pro) |
| [SePay, mã thanh toán](https://developer.sepay.vn/en/sepay-webhooks/cau-hinh-ma-thanh-toan) | Tìm mã đơn trong nội dung chuyển khoản theo mẫu. | “If no template matches, `code` stays empty.” |
| [Casso cho Haravan](https://docs.casso.vn/tich-hop/haravan_v2) | Xác nhận đơn từ giao dịch ngân hàng. | “dựa trên mã đơn hàng và số tiền người dùng đã chuyển” |
| [FinAI](https://finai.one) | Quảng bá trợ lý AI đối soát, có học từ người dùng. | Chưa thấy mô tả cách xử lý khi nhiều đơn cùng khớp. |

MISA mô tả việc người dùng tự đối chiếu phần chưa khớp. SePay để trống mã khi nội dung không khớp mẫu. Tài liệu Sapo và Casso nói về vai trò của mã thanh toán. Trong những trang đã đọc, nhóm chưa thấy cách các sản phẩm này phân xử khi nhiều đơn cùng số tiền.

## Sản phẩm nước ngoài có AI

| Sản phẩm | Đã làm được, Finora không coi là điểm khác biệt | Nguồn |
|---|---|---|
| Xero | Ghép một khoản trả nhiều hóa đơn: “scenarios where a single payment covers multiple invoices” | [Blog Xero](https://blog.xero.com/product-updates/auto-bank-rec-updates/) |
| HighRadius | Học từ sửa đổi của người dùng: “captures not just the change, but also the rationale behind it” | [Blog HighRadius](https://www.highradius.com/resources/blog/how-agentic-ai-improves-accuracy-and-speed-in-cash-application/) |
| Ledge | Dừng khi không chắc: “it pauses and requests human input rather than guessing” | [Ledge](https://www.ledge.co/content/how-human-in-the-loop-oversight-works-in-ledge) |
| Aleph | Tìm khoản hoàn bị trừ vào lần chuyển sau: “refund to a customer from the previous week netted out of this payout” | [Aleph](https://www.getaleph.com/answers/ai-bank-reconciliation-agent) |
| Workday | Cho biết luật mới đã có thể khớp bao nhiêu giao dịch: “could have automatically matched in the past 12 months with this rule” | [Tài liệu Workday](https://doc.workday.com/admin-guide/en-us/financial-management/cash/bank-account-reconciliation-processing/augment-matching-rule-sets-with-rule-orchestrator.html) |
| Trintech | Thử luật trước khi chạy: “walks you through test validation before deployment” | [Blog Trintech](https://www.trintech.com/blog/accelerate-reconciliations-with-smarter-match-rules/) |
| BlackLine | Đọc dữ liệu “messy, unstructured, or ambiguous” | [BlackLine](https://www.blackline.com/transaction-matching) |

## Bốn khoảng trống, xếp theo mức đáng làm

| # | Khoảng trống | Căn cứ | Finora làm gì |
|---|---|---|---|
| 1 | Nhiều cách ghép cùng đủ tiền thì công cụ xếp hạng gợi ý hoặc trả về cho người, chưa thấy nêu chứng từ nào phân định được. | Người dùng Xero góp ý rằng JAX gợi ý “anyone who owes the same amount” ([Xero Product Ideas](https://productideas.xero.com/forums/967136-banking-chart-of-accounts/suggestions/50728427-jax-auto-reconcile-bank-rules-only)). Workday, Ledge dừng ở mức hỏi người. | Khung “Các cách ghép đủ tiền” trong hồ sơ: mọi cách ghép đủ tiền, chứng từ cần xin, người đang giữ. |
| 2 | Bài học được giữ lại mà chưa thấy mô tả bước giải lại ca gốc. | Workday đếm số giao dịch luật *đã có thể khớp*, Trintech cho thử luật trước khi chạy. Gần nhất là Expensify, có cặp ca đối chứng nhưng cho chi phí nhân viên ([Expensify](https://use.expensify.com/blog/ai-agent-governance-in-practice)). | Trợ lý giải lại ca gốc với đáp án được giấu, đạt mới lưu, rồi người có tên xác nhận. |
| 3 | Các luồng đối soát trong nước đã khảo sát dựa vào mã thanh toán hoặc số tiền. Khi mã thiếu hoặc sai, tài liệu công khai chưa cho thấy cách tự phân định nhiều đơn cùng số tiền. | Bảng sản phẩm trong nước ở trên. | Trợ lý đọc lời ghi, ghi chú đơn, phiếu hỗ trợ. |
| 4 | Hãng và sàn trừ tiền hoàn, cước của đơn khác vào khoản chuyển. | Aleph và phần mềm của GHN đã làm một phần. | Bộ thử phép ghép tính cả gộp, tách, trừ phí, trừ hoàn, trừ cước chiều về. |

**Mỗi cách ghép được đối soát lại.** Finora coi cách ghép là giả thuyết: đặt vào bản sao sổ, chạy lại đối soát của cả cửa hàng, không khép thì bác. Đây là cách thiết kế để giữ độ chính xác, nhóm không nói là sản phẩm khác không có.

Khoảng trống 1 là điểm bán hàng chính, khoảng trống 2 hỗ trợ. Khoảng trống 3 và 4 là điều kiện để làm được khoảng trống 1 trên dữ liệu bán lẻ Việt Nam.

## Câu nói điểm khác biệt

> Khi nhiều lời giải cùng khớp số tiền, chúng tôi không đoán. Chúng tôi đặt các lời giải cạnh nhau, chỉ ra chứng từ cần có để phân định, và chỉ lưu bài học khi trợ lý giải lại được đúng ca đó.

Bản tiếng Anh cho slide: *When several answers fit the money, Finora does not guess.*

**Không nói** các câu sau, vì đã có sản phẩm làm hoặc nhóm chưa đo:

- “Đầu tiên”, “duy nhất”, “chính xác nhất”.
- AI đọc được nội dung chuyển khoản, có giải thích, có độ tin cậy, có nhiều gợi ý.
- AI biết dừng khi không chắc, biết học từ sửa đổi của kế toán.
- Finora chính xác hơn một sản phẩm có tên. Nhóm chưa chạy sản phẩm nào trên cùng bộ ca.

## Đã đo được gì

Sáu sự cố đã công bố, dựng lại thành hồ sơ giả lập, chạy ngày 23/12/2026. 11 hồ sơ cần AI, mỗi hồ sơ năm lượt với AI thật:

| Cách làm | 4 hồ sơ đủ chứng từ để ghép | 7 hồ sơ không được ghép | Ghép sai |
|---|---|---|---|
| Trợ lý điều tra của Finora | 4, đúng ở cả năm lượt | 7, đúng ở cả năm lượt | 0 |
| Quy tắc ghép số tiền và tên | 0 | 7 | 0 |
| Luôn chọn ứng viên gần nhất | 2 | 3 | 5 |

“Luôn chọn ứng viên gần nhất” là bản mô phỏng của nhóm cho cách xếp hạng rồi lấy dòng đầu. Nó không đại diện cho sản phẩm nào ở trên. Bộ này được dùng để sửa hệ thống nên không phải bài thi mù. Cách dựng, đáp án và giới hạn: [sáu sự cố dựng lại](../../../datasets/incident-cases/README.md).
