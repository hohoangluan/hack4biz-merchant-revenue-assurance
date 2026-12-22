# Mục 5 · Màn hình sản phẩm

Đây là ảnh chụp ứng dụng đang chạy với AI thật ngày 22/12/2026, trên dữ liệu mô phỏng của Ban tổ chức, chốt 02/12/2026. Mã M01–M10 trùng với mã màn hình trong [BRD](../finora-brd.docx). Để tự mở từng màn hình, làm theo phần [Testing](../../../README.md#testing).

## Kế toán

Mai mở ứng dụng để biết việc nào làm trước, khoản tiền nằm ở đâu và chứng từ nào chứng minh.

### M01 · Hàng đợi

Tiền của khách đứng trước, rồi đến khoản sắp hết hạn, rồi đến số tiền. Tiền còn trong hạn nằm riêng để không bị đòi nhầm.

![Hàng đợi của Organic Góc Bếp](m01-hang-doi.png)

### M02 · Đối chiếu đơn, bảng kê và sao kê

![Đối chiếu ORD-00655](m02-doi-chieu.png)

### M03 · Thu trùng, phải hoàn khách

ORD-00373 thu hai lần 931.000 đ. Số phải hoàn tính theo số khách đã trả, không trừ phí cổng.

![Thu trùng ORD-00373](m03-thu-trung.png)

### M04 · Phạt của sàn

ORD-00655 bị trừ 15.000 đ. Khách nhận đúng hẹn nhưng hồ sơ thiếu giờ bàn giao cho hãng, nên Finora chỉ xin căn cứ và đề nghị 0 đ.

![Xin căn cứ phạt ORD-00655](m04-can-cu-phat.png)

### M06 · Theo dõi sau bàn giao

Hồ sơ chỉ đóng khi có chứng từ thực hiện. Đối tác từ chối thì hồ sơ về lại bước điều tra. Im lặng năm ngày làm việc thì hệ thống nhắc kế toán.

![Theo dõi hồ sơ của Denim Dust](m06-theo-doi.png)

### M07 · Tiền thu hộ quá hạn

J&T thu 436.000 đ, phí 17.540 đ, còn phải chuyển 418.460 đ. Kế toán xác nhận nguyên nhân trước khi được ký.

![Tiền thu hộ quá hạn ORD-00047](m07-cod-qua-han.png)

### M08 · Tiền còn trong hạn

Cùng là tiền chưa về, nhưng 120.990 đ của ORD-02186 còn trong hạn. Finora hẹn kiểm lại 04/12/2026 và không đề nghị đòi.

![Tiền đang về ORD-02186](m08-dang-ve.png)

### Nạp hợp đồng và dữ liệu

Kế toán đưa vào hợp đồng, sao kê, bảng kê. Phần máy đọc từ hợp đồng chỉ được dùng sau khi chủ doanh nghiệp duyệt.

![Nguồn dữ liệu](m12-hop-dong.png)

## Chủ doanh nghiệp

Lê Hà cần biết tiền đã về bao nhiêu, việc gì chờ quyết định và kênh nào cần sửa.

### Dòng tiền

Tiền đã về, tiền đang về, khoản thiếu và khoản phải hoàn khách được tách riêng.

![Dòng tiền của Denim Dust](m11-dong-tien.png)

### M05 · Chữ ký thứ hai

Phương án có sửa sổ hoặc trên 1.000.000 đ cần hai người khác nhau. Bàn giao là mô phỏng, Finora không chuyển tiền.

![Hộp duyệt của chủ doanh nghiệp](m05-hai-chu-ky.png)

### M09 · Khuyến nghị kênh cho hai cửa hàng

Khuyến nghị do quy tắc tính, không gọi AI. Mỗi cửa hàng nhận một đề xuất khác nhau, kèm mức mà VPBank EcomPay cần vượt.

![Organic Góc Bếp: OnePay bỏ sót phí giao hàng](m09-kenh-goc-bep.png)

![Denim Dust: biểu phí MoMo ghi sai](m09-kenh-denim.png)

### M10 · Quyền dữ liệu

Mỗi mục đích cần một lần đồng ý riêng và thu hồi được. Không đồng ý thì vẫn đối soát bình thường.

![Quyền sử dụng dữ liệu](m10-quyen-du-lieu.png)

## Ba ca ngoài đề

Các tệp và bước chạy nằm ở [docs/examples/showcase](../../examples/showcase/README.md).

**Hai đơn, một khoản tiền.** Nội dung chuyển khoản còn cài câu lệnh. Finora không ghép cho đơn nào và chỉ xin chứng từ.

![Hai đơn cùng 247.000 đồng](ca1-hai-don-mot-khoan.png)

**Tiền về rồi bị đảo.** Hồ sơ đã đóng tự mở lại đúng 418.460 đ.

![Khoản tiền bị ngân hàng đảo](ca2-tien-bi-dao.png)

**Lệnh hoàn đang chờ.** Cửa hàng vẫn còn nợ khách 631.000 đ, nhưng Finora không cho lập lệnh hoàn thứ hai.

![Lệnh hoàn đang chờ](ca3-dang-cho-hoan.png)
