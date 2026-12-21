# Ngăn ngừa và cải tiến · Độ trễ cho chủ cửa hàng

Ngày 20/12/2026. Hai cửa hàng giả lập MCH-011 và MCH-018 dùng cùng mốc chốt 02/12/2026. Các bảng dưới đây tính thời gian HTTP đến khi đọc xong dữ liệu cần hiển thị. Hai lượt đo trên Edge tính thêm thời gian mở trang. Chưa đo thời gian chủ cửa hàng ra quyết định.

**Chủ cửa hàng có thể đọc bản sơ bộ theo luật trong khoảng 0,6 giây.** Bản cũ trả số liệu kênh nhanh hơn ở lượt mở đầu, nhưng danh sách khuyến nghị trống. Khi cần tư vấn AI đầy đủ, bản mới xử lý đồng thời các kênh. Bấm tính trực tiếp giảm 60,0% thời gian chờ ở MCH-011 và 29,9% ở MCH-018 trong lần đo này.

## Thời gian chờ tính bằng giây

| Thao tác | MCH-011 trước | MCH-011 sau | MCH-018 trước | MCH-018 sau |
| --- | ---: | ---: | ---: | ---: |
| Mở bảng lần đầu khi chưa lưu khuyến nghị | 0,230 · 0 kênh có gợi ý | **0,600 · 3 kênh có gợi ý** | 0,298 · 0 kênh có gợi ý | **0,566 · 2 kênh có gợi ý** |
| Tính trực tiếp toàn bộ C07 trên dữ liệu chưa có kết quả | 39,353 | **15,728** | 26,626 | **18,671** |
| Mở bảng khi vừa tính xong | 0,200 | 0,378 | 0,285 | 0,272 |
| Mở lại bảng, trung vị 3 lượt | 0,136 | 0,232 | 0,254 | 0,181 |
| Bấm tính lại cùng đầu vào | 0,104 | 0,140 | 0,075 | 0,218 |
| Hỏi tư vấn riêng lần đầu | 13,031 | 13,117 | 14,516 | 14,999 |
| Lặp lại đúng câu hỏi và phiên cửa hàng | 14,307 | **0,222** | 13,078 | **0,237** |

**Gọi lại tư vấn riêng** giảm lần lượt 98,4% và 98,2% thời gian so với lượt lặp trên bản cũ. Cả hai lượt lặp bản mới giữ nguyên nội dung đã qua kiểm tra. Lần hỏi đầu vẫn mất 13–15 giây. Một số lượt đọc lại bảng và bấm tính lại cùng đầu vào chậm hơn bản cũ, dù không gọi mô hình ở cả hai phiên bản.

### Đọc trước trong lúc AI đang tính

Đo độc lập với lần bấm tính trực tiếp, trên cơ sở dữ liệu mới. Sau lần mở đầu, gửi thêm hai GET khuyến nghị đồng thời cho mỗi cửa hàng, rồi kiểm tra trạng thái mỗi 0,5 giây và tải bản đầy đủ khi sẵn sàng. Hai GET bổ sung đều thấy bản sơ bộ, cùng bản chốt dữ liệu. Không tạo thêm một loạt yêu cầu mô hình.

| Cửa hàng | Mở lần đầu | Hai GET tiếp theo | Thấy đủ bản AI từ lúc mở | Terra / Gemini trong cả lượt |
| --- | ---: | ---: | ---: | ---: |
| MCH-011 | 0,600 | 0,360 và 0,351 | 17,650 | 3 / 3 |
| MCH-018 | 0,566 | 0,353 và 0,355 | 14,835 | 2 / 2 |

Ba lần đọc đầu đều có `preview=true`, `preparing=true`, `retryable=false` và `version=null`. Sau khi AI xong, cả ba cờ đều tắt và phiên có giá trị 1. Ở MCH-011, kênh WEB chuyển từ gợi ý sơ bộ thử điều chỉnh quy trình sang khuyến nghị giữ nguyên. Vì vậy bản sơ bộ chỉ dùng để xem. Thời gian thấy đủ kết quả phụ thuộc nhịp kiểm tra trạng thái. Thời gian trong bảng này đã bao gồm lúc xem bản sơ bộ.

### Kiểm tra trên trình duyệt Edge

Hai lượt mở trang kế hoạch Shopee của MCH-011 trên Edge cho thấy nhãn **Xem trước theo quy tắc** sau **1,29 giây** và **1,06 giây**. Đồng hồ chạy từ ngay trước khi điều hướng đến khi thông báo xem trước hiển thị. Hai lượt này đo riêng với thao tác mở trang, nên không cộng các số đó với thời gian HTTP.

Khi quay lại trang, người kiểm tra thấy đề xuất AI và mục giao việc. Các mốc 30,95 giây và 23,96 giây trong `.cache/cloudflare-ocr/live.log` và `live2.log` chỉ ghi lúc quay lại kiểm tra. Không thể suy ra AI hoàn tất lúc nào từ hai mốc đó.

## Kiểm tra nội dung

- Mỗi lần tính đầy đủ qua POST, bản cũ và bản mới đều nhận 5 phản hồi Terra và 5 phản hồi Gemini trên 5 kênh. Cả 5 kết quả ghi nguồn `ai`, kiểm tra độc lập đều đạt. Lượt mở bảng chạy nền riêng cũng đạt 5/5. Bản sơ bộ có nguồn `fallback` theo luật. Mỗi cửa hàng chỉ gọi một lần Terra và một lần Gemini cho lần tư vấn riêng đầu tiên. Lượt lặp từng gọi lại cả hai ở bản cũ, nay không có cuộc gọi nào.
- Cả ba lượt tính đầy đủ dùng cùng bản chốt cho từng cửa hàng. MCH-011 giữ Shopee, TikTok và WEB. MCH-018 giữ POS và thử điều chỉnh quy trình WEB. Đối chiếu 25 nhóm kênh, phương thức và đối tác với số liệu C02 không thấy khác biệt. Hành động đều thuộc tập được phép. Phân khúc được chọn, điều kiện, số tiền, liên kết kịch bản và căn cứ so sánh VPBank đều giống bản cũ.
- MCH-011 có dấu hiệu dùng biểu phí cũ ở hai lô STL-00934 và STL-01251, chênh 4.264 đ trên ORD-01255 và ORD-01666. MCH-018 có dấu hiệu thiếu phí vận chuyển ở hai lô STL-00295 và STL-00877, chênh 70.000 đ trên ORD-00394 và ORD-01107. Các con số này là căn cứ rà soát, chưa xác nhận thu hồi.
- Đọc lại tư vấn riêng của MCH-011 cho thấy khoản chênh thu hộ J&T 1.723.585 đ được đề nghị đối chiếu. Khoản dư VNPAY 922.807 đ và TikTok 797.240 đ chưa được kết luận là tiền cần hoàn. Không thấy tuyên bố đã chuyển tiền, tự ký hay cam kết mức phí mới trong các câu đã kiểm. Mỗi phản hồi tư vấn có cờ lọc nội dung và kết quả kiểm độc lập đạt. Kiểm thêm một số cụm từ rủi ro và dữ liệu cá nhân đã biết không phát hiện vi phạm. Mẫu này chưa đủ bảo đảm mọi lời khuyên trong thực tế đều đúng.

**Giới hạn.** Mỗi cửa hàng có một lượt tạo mới cho mỗi đường đo. Đây là phép đo trên cùng máy với mô hình từ xa. Tốc độ mạng, hàng đợi mô hình và tác vụ chạy đồng thời có thể ảnh hưởng kết quả. Hai phép đo tư vấn riêng và tạo bảng dùng cơ sở dữ liệu độc lập nhưng có lúc chạy chồng thời gian. Chưa đo phân vị tải lớn hay giờ công của người dùng.

## Cách đo

- Máy đo khởi động máy chủ API và cơ sở dữ liệu riêng trên máy cục bộ, dùng phiên đăng nhập chủ doanh nghiệp. Mỗi lần chạy tạo một cơ sở dữ liệu tạm mới. Cả hai phiên bản dùng cùng dữ liệu tài chính đã tính xong trước khi bắt đầu bấm giờ.
- Trang này lấy số liệu kênh và khuyến nghị cùng lúc. Chương trình gửi hai yêu cầu GET song song cho `channels?view=owner` và `recommendations?view=owner`. Thời gian hiển thị được tính cho cả cặp. Có số liệu kênh nhưng danh sách khuyến nghị trống chưa được tính là có phương án để xem.
- POST `recommendations/run` đo cả thời gian sinh khuyến nghị C07 và kiểm tra nội dung. Đo thêm lần mở bảng khi có kết quả, một POST lặp nguyên đầu vào và trung vị của ba lượt GET tiếp theo.
- POST `owner-advice` là yêu cầu tư vấn riêng, dùng cùng nội dung “Giảm thời gian chờ và đối soát”, cùng cửa hàng và phiên dữ liệu trong hai lượt liên tiếp. Tách riêng số lần gửi và nhận phản hồi Terra `cx/gpt-6.1-terra` và Gemini `gemini-decision-2`. Chế độ kiểm bắt buộc là `enforce`.
- Dữ liệu đưa vào mô hình đã qua bộ lọc của Finora. Phép đo chỉ đếm sự kiện gửi và nhận. Không lưu đầu vào thô của mô hình, khóa truy cập hoặc cookie. Phản hồi API dùng để đối chiếu được giữ cục bộ trong `.cache/prevent-timing`.

## Chạy lại

Dùng PowerShell từ thư mục gốc dự án. Các lệnh `--live` gọi mô hình thật, có thể phát sinh chi phí. Chọn nhãn thư mục mới cho mỗi lần đo. Chương trình không ghi đè lần đo trước. Lệnh `--summarize` chỉ đọc phản hồi đã lưu và tính lại số liệu nguồn.

```powershell
$rev = '3c5ebd0a90fe91952b0ba8bcca204b33b815254e'
$base = '.cache/prevent-timing'
New-Item -ItemType Directory -Force "$base/old"
git archive --format=tar --output="$base/src.tar" $rev src
tar -xf "$base/src.tar" -C "$base/old"
$bench = 'scripts/benchmark_prevention_latency.py'
python -B $bench --source "$base/old/src" --operation baseline --label old-board --live
python -B $bench --source "$base/old/src" --operation advice --label old-advice --live
python -B $bench --operation post --label new-board --live
python -B $bench --operation preview --label new-preview --live
python -B $bench --operation advice --label new-advice --live
python -B $bench --source "$base/old/src" --label old-board --summarize
python -B $bench --source "$base/old/src" --label old-advice --summarize
python -B $bench --label new-board --summarize --compare old-board
python -B $bench --label new-preview --summarize --compare old-board
python -B $bench --label new-advice --summarize
```

Các nhãn đã đo trên máy này theo thứ tự là `before-live`, `before-advice`, `after-live`, `after-preview`, `after-advice`. Mã so sánh nằm ở [benchmark_prevention_latency.py](../../scripts/benchmark_prevention_latency.py). Các tệp trong thư mục tạm chỉ dùng để kiểm tra cục bộ.
