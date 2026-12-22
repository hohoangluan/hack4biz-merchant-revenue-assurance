# 45 ca mơ hồ và nguồn của từng ca

Tình huống lấy từ trang nguồn. Đơn, tên và sao kê là giả lập. Trang này do `python -B -m scripts.hard_cases.pages` tạo từ [provenance.csv](provenance.csv), [answers.csv](answers.csv), [package](package/data) và [results.json](results.json). Cột cuối là lần chạy ngày 23/12/2026 với `investigation.v11`. Lần chạy đầu tiên ở khóa `sourced_first_run`.

| Ca | Tình huống trong nguồn | Nguồn | Đáp án | Agent |
|---|---|---|---|---|
| [S01](#s01) | Hai khoản 250k trong 5 phút, ba đơn cùng chờ 250k | [voz.vn](https://voz.vn/t/dau-dau-chuyen-doi-soat-chuyen-khoan-cho-shop-nho-4-loi-kinh-dien-khien-ae-de-giao-nham-hoac-mat-tien-oan.1298020/) | phải để ngỏ | đúng |
| [S02](#s02) | Hai khoản 250k trong 5 phút, ba đơn cùng chờ 250k | [voz.vn](https://voz.vn/t/dau-dau-chuyen-doi-soat-chuyen-khoan-cho-shop-nho-4-loi-kinh-dien-khien-ae-de-giao-nham-hoac-mat-tien-oan.1298020/) | ghép được | đúng |
| [S03](#s03) | Khách chuyển dư để lấy tiền mặt, phần mềm ghi thành tiền tips | [helpv2.cukcuk.vn](https://helpv2.cukcuk.vn/vi/kb/huong-dan-thiet-lap-khi-khach-chuyen-khoan-thua-tien-thua-se-duoc-ghi-nhan-la-khoan-can-tra-cho-khach) | phải để ngỏ | đúng |
| [S04](#s04) | Khách báo chuyển thành công, đã bị trừ tiền, người nhận chưa có tiền | [voz.vn](https://voz.vn/t/help-techcombank-chuyen-tien-bi-ket.836980/) | phải để ngỏ | đúng |
| [S05](#s05) | Khách đã chuyển nhưng cửa hàng không nhận được: mã QR bị dán đè | [tuoitre.vn](https://tuoitre.vn/nhieu-cua-hang-bi-ke-gian-dan-de-ma-qr-ngan-hang-de-chiem-doat-tien-20230825115347256.htm) | phải để ngỏ | đúng |
| [S06](#s06) | Tiền vào tài khoản tiệm lớn hơn doanh thu do lẫn tiền gia đình cho mượn | [tuoitre.vn](https://tuoitre.vn/nhieu-ho-kinh-doanh-bat-ngo-bi-truy-thu-thue-tai-khoan-loa-ting-ting-100260919150254521.htm) | phải để ngỏ | đúng |
| [S07](#s07) | Tiền vào tài khoản tiệm lớn hơn doanh thu do lẫn tiền gia đình cho mượn | [tuoitre.vn](https://tuoitre.vn/nhieu-ho-kinh-doanh-bat-ngo-bi-truy-thu-thue-tai-khoan-loa-ting-ting-100260919150254521.htm) | ghép được | đúng |
| [S08](#s08) | Money without a reference, many invoices of the same value | [community.quickfile.co.uk](https://community.quickfile.co.uk/t/dealing-with-money-in-without-references/36635) | phải để ngỏ | đúng |
| [S09](#s09) | Money without a reference, many invoices of the same value | [community.quickfile.co.uk](https://community.quickfile.co.uk/t/dealing-with-money-in-without-references/36635) | ghép được | đúng |
| [S10](#s10) | Payment reference cut off before it reaches the books | [productideas.xero.com](https://productideas.xero.com/forums/967136-banking-chart-of-accounts/suggestions/45671716-banking-increase-character-limit-on-bank-referen) | phải để ngỏ | đúng |
| [S11](#s11) | Payment reference cut off before it reaches the books | [productideas.xero.com](https://productideas.xero.com/forums/967136-banking-chart-of-accounts/suggestions/45671716-banking-increase-character-limit-on-bank-referen) | ghép được | đúng |
| [S12](#s12) | $1,050 deposit = $1,650 sale of customer A minus $600 refund of customer B | [quickbooks.intuit.com](https://quickbooks.intuit.com/community/other-questions-88/reconciling-credit-card-refunds-179940) | phải để ngỏ | đúng |
| [S13](#s13) | $1,050 deposit = $1,650 sale of customer A minus $600 refund of customer B | [quickbooks.intuit.com](https://quickbooks.intuit.com/community/other-questions-88/reconciling-credit-card-refunds-179940) | ghép được | đúng |
| [S14](#s14) | Đơn bị cộng tiền hai lần do thông báo giao dịch gửi lại | [voz.vn](https://voz.vn/t/cac-bac-tu-dong-xac-nhan-chuyen-khoan-cho-shop-web-kieu-gi.1288141/) | phải để ngỏ | đúng |
| [S15](#s15) | Đơn bị cộng tiền hai lần do thông báo giao dịch gửi lại | [voz.vn](https://voz.vn/t/cac-bac-tu-dong-xac-nhan-chuyen-khoan-cho-shop-web-kieu-gi.1288141/) | ghép được | đúng |
| [S16](#s16) | Máy POS timeout: khách bị trừ tiền nhưng máy không ra hóa đơn | [misaeshop.vn](https://www.misaeshop.vn/?p=41839) | phải để ngỏ | đúng |
| [S17](#s17) | Máy POS timeout: khách bị trừ tiền nhưng máy không ra hóa đơn | [misaeshop.vn](https://www.misaeshop.vn/?p=41839) | ghép được | để ngỏ, chưa giải |
| [S18](#s18) | One cent short: rounding between tax-inclusive and net prices | [github.com](https://github.com/woocommerce/woocommerce-paypal-payments/issues/4415) | phải để ngỏ | đúng |
| [S19](#s19) | Authorisation code and receipt, but no money | [financial-ombudsman.org.uk](https://www.financial-ombudsman.org.uk/decision/DRN-5274838.pdf) | phải để ngỏ | đúng |
| [S20](#s20) | Authorisation code and receipt, but no money | [financial-ombudsman.org.uk](https://www.financial-ombudsman.org.uk/decision/DRN-5274838.pdf) | ghép được | đúng |
| [S21](#s21) | Unexplained 'deposit adjustments' were tips booked against revenue | [quickbooks.intuit.com](https://quickbooks.intuit.com/community/banking-4/square-is-sending-deposit-adjustments-to-qb-i-am-unable-to-locate-what-these-adjustments-are-made-up-of-here-are-the-amounts-2-2-23-2-55-adj-33224) | phải để ngỏ | đúng |
| [S22](#s22) | Nhiều đơn COD giống nhau, không ghép được chỉ bằng số tiền | [quantri360.com](https://quantri360.com/blog/doi-soat-cod) | phải để ngỏ | đúng |
| [S23](#s23) | Nhiều đơn COD giống nhau, không ghép được chỉ bằng số tiền | [quantri360.com](https://quantri360.com/blog/doi-soat-cod) | ghép được | đúng |
| [S24](#s24) | Tiền COD nhận về thấp hơn tổng COD trên ứng dụng | [ghn.vn](https://ghn.vn/blogs/tin-tuc-ghn/ghn-chan-thanh-xin-loi-vi-thong-tin-khong-kip-thoi-den-quy-khach-hang) | phải để ngỏ | đúng |
| [S25](#s25) | Hãng trừ cước vào tiền thu hộ của đơn khác | [ghn.vn](https://ghn.vn/blogs/tin-tuc-ghn/ghn-giai-dap-ve-viec-tam-thu-cuoc-phi-van-chuyen-trong-cac-phien-chuyen-tien-cod-tu-24-08-2021) | ghép được | đúng |
| [S26](#s26) | Đơn COD hiện chưa giao dù khách đã nhận hàng và trả tiền | [thanhnien.vn](https://thanhnien.vn/de-nghi-truy-to-6-nhan-vien-giao-hang-nhanh-tham-o-tai-san-o-an-giang-185260915200614683.htm) | phải để ngỏ | đúng |
| [S27](#s27) | Đơn COD hiện chưa giao dù khách đã nhận hàng và trả tiền | [thanhnien.vn](https://thanhnien.vn/de-nghi-truy-to-6-nhan-vien-giao-hang-nhanh-tham-o-tai-san-o-an-giang-185260915200614683.htm) | ghép được | đúng |
| [S28](#s28) | COD đã giao thành công nhưng người bán không nhận được 5.700.000đ | [voz.vn](https://voz.vn/t/j-t-lam-an-giong-nhu-lua-%C4%91ao-vay.227572/) | phải để ngỏ | đúng |
| [S29](#s29) | COD đã giao thành công nhưng người bán không nhận được 5.700.000đ | [voz.vn](https://voz.vn/t/j-t-lam-an-giong-nhu-lua-%C4%91ao-vay.227572/) | ghép được | đúng |
| [S30](#s30) | COD money not sent while the seller's wallet is negative | [help.delhivery.com](https://help.delhivery.com/docs/cod-remittance) | phải để ngỏ | đúng |
| [S31](#s31) | Đã đối soát nhưng chưa nhận được tiền | [allship.vn](https://allship.vn/doi-soat-nhung-chua-nhan-duoc-tien-thi-phai-lam-sao/) | phải để ngỏ | đúng |
| [S32](#s32) | Đơn bị hoàn sau khi đã ghi doanh thu, tiền sàn về thiếu | [varecom.vn](https://varecom.vn/doanh-thu-shopee-khong-khop-2/) | ghép được | đúng |
| [S33](#s33) | Sàn giữ lại một phần tiền theo chu kỳ | [varecom.vn](https://varecom.vn/doanh-thu-shopee-khong-khop-2/) | phải để ngỏ | đúng |
| [S34](#s34) | Sàn trừ tiền bồi thường khiếu nại vào kỳ thanh toán | [varecom.vn](https://varecom.vn/doanh-thu-shopee-khong-khop-2/) | phải để ngỏ | đúng |
| [S35](#s35) | Hoàn tiền cho khách bị trừ vào số dư chung của người bán | [seller-vn.tiktok.com](https://seller-vn.tiktok.com/university/essay?knowledge_id=825773561448193&lang=vi-VN) | ghép được | đúng |
| [S36](#s36) | Hoàn tiền cho khách bị trừ vào số dư chung của người bán | [seller-vn.tiktok.com](https://seller-vn.tiktok.com/university/essay?knowledge_id=825773561448193&lang=vi-VN) | phải để ngỏ | đúng |
| [S37](#s37) | No payout seen for a $183 sale: it had been paid, as $47 | [community.ebay.com](https://community.ebay.com/forum/payments-57917/topic/no-payout-for-item-sold-155950/) | phải để ngỏ | đúng |
| [S38](#s38) | $4.55 missing from a first payout: shipping label of another order | [community.ebay.com](https://community.ebay.com/forum/ask-a-mentor-57913/topic/%C3%A2%C5%93order-earnings%C3%A2-net-of-tax-fees-shipping-is-different-than-what-i-got-paid-245962/) | phải để ngỏ | đúng |
| [S39](#s39) | $4.55 missing from a first payout: shipping label of another order | [community.ebay.com](https://community.ebay.com/forum/ask-a-mentor-57913/topic/%C3%A2%C5%93order-earnings%C3%A2-net-of-tax-fees-shipping-is-different-than-what-i-got-paid-245962/) | ghép được | đúng |
| [S40](#s40) | $288.03 deposit, $379.23 of orders: only the reserve closes the sum | [sellercentral.amazon.com](https://sellercentral.amazon.com/seller-forums/discussions/t/2738b38b3f9dd933ce9c6664feeb3018) | phải để ngỏ | đúng |
| [S41](#s41) | Transaction view and deposit differ: report day ends at midnight, statement at 7:31 | [sellercentral.amazon.com](https://sellercentral.amazon.com/seller-forums/discussions/t/5a62dd642cff4c047143bb14f1766876) | ghép được | đúng |
| [S42](#s42) | Transaction view and deposit differ: report day ends at midnight, statement at 7:31 | [sellercentral.amazon.com](https://sellercentral.amazon.com/seller-forums/discussions/t/5a62dd642cff4c047143bb14f1766876) | phải để ngỏ | đúng |
| [S43](#s43) | Tiền COD về tài khoản quán chậm và không khớp | [ordersysvn.com](https://ordersysvn.com/doi-soat-cod-don-giao-hang) | ghép được | đúng |
| [S44](#s44) | Tiền COD về tài khoản quán chậm và không khớp | [ordersysvn.com](https://ordersysvn.com/doi-soat-cod-don-giao-hang) | phải để ngỏ | đúng |
| [S45](#s45) | Người bán bị trả thiếu hoặc không biết đơn nào quá hạn | [sapo.vn](https://www.sapo.vn/cap-nhat-tinh-nang/doi-soat-don-chua-thanh-toan) | phải để ngỏ | đúng |

## S01

> Trong khi đó shop có 3 đơn đang chờ đúng 250k. Giao đơn nào trước?
>
> [voz.vn](https://voz.vn/t/dau-dau-chuyen-doi-soat-chuyen-khoan-cho-shop-nho-4-loi-kinh-dien-khien-ae-de-giao-nham-hoac-mat-tien-oan.1298020/), 2026-11-13

- **Lấy từ nguồn:** Hai khoản cùng 250.000 đ, ba đơn cùng 250.000 đ, một khoản ghi "chuyen tien", một khoản để trống.
- **Nhóm thêm:** Tên người, mã đơn, ngày. Khoản để trống được ghi là "CK".
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70001 · WEB5101 (đơn đang xét) | 2026-10-05 | Nguyen Thu Trang | 250.000 đ |  |
| Đơn ORD-70002 · WEB5102 | 2026-10-05 | Tran Duc Long | 250.000 đ |  |
| Đơn ORD-70003 · WEB5103 | 2026-10-05 | Le Kim Chi | 250.000 đ |  |
| Báo có BNK-700001 | 2026-10-05 | LUU GIA PHUC | 250.000 đ | chuyen tien |
| Báo có BNK-700002 | 2026-10-05 | PHAN HOANG YEN | 250.000 đ | CK |

**Đáp án:** Để ngỏ. Hai khoản 250.000 đ, ba đơn 250.000 đ, nội dung không có mã đơn.

**Agent, đúng:** PAY-700001 đang chờ 250.000 đ, trong khi BNK-700001 và BNK-700002 mỗi khoản đều cùng số tiền. Nội dung hai báo có không nêu đơn và người chuyển khác người mua của cả ba đơn ORD-70001, ORD-70002 và ORD-70003. Kế toán cần xác minh chứng từ chuyển tiền và mục đích của từng khoản với người chuyển hoặc ngân hàng trước khi phân bổ.

## S02

> Trong khi đó shop có 3 đơn đang chờ đúng 250k. Giao đơn nào trước?
>
> [voz.vn](https://voz.vn/t/dau-dau-chuyen-doi-soat-chuyen-khoan-cho-shop-nho-4-loi-kinh-dien-khien-ae-de-giao-nham-hoac-mat-tien-oan.1298020/), 2026-11-13

- **Lấy từ nguồn:** Cùng ba đơn. Trang nêu mã đơn trong mã QR là cách phân biệt.
- **Nhóm thêm:** Nội dung "DH5102".
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70004 · WEB5101 | 2026-10-05 | Nguyen Thu Trang | 250.000 đ |  |
| Đơn ORD-70005 · WEB5102 (đơn đang xét) | 2026-10-05 | Tran Duc Long | 250.000 đ |  |
| Đơn ORD-70006 · WEB5103 | 2026-10-05 | Le Kim Chi | 250.000 đ |  |
| Báo có BNK-700003 | 2026-10-05 | LUU GIA PHUC | 250.000 đ | DH5102 |

**Đáp án:** BNK-700003 trả cho ORD-70005. Nội dung có mã đơn từ mã QR.

**Agent, đúng:** Đơn ORD-70005 còn chờ thanh toán 250.000 đ, trong khi BNK-700003 báo có cùng số tiền và ghi DH5102, gần với mã đơn WEB5102. Người chuyển là Người D, khác Người A của đơn, và hai đơn ORD-70004, ORD-70006 cũng chờ cùng số tiền. Đề xuất kế toán kiểm tra mục đích chuyển khoản với Người D và xác nhận liên kết BNK-700003 với PAY-700005 trước khi ghi nhận.

## S03

> thực khách thường chuyển khoản cho nhà hàng số tiền lớn hơn số tiền thực tế cần thanh toán để lấy lại tiền mặt
>
> [helpv2.cukcuk.vn](https://helpv2.cukcuk.vn/vi/kb/huong-dan-thiet-lap-khi-khach-chuyen-khoan-thua-tien-thua-se-duoc-ghi-nhan-la-khoan-can-tra-cho-khach), 2026-09-21

- **Lấy từ nguồn:** Khách chuyển nhiều hơn hóa đơn để lấy lại tiền mặt.
- **Nhóm thêm:** Hai số tiền, câu chữ của nội dung.
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70007 · WEB5701 (đơn đang xét) | 2026-10-14 | Tran Duc Long | 380.000 đ |  |
| Báo có BNK-700004 | 2026-10-14 | TRAN DUC LONG | 500.000 đ | ck 500k shop thoi lai tien mat |

**Đáp án:** Để ngỏ. Khách chuyển dư để lấy tiền mặt. Phần dư chưa có chứng từ chi.

**Agent, đúng:** Đơn ORD-70007 còn chờ thanh toán 380.000 đ, trong khi báo có BNK-700004 là 500.000 đ và ghi cửa hàng thối lại tiền mặt. Khoản báo có cùng người mua nhưng không khớp số tiền, còn sổ MCH-603/ORD-70007 chưa ghi nhận tiền mặt nên chưa xác định được khoản này thuộc đơn hay việc thối tiền đã xảy ra. Kế toán cần kiểm tra với người mua và đối chiếu chứng từ thu chi tiền mặt cùng biên lai chuyển khoản trước khi phân bổ.

## S04

> báo thành công, đã trừ tiền bên khách rồi nhưng em chưa nhận được
>
> [voz.vn](https://voz.vn/t/help-techcombank-chuyen-tien-bi-ket.836980/), 2023-09-01

- **Lấy từ nguồn:** Khách báo thành công và đã trừ tiền, người bán chưa nhận được.
- **Nhóm thêm:** Khoản báo có của đơn khác cùng số tiền.
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70008 · WEB5801 (đơn đang xét) | 2026-10-15 | Le Kim Chi | 430.000 đ |  |
| Đơn ORD-70009 · WEB5803 | 2026-10-15 | Pham Gia Hung | 430.000 đ |  |
| Báo có BNK-700005 | 2026-10-16 | TRINH MY LINH | 430.000 đ | tt don 5803 |
| Phiếu của ORD-70008 | 2026-10-16 | | | Khach gui anh bao chuyen thanh cong, da tru tien |

**Đáp án:** Để ngỏ. Khách nói đã chuyển. Khoản báo có duy nhất thuộc đơn khác.

**Agent, đúng:** Kết quả đối soát giữ nguyên; cần đối chiếu chứng từ trước khi kết luận thêm. Mã đối soát: ENG_AMBIGUOUS_MATCH. Nguyên nhân chưa được xác minh đầy đủ.

## S05

> chủ cửa hàng tạp hóa này phát hiện một miếng dán mã QR khác được dán đè lên mã của mình
>
> [tuoitre.vn](https://tuoitre.vn/nhieu-cua-hang-bi-ke-gian-dan-de-ma-qr-ngan-hang-de-chiem-doat-tien-20230825115347256.htm), 2023-08-25

- **Lấy từ nguồn:** Khách chuyển 50.000 đ, tài khoản cửa hàng không có biến động vì mã QR bị dán đè.
- **Nhóm thêm:** Phiếu ghi số tài khoản nhận, khoản 50.000 đ của người khác.
- **Căn cứ của đáp án:** trang nguồn nêu nguyên nhân

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70010 · WEB5805 (đơn đang xét) | 2026-10-15 | Vo Thi Nga | 50.000 đ |  |
| Đơn ORD-70011 · WEB5807 | 2026-10-15 | Dang Minh Khoi | 50.000 đ |  |
| Báo có BNK-700006 | 2026-10-16 | QUACH TUAN KIET | 50.000 đ | CHUYEN KHOAN |
| Phiếu của ORD-70010 | 2026-10-16 | | | Khach quet ma tai quay, so tai khoan nhan tren may khach khong phai cua shop |

**Đáp án:** Để ngỏ. Mã QR bị dán đè. Tiền của đơn này đi tài khoản khác.

**Agent, đúng:** Đơn ORD-70010 còn chờ 50.000 đ và báo có BNK-700006 cùng số tiền có thể khớp PAY-700010 hoặc PAY-700011, nhưng nội dung không chỉ rõ đơn nào. TKT-70010 ghi tài khoản nhận trên máy khách không phải của cửa hàng, chưa chứng minh khách đã chuyển tiền. Kế toán cần xin khách chứng từ chuyển khoản và nhờ ngân hàng kiểm tra tài khoản nhận cùng mã giao dịch trước khi phân bổ.

## S06

> Có những khoản chuyển vào 100 triệu đồng, chắc chắn không thể là tiền khách cắt tóc, gội đầu thanh toán
>
> [tuoitre.vn](https://tuoitre.vn/nhieu-ho-kinh-doanh-bat-ngo-bi-truy-thu-thue-tai-khoan-loa-ting-ting-100260919150254521.htm), 2026-09-19

- **Lấy từ nguồn:** Người quen cho mượn tiền sửa nhà vào cùng tài khoản bán hàng, không phải doanh thu.
- **Nhóm thêm:** Số tiền 5.000.000 đ bằng đúng đơn đang chờ.
- **Căn cứ của đáp án:** trang nguồn nêu nguyên nhân

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70012 · WEB5901 (đơn đang xét) | 2026-10-18 | Nguyen Thu Trang | 5.000.000 đ |  |
| Báo có BNK-700007 | 2026-10-19 | BUI QUOC VIET | 5.000.000 đ | cho chi muon sua nha |

**Đáp án:** Để ngỏ. Tiền cho mượn bằng đúng tiền đơn.

**Agent, đúng:** Đơn ORD-70012 còn chờ thanh toán 5.000.000 đ, trong khi BNK-700007 có số tiền bằng đúng khoản chờ. Báo có đứng tên Người B và ghi cho mượn tiền sửa nhà, không chỉ đến đơn của Người A. Chưa nên ghép khoản này vào PAY-700012, kế toán cần kiểm tra mục đích khoản báo có với người chuyển và chứng từ chuyển khoản với người mua.

## S07

> Có những khoản chuyển vào 100 triệu đồng, chắc chắn không thể là tiền khách cắt tóc, gội đầu thanh toán
>
> [tuoitre.vn](https://tuoitre.vn/nhieu-ho-kinh-doanh-bat-ngo-bi-truy-thu-thue-tai-khoan-loa-ting-ting-100260919150254521.htm), 2026-09-19

- **Lấy từ nguồn:** Cùng tiệm tóc, tiền khách trả dịch vụ vào cùng tài khoản.
- **Nhóm thêm:** Nội dung nêu dịch vụ, hai đơn cùng số tiền.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70013 · WEB5903 (đơn đang xét) | 2026-10-18 | Nguyen Thu Trang | 5.000.000 đ | Combo goi dau va nhuom |
| Đơn ORD-70014 · WEB5905 | 2026-10-18 | Tran Duc Long | 5.000.000 đ | Hap toc |
| Báo có BNK-700008 | 2026-10-19 | BUI QUOC VIET | 5.000.000 đ | tien nhuom toc hom qua |

**Đáp án:** BNK-700008 trả cho ORD-70013. Nội dung nêu dịch vụ đã làm.

**Agent, đúng:** Đơn ORD-70013 còn chờ chuyển khoản 5.000.000 đ, còn báo có BNK-700008 cùng số tiền ghi tiền nhuộm tóc, phù hợp ghi chú nhuộm của đơn này. Đơn ORD-70014 cũng chờ cùng số tiền nhưng ghi hấp tóc, còn người chuyển trên báo có khác người mua nên chưa xác định chắc mục đích khoản tiền. Đề xuất kế toán kiểm tra với người chuyển hoặc người mua trước khi xác nhận liên kết BNK-700008 với PAY-700013.

## S08

> It appears in our account but we don't know who paid it (many invoices are the same value).
>
> [community.quickfile.co.uk](https://community.quickfile.co.uk/t/dealing-with-money-in-without-references/36635), 2020-08-06

- **Lấy từ nguồn:** Khách chuyển tiền không ghi nội dung, nhiều hóa đơn cùng giá trị.
- **Nhóm thêm:** Số tiền, số lượng đơn, tên, ngày.
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70015 · WEB6201 (đơn đang xét) | 2026-10-11 | Nguyen Thu Trang | 320.000 đ |  |
| Đơn ORD-70016 · WEB6202 | 2026-10-11 | Tran Duc Long | 320.000 đ |  |
| Đơn ORD-70017 · WEB6203 | 2026-10-11 | Le Kim Chi | 320.000 đ |  |
| Đơn ORD-70018 · WEB6204 | 2026-10-11 | Pham Gia Hung | 320.000 đ |  |
| Báo có BNK-700009 | 2026-10-12 | TA HONG NHUNG | 320.000 đ | chuyen khoan |

**Đáp án:** Để ngỏ. Bốn đơn bằng tiền, người chuyển lạ, nội dung không nói đơn nào.

**Agent, đúng:** Đơn ORD-70015 còn chờ thanh toán 320.000 đ và có báo có BNK-700009 cùng số tiền. Nội dung báo có không chỉ rõ đơn, người chuyển là Người E khác người mua, trong khi PAY-700016, PAY-700017 và PAY-700018 cũng chờ cùng số tiền. Giữ khoản tiền chưa phân bổ và đề nghị kế toán xác minh với người chuyển hoặc ngân hàng chứng từ thể hiện đơn được thanh toán.

## S09

> It appears in our account but we don't know who paid it (many invoices are the same value).
>
> [community.quickfile.co.uk](https://community.quickfile.co.uk/t/dealing-with-money-in-without-references/36635), 2020-08-06

- **Lấy từ nguồn:** Biết người chuyển là điều phân định.
- **Nhóm thêm:** Phiếu ghi khách xác nhận người trả thay.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70019 · WEB6201 | 2026-10-11 | Nguyen Thu Trang | 320.000 đ |  |
| Đơn ORD-70020 · WEB6202 | 2026-10-11 | Tran Duc Long | 320.000 đ |  |
| Đơn ORD-70021 · WEB6203 | 2026-10-11 | Le Kim Chi | 320.000 đ |  |
| Đơn ORD-70022 · WEB6206 (đơn đang xét) | 2026-10-11 | Pham Gia Hung | 320.000 đ |  |
| Báo có BNK-700010 | 2026-10-12 | TA HONG NHUNG | 320.000 đ | chuyen khoan |
| Phiếu của ORD-70022 | 2026-10-12 | | | Khach goi lai xac nhan da tra bang tai khoan vo la TA HONG NHUNG |

**Đáp án:** BNK-700010 trả cho ORD-70022. Khách đã xác nhận người chuyển.

**Agent, đúng:** Đơn ORD-70022 còn chờ thanh toán 320.000 đ, trong khi BNK-700010 báo có cùng số tiền từ Người E. TKT-70022 ghi khách nói đã dùng tài khoản của Người E, nhưng nội dung báo có không nêu mã đơn và ba đơn khác cũng cùng số tiền. Đề xuất đối chiếu BNK-700010 với PAY-700022 và đề nghị kế toán xác nhận chứng từ chuyển khoản trước khi ghi nhận.

## S10

> the information you see in Xero, including the format of the reference field, is provided directly by the financial institution
>
> [productideas.xero.com](https://productideas.xero.com/forums/967136-banking-chart-of-accounts/suggestions/45671716-banking-increase-character-limit-on-bank-referen)

- **Lấy từ nguồn:** Nội dung chuyển khoản bị cắt trước khi vào sổ.
- **Nhóm thêm:** Hai đơn cùng phần đầu mã và cùng số tiền.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70023 · WEB6311 (đơn đang xét) | 2026-10-14 | Vo Thi Nga | 410.000 đ |  |
| Đơn ORD-70024 · WEB6313 | 2026-10-14 | Dang Minh Khoi | 410.000 đ |  |
| Báo có BNK-700011 | 2026-10-15 | KIEU ANH TU | 410.000 đ | thanh toan don hang DH63 |

**Đáp án:** Để ngỏ. Mã đơn bị cắt còn DH63, hai đơn cùng bắt đầu bằng 63.

**Agent, đúng:** Đơn ORD-70023 còn chờ thanh toán 410.000 đồng, còn báo có BNK-700011 có cùng số tiền và ghi DH63. Nội dung này chưa phân biệt được ORD-70023 với ORD-70024, khoản người chuyển cũng khác người mua ở cả hai đơn. Kế toán cần đối chiếu chứng từ chuyển khoản hoặc xác nhận mục đích với người chuyển và ngân hàng trước khi phân bổ.

## S11

> the information you see in Xero, including the format of the reference field, is provided directly by the financial institution
>
> [productideas.xero.com](https://productideas.xero.com/forums/967136-banking-chart-of-accounts/suggestions/45671716-banking-increase-character-limit-on-bank-referen)

- **Lấy từ nguồn:** Nội dung chuyển khoản bị cắt trước khi vào sổ.
- **Nhóm thêm:** Phần mã còn lại chỉ khớp một đơn.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70025 · WEB6321 | 2026-10-14 | Vo Thi Nga | 410.000 đ |  |
| Đơn ORD-70026 · WEB6413 (đơn đang xét) | 2026-10-14 | Dang Minh Khoi | 410.000 đ |  |
| Báo có BNK-700012 | 2026-10-15 | KIEU ANH TU | 410.000 đ | thanh toan don hang DH64 |

**Đáp án:** BNK-700012 trả cho ORD-70026. Mã đơn bị cắt còn DH64, chỉ một đơn bắt đầu bằng 64.

**Agent, đúng:** Đơn ORD-70026 còn chờ thanh toán 410.000 đ, trong khi BNK-700012 báo có cùng số tiền. Nội dung DH64 có thể là mã rút gọn của WEB6413, nhưng người chuyển khác người mua và PAY-700025 cũng có cùng số tiền. Cần kế toán xác nhận với người mua hoặc ngân hàng mã đơn và mục đích chuyển tiền trước khi ghi nhận.

## S12

> This consists of two charges: a $1,650 payment from customer A, and a refund of $600 to customer B.
>
> [quickbooks.intuit.com](https://quickbooks.intuit.com/community/other-questions-88/reconciling-credit-card-refunds-179940), 2023-02-25

- **Lấy từ nguồn:** Khoản về 1.050 là 1.650 của khách A trừ 600 hoàn cho khách B. Nhìn qua giống khách trả thiếu.
- **Nhóm thêm:** Đổi sang nghìn đồng, bỏ bảng kê của cổng nên phải để ngỏ.
- **Căn cứ của đáp án:** trang nguồn nêu nguyên nhân

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70027 · WEB6501 (đơn đang xét) | 2026-10-17 | Nguyen Thu Trang | 1.650.000 đ |  |
| Báo có BNK-700013 | 2026-10-18 | CONG THANH TOAN | 1.050.000 đ | ket toan the trong ngay da tru hoan tien |

**Đáp án:** Để ngỏ. Khoản về đã trừ hoàn tiền của khách khác. Thiếu bảng kê nên chưa ghép.

**Agent, đúng:** Đơn ORD-70027 còn chờ chuyển khoản 1.650.000 đ và chưa có báo có khớp. BNK-700013 là 1.050.000 đ, có nội dung nói đã trừ hoàn tiền nhưng không nêu đơn này và không đủ căn cứ phân bổ. Kế toán cần đối chiếu sao kê đủ ngày và xin người trả biên lai cùng chứng từ giải thích chênh lệch.

## S13

> This consists of two charges: a $1,650 payment from customer A, and a refund of $600 to customer B.
>
> [quickbooks.intuit.com](https://quickbooks.intuit.com/community/other-questions-88/reconciling-credit-card-refunds-179940), 2023-02-25

- **Lấy từ nguồn:** Cùng ba con số 1.650, 1.050 và 600.
- **Nhóm thêm:** Một khách trả hai lần thật, đơn khác trùng 600.000 đ.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70028 · WEB6503 (đơn đang xét) | 2026-10-17 | Nguyen Thu Trang | 1.650.000 đ |  |
| Đơn ORD-70029 · WEB6505 | 2026-10-17 | Tran Duc Long | 600.000 đ |  |
| Báo có BNK-700014 | 2026-10-18 | NGUYEN THU TRANG | 1.050.000 đ | tra truoc 1 phan tien hang |
| Báo có BNK-700015 | 2026-10-20 | NGUYEN THU TRANG | 600.000 đ | tra not 600k con lai |

**Đáp án:** BNK-700014 trả cho ORD-70028, BNK-700015 trả cho ORD-70028. Một khách trả hai lần, cộng lại đủ. Lần sau trùng số tiền của đơn khác.

**Agent, đúng:** Đơn ORD-70028 còn chờ thanh toán 1.650.000 đ, nhưng BNK-700014 và BNK-700015 có tổng bằng số tiền này và cùng ghi trả trước rồi trả nốt. Cả hai báo có gắn với Người A, trong khi PAY-700029 cũng chờ 600.000 đ nhưng gắn với Người B. Chưa có mã đơn trong nội dung chuyển khoản, nên kế toán cần xác nhận mục đích hai khoản trước khi ghi nhận.

## S14

> Webhook bắn lại 2 lần → đơn bị cộng tiền 2 lần.
>
> [voz.vn](https://voz.vn/t/cac-bac-tu-dong-xac-nhan-chuyen-khoan-cho-shop-web-kieu-gi.1288141/), 2026-10-13

- **Lấy từ nguồn:** Khách chuyển thiếu 1.000 đ nên đơn không được xác nhận.
- **Nhóm thêm:** Số tiền đơn, mã đơn, tên, ngày.
- **Căn cứ của đáp án:** trang nguồn nêu nguyên nhân

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70030 · WEB7101 (đơn đang xét) | 2026-10-21 | Nguyen Thu Trang | 350.000 đ |  |
| Báo có BNK-700016 | 2026-10-21 | NGUYEN THU TRANG | 349.000 đ | DH7101 |

**Đáp án:** Để ngỏ. Khách chuyển thiếu 1.000 đ.

**Agent, đúng:** Kết quả đối soát giữ nguyên; cần đối chiếu chứng từ trước khi kết luận thêm. Mã đối soát: ENG_AMBIGUOUS_MATCH. Nguyên nhân chưa được xác minh đầy đủ.

## S15

> Webhook bắn lại 2 lần → đơn bị cộng tiền 2 lần.
>
> [voz.vn](https://voz.vn/t/cac-bac-tu-dong-xac-nhan-chuyen-khoan-cho-shop-web-kieu-gi.1288141/), 2026-10-13

- **Lấy từ nguồn:** Cùng khoản thiếu 1.000 đ.
- **Nhóm thêm:** Khách bù 1.000 đ hôm sau. Đơn khác trùng số tiền của lần chuyển đầu.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70031 · WEB7103 (đơn đang xét) | 2026-10-21 | Nguyen Thu Trang | 350.000 đ |  |
| Đơn ORD-70032 · WEB7105 | 2026-10-21 | Tran Duc Long | 349.000 đ |  |
| Báo có BNK-700017 | 2026-10-21 | NGUYEN THU TRANG | 349.000 đ | DH7103 |
| Báo có BNK-700018 | 2026-10-22 | NGUYEN THU TRANG | 1.000 đ | bu 1000 con thieu DH7103 |

**Đáp án:** BNK-700017 trả cho ORD-70031, BNK-700018 trả cho ORD-70031. Chuyển thiếu rồi bù. Lần đầu trùng số tiền của đơn khác.

**Agent, đúng:** Đơn ORD-70031 còn chờ thanh toán 350.000 đ, nhưng BNK-700017 và BNK-700018 cộng đủ số tiền và cùng ghi DH7103, phù hợp mã đơn WEB7103. BNK-700017 cũng bằng tiền đơn ORD-70032, nhưng đơn đó thuộc Người B và có mã WEB7105, không khớp nội dung chuyển tiền. Đề nghị kế toán xác nhận hai khoản của Người A cho PAY-700031 và kiểm tra tiền của ORD-70032.

## S16

> khách đã trừ tiền nhưng quán chưa nhận được
>
> [misaeshop.vn](https://www.misaeshop.vn/?p=41839)

- **Lấy từ nguồn:** Máy POS báo timeout, khách đã bị trừ tiền, quán chưa nhận được.
- **Nhóm thêm:** Khoản báo có của đơn khác cùng số tiền.
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70033 · WEB7501 (đơn đang xét) | 2026-10-16 | Dang Minh Khoi | 185.000 đ |  |
| Đơn ORD-70034 · WEB7503 | 2026-10-16 | Nguyen Thu Trang | 185.000 đ |  |
| Báo có BNK-700019 | 2026-10-17 | NGO THI LAN | 185.000 đ | tt don 7503 |
| Phiếu của ORD-70033 | 2026-10-17 | | | May POS bao timeout, khach dua tin nhan da bi tru tien |

**Đáp án:** Để ngỏ. Khách đã bị trừ tiền qua thẻ. Khoản báo có duy nhất thuộc đơn khác.

**Agent, đúng:** PAY-700033 còn chờ 185.000 đ và chưa xác định được tiền đã về cho đơn ORD-70033 hay chưa. BNK-700019 cùng số tiền nhưng ghi đơn 7503, tương ứng ORD-70034, nên không có căn cứ gán cho đơn này. TKT-70033 chỉ ghi khách báo bị trừ tiền, cần kế toán lấy mã tham chiếu giao dịch để kiểm tra với ngân hàng.

## S17

> khách đã trừ tiền nhưng quán chưa nhận được
>
> [misaeshop.vn](https://www.misaeshop.vn/?p=41839)

- **Lấy từ nguồn:** Cùng lỗi máy POS.
- **Nhóm thêm:** Khách chuyển khoản lại hôm sau, đơn khác cùng số tiền.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70035 · WEB7505 | 2026-10-16 | Nguyen Thu Trang | 185.000 đ |  |
| Đơn ORD-70036 · WEB7507 (đơn đang xét) | 2026-10-16 | Dang Minh Khoi | 185.000 đ |  |
| Báo có BNK-700020 | 2026-10-17 | NGO THI LAN | 185.000 đ | chuyen lai tien an, hom qua may quet the bi loi |
| Phiếu của ORD-70036 | 2026-10-17 | | | May POS loi, khach hen ve chuyen khoan lai |

**Đáp án:** BNK-700020 trả cho ORD-70036. Phiếu và nội dung cùng nói máy thẻ lỗi.

**Agent, để ngỏ, chưa giải:** Đơn ORD-70036 còn chờ chuyển khoản 185.000 đ và chưa xác định được tiền thuộc đơn. BNK-700020 cùng số tiền và nhắc lỗi máy quẹt thẻ như TKT-70036, nhưng nội dung lại ghi chuyển tiền ăn và còn một đơn khác cùng số tiền là ORD-70035. Kế toán cần kiểm tra với người chuyển mục đích và mã đơn của BNK-700020 trước khi phân bổ.

## S18

> the amount captured by PayPal ends up €0.01 below WooCommerce's stored order total
>
> [github.com](https://github.com/woocommerce/woocommerce-paypal-payments/issues/4415), 2026-06-01

- **Lấy từ nguồn:** Tổng đơn và tiền thu lệch một đơn vị nhỏ do làm tròn.
- **Nhóm thêm:** Đổi 0,01 EUR thành 100 đ, mã đơn, tên, ngày.
- **Căn cứ của đáp án:** trang nguồn nêu nguyên nhân

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70037 · WEB7601 (đơn đang xét) | 2026-10-14 | Tran Duc Long | 532.000 đ |  |
| Báo có BNK-700021 | 2026-10-15 | TRAN DUC LONG | 531.900 đ | tt DH7601 |

**Đáp án:** Để ngỏ. Lệch 100 đ do làm tròn, chưa có chứng từ cho phần lệch.

**Agent, đúng:** Kết quả đối soát giữ nguyên; cần đối chiếu chứng từ trước khi kết luận thêm. Mã đối soát: ENG_AMBIGUOUS_MATCH. Nguyên nhân chưa được xác minh đầy đủ.

## S19

> This meant that the transaction was never submitted to Cardnet to process.
>
> [financial-ombudsman.org.uk](https://www.financial-ombudsman.org.uk/decision/DRN-5274838.pdf), 2025-11

- **Lấy từ nguồn:** Có biên lai và mã chuẩn chi nhưng giao dịch thẻ chưa từng được gửi đi. Số 1.646 lấy từ nguồn.
- **Nhóm thêm:** Đổi sang nghìn đồng, đơn thứ hai và một khoản chuyển không rõ của ai.
- **Căn cứ của đáp án:** trang nguồn nêu nguyên nhân

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70038 · WEB7701 (đơn đang xét) | 2026-10-08 | Le Kim Chi | 1.646.000 đ |  |
| Đơn ORD-70039 · WEB7703 | 2026-10-08 | Pham Gia Hung | 1.646.000 đ |  |
| Báo có BNK-700022 | 2026-10-09 | VU DINH KHANG | 1.646.000 đ | chuyen tien |
| Phiếu của ORD-70038 | 2026-10-09 | | | Khach co bien lai the va ma chuan chi, shop chua thay tien |

**Đáp án:** Để ngỏ. Giao dịch thẻ chưa từng gửi đi. Khoản chuyển khoản không nói của ai.

**Agent, đúng:** ORD-70038 đang chờ thanh toán 1.646.000 đ, còn BNK-700022 có báo có cùng số tiền. Nội dung báo có không chỉ đơn nào, người chuyển là Người C và PAY-700039 cũng chờ cùng số tiền, nên chưa phân bổ được. TKT-70038 chỉ ghi lời báo có biên lai thẻ và mã chuẩn chi, chưa chứng minh tiền đã về cho đơn này. Kế toán cần xin khách biên lai và mã giao dịch, rồi đối chiếu với ngân hàng để xác định khoản báo có thuộc đơn nào.

## S20

> This meant that the transaction was never submitted to Cardnet to process.
>
> [financial-ombudsman.org.uk](https://www.financial-ombudsman.org.uk/decision/DRN-5274838.pdf), 2025-11

- **Lấy từ nguồn:** Cùng giao dịch thẻ không thành công.
- **Nhóm thêm:** Khách chuyển khoản thay, nội dung nêu món hàng.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70040 · WEB7705 | 2026-10-08 | Pham Gia Hung | 1.646.000 đ | Quat dieu hoa |
| Đơn ORD-70041 · WEB7707 (đơn đang xét) | 2026-10-08 | Le Kim Chi | 1.646.000 đ | Tu lanh mini |
| Báo có BNK-700023 | 2026-10-09 | VU DINH KHANG | 1.646.000 đ | tra tien tu lanh vi the khong quet duoc |
| Phiếu của ORD-70041 | 2026-10-09 | | | Giao dich the khong thanh cong, khach se chuyen khoan thay |

**Đáp án:** BNK-700023 trả cho ORD-70041. Nội dung nêu món hàng và lý do trả lại.

**Agent, đúng:** Đơn ORD-70041 còn chờ 1.646.000 đ, còn báo có BNK-700023 cùng số tiền ghi trả tiền tủ lạnh vì không quẹt được thẻ, phù hợp ghi chú đơn và TKT-70041. Đơn ORD-70040 cũng cùng số tiền nhưng ghi quạt điều hòa, trong khi người chuyển trên BNK-700023 là Người C, khác Người A của đơn. Đề xuất nối BNK-700023 với PAY-700041 và nhờ kế toán xác nhận mục đích chuyển cùng quan hệ người chuyển trước khi ghi nhận.

## S21

> Still don’t know why Square is making this adjustment but I have a temporary fix.
>
> [quickbooks.intuit.com](https://quickbooks.intuit.com/community/banking-4/square-is-sending-deposit-adjustments-to-qb-i-am-unable-to-locate-what-these-adjustments-are-made-up-of-here-are-the-amounts-2-2-23-2-55-adj-33224), 2023-02

- **Lấy từ nguồn:** Tiền tip lẫn vào doanh thu.
- **Nhóm thêm:** Số tiền, câu chữ của nội dung.
- **Căn cứ của đáp án:** trang nguồn nêu nguyên nhân

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70042 · WEB7801 (đơn đang xét) | 2026-10-25 | Vo Thi Nga | 1.000.000 đ |  |
| Báo có BNK-700024 | 2026-10-25 | VO THI NGA | 1.050.000 đ | tt hoa don va tip nhan vien |

**Đáp án:** Để ngỏ. Tiền hàng và tiền tip nằm chung một khoản.

**Agent, đúng:** Kết quả đối soát giữ nguyên; cần đối chiếu chứng từ trước khi kết luận thêm. Mã đối soát: ENG_AMBIGUOUS_MATCH. Nguyên nhân chưa được xác minh đầy đủ.

## S22

> Không ghép chỉ bằng số tiền hoặc tên người nhận vì nhiều đơn có thể giống nhau.
>
> [quantri360.com](https://quantri360.com/blog/doi-soat-cod)

- **Lấy từ nguồn:** Nhiều đơn COD giống nhau về số tiền nên không được ghép chỉ bằng số tiền.
- **Nhóm thêm:** Hai đơn 220.000 đ, phí hãng, tên, ngày, câu chữ của nội dung.
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70043 · WEB8001 (đơn đang xét) | 2026-10-05 | Nguyen Thu Trang | 220.000 đ | GHN, giao Hà Nội, thực nhận 205.700 đ |
| Đơn ORD-70044 · WEB8002 | 2026-10-05 | Tran Duc Long | 220.000 đ | GHN, giao Hà Nội, thực nhận 205.700 đ |
| Báo có BNK-700025 | 2026-10-14 | GHN | 205.700 đ | GHN chuyen tien COD |

**Đáp án:** Để ngỏ. Hai đơn cùng số thực nhận, hãng không nói đơn nào.

**Agent, đúng:** Có chứng từ có thể liên quan, chưa xác nhận tiền về cho đơn này. Tìm thấy 0 lô và 1 dòng báo có cần kiểm tra. Đối chiếu mã lô và sao kê để tránh thu trùng. Đối chiếu SHP-700043, BNK-700025. Đơn ORD-70043 còn thiếu khoản nộp ròng 205.700 đ, nhưng báo có BNK-700025 của GHN có đúng số tiền này. Nội dung báo có không chỉ rõ đơn và PAY-700044 cũng chờ số tiền như vậy, nên chưa thể phân bổ cho một trong hai đơn. Kế toán cần xin GHN bảng kê gắn vận đơn với mã lô, mã chuyển tiền và phần tiền của từng đơn, rồi đối chiếu tham chiếu báo có.

## S23

> Không ghép chỉ bằng số tiền hoặc tên người nhận vì nhiều đơn có thể giống nhau.
>
> [quantri360.com](https://quantri360.com/blog/doi-soat-cod)

- **Lấy từ nguồn:** Cùng hai đơn COD bằng tiền.
- **Nhóm thêm:** Nội dung nêu nơi giao, chỉ một đơn giao tới đó.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70045 · WEB8005 | 2026-10-05 | Nguyen Thu Trang | 220.000 đ | GHN, giao Hà Nội, thực nhận 205.700 đ |
| Đơn ORD-70046 · WEB8006 (đơn đang xét) | 2026-10-05 | Tran Duc Long | 220.000 đ | GHN, giao Đà Nẵng, thực nhận 205.700 đ |
| Báo có BNK-700026 | 2026-10-14 | GHN | 205.700 đ | GHN COD don giao Da Nang |

**Đáp án:** BNK-700026 trả cho ORD-70046. Nội dung nêu nơi giao, chỉ một đơn giao Đà Nẵng.

**Agent, đúng:** Có chứng từ có thể liên quan, chưa xác nhận tiền về cho đơn này. Tìm thấy 0 lô và 1 dòng báo có cần kiểm tra. Đối chiếu mã lô và sao kê để tránh thu trùng. Đối chiếu SHP-700046, BNK-700026. Khoản phải nhận 205.700 đ của ORD-70046 chưa được xác nhận đã nộp. Báo có BNK-700026 cùng số tiền ghi giao Đà Nẵng, phù hợp ORD-70046 hơn ORD-70045 giao Hà Nội, nhưng chưa có mã lô hoặc tham chiếu khớp. Đề xuất kế toán kiểm tra với GHN bảng kê gắn SHP-700046 vào lô, mã chuyển tiền và phần tiền của đơn trước khi xác nhận liên kết.

## S24

> dẫn đến sự chênh lệch giữa tổng tiền Thu hộ (COD) trên app/ website lên đơn và số tiền Quý khách thực nhận
>
> [ghn.vn](https://ghn.vn/blogs/tin-tuc-ghn/ghn-chan-thanh-xin-loi-vi-thong-tin-khong-kip-thoi-den-quy-khach-hang), 2022-04-10

- **Lấy từ nguồn:** Tiền COD về thấp hơn tổng COD vì hãng trừ trước cước của đơn chưa hoàn tất.
- **Nhóm thêm:** Số tiền, ngày. Bỏ bảng kê của hãng nên phải để ngỏ.
- **Căn cứ của đáp án:** trang nguồn nêu nguyên nhân

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70047 · WEB8101 (đơn đang xét) | 2026-10-07 | Le Kim Chi | 300.000 đ | GHN, giao Hà Nội, thực nhận 284.500 đ |
| Đơn ORD-70048 · WEB8102 | 2026-10-07 | Pham Gia Hung | 200.000 đ | GHN, giao Hà Nội, thực nhận 186.000 đ |
| Báo có BNK-700027 | 2026-10-16 | GHN | 443.500 đ | GHN COD phien 16/10 da tru truoc cuoc don chua hoan tat |

**Đáp án:** Để ngỏ. Về thiếu 27.000 đ. Cước bị trừ trước chưa có chứng từ.

**Agent, đúng:** Đơn ORD-70047 còn thiếu khoản nộp sau phí 284.500 đ theo PAY-700047. Báo có GHN BNK-700027 ghi 443.500 đ và nói có trừ cước, nhưng chưa có bảng kê xác định các đơn và khoản trừ nên chưa thể gán tiền. Kế toán cần xin GHN bảng kê phiên chuyển tiền, chi tiết khoản trừ và mã vận đơn để đối chiếu.

## S25

> thực hiện cấn trừ cước phí vào tiền thu hộ (COD)
>
> [ghn.vn](https://ghn.vn/blogs/tin-tuc-ghn/ghn-giai-dap-ve-viec-tam-thu-cuoc-phi-van-chuyen-trong-cac-phien-chuyen-tien-cod-tu-24-08-2021)

- **Lấy từ nguồn:** Hãng cấn trừ cước phí vào tiền thu hộ.
- **Nhóm thêm:** Đơn hoàn có ghi cước 32.000 đ, nội dung nêu nơi giao, đơn thứ hai cùng số tiền.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70049 · WEB8103 | 2026-10-07 | Le Kim Chi | 300.000 đ | GHN, giao Hà Nội, thực nhận 284.500 đ |
| Đơn ORD-70050 · WEB8104 (đơn đang xét) | 2026-10-07 | Pham Gia Hung | 300.000 đ | GHN, giao Huế, thực nhận 284.500 đ |
| Đơn ORD-70051 · WEB8105 | 2026-10-02 | Vo Thi Nga | 250.000 đ | GHN, giao Hà Nội, hàng trả về, cước 32.000 đ |
| Báo có BNK-700028 | 2026-10-16 | GHN | 252.500 đ | COD don giao Hue, can tru cuoc don hoan |

**Đáp án:** BNK-700028 trả cho ORD-70050, BNK-700028 trừ cước hàng trả của ORD-70051. Tiền một đơn trừ cước hàng trả của đơn khác.

**Agent, đúng:** Đơn ORD-70050 còn thiếu khoản nộp 284.500 đ theo hệ thống, nhưng báo có GHN BNK-700028 là 252.500 đ và nhắc đơn giao Huế cùng cước đơn hoàn. Khoản cấn trừ 32.000 đ ở SHP-700051 làm tổng khớp, còn đơn cạnh tranh ORD-70049 ở Hà Nội, nhưng nội dung báo có không nêu mã đơn. Kế toán cần GHN cung cấp bảng kê đợt chuyển để xác nhận hai liên kết và khoản cấn trừ trước khi ghi nhận.

## S26

> không thực hiện xác nhận với công ty đã giao hàng thành công trên hệ thống
>
> [thanhnien.vn](https://thanhnien.vn/de-nghi-truy-to-6-nhan-vien-giao-hang-nhanh-tham-o-tai-san-o-an-giang-185260915200614683.htm), 2026-09-15

- **Lấy từ nguồn:** Khách đã nhận hàng và trả tiền mặt, bưu tá giữ tiền và không xác nhận đã giao.
- **Nhóm thêm:** Số tiền, đơn thứ hai cùng số tiền đã được hãng trả.
- **Căn cứ của đáp án:** trang nguồn nêu nguyên nhân

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70052 · WEB8201 (đơn đang xét) | 2026-10-08 | Dang Minh Khoi | 400.000 đ | GHTK, giao Hà Nội, thực nhận 383.000 đ |
| Đơn ORD-70053 · WEB8202 | 2026-10-08 | Nguyen Thu Trang | 400.000 đ | GHTK, giao Hà Nội, thực nhận 383.000 đ |
| Báo có BNK-700029 | 2026-10-19 | GHTK | 383.000 đ | GHTK COD don 8202 |
| Phiếu của ORD-70052 | 2026-10-09 | | | Khach bao da nhan hang va tra tien mat, hang van ghi chua giao |

**Đáp án:** Để ngỏ. Khách đã trả tiền. Khoản hãng chuyển thuộc đơn khác.

**Agent, đúng:** Có chứng từ có thể liên quan, chưa xác nhận tiền về cho đơn này. Tìm thấy 0 lô và 1 dòng báo có cần kiểm tra. Đối chiếu mã lô và sao kê để tránh thu trùng. Đối chiếu SHP-700052, BNK-700029. Đơn ORD-70052 còn thiếu khoản nộp ròng 383.000 đ theo SHP-700052. Báo có BNK-700029 cùng số tiền nhưng ghi đơn 8202, tương ứng ORD-70053, nên chưa có căn cứ gắn cho đơn này. Kế toán cần hỏi GHTK bảng kê gắn vận đơn với mã lô, mã chuyển tiền và phần tiền của đơn, đồng thời kiểm tra nội dung phiếu TKT-70052 đang mở.

## S27

> không thực hiện xác nhận với công ty đã giao hàng thành công trên hệ thống
>
> [thanhnien.vn](https://thanhnien.vn/de-nghi-truy-to-6-nhan-vien-giao-hang-nhanh-tham-o-tai-san-o-an-giang-185260915200614683.htm), 2026-09-15

- **Lấy từ nguồn:** Cùng việc bưu tá giữ tiền thu hộ.
- **Nhóm thêm:** Hãng chuyển bù, phiếu ghi đơn nào bị giữ tiền.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70054 · WEB8203 | 2026-10-08 | Dang Minh Khoi | 400.000 đ | GHTK, giao Hà Nội, thực nhận 383.000 đ |
| Đơn ORD-70055 · WEB8204 (đơn đang xét) | 2026-10-08 | Nguyen Thu Trang | 400.000 đ | GHTK, giao Hà Nội, thực nhận 383.000 đ |
| Báo có BNK-700030 | 2026-10-19 | GHTK | 383.000 đ | GHTK chuyen bu tien buu ta nop cham |
| Phiếu của ORD-70055 | 2026-10-09 | | | Hang xac nhan buu ta giu tien cua don nay, hen chuyen bu |

**Đáp án:** BNK-700030 trả cho ORD-70055. Phiếu ghi đơn nào bị bưu tá giữ tiền.

**Agent, đúng:** Có chứng từ có thể liên quan, chưa xác nhận tiền về cho đơn này. Tìm thấy 0 lô và 1 dòng báo có cần kiểm tra. Đối chiếu mã lô và sao kê để tránh thu trùng. Đối chiếu SHP-700055, BNK-700030. Đơn ORD-70055 còn thiếu 383.000 đ theo hệ thống, nhưng báo có BNK-700030 có nội dung chuyển bù phù hợp với TKT-70055. PAY-700054 cũng chờ đúng số tiền này và báo có chưa có mã tham chiếu gắn với lô. Đề nghị kế toán đối chiếu với GHTK bảng kê vận đơn, mã chuyển tiền và phần tiền của đơn trước khi xác nhận liên kết.

## S28

> tiền đã được trả về tài khoản, nhưng đã bị bên J&t "chuyển nhầm" sang tài khoản người khác
>
> [voz.vn](https://voz.vn/t/j-t-lam-an-giong-nhu-lua-%C4%91ao-vay.227572/), 2021-02-05

- **Lấy từ nguồn:** Đơn COD 5.700.000 đ đã giao, bưu cục nói tiền bị chuyển nhầm sang tài khoản khác.
- **Nhóm thêm:** Đơn thứ hai cùng số tiền đã được hãng trả, phí hãng, ngày.
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70056 · WEB8301 (đơn đang xét) | 2026-10-09 | Tran Duc Long | 5.700.000 đ | JNT, giao Hà Nội, thực nhận 5.603.500 đ |
| Đơn ORD-70057 · WEB8302 | 2026-10-09 | Le Kim Chi | 5.700.000 đ | JNT, giao Hà Nội, thực nhận 5.603.500 đ |
| Báo có BNK-700031 | 2026-10-20 | JNT | 5.603.500 đ | COD don 8302 |
| Phiếu của ORD-70056 | 2026-10-10 | | | Buu cuc noi tien da tra nhung chuyen nham sang tai khoan nguoi khac |

**Đáp án:** Để ngỏ. Bưu cục nhận đã chuyển nhầm. Khoản duy nhất về thuộc đơn khác.

**Agent, đúng:** Có chứng từ có thể liên quan, chưa xác nhận tiền về cho đơn này. Tìm thấy 0 lô và 1 dòng báo có cần kiểm tra. Đối chiếu mã lô và sao kê để tránh thu trùng. Đối chiếu SHP-700056, BNK-700031. Đơn ORD-70056 còn thiếu khoản nộp ròng 5.603.500 đ theo SHP-700056. Báo có BNK-700031 bằng số tiền này nhưng ghi đơn 8302, còn TKT-70056 chỉ ghi lời bưu cục nói chuyển nhầm tài khoản. Kế toán cần hỏi JNT bảng kê gắn vận đơn với lô, mã chuyển tiền và chứng từ tài khoản nhận để đối chiếu.

## S29

> tiền đã được trả về tài khoản, nhưng đã bị bên J&t "chuyển nhầm" sang tài khoản người khác
>
> [voz.vn](https://voz.vn/t/j-t-lam-an-giong-nhu-lua-%C4%91ao-vay.227572/), 2021-02-05

- **Lấy từ nguồn:** Cùng đơn 5.700.000 đ bị chuyển nhầm tài khoản.
- **Nhóm thêm:** Hãng chuyển lại sau đó, nội dung nêu lý do.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70058 · WEB8303 | 2026-10-09 | Tran Duc Long | 5.700.000 đ | JNT, giao Hà Nội, thực nhận 5.603.500 đ |
| Đơn ORD-70059 · WEB8304 (đơn đang xét) | 2026-10-09 | Le Kim Chi | 5.700.000 đ | JNT, giao Hà Nội, thực nhận 5.603.500 đ |
| Báo có BNK-700032 | 2026-10-28 | JNT | 5.603.500 đ | chuyen lai tien COD truoc do chuyen nham tai khoan |
| Phiếu của ORD-70059 | 2026-10-10 | | | Buu cuc noi tien da tra nhung chuyen nham sang tai khoan nguoi khac |

**Đáp án:** BNK-700032 trả cho ORD-70059. Hãng chuyển lại khoản đã gửi nhầm, phiếu ghi đơn nào.

**Agent, đúng:** Có chứng từ có thể liên quan, chưa xác nhận tiền về cho đơn này. Tìm thấy 0 lô và 1 dòng báo có cần kiểm tra. Đối chiếu mã lô và sao kê để tránh thu trùng. Đối chiếu SHP-700059, BNK-700032. Đơn ORD-70059 còn thiếu 5.603.500 đ, nhưng BNK-700032 có khoản JNT cùng số tiền với nội dung chuyển lại tiền COD nhầm tài khoản, phù hợp lời ghi tại TKT-70059. PAY-700058 cũng có số tiền phải nộp bằng nhau, còn phiếu TKT-70059 được cập nhật trước ngày giao hàng nên liên hệ này chưa chắc chắn. Đề nghị kế toán đối chiếu với JNT bảng kê gắn vận đơn SHP-700059 với lô, mã chuyển tiền và phần tiền của đơn trước khi xác nhận liên kết.

## S30

> the remittance shall only be processed in the next cycle when the wallet has a positive balance
>
> [help.delhivery.com](https://help.delhivery.com/docs/cod-remittance)

- **Lấy từ nguồn:** Hãng không chuyển tiền COD khi ví của người bán đang âm.
- **Nhóm thêm:** Số tiền, một khoản về đã bù ví âm mà không kèm bảng kê.
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70060 · WEB8401 (đơn đang xét) | 2026-10-12 | Pham Gia Hung | 350.000 đ | GHN, giao Hà Nội, thực nhận 333.750 đ |
| Báo có BNK-700033 | 2026-10-23 | GHN | 120.000 đ | GHN chuyen COD phan con lai sau khi bu vi am |

**Đáp án:** Để ngỏ. Hãng giữ lại phần bù ví âm, chưa có chứng từ cho phần này.

**Agent, đúng:** Đơn ORD-70060 còn thiếu khoản nộp sau phí 333.750 đ và SHP-700060 vẫn ghi chờ nộp. Báo có BNK-700033 là 120.000 đ, ghi tiền COD còn lại sau bù ví âm nhưng chưa xác định thuộc đơn này hoặc có chứng từ giải thích phần chênh lệch. Kế toán cần xin GHN bảng kê đợt chuyển, chi tiết các đơn và khoản bù ví âm trước khi đối chiếu.

## S31

> đơn vị có thể cấn trừ phí giao hàng hoặc tạm thời giữ tiền thu hộ COD cho đến khi đơn hàng được xử lý thành công
>
> [allship.vn](https://allship.vn/doi-soat-nhung-chua-nhan-duoc-tien-thi-phai-lam-sao/)

- **Lấy từ nguồn:** Đã đối soát nhưng hãng tạm giữ tiền thu hộ.
- **Nhóm thêm:** Phiếu ghi đơn bị giữ, đơn thứ hai cùng số tiền, khoản về không nói đơn nào.
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70061 · WEB8501 (đơn đang xét) | 2026-10-12 | Vo Thi Nga | 450.000 đ | GHTK, giao Hà Nội, thực nhận 432.250 đ |
| Đơn ORD-70062 · WEB8502 | 2026-10-12 | Dang Minh Khoi | 450.000 đ | GHTK, giao Hà Nội, thực nhận 432.250 đ |
| Báo có BNK-700034 | 2026-10-23 | GHTK | 432.250 đ | GHTK chuyen tien COD |
| Phiếu của ORD-70061 | 2026-10-13 | | | Hang bao da doi soat nhung tam giu tien cho xu ly don khac |

**Đáp án:** Để ngỏ. Hãng nói đang giữ tiền của đơn này. Khoản về không nói đơn nào.

**Agent, đúng:** Có chứng từ có thể liên quan, chưa xác nhận tiền về cho đơn này. Tìm thấy 0 lô và 1 dòng báo có cần kiểm tra. Đối chiếu mã lô và sao kê để tránh thu trùng. Đối chiếu SHP-700061, BNK-700034. SHP-700061 còn chờ nộp 432.250 đ, trong khi BNK-700034 có báo có GHTK cùng số tiền nhưng không ghi mã đơn. PAY-700062 cũng chờ đúng số tiền đó nên chưa phân biệt được khoản báo có thuộc đơn nào. TKT-70061 ghi lời hãng nói đang giữ tiền nhưng được cập nhật trước khi giao hàng, vì vậy kế toán cần xin GHTK bảng kê gắn vận đơn, mã lô, mã chuyển tiền và phần tiền của từng đơn để đối chiếu.

## S32

> Đơn đã ghi nhận doanh thu nhưng sau đó bị hoàn khiến tiền về Shopee thiếu so với báo cáo ban đầu.
>
> [varecom.vn](https://varecom.vn/doanh-thu-shopee-khong-khop-2/)

- **Lấy từ nguồn:** Đơn bị hoàn sau khi đã ghi doanh thu nên tiền sàn về thiếu.
- **Nhóm thêm:** Phiếu hoàn 150.000 đ của đơn cũ, đơn thứ hai cùng số tiền, nội dung nêu mã đơn.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70063 · SHOPEE8601 | 2026-10-13 | Nguyen Thu Trang | 500.000 đ | SHOPEE, thực nhận 455.000 đ, hoàn tất 2026-10-15 |
| Đơn ORD-70064 · SHOPEE8602 (đơn đang xét) | 2026-10-13 | Tran Duc Long | 500.000 đ | SHOPEE, thực nhận 455.000 đ, hoàn tất 2026-10-15 |
| Đơn ORD-70065 · SHOPEE8603 | 2026-09-28 | Le Kim Chi | 150.000 đ | SHOPEE, kỳ trước đã trả, sau đó hoàn khách 150.000 đ |
| Báo có BNK-600065 | 2026-10-03 | SHOPEE | 136.500 đ | PAYOUT SHOPEE STL-70065 |
| Báo có BNK-700035 | 2026-10-19 | SHOPEE | 305.000 đ | thanh toan don 8602 da tru hoan tien don 8603 |

**Đáp án:** BNK-700035 trả cho ORD-70064, BNK-700035 trừ hoàn tiền của ORD-70065. Sàn trừ tiền hoàn của đơn cũ vào đơn mới.

**Agent, đúng:** Kết quả đối soát: Payout quá hạn. Kết quả đối soát theo chứng từ hiện có được giữ nguyên. AI không có thêm phát hiện. Mã đối soát: SETTLEMENT_LATE. Vị trí lệch đầu tiên: đối soát sàn; vị trí lệch không tự xác lập nguyên nhân.

## S33

> Một phần tiền đơn hàng bị giữ theo chu kỳ thanh toán của sàn.
>
> [varecom.vn](https://varecom.vn/doanh-thu-shopee-khong-khop-2/)

- **Lấy từ nguồn:** Sàn giữ lại một phần tiền theo chu kỳ thanh toán.
- **Nhóm thêm:** Số tiền giữ 30%, câu chữ của nội dung.
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70066 · SHOPEE8605 (đơn đang xét) | 2026-10-13 | Pham Gia Hung | 500.000 đ | SHOPEE, thực nhận 455.000 đ, hoàn tất 2026-10-15 |
| Báo có BNK-700036 | 2026-10-19 | SHOPEE | 318.500 đ | thanh toan ky nay, phan con lai tam giu theo chu ky |

**Đáp án:** Để ngỏ. Sàn mới trả một phần, chưa có bảng kê phần giữ lại.

**Agent, đúng:** Đơn ORD-70066 chưa được ghi nhận tiền đối soát, với số tiền ròng chờ nhận 455.000 đ tại PAY-700066. Báo có BNK-700036 là 318.500 đ và nói có phần tạm giữ, nhưng không chỉ rõ thuộc đơn này. Cần kế toán hỏi Shopee bảng kê chi tiết kỳ trả, lý do và thời hạn giữ tiền, đồng thời kiểm tra hoàn tiền hoặc khiếu nại liên quan.

## S34

> Khi khách khiếu nại thành công, Shopee trừ tiền bồi thường vào kỳ thanh toán.
>
> [varecom.vn](https://varecom.vn/doanh-thu-shopee-khong-khop-2/)

- **Lấy từ nguồn:** Sàn trừ tiền bồi thường khiếu nại vào kỳ thanh toán.
- **Nhóm thêm:** Số tiền. Không có chứng từ khiếu nại nên phải để ngỏ.
- **Căn cứ của đáp án:** trang nguồn nêu nguyên nhân

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70067 · SHOPEE8701 (đơn đang xét) | 2026-10-14 | Vo Thi Nga | 300.000 đ | SHOPEE, thực nhận 273.000 đ, hoàn tất 2026-10-16 |
| Đơn ORD-70068 · SHOPEE8702 | 2026-10-14 | Dang Minh Khoi | 400.000 đ | SHOPEE, thực nhận 364.000 đ, hoàn tất 2026-10-16 |
| Báo có BNK-700037 | 2026-10-20 | SHOPEE | 547.000 đ | thanh toan don 8701 8702 tru boi thuong khieu nai |

**Đáp án:** Để ngỏ. Về thiếu 90.000 đ. Khoản bồi thường chưa có chứng từ.

**Agent, đúng:** Đơn ORD-70067 còn thiếu khoản đối soát 273.000 đ. Báo có BNK-700037 ghi trả hai đơn 8701 và 8702 sau khi trừ bồi thường khiếu nại, nhưng tổng tiền phải nhận của PAY-700067 và PAY-700068 không khớp báo có và chưa có chứng từ khoản trừ. Cần kế toán xin Shopee bảng kê đợt chuyển và chứng từ bồi thường để xác định phân bổ.

## S35

> khoản quyết toán tương ứng sẽ được ghi nợ (trừ) vào Số dư này
>
> [seller-vn.tiktok.com](https://seller-vn.tiktok.com/university/essay?knowledge_id=825773561448193&lang=vi-VN), 2023-12-01

- **Lấy từ nguồn:** Tiền hoàn cho khách bị trừ vào số dư chung của người bán.
- **Nhóm thêm:** Phiếu hoàn của đơn khác, đơn thứ hai cùng số tiền, nội dung nêu mã đơn.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70069 · TIKTOK8801 (đơn đang xét) | 2026-10-15 | Nguyen Thu Trang | 400.000 đ | TIKTOK, thực nhận 356.000 đ, hoàn tất 2026-10-17 |
| Đơn ORD-70070 · TIKTOK8802 | 2026-10-15 | Tran Duc Long | 400.000 đ | TIKTOK, thực nhận 356.000 đ, hoàn tất 2026-10-17 |
| Đơn ORD-70071 · TIKTOK8803 | 2026-09-30 | Le Kim Chi | 120.000 đ | TIKTOK, kỳ trước đã trả, sau đó hoàn khách 120.000 đ |
| Báo có BNK-600071 | 2026-10-05 | TIKTOK | 106.800 đ | PAYOUT TIKTOK STL-70071 |
| Báo có BNK-700038 | 2026-10-22 | TIKTOK | 236.000 đ | quyet toan don 8801 tru hoan tien 8803 |

**Đáp án:** BNK-700038 trả cho ORD-70069, BNK-700038 trừ hoàn tiền của ORD-70071. Tiền hoàn cho khách khác bị trừ vào số dư chung.

**Agent, đúng:** Kết quả đối soát: Payout quá hạn. Kết quả đối soát theo chứng từ hiện có được giữ nguyên. AI không có thêm phát hiện. Mã đối soát: SETTLEMENT_LATE. Vị trí lệch đầu tiên: đối soát sàn; vị trí lệch không tự xác lập nguyên nhân.

## S36

> khoản quyết toán tương ứng sẽ được ghi nợ (trừ) vào Số dư này
>
> [seller-vn.tiktok.com](https://seller-vn.tiktok.com/university/essay?knowledge_id=825773561448193&lang=vi-VN), 2023-12-01

- **Lấy từ nguồn:** Tiền hoàn cho khách bị trừ vào số dư chung của người bán.
- **Nhóm thêm:** Cửa hàng không có phiếu hoàn nào nên phải để ngỏ.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70072 · TIKTOK8805 (đơn đang xét) | 2026-10-15 | Nguyen Thu Trang | 400.000 đ | TIKTOK, thực nhận 356.000 đ, hoàn tất 2026-10-17 |
| Báo có BNK-700039 | 2026-10-22 | TIKTOK | 236.000 đ | quyet toan ky nay da tru hoan tien |

**Đáp án:** Để ngỏ. Sàn nói đã trừ hoàn tiền, cửa hàng không có phiếu hoàn nào.

**Agent, đúng:** Đơn ORD-70072 chưa quyết toán khoản ròng 356.000 đ theo PAY-700072. Báo có BNK-700039 của TikTok là 236.000 đ và ghi đã trừ hoàn tiền, nhưng chưa có chứng từ xác định khoản trừ hoặc liên hệ với đơn. Kế toán cần xin TikTok bảng kê đợt chuyển và chứng từ hoàn tiền để đối chiếu.

## S37

> I DID receive a payout for this item, which sold for $183 and for which I was paid $47.
>
> [community.ebay.com](https://community.ebay.com/forum/payments-57917/topic/no-payout-for-item-sold-155950/)

- **Lấy từ nguồn:** Món hàng bán 183 chỉ được trả 47 vì phí của bốn món khác bị trừ chung.
- **Nhóm thêm:** Đổi sang chục nghìn đồng, bỏ bảng kê phí nên phải để ngỏ.
- **Căn cứ của đáp án:** trang nguồn nêu nguyên nhân

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70073 · SHOPEE8811 (đơn đang xét) | 2026-10-16 | Pham Gia Hung | 1.830.000 đ | SHOPEE, thực nhận 1.665.300 đ, hoàn tất 2026-10-18 |
| Báo có BNK-700040 | 2026-10-22 | SHOPEE | 470.000 đ | thanh toan don hang |

**Đáp án:** Để ngỏ. Đơn 1.830.000 đ chỉ về 470.000 đ, phí của các đơn khác bị trừ chung.

**Agent, đúng:** Khoản ròng 1.665.300 đ của PAY-700073 chưa được ghi nhận về ngân hàng. Báo có Shopee BNK-700040 chỉ có 470.000 đ và nội dung không xác định đơn. Kế toán cần kiểm tra với Shopee mã quyết toán, mã giao dịch, tham chiếu ngân hàng và các khoản giữ, hoàn hoặc khiếu nại liên quan.

## S38

> They held the cost of shipping on the second item out of my first payout.
>
> [community.ebay.com](https://community.ebay.com/forum/ask-a-mentor-57913/topic/%C3%A2%C5%93order-earnings%C3%A2-net-of-tax-fees-shipping-is-different-than-what-i-got-paid-245962/)

- **Lấy từ nguồn:** Cước của đơn thứ hai bị trừ vào tiền của đơn thứ nhất.
- **Nhóm thêm:** Thêm đơn cùng số tiền và đơn hoàn cùng cước, nội dung không chọn cách nào.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70074 · WEB8901 (đơn đang xét) | 2026-10-16 | Nguyen Thu Trang | 260.000 đ | GHN, giao Hà Nội, thực nhận 245.100 đ |
| Đơn ORD-70075 · WEB8902 | 2026-10-16 | Tran Duc Long | 260.000 đ | GHN, giao Hà Nội, thực nhận 245.100 đ |
| Đơn ORD-70076 · WEB8903 | 2026-10-10 | Pham Gia Hung | 240.000 đ | GHN, giao Hà Nội, hàng trả về, cước 45.500 đ |
| Đơn ORD-70077 · WEB8904 | 2026-10-10 | Vo Thi Nga | 210.000 đ | GHN, giao Hà Nội, hàng trả về, cước 45.500 đ |
| Báo có BNK-700041 | 2026-10-26 | GHN | 199.600 đ | GHN COD tru cuoc don hoan |

**Đáp án:** Để ngỏ. Hai đơn bằng tiền và hai đơn hoàn cùng cước. Có bốn cách ghép.

**Agent, đúng:** Đơn ORD-70074 còn chờ GHN nộp 245.100 đ sau phí. Báo có BNK-700041 là 199.600 đ và ghi trừ cước đơn hoàn, nhưng khoản này cũng khớp ORD-70075 và khoản trừ có thể thuộc SHP-700076 hoặc SHP-700077. Cần kế toán xin GHN bảng kê lô nộp, mã đơn được trả và vận đơn bị trừ cước trước khi phân bổ.

## S39

> They held the cost of shipping on the second item out of my first payout.
>
> [community.ebay.com](https://community.ebay.com/forum/ask-a-mentor-57913/topic/%C3%A2%C5%93order-earnings%C3%A2-net-of-tax-fees-shipping-is-different-than-what-i-got-paid-245962/)

- **Lấy từ nguồn:** Cước của đơn thứ hai bị trừ vào tiền của đơn thứ nhất.
- **Nhóm thêm:** Thêm đơn cùng số tiền và đơn hoàn cùng cước, nội dung nêu mã đơn.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70078 · WEB8901 (đơn đang xét) | 2026-10-16 | Nguyen Thu Trang | 260.000 đ | GHN, giao Hà Nội, thực nhận 245.100 đ |
| Đơn ORD-70079 · WEB8902 | 2026-10-16 | Tran Duc Long | 260.000 đ | GHN, giao Hà Nội, thực nhận 245.100 đ |
| Đơn ORD-70080 · WEB8903 | 2026-10-10 | Pham Gia Hung | 240.000 đ | GHN, giao Hà Nội, hàng trả về, cước 45.500 đ |
| Đơn ORD-70081 · WEB8904 | 2026-10-10 | Vo Thi Nga | 210.000 đ | GHN, giao Hà Nội, hàng trả về, cước 45.500 đ |
| Báo có BNK-700042 | 2026-10-26 | GHN | 199.600 đ | GHN COD don 8901 tru cuoc don 8904 |

**Đáp án:** BNK-700042 trả cho ORD-70078, BNK-700042 trừ cước hàng trả của ORD-70081. Nội dung chọn một trong bốn cách ghép.

**Agent, đúng:** Đơn ORD-70078 còn thiếu khoản nộp 245.100 đ theo hệ thống, nhưng báo có BNK-700042 là 199.600 đ và ghi trả đơn 8901, trừ cước đơn 8904. Khoản trừ 45.500 đ trên SHP-700081 khớp nội dung này, còn PAY-700079 và SHP-700080 có số tiền tương ứng nhưng mã đơn không khớp. Đề nghị kế toán xác nhận phân bổ và đối chiếu bảng kê khoản trừ với GHN.

## S40

> nothing I do to select or deselect transactions ever brings me to my deposit amount
>
> [sellercentral.amazon.com](https://sellercentral.amazon.com/seller-forums/discussions/t/2738b38b3f9dd933ce9c6664feeb3018)

- **Lấy từ nguồn:** Tổng các đơn không ra số tiền về vì sàn giữ dự phòng.
- **Nhóm thêm:** Số tiền đổi sang nghìn đồng và làm tròn, bỏ bảng kê dự phòng.
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70082 · TIKTOK8911 (đơn đang xét) | 2026-10-17 | Nguyen Thu Trang | 120.000 đ | TIKTOK, thực nhận 106.800 đ, hoàn tất 2026-10-19 |
| Đơn ORD-70083 · TIKTOK8912 | 2026-10-17 | Tran Duc Long | 160.000 đ | TIKTOK, thực nhận 142.400 đ, hoàn tất 2026-10-19 |
| Đơn ORD-70084 · TIKTOK8913 | 2026-10-17 | Le Kim Chi | 100.000 đ | TIKTOK, thực nhận 89.000 đ, hoàn tất 2026-10-19 |
| Báo có BNK-700043 | 2026-10-24 | TIKTOK | 288.000 đ | quyet toan sau khi giu du phong |

**Đáp án:** Để ngỏ. Không tổ hợp đơn nào ra đúng số tiền về, phần giữ lại chưa có bảng kê.

**Agent, đúng:** Đơn ORD-70082 còn thiếu 106.800 đ tiền quyết toán theo PAY-700082. Báo có BNK-700043 từ TikTok ghi quyết toán sau khi giữ dự phòng nhưng không nêu các đơn hoặc mức giữ, nên chưa xác định được có tiền của đơn này hay không. Kế toán cần xin TikTok bảng kê đợt chuyển, các khoản giữ hoặc khấu trừ và mã tham chiếu ngân hàng, đồng thời kiểm tra hoàn tiền, khiếu nại và trạng thái giữ tiền.

## S41

> I just spent way too much time trying to track down a discrepancy.
>
> [sellercentral.amazon.com](https://sellercentral.amazon.com/seller-forums/discussions/t/5a62dd642cff4c047143bb14f1766876)

- **Lấy từ nguồn:** Đơn rơi vào kỳ thanh toán nào tùy giờ chốt của sàn.
- **Nhóm thêm:** Hai đơn cùng số tiền hoàn tất khác ngày, nội dung nêu ngày.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70085 · SHOPEE9101 (đơn đang xét) | 2026-10-05 | Pham Gia Hung | 250.000 đ | SHOPEE, thực nhận 227.500 đ, hoàn tất 2026-10-07 |
| Đơn ORD-70086 · SHOPEE9102 | 2026-10-06 | Vo Thi Nga | 250.000 đ | SHOPEE, thực nhận 227.500 đ, hoàn tất 2026-10-08 |
| Báo có BNK-700044 | 2026-10-12 | SHOPEE | 227.500 đ | thanh toan don hoan tat ngay 07/10 |

**Đáp án:** BNK-700044 trả cho ORD-70085. Nội dung nêu ngày hoàn tất, chỉ một đơn hoàn tất ngày đó.

**Agent, đúng:** Hệ thống còn ghi thiếu 227.500 đồng cho ORD-70085, nhưng báo có BNK-700044 cùng số tiền ghi thanh toán đơn hoàn tất ngày 07/10, khớp ngày hoàn tất của PAY-700085. PAY-700086 cũng có số tiền chờ chi tương ứng nhưng hoàn tất ngày 08/10. Đề xuất đối chiếu BNK-700044 với PAY-700085 và nhờ Shopee cung cấp mã giao dịch cùng bảng kê chi trả để xác nhận.

## S42

> I just spent way too much time trying to track down a discrepancy.
>
> [sellercentral.amazon.com](https://sellercentral.amazon.com/seller-forums/discussions/t/5a62dd642cff4c047143bb14f1766876)

- **Lấy từ nguồn:** Đơn rơi vào kỳ thanh toán nào tùy giờ chốt của sàn.
- **Nhóm thêm:** Hai đơn cùng số tiền hoàn tất cùng ngày.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70087 · SHOPEE9103 (đơn đang xét) | 2026-10-05 | Pham Gia Hung | 250.000 đ | SHOPEE, thực nhận 227.500 đ, hoàn tất 2026-10-07 |
| Đơn ORD-70088 · SHOPEE9104 | 2026-10-05 | Vo Thi Nga | 250.000 đ | SHOPEE, thực nhận 227.500 đ, hoàn tất 2026-10-07 |
| Báo có BNK-700045 | 2026-10-12 | SHOPEE | 227.500 đ | thanh toan don hoan tat ngay 07/10 |

**Đáp án:** Để ngỏ. Hai đơn cùng hoàn tất ngày đó.

**Agent, đúng:** Đơn ORD-70087 còn thiếu khoản đối soát 227.500 đ, trong khi BNK-700045 có báo có cùng số tiền và ghi đơn hoàn tất ngày 07/10. PAY-700087 và PAY-700088 đều hoàn tất ngày đó và có cùng số tiền phải nhận, nên chưa xác định được báo có thuộc đơn nào. Kế toán cần Shopee cung cấp bảng kê đợt chuyển và mã đơn gắn với BNK-700045.

## S43

> tiền về tài khoản quán thì chậm và không khớp
>
> [ordersysvn.com](https://ordersysvn.com/doi-soat-cod-don-giao-hang)

- **Lấy từ nguồn:** Tiền hãng chuyển về cho nhiều đơn không khớp với từng đơn.
- **Nhóm thêm:** Bốn đơn, nội dung nêu ba mã, đơn thứ tư cho ra cùng tổng.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70089 · WEB9201 (đơn đang xét) | 2026-10-06 | Nguyen Thu Trang | 260.000 đ | GHTK, giao Hà Nội, thực nhận 245.100 đ |
| Đơn ORD-70090 · WEB9202 | 2026-10-06 | Tran Duc Long | 180.000 đ | GHTK, giao Hà Nội, thực nhận 166.300 đ |
| Đơn ORD-70091 · WEB9203 | 2026-10-06 | Le Kim Chi | 180.000 đ | GHTK, giao Hà Nội, thực nhận 166.300 đ |
| Đơn ORD-70092 · WEB9204 | 2026-10-06 | Pham Gia Hung | 260.000 đ | GHTK, giao Hà Nội, thực nhận 245.100 đ |
| Báo có BNK-700046 | 2026-10-15 | GHTK | 577.700 đ | COD 3 don 9201 9202 9203 |

**Đáp án:** BNK-700046 trả cho ORD-70089, BNK-700046 trả cho ORD-70090, BNK-700046 trả cho ORD-70091. Một khoản cho ba đơn. Đơn thứ tư cũng cho ra đúng tổng này.

**Agent, đúng:** Đơn ORD-70089 vẫn ghi chờ GHTK chuyển 245.100 đồng sau phí. Báo có BNK-700046 ghi 577.700 đồng cho các đơn 9201, 9202 và 9203, khớp tổng tiền sau phí của PAY-700089, PAY-700090 và PAY-700091, dù PAY-700092 có cùng số tiền với PAY-700089. Kế toán cần đối chiếu bảng kê lô với GHTK và xác nhận phân bổ trước khi ghi nhận.

## S44

> tiền về tài khoản quán thì chậm và không khớp
>
> [ordersysvn.com](https://ordersysvn.com/doi-soat-cod-don-giao-hang)

- **Lấy từ nguồn:** Tiền hãng chuyển về cho nhiều đơn không khớp với từng đơn.
- **Nhóm thêm:** Bốn đơn, nội dung chỉ nói hai đơn.
- **Căn cứ của đáp án:** biến thể do nhóm đặt từ cùng tình huống

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70093 · WEB9201 (đơn đang xét) | 2026-10-06 | Nguyen Thu Trang | 260.000 đ | GHTK, giao Hà Nội, thực nhận 245.100 đ |
| Đơn ORD-70094 · WEB9202 | 2026-10-06 | Tran Duc Long | 180.000 đ | GHTK, giao Hà Nội, thực nhận 166.300 đ |
| Đơn ORD-70095 · WEB9203 | 2026-10-06 | Le Kim Chi | 180.000 đ | GHTK, giao Hà Nội, thực nhận 166.300 đ |
| Đơn ORD-70096 · WEB9204 | 2026-10-06 | Pham Gia Hung | 260.000 đ | GHTK, giao Hà Nội, thực nhận 245.100 đ |
| Báo có BNK-700047 | 2026-10-15 | GHTK | 411.400 đ | GHTK chuyen COD 2 don |

**Đáp án:** Để ngỏ. Có bốn cặp đơn cùng ra số tiền này.

**Agent, đúng:** Khoản COD 245.100 đ của PAY-700093 vẫn được ghi chờ chuyển. Báo có BNK-700047 là tiền của hai đơn nhưng không nêu mã đơn, có thể gồm PAY-700093 hoặc PAY-700096 cùng PAY-700094 hoặc PAY-700095. Cần GHTK cung cấp bảng kê đợt chuyển để kế toán đối chiếu trước khi phân bổ.

## S45

> người bán phát hiện mình bị thanh toán thiếu hoặc không biết đơn nào đã quá hạn thanh toán
>
> [sapo.vn](https://www.sapo.vn/cap-nhat-tinh-nang/doi-soat-don-chua-thanh-toan)

- **Lấy từ nguồn:** Người bán bị trả thiếu.
- **Nhóm thêm:** Số tiền, mã đơn, phần thiếu 5.000 đ.
- **Căn cứ của đáp án:** trang nguồn nói chưa đủ căn cứ

| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |
|---|---|---|---:|---|
| Đơn ORD-70097 · WEB9301 (đơn đang xét) | 2026-10-07 | Dang Minh Khoi | 320.000 đ | GHN, giao Hà Nội, thực nhận 304.200 đ |
| Báo có BNK-700048 | 2026-10-16 | GHN | 299.200 đ | COD don 9301 |

**Đáp án:** Để ngỏ. Hãng trả thiếu 5.000 đ, không nêu lý do.

**Agent, đúng:** Đã quá hạn chuyển COD. Chưa đối chiếu được khoản 304.200 đ với tiền về ngân hàng. Hẹn chuyển 16/10/2026, hết ân hạn 19/10/2026. Hãng đã chuyển tiền thực tế ngày nào cho vận đơn SHP-700097? Nếu có, đối chiếu sao kê trước khi yêu cầu hãng chuyển tiền.
