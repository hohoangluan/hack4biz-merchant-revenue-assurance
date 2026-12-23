# Finora · Hồ sơ dự thi Hack4Biz

**Mây Trắng Qua Đồi · Vòng 2 · Chủ đề 2**
Mở [hồ sơ 11 mục](index.html) trong trình duyệt. Với gói ZIP, giải nén toàn bộ rồi mở `index.html` ở thư mục gốc. Đọc hồ sơ không cần chạy máy chủ.

## Đọc theo tiêu chí chấm

| Tiêu chí | Câu hỏi | Mở ở đâu |
|---|---|---|
| Phân tích nghiệp vụ · 30% | Ai gặp vấn đề, mất gì, quy tắc nào quyết định đúng sai? | [BRD](finora-brd.docx): đọc tóm tắt điều hành và thân bài trước, Phụ lục A–F để tra khi cần kiểm. Chương 1–3 thị trường, người dùng và quy trình, chương 5–6 yêu cầu và user story, chương 7–9 quy tắc và kiểm soát, chương 11 hiệu quả kinh tế. |
| Thiết kế giải pháp · 25% | AI làm phần nào, ai chịu trách nhiệm khi AI sai? | [Kiến trúc](../finora-system-overview.md), [quy trình và sơ đồ tuần tự](diagrams/index.html), [prompt và kiểm soát](prompt-engineering.md). |
| An toàn thông tin | Dữ liệu được bảo vệ ra sao, theo chuẩn nào, còn thiếu gì? | [Sơ đồ kiến trúc, trang 6](../architecture/finora-system-architecture.pdf), [đối chiếu tiêu chuẩn](../quality/security.md), BRD mục 9.6 và F.9.6.5. |
| Chất lượng MVP · 25% | Cùng là tiền chưa về, vì sao một đơn phải đòi còn một đơn phải chờ? | [Testing](../../README.md#testing): bốn tình huống, hai cửa hàng, [sáu sự cố có thật](../../README.md#sáu-sự-cố-có-thật-ai-giải-phần-quy-tắc-phải-để-ngỏ) cho thấy AI làm được gì. [Bảng phủ từ 2.400 đơn đến 40 cửa hàng](../quality/case-coverage.md): 2.400/2.400 đơn có kết luận, 550/550 hồ sơ có hành động và mức duyệt, 40/40 cửa hàng có khuyến nghị kênh. [Ba ca ngoài đề](../examples/showcase/README.md) cho thấy Finora dừng đúng lúc. |
| Tài liệu và trình bày · 20% | Chạy lại được không, lợi ích đo thế nào? | Slide [bản Việt](finora-project-overview-vi.pptx) và [bản Anh](finora-project-overview.pptx), [phim](video/finora-demo.mp4), [lời đọc](video/script.md), [cách chạy](../../README.md#cài-đặt-và-chạy), [API](api-spec.md), [mô hình tài chính](financial-model.xlsx). |

## Đọc đúng các con số

- **Tiền chỉ được ghi là đã thu khi có chứng từ.** Duyệt hồ sơ hay đối tác hứa trả không làm giảm khoản nợ. Mọi bước bàn giao trong MVP là mô phỏng.
- **EcomPay của VPBank là phương án để so.** Chưa có báo giá hay cam kết ngày tiền về, nên Finora chỉ nêu mức cần vượt. Đơn trên sàn phải thu qua sàn.
- **Thời gian thao tác giảm 28,3%** so với tự đọc chứng từ, 14,6% so với câu theo quy tắc, và chỉ nhanh hơn quy tắc ở 2/6 hồ sơ. Đo với tác nhân mô phỏng trên [sáu hồ sơ](../quality/ai-time-study.md), khi gợi ý đã có sẵn. Nếu tính cả lúc chờ AI trả lời thì tổng thời gian tăng. Chưa đo với kế toán thật.
- **Hiệu quả cho VPBank là dự phóng.** NPV ba năm là âm 1.918,02 triệu đồng ở kịch bản thấp, 189,55 triệu ở cơ sở và 14.261,16 triệu ở cao. Kịch bản cơ sở dựa vào 2.500 khách từ đối tác kế toán chưa ký. Vì vậy đề nghị trước mắt là thử với 12 SME trong tám tuần, tối đa 180 triệu đồng (BRD mục 11.5 đến 11.7).
- **55/55 lượt điều tra đúng, 11/11 hồ sơ cho cùng một kết quả ở cả năm lượt** đo với AI thật trên [sáu sự cố đã công bố, dựng lại bằng dữ liệu giả lập](../../datasets/incident-cases/README.md). Nhóm dùng bộ này để sửa hệ thống, nên đây không phải bài thi mù và không phải độ đúng trên dữ liệu thật. **12/12 đơn sau khi được dạy, đúng ở cả năm lượt,** đo trên [sáu cửa hàng có cách ghi riêng](../../datasets/hard-cases/README.md#agent-có-học-được-không), trước đó là 0/12.
- **An toàn, năng lực và nơi triển khai** có tài liệu riêng: [bảo mật](../quality/security.md), [số đơn xử lý được](../quality/capacity.md), [CapEx và OpEx của 18 cách triển khai](../quality/deployment-capex-opex.md), [kế hoạch tăng khách và ROI](../quality/growth-plans.md), [mô hình rẻ và mạnh](../quality/model-tiers.md).
- **Kết quả AI** nằm ở [báo cáo đánh giá](evaluation.md), gồm cả lỗi còn gặp.
