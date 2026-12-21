# Finora | Đối soát, xử lý và phòng ngừa chênh lệch doanh thu

**Tài liệu yêu cầu nghiệp vụ · VPBank Hack4Biz · Chủ đề 2 · 19/12/2026**

Khi sàn chuyển một khoản gộp vào ngân hàng, số tiền trên sao kê trả lời được câu hỏi “đã về bao nhiêu?”, nhưng không trả lời được “đơn nào đã được trả đủ?”. Kế toán cần biết phải đối chiếu thêm chứng từ nào trước khi đòi đối tác, đề nghị hoàn cho khách hoặc quyết định chờ.

### Quyết định đề nghị VPBank

[ĐỀ NGHỊ] VPBank hỗ trợ sàng lọc và thử quy trình tám tuần với 12 SME tự nguyện. Kế toán cần biết khoản nào phải hoàn cho khách, khoản nào đòi đối tác, khoản nào còn hạn và khoản nào chỉ sai sổ. Chủ doanh nghiệp quyết định áp dụng. VPBank là bên cân nhắc đầu tư. Với phí dịch vụ bằng 0, kịch bản cơ sở cho NPV ba năm âm 4,97 tỷ đồng. Chỉ xem xét mở rộng khi dữ liệu thực chứng minh phần lợi ích tăng thêm đủ bù chi phí và mọi kiểm soát bắt buộc đều đạt. Finora chỉ chuẩn bị hồ sơ và ghi nhận quyết định. Mọi giao dịch, khiếu nại và bút toán thật nằm ngoài hệ thống.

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

[NGHIÊN CỨU] Từ 01/01/2026, hộ và cá nhân kinh doanh không áp dụng phương pháp khoán thuế (N04, khoản 6 Điều 10). Từ 01/07/2026, điểm d khoản 1 Điều 6 NĐ 254/2026/NĐ-CP nêu trường hợp doanh thu năm **trên** 1 tỷ đồng hoặc bán tài sản phải đăng ký quyền sở hữu, quyền sử dụng. Điểm c quy định riêng việc dùng hóa đơn điện tử từ máy tính tiền khi bán trực tiếp cho người tiêu dùng trong các ngành liệt kê, có ngoại lệ khi đã đăng ký hóa đơn theo điểm a hoặc b. Đúng 1 tỷ đồng chưa vượt ngưỡng doanh thu tại điểm d. Cần kiểm tra hoạt động, loại giao dịch và đăng ký thực tế của từng hộ (N06).

[THIẾT KẾ] Kế toán cần giải thích từ giá bán tới tiền về, kể cả giảm giá, hoàn, phí và khoản chủ tự nộp. Số ròng ghi Có không đủ để xác định doanh thu khai thuế. Hộ kinh doanh là nhóm cần nghiên cứu riêng. Finora không quyết định nghĩa vụ thuế, phát hành hóa đơn hay kê khai. Khoản 150 bps trong dữ liệu sàn là điều khoản mô phỏng của BTC.

## 02. Kênh bán, cách trả tiền và phí thay đổi

[NGHIÊN CỨU] Cần phân biệt **nơi phát sinh đơn**, **cách khách trả tiền** và **bên quyết toán**. Một người xem video có thể mua trên sàn hoặc đặt trực tiếp; cùng là COD nhưng bên giữ hợp đồng và bảng kê có thể khác nhau. Đếm các lớp này như các thị phần độc lập sẽ đếm trùng.

| Quan sát có nguồn | Quyết định nghiệp vụ |
|---|---|
| N07 · H1/2026: GMV bốn sàn 264,8 nghìn tỷ đồng, tăng 19% cùng kỳ. Shopee 54,5%, TikTok Shop 43,4% **trong bốn sàn được đo**. N08 · Giao dịch bán qua video tại Việt Nam tăng 60% so cùng kỳ (báo cáo 2025). | Ưu tiên kiểm bảng kê hai sàn trước. Không cộng số giao dịch video vào GMV sàn; không hiểu đây là tỷ lệ SME bán đa kênh. |
| N09 · Trong khảo sát người mua, tỷ lệ ưu tiên COD từ 86% năm 2019 xuống 78% năm 2020. N10 · Năm 2025, Worldpay ước tiền mặt/COD khoảng 16% **giá trị** chi tiêu TMĐT Việt Nam. | COD vẫn đáng kiểm riêng. Hai nguồn không cùng mẫu số; không vẽ đường xu hướng 86% → 16%. Chuỗi tỷ trọng **số đơn** COD toàn quốc đến 2026: chưa tìm thấy. |
| N11 · Mười tháng 2025, NAPAS ghi nhận 3,6 tỷ giao dịch **chuyển tiền** VietQR, số lượng tăng hơn 52%. | Dùng QR định danh theo đơn để giảm công ghép ở kênh trực tiếp; QR chuyển tiền không đồng nghĩa giao dịch mua hàng. |

### Vì sao cần phiên bản điều khoản thay vì một cột “% phí”

| Chứng cứ ngoài thị trường | Quyết định kế toán và giới hạn |
|---|---|
| [NGHIÊN CỨU] N13. Shopee công bố phí hạ tầng 3.000 đ/đơn áp dụng từ 01/07/2025, trừ trước khi chuyển tiền. N14. TikTok Shop công bố mức 6% cho đơn sau 00:00 ngày 09/05/2026 giờ Việt Nam. Công thức trên trang từ 01/04/2026 dùng tiền khách thanh toán cộng chiết khấu nền tảng trừ phần hoàn. | Phân biệt ngày đổi công thức với ngày đổi mức phí, khoản cố định với khoản tỷ lệ. Kiểm loại đơn, tình trạng thuế và phiên bản điều khoản của shop. Dữ liệu BTC tính theo Phụ lục A. |
| [NGHIÊN CỨU] N16. GHN tạm ngừng chuyển COD 01–04/01/2026. Giao dịch chưa nhận sau 17:00 ngày 31/12/2025 xử lý ngày 05/01/2026. N37. GHN nêu thời gian nhận qua một số ngân hàng khác có thể 1–5 ngày làm việc. | Tách lúc giao, lúc thu, lịch hãng chuyển và lúc ngân hàng ghi Có. Kế toán kiểm đúng hợp đồng và kỳ trước khi đòi. Lịch GHN không xác định hạn của J&T trong UC-A và không giải thích cửa sổ ghép chuyển khoản trực tiếp. |

## 03. Phân khúc thử nghiệm và cách ước lượng

[NGHIÊN CỨU] N07 đo 264,8 nghìn tỷ đồng GMV trên bốn sàn nửa đầu 2026. Shopee chiếm 54,5% và TikTok Shop 43,4% trong phạm vi này. N36 ghi nhận 55,7% **nhóm nhà bán có doanh thu tăng** bán đa kênh. Cả hai nguồn chỉ giúp chọn nơi tìm ca thử. Chưa biết tỷ lệ đa kênh trong danh mục VPBank.

[GIẢ THUYẾT] Đơn vị tuyển là một pháp nhân SME bán lẻ đang hoạt động, có kế toán và người thứ hai đủ quyền ký, ít nhất hai kênh bán và hai bên quyết toán. Ưu tiên một sàn Shopee hoặc TikTok Shop và một kênh trực tiếp có thu hộ COD. Sàn có phí, hoàn và điều chỉnh theo dòng. COD có khoảng cách giữa xác nhận thu và ghi Có. Với đơn sàn giao COD, xác định bên phải trả theo hợp đồng và bảng kê trước khi mở vụ, tránh đòi cả sàn lẫn hãng. Giữ POS hoặc chuyển khoản của cùng doanh nghiệp làm đối chiếu quy trình. Nếu chỉ thiếu tham chiếu ở kênh trực tiếp, thử QR động hoặc tài khoản định danh theo đơn trước. Hộ chỉ bán tiền mặt, đơn vị một kênh hoặc thiếu người kiểm soát sổ chưa thuộc pilot.

[GIẢ THUYẾT] RM loại trùng theo pháp nhân. Trên khoảng 200.000 doanh nghiệp Khối SME phục vụ (N17), lọc lần lượt bán lẻ, đang hoạt động đúng cấu hình kênh và đối tác, rồi đủ người và dữ liệu cùng kỳ. Kiểm bằng một lô có mã đơn, lần thu/hoàn, điều khoản, bảng kê hoặc chứng từ thu hộ, sao kê và sổ, có quyền sử dụng và đã che thông tin người mua. Ghi số qua, số thiếu, số từ chối ở từng bước. RM chưa xác nhận số qua từng bước từ CRM. Khoảng giả định cho ba bộ lọc là 10/15/20%, 15/20/25% và 30/50/65% theo thứ tự thấp/cơ sở/cao. Tệp tương ứng 900/3.000/6.500 doanh nghiệp. Tỷ lệ sử dụng của BTC áp dụng sau bước cuối. Mỗi đơn vị chỉ được tính một lần trong từng năm.

## 04. Vấn đề nghiệp vụ và bằng chứng về công việc

[NGHIÊN CỨU] Bảng 2 của Hoàng Thị Kim Ưng và cộng sự, công bố tháng 03/2026, ghi nhận trong mẫu chọn có chủ đích gồm 80 SME thương mại thời trang và thực phẩm chức năng tại Hà Nội và TP.HCM, 42,0% không đối chiếu được doanh thu Shopee, TikTok, 53,0% thiếu chứng từ kế toán giao dịch nền tảng và 47,0% thiếu quy trình kiểm soát hoàn đơn, chiết khấu (N18). Năm khảo sát là 2024. Bài viết ghi tháng bắt đầu khác nhau tại trang 26 và 28 nên chỉ dùng năm. Các tỷ lệ có thể trùng đối tượng, không cộng và không quy đổi thành số đơn lỗi hoặc giá trị thất thoát.

[NGHIÊN CỨU] Một tin tuyển kế toán sàn yêu cầu đối soát đơn và phí hàng ngày hoặc tuần, rồi kiểm riêng khoản rút từ ví sàn về ngân hàng (N19). Đây là bằng chứng về hai công đoạn. Chưa đo thời gian hay thiệt hại thực tế của khách VPBank. [BTC] Khoảng 6 giờ/merchant/tuần là đầu vào minh họa trong Phụ lục B. [GIẢ THUYẾT] So lô tương đương để kiểm tra liệu truy từ đơn tới báo Có có giảm thời gian mà vẫn phát hiện thu trùng khi cả lô cân tổng.

[PHỎNG VẤN] Theo bản tóm tắt của chủ dự án ngày 13/12/2026, người làm ngân hàng mô tả việc truy tiền qua nhiều hệ thống, khó xác định số và ngày phải nhận, nguyên nhân, người phải làm tiếp; kinh nghiệm có thể mất khi kế toán nghỉ việc. **Không có biên bản hay bản chép lời**; không trích nguyên văn và không coi đây là ý kiến đại diện của khách hàng VPBank.

| Mã vấn đề | Điều cần phân biệt, căn cứ | Kiểm chứng tại merchant |
|---|---|---|
| P1 · Quyền hưởng và hạn | [BTC] Phụ lục C; [NGHIÊN CỨU] N14–N16. Giao xong không có nghĩa tiền đã tới hạn; GHN từng ngừng chuyển COD trong kỳ nghỉ. | Đi theo một lô từ đơn đến sao kê, đánh dấu ngày đã giao, đã thu, đến hạn, ghi Có. |
| P2 · Tiền của ai? | [BTC] Ghi chú ngân hàng: thu trùng, hủy chưa hoàn là nghĩa vụ với khách. Tổng lô không cho biết chủ sở hữu của từng khoản. | Kế toán kiểm một trường hợp có hoàn và một lô đã trả đủ; ghi độc lập số gross và net. |
| P3 · Ai xử lý? | [PHỎNG VẤN] Khó tìm bên phụ trách và kinh nghiệm vụ tương tự. [BTC] Hồ sơ thẻ và COD đi hai tuyến khác nhau. | Ghi số lần hỏi lại, chứng từ thiếu, người nhận và lý do đóng trong một chu kỳ. |
| P4 · Quyết định của chủ và ngân hàng | Chủ cần chọn kênh theo chi phí và rủi ro. VPBank cần biết giá trị tăng thêm sau chi phí. Quyền xem dữ liệu và quyền dùng lại theo mục đích độc lập với quyền ký. Căn cứ BTC §6.3–6.4, N17, N38. | So với cách hiện tại và QR định danh. Kiểm người có quyền, sổ đồng ý, số dư mới, doanh số chuyển thực, công xử lý tránh được. Giá bán chỉ thử riêng. |

## 05. Người dùng, người mua và bên nhận hồ sơ

| Bên liên quan và căn cứ | Quyết định / nhu cầu | Đầu ra và giới hạn quyền |
|---|---|---|
| Kế toán · người dùng chính [PHỎNG VẤN], N18–N19 | Bắt đầu từ khoản nào? Chứng từ còn thiếu ở đâu? Có thể bàn giao hồ sơ cho người khác không? | Hàng đợi, hạn, tiền gross/net, liên kết chứng từ và người chịu trách nhiệm. Được phản bác nhận định; không biến lời xác nhận thành báo Có. |
| Chủ SME · người mua [PHỎNG VẤN] [GIẢ THUYẾT] | Biết tiền nào đang về, tiền nào thực sự cần hành động; có ký phương án, đổi kênh hoặc cho dùng dữ liệu không? | Chủ xem tổng quan, so sánh và duyệt. Khi chủ vắng, kế toán khác có quyền ký bước hai. Thiếu người thì giữ hồ sơ. Quyền chia sẻ xét riêng. |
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

[MVP] Kế toán mở hàng đợi từng doanh nghiệp. Hệ thống nối chứng từ, tính quyền hưởng và ngày đến hạn, ưu tiên tiền khách. Còn hạn thì hẹn kiểm lại. Thiếu dữ liệu, kế toán hỏi người giữ sổ nội bộ trước. Nếu chỉ đối tác có chứng từ, lập yêu cầu bổ sung, chưa đòi tiền. AI đề xuất trong các phương án hợp lệ. Người có quyền xem nháp, ký hoặc trả lại. Chỉ bàn giao mô phỏng khi đủ chữ ký. Phản hồi chưa chứng minh tiền về. Chủ xem rủi ro từng kênh, cân nhắc cải tiến và cấp quyền dữ liệu riêng theo mục đích.

![Luồng To-Be: engine tính, AI điều tra và soạn, người có tên duyệt, đối tác chỉ được mô phỏng](../submission/diagrams/business-flow-to-be.png)

**Bốn bước nghiệp vụ.** Phát hiện → Điều tra → Thu hồi → Phòng ngừa & cải thiện. Thu hồi bao gồm cả quyết định hoàn tiền và chờ. Hai lớp nền dùng chung là Policy & Quản trị và Dữ liệu & Engine. Đối chiếu với sơ đồ đang chạy và lộ trình v2 trong hồ sơ kiến trúc. Người dùng chọn một tài khoản mô phỏng, máy chủ cấp phiên ký. Chưa có SSO ngân hàng.

## 09. Yêu cầu MoSCoW và truy vết

**Phạm vi vòng 2.** Must là điều kiện nghiệm thu. Should là tiện ích hỗ trợ đã có nhưng không thay điều kiện an toàn. Could là phép đo có thể thử. Won’t là phần loại khỏi phiên bản này. P1 là quyền hưởng và thời hạn, P2 là tiền thuộc về ai, P3 là người chịu trách nhiệm và căn cứ, P4 là quyết định của chủ và ngân hàng. N là mã nguồn thị trường. BTC là đề thi. M = `/api/merchants/{merchant_id}`, K = `M/cases/{case_key}`, P = `M/proposals/{proposal_id}`. Mọi mã đơn dưới đây chỉ là dữ liệu nghiệm thu.

| Vấn đề | Bằng chứng | Yêu cầu và ưu tiên | Người dùng thấy ở đâu · API | Chứng minh và điều kiện đạt |
|---|---|---|---|---|
| P1 · Hạn và tiền phải nhận | N14, N16, BTC A | BR-01 Must · Tính net và ngày theo điều khoản có hiệu lực. Thiếu lần thu hợp lệ thì để trống ngày. | Kế toán, chi tiết đơn · GET M/orders, K/trace | UC-A, C. So 418.460 đ ngày 14/09 với 120.990 đ ngày 02/12. Thử không có capture. |
| P1/P2 · Tổng lô che lệch đơn | N18, N19, BTC §6.2 | BR-02 Must · Truy lần thu, bảng kê, báo Có và sổ. Chỉ rõ điểm đứt, mã nguyên nhân và số còn mở. | Chứng từ · GET K/trace, K/workspace | UC-D. STL-00513-006, BNK-000518 và sổ cùng giải thích chênh 15.000 đ. Thiếu dòng thì không quy cho đơn. |
| P2 · Tiền khách | BTC §6.2, C. N18 chỉ chứng minh khó khăn kiểm soát hoàn | BR-03 Must · Tách gross còn phải hoàn, ưu tiên trước đòi tiền cho cửa hàng. | Hàng đợi và nháp · GET M/queue, POST K/propose | UC-B. Hai lần thu, hoàn gross 931.000 đ. Có hoàn đang chờ thì kiểm lại, không tạo yêu cầu trùng. |
| P1/P3 · Đòi nhầm hãng hoặc quá sớm | N16, N37, BTC A | BR-04 Must · Đòi net COD đúng bên khi đã quá hạn và đủ dữ liệu. Nếu còn hạn thì hẹn kiểm. | Kế toán · GET K, POST K/propose | UC-A đòi 418.460 đ. UC-C thiếu 0 đ, không claim, hẹn 04/12. |
| P3 · Điều tra thiếu chứng cứ | N18–19, BTC §6.2 | BR-05 Must · AI dẫn chứng và nêu phần thiếu. Mã nghiệp vụ chốt số, ngày và lựa chọn hợp lệ. | Điều tra · GET K/investigation, K/questions, POST K/disposition, K/propose | UC-D, H. So giờ giao với cam kết. Đổi số, ref ngoài phạm vi hoặc thiếu căn cứ thì không cho dùng kết luận sai. |
| P2/P3 · Ký thiếu người hoặc đóng nhầm | BTC §6.4 | BR-06 Must · Ký đúng bản, truy được người ký, bàn giao mô phỏng và phân biệt báo đã trả với thực nhận. | Hộp duyệt · POST P/approve, P/reject, K/handoff, K/progress, GET K/audit | UC-B, E. Sai bản 409, ký trùng ở bước hai 403. Không ghi nhận thu hồi chỉ vì đã ký hoặc đối tác báo trả. |
| P4 · Chọn kênh trên mẫu sai | N07, N38, BTC §6.2–6.3 | BR-07 Must · Theo merchant/kênh hiện tỷ lệ khớp, phí và khoản trừ, tốc độ, chênh chưa xử lý, tuổi nợ, thu ngoài bán hàng. So phương án giữ/đổi với VPBank khi áp dụng. | Chủ, Kênh thu · GET M/channels, M/recommendations, /api/owner/dashboard | UC-F. MCH-018 và MCH-011 có mẫu số, đúng phương thức, điều kiện đảo lựa chọn. Không điền giá sandbox cho VPBank. |
| P4 · Lộ dữ liệu hoặc đồng ý sai mục đích | BTC §6.4 | BR-08 Must · Giới hạn merchant, che người mua, ghi cấp/rút riêng từng mục đích. Kiểm quyền trước khi dùng doanh thu cho mục đích mới. | Chủ, Quyền dữ liệu · GET/POST M/consent. GET K/trace theo quyền | UC-G, H. Thử kế toán, merchant khác, hai mục đích và phiên bản cũ. Kiểm cả prompt, log, video. Thiếu quyền hợp lệ phải chặn. |
| P3 · Mất kinh nghiệm | Giả thuyết nội bộ cần kiểm | BR-09 Should · Tìm hồ sơ tương tự và cảnh báo lặp có nguồn trong cùng merchant. | Tri thức · GET M/alerts, K/similar, M/knowledge | UC-I. Replay ngày 14/10, hai hồ sơ riêng. Tiền lệ không bổ sung số tiền vào vụ hiện tại. |
| P4 · Chưa đo công tiết kiệm | BTC B, N19 | BR-10 Could · Ghi phút theo kỳ thử và nhật ký lô đối chứng. | Chủ · POST M/strategy/trials/time và nhật ký ngoài ứng dụng | §17. Tách tự khai với thời gian được quan sát. Không suy ra lương tiết kiệm. |
| P2/P4 · Vượt thẩm quyền | BTC §6.4 | BR-11 Won’t · Không thực thi giao dịch, ghi sổ, gửi khiếu nại thật, quản két hay chấm điểm vay. | Không có API thực thi. POST K/handoff chỉ mô phỏng. | UC-E, G. Phân biệt trạng thái nháp, ký và kết quả mô phỏng. Không có chứng từ ngân hàng thật do ứng dụng tạo. |

**Lộ trình ngoài phạm vi nghiệm thu vòng 2.** Các hàng sau đều ghi Won’t trong MVP. Chưa cam kết thời điểm triển khai. Chức năng hiện hữu chỉ chứng minh phần được nêu ở cột thứ ba.

| Mã và vấn đề | Phần để sau vòng 2 | Phần gần nhất đã có | Điều kiện nghiệm thu tương lai |
|---|---|---|---|
| BR-09 mở rộng · P3 | Tái dùng xuyên suốt từ điều tra đến bàn giao có kiểm nguồn từng tác vụ. | BR-09 Should, GET K/similar | UC-I chỉ thử tìm hồ sơ. UC-K/M kiểm quyền và phụ thuộc khi tái dùng. |
| BR-12 · P2/P3 | Tự đổi bước theo phản hồi đúng phiếu đang mở. | POST K/propose và GET K/export cho bản hiện hành | UC-J. R17 đang mở thì bổ sung, không tạo phiếu thứ hai. |
| BR-13 · P2/P3 | Chuyển ca có xác nhận độc lập, lời hẹn và mọi khoản bù từng phần. | POST K/progress và M/assignments | UC-K. Nhận 30.000/50.000 đ thì giữ mở 20.000 đ. Đo phút bàn giao và số lần hỏi lại trước khi xếp ưu tiên. |
| BR-14 · P3/P4 | Chứng minh cơ chế gây lỗi và tác động của biện pháp sau áp dụng. | GET M/strategy/trials, POST M/strategy/trials/compare có so trước/sau | UC-L. Bác giả thuyết khi có phản ví dụ, không gán quan hệ nhân quả từ hai kỳ. |
| BR-15 · P3/P4 | Rút quyền lan tới mọi bản tạm và bản nháp phụ thuộc vào trí nhớ. | GET M/knowledge, POST M/knowledge/{item_id}/{decision} | UC-M. Hai cửa hàng cùng chủ, rút quyền một nơi không đổi nơi kia. |
| BR-16 · P1/P2/P3 | Tra nguồn công khai có kiểm quyền từng ý, duyệt và phát hành lại khi điều khoản đổi. | GET K/policy, POST K/policy/amendments có quy trình nội bộ | UC-N. Chặn dữ liệu tới muộn sau rút quyền. Nguồn chưa duyệt không đổi tiền hay ngày. |

**Bằng chứng trong mã nguồn.** Từ thư mục tests/backend, kiểm BR-01–04 tại financial_intelligence/test_demo_situations.py và financial_intelligence/test_forecast_practice.py, BR-05–06 tại investigation/test_counterevidence.py và recovery/test_decision_review.py, BR-07 tại presentation/test_owner_channels.py, BR-08 và 11 tại governance/ và e2e/test_demo_workflow.py, BR-09–10 tại knowledge/test_routes.py và api/test_strategy_trials.py. Mỗi bảng dưới ghi điều kiện đạt, không mặc định mọi kịch bản đã được kiểm trên bản nộp.

## 10. Quy tắc tính tiền và ghép chứng từ

[TK] là tham số thiết kế ngày 19/12/2026. [BTC] giữ nguyên Phụ lục A và B. Mốc tuổi nợ phục vụ phân công, không thay đổi hạn hợp đồng.

| Tham số và nguồn | Giá trị, phép kiểm | Lý do, ca biên và người xử lý |
|---|---|---|
| Chốt và lịch [BTC A] | 23:59:59 ngày 02/12/2026, UTC+7. Thứ Hai–Sáu trừ 02/09/2026. Dùng hợp đồng đúng merchant, đối tác, phương thức và ngày hiệu lực. | Cùng mốc so và cùng lịch để không dùng dữ liệu tương lai. Thiếu hợp đồng xác định được thì kế toán xin bản đúng kỳ. |
| Net [BTC A], `forecast.py` | Cơ sở bán = GMV − giảm của merchant. Net = cơ sở bán + trợ giá sàn + ship khách trả − phí xử lý − hoa hồng − khấu trừ − ship merchant chịu. Phí xử lý = từng tỷ lệ `percent_bps` và `payment_fee_bps` nhân tiền khách trả/10.000, cộng phí cố định. Hoa hồng và khấu trừ trên cơ sở bán. | Tách khoản merchant chịu khỏi trợ giá. 150 bps với hộ trên sàn là điều khoản sandbox. Không thay bằng luật thuế. Khi chia thanh toán, tính phí xử lý từng lần thu, khoản cấp hóa đơn chỉ tính một lần. |
| Làm tròn và rail [BTC A, TK] | Từng thành phần tỷ lệ làm tròn tới 1 đ, nửa đồng lên. Dung sai sau làm tròn 0 đ cho các phép so chính xác. Chọn rail duy nhất khớp phí quan sát từ bảng kê, nếu thiếu dùng bản ghi thu. Nếu chưa phân biệt được thì ưu tiên nội địa và ghi giả định. | 0,5 đ → 1 đ. Lệch 1 đ là chênh để kiểm, không tự thành lệnh đòi. Khi rail chỉ là giả định, phân biệt net điều tra với net hợp đồng đã xác minh. `forecast.py`. |
| Ngày nhận [BTC A] | Dùng giờ hoàn tất, thiếu thì khởi tạo. COD dùng giờ đặt. Nếu giờ ≥ cut-off hợp đồng hoặc ngày nghỉ, chuyển sang ngày làm việc tiếp theo rồi cộng SLA hợp đồng. COD cộng 7 ngày làm việc. Thiếu capture thành công hoặc xác nhận hãng đã thu COD thì không công bố ngày. | Đúng giờ chốt đã phải dời. Đơn thứ Bảy 21/11 quy về 23/11, dự kiến 02/12. Trạng thái held chỉ có lịch kiểm nội bộ. |
| Ân hạn [BTC A] | Cộng 1 ngày làm việc vào ngày dự kiến. Quá hạn khi ngày chốt **>** ngày hết ân hạn. Ngày kiểm đầu tiên là ngày lịch tiếp theo. | Đến hết 03/12 vẫn không đòi UC-C. Kiểm lại 04/12 bằng dữ liệu mới. Đòi hãng phần net, không ghi đang về thành mất. |
| Khóa [TK], `matching.py` | Cùng merchant. Mã cổng khớp duy nhất mã đơn kênh được ưu tiên trước mã OMS, lưu xung đột. Dòng bảng kê theo đối tác + mã giao dịch rồi mã kênh. Một `bank_reference` thuộc đúng một lô có thể nối nhiều dòng ngân hàng cùng `end_to_end_id` nếu tài khoản không mâu thuẫn. So tổng dòng, đầu lô và tổng ngân hàng. | Cho phép ghi Có nhiều lần và đảo giao dịch. Hai lô chung ref hoặc xung đột tài khoản thì xác minh. Điều chỉnh không quy được về đơn để ở kỳ. Không suy từ thứ tự hay mô tả. |
| Chuyển khoản trực tiếp [TK], `context.py`, `matching.py` | Chỉ xét khoản TRANSFER chưa thu thành công, không có dòng quyết toán liên kết, có số tiền. Báo Có ứng viên phải bằng đúng tiền, từ ngày khởi tạo D đến D+5 **ngày lịch**, gồm hai đầu. Nếu nhiều ứng viên, lọc bằng tên chuẩn hóa. Đòi duy nhất hai chiều. | Đệm hai ngày cuối tuần và tối đa ba ngày cho việc ghi nhận muộn là giả thuyết vận hành, giới hạn nguy cơ trùng số tiền giữa nhiều tuần. D−1, D+6 hoặc lệch 1 đ không ghép. D+5 vẫn phải qua kiểm duy nhất. Kế toán xem tay trường hợp mơ hồ. Không dùng cửa sổ này làm SLA. |
| Tuổi khoản mở theo kênh [TK], `analytics.py` | Đếm ngày **làm việc** từ `due_with_grace` đến ngày chốt. 0–5, 6–20, >20. Thiếu mốc hoặc mốc ở tương lai thì `unknown`. Tách thiếu và dư, chỉ phân nhóm khi xác định được số còn mở. | 5 ngày cho vòng rà tuần, 20 ngày xấp xỉ bốn vòng trước soát tháng. Đề nghị kế toán rà tuần đầu, trưởng nhóm rà các tuần sau, chủ xem khoản tồn qua bốn tuần. Không tự chuyển cấp hoặc đổi hạn. Thử 5/6, 20/21 và ngày rỗng. |
| Chỉ số [TK], `analytics.py` | Khớp theo số capture và theo giá trị có mẫu số tương ứng. Tỷ lệ ngoại lệ theo đơn. Phí hiệu dụng = phí quan sát/cơ sở chịu phí × 10.000 bps. Tốc độ P50/P90 theo ngày làm việc trên khoản đã về. Đo đúng hạn theo ngày dự kiến. Chỉ đòi sau ân hạn. | Đọc cả điển hình và phần chậm. Một khoản trong ân hạn có thể trễ SLA nhưng chưa được đòi. Không đủ mẫu thì để trống. Tách vốn chủ, lãi và phí ngân hàng. Khoản Có chưa định danh phải xác minh trước khi ghi doanh thu. |

Trong báo cáo chủ doanh nghiệp, mẫu số đúng hạn gồm cả đơn đã đến hạn mà chưa nhận hoặc nhận thiếu. Theo dõi riêng tiền còn trong kỳ chi trả, không tính vào khoản mở. Các nhóm tuổi dùng ngày làm việc sau ân hạn.

**Kiểm độ nhạy của quy tắc.** [DATA] Thử thay cửa sổ ghép chuyển khoản trên bộ BTC bằng hàm ghép thực, không gọi AI. 40 merchant, 25 giao dịch chuyển khoản thỏa điều kiện đầu vào. Với D+0, +1, +3, +5, +7, +10, số liên kết lần lượt 19, 23, 25, 25, 25, 25. Ở D+5 có 19 liên kết cùng ngày, 4 sau một ngày và 2 sau hai ngày. Không có lợi ích tăng thêm quan sát được của 5 so với 3 trên mẫu này. Đếm liên kết chưa đo độ đúng. [PILOT] Kế toán xác minh độc lập cả cặp ghép và khoản bỏ ngỏ, so số ghép sai, bỏ sót, phút rà lại ở các cửa sổ. Ưu tiên cửa sổ ngắn nhất không làm tăng sai sót hoặc bỏ sót có giá trị. Với tuổi nợ, so tỷ lệ còn mở và số lần phải chuyển cấp tại ngày 5, 20 theo từng đối tác. Không dùng kết quả đó thay ân hạn của BTC.

## 11. Ngưỡng cảnh báo và chốt phê duyệt

| Tham số và nguồn | Giá trị, phép kiểm | Lý do, ca biên và người xử lý |
|---|---|---|
| Hàng đợi [BTC §6.4, TK], `case_priority.py`, `recovery/actions.py` | Hạng 1 tiền khách bất kể giá trị, 2 rủi ro hạn, 3 còn lại. Với CHARGEBACK và PAYOUT_NETTING, hạn chưa biết hoặc ≤ hôm nay + 2 ngày làm việc là rủi ro. Cùng hạng ưu tiên hạn rủi ro chưa rõ, hạn sớm, rồi giá trị lớn. Mã hồ sơ chỉ phá hòa thứ tự hiển thị, không quyết định chẩn đoán. | Dành một ngày gom chứng cứ và một ngày kiểm, ký. Hạn đúng hôm nay còn xem xét, đã qua thì không đề xuất claim/phản biện theo hạn cũ. Hạn thiếu cần hỏi ngay. |
| Lịch nhắc [TK], `recovery/policy.py` | Chargeback thiếu hạn nhưng có ngày thông báo thì hẹn kiểm sau 5 ngày làm việc tính từ thông báo. Hoàn đang chờ thì kiểm ngày làm việc kế tiếp. | Một vòng rà tuần là mốc dự phòng nội bộ, không cho phép trì hoãn xác minh hạn thật với acquirer. Không hoàn lần hai khi còn yêu cầu đang chờ. |
| Duyệt [BTC §6.4], `approval.py` | Hành động cần một chủ hoặc kế toán có tên. Hai người nếu >1.000.000 đ hoặc liên quan sổ ở bất cứ giá trị nào. Kế toán ký đầu, chủ hoặc kế toán khác ký sau, đúng phiên bản. Theo dõi thuần túy không phải lệnh. | §15 kiểm sáu tổ hợp. Không đổi sổ, 999.999 và 1.000.000 đ cần 1 người, 1.000.001 đ cần 2. Đổi sổ dù 1 đ cần 2, kể cả UC-B 931.000 đ. Bản mới ký lại. |
| Kiểm độc lập [TK], `governance/decision_review.py` | Mặc định enforce. Điểm cao nhất <0,35 mới có thể qua. Từ 0,35 đến dưới 0,80 xem lại, từ 0,80 chặn. Thiếu kết quả hợp lệ, sai phiên hoặc luật cứng bác thì không cho qua. | Ngưỡng thấp ưu tiên phòng sai tiền, ngưỡng cao phân biệt mức cảnh báo. Cả review và block đều không ký trong enforce. Chưa hiệu chuẩn thành xác suất tổn thất. Kiểm 0,349/0,350/0,799/0,800 và mất kết nối. |
| Lặp [TK], `knowledge/alerts.py` | ≥2 mã hồ sơ độc lập cùng nguyên nhân, bên chịu trách nhiệm và bước trong 30 ngày lịch, từ D−29 tới D. | Một vụ chưa chứng minh tái diễn. Gói trong một chu kỳ vận hành gần nhất. Không đếm hai dòng cùng vụ, D−30 ra ngoài. |
| Tập trung [TK], `knowledge/alerts.py` | ≥10 đơn của kênh, cận dưới Wilson hai phía 95% (z=1,96) của tỷ lệ đơn ngoại lệ **>** tỷ lệ chung merchant. Mỗi đơn tính một lần. | Sàn 10 tránh phát cờ từ vài đơn. Wilson giảm nhiễu khi mẫu nhỏ. 9 đơn hoặc bằng mức chung không phát cờ. Đây là sàng lọc, chưa chứng minh nguyên nhân hay khác biệt thống kê độc lập. |
| Cờ lớn [TK], `knowledge/alerts.py` | ≥1 triệu đồng hoặc có tiền khách. Một hồ sơ lấy mức cao nhất, nhóm cộng theo hồ sơ riêng. | Đồng bộ mốc chú ý với kiểm soát tiền, giữ dấu ≥ để không bỏ sót ngay biên. Cờ không tăng số chữ ký. |
| Tiền lệ [TK], `knowledge/build.py`, `harvest.py`, `api/routes/knowledge.py` | Mốc lịch sử 31/10/2026, riêng với mốc BTC. Gợi ý chờ từ lịch sử cần đúng đối tác và ≥3 khoản tự về độc lập, có ngày, không phải tiền khách. Tìm tương tự mặc định k=5, API cho 1–50. | Chốt lịch sử trước kỳ đánh giá để tránh nhìn trước. Ba khoản mới có trung vị ít phụ thuộc một lần bất thường. Năm ca để đọc nhanh, giới hạn truy vấn 50. Tiền lệ không sửa hợp đồng. |
| Thử cải tiến [TK], `financial_intelligence/trial_metrics.py` | Hai kỳ liền nhau 14 hoặc 28 ngày lịch mỗi bên, cùng cửa hàng, kênh và phương thức. Đủ hai kỳ và ≥5 quan sát cho từng chỉ số ở mỗi bên mới hiện chênh. | Cân thứ trong tuần, tránh lấy một giao dịch làm xu hướng. 4/5 phải để trống. 5/5 mới đủ hiển thị, chưa đủ xác nhận hiệu quả. |
| Chi phí vốn [BTC B, TK] | 12%/năm cho chiết khấu. Dùng cùng mức làm giả định riêng cho giá trị nhận sớm, ngày lịch/365. | Thống nhất phép thử, không phải lãi vay của khách hay biên FTP. Treasury thay bằng chi phí vốn thích hợp khi có căn cứ. |

## 12. Pháp lý, thời hạn và thẩm quyền xử lý

[NGHIÊN CỨU] Phân biệt **ngày đối tác phải chuyển tiền** với **hạn gửi tra soát**, **hạn tổ chức thanh toán trả lời** và **hạn phản biện thẻ**. Bốn mốc có thể cùng xuất hiện trên một hồ sơ nhưng khác người chịu trách nhiệm. Thời hạn theo luật không phải ngày ngân hàng cam kết ghi Có cho từng kênh.

| Căn cứ và phạm vi | Kiểm soát cần có | Trường hợp không được làm |
|---|---|---|
| N22–N25 · Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 hiệu lực 01/01/2026. NĐ 13/2023 là khung tiền nhiệm; NĐ 356/2025 hiệu lực cùng ngày với Luật, có điều khoản chuyển tiếp. NĐ 392/2026 sửa một số thủ tục từ 15/11/2026. | Ghi mục đích, quyền và phạm vi dữ liệu; che tên, điện thoại, địa chỉ khách trước prompt, log và hồ sơ gửi ngoài khi không cần. Hồ sơ và tri thức chỉ trong một merchant. | Không coi một ô đồng ý là căn cứ đầy đủ cho mọi xử lý. Không dùng doanh thu đã xác minh để chào dịch vụ/tài trợ khi chưa có quyết định riêng. Pháp chế kiểm lưu giữ, nhà xử lý và chuyển dữ liệu trước pilot thật. |
| N26 · NHNN, Điều 6 văn bản hợp nhất 75/VBHN-NHNN. Với dịch vụ thanh toán thuộc phạm vi: thời hạn cho khách đề nghị tối thiểu 60 ngày từ giao dịch; trả lời hoặc xử lý theo thỏa thuận nhưng tối đa 30 ngày làm việc từ tiếp nhận. | Ghi sự kiện giao dịch và tiếp nhận riêng. Khi đủ điều kiện bồi hoàn, tối đa 5 ngày làm việc kể từ thông báo kết quả; khi chưa xác định lỗi sau hạn xử lý, 15 ngày làm việc tiếp theo để thỏa thuận. | Không hứa ai khiếu nại cũng được hoàn, không gán thời hạn này cho mọi tranh chấp thương mại, COD hay chargeback. |
| [BTC] Phụ lục C; N16, N21 · COD theo hợp đồng vận chuyển; giấy phép trung gian thanh toán là vấn đề pháp lý riêng. | Hãng cung cấp xác nhận đã thu, bảng chuyển tiền và mã đối soát. Kế toán merchant liên hệ hãng khi có bằng chứng quá hạn; đối chiếu tiếp báo Có. | Không coi tiền hãng đang giữ là tiền gửi bảo đảm tại VPBank. Không quy một lịch chuyển của GHN cho mọi hãng hoặc mọi hợp đồng. |
| [BTC] Ghi chú về tranh chấp thẻ | Acquirer xử lý phần thuộc ngân hàng; người bán chuẩn bị chứng cứ. Lưu reason code, hạn phản hồi riêng và nguồn thông báo. Không có hạn: dùng cảnh báo rủi ro tại §11. | Không tự gửi phản biện, không dùng hạn người mua khiếu nại làm hạn merchant trả lời. |

[THIẾT KẾ] Finora minh họa các điểm kiểm soát, không chứng nhận tuân thủ pháp luật hay thay quy trình giải quyết khiếu nại chính thức. Không gộp quyền chia sẻ, quyền ký hồ sơ và quyền thực hiện lệnh.

<a id="use-cases"></a>

## 13. Use Cases & User Stories · Nghiệm thu bằng dữ liệu BTC

[BTC] Bốn kịch bản dưới đây sử dụng dữ liệu tổng hợp có chủ đích, đọc tại 23:59:59 ngày 02/12/2026, giờ Việt Nam. UC-A, UC-B, UC-C là ba tình huống BTC chỉ định; UC-D là tình huống đội chọn. UC-I bổ sung một ca tri thức, xem tại mốc lịch sử riêng. Đây là **kết quả kỳ vọng** để giám khảo kiểm, không phải quan sát về hành vi merchant ngoài thị trường.

### UC-A · Đòi đúng khoản COD · BR-01/02/04/06

[THIẾT KẾ] Là kế toán, tôi muốn đòi hãng phần merchant thực sự được nhận, không đòi toàn bộ giá trị giao hàng.

[NGHIỆM THU] Cho MCH-018, ORD-00047: SHP-000003 xác nhận đã thu, PAY-000045 và CTR-0211 quy định 436.000 − 17.540 = 418.460 VND; dự kiến 14/09/2026, hết ân hạn 15/09. [THIẾT KẾ] Khi chưa có khoản quyết toán tương ứng tại mốc BTC, phải hiện `COD_NOT_REMITTED`, soạn tra soát hãng đúng 418.460 VND, giao kế toán phụ trách. Không đổi sổ: một người có quyền ký đúng bản trước bàn giao mô phỏng. Không ghi nhận đã thu hồi khi mới ký.

### UC-B · Ưu tiên tiền khách · BR-02/03/06

[THIẾT KẾ] Là kế toán, tôi muốn thấy nghĩa vụ hoàn gross trước hồ sơ đòi tiền về cho cửa hàng, ngay cả khi báo Có khớp tổng.

[NGHIỆM THU] MCH-011, ORD-00373 ngày 02/12/2026. PAY-000368 và PAY-000369 cùng thu 931.000 đ, tổng 1.862.000 đ. Hai lần net 922.807 đ khớp lô 1.845.614 đ. Chưa hoàn cho khách. Ưu tiên hoàn 931.000 đ thu thừa qua PAY-000369. Đề xuất đổi sổ cần **hai tài khoản có tên**. Sau kiểm tra độc lập, Mai xác minh PAY-000369, TXN-000363, số tiền, mã xác minh và phiên dữ liệu rồi ký. Hồ sơ chờ người khác ký, chưa bàn giao. Nếu biên nhận cho thấy toàn bộ khoản hoàn đang chờ trước bước hai, chặn bản cũ. Mai phải thấy phiên mới, tiền đang chờ và ngày kiểm lại. Không lập lệnh mới.

### UC-C · Không hành động, chờ · BR-01/04

[THIẾT KẾ] Là kế toán, tôi muốn bỏ qua tra soát khi tiền vẫn đang về theo lịch và biết ngày kiểm lại.

[NGHIỆM THU] Cho MCH-018, ORD-02186, PAY-002183, SHP-000136 và CTR-0210: đơn đặt thứ Bảy 21/11/2026 lúc 18:58, sau giờ chốt 17:00. Dời ngày gốc sang thứ Hai 23/11 rồi cộng 7 ngày làm việc. Net = 134.000 − 13.010 = 120.990 VND; dự kiến 02/12/2026, hết ân hạn 03/12. [THIẾT KẾ] Khi chốt 02/12, hiển thị `IN_TRANSIT`, đang về 120.990 VND, thiếu 0 VND, hẹn 04/12. Không tạo claim, không yêu cầu duyệt tài chính. Đến ngày kiểm lại thì mở hồ sơ để đánh giá chứng từ mới; không tự kết luận mất tiền.

### UC-D · Sàn trừ phạt giao trễ dù giao đúng hạn (đội chọn) · BR-02/05/06

[THIẾT KẾ] Là kế toán, tôi muốn biết vì sao tiền sàn trả thấp hơn số sổ đang chờ thu, và khoản trừ nào sai, mà không phải dò từng dòng bảng kê.

[NGHIỆM THU] Cho MCH-011, ORD-00655 (Shopee, PAY-000653): bảng kê STL-00513 gồm sáu dòng STL-00513-001…006, chỉ mang mã đơn sàn và mã giao dịch, không có `order_id`. Theo hợp đồng, số net được nhận là 162.000 + 20.000 − 13.770 − 2.130 − 20.000 = 146.100 VND; tiền thực về 131.100 VND. Dòng STL-00513-006 trừ 15.000 VND “phạt giao trễ”, trong khi đơn giao lúc 10:31:44 ngày 25/09/2026, sớm 20 phút so với cam kết 10:51:44.

[NGHIỆM THU] Báo Có BNK-000518 và `bank_booked_vnd` cùng là 131.100 đ. Sau đối chiếu net hợp đồng 146.100 đ, `open_ar_vnd` còn 15.000 đ. Khách nhận sớm 20 phút, chưa rõ giờ bàn giao cho hãng. Kế toán hỏi sàn ngay về hạn khiếu nại và căn cứ dòng phạt STL-00513-006. Xác minh 15.000 đ, yêu cầu thanh toán 0 đ. Một người duyệt yêu cầu chứng từ không đổi sổ. Chưa kết luận sàn phạt sai hay đã thu hồi.

### UC-I · Hai lần bỏ sót phí giao khách trả (tri thức) · BR-02/05/09

[NGHIỆM THU] Replay MCH-018 ngày 14/10/2026: ORD-00394 (STL-00295-001/002) và ORD-01107 (STL-00877-001/002) cùng `SHIPPING_OMITTED`, thiếu 35.000 VND mỗi đơn. [THIẾT KẾ] Là kế toán, khi thấy cảnh báo cùng bên ONEPAY và cùng bước quyết toán trong cửa sổ 30 ngày, tôi mở được chứng từ riêng của mỗi đơn. Tiền vẫn xác định theo từng chứng từ; không đòi gộp vì AI thấy giống nhau. Không diễn giải cảnh báo replay như cảnh báo tại ngày chốt tháng 12.

## 14. Nghiệm thu quyền, xử lý, phòng ngừa và bộ nhớ

### UC-E · Duyệt, trả lại hoặc dừng · BR-05/06

[THIẾT KẾ] Là người ký, tôi cần xem bản đề xuất, ảnh hưởng sổ, căn cứ và người đã ký. Ca đổi sổ cần kế toán ký đầu, chủ hoặc kế toán khác còn quyền ký tiếp. Thiếu người thì giữ hồ sơ. Ký trùng trả 403, bản hết hiệu lực trả 409. Trả lại thì dừng bản đó, lưu lý do cho người sửa. Nhật ký ghi người, vai trò, thời điểm, quyết định và phiên bản. Tiền về trước bàn giao được ghi là tự về.

### UC-F · So sánh kênh, không ưu ái ngân hàng · BR-07

Là chủ doanh nghiệp, tôi cần biết khi nào nên giữ kênh và điều kiện nào đủ để thay đổi.

[NGHIỆM THU] So MCH-018 và MCH-011 trên cùng kỳ, nêu rõ kênh, phương thức, đối tác, mẫu số và phần thiếu. Với một đề nghị giữ hoặc chọn dịch vụ ngoài VPBank, trình bày phương án VPBank gần nhất theo đúng luồng. MerchantQR cho QR, POS/SmartPOS hoặc SoftPOS cho thẻ tại quầy, EcomPay cho thanh toán web độc lập. QR định danh giúp ghép đơn trực tiếp, không thay nghĩa vụ chuyển COD của hãng. Với tiền sàn giữ, nêu rõ giới hạn thay thế. Không gán phí hoặc tốc độ chưa có căn cứ cho VPBank. Chỉ đổi khi có báo giá áp dụng cho đúng merchant, thời gian ghi Có, chi phí vận hành và chuyển đổi tốt hơn theo mục tiêu chủ đã chọn. Nếu chưa đủ chứng cứ thì giữ phương án hiện tại và nêu điều cần kiểm.

MCH-011 giữ Shopee và TikTok. Trên website, thử kiểm ngày hiệu lực của biểu phí MoMo. MCH-018 giữ website và thử so phí vận chuyển khách trả trên nhóm OnePay. Đối chiếu riêng nhóm tiền mặt tại quầy. Không có cổng thanh toán thay thế trực tiếp cho tiền mặt. Kỳ theo kênh và bộ lọc dòng tiền 28 ngày có mốc riêng, không gộp hai mẫu.

### UC-G · Quyền sử dụng dữ liệu · BR-08

[MVP] Là chủ được phân quyền, tôi mở Quyền dữ liệu để xem, cấp hoặc rút riêng `financing_share` và `bank_service_offer`. Khi chưa ghi nhận, bản ghi từng mục đích rỗng, phiên bản 0. Cấp một mục đích, kiểm người cấp, thời điểm, phiên bản mới và mục đích còn lại không đổi. Rút đúng phiên bản, kiểm `revoked_at` và lịch sử. Gửi phiên bản cũ trả 409, tài khoản kế toán hoặc ngoài phạm vi trả 403. Đối soát nội bộ vẫn độc lập. Ngay trước khi dùng doanh thu đã xác minh cho mục đích mới, hệ thống kiểm đúng cửa hàng, mục đích và hiệu lực. Chưa cấp, sai mục đích, đã rút hoặc không đọc được quyền thì chặn. Không có bước chuyển doanh thu cho bên cấp vốn hay chào dịch vụ.

### UC-H · Thiếu chứng từ hoặc AI trả lời sai · BR-02/05

[THIẾT KẾ] Là kế toán, tôi muốn biết câu hỏi nào còn mở. Nếu sao kê thiếu hoặc định danh mâu thuẫn, khi AI điều tra phải phân biệt dấu hiệu, giả thuyết và kết luận có chứng từ. Hỏi đúng bên giữ chứng từ; xác nhận của người không tự biến thành bằng chứng từ hệ thống. Nếu AI đổi số tiền, dẫn bản ghi ngoài merchant hoặc chọn hành động ngoài danh mục, loại kết quả và dùng phương án an toàn; không trình yêu cầu truy thu chưa đủ căn cứ.

[PHẠM VI] Nghiệm thu UC-A–H. UC-I minh họa vụ lặp. UC-J–N là thiết kế, chưa tính là ca đã chạy. MVP dùng định danh demo. Trước lô thật, kiểm định danh, che dữ liệu, bên nhận và lưu vết theo §17.

## 15. Phương pháp kiểm thử và giới hạn diễn giải

[BTC] **Chỉ để nghiệm thu:** dữ liệu BTC là tổng hợp, cố ý làm ngoại lệ xuất hiện nhiều hơn. Dùng để kiểm đúng quy tắc, luồng thao tác và các nhánh an toàn. Không dùng để ước lượng cơ cấu kênh, tần suất sai, nhu cầu thị trường, số giờ của kế toán hay lợi ích tài chính thực tế.

| Lớp kiểm và tham chiếu | Bằng chứng cần lưu khi nghiệm thu | Tiêu chí không đạt |
|---|---|---|
| Tính tiền và ngày · `test_practice_set_50_of_50` | So từng đơn trong bộ 50 bài chuẩn với net/hạn tham chiếu; giữ cả ngày rỗng. Kiểm trước/đúng/sau cut-off, ngày nghỉ và ân hạn. | Một số hoặc một ngày không đúng quy tắc; điền kết quả khi chứng từ không đủ. |
| Truy vết và tính bất biến · `test_traces_carry_rule_and_evidence` | Từ từng UC mở được ref và quy tắc; thử đổi thứ tự dòng, khóa trùng, thiếu sao kê, hồ sơ hai merchant. | Dựa vào tên đơn, thứ tự dòng hay câu mô tả để đoán; ghép chỉ vì cùng số tiền. |
| Luồng người dùng · UC-A…H và tiện ích I | Ghi tài khoản, thời điểm, phiên bản, đầu ra mong đợi và đầu ra thực tế. Kiểm hai merchant view và điều kiện đối chiếu VPBank. | Nhầm gross/net; nhánh chờ sinh claim; hoàn tất chỉ vì đối tác xác nhận đã tiếp nhận. |
| Hàm tính · `test_exact_threshold_never_overrides_books_requirement` | Với 999.999 / 1.000.000 / 1.000.001 đ, cần 1 / 1 / 2 người nếu giữ nguyên sổ. Đổi sổ luôn cần hai. | Sai số người ký ở bất kỳ tổ hợp nào trong sáu tổ hợp. |
| API ký · `test_refund_signature_binds_exact_charge_and_rejects_stale_or_crafted_requests` | Tắt Decision 2. Sau hoàn một phần còn 631.000 đ. Thiếu phiếu hoặc sai tiền trả 400, phiên cũ trả 409, ký trùng trả 403. | Sai mã lỗi hoặc lưu chữ ký không hợp lệ. Biên nhận mới phải chặn bước hai trên bản cũ. |
| Giao diện UC-B · `approval-browser.py` | Mai xác minh lần thu thừa, Hà ký bước hai. Đối chiếu nhật ký bàn giao mô phỏng. Mẫu này chỉ kiểm ca 931.000 đ có đổi sổ. | Giao trước khi đủ hai chữ ký, gửi thật hoặc ghi đã hoàn khi mới bàn giao. |
| Kiểm tác dụng của ngưỡng · `test_all_alert_types_have_real_dataset_examples` | Replay 14/10 cho cảnh báo lặp; trong kiểm thử còn có ca cờ lớn và tập trung kênh. Kiểm biên bằng `test_alert_boundaries` với trường hợp ngay trong/ngoài cửa sổ. | Không có ví dụ kích hoạt khi đủ điều kiện, hoặc cảnh báo khi chưa đủ. **Chỉ là kiểm “có bao giờ kích hoạt” trong sandbox**, không xác nhận độ chính xác hay ngưỡng tối ưu ngoài thị trường. |

### Đánh giá AI trên dữ liệu giả lập

Ngày 13/12, so với luật, cả hai nhánh AI đổi 0/34 hành động thu hồi và 51/79 quyết định kênh, đều từ giữ sang thử đổi quy trình. Thêm tri thức vào AI không đổi quyết định ở hai nhóm. Chưa có nhãn độc lập chứng minh thay đổi tốt hơn.

Trước khi siết bộ lọc, AI ghép đúng 29/35 cặp. Hiện 0/12 bảng lạ có tiêu đề được phép gửi cho AI. Khi cố ý đưa câu sai vào báo cáo điều tra, luật thay 2/12 câu, Gemini phát hiện thêm 9, bộ lọc riêng giữ câu còn lại. Chỉ phát hiện 1/3 xung đột nguồn sau chốt. Một câu nghi ngờ quá hạn sai vẫn qua kiểm tra. Xem evaluation.md cho thiết kế và giới hạn. Đây không phải kết quả thu hồi hay giảm giờ thực tế.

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

[ĐỀ XUẤT] Thử 8 tuần với 12 SME tự nguyện để tìm lỗi quy trình. Trước lô thật, chủ SME xác nhận quyền từng nguồn, Pháp chế duyệt mục đích, An toàn thông tin kiểm phân quyền và cách ly, Vận hành xác nhận điều kiện dừng. Thiếu xác nhận thì chưa nhận dữ liệu. Duyệt riêng chi phí. Tuần 1–2 đo cách hiện tại, tuần 3–6 so lô tương đương, tuần 7–8 kiểm độc lập.

Ghép lô theo SME, kênh, phương thức, số đơn và độ khó. Đổi thứ tự xử lý giữa cách hiện tại, chỉ dùng luật và luật có AI. Cuối tuần 2, người kiểm độc lập dùng độ biến thiên ban đầu để tính cỡ mẫu đủ phát hiện mức giảm 20%, tính cả sự phụ thuộc giữa các lô cùng SME. Chốt số lô ghép tối thiểu mỗi nhánh, gồm cả mức tối thiểu cho lô không cảnh báo. Kiểm chứng từ gốc cả hai nhóm. Kế toán ghi phút thao tác/100 đơn, giờ dùng lại và việc thay thế. Báo số lô, tỷ lệ kết luận đúng và số hồ sơ thiếu chứng từ. Kiểm lại khi lần lượt bỏ từng lô ghép.

Vận hành phải ghi nhận 0 vụ đòi trước hạn trên toàn bộ ca còn hạn đã kiểm, 0 vụ lộ dữ liệu, ký sai hoặc thực thi thật trên tất cả lần thử. Mọi nghĩa vụ tiền khách đã xác minh phải nằm trong nhóm ưu tiên đầu. Mẫu số bằng 0 thì báo chưa kiểm được. Có vi phạm thì dừng nhánh liên quan, xử lý nguyên nhân và kiểm lại trước khi tiếp tục.

RM báo số qua từng bộ lọc trong phạm vi cho phép. Treasury đo biến động số dư bình quân ngày trước và sau thử, trừ biến động cùng kỳ của nhóm tương đương chưa áp dụng. Thanh toán kiểm doanh số mới có thu phí và biên sau chi phí. Vận hành so số yêu cầu hỗ trợ, thời gian và công dùng lại trên cùng lượng lô. Tài chính cập nhật chi phí, loại khoản trùng và thiếu chứng cứ. Loại tiền tự về, bút toán và phản hồi “đã xử lý”.

Sau 8 tuần, chỉ tiếp tục kiểm chứng nếu trung vị phút/100 đơn giảm ít nhất 20% so với hiện tại, dùng lại ít nhất 50% giờ giải phóng, độ đúng không giảm và đạt mọi điều kiện an toàn. Dừng nhánh vi phạm an toàn. Thiếu mẫu hoặc bỏ một lô ghép làm đổi quyết định thì chưa kết luận. Giảm 19%, dùng lại 60%, độ đúng giữ nguyên vẫn chưa đạt. Chưa suy ra doanh thu năm. Chỉ đề nghị mở rộng theo điều kiện ở §18. Nếu chưa đạt thì giảm chi phí tích hợp hoặc dừng, giữ nguyên giả định giá.

## 18. Giá trị cho cửa hàng và quyết định thử nghiệm

**Giá trị cho doanh nghiệp.** Ở kịch bản cơ sở, 4.500 lượt doanh nghiệp hoạt động tính theo năm tạo khoảng **15,47 tỷ đồng giá trị kinh tế trong ba năm**. Trong đó 12,96 tỷ là thời gian dùng lại, 2,268 tỷ là khoản thu hồi tăng thêm và khoảng 0,240 tỷ là giá trị nhận sớm. Cần kiểm từng khoản bằng thử nghiệm. Đây là lợi ích của bên bán.

**Quyết định đầu tư.** [GIẢ THUYẾT] Với phí Finora bằng 0, VPBank có thể tạo giá trị từ số dư mới, thanh toán tăng thêm và công xử lý thực sự tránh được. Kịch bản cơ sở cho NPV âm **4,97 tỷ đồng**. Chỉ kịch bản cao đạt NPV dương. Các giả định thuận lợi phải xảy ra đồng thời. Đề nghị thử quy trình và kiểm số liệu, chưa duyệt đầu tư triển khai.

**Cơ sở tính.** [BTC B] Ba năm sau khi vận hành, chiết khấu 12%/năm, 1.760 giờ hữu ích/FTE/năm, áp dụng 20%/50%/80% trên tệp đủ điều kiện, hiện trạng khoảng 6 giờ đối soát/merchant/tuần. Giữ nguyên toàn bộ mặc định. [NGHIÊN CỨU] N17 chỉ cho biết Khối SME phục vụ khoảng 200.000 doanh nghiệp. [GIẢ THUYẾT] Các biến khác dưới đây là phép thử trước thuế, dòng tiền danh nghĩa cuối năm, không giá trị cuối kỳ, không thu phí Finora, không tính giữ chân hay tín dụng.

| Đầu vào | Thấp | Cơ sở | Cao | Căn cứ và cách thay |
|---|---:|---:|---:|---|
| Bán lẻ / tệp SME | 10% | 15% | 20% | Thử ±5 điểm % quanh mốc cơ sở. RM kiểm ngành theo pháp nhân. |
| Đang hoạt động đúng kênh và đối tác / bán lẻ | 15% | 20% | 25% | Thử ±5 điểm %. Kiểm có giao dịch trên các kênh và ≥2 bên quyết toán. |
| Đủ người và chứng từ / nhóm trên | 30% | 50% | 65% | Giả định để kiểm. Phải có người ký thứ hai, quyền và lô dùng được. |
| Tệp đủ điều kiện | 900 | 3.000 | 6.500 | Nhân ba tỷ lệ có điều kiện với tệp gốc, không áp tỷ lệ khảo sát Sapo. |
| Hoạt động Y1 / Y2 / Y3 | 180 / 450 / 720 | 600 / 1.500 / 2.400 | 1.300 / 3.250 / 5.200 | Tổng tương ứng 1.350 / 4.500 / 9.750 merchant-năm, không phải số doanh nghiệp duy nhất. |
| Tỷ lệ chuyển dòng / số dư mới bình quân mỗi bên chuyển / biên vốn ròng năm | 20% / 25 tr / 1,5% | 35% / 45 tr / 2% | 50% / 65 tr / 2,5% | Inputs 25–27 là giả thuyết. Treasury xác nhận số dư và định giá chuyển vốn ròng sau chi phí. |
| Tỷ lệ chuyển thanh toán / doanh số mới chịu phí mỗi bên chuyển mỗi năm / biên ròng | 5% / 240 tr / 6 bps | 15% / 480 tr / 12 bps | 25% / 720 tr / 18 bps | Inputs 28–30. Loại doanh số vốn đã qua VPBank và kênh miễn phí. Trừ phí mạng, interchange, ưu đãi và tổn thất. |
| Yêu cầu hỗ trợ tránh được | 15% | 30% | 45% | Inputs 31–33. Từ 3 yêu cầu/merchant/năm, mỗi yêu cầu 20 phút × 120.000 đ/giờ = 40.000 đ. Không cộng phần hỗ trợ đã ghi trong chi phí Finora. |
| Ngân sách AI, đ/merchant hoạt động/tháng | 10.000 | 10.000 | 10.000 | Khoản tạm tính tròn để lập dự toán, kiểm riêng 0–30.000 đ. Chưa có đơn giá hợp đồng. |

**Một merchant hoạt động trong một năm cơ sở.** Phần ngân hàng gồm 35% × 45 triệu × 2% = 315.000 đ từ CASA, 15% × 480 triệu × 0,12% = 86.400 đ từ thanh toán và 3 × 30% × 40.000 = 36.000 đ từ hỗ trợ. Tổng 437.400 đ. Trừ 300.000 đ chi phí biến đổi còn 137.400 đ trước chi phí cố định. Ba năm trên 4.500 merchant-năm, các dòng lợi ích là 1,4175 + 0,3888 + 0,1620 = **1,9683 tỷ đ**. Nếu chưa chứng minh giảm chi tiền hoặc tái sử dụng công, đặt hỗ trợ về 0, NPV còn âm 5,09 tỷ đ. Nếu không xác minh được dòng lợi ích nào, NPV tại chi phí cơ sở là âm 6,47 tỷ đ.

**Giá trị của merchant tính riêng.** 6 giờ × 48 tuần × 20% = 57,6 giờ giải phóng, trong đó 50% tức 28,8 giờ thực sự dùng lại. Giả định 176 triệu đ chi phí năm / 1.760 giờ = 100.000 đ/giờ, tương đương 2,88 triệu đ giá trị công. Thêm 3,6 tỷ đ qua các kênh × 4 bps thiếu thực × 35% thu hồi tăng thêm ròng = 504.000 đ. Phần vốn dĩ tự về có giá trị nhận sớm 3,6 tỷ × 1,5% × 3 ngày × 12% / 365 ≈ 53.260 đ. Tổng 3,437 triệu đ/năm, còn 557.260 đ nếu giờ giải phóng không dùng lại. Đây là giá trị kinh tế trước công triển khai nội bộ, chưa phải tiền tiết kiệm đã thu. Loại tiền khách, tiền đang về, gốc nhận sớm và khoản sửa sổ. Không cộng lợi ích merchant vào dòng tiền ngân hàng.

**Chi phí VPBank.** CapEx năm 0 gồm 36 người-tháng × 45 triệu cho sản phẩm và kết nối, 12 × 55 triệu cho bảo mật, 10 × 42 triệu cho nghiệm thu, khôi phục và triển khai, tổng 2,70 tỷ đ. OpEx nền mỗi năm gồm 360 triệu hạ tầng, 300 triệu kiểm toán và bảo mật, 480 triệu vận hành, tổng 1,14 tỷ. OpEx biến đổi mỗi tháng hoạt động gồm 15.000 đ dữ liệu và hỗ trợ, 10.000 đ ngân sách AI. Triển khai thử dùng `cx/gpt-6.1-terra` và Gemini Decision 2 ở chế độ `enforce`. Chưa có báo giá cho toàn bộ lượt gọi, kiểm tra và thử lại. Đo theo số lần gọi từng dịch vụ, token vào/ra, lỗi, lần thử lại và hóa đơn chia số merchant-tháng hoạt động. Không định giá các dịch vụ này bằng bảng giá GPT-4.1 mini.

| Kết quả 3 năm, tỷ đồng trừ khi ghi khác | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| Lợi ích merchant, tách ngoài dòng tiền VPBank | 1,998 | 15,468 | 65,020 |
| Lợi ích VPBank | 0,135 | 1,968 | 11,607 |
| CapEx | 2,700 | 2,700 | 2,700 |
| OpEx | 3,825 | 4,770 | 6,345 |
| Tổng chi phí | 6,525 | 7,470 | 9,045 |
| Dòng tiền Y0 | −2,700 | −2,700 | −2,700 |
| Y1 | −1,176 | −1,058 | +0,018 |
| Y2 | −1,230 | −0,934 | +1,754 |
| Y3 | −1,284 | −0,810 | +3,491 |
| NPV @12% | **−5,644** | **−4,965** | **+1,199** |
| ROI không chiết khấu | −97,9% | −73,7% | +28,3% |
| Hoàn vốn đơn giản, nội suy đều | Chưa trong 36 tháng | Chưa trong 36 tháng | 27,2 tháng |

Dòng tiền mỗi năm vận hành = số merchant hoạt động × (lợi ích đơn vị − biến phí năm) − chi phí nền. NPV = dòng năm 0 cộng các dòng năm 1–3 chiết khấu về năm 0. ROI = (tổng lợi ích − tổng chi phí) / tổng chi phí. Tính trên số đủ độ chính xác, làm tròn khi trình bày.

**Điều kiện hòa vốn NPV.** Hệ số áp dụng chiết khấu W = 0,2/1,12 + 0,5/1,12² + 0,8/1,12³ = 1,146592566. Hiện giá CapEx và chi phí nền là 5,438088 tỷ đ. Do đó tệp đủ điều kiện × W × lãi góp năm sau biến phí phải ít nhất bằng 5,438088 tỷ đ. Các mốc dưới đây là phép thay một biến, không cộng dồn.

- Ở mức cơ sở 137.400 đ lãi góp/năm cần **34.519 merchant đủ điều kiện**, vượt cả 30.000 doanh nghiệp bán lẻ giả định trước hai bộ lọc còn lại. Ở mức thấp, lãi góp âm 199.800 đ nên tăng quy mô càng lỗ. Ở mức cao, lãi góp 890.500 đ cần ít nhất 5.327 merchant.
- Giữ 3.000 merchant, cần **1.880.942 đ lợi ích gộp/merchant hoạt động/năm**, trong đó 1.580.942 đ là lãi góp sau biến phí. Nếu chỉ tăng số dư, cần 251.220.229 đ bình quân mới trên mỗi merchant chuyển dòng, thay cho 45 triệu. Nếu chỉ tăng tỷ lệ chuyển dòng thì cần 195,39%, bất khả thi.
- Giữ nguyên lợi ích đơn vị và quy mô cơ sở, hiện giá ngân sách cố định tối đa chỉ 0,473 tỷ đ. Việc dùng lại hạ tầng ngân hàng chỉ thay đổi quyết định khi có dự toán phần chi thực sự tránh được.

**Giả định nào quan trọng nhất?** Thay riêng từng biến theo dải đã định, các biến khác giữ cơ sở. Trong các giả định kinh doanh, số dư CASA mới 25–65 triệu tạo chênh NPV lớn nhất, **0,963 tỷ đ**. Tiếp theo là tỷ lệ chuyển dòng 20–50% tạo chênh 0,929 tỷ và biên vốn 1,5–2,5% tạo chênh 0,542 tỷ. Hai tỷ lệ bán lẻ và đa kênh tạo chênh lần lượt 0,315 và 0,236 tỷ. Trong dải AI 5.000–15.000 đ, chênh 0,413 tỷ. Nếu mở rộng dải AI chưa báo giá tới 0–30.000 đ, chênh tới **1,238 tỷ**, lớn hơn bất kỳ biến kinh doanh đơn lẻ nào. Xếp hạng phụ thuộc độ rộng dải thử.

| NPV tỷ đ khi chỉ thay hai tỷ lệ đầu, giữ đủ dữ liệu 50% | Đa kênh 15% | Đa kênh 20% | Đa kênh 25% |
|---|---:|---:|---:|
| Bán lẻ 10% | −5,202 | −5,123 | −5,044 |
| Bán lẻ 15% | −5,084 | −4,965 | −4,847 |
| Bán lẻ 20% | −4,965 | −4,808 | −4,650 |

**Kiểm kịch bản cao.** Chỉ cần tỷ lệ bán lẻ về 15% thì NPV cao thành −0,461 tỷ. Chỉ cần tỷ lệ đa kênh về 20% thì còn −0,129 tỷ. Nếu số dư mới về 45 triệu thì còn −0,665 tỷ. Ngân sách AI hòa vốn tối đa 23.402 đ/merchant hoạt động/tháng ở kịch bản cao. Với 30.000 đ, NPV cao còn −0,590 tỷ. Ngay cả khi AI miễn phí, cơ sở vẫn âm 4,553 tỷ. Ưu tiên kiểm phễu bằng CRM, số dư bằng đối chứng và chi phí AI bằng hóa đơn trước khi xin vốn.

### Giả thuyết thu phí và quyết định sau thử nghiệm

Không đưa phí vào ba cột đầu tư. Tại quy mô cơ sở, phí tháng tối thiểu = phần NPV còn thiếu / (12 × 3.000 × W × tỷ lệ thực trả), làm tròn lên đến đồng. Nếu toàn bộ doanh nghiệp hoạt động trả phí thì cần **120.296 đ/tháng**. Nếu chỉ 85% trả thì cần **141.524 đ/tháng** trên mỗi bên trả. Kiểm bằng hợp đồng và hóa đơn, loại tháng miễn phí. Tạm giữ nguyên mức sử dụng và chi phí thu để cô lập tác động giá.

| Thử riêng trên kịch bản cơ sở | Giá trị merchant, 3 năm | NPV VPBank |
|---|---:|---:|
| Không phí | 15,468 tỷ đ | −4,965 tỷ đ |
| Nếu phí được xác nhận ở mức 140.000 đ/tháng và 85% thực trả | 9,042 tỷ đ | −0,053 tỷ đ |

Mức giá và tỷ lệ trên là giả thuyết tại Scenarios dòng 30–35 của financial-model.xlsx. Ngay cả khi thu được mức này, ngân hàng vẫn chưa hòa vốn. Không coi mức hòa vốn là mức khách hàng sẵn sàng trả.

**Đề nghị VPBank duyệt thử 12 SME trong 8 tuần.** Chỉ tiếp tục kiểm chứng nếu trung vị phút/100 đơn giảm ít nhất 20%, dùng lại ít nhất 50% giờ giải phóng, độ đúng không giảm và đạt mọi điều kiện an toàn ở §17. Dừng nhánh vi phạm an toàn. Thiếu mẫu thì chưa kết luận. Giảm 19%, dùng lại 60%, độ đúng giữ nguyên vẫn chưa đạt. Chỉ trình mở rộng khi đủ kỳ và NPV vẫn dương với lợi ích chưa kiểm chứng bằng 0 và chi phí cố định tăng 10%.

## 19. Danh mục nguồn | Quy mô và kênh bán

Các nguồn được dẫn theo mã, kèm ngày và phạm vi. Thời điểm rà soát bổ sung là 19/12/2026.

| Mã, nguồn và thời điểm | Số kiểm được, vị trí và phạm vi |
|---|---|
| [N01 · Cục Thống kê, Sách trắng doanh nghiệp Việt Nam 2026, tr. 44](https://api.vcci.com.vn/storage/fileskhac/6ae2fb0d6d5d5.pdf#page=44) | 31/12/2024 có 562.521 DN siêu nhỏ, 223.290 nhỏ và 30.746 vừa, cộng 816.557 trên các ngành. Không dùng làm tệp tiếp cận. |
| [N02 · Cổng TTĐT Chính phủ, đăng 11/05/2025](https://xaydungchinhsach.chinhphu.vn/toa-dam-de-kinh-te-tu-nhan-but-pha-theo-nghi-quyet-68-nhung-viec-can-lam-ngay-119250509085836512.htm) | Hơn 5 triệu hộ kinh doanh đang hoạt động. Không cộng với số SME. |
| N03 · Bộ Công Thương · 24/12/2025 | [Tổng kết TMĐT năm 2025](https://moit.gov.vn/tin-tuc/cuc-thuong-mai-dien-tu-va-kinh-te-so-tong-ket-cong-tac-nam-2025-va-trien-khai-nhiem-vu-nam-2026.html) |
| [N04 · Quốc hội, NQ 198/2025/QH15, 17/05/2025, tr. 7](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/5/198_nq.pdf#page=7) | Khoản 6 Điều 10, bỏ phương pháp khoán từ 01/01/2026. |
| N05 · Chính phủ · 29/04/2026 | [NĐ 141/2026/NĐ-CP sửa quy định thuế đối với hộ kinh doanh](https://vanban.chinhphu.vn/?docid=217960&pageid=27160) |
| [N06 · Chính phủ, NĐ 254/2026/NĐ-CP, 30/06/2026](https://vanban.chinhphu.vn/?docid=218689&pageid=27160) · [bản ký tr. 8](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/7/254-ndcp.signed.pdf#page=8) | Hiệu lực 01/07/2026, Điều 6 khoản 1 điểm c, d. Trên 1 tỷ đồng/năm hoặc trường hợp bán tài sản nêu tại điểm d. Kiểm riêng ngành và loại hóa đơn đã đăng ký. |
| [N07 · YouNet ECI, 10/08/2026](https://youneteci.com/vi/bao-cao-toan-canh-tmdt-viet-nam-nua-dau-nam-2026/) | H1/2026, 264,8 nghìn tỷ đồng GMV của Shopee, TikTok Shop, Lazada, Tiki. Hai sàn đầu chiếm lần lượt 54,5% và 43,4%. |
| N08 · Google, Temasek, Bain · ấn bản 2025 | [e-Conomy SEA 2025: Vietnam, trang 7](https://services.google.com/fh/files/misc/vietnam_e_conomy_sea_2025_report.pdf#page=7) |
| N09 · Cục TMĐT và Kinh tế số, Bộ Công Thương · ấn bản 2021 | [Sách trắng TMĐT Việt Nam, trang 35](https://vntr.moit.gov.vn/storage/docs/file/1633405487%20-%20The%20White%20Book%20on%20Vietnamese%20E-Business%202021.pdf#page=35) |
| N10 · Worldpay · ấn bản 2026 | [Global Payments Report 2026: Vietnam, trang 72–73](https://wp-contentful-test-static-content.worldpay.com/gpr/GPR2026-Digital-Medium-1.pdf#page=37) |
| N11 · NAPAS · 19/11/2025 | [Thúc đẩy thanh toán nội địa và xuyên biên giới](https://napas.com.vn/cong-dong-ngan-hang-va-trung-gian-thanh-toan-cam-ket-dong-hanh-thuc-day-thanh-toan-noi-dia-va-xuyen-bien-gioi-182251119163215242.htm) |
| N12 · Maybank Research · 29/08/2024 | [ASEAN Internet, hình 2: thay đổi phí Shopee](https://mkefactsettd.maybank-ke.com/PDFS/402250.pdf#page=2) |

## 20. Danh mục nguồn | Phí, vận hành và pháp lý

Số liệu khảo sát chỉ đại diện cho mẫu và địa bàn ghi ở §04. Mô tả việc làm là nguồn định tính, không đo được năng suất hay tỷ lệ thất thoát.

| Mã, nguồn và thời điểm | Số kiểm được, vị trí và phạm vi |
|---|---|
| [N13 · Dân trí, 13/06/2025, dẫn Shopee](https://dantri.com.vn/kinh-doanh/shopee-thu-phi-ha-tang-3000-dongdon-nguoi-ban-lo-phai-ganh-chi-phi-lon-20250613192147389.htm) | 3.000 đ/đơn từ 01/07/2025, mức công bố lịch sử. |
| [N14 · TikTok Shop Academy VN, cập nhật 13/10/2026](https://seller-vn.tiktok.com/university/essay?knowledge_id=753295858337537&default_language=vi-VN) | Công thức từ 01/04/2026, phí 6% sau 00:00 ngày 09/05/2026, GMT+7. Có lưu ý riêng về thuế đối với doanh nghiệp đã xác minh mã số thuế. |
| N15 · Tuổi Trẻ, dẫn thông báo Lazada · 21/05/2026 | [Sàn thương mại điện tử đua tăng phí](https://tuoitre.vn/san-thuong-mai-dien-tu-dua-tang-phi-nguoi-ban-hang-khoc-rong-20260520225245249.htm) |
| [N16 · GHN, 26/12/2025](https://ghn.vn/blogs/tin-tuc-ghn/thong-bao-van-hanh-dip-tet-duong-lich-01-01-2026) | Nghỉ chuyển COD 01–04/01/2026, xử lý lại 05/01. Chỉ áp dụng kỳ này. |
| [N17 · VPBank, BCTN 2025, tr. PDF 30–31](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf#page=30) và [tr. PDF 62](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf#page=62) | Khoảng 200.000 doanh nghiệp Khối SME phục vụ. CASA 96.301 tỷ đồng, tỷ lệ 15,3% toàn ngân hàng. Không đo số dư tăng thêm hay biên FTP của dịch vụ. |
| [N18 · Hoàng Thị Kim Ưng và cộng sự, Tạp chí Khoa học Tài chính – Ngân hàng, số 17, 03/2026, tr. 21, 26, 28](https://tapchikhoahoctaichinhnganhang.vn/uploads/images/newspaper/huyhoang/2026/04/06/lan-2-26-3-maquette-tap-chi-ngan-hang-so-17-nam-2026-1775485543.pdf#page=28) | Năm 2024, 80 SME, Bảng 2 dòng 1/4/5 lần lượt 42,0%/47,0%/53,0%. Phương pháp ghi 01–12/2024, phần kết quả ghi 06–12/2024. Giữ tỷ lệ do tác giả công bố, không suy ngược số người. |
| [N19 · Trường Thịnh Group trên TopCV, hạn tuyển 17/09/2026](https://www.topcv.vn/viec-lam/ke-toan-vien-ke-toan-san-thuong-mai-dien-tu/2273831.html) | Mục 1 tách đối soát đơn/phí hằng ngày hoặc tuần và rút ví về ngân hàng. Một tin tuyển dụng, không có định mức giờ. |
| N20 · VPBank · 08/2025 | [IR News Vol. 23: giải pháp chấp nhận thanh toán](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/ir-news/2025/v23/ir-news-vol-23-august-2025.pdf#page=2) |
| N21 · Chính phủ · 15/05/2024 | [NĐ 52/2024/NĐ-CP về thanh toán không dùng tiền mặt](https://vanban.chinhphu.vn/?docid=210262&pageid=27160) |
| N22 · Quốc hội · 26/06/2025 | [Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15](https://vanban.chinhphu.vn/?docid=214590&pageid=27160) |
| N23 · Chính phủ · 17/04/2023 | [NĐ 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân](https://vanban.chinhphu.vn/?docid=207759&pageid=27160) |
| N24 · Chính phủ · 31/12/2025 | [NĐ 356/2025/NĐ-CP hướng dẫn Luật Bảo vệ dữ liệu cá nhân](https://vanban.chinhphu.vn/?docid=216387&pageid=27160) |

## 21. Danh mục nguồn | Pháp lý và sản phẩm thay thế

Trang sản phẩm là mô tả của nhà cung cấp, không phải xác nhận độc lập về độ chính xác hoặc kết luận đối thủ thiếu tính năng.

| Mã, nguồn và thời điểm | Số kiểm được, vị trí và phạm vi |
|---|---|
| N25 · Chính phủ · 20/10/2026 | [NĐ 392/2026/NĐ-CP, Chương VII sửa một số quy định của NĐ 356](https://vanban.chinhphu.vn/?docid=220055&pageid=27160) |
| N26 · Ngân hàng Nhà nước · 26/05/2026 | [75/VBHN-NHNN về dịch vụ thanh toán không dùng tiền mặt, Điều 6](https://vanban.chinhphu.vn/?docid=218680&pageid=27160) |
| N27 · KiotViet · tra 13/12/2026 | [Đối soát đơn trả hàng/hoàn tiền sàn TMĐT](https://www.kiotviet.vn/huong-dan-su-dung-kiotviet/retail-san-tmdt/doi-soat-don-tra-hang-hoan-tien-san-tmdt/) |
| N28 · Sapo · tra 13/12/2026 | [Danh sách đối soát tự động kênh Shopee](https://help.sapo.vn/xem-danh-sach-doi-soat-tu-dong-kenh-shopee) |
| N29 · MISA AMIS · cập nhật 01/10/2026 | [Đồng bộ dữ liệu Shopee về AMIS Kế toán](https://helpact.misa.vn/kb/cac-cau-hoi-thuong-gap-khi-dong-bo-du-lieu-tu-san-tmdt-shopee-ve-amis-ke-toan/) |
| N30 · Haravan · tra 13/12/2026 | [Quản lý thu hộ COD trên đơn vận chuyển](https://help.haravan.com/docs/shipping/manage-shipping/quan-ly-thu-ho-cod-tren-don-van-chuyen/) |
| N31 · Base.vn · tra 13/12/2026 | [Base Bankfeeds: quản lý đối soát ngân hàng](https://base.vn/app/bankfeeds) |
| N32 · Casso · tra 13/12/2026 | [Tài liệu Open API V2: thông báo giao dịch](https://flow.casso.vn/docs/v2/) |
| N33 · SePay · tra 13/12/2026 | [Hồ sơ sản phẩm: tài khoản định danh và báo giao dịch](https://sepay.vn/assets/SePay-Company-Profile.pdf?v=3.1#page=9) |
| N34 · payOS · 02/11/2026 | [Webhook và ứng dụng với payOS](https://payos.vn/webhook-la-gi/) |
| N35 · Techcombank · tra 13/12/2026 | [Thu hộ qua tài khoản định danh](https://techcombank.com/khach-hang-doanh-nghiep/quan-tri-hang-ngay/dich-vu-thu-ho/thu-ho-qua-tai-khoan-dinh-danh) |
| [N36 · Sapo, đăng 13/01/2025, cập nhật 17/02/2025](https://www.sapo.vn/blog/infographic-toan-canh-nganh-ban-le-nam-2024) | Khảo sát 15.000 nhà bán năm 2024. Mẫu số của 55,7% là nhóm doanh thu tăng, không phải 15.000 nhà bán. |
| [N37 · GHN, cập nhật 19/05/2026](https://ghn.vn/blogs/thong-tin-giao-hang/cap-nhat-phi-va-gia-ship-cod-giao-hang-nhanh-moi-nhat) | Shop nhận qua Techcombank/Vietcombank trong ngày làm việc, ngân hàng khác có thể 1–5 ngày làm việc. Không dùng cho chuyển khoản trực tiếp. |
| [N38 · VPBank, biểu phí chấp nhận thẻ, hiệu lực 01/08/2024, tr. 1 mục I.1](https://www.vpbank.com.vn/-/media/vpbank-latest/tai-lieu-bieu-mau/bieu-mau/sme/bieu-phi-cac-dich-vu-chap-nhan-thanh-toan-the.pdf) | Mức công bố chưa VAT cho thẻ ghi nợ nội địa NAPAS 0,7%, thẻ quốc tế trong lãnh thổ Việt Nam 1,2–2,2%. Phí gộp lịch sử, không phải lãi ròng hay báo giá cho merchant cụ thể. Không dùng thay mức 12 bps giả định. |

### Căn cứ nội bộ

Đề Hack4Biz vòng 2, Chủ đề 2, §§5–8 và Phụ lục A–C. Gói dữ liệu BTC, hợp đồng và danh mục nguyên nhân. Tóm tắt phỏng vấn ngày 13/12/2026 chỉ định hướng giả thuyết.

## Phụ lục · Kịch bản sau vòng 2

Các mã dưới đây mô tả hướng phát triển. Theo dõi là một phần của Thu hồi. Kinh nghiệm theo doanh nghiệp cung cấp ngữ cảnh cho cả bốn bước.

| Giá trị | Câu hỏi dẫn đến quyết định | Yêu cầu vNext | Nghiệm thu |
|---|---|---|---|
| Detection | Lệch ở chặng nào, từ khi nào, bao nhiêu và thuộc về ai? | DET-01, DET-02, DET-03 · BR-01/02/03/04 | UC-A/B/C/J |
| Investigation | Chứng cứ nào xác nhận, chứng cứ nào bác bỏ, còn điều gì chưa biết? | INV-01, INV-02, INV-03 · BR-02/05 | UC-D/H/J |
| Resolution | Dùng gói hồ sơ nào cho đúng bên nhận với số còn mở? | RES-01, RES-02, RES-03 · BR-03/04/05/06/12 | UC-A/B/D/E/J |
| Tracking | Ai giữ việc, hẹn lúc nào, căn cứ nào cho phép đóng? | TRK-01, TRK-02, TRK-03 · BR-06/13 | UC-C/E/K |
| Prevention & Improvement | Biện pháp nào có thể ngăn lỗi lặp và đo bằng gì? | PRE-01, PRE-02, PRE-03 · BR-07/14 | UC-F/I/L |
| Business Memory | Cửa hàng này từng xử lý ra sao, kinh nghiệm nào còn dùng được? | MEM-01, MEM-02, MEM-03 · BR-08/09/15 | UC-G/H/I/K/M |

### UC-J · Khoản giữ lại trong một phiên đã chuyển đủ theo bảng kê · BR-02/05/12

[THIẾT KẾ vNext] Giả sử có phiên quyết toán P42. Bảng kê và báo có cùng 950.000 đ, thấp hơn dự kiến 50.000 đ. Có chi tiết thì định vị K9 của G7, bỏ chi tiết thì chỉ nêu lệch ở phiên. Chuẩn bị đúng danh mục, bảng phân bổ, lời xác minh, nháp có điều kiện và nhánh trả lời. Có R17 thì bổ sung vào phiếu đó. Không đòi lại toàn bộ phiên.

### UC-K · Bàn giao khi mới nhận một phần · BR-06/09/13

[THIẾT KẾ vNext] Đối tác chấp nhận bù 50.000 đ nhưng mới có 30.000 đ thực về đúng nghĩa vụ. Sau đổi ca hoặc đổi kỳ, người kế nhiệm vẫn thấy 20.000 đ còn mở, phiếu, hạn, hẹn và nguồn chưa xem được. Nhận theo dõi không xác nhận số dư cũ. Khoản bù muộn làm tính lại phần đang trình. Nếu sổ chưa điều chỉnh, giữ việc sổ riêng.

### UC-L · Từ chênh lệch sang cải thiện dài hạn · BR-07/14

[THIẾT KẾ vNext] Khi có dấu hiệu nhiều lần mất số 0 đầu mã trong file, so cả dòng đúng và sai. Nếu chưa xác minh, giao kiểm mẫu. Khi chứng minh được liên hệ với chênh lệch, chủ có thể thử đổi mẫu, giữ nguyên hoặc hoãn. Chỉ so sau khi xác nhận áp dụng và có kỳ tương đương. Nếu có chứng cứ K9 hợp lệ và mã được giữ nguyên thì bỏ giả thuyết mất mã. Không sinh đề xuất đổi nhà cung cấp từ tín hiệu này.

### UC-M · Hai cửa hàng, cùng một chủ, hai cách tiếp nhận · BR-08/09/15

[THIẾT KẾ vNext] An được gom yêu cầu theo phiên, Bình cần tách theo kiện. Thử cả khi cùng một người có quyền ở hai nơi. C03 chỉ tìm tiền lệ đúng phạm vi, C05 tạo đúng mẫu nếu căn cứ hiện hành cho phép, C07 không dùng kết quả An thay cho Bình. Thu hồi quy ước khi đang mở bản nháp. Lần dùng tiếp phải kiểm lại, chỉ rõ phần phụ thuộc, giữ lịch sử theo quyền và không tự thay chữ ký. Không có lịch sử vẫn đối soát được.

### UC-N · Kế toán mới gặp khoản giữ lại có hướng dẫn vừa đổi · BR-02/05/08/15/16

[THIẾT KẾ v1.4] Kế toán mới thấy K9 trong P42 và hỏi “Hãng được giữ 50.000 đ ở G7 không, nếu cần hỏi lại thì dùng mẫu nào?”. Vẫn giao người theo dõi R17, giữ hạn đã có căn cứ và cho chuẩn bị bảng phân bổ trong lúc chờ.

1. Kiểm quyền cửa hàng An. Tách quyền giữ tiền tại thời điểm phát sinh, chứng cứ áp cho kiện G7 và thủ tục gửi hôm nay. Khi thiếu phụ lục riêng, chỉ đúng người giữ hợp đồng cần hỏi. Khi thiếu mã kiện, yêu cầu chứng từ gốc. Không suy quyền từ tiền lệ của Bình.
2. Với phần công khai được cấp phép, Policy Agent chỉ dùng nguồn đã duyệt qua S09. Kiểm chính xác trường gửi ra ngoài. Mẫu vừa tìm được chỉ là ứng viên. Không kết luận khoản giữ sai, áp hạn mới, gửi hồ sơ hoặc tự mở phiếu thứ hai.
3. Thu hồi quyền trong khi tra. Kết quả tới muộn bị chặn. Người mới được phân công mở lượt theo quyền của mình. Khi có bản phát hành đổi riêng biểu mẫu, chỉ kiểm lại nháp phụ thuộc. Nếu điều khoản tài chính đổi hiệu lực hồi tố, giữ bản cũ và đối chiếu lại qua C02 trước khi trình việc bị ảnh hưởng.

Thử lại khi mất mạng, hai phụ lục xung đột và không cấp quyền lưu lịch sử tra cứu. Ghi tỷ lệ đúng căn cứ theo từng ý, số lần dùng sai nguồn, thời gian tìm đúng tài liệu và bước làm tiếp của kế toán. Xem bộ thử POL.
