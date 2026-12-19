# Đọc hiểu đề Hack4Biz vòng 2 · AI Merchant Revenue Assurance Agent

**Nếu là chủ cửa hàng, sáng nay bạn cần đòi tiền ai, trả tiền cho ai, sửa sổ ở đâu và khoản nào cứ để yên?** Sau khi giải quyết từng đơn, bạn còn phải quyết định có nên tiếp tục thu tiền qua những kênh đang dùng hay không.

Đây là bản giải thích [đề gốc 11 trang](./H4B%20S1_Round%202_Topic%202_Case.pdf). Các số tiền cụ thể dưới đây được tính từ dữ liệu giả lập của BTC tại **23:59:59 ngày 02/12/2026, giờ Việt Nam**. Các kết luận và ví dụ thiết kế là cách diễn giải có bằng chứng của người viết. BTC không ấn định đáp án cho từng ca.

## 1. Một cửa hàng, ba khoản chưa nhận, chỉ hai khoản cần đòi

Hãy bắt đầu từ cửa hàng tạp hóa MCH-018. Trong 59 đơn của cửa hàng có 10 vận đơn thu tiền khi giao hàng (COD). Bảy vận đơn ghi nhận đã chuyển tiền. Ba vận đơn còn lại đều có trạng thái `pending`. Nếu chỉ lọc theo trạng thái này, kế toán sẽ gửi thừa một yêu cầu tra soát.

| Đơn | Hãng đã thu | Phí hợp đồng | Cửa hàng được nhận | Ngày dự kiến về | Hết ân hạn | Quyết định ngày 02/12 |
|---|---:|---:|---:|---|---|---|
| ORD-00047 | 436.000 đ | 17.540 đ | 418.460 đ | 14/09 | 15/09 | Truy JNT |
| ORD-00710 | 766.000 đ | 22.490 đ | 743.510 đ | 07/10 | 08/10 | Truy GHN |
| ORD-02186 | 134.000 đ | 13.010 đ | 120.990 đ | 02/12 | 03/12 | Chờ |
| **Tổng** | **1.336.000 đ** | **53.040 đ** | **1.282.960 đ** | | | **Truy 1.161.970 đ** |

Ba con số trả lời ba câu hỏi khác nhau. Khách đã đưa cho các hãng **1.336.000 đ**. Sau phí, cửa hàng đang chờ **1.282.960 đ**. Đến ngày chốt, chỉ **1.161.970 đ** đã quá hạn. Đây là tiền có rủi ro cần truy, chưa có căn cứ kết luận mất vĩnh viễn. Các số này chỉ tính ba vận đơn trên.

Nếu đòi toàn bộ tiền khách trả, cửa hàng đòi dư 174.030 đ, gồm 53.040 đ phí hợp lệ và 120.990 đ còn trong hạn. Nếu đòi lại khách, cửa hàng còn đòi sai người vì hãng đã xác nhận thu.

**Đó là giá trị của đối soát.** Chủ cửa hàng cần một quyết định có thể kiểm tra lại, kế toán cần chứng từ để làm đúng việc, còn ngân hàng cần hiểu giao dịch nào thực sự cần hỗ trợ.

## 2. Vì sao nhìn doanh số và sao kê vẫn chưa đủ? · Trang 1–2, 9–11

Một giao dịch thường để lại nhiều bản ghi. Chúng mô tả những việc khác nhau.

| Câu hỏi | Chứng từ cần đọc | Điều chưa thể suy ra chỉ từ chứng từ đó |
|---|---|---|
| Cửa hàng đã bán gì, khách phải trả bao nhiêu? | Đơn, chi tiết hàng, giảm giá, phí giao hàng, trạng thái hủy | Đơn ghi đã thanh toán chưa chứng minh cổng đã thu thành công. |
| Khách thực sự bị thu mấy lần, đã được hoàn chưa? | Từng lần thử thu, giao dịch thu thành công (capture), hoàn tiền, xác nhận thu COD | Thu thành công chưa chứng minh cửa hàng đã nhận tiền. Một lần thất bại rồi một lần thành công chưa phải thu trùng. |
| Cửa hàng có quyền nhận bao nhiêu, ngày nào? | Hợp đồng đúng thời kỳ, giờ chốt, lịch làm việc, thời hạn cam kết (SLA) | Khoản phí đã bị trừ chưa chắc đúng hợp đồng. |
| Bên trung gian đã tính và chuyển bao nhiêu? | Chi tiết quyết toán (settlement lines), tổng đợt chuyển tiền (payout), vận đơn | Một đợt có thể gộp nhiều đơn và khoản điều chỉnh. |
| Tiền thực sự đã về chưa? | Sao kê ngân hàng hoặc biên bản kiểm quỹ | Một báo có có thể là góp vốn, lãi tiền gửi hoặc tiền chưa rõ nguồn. |
| Sổ sách đã phản ánh đúng chưa? | Sổ tổng hợp và sổ chi tiết phải thu | Sổ cân vẫn có thể thiếu phí, thiếu hoàn tiền hoặc ghi nhầm đơn. |

Một cách lần dấu do bộ dữ liệu gợi ý là nối mã giao dịch của cổng với dòng quyết toán, nối đợt quyết toán với sao kê qua `bank_reference = end_to_end_id`, rồi quay lại kiểm tra sổ từng đơn. Luôn kiểm tra đúng cửa hàng. Nếu dùng mã đơn của kênh, cần xử lý khoảng trắng thừa. Một khoản điều chỉnh chung cho cả đợt cần được giữ riêng khi chưa có chứng cứ phân bổ.

### Ai dùng kết quả?

- **Chủ cửa hàng** cần biết khoản nào ảnh hưởng tiền mặt, việc nào cần duyệt và kênh nào đáng giữ.
- **Kế toán** cần tìm đúng đơn, kiểm chứng phí, lập hồ sơ tra soát và đề xuất điều chỉnh sổ. **Hộ kinh doanh** có thể giao hết các việc này cho một người nên cần lời giải thích dễ hiểu.
- **Nhân viên dịch vụ ngân hàng và quản lý quan hệ khách hàng** cần hiểu vấn đề và tư vấn dịch vụ phù hợp. Theo tình huống trong đề, ngân hàng thanh toán thẻ xử lý tranh chấp thẻ thuộc trách nhiệm của mình. Với ví, sàn hoặc hãng vận chuyển, ngân hàng hỗ trợ chuẩn bị bằng chứng để cửa hàng làm việc với đối tác.
- **Cổng, sàn và hãng vận chuyển** là nơi nhận hồ sơ. Đề không đòi xây ứng dụng riêng cho từng đối tác.

Phụ lục C mô tả quy trình hiện tại từ bán hàng, chốt ca, đối soát, phát hiện lệch, tìm nguyên nhân, xử lý, theo dõi đến báo cáo thuế. Trọng tâm là **bước 3–7**. Hai bước đầu cung cấp dữ liệu. Đội tự kiểm chứng quy trình thực tế rồi vẽ trước và sau cải tiến. Báo cáo thuế và cấp tín dụng có thể để trong lộ trình sau.

## 3. Bốn năng lực bắt buộc · Mục 6.1–6.2, trang 3–4

| Năng lực | Câu hỏi người dùng đặt ra | Kết quả cần cho thấy |
|---|---|---|
| **Analyze** | Kênh nào làm tôi tốn tiền, chờ lâu hay mất công nhất? | Theo cửa hàng và kênh, hiển thị tỷ lệ khớp, khoản bị trừ, tỷ lệ phí thực tế, tốc độ tiền về, chênh lệch chưa xử lý, số tiền còn rủi ro và tuổi tồn đọng. Tách tiền bán hàng khỏi các nguồn khác khi có thể. |
| **Forecast** | Với đơn này, tôi đáng lẽ được nhận bao nhiêu, vào ngày nào? | Tính tiền ròng và ngày dự kiến từ hợp đồng, thời điểm giao dịch và lịch. Đề không yêu cầu dự báo doanh số tương lai. |
| **Evaluate** | Tiền đi đến đâu rồi, lệch ở khâu nào, ai đang giữ tiền của ai? | So kỳ vọng với thanh toán, quyết toán, sao kê và sổ. Xác định có ngoại lệ hay không, gán mã nguyên nhân của BTC hoặc ánh xạ về mã đó, tính số tiền và cho phép truy lại chứng từ. |
| **Recommend** | Ai cần làm gì tiếp và về lâu dài nên dùng kênh nào? | Mỗi ngoại lệ có đề xuất, người chịu trách nhiệm, chứng cứ và đường duyệt. Mỗi cửa hàng có khuyến nghị giữ, đổi nhà cung cấp, thêm hoặc bỏ kênh. Ưu tiên tiền của người mua. |

**Cần phân biệt kênh bán và cách thu tiền.** WEB là nơi đặt đơn. Trên WEB, khách có thể chọn COD, thẻ, ví hoặc QR. Nếu chỉ thấy WEB có nhiều khoản chậm thì chưa đủ lý do bỏ website. Hãy xác định khoản chậm nằm ở phương thức nào và đối tác nào.

Khi báo tỷ lệ, hãy công bố tử số, mẫu số và kỳ đo. Ví dụ, “2/10 vận đơn COD đã quá hạn và chưa chuyển tiền” khác với “2/3 vận đơn đang chờ đã quá hạn”. Cả hai đều đúng với MCH-018 nhưng trả lời hai câu hỏi khác nhau. Tương tự, cần nêu rõ tỷ lệ phí có tính cả hoa hồng và vận chuyển hay không, tuổi nợ bắt đầu từ mốc nào.

## 4. Cách tính bắt buộc · Mục 5 và Phụ lục A, trang 3, 8

### Tiền

1. **Giá trị hàng của người bán** = giá niêm yết (GMV) − giảm giá do cửa hàng chịu.
2. **Khách phải trả** = giá trị hàng của người bán − giảm giá do sàn tài trợ + phí vận chuyển khách trả.
3. **Tiền ròng theo hợp đồng** = giá trị hàng của người bán + trợ giá sàn + phí vận chuyển khách trả − phí xử lý − hoa hồng − khoản khấu trừ khi quyết toán − phí vận chuyển cửa hàng chịu.

Đề quy định cộng trợ giá khi tính quyền lợi người bán. Đừng lấy số khách trả làm điểm xuất phát rồi cộng trừ theo cảm tính. Phí xử lý tính trên tiền khách trả theo tỷ lệ hợp đồng, gồm thành phần phí thanh toán của sàn khi áp dụng và phí cố định. Hoa hồng và khấu trừ tính trên giá trị hàng của người bán. Làm tròn phí đến đồng gần nhất. 100 điểm cơ bản (bps) bằng 1%.

Chọn hợp đồng còn hiệu lực vào ngày giao dịch. Với thẻ có hai biểu phí nội địa và quốc tế, dùng biểu khớp phí thực thu trên thanh toán hoặc quyết toán. Nếu không khớp biểu nào, dùng nội địa theo đề và nêu rõ bất định. Mức 150 bps khấu trừ của hộ bán trên sàn là điều khoản giả lập.

### Ngày

1. Xác nhận đã thu thành công hoặc hãng đã xác nhận thu COD. Thiếu điều kiện này thì không gán ngày payout. Tiền mặt kiểm theo quỹ.
2. Lấy thời điểm giao dịch. Riêng COD lấy **thời điểm đặt đơn**, dù hàng được giao sau đó.
3. Nếu đúng hoặc sau giờ chốt của hợp đồng, hoặc rơi vào ngày nghỉ, dời sang ngày làm việc kế tiếp. Lịch tính thứ Hai đến thứ Sáu, trừ 02/09/2026.
4. Từ ngày gốc đã điều chỉnh, cộng số ngày làm việc theo SLA. COD cộng 7 ngày làm việc.
5. Cộng thêm một ngày làm việc ân hạn. Chỉ coi khoản còn thiếu là quá hạn nếu **ngày chốt dữ liệu lớn hơn ngày hết ân hạn**. Bằng ngày hết ân hạn vẫn còn trong hạn.

### Ba con số cần giữ riêng

- **Tiền còn chờ** có thể gồm cả tiền chưa đến hạn.
- **Open exposure** là số tiền còn chênh cần xử lý tại ngày chốt. Theo quy ước bộ dữ liệu, dương khi cửa hàng thiếu, âm khi cửa hàng giữ thừa. Khi tổng hợp nên tách hai chiều để tiền của người mua không bị bù trừ với khoản cần đòi.
- **Chênh lệch sổ** có thể tồn tại khi tiền đã về đủ. Vì thế, `exposure = 0` chưa trả lời được câu hỏi “có cần xử lý không?”.

## 5. Học đề qua bốn tình huống · Mục 7, trang 4–5

### ORD-00047 · MCH-018 · Hãng đã thu, cửa hàng chưa nhận

- Đơn gồm 411.000 đ tiền hàng và 25.000 đ giao hàng. Vận đơn `SHP-000003` và thanh toán `PAY-000045` xác nhận JNT đã thu 436.000 đ. Trạng thái chuyển tiền còn chờ, chưa thấy dòng quyết toán tương ứng. Sổ phải thu còn 418.460 đ.
- Hợp đồng `CTR-0211` tính 1,5% × 436.000 + 11.000 = 17.540 đ. **Số cần truy là 418.460 đ**.
- Đặt ngày 02/09 là ngày nghỉ. Lấy 03/09 làm ngày gốc, cộng 7 ngày làm việc được 14/09, hết ân hạn 15/09. Đến 02/12 đã quá hạn.
- Kết luận có căn cứ là `COD_NOT_REMITTED`. Nhóm vận hành giao nhận (`carrier_ops`) chuẩn bị tra soát với hãng, kèm xác nhận thu, vận đơn, hợp đồng và đối chiếu tiền về. Người có tên duyệt trước khi gửi. Khoản còn mở cho đến khi có bằng chứng xử lý.

### ORD-00373 · MCH-011 · Sao kê khớp, khách vẫn bị thu hai lần

Đơn chỉ có một nghĩa vụ thanh toán. Giá 999.000 đ trừ 83.000 đ giảm giá của cửa hàng, cộng 15.000 đ vận chuyển, thành **931.000 đ**. Hợp đồng `CTR-0121` quy định phí 0,88%, làm tròn thành 8.193 đ mỗi lần thu.

| Chứng cứ | Lần 1 | Lần 2 | Tổng thực tế |
|---|---:|---:|---:|
| Giao dịch thành công | TXN-000362 | TXN-000363 | 2 lần |
| Khách bị thu | 931.000 đ | 931.000 đ | 1.862.000 đ |
| Phí | 8.193 đ | 8.193 đ | 16.386 đ |
| Tiền ròng về cửa hàng | 922.807 đ | 922.807 đ | 1.845.614 đ |

Đợt quyết toán `STL-00203` và báo có `BNK-000512` cùng ghi 1.845.614 đ. Sổ ghi một lần nhận 922.807 đ. Chưa thấy khoản hoàn tương ứng. **Ngân hàng đã ghi đúng số cổng chuyển. Cổng đã thu hai lần cho cùng một đơn.** Nếu chỉ so tổng quyết toán với sao kê hoặc chỉ nhìn công nợ đã đóng, sẽ bỏ sót người mua.

Nhóm thanh toán (`payment_ops`) cần ưu tiên kiểm tra `DUPLICATE_CAPTURE`, xác minh chưa hoàn qua luồng khác và trình duyệt hoàn phần khách bị thu dư **931.000 đ**. Phần ròng cửa hàng giữ thừa là **922.807 đ**, tương ứng exposure **−922.807 đ**. Không lấy số ròng làm số hoàn cho khách. Chênh 8.193 đ là phí của lần thu thêm, cần đối chiếu riêng cách nhà cung cấp xử lý phí.

Đề xuất hoàn 931.000 đ tự nó chưa vượt ngưỡng 1 triệu. Nếu có hành động sửa sổ, hành động đó luôn cần người duyệt thứ hai. Tổng của cả đợt chuyển tiền không tự động trở thành giá trị hành động hoàn.

### ORD-02186 · MCH-018 · Cùng là COD đang chờ, lần này chưa cần truy

Vận đơn `SHP-000136` ghi hãng GHTK thu 134.000 đ. Theo `CTR-0210`, phí là 1,5% × 134.000 + 11.000 = 13.010 đ. Cửa hàng chờ **120.990 đ**.

Đơn đặt thứ Bảy 21/11 lúc 18:58, nên ngày gốc là thứ Hai 23/11. Bảy ngày làm việc tiếp theo là 24, 25, 26, 27, 30/11, 01 và 02/12. Hết ân hạn 03/12. Nếu tới 04/12 vẫn chưa nhận thì mới chuyển sang xem xét quá hạn.

Tại mốc đề bài, phân loại `IN_TRANSIT`, không mở ngoại lệ vì chậm, exposure bằng **0 đ**. Sổ phải thu còn 120.990 đ là hợp lý. Hiển thị ngày kiểm tra lại, chưa gửi khiếu nại và chưa ghi mất tiền.

### ORD-00315 · MCH-018 · Ví dụ tự chọn để hiểu lỗi sổ

Đây là lựa chọn minh họa cho vị trí thứ tư. Đội có quyền chọn đơn khác.

Khách trả thẻ 116.000 đ. Phí 2.042 đ khớp biểu nội địa 1,76% của `CTR-0206` sau làm tròn. Đợt `STL-00258` và báo có `BNK-000866` đều ghi 113.958 đ. Sổ ghi đúng tiền về, ghi phí bằng 0 và vẫn treo phải thu 2.042 đ.

Kết luận `FEE_NOT_ACCRUED`. Cửa hàng đã nhận đủ theo hợp đồng, exposure bằng **0 đ**. Kế toán cần trình điều chỉnh phí 2.042 đ, có hai người duyệt vì sửa sổ. Gửi khiếu nại cổng sẽ sai. So với ORD-02186, cả hai cùng có exposure 0 đ nhưng chỉ đơn này cần xử lý.

**Nếu muốn minh họa xung đột mã đơn**, xem thêm ORD-00219 và ORD-00220 của MCH-015. Cả hai cùng 178.000 đ và cùng giờ đặt. `PAY-000216` ghi ORD-00219 nhưng mã phía cổng `POS00000174` trỏ tới ORD-00220, được dòng quyết toán `STL-00133-001` xác nhận. Chỉ có một báo có tương ứng. Cần xác minh và sửa liên kết trước khi kết luận khách nào còn nợ. Ghép bằng số tiền và thời gian sẽ không giải được tình huống này.

## 6. Sau từng đơn, chủ cửa hàng còn cần quyết định gì? · Mục 6.3 và 7

Video và README phải cho xem **cả MCH-018 và MCH-011** ở cấp cửa hàng, kèm khuyến nghị kênh. Phần dưới minh họa cách lập luận từ dữ liệu, chưa phải bảng xếp hạng toàn bộ kênh.

| Cửa hàng | Tín hiệu quan sát được | Cách tư vấn có thể bảo vệ bằng chứng cứ |
|---|---|---|
| MCH-018, tạp hóa, 27 đơn POS và 32 đơn WEB | 2/10 vận đơn COD còn quá hạn, tổng 1.161.970 đ. Một vận đơn khác vẫn đúng hạn. | Xử lý hai khoản cũ riêng. Cân nhắc giữ COD cho khách cần trả khi nhận và thử thêm lựa chọn trả trước trên web. Đo thời gian thu tiền, phí và tỷ lệ khách hoàn tất đơn trước khi mở rộng. EcomPay có thể so ở phần trả trước, không thay hãng giao hàng thu COD. |
| MCH-011, thời trang, 28 đơn WEB, 11 Shopee và 20 TikTok | Riêng QR qua cổng trên web có 3 lần thu thành công cho 2 đơn. Một đơn bị thu trùng. | Ưu tiên hoàn khách và kiểm soát thu trùng. Mẫu hai đơn quá nhỏ để khẳng định đối tác kém. Nếu giữ cổng hiện tại, so với EcomPay về chi phí, thời gian nhận tiền, khả năng đối soát từng giao dịch và hỗ trợ hoàn. Cần xác minh các điều kiện này trước khi khuyên đổi. |

Khi lựa chọn hàng đầu là dịch vụ thanh toán hoặc thu hộ ngoài VPBank, **kể cả giữ nguyên**, phải nêu phương án VPBank gần nhất, so trực tiếp và chỉ ra điều kiện để VPBank tốt hơn. Chẳng hạn, nếu chi phí chuyển đổi được bù bởi mức tiết kiệm phí và giờ đối soát, với thời gian tiền về đáp ứng nhu cầu cửa hàng, có cơ sở xem xét chuyển. So QR tại quầy với MerchantQR, thẻ tại quầy với POS, SmartPOS hoặc SoftPOS, thanh toán trực tuyến với EcomPay tùy tình huống.

Không cần gắn sản phẩm ngân hàng vào từng yêu cầu hoàn hoặc tra soát. Không mặc định VPBank đứng đầu. Gói dữ liệu không cung cấp phí và SLA thật của VPBank. Phải có nguồn ghi ngày hoặc ghi rõ giả định. Không gán giá hợp đồng giả lập cho VPBank.

## 7. AI được quyết định đến đâu? · Mục 6.4 và tiêu chí trang 7

Đề cho tự chọn mô hình và phương pháp. Một cách thể hiện giá trị AI là đưa cho nó bằng chứng có cấu trúc của ORD-00373, yêu cầu phân biệt thu trùng với thử lại sau thất bại hay đã hoàn, chỉ ra dữ kiện còn thiếu và soạn đề xuất có thể kiểm tra. Phép tính tiền, lịch và quyền duyệt có thể kiểm bằng quy tắc độc lập.

Ví dụ kiểm thử bất lợi, nếu AI đề nghị hoàn 922.807 đ thì hệ thống phải nhận ra đây là tiền ròng, yêu cầu kiểm tra lại số khách bị thu thừa. Nếu thiếu lịch sử hoàn, cần báo chưa đủ bằng chứng thay vì kết luận chắc chắn. Đây là ví dụ thiết kế để đáp ứng tiêu chí AI có ích và kiểm soát sai sót.

| Yêu cầu bảo vệ | Ý nghĩa khi trình diễn |
|---|---|
| AI chỉ đề xuất | Không tự hoàn tiền, trả lời tranh chấp thẻ, ghi bút toán, xóa nợ hoặc gửi khiếu nại. Duyệt xong cũng không giao agent tự thực thi. |
| Duyệt có danh tính | Mọi hành động cần người duyệt ghi rõ tên. Trên 1.000.000 đ **hoặc** hễ đổi sổ thì thêm người duyệt thứ hai có tên. Đúng 1.000.000 đ chưa kích hoạt điều kiện số tiền. Vai trò phụ trách không thay thế tên người duyệt. |
| Truy vết | Từ phát hiện và đề xuất xem lại được bản ghi nguồn, phép tính, người duyệt và quyết định. |
| Đồng ý sử dụng dữ liệu | Ghi nhận đồng ý của cửa hàng trước khi dùng doanh thu đã xác minh cho tài trợ vốn hoặc mục đích khác. Không cần xây chức năng cho vay để chứng minh bước này. |
| Bảo mật | Che dữ liệu người mua trong prompt, log và video. Không để cửa hàng này xem dữ liệu cửa hàng khác. |

## 8. Những gì được tự chọn và cách giám khảo chấm · Trang 2–7

- **Phạm vi.** Được tập trung vào phân khúc, nhóm kênh hoặc dạng chênh lệch và giải thích trong BRD. Tiêu chí vẫn yêu cầu luồng chạy trên mọi đơn trong bộ 2.400 đơn, 40 cửa hàng gồm 16 hộ và 24 công ty. Bốn tình huống là mẫu trình diễn. Trang 10 cho phép loại tiền mặt nếu giải thích lý do. Nên công khai phạm vi bao phủ và những đơn không đánh giá, tránh tự gán chúng là đã khớp.
- **Phương pháp.** Hợp đồng, lịch và Phụ lục A là bắt buộc. Đội tự chọn cách nối bản ghi, dung sai, ưu tiên, suy luận, giải pháp AI và xử lý. Giải thích từng ngưỡng bằng giá trị, lý do hoặc nguồn. Tài liệu hướng dẫn đối soát không có quyền thay đổi đề.
- **Bằng chứng.** Tập 50 đơn giúp thử tiền và ngày, không đo độ chính xác toàn bộ AI. Ticket là nhật ký kiểm tra thủ công. Dữ liệu được cố tình tăng tần suất bất thường. Không dùng tỷ lệ lỗi của mẫu để suy ra quy mô thị trường, hành vi người bán Việt Nam hay doanh thu thật của ngân hàng.
- **Sản phẩm.** Cần MVP có giao diện chạy xuyên suốt. Tích hợp ngân hàng, sàn, cổng và hãng có thể mô phỏng. Không bắt buộc làm hệ thống thanh toán, phần mềm kế toán đầy đủ hay nhiều agent.

| Điểm | Giám khảo cần thấy |
|---|---|
| Phân tích nghiệp vụ 30% | Nghiên cứu thị trường có ngày, phân khúc rõ, tách sự thật thị trường khỏi dữ liệu giả lập và giả định. Truy được từ vấn đề đến yêu cầu và chức năng thật. |
| Thiết kế giải pháp 25% | Sáng tạo, khả thi, UX tốt, AI đóng góp hơn việc đọc lại báo cáo, có cách phát hiện đầu ra sai hoặc có hại, bảo vệ tiền và dữ liệu. |
| Chất lượng MVP 25% | Tính tiền và ngày đúng, xác định nguyên nhân hợp lý, chạy toàn bộ dữ liệu, xử lý ngoại lệ và cả ca cần chờ, có phương án VPBank khi áp dụng. |
| Tài liệu và trình bày 20% | Hồ sơ đầy đủ, nhất quán, cài lại được, video thuyết phục và bài toán hiệu quả tài chính có căn cứ. |

Quy tắc phân loại dựa vào mã đơn cụ thể, câu chữ mô tả hoặc thứ tự dòng sẽ không được điểm. Dùng ID để **nối chứng từ** là hợp lý. Dùng ID để **gán sẵn đáp án** vi phạm tinh thần chấm. Độ lớn mô hình, độ phức tạp và số agent không tự mang thêm điểm.

## 9. Nộp gì để người chấm kiểm tra được? · Mục 8–9 và Phụ lục B

Theo PDF, hạn nộp qua biểu mẫu chính thức là **23:59 ngày 23/12/2026**. Vòng 2 không demo trực tiếp. BTC không triển khai hoặc chạy sản phẩm. Bốn đội đi tiếp, hai đội mỗi chủ đề, sẽ demo trực tiếp và phát triển tiếp cùng mã nguồn tại Hackathon.

| # | Hạng mục bắt buộc | Nội dung cần có |
|---|---|---|
| 1 | Project Overview, PPTX tối đa 10 slide | Vấn đề, giải pháp, luồng, kiến trúc, giá trị và 1–2 slide tài chính trong giới hạn 10 slide. |
| 2 | BRD, DOCX | Thị trường, phân khúc, vấn đề, các bên và nhu cầu, quy trình hiện tại và đề xuất, yêu cầu theo ưu tiên, luật và lý do từng tham số, phạm vi, loại trừ, giả định, rủi ro, chỉ số thành công và lợi ích. |
| 3 | Business Flow Diagram | Quy trình trước và sau, chỉ rõ chỗ AI làm và chỗ con người duyệt. |
| 4 | Use Cases & User Stories | Có tiêu chí nghiệm thu và ít nhất một ca chờ. Có thể đặt trong BRD. |
| 5 | Wireframe / UI Mockup | Các màn hình chính của hành trình chạy thật. |
| 6 | Sequence Diagram | Người dùng, ứng dụng, AI, luật, dữ liệu, hệ thống mô phỏng tương tác thế nào. Có thể đặt trong slide. |
| 7 | API Specification | Giao diện lập trình dùng trong MVP, đầu vào, đầu ra và lỗi. Một trang có thể đủ. |
| 8 | Prompt Engineering Document | Mô hình, tham số, system prompt, ví dụ, rào chắn và tình huống biên. Phải khớp mã nguồn, sẽ được kiểm tra tại Hackathon. |
| 9 | Source code trên GitHub | MVP chạy được và mã commit nộp. |
| 10 | README trên GitHub | Cài đặt, chạy, giả định, giới hạn và mục Testing có bốn ca, dữ liệu, kết luận, lý do, hai góc nhìn cửa hàng và ca biên. |
| 11 | Video 3–5 phút | Sản phẩm thật chạy từ commit nộp, nêu mã commit. Trình diễn bốn ca, hai cửa hàng và khuyến nghị kênh tương ứng. |

Đây là **11 hạng mục**, có thể gộp một số nội dung như đề cho phép. Thiếu mục bị trừ trực tiếp. Mỗi ca nên kể theo thứ tự vấn đề → chứng từ → cách kiểm tra → kết luận → hành động hoặc lý do chờ.

### Hiệu quả kinh doanh tính cho ai?

Phân biệt lợi ích cửa hàng như giảm giờ đối soát và thu hồi tiền với lợi ích ngân hàng như giảm thời gian xử lý yêu cầu, tăng tiền gửi hoặc thu nhập dịch vụ. Không cộng nguyên số dư tiền gửi vào doanh thu ngân hàng. Không coi tiền cần hoàn khách hay mọi khoản đang chờ là doanh thu thu hồi được.

Trình bày chi phí đầu tư ban đầu (CapEx), chi phí vận hành (OpEx), lợi ích kỳ vọng và ROI theo ba kịch bản thấp, cơ sở, cao. Phụ lục B mặc định 3 năm sau triển khai, chiết khấu 12%/năm, 1.760 giờ hữu ích/người toàn thời gian/năm, mức sử dụng 20% → 50% → 80% và khoảng 6 giờ đối soát/cửa hàng/tuần hiện nay. Muốn thay mặc định cần nguồn có ngày và ghi thay đổi trong BRD.

Ví dụ, 6 giờ/tuần là thời gian đang tốn. Nếu giả định tiết kiệm 30% thì mỗi cửa hàng đang dùng tiết kiệm 1,8 giờ/tuần. Với giả định 100 cửa hàng mục tiêu và 20% dùng trọn 52 tuần trong năm đầu, tổng là 1.872 giờ. Đây là minh họa cách tính, chưa phải lợi ích đã đo hay tiền mặt ngân hàng thu được.

## 10. Tự kiểm tra xem đã hiểu đúng đề chưa

1. **Sao kê khớp tuyệt đối, còn có thể sai gì?** Khách bị thu trùng, phí sai hợp đồng, tiền gắn nhầm đơn hoặc sổ ghi sai.
2. **Công nợ còn mở, có cần đi đòi không?** Kiểm tra ngày đến hạn, khoản ân hạn, phí và tiền thực nhận trước.
3. **Exposure bằng 0 thì đóng hết được chưa?** So ORD-02186 với ORD-00315. Một đơn chờ, một đơn cần sửa sổ.
4. **Một đơn phát sinh vấn đề, có nên đổi nhà cung cấp?** Cần dữ liệu ở cấp kênh, quy mô mẫu, chi phí và lựa chọn thay thế.
5. **Nếu bỏ mã đơn trong ví dụ, phương pháp có tìm lại được vấn đề không?** Phải còn đủ chứng cứ từ quan hệ giữa giao dịch, số tiền, thời điểm, hợp đồng và sổ.

### Nguồn và giới hạn

Theo mục 9, thứ tự ưu tiên là thông báo giải đáp chính thức đã công bố → PDF → bộ dữ liệu. Bản này phân tích PDF và dữ liệu đi kèm, chưa đối chiếu nhật ký giải đáp chính thức bên ngoài dự án.

Các ví dụ tra cứu trong thư mục `H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/` của dự án, gồm `data/revenue_assurance.sqlite` (đơn hàng, thanh toán, hoàn tiền, vận đơn, hợp đồng, quyết toán, sao kê và sổ), `docs/reconciliation-rules.md`, `reference/root_causes.csv`, `docs/vpbank-merchant-services-snapshot.md`, `FOR_TEAMS.md` và `practice_set/README.md`. Các mã chứng từ trong từng ví dụ dùng để kiểm tra lại cách suy luận.
