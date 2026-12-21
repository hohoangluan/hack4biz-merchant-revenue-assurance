# Đối chiếu giao dịch và tiếp quản hồ sơ

Ngày 20/12/2026. Các vai dưới đây do subagent mô phỏng trên Finora. Hai phiên Edge dùng tài khoản thử, API và cơ sở dữ liệu tạm. Không có kế toán thật tham gia, không gửi thư, không chuyển tiền. Bài thử tắt sinh lời AI và kiểm duyệt trực tuyến để kiểm riêng các liên kết chứng từ.

## Kế toán lâu năm · U01

Tôi cần biết khách thực sự trả mấy lần. Nếu hai dòng mang cùng mã của cổng, tôi mở giao dịch gốc để kiểm tra trước khi tính tiền hoàn. Nếu khác mã, tôi xem phần hóa đơn còn phải trả tại từng lần thu. Hai khoản bằng nhau có thể là thanh toán chia nhỏ hợp lệ.

Tại **Nguồn dữ liệu → Dữ liệu**, cửa hàng giả lập MCH-901, đơn ORD-80019 có một giao dịch 364.470 đ. Các [tệp thử](../../datasets/merchant-scenarios/accounting/) chạy theo thứ tự sau.

| Thao tác | Kết quả kiểm được |
|---|---|
| Tải `replayed-payment.csv` | PAY-800034 và PAY-REPLAY cùng TXN-800034. Nút **Xác minh trùng dữ liệu** đưa về đúng đơn. Bản chốt giữ nguyên, không mở thêm hồ sơ hoàn. |
| Tải `distinct-payments.csv` | TXN-800034 và TXN-EXTRA đều 364.470 đ. Danh sách ghi **Kiểm tra hoàn**. Trong chi tiết, chỉ PAY-EXTRA là lần thu thừa, còn phải hoàn 364.470 đ. |
| Mở **Nhập biên nhận** trong hồ sơ, chọn `unlinked-refund.csv` | RF-120 thiếu mã thanh toán. Màn hình hiện mã cần kiểm tra với cổng và khóa xác nhận. Chưa thay đổi số dư. |
| Sau khi xác minh tại nguồn, nhập `linked-refund.csv` | RF-120 thuộc PAY-EXTRA. Danh sách chuyển sang **Chờ hoàn**. Còn nợ 364.470 đ, đang chờ 364.470 đ, mức đề nghị mới 0 đ. Không có nút ký hoàn thêm. |

API còn kiểm các dòng lặp có mâu thuẫn về số tiền, trạng thái hoặc đơn hàng. Nếu bản dữ liệu ban đầu chứa biên nhận không gắn được với lần thu, hàng đợi ghi **Xác minh mã hoàn chưa gắn với lần thu**. Chi tiết mở được biên nhận, không cấp quyền hoàn thêm. Tệp nhập bị từ chối phải sửa tại nguồn và xem trước lại.

## Kế toán mới nhận ca · U03

Tôi mở **Hồ sơ → Bàn giao và theo dõi**. Phản hồi B06-101 ghi nhận đã tiếp nhận. Mục **Phân bổ và ghi Có của hồ sơ** cho xem dữ liệu hiện tại của cùng lượt bàn giao. Tôi không thể kết luận đối tác đã trả đủ chỉ từ mã tiếp nhận.

Trong phiên trước, Mai chọn TOP-1 cho phản hồi B06-102. Tôi đăng nhập bằng tài khoản Khoa sau khi có thêm TOP-2. Từ B06-102 tôi mở trực tiếp lô STL-80025, dòng STL-80025-002 của ORD-80025 trị giá 180.000 đ và ghi Có TOP-1 trị giá 20.000 đ. TOP-2 trị giá 7.000 đ chỉ xuất hiện ở phần đối chiếu chung. Hai lần trả bù làm số thiếu của lô giảm từ 27.000 đ xuống 7.000 đ rồi 0 đ. Không tự chia tiền trả bù cho hai đơn.

## Vận hành thanh toán · B03

- **COD.** Với ORD-00047, tài khoản tiếp quản mở được từng dòng thu 436.000 đ, phí −17.540 đ, sau đó là hai ghi Có 300.000 đ và 118.460 đ. Khi mới có bảng phân bổ, hồ sơ còn mở đủ 418.460 đ. Khi thiếu mã tiếp nhận, giao diện nhắc xác minh lần gửi trước.
- **Hoàn khách.** Với ORD-00373, chỉ dòng của TXN-000363 được liên kết vào phần theo dõi lần thu thừa. Ghi Có ngân hàng của lô không chứng minh khách đã nhận hoàn. Biên nhận hoàn 300.000 đ tại cổng đưa số dư từ 931.000 đ còn 631.000 đ.
- **Thay đổi chứng từ.** API từ chối chọn dòng một lô khác, sai phiên hoặc sai lượt bàn giao. Khi điều chỉnh dòng sao kê mà giữ nguyên mã, liên kết đã chọn được đánh dấu cần kiểm tra lại. Tham chiếu lúc ghi phản hồi vẫn còn trong lịch sử.

Các ca COD và hoàn VNPAY dùng dữ liệu BTC chỉ đọc và được kiểm ở API. Các ca ORD-80019 và STL-80025 dùng dữ liệu giả lập riêng, được kiểm qua cả API và trình duyệt. Chưa đo số lần hỏi lại hoặc thời gian tiếp quản của người thật.

## Duyệt, bàn giao và truy nhật ký · DOC04 và DOC05

Tôi kiểm [sơ đồ bàn giao](../submission/diagrams/sequence-recovery.svg) qua HTTP trên cơ sở dữ liệu tạm. Với ORD-00373, khoản hoàn 300.000 đ đã thành công. Phần 631.000 đ chuyển từ đang chờ sang thất bại, khiến hồ sơ mở lại. Sau lần bàn giao thứ hai, tôi tra riêng từng phiên.

| Phiên | Đề nghị hoàn | Người ký thứ nhất | Người ký thứ hai | Đường ký thứ hai |
| --- | ---: | --- | --- | --- |
| 1 | 931.000 đ | Nguyễn Thu Mai | Lê Hà | Chủ doanh nghiệp dùng `approvals/step-2` |
| 2 | 631.000 đ | Phạm Minh Khoa | Nguyễn Thu Mai | Kế toán khác dùng `proposals/{id}/approve` |

Hai phiên có hai bản chốt dữ liệu và hai biên nhận riêng. Nhật ký mỗi phiên trả đúng hai người ký theo thứ tự, đúng mã đề xuất và một sự kiện bàn giao mô phỏng, kèm PAY-000368 và PAY-000369. Sơ đồ đã tách bước tra nhật ký qua API khỏi các bước tự động trên web.

| Thao tác thử | Kết quả HTTP |
| --- | --- |
| Ký lần đầu thiếu xác minh giao dịch hoàn | 400 |
| Tự ký lần hai hoặc dùng quyền kế toán gọi bước dành cho chủ | 403 |
| Chủ trả lại thiếu lý do hoặc lặp quyết định đã duyệt | 400 khi thiếu lý do, 409 khi lặp |
| Bàn giao khi mới đủ 1/2 chữ ký hoặc dùng phiên cũ | 409 cho cả hai |
| Gửi lại yêu cầu bàn giao cùng phiên trước khi hồ sơ thay đổi | 200, giữ nguyên biên nhận |
| Tra `audit?version=` với phiên 1 và 2, chưa đăng nhập, phiên 0, tham số lặp hoặc phiên 99 chưa có | 200 cho từng phiên hợp lệ, 401 khi chưa đăng nhập, 400 cho 0 và tham số lặp, 404 cho phiên 99 |

Đối chiếu thêm nhánh xin chứng từ của ORD-00655. Hồ sơ ghi 15.000 đ cần kiểm, số tiền đòi 0 đ và chỉ cho phép xin căn cứ tính phạt. Một chữ ký đủ để bàn giao mô phỏng.

Năm ca kiểm qua HTTP đã đạt, gồm bốn tình huống demo và ca tra hai phiên. Bảng mã lỗi trên áp dụng cho nhánh hoàn khách với các tài khoản demo đã nêu. Chưa kiểm hết tổ hợp trường, quyền và lỗi của mọi API. Không có lệnh hoàn tiền thật.

## Chạy lại từ thư mục dự án

Các ca có dữ liệu BTC sẽ bị bỏ qua nếu thiếu gói nguồn. Bài trình duyệt cần Playwright Python, Edge và Node.js.

```powershell
$env:PYTHONPATH = 'src'
python -B -m pytest -q tests/backend/api/test_handoff_audit_matrix.py tests/backend/e2e/test_demo_workflow.py::test_situation
python -B -m pytest -q tests/backend/api/test_payment_notifications.py tests/backend/api/test_receipt_recovery.py tests/backend/api/test_refund_receipts.py -k "unlinked or cod or b06 or progress"
$env:FINORA_TEST_SCREENS = (New-Item -Force -ItemType Directory .cache/accounting-review).FullName
python -B tests/frontend/accounting-review-browser.py
```
