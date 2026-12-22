# Hai lượt đọc độc lập cho vùng chữ trên hợp đồng quét

Ngày 20/12/2026, hai bộ nhận dạng đọc được cả 19 vùng trên trang quét của [hợp đồng giả lập](../examples/policy/contract-mixed-demo.pdf). **12 vùng trùng nhau và 7 vùng khác nhau**. Khi hai kết quả khác nhau, kế toán cần đối chiếu ảnh gốc. Kết quả thứ hai cũng có lỗi.

## Hai bộ đọc nhìn thấy gì

[Bộ đọc chính](../../src/backend/policy_catalog/pdf_reader.py) dùng Tesseract tiếng Việt trên trang quét. [Bộ đọc thứ hai](../../src/backend/policy_intake/second_reader.py) dùng [PP-OCRv5 được huấn luyện thêm cho tiếng Việt](https://huggingface.co/dekthedev/PP-OCRv5-mobile-rec-vi-synth-RK3588), bản ONNX chạy bằng CPU. Mỗi bộ tự nhận dạng ký tự. Tiến trình thứ hai nhận PDF gốc, số trang và tọa độ rồi dựng lại trang, cắt từng vùng và đọc từ điểm ảnh. Không chuyển kết quả của Tesseract, từ gợi ý, nội dung đã sửa hay thông tin đăng nhập cho tiến trình này. Không gửi hợp đồng qua mạng.

Hai lượt đọc dùng chung tọa độ do bước đầu cung cấp. Một dòng bị bỏ sót hoàn toàn hoặc bị cắt mất chữ ở bước này có thể không được phát hiện. Dòng xoay, chữ viết tay, vùng quá dài và ảnh mờ vẫn cần so với PDF gốc. Chưa đo độ chính xác trên hợp đồng của khách hàng.

## Đối chiếu bằng mắt trên trang 2

| Vị trí | Tesseract | PP-OCRv5 | Quan sát trên PDF |
| --- | --- | --- | --- |
| Đầu trang bên trái | MẪU ĐÓI SOÁT | MẪU ĐỐI SOÁT | MẪU ĐỐI SOÁT |
| Đầu trang bên phải | GIẢLẬP s 02/02 | GIẢ LẬP • 02/02 | GIẢ LẬP • 02 / 02 |
| Tiêu đề hợp đồng | HỢP ĐÒNG | HỢP ĐỒNG | HỢP ĐỒNG |
| Tên cửa hàng | Denim DustStudo | Denim Dust Studio | Denim Dust Studio |
| Hai dấu ngăn giữa các cột | `/ˆ` và `/` | `\|` và `\|` | Hai dấu `/` |
| Điều 3 | vận chuyễn | vận chuyển | vận chuyển |

Vùng tiêu đề bên phải cho thấy cả hai cách đọc có thể sai cùng lúc. Hai dấu ngăn cũng cho thấy rủi ro khi lấy toàn bộ nội dung từ bộ thứ hai. Dòng ngày `2026-09-01` xuất hiện hai lần ở các tọa độ khác nhau và được đọc đúng cả hai lần. Lượt đọc thứ hai mất khoảng 1,94 giây cho trang này, gồm khởi động tiến trình và nạp mô hình. Đây là thời gian quan sát tại một máy Windows với Python 3.13, chưa đo khi có nhiều người dùng đồng thời.

## Bài thử độc lập về số tiền và điều kiện

[Bài thử](../../tests/backend/policy_catalog/test_second_reader.py) tạo PDF ảnh từ bảy chuỗi biết trước, phông Arial cỡ 40, khung ảnh 1.200 × 1.600 pixel. Các chuỗi gồm phí 12.000 đồng, mã CTR-0033, ngày hiệu lực, chiết khấu 2,5%, điều kiện không quá 15 ngày, số dư 3.000.000 VND và hạn khiếu nại. So từng dòng nguyên văn, giữ dấu, số và dấu câu.

Tesseract đọc đúng 6/7 dòng. Một dòng bị sai dấu ở từ “chuyển”. PP-OCRv5 đọc đúng 7/7 dòng trên cùng tọa độ. Kết quả chỉ phản ánh bản in giả lập này. Tỷ lệ đồng thuận của hai bộ trên trang mẫu và số dòng khớp nhãn trên bản in là hai phép đo riêng.

Trong bài thử trang mẫu, văn bản đầu vào cho hàm soát lại bị cố tình thay bằng ngày sai. Kết quả vẫn khớp hai mốc trên ảnh. Các bài thử khác kiểm tra sai tọa độ, thiếu mô hình, hỏng tệp cùng kích thước, quá thời gian và trả thiếu vị trí.

## Cài một lần và chạy lại

Từ thư mục dự án, dùng cùng môi trường Python chạy dịch vụ.

```powershell
python -B scripts/setup_policy_ocr.py --install --download
python -B scripts/setup_second_ocr.py --install --download
python -B scripts/setup_second_ocr.py
python -B -m pytest -q -s tests/backend/policy_catalog/test_second_reader.py
```

Khi máy đã có thư viện và cần cài ngoại tuyến, dùng `python -B scripts/setup_second_ocr.py --source D:\Models\ocr-vi`. Thư mục nguồn phải chứa `ppocrv5_vi_rec.onnx` và `vi_dict.txt` từ [phiên bản đã ghim](https://huggingface.co/dekthedev/PP-OCRv5-mobile-rec-vi-synth-RK3588/tree/6bf8e49a3e20eefc3b1f719b49038d22cba57706). Trình cài xác minh kích thước và SHA-256 của cả hai tệp trước khi thay bản cũ. Mặc định lưu trong `~/.cache/finora/PP-OCRv5-mobile-rec-vi-synth-RK3588`. Có thể đặt `FINORA_SECOND_OCR_DIR` nếu tài khoản chạy dịch vụ dùng thư mục khác. Finora không tải mô hình trong lúc xử lý tài liệu.

Hai bài thử với mô hình thật sẽ báo bỏ qua nếu máy thiếu mô hình. Bài in cần phông Arial. Trên máy thử, bốn bài đều chạy và đạt khi dùng môi trường mặc định lẫn thư viện trong `var/policy-ocr/deps`.

## Khi chưa có kết quả

Từng vùng giữ đúng vị trí trong danh sách. Vùng không có tọa độ, quá nhỏ, rộng hơn 2.048 pixel sau khi đưa về chiều cao 48 pixel hoặc có điểm trung bình dưới 0,60 nhận trạng thái thiếu kết quả. Điểm này chỉ dùng để lọc lượt đọc yếu. Không dùng điểm để xác nhận số liệu.

Mỗi lượt xử lý tối đa một trang trong PDF 2 MB, 50 trang, tối đa 12 triệu điểm ảnh và 600 vùng. Mỗi tiến trình máy chủ chạy tối đa hai lượt song song. Sau 10 giây xử lý ảnh, bộ đọc giữ phần đã xong và để trống phần còn lại. Sau 15 giây tính cả khởi động, tiến trình bị dừng và cả lượt được xem là thiếu kết quả. Với nhiều trang, [bước soát lại](../../src/backend/policy_intake/document_review.py) ngừng bắt đầu lượt mới sau 19 giây. Nếu tệp mô hình sai, thiếu bộ đọc, hết lượt chạy hoặc số kết quả không khớp, mọi vùng tương ứng phải được soát bằng mắt. Luôn kiểm tra số tiền, ngày và điều kiện trước khi xác nhận.
