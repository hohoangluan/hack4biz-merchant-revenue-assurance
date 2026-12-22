# Hệ thiết kế giao diện

Ảnh màn hình hiện hành nằm ở [mục 5 của hồ sơ nộp bài](../submission/ui/README.md).

## Điều hướng của chủ cửa hàng

Thanh bên chỉ có biểu tượng, rê chuột hoặc focus bàn phím mới hiện tên. **Công việc** và **Kinh doanh** nằm chung một cụm, **Thiết lập và hỗ trợ** một cụm riêng, hồ sơ tài khoản ở đáy. Trên điện thoại, năm mục chính là Dòng tiền, Hộp duyệt, Cửa hàng, Cải tiến và Quyền. Lịch tiền về và chênh lệch trong kỳ nằm ở Dòng tiền.

**Cải tiến vận hành.** Màn hình gợi ý bắt đầu từ lỗi thường gặp. Mẫu tư vấn tách việc của chủ, phép kiểm của kế toán, cách đo và điều kiện dừng.

| Màn hình | Cách đọc |
|---|---|
| Phân tích cửa hàng | Chọn cửa hàng để xem doanh thu và những khoản còn mở. Hai biểu đồ dùng cùng tên nguồn để đối chiếu nơi phát sinh tiền bán hàng và tiền còn thiếu. |
| Lịch tiền về | Chọn một ngày để xem các cửa hàng có tiền dự kiến về. Tổng bảy ngày nằm cuối lịch. |
| Cải tiến vận hành | Xem lỗi lặp lại, cách sửa, cách đo và điều kiện đổi đối tác. |
| Đề xuất cho kế toán | Xem tình trạng từng kênh bán, kiểm tra hướng xử lý và mở chứng từ liên quan trong hồ sơ. |

## Bốn mục của chủ doanh nghiệp

Chủ có bốn mục trên cả máy tính và điện thoại. Màu xanh đậm nhấn số tiền đã về hoặc phương án ưu tiên. Các chỉ số luôn đi cùng kỳ quan sát, phạm vi và đơn vị. Số tiền mô phỏng, mục tiêu tự đặt và kết quả thực tế được ghi rõ trên từng màn hình.

| Màn hình | Quyết định của chủ |
|---|---|
| Dòng tiền | Kiểm tra tiền đã về, khoản còn thiếu, tiền phải hoàn khách và khả năng chi trong bảy ngày tới. |
| Hộp duyệt | Xác nhận đúng phiên bản, căn cứ và người duyệt đầu tiên. Chọn ký hoặc yêu cầu xem lại. |
| Cải tiến vận hành | Xem khuyến nghị theo quy tắc cho từng kênh, đối chiếu giả định và phương án VPBank gần nhất. |
| Quyền dữ liệu | Cấp hoặc thu hồi theo từng cửa hàng và mục đích. |

Trên điện thoại, nhãn điều hướng ngắn là **Cải tiến**. Tiêu đề màn hình giữ **Cải tiến vận hành**. Đường dẫn chính là `#owner`, `#owner-approvals`, `#owner-prevention` và `#owner-consent`. Liên kết cũ `#owner-channels` mở Cải tiến vận hành. Màn chi tiết có nút **Tất cả phương án**. Tỷ lệ khớp trên đề xuất chỉ tính nhóm giao dịch ghi cạnh tỷ lệ đó. Chủ xem dữ liệu cả kênh qua **So sánh số liệu**.

## Quy ước chung

Giao diện hiện hành phục vụ **kế toán** và **chủ doanh nghiệp**.

| Vai trò | Việc cần làm đầu tiên |
|---|---|
| Chủ cửa hàng | Xem tiền đã về, khoản quá hạn, tiền cần hoàn khách và hồ sơ chờ duyệt. Chọn cửa hàng để khoanh vùng chênh lệch. |
| Kế toán | Mở hồ sơ cần xử lý, kiểm tra chứng từ và bước tiếp theo. Hồ sơ liên quan tiền khách đứng trước các khoản của cửa hàng. |

| Thành phần | Quy ước hiện hành |
|---|---|
| Nền và chữ | Nền `#e7e5e1`, thẻ `#fbf9fa`, chữ `#191918`, chữ phụ `#61635f`, đường phân cách `#e8e6e4`. Be Vietnam Pro, chữ số thẳng cột. |
| Điểm nhấn | Xanh bạc hà cho tổng phải nhận và vùng đang chọn. Nút chính màu đen. Trạng thái có nhãn, biểu tượng và màu riêng. Tiền phải hoàn khách luôn tách riêng. |
| Điều hướng | Từ 761px, thanh bên luôn dùng biểu tượng kèm chú giải, không còn chế độ mở rộng. Ở 760px trở xuống, điều hướng nằm dưới cùng và có nhãn. `Ctrl K` hoặc `⌘ K` mở tra cứu đơn. |
| Chủ doanh nghiệp | Giữ kỳ 28, 7, 3 hoặc 1 ngày khi chuyển cửa hàng. Chênh lệch theo ngày đặt đơn, tiền đã về theo ngày ghi có. Cảnh báo của kế toán và hồ sơ chờ duyệt theo cửa hàng, độc lập với kỳ. |
| Biểu đồ và bảng | Các cột chỉ tính phần tuần nằm trong kỳ. Chọn kênh để ghim số tiền vào tâm biểu đồ. Mở **Chi tiết** để xem đủ cột so sánh, phí và ghi có ngoài bán hàng. Số tiền mô phỏng tách khỏi tiền về sau xử lý. |
| Kế toán | Tổng quan đọc số tiền chốt từ `/view`, trạng thái từ `/workspace` cùng phiên bản. Hàng đợi chờ hai chữ ký phải kiểm tra bước một trong hồ sơ. Không đọc được thì ghi **Chưa xác minh**. |
| Thao tác | Chọn số lượng hồ sơ để mở đúng bộ lọc. Chọn thẻ trong Đối soát để lọc, chọn lại để bỏ lọc. Khi đổi tab hoặc chuyển hồ sơ trong màn Đối soát, bản nháp còn trong bộ nhớ. Lưu bản sửa trước khi rời màn hoặc tải lại trang. |
| Chuyển động | Chỉ chạy hiệu ứng chuyển trang khi đổi màn. Giữ số tiền hiển thị đúng ngay từ đầu. Hỗ trợ `prefers-reduced-motion`. |

Mã nguồn nằm trong `src/frontend/public/`. Màu dùng chung nằm ở `css/tokens.css`, điều hướng ở `js/components/chrome.js`. Kiểm thử bằng `node tests/frontend/run.mjs` và `python tests/frontend/owner-browser.py` khi frontend đang chạy.
