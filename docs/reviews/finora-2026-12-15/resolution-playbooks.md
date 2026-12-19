# Chênh ở đâu, ai cần làm gì và điều gì chứng minh đã xong?

[Quyết định của từng vai](role-needs.md) · [Mẫu trao đổi với chủ và khách trên cùng một đơn hủy](decision-review.md)

Các nhánh dưới đây là đề xuất nghiệp vụ. Mã đơn ORD thuộc dữ liệu tổng hợp. Tên người, giờ chốt, đoạn hội thoại và ca không có mã là tình huống thử. Chỉ soạn, hiển thị và giao việc trong phạm vi quyền. Việc gửi, trả tiền, sửa sổ hay đổi cấu hình do người có quyền kiểm soát qua quy trình được duyệt.

## 1. Trước khi nói “nguyên nhân”, hãy xác định hai vế đang so

| Câu hỏi | Hai vế cần dựng lại | Nếu lệch thì ai có thể giải quyết? |
|---|---|---|
| Khách còn phải trả hay shop đang giữ tiền của khách? | Nghĩa vụ theo từng mặt hàng, đặt cọc, giảm giá, hủy và trả hàng so với các lần thu, đảo, hoàn đã phân bổ | Thu ngân, sales, CSKH, kế toán thanh toán. Cần kiểm cả tiền ngoài cổng |
| Đối tác còn phải chuyển bao nhiêu? | Quyền được hưởng theo điều khoản hiệu lực so với từng dòng đối soát gồm phí, trợ giá, vận chuyển, bù trừ, tiền giữ lại | Kế toán công nợ và đối tác. Phân biệt khoản có quyền đòi với khoản đang chờ làm rõ điều kiện |
| Tiền nằm ở ví, lô chuyển hay ngân hàng? | Số dư khả dụng tại nền tảng, yêu cầu rút, lô thực chuyển, đúng tài khoản đích và báo có | Quản trị gian hàng, bên chuyển hoặc ngân hàng nhận tùy chặng cuối đã chứng minh |
| Kế toán có đang ghi khác với thực tế? | Chứng từ giao dịch và phân bổ đã xác nhận so với từng bút toán, kỳ, mã tài khoản và phần mềm nhận | Kế toán phụ trách sổ. Dù lệch lớn cũng có thể không cần ai chuyển thêm đồng nào |
| Shop thực sự có thể chi gì? | Khoản khả dụng thuộc đúng chủ thể trước giờ cần chi so với tiền bị hạn chế, dự phòng và cam kết chưa phản ánh | Người quản tiền và chủ. Kiểm số dư đã gồm khoản nào trước khi cộng hoặc trừ |

Một đơn có thể vừa có lỗi sổ vừa có tiền phải trả khách. Một khoản thu có thể trả cho nhiều hóa đơn. Mỗi nghĩa vụ cần số gốc, phần đã phân bổ, phần đang chờ, phần còn mở, đơn vị tiền, bên hưởng, nguồn và thời điểm. Duy trì khoản chưa phân bổ độc lập. Không cho hai hồ sơ cùng nhận hết một giao dịch. Không cộng toàn bộ các hàng trong bảng thành “tổng tiền mất”.

### Bốn mức giải thích cho một khoản phạt

1. **Quan sát** đã nhận 131.100 đ trong khi dự kiến thuần trước phạt là 146.100 đ. Lệch 15.000 đ.
2. **Giải thích số học** dòng phạt STL-00513-006 giải thích đủ 15.000 đ. Phần tiền chưa giải thích bằng số học còn 0 đ. Quyền phản đối vẫn đang mở.
3. **Giả thuyết nghiệp vụ** mốc giao 10:31:44 sớm hơn mốc 10:51:44 cùng ngày 25/09/2026. Có thể đối tác căn cứ một sự kiện khác, phạt theo kỳ, ghi nhận múi giờ khác hoặc áp sai. Chưa được kết luận bên nào sai.
4. **Nguyên nhân có thể sửa** chỉ kết luận sau khi có điều khoản áp dụng và nhật ký đúng sự kiện. Nếu kho xác nhận bàn giao trễ theo mốc có hiệu lực, kiểm quy trình bàn giao. Nếu sự kiện đúng nhưng đối tác nhận trễ, kiểm đường đồng bộ. Nếu khoản phạt không gắn đơn này, sửa phân bổ. Mỗi kết luận có cách phòng tái diễn khác nhau.

Mỗi kết luận phải chỉ ra điều gì sẽ làm nó sai. Điểm tự tin ngôn ngữ không thay được một điều khoản thiếu.

## 2. Hàng việc buổi sáng

Ưu tiên theo hậu quả nếu bỏ lỡ, khả năng đảo ngược và việc có thể làm ngay. Để người quản lý đổi thứ tự có lý do. Tách riêng cảnh báo lỗi nguồn ảnh hưởng nhiều việc. Đừng để một lô lỗi chiếm hết màn hình.

| Tình huống giả lập lúc 08:30 | Hệ thống làm trước | Người phải hành động | Điều kiện đánh thức lại |
|---|---|---|---|
| Phản hồi tranh chấp có hạn xác thực 09:30 | Tìm bản gốc, trích đoạn hạn và múi giờ, chuẩn bị phần còn thiếu | Kế toán phụ trách và người duyệt dự phòng | Chưa có người nhận trong thời gian nội bộ hoặc còn thiếu bằng chứng gần giờ chốt |
| Khách được hẹn 09:00, đường hoàn trước chưa rõ | Khóa tạo trùng, nối mã đang mở, chuẩn bị lời cập nhật | CSKH và kế toán làm song song | Đến giờ hẹn hoặc có kết quả trước đó |
| Lô 40 triệu đồng đang đúng lịch nhưng chủ định dùng trả lúc 10:00 | Tách khỏi hàng đòi tiền, báo thiếu khả dụng nếu loại lô này | Chủ hoặc người giữ ngân quỹ | Báo có, thay đổi cam kết hoặc mốc kiểm trước giờ chốt |
| Nhiều đơn cùng nguồn đột ngột mất dữ liệu | Mở một việc kiểm đồng bộ, đính kèm phạm vi ảnh hưởng, giữ quyền phản hồi từng đơn | Vận hành kết nối | Nguồn trở lại, tính phần thay đổi và báo riêng ca còn thiếu |
| Phí nhỏ lặp lại nhiều đơn | Nhóm cùng đối tác, điều khoản và hạn tương thích. Tạo phụ lục từng đơn | Kế toán công nợ | Đủ thông tin để gửi, gần hạn sớm nhất hoặc có phản hồi |

Nếu không biết hạn bên ngoài thì ghi “chưa có hạn đã xác minh”, giao tìm thông báo ngay theo rủi ro. Giờ nhắc nội bộ không trở thành hạn của đối tác. Không trì hoãn việc bảo vệ quyền khiếu nại chỉ để chờ gom lô đẹp hơn.

## 3. Tám tình huống cần đi hết đường

### A. Khách nói đã bị trừ hai lần

**Phân biệt ba câu chuyện.** Đơn ORD-00373 có hai lần thu thành công TXN-000362 và TXN-000363, mỗi lần 931.000 đ cho một nghĩa vụ 931.000 đ. ORD-00816 chỉ thấy một lần thu cho đơn đã hủy. Một khách khác có thể thấy một khoản giữ chỗ và một lần ghi nợ thực. Cùng lời phàn nàn, ba đường xử lý khác nhau.

- Dựng từng lần thu, trạng thái cuối, nơi phát sinh, giao dịch gốc và khoản hoàn hoặc đảo gắn với nó. Kiểm tra thu nhiều đợt có chủ đích, thanh toán cho nhiều đơn, hoàn thủ công, yêu cầu đang xử lý và tranh chấp có khả năng hoàn chồng.
- Nếu giao dịch chỉ là giữ chỗ, xin thông tin giải tỏa từ bên có thẩm quyền. Nếu hai lần thu thực, tính phần vượt nghĩa vụ và lập nháp trên đúng giao dịch. Nếu đơn đã hủy, kiểm tra nghĩa vụ hoàn do hủy, kể cả hủy từng phần, theo [các nhánh xử lý](decision-review.md).
- Mẫu hỏi cổng cho ORD-00373. “Nhờ xác nhận trạng thái cuối của TXN-000362 và TXN-000363, các yêu cầu đảo hoặc hoàn liên quan, số tiền và mã tham chiếu từng lần, kể cả yêu cầu đang chờ.” Không yêu cầu hoàn tiền ngay trong thư tra trạng thái.
- **Xong** khi phần nghĩa vụ được xử lý có bằng chứng, thông tin khách được cập nhật và phần sổ đối chiếu riêng. Nếu khách tiếp tục phủ nhận, mở nhánh tra cứu. Đừng khởi tạo thêm lần hoàn.

### B. Khách trả thiếu trên QR hay đã trả bằng cách khác?

[Sapo có quy trình nhiều phương thức trong cùng một đơn](https://help.sapo.vn/thanh-toan-nhieu-phuong-thuc). Một khoản chuyển nhỏ hơn giá đơn là tín hiệu để tìm các phần còn lại. Hãy thử ca giả định đơn 500.000 đ, báo có 400.000 đ.

| Phát hiện thêm | Quyết định mới | Việc cần tạo |
|---|---|---|
| Thu ngân có phiếu tiền mặt 100.000 đ đúng đơn và ca | Khách đã trả đủ | Đối chiếu két ca, bổ sung liên kết nếu thiếu |
| Có đặt cọc 100.000 đ từ tuần trước | Kiểm tra cọc thuộc đúng khách, đơn và chưa phân bổ nơi khác | Đề nghị phân bổ, không ghi nhận doanh thu lần nữa |
| Có thỏa thuận công nợ được xác nhận | Phần còn lại là phải thu theo điều khoản | Tạo lịch theo dõi đúng người và ngày |
| Chỉ có ảnh chuyển khoản thứ hai, sao kê bị ngắt | Chưa xác nhận đủ, chưa có căn cứ đòi lại | Tìm nguồn nhận tiền và cập nhật người đang chờ |
| Đủ nguồn, đã loại trừ các nhánh trên và có nghĩa vụ đến hạn | Có căn cứ trình yêu cầu thu phần còn thiếu | Soạn nhắc riêng phần đã xác minh, người duyệt quyết định liên hệ |

**Câu hỏi tiết kiệm việc** là “Phiếu tại quầy có ghi thêm tiền mặt, đặt cọc hoặc bán chịu không?” Chỉ hỏi khi thiếu phiếu, có người biết và câu trả lời thực sự đổi nhánh. Nếu hai đơn cùng số, cùng giờ, khác khách, để chưa phân bổ cho đến khi có khóa phân biệt.

### C. COD giao thành công, hãng nói đã trả, shop chưa thấy

Với ORD-00047, đã thu 436.000 đ, phí 17.540 đ, phần cần truy 418.460 đ. Trong mẫu ORD-00710, 766.000 đ trừ 22.490 đ còn 743.510 đ. Đối chiếu từng hãng theo điều khoản riêng. [GHN mô tả phiên đối soát, chi tiết và cấn trừ](https://ghn.vn/blogs/tin-tuc-ghn/huong-dan-su-dung-tinh-doi-soat-cod-linh-hoat-moi) và [hướng tra khi chưa nhận tiền dù đã chuyển](https://ghn.vn/blogs/tien-thu-ho-cod/toi-chua-nhan-duoc-tien-thu-ho-cod-ma-ghn-da-chuyen-khoan). Không mang quy tắc GHN sang hãng khác.

1. Nếu chưa có phiên, xác nhận đủ điều kiện vào phiên, thời điểm chốt, thay đổi lịch và nơi nhận. Còn đúng lịch thì tự theo dõi, quá mốc có căn cứ thì lập bản hỏi hãng.
2. Nếu có phiên, tính lại chi tiết gồm cả cấn trừ kỳ trước. Phân biệt một đơn bị thiếu trong phiên và cả phiên chưa chuyển. Một phiên đã chuyển có thể không mang số tiền bằng đúng một đơn.
3. Nếu có chứng từ chuyển, so tài khoản đích được phép xem tại thời điểm chuyển, mã tham chiếu, trạng thái trả lại và sao kê đủ kỳ. Sai đích hoặc bị trả về thì hỏi bên chuyển. Đúng đích, đủ kỳ, thiếu báo có thì chuẩn bị tra cứu theo tuyến ngân hàng phù hợp. Nếu sao kê thiếu ngày, lấy ngày thiếu trước.
4. Khi tổng phiên về, vẫn kiểm phân bổ. Ví dụ kỳ vọng hai đơn 400.000 đ và 600.000 đ nhưng nhận chi tiết 350.000 đ và 650.000 đ. Tổng một triệu đúng mà còn hai lệch trái dấu 50.000 đ. Chưa tự đóng từng đơn.

**Bản hỏi hãng khi thiếu mã phiên.** “Vui lòng cho biết vận đơn JNT00000002 nằm trong phiên nào, phần phân bổ sau khấu trừ và mã chuyển nếu đã chi. Shop đang đối chiếu phần dự kiến 418.460 đ.” Chỉ gắn tài liệu tối thiểu theo tuyến đã xác nhận. Nếu đối tác đòi sao kê, chuyển người có quyền rà phạm vi và kênh an toàn. Không để AI tự gửi toàn bộ lịch sử tài khoản.

### D. Sàn nói “đã quyết toán” nhưng chủ cần dùng tiền

[TikTok Shop Việt Nam có bước rút tiền về ngân hàng](https://seller-vn.tiktok.com/university/essay?knowledge_id=10009991). Kiểm riêng từng nền tảng và cấu hình của gian hàng. Đối chiếu số dư đầu, phần được giải phóng, điều chỉnh, hạn chế, lệnh rút và số dư cuối theo cách nguồn định nghĩa để tránh trừ hai lần.

- Nếu đã khả dụng trong ví nhưng chưa rút, giao quản trị gian hàng xem quyền rút, tài khoản đích và lựa chọn lịch rút. Không gửi ngân hàng yêu cầu tìm báo có chưa tồn tại.
- Nếu phần thu đang bị giữ vì đơn khiếu nại, mở đúng vụ có điều kiện giải tỏa. Tách số bị giữ khỏi số có thể dùng. Nếu có lệnh rút, theo mã rút đến báo có hoặc trả lại. Lịch sử rút thành công của tháng trước chỉ hỗ trợ lập kịch bản.
- Nếu đã về ngân hàng và ERP chưa cập nhật, chuyển sang F. **Xong** đối với chủ khi tiền dùng được trước mốc cần chi hoặc đã chọn phương án thay thế. Phần đối soát còn mở vẫn có người phụ trách.

### E. Khoản phạt 15.000 đ đáng khiếu nại hay nên bỏ?

Với ORD-00655, tự ghép dòng phạt với hai mốc giờ ở phần 1, lưu ảnh hoặc nguồn sự kiện được quyền dùng. Tìm hồ sơ trước, điều khoản, đầu mối và hạn. Nếu chưa biết căn cứ thì tạo **bản hỏi căn cứ**, chưa kết luận phạt sai.

> Nhờ xác nhận dòng STL-00513-006 số tiền 15.000 đ trong kỳ STL-00513 áp cho đơn nào và sự kiện nào. Dữ liệu shop đang có ghi nhận giao lúc 10:31:44 ngày 25/09/2026 và mốc đối chiếu 10:51:44. Xin cung cấp thời điểm phía anh/chị ghi nhận, căn cứ áp dụng và hạn phản hồi để shop đối chiếu.

Nếu cổng chỉ nhận mã giao dịch ngoài hệ thống thì thay mã nội bộ bằng trường đối tác xác nhận trước khi xuất. Khi có phản hồi, so lại tiêu chí đúng phiên bản. Nếu đủ căn cứ và còn hạn, trình phản đối với phần tranh chấp cụ thể. Nếu phạt đúng, ghi lý do và tạo việc phòng tái diễn nếu có thể. Nếu hết hạn, ghi điều kiện đã mất và đường xử lý ngoại lệ nếu có.

**Quyết định kinh tế giả định.** 12 phút công với chi phí 90.000 đ/giờ là 18.000 đ. Thu hồi tối đa 15.000 đ không bù công của một phiếu đơn lẻ theo giả định này. Nếu đối tác cho phép gom 10 dòng cùng căn cứ trong 20 phút, chi phí là 30.000 đ trên 150.000 đ đang tranh luận. Hòa vốn ở mức thu thực 20% nếu bỏ qua các chi phí khác. Đó là ngưỡng, chưa phải dự báo thắng. Còn phải cân nhắc quyền lợi, tiền lệ và ảnh hưởng tái diễn. Không tự xóa khoản nhỏ hay bỏ quyền phản hồi thay chủ.

### F. Tiền đã về, sổ sai, cần tìm đúng bước gây lỗi

Tại MCH-005 ShopeeFood, chọn cặp trong STL-01528. ORD-02006 thiếu hoa hồng 15.785 đ nhưng vẫn ghi phần khấu trừ 1.155 đ. ORD-02070 cùng lô ghi được hoa hồng 53.710 đ. Một dòng đúng làm yếu giả thuyết “cả lô không có cột hoa hồng”. Chưa chứng minh lỗi do người nhập hay phần mềm.

- **Sản phẩm bàn giao cho K3** gồm các dòng lỗi, dòng so sánh đã đúng, trường nguồn và trường đích, phiên bản mẫu nhập nếu có, kỳ, người có quyền xử lý. Yêu cầu đúng một dữ kiện tiếp theo là nhật ký hoặc tệp nhập của hai dòng để xác định lệch có trước hay sau khi nhập.
- Nếu file nguồn đã thiếu thì hỏi bên tạo file. Nếu file đủ nhưng bị bỏ khi chuyển đổi thì chạy thử ánh xạ trên bản sao. Nếu ERP đã có chứng từ bù khác thì nối chứng từ trước khi trình sửa. Không nhập lại nguyên lô.
- **Phòng lặp** bằng kiểm tra tổng từng loại phí trước và sau nhập, thử trên lô kế tiếp và lưu danh sách các dòng trước đúng sau phải vẫn đúng. Chỉ đóng việc sửa sau biên nhận và lần đọc lại. Theo dõi tái diễn đến kỳ tiếp theo riêng.
- Với tiền đã nhận nhưng chưa ghi sổ, trường mang tên “có thể thu hồi” ở lớp kỹ thuật phải được trình bày theo nghiệp vụ. Sửa sổ 498.000 đ không làm số dư ngân hàng tăng 498.000 đ.

### G. Ngân hàng đã ghi nợ do tranh chấp, hồ sơ chưa có hạn

Ví dụ ORD-01219 có thu 239.000 đ, tiền thuần 234.794 đ và ghi nợ 339.000 đ sau đó. Chênh 100.000 đ so với số thu gốc cần bảng chi tiết. Không gán là phí phạt theo suy đoán. Kiểm giao dịch gốc, yêu cầu hoàn song song và chứng từ đã gửi.

Mở việc tìm thông báo từ đơn vị chấp nhận thanh toán, lý do, số vụ, hạn kèm múi giờ và yêu cầu chứng cứ. AI đề xuất đoạn trích có vị trí để người phụ trách xác nhận. Hồ sơ về không nhận hàng cần bằng chứng khác hồ sơ thu trùng. [Hướng dẫn chung của Visa](https://www.visa.com/en-us/support/business/dispute-resolution) minh họa vai trò đơn vị chấp nhận thanh toán và chứng từ phản hồi. Dùng thông báo thực tế và điều khoản áp dụng cho vụ cụ thể.

Không đẩy hồ sơ thiếu hạn qua hai người ký rồi mới chặn bàn giao. Nếu thông báo không có hạn rõ ràng, chuyển người phụ trách xác nhận khẩn theo quy trình. Đã nộp thì theo số tiếp nhận. Thắng một phần, bị bác, chờ ghi có và đã ghi có là các kết quả khác nhau. Khi vừa có tranh chấp vừa có yêu cầu hoàn, khóa khả năng bồi hoàn chồng và xin quyết định theo tuyến được phép.

### H. Lệch két lúc giao ca

Ca giả định tồn đầu 1.000.000 đ, bán thu tiền mặt 3.200.000 đ, khách trả nợ cũ bằng tiền mặt 500.000 đ, hoàn tiền mặt 200.000 đ, chi lặt vặt có phiếu 100.000 đ, đã nộp két lớn 3.000.000 đ. Tồn phải bàn giao là 1.400.000 đ. Đếm được 1.300.000 đ. Đang lệch 100.000 đ.

Kiểm đếm lại theo mệnh giá, đúng ngăn và người giữ. Tách phần QR trên hóa đơn hỗn hợp. Kiểm biên nhận nộp két, giao ca chồng giờ, khoản chi bị trùng và sai thời điểm chốt. Nếu tìm thấy thêm một lần nộp két 100.000 đ có bên nhận xác nhận, nối chứng từ để khớp. Nếu chưa rõ, ghi chênh chờ xác minh và hai bên nhận bàn giao hiện trạng. Không tự quy lỗi nhân viên, trừ lương hoặc gửi yêu cầu sang ngân hàng.

## 4. Học từ kết quả để tránh lặp

Mỗi vụ lưu riêng phát hiện ban đầu, giả thuyết bị bác, căn cứ cuối, người xác nhận, số thực thu hoặc hoàn, thời gian làm việc, thời gian chờ, quyết định phòng ngừa và ngày kiểm lại. Cho phép “chưa xác định”. Hồ sơ quá hạn, người dùng không muốn theo tiếp, đối tác bác và sai dữ liệu là bốn nhãn khác nhau.

Khi phát hiện mẫu lặp, đếm đơn và lô độc lập trên số đủ điều kiện, dùng ngày liên quan đến nguyên nhân. Với phí dùng ngày hiệu lực theo hợp đồng, với nhập sổ dùng lần nhập, với COD dùng phiên đến hạn. Tìm một dòng tương tự nhưng không lỗi trước khi gợi ý sửa. Một quyết định đúng ở một cửa hàng chỉ là gợi ý cần xác minh ở cửa hàng khác, không được chuyển dữ liệu riêng của họ cho nhau.

[Đánh giá những đầu ra Finora đang tạo và các phép thử](agent-acceptance.md)
