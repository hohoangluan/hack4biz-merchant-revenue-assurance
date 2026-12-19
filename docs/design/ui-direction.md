# Finora: Sổ giao ca

**Bàn giao thiết kế P3 • 13/12/2026.** Mở [mục lục ngoại tuyến](wireframes/index.html). Sáu màn hình dùng chung một kỳ chốt hư cấu ở Bếp Nhà Mộc. Mỗi trang là một trạng thái thiết kế độc lập; thao tác trên trang không gọi API hay đổi dữ liệu của trang khác. Không cần chạy dịch vụ.

## Một kỳ chốt, hai người đọc

**Kế toán mở hồ sơ để biết kiểm ở đâu tiếp theo.** Bên trái là việc cần làm, bên phải là đường đi của một hồ sơ. Cảnh báo đứng trước hàng đợi; trong hàng đợi, tiền khách đứng trước tiền của shop. Không bắt người dùng chọn giữa các “agent”.

**Chủ mở sổ để biết tiền ở đâu và mình cần quyết định gì.** Số ròng phải nhận và phiếu cần duyệt đứng đầu. Không hiện từng đơn; chỉ mở chứng từ khi người dùng muốn kiểm. Nút **Duyệt hồ sơ tra soát**, không phải “Duyệt 2.400.000đ”: chị Hà cho phép tra soát, không cho phép chuyển tiền.

```text
Kế toán: [cảnh báo + hàng đợi] | [phiếu hồ sơ → sáu bước → kết quả]
Chủ:     [phải nhận → trạng thái → xu hướng] | [cần duyệt → sự cố → kênh]
         [so cửa hàng → phí → thu hồi có bằng chứng]
```

**Hình ảnh chủ đạo:** phiếu chốt trên giấy ngà, mực xanh dầu, gáy cam và vân nét mảnh gợi chứng từ. Vân chỉ ở mép phiếu đang đọc, không dưới con số, không giả làm dấu xác nhận ngân hàng. Tiêu đề như tên trang sổ, tiếng Việt canh trái, số thẳng cột như bảng đối chiếu.

**So với [hệ hiện tại](design-system.md):** giữ logo, điểm nhấn cam của bản desktop v3+, màu phân loại tiền, số đi cùng chứng từ và nguyên tắc “không cần làm” cũng là một kết quả. Thay nền đào toàn trang, ảnh bìa, tiêu đề chữ hoa và thẻ bo 22 px bằng giấy ngà, bảng có đường phân dòng, điều hướng theo vai trò. Loại phương án lưới KPI ngang hàng: 360.000đ của khách đáng chú ý trước 2.400.000đ COD. Không dùng cam thương hiệu cho mọi khoản chưa nhận.

## Token bàn giao

| Vai trò | Giá trị | Cách dùng |
|---|---|---|
| Mực / chữ phụ | `#172D38` / `#53636A` | Số và kết luận / nguồn, ngày chốt |
| Nền bàn / mặt giấy | `#F4F3ED` / `#FFFEFA` | Viền phân dòng `#D4D9D4` |
| Xanh dầu / cam gáy | `#163747` / `#FA995F` | Chữ trắng trên xanh; cam là mốc đang đọc |
| Dẫn chứng / focus | `#175E6B` / `#9B3C10` | Ref có gạch chân; focus 3 px, offset 2–3 px. Trên nền tối dùng cam gáy. |

| Trạng thái | Chữ / nền | Tín hiệu ngoài màu và nghĩa |
|---|---|---|
| Đã nhận | `#155949` / `#DEF2E9` | ✓ Đã nhận; có chứng từ khớp, không mặc định là thu hồi |
| Đang trong hạn | `#205779` / `#E2EFF8` | Đồng hồ + hạn dự kiến; không phải mất tiền |
| Quá hạn / cần kiểm tra | `#80430C` / `#FFEAD1` | ! và mốc hạn; không tự quy lỗi đối tác |
| Tiền của khách | `#932840` / `#FBE3E7` | Mũi tên hoàn và “Phải hoàn khách”; hiện riêng khi > 0 |
| Chỉ lệch sổ | `#665113` / `#F6EDC8` | Biểu tượng sổ và chữ “Chỉ lệch sổ”; không đổi tiền thực |
| Mô phỏng | `#594168` / `#F0EBF5` | Kẻ chéo `#E7E0EE` và chữ “MÔ PHỎNG”; loại khỏi số thực |

- **Chữ:** `Constantia, Georgia, serif` cho tên sổ và số chính; `Segoe UI, Tahoma, sans-serif` cho vận hành. Font hệ thống có dấu tiếng Việt; không CDN. Tiêu đề 30–49 px / 1,12; tên khối 23 px / 1,25; thân bài 16 px / 1,48, bảng 14 px, nhãn ngắn 12–13 px. Dùng `lining-nums tabular-nums` cho tiền.
- **Nhịp:** 4/8/12/16/24/32 px; giữa hai cột 18 px; lề desktop 32 px. Viền 1 px, gáy 4–5 px. Bo 4–5 px cho nhãn, 7 px cho control, 12 px cho phiếu. Không bóng trên bảng; chỉ hộp chứng từ nổi `0 14px 40px #172D3825`.
- **Responsive:** ưu tiên 1440 × 900; ở 1024 thu rail và lề, bảng cuộn trong vùng có tên, không cuộn cả trang. Dưới 850 xếp cột và nav ngang; dưới 600 xếp trạng thái tiền thành hàng. Không ẩn chứng từ hoặc quyền thu hồi khi màn hẹp.

## Biểu đồ và nghĩa của số

| Câu hỏi | Dạng và cách đọc | Trường hợp biên |
|---|---|---|
| Cửa hàng nào tạo doanh thu? | Thanh ngang chung gốc 0; chiều dài = tỷ trọng trên doanh thu toàn chuỗi, nhãn VND. Bảng từng cửa hàng đối chiếu thêm phải nhận, đã nhận, trong hạn, quá hạn, tiền khách. | Giữ cửa hàng có doanh thu 0; nếu vắng dữ liệu ghi “Chưa có dữ liệu”, không vẽ 0. |
| Khách trả qua kênh nào? | Dải cơ cấu 100% và danh sách cùng thứ tự, có tên, %, VND. VietQR xanh dầu, thẻ xanh xám, COD đồng; màu kênh không có nghĩa tốt/xấu. | Tổng 0: không chia %. Nhiều kênh nhỏ: gộp “Khác”, cho xem thành phần. |
| Doanh thu và tiền về thay đổi thế nào? | Hai đường trên một trục triệu đồng; một điểm/tuần. Doanh thu nét liền/chấm tròn, tiền về nét đứt/điểm vuông. Có bảng số chính xác; không bắt hover, không trục đôi. | Thiếu tuần: ngắt nét, không nội suy. Tuần chưa chốt phải có nhãn. Tiền về theo ngày ghi có; khoảng cách hai đường không phải thất thoát. |

**Số mẫu để kiểm:** tuần 07–13/12, doanh thu 150.000.000đ trừ phí 3.000.000đ = phải nhận 147.000.000đ. Đã nhận 137.000.000đ + trong hạn 7.600.000đ + quá hạn 2.400.000đ = phải nhận. Hai cửa hàng có doanh thu 90 triệu và 60 triệu. Không cộng 360.000đ tiền khách vào khoản quá hạn. Phí hiệu dụng trong ví dụ = phí / doanh thu bán hàng. Đây là ví dụ chỉ có phí, không phải công thức frontend tính lại tiền theo hợp đồng. Tự về 600.000đ, về sau xử lý có chứng từ 800.000đ, mô phỏng 2.400.000đ: chỉ 800.000đ được quy kết thu hồi. Không cộng lại tiền đã về vào doanh thu.

## Thành phần và giao ước tương tác

| Màn | Thành phần | Quyết định và đường lui |
|---|---|---|
| [Bàn đối soát](wireframes/accountant.html) | Cảnh báo lặp lại / tập trung theo kênh / sự cố lớn; tìm, lọc, hàng đợi và sáu bước nối tiếp. Giữ lối tra đơn, số ròng và ngày dự kiến. | Ưu tiên tiền khách → hạn → rủi ro → số tiền. Điểm lệch chỉ vị trí. Hiện nhận định engine cạnh ý kiến người. Có căn cứ thuận/ngược, câu hỏi, bên giữ dữ liệu. Lưu thành tri thức chỉ tạo ứng viên. Duyệt nháp và bàn giao không tự đóng hồ sơ. |
| [Tri thức](wireframes/knowledge.html) | Nhóm đã xác minh / chờ xác nhận / hết hiệu lực; căn cứ, nguồn, người, ngày. | Tách cấp độ (chính sách, quan sát có n, xác nhận có tên, giả thuyết AI) khỏi loại căn cứ (điều khoản, chứng từ, con người). Xác nhận/bác cần lý do; ghi chú không đổi số. Kiểm phạm vi, phiên bản và hiệu lực trước khi tái dùng. |
| [Dòng tiền](wireframes/owner.html) | Kỳ, tiền ròng, ba trạng thái cộng được, hoàn khách riêng, từng cửa hàng, ba biểu đồ, phí, sự cố, hộp duyệt, số thu hồi. | Đổi kỳ cập nhật toàn bộ cùng mốc. Chỉ hiện cảnh báo đã báo và sự cố lớn về tiền khách; phần khác ở kế toán. Không đưa danh sách đơn lên màn chủ. |
| [Duyệt bước 2](wireframes/approval.html) | Phiếu trình, người duyệt 1, phiên bản, chứng từ rút gọn, giải thích AI cho chủ. | Duyệt đúng việc hoặc trả lại kèm câu hỏi. C11 quyết định cần hai người; người thứ hai khác người thứ nhất. Phân biệt đã duyệt, bàn giao mô phỏng và có chứng từ tiền về. |
| [Kênh thu tiền](wireframes/channels.html) | Quan sát từng kênh, lợi/hại có điều kiện, phương án VPBank, câu hỏi POS và nhu cầu khách. | Trả lời → cập nhật đề xuất → chủ chọn chiến lược. Chưa có thông tin thì giữ hiện trạng. Chọn không có nghĩa triển khai. Không hứa phí, SLA hoặc tiết kiệm chưa biết. |
| [Quyền dữ liệu](wireframes/consent.html) | Phiếu phạm vi, bên nhận, mục đích, thời hạn, đồng ý chưa chọn sẵn, thu hồi, nhật ký. | Mặc định không dùng doanh thu cho mục đích tài chính. Từ chối vẫn đối soát được. Thu hồi chặn lần dùng mới, không tuyên bố xóa lịch sử. Đổi mục đích, bên nhận, dữ liệu hoặc thời hạn phải xin lại. |

**Hợp đồng cho kỹ sư:** hai màn dùng cùng mốc chốt nhưng lọc theo principal tại server; nav xuyên vai trò chỉ để review. Bộ chọn demo: Lê Hà / Nguyễn Thu Mai / Phạm Minh Khoa. Khi nối thật gửi `X-Finora-Principal` bằng account ID từ cấu hình, không phải tên hiển thị. C02 cấp tiền/hạn/trạng thái; C11 kiểm hành động, vai trò, ngưỡng và phiên bản; người quyết định. Không dựng lại các luật này trong UI. Thao tác ghi có nhật ký và chặn gửi lặp. Quay lại giữ kỳ, bộ lọc, hồ sơ đang chọn.

**Khi có lỗi:** đang tải ghi “Đang lấy số chốt”, không nháy 0đ. Không có việc: “Chưa có hồ sơ chờ chủ duyệt trong kỳ này”. C14 vắng: “Chưa có tri thức cho hồ sơ này”, vẫn tiếp tục. AI không khả dụng: nhãn “Dự phòng” và giới hạn. 403: giải thích ai có thể làm; 409: tải bản mới, xem lại chứng từ, không tự gửi lại quyết định. Thiếu chứng từ ghi “Chưa xác minh”, không thay bằng giả thuyết.

**Tiếp cận:** thứ tự Tab theo thứ tự đọc; có skip link, landmark và heading, control có tên. Enter/Space theo control gốc; Escape đóng chứng từ, trả focus về ref. Trạng thái luôn có chữ, biểu tượng hoặc nét khác nhau; mục tiêu tương phản chữ ≥4,5:1, focus và đồ họa thiết yếu ≥3:1. Mục tiêu bấm chính 44 px; tách ref inline khỏi mục tiêu bên cạnh. Bảng có header, vùng cuộn nhận focus. Phản hồi thay đổi hoặc tìm trống phải được công bố qua vùng trạng thái. Không đếm ngược gây áp lực; giảm chuyển động, không animate tiền.

## Quy tắc viết tiếng Việt

- “Đang trong hạn, dự kiến về 15/12/2026” khi còn thời gian. Sau hạn: “Quá hạn, cần kiểm tra sao kê”. Chỉ viết **“thất thoát đã xác nhận”** khi engine và chứng từ xác nhận tổn thất thực. Không viết “mất 2,4 triệu” khi mới thiếu mã khớp.
- Ghi `1.234.567đ`, `dd/mm/yyyy`; trục nhỏ có thể ghi `dd/mm` với năm trong kỳ/bảng. Nêu đơn vị, mẫu số của %, ngày chốt và nguồn. Không dùng `0đ` thay dữ liệu thiếu; không gọi tiền chủ nộp thêm là doanh thu.
- “AI • giả thuyết” + vì sao + ref bấm được + điểm mâu thuẫn / điều chưa biết. “Mai xác nhận” khác “Sao kê xác nhận”. Nhãn nguồn không phải trạng thái tiền. Chỉ mở trích đoạn đã che người mua; không hiển thị tên đầy đủ, số điện thoại, địa chỉ.
- Nút gọi tên việc: “Báo chủ shop”, “Duyệt hồ sơ tra soát”, “Bàn giao • MÔ PHỎNG”, “Thu hồi quyền”. Sau bấm nói rõ điều chưa xảy ra: “Đã duyệt. Chưa gửi ra ngoài.” Tránh “Thành công!” hay “AI đã thu hồi”.

## Ghi chú review

Nguồn: [brief P3](../plans/2026-12-13-mvp-completion/p3-ui.md), [hợp đồng phase](../plans/2026-12-13-mvp-completion/00-overview.md), [C13 §1.4/S07](../components/c13-merchant-experience.md), đề thi Part B/C và frontend hiện hành. Đã dùng **UI UX Pro Max** (tìm hệ thiết kế, dashboard, palette, typography, chart, UX và stack HTML) và **frontend-design** (so hai bố cục, loại lưới thẻ đồng hạng, kiểm ảnh). Không lấy mẫu landing doanh nghiệp hay dark OLED cho bàn đối soát.

Đường review: mở chứng từ từ kế toán và màn duyệt; so hai kỳ doanh thu; thử duyệt rồi bàn giao mô phỏng hoặc trả lại; trả lời hai câu về kênh; cấp rồi thu hồi quyền. Ảnh review ở `screens/wireframe-*.png` (1440 × 900). Đây là thiết kế, không phải chứng nhận rằng backend đã thực thi các giao ước trên.
