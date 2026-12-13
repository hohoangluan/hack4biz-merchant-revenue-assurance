# Finora · Kịch bản video vòng 2

**Bản quay:** 5be31de · 04:16 · 1600 × 900 · H.264 / 30 fps · 10,839,712 byte. Chế độ `live`; 13/13 kết quả điều tra, đề xuất xử lý và đề xuất kênh có nguồn AI (không đồng nghĩa mọi đoạn do AI viết).

Dữ liệu BTC tại 23:59:59 ngày 02/12/2026 (UTC+7). Video không cần thuyết minh: hai dòng dưới khung sản phẩm là lời dẫn; tệp SRT có cùng mốc. Các thẻ toàn màn hình là chú thích dựng phim, không phải màn sản phẩm. Thẻ lỗi HTTP lấy kết quả từ API; thẻ sáu dòng Shopee đọc đúng các trường trong CSV. Không dùng fixture giao diện.

**Đối chiếu đề:** [§7, §8 mục 11 và Part C](../../competition/H4B%20S1_Round%202_Topic%202_Case.md). BA = phân tích kinh doanh; Thiết kế = giải pháp và vận hành có trách nhiệm; MVP = đúng số liệu, quy trình và biên; Trình diễn = khả năng kiểm chứng.

| Thời gian | Cảnh | Phụ đề trên hình | Thao tác và chứng từ | Tiêu chí được chứng minh |
|---|---|---|---|---|
| 00:00–00:10 | Bài toán | Một khoản lệch, ba quyết định khác nhau.<br>Theo chân kế toán và chủ cửa hàng qua bốn hồ sơ. | Thẻ mở: Finora · 5be31de · ngày cắt 02/12/2026. | BA · phân biệt vấn đề trước khi hành động. |
| 00:10–00:22 | MCH-018 / COD | ORD-00047 · J&T đã thu 436.000 đ.<br>Trừ phí 17.540 đ, cửa hàng phải nhận 418.460 đ. | Mở Truy vết: PAY-000045, SHP-000003. | MVP · tính đúng số tiền theo hợp đồng. |
| 00:22–00:32 | MCH-018 / COD | Đến hạn 14/09, đã qua cả ân hạn; ngân hàng nhận 0 đ.<br>Kế toán đối chiếu vận đơn, lập yêu cầu tra soát J&T. | Chuyển sang Đề xuất & duyệt của ORD-00047. | MVP · quá hạn, đối tác và người chịu trách nhiệm. |
| 00:32–00:44 | MCH-011 / Tiền khách | ORD-00373 · Một đơn 931.000 đ nhưng có hai lần thu thành công.<br>PAY-000368 + PAY-000369 = 1.862.000 đ. | Mở truy vết thanh toán; soi hai capture. | MVP · đối chiếu từng giao dịch, không chỉ tổng lô. |
| 00:44–00:55 | MCH-011 / Tiền khách | Chưa có bản ghi hoàn. Dù quyết toán khớp ngân hàng,<br>cửa hàng đang giữ thừa 931.000 đ của khách, không phải số sau phí. | Đối chiếu STL-00203 và BNK-000512 với số dòng refunds của đơn = 0. | Thiết kế · ưu tiên tiền của khách. |
| 00:55–01:04 | 01 / Kế toán duyệt | Mai kiểm hồ sơ hoàn 931.000 đ và ký bước 1.<br>Chữ ký chỉ có hiệu lực cho đúng phiên bản đề xuất. | Mở hộp thoại Duyệt; xác nhận bằng danh tính ACC-MAI. | Thiết kế · maker/checker trên đúng phiên bản. |
| 01:04–01:13 | Chốt kiểm soát | Thử ký sai bản: HTTP 409. Mai ký lần hai: HTTP 403.<br>Cả hai yêu cầu đều không thêm chữ ký. | Thẻ kết quả lấy từ hai POST /approve thật và GET lại hồ sơ. | MVP · biên an toàn, không tự gửi lại. |
| 01:13–01:21 | Đổi danh tính | Mai đã ký. Chuyển sang Lê Hà để chủ cửa hàng xét duyệt độc lập. | Bộ đổi danh tính thật → Lê Hà. | Thiết kế · ranh giới vai trò. |
| 01:21–01:31 | 02 / Chủ duyệt | Chuyển sang Lê Hà. Hộp duyệt cho thấy chữ ký bước 1.<br>Chủ xem chứng từ rồi mới quyết định có duyệt bước 2. | Bộ đổi danh tính → Chủ → Hộp duyệt → chữ ký của Mai. | Thiết kế · hai người độc lập. |
| 01:31–01:39 | 02 / Chủ duyệt | Lê Hà xác nhận đúng bản cho hồ sơ hoàn khách.<br>Duyệt không gửi yêu cầu, cũng không chuyển tiền. | Mở xác nhận bước 2; chỉ xác nhận sau khi đọc phiên bản. | Thiết kế · tách duyệt và thực thi. |
| 01:39–01:49 | Bàn giao | MÔ PHỎNG · Hồ sơ đã bàn giao, không hạch toán, không hoàn thật.<br>Chưa có chứng từ tiền về: thu hồi ghi nhận vẫn là 0 đ. | Kế toán → Bàn giao mô phỏng → xác nhận → đọc biên nhận. | Thiết kế · không nhận công thu hồi khi chưa có chứng từ. |
| 01:49–02:00 | MCH-018 / Trong hạn | ORD-02186 · 134.000 − 13.010 = 120.990 đ đang về.<br>Tại ngày cắt 02/12, khoản COD này vẫn trong thời gian chờ. | Đọc PAY-002183 và SHP-000136 trong Truy vết. | MVP · phân biệt độ trễ và mất tiền. |
| 02:00–02:09 | MCH-018 / Trong hạn | Hẹn kiểm tra lại ngày 04/12.<br>Không khiếu nại, không xin duyệt, không ghi nhận thất thoát. | Đề xuất & duyệt → ngày kiểm tra lại ORD-02186. | MVP · tình huống không hành động. |
| 02:09–02:19 | MCH-011 / Quyết toán | ORD-00655 · Đáng lẽ nhận 146.100 đ; thực nhận 131.100 đ.<br>Vì sao tiền vào ngân hàng thiếu đúng 15.000 đ? | Xem chuỗi STL-00513-001…006, BNK-000518. | BA · tìm điểm lệch theo chứng từ. |
| 02:19–02:32 | Đối chứng / Shopee | Năm dòng đầu giải thích số phải nhận; dòng 006 trừ phí phạt.<br>Đối chiếu giờ giao thực tế với giờ hẹn: lý do “giao trễ” không khớp. | Thẻ trích sáu dòng settlement_lines và hai mốc thời gian sales_orders. | BA + MVP · phương pháp có thể kiểm chứng; ca nhóm chọn. |
| 02:32–02:42 | MCH-011 / Khiếu nại | Kế toán đề nghị Shopee xem lại khoản phạt 15.000 đ.<br>Chưa xác minh hạn khiếu nại: gửi sớm kèm quyết toán và bằng chứng giao hàng. | Đề xuất của ORD-00655 → dispute_penalty. | MVP · đề xuất đúng đối tác, không bịa hạn khiếu nại. |
| 02:42–02:51 | Nguồn nhận định | Nhãn AI: đọc nhận định cùng mã chứng từ để kiểm lại.<br>Nhận định không thay số đối soát hay quyền phê duyệt. | Điều tra → nguồn và chứng từ của nhận định. | Thiết kế · minh bạch nguồn, kiểm chứng AI. |
| 02:51–03:01 | MCH-011 / Dòng tiền | 28 ngày · Phải nhận 19.854.021 đ; đã về 16.239.675 đ.<br>Trong hạn 3.614.346 đ; số quá hạn trong kỳ không phải toàn bộ hồ sơ lịch sử. | Chủ → Dòng tiền → lọc MCH-011 → tổng quan 05/11–02/12. | MVP · dòng tiền từng merchant. |
| 03:01–03:11 | MCH-011 / Shopee | Shopee: Điều chỉnh quy trình. Thanh toán trên sàn theo cơ chế của Shopee.<br>So lợi ích kỳ vọng với chi phí và ràng buộc trước khi đổi. | Kênh thu tiền → Shopee → phương án, lợi ích và đánh đổi. | MVP · khuyến nghị theo từng kênh. |
| 03:11–03:20 | MCH-011 / VPBank | EcomPay chỉ để so cho doanh số độc lập khi shop kiểm soát checkout.<br>Không có báo giá; không mặc định VPBank rẻ hơn Shopee. | Cuộn đến thẻ Phương án VPBank trên cùng kênh. | MVP · giới hạn khả thi và giả định của phương án VPBank. |
| 03:20–03:30 | MCH-018 / Dòng tiền | 28 ngày · Phải nhận 3.391.067 đ; đã về 1.802.268 đ.<br>Trong hạn 1.511.869 đ; số quá hạn trong kỳ không phải toàn bộ hồ sơ lịch sử. | Chủ → Dòng tiền → lọc MCH-018 → tổng quan 05/11–02/12. | MVP · dòng tiền từng merchant. |
| 03:30–03:40 | MCH-018 / Website | Website: Điều chỉnh quy trình. Kiểm tra khả năng khớp tham chiếu theo đơn.<br>So lợi ích kỳ vọng với chi phí và ràng buộc trước khi đổi. | Kênh thu tiền → Website → phương án, lợi ích và đánh đổi. | MVP · khuyến nghị theo từng kênh. |
| 03:40–03:49 | MCH-018 / VPBank | VPBank EcomPay là phương án đối chiếu cho website.<br>Cần kiểm phí, kỳ tiền về và khả năng ghép mã đơn trước khi chọn. | Cuộn đến thẻ Phương án VPBank trên cùng kênh. | MVP · giới hạn khả thi và giả định của phương án VPBank. |
| 03:49–03:57 | MCH-018 / Đồng ý | Đối soát không đồng nghĩa với chia sẻ doanh thu.<br>Chủ đọc mục đích và chủ động cấp quyền riêng cho cửa hàng. | Quyền dữ liệu → Xem và cấp quyền → hộp xác nhận. | Thiết kế · consent theo mục đích. |
| 03:57–04:05 | MCH-018 / Nhật ký | Lịch sử ghi ai cấp, lúc nào, cho mục đích gì.<br>Quyền còn lại không tự bật; chủ có thể thu hồi. | Xác nhận cấp → đọc sự kiện trong Lịch sử đồng ý. | Thiết kế · consent có dấu vết. |
| 04:05–04:16 | Kết thúc | AI: trực tiếp. Quy tắc xác lập số tiền; con người chịu trách nhiệm.<br>Xem README → Testing để tái hiện bốn hồ sơ. | Thẻ kết: thật / mô phỏng, nguồn AI và nơi đọc tài liệu. | Trình diễn · phạm vi và khả năng tái hiện. |

**Quay lại:** từ gốc repo, chạy `python -B scripts/record_demo.py` (Python Playwright có bộ ghi video, Microsoft Edge, Node, Git, ffmpeg/ffprobe). Ba cổng 38100/38000/38080 phải trống. Recorder dùng DB tạm; thử cache trên DB mới, vô hiệu mạng nhà cung cấp khi thử cache, chỉ gọi là phát lại nếu toàn bộ đầu ra cần có đều trúng. Nếu không, khởi động lại sạch với AI trực tiếp. Không sao chép tệp cấu hình bí mật.

Để khớp chính xác commit nộp, chạy trên cây `src/` sạch tại commit đó. Ảnh QA lấy ở giây 5, 15, 25…; không ghi dữ liệu người mua vào storyboard.
