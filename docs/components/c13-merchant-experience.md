# C13 · Merchant Experience

## Mục đích

Mỗi vai trò mở Finora để trả lời một câu hỏi khác nhau. Kế toán hỏi: "Hôm nay khoản nào cần xử lý và vì sao?". Chủ hỏi: "Tiền đang ở đâu, tôi cần ký gì, kênh nào nên đổi?". C13 trình bày dữ liệu đã chốt và nhận quyết định của người dùng.

Mã nguồn: giao diện ở [`src/frontend/public/`](../../src/frontend/public/), API ở [`src/backend/api/`](../../src/backend/api/), phần chuyển dữ liệu sang màn hình ở [`src/backend/presentation/`](../../src/backend/presentation/).

## Quyết định gì, không quyết định gì

| Quyết định | Không quyết định |
|---|---|
| Thứ tự, câu chữ và mức chi tiết trên màn hình | Số tiền, nguyên nhân (C02) |
| Phiên đăng nhập và lỗi trả cho người dùng | Quyền và số chữ ký ([C11](c11-trust-governance.md)) |
| Nội dung hồ sơ xuất ra | Phương án xử lý ([C05](c05-recovery-agent.md)) |

## Đầu vào và đầu ra

- Trình duyệt gọi `/api/*` ở cổng 8080. [`server.mjs`](../../src/frontend/server.mjs) chuyển tiếp tới backend ở cổng 8000.
- `presentation/accountant.py`, `owner.py`, `owner_position.py`, `owner_work.py`, `journey.py`, `evidence.py` dựng dữ liệu cho từng màn hình từ bản chốt và Shared State.
- `case_note`: ghi chú ngắn do AI viết cho một hồ sơ.
- `GET .../export`: hồ sơ XLSX hoặc ZIP.
- Mục tiêu và giới hạn của chủ lưu ở Z8.

## Quy tắc

Yêu cầu [US-H1](../brd/brd.md#us-h1), [US-H2](../brd/brd.md#us-h2), [US-H4](../brd/brd.md#us-h4), [US-V1](../brd/brd.md#us-v1), [BR-08](../brd/brd.md#br-08).

**Màn hình của kế toán**

| Màn hình | Người dùng làm gì |
|---|---|
| Tổng quan | Xem khoản cần xử lý trong ngày và tình hình tiền |
| Đối soát | Mở từng đơn: số tiền, chứng từ, kết quả điều tra, đánh giá, phương án, ký và bàn giao |
| Theo dõi | Ghi phản hồi đối tác, xem ngày kiểm lại |
| Nguồn dữ liệu | Nhập tệp, đọc hợp đồng, xem phiên bản điều khoản |
| Cải tiến vận hành | Xem lỗi lặp và việc được giao |

**Màn hình của chủ**

| Màn hình | Người dùng làm gì |
|---|---|
| Tổng quan | Xem tiền đã nhận, đang về, còn thiếu theo cửa hàng và kênh. Phân loại khoản báo có chưa rõ nguồn |
| Hộp duyệt | Đọc căn cứ, ký hoặc từ chối phương án |
| Tiến độ xử lý | Theo dõi hồ sơ sau khi ký |
| Phân tích cửa hàng | So sánh các cửa hàng |
| Cải tiến vận hành | Trả lời câu hỏi về kênh, xem khuyến nghị, giao việc |
| Nguồn dữ liệu | Đọc và duyệt điều khoản |
| Quyền dữ liệu | Cấp và rút sự đồng ý, xem trước trường dữ liệu |
| Hộp thoại phân quyền trên thanh công cụ | Cấp hoặc thu quyền kế toán theo cửa hàng |

1. **Số nào cũng mở được nguồn.** Chỉ số có tử, mẫu, khoản loại trừ và danh sách đơn (AC-H1.1). Mẫu rỗng hiện "chưa tính được".
2. **Một cách gọi cho một trạng thái.** Màn hình tách: đã nhận, đang về, đang thiếu, phải hoàn khách, đã mất, lệch sổ, chưa xác định.
3. **Ghi rõ phần do AI viết.** Khi AI bị giữ hoặc không phản hồi, màn hình dùng nội dung của quy tắc.
4. **Ghi chú ngắn.** Số và ngày trong ghi chú phải khớp dữ liệu, rồi qua Decision 2. Không đạt hoặc quá 30 giây thì hiện hai dữ kiện đầu của hồ sơ.
5. **Yêu cầu chứng từ** nêu chứng từ, điều cần chứng minh, hạn và giá trị 0 đồng (AC-V1.1).
6. **Bản gửi đối tác** chỉ tạo được khi đủ chữ ký còn hiệu lực. Finora không tự gửi.
7. **Sửa sổ thử.** Bản demo cho áp dụng bốn loại sửa phí, hoa hồng, khấu trừ vào một bản dữ liệu mới của Finora sau hai chữ ký. Sổ thật không đổi.

**Phiên làm việc.** Người dùng chọn một tài khoản demo: hai kế toán, một chủ. Cookie có chữ ký HMAC, `HttpOnly`, `SameSite=Strict`, hạn 8 giờ. Quyền theo cửa hàng được đọc lại ở mỗi yêu cầu, nên thu quyền có hiệu lực ngay.

## Lỗi và dự phòng

| Mã | Khi nào | Người dùng thấy |
|---|---|---|
| 400 | Dữ liệu nhập sai | Thông báo dữ liệu chưa hợp lệ |
| 401 | Chưa có phiên | Màn chọn tài khoản |
| 403 | Không đủ quyền hoặc ký hai lần | Lý do từ chối |
| 409 | Bản đang xem đã cũ, cần xác nhận hoặc bị Decision 2 chặn | Yêu cầu tải lại hoặc kiểm lại |
| 503 | Kho dữ liệu không truy cập được | Thông báo thử lại, không dùng số tạm |

Khi AI đang chạy, các màn hình đọc vẫn mở được. `GET .../ai-progress` cho biết bước hiện tại.

## Kiểm thử

- Giao diện: [`tests/frontend/`](../../tests/frontend/). Các tệp `*.test.mjs` như `accountant.test.mjs`, `owner.test.mjs`, `agent-text.test.mjs` kiểm logic. Các tệp `*-browser.py` như `approval-browser.py`, `owner-browser.py`, `session-browser.py` mở trình duyệt thật.
- [`tests/backend/presentation/`](../../tests/backend/presentation/): `test_finding_vi.py`, `test_order_journey.py`, `test_owner_channels.py`, `test_owner_position.py`, `test_plain.py`.
- [`tests/backend/api/`](../../tests/backend/api/): `test_api.py`, `test_order_status.py`, `test_dossier_export.py`, `test_book_adjustment.py`, `test_owner_results.py`, `test_store_access.py`.

## Giới hạn

- Chọn tài khoản demo thay cho đăng nhập thật. Chưa có xác thực nhiều lớp.
- Nhân viên vận hành kênh chưa có tài khoản. Kế toán nhập kết quả họ trả lời.
- Vai trò "quản lý" có trong code ở mức chỉ xem, chưa có trong BRD.

## Lịch sử thay đổi

- 22/12/2026: viết lại theo các màn hình đang chạy của kế toán và chủ.
