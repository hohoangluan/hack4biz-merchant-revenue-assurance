# Nhập dữ liệu đối soát vào Finora

Bộ tệp này dùng thử tại cửa hàng demo **Denim Dust Studio (`MCH-011`)** với ngày chốt **02/12/2026**. Mã chứng từ có tiền tố `DEMO` và toàn bộ giao dịch trong bộ mẫu là giả lập. Để thử nhập, hãy dùng một bản demo riêng. Khi dùng với chứng từ của cửa hàng thật, giữ hàng tiêu đề và thay toàn bộ dòng mẫu bằng dữ liệu xuất từ các nguồn của cửa hàng.

## Tải tệp

Chọn một định dạng cho mỗi nguồn. Hai định dạng chứa cùng dữ liệu. Các số cuối cột “Dòng” là số dòng dữ liệu, không tính tiêu đề.

| Loại nguồn trong Finora | Excel | CSV UTF-8 | Dòng | Mã dùng để đối chiếu |
| --- | --- | --- | ---: | --- |
| Đơn bán hàng | [Excel](xlsx/sales_orders.xlsx) | [CSV](csv/sales_orders.csv) | 3 | `order_id` là mã đơn nội bộ. `channel_order_ref` là mã đơn trên sàn hoặc kênh bán. |
| Giao dịch thanh toán | [Excel](xlsx/payments.xlsx) | [CSV](csv/payments.csv) | 3 | Dùng `order_id` và `channel_code` của đơn bán. Giữ `provider_txn_id` do đối tác cấp để ghép với bảng kê. |
| Vận đơn thu hộ | [Excel](xlsx/cod_shipments.xlsx) | [CSV](csv/cod_shipments.csv) | 1 | Dùng `order_id` của đơn bán, `carrier` là mã hãng và `tracking_no` là mã vận đơn. |
| Lô quyết toán | [Excel](xlsx/settlements.xlsx) | [CSV](csv/settlements.csv) | 1 | Giữ `settlement_id` và `bank_reference` từ báo cáo chi trả. |
| Chi tiết bảng kê sàn, cổng | [Excel](xlsx/settlement_lines.xlsx) | [CSV](csv/settlement_lines.csv) | 3 | Dùng `settlement_id` của lô. Giữ mã giao dịch đối tác hoặc mã đơn trên kênh để Finora xác định đơn. |
| Sao kê ngân hàng | [Excel](xlsx/bank_statement.xlsx) | [CSV](csv/bank_statement.csv) | 1 | Với tiền về theo lô, `end_to_end_id` trên sao kê khớp với `bank_reference` của lô. Giữ `bank_ref` là mã tham chiếu gốc của dòng sao kê. |
| Sổ công nợ | [Excel](xlsx/ar_subledger.xlsx) | [CSV](csv/ar_subledger.csv) | 3 | Mỗi mã cửa hàng và mã đơn có một dòng số dư tại thời điểm `updated_at`. |
| Kiểm quỹ tiền mặt | [Excel](xlsx/cash_drawer_daily.xlsx) | [CSV](csv/cash_drawer_daily.csv) | 1 | Mỗi mã cửa hàng và ngày kinh doanh có một dòng kiểm quỹ. |

## Chuẩn bị tệp của cửa hàng

- Dùng Excel `.xlsx` hoặc CSV mã hóa UTF-8. Nếu Excel mở CSV chỉ thấy một cột, nhập tệp qua **Dữ liệu → Từ văn bản/CSV**, chọn UTF-8 và dấu phân cách `;`. Giữ cột mã ở dạng văn bản để bảo toàn số 0 ở đầu. Dùng hàng đầu tiên làm tiêu đề duy nhất. Với Excel, dán kết quả công thức dưới dạng giá trị trước khi tải lên.
- Ghi giá trị tiền bằng số nguyên VND như `396000`. Sao kê ghi có dùng số dương, ghi nợ dùng số âm. Bảng kê ghi khoản cộng bằng số dương và khoản khấu trừ bằng số âm. Kiểm quỹ điền `variance_vnd` bằng thực đếm trừ dự kiến. Ô tùy chọn có thể để trống nếu chứng từ thiếu thông tin, còn `0` là giá trị được xác nhận.
- Dùng `YYYY-MM-DD` cho ngày và `YYYY-MM-DDTHH:mm:ss` cho thời điểm, ví dụ `2026-12-01T16:00:00`. Finora dùng giờ Việt Nam khi tệp thiếu múi giờ. Đợt tải tự động giữ nguyên ngày chốt hiện tại của cửa hàng. Chứng từ và mốc đã phát sinh phải nằm trong thời điểm chốt. Ngày dự kiến như `expected_remit_date` có thể sau ngày chốt.
- Giữ nguyên mã cửa hàng, mã kênh và mã đối tác đang dùng trong Finora. Với đơn bán, dùng `VND` và một trạng thái `delivered`, `cancelled`, `in_transit` hoặc `returned`. Ghi riêng giá bán hàng (`gmv_vnd`), số khách phải trả (`customer_payable_vnd`) và cơ sở tính phí (`seller_basis_vnd`). Ba số này tình cờ bằng nhau trong bộ mẫu.
- Phương thức thanh toán được hỗ trợ gồm `CASH`, `COD`, `VIETQR`, `TRANSFER`, `QR_GATEWAY`, `ESCROW`, `CARD`, `EWALLET`. Trạng thái thanh toán là `success`, `collected_by_carrier`, `failed`, `pending`, `held` hoặc `partial`. Vận đơn dùng `pending` khi đang chờ chuyển COD và `remitted` khi đã chuyển.
- Chuẩn bị tệp đơn bán cùng giao dịch thanh toán, vận đơn và công nợ nếu các đơn tương ứng còn thiếu trong Finora. Tương tự, chuẩn bị cả lô và chi tiết bảng kê nếu lô chưa có trong Finora. Bỏ tên, số điện thoại, email và thông tin tài khoản của người mua khỏi tệp đối soát.

## Nhập trên màn hình kế toán

1. Chọn cửa hàng và mở **Nguồn dữ liệu → Dữ liệu**. Thả tệp Excel hoặc CSV. Hệ thống tự dò loại bảng và ghép cột. Mỗi tệp tối đa 2 MB trên màn hình, 10.000 dòng dữ liệu và 128 cột. Đây là giới hạn xử lý của bản thi, doanh nghiệp có thể dùng các cột khác nhau.
2. Dùng một hàng tiêu đề. Các tên như `Mã đơn`, `Mã đơn hàng` và `Order ID` có thể cùng chỉ mã đơn. Không để hai cột cùng biểu diễn trường bắt buộc. Tệp lẫn mã cửa hàng khác bị từ chối.
3. Finora giữ giá trị của cột riêng để tra cứu. Tệp thiếu mã cửa hàng, thiếu trường bắt buộc hoặc chưa khớp loại nguồn chưa được tự nhập vào kỳ đối soát. Hệ thống chỉ thêm dòng mới đã kiểm, bỏ qua bản trùng và chặn thay đổi giá trị đã ghi.
4. Kiểm tra **Đối chiếu từng đơn** và chọn một dòng để xem chứng từ. Việc bổ sung tệp không xác nhận nguồn đã xuất đủ cả kỳ.

## Hai trường hợp thường gặp

- **Sao kê tách ghi có và ghi nợ.** Cần đủ hai cột thay cho cột số tiền có dấu. Mỗi dòng có một số tiền dương ở một bên. Bên còn lại trống hoặc bằng 0.
- **Kế toán ghi thiếu phí.** Xem đề xuất điều chỉnh trong hồ sơ đối soát. Trường hợp đủ căn cứ và đúng phạm vi demo cho phép phát hành bản chốt mới từ dữ liệu đã lưu sau hai lượt ký. Không cần sửa Excel và tải lại.
