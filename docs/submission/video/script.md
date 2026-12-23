# Kịch bản phim demo

Thời lượng 04:37. Phim quay ứng dụng thật trên dữ liệu mô phỏng, chốt 02/12/2026. Bốn tình huống và hai cửa hàng dùng dữ liệu của Ban tổ chức. Ba ca mơ hồ đầu dựng lại từ tình huống có nguồn, ca dạy AI do đội viết. Có lời đọc tiếng Việt bằng giọng tổng hợp và [phụ đề](finora-demo.srt).

- **AI thật.** 13/13 câu trả lời của hai Agent trong phim do mô hình tạo, trước khi quay hoặc giữa hai cảnh, trong đó 0 lần phải hỏi lại vì mô hình trả lời chậm hoặc câu trả lời không qua kiểm soát. Phần chờ được cắt, nên phim không cho biết tốc độ của AI. Ở ORD-00655, màn hình hiện câu theo quy tắc ở phần lời AI bị bộ kiểm chặn hoặc thuộc nhóm nhạy cảm như tiền phạt, và ghi rõ điều đó.
- **Mô phỏng.** Bàn giao và biên nhận là mẫu. Không có tiền nào được chuyển.
- **Đối chiếu mã nguồn.** Phim quay từ commit `a869ba8938`, cây `src/` có mã `c24c989695`, cả hai hiện ở cảnh đầu. Commit nộp chỉ thêm tài liệu và phim: mười ký tự đầu của `git rev-parse HEAD:src` phải giống mã trên.
- **Tự chạy lại.** Bốn tình huống, hai cửa hàng và ca khó ở [README](../../../README.md#testing). Nguồn của ca mơ hồ ở [datasets/sourced-cases](../../../datasets/sourced-cases/README.md) và [datasets/counter-cases](../../../datasets/counter-cases/README.md), cách đo phần học ở [datasets/hard-cases](../../../datasets/hard-cases/README.md).
- **Quay lại phim.** `python -B scripts/record_demo.py`

| Từ | Cảnh | Chữ trên hình | Lời đọc |
|---|---|---|---|
| 00:00 | Finora | Trợ lý đối soát doanh thu cho cửa hàng đa kênh | Tiền chưa về chưa chắc đã mất. Sao kê khớp cũng chưa chắc đã xong. Finora chỉ ra ai còn nợ ai, bao nhiêu, và chứng từ nào chứng minh. |
| 00:09 | MCH-018 · Kế toán Mai | Tiền của khách trước, rồi đến hạn, rồi đến số tiền | Đây là Mai, kế toán cửa hàng Organic Góc Bếp. Finora đã đối chiếu đơn hàng, thanh toán, quyết toán, sao kê và sổ sách, rồi xếp sẵn những việc cần làm trước. |
| 00:20 | Tiền có rủi ro | ORD-00047 · 436.000 − 17.540 = 418.460 đ · Hết ân hạn 15/09 | Tình huống một. J&T đã thu hộ 436.000 đồng. Trừ phí, cửa hàng phải nhận 418.460 đồng. Hạn trả là mười bốn tháng chín, đến nay tiền vẫn chưa về. |
| 00:32 | Tiền có rủi ro | Quy tắc tính tiền · AI đọc chứng từ và viết đề nghị | Số tiền và hạn do quy tắc tính. AI đọc chứng từ, nêu giả thuyết và soạn đề nghị. Một mô hình thứ hai kiểm lại lời văn trước khi cho ký. |
| 00:41 | Tiền có rủi ro | Con người xác nhận nguyên nhân, sau đó mới được ký | Mai xem chứng từ, xác nhận nguyên nhân rồi mới ký được. Dưới một triệu đồng và không sửa sổ thì một chữ ký là đủ. Bước gửi đi trong phim là mô phỏng. |
| 00:51 | Chưa mất, không đòi | ORD-02186 · 120.990 đ đang về · Kiểm lại 04/12 | Đơn này cũng chưa có tiền, nhưng không được đòi. Khách đặt tối thứ bảy nên tính từ thứ hai. Cộng bảy ngày làm việc và một ngày ân hạn, Finora hẹn kiểm lại ngày bốn tháng mười hai. |
| 01:02 | Tiền của khách | ORD-00373 · Thu hai lần cách nhau 3 phút · Phải hoàn 931.000 đ | Sang cửa hàng Denim Dust. Sao kê khớp từng đồng, nhưng khách đã bị thu hai lần cách nhau ba phút. Cửa hàng phải hoàn đủ 931.000 đồng, không trừ phí. |
| 01:13 | Tiền của khách | Kiểm lệnh hoàn đang chờ · Mai ký bước 1 | Trước khi ký, Mai phải kiểm xem cổng thanh toán có lệnh hoàn nào đang chờ không. Hoàn tiền có sửa sổ, nên cần thêm người thứ hai dù số tiền dưới một triệu. |
| 01:23 | Tiền của khách | Lê Hà, chủ doanh nghiệp, duyệt bước 2 · Tiền không tự chuyển | Lê Hà, chủ doanh nghiệp, xem lại chứng từ và chữ ký của Mai rồi mới duyệt. Finora ghi biên nhận bàn giao, không tự chuyển tiền. |
| 01:32 | Tiền của khách | Mai và Lê Hà đã duyệt · Đã bàn giao mô phỏng · Chưa có chứng từ hoàn tiền | Đủ hai chữ ký. Hồ sơ vẫn mở đến khi có chứng từ đã hoàn tiền cho khách. |
| 01:37 | Đội tự chọn | ORD-00655 · Bị trừ 15.000 đ · Yêu cầu trả 0 đ, chỉ xin căn cứ | Shopee ghi phạt giao trễ 15.000 đồng, nhưng khách nhận sớm hai mươi phút. Còn thiếu giờ bàn giao cho hãng, nên Finora chỉ xin căn cứ, chưa đòi tiền. |
| 01:47 | Ca kế toán thấy khó | 30 trang nguồn, dựng lại thành 57 ca bán lẻ | Giờ đến phần chúng tôi dồn sức nhất: ca mơ hồ. Hãng gộp nhiều đơn, trừ phí, trừ luôn cước hàng trả. Tiền về không bằng đơn nào. |
| 01:56 | Đối soát lại từng cách ghép | ORD-70074 · 199.600 đ · 4 cách ghép, cả 4 cùng khép sổ | Mỗi cách ghép chỉ là giả thuyết. Finora đặt từng cách vào một bản sao, đối soát lại cả cửa hàng, không ghi gì vào sổ. Ở đây cả bốn cách cùng khép. |
| 02:06 | Thiếu căn cứ thì để ngỏ | Chứng từ cần xin để phân định: bảng kê của GHN | Vì vậy Agent không đoán. Mai thấy đủ bốn cách, và biết đúng một chứng từ cần xin. |
| 02:12 | Đọc lời ghi | ORD-70078 · Cùng số tiền, nội dung chỉ đúng một cách · Chờ Mai xác nhận | Vẫn số tiền đó, nhưng nội dung chuyển khoản nhắc hai mã đơn. Agent đọc ra đơn được trả và đơn bị trừ cước, trích nguyên văn. |
| 02:21 | Đọc thời gian | ORD-70033 · Hai bill cùng 85.000 đ · Bill này 3 phút, bill kia 47 phút | Tại quầy, hai bill cùng 85.000 đồng, khách chỉ ghi chữ CK. Agent so giờ in bill với giờ tiền về. Bill này chờ ba phút. Bill kia đã chờ bốn mươi bảy phút, trong khi hai mươi bốn lần trước, lâu nhất là chín phút. |
| 02:36 | Kế toán chọn | Cách còn lại vẫn hiện, kèm nút “Chọn cách này thay” | Cách còn lại vẫn nằm đó. Thấy sai, Mai chọn cách khác. |
| 02:40 | Học từ kế toán | ORD-70085 · Khách ghi “tien chot live” · Đơn chỉ ghi mã LV, IB | Có điều chỉ người trong cửa hàng mới biết. Khách ghi chốt live, còn đơn chỉ ghi mã LV hoặc IB. Agent để ngỏ. |
| 02:48 | Học từ kế toán | Mai giải thích một lần, bằng lời của mình | Mai chỉ ra khoản tiền, rồi giải thích một lần: chốt live là đơn mua lúc livestream, mã LV. |
| 02:55 | Thử lại rồi mới nhớ | Giấu đáp án · Giải lại đúng đơn đó · Ra cùng kết quả | Agent viết lại thành một ghi nhớ, rồi giải lại đơn này khi không thấy đáp án. Ra cùng kết quả, và Mai xác nhận, ghi nhớ mới có hiệu lực. |
| 03:04 | Đơn sau tự giải | ORD-70087 · Dùng điều Mai đã xác nhận · Vẫn chờ Mai duyệt | Ba tuần sau, khách lại ghi chốt live, và lại có hai đơn cùng 270.000 đồng. Lần này Agent chỉ ra đúng đơn, kèm chứng từ. |
| 03:13 | Kết quả đo | Dữ liệu, đáp án và nguồn của từng ca nằm trong kho mã | Trên 80 ca mơ hồ mô phỏng, Agent ghép sai 0 ca. Cứ chọn cách gần ngày nhất thì sai 23 ca. 38 ca đủ căn cứ, Agent giải 35. Đơn cùng kiểu, từ 0 lên 12 trên 12 sau một lần giải thích. |
| 03:29 | MCH-011 · Chủ doanh nghiệp | 28 ngày · Đã về 16.239.675 đ · Phải hoàn khách 1.854.000 đ | Chủ doanh nghiệp có màn riêng. Trong hai mươi tám ngày, Denim Dust đã nhận 16.239.675 đồng. Tiền phải hoàn khách được tách ra, không tính là tiền dùng được. |
| 03:41 | MCH-011 · Kênh bán | Giữ kênh · Hỏi J&T 1.723.585 đ quá hạn · Mức EcomPay cần vượt: 86.085 đ trên 5.739.000 đ qua MoMo | Khuyến nghị kênh do quy tắc tính. Denim Dust nên giữ kênh, và hỏi J&T khoản 1.723.585 đồng quá hạn. Chỉ xét EcomPay của VPBank khi tổng phí thấp hơn và tiền về không chậm hơn. |
| 03:56 | MCH-018 · Chủ doanh nghiệp | 28 ngày · Doanh thu 3.326.000 đ · Đã về 1.802.268 đ | Góc Bếp cũng có màn này: doanh thu ba triệu ba, đã về một triệu tám. |
| 04:01 | MCH-018 · Kênh bán | OnePay bỏ sót phí giao hàng ở 2/8 đơn · Thiếu 70.000 đ | Với Góc Bếp, OnePay bỏ sót phí giao hàng ở hai trong tám đơn. Lỗi nhỏ, nhưng lặp lại. Chủ được đề nghị sửa quy trình đối soát trước khi nghĩ đến đổi nhà cung cấp. |
| 04:11 | MCH-018 · So với VPBank | Mức EcomPay cần vượt: 44.717 đ trên 2.152.000 đ thẻ OnePay · Chưa có báo giá | VPBank EcomPay được đặt cạnh để so. Khi chưa có báo giá, Finora nêu mức phí cần vượt và câu cần hỏi, không tự nói bên nào rẻ hơn. |
| 04:21 | Quyền dữ liệu | Mỗi mục đích cần một lần đồng ý riêng, thu hồi được | Doanh thu đã xác minh chỉ được dùng khi chủ cửa hàng đồng ý. Không đồng ý thì vẫn đối soát bình thường. |
| 04:28 | Finora | README → Testing để tự chạy lại từng ca | Bốn cách cùng khớp tiền, Finora không đoán. Mai chỉ một lần, Finora thử lại rồi mới nhớ. Người quyết định vẫn là Mai. |
