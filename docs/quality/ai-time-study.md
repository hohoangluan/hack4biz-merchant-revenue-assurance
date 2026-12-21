# Đo thời gian đối soát khi có gợi ý Finora

Ngày 20/12/2026 · Sáu hồ sơ giả lập · Bốn tác nhân đóng vai kế toán · 24 lượt xử lý

**Khi đã có sẵn gợi ý, thời gian thao tác giảm 12,07 giây trên sáu hồ sơ so với tự đọc chứng từ, tương đương 28,3%.** Cả hai cách cùng đạt 6/6 câu đúng. Nếu phải chờ Finora tạo gợi ý tại chỗ, thời gian hệ thống lớn hơn phần thao tác tiết kiệm được. Đây là số đo của tác nhân mô phỏng. Chưa có số đo từ người làm kế toán.

Tính bình quân cho một hồ sơ ở cặp C/D, **30,62 giây chia 6 là 5,10 giây** khi gợi ý đã sẵn, so với **7,11 giây** khi chỉ đọc chứng từ (42,68 giây cho sáu hồ sơ). Phép đo riêng về [thời gian mở màn hình Ngăn ngừa và cải tiến](prevention-latency.md) tách thời điểm thấy bản sơ bộ theo luật khỏi thời điểm có đủ khuyến nghị AI.

## Tách lợi ích của gợi ý khỏi lợi ích riêng của AI

Mỗi cặp làm cùng sáu hồ sơ. Mỗi người đọc nhận ba hồ sơ bật AI và ba hồ sơ đối chứng. Với từng hồ sơ, hai người nhận hai chế độ khác nhau. A và B so sánh với phần giải thích dựa trên luật của Finora. C và D so sánh với màn hình chỉ có thông tin đơn và danh sách chứng từ. Hai cặp dùng lại cùng sáu kết quả bật AI.

| Cặp và chế độ | Thao tác cho 6 hồ sơ | Lượt mở chứng từ | Trung vị thời gian đến lúc yêu cầu đúng chứng từ | Đúng cả 3 tiêu chí |
| --- | ---: | ---: | ---: | ---: |
| C/D · Chỉ chứng từ | 42,68 giây | 9 | 3,04 giây | 6/6 |
| C/D · Gợi ý AI | 30,62 giây | 6 | 2,50 giây | 6/6 |
| A/B · Giải thích theo luật | 45,13 giây | 8 | 3,07 giây | 6/6 |
| A/B · Gợi ý AI | 38,54 giây | 7 | 2,94 giây | 6/6 |

**So với chứng từ gốc**, mức giảm trung vị theo cặp là 1,07 giây. Cả sáu chênh lệch đều dương, nhưng R05 chỉ lệch 0,004 giây, xem như ngang nhau. Thử bỏ lần lượt từng hồ sơ, mức giảm tổng thời gian trên năm hồ sơ còn lại dao động từ 18,7% đến 32,3%.

**So với luật**, tổng thời gian giảm 6,59 giây, tương đương 14,6%. Chỉ 2/6 ca nhanh hơn, trung vị chênh lệch theo cặp là âm 0,23 giây. Nếu bỏ riêng P06, năm ca còn lại chậm hơn 9,1% khi bật AI. Chưa thể kết luận AI luôn giúp xử lý nhanh hơn luật. Mức 28,3% bao gồm cả lợi ích của việc Finora tổng hợp dữ liệu.

## Từng hồ sơ

Đơn vị là giây. Hai cột C/D là cùng một cặp so sánh. Hai cột A/B là cặp còn lại. Cột cuối đo thời gian hệ thống tạo kết quả bật AI, gồm cả thời gian chờ nhà cung cấp.

| Ca | Nghiệp vụ | C/D chỉ chứng từ | C/D có AI | A/B theo luật | A/B có AI | Tạo gợi ý AI |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| P06 | Quét QR lặp sau khi đã thu đủ | 11,099 | 4,927 | 14,286 | 4,880 | 49,427 |
| C08 | COD vừa qua ân hạn | 5,207 | 4,850 | 5,522 | 5,917 | 54,130 |
| R05 | Khoản thu trùng đang được hoàn | 5,366 | 5,362 | 5,817 | 5,242 | 51,869 |
| R01 | Thu hai lần, chưa hoàn | 8,658 | 5,257 | 6,686 | 8,619 | 52,490 |
| C06 | COD quá hạn | 6,433 | 4,837 | 6,525 | 6,592 | 59,623 |
| R10 | Đơn hủy, lệnh hoàn đang chờ | 5,922 | 5,383 | 6,297 | 7,292 | 51,099 |

Ví dụ P06 có hai lần thu 300.000 đ và 500.000 đ đã đủ giá trị đơn. Giao dịch PAY-800014 thu thêm 500.000 đ. Cả hai người nhận gợi ý AI mở đúng PAY-800014 một lần. Cả hai người đối chứng mở đủ ba giao dịch. Chênh lệch thời gian tập trung ở số chứng từ cần xem thêm. Chọn đúng giao dịch để trình hoàn vẫn cần được kiểm tra trước khi ký.

## Thời gian hệ thống và tính đúng

Xem [phép đo riêng khi C03 đọc trước chứng từ](investigation-latency.md). Trung vị thời gian tạo gợi ý C03 và C05 ở hai lượt độc lập là 52,18 và 50,90 giây mỗi hồ sơ. Số 30,62 giây ở trên đo thao tác trên sáu hồ sơ khi gợi ý đã sẵn.

- Hệ thống chạy lại trên dữ liệu giả lập MCH-901, MCH-902 tại mốc 02/12/2026. Mỗi lượt dùng kho trạng thái riêng trong bộ nhớ. Đo từ lúc dựng hồ sơ, nạp tri thức, điều tra C03 đến khi có phương án C05 và phần giải thích hiển thị. Không tính bước tạo dữ liệu tài chính dùng chung. Hai tác vụ chạy song song mỗi đợt, lần lượt đo nhóm tắt và nhóm bật AI.
- Với Terra `cx/gpt-6.1-terra` và Gemini `gemini-decision-2` ở chế độ bắt buộc kiểm, có **49 phản hồi** trong sáu hồ sơ. Cả sáu qua hai bước kiểm. Bản cuối giữ nguyên văn giải thích C03 của AI ở 4/6 ca, dùng dữ kiện theo luật cho R05 và R10, giữ lý do C05 của AI ở 6/6 ca. Nhóm đối chứng tắt mô hình có 0 phản hồi. Đây là lượt chạy mới, tách khỏi [bài đọc mười hồ sơ trước đó](reader-trial/README.md).
- Trung vị thời gian tạo một hồ sơ là **52,18 giây khi bật AI** và **0,15 giây khi tắt**. Trung vị phần tăng theo cặp là 52,01 giây. Phép đo này bao gồm xử lý trong Finora và chờ mô hình, không tách riêng thời gian suy luận của nhà cung cấp.
- Nếu mỗi hồ sơ phải chờ tạo xong mới được đọc, cộng thời gian hệ thống với thời gian thao tác của từng lượt cho ra **349,25 giây so với 42,68 giây** ở C/D và **357,18 giây so với 46,02 giây** ở A/B. Đây là tổng chi phí thời gian theo từng hồ sơ, không phải thời gian chạy đồng hồ của một lô song song. Ở nhánh chỉ chứng từ, không có bước tạo gợi ý.
- [Đáp án nghiệp vụ](../../datasets/merchant-scenarios/expected.csv) và [mã chứng từ mục tiêu](../../scripts/merchant_scenarios/reader_trial.py) có trước lượt đo. Kết quả chỉ đúng khi khớp cả hành động, số tiền và chứng từ đã mở. R05 và R10 đòi hỏi chờ với đề nghị mới 0 đ. [Kiểm thử độc lập](../../tests/backend/evaluation/test_time_study.py) đối chiếu cả hành động, số tiền và số người phải duyệt của phương án hệ thống. Không tự động ký hoặc chuyển tiền.

## Cách bấm giờ và giới hạn

Các tác nhân đọc độc lập qua cùng một chương trình dòng lệnh, không nhận nhãn chế độ hay đáp án. Người đọc có thể nhận ra phiếu chỉ có chứng từ. Mỗi người thấy từng hồ sơ một lần. Thứ tự được cố định từ trước và luân phiên chế độ, có đổi thứ tự giữa các người đọc. Không có khoảng chờ nhân tạo. Người đọc được yêu cầu mở ít chứng từ nhất đủ để quyết định, bắt buộc mở chứng từ dùng làm căn cứ.

Đồng hồ đơn điệu `perf_counter_ns` chạy từ lúc chương trình chuẩn bị xuất hồ sơ đến khi nhận lệnh nộp hợp lệ. Thời gian này gồm thời gian tác nhân đọc, chọn lệnh, gọi công cụ và khởi động tiến trình. Thời gian tìm chứng từ dừng khi nhận lệnh mở mã mục tiêu lần đầu. Sai số điều phối có thể lớn hơn những chênh lệch nhỏ. Không đo thời gian gõ phím, ký duyệt, đối tác trả lời hay nhân viên thực hiện trên web.

Tỷ lệ giảm bằng tổng thời gian đối chứng trừ tổng thời gian có AI, chia cho tổng thời gian đối chứng. Tính trên số chưa làm tròn và giữ toàn bộ lượt. Chênh lệch chính xác là 0 điểm phần trăm ở cả hai cặp. Mẫu nhỏ, các lượt dùng chung dữ liệu và mỗi chế độ chỉ được đọc một lần cho mỗi ca trong mỗi cặp. Không quy đổi kết quả thành giờ công, ROI hoặc cam kết cho cửa hàng. Bước kiểm tiếp theo là phân phiếu A/B cho kế toán thật theo [quy trình đo với người tham gia](reader-trial/README.md).

## Kiểm chứng lại

Mở [đầu vào và trạng thái kiểm](ai-time-study/generation.json), câu trả lời ẩn danh [A](ai-time-study/answers-A.json), [B](ai-time-study/answers-B.json), [C](ai-time-study/answers-C.json), [D](ai-time-study/answers-D.json) và [kết quả từng cặp](ai-time-study/results.json). Chấm lại tại thư mục gốc bằng hai lệnh dưới đây. Không cần kết nối mô hình.

```powershell
python -B -m scripts.merchant_scenarios.time_study --folder docs/quality/ai-time-study --score
python -B -m pytest -q tests/backend/evaluation/test_time_study.py
```

Để lặp bài đọc với cùng gợi ý, tạo thư mục mới và chỉ sao chép đầu vào. Dùng một người đọc độc lập cho mỗi chữ A, B, C, D. Mỗi người chỉ chạy lệnh của mình. Dùng `open CODE` để mở một chứng từ, `submit ACTION AMOUNT CODE` để nộp và nhận hồ sơ kế tiếp. Chọn `refund` cho khoản trình hoàn, `claim` cho COD quá hạn theo số sau phí, `wait` cho khoản hoàn đang chờ, `clear` khi khớp, `verify` khi cần xác minh phạt. Số tiền là đồng nguyên, không có dấu phân cách. Khi chờ hoặc chỉ xác minh, ghi 0.

```powershell
$trial = New-Item -ItemType Directory -Path ".cache/timing-$([guid]::NewGuid())"
Copy-Item docs/quality/ai-time-study/generation.json $trial.FullName
python -B -m scripts.merchant_scenarios.time_study --folder $trial.FullName --prepare
python -B scripts/merchant_scenarios/timed_reader.py --folder $trial.FullName A start
# Tiếp tục với A open CODE, rồi A submit ACTION AMOUNT CODE. Lặp riêng từng phiếu B, C và D.
python -B -m scripts.merchant_scenarios.time_study --folder $trial.FullName --score
```

Để đo lại cả thời gian tạo mới, chọn thư mục trống khác và dùng `--measure-live` thay cho hai bước sao chép và `--prepare`. Lệnh này gọi hai nhà cung cấp đã cấu hình trên dữ liệu giả lập, có thể phát sinh chi phí và trả kết quả khác. Sau khi đủ bốn phiếu, tùy chọn `--export` kèm đường dẫn thư mục mới sẽ lưu bằng chứng đã bỏ mốc đồng hồ nội bộ.
