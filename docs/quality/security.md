# An toàn thông tin của Finora

Tài liệu trả lời ba câu: Finora bảo vệ dữ liệu bằng gì, theo chuẩn nào, và còn thiếu gì trước khi nhận dữ liệu thật. Kiểm ngày 22/12/2026.

**Kết luận.** Bản thi đủ an toàn cho dữ liệu mô phỏng trên một máy. Bản này **chưa** đủ điều kiện nhận dữ liệu thật: còn [tám việc](#tám-việc-trước-khi-nhận-dữ-liệu-thật), nặng nhất là đăng nhập nhiều lớp, mã hóa dữ liệu lưu trữ và hợp đồng với bên AI. Finora chưa có chứng nhận ISO 27001 và chưa kiểm thử xâm nhập độc lập.

## Theo chuẩn nào

| Văn bản hoặc chuẩn | Vì sao áp dụng | Hiệu lực |
|---|---|---|
| [Thông tư 09/2020/TT-NHNN](https://caselaw.vn/van-ban-phap-luat/thong-tu-09-2020-tt-nhnn-an-toan-he-thong-thong-tin-hoat-dong-ngan-hang-dwr85) | An toàn hệ thống thông tin ngân hàng, kể cả khi thuê bên thứ ba và điện toán đám mây | Đang hiệu lực. Có [dự thảo thay thế](https://cafef.vn/ngan-hang-tang-cuong-kiem-soat-nguy-co-lo-lot-du-lieu-188261103113048294.chn), dự kiến từ 01/03/2027 |
| [Thông tư 53/2026/TT-NHNN](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/10/53-nhnn.signed.pdf) | An toàn và quản lý rủi ro khi dùng AI trong ngân hàng | Từ 15/11/2026. Một số điều từ 01/01 và 01/09/2027 |
| Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15, Nghị định 356/2025/NĐ-CP | Tên và nội dung chuyển khoản của người mua | Từ 01/01/2026 |
| Luật An ninh mạng 116/2025/QH15 | Cấp độ hệ thống, lưu dữ liệu người dùng | Từ 01/07/2026 |
| ISO/IEC 27001:2022, Phụ lục A | Khung kiểm soát VPBank đang duy trì ([báo cáo thường niên 2025](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf)) | Tự nguyện |
| OWASP API Security Top 10 (2023), OWASP Top 10 for LLM Applications (2025) | Danh mục kiểm kỹ thuật. Thông tư 53 nêu đích danh OWASP cho mô hình ngôn ngữ và yêu cầu dùng bản mới | Tự nguyện, trừ nơi Thông tư 53 yêu cầu |

## Khớp với hệ thống VPBank đang dùng

Finora **chưa kết nối** với hệ thống nào của VPBank. Bảng này lấy những gì VPBank đã công bố làm chuẩn thiết kế, để khi triển khai chỉ thay phần nối, không viết lại.

| VPBank công bố | Bản thi đã làm | Khi triển khai tại VPBank |
|---|---|---|
| Duy trì ISO/IEC 27001:2022 và PCI DSS 4.0.1 ([báo cáo 2025](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf#page=41), trang PDF 41) | Đối chiếu từng kiểm soát với Phụ lục A. Không nhận, không lưu số thẻ, nên nằm ngoài phạm vi dữ liệu thẻ của PCI DSS | Đi qua đánh giá của khối an toàn thông tin VPBank |
| Đăng nhập tập trung CIAM cho khách doanh nghiệp (cùng nguồn, trang 41) | Lớp phiên tách riêng trong [session.py](../../src/backend/api/session.py). Quyền theo cửa hàng nằm ở phía Finora | Thay màn chọn tài khoản bằng đăng nhập qua CIAM |
| Giao dịch xác thực bằng sinh trắc học, OTP và SmartOTP ([thông báo 12/09/2025](https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2025/thong-bao-cua-vpbank-lien-quan-den-su-co-an-ninh-mang-tai-cic)) | Hai người khác nhau ký khi trên 1.000.000 đ hoặc có sửa sổ | Mỗi chữ ký thêm một lần SmartOTP |
| Nền tảng AI tự xây CAIP, đặt trên hạ tầng cloud riêng, nối được mô hình của AWS, Microsoft, Google (báo cáo 2025, [trang 46](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf#page=46)) | Mô hình gọi qua một địa chỉ theo chuẩn chung, đổi bằng `AGENT_API_URL`. Dữ liệu người mua đã che trước khi gửi | Nếu CAIP mở giao tiếp tương thích, trỏ địa chỉ về CAIP để lời gọi AI đi trong hạ tầng ngân hàng |
| Giảm bề mặt tấn công, có danh mục thành phần SBOM và truy được nguồn gốc ([Chainguard](https://get.chainguard.dev/hubfs/Web%20Content%20Assets/Customer%20Stories/VPBank%20trusts%20Chainguard%20to%20secure%20critical%20financial%20infrastructure.pdf)) | Máy chủ web không dùng thư viện ngoài. Có [SBOM](sbom.json) và lệnh quét lỗ hổng, quét khóa lộ | Đóng gói bằng ảnh nền đã ký của ngân hàng |
| Dự phòng thảm họa cho 78 hệ thống quan trọng ([AWS](https://aws.amazon.com/solutions/case-studies/vpbank-migration-case-study/)) | Sao lưu mã hóa AES-256-GCM, có lệnh khôi phục và kiểm lại | Đưa vào lịch sao lưu và địa điểm thứ hai của ngân hàng |
| Nền tảng Open API trên OpenShift ([MongoDB, 2025](https://mongodb.com/blog/post/innovation/vpbank-builds-openapi-platform-with-mongodb)) | API có [đặc tả OpenAPI 3.1](../submission/openapi.yaml) | Đăng ký vào cổng API của ngân hàng |

Chi tiết kỹ thuật bên trong VPBank không công khai. Cột cuối là đề xuất của đội, VPBank chưa xác nhận.

## Phân loại đề xuất

| Câu hỏi | Đề xuất của đội | Căn cứ |
|---|---|---|
| Hệ thống cấp mấy? | **Cấp 2** cho đợt thử. Xét lại **cấp 3** khi ngân hàng cam kết chạy 24/7 | Thông tư 09, Điều 5. VPBank là bên quyết định |
| AI rủi ro mức nào? | **Không thuộc nhóm rủi ro cao** ở Điều 4, vì AI không tự thực hiện giao dịch và không quyết định cấp tín dụng | Thông tư 53, Điều 4 khoản 2. Phân loại phải được cấp có thẩm quyền của ngân hàng duyệt |
| Dữ liệu loại nào? | Thông tin cá nhân (tên, tài khoản, giao dịch) và thông tin nội bộ của cửa hàng | Thông tư 09, Điều 4 |

## Kiểm soát đang có trong mã

| Rủi ro | Finora làm gì | Bằng chứng | Chuẩn |
|---|---|---|---|
| Xem dữ liệu cửa hàng khác | API đọc lại vai trò ở mỗi yêu cầu, công cụ AI chỉ đọc đúng cửa hàng và hồ sơ đang mở | [server.py](../../src/backend/api/server.py), [test_store_access.py](../../tests/backend/api/test_store_access.py) | ISO A.5.15, A.8.3 · API1, API5 · TT 09 Điều 28 |
| Một người tự duyệt tiền | Trên 1.000.000 đ hoặc có sửa sổ cần hai người khác nhau ký. AI không có quyền ký | [approval.py](../../src/backend/governance/approval.py), [test_governance.py](../../tests/backend/governance/test_governance.py) | ISO A.5.3 · LLM06 · TT 53 Điều 3, Điều 5 |
| Lộ thông tin người mua cho mô hình | Thay tên bằng nhãn, bỏ số điện thoại, email, địa chỉ, số tài khoản, quét lại trước khi gửi | [people.py](../../src/backend/agents/people.py), [pii.py](../../src/backend/agents/pii.py), [test_people.py](../../tests/backend/agents/test_people.py) | ISO A.8.11 · LLM02 · Luật 91/2025 |
| Chứng từ chứa lệnh giả cho AI | Chữ trong chứng từ là lời khai, không phải lệnh. Kết luận không có dẫn chứng bị loại | [validate.py](../../src/backend/investigation/validate.py), [ca giả lệnh](../examples/showcase/README.md) | LLM01 · TT 53 Điều 6 |
| AI nói sai số tiền | Mã khóa số tiền. Lời AI qua quy tắc rồi qua một mô hình khác chấm rủi ro | [decision_review.py](../../src/backend/governance/decision_review.py) | LLM05, LLM09 · TT 53 Điều 6 |
| AI gọi công cụ quá quyền | Chín công cụ chỉ đọc, tối đa 8 lượt và 6 vòng. Không có công cụ ghi, chuyển tiền hay gọi mạng | [tools.py](../../src/backend/investigation/tools.py) | LLM06, LLM10 · TT 53 Điều 7 khoản 4 |
| AI gặp sự cố | `FINORA_AI_MODE=off` tắt AI. Đối soát vẫn chạy bằng quy tắc | [llm.py](../../src/backend/agents/llm.py) | TT 53 Điều 9 |
| Sửa hoặc xóa dấu vết | Cơ sở dữ liệu từ chối lệnh sửa và xóa nhật ký. Mỗi dòng được niêm bằng mã SHA-256 nối với dòng trước, nên sửa thẳng vào tệp cũng bị phát hiện và chỉ ra dòng nào | [store.py](../../src/database/store.py), [test_audit_chain.py](../../tests/database/test_audit_chain.py) | ISO A.8.15 · TT 53 Điều 8, Điều 10 |
| Chiếm phiên, gửi yêu cầu giả | Cookie ký HMAC-SHA256, `HttpOnly`, `SameSite=Strict`, hết hạn sau 8 giờ. API chỉ nhận JSON. Cờ `Secure` bật bằng `FINORA_COOKIE_SECURE=1` khi có HTTPS | [session.py](../../src/backend/api/session.py) | ISO A.8.5 · API2 · TT 09 Điều 30 |
| Chèn mã vào trang web | CSP chỉ cho chạy mã của chính Finora, `nosniff`, chặn nhúng trang. Giao diện mã hóa ký tự trước khi hiển thị | [server.mjs](../../src/frontend/server.mjs), [security.test.mjs](../../tests/frontend/security.test.mjs), [escape.test.mjs](../../tests/frontend/escape.test.mjs) | ISO A.8.26 · API8 |
| Gọi dồn dập, dò đăng nhập | Mỗi phiên 1.200 yêu cầu một phút, mỗi địa chỉ 60 lần đăng nhập một phút, quá thì trả 429. Giới hạn dung lượng 64 KiB, 3 MiB, 8 MiB | [server.mjs](../../src/frontend/server.mjs), [server.py](../../src/backend/api/server.py) | API4 · LLM10 |
| Lộ khóa | Khóa chỉ nằm ở biến môi trường. Bước đóng gói từ chối bản nộp có khóa hoặc đường dẫn cá nhân | [package_submission.py](../../scripts/package_submission.py) | ISO A.5.17 |
| Mở ra mạng ngoài | Hai cổng chỉ nghe `127.0.0.1` | [server.py](../../src/backend/api/server.py) | ISO A.8.20 |
| Dùng dữ liệu sai mục đích | Đồng ý riêng cho từng mục đích, rút được. Đối soát không mở quyền dùng cho khoản vay | [consent.py](../../src/backend/governance/consent.py) | Luật 91/2025 · ISO A.5.34 |
| Mất hoặc lộ bản sao lưu | Bản sao mã hóa AES-256-GCM, sai khóa hoặc bị sửa một bit là không mở được. Lệnh `verify` khôi phục thử rồi kiểm cơ sở dữ liệu và nhật ký | [backup_store.py](../../scripts/backup_store.py) | ISO A.8.13, A.8.24 · TT 09 Điều 22 |
| Thư viện có lỗ hổng | Liệt kê mọi thư viện kèm phiên bản, tra danh sách lỗ hổng công khai OSV | [security_scan.py](../../scripts/security_scan.py), [sbom.json](sbom.json) | ISO A.8.8 · LLM03 |
| Mất điện giữa lúc ghi | Tắt đột ngột giữa giao dịch: dữ liệu đã lưu còn nguyên, không có bản ghi dở | [check_service_resilience.py](../../scripts/check_service_resilience.py) | ISO A.5.30 |

Bổ sung ngày 22/12/2026: giới hạn tần suất, CSP, cờ `Secure`, hàng chờ kết nối, niêm nhật ký, sao lưu mã hóa và quét thư viện.

**Giới hạn của niêm nhật ký.** Người nắm trọn tệp dữ liệu và mã nguồn có thể tính lại cả chuỗi. Vì vậy mã cuối chuỗi phải được giữ ở nơi khác: lệnh sao lưu in ra mã này để lưu riêng.

**Quét thư viện ngày 22/12/2026.** Lần quét đầu thấy Pillow 11.3 và cryptography 49 có lỗ hổng đã công bố. Đội đã nâng mức tối thiểu lên Pillow 13 và cryptography 50, rồi chạy lại toàn bộ kiểm thử. Còn một cảnh báo ở Pillow 13.0 (GHSA-rr9w-vmjp-9cg9), chưa có bản vá. Lỗi nằm ở phần ImageMath mà Finora không dùng. Không thấy khóa nào trong mã nguồn.

Sơ đồ các lớp bảo vệ nằm ở [trang 6 của kiến trúc](../architecture/finora-system-architecture.pdf).

## Tám việc trước khi nhận dữ liệu thật

| # | Còn thiếu | Cần làm | Căn cứ |
|---|---|---|---|
| 1 | Đăng nhập chỉ là chọn tài khoản demo | Đăng nhập một lần của ngân hàng (OIDC), xác thực nhiều lớp, tài khoản quản trị riêng | TT 09 Điều 28, 29 · ISO A.5.16, A.8.2, A.8.5 |
| 2 | SQLite và tệp đang chạy chưa mã hóa (chỉ bản sao lưu đã mã hóa), chưa có HTTPS | PostgreSQL và kho tệp mã hóa, khóa do ngân hàng giữ, TLS ở mọi kết nối | TT 09 Điều 39 · ISO A.8.24 |
| 3 | Chưa có hợp đồng với bên AI | Hợp đồng, hồ sơ đánh giá tác động, hoặc mô hình đặt trong nước. Xem [điều khoản mẫu](../legal/ai-data-terms.md) | Luật 91/2025 · TT 09 Điều 33–35 · TT 53 Điều 8 |
| 4 | Nhật ký nằm trong máy ứng dụng | Đẩy về hệ thống giám sát tập trung. Cấp 2: tra trực tuyến ít nhất 1 tháng, sao lưu 6 tháng. Cấp 3: 3 tháng và 1 năm | TT 09 Điều 26 · ISO A.8.15, A.8.16 |
| 5 | Chưa có quy trình sự cố | Người trực, đầu mối, diễn tập. Xem [quy trình đề xuất](#quy-trình-sự-cố-đề-xuất) | TT 09 Điều 45–48 · TT 53 Điều 9 |
| 6 | Chưa kiểm thử xâm nhập | Kiểm thử độc lập ứng dụng và phần AI theo OWASP, quét thư viện ở mỗi lần phát hành | TT 09 Điều 42 · TT 53 Điều 6 |
| 7 | Tắt AI cho cả hệ thống, chưa tắt riêng từng cửa hàng | Công tắc theo cửa hàng và theo tính năng | TT 53 Điều 5 |
| 8 | Sao lưu còn chạy bằng tay, chưa có địa điểm thứ hai | Đặt lịch tự động, giữ khóa ở kho khóa của ngân hàng. Mục tiêu đề xuất: mất tối đa 15 phút dữ liệu, chạy lại trong 4 giờ | TT 09 Điều 22, 49–52 · ISO A.8.13 |

Kinh phí cho nhóm việc này đã nằm trong CapEx: 165 triệu đồng an toàn và tuân thủ, 84 triệu đồng nghiệm thu và khôi phục. Chọn cloud nước ngoài thì cần thêm, xem [so sánh nơi triển khai](deployment-capex-opex.md).

**Rủi ro còn lại phải nói thẳng.** Bộ dò tên có thể sót một tên lạ. OCR đám mây gửi ảnh chưa che, nên phải tắt với dữ liệu thật khi chưa có hợp đồng. Chữ ký phiên bị vô hiệu khi khởi động lại nếu không đặt `FINORA_SESSION_SECRET`.

## Quy trình sự cố đề xuất

| Bước | Thời hạn mục tiêu | Việc làm |
|---|---|---|
| Phát hiện | 15 phút | Cảnh báo từ giám sát, hoặc người dùng báo |
| Chặn | 30 phút | Tắt AI, khóa phiên, khóa cửa hàng bị ảnh hưởng. Đối soát chuyển sang quy tắc |
| Báo | Ngay khi xác nhận | Báo chủ dữ liệu và đầu mối an toàn của VPBank để kịp hạn 72 giờ báo cơ quan chuyên trách khi lộ dữ liệu cá nhân |
| Khôi phục | 4 giờ | Trả về bản sao gần nhất, đối chiếu mã bản chốt và nhật ký |
| Rút kinh nghiệm | 5 ngày làm việc | Ghi nguyên nhân, thiệt hại, cách khắc phục. Đánh giá lại mức rủi ro AI |

Thời hạn trong bảng là mục tiêu của đội, trừ mốc 72 giờ.

## Kiểm lại

```bash
node --test tests/frontend/security.test.mjs tests/frontend/escape.test.mjs
python -m pytest -q tests/backend/governance tests/backend/agents tests/backend/api/test_store_access.py
python -m pytest -q tests/database/test_audit_chain.py tests/database/test_backup.py
python -B scripts/check_service_resilience.py
python -B scripts/security_scan.py
```
