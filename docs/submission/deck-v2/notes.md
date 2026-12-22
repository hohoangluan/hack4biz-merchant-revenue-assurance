# Finora | Lời thuyết trình và nguồn của 10 trang

Bản cũ, không dùng nữa. Lời thuyết trình hiện hành nằm ở [script.md](script.md).

## Lời thuyết trình

### 0. Bìa

**Lời thuyết trình**

> Kính chào ban giám khảo. Nhóm chúng em giới thiệu Finora, trợ lý AI giúp kế toán doanh nghiệp bán hàng đa kênh kiểm tra tiền về, tìm nguyên nhân chênh lệch và chuẩn bị hồ sơ xử lý.

### 1. Gặp gỡ doanh nghiệp

**Lời thuyết trình**

> Hãy hình dung một thương hiệu thời trang tại TP.HCM, có cửa hàng và bán cả trên website, Shopee, TikTok Shop. Mỗi ngày, kế toán kiểm tra tiền vào ví và ngân hàng. Mỗi tuần, chị ghép từng khoản với đơn bán, kiểm tra phí và tiền thu hộ. Cuối tháng, chị đối chiếu sao kê với sổ. Nhóm chọn doanh nghiệp có ít nhất hai kênh và hai bên quyết toán vì một đơn có thể mang nhiều mã khác nhau, còn một khoản tiền về lại gộp nhiều đơn.

### 2. Vấn đề và nhu cầu

**Lời thuyết trình**

> Trên sao kê, kế toán có thể thấy cả trăm đơn được thanh toán bằng một khoản duy nhất. Để biết từng đơn đã đủ tiền chưa, chị còn phải tìm đúng bảng kê, phiên bản hợp đồng và hạn thanh toán. Cùng một dấu hiệu chưa thấy tiền về, hôm nay có thể chỉ cần chờ, sang kỳ khác lại phải tra soát. Trong mẫu khảo sát 80 doanh nghiệp thời trang và thực phẩm chức năng tại Hà Nội và TP.HCM, 42% gặp khó khi đối chiếu doanh thu Shopee và TikTok. Đó là tỷ lệ doanh nghiệp gặp khó khăn trong mẫu khảo sát, chưa đại diện cho cả thị trường.

### 3. Phân tích cạnh tranh

**Lời thuyết trình**

> Kế toán đã có nhiều công cụ để đối soát. KiotViet và Sapo hỗ trợ kiểm tra COD. MISA AMIS đối chiếu sao kê với sổ tiền gửi. Dtaski còn mô tả cách lần từ đơn Shopee tới ví, ngân hàng và sổ. Với Finora, nhóm tập trung vào phần việc tiếp theo. Khi phát hiện lệch, kế toán cần biết khoản đó đã quá hạn chưa, ai chịu trách nhiệm, còn thiếu chứng từ nào và khi nào có thể đóng hồ sơ. Dấu hỏi nghĩa là nhóm chưa thấy trong tài liệu công khai đã xem, không có nghĩa là sản phẩm đó thiếu tính năng.

### 4. Giới thiệu Finora

**Lời thuyết trình**

> Kế toán bắt đầu ở danh sách khoản cần xử lý. Finora tính số tiền và thời điểm phải nhận, rồi đối chiếu với các chứng từ thực tế. Khi có chênh lệch, AI hỗ trợ đọc các nguồn, chỉ ra điểm mâu thuẫn và những gì còn thiếu. Chẳng hạn, khách nhận hàng đúng giờ nhưng sàn vẫn phạt giao muộn. Kế toán cần kiểm tra thêm thời điểm bàn giao cho hãng trước khi khiếu nại. Trên màn hình, đề nghị vẫn là bản nháp cho tới khi kế toán xác nhận nguyên nhân. Chủ doanh nghiệp có thể xem kết quả theo kênh để quyết định cần thay đổi quy trình nào.

### 5. Quy trình nghiệp vụ

**Lời thuyết trình**

> Cùng hành trình đơn hàng vừa rồi, giờ kế toán biết phải xử lý nhánh nào. Với tiền đang trong hạn, Finora hẹn ngày kiểm lại. Nếu có dấu hiệu thu trùng, kế toán ưu tiên xác minh đã có yêu cầu hoàn đang chờ hay chưa. Kế toán xác nhận nguyên nhân thì bước ký mới mở. Trường hợp trên một triệu đồng hoặc thay đổi sổ cần thêm người duyệt thứ hai. Doanh nghiệp thực hiện bên ngoài và chỉ đóng hồ sơ khi đã có bằng chứng về kết quả. Bốn đơn mẫu đi đúng các nhánh này. ORD-00047 cần tra soát 418.460 đồng tiền COD quá hạn. ORD-00373 thu trùng, 931.000 đồng là tiền của khách. ORD-02186 còn trong hạn nên chờ. ORD-00655 bị phạt 15.000 đồng, kế toán hỏi căn cứ trước và chưa đòi khoản nào.

### 6. Kiến trúc hệ thống

**Lời thuyết trình**

> Phần tính toán chịu trách nhiệm về số tiền và ngày phải nhận. Finora có đúng hai agent. Agent điều tra đọc chứng từ và nêu nguyên nhân. Agent thu hồi soạn phương án. Policy Engine và phần rà soát kênh chạy bằng quy tắc, không dùng AI. Mỗi diễn giải của AI đi qua quy tắc rồi qua Gemini Decision 2 trước khi tới người duyệt. Ví dụ, hãng thu hộ 436.000 đồng nhưng số cần tra soát sau phí là 418.460 đồng. Nếu đảo vai trò hai con số, phép kiểm tra xem số có trong dữ liệu vẫn cho qua. Trong lần thử ngày 19 tháng 12, mô hình kiểm tra đã chặn câu đảo này. Đây là bài thử có chủ đích trên cấu hình trước đó. AI làm tốt ở chỗ khoản tiền chưa rõ thuộc đơn nào: trong ba ca thử ghép tiền ngày 22 tháng 12, mô hình tự gọi công cụ mô phỏng và để mở khoản chưa đủ căn cứ. AI chỉ tìm được một trong ba ca mâu thuẫn nguồn, nên kế toán vẫn phải kiểm trước khi ký. Khi AI lỗi hoặc bị chặn, màn hình ghi rõ và dùng văn bản theo quy tắc. Số tiền không đổi.

### 7. Giá trị cho doanh nghiệp

**Lời thuyết trình**

> Với kế toán, thay đổi dễ thấy nhất là có thể mở lại chứng từ và lý do xử lý ngay trong hồ sơ. Với chủ doanh nghiệp, điều quan trọng là phân biệt khoản nào còn rủi ro, khoản nào chỉ đang chờ và kênh nào cần điều chỉnh. Trong dữ liệu mô phỏng của MCH-018, quy tắc rà soát kênh đề xuất giữ website có điều kiện, yêu cầu OnePay giải thích 70.000 đồng phí giao hàng còn thiếu và chỉ chuyển sang EcomPay của VPBank khi báo giá cho lợi ích ròng dương. Hiện nhóm chưa có báo giá đó. Kịch bản cơ sở ước tính mỗi doanh nghiệp nhận khoảng 3,44 triệu đồng giá trị mỗi năm. Phần lớn đến từ 28,8 giờ làm việc được dùng lại.

### 8. Giá trị cho VPBank

**Lời thuyết trình**

> Nhóm đề xuất cung cấp Finora miễn phí trên VPBank NEOBiz. Doanh nghiệp tiếp tục dùng phần mềm bán hàng, sàn và hãng vận chuyển hiện tại. Khi nhận tiền qua VPBank, kế toán có thể bớt thao tác nhập sao kê nếu tích hợp thành công. Lợi ích về số dư chỉ xuất hiện khi doanh nghiệp giữ thêm tiền trong tài khoản. Vì vậy, nhóm sẽ đo cả tỷ trọng tiền quyết toán chuyển về và số dư bình quân ngày tăng thêm. Việc tái sử dụng dữ liệu doanh thu cho mục đích khác cần sự đồng ý riêng của doanh nghiệp.

### 9. Bài toán kinh doanh

**Lời thuyết trình**

> Trong cả ba kịch bản, doanh nghiệp sử dụng Finora miễn phí. Ở kịch bản cơ sở, doanh nghiệp nhận tổng cộng khoảng 15,47 tỷ đồng giá trị trong ba năm, còn NPV của ngân hàng âm 4,97 tỷ đồng. Chỉ kịch bản cao có NPV dương. Nếu số dư tăng thêm của mỗi bên chuyển tiền giảm từ 65 xuống 45 triệu đồng, ngay cả kịch bản cao cũng chuyển sang âm. Nếu 85% doanh nghiệp đang dùng trả khoảng 141.500 đồng mỗi tháng thì kịch bản cơ sở hòa vốn, nhưng nhóm chưa biết họ có chịu trả không. Vì vậy, nhóm đề nghị thử nghiệm với 12 doanh nghiệp trong 8 tuần để đo thời gian xử lý, độ chính xác, an toàn, chi phí vận hành và số dư thực sự tăng thêm trước khi xem xét mở rộng. Chỉ thử tiếp khi trung vị số phút xử lý 100 đơn giảm ít nhất 20%, ít nhất một nửa số giờ giải phóng được dùng lại, độ đúng không giảm và không có lỗi an toàn. Chỉ mở rộng khi mô hình cập nhật bằng số đo cho NPV dương.

## Nguồn theo trang

| Trang | Nguồn |
|---|---|
| 1 | [Đề Topic 2](../../competition/H4B%20S1_Round%202_Topic%202_Case.md), Phụ lục B và C. Hồ sơ doanh nghiệp là minh họa, 6 giờ mỗi tuần là giả định của đề. |
| 2 | [Hoàng Thị Kim Ưng và cộng sự, 03/2026, Bảng 2, tr. 28](https://tapchikhoahoctaichinhnganhang.vn/uploads/images/newspaper/huyhoang/2026/04/06/lan-2-26-3-maquette-tap-chi-ngan-hang-so-17-nam-2026-1775485543.pdf#page=28). |
| 3 | Tài liệu nhà cung cấp, xem ngày 20/12/2026, liệt kê bên dưới. |
| 4 và 5 | [BRD](../../brd/brd.md), §3.3, §4 và §9.3. Ảnh chụp ngày 22/12/2026 khi Finora chạy AI thật, dữ liệu mô phỏng. |
| 6 | [Sơ đồ kiến trúc](../../architecture/finora-system-architecture.pdf) và [đánh giá AI](../evaluation.md), đợt 19/12/2026 với 12 câu sai do nhóm cố ý cài. |
| 7 đến 9 | [Mô hình tài chính](../financial-model.xlsx), trang Unit economics, Scenarios và Sensitivity. BRD §11.3–11.7 và Phụ lục E. |

**Cách tính trang 7.** 6 giờ × 48 tuần × 20% = 57,6 giờ. Dùng lại 50% × 100.000 đồng/giờ được 2,88 triệu đồng. Cộng 504.000 đồng thu hồi tăng thêm và khoảng 53.260 đồng từ tiền về sớm. Tổng 3.437.260 đồng.

**Cách tính trang 8.** 35% doanh nghiệp hoạt động chuyển dòng tiền × 45 triệu đồng số dư tăng thêm × 2% biên vốn = 315.000 đồng mỗi năm trên mỗi doanh nghiệp hoạt động.

**Tài liệu nhà cung cấp ở trang 3**

- KiotViet: [đơn trả và hoàn tiền](https://www.kiotviet.vn/huong-dan-su-dung-kiotviet/retail-san-tmdt/doi-soat-don-tra-hang-hoan-tien-san-tmdt/), [đối soát hãng vận chuyển](https://www.kiotviet.vn/huong-dan-su-dung-kiotviet/retail-giao-van/doi-soat-don-cua-hang-van-chuyen-fw/).
- Sapo: [phí Shopee](https://help.sapo.vn/xem-danh-sach-doi-soat-tu-dong-kenh-shopee), [phiếu đối soát COD](https://support.sapo.vn/them-moi-phieu-doi-soat-pos).
- Salework: [đối soát công nợ](https://docs.salework.net/salework-tai-lieu/salework-tai-chinh/cong-no).
- MISA AMIS: [đối chiếu sao kê với sổ tiền gửi](https://helpact.misa.vn/kb/tu-dong-doi-chieu-sao-ke-ngan-hang-voi-tro-ly-so-misa-ava/).
- Dtaski: [đối soát Shopee, ngân hàng và sổ](https://dtaski.com/vi/products/dtaski-shopee-orders-settlement).
- VPBank ở trang 8: [NEOBiz](https://www.vpbank.com.vn/neobiz), [Open API](https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2025/open-api-nen-tang-mo-cho-moi-tich-hop-thong-minh). Tích hợp và cung cấp miễn phí là đề xuất của nhóm.
