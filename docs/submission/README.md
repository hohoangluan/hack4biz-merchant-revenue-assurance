# Finora · Hồ sơ dự thi Hack4Biz

**Mây Trắng Qua Đồi · Vòng 2 · Chủ đề 2**  
Mở [hồ sơ 11 mục](index.html) trong trình duyệt. Với gói ZIP, giải nén toàn bộ rồi mở `index.html` ngay thư mục gốc. Trang này có bản đọc ngoại tuyến, liên kết tới tệp gốc, mã commit và phim nếu đã đóng gói. Không cần chạy máy chủ để đọc hồ sơ.

## Đối chiếu theo tiêu chí chấm

| Tiêu chí | Câu hỏi | Tài liệu kiểm chứng |
|---|---|---|
| Phân tích nghiệp vụ · 30% | Vì sao chọn SME đa kênh có kế toán và người duyệt độc lập? Các ngưỡng xuất phát từ đâu? | [BRD Word](finora-brd.docx) §§01–06 cho thị trường, §§09–12 cho truy vết và quy tắc, §§19–21 cho nguồn. Phụ lục A của đề quyết định phép tính và lịch trong bộ dữ liệu. |
| Thiết kế giải pháp · 25% | AI giúp điều tra ở bước nào? Ai chịu trách nhiệm khi AI đưa khuyến nghị sai? | [Hai quy trình và ba sơ đồ tuần tự](diagrams/index.html), [màn hình theo vai](ui/README.md), [prompt](prompt-engineering.md), [đối chứng và lỗi còn tồn tại](evaluation.md). |
| Chất lượng MVP · 25% | Vì sao cùng thiếu tiền mà một ca phải đòi, một ca phải chờ? | [Testing](../../README.md#testing) và [BRD §§13–14](../brd/brd.md#use-cases). Kiểm COD ở ORD-00047 và ORD-02186, hoàn tiền ở ORD-00373, căn cứ phạt ở ORD-00655, rồi so MCH-011 với MCH-018. |
| Tài liệu và trình bày · 20% | Có thể chạy lại và định lượng lợi ích thế nào? | [PowerPoint](finora-project-overview.pptx), [hướng dẫn chạy](../../README.md), [đặc tả API](api-spec.md), [mô hình tài chính](financial-model.xlsx) và phim kèm gói nộp. |

## Cách đọc kết quả

- **Cửa hàng.** Một khoản sao kê khớp không loại trừ thu hai lần. Ưu tiên tiền khách và kiểm yêu cầu hoàn đang chờ. Không ghi nhận tiền đã thu hồi chỉ vì hồ sơ được duyệt.
- **Ngân hàng.** EcomPay là lựa chọn để so cho thanh toán web. Chưa có báo giá riêng hay cam kết thời gian nhận tiền. Quyết toán trên sàn có ràng buộc riêng. Mọi bước bàn giao tới đối tác chỉ được mô phỏng.
- **Thử nghiệm.** Tách bốn đơn của BTC khỏi [sáu hồ sơ mô phỏng có bấm giờ](../quality/ai-time-study.md). Với gợi ý đã chuẩn bị trước, thời gian thao tác giảm 28,3% so với tự đọc chứng từ. So với giải thích theo quy tắc, AI chỉ nhanh hơn ở 2/6 ca. Tính cả thời gian tạo gợi ý mới thì tổng thời gian tăng. Chưa đo với kế toán thật. Xem [kết quả đối chứng](evaluation.md) và [phạm vi kiểm thử](../quality/role-gap-closure.md).
- **Tài chính.** Đọc trang 8–9 cùng bảng `Scenarios`. Mức +28,3% trên trang 9 là ROI ngân hàng dự phóng trong kịch bản cao, độc lập với phép đo thời gian. Giá trị thời gian của cửa hàng không được cộng vào thu nhập ngân hàng. Với NPV cơ sở âm 4,97 tỷ đồng, đề xuất trước mắt là đo trên 12 SME trong tám tuần, theo các ngưỡng ở BRD §§17–18.

## Hai điểm cần đối chiếu khi đọc bản ngày 19/12

- **BRD §08.** Nhánh yêu cầu bổ sung chứng từ được vẽ gọn. [Sơ đồ quy trình đầy đủ](diagrams/index.html#business-flow-to-be) tách việc bổ sung nội bộ khỏi việc xin chứng từ của đối tác. Khi xin đối tác xác minh, số tiền đòi là 0 đ và vẫn cần người có thẩm quyền duyệt yêu cầu.
- **PowerPoint trang 6 và BRD §15.** Trên bộ tên cột lạ ban đầu, 0/12 bảng đủ điều kiện chuyển cho AI. Ngày 20/12, [bộ thử mới](../../tests/backend/api/test_reviewed_headers.py) ghép đúng 36/36 cột trên 12 bảng bằng quy tắc. Hai phép thử dùng đầu vào khác nhau. Xem [thiết kế đối chứng](evaluation.md) để phân biệt kết quả của quy tắc và AI.
