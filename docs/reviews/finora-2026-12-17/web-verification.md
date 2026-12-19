# Finora trên web · Quyết định nào cần người duyệt?

**Gemini Decision 2 chỉ kiểm tra nội dung.** Kết quả `pass` cho phép chuyển đề xuất đến bước kiểm tra của con người. AI không được ký, sửa sổ, xác nhận khách đã nhận tiền hay gửi lệnh hoàn.

## Kiểm tra đơn thu trùng ORD-00373

Khách phải trả 931.000 ₫. Có hai lần thu thành công tổng cộng 1.862.000 ₫. Khoản cần đối chiếu để hoàn là 931.000 ₫. Số thu thừa sau phí 922.807 ₫ dùng để giải thích dòng tiền của cửa hàng.

| Thao tác trên web | Hệ thống đã ghi | Người quyết định tiếp theo |
|---|---|---|
| [Mở hồ sơ](screens/refund-case.png) | Chưa ký, chưa bàn giao | Kế toán xem hai giao dịch gốc |
| [Lập đề xuất](screens/draft.png) | Một bản nháp, Gemini trả `pass`, 0 chữ ký | Kế toán kiểm tra tình trạng hoàn với cổng |
| [Xem đề nghị hoàn](screens/confirm-sign.png) rồi hủy | Vẫn 0 chữ ký | Kế toán chọn giao dịch và ghi căn cứ xác minh |
| Kế toán xác nhận ký bước 1 | Một chữ ký, hồ sơ đang chờ duyệt | [Chủ cửa hàng xem đúng phiên bản](screens/human-approval.png) |
| Chủ hủy tại hộp xác nhận | Vẫn một chữ ký, chưa bàn giao | Chủ có thể yêu cầu sửa hoặc xác nhận |
| Chủ xác nhận | Hai tài khoản khác nhau đã ký, một biên nhận bàn giao mô phỏng | Đợi chứng từ kết quả từ bên ngoài |

Trình duyệt chỉ phát sinh bốn yêu cầu ghi trong bài thử, lần lượt là `propose`, `approve`, `step-2` và `handoff`. Hai lệnh cuối nằm trong thao tác **Duyệt và bàn giao** đã được chủ xác nhận. Bàn giao kiểm lại mã và phiên bản đề xuất cùng quyền người dùng. Ứng dụng dùng danh tính demo. Chính sách chung cho phép kế toán khác đủ quyền ký bước hai qua API. Trên giao diện này bước hai đi qua Hộp duyệt của chủ.

[Hồ sơ trên điện thoại](screens/refund-mobile.png) · [Xác nhận trên điện thoại](screens/confirm-phone.png)

## Những trường hợp cần dừng

- Lần chạy mới nhất sau khi rút ngắn mã phương án đạt 52/52 tình huống mô phỏng. [Cả 34 lựa chọn đều từ AI](decision-results.csv). Gemini trả `pass` cho 30 và `review` cho ORD-80013, ORD-80014, ORD-80015, ORD-80045. Lần liền trước có 33 lựa chọn từ AI và một phương án dự phòng cho ORD-80016. Số lần cho qua và mã đơn bị giữ có thể thay đổi theo nội dung sinh ra. Độ chính xác phải đo bằng đáp án độc lập.
- Khi bật `enforce`, kết quả yêu cầu xem lại, bị chặn hoặc chưa kiểm tra được đều tạm dừng ký và bàn giao. Sửa nội dung tạo bản mới và cần kiểm tra lại.
- Một bài thử khác nhập biên nhận hoàn 300.000 ₫. Số còn phải hoàn giảm từ 931.000 ₫ xuống 631.000 ₫. Khi 631.000 ₫ đang chờ, mức đề nghị mới bằng 0. Sau khi khớp đủ hai biên nhận, số còn phải hoàn bằng 0 và doanh thu thu hồi bằng 0.
- [Khoản phạt Shopee](screens/penalty-basis.png) cần đối chiếu điều khoản về mốc giao nhận. Thư mẫu yêu cầu căn cứ, cách tính và hạn khiếu nại. Chỉ yêu cầu trả lại nếu xác minh khấu trừ sai.

## Vì sao R10 từng dùng quy tắc dự phòng?

Khách đã trả 923.000 ₫ cho đơn ORD-80016 rồi hủy đơn. Biên nhận REF-800012 ghi yêu cầu hoàn đủ 923.000 ₫ ở trạng thái đang chờ. Số đã hoàn thành công là 0 ₫. Nghĩa vụ còn mở là 923.000 ₫ và mức được đề nghị hoàn thêm là **0 ₫**.

Lần chạy đầu chỉ ghi nguồn phương án. Khi chạy riêng R10 lại ba lần trên bản cũ, cả ba lần đều dừng ở `invalid_option_id`. Đối chiếu trực tiếp một phản hồi cho thấy mô hình chọn đúng `wait_and_recheck`, đúng 0 ₫ nhưng sao chép sai mã 64 ký tự. Máy chủ đã loại kết quả đó, dùng quy tắc chờ và vẫn yêu cầu Gemini kiểm tra.

Bản mới chỉ đưa cho mô hình một mã ngắn trong danh sách lựa chọn của lần hỏi. Máy chủ khôi phục mã đầy đủ theo bảng ánh xạ rồi đối chiếu lại hành động, số tiền, căn cứ và nguồn. Không đoán mã sai ngay cả khi chỉ có một lựa chọn. Ba lần chạy độc lập sau khi sửa đều nhận được lựa chọn AI hợp lệ và Gemini trả `pass`. Màn hình kiểm thử [máy tính](screens/pending-1440.png) và [điện thoại](screens/pending-390.png) chỉ cho phép đối chiếu biên nhận, không cho ký lệnh hoàn mới.

Từ lần chạy sau, `verify_ai` in `fallback_reason` cho từng bản dự phòng. Trên web kế toán có thể mở phần giải thích lý do khi một đề xuất dùng quy tắc dự phòng. Một lần thử riêng với Investigation từng báo `decision_review_unavailable`. Bài thử trực tiếp sau đó qua hai lần. Khi không nhận được kết quả kiểm tra, Finora vẫn giữ chặn.

## Các màn hình chính

| Kế toán | Chủ cửa hàng |
|---|---|
| [Tổng quan](screens/accountant-overview.png) · [Đối soát](screens/accountant-workspace.png) | [Dòng tiền](screens/owner-cash-flow.png) · [Điện thoại](screens/owner-mobile.png) |
| [Theo dõi và kết ca](screens/follow-up.png) · [Đề xuất cải thiện](screens/improvements.png) | [Hộp duyệt](screens/human-approval.png) |

## Chạy lại trên dữ liệu thử

Các bài thử trình duyệt tạo cơ sở dữ liệu riêng. Dùng Python có Playwright và Microsoft Edge, cùng cấu hình AI trong môi trường cục bộ. Khi mô hình yêu cầu xem lại, bài thử dừng tại bước chặn và báo kết quả thay vì bỏ qua kiểm tra để lấy đủ chữ ký.

```powershell
$env:PYTHONPATH='src'
$env:FINORA_AI_MODE='live'
$env:FINORA_DECISION2_MODE='enforce'
$env:FINORA_LIVE_AI='1'
python -B tests/frontend/approval-browser.py
python -B tests/frontend/source-import-browser.py
python -B tests/frontend/store-memory-browser.py
python -B tests/frontend/pending-refund-browser.py
python -B tests/frontend/receipts-browser.py
python -B -m scripts.merchant_scenarios.verify_ai --live
node tests/frontend/run.mjs
```

Không có giao dịch ngân hàng, lệnh hoàn thật hoặc thư gửi cho đối tác. Chưa đo thời gian tiết kiệm trên doanh nghiệp sử dụng thực tế.
