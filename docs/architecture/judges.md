# Finora | Từ bản chốt đến quyết định

## MVP chạy trên một máy

Bản thi có phát lại giao dịch đã chốt và kiểm tra căn cứ tính phạt của sàn. Hai luồng dưới đây chạy được khi tắt AI. Thử nghiệm này chưa đo hiệu quả của mô hình hoặc tải sản xuất.

![Bốn bước nghiệp vụ và hai lớp dùng chung](runtime.svg)

[Nguồn Mermaid](runtime.mmd) · [PNG](runtime.png) · [Khởi chạy ba dịch vụ](../../scripts/run_services.py) · [Đặc tả HTTP](../submission/api-spec.md)

Cùng một bản chốt của cửa hàng phục vụ kế toán và chủ. Web Node.js chuyển tiếp phiên demo tới API Python. Dịch vụ dữ liệu Python giữ SQLite và nhận yêu cầu nội bộ có token. Không có giao dịch nguyên tử bao trùm cả ba tiến trình.

| Bước | Phần thực hiện | Quyết định minh họa |
|---|---|---|
| Phát hiện · Detect | [Financial Intelligence](../../src/backend/financial_intelligence/) | ORD-00373 có hai lần thu, dư 931.000 đ trước phí dù lô khớp ngân hàng. |
| Điều tra · Investigate | [Investigation](../../src/backend/investigation/) | AI đọc trường được phép. Kế toán đối chiếu mã giao dịch và yêu cầu hoàn đang chờ. Kinh nghiệm cửa hàng chỉ là ngữ cảnh. |
| Thu hồi · Recover | [Recovery](../../src/backend/recovery/) và [Resolution](../../src/backend/resolution/) | Chọn phương án hợp lệ. Kiểm độc lập, bằng chứng và đúng phiên bản. Hai người ký do ảnh hưởng sổ. Chỉ bàn giao mô phỏng. |
| Phòng ngừa & cải thiện · Prevent & Improve | [Prevention](../../src/backend/prevention/) | Cảnh báo lỗi lặp và đề nghị cách kiểm soát. Chủ so phương án kênh và kết quả thử. Không bắt buộc hoàn tất thu hồi mới xem được kênh. |

**Policy & Quản trị** dùng [chính sách](../../src/backend/policy_catalog/) và [kiểm soát](../../src/backend/governance/) tại từng bước. Tách đồng ý theo mục đích khỏi quyền ký. Khi Gemini không thể xác nhận, giữ ký và bàn giao. **Dữ liệu & Engine** nối [nguồn](../../src/backend/data_integration/), hợp đồng, lịch và [kho trạng thái](../../src/database/) để tái hiện phép tính. Không tạo số tiền hoặc hạn bằng AI. Lệnh lập mới mất thời gian, trang đã mở không có nghĩa mọi đề xuất đã xong.

## Phân biệt hai lần thu với một bản ghi lặp

Mở **Hồ sơ → Phát lại giao dịch** của ORD-00373 tại MCH-011. Nhãn **Dữ liệu mô phỏng** cho biết màn hình đang dựng lại chứng từ đã chốt. Lần đầu lúc 11:12:56 có mã TXN-000362, vừa đủ 931.000 đ. Ba phút sau, TXN-000363 nâng tổng thu lên 1.862.000 đ. Phần thu dư là 931.000 đ trước phí.

[API chỉ đọc](../../src/backend/api/routes/demo.py#L28) yêu cầu quyền điều tra của đúng cửa hàng. [Engine](../../src/backend/financial_intelligence/capture_replay.py#L13) gộp thông báo lặp của cùng giao dịch và so tổng với bản chốt. Thiếu giờ, trùng giờ, có hoàn hoặc mâu thuẫn chứng từ thì không phát lại. Trình duyệt nhận một danh sách rồi hiển thị từng bước. Không có luồng sự kiện trực tiếp từ ngân hàng. [Kiểm thử](../../tests/backend/api/test_capture_replay.py) so trạng thái trước và sau hai lần đọc, gồm đề xuất, hồ sơ và nhật ký.

## Ai được xem từng cửa hàng?

Chủ đăng nhập với danh sách cửa hàng đã có. Màn Phân quyền chỉ cho phép chủ giao một cửa hàng của mình cho kế toán đã định danh trong demo. Máy chủ đọc lại phạm vi trong mỗi yêu cầu. Khi thu quyền, thao tác mới ở cửa hàng đó bị chặn. Cửa sổ đang hiển thị tự kiểm lại khi lấy nét và mỗi 5 giây trong lúc trang hiển thị. Việc cấp quyền làm kế toán độc lập với đồng ý chia sẻ dữ liệu và ký một hồ sơ cụ thể. Ở môi trường thật cần định danh doanh nghiệp, lời mời đã xác minh và kiểm quyền lại tại thời điểm ghi nhạy cảm.

## Khi nào cần hỏi Policy?

Dòng STL-00513-006 của ORD-00655 ghi khoản phạt **15.000 đ**. Bản thử chỉ áp dụng chuỗi kiểm tra sau cho nhóm `PAYOUT_NETTING`. Các bước dùng chung bản chốt của cửa hàng và kiểm phiên bản điều khoản.

1. [Policy](../../src/backend/policy_agent/service.py) đặt hai giả thuyết về giao trễ và liệt kê chứng từ cần đối chiếu cho từng giả thuyết.
2. [Điều tra](../../src/backend/investigation/scope.py) so giờ giao khách 10:31:44 với giờ hẹn 10:51:44. Khách nhận sớm 20 phút. Giờ bàn giao cho hãng và giờ hẹn bàn giao vẫn chưa rõ. Thiếu điều khoản xác định mốc nào dùng để tính phạt nên cả hai giả thuyết còn ở trạng thái `unresolved`.
3. [Thu hồi](../../src/backend/recovery/api.py) hỏi lại [Policy](../../src/backend/policy_catalog/paths.py#L90) trước khi chọn phương án. Chưa rõ căn cứ và hạn khiếu nại nên chỉ đề nghị Shopee bổ sung chứng từ. **Giá trị yêu cầu thu hồi là 0 đ.** Ngày 02/12 là ngày kiểm lại. Hệ thống chưa xác lập quyền đòi hoặc hạn của sàn. Kiểm soát ký vẫn áp dụng cho đề xuất xin chứng từ.

### Phạm vi nguồn chính sách

Thử [một hợp đồng giả lập](../examples/policy/README.md) với hai trang. Trang chữ nêu đầu mối và chứng từ. Trang quét nêu mốc phạt và hạn. Policy Agent trích từng đoạn kèm trang gốc. Điều tra hỏi cần kiểm tra sự kiện gì. Thu hồi hỏi phương án nào đủ điều kiện. Chưa có giờ bàn giao thì yêu cầu biên nhận, chưa đòi lại 15.000 đ.

Bản thi có OCR tiếng Việt, tra trang GHN và GHTK theo danh mục và theo dõi thay đổi nếu bật lịch. Tài liệu công khai chỉ dùng tham khảo. Thử thêm ca `BOOKS-COMMISSION_NOT_ACCRUED` tại MCH-011. Sau hai chữ ký trên đề xuất đủ điều kiện, kế toán có thể cập nhật hoa hồng trong sổ demo và kiểm lại đơn `ORD-00799`. Số tiền thực nhận giữ nguyên.

## Lộ trình sản xuất sau vòng 2

![Lộ trình sản xuất dự kiến](production.svg)

[Nguồn Mermaid](production.mmd) · [PNG](production.png)

Bản thiết kế v2 ngày 17/12/2026, §§2–5, ghi nhận 21 lượt HTTP đến dịch vụ dữ liệu để đọc hàng đợi MCH-018 (292–328 ms) và 1.932 lượt cho một lần làm mới rỗng. Đây là số đo trước chuyển đổi, chưa phải kết quả tải của bản tích hợp. Hai lần ghi hồ sơ và sự kiện có thể lệch khi một lần thất bại.

1. Kiểm lại số lượt gọi, độ trễ và khả năng khôi phục khi ngắt giữa hai lần ghi. Thử truy vấn theo màn hình và outbox trong cùng giao dịch với trạng thái hồ sơ.
2. Đề xuất một cụm PostgreSQL, schema theo module và phân quyền theo hàng. Tách kho tệp gốc mã hóa. Mỗi doanh nghiệp có phạm vi riêng. Chuyển đăng nhập sang SSO/OIDC. Thử sai phạm vi, thu hồi quyền và phát lại sự kiện trước khi dùng dữ liệu thật.
3. Dùng chung mã cho API và worker, chạy nhập liệu, đối soát và AI qua hàng việc nền. Năm module nghiệp vụ gồm đối soát, điều tra, xử lý hồ sơ, cải thiện và tri thức doanh nghiệp. Năm khối hỗ trợ gồm dữ liệu, chính sách, kiểm quyền, điều phối và giao diện. Không gộp quyền quyết định tài chính với quyền gọi mô hình.
4. Đo lại trên cùng dữ liệu và tải. Mục tiêu đề xuất là p95 dưới 300 ms khi mở không gian làm việc và dưới 500 ms khi mở hồ sơ. Chưa xác nhận đạt các mốc này.

Các bước trên là phương án cần thẩm định. MVP tiếp tục dùng ba dịch vụ HTTP và SQLite.
