# Chủ cửa hàng, chủ chuỗi và đối chiếu số liệu

Ngày 20/12/2026. Đây là nhận xét của trợ lý đóng vai trên dữ liệu mẫu. Các bước kiểm tra chạy với dịch vụ API, cơ sở dữ liệu tạm và trình duyệt cục bộ. Chưa có phản hồi của người dùng thực hay giao dịch với đối tác.

## Cải tiến vận hành trên bản hiện tại

Chủ cửa hàng xem [vấn đề tài chính, nguyên nhân và lợi ích của phương án](vpbank-fee-comparison.md). Màn này đã bỏ thao tác giao việc. API và phần theo dõi của kế toán vẫn hỗ trợ công việc đã giao. Phần B02 dưới đây ghi lại lần kiểm tra giao diện cũ.

## Chủ cửa hàng · B02 · Lần kiểm tra trước khi đổi giao diện

Tôi cần biết việc nào cần làm ngay, ai nhận và khi nào phải xong. Tại MCH-018, phần cải tiến kênh WEB cho thấy hai lô OnePay STL-00295 và STL-00877 cần rà 70.000 đ. Tôi chọn Nguyễn Thu Mai và hạn nội bộ 05/12/2026 ngay trên việc này, tải lại trang và kiểm tra lại tên cùng hạn. Trong phiên riêng của Mai, **Theo dõi** hiện nội dung, mã lô và hạn. Việc tổng quát của từng kênh cũng giao được khi chưa có khoản chênh lệch cụ thể.

- Chủ có thể tự nhận hoặc chọn một kế toán thuộc cửa hàng. Mốc hạn sớm nhất là ngày chốt của bộ dữ liệu. Chuyển người nhận thì việc biến mất khỏi danh sách người trước.
- Hai yêu cầu ghi cùng phiên bản trả về 200 và 409. Kế toán không tự giao lại. Hệ thống báo cần kiểm tra lại nếu nguồn hoặc việc đã khác.
- Giao việc không thay đổi cách thu, không bắt đầu thử nghiệm hay ký hồ sơ. Chủ phải chọn phương án và xác nhận ngày bắt đầu riêng ở **Kết quả thực tế**.

Sau khi chủ xác nhận, lần nhập nguồn mới thành công phát `NewMonitoringData` cho thử nghiệm đang chạy. Kiểm tra MCH-011, TIKTOK, ESCROW, hai kỳ 14 ngày từ mốc 07/11/2026. Một lần nhập rồi gửi lại chỉ sinh một sự kiện và một bản so sánh. Khi giả lập mất kết nối lúc lưu kết quả, giao dịch nguồn vẫn hoàn tất và lần đọc tiếp theo khôi phục bản so sánh. Tạm dừng rồi nhập tiếp không sinh phép đo mới. Dữ liệu ít hơn ngưỡng mẫu chưa đủ để kết luận hiệu quả. Phạm vi tự cập nhật là nguồn nhập đã xác nhận qua luồng nhập liệu của Finora.

Tôi cũng thử từ giao diện kênh WEB của MCH-011. Sau khi lưu phương án, màn hình vẫn yêu cầu chọn ngày và xác nhận riêng. Tôi xác nhận mốc 07/11, nhập thêm dòng sao kê BB-900 rồi mở lại phương án. Giao diện cho biết vừa cập nhật từ nguồn mới, hiển thị hai đơn kỳ trước và bốn đơn kỳ sau. Cột thay đổi ghi **Chưa đủ dữ liệu** với ngưỡng năm đơn mỗi kỳ.

## Chuyên gia BI · J04

Mở **Sao kê · Tổng tiền vào** của MCH-011 ở kỳ 90 ngày để thấy giao dịch ngày 29/09/2026. Chọn ghi Có BNK-000518 thuộc lô STL-00513 cùng đơn ORD-00655 vẫn được **131.100 đ**. Chọn riêng đơn chỉ lấy phần phân bổ ròng. Khi chọn cả lô, phần đã thuộc lô không tính thêm. Chuyển kỳ rồi quay lại xóa lựa chọn cũ. Kỳ 28, 7, 1 rồi 28 ngày khôi phục đúng tập dòng ban đầu.

Chỉ cho chọn đơn nếu quan hệ ghi Có với lô là duy nhất, số ròng khớp tiêu đề và toàn bộ dòng chi tiết có phân bổ khớp. Dòng theo kỳ được tách khỏi đơn. Trường hợp thiếu hoặc lặp liên kết vẫn giữ ghi Có gốc, ẩn phép cộng chi tiết. Mã đơn giống nhau ở hai cửa hàng không làm mất phần phân bổ của một bên.

## Giám khảo nghiệp vụ · J02

Tiêu chí của tôi là một lỗi cùng lô không tự biến thành tái diễn khi kế toán mở thêm hồ sơ. Cùng loại lỗi, bên chịu trách nhiệm và bước xử lý trong cửa sổ 30 ngày, hai mã hồ sơ cùng lô STL-00295 chỉ tạo một sự cố. Thêm STL-00877, kết quả là **hai sự cố, ba hồ sơ, 70.000 đ** ngay cả khi phát lại dữ liệu. Các hồ sơ và mã lô vẫn tra được. Nếu lô có thêm một khoản ảnh hưởng độc lập, tiền tăng theo khoản đó nhưng số sự cố giữ nguyên. Khi thiếu liên kết lô, hệ thống chỉ có thể nhóm theo mã hồ sơ.

## Chủ chuỗi · P04

Tôi mở cùng bước ký lần hai trong hai phiên đăng nhập độc lập. Hai phiên HTTP trên cùng máy mô phỏng hai thiết bị. Kế toán dùng phiên thứ ba. Dữ liệu tổng hợp MCH-901, ORD-80007 có hai lần thu qua VNPAY ở hai phía mốc 16/09. Bản biểu phí giả lập đã chuẩn hóa đổi từ 88 sang 100 điểm cơ bản. Phí dự kiến theo hợp đồng là 8.193 đ và 9.310 đ, giữ nguyên phí thực thu. Đây là phép thử công bố biểu phí ở tầng đối soát, không kiểm tra nhận dạng tài liệu.

Ba kịch bản gồm cho bốn thao tác chạy đồng thời, ký rồi bàn giao trước hai cập nhật, và công bố phí trước khi ký. Trong cả ba, tối đa một chữ ký bước hai được ghi. Yêu cầu ký cũ bị chặn sau cập nhật. Bản xem trước hoàn cũ phải làm mới nếu gặp xung đột. Khoản hoàn 300.000 đ chỉ ghi một lần, còn 631.000 đ. Sau khi nhận thông báo chờ hoàn phần còn lại, khởi tạo lại dịch vụ vẫn cho phép yêu cầu thêm **0 đ**. Không bàn giao hai lần và dữ liệu MCH-902 giữ nguyên.

## Độ lặp lại của C07

Chạy hai cặp tắt và bật AI trên cùng bản MCH-901 tổng hợp, tạo kho trạng thái mới mỗi lượt. Bật AI dùng `cx/gpt-6.1-terra` và bước kiểm tra quyết định ở chế độ bắt buộc.

| Lượt | Tắt AI | Bật AI | Phản hồi khi bật | Quyết định POS và WEB |
| --- | ---: | ---: | ---: | --- |
| 1 | 0,14 giây | 27,83 giây | 4/4 | Giữ cả hai |
| 2 | 0,06 giây | 26,04 giây | 4/4 | Giữ cả hai |

Cả bốn kết quả kênh khi bật AI có nguồn AI, hoàn tất và qua bước kiểm tra. Danh sách việc giữ nguyên ở cả bốn lượt. POS có VietQR 3.155.001 đ cần đối chiếu, WEB không có khoản ưu tiên. Thời gian trên đo xử lý khuyến nghị của hệ thống, chưa đo thời gian hay độ chính xác quyết định của kế toán.

## Chạy lại

Chạy từ thư mục dự án trong PowerShell. Lệnh cuối dùng dịch vụ AI thật với dữ liệu tổng hợp và cần cấu hình sẵn.

```powershell
$env:PYTHONPATH = 'src'
python -B -m pytest -q tests/backend/api/test_review_work.py tests/backend/api/test_fee_refund_race.py tests/backend/api/test_owner_bank_credits.py tests/backend/knowledge/test_domain.py tests/backend/api/test_strategy_trials.py
node --test tests/frontend/followup.test.mjs tests/frontend/owner-feedback.test.mjs
python -B tests/frontend/owner-feedback-browser.py
python -B scripts/merchant_scenarios/owner_repeat.py
```

Đã chạy luồng giao việc và chọn lô trên trình duyệt với chiều rộng 1.366, 390 và 320 px. Không phát hiện tràn ngang ở các kích thước đã kiểm tra. Phiên kế toán riêng kiểm tra ở 390 px.

## Giám khảo thuyết trình và đầu tư · DOC01, DOC02

**Trang 2.** Tôi đối chiếu nhãn và tỷ lệ của [BRD §04, nguồn N18](../brd/brd.md) với BRD Word, biểu đồ PowerPoint, bảng Excel nhúng và ba thanh trong bản HTML đã xuất. Thiếu chứng từ nền tảng 53%, thiếu quy trình kiểm soát hoàn và chiết khấu 47%, không đối chiếu được doanh thu hai sàn 42%. Cùng mẫu khảo sát 80 SME, các nhóm có thể trùng nhau. Công cụ đọc tự động từng cặp nhãn và tỷ lệ từ BRD, kiểm tra bảng nhúng, dữ liệu hiển thị và độ dài thanh. Công cụ báo lỗi khi các bản lệch nhau, giữ nguyên tệp nộp. Chưa tự nhập từ PDF tạp chí hay cập nhật tệp PowerPoint.

[Trình dựng HTML](../submission/deck/build.py) lấy trực tiếp ba tỷ lệ từ đoạn N18 của BRD Markdown rồi tính chiều dài thanh và vị trí nhãn. Nếu thiếu nguồn, trình dựng dừng. Khi thử thay 47% thành 45,5% trong bộ nhớ, thanh tương ứng giảm từ 442 xuống 428 px. Dựng lại cả 10 trang vào thư mục tạm từ BRD thật cho nội dung khớp HTML nộp sau khi chuẩn hóa dấu xuống dòng.

Khi trình chiếu HTML bằng Edge ở 1.280 × 720 và 1.920 × 1.080, không thấy chữ vượt khung. Nhãn biểu đồ tương ứng 21 và 31,5 px, số phần trăm 28 và 42 px. Chữ nhỏ nhất 14 và 21 px nằm ở nguồn trích dẫn. Chưa xác nhận người thật ở hàng ghế cuối nhìn rõ trên máy chiếu.

**Trang 10 và BRD.** Giả sử đủ mẫu và an toàn, giảm 19% thời gian trung vị cho 100 đơn, dùng lại 60% giờ giải phóng và độ đúng giữ nguyên **vẫn chưa đạt** vì thiếu một điểm phần trăm so với ngưỡng 20%. BRD Word và Markdown nêu thẳng ca này. Hai bản slide ghi điều kiện đồng thời, công cụ áp ca thử vào ngưỡng đọc từ từng bản. Đạt đúng 20% và 50% khi độ đúng giữ nguyên mới đủ tiếp tục kiểm chứng. Mở rộng còn phụ thuộc điều kiện tài chính.

```powershell
python -B scripts/check_submission.py --screen
python -B -m pytest -q tests/frontend/test_submission_review.py
```
