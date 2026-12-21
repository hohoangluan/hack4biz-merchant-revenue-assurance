# Finora | Màn hình theo vai trò

Mục 5 · [Mở bộ wireframe](wireframes/index.html) để xem bố cục tương tác. Bộ mẫu dùng cửa hàng minh họa riêng, chẳng hạn Bếp Nhà Mộc. Bảng dưới ghi những việc cần kiểm trên ứng dụng tại mốc 02/12/2026, giờ Việt Nam. Wireframe không gọi ngân hàng. Kết quả nghiệm thu và số chính xác theo [Testing](../../../README.md#testing). Các số trên wireframe chỉ minh họa bố cục. Khi chấm hành vi của sản phẩm, đối chiếu phim chạy thật với mã đơn và số tiền ở phần Testing.

| Vai và phạm vi | Màn hình | Việc cần kiểm |
|---|---|---|
| Kế toán · MCH-011 và MCH-018 | [Hồ sơ](wireframes/accountant.html) | Lần từ thu, hoàn qua bảng kê đến ghi có. Phân biệt chờ, tra soát và hoàn tiền. |
| Kế toán và người thứ hai | [Kiểm bản đề xuất](wireframes/approval.html) | Đúng phiên bản và người ký khác nhau khi ảnh hưởng sổ. Thiếu kiểm tra thì giữ ký. |
| Kế toán mới nhận ca | [Ghi nhớ](wireframes/knowledge.html) | Đối chiếu kinh nghiệm với chứng từ hiện tại. Ghi nhớ giúp đặt câu hỏi và không xác nhận nghĩa vụ tài chính. |
| Chủ · phân quyền | Menu **Phân quyền** của ứng dụng demo | Chọn Khoa, cấp rồi thu hồi MCH-025. Tài khoản Mai giữ nguyên quyền. |
| Chủ · từng cửa hàng | [Dòng tiền](wireframes/owner.html) | Kiểm bộ lọc thời gian và tiền đang về. |
| Chủ · từng kênh | [So phương án](wireframes/channels.html) | Giữ Shopee. Đối chiếu riêng thanh toán website với EcomPay, chưa có báo giá. |
| Chủ | [Quyền dữ liệu](wireframes/consent.html) | Cấp và rút riêng từng mục đích. |

## Đường đi từ chứng từ đến quyết định

1. **Kế toán** mở [Hồ sơ](wireframes/accountant.html). Với cùng một khoản ghi có, tách số đã thu, phần đã hoàn và dòng quyết toán theo từng mã. Trường hợp hai lần thu cần kiểm giao dịch gốc trước khi trình. Nếu tiền còn trong hạn, kết thúc ở lịch kiểm lại.
2. **Người duyệt** mở [Kiểm bản đề xuất](wireframes/approval.html). Thay đổi sổ luôn cần người thứ hai. Bàn giao mô phỏng có biên nhận riêng. Chỉ chứng từ mới xác nhận kết quả thực tế.
3. **Chủ doanh nghiệp** xem [Dòng tiền](wireframes/owner.html), rồi mở [So phương án](wireframes/channels.html) để cân nhắc đổi quy trình. Mở [Quyền dữ liệu](wireframes/consent.html) để xem hành vi cấp và rút quyền theo mục đích.

[Đối chiếu với sơ đồ tuần tự](../diagrams/index.html#sequence-investigation) · [Về danh mục hồ sơ](../index.html#documents)
