# Sau khi phát hiện chênh lệch, Finora làm thay được việc gì?

> [Đặc tả sản phẩm sau đánh giá](../../plans/2026-12-15-six-core-values-spec.md) xác định sáu giá trị và giới hạn C07 vào phòng ngừa và cải tiến từ chênh lệch. Những hướng mở rộng trong bài đánh giá này là phương án đã cân nhắc.

**Đánh giá bổ sung ngày 15/12/2026 · Đề xuất thiết kế cho vận hành thực tế**

Lúc 9 giờ, khách đang đợi câu trả lời, chủ shop sắp chốt tiền nhập hàng, kế toán mới nhìn thấy một đơn hủy có báo có ngân hàng. Ba người cùng nhìn một số tiền. Khách muốn biết có phải gọi lại lần nữa. Chủ muốn biết có đang đem tiền có thể phải trả khách đi nhập hàng. Kế toán muốn biết người trước đã bấm hoàn ở đâu, để mình khỏi bấm thêm lần nữa.

Tôi sẽ chọn nhóm đầu tiên để thử là **shop đa kênh có kế toán, thường phải lần theo tiền qua đối tác, có người khác chịu trách nhiệm ký hoặc trả lời khách**. Dấu hiệu để chọn shop là lần gần nhất họ phải ghép báo cáo, mở lại cuộc trò chuyện hoặc gọi người đã nghỉ để ra quyết định. Quy mô đơn chỉ là dấu hiệu phụ. Với shop chỉ cần biết QR đã báo có, hãy cho họ thử giải pháp đơn giản đang có trước, ví dụ [ShopQR của VPBank](https://www.vpbank.com.vn/tin-tuc/thong-cao-bao-chi/2023/vpbank-ra-mat-shopqr-tren-vpbank-neo).

**Giá trị để thử bán** là giảm số lượt phải điều tra lại, giúp trả lời đúng hẹn và tránh xử lý tiền sai. Nếu nhân viên vẫn phải tìm lại cùng chứng từ để tin AI, hoặc phải tự nhớ ngày quay lại, tôi chưa thấy lý do họ sẽ bỏ quy trình cũ.

**Một phép tính có thể làm đội đổi ưu tiên.** Giữ giả định [mô hình kinh tế của dự án](../../brd/brd.md#merchant-economics), phần thu thêm 504.000 đ và giá trị tiền về sớm 53.260 đ mỗi năm còn thiếu **870.740 đ** để bù mức phí 1.428.000 đ. Với giá giờ giả định 100.000 đ và 48 tuần làm việc, mỗi shop cần tái sử dụng được khoảng **11 phút mỗi tuần** để hòa vốn. Nếu chỉ một nửa thời gian giải phóng dùng được vào việc khác, cần giảm khoảng **22 phút thao tác mỗi tuần**. Đây là ngưỡng của toàn sản phẩm theo giả định, chưa tính thêm công triển khai ở shop và chưa chứng minh AI tạo ra phần lợi ích đó.

Vì vậy khi đi thực địa, tôi sẽ xin ngồi cạnh kế toán đúng lúc gom lô, trả phiếu và bàn giao ca. Nếu tiết kiệm được ba lượt chép lại mỗi lượt tám phút nhưng chủ phải đọc thêm mười phút để duyệt, mức giảm ròng chỉ còn 14 phút khi quy đổi cùng giá giờ. Với tỷ lệ tái sử dụng 50% trong ví dụ, shop vẫn chưa hòa vốn. **Phải tìm được bước họ có thể bỏ hẳn và người thực sự được lợi.**

1. [Nhu cầu của 20 vai và những người bị bỏ sót trong luồng việc](role-needs.md)
2. [Cách phân biệt nguyên nhân, chuẩn bị hồ sơ và theo đến khi xong](resolution-playbooks.md)
3. [Quyết định của chủ về tiền nhập hàng, biên lợi nhuận, COD, phí và nguồn vốn](owner-decisions.md)
4. [Đối chiếu đầu ra AI đã lưu, cách sửa kiến trúc và điều kiện dùng thật](agent-acceptance.md)

Đây là phân tích sản phẩm và thiết kế đề xuất. Các nhân vật, giờ hẹn, lựa chọn, ví dụ kinh tế và lời thoại do người đánh giá dựng để kiểm thử. Bằng chứng vận hành công khai được dẫn cạnh từng nhận định. Bản ghi Finora dùng dữ liệu tổng hợp. Chưa có kết quả phỏng vấn mới, mức tiết kiệm thực đo hay xác nhận từ nội bộ ngân hàng.

## 1. Điểm yếu lớn nhất nằm giữa hai người sử dụng

Một kế toán giỏi đọc được chứng từ. Một chủ shop bận chỉ kịp đọc tiêu đề. Nếu tiêu đề hướng sai, toàn bộ công sức phía dưới có thể trở thành một cuộc điện thoại nhầm đối tượng.

| Tình huống | Kế toán có thể biết | C07 hiện khiến chủ chú ý đến | Quyết định sản phẩm |
|---|---|---|---|
| Đơn hủy có tiền về | Một lần thu, trạng thái hoàn cần xác minh | Thu trùng | Mở việc tìm lần hoàn trước. Chặn đề xuất hoàn mới trong khi chưa rõ |
| Sàn trừ 15.000 đ | Đã định vị dòng phạt, chưa biết áp điều khoản nào | Tìm bảng kê để phân biệt khấu trừ hay chờ tiền | Soạn sẵn câu hỏi về sự kiện tính phạt và hạn phản hồi, gắn căn cứ đã có |
| 5 đơn đang trên đường về tiền và 5 đơn khác có lỗi sổ | Hai danh sách tách biệt | Rà đơn chưa khớp | Cho 5 đơn đúng lịch tự theo dõi. Mở việc kiểm tra đường nhập sổ trên 5 đơn đã nhận |
| Chưa đủ tiền nhập hàng | Phải biết khả dụng tại giờ chốt, nghĩa vụ phải giữ và quyền dùng tiền | Tốc độ thu theo kênh | Tính khoản thiếu theo giờ. Hỏi nhà cung cấp điều gì có thể đổi trước khi mua dịch vụ nhận tiền sớm |

Ba hàng đầu đối chiếu được ở [các đầu ra lưu trong hệ thống](agent-acceptance.md). Hàng cuối là tình huống mở rộng. Tính năng dự báo, xem theo kênh và nhập số tiền sẵn có vẫn hữu ích, nhưng chưa đủ để đưa ra một cam kết cho nhà cung cấp.

## 2. Một ca mẫu đi qua cả ngày làm việc

Dữ kiện mẫu của ORD-00816 gồm một lần thu 448.000 đ, phí 7.885 đ, tiền thuần 440.115 đ và đơn đã hủy. Chưa có căn cứ kết luận khách bị thu hai lần. Từ đây trở xuống là **trải nghiệm đề xuất**, kể cả giả định khách gọi và các mốc giờ.

**09:00 · Trên điện thoại của chủ**

> **Đơn hủy 448.000 đ. Đang tìm kết quả hoàn.** Đã thấy một lần thu. Shop nhận 440.115 đ sau phí. Kế toán cần tra TXN-000808 trước khi trình tiền. Nếu khoản báo có đã nằm trong số dư, hãy dành chỗ cho nghĩa vụ có thể lên tới 448.000 đ, trừ phần đã dành trước đó.  
> **Giao người kiểm tra** · **Xem chứng từ** · **Ghi giờ hẹn cập nhật**

Đừng tạo thêm một việc ký khi người ký chưa thể quyết. Nếu chưa có người nhận, phải hiện “Chưa có người nhận”, kèm người thay thế hợp lệ. Hệ thống chỉ hiển thị giờ hẹn sau khi người phụ trách nhận và xác nhận.

**09:02 · Trên bàn làm việc của kế toán**

> **Đã tìm được** đơn hủy, giao dịch TXN-000808, dòng quyết toán STL-00648-002 và báo có BNK-001232.  
> **Còn thiếu** kết quả hủy thu, đảo hoặc hoàn theo giao dịch gốc, kể cả yêu cầu đang xử lý.  
> **Mở bản hỏi OnePay** · **Gắn kết quả tra cứu** · **Tìm việc đang mở của ca trước**

Bản hỏi điền sẵn mã được phép dùng ngoài shop và đúng một yêu cầu tra trạng thái. Nếu có mã yêu cầu trước, mở lại mã đó. Nếu công ty từng hoàn ngoài cổng, tra tiếp chứng từ được phép xem và hỏi người được phân công. Đừng buộc người mới chứng minh một sự kiện chưa từng xảy ra chỉ vì họ không có quyền truy cập hộp thư cũ.

**09:05 · Người đang nghe điện thoại**

> “Em đã xác định được giao dịch của đơn hủy. Em đang tra xem yêu cầu hoàn đã được xử lý đến đâu để tránh làm hai lần. Em sẽ cập nhật lại cho anh/chị lúc 11 giờ hôm nay, kể cả khi bên thanh toán chưa trả lời.”

Chỉ dùng câu hẹn khi đã nhận trách nhiệm lúc 11 giờ. Không lộ phí, tài khoản hay trao đổi nội bộ. Nếu chờ quá giờ, tạo việc gọi lại ngay cả khi cổng chưa trả lời. Lời hứa với khách và hạn phản hồi của đối tác là hai đồng hồ độc lập.

**10:40 · Đổi đúng một dữ kiện và xem hệ thống có đổi hành động**

| Kết quả vừa về | Việc hệ thống chuẩn bị | Điều không được làm |
|---|---|---|
| Yêu cầu R1 đang xử lý | Nối R1, giao theo dõi và đưa mã có thể chia sẻ cho CSKH | Cho ký yêu cầu mới, nói khách đã nhận |
| Xác nhận hoàn đủ ở cổng, khách báo chưa thấy | Lấy mã truy vết được phép chia sẻ, mở nhánh tra cứu người nhận, theo dõi sổ riêng | Hoàn thêm hoặc gạt khiếu nại của khách vì cổng báo thành công |
| Có 200.000 đ đã hoàn thuộc đúng lần thu, 100.000 đ khác đang chờ | Hiện 148.000 đ chưa được bao phủ nếu nghĩa vụ đủ 448.000 đ. Đợi phân xử phần đang chờ theo chính sách | Dùng 248.000 đ hay 148.000 đ làm lệnh chi tự động |
| Cổng xác nhận chưa có yêu cầu, shop đã kiểm xong mọi đường hoàn và xác lập nghĩa vụ đủ | Trình 448.000 đ cùng bằng chứng, người có quyền, phiên bản và phí tách riêng | Lấy 440.115 đ làm số hoàn chỉ vì đây là tiền shop nhận |
| Bằng chứng khác xuất hiện ngay trước khi ký | Giữ lịch sử, thu hồi hiệu lực đề xuất cũ, nêu đúng dòng thay đổi và tính lại | Dùng chữ ký trước trên số mới |

**Cuối ngày.** Chủ chỉ cần các ngoại lệ còn phải quyết, khoản còn phải dành và người đang giữ việc. Kế toán cần vết nối giao dịch, hoàn, phí, ngân hàng và sổ. Người trực ca tối cần lời hứa tiếp theo. Ba bản xem chung một hồ sơ, mỗi bản được giới hạn theo quyền. Không đóng cả vụ chỉ vì một người đã hoàn thành phần của mình.

## 3. Sản phẩm phải biết từ chối giao thêm việc

| Người dùng hỏi | Kết quả tối thiểu để đáng mở Finora | Khi không đủ điều kiện |
|---|---|---|
| “Hôm nay làm gì trước?” | Việc sắp mất quyền phản hồi, khách đang đợi, tiền ảnh hưởng cam kết và việc có thể kết thúc ngay. Nêu vì sao thứ tự đổi | Nếu chưa biết hạn, giao tìm thông báo gốc. Không bịa ngày. Tránh xếp toàn bộ theo số tiền |
| “Vì sao lệch?” | Đưa dòng giải thích được bao nhiêu, phần còn mở, giả thuyết đối lập và chứng cứ có thể bác bỏ | Thiếu file thì chỉ đúng nguồn và kỳ thiếu. Lỗi dữ liệu có người sửa riêng |
| “Giúp tôi giải quyết” | Bản nháp đúng nơi, đủ chứng từ, có người nhận, tiêu chí xong và nhánh quay lại | Nếu việc đã có người làm, nối hồ sơ. Nếu đang đúng lịch, tự canh mốc. Nếu không có bước hữu ích, im lặng |
| “Làm sao khỏi lặp lại?” | Nêu thao tác có thể đổi, nhóm đối chứng, người sở hữu, cách thử hẹp và khi nào quay lui | Mẫu nhỏ thì lưu giả thuyết. Không đề nghị đổi cả hệ thống chỉ vì hai đơn |
| “Nên thay đổi cách thu hay tìm thêm vốn?” | Cho biết thiếu bao nhiêu, lúc nào, phương án nào thực sự khả thi, điều kiện đảo chiều và rủi ro còn lại | Thiếu quyền điều khiển kênh, giá vốn, chi phí hoặc lịch chi thì chỉ hỏi dữ kiện có khả năng đổi lựa chọn |

## 4. Chọn phạm vi phát triển

**Trước khi thử bằng dữ liệu thật.** Ưu tiên sai người, sai tiền, sai quyền và sai thời điểm. Một nguồn sự thật cho hai màn hình. Tách lỗi nguồn, nghĩa vụ với khách, phải thu đối tác và lệch sổ. Kiểm tra việc đã làm ở ca trước. Có người theo đến kết quả, kể cả khi AI ngừng. Thu hồi đề xuất cũ nếu bằng chứng đổi. Thử bằng hồ sơ giả lập có dữ kiện đảo ngược.

**Bản đầu để một shop dùng song song.** Đi hết hai đường khó là đơn hủy hoặc khách bị trừ tiền và lô COD/sàn có khấu trừ hoặc thiếu báo có. Bổ sung luồng sửa sổ có kiểm soát khi tiền bên ngoài đã đủ. Cho chủ một quyết định thật về tiền phải giữ trước giờ thanh toán. Chưa cần thêm một bảng xếp hạng nhà cung cấp.

**Sau khi biết nguyên nhân nào lặp lại.** Mở thử nghiệm phòng tái diễn trên một mẫu nhập sổ, một ca hoặc một phương thức bán mà shop điều khiển được. Chỉ mở so sánh chuyển kênh, phí hoặc nguồn vốn khi có đầu vào và cách đo lợi ích ròng. VPBank có thể là nơi cung cấp bằng chứng hoặc phương án phù hợp. Giữ nguyên dịch vụ đang dùng phải là một kết quả hợp lệ.

**Quyết định đầu tư vào AI.** Nếu một quy tắc tạo được cùng hồ sơ nhanh và ít sai hơn, dùng quy tắc. Dành AI cho việc đọc thông báo chưa có cấu trúc, tìm điểm mâu thuẫn có dẫn chứng, dựng lại trao đổi đã được cấp quyền và chuẩn bị câu hỏi mà con người có thể dùng ngay. Đo bằng số việc lặp được bỏ, số lần hỏi lại, kết quả đúng và chi phí toàn quy trình. [Thiết kế phép thử và tiêu chí dừng](agent-acceptance.md).

[Trở lại phiếu chấm hai giám khảo](README.md) · [Luồng chủ và kế toán ở bản hiện có](merchant-journeys.md)
