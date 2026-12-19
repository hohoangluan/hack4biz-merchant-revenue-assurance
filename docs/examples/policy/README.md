# Từ hợp đồng đến chứng từ cần kiểm tra

Trong Finora, chọn **Nguồn dữ liệu** ở cửa hàng đang làm việc. Mai và Hà cùng xem kho của Denim Dust Studio. Khi chủ thu quyền của kế toán, lần đọc tiếp theo của người đó bị chặn, kể cả tải bản gốc.

## Thử với hợp đồng

1. Dùng tài khoản kế toán Nguyễn Thu Mai, chọn **Denim Dust Studio** (`MCH-011`) rồi mở **Hợp đồng**.
2. Thả [phụ lục Shopee giả lập](contract-mixed-demo.pdf) vào ô tải lên. Không cần chọn đối tác, mã hợp đồng hay mô hình. Tệp chứa một trang chữ và một trang quét tiếng Việt.
3. Mở tài liệu để xem lại hoặc tải PDF gốc. Mã `CTR-0128` xác định hồ sơ. Nếu tệp thiếu mã và chưa xác định được duy nhất đối tác, Finora vẫn lưu bản gốc, ghi lý do và không dùng nó để thay đổi đề xuất.
4. Mở đơn `ORD-00655` trong **Đối soát → Hợp đồng**. Mỗi trích dẫn mở đúng trang và điều khoản tương ứng trong kho. Xác nhận điều khoản nhạy cảm chỉ dành cho chủ có quyền, khác người đưa tệp lên.

| Căn cứ từ bản mẫu | Finora dùng thế nào |
|---|---|
| Trang 1, Điều 1 và 2 | Đầu mối đối soát, mã đơn và biên bản bàn giao giúp chuẩn bị chứng từ khi đã khớp ngày, mã, trích dẫn và kiểm tra thủ tục. |
| Trang 2, Điều 3 | Mốc bàn giao cần chứng từ riêng. Giao cho khách sớm chưa xác minh được giờ bàn giao cho hãng. |
| Trang 2, Điều 4 | Đọc được thời lượng và sự kiện bắt đầu. Cần xác nhận độc lập trước khi đưa vào phụ lục có hiệu lực. |

Kho không tự thay đổi tiền hay thời hạn có hiệu lực. Một đoạn được đọc thành công vẫn có thể chỉ dùng để tham khảo. Nếu các điều khoản mâu thuẫn, hướng dẫn liên quan tạm dừng cho đến khi giải quyết xung đột. Nếu sau khi kiểm tra đã có đủ căn cứ, người có quyền lập phụ lục từ hồ sơ và trình duyệt.

**Thử tài liệu không theo mẫu.** [Mẫu giao nhận công khai của iLAW](https://i-law.vn/uploads/articles/66525/kd16-hop-dong-dich-vu-giao-nhan-1553156949.pdf) có bảy trang, chưa điền bên ký. Bản thử đọc được văn bản và giữ ở trạng thái chưa ghép. Đây là kiểm thử bố cục. Không suy ra doanh nghiệp đã ký mẫu đó.

**Hướng dẫn đối tác.** Mở **Tra cứu chính sách đối tác**, chọn hợp đồng có đối tác GHN hoặc GHTK rồi chọn một nguồn chính thức. Kết quả có URL, đoạn trích và dấu kiểm tra nội dung. Các địa chỉ đã cấu hình gồm [điều khoản GHN](https://ghn.vn/pages/dieu-khoan-su-dung-ghn), [bồi thường GHN](https://ghn.vn/pages/chinh-sach-boi-thuong-cua-ghn-moi) và [hỏi đáp GHTK](https://ghtk.vn/hoi-dap/). Hệ thống không gửi thông tin cửa hàng hay hợp đồng cho các trang này.

## Thử với bảng tính

Chọn **Dữ liệu** rồi thả tệp [Excel hoặc CSV](../merchant-import/README.md). Bảng đơn hàng tổng hợp từng đơn trong kỳ. Tìm `ORD-00373` để kiểm tra đơn có hai giao dịch. Bấm vào dòng để xem từng chứng từ. Chênh lệch chưa xác minh được hiển thị bằng dấu gạch ngang. Cột do doanh nghiệp tự định nghĩa không tham gia tính tiền.

## Cấu hình máy chạy

- Tại thư mục gốc, cài OCR tiếng Việt một lần bằng `python scripts/setup_policy_ocr.py --install --download`, sau đó chạy `python scripts/run_services.py`. Khi thiếu bộ OCR, bản lưu vẫn còn và ứng dụng báo trang chưa đọc được.
- Tối đa 2 MB mỗi tệp từ giao diện, 50 trang PDF, 10 trang cần OCR, 200.000 ký tự. Kho chỉ lập chỉ mục tối đa 40 đoạn mỗi tệp. Trích đoạn dài hơn giới hạn hoặc nghi chứa thông tin cá nhân có thể bị bỏ qua. Hãy kiểm tra PDF gốc nếu thiếu điều khoản.
- Trong phiên người dùng được cấp quyền, máy chủ xử lý trang tại chỗ. Với `FINORA_AI_MODE=live`, `AGENT_MODEL=cx/gpt-6.1-terra`, tối đa 12 thủ tục đủ điều kiện được đối chiếu trong một lượt bằng các nhãn chứng từ hoặc đầu mối chung. Tắt lượt kiểm này bằng `FINORA_POLICY_PROCEDURE_CHECKS=0`. Khi không có kết quả, nội dung chưa được tự xác minh. Gemini Decision 2 vẫn kiểm soát đề xuất trước khi ký.
- `FINORA_POLICY_REFRESH_HOURS=24` cho phép kiểm lại những URL đã đăng ký sau mỗi 24 giờ chạy liên tục. Mặc định lịch tắt. Chỉ bản thay đổi nội dung mới cần phiên bản mới.
- Bản gốc nằm trong `var/policy-contracts` hoặc `FINORA_CONTRACTS_DIR`, tách theo DB và cửa hàng. Bản thi dùng tài khoản mô phỏng và lưu tệp cục bộ. Chỉ dùng dữ liệu giả lập hay tài liệu công khai. Trước khi nhận hợp đồng thật cần xác thực doanh nghiệp, chính sách lưu giữ, mã hóa kho, kiểm soát truy xuất và khôi phục.
