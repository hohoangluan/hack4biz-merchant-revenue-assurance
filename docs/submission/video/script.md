# Kịch bản phim demo

Thời lượng 04:18. Phim quay ứng dụng thật trên dữ liệu mô phỏng, chốt 02/12/2026. Bốn tình huống và hai cửa hàng dùng dữ liệu của Ban tổ chức. Hai sự cố ở phần Investigation Agent dựng lại từ nguồn đã công bố, ca dạy AI do đội viết. Có lời đọc tiếng Việt bằng giọng tổng hợp và [phụ đề](finora-demo.srt).

- **AI thật.** 14/14 câu trả lời của hai Agent trong phim do mô hình tạo, trước khi quay hoặc giữa hai cảnh, trong đó 0 lần phải hỏi lại vì mô hình trả lời chậm hoặc câu trả lời không qua kiểm soát. Phần chờ được cắt, nên phim không cho biết tốc độ của AI. Ở ORD-00655, màn hình hiện câu theo quy tắc ở phần lời AI bị bộ kiểm chặn hoặc thuộc nhóm nhạy cảm như tiền phạt, và ghi rõ điều đó.
- **Mô phỏng.** Bàn giao và biên nhận là mẫu. Không có tiền nào được chuyển.
- **Đối chiếu mã nguồn.** Phim quay từ commit `698df7679d`, cây `src/` có mã `6209154088`, cả hai hiện ở cảnh đầu. Commit nộp chỉ thêm tài liệu và phim: mười ký tự đầu của `git rev-parse HEAD:src` phải giống mã trên.
- **Tự chạy lại.** Bốn tình huống, hai cửa hàng và sáu sự cố ở [README](../../../README.md#testing). Nguồn, đáp án và kết quả của sự cố ở [datasets/incident-cases](../../../datasets/incident-cases/README.md), cách đo phần học ở [datasets/hard-cases](../../../datasets/hard-cases/README.md).
- **Quay lại phim.** `python -B scripts/record_demo.py`

| Từ | Cảnh | Chữ trên hình | Lời đọc |
|---|---|---|---|
| 00:00 | Finora | Trợ lý đối soát doanh thu cho cửa hàng đa kênh | Tiền chưa về chưa chắc đã mất. Sao kê khớp cũng chưa chắc đã xong. Finora chỉ ra ai còn nợ ai, bao nhiêu, và chứng từ nào chứng minh. |
| 00:09 | MCH-018 · Kế toán Mai | Tiền của khách trước, rồi đến hạn, rồi đến số tiền | Đây là Mai, kế toán cửa hàng Organic Góc Bếp. Finora đã đối chiếu mọi nguồn và xếp sẵn việc cần làm trước. |
| 00:17 | Kịch bản 1 | ORD-00047 · J&T thu hộ 436.000 đ · Quá hạn chưa chuyển | Tình huống một. J&T đã thu của khách 436.000 đồng, nhưng quá hạn mà cửa hàng chưa nhận được tiền. |
| 00:24 | Tiền có rủi ro | 436.000 − 17.540 = 418.460 đ · Quy tắc tính tiền, AI đọc chứng từ | Trừ phí, cửa hàng phải nhận 418.460 đồng. Quy tắc tính số tiền và hạn. AI đọc chứng từ, soạn đề nghị, và một mô hình khác kiểm lại lời văn. |
| 00:35 | Tiền có rủi ro | Con người xác nhận nguyên nhân, sau đó mới được ký | Mai xác nhận nguyên nhân rồi mới ký. Dưới một triệu đồng và không sửa sổ thì một chữ ký là đủ. Bước gửi đi trong phim là mô phỏng. |
| 00:44 | Kịch bản 2 | ORD-02186 · 120.990 đ đang về · Không có lỗi | Tình huống hai. Đơn này cũng chưa có tiền, nhưng tiền vẫn trong hạn. Không được đòi. |
| 00:49 | Chưa mất, đừng đòi | ORD-02186 · Kiểm lại 04/12 | Khách đặt tối thứ bảy nên tính từ thứ hai. Cộng bảy ngày làm việc và một ngày ân hạn, Finora hẹn kiểm lại ngày bốn tháng mười hai. |
| 00:57 | Kịch bản 3 | ORD-00373 · Thu hai lần cách nhau 3 phút | Tình huống ba, cửa hàng Denim Dust. Sao kê khớp từng đồng, nhưng khách đã bị thu hai lần cách nhau ba phút. |
| 01:04 | Tiền của khách | Phải hoàn 931.000 đ, không trừ phí | Finora thấy hai giao dịch cho cùng một đơn. Cửa hàng phải hoàn đủ 931.000 đồng, không trừ phí. |
| 01:11 | Tiền của khách | Kiểm lệnh hoàn đang chờ · Mai ký bước 1 | Trước khi ký, Mai kiểm xem có lệnh hoàn nào đang chờ không. Hoàn tiền phải sửa sổ, nên cần người thứ hai. |
| 01:18 | Tiền của khách | Lê Hà, chủ doanh nghiệp, duyệt bước 2 · Tiền không tự chuyển | Lê Hà, chủ doanh nghiệp, xem lại chứng từ rồi mới duyệt. Finora ghi biên nhận, không tự chuyển tiền. Hồ sơ còn mở đến khi có chứng từ hoàn. |
| 01:28 | Kịch bản 4 | ORD-00655 · Bị trừ 15.000 đ vì giao trễ | Tình huống bốn. Shopee trừ 15.000 đồng vì giao trễ, trong khi khách nhận hàng sớm hai mươi phút. |
| 01:34 | Đội tự chọn | ORD-00655 · Yêu cầu trả 0 đ, chỉ xin căn cứ | Còn thiếu giờ bàn giao cho hãng, nên Finora chỉ xin căn cứ, chưa đòi tiền. |
| 01:39 | Điểm khác biệt | Investigation Agent điều tra khoản tiền mà đối soát thường không giải được | Và đây là điểm khác biệt của Finora: Investigation Agent. Nó điều tra những khoản tiền mà đối soát thông thường không giải được. |
| 01:47 | Điểm khác biệt · Bốn bước | Thử trên bản sao, hỏi thêm, nhớ lời Mai, kiểm hai lớp | Mỗi cách ghép là một giả thuyết, được đối soát lại trên bản sao. Chưa rõ thì Agent tìm thêm chứng từ. Điều Mai dạy thì nhớ. Kết quả qua hai lớp kiểm rồi mới đến Mai. |
| 01:58 | Kịch bản · Sự cố 1 | Hai đơn 1.650.000 đ · Tiền về 1.020.960 đ · Dữ liệu mô phỏng | Sự cố có thật, từ một kế toán trên diễn đàn QuickBooks. Tiền thẻ về nhỏ hơn mọi đơn bán, nên không khớp được đơn nào. |
| 02:07 | Điểm khác biệt · Thiếu thì để ngỏ | Còn thiếu đúng 600.000 đ · Xin OnePay bảng kê của khoản này | Khi thiếu chứng từ, Agent không ghép bừa. Finora chỉ ra còn thiếu đúng 600.000 đồng, và cần xin OnePay bảng kê nào. |
| 02:15 | Điểm khác biệt · Thêm chứng từ thì giải | Cùng số tiền · Trả cho đơn 4101, trừ hoàn tiền của đơn 4103 | Cùng số tiền đó, thêm chứng từ hoàn 600.000 đồng của một khách khác. Agent giải được: trả cho một đơn, trừ tiền hoàn của đơn kia, có trích nguyên văn. |
| 02:25 | Kịch bản · Sự cố 2 | Hai đơn bằng tiền · Một khoản 383.000 đ chuyển bù · Dữ liệu mô phỏng | Sự cố thứ hai, theo báo Thanh Niên: khách đã trả tiền mặt, nhưng hệ thống vẫn ghi chưa giao. Hãng chuyển bù một khoản, mà hai đơn lại bằng tiền nhau. |
| 02:34 | Điểm khác biệt · Thử từng giả thuyết | 2 cách ghép, đối soát lại cả cửa hàng, cả 2 cùng khép sổ | Finora đặt từng cách ghép vào một bản sao, rồi đối soát lại cả cửa hàng. Cả hai cách đều khép sổ, nên Agent để ngỏ. |
| 02:42 | Điểm khác biệt · Đọc lời ghi | Phiếu ghi lời khách và trả lời của hãng · Chờ Mai xác nhận | Có thêm phiếu ghi lời khách và trả lời của hãng, Agent chỉ ra đúng đơn. Mai xem câu trích rồi mới xác nhận. |
| 02:49 | Kịch bản · Học từ Mai | Khách ghi “tien hop qua” · Đơn chỉ ghi gói GB01, GB02 | Còn đây là thói quen riêng của một cửa hàng. Khách ghi hộp quà, còn đơn chỉ ghi mã gói. Chỉ người trong shop mới hiểu. |
| 02:57 | Điểm khác biệt · Học nhanh | Mai giải thích một lần, bằng lời của mình | Agent để ngỏ. Mai giải thích đúng một lần: hộp quà là gói GB02, còn GB01 là túi vải. |
| 03:05 | Điểm khác biệt · Thử lại rồi mới nhớ | Giấu đáp án · Giải lại đúng đơn đó · Ra cùng kết quả | Agent viết lại thành ghi nhớ, rồi giải lại đơn này khi không thấy đáp án. Ra cùng kết quả, và Mai xác nhận, mới được nhớ. |
| 03:13 | Điểm khác biệt · Hợp từng cửa hàng | ORD-70111 · Dùng điều Mai đã xác nhận · Vẫn chờ Mai duyệt | Ba tuần sau, khách lại ghi hộp quà. Lần này Agent tự chỉ ra đúng đơn. |
| 03:18 | Điểm khác biệt | Ghép sai: 0 · Bộ này dùng để hoàn thiện Finora, chưa phải phép thử mù | Nhóm dựng lại sáu sự cố đã công bố, mỗi sự cố hai lần. Thiếu chứng từ, Agent để ngỏ đúng 6 trên sáu. Đủ chứng từ, kết luận đúng 6 trên sáu. 5 lượt chạy đều như nhau, không ghép sai lần nào. |
| 03:32 | MCH-011 · Chủ doanh nghiệp | 28 ngày · Đã về 16.239.675 đ · Phải hoàn khách 1.854.000 đ | Chủ doanh nghiệp có màn riêng. Tiền đã về và tiền phải hoàn khách được tách rõ, không tính lẫn vào nhau. |
| 03:40 | MCH-011 · Kênh bán | Giữ kênh · Hỏi J&T 1.723.585 đ quá hạn · Mức EcomPay cần vượt: 86.085 đ trên 5.739.000 đ qua MoMo | Khuyến nghị kênh do quy tắc tính. Denim Dust nên giữ kênh, và hỏi J&T khoản 1.723.585 đồng quá hạn. |
| 03:50 | MCH-018 · Kênh bán | OnePay bỏ sót phí giao hàng ở 2/8 đơn · Thiếu 70.000 đ | Với Góc Bếp, OnePay bỏ sót phí giao hàng ở hai trong tám đơn. Nên sửa quy trình đối soát trước khi nghĩ đến đổi nhà cung cấp. |
| 03:58 | MCH-018 · So với VPBank | Mức EcomPay cần vượt: 44.717 đ trên 2.152.000 đ thẻ OnePay · Chưa có báo giá | VPBank EcomPay được đặt cạnh để so. Chưa có báo giá thì Finora nêu mức phí cần vượt, không tự nói bên nào rẻ hơn. |
| 04:06 | Quyền dữ liệu | Mỗi mục đích cần một lần đồng ý riêng, thu hồi được | Doanh thu đã xác minh chỉ được dùng khi chủ cửa hàng đồng ý. |
| 04:10 | Finora | README → Testing để tự chạy lại từng ca | Finora không đoán. Thiếu chứng từ thì chỉ đúng bên cần hỏi. Mai chỉ một lần thì nhớ. Và người quyết định vẫn là Mai. |
