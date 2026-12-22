# Đọc lại một vùng hợp đồng bằng Gemma trên Cloudflare

Ngày 20/12/2026, trên trang 2 của [PDF giả lập](../examples/policy/contract-mixed-demo.pdf), Tesseract đọc nhầm “vận chuyển” thành “vận chuyễn”. [Bộ đọc thứ hai chạy cục bộ](second-reader.md) và Gemma đều đọc đúng cụm từ này. **Kế toán vẫn phải đối chiếu với ảnh gốc.** Trong phép thử đọc cả trang, Gemma bỏ sót hoặc đọc sai cụm từ về bàn giao trên 6 trong 12 ảnh.

## Kế toán kiểm tra một dòng

Trong **Nguồn dữ liệu → Hợp đồng**, mở bản chỉnh sửa, chọn dòng trên trang quét và nhìn vùng được tô sáng trên PDF gốc. Khi được phép gửi ảnh vùng đó ra ngoài, bấm **Đọc vùng qua Cloudflare**. Chọn **Dùng cách đọc Gemma** nếu đúng hoặc tự sửa rồi bấm **Đã kiểm tra vùng này**. Nếu máy đọc bỏ sót một dòng hoặc cắt mất chữ, phải rà lại cả trang.

![Trang 2 trên Edge với ảnh gốc, dòng đã chọn và cách đọc của Gemma](screens/cloudflare-ocr-desktop.png)

Hai lượt chạy trên Edge với cùng một dòng của PDF mẫu trả về `disagree` sau khoảng **2,77 giây** và **2,37 giây**, tính từ lúc bấm đến lúc kiểm tra giao diện. Cả hai giữ nguyên ô đang sửa cho tới khi người dùng chọn cách đọc Gemma. Sau đó hệ thống lưu nháp và vẫn khóa nút chuyển rà soát khi chưa đủ xác nhận. Cửa sổ đối chiếu không tràn ngang ở chiều rộng 390 và 320 px. [Xem ảnh ở 390 px](screens/cloudflare-ocr-mobile-390.png).

Hai lượt này kiểm chứng thao tác với một dòng. Chúng chưa đo độ chính xác trên nhiều vùng, thời gian xử lý cả hợp đồng hay tỷ lệ sai sau khi con người rà soát.

## Đọc toàn trang trên 16 ảnh giả lập

[Chương trình đo](../../scripts/benchmark_cloudflare_ocr.py) tạo PDF một trang cho từng ảnh. Tesseract đọc PDF cục bộ, Gemma nhận đúng ảnh JPEG nhúng trong PDF. Chỉ chương trình đo gửi ảnh toàn trang. [Dữ liệu kết quả](cloudflare-ocr-results.json) ghi điểm, thời gian và SHA-256 của từng ảnh. Khi tạo lại ngoại tuyến, cả 16 mã băm đều khớp. Mỗi ảnh được chấm một lượt cho mỗi bộ đọc.

### Hai phụ lục, mỗi mẫu có sáu biến thể

[Bộ mẫu in](../../scripts/ocr_print_fixtures.py) gồm bản quét, mô phỏng ảnh điện thoại, bóng tối, ảnh thu nhỏ, nghiêng 3° và xoay 90°. Mỗi trang chấm tám mục gồm mã hợp đồng, ngày hiệu lực, tỷ lệ phí, số tiền, lịch chuyển tiền, thời hạn, mốc tính hạn và cụm từ về bàn giao.

| Cách đọc | Mục khớp trên 96 | Số phép sửa trên 7.536 ký tự | Thời gian trung vị mỗi ảnh |
|---|---:|---:|---:|
| Tesseract | 81 | 110 (1,46%) | 1,79 giây |
| Tesseract nếu áp dụng hết [gợi ý chính tả](../../src/backend/policy_intake/transcription.py) | 91 | 79 (1,05%) | Không đo riêng |
| Gemma 26B trên Cloudflare | 89 | 50 (0,66%) | 6,25 giây |

Điểm mục chỉ kiểm tra chuỗi kỳ vọng có xuất hiện ở đâu đó trên trang. Một ngày đúng ở điều khoản khác vẫn có thể được tính điểm. Số phép sửa là khoảng cách Levenshtein sau khi chuẩn hóa Unicode NFC, chữ thường và khoảng trắng. Dù tổng lỗi ký tự thấp, Gemma vẫn trượt ngày hiệu lực trên ảnh `B-sideways`. Hàng gợi ý giả định người dùng chấp nhận tất cả gợi ý. Giao diện để người dùng tự chọn.

### Bốn bảng kiểm tra riêng, chấm theo nguyên dòng

[Bộ bảng tiếng Việt](../../scripts/ocr_holdout.py) thử số âm, ngày đảo tháng, dấu tiếng Việt, câu phủ định và số gần giống nhau. Mỗi dòng dữ liệu phải giữ đủ giá trị đúng thứ tự cột sau chuẩn hóa và bỏ ký hiệu ngăn cột Markdown. Điểm bỏ qua tiêu đề và thứ tự giữa các dòng. Một dòng đọc được chỉ được dùng để tính điểm một lần.

| Bảng | Tesseract | Gemma 26B |
|---|---:|---:|
| Điều chỉnh phí | 6/6 | 6/6 |
| Điều kiện cũ và mới, gồm “hoàn” và “hoãn” | 0/8 | 8/8 |
| Điều khoản tra soát | 8/8 | 8/8 |
| Số dư từng lô | 0/8 | 8/8 |
| **Tổng** | **14/30** | **30/30** |

Gợi ý chính tả giữ nguyên 14/30 dòng. Thời gian trung vị mỗi bảng là 2,64 giây với Tesseract và 6,12 giây với Gemma. Một dòng ghép sai cột có thể trượt dù từng chữ đúng. **30/30 chỉ đúng với bốn bảng giả lập này.** Chưa đánh giá hợp đồng khách hàng, chữ viết tay hay việc ghép tọa độ ô khi đọc qua giao diện.

## Điều kiện gửi ảnh và xử lý lỗi

- Cấu hình máy chủ cần `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` và `GEMMA_MODEL_ID=@cf/google/gemma-4-26b-a4b-it`. Khi đủ cấu hình, để trống `FINORA_OCR_CLOUDFLARE` hoặc đặt `1` sẽ cho phép đọc vùng. Đặt `0` để tắt. Giữ khóa trên máy chủ. Xem [tài liệu mô hình của Cloudflare](https://developers.cloudflare.com/workers-ai/models/gemma-4-26b-a4b-it/).
- [API đối chiếu](../submission/api-spec.md#nguồn-chính-sách-của-một-cửa-hàng) kiểm quyền, cửa hàng, bản chốt, phiên bản và SHA-256. Máy chủ lấy tọa độ vùng từ bản lưu, tự cắt ảnh và chỉ gửi ảnh JPEG của vùng kèm chỉ dẫn cố định. Không gửi cả PDF, bản chép hay đáp án. Kết quả không tự xác nhận, sửa hợp đồng, thay biểu phí hoặc thời hạn.
- [Bộ lọc](../../src/backend/policy_intake/cloudflare_ocr.py) kiểm chữ đã lưu và kết quả trả về, chặn một số dấu hiệu thông tin cá nhân, chỉ dẫn lạ, nội dung nhiều dòng hoặc quá 1.600 ký tự. **Ảnh vẫn có thể chứa thông tin nhạy cảm mà OCR bỏ sót.** Chỉ dùng khi được phép chuyển ảnh đó đến Cloudflare. Nếu không, rà tại chỗ với PDF gốc.
- Mỗi tiến trình xử lý tối đa hai lượt đọc vùng cùng lúc. Yêu cầu dùng thời gian chờ 15 giây và tối đa 512 token đầu ra. Nếu bộ đọc bận, lỗi, phản hồi vượt 512.000 byte hoặc bị cắt ngắn thì không đưa ra cách đọc. [Kiểm thử API](../../tests/backend/api/test_policy_originals.py) và [kiểm thử bộ đọc](../../tests/backend/unit/test_cloudflare_ocr.py) dùng phản hồi giả lập, bao gồm mất quyền giữa chừng và thay PDF.

## Chạy lại phép đo

Đọc [JSON đã lưu](cloudflare-ocr-results.json) để xem kết quả ngoại tuyến. Khi được phép gọi dịch vụ, dùng môi trường đã cài OCR tiếng Việt, Pillow, OpenCV, NumPy, RapidFuzz và phông Times New Roman, Arial. Chạy `python -B scripts/benchmark_cloudflare_ocr.py --live` từ thư mục dự án. Lệnh này gửi 16 ảnh giả lập tới Cloudflare, có thể phát sinh phí và ghi kết quả mới vào `.cache/cloudflare-ocr/results.json`. So mã băm trước khi so điểm nếu thay phông hoặc thư viện dựng ảnh.
