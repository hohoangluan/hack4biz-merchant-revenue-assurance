# Nhập biên nhận hoàn tiền tại Finora

Ba tệp trong thư mục này là **chứng từ giả lập để kiểm thử**. Chỉ dùng với cơ sở dữ liệu tạm. Xác nhận nhập sẽ lưu chứng từ và tính lại số dư, không phát lệnh hoàn tiền cho khách.

## Kiểm tra trên localhost

Cài thư viện theo [README dự án](../../../README.md). Mở cửa sổ PowerShell mới tại thư mục dự án. Dùng ba cổng riêng và một tệp SQLite mới để không làm thay đổi phiên đang dùng.

```powershell
$env:FINORA_DB_PATH = Join-Path $env:TEMP ("finora-receipts-" + [guid]::NewGuid() + ".sqlite")
$env:FINORA_DB_PORT = "18100"
$env:FINORA_API_PORT = "18000"
$env:FINORA_WEB_PORT = "18080"
$env:FINORA_AI_MODE = "off"
$env:FINORA_DECISION2_MODE = 'enforce'
& .\.venv\Scripts\python.exe -B scripts/run_services.py
```

Khi thấy `Finora ready`, mở `http://127.0.0.1:18080/`, đăng nhập Nguyễn Thu Mai (ACC-MAI) và chọn cửa hàng MCH-011. Tìm đơn `ORD-00373`. Hai giao dịch thành công đều thu 931.000 đồng. Giao dịch thứ hai `PAY-000369` tạo ra khoản thu dư.

Chọn **Nhập biên nhận hoàn**, chọn từng tệp theo bảng, rồi bấm **Xem trước**. Đối chiếu số dư trước và sau. Chỉ bấm **Xác nhận cập nhật** khi đúng. Mở lại danh sách trước khi nhập tệp tiếp theo.

| Bước | Đã hoàn | Còn phải hoàn | Đang chờ | Có thể đề nghị mới |
|---|---:|---:|---:|---:|
| Trước khi nhập | 0 | 931.000 | 0 | 931.000 |
| [01-partial.csv](01-partial.csv) · đã hoàn một phần trong tháng 9 | 300.000 | 631.000 | 0 | 631.000 |
| [02-pending.csv](02-pending.csv) · gửi yêu cầu cho phần còn lại trong tháng 11 | 300.000 | 631.000 | 631.000 | 0 |
| [03-completed.csv](03-completed.csv) · có kết quả trong tháng 12 | 931.000 | 0 | 0 | 0 |
| Nhập lại tệp 03 | 931.000 | 0 | 0 | 0 |

Đơn vị trong bảng là đồng. Tệp 02 và 03 dùng cùng mã hoàn của đối tác. Tệp 03 cập nhật trạng thái của yêu cầu đó. Khoản đang chờ vẫn nằm trong số tiền còn phải hoàn. Trần đề nghị mới chỉ phản ánh nghĩa vụ tài chính, quyền duyệt và bàn giao còn phụ thuộc quy trình kiểm soát của Finora.

## Quy cách CSV

Lưu tệp UTF-8 tối đa 48 KiB, có thể kèm BOM. Dùng dấu chấm phẩy hoặc dấu phẩy để tách cột. Chỉ dùng bảy cột như trong tệp mẫu, không thêm tên, số tài khoản hay thông tin liên hệ khách hàng.

| Cột | Cách điền |
|---|---|
| Mã cửa hàng | Phải khớp cửa hàng đang mở và quyền của người nhập. |
| Mã đơn | Mã đơn phát sinh nghĩa vụ hoàn tiền. |
| Mã thanh toán | Đúng giao dịch gốc có khoản cần hoàn trên đơn này. |
| Mã hoàn | Mã hoàn của đối tác. Giữ cùng mã khi cập nhật yêu cầu đang chờ. |
| Số tiền | Số nguyên dương theo đồng, ví dụ `300000` hoặc `300.000`. |
| Trạng thái | `Đã hoàn`, `Đang chờ` hoặc `Thất bại`. |
| Thời điểm | Thời điểm của trạng thái, ví dụ `16/09/2026 14:30` theo giờ Việt Nam hoặc ISO 8601 có múi giờ. |

Một dòng sai sẽ chặn cả tệp. Dòng trùng nội dung chỉ được tính một lần. Để cập nhật kết quả, giữ nguyên giao dịch và số tiền, dùng thời điểm bằng hoặc sau lúc yêu cầu. Không thể dùng tệp này để sửa kết quả đã kết thúc, thay mã giao dịch hoặc xóa biên nhận cũ. Với mã bị mâu thuẫn, đối chiếu bản gốc của đối tác trước khi tiếp tục.

Biên nhận chỉ bổ sung bằng chứng trong phạm vi kỳ đối soát hiện tại, mặc định đến hết 02/12/2026. Tệp nhập không mở rộng kỳ dữ liệu hoặc xác nhận thay cho nguồn đang thiếu. Làm mới với gói nguồn ban đầu giữ lại các lần nhập. Nếu thay gói nguồn, hãy dùng kho riêng để tránh trộn dữ liệu.

## Kiểm tra qua API

Gửi `POST /api/session` với `{"account_id":"ACC-MAI"}` và `Content-Type: application/json`. Giữ cookie phiên cho mọi bước tiếp theo. Các lệnh ghi dùng JSON. Tài khoản mô phỏng trên localhost không thay thế xác thực người dùng thật.

1. Đọc `release_id` từ `GET /api/merchants/{mid}/workspace`.
2. Gửi `POST /api/merchants/{mid}/receipts/preview` với `{csv, release_id}`. Kiểm tra `rows`, `changes` và `can_apply`. Bước này chưa ghi nhận chứng từ.
3. Sau khi người dùng xác nhận, gửi `POST /api/merchants/{mid}/receipts/apply` với cùng `csv`, cùng `release_id`, thêm `preview_id` vừa nhận và `confirm` bằng `true`. Nếu gặp HTTP 409, tải lại hồ sơ và xem trước lại. Nếu `projection_pending` là `true`, chứng từ đã lưu và cần tải lại hồ sơ để đồng bộ.

Finora lưu CSV theo SHA-256 trong kho riêng của cửa hàng cùng người xác nhận, thời điểm hệ thống nhận, phiên bản nguồn và số dư thay đổi. Tệp gốc của ban tổ chức được giữ nguyên. Luồng nhập tự tính bằng mã nghiệp vụ và không cần gọi mô hình AI.

Chạy bộ kiểm thử độc lập trong venv bằng `python -B -m pytest tests/backend/api/test_refund_receipts.py -q`.
