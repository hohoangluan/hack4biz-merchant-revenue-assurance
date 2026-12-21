# Đổi sang VPBank thì cửa hàng được gì?

**Ngày kiểm tra 20/12/2026.** Dữ liệu mô phỏng chốt ngày 02/12/2026. Cột trái nêu số tiền bị ảnh hưởng và nguyên nhân. Cột phải nêu cách ngăn lỗi lặp lại cùng lợi ích dự kiến. **Xem phân tích** mở căn cứ, cách đo và thẻ riêng để so phí thanh toán. [Xem bản điện thoại](screens/vpbank-overview-mobile.png).

![OnePay thiếu phí giao hàng và đề xuất AI cảnh báo trước khi chốt lô](screens/vpbank-overview.png)

## Khi nào đáng đề xuất?

- Có ít nhất hai lần xảy ra độc lập cùng nguyên nhân, cùng kênh, phương thức và đối tác. Hai đơn trong cùng một lô chỉ là một lần. Đếm riêng thời điểm nhận tiền lần đầu và lúc nhận đủ.
- Hoặc cửa hàng đã xác nhận điều kiện và chi phí của một phương án đủ điều kiện có lợi ích ròng dương. Ưu tiên mức lợi ích ròng cao nhất. Chỉ nêu nhiều lựa chọn nếu đồng hạng.
- Biểu phí công khai chưa đủ để khuyến nghị đổi cổng. Chủ có thể mở **Ưu tiên và biểu phí theo kênh** để xem thêm. Các số tổng hợp và hồ sơ đơn lẻ vẫn có ở phần tài chính.

Tại MCH-011, hai lô trên website dùng biểu phí MoMo cũ, khiến chi phí trên báo cáo lệch 4.264 ₫ ở 2/7 đơn. [Thẻ MoMo](screens/vpbank-marketplace-overview.png) đề xuất tính theo ngày hiệu lực. Một đơn Shopee thiếu 15.000 ₫ chưa cho thấy nguyên nhân tái diễn. [Chi tiết Shopee](screens/vpbank-marketplace.png) cho phép tra cứu riêng. EcomPay phục vụ thanh toán trên website riêng, không thay cơ chế sàn giữ tiền.

## OnePay · Hai lần thiếu phí giao hàng

Tại MCH-018, cả 8 đơn đều có tiền về đúng hạn nhưng chỉ 6 đơn nhận đủ. Lô `STL-00295` và `STL-00877` mỗi lô thiếu đúng 35.000 ₫ phí giao hàng khách đã trả. AI đề xuất cảnh báo dòng thiếu phí giao hàng trên bảng kê trước khi chốt lô. [Cách đo ở kỳ sau](screens/vpbank-ai-analysis.png) là so số lô OnePay gặp lại lỗi này giữa hai kỳ tương đương. Lợi ích thực tế còn cần đo sau khi thử.

### Từ dữ liệu tài chính đến đề xuất AI

C02 xác định vị trí chênh lệch trong luồng tiền. Cả hai đơn bị ảnh hưởng đều đã thanh toán đủ. C07 nhận kết quả này, loại chứng từ, nghĩa vụ đối tác, số lô và số tiền. Terra đề xuất một thay đổi cụ thể, lợi ích dự kiến và cách đo. Gemini kiểm tra thêm liệu thay đổi có xử lý đúng nguyên nhân ở đúng công đoạn. C13 chỉ hiện **Đề xuất AI** khi mã nguyên nhân và nhóm giao dịch khớp với bằng chứng, đủ bốn trường đã duyệt. Bản xem trước và phương án dự phòng có nhãn **Gợi ý theo quy tắc**.

Lượt kiểm tra độc lập trên hai cửa hàng mẫu dùng năm yêu cầu Terra và năm lượt duyệt Gemini cho năm kênh. Hai kênh website có đề xuất cải tiến, ba kênh còn lại giữ cách thu. Một đoạn giải thích bổ sung của OnePay bị loại ở bước kiểm tra trạng thái tiền. Bốn trường của kế hoạch hiển thị trên cả hai thẻ đều qua kiểm tra.

### AI dùng thông tin VPBank thế nào?

Recovery đọc phạm vi dịch vụ theo [tài liệu ngày 07/12/2026](../../datasets/merchant-scenarios/package/docs/vpbank-merchant-services-snapshot.md) do Policy cung cấp. Với một đơn OnePay, câu hỏi phù hợp là liệu bảng kê mẫu có tách tiền hàng và phí giao hàng theo từng đơn. Câu hỏi chỉ hiện trong phân tích khi hồ sơ cùng nhóm đã qua kiểm tra. Thư tra soát, số tiền, thời hạn và người có quyền duyệt vẫn dựa trên chứng từ của giao dịch gốc.

C07 xét khả năng áp dụng và điều kiện còn thiếu trong mục **Biểu phí và so sánh theo phương thức**. Lượt thử trực tiếp trên dữ liệu mô phỏng giữ nguyên yêu cầu tra soát OnePay 35.000 ₫ và khoản hoàn cho khách 931.000 ₫. COD 418.460 ₫ không kèm gợi ý cổng thẻ.

### Phí thẻ nếu dùng EcomPay

![Phân tích chi tiết thanh toán thẻ trực tuyến](screens/vpbank-web-card.png)

Phép tính riêng trên 8 giao dịch thẻ, tổng 2.152.000 ₫. Chưa biết cơ cấu thẻ thực tế. Mức giảm giả định không được cộng với khoản thiếu 70.000 ₫. [Xem trên điện thoại](screens/vpbank-web-card-mobile.png).

Thẻ so phí chỉ nêu kịch bản có mức phí thấp nhất khi thấp hơn phí hiện tại. Nếu nhiều phương án cùng thấp nhất thì nêu các phương án bằng nhau. Nếu chưa phân biệt được do khoảng phí chồng lấn, không kết luận có lợi. Mở **Xem cách tính và biểu phí** để đối chiếu từng trường hợp.

| Cách tính | Phí giao dịch | So với 44.717 ₫ hiện tại |
| --- | ---: | ---: |
| Ghi nhận tại OnePay | 44.717 ₫ | Mốc so sánh |
| Tất cả là ghi nợ Napas, 0,7% cộng 1.500 ₫ mỗi giao dịch | 27.064 ₫ | Thấp hơn 17.653 ₫ |
| Tất cả là thẻ quốc tế tại Việt Nam, 1,4–1,6% cộng 3.000 ₫ mỗi giao dịch | 54.128–58.432 ₫ | Cao hơn 9.411–13.715 ₫ |

Chỉ so phần phí giao dịch, làm tròn đến đồng trên tổng. Thuế, phí duy trì, tiền thuê máy, dịch vụ lưu mã thẻ và chi phí chuyển đổi chưa có trong ví dụ. Nếu cùng giả định Napas, chi phí phát sinh thêm từ 17.653 ₫ trở lên sẽ xóa phần giảm phí trong kỳ. Cần xác nhận các điều kiện thực tế, lịch về tiền, tỷ lệ khách trả thành công và khả năng khớp mã đơn.

## Phạm vi từng nguồn

- [Biểu phí VPBank cho thẻ trực tuyến, trang 2](https://www.vpbank.com.vn/-/media/vpbank-latest/tai-lieu-bieu-mau/bieu-mau/sme/bieu-phi-cac-dich-vu-chap-nhan-thanh-toan-the.pdf#page=2) có hiệu lực từ 01/08/2024. Ví dụ dành cho đơn vị thông thường có dưới 10.000 giao dịch/tháng tại Việt Nam. Phí duy trì thẻ quốc tế 700.000 ₫ mỗi mã đơn vị mỗi tháng. Trên ngưỡng này phí xử lý thẻ quốc tế là 2.000 ₫ mỗi giao dịch. Tại đúng ngưỡng cần hỏi lại ngân hàng.
- [Biểu phí tại quầy, trang 1](https://www.vpbank.com.vn/-/media/vpbank-latest/tai-lieu-bieu-mau/bieu-mau/sme/bieu-phi-cac-dich-vu-chap-nhan-thanh-toan-the.pdf#page=1) tách phí giao dịch và tiền thuê máy. Không tính phí máy POS vào đơn trên web.
- [Công bố của SePay ngày 06/11/2025](https://sepay.vn/blog/sepay-hop-tac-cung-vpbank-tich-hop-cong-thanh-toan-ecompay/) mô tả gói thẻ quốc tế qua SePay. Chỉ hiển thị T+1 cùng gói phí này, không dùng làm cam kết thời gian ghi Có trực tiếp của VPBank.
- [Chương trình QR Payment năm 2026](https://www.vpbank.com.vn/uu-dai/sme/mot-ma-qr-quan-ly-da-phuong-thuc-thanh-toan) chỉ là thông tin ưu đãi theo điều kiện. Không coi tiền thu hộ, chuyển khoản và mọi loại ví đều được miễn phí.

[Ảnh tính thử một giao dịch](screens/vpbank-fees.png). Trong chi tiết từng kênh, mục **So sánh thêm các đối tác đang dùng** chỉ xuất hiện khi có ít nhất hai đối tác khác nhau cùng phương thức, cùng kênh và có mẫu phí quan sát. Mỗi nhóm có mẫu riêng, không tự xếp hạng nhà cung cấp.

## Kiểm tra lại

- Chạy `python -B -m pytest -q tests/backend/prevention/test_owner_improvement.py tests/backend/prevention/test_vpbank_public_terms.py tests/backend/financial_intelligence/test_rail_evidence.py tests/backend/recovery/test_prevention_reference.py` và `node --test tests/frontend/run.mjs`.
- Đặt `PYTHONPATH=src` và chạy `python -B tests/frontend/bank-reference-browser.py` để kiểm tra giao diện trên dữ liệu tạm ở 1366, 390 và 320 px. Các ảnh so phí dùng dữ liệu tạm với AI tắt. Ảnh tổng quan và cách đo lấy từ phiên demo có AI. Dùng `tests/frontend/session-browser.py` để kiểm tra nội dung hiển thị với phản hồi API của phiên đang chạy.
- Khi đổi nguồn, cập nhật `backend/prevention/vpbank.py` và chạy `python -B scripts/export_bank_references.py`. Bản công khai đi kèm giao diện chỉ dùng cho phản hồi cũ còn nguồn sản phẩm và thiếu trường `fee_reference`. Nếu máy chủ trả `null`, giao diện tôn trọng kết quả này.
