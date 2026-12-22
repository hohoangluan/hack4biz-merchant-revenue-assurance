# Kịch bản phim demo

Thời lượng 04:14. Phim quay ứng dụng thật trên dữ liệu mô phỏng, chốt 02/12/2026. Bốn tình huống và hai cửa hàng dùng dữ liệu của Ban tổ chức. Ca khó dùng dữ liệu đội tự viết. Có lời đọc tiếng Việt và [phụ đề](finora-demo.srt).

- **AI thật.** 11/11 câu trả lời của hai Agent trong phim do mô hình tạo, trước khi quay hoặc giữa hai cảnh, trong đó 0 lần phải hỏi lại vì mô hình trả lời chậm hoặc câu trả lời không qua kiểm soát. Phần chờ được cắt, nên phim không cho biết tốc độ của AI. Ở ORD-00373, ORD-00655, màn hình hiện câu theo quy tắc ở phần lời AI bị bộ kiểm chặn hoặc thuộc nhóm nhạy cảm như tiền phạt, và ghi rõ điều đó.
- **Mô phỏng.** Bàn giao và biên nhận là mẫu. Không có tiền nào được chuyển.
- **Đối chiếu mã nguồn.** Phim quay từ cây `src/` có mã `54dc8d5c84`, hiện ở cảnh đầu. So với mười ký tự đầu của `git rev-parse HEAD:src` tại commit nộp.
- **Tự chạy lại.** Bốn tình huống, hai cửa hàng và ca khó ở [README](../../../README.md#testing). Cách đo 14/15 và 12/12 ở [datasets/hard-cases](../../../datasets/hard-cases/README.md).
- **Quay lại phim.** `python -B scripts/record_demo.py`

| Từ | Cảnh | Chữ trên hình | Lời đọc |
|---|---|---|---|
| 00:00 | Finora | Trợ lý đối soát doanh thu cho cửa hàng đa kênh | Tiền chưa về chưa chắc đã mất. Sao kê khớp cũng chưa chắc đã xong. Finora chỉ ra ai còn nợ ai, bao nhiêu, và chứng từ nào chứng minh. |
| 00:10 | MCH-018 · Kế toán Mai | Tiền của khách trước, rồi đến hạn, rồi đến số tiền | Đây là Mai, kế toán cửa hàng Organic Góc Bếp. Finora đã đối chiếu đơn hàng, thanh toán, quyết toán, sao kê và sổ sách, rồi xếp sẵn những việc cần làm trước. |
| 00:21 | Tiền có rủi ro | ORD-00047 · 436.000 − 17.540 = 418.460 đ · Hết ân hạn 15/09 | Tình huống một. J&T đã thu hộ 436.000 đồng. Trừ phí, cửa hàng phải nhận 418.460 đồng. Hạn trả là mười bốn tháng chín, đến nay tiền vẫn chưa về. |
| 00:35 | Tiền có rủi ro | Quy tắc tính tiền · AI đọc chứng từ và viết đề nghị | Số tiền và hạn do quy tắc tính. AI đọc chứng từ, nêu giả thuyết và soạn đề nghị. Một mô hình thứ hai kiểm lại lời văn trước khi cho ký. |
| 00:46 | Tiền có rủi ro | Con người xác nhận nguyên nhân, sau đó mới được ký | Mai xem chứng từ, xác nhận nguyên nhân rồi mới ký được. Dưới một triệu đồng và không sửa sổ thì một chữ ký là đủ. Bước gửi đi trong phim là mô phỏng. |
| 00:57 | Chưa mất, không đòi | ORD-02186 · 120.990 đ đang về · Kiểm lại 04/12 | Đơn này cũng chưa có tiền, nhưng không được đòi. Khách đặt tối thứ bảy nên tính từ thứ hai. Cộng bảy ngày làm việc và một ngày ân hạn, Finora hẹn kiểm lại ngày bốn tháng mười hai. |
| 01:09 | Tiền của khách | ORD-00373 · Thu hai lần cách nhau 3 phút · Phải hoàn 931.000 đ | Sang cửa hàng Denim Dust. Sao kê khớp từng đồng, nhưng khách đã bị thu hai lần cách nhau ba phút. Cửa hàng phải hoàn đủ 931.000 đồng, không trừ phí. |
| 01:20 | Tiền của khách | Kiểm lệnh hoàn đang chờ · Mai ký bước 1 | Trước khi ký, Mai phải kiểm xem cổng thanh toán có lệnh hoàn nào đang chờ không. Hoàn tiền có sửa sổ, nên cần thêm người thứ hai dù số tiền dưới một triệu. |
| 01:30 | Tiền của khách | Lê Hà, chủ doanh nghiệp, duyệt bước 2 · Tiền không tự chuyển | Lê Hà, chủ doanh nghiệp, xem lại chứng từ và chữ ký của Mai rồi mới duyệt. Finora ghi biên nhận bàn giao, không tự chuyển tiền. |
| 01:40 | Đội tự chọn | ORD-00655 · Bị trừ 15.000 đ · Yêu cầu trả 0 đ, chỉ xin căn cứ | Đơn Shopee này bị trừ 15.000 đồng vì giao trễ, trong khi khách nhận sớm hai mươi phút. Nhưng còn thiếu giờ bàn giao cho hãng, nên Finora chỉ xin căn cứ, chưa đòi tiền. |
| 01:51 | Vì sao cần AI | Quy tắc để ngỏ khi số tiền chưa đủ kết luận | Giờ là phần quy tắc không giải được. Khách chuyển 675.000 đồng, đúng bằng một đơn khác. Nhưng khách ghi thanh toán hai đơn. Ghép theo số tiền là ghép nhầm, nên quy tắc để ngỏ. |
| 02:04 | Vì sao cần AI | ORD-70003 · AI đọc lời khách ghi, đề xuất ghép hai đơn, dẫn nguyên văn | Agent Điều tra đọc lời khách ghi, tìm ra hai đơn có đuôi 07 và 09, cộng lại bằng nhau từng đồng, rồi dẫn chứng từ. Đây vẫn là đề xuất, chờ Mai xác nhận. |
| 02:15 | Dạy AI một lần | ORD-70092 · Khách ghi “goi vang” · AI để ngỏ, không đoán | Có cách ghi chỉ cửa hàng mới hiểu. Khách ghi gói vàng, trong khi có hai đơn cùng 260.000 đồng. AI không đoán, nó để ngỏ và nói còn thiếu gì. |
| 02:27 | Dạy AI một lần | Kế toán giải thích bằng lời của mình | Mai chỉ ra khoản tiền, rồi giải thích bằng lời của mình: gói vàng là giao nhanh trong ngày, gói xanh là giao thường. |
| 02:34 | Dạy AI một lần | Viết lại · Thử lại trên đơn đã giải · Người có tên xác nhận | Finora viết lại thành một ghi nhớ chung, rồi thử lại trên chính đơn này. Ra đúng kết quả của Mai thì mới cho lưu, và Mai xác nhận thì mới được dùng. |
| 02:44 | Đơn sau AI tự giải | ORD-70094 · Nhớ điều Mai dạy · Vẫn chờ Mai xác nhận | Đơn sau, khách lại ghi gói vàng, và lại có hai đơn cùng 300.000 đồng. Lần này AI nhận ra đơn giao nhanh, dẫn chứng từ của chính đơn này, và chờ Mai xác nhận. |
| 02:55 | Đo giá trị của AI | 14/15 ca khó · 12/12 đơn sau khi được dạy · 8/8 ca thiếu căn cứ để ngỏ | Đo với AI thật trên ca mô phỏng đội tự viết. Mười lăm ca khó, quy tắc không giải được ca nào, AI giải mười bốn. Được dạy một đơn, AI giải đúng cả mười hai đơn sau. Thiếu căn cứ thì AI để ngỏ. |
| 03:10 | MCH-011 · Chủ doanh nghiệp | 28 ngày · Đã về 16.239.675 đ · Phải hoàn khách 1.854.000 đ | Chủ doanh nghiệp có màn riêng. Trong hai mươi tám ngày, Denim Dust đã nhận 16.239.675 đồng. Tiền phải hoàn khách được tách ra, không tính là tiền dùng được. |
| 03:23 | MCH-011 · Kênh bán | Giữ kênh · Hỏi J&T khoản COD thiếu 1.723.585 đ · Sửa phí MoMo ghi sai | Khuyến nghị kênh do quy tắc tính, không gọi AI. Với Denim Dust: giữ kênh, hỏi J&T khoản thu hộ 1.723.585 đồng đã quá hạn, và sửa biểu phí MoMo ghi sai ở hai trong bảy đơn. |
| 03:37 | MCH-018 · Kênh bán | OnePay bỏ sót phí giao hàng ở 2/8 đơn · Thiếu 70.000 đ | Với Góc Bếp, OnePay bỏ sót phí giao hàng ở hai trong tám đơn. Lỗi nhỏ, nhưng lặp lại. Chủ được đề nghị sửa quy trình đối soát trước khi nghĩ đến đổi nhà cung cấp. |
| 03:48 | MCH-018 · So với VPBank | VPBank EcomPay · Nêu mức cần vượt, không đoán phí | VPBank EcomPay được đặt cạnh để so. Khi chưa có báo giá, Finora nêu mức phí cần vượt và câu cần hỏi, không tự nói bên nào rẻ hơn. |
| 03:59 | Quyền dữ liệu | Mỗi mục đích cần một lần đồng ý riêng, thu hồi được | Doanh thu đã xác minh chỉ được dùng cho mục đích chủ cửa hàng đồng ý. Không đồng ý thì vẫn đối soát bình thường. |
| 04:05 | Finora | README → Testing để tự chạy lại từng ca | Quy tắc tính tiền, AI đọc và giải thích, con người quyết định. Mọi ca trong phim đều có bước thử lại trong README. |
