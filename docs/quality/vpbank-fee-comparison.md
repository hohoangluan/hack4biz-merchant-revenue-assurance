# Đổi sang VPBank thì cửa hàng được gì?

**Ngày kiểm tra 20/12/2026.** Dữ liệu mô phỏng chốt ngày 02/12/2026. Trả lời ngắn: trên 8 giao dịch thẻ OnePay của `MCH-018`, phí có thể thấp hơn 17.653 ₫ hoặc cao hơn 9.411–13.715 ₫, tùy loại thẻ khách dùng. Chưa biết cơ cấu thẻ nên Finora không khuyến nghị đổi cổng. Cần báo giá thật trước khi quyết định.

Phần rà soát kênh ([`channel_review`](../../src/backend/channel_review/rules.py)) chạy theo quy tắc, không gọi mô hình AI.

## Khi nào Finora nêu một thay đổi?

- **Đổi quy trình.** Cùng một nguyên nhân xảy ra ít nhất hai lần độc lập, cùng kênh, phương thức và đối tác. Hai đơn trong một lô chỉ tính là một lần.
- **Đổi hoặc thêm kênh.** Cửa hàng đã xác nhận điều kiện và chi phí của phương án, lợi ích ròng dương. Phương án có lợi ích ròng cao nhất được chọn.
- **Biểu phí công khai chưa đủ để đề xuất đổi cổng.** Biểu phí chỉ hiện trong mục so sánh để chủ cửa hàng tham khảo.

| Cửa hàng và kênh | Số liệu | Kết quả theo quy tắc |
| --- | --- | --- |
| `MCH-018` · website, thẻ OnePay | 8/8 đơn có tiền về đúng hạn, 6/8 nhận đủ. Hai lô `STL-00295` và `STL-00877` mỗi lô thiếu 35.000 ₫ phí giao hàng khách đã trả | Giữ kênh, kiểm tra riêng phí giao hàng trước khi chốt bảng kê |
| `MCH-011` · website, ví MoMo | Sổ dùng biểu phí cũ, lệch 4.264 ₫ ở 2/7 đơn | Giữ kênh, cập nhật biểu phí theo ngày hiệu lực |
| `MCH-011` · Shopee | Một đơn thiếu 15.000 ₫, chưa lặp lại | Giữ kênh. EcomPay nhận thanh toán trên website riêng, không thay việc sàn giữ và trả tiền |

## Phí thẻ nếu dùng EcomPay

![So sánh phí thẻ OnePay với EcomPay trên 8 giao dịch](screens/vpbank-web-card.png)

Phép tính trên 8 giao dịch thẻ, tổng 2.152.000 ₫. Mức giảm giả định không cộng với khoản thiếu 70.000 ₫ ở trên. [Xem trên điện thoại](screens/vpbank-web-card-mobile.png).

| Cách tính | Phí giao dịch | So với 44.717 ₫ hiện tại |
| --- | ---: | ---: |
| Ghi nhận tại OnePay | 44.717 ₫ | Mốc so sánh |
| Tất cả là ghi nợ Napas, 0,7% cộng 1.500 ₫ mỗi giao dịch | 27.064 ₫ | Thấp hơn 17.653 ₫ |
| Tất cả là thẻ quốc tế tại Việt Nam, 1,4–1,6% cộng 3.000 ₫ mỗi giao dịch | 54.128–58.432 ₫ | Cao hơn 9.411–13.715 ₫ |

Chỉ so phí giao dịch, làm tròn đến đồng trên tổng. Chưa gồm thuế, phí duy trì, tiền thuê máy, lưu mã thẻ và chi phí chuyển đổi. Với giả định Napas, chi phí thêm từ 17.653 ₫ trở lên sẽ xóa phần giảm trong kỳ. Cần xác nhận thêm lịch về tiền, tỷ lệ khách trả thành công và khả năng khớp mã đơn.

Màn hình chỉ nêu kịch bản phí thấp nhất khi nó thấp hơn phí hiện tại. Nếu các khoảng phí chồng lấn, màn hình không kết luận có lợi. Mục **Xem cách tính và biểu phí** mở từng trường hợp. [Ảnh tính thử một giao dịch](screens/vpbank-fees.png).

## Phạm vi từng nguồn

- [Biểu phí VPBank cho thẻ trực tuyến, trang 2](https://www.vpbank.com.vn/-/media/vpbank-latest/tai-lieu-bieu-mau/bieu-mau/sme/bieu-phi-cac-dich-vu-chap-nhan-thanh-toan-the.pdf#page=2) có hiệu lực từ 01/08/2024. Ví dụ dành cho đơn vị thông thường có dưới 10.000 giao dịch/tháng tại Việt Nam. Phí duy trì thẻ quốc tế 700.000 ₫ mỗi mã đơn vị mỗi tháng. Trên ngưỡng này phí xử lý thẻ quốc tế là 2.000 ₫ mỗi giao dịch. Tại đúng ngưỡng cần hỏi lại ngân hàng.
- [Biểu phí tại quầy, trang 1](https://www.vpbank.com.vn/-/media/vpbank-latest/tai-lieu-bieu-mau/bieu-mau/sme/bieu-phi-cac-dich-vu-chap-nhan-thanh-toan-the.pdf#page=1) tách phí giao dịch và tiền thuê máy. Không tính phí máy POS vào đơn trên web.
- [Công bố của SePay ngày 06/11/2025](https://sepay.vn/blog/sepay-hop-tac-cung-vpbank-tich-hop-cong-thanh-toan-ecompay/) mô tả gói thẻ quốc tế qua SePay. Mốc T+1 chỉ đi cùng gói này, không phải cam kết ghi Có trực tiếp của VPBank.
- [Chương trình QR Payment năm 2026](https://www.vpbank.com.vn/uu-dai/sme/mot-ma-qr-quan-ly-da-phuong-thuc-thanh-toan) là ưu đãi theo điều kiện. Không coi tiền thu hộ, chuyển khoản và mọi loại ví đều được miễn phí.

## Kiểm tra lại

- `python -B -m pytest -q tests/backend/channel_review tests/backend/financial_intelligence/test_rail_evidence.py tests/backend/recovery/test_service_promotion.py` kiểm quy tắc chọn, biểu phí và việc thư tra soát không quảng cáo dịch vụ ngân hàng.
- `node --test tests/frontend/bank-reference.test.mjs` kiểm phép tính phí trên giao diện.
- Khi đổi nguồn, sửa [`channel_review/vpbank.py`](../../src/backend/channel_review/vpbank.py) rồi chạy `python -B scripts/export_bank_references.py`.
