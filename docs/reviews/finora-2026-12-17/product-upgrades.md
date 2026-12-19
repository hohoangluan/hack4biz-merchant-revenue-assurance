# Finora trên web · Từ sao kê đến hồ sơ đã xử lý

Bản thử tại máy ngày 17/12/2026 dùng dữ liệu cuộc thi và dữ liệu mô phỏng. Các tài khoản dưới đây là danh tính demo. Mọi bàn giao cho ngân hàng, đối tác hoặc phần mềm kế toán đều là mô phỏng.

## Thử nhanh qua ba tình huống

1. **Khách trả hai lần.** [Mở ORD-00373 với vai trò kế toán](http://127.0.0.1:8080/?principal=ACC-MAI&shop=MCH-011&case=ORD-00373#workspace). Khách phải trả 931.000 ₫, đã trả 1.862.000 ₫. Đối chiếu hai dòng thu. Chỉ PAY-000369 / TXN-000363 còn quyền hoàn. 922.807 ₫ là chênh lệch sau phí của cửa hàng. Số cần hoàn cho khách là 931.000 ₫. Lập bản nháp, đọc kết quả kiểm tra, mở phần ký và thử hủy. Khi thực sự ký trên bộ dữ liệu thử, dùng mã phiếu giả lập, rồi [đổi sang chủ cửa hàng](http://127.0.0.1:8080/?principal=ACC-LEHA&shop=MCH-011#owner-approvals) để kiểm tra giao dịch, mã phiếu và phiên bản trước khi quyết định.
2. **Hãng báo đã chuyển COD.** [Mở ORD-00047](http://127.0.0.1:8080/?principal=ACC-MAI&shop=MCH-018&case=ORD-00047#workspace). Ghi nhận thông tin phản bác và tìm mã lô, bảng kê, báo có. Kết quả đúng khi thiếu liên kết là yêu cầu thêm chứng từ với số tiền 0 ₫. [Ảnh chứng cứ](screens/policy-human-cod.png) · [Phương án mới](screens/policy-cod-plan.png).
3. **Sàn phạt nhầm mốc.** [Mở ORD-00655](http://127.0.0.1:8080/?principal=ACC-MAI&shop=MCH-011&case=ORD-00655#workspace), vào Hợp đồng và bổ sung phụ lục. Thử [Excel](../../examples/agreements/marketplace-deadline.xlsx) hoặc [PDF có lớp chữ](../../examples/agreements/marketplace-deadline.pdf) giả lập. Kiểm tra hợp đồng CTR-0128, ngày hiệu lực, giờ bàn giao và 7 ngày làm việc kể từ lúc lập bảng kê. Sau khi kế toán trình và chủ duyệt, hạn trong tình huống thử là 08/10/2026. Nếu đã quá hạn, chỉ được lập yêu cầu xác minh ngoại lệ không có giá trị tiền sau khi đủ điều kiện.

## Tám luồng đã nối với dữ liệu

| Nhu cầu | Cách sử dụng và điều kiện kiểm tra |
|---|---|
| 1. Nhập nhiều nguồn | [Nguồn dữ liệu](screens/import-1366.png) nhận tám loại [tệp mẫu](../../examples/merchant-import/README.md). AI gợi ý cột từ tiêu đề đã lọc khi người dùng yêu cầu. Kế toán xem tác động và xác nhận để lưu phiên bản mới. Sửa số liệu cần lựa chọn riêng. [Màn hình nhỏ](screens/import-390.png). |
| 2. Rà hợp đồng | Tách trích đoạn tại máy từ PDF có chữ, Excel hoặc văn bản. Dẫn nguồn theo trang hoặc dòng. [Kế toán so bản gốc](screens/policy-mobile.png), [chủ duyệt độc lập](screens/policy-owner.png). Chặn phụ lục dựa trên phiên bản dữ liệu cũ. Chính sách công khai chỉ tham khảo. |
| 3. Giao và nhận việc | [Việc hôm nay](screens/work-1440.png) chia theo hạn, rủi ro, bên đang chờ và người phụ trách. [Kết ca](screens/shift-1440.png) hiển thị riêng việc ngoài kỳ, giữ nguyên tổng và CSV của kỳ. Back/Forward phục hồi bộ lọc. [Điện thoại](screens/work-390.png). |
| 4. Điều tra lại | Với COD, tìm theo mã vận đơn, đơn hàng, giao dịch và lô. Khi chỉ trùng ngày hoặc số tiền, kể cả tiền gộp, kế toán vẫn cần xác minh. Bản cũ mất hiệu lực khi căn cứ đổi. Engine đối soát lại sau khi nhập chứng từ gốc. |
| 5. Ghi nhớ theo cửa hàng | Tại [Hồ sơ cửa hàng](screens/memory-390.png), xem nguồn, người xác nhận, thời hạn, ghi nhớ đang chờ và đã ngừng. Ghi chú được dùng theo phạm vi. Ưu tiên của chủ được hiển thị khi chọn phương án. Thay đổi mục tiêu có cấu trúc cần thao tác riêng của chủ. |
| 6. Xuất bộ hồ sơ | Từ một hồ sơ chọn **Xuất hồ sơ**. Có [bản in để lưu PDF](screens/dossier-preview.png), Excel và ZIP. Gồm đơn, tính chênh lệch, bản trích chứng từ được phép xem, điều khoản, lịch sử, ký duyệt và việc còn thiếu. Bản xuất không gửi thư hay tạo lệnh. |
| 7. Theo dõi sau thay đổi | [Chủ ghi nhận ngày thực hiện](screens/trial-owner-1440.png) và có thể tiếp tục, tạm dừng hoặc dừng. [Kế toán cùng xem kết quả](screens/trial-accountant-1440.png). So hai kỳ 14 hoặc 28 ngày, cùng cửa hàng, kênh và phương thức. Cần ít nhất 5 quan sát hợp lệ mỗi kỳ cho từng chỉ số. Số giờ do chủ khai báo có người ghi và thời điểm ghi. |
| 8. Mức chi tiết theo người | [Kế toán mới](screens/guided-case.png) có hướng dẫn theo hồ sơ. Kế toán quen việc có thể mở thẳng chứng từ, tìm bằng `/`, chuyển dòng bằng `Alt + ↑/↓`, thao tác nhóm đủ điều kiện và xuất Excel. Chủ xem [cảnh báo theo ngưỡng](screens/owner-watch.png) trên điện thoại. Thiết lập hiển thị không thay đổi quyền ký. |

## Căn cứ nghiệm thu

- **Dữ liệu BTC** gồm 40 cửa hàng và 2.400 đơn. Chạy lại toàn bộ không có cửa hàng lỗi kiểm tra toàn vẹn.
- **Đối soát mô phỏng** đạt 52/52 đáp án cố định. Có thêm [170 phép thử số tiền và điều kiện duyệt](../../../tests/backend/financial_intelligence/test_refund_matrix.py) với các tình huống thu tách, thông báo lặp, cập nhật trạng thái, bằng chứng xung đột, phí và ngưỡng duyệt. Đây là hai bộ kiểm tra khác nhau.
- **AI thật** chạy với `FINORA_AI_MODE=live`, `FINORA_DECISION2_MODE=enforce`. [34/34 lựa chọn trong lần thử cuối](decision-results.csv) được chấp nhận từ AI. Gemini Decision 2 cho 30 bản đi tiếp, giữ 4 bản để rà lại. [Vì sao ORD-80016 từng dùng bản dự phòng và cách kiểm tra lại](web-verification.md). Một lựa chọn được chấp nhận vẫn có thể dùng câu mẫu riêng cho phần diễn giải. Chưa có phép đo độc lập cho tỷ lệ chặn nhầm.
- **Đối chiếu hoàn khách** thử ba [tệp biên nhận](../../examples/receipts/). Sau khi hoàn 300.000 ₫, còn 631.000 ₫. Khi phần còn lại đang chờ, mức đề nghị mới bằng 0. Sau hai biên nhận thành công, số còn phải hoàn và doanh thu thu hồi đều bằng 0. [Xem bước nhập](screens/receipts-390.png).
- **Kết ca** trên MCH-011 trong 26/11–02/12 có 5 đơn trong phạm vi thử và 7 hồ sơ mở ngoài bộ lọc. Cả bảy hồ sơ vẫn được liệt kê riêng để bàn giao.
- **Thử nghiệm sau triển khai** dùng dữ liệu giả lập MCH-005, ShopeeFood, 04/11/2026. Hai kỳ 28 ngày có 10 và 13 đơn. Trung vị tiền về là một ngày ở cả hai kỳ. Thiếu chứng từ phí nên chưa tính chênh lệch phí. Khai thử 8 giờ 30 và 4 giờ 30 cho hai kỳ cho ra mức giảm 1 giờ/tuần. Kết quả minh họa phép tính, chưa xác minh năng suất thực tế.

## Giới hạn khi dùng với dữ liệu doanh nghiệp

Chỉ nhập tệp đã bỏ dữ liệu cá nhân không cần thiết. Bản gốc tệp đối soát được lưu trong kho dữ liệu cục bộ để tái lập phiên bản. Đối với hợp đồng, hệ thống giữ trích đoạn và dấu kiểm tra nguồn. Cần lưu bản gốc riêng và nhận dạng chữ trước đối với bản scan. Việc nhận diện phí, bậc miễn phí và lịch thanh toán chỉ hỗ trợ rà soát. Chưa tự biến điều khoản tài chính mới thành công thức tính tiền trong engine.

Mã phiếu tra soát do kế toán xác nhận. Chưa có kết nối tra cứu phiếu hay gửi lệnh thật. Báo cáo tách tiền thu hồi có chứng từ, hoàn khách và đề nghị bị từ chối. Việc từ chối một đề nghị chưa chứng minh doanh nghiệp đã tránh chi sai. Cần thử với người dùng để xác định thời gian tiết kiệm và mức độ dễ hiểu của giao diện.
