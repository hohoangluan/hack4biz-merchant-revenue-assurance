# Finora · Ai còn nợ ai?

Phim trình diễn ứng dụng với dữ liệu mô phỏng của cuộc thi, chốt ngày 02/12/2026 theo giờ Việt Nam. Tài khoản Nguyễn Thu Mai và Lê Hà đại diện hai người khác nhau. Lệnh bàn giao, phiếu xác minh và PDF minh họa đều là mẫu. Không có yêu cầu hoàn thật hay kết nối cổng thanh toán thật.

## Cách đối chiếu bản quay

Mở `COMMIT.txt` ở gốc bộ hồ sơ và so với mã Git trên phim. Người xem có thể đối chiếu đề xuất với các giao dịch, vận đơn và dòng sao kê bên dưới. Kết quả AI được chuẩn bị trước khi quay. Phim lược thời gian chờ, chuyển giữa hai phiên đăng nhập và có phụ đề. Thời lượng trên phim không dùng để đo hiệu quả AI.

- **Thu trùng** · Mở `?shop=MCH-011&case=ORD-00373#workspace` bằng tài khoản Mai. Phát lại hai giao dịch TXN-000362 và TXN-000363. Xem đề xuất, trạng thái hoàn và ký xác minh cho PAY-000369. Dùng tài khoản Hà ở hộp duyệt. Trên một triệu đồng hoặc đổi sổ đều cần hai người ký. Cả hai lần ký chỉ tạo bàn giao mô phỏng.
- **Hai khoản thu hộ** · MCH-018, so ORD-00047 đã hết ân hạn với ORD-02186 cần kiểm lại sau ân hạn. Đối chiếu vận đơn, phí và lịch ngày làm việc. Đòi đúng phần thiếu và tránh yêu cầu quá sớm.
- **Phạt trên sàn** · MCH-011, ORD-00655. Mở dòng STL-00513-006 và đơn hàng. Phân biệt giao khách với bàn giao cho hãng. Nếu thiếu căn cứ chỉ đề nghị cung cấp chứng từ, giá trị yêu cầu thanh toán bằng 0.
- **Bản chép hợp đồng** · Tải [PDF minh họa](../../examples/policy/contract-mixed-demo.pdf) từ Nguồn dữ liệu → Hợp đồng. Sửa trên từng vùng khi cuộn, xem hai cách đọc, kiểm tra nháp. [Bộ đọc thứ hai](../../quality/second-reader.md) cần được cài trước. Xác nhận bản chép không thay đổi phí hay quyền đòi tiền.
- **Chủ cửa hàng** · MCH-011, chọn 28 ngày, xem phương án Shopee, giao việc rà soát. Đổi sang MCH-018, xem Website → Thẻ → OnePay. Đối chiếu đề xuất EcomPay cùng phạm vi. Giữ các mục đích sử dụng dữ liệu độc lập.
- **Hiệu quả** · [Báo cáo bấm giờ](../../quality/ai-time-study.md) đo thao tác khi có sẵn gợi ý và đo riêng độ trễ tạo mới. Bốn tác nhân mô phỏng, chưa khảo sát kế toán thật.

## Lời dẫn và điểm dừng

| Cảnh | Nội dung cần thấy | Lời dẫn |
|---|---|---|
| 01 · 01   /   Tiền của khách | Sao kê khớp, vì sao còn nợ khách? | Sao kê khớp đến từng đồng. Vì sao cửa hàng vẫn nợ khách chín trăm ba mươi mốt nghìn đồng? |
| 02 · MCH-011    /    ORD-00373 | Hai giao dịch thành công cách nhau 3 phút | Cùng Mai, kế toán của cửa hàng, mở lại đơn này trên Finora. Lần đầu khách đã trả đủ. Ba phút sau, cùng một đơn lại báo thanh toán thành công, với một mã giao dịch khác. |
| 03 · MCH-011    /    VNPAY | 1.862.000 − 931.000 − 0 = 931.000 đ | Hai lần thu cộng lại là một triệu tám trăm sáu mươi hai nghìn đồng. Trừ đi giá trị đơn hàng, khách đã trả thừa đúng một lần. Phí của cổng thanh toán do cửa hàng chịu. |
| 04 · MCH-011    /    Kế toán | Kiểm tra trước khi ký    ·    TXN-000363 | Nhưng nếu cổng đang xử lý một yêu cầu hoàn thì sao? Mai cần kiểm tra trước khi ký. Trong tình huống mô phỏng này, chị chọn đúng lần thu thừa, rồi ghi lại mã phiếu xác minh. |
| 05 · MCH-011    /    Chủ cửa hàng | Nguyễn Thu Mai   →   Lê Hà    ·    Chưa chuyển tiền | Dù số tiền dưới một triệu đồng, nghiệp vụ này làm thay đổi sổ. Cần thêm một người duyệt độc lập. Ở tài khoản chủ cửa hàng, Hà kiểm tra lại rồi mới bàn giao. Tiền chưa tự động chuyển đi. |
| 06 · 02   /   MCH-018    ·    ORD-00047 | J&T    ·    Thu hộ 436.000 đ    ·    Ghi có 0 đ | Tại cửa hàng Organic Góc Bếp, hai đơn cùng chưa thấy tiền về. Có nên đòi cả hai? Với đơn đầu tiên, vận đơn xác nhận hãng đã thu hộ bốn trăm ba mươi sáu nghìn đồng. |
| 07 · MCH-018    /    ORD-00047 | 436.000 − 17.540 = 418.460 đ    ·    Hết ân hạn 15/09 | Trừ phí vận chuyển, cửa hàng phải nhận bốn trăm mười tám nghìn bốn trăm sáu mươi đồng. Hạn chuyển trả là ngày mười bốn tháng chín. Ngay cả ngày ân hạn cũng đã qua. |
| 08 · MCH-018    /    Tra soát COD | Xin chứng từ chuyển trả    ·    Chưa ghi nhận thu hồi | Mai yêu cầu hãng cung cấp chứng từ chuyển trả, để đối chiếu với dòng tiền vào ngân hàng. Số tiền tra soát chỉ tính phần sau phí. |
| 09 · MCH-018    /    ORD-02186 | GHTK    ·    134.000 − 13.010 = 120.990 đ | Đơn thứ hai lại qua giờ chốt vào chiều thứ Bảy. Theo lịch làm việc trong hợp đồng, phải tính từ thứ Hai, ngày hai mươi ba tháng mười một. Bảy ngày làm việc sau mới đến hạn. |
| 10 · MCH-018    /    ORD-02186 | 02/12 đến hạn    →    03/12 ân hạn    →    04/12 kiểm lại | Ngày chốt dữ liệu mới là mùng hai tháng mười hai. Vẫn còn một ngày ân hạn. Mai hẹn kiểm lại vào ngày mùng bốn, tránh gửi một yêu cầu tra soát quá sớm. |
| 11 · 03   /   MCH-011    ·    ORD-00655 | Shopee    ·    Phải nhận 146.100 đ    ·    Đã nhận 131.100 đ | Quay lại đơn trên Shopee. Số tiền trên bảng kê khớp với sao kê, nhưng lại thấp hơn hợp đồng mười lăm nghìn đồng. Mở đúng dòng khấu trừ, Mai thấy đây là tiền phạt. |
| 12 · MCH-011    /    ORD-00655 | Giao khách sớm 20 phút    ·    Yêu cầu thanh toán 0 đ | Khách nhận hàng sớm hai mươi phút. Nhưng nếu sàn tính phạt theo giờ bàn giao cho hãng thì sao? Đơn này thiếu mốc đó. Mai chỉ xin căn cứ tính phạt, chưa yêu cầu trả tiền. |
| 13 · 04   /   Hợp đồng mẫu | Một hợp đồng liên tục    ·    Sửa từng vùng trên bản điện tử | Muốn kiểm tra điều khoản, Mai tải lên một hợp đồng mẫu có cả trang đánh máy và trang quét. Bên trái là bản gốc. Bên phải, chị cuộn liên tục và chỉnh ngay tại từng vị trí tương ứng. |
| 14 · Hợp đồng    /    Kiểm tra chéo | Hai bộ đọc khác nhau    ·    Người đối chiếu chọn cách đọc | Ở trang quét, hai bộ nhận dạng đọc khác nhau. Mai nhìn lại ảnh gốc, chọn cách viết đúng và bản nháp tự lưu. Những chỗ liên quan đến tiền và thời hạn phải được xác nhận trước khi chuyển duyệt. |
| 15 · 05   /   MCH-011    ·    28 ngày | Tiền bán đã về 16.239.675 đ    ·    Tách riêng tiền phải hoàn | Còn chủ cửa hàng thì sao? Trong hai mươi tám ngày, cửa hàng của Hà đã nhận hơn mười sáu triệu đồng tiền bán hàng. Khoản phải hoàn cho khách được tách riêng để chị không nhầm là tiền có thể dùng. |
| 16 · MCH-011    /    Shopee | 1 trong 11 đơn cần kiểm tra    ·    Giao việc và đặt hạn | Chỉ một trong mười một đơn trên Shopee cần kiểm tra. Hà quyết định giữ kênh bán. Ngay trên khuyến nghị, chị giao kế toán rà khoản phạt, ấn định ngày hoàn thành để theo dõi đến cùng. |
| 17 · MCH-018    /    Website | OnePay    ·    2 trong 8 đơn    ·    Chênh 70.000 đ | Ở website của Góc Bếp, hai trong tám đơn thanh toán thẻ qua OnePay lệch tổng cộng bảy mươi nghìn đồng. Cùng một lỗi lặp lại ở hai lô. Kỳ tới, kế toán sẽ so phí vận chuyển khách trả với từng dòng bảng kê. |
| 18 · MCH-018    /    So sánh cùng nhóm | VPBank EcomPay    ·    Cần xác minh phí và lịch tiền về | Với website riêng, Hà có thể so thêm dịch vụ EcomPay của VPBank. Cần báo giá và lịch tiền về cụ thể trước khi kết luận có lợi hơn. Dịch vụ này cũng không thay được cơ chế giữ tiền của sàn. |
| 19 · Quyền dữ liệu    /    Chủ cửa hàng | Mỗi mục đích đều cần sự đồng ý riêng | Nếu ngân hàng muốn dùng doanh thu đã xác minh để gợi ý dịch vụ, Hà có quyền quyết định riêng. Chưa đồng ý, chị vẫn đối soát bình thường. |
| 20 · 06   /   Thử nghiệm mô phỏng | 6 hồ sơ    ·    4 tác nhân mô phỏng    ·    24 lượt đúng | Vậy trợ lý có tiết kiệm thời gian không? Trong thử nghiệm với bốn tác nhân mô phỏng, cả hai cách đều cho quyết định đúng. Khi có sẵn gợi ý, thời gian xử lý sáu hồ sơ giảm từ gần bốn mươi ba giây xuống còn khoảng ba mươi mốt giây. |
| 21 · Thử nghiệm mô phỏng    /    Giới hạn | Giảm 28,3% thời gian thao tác khi gợi ý đã sẵn | Mức giảm là hai mươi tám phẩy ba phần trăm so với tự đọc chứng từ. Nếu phải chờ tạo mới, riêng bước này mất khoảng năm mươi hai giây mỗi hồ sơ. Kết quả còn cần kiểm chứng với kế toán thật. |
| 22 · Finora    /    Đối soát đa kênh | 931.000 đ    ·    Khoản phải trả lại khách | Sao kê khớp mới là bước đầu. Điều cửa hàng cần biết là ai còn nợ ai, dựa vào chứng từ nào, và ai chịu trách nhiệm xử lý. |
