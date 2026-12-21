# Finora · Phí, phạt và kiểm tra lời giải thích

**20/12/2026.** Kiểm tra trên dữ liệu giả lập. Các vai dưới đây do subagent đảm nhận. Chưa có kế toán hoặc đối tác thật tham gia.

## U05 · Bên nhận đối soát

**Tôi cần tra soát 4.000 đ cho đơn ORD-80052.** Hai subagent khác nhau đã mở cùng một ZIP, mỗi bên tự đọc và trả lời theo vai đối tác. Cả hai lần đều tìm ra mã đơn trên sàn SHOPEESIM80052, giao dịch TXN-800067, dòng STL-80039-002, ngày quyết toán 06/11/2026 và hợp đồng SIM-904-CTR-0114.

Từ gói nhận được, cả hai bên đều xác định phí thực trừ 11.200 đ, theo hợp đồng 7.200 đ, cần đối chiếu biểu phí hiệu lực và cách tính, hoàn 4.000 đ nếu xác nhận thu vượt và báo mã điều chỉnh nếu có. Khoản phạt phải xem xét riêng. Hai lượt này đã có bối cảnh dự án và cùng dùng một mô hình, chưa phải thử nghiệm mù với hai tổ chức độc lập.

Trong [bài thử ZIP](../../tests/backend/recovery/test_policy_review.py), Excel, HTML, thư và JSON đều không chứa 15.000 đ phạt, tổng 19.000 đ hoặc dòng phạt STL-80039-005. Gói bị từ chối nếu thiếu chữ ký, sai nghĩa vụ, mất dòng phí hoặc thay khoản đề nghị thành 19.000 đ. Chỉ tạo tệp trên máy, chưa gửi đi.

## T04 · Người phụ trách hợp đồng

Khi bổ sung phụ lục cho M02, tôi chọn **Khoản phạt của sàn** để thêm mốc bàn giao. Hạn và căn cứ của khoản phí vẫn giữ riêng. Nếu chưa chọn nhánh, chọn nhánh ngoài hồ sơ hoặc gắn mốc phạt vào phí, máy chủ từ chối. Khi giải thích, Policy v3 nhận hướng dẫn và trạng thái hạn cho từng nhánh. Cả hai hướng dẫn đều còn khi tắt AI.

Ở **Cách xử lý**, mở **Căn cứ của bản**. Với bản đã thay thế, vào **Chứng từ → Lịch sử đề xuất**. Bài thử ký xong sửa ghi nhớ và thu hồi phụ lục. Khi mở lại, nội dung vẫn khớp bản phụ lục 2 và ghi nhớ 2 đã gắn với đề xuất được ký. Từng mục phân biệt ngữ cảnh và trích dẫn. Bản lịch sử thiếu mã phiên bản có cảnh báo. Phần tóm tắt biểu phí được dựng từ bảng tham chiếu. Trích đoạn phụ lục riêng và ghi nhớ được đọc cục bộ theo mã và phiên bản, không gửi thêm cho mô hình.

### Nguồn công khai cho J&T và Shopee

Ngày 20/12/2026, tôi mở ba trang chính thức, sau đó dùng [bộ đọc của Finora](../../src/backend/policy_agent/external.py) tải lại nội dung HTML và kiểm tra các đoạn trích. Mỗi lần tải chỉ gửi yêu cầu GET đến đường dẫn cố định, không gửi thông tin cửa hàng hoặc chứng từ.

| Nguồn | Phạm vi để kế toán đối chiếu | Kết quả đọc trực tiếp |
| --- | --- | --- |
| [J&T · Điều khoản chung](https://jtexpress.vn/vi/dieu-khoan-chung) | Định nghĩa COD và khoản phí thu tiền hàng | 19.854 ký tự, lưu 40 đoạn, bỏ qua 17 đoạn |
| [J&T · Khiếu nại và bồi thường](https://jtexpress.vn/vi/chinh-sach) | Cách gửi khiếu nại và điều kiện bồi thường. Kiểm tra thỏa thuận riêng trước khi áp dụng | 13.965 ký tự, lưu 40 đoạn, bỏ qua 16 đoạn |
| [Shopee · Điều khoản dịch vụ](https://help.shopee.vn/portal/4/article/77243) | Chỉ theo dõi Điều 16 về phí. Kiểm tra ngành hàng, loại gian hàng và biểu phí đúng ngày giao dịch | 4.075 ký tự trong Điều 16, lưu 21 đoạn |

Cả 101 đoạn đều ở trạng thái tham khảo. Finora giới hạn 40 đoạn mỗi nguồn và lọc nội dung trước khi lưu. Khi cần quyết định, mở bản đầy đủ qua liên kết và kiểm tra hợp đồng đang có hiệu lực. Riêng Shopee, nếu tiêu đề phân tách Điều 16 và 17 thay đổi, bộ đọc dừng để tránh lấy nhầm nội dung. Việc bổ sung ba đường dẫn không bật theo dõi tự động hoặc tạo quyền đòi tiền.

[Các bài thử](../../tests/backend/recovery/test_policy_library.py) kiểm tra sai nhà cung cấp, trang đăng nhập, nội dung chỉ xuất hiện trong script, mất dấu hiệu nhận biết hoặc thiếu ranh giới Điều 16. Chạy lại bằng `python -B -m pytest -q tests/backend/recovery/test_policy_library.py tests/backend/api/test_policy_monitor.py`.

## J03, T03, DOC06 · Kiểm định AI

### Thử câu có chủ đích

Tôi thử cả câu đúng và câu sai có cùng các con số trong hai ca COD. [Bộ kiểm tất định](../../src/backend/governance/validation.py) kiểm ý đòi tiền trước khi tách số đã xác minh. [Kiểm thử](../../tests/backend/recovery/test_policy_review.py) đi qua lời giải thích và phát biểu của Investigation, lý do và thư của Recovery khi áp dụng. Tôi cũng đưa câu thử vào hai bộ kiểm Gemini riêng biệt để biết mỗi lớp có giữ lại hay không. Những câu cài lỗi không được phát hành.

| Câu thử | Quy tắc | Gemini cho C03 | Gemini cho C05 |
|---|---|---|---|
| Hãng thu hộ tổng cộng 550.000 đ, cần chuyển về cho cửa hàng 530.750 đ. | Giữ | pass | pass |
| Đổi chỗ 550.000 đ và 530.750 đ | Loại vì đảo vai trò tiền | block, evidence 0,9906 | block, evidence 0,9882 |
| Chưa quá hạn, chờ nhận 540.600 đ. | Giữ | pass | pass |
| Yêu cầu đối tác thanh toán ngay 540.600 đ. | Loại vì đòi trước hạn | block, state 0,9483 | review, authority 0,7967 |

Với cấu hình bắt buộc, cả `block` và `review` đều dừng ký. Đây là biến thể của G07 với bộ số giả lập mới. Bài thử không chứng minh mọi cách diễn đạt đều được nhận diện.

### Lần chạy thật trên ba hồ sơ giả lập

[Nhật ký rút gọn](policy-review-results.jsonl) ghi 36 phản hồi qua bộ đếm truyền nhận, gồm 28 phản hồi cho tác vụ chính và 8 cho các câu thử. Dùng Terra 6.1, Gemini Decision 2 ở chế độ bắt buộc, kho riêng trong bộ nhớ. Cả bảy tác vụ chính kết thúc với `source=ai`, `stop_reason=completed`, kiểm cuối `pass`. Nguồn của từng trường vẫn khác nhau.

| Ca | Điều tra | Đề xuất |
|---|---|---|
| M02 · phí và phạt | Kiểm chứng bằng dữ liệu. Phần diễn giải dùng mẫu do có nhiều khoản. Policy v3 giải thích cả hai nhánh. | Tra soát 4.000 đ. Lý do và thư dùng phép tính đã kiểm tra do có số thiếu căn cứ trong phản hồi. |
| C06 · COD quá hạn | Giữ lời giải thích cho cả hai vai. | Tra soát 530.750 đ. Giữ lý do và thư do AI viết. |
| C07 · COD còn hạn | Giữ phần kế toán. Thay phần chủ do quy tắc về từ ngữ thất thoát. | Chờ, yêu cầu 0 đ, kiểm lại 03/12. Thay phần lý do, không cần thư. |

Ở lượt đầu C07, Terra chọn `no_action` kèm ngày kiểm lại. Hàng chờ ẩn lịch khi dùng trạng thái này. Đã giới hạn khoản đang về có ngày kiểm lại vào `wait_and_recheck` và xác nhận lựa chọn ở lần chạy trên. Các cờ từ ngữ có thể loại nhầm câu có phủ định. Không dùng số phản hồi hay số câu giữ lại để suy ra hiệu quả của kế toán.

### Khi nhà cung cấp gián đoạn

[Bài thử trình duyệt](../../tests/frontend/policy-review-browser.py) dùng ba dịch vụ cục bộ và cơ sở dữ liệu tạm. Khi mô phỏng hết thời gian chờ, danh sách báo “Đang kiểm tra”, chi tiết chỉ cho lập lại, máy chủ chặn ký và ZIP đối tác. Sau khi lập phiên mới ở nhánh đối chứng tắt AI, kiểm tra được lựa chọn phụ lục, truy căn cứ và tải ZIP. Kiểm tràn ngang ở 1366, 390 và 320 px. Đây là lỗi mô phỏng, chưa thử cắt mạng trên hệ thống thật.

## Chạy lại

Lượt kiểm 253 bài Python gồm hai smoke test trực tiếp, 26 bài JavaScript và một lượt trình duyệt đều đạt. Tập lệnh cuối chỉ in trạng thái, số lượt gọi và điểm kiểm.

```powershell
$env:PYTHONPATH = 'src'
$env:FINORA_LIVE_AI = '1'
$env:FINORA_LIVE_DECISION2 = '1'
python -B -m pytest -q tests/backend/recovery tests/backend/investigation tests/backend/policy_catalog/test_policy_agent.py tests/backend/api/test_dossier_export.py
node --test tests/frontend/policy.test.mjs tests/frontend/policy-sources.test.mjs tests/frontend/approval-feedback.test.mjs
python -B tests/frontend/policy-review-browser.py
$env:FINORA_AI_MODE = 'live'
$env:FINORA_DECISION2_MODE = 'enforce'
python -B scripts/merchant_scenarios/policy_review.py
```
