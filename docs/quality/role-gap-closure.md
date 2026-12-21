# Finora · Kết quả xử lý các khoảng trống ngày 20/12/2026

Báo cáo này cập nhật [bảng rà soát theo 31 vai](role-feedback.md). Các vai do trợ lý mô phỏng. Dữ liệu thử là dữ liệu mẫu hoặc giả lập, lưu cục bộ. Chưa có giao dịch thật, thư gửi đối tác, thử nghiệm tại SME hay nghiệm thu của ngân hàng.

## Hợp đồng có thể chỉnh sửa theo bố cục gốc

[Ảnh mở hợp đồng](screens/contract-start.png) · [Cuộn qua hai trang](screens/contract-1366.png) · [Sửa Điều 4 và đối chiếu](screens/contract-correct.png) · [Điện thoại 390 px](screens/contract-390.png) · [320 px](screens/contract-320.png)

1. Mở **Nguồn dữ liệu → Hợp đồng** bằng tài khoản kế toán Mai, cửa hàng MCH-011. Thả [PDF mẫu hai trang](../examples/policy/contract-mixed-demo.pdf).
2. Bấm vào tiêu đề, dòng chữ hoặc một ô trong bảng. Bên trái tô đúng vùng gốc. Điện thoại có **Xem bản gốc** và **Phóng to**. Chọn **Vùng cần rà** để tìm nhanh mốc thời gian, số liệu và vùng có gợi ý. Người sửa quyết định có dùng gợi ý hay không.
3. Cuộn liên tục, sửa theo từng vùng và chuyển duyệt cả tài liệu một lần. Nháp tự lưu theo phiên. Có thể so sánh các phiên và tải TXT. Chữ máy đọc, bản sửa, người sửa, phiên dữ liệu và PDF được giữ riêng. Tệp TXT chỉ chứa chữ. Các vùng được giữ trong ứng dụng.
4. Chủ chưa tham gia nhập bản này xác nhận toàn văn hoặc trả lại kèm lý do. Nếu chủ là người tải hoặc đã sửa thì cần một chủ độc lập khác. Khi thử tại cửa hàng chỉ có một chủ, dùng tài khoản kế toán để tải và sửa. Xác nhận bản chép không tự cập nhật biểu phí, hạn hoặc quyền đòi tiền.

[Trình đọc](../../src/backend/policy_catalog/pdf_reader.py) lấy tọa độ ký tự có sẵn hoặc từ OCR, tách các ô cách xa nhau, đưa tọa độ về ảnh gốc sau khi chỉnh nghiêng. [Máy chủ](../../src/backend/policy_agent/transcription.py) giữ cả khoảng cách, thứ tự và tọa độ. Không nhận tọa độ do người sửa gửi. Khi thiếu căn cứ định vị, chữ nằm trong ô riêng kèm cảnh báo. Chưa cam kết dựng lại mọi kiểu bảng, chữ viết tay, con dấu hay phông chữ. Hỗ trợ PDF tối đa 2.000.000 byte, 50 trang, trong đó tối đa 10 trang cần OCR, còn giới hạn tổng điểm ảnh và thời gian xử lý.

[Kiểm tra trên Edge](../../tests/frontend/contract-transcript-browser.py) cho 21 vùng ở trang chữ và 19 vùng ở trang quét. Sửa ở cả hai trang, hoàn tác, lưu một lần, đọc lại bằng tài khoản chủ và so toàn văn với TXT. Thử thêm một bảng có hai ô cùng 4.000. Sau khi sửa ô thứ hai thành 14.000 và mở lại, ô thứ nhất vẫn là 4.000. [Thử bảng cắt lề và xoay bốn hướng](../../tests/backend/policy_catalog/test_pdf_layout.py) đối chiếu tọa độ với điểm ảnh. [Thử quyền và phiên](../../tests/backend/api/test_policy_originals.py) kiểm mất tệp, nhầm cửa hàng, ghi đè phiên cũ, trả lại, sửa lần nữa và đổi nguồn dữ liệu.

### Mức đúng đã đo

[Phép thử](../../scripts/check_printed_ocr.py) dùng hai hợp đồng đánh máy giả lập, sáu biến thể mỗi hợp đồng, tám giá trị tham chiếu mỗi ảnh. Ảnh được đóng lại vào PDF. Đếm giá trị xuất hiện nguyên văn sau chuẩn hóa Unicode, chữ hoa và khoảng trắng. Cách đo này chưa xác minh mọi chữ hay mối quan hệ giữa các cột.

| Bộ đọc | Máy đọc đúng | Nếu nhận toàn bộ gợi ý dấu | Ảnh đúng đủ 8 mục sau gợi ý |
|---|---:|---:|---:|
| Tesseract tiếng Việt Fast đang dùng | 81/96 | 91/96 | 9/12 |
| Tesseract tiếng Việt Best thử riêng | 76/96 | 85/96 | 7/12 |

Cấu hình đang dùng trả tọa độ cho 192/192 vùng nhận diện. **Định vị được không đảm bảo chữ đúng.** Với Fast, chưa có ảnh nào đạt cả tám mục khi chưa sửa. Ngay cả khi chấp nhận mọi gợi ý vẫn còn lỗi ở ngày, sự kiện tính hạn và mốc bàn giao trên ba ảnh nhỏ hoặc nghiêng. Chưa có phép đo trên hợp đồng thật hay ảnh điện thoại thật. Cần so trực tiếp với bản có hiệu lực, kể cả khi điểm tin cậy cao.

Lượt thử riêng với [hai bộ đọc cục bộ](second-reader.md) trên [trang quét mẫu](../examples/policy/contract-mixed-demo.pdf) có 12/19 vùng trùng cách đọc, 7/19 vùng khác nhau. [Xem vùng cần rà](screens/contract-difference.png). Trùng chữ chưa đảm bảo đọc đúng. Người lập và người duyệt độc lập phải kiểm lại vùng ảnh hưởng đến tiền hoặc thời gian. Sửa mã OCR phải có lý do và giữ đúng cửa hàng, đối tác. Phiên sửa mới làm mất hiệu lực của các xác nhận cũ.

UIT `gemma-4-26b` là lượt đọc phụ tùy chọn. Thử với chữ và ảnh giả lập đều nhận HTTP 302 chuyển sang máy chủ khác. Đã dừng trước khi chuyển tiếp. Chưa xác minh được kết quả từ Gemma. Mặc định tắt gửi ảnh ra ngoài. Các số đo trên đều dùng OCR cục bộ. Các Agent Finora tiếp tục dùng Terra 6.1.

## Chín tình huống cần xử lý

| Vai | Kết quả và giới hạn |
|---|---|
| Kế toán mới · U03, B03 | [Từ phản hồi B06-102](accounting-review.md) mở đúng dòng STL-80025-002 và khoản TOP-1 20.000 đ. Khoản TOP-2 7.000 đ đến sau không được ghép ngược. Chưa đo số câu hỏi lặp từ kế toán thật. |
| Kế toán lâu năm · U01 | [Nhập lại cùng mã giao dịch và cùng số tiền khác mã](accounting-review.md). Trường hợp đầu dừng để xác minh, trường hợp sau giữ hai lần thu để tính phần thừa. Biên nhận thiếu mã liên kết bị chặn. |
| Chủ cửa hàng · B02 | [Giao việc và đặt hạn ngay trên khuyến nghị](owner-review.md). Người nhận xem trong Theo dõi. Sau khi chủ xác nhận thử nghiệm, nguồn nhập mới kích hoạt cập nhật kết quả. Hai cặp bật và tắt AI giữ cùng thứ tự việc. |
| Chủ chuỗi · U02, P04 | [Ba kịch bản đồng thời](owner-review.md) đổi phí, nhận hoàn và ký bước hai. Tối đa một chữ ký, hoàn 300.000 đ một lần, còn 631.000 đ. Khi có thông báo chờ hoàn phần còn lại, mức được đề nghị thêm bằng 0 đ. Hai phiên HTTP trên cùng máy, biểu phí giả lập. |
| Đối tác nhận hồ sơ · U05, T04 | [ZIP tranh chấp phí M02](policy-review.md) nêu 11.200 − 7.200 = 4.000 đ, tách 15.000 đ phạt. Hai trợ lý đọc được mã và số cần tra soát. Lịch sử mở đúng phiên phụ lục và ghi nhớ. Chưa gửi đối tác thật. |
| Chuyên gia BI · J04 | [Chọn BNK-000518 cùng ORD-00655](owner-review.md) giữ một tổng 131.100 đ. Đổi kỳ bỏ lựa chọn cũ. Nếu thiếu liên kết chắc chắn, không cộng chi tiết. |
| Giám khảo nghiệp vụ · J02 | [Hai hồ sơ cùng lô STL-00295](owner-review.md) tạo một sự cố trong cùng nhóm lỗi và trách nhiệm. Thêm lô STL-00877 thành hai sự cố, ba hồ sơ, 70.000 đ. Thiếu mã lô thì chưa thể đảm bảo gộp. |
| Kỹ sư nền tảng · T01, T05, T06 | [Đo tải và ngắt API cùng DB](../../scripts/check_service_resilience.py) với sáu luồng trong 120 giây trên hai cửa hàng. Xem phạm vi phép đo bên dưới. |
| Giám khảo AI · J03, T03, P01, P02 | [Hai phiếu ẩn nguồn](reader-trial/README.md) cho cùng 6/6 lượt đúng ở mỗi chế độ. [Thử nghiệm bổ sung có bấm giờ](ai-time-study.md) với bốn tác nhân cho 24/24 lượt đúng. Khi gợi ý có sẵn, thời gian giảm 28,3% so với tự đọc chứng từ. So với giải thích bằng luật, mức giảm 14,6% phụ thuộc vào một ca. Chờ tạo mới làm tổng thời gian tăng. Chưa đo với kế toán thật. |

## B02 · Mức phí VPBank có thể dùng để đối chiếu

[Biểu phí nhận thẻ của VPBank](https://www.vpbank.com.vn/-/media/vpbank-latest/tai-lieu-bieu-mau/bieu-mau/sme/bieu-phi-cac-dich-vu-chap-nhan-thanh-toan-the.pdf) và [thông báo về phạm vi áp dụng](https://www.vpbank.com.vn/en/tin-tuc/tin-vpbank/2024/thong-bao-thay-doi-bieu-phi-cac-dich-vu-thanh-toan-chap-nhan-the-danh-cho-khach-hang-vpbank) nêu mốc 01/08/2024 cho đơn vị triển khai mới. Các mức dưới đây chưa gồm VAT. Cần kiểm tra văn bản hiện hành, điều kiện miễn giảm và báo giá riêng trước khi tính lợi ích.

| Loại thẻ trong Việt Nam | Tại quầy | Trực tuyến |
|---|---:|---:|
| Ghi nợ nội địa NAPAS | 0,7% | 0,7% |
| Quốc tế | 1,2–2,2% | 1,4–1,6% |

Giao diện hiển thị thêm phí thuê thiết bị hoặc phí xử lý theo kênh. [Chương trình QR Payment 2026](https://www.vpbank.com.vn/uu-dai/sme/mot-ma-qr-quan-ly-da-phuong-thuc-thanh-toan) có điều kiện đăng ký riêng. Finora chưa áp phí 0 cho VietQR chuyển khoản, không áp giá thẻ cho COD hoặc giao dịch sàn giữ hộ tiền. Chưa có báo giá cá nhân hóa hoặc cam kết thời gian tiền về. [Kiểm thử phạm vi](../../tests/backend/prevention/test_vpbank_public_terms.py).

## Kiểm tra bổ sung

- **C01.** [12 bộ tên cột mới](../../tests/backend/api/test_reviewed_headers.py) ghép đúng 36/36 bằng quy tắc. Chặn cột trùng nghĩa. Bộ mới dùng để kiểm hồi quy, không thay số đo 0/12 bảng đủ điều kiện gọi AI của lần thử cũ.
- **T01, T05, T06.** Mô phỏng hai nhà cung cấp chậm 8 giây rồi lỗi. API sẵn sàng sau 14,22 giây. Có 2.706 lượt đọc thành công gồm 2.480 lượt tiến độ và 226 lượt không gian làm việc, p95 gộp 221 ms. MCH-011 có 1.352 lượt, MCH-018 có 1.354 lượt. Ngắt cả hai tiến trình tạm rồi khởi động lại trong điều kiện tắt AI, khôi phục đúng phiên và hết việc chờ sau 6,14 giây. [Phép thử biên nhận riêng](../../tests/backend/api/test_receipt_recovery.py) kiểm phát lại. Chưa thử mất điện thật, nhiều máy chủ hay gián đoạn kéo dài hàng giờ.
- **T02, T04, DOC06.** [Căn cứ nhiều nguyên nhân, thư và bộ kiểm G07](policy-review.md) phân biệt số thu hộ và số chuyển về, chặn đòi trước hạn. Có thêm ba nguồn chính thức J&T và Shopee để tham khảo. Chưa có căn cứ loại thẻ thì cần xác minh.
- **DOC04, DOC05.** [Ma trận bàn giao hai phiên](accounting-review.md) đối chiếu hai cặp người ký và nhật ký từng bản, gồm lỗi quyền, sai phiên và thử lại. [Danh mục HTTP](../submission/api-spec.md) mô tả thêm thao tác giao việc và hợp đồng. Chưa kiểm độc lập mọi tổ hợp của từng API.
- **DOC01, DOC02.** [Đối chiếu slide và BRD](owner-review.md) lấy số liệu biểu đồ trang 2 từ BRD và kiểm màn hình hai độ phân giải. Ca giảm 19% thời gian, dùng lại 60%, độ đúng không đổi vẫn chưa đạt. Cần thử đọc cuối phòng thật.

**Phần còn phụ thuộc người hoặc môi trường bên ngoài.** B01, B04, U04, P02, P03, DOC03 còn cần người thật nhận ca trong năm phút, chủ tự chốt ngày trên điện thoại, kiểm danh tính người ký, thử nghiệm SME và duyệt giả định đầu tư. J05, DOC07, DOC08 cần thử tải bằng quyền giám khảo trên máy sạch và kiểm đường dẫn trong form. [Kịch bản và cách đối chiếu bản quay](../submission/video/script.md) tách riêng bằng chứng chạy ứng dụng và số đo. Chưa triển khai hay gửi hồ sơ.

## Chạy lại

Lượt kiểm ngày 20/12 có 1.223 bài Python ở backend và cơ sở dữ liệu. 1.221 bài đạt khi chia năm nhóm. Hai bài cần bật mô hình được chạy riêng và đều đạt. Phía web đạt 129 bài Node và sáu bài kiểm bản trình bày. Các lượt thử trình duyệt, đo tải, nhận dạng chữ và đọc ẩn nguồn được ghi riêng theo phạm vi ở trên.

```powershell
$env:PYTHONPATH = 'src'
python -B -m pytest -q
node --test tests/frontend/run.mjs
python -B tests/frontend/contract-transcript-browser.py
python -B scripts/check_service_resilience.py --seconds 120 --clients 6
python -B scripts/check_printed_ocr.py ../hack4biz-reviews/Finora-Printed-OCR-20261220/probe.py
```

Cần cài bộ đọc tiếng Việt theo [README](../../README.md), Playwright và Edge để chạy luồng trình duyệt. Phép thử ảnh dùng tệp mẫu độc lập ở thư mục rà soát bên cạnh dự án. Hướng dẫn phát phiếu, chấm và cách đọc số liệu nằm trong [bộ thử quyết định](reader-trial/README.md).
