# Giao diện Finora · hồ sơ minh họa

[DATA] Hai ảnh ORD-00655 được chụp lại ngày 13/12/2026 từ UI thật bằng Edge, với `ACC-MAI`, DB mới và AI `off`. Các ảnh khác sao từ phiên demo đã lưu trong `docs/design/screens/` (xem [ghi nhận P2](../../plans/2026-12-13-mvp-completion/p2-orchestration-presentation.md)). Tên trong thanh vai trò là nhân sự demo, không phải người mua hàng.

## Màn hình sản phẩm

| Màn hình (mở ảnh gốc) | Vai trò | Quyết định hỗ trợ | Nguồn nghiệp vụ [THIẾT KẾ] |
|---|---|---|---|
| [Truy vết · ORD-00047](live-ord-00047.png) | Kế toán | Đã đến lúc yêu cầu J&T đối soát COD chưa? | C02, C06 → C13 |
| [Điều tra · ORD-00047](live-ord-00047-investigation.png) | Kế toán | Đọc claim và đối chiếu chứng từ của chính đơn trước khi xác nhận. | C03, C04 → C13 |
| [Truy vết · ORD-00373](live-ord-00373.png) | Kế toán | Khoản thu thừa có phải hoàn khách và cần ai duyệt? | C02, C06 → C13 |
| [Điều tra · ORD-00373](live-ord-00373-investigation.png) | Kế toán | Đọc claim và đối chiếu chứng từ của chính đơn trước khi xác nhận. | C03, C04 → C13 |
| [Truy vết · ORD-02186](live-ord-02186.png) | Kế toán | Còn trong kỳ chi trả hay cần tra soát ngay? | C02, C06 → C13 |
| [Điều tra · ORD-02186](live-ord-02186-investigation.png) | Kế toán | Đọc claim và đối chiếu chứng từ của chính đơn trước khi xác nhận. | C03, C04 → C13 |
| [Truy vết · ORD-00655](live-demo-4.png) | Kế toán | Vì sao tiền Shopee chuyển khớp ngân hàng nhưng thấp hơn nghĩa vụ 15.000 đ? | C02, C06 → C13 |
| [Điều tra · ORD-00655](live-demo-4-investigation.png) | Kế toán | Kiểm khoản phạt giao trễ với giờ giao và giờ hẹn trước khi xác nhận. | C03, C04 → C13 |
| [Sổ tri thức](live-knowledge.png) | Kế toán | Xác nhận hay bác giả thuyết; không dùng ghi chú làm chứng từ. | C14, C11 |
| [Đề xuất & duyệt bước một](ui-p3a-approval.png) | Kế toán | Kiểm tra bộ bằng chứng và ký đúng phiên bản. | C05, C06, C11 |
| [Hộp duyệt của chủ](live-owner-approvals.png) | Chủ DN | Duyệt bước hai hay trả lại hồ sơ hoàn tiền. | C05, C06, C11 |
| [Kết quả sau bàn giao](live-simulated-outcome.png) | Kế toán | Phân biệt kết quả mô phỏng với tiền thực thu. | C02, C06, C10 |
| [Tổng quan dòng tiền](live-owner-dashboard.png) | Chủ DN | Chọn cửa hàng cần xem sâu hơn. | C02, C06, C13 |
| [Xu hướng theo tuần](ui-p3b-trends.png) | Chủ DN | Đối chiếu tiền đã về với doanh số trong kỳ. | C02, C13 |
| [Kênh thu · MCH-018](live-channels-018.png) | Chủ DN | So sánh phương thức tại quầy và trực tuyến. | C02, C07, C08 |
| [Kênh thu · MCH-011](live-channels-011.png) | Chủ DN | Đối chiếu phí và tính khả thi theo kênh bán. | C02, C07, C08 |
| [Chọn chiến lược](ui-p3b-strategy.png) | Chủ DN | Chọn phương án có điều kiện; không tự đăng ký dịch vụ. | C07, C08, C10 |
| [Quyền sử dụng dữ liệu](live-consent.png) | Chủ DN | Cho phép hoặc rút từng mục đích sử dụng. | C10, C11 |

## Wireframe tham khảo bố cục

[THIẾT KẾ] Bản HTML tĩnh; dữ liệu minh họa bố cục, không dùng để kiểm thử số tiền. Mở [mục lục wireframe](wireframes/index.html) hoặc chọn màn:

| Wireframe | Vai trò | Quyết định minh họa | Component |
|---|---|---|---|
| [Hồ sơ](wireframes/accountant.html) | Kế toán | Chọn hồ sơ cần đối soát | C02/C06 |
| [Phê duyệt](wireframes/approval.html) | Chủ DN | Kiểm chữ ký và phiên bản | C11 |
| [Kênh](wireframes/channels.html) | Chủ DN | So sánh phương án | C07/C08 |
| [Consent](wireframes/consent.html) | Chủ DN | Kiểm mục đích chia sẻ | C11 |
| [Tri thức](wireframes/knowledge.html) | Kế toán | Xem xét giả thuyết | C14 |
| [Tổng quan](wireframes/owner.html) | Chủ DN | Chọn cửa hàng | C13 |
