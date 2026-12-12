# Tài khoản nhiều cửa hàng, bộ chọn cửa hàng, hồ sơ merchant — thiết kế

Đã duyệt trong hội thoại 12/12/2026.

## Mục tiêu

- Bộ chọn cửa hàng tự dựng thay cho `<select>` mặc định.
- Trang cài đặt hồ sơ `#profile`: một tài khoản làm **chủ** hoặc **quản lý** nhiều cửa hàng; mỗi cửa hàng có hồ sơ merchant.
- Sửa được thông tin liên hệ (email, địa chỉ). Mọi trường khác chỉ xem.

Ngoài phạm vi: đăng nhập, phân quyền thật, thêm/bớt thành viên, đổi luồng duyệt.

## Cách làm đã cân nhắc

| Cách | Được | Mất |
|---|---|---|
| Hard-code tài khoản ở frontend | Nhanh | Sửa liên hệ không lưu được; lệch kiến trúc ba server |
| File cấu hình ở backend | Đơn giản | Ghi file từ request, không có giao dịch |
| **Bảng trong database, đi qua backend API (chọn)** | Đúng kiến trúc, lưu bền | Thêm bảng và route |

## Quyết định

- Database thêm `accounts`, `account_merchants`, `merchant_contacts`. Database chỉ lưu và trả.
- Backend seed tài khoản demo nếu chưa có (không ghi đè): Lê Hà làm chủ `MCH-018`, `MCH-011`; quản lý `MCH-003`, `MCH-005`.
- Bộ chọn chỉ liệt kê cửa hàng của tài khoản. `?shop=` ngoài danh sách rơi về cửa hàng đầu.
- Sửa liên hệ lưu ở `merchant_contacts`, phủ lên dữ liệu nguồn khi hiển thị. Snapshot nguồn và engine không đổi.
- Chỉ cửa hàng thuộc tài khoản mới đọc hồ sơ và sửa liên hệ được. Số tài khoản ngân hàng che ở backend, chỉ gửi 4 số cuối.
- Chủ và quản lý đều sửa được liên hệ. Đang dùng danh tính kế toán demo thì chỉ xem.
- Hồ sơ merchant nằm trong view của từng cửa hàng (`store.profile`): pháp lý (tên pháp lý, MST, loại hình, ngành, quy mô, VAT), liên hệ (địa chỉ, email, ngày tham gia, kênh bán), nhận tiền (ngân hàng, số TK che, tên TK, số dư đầu kỳ), hợp đồng phí đang hiệu lực tại `as_of`.
