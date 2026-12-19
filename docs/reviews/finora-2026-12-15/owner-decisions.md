# Nếu là chủ, tôi sẽ làm gì khác sau khi đọc lời khuyên?

> **Ghi chú phạm vi** · Đây là các giả thuyết đã xem xét trong buổi đánh giá. Theo [đặc tả sáu giá trị](../../plans/2026-12-15-six-core-values-spec.md#prevention), C07 tập trung vào phòng ngừa chênh lệch và sửa quy trình. Các ví dụ điều hành vốn, hàng tồn và tăng doanh số độc lập nằm ngoài phạm vi phát triển này.

[Trở về đánh giá](decision-review.md) · [Những gì bộ máy đề xuất hiện có thể và chưa thể biết](agent-acceptance.md)

**Tất cả con số trong tài liệu này là tình huống giả lập để thiết kế và kiểm thử.** Phí, điều kiện thanh toán và khả năng ứng tiền không phải báo giá hay cam kết của bất kỳ đơn vị nào. Phải xác minh điều khoản cụ thể trước khi hành động. Các kết quả là phép tính có điều kiện, chưa phải hiệu quả thực tế của Finora.

## 1. Trước khi đề xuất thay đổi, chủ đang gọi cái gì là “nguồn tiền”?

| Câu chủ thường có thể hỏi | Đơn vị phân tích thích hợp | Finora cần giúp quyết việc gì? |
|---|---|---|
| “Tiền từ đâu mà có?” | Hoạt động bán, thu nợ cũ, vốn góp, khoản vay, chuyển nội bộ, hoàn lại, khoản chưa phân loại | Phân biệt tiền tạo ra từ vận hành với tiền đi qua tài khoản. Khử chuyển nội bộ khi tổng hợp đúng phạm vi |
| “Tiền đang ở đâu?” | Két tại điểm bán, tiền do hãng giữ, ví sàn, lệnh rút, ngân hàng, khoản phong tỏa | Thu chứng từ, giải tỏa vướng mắc hoặc giao đúng người rút. Mỗi đồng tính ở một chặng tại một thời điểm |
| “Tôi có bao nhiêu tiền được phép dùng?” | Số khả dụng tại một giờ, theo chủ thể, quyền sử dụng và nghĩa vụ | Chốt cam kết, tránh dùng tiền phải dành cho khách, lương, thuế hoặc khoản chi đã duyệt |
| “Kênh nào đem lại tiền tốt hơn?” | Lãi đóng góp sau chi phí biến đổi trên một đơn đã hoàn tất và trên một lượt có cơ hội mua | Giữ, thu hẹp hoặc thử điều chỉnh giá, khuyến mại, phương thức thu trong phạm vi shop kiểm soát |
| “Có cần huy động thêm không?” | Khoảng thiếu lớn nhất, thời gian thiếu, khả năng trả, chi phí đầy đủ, rủi ro khi khoản thu lùi | So các cách xử lý đúng thời điểm, kể cả giảm lượng mua. Chỉ mở cuộc trao đổi về vốn khi chủ muốn và có căn cứ |

Ví dụ tài khoản nhận 180 triệu gồm 90 triệu bán hàng kỳ này, 30 triệu thu nợ cũ, 40 triệu chuyển từ tài khoản khác của chính công ty và 20 triệu giải ngân. Báo cáo tài khoản thấy 180 triệu vào. Ở phạm vi công ty, hai chân chuyển nội bộ triệt tiêu khi đã xác nhận đúng cặp. Có 120 triệu tiền khách trả và 20 triệu nguồn tài trợ bên ngoài. Không thể dùng 180 triệu để kết luận doanh thu hoặc lợi nhuận. Giữ loại “chưa rõ” nếu không có chứng từ phân loại.

## 2. Chủ cửa hàng thực phẩm · Tôi có thể chốt lô hàng trước 10 giờ không?

**Dữ kiện lúc 08:30.** Tài khoản khả dụng 25 triệu. Có 7 triệu đã cam kết cho việc khác và 2 triệu cần giữ cho khách, cả hai chưa phản ánh vào số khả dụng và không trùng nhau. Muốn trả nhà cung cấp 20 triệu trước 10 giờ. Một lô 8 triệu dự kiến về chiều, chưa có báo có. Không còn nguồn nào được phép dùng trước 10 giờ trong ví dụ này.

- Có thể cam kết theo dữ kiện hiện có **16 triệu**. Thiếu **4 triệu lúc 10 giờ**. Nếu lấy số dư cuối ngày để quyết, chủ có thể thấy dư 4 triệu sau khi trả và bỏ qua thời điểm thiếu.
- Hỏi đúng một câu trước. **“Nhà cung cấp có giữ đủ hàng nếu mình đặt 16 triệu trước 10 giờ, trả 4 triệu sau khi tiền về không?”** Chọn 16 triệu để thử vì đó là giới hạn hiện có. Nếu có thể đặt ít hơn mà giữ nguyên điều kiện, cho chủ so thêm mức thấp hơn.
- Nếu họ đồng ý, ghi điều kiện và hạn trả phần còn lại. Nếu đến hạn mà lô 8 triệu vẫn chưa về, phải hiện khoảng thiếu 4 triệu ở mốc mới. Không xóa rủi ro bằng thao tác dời ngày trên lịch.

| Lựa chọn nếu nhà cung cấp cần đủ tiền trước 10 giờ | Chi phí và giới hạn | Quyết định nên trình |
|---|---|---|
| Chờ lô bình thường | Không thêm phí, dự kiến về sau giờ chốt | Không đáp ứng điều kiện giữ hàng. Có thể chọn bỏ lô nếu lợi ích quá thấp |
| Đẩy sớm cả lô 8 triệu, giả định phí 0,4% trừ ngay | Phí 32.000 đ, thực nhận 7.968.000 đ. Sau chi còn 3.968.000 đ tự do | Xác minh có thể nhận trước 10 giờ, điều kiện, phí khác, quyền và cách ghi nhận. Nếu trễ thì phương án mất tác dụng |
| Chỉ đẩy sớm 4 triệu, cùng giả định | Nhận 3.984.000 đ sau phí, vẫn thiếu 16.000 đ | Loại phương án này nếu giới hạn gộp là 4 triệu. Cần ít nhất khoảng 4.016.065 đ trước phí nếu tính liên tục và làm tròn lên, kiểm bước tiền và quy tắc làm tròn thực |
| Giảm lượng nhập hoặc chuyển sang lô nhỏ | Có thể mất một phần lãi, tiết kiệm chi phí và giảm tồn dễ hỏng | Xin số lượng tối thiểu và lãi đóng góp của phần phải cắt, kể cả rủi ro tồn. So với chi phí giữ đủ hàng |
| Sử dụng nguồn vốn được phép | Cần biết tổng chi phí, số thực nhận, thời điểm giải ngân, nghĩa vụ trả và kịch bản trả trễ | Nếu chưa có điều kiện xác nhận, chỉ ghi phương án cần hỏi. Không đưa tiền giả định vào số có thể hứa |

**Mẫu câu chủ có thể dùng khi gọi.** “Bên em bố trí được 16 triệu trước 10 giờ. Anh/chị có giữ đủ lô nếu em đặt trước mức đó và hai bên chốt lại hạn trả 4 triệu còn lại không?” Không hứa trả buổi chiều từ một khoản chưa xác nhận.

**Thứ làm quyết định đổi chiều.** Nếu phần lãi đóng góp có thể giữ thêm là 600.000 đ khi chắc chắn bán được hết, phí 32.000 đ để giữ đủ hàng có thể đáng xem. Nếu mua ít hơn chỉ mất 20.000 đ lãi, mua ít có lợi hơn 12.000 đ theo các giả định còn lại như nhau. Nếu hàng dễ hỏng, phải tính lượng thực bán, giảm giá và hủy hàng. Nếu có thể đặt trước miễn phí mà các điều kiện khác tương đương, không cần trả phí để giải quyết đúng khoảng thiếu này.

**Chống đếm hai lần.** Nhận lô sớm thì thay lịch thu cũ, không cộng thêm 8 triệu lần nữa vào buổi chiều. Nếu nguồn sớm là khoản vay, giữ lịch thu cũ khi vẫn thuộc shop, ghi dòng giải ngân và dòng trả nợ riêng. Nếu tiền đã bị ngân hàng khóa, tránh trừ lại khoản đã loại khỏi khả dụng. Luôn cho xem “sau phương án, ngày nào thiếu tiếp?”.

## 3. Chủ shop thời trang bán qua livestream · Có nên giảm COD?

“Tôi mệt vì đơn bom. Nếu bắt trả trước mà ít người đặt thì sao?” So đơn hoàn trong số đơn đã giao cho hãng sẽ bỏ mất những người không đặt vì thay cách thu. Cần biết cả số khách đã đến bước chọn phương thức.

Ví dụ hai nhóm giả định, mỗi nhóm 100 lượt đủ điều kiện tại bước thanh toán, theo dõi đến hết thời gian hoàn và đối soát. Lãi đóng góp mỗi đơn giữ lại là 80.000 đ sau chi phí biến đổi đã biết. Một đơn hoàn tốn ròng 30.000 đ. Lượt bỏ dở giả định không phát sinh chi phí thêm. Hai nhóm minh họa cách tính, chưa chứng minh quan hệ nhân quả.

| Cách thu | Giữ được | Hoàn | Bỏ dở | Lãi đóng góp trên 100 lượt |
|---|---:|---:|---:|---:|
| Có COD | 70 | 20 | 10 | 70 × 80.000 − 20 × 30.000 = **5.000.000 đ** |
| Yêu cầu trả trước | 60 | 2 | 38 | 60 × 80.000 − 2 × 30.000 = **4.740.000 đ** |

Giảm được 18 đơn hoàn nhưng mất 260.000 đ trên 100 lượt. Với hai đơn hoàn, trả trước cần ít nhất **64 đơn giữ được** để vượt mốc 5 triệu theo giả định này. Nếu tỷ lệ hoàn khác, phí khác hoặc khách quay lại khác thì tính lại. Không biến ngưỡng mẫu thành chỉ tiêu chung.

**Đề xuất hữu ích hơn cho chủ.** Giữ lựa chọn hiện có trong lúc thử một thay đổi nhỏ như xác nhận địa chỉ trước khi gửi với nhóm phù hợp. Chỉ thử đặt cọc khi có quy trình thu, hoàn, thông tin cho khách và quyền thực hiện. Đừng thay cả hai biến cùng lúc. Nếu sàn quyết định cách thanh toán, chỉ thử phần shop kiểm soát được như thời gian xác nhận, đóng gói hoặc cách cung cấp thông tin hàng.

**Đo thế nào.** Chọn nhóm có cùng nguồn khách, loại hàng, giá trị giỏ, khu vực, ưu đãi và mùa bán. Phân nhóm ngẫu nhiên nếu phù hợp, tránh để cùng một khách thấy chính sách bất nhất. Theo đến khi đủ tuổi hoàn, tính cả đơn chưa kết thúc riêng và chi phí gọi xác nhận. So lãi trên lượt, tiền thực về theo ngày, tỷ lệ bỏ dở, phàn nàn và khách quay lại. Thống nhất giới hạn dừng trước khi thử. Nếu chỉ có đơn đã đặt, chỉ kết luận trong nhóm đã đặt, chưa đủ để khuyên bỏ COD.

## 4. Chủ shop biên mỏng · Phí rẻ hơn có đáng đổi cổng?

Chỉ có 100 triệu đồng/tháng đi qua phần thanh toán có thể thay thế. Giả định báo giá mới giảm 0,25 điểm phần trăm, tăng 150.000 đ phí cố định mỗi tháng và tốn 1,2 triệu triển khai. Chọn thời gian so 12 tháng và giả định sản lượng ổn định.

- Giảm phí biến đổi 250.000 đ/tháng. Phí cố định tăng và chi phí triển khai phân bổ cũng là 250.000 đ/tháng. Hòa vốn trước chi phí đào tạo, vận hành hai hệ thống và ảnh hưởng đến khách.
- Nếu mất một đơn có lãi đóng góp 60.000 đ/tháng do đổi phương thức, ngưỡng hòa vốn thành **124 triệu đ/tháng**. Cách tính là 310.000 ÷ 0,0025. Nếu chỉ 60 triệu thực sự chuyển được, mức tiết kiệm biến đổi còn 150.000 đ/tháng.
- Ngay cả khi hòa vốn trên 12 tháng, khoản 1,2 triệu có thể phải trả ngay. Xem dòng tiền theo tháng, điều kiện chấm dứt, phí hoàn hoặc tranh chấp và nghĩa vụ tra giao dịch cũ sau khi chuyển.

**Việc cụ thể Finora nên làm trước khi gợi ý đổi.** Lập bảng khối lượng đủ điều kiện theo loại giao dịch và tháng, tách phí cố định, biến đổi và các khoản không phụ thuộc cổng. Tạo bảng hỏi báo giá điền sẵn phần đã biết để chủ so cùng cơ sở. Ghi nguồn, ngày, thời hạn báo giá, phạm vi áp dụng, kỳ đối soát, khả năng lấy mã giao dịch và giữ quyền theo dõi hoàn. Cho phép so cả nhà cung cấp hiện tại, thương lượng lại, VPBank nếu phù hợp và giữ nguyên.

**Điều kiện dừng.** Không biết báo giá, không kiểm soát được cổng, nhóm giao dịch khác nhau hoặc không duy trì được hỗ trợ giao dịch cũ thì chưa xếp hạng thay thế. Khi được thử, đo cả tỷ lệ thanh toán thành công, thời gian có tiền, phút đối soát, phí thực trả và đường quay lui.

## 5. Chủ đa kênh · Tăng doanh số ở đâu khi kho sắp hết?

Giả định hai nhóm hàng chủ có thể chuyển phân bổ, còn 30 sản phẩm thay thế được cho nhau. Kênh A bán 300.000 đ/đơn và B bán 270.000 đ/đơn. Cùng giá vốn 180.000 đ. Chi phí biến đổi khác gồm phần ưu đãi shop chịu, phí kênh, vận chuyển shop chịu, chi phí thu hút tăng thêm và chi phí hoàn kỳ vọng. Giả định khoản này là 100.000 đ ở A và 40.000 đ ở B, không trùng với khoản đã trừ trong giá.

| Nếu có thể bán đủ 30 sản phẩm | A | B |
|---|---:|---:|
| Doanh số | 9.000.000 đ | 8.100.000 đ |
| Lãi đóng góp một sản phẩm | 20.000 đ | 50.000 đ |
| Lãi đóng góp 30 sản phẩm | 600.000 đ | 1.500.000 đ |

Câu hỏi có giá trị là **“B thực sự bán thêm được bao nhiêu sản phẩm trước khi hết mùa?”**. Nếu B chỉ có thể bán thêm 8, phương án thử là 8 ở B và 22 ở A nếu cả hai có nhu cầu tương ứng. Lãi đóng góp là 840.000 đ, cao hơn dồn 30 sang A là 240.000 đ trước chi phí điều chuyển. Nếu chi phí chuyển hoặc mất cam kết ở A vượt phần này, giữ nguyên. Khi vốn là giới hạn thay vì số lượng tồn, cần xét lịch tiền về và mức thiếu tối đa.

Thiếu dữ liệu giá vốn, hàng tồn, khả năng bán thêm hoặc chi phí theo kênh thì đừng tuyên bố kênh nào sinh lời nhất. Cho xem phần đã biết và ngưỡng chi phí còn thiếu có thể đảo kết quả. Chỉ tích hợp thêm dữ liệu kho và bán hàng khi shop xác nhận họ thực sự ra quyết định này định kỳ. Finora có thể trả kết quả sang quy trình hiện có của họ.

## 6. Chủ bán sỉ · Có nên giảm giá để thu tiền sớm?

Một khách nợ 100 triệu, đề nghị giảm 1% để trả trước 15 ngày. Giả định shop chỉ thiếu 10 triệu trong 5 ngày. Giảm giá trên toàn bộ hóa đơn tốn 1 triệu và có thể tạo tiền lệ. Có thể chỉ cần khách trả trước 10 triệu, phần còn lại giữ lịch cũ. Nếu họ chấp nhận cùng tỷ lệ trên phần trả trước, chi phí là 100.000 đ nhưng shop chỉ nhận 9,9 triệu cho phần này, vẫn thiếu 100.000 đ. Cần làm rõ số thực nhận, điều kiện chiết khấu và cách xử lý chứng từ với người phụ trách.

**Đề xuất nên chuẩn bị** là bảng tuổi nợ theo hóa đơn, lịch sử giữ lời hẹn có số mẫu, hai phương án thu một phần và toàn phần, phần thiếu còn lại, hạn thanh toán tiếp theo và câu hỏi cho sales. Nếu khách vốn vẫn trả sớm mà không cần ưu đãi, đừng gán toàn bộ tiền về cho đề xuất. Nếu khách tranh chấp chất lượng, chuyển sang xử lý tranh chấp trước khi dựa vào khoản này để hứa chi.

## 7. Cách cho AI tham gia mà chủ còn kiểm được

1. **Nghe mục tiêu bằng ngôn ngữ của chủ.** “Tôi muốn tiền về nhanh” có thể là cần xoay trước 10 giờ, sợ mất lô hàng, hay muốn biết đối tác nào chậm. Hỏi mốc và nghĩa vụ nếu chưa có. Không mở bảng hỏi dài trước khi cho thấy số hiện có.
2. **Tính bằng chương trình có kiểm tra nguồn.** Tách dữ liệu đã đối chiếu, điều chủ xác nhận có thời điểm và giả định thử. Tính lịch thu chi theo sự kiện, đường cơ sở, trường hợp lỡ hẹn, chi phí và giới hạn. Hỗ trợ nhập một cam kết nhanh, ghi ai nhập và khi nào hết hiệu lực. Giao dịch thật thay dòng dự kiến tương ứng.
3. **Cho AI chuẩn bị công việc còn thiếu.** Ví dụ trích điều khoản từ báo giá có vị trí gốc, tạo câu hỏi về thời điểm tiền thực dùng được, soạn bản thương lượng hoặc chỉ ra hai điều khoản không thể so. Người dùng xác nhận dữ kiện trước khi đưa vào tính toán. Hệ thống phải xử lý được trường hợp không có đề xuất khả thi.
4. **Hiển thị quyết định trên một màn hình.** Việc cần quyết, mốc giờ, số dùng được, phương án giữ nguyên, phương án thử, điều kiện đổi ý, ai xác nhận và nút xem bằng chứng. Không chôn điều kiện vào phần giải thích mở rộng.
5. **Học từ kết quả.** Lưu lựa chọn, vì sao chấp nhận hoặc từ chối, số thực tế tại giờ chốt, tác dụng phụ và đánh giá sau kỳ đủ dài. Nếu chủ thấy đề xuất đúng nhưng không làm vì thiếu quyền, ghi là vướng quyền. Không huấn luyện mô hình coi đó là phương án tài chính sai.

Bắt đầu bằng cam kết theo giờ và báo cáo phần tiền phải giữ. Ví dụ COD, giá vốn và bán sỉ là phạm vi mở rộng cần xác thực với nhóm phù hợp, không phải danh sách phải xây đồng thời.
