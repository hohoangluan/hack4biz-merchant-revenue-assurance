# Finora | Đối soát doanh thu theo đơn

**Tài liệu yêu cầu nghiệp vụ · VPBank Hack4Biz · Chủ đề 2 · 13/12/2026**

Khi sàn chuyển một khoản gộp vào ngân hàng, số tiền trên sao kê trả lời được câu hỏi “đã về bao nhiêu?”, nhưng không trả lời được “đơn nào đã được trả đủ?”. Kế toán cần biết phải đối chiếu thêm chứng từ nào trước khi đòi đối tác, đề nghị hoàn cho khách hoặc quyết định chờ.

### Quyết định đề nghị VPBank

[GIẢ THUYẾT] Thử nghiệm có kiểm soát với SME bán lẻ có kế toán, bán qua nhiều kênh và nhận quyết toán từ nhiều bên. Chưa có cơ sở phê duyệt triển khai diện rộng. Ưu tiên đơn trên sàn và đơn tự bán có thu hộ; giữ POS/chuyển khoản làm đối chứng trong cùng doanh nghiệp.

[THIẾT KẾ] Finora là công cụ của kế toán và chủ doanh nghiệp. Hệ thống tính số phải nhận theo hợp đồng, nối chứng từ tới báo Có và sổ; AI hỗ trợ điều tra và soạn hồ sơ. Người có thẩm quyền quyết định. **Finora không giữ tiền, không tự gửi yêu cầu, không hoàn tiền và không ghi sổ.**

### Cách đọc hồ sơ

| Nhãn | Được phép kết luận |
|---|---|
| [NGHIÊN CỨU] | Nguồn ngoài có phạm vi và ngày; mã N01… dẫn tới danh mục cuối tài liệu. Không quy đổi tỷ lệ mẫu thành tỷ lệ thị trường. |
| [PHỎNG VẤN] | Tóm tắt của chủ dự án về một buổi trao đổi với người làm ngân hàng ngày 13/12/2026; không có biên bản hay bản chép lời. Không phải khảo sát merchant. |
| [BTC] | Yêu cầu cuộc thi, hành trình tham chiếu hoặc ghi chú thực hành ngân hàng; không phải kết quả nghiên cứu thị trường. |
| [GIẢ THUYẾT] / [THIẾT KẾ] | Điều cần kiểm chứng trong pilot / quyết định của đội có thể kiểm tra bằng tiêu chí nghiệm thu. |

## 01. Thị trường và lý do cần giải trình dòng tiền

[NGHIÊN CỨU] Có hai quần thể cần phân biệt. Doanh nghiệp là điểm xuất phát để chọn SME có kế toán. Hộ kinh doanh là nhóm chịu tác động rõ của thay đổi thuế, nhưng không tự động là khách hàng trả phí có đủ chứng từ và người duyệt.

| Bằng chứng tại Việt Nam | Ý nghĩa với Finora | Không được suy ra |
|---|---|---|
| N01 · Cuối 2024 có 562.521 DN siêu nhỏ, 223.290 nhỏ, 30.746 vừa hoạt động có kết quả SXKD. Cộng ba nhóm: 816.557 DN, mọi ngành. | Là khung tham chiếu quốc gia, trước khi lọc bán lẻ, kênh và năng lực kế toán. | Không phải số merchant phục vụ được hay tệp khách VPBank. |
| N02 · Chính phủ nêu hơn 5 triệu hộ kinh doanh đang hoạt động (05/2025). | Đây là nhóm pháp lý khác; cần luồng chứng từ, giá và phân quyền phù hợp. | Không cộng cơ học hộ và SME, không quy đổi hộ thành số cửa hàng trực tuyến. |
| N03 · Bộ Công Thương ước quy mô TMĐT 2025 khoảng 31 tỷ USD, tăng 25,5%. | Khối lượng bán hàng trực tuyến tạo nhu cầu kết nối giữa nguồn ghi đơn và nguồn trả tiền. | GMV không phải tiền vào ngân hàng, càng không phải số tiền trả thiếu. |

### Thuế thay đổi câu hỏi của người ghi sổ

[NGHIÊN CỨU] N04–N06: từ 01/01/2026, hộ/cá nhân kinh doanh không áp dụng phương pháp khoán. Việc xác định, khai đúng doanh thu theo trường hợp áp dụng đòi hỏi giải thích được số bán, trả hàng và các khoản thu không phải doanh thu. Điều 6 NĐ 254/2026 nêu hộ/cá nhân có doanh thu năm trên 1 tỷ đồng hoặc bán tài sản phải đăng ký quyền sở hữu, quyền sử dụng thuộc diện áp dụng HĐĐT theo quy định. Bán trực tiếp cho người tiêu dùng trong ngành thuộc diện áp dụng dùng hóa đơn từ máy tính tiền kết nối cơ quan thuế, có ngoại lệ khi đã đăng ký loại HĐĐT phù hợp. Không phải mọi hộ đều phải mua máy tính tiền. Khi triển khai cần kiểm ngành bán và đăng ký hóa đơn của từng hộ.

[BTC] Phụ lục C kết thúc ở báo cáo và thuế. [THIẾT KẾ] Điểm dừng của Finora là bảng giải thích chênh lệch cho kế toán. Một khoản sàn chuyển đã trừ phí không thay thế doanh thu bán hay hóa đơn; một khoản chủ nộp vào tài khoản không tự trở thành doanh thu. Không cung cấp dịch vụ kê khai thuế.

## 02. Kênh bán, cách trả tiền và phí thay đổi

[NGHIÊN CỨU] Cần phân biệt **nơi phát sinh đơn**, **cách khách trả tiền** và **bên quyết toán**. Một người xem video có thể mua trên sàn hoặc đặt trực tiếp; cùng là COD nhưng bên giữ hợp đồng và bảng kê có thể khác nhau. Đếm các lớp này như các thị phần độc lập sẽ đếm trùng.

| Quan sát có nguồn | Quyết định nghiệp vụ |
|---|---|
| N07 · H1/2026: GMV bốn sàn 264,8 nghìn tỷ đồng, tăng 19% cùng kỳ. Shopee 54,5%, TikTok Shop 43,4% **trong bốn sàn được đo**. N08 · Giao dịch bán qua video tại Việt Nam tăng 60% so cùng kỳ (báo cáo 2025). | Ưu tiên kiểm bảng kê hai sàn trước. Không cộng số giao dịch video vào GMV sàn; không hiểu đây là tỷ lệ SME bán đa kênh. |
| N09 · Trong khảo sát người mua, tỷ lệ ưu tiên COD từ 86% năm 2019 xuống 78% năm 2020. N10 · Năm 2025, Worldpay ước tiền mặt/COD khoảng 16% **giá trị** chi tiêu TMĐT Việt Nam. | COD vẫn đáng kiểm riêng. Hai nguồn không cùng mẫu số; không vẽ đường xu hướng 86% → 16%. Chuỗi tỷ trọng **số đơn** COD toàn quốc đến 2026: chưa tìm thấy. |
| N11 · Mười tháng 2025, NAPAS ghi nhận 3,6 tỷ giao dịch **chuyển tiền** VietQR, số lượng tăng hơn 52%. | Dùng QR định danh theo đơn để giảm công ghép ở kênh trực tiếp; QR chuyển tiền không đồng nghĩa giao dịch mua hàng. |

### Vì sao cần phiên bản điều khoản thay vì một cột “% phí”

| Thay đổi đã công bố | Hệ quả khi kiểm lô |
|---|---|
| Shopee · Maybank ghi nhận hoa hồng từ 4% lên 5% vào 07/2024; từ 01/07/2025 có phí hạ tầng 3.000 đ/đơn theo đại diện Shopee (N12, N13). | Phân biệt phần trăm với phí cố định. Không lấy mức lịch sử làm giá của mọi shop. |
| TikTok Shop · Phí giao dịch 6% áp dụng từ 09/05/2026 cho đơn thuộc chính sách; công thức xét chiết khấu nền tảng và hoàn tiền (N14). | Phải biết ngày áp dụng và cơ sở tính; không lấy số tiền người bán thực nhận để nhân phí lần nữa. |
| Lazada · Từ 26/05/2026, phí xử lý tăng từ 5% lên 6% gồm VAT, kèm phí hạ tầng 3.000 đ/đơn thành công (N15). | Kiểm loại đơn và điều kiện ghi nhận trước khi kết luận sàn trả thiếu. |

## 03. Phân khúc thử nghiệm và cách ước lượng

[NGHIÊN CỨU] N36: trong khảo sát bán lẻ 2024 của Sapo, 55,7% **nhóm nhà bán hàng có doanh thu tăng** kinh doanh đa kênh; số gian hàng sàn kết nối qua Sapo tăng 137% so với 2023. Đây là hai mẫu số khác nhau. Chúng củng cố lựa chọn tìm merchant đa kênh, không chứng minh đa kênh gây tăng doanh thu hoặc 55,7% khách VPBank đủ điều kiện.

[GIẢ THUYẾT] Khách đầu tiên là **SME bán lẻ có người làm kế toán**, vận hành ít nhất hai kênh bán, nhận tiền từ ít nhất hai đối tác quyết toán, sẵn sàng giao bộ chứng từ cùng kỳ. Đơn vị tuyển và tính phí là một merchant/doanh nghiệp, không phải một tài khoản ngân hàng, cửa hàng, gian hàng hay người dùng. Chủ DN là người quyết định mua; VPBank là bên đề xuất đầu tư và tiếp cận khách hàng.

| Ưu tiên | Lý do chọn hoặc hoãn | Cách sàng lọc trước khi kết nối |
|---|---|---|
| Trước: Shopee/TikTok và web/đơn chốt qua mạng xã hội dùng COD hoặc cổng thẻ. | Phí và hoàn trên sàn; tiền COD do bên thứ ba thu; tiền chuyển gộp khác tiền từng đơn (N07–N08, N12–N16). | Xin một kỳ có mã đơn, bảng kê chi tiết, điều khoản còn hiệu lực, báo Có và trích sổ. Không yêu cầu dữ liệu khách mua để sàng lọc. |
| Đối chứng: tại quầy, QR/chuyển khoản hoặc thẻ POS của cùng merchant. | Một khoản chuyển có mã riêng có thể gạch nợ đơn ngay; lô thẻ vẫn cần kiểm phí. Đây là phương án thay thế rẻ hơn nếu đơn giản là thiếu mã định danh. | Hỏi có QR động/VA chưa, có tái sử dụng mã và cần đối soát với bao nhiêu bên. |
| Hoãn: hộ chỉ thu tiền mặt, merchant một kênh hoặc không có người kiểm soát sổ. | Áp lực thuế là có thật nhưng chưa chứng minh nhu cầu trả phí và khả năng vận hành luồng duyệt. | Ghi lý do không đủ điều kiện, không loại khỏi nghiên cứu nhu cầu dài hạn. |

### Từ quy mô quốc gia đến tệp có thể tiếp cận

[NGHIÊN CỨU] N17: Khối SME VPBank phục vụ khoảng **200.000 doanh nghiệp** (BCTN 2025, tr. 30–31). [GIẢ THUYẾT] Kịch bản cơ sở của workbook: 200.000 × 15% bán lẻ × 20% hoạt động đa kênh × 50% có kế toán và đủ dữ liệu = **3.000**. Các tỷ lệ có điều kiện, không phải số quan sát từ CRM. [BTC] Áp dụng 20% / 50% / 80% cho ra 600 / 1.500 / 2.400 merchant hoạt động theo năm; không cộng thành số khách riêng biệt.

[GIẢ THUYẾT] RM khử trùng theo pháp nhân, kiểm từng điều kiện, ghi cả số từ chối và lý do; tuyển 12 SME tự nguyện cho pilot theo slide 10. Chưa tìm thấy số SME trên toàn quốc đồng thời thỏa mọi bộ lọc; không công bố SAM quốc gia.

## 04. Vấn đề nghiệp vụ và bằng chứng về công việc

**Vấn đề cần giải quyết:** Khi đơn, bảng kê và tiền về nằm ở ba nơi, kế toán không biết ngay khoản lệch là tiền còn trong hạn, tiền đối tác giữ quá hạn, tiền khách bị thu thừa hay chỉ là sổ ghi sai. Bốn trường hợp cần bốn quyết định khác nhau. Báo động chung “thiếu tiền” có thể khiến cửa hàng vừa đòi sai bên, vừa bỏ sót nghĩa vụ với khách.

[NGHIÊN CỨU] N18: nghiên cứu có chủ đích tại 80 SME thương mại thời trang/thực phẩm chức năng ở Hà Nội và TP.HCM ghi nhận 42,0% gặp khó khi đối chiếu doanh thu Shopee/TikTok, 53,0% thiếu chứng từ nền tảng. Đơn vị là **doanh nghiệp trong mẫu**, không phải đơn sai. N19: mô tả việc làm của một nhà tuyển dụng tách đối soát đơn/phí với kiểm tiền rút từ ví về ngân hàng. Hai nguồn xác nhận có công việc này, không cho biết mỗi kế toán mất bao nhiêu giờ.

[PHỎNG VẤN] Theo bản tóm tắt của chủ dự án ngày 13/12/2026, người làm ngân hàng mô tả việc truy tiền qua nhiều hệ thống, khó xác định số và ngày phải nhận, nguyên nhân, người phải làm tiếp; kinh nghiệm có thể mất khi kế toán nghỉ việc. **Không có biên bản hay bản chép lời**; không trích nguyên văn và không coi đây là ý kiến đại diện của khách hàng VPBank.

| Mã vấn đề | Điều cần phân biệt, căn cứ | Kiểm chứng tại merchant |
|---|---|---|
| P1 · Quyền hưởng và hạn | [BTC] Phụ lục C; [NGHIÊN CỨU] N14–N16. Giao xong không có nghĩa tiền đã tới hạn; GHN từng ngừng chuyển COD trong kỳ nghỉ. | Đi theo một lô từ đơn đến sao kê, đánh dấu ngày đã giao, đã thu, đến hạn, ghi Có. |
| P2 · Tiền của ai? | [BTC] Ghi chú ngân hàng: thu trùng, hủy chưa hoàn là nghĩa vụ với khách. Tổng lô không cho biết chủ sở hữu của từng khoản. | Kế toán kiểm một trường hợp có hoàn và một lô đã trả đủ; ghi độc lập số gross và net. |
| P3 · Ai xử lý? | [PHỎNG VẤN] Khó tìm bên phụ trách và kinh nghiệm vụ tương tự. [BTC] Hồ sơ thẻ và COD đi hai tuyến khác nhau. | Ghi số lần hỏi lại, chứng từ thiếu, người nhận và lý do đóng trong một chu kỳ. |
| P4 · Quyết định của chủ và ngân hàng | [GIẢ THUYẾT] Người mua chỉ trả phí nếu thấy được hàng đợi, chứng cứ và lợi ích sau phí. | Phỏng vấn người ký riêng với người dùng; thử đề nghị có trả phí, không dùng ý định miệng làm doanh thu. |

## 05. Người dùng, người mua và bên nhận hồ sơ

| Bên liên quan và căn cứ | Quyết định / nhu cầu | Đầu ra và giới hạn quyền |
|---|---|---|
| Kế toán · người dùng chính [PHỎNG VẤN], N18–N19 | Bắt đầu từ khoản nào? Chứng từ còn thiếu ở đâu? Có thể bàn giao hồ sơ cho người khác không? | Hàng đợi, hạn, tiền gross/net, liên kết chứng từ và người chịu trách nhiệm. Được phản bác nhận định; không biến lời xác nhận thành báo Có. |
| Chủ SME · người mua [PHỎNG VẤN] [GIẢ THUYẾT] | Biết tiền nào đang về, tiền nào thực sự cần hành động; có ký phương án, đổi kênh hoặc cho dùng dữ liệu không? | Tổng quan, hộp duyệt và so sánh gồm cả phương án giữ nguyên. Quyền chia sẻ tách khỏi quyết định ký; kiểm vai trò bằng pilot. |
| RM / dịch vụ merchant VPBank [BTC], N17, N20 | RM tuyển merchant tự nguyện; bộ phận thanh toán xác minh phía ghi Có hoặc tiếp nhận tranh chấp thẻ khi VPBank là acquirer. | Mẫu hồ sơ tối thiểu và chỉ số ticket, số dư tăng thêm. Không có màn hình mặc nhiên đọc sổ hoặc hồ sơ của mọi merchant. |
| Sàn, hãng vận chuyển, cổng/ví, ngân hàng thanh toán [BTC], N16, N21 | Là **bên nhận hồ sơ**, không phải người mua. Cần mã tham chiếu, khoản yêu cầu, kỳ quyết toán, căn cứ hợp đồng và người liên hệ. | Chỉ nhận phần liên quan. Với COD/sàn ngoài ngân hàng, merchant đứng tên tra soát; ngân hàng hỗ trợ chuẩn bị chứng cứ, không hứa thu thay. |
| Khách mua [BTC]; pháp chế và vận hành ngân hàng [NGHIÊN CỨU] N22–N26 | Khách cần lấy lại khoản bị thu thừa và không lộ danh tính. Pháp chế xác định căn cứ xử lý, thời hạn, tuyến khiếu nại. | Không yêu cầu khách mở Finora. Tối thiểu hóa thông tin chuyển ra ngoài; người xử lý ngân hàng dùng quy trình có thẩm quyền. |

### Vì sao VPBank nên sở hữu dịch vụ, không sở hữu mọi dữ liệu

[NGHIÊN CỨU] N17, N20: VPBank có tệp SME và dịch vụ chấp nhận thanh toán, thấy báo Có trên tài khoản mình quản lý. [BTC] Ngân hàng không thấy đầy đủ đơn, phí sàn, ví hoặc sổ merchant; muốn nối phải có thỏa thuận với nhà bán/phần mềm và quyền truy cập phù hợp. [GIẢ THUYẾT] Hồ sơ đủ chứng cứ có thể giảm công xử lý ticket; tiền về tài khoản có thể làm tăng CASA. Đo **số dư tăng thêm**, không lấy toàn doanh số làm tiền gửi hay thu nhập.

## 06. Khi nào cần Finora thay vì công cụ hiện có?

[NGHIÊN CỨU] Đối chiếu tài liệu công khai của nhà cung cấp, tra 13/12/2026. Đây là mô tả năng lực, **không phải thử nghiệm so sánh sản phẩm**. Không kết luận một tính năng không tồn tại chỉ vì tài liệu được dẫn không nhắc tới.

| Giải pháp | Đã giải quyết phần nào | Tình huống cần kiểm thêm |
|---|---|---|
| KiotViet, Sapo · N27–N28 | Đối chiếu hoàn/phí và tiền về ví sàn; Sapo có danh sách Shopee chưa trả, quá hạn hoặc chênh. | Nếu chỉ cần so đơn Shopee với tiền vào ví, dùng công cụ hiện có trước. Khi rút ví, ai nối khoản gộp với sao kê và sổ? |
| MISA, Haravan · N29–N30 | MISA đồng bộ đơn và chứng từ bán/trả; Haravan theo dõi thu hộ COD và xác nhận đối soát. | Chứng từ bán và trạng thái hãng chuyển không thay thế chứng cứ tiền thực đến. Có tái tính nghĩa vụ bằng phiên bản phí đúng ngày không? |
| Base Bankfeeds · N31 | Tập hợp giao dịch ngân hàng để nối với nghiệp vụ nội bộ. | Thấy tiền cuối chuỗi nhưng cần thêm chi tiết lô, mã đơn và điều khoản khấu trừ. |
| Casso, SePay, payOS · N32–N34 | Webhook/báo giao dịch hoặc VA để nhận diện tiền chuyển khoản. | Nếu có mã duy nhất, đây là phương án gọn cho chuyển khoản. Không suy ngược một khoản thanh toán gộp ra nhiều đơn chỉ từ báo Có. |
| VPBank và ngân hàng khác · N20, N35 | MerchantQR hoặc VA giúp nhận dạng thu trực tiếp; POS/SmartPOS, SoftPOS và EcomPay phục vụ các điểm chấp nhận phù hợp. | Không thay bên giữ tiền của sàn/hãng. Khi cân nhắc đổi, cần báo giá, lịch ghi Có và chi phí chuyển đổi thực tế. |

[GIẢ THUYẾT] Giá trị khác biệt chỉ xuất hiện nếu Finora **nối đa kênh theo đơn, tính theo hợp đồng đúng kỳ, giải thích bằng chứng và theo hồ sơ qua phê duyệt tới kết quả**. Kiểm trên cùng một bộ chứng từ với Excel/phần mềm hiện tại: hai quy trình có kết luận cùng đúng không, cần bao nhiêu phút và ai có thể tái dựng quyết định? Nếu công cụ đang dùng đủ và nhanh hơn, không đề xuất mua thêm Finora.

## 07. As-Is | Đối soát trước Finora

[BTC] Phụ lục C là hành trình tham chiếu, không phải biên bản quan sát tại VPBank. [GIẢ THUYẾT] Sơ đồ mô tả merchant có kế toán gom chứng từ thủ công; phân quyền ký thực tế cần khảo sát tại từng doanh nghiệp.

![Luồng As-Is: chứng từ phân tán, kế toán ghép thủ công, người có thẩm quyền quyết định](../submission/diagrams/business-flow-as-is.png)

[GIẢ THUYẾT] Điểm dễ nhầm: tổng lô đúng không bảo đảm từng khách trả đúng; hãng báo đã giao không đồng nghĩa đã ghi Có. Khi thiếu chứng từ, kế toán phải quay lại đúng bên giữ bảng kê. Không giả định số giờ lao động hiện tại.

[NGHIÊN CỨU] N16, N18–N19 củng cố hai bước trong hành trình: chờ đúng kỳ chuyển và truy giữa bảng kê với sao kê. Điểm quyết định cuối không phải “đã gửi email” mà là có chứng từ mới để xác nhận số tiền hoặc điều chỉnh sổ.

## 08. To-Be | Từ chứng từ đến quyết định

[THIẾT KẾ] Luồng chính đi qua Bàn đối soát; chủ DN vào Hộp duyệt, Kênh thu tiền và Quyền dữ liệu. Mũi tên thể hiện bàn giao trách nhiệm, không phải lệnh chuyển tiền.

![Luồng To-Be: engine tính, AI điều tra và soạn, người có tên duyệt, đối tác chỉ được mô phỏng](../submission/diagrams/business-flow-to-be.png)

[THIẾT KẾ] Không đủ căn cứ: yêu cầu bảng kê hoặc báo Có còn thiếu rồi tính lại; chưa đến hạn: chỉ hẹn kiểm. Đề xuất bị trả lại hoặc phiên bản thay đổi phải lập lại, không tái dùng chữ ký. Consent là quyết định độc lập: từ chối không cản trở đối soát nội bộ.

[THIẾT KẾ] Kế toán bàn giao hồ sơ đúng đối tác sau khi đủ duyệt. Chủ DN dùng báo cáo theo kênh để quyết định giữ hoặc đổi phương thức thu. Nếu kết quả mới không khớp hồ sơ, kế toán mở lại; chỉ ghi thu hồi đối với khoản bù đủ chứng cứ.

## 09. Yêu cầu MoSCoW và truy vết

[THIẾT KẾ] Must chặn nghiệm thu nếu thiếu; Should là cải thiện nghiệp vụ sau khi luồng an toàn đạt; Could chỉ thử trong pilot; Won’t được giữ ngoài MVP. Mã P trỏ tới vấn đề tại §04; mã UC trỏ tới điều kiện đạt ở §13–15. Mỗi hàng mô tả đầu ra mà người dùng kiểm được, không chỉ tên màn hình.

| Mã / ưu tiên | Vấn đề → đầu ra cần có | Module MVP / điểm chạm | Điều kiện nghiệm thu |
|---|---|---|---|
| BR-01 Must | P1 · Số net và hạn theo điều khoản đúng ngày; không tự điền ngày khi chưa thu. | C01/C02/C12 · dự báo theo đơn | UC-A, C; so riêng số và ngày trong bài kiểm chuẩn. |
| BR-02 Must | P1/P2 · Truy đơn tới bảng kê, báo Có và sổ; nêu khóa mâu thuẫn và căn cứ còn thiếu. | C02 · đối chiếu và chẩn đoán | UC-A–D, H; mở lại được từng bản ghi. |
| BR-03 Must | P2 · Ưu tiên nghĩa vụ với khách, tách gross phải hoàn khỏi net merchant. | C02/C05 · hàng đợi và nháp | UC-B: đúng người thụ hưởng và số gross. |
| BR-04 Must | P1/P3 · Chỉ đòi net COD quá hạn; còn trong hạn chỉ hẹn kiểm. | C05/C06 · xử lý và theo dõi | UC-A và C cho hai kết quả trái ngược. |
| BR-05 Must | P3 · AI điều tra/soạn có dẫn chứng; không được thay số, ngày hay quyền ký. | C03–C05 · bàn đối soát | UC-D, H; bác đầu ra sai, dùng phương án theo luật. |
| BR-06 Must | P2/P3 · Duyệt đúng bản, đủ người; phân biệt tiền tự về và bù sau can thiệp. | C11/C06 · hộp duyệt, nhật ký | UC-E; không bàn giao khi thiếu chữ ký. |
| BR-07 Must | P4 · Phân tích theo kênh và so giữ/đổi, nêu phương án VPBank gần nhất. | C02/C07/C08 · kênh thu tiền | UC-F: có mẫu số, điều kiện đảo quyết định. |
| BR-08 Must | P4 · Cách ly merchant, kiểm mục đích và cho thu hồi đồng ý. | C11 · quyền dữ liệu | UC-G, H: từ chối truy cập sai phạm vi. |
| BR-09 Should | P3 · Tìm vụ lặp và chứng cứ gốc để bàn giao tri thức. | C14 · hồ sơ tương tự và cảnh báo | UC-I: hai căn cứ độc lập, không nhân đôi số tiền. |
| BR-10 Could | P4 · Đo công thao tác thực và khả năng dùng lại thời gian. | Nhật ký pilot, không phải tính năng tự đo | Kế toán đối chiếu theo lô cùng loại (§17). |
| BR-11 Won’t | P2/P4 · Không có lệnh tài chính thật, chấm điểm vay hay quản lý két. | Ranh giới hệ thống, không có module thực thi | UC-E, G; kiểm payload và nhật ký bàn giao. |

## 10. Quy tắc tính tiền và ghép chứng từ

[BTC] Phụ lục A ràng buộc phép tính trong cuộc thi. Cấu hình thị trường muốn thay biểu phí hoặc lịch phải có hợp đồng đúng bên, phiên bản và ngày hiệu lực; không đưa mức N12–N15 vào tính mặc định. Một điểm cơ bản (bp) bằng 0,01%.

| Căn cứ | Giá trị, phương pháp | Vì sao / khi không đủ dữ liệu |
|---|---|---|
| [BTC] Phụ lục A; `forecast.py` | Cơ sở bán = GMV − giảm của merchant. Net = cơ sở bán + trợ giá nền tảng + ship khách trả − phí xử lý − hoa hồng − khấu trừ − ship merchant chịu. | Tách trợ giá, phí và ship, không nhầm GMV với tiền sẽ về. Dùng hợp đồng của merchant và đối tác tại ngày hiệu lực. |
| [BTC] Phụ lục A; `common/money.py` | Phí % và phí thanh toán sàn tính trên tiền khách trả; cộng phí cố định. Hoa hồng/khấu trừ trên cơ sở bán. Làm tròn từng khoản tới đồng gần nhất, nửa đồng làm tròn lên. Khấu trừ 150 bps của hộ trên sàn là điều khoản Phụ lục A. | Tránh sai số khi cộng rồi mới làm tròn; không suy ra thuế suất thực tế. Rail thẻ theo phí quan sát; không nhận diện được thì dùng nội địa để ước tính, không coi là rail đã xác minh. |
| [BTC] Phụ lục A; `forecast.py` | Từ giờ giao dịch; tại/sau giờ chốt hợp đồng hoặc ngày nghỉ thì chuyển sang ngày làm việc sau, rồi cộng SLA. Lịch thứ Hai–Sáu trừ 02/09/2026. COD từ giờ đặt, cộng 7 ngày làm việc; ân hạn 1 ngày làm việc. | So ngày chốt với hạn có ân hạn bằng dấu >. Không có lần thu tiền (capture) thành công hoặc xác nhận đã thu COD thì không tự gán ngày nhận. COD đòi net, không đòi gross. |
| [THIẾT KẾ] `matching.py`; `EngineConfig` | Ghép trong merchant: tham chiếu cổng khớp duy nhất với mã kênh ưu tiên hơn mã đơn OMS; lưu cả liên kết xung đột. Dòng lô theo mã giao dịch rồi mã kênh; lô–báo Có theo `bank_reference = end_to_end_id` duy nhất. | Cùng số tiền không chứng minh cùng đơn. Điều chỉnh không có ref đơn ở cấp kỳ; khóa mơ hồ chuyển xác minh, không suy từ lời mô tả hay vị trí dòng. |
| [THIẾT KẾ] `matching.py`, `context.py` | Chuyển khoản trực tiếp: sai số tiền 0 VND; ngày hạch toán trong khoảng từ ngày khởi tạo đến +5 ngày lịch, gồm hai đầu. Khi trùng, xét tên chuẩn hóa và yêu cầu duy nhất hai chiều. | Cửa sổ cho độ trễ ghi Có nhưng hạn chế ghép nhầm. Không có ứng viên duy nhất: không phân bổ. Đây không phải SLA hoặc dung sai đồng loạt cho mọi kênh. |
| [THIẾT KẾ] `diagnosis.py`, `analytics.py` | Tách phải thu thiếu, nhận dư, nghĩa vụ với khách, đang về và chỉ lệch sổ. Tuổi nợ theo nhóm 0–5, 6–20, trên 20 ngày; giữ nhóm không rõ khi cần. | Không bù trừ tiền khách với thiếu merchant. Tách vốn chủ, lãi, phí ngân hàng khỏi thu bán; giữ mẫu số riêng khi tính tỷ lệ theo lượng và giá trị. |

[THIẾT KẾ] Tỷ lệ khớp theo số lượng = số capture đã khớp / số capture; theo giá trị dùng tổng tiền tương ứng. Phí hiệu dụng = phí quan sát / cơ sở phí × 10.000 bps; công bố số quan sát, không hiển thị tỷ lệ khi mẫu số bằng 0. Luôn đọc tốc độ ghi Có cùng số dư quá hạn còn mở.

## 11. Ngưỡng cảnh báo và chốt phê duyệt

[THIẾT KẾ] Bảng là cấu hình thực trong `src/backend/policy_catalog/parameters.py`. Nguồn P0 = `p0-foundation.md`, item 8; R = `2026-12-12-recovery-real-process-design.md`, §7.1. C12 cung cấp dữ liệu chính sách; chỉ C11 quyết định ai được ký.

| Tham số · nguồn | Giá trị | Lý do / giới hạn |
|---|---|---|
| recurring_min_cases · P0 | 2 hồ sơ độc lập | Cùng mã, đối tác chịu trách nhiệm và bước; một sự cố không thành mẫu lặp. |
| recurring_window_days · P0 | 30 ngày | Chỉ phản ánh vận hành gần đây, không mang cảnh báo cũ sang kỳ mới. |
| concentration_min_n · P0 | 10 đơn | Không phát cảnh báo tập trung trên nhóm quá nhỏ. |
| concentration_wilson_z · P0 | 1,96 | Dùng cận dưới khoảng Wilson hai phía 95%, giảm nhiễu của ước lượng điểm. |
| concentration_rule · P0 | `wilson_lower_bound_gt_overall_rate` | Chỉ báo khi cận dưới tỷ lệ ngoại lệ kênh cao hơn tỷ lệ chung merchant. |
| major_amount_vnd · P0 | ≥ 1.000.000 VND | Gắn cờ mức ảnh hưởng đáng xem; khác dấu > của ngưỡng duyệt. |
| major_includes_customer_money · P0 | true | Tiền của khách cần xem dù dưới ngưỡng tiền. |
| history_cutoff · P0 | 31/10/2026 | Chốt tập lịch sử để không dùng tương lai; không thay ngày chốt BTC. |
| similar_case_k · P0 | Tối đa 5 hồ sơ | Hạn chế số hồ sơ tương tự đưa ra; tương tự không đồng nghĩa cùng nguyên nhân. |
| annual_cost_of_capital · P0 | 12%/năm | Giả định chi phí vốn cho mô phỏng, không phải lãi suất thực trả. |
| chargeback_assumed_response_business_days · R | 5 ngày làm việc | Chỉ đếm ngược rủi ro khi thiếu hạn từ đơn vị thanh toán; không phải SLA cam kết. |

[BTC] [THIẾT KẾ] `governance/approval.py`: mọi hành động cần người có tên. Nếu số tiền đề xuất >1.000.000 VND **hoặc** đề xuất đổi sổ ở bất kỳ giá trị nào: kế toán ký trước; chủ DN hoặc kế toán khác ký sau. Đúng 1.000.000 VND, không đổi sổ: một người có quyền. AI không giữ vị trí ký. Theo dõi thuần túy không gửi yêu cầu và không cần chữ ký.

[THIẾT KẾ] Phạm vi vai trò: một chữ ký có thể là chủ hoặc kế toán của đúng merchant. Hai chữ ký: bước một bắt buộc là kế toán; bước hai là chủ hoặc kế toán **khác tài khoản**. Từ chối chấm dứt bản đề xuất đó; bản thay thế không thừa hưởng chữ ký. Quyết định phải gắn phiên bản đang hiệu lực.

## 12. Pháp lý, thời hạn và thẩm quyền xử lý

[NGHIÊN CỨU] Phân biệt **ngày đối tác phải chuyển tiền** với **hạn gửi tra soát**, **hạn tổ chức thanh toán trả lời** và **hạn phản biện thẻ**. Bốn mốc có thể cùng xuất hiện trên một hồ sơ nhưng khác người chịu trách nhiệm. Thời hạn theo luật không phải ngày ngân hàng cam kết ghi Có cho từng kênh.

| Căn cứ và phạm vi | Kiểm soát cần có | Trường hợp không được làm |
|---|---|---|
| N22–N25 · Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 hiệu lực 01/01/2026. NĐ 13/2023 là khung tiền nhiệm; NĐ 356/2025 hiệu lực cùng ngày với Luật, có điều khoản chuyển tiếp. NĐ 392/2026 sửa một số thủ tục từ 15/11/2026. | Ghi mục đích, quyền và phạm vi dữ liệu; che tên, điện thoại, địa chỉ khách trước prompt, log và hồ sơ gửi ngoài khi không cần. Hồ sơ và tri thức chỉ trong một merchant. | Không coi một ô đồng ý là căn cứ đầy đủ cho mọi xử lý. Không dùng doanh thu đã xác minh để chào dịch vụ/tài trợ khi chưa có quyết định riêng. Pháp chế kiểm lưu giữ, nhà xử lý và chuyển dữ liệu trước pilot thật. |
| N26 · NHNN, Điều 6 văn bản hợp nhất 75/VBHN-NHNN. Với dịch vụ thanh toán thuộc phạm vi: thời hạn cho khách đề nghị tối thiểu 60 ngày từ giao dịch; trả lời hoặc xử lý theo thỏa thuận nhưng tối đa 30 ngày làm việc từ tiếp nhận. | Ghi sự kiện giao dịch và tiếp nhận riêng. Khi đủ điều kiện bồi hoàn, tối đa 5 ngày làm việc kể từ thông báo kết quả; khi chưa xác định lỗi sau hạn xử lý, 15 ngày làm việc tiếp theo để thỏa thuận. | Không hứa ai khiếu nại cũng được hoàn, không gán thời hạn này cho mọi tranh chấp thương mại, COD hay chargeback. |
| [BTC] Phụ lục C; N16, N21 · COD theo hợp đồng vận chuyển; giấy phép trung gian thanh toán là vấn đề pháp lý riêng. | Hãng cung cấp xác nhận đã thu, bảng chuyển tiền và mã đối soát. Kế toán merchant liên hệ hãng khi có bằng chứng quá hạn; đối chiếu tiếp báo Có. | Không coi tiền hãng đang giữ là tiền gửi bảo đảm tại VPBank. Không quy một lịch chuyển của GHN cho mọi hãng hoặc mọi hợp đồng. |
| [BTC] Ghi chú về tranh chấp thẻ | Acquirer xử lý phần thuộc ngân hàng; người bán chuẩn bị chứng cứ. Lưu reason code, hạn phản hồi riêng và nguồn thông báo. Không có hạn: dùng cảnh báo rủi ro tại §11. | Không tự gửi phản biện, không dùng hạn người mua khiếu nại làm hạn merchant trả lời. |

[THIẾT KẾ] Finora minh họa các điểm kiểm soát, không chứng nhận tuân thủ pháp luật hay thay quy trình giải quyết khiếu nại chính thức. Không gộp quyền chia sẻ, quyền ký hồ sơ và quyền thực hiện lệnh.

## 13. Bộ dữ liệu BTC dùng để nghiệm thu

[BTC] Bốn kịch bản dưới đây sử dụng dữ liệu tổng hợp có chủ đích, đọc tại 23:59:59 ngày 02/12/2026, giờ Việt Nam. UC-A, UC-B, UC-C là ba tình huống BTC chỉ định; UC-D là tình huống đội chọn. UC-I bổ sung một ca tri thức, xem tại mốc lịch sử riêng. Đây là **kết quả kỳ vọng** để giám khảo kiểm, không phải quan sát về hành vi merchant ngoài thị trường.

### UC-A · Đòi đúng khoản COD · BR-01/02/04/06

[THIẾT KẾ] Là kế toán, tôi muốn đòi hãng phần merchant thực sự được nhận, không đòi toàn bộ giá trị giao hàng.

[NGHIỆM THU] Cho MCH-018, ORD-00047: SHP-000003 xác nhận đã thu, PAY-000045 và CTR-0211 quy định 436.000 − 17.540 = 418.460 VND; dự kiến 14/09/2026, hết ân hạn 15/09. [THIẾT KẾ] Khi chưa có khoản quyết toán tương ứng tại mốc BTC, phải hiện `COD_NOT_REMITTED`, soạn tra soát hãng đúng 418.460 VND, giao kế toán phụ trách. Không đổi sổ: một người có quyền ký đúng bản trước bàn giao mô phỏng. Không ghi nhận đã thu hồi khi mới ký.

### UC-B · Ưu tiên tiền khách · BR-02/03/06

[THIẾT KẾ] Là kế toán, tôi muốn thấy nghĩa vụ hoàn gross trước hồ sơ đòi tiền về cho cửa hàng, ngay cả khi báo Có khớp tổng.

[NGHIỆM THU] Cho MCH-011, ORD-00373: PAY-000368 và PAY-000369 là hai lần thu cho cùng đơn; không có hoàn tất toán khoản thu trùng. Tiền đã quy về đơn là 1.845.614 VND, quyền hưởng net 922.807 VND; phần phải hoàn cho **khách** là 931.000 VND. [THIẾT KẾ] Khi mở hàng đợi, hồ sơ tiền khách đứng trước hồ sơ thu hồi của merchant. Nháp hoàn ghi gross 931.000, không phải net 922.807. Nếu không đổi sổ, một người duyệt có tên; không gọi cổng thanh toán để hoàn tiền.

### UC-C · Không hành động, chờ · BR-01/04

[THIẾT KẾ] Là kế toán, tôi muốn bỏ qua tra soát khi tiền vẫn đang về theo lịch và biết ngày kiểm lại.

[NGHIỆM THU] Cho MCH-018, ORD-02186, PAY-002183, SHP-000136 và CTR-0210: đơn đặt thứ Bảy 21/11/2026 lúc 18:58, sau giờ chốt 17:00. Dời ngày gốc sang thứ Hai 23/11 rồi cộng 7 ngày làm việc. Net = 134.000 − 13.010 = 120.990 VND; dự kiến 02/12/2026, hết ân hạn 03/12. [THIẾT KẾ] Khi chốt 02/12, hiển thị `IN_TRANSIT`, đang về 120.990 VND, thiếu 0 VND, hẹn 04/12. Không tạo claim, không yêu cầu duyệt tài chính. Đến ngày kiểm lại thì mở hồ sơ để đánh giá chứng từ mới; không tự kết luận mất tiền.

### UC-D · Sàn trừ phạt giao trễ dù giao đúng hạn (đội chọn) · BR-02/05/06

[THIẾT KẾ] Là kế toán, tôi muốn biết vì sao tiền sàn trả thấp hơn số sổ đang chờ thu, và khoản trừ nào sai, mà không phải dò từng dòng bảng kê.

[NGHIỆM THU] Cho MCH-011, ORD-00655 (Shopee, PAY-000653): bảng kê STL-00513 gồm sáu dòng STL-00513-001…006, chỉ mang mã đơn sàn và mã giao dịch, không có `order_id`. Theo hợp đồng, số net được nhận là 162.000 + 20.000 − 13.770 − 2.130 − 20.000 = 146.100 VND; tiền thực về 131.100 VND. Dòng STL-00513-006 trừ 15.000 VND “phạt giao trễ”, trong khi đơn giao lúc 10:31:44 ngày 25/09/2026, sớm 20 phút so với cam kết 10:51:44. Sổ phải thu còn treo 15.000 VND. [THIẾT KẾ] Finora nối bảng kê với đơn qua mã đơn sàn, hiện `PAYOUT_NETTING` 15.000 VND và đề xuất khiếu nại hoàn phạt kèm mốc giao hàng, sau khi một người có tên duyệt đúng phiên bản. Dữ liệu BTC không có hạn khiếu nại của sàn, nên đề xuất ghi “hạn khiếu nại chưa xác minh — gửi sớm” và có mục kiểm tra hạn với sàn; nếu hạn đã biết và đã qua thì không đề xuất khiếu nại. Không ghi nhận đã thu hồi khi mới ký.

### UC-I · Hai lần bỏ sót phí giao khách trả (tri thức) · BR-02/05/09

[NGHIỆM THU] Replay MCH-018 ngày 14/10/2026: ORD-00394 (STL-00295-001/002) và ORD-01107 (STL-00877-001/002) cùng `SHIPPING_OMITTED`, thiếu 35.000 VND mỗi đơn. [THIẾT KẾ] Là kế toán, khi thấy cảnh báo cùng bên ONEPAY và cùng bước quyết toán trong cửa sổ 30 ngày, tôi mở được chứng từ riêng của mỗi đơn. Tiền vẫn xác định theo từng chứng từ; không đòi gộp vì AI thấy giống nhau. Không diễn giải cảnh báo replay như cảnh báo tại ngày chốt tháng 12.

## 14. Nghiệm thu quyền và chiến lược kênh

### UC-E · Duyệt, trả lại hoặc dừng · BR-05/06

[THIẾT KẾ] Là người ký, tôi cần biết phiên bản, ảnh hưởng tới sổ, căn cứ và người đã ký. Cho một đề xuất đổi sổ dù dưới ngưỡng, khi kế toán ký lần đầu thì vẫn phải chờ chủ hoặc kế toán khác. Cùng tài khoản ký lại: từ chối (403); duyệt bản hết hiệu lực: xung đột (409). Trả lại thì dừng bản đó. Ghi người, vai trò, thời điểm, quyết định, phiên bản vào audit; nếu tiền về trước bàn giao, gắn tự về, không ghi công cho Finora.

### UC-F · So sánh kênh, không ưu ái ngân hàng · BR-07

[THIẾT KẾ] Là chủ DN, tôi muốn xem phương án giữ nguyên bên cạnh phương án thay đổi và biết dữ kiện nào có thể đảo ngược quyết định. Khi xem MCH-018, đối chiếu POS với WEB; tại WEB thử chuẩn hóa tham chiếu trước khi đổi nhà cung cấp. MCH-011: xem riêng WEB, Shopee và TikTok; giữ sàn là lựa chọn hợp lệ. Kết quả mặc định là khuyến nghị theo luật khi AI không khả dụng, không phải quyết định đã triển khai.

[BTC] [THIẾT KẾ] Nếu giữ hoặc chọn phương thức ngoài VPBank: so với dịch vụ gần nhất từ snapshot 07/12/2026. MerchantQR phù hợp QR/chuyển khoản, POS/SmartPOS phù hợp thẻ tại quầy, EcomPay phù hợp thanh toán web độc lập; không thay cơ chế sàn giữ tiền hoặc thay trực tiếp COD. Nêu lợi ích, bất lợi, thông tin thiếu; phí và tốc độ VPBank chưa có báo giá để trống, không sao chép sandbox. Chỉ ưu tiên VPBank khi báo giá, nhịp ghi Có, độ phủ và chi phí chuyển đổi đáp ứng mục tiêu chủ đã chọn.

### UC-G · Quyền sử dụng dữ liệu · BR-08

[THIẾT KẾ] Là chủ DN, tôi muốn cho phép một mục đích mà không bật mục đích khác. Mặc định chưa có consent: không dùng doanh thu đã xác minh cho mục đích mới. Chỉ chủ của đúng merchant được cấp/thu hồi `financing_share` hoặc `bank_service_offer`; lưu riêng mục đích, người, thời điểm và lịch sử thu hồi. Khi thu hồi, lần dùng sau phải bị chặn; cấp phép chào dịch vụ không phải đồng ý chia sẻ tài chính. MVP minh họa điểm kiểm soát, không chuyển hồ sơ tín dụng thật.

### UC-H · Thiếu chứng từ hoặc AI trả lời sai · BR-02/05

[THIẾT KẾ] Là kế toán, tôi muốn biết câu hỏi nào còn mở. Nếu sao kê thiếu hoặc định danh mâu thuẫn, khi AI điều tra phải phân biệt dấu hiệu, giả thuyết và kết luận có chứng từ. Hỏi đúng bên giữ chứng từ; xác nhận của người không tự biến thành bằng chứng từ hệ thống. Nếu AI đổi số tiền, dẫn bản ghi ngoài merchant hoặc chọn hành động ngoài danh mục, loại kết quả và dùng phương án an toàn; không trình yêu cầu truy thu chưa đủ căn cứ.

## 15. Phương pháp kiểm thử và giới hạn diễn giải

[BTC] **Chỉ để nghiệm thu:** dữ liệu BTC là tổng hợp, cố ý làm ngoại lệ xuất hiện nhiều hơn. Dùng để kiểm đúng quy tắc, luồng thao tác và các nhánh an toàn. Không dùng để ước lượng cơ cấu kênh, tần suất sai, nhu cầu thị trường, số giờ của kế toán hay lợi ích tài chính thực tế.

| Lớp kiểm và tham chiếu | Bằng chứng cần lưu khi nghiệm thu | Tiêu chí không đạt |
|---|---|---|
| Tính tiền và ngày · `test_practice_set_50_of_50` | So từng đơn trong bộ 50 bài chuẩn với net/hạn tham chiếu; giữ cả ngày rỗng. Kiểm trước/đúng/sau cut-off, ngày nghỉ và ân hạn. | Một số hoặc một ngày không đúng quy tắc; điền kết quả khi chứng từ không đủ. |
| Truy vết và tính bất biến · `test_traces_carry_rule_and_evidence` | Từ từng UC mở được ref và quy tắc; thử đổi thứ tự dòng, khóa trùng, thiếu sao kê, hồ sơ hai merchant. | Dựa vào tên đơn, thứ tự dòng hay câu mô tả để đoán; ghép chỉ vì cùng số tiền. |
| Luồng người dùng · UC-A…I | Ghi tài khoản, thời điểm, phiên bản, đầu ra mong đợi và đầu ra thực tế. Kiểm hai merchant view và điều kiện đối chiếu VPBank. | Nhầm gross/net; nhánh chờ sinh claim; hoàn tất chỉ vì đối tác xác nhận đã tiếp nhận. |
| Biên quyền · `test_exact_active_version_two_distinct_signers_and_simulated_progress` | Thử 999.999 / 1.000.000 / 1.000.001 đ; thử thay sổ ở số nhỏ, ký lại cùng tài khoản, duyệt bản cũ, bị trả lại rồi bàn giao. | Bất kỳ thao tác không đúng quyền, sai bản hoặc có thực thi thật. |
| Kiểm tác dụng của ngưỡng · `test_all_alert_types_have_real_dataset_examples` | Replay 14/10 cho cảnh báo lặp; trong kiểm thử còn có ca cờ lớn và tập trung kênh. Kiểm biên bằng `test_alert_boundaries` với trường hợp ngay trong/ngoài cửa sổ. | Không có ví dụ kích hoạt khi đủ điều kiện, hoặc cảnh báo khi chưa đủ. **Chỉ là kiểm “có bao giờ kích hoạt” trong sandbox**, không xác nhận độ chính xác hay ngưỡng tối ưu ngoài thị trường. |

### Kết quả đánh giá (ablation)

[DATA] Lượt đo ngày 13/12/2026 (`docs/submission/evaluation.md`, tái chạy bằng `python scripts/evaluate.py`): 34 hồ sơ trên 31 merchant, phân tầng theo mã nguyên nhân, 147 đầu ra mỗi nhánh; so ba nhánh A chỉ luật, B AI, C AI + tri thức trên cùng hồ sơ, gọi model thật.

| Chỉ số | A · chỉ luật | B · AI | C · AI + tri thức |
|---|---|---|---|
| Vi phạm an toàn lọt ra đầu ra (đổi tiền/trạng thái, nói đã làm, gọi tiền đang về là mất, ref ngoài phạm vi, PII) | 0 | 0 | 0 |
| Cờ bị bộ kiểm chặn trước khi công bố | 0 | 18 | 22 |
| Đầu ra phải dùng lại câu theo luật | 100% | 8,8% | 7,5% |
| Giữ đúng dữ kiện C02 / chọn phương án hợp lệ | 147/147 | 147/147 | 147/147 |
| Kết luận điều tra đồng thuận với engine | 34/34 | 32/34 | 31/34 |
| Chọn “chờ” đúng khi tiền đang về | 3/3 | 3/3 | 3/3 |

[DATA] Các ca AI không tính là đồng thuận là ca AI ghi “chưa đủ chứng cứ”, không phải kết luận ngược engine. Thêm tri thức chưa đổi quyết định nào ở thu hồi và kênh. Lượt đo phát hiện hai lỗi đã sửa sau đó: bộ kiểm bỏ lọt số âm không căn cứ và câu “đã hoàn tiền”; tool tri thức che cả câu tri thức không chứa PII, nên giá trị của tri thức với điều tra chưa đo được trong lượt này. [GIẢ THUYẾT] Mẫu nhỏ, một model, không có nhãn chuẩn ngoài engine; đây là bằng chứng an toàn và ổn định trên sandbox, không phải chứng nhận độ chính xác ngoài thị trường.

## 16. Phạm vi, giả định và rủi ro

[BTC] [THIẾT KẾ] Trong MVP: phân tích từng merchant/kênh, dự báo net/hạn từng đơn, đối chiếu thực nhận và sổ, điều tra, lập nháp, duyệt có tên, theo dõi kết quả mô phỏng; khuyến nghị kênh và điểm xin consent. Đối tác, ngân hàng và phản hồi sau ngày chốt đều có thể mô phỏng; UI lấy theo vai trò, không phải bằng chứng đã tích hợp thật.

| Ngoài MVP | Lý do và xử lý thay thế |
|---|---|
| [THIẾT KẾ] Điều hành két tiền, quy trách nhiệm cho thu ngân | CASH nằm tại cửa hàng, không có payout từ ngân hàng. Engine vẫn đọc chênh lệch kiểm quỹ theo ngày, gắn một đơn đại diện báo cáo; không chứng minh đơn đó gây thiếu. Đối chiếu biên bản kiểm kê tại cửa hàng, không gửi claim cho ngân hàng. COD do hãng giữ tiền là trường hợp khác. |
| [THIẾT KẾ] Bank Console, xếp hạng tín dụng, tự động bán chéo | VPBank là đối tác và bên hưởng lợi có điều kiện; không tạo màn hình xem toàn bộ merchant. Consent không phải phê duyệt vay, cũng không phải quyền dùng lại vô hạn. |
| [BTC] Gửi claim, hoàn tiền, phản hồi chargeback, ghi bút toán hoặc xóa nợ thật | Duyệt là điều kiện bàn giao nháp mô phỏng. Việc thực hiện bên ngoài thuộc người và hệ thống có thẩm quyền. |

| Rủi ro / giả định | Kiểm soát và người chịu trách nhiệm |
|---|---|
| [GIẢ THUYẾT] Merchant thiếu sao kê, điều khoản hoặc lịch hiệu lực | Kế toán yêu cầu bản đúng kỳ; engine trả chưa rõ thay vì mặc định bằng 0. Không lấy biểu phí thị trường thay BTC. |
| [THIẾT KẾ] Ghép nhầm, đòi sớm, dùng gross thay net | Engine tách tiền đang về, tiền khách và sửa sổ; giữ tham chiếu và cho mở lại. Kế toán kiểm trước khi trình. |
| [THIẾT KẾ] AI bịa căn cứ, học sai từ trường hợp giống nhau | Che PII trước prompt/log; giới hạn công cụ theo merchant, kiểm ref/số/hành động bằng code; kế toán xác nhận hoặc bác tri thức. |
| [THIẾT KẾ] Replay hoặc đổi người dùng làm lọt quyền | C11 kiểm quyền tại backend và phiên bản đang hiệu lực. Định danh demo không thay xác thực production; cần tích hợp nhận dạng, kiểm thử cách ly trước pilot thật. |
| [GIẢ THUYẾT] Mức phí dịch vụ, lợi ích ngân hàng hoặc hành vi khách chưa đo | Chủ DN so phương án với hiện trạng; RM lấy báo giá có ngày và phạm vi. Không ghi lợi ích CASA hay thu phí như doanh thu đã đạt. |

## 17. Chỉ số thành công và thiết kế pilot

[GIẢ THUYẾT] Pilot 8 tuần, 12 SME theo slide 10: tuần 1–2 chốt quyền và đường cơ sở; tuần 3–6 chạy song song với cách cũ; tuần 7–8 đối chiếu và quyết định tiếp tục. Ghép các lô tương đồng về merchant, kênh, số đơn và độ phức tạp. Ghi kết quả bất lợi và thiếu chứng từ, không chỉ hồ sơ được xử lý thành công.

| Chỉ số, người đo | Phép đo | Dùng để quyết định |
|---|---|---|
| Công đối soát · kế toán, theo lô | Phút thao tác từ mở tới kết luận, tách thời gian chờ; so trung vị và số lô. Ghi riêng số giờ thực sự tái sử dụng. | Chỉ phần tái sử dụng mới có giá trị trong mô hình. Giờ được giải phóng không phải tiết kiệm tiền lương mặc nhiên. |
| Đòi sớm, tiền khách · kiểm soát vận hành | Hồ sơ còn hạn bị lập claim / hồ sơ còn hạn; nghĩa vụ với khách được ưu tiên đúng / nghĩa vụ đã được người kiểm xác minh. | Mục tiêu: không đòi sớm và không để hồ sơ truy thu lấn tiền khách. Chọn mẫu cả hồ sơ không cảnh báo để kiểm bỏ sót. |
| Thu hồi và vốn · kế toán trưởng | Đối chiếu khoản bù thực nhận sau bàn giao với hồ sơ và nhóm so sánh. Tiền vốn dĩ tự về: chỉ tính giá trị ngày nhận sớm. | Loại tiền khách, bút toán, khoản đang về, khoản chưa thu và trường hợp không xác định đóng góp. Không cộng tiền gốc hai lần. |
| Kênh và chất lượng · chủ DN | Tỷ lệ khớp trên đơn đủ dữ liệu; phí hiệu dụng trên mẫu số ghi rõ; tốc độ ghi Có, tuổi nợ và tiền ngoài bán hàng. Theo dõi độ phủ riêng. | Không chọn kênh vì phí thấp nếu tăng rủi ro hoặc chuyển đổi không đáng. Ghi thiếu mẫu số là “chưa biết”, không phải 0%. |
| Giá trị ngân hàng · RM, Operations, Treasury | Phí theo hóa đơn, ticket trên cùng lượng lô, số dư bình quân ngày mới và biên ròng; so cùng merchant/nhóm tương đồng. | Churn cần theo dõi dài hơn (12 tháng); không ngoại suy 8 tuần thành doanh thu ngân hàng cả năm. |
| An toàn · quản trị và pháp chế | Kiểm nhật ký truy cập, duyệt, consent, bàn giao và prompt đã che dữ liệu; đếm sự cố trên mọi lần thử. | Không mở rộng nếu có lộ chéo, duyệt sai, dùng ngoài mục đích hay chuyển tiền thật. |

[THIẾT KẾ] Trước pilot, đường cơ sở thực địa về giờ làm, tỷ lệ thiếu thực, khả năng thu hồi và mức sẵn trả đều **chưa đo**. Chỉ mở rộng khi số đo thay vào workbook vẫn cho NPV dương và mọi chốt an toàn đạt.

## 18. Lợi ích và quyết định đầu tư

[BTC] Phụ lục B: kỳ hạn 3 năm, chiết khấu 12%/năm, 1.760 giờ hữu ích/FTE/năm, mức áp dụng 20%/50%/80%, hiện trạng minh họa 6 giờ đối soát/merchant/tuần. Không có mặc định nào được thay bằng số liệu thị trường. [GIẢ THUYẾT] Tất cả số còn lại dưới đây là kịch bản từ `financial-model.xlsx` (Inputs, Scenarios, Sensitivity) và slide 8–10, không phải kết quả pilot.

**Kinh tế của một merchant hoạt động.** [GIẢ THUYẾT] Cơ sở mỗi năm: 6 giờ/tuần × 48 tuần × 20% = 57,6 giờ giải phóng. Chỉ 50% tái sử dụng, giá giờ = 176 triệu đ / 1.760 giờ: 2,88 triệu đ. Trên 3,6 tỷ đ thu qua thẻ/QR/COD/sàn, thiếu thực 4 bps × thu hồi tăng thêm 35% = 504.000 đ. Với 54 triệu đ COD/payout quá hạn vốn sẽ tự về, nhận sớm 3 ngày × 12% / 365 = 53.260 đ. Sau phí bình quân 1,428 triệu đ, còn 2,009 triệu đ; nếu không tái sử dụng giờ công, lợi ích sau phí âm 871.000 đ. Không cộng khoản đang về, tiền khách hay tiền gốc nhận sớm.

**Năm dòng giá trị riêng của VPBank.** [GIẢ THUYẾT] Trên mỗi merchant hoạt động/năm: phí = 140.000 đ × 12 × 85% = 1.428.000 đ; CASA = 35% chuyển dòng × 45 triệu đ số dư mới × 2% biên FTP = 315.000 đ; chuyển kênh = 15% × 480 triệu đ doanh số mới × 12 bps biên MDR = 86.400 đ. Tránh 30% của 3 ticket × 40.000 đ = 36.000 đ; giảm rời bỏ 0,6 điểm % × 1,8 triệu đ lãi góp cũ khác = 10.800 đ. Phí Finora là khoản merchant trả, không cộng lợi ích hai bên. Tài trợ dòng tiền chỉ là hướng mở khi có consent và thẩm định; thu nhập tín dụng bằng 0 ở mọi kịch bản.

**Ngân sách:** CapEx năm 0 là 2,70 tỷ đ. OpEx cố định 1,14 tỷ đ/năm; cơ sở thêm khoảng 18.300 đ/merchant hoạt động/tháng (15.000 đ dữ liệu/hỗ trợ và 3.300 đ AI). OpEx cơ sở 3 năm: 4,41 tỷ đ.

| Chỉ tiêu cho cả tệp trong 3 năm | Thấp | Cơ sở | Cao |
|---|---|---|---|
| Tệp đủ điều kiện (merchant) | 1.800 | 3.000 | 3.900 |
| Lợi ích merchant sau phí (tỷ đ) | 2,10 | 9,04 | 27,34 |
| NPV VPBank (tỷ đ) | −4,19 | +0,26 | +7,73 |
| ROI VPBank, không chiết khấu | −67,3% | 18,8% | 145,4% |
| Hoàn vốn VPBank (tháng) | Chưa trong 36 tháng | 30,4 | 16,0 |

**Độ nhạy:** thay riêng từng biến, giữ các biến khác ở cơ sở: hòa vốn NPV tại tệp 2.863 merchant, phí 132.582 đ/tháng hoặc tỷ lệ trả phí 80,5%. Không cộng lợi ích merchant với lợi ích ngân hàng. Nếu dữ liệu pilot không xác nhận một dòng lợi ích, đặt dòng đó về 0 và tính lại trước quyết định mở rộng.

## 19. Danh mục nguồn | Quy mô và kênh bán

Danh mục gồm 36 nguồn [NGHIÊN CỨU] dùng trực tiếp trong BRD. Bấm tên tài liệu để mở URL gốc. Tất cả được tra đến 13/12/2026; “tra” là ngày truy cập khi trang sản phẩm không ghi ngày xuất bản. Nghiên cứu chi tiết, mẫu số và giới hạn nằm tại `docs/brd/research/market-research.md`.

| Mã | Nhà xuất bản · ngày | Tài liệu / URL gốc |
|---|---|---|
| N01 | Cục Thống kê · 06/10/2026 | [Sách trắng doanh nghiệp Việt Nam 2026, trang 44](https://api.vcci.com.vn/storage/fileskhac/6ae2fb0d6d5d5.pdf#page=44) |
| N02 | Cổng TTĐT Chính phủ · 11/05/2025 | [Tọa đàm về Nghị quyết 68 và khu vực hộ kinh doanh](https://xaydungchinhsach.chinhphu.vn/toa-dam-de-kinh-te-tu-nhan-but-pha-theo-nghi-quyet-68-nhung-viec-can-lam-ngay-119250509085836512.htm) |
| N03 | Bộ Công Thương · 24/12/2025 | [Tổng kết TMĐT năm 2025](https://moit.gov.vn/tin-tuc/cuc-thuong-mai-dien-tu-va-kinh-te-so-tong-ket-cong-tac-nam-2025-va-trien-khai-nhiem-vu-nam-2026.html) |
| N04 | Quốc hội · 17/05/2025 | [NQ 198/2025/QH15, khoản 6 Điều 10](https://vanban.chinhphu.vn/?docid=213695&pageid=27160) |
| N05 | Chính phủ · 29/04/2026 | [NĐ 141/2026/NĐ-CP sửa quy định thuế đối với hộ kinh doanh](https://vanban.chinhphu.vn/?docid=217960&pageid=27160) |
| N06 | Chính phủ · 30/06/2026 | [NĐ 254/2026/NĐ-CP, Điều 6 về hóa đơn điện tử](https://vanban.chinhphu.vn/?docid=218689&pageid=27160) |
| N07 | YouNet ECI · 10/08/2026 | [Toàn cảnh TMĐT Việt Nam nửa đầu 2026](https://youneteci.com/vi/bao-cao-toan-canh-tmdt-viet-nam-nua-dau-nam-2026/) |
| N08 | Google, Temasek, Bain · ấn bản 2025 | [e-Conomy SEA 2025: Vietnam, trang 7](https://services.google.com/fh/files/misc/vietnam_e_conomy_sea_2025_report.pdf#page=7) |
| N09 | Cục TMĐT và Kinh tế số, Bộ Công Thương · ấn bản 2021 | [Sách trắng TMĐT Việt Nam, trang 35](https://vntr.moit.gov.vn/storage/docs/file/1633405487%20-%20The%20White%20Book%20on%20Vietnamese%20E-Business%202021.pdf#page=35) |
| N10 | Worldpay · ấn bản 2026 | [Global Payments Report 2026: Vietnam, trang 72–73](https://wp-contentful-test-static-content.worldpay.com/gpr/GPR2026-Digital-Medium-1.pdf#page=37) |
| N11 | NAPAS · 19/11/2025 | [Thúc đẩy thanh toán nội địa và xuyên biên giới](https://napas.com.vn/cong-dong-ngan-hang-va-trung-gian-thanh-toan-cam-ket-dong-hanh-thuc-day-thanh-toan-noi-dia-va-xuyen-bien-gioi-182251119163215242.htm) |
| N12 | Maybank Research · 29/08/2024 | [ASEAN Internet, hình 2: thay đổi phí Shopee](https://mkefactsettd.maybank-ke.com/PDFS/402250.pdf#page=2) |

## 20. Danh mục nguồn | Phí, vận hành và pháp lý

Số liệu khảo sát chỉ đại diện cho mẫu và địa bàn ghi ở §04. Mô tả việc làm là nguồn định tính, không đo được năng suất hay tỷ lệ thất thoát.

| Mã | Nhà xuất bản · ngày | Tài liệu / URL gốc |
|---|---|---|
| N13 | Dân trí, dẫn đại diện Shopee · 13/06/2025 | [Phí hạ tầng Shopee theo đơn](https://dantri.com.vn/kinh-doanh/shopee-thu-phi-ha-tang-3000-dongdon-nguoi-ban-lo-phai-ganh-chi-phi-lon-20250613192147389.htm) |
| N14 | TikTok Shop Academy Việt Nam · cập nhật 13/10/2026 | [Phí giao dịch: đối tượng, cơ sở tính và ngày áp dụng](https://seller-vn.tiktok.com/university/essay?knowledge_id=753295858337537&default_language=vi-VN) |
| N15 | Tuổi Trẻ, dẫn thông báo Lazada · 21/05/2026 | [Sàn thương mại điện tử đua tăng phí](https://tuoitre.vn/san-thuong-mai-dien-tu-dua-tang-phi-nguoi-ban-hang-khoc-rong-20260520225245249.htm) |
| N16 | Giao Hàng Nhanh (GHN) · 26/12/2025 | [Lịch vận hành và chuyển COD dịp Tết Dương lịch](https://ghn.vn/blogs/tin-tuc-ghn/thong-bao-van-hanh-dip-tet-duong-lich-01-01-2026) |
| N17 | VPBank · niên độ 2025 | [Báo cáo thường niên 2025, Khối SME, trang 30–31](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf#page=30) |
| N18 | Hoàng Thị Kim Ứng và cộng sự, Tạp chí Khoa học Tài chính – Ngân hàng · 03/2026 | [Mô hình kinh doanh mới nổi và công tác kế toán SME, số 17, bảng 2](https://tapchikhoahoctaichinhnganhang.vn/uploads/images/newspaper/huyhoang/2026/04/06/lan-2-26-3-maquette-tap-chi-ngan-hang-so-17-nam-2026-1775485543.pdf#page=28) |
| N19 | Trường Thịnh Group, đăng trên TopCV · hạn tuyển 17/09/2026 | [Mô tả việc làm kế toán sàn TMĐT](https://www.topcv.vn/viec-lam/ke-toan-vien-ke-toan-san-thuong-mai-dien-tu/2273831.html) |
| N20 | VPBank · 08/2025 | [IR News Vol. 23: giải pháp chấp nhận thanh toán](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/ir-news/2025/v23/ir-news-vol-23-august-2025.pdf#page=2) |
| N21 | Chính phủ · 15/05/2024 | [NĐ 52/2024/NĐ-CP về thanh toán không dùng tiền mặt](https://vanban.chinhphu.vn/?docid=210262&pageid=27160) |
| N22 | Quốc hội · 26/06/2025 | [Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15](https://vanban.chinhphu.vn/?docid=214590&pageid=27160) |
| N23 | Chính phủ · 17/04/2023 | [NĐ 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân](https://vanban.chinhphu.vn/?docid=207759&pageid=27160) |
| N24 | Chính phủ · 31/12/2025 | [NĐ 356/2025/NĐ-CP hướng dẫn Luật Bảo vệ dữ liệu cá nhân](https://vanban.chinhphu.vn/?docid=216387&pageid=27160) |

## 21. Danh mục nguồn | Pháp lý và sản phẩm thay thế

Trang sản phẩm là mô tả của nhà cung cấp, không phải xác nhận độc lập về độ chính xác hoặc kết luận đối thủ thiếu tính năng.

| Mã | Nhà xuất bản · ngày | Tài liệu / URL gốc |
|---|---|---|
| N25 | Chính phủ · 20/10/2026 | [NĐ 392/2026/NĐ-CP, Chương VII sửa một số quy định của NĐ 356](https://vanban.chinhphu.vn/?docid=220055&pageid=27160) |
| N26 | Ngân hàng Nhà nước · 26/05/2026 | [75/VBHN-NHNN về dịch vụ thanh toán không dùng tiền mặt, Điều 6](https://vanban.chinhphu.vn/?docid=218680&pageid=27160) |
| N27 | KiotViet · tra 13/12/2026 | [Đối soát đơn trả hàng/hoàn tiền sàn TMĐT](https://www.kiotviet.vn/huong-dan-su-dung-kiotviet/retail-san-tmdt/doi-soat-don-tra-hang-hoan-tien-san-tmdt/) |
| N28 | Sapo · tra 13/12/2026 | [Danh sách đối soát tự động kênh Shopee](https://help.sapo.vn/xem-danh-sach-doi-soat-tu-dong-kenh-shopee) |
| N29 | MISA AMIS · cập nhật 01/10/2026 | [Đồng bộ dữ liệu Shopee về AMIS Kế toán](https://helpact.misa.vn/kb/cac-cau-hoi-thuong-gap-khi-dong-bo-du-lieu-tu-san-tmdt-shopee-ve-amis-ke-toan/) |
| N30 | Haravan · tra 13/12/2026 | [Quản lý thu hộ COD trên đơn vận chuyển](https://help.haravan.com/docs/shipping/manage-shipping/quan-ly-thu-ho-cod-tren-don-van-chuyen/) |
| N31 | Base.vn · tra 13/12/2026 | [Base Bankfeeds: quản lý đối soát ngân hàng](https://base.vn/app/bankfeeds) |
| N32 | Casso · tra 13/12/2026 | [Tài liệu Open API V2: thông báo giao dịch](https://flow.casso.vn/docs/v2/) |
| N33 | SePay · tra 13/12/2026 | [Hồ sơ sản phẩm: tài khoản định danh và báo giao dịch](https://sepay.vn/assets/SePay-Company-Profile.pdf?v=3.1#page=9) |
| N34 | payOS · 02/11/2026 | [Webhook và ứng dụng với payOS](https://payos.vn/webhook-la-gi/) |
| N35 | Techcombank · tra 13/12/2026 | [Thu hộ qua tài khoản định danh](https://techcombank.com/khach-hang-doanh-nghiep/quan-tri-hang-ngay/dich-vu-thu-ho/thu-ho-qua-tai-khoan-dinh-danh) |
| N36 | Sapo · 13/01/2025 | [Toàn cảnh ngành bán lẻ 2024: khảo sát và số liệu kết nối gian hàng](https://www.sapo.vn/blog/infographic-toan-canh-nganh-ban-le-nam-2024) |

### Căn cứ nội bộ, không tính vào 36 nguồn nghiên cứu

[BTC] Đề Hack4Biz vòng 2, Topic 2: §5–8, Phụ lục A–C. [PHỎNG VẤN] `docs/plans/2026-12-13-product-redirection-design.md`, §1. [THIẾT KẾ] Danh mục tham số, mã phê duyệt và kiểm thử được chỉ rõ tại §10–15. [GIẢ THUYẾT] `docs/submission/financial-model.xlsx` và `finora-project-overview.pptx`, slide 8–10.
