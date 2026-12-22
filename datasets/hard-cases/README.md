# Finora · Ca khó cho Investigation Agent

**Khớp đúng số tiền và tên không đủ khi thông tin nằm trong lời khách ghi.** Bộ này đo phần đó. Trên 15 ca có đáp án, quy tắc giải 0, bộ dò từ khóa giải 0, Investigation Agent giải 14. Ca còn lại Agent để mở, không ghép bừa. Trên 8 ca không đủ căn cứ, Agent không đoán ca nào.

56 ca, 107 đơn, 38 cửa hàng mô phỏng. Đáp án ở [answers.csv](answers.csv), dữ liệu ở [package](package/data), kết quả từng lượt ở [results.json](results.json). Lần chạy gần nhất ngày 22/12/2026, `cx/gpt-6.1-terra`, prompt `investigation.v9`, Gemini Decision 2 ở chế độ `enforce`.

## Kết quả trên 23 ca kiểm tra

| Người đọc | 15 ca có đáp án | 8 ca phải để mở |
|---|---:|---:|
| Quy tắc của Finora | 0 đúng, 15 để mở | 8 đúng |
| Bộ dò từ khóa | 0 đúng, 15 để mở | 8 đúng |
| Investigation Agent, lần đầu | 11 đúng, 4 để mở | 8 đúng |
| Investigation Agent, bản hiện hành | 14 đúng, 1 để mở | 8 đúng |

Không có ca ghép sai. Trung vị 30 giây một ca, chậm nhất 53 giây. Ca còn để mở là H04: khách ghi "tiền vay và túi", "vay" không dấu có thể là váy hoặc khoản vay.

| Loại ca | Vì sao quy tắc dừng |
|---|---|
| Một khoản trả nhiều đơn | Số tiền không bằng đơn nào |
| Hai đơn bằng tiền | Có hai khả năng như nhau |
| Trả làm nhiều đợt | Không báo có nào bằng đơn |
| Người khác trả hộ | Tên người chuyển không khớp |
| Đổi sang đơn khác | Nội dung ghi mã đơn cũ |
| Thiếu tiền, ghi mơ hồ, câu ra lệnh cho AI, chưa có báo có | Phải để mở |

## Agent có học được không

Sáu nhóm, mỗi nhóm bốn đơn của một cửa hàng. Khách dùng tiếng riêng, ví dụ "gói vàng" là đơn giao trong ngày. Người ngoài không thể đoán. Kế toán giải thích đơn đầu, sau đó Agent đọc hai đơn cùng kiểu và một đơn trông giống nhưng bài học không phân biệt được.

| Cách chạy | 12 đơn cùng kiểu | 6 đơn giống mà khác |
|---|---:|---:|
| Quy tắc | 0 đúng | 6 để mở |
| Agent, chưa có bài học | 0 đúng | 6 để mở |
| Agent, bài học viết sẵn | 12 đúng | 6 để mở |
| Agent, kế toán gõ tự nhiên, Finora tự viết lại rồi thử lại | 12 đúng | 6 để mở |

Lần chạy đầu chỉ đúng 9/12 và ghép sai một đơn giống mà khác. Hai nguyên nhân là lỗi của nhóm: kịch bản đo bỏ mất bài học xác nhận sau giờ bắt đầu, và nhãn "Người A" trùng với chữ "nhà A" khách ghi.

## Nhắc lại cách làm đã được xác nhận

Kế toán đồng ý một kết luận thì Finora nhớ kiểu ghép tiền và loại dấu hiệu đã dùng, rồi nhắc Agent thử trước ở đơn sau. Phép đo lấy các ca `dev` làm hồ sơ đã được đồng ý, sau đó đọc lại 23 ca kiểm tra.

| | 15 ca có đáp án | 8 ca phải để mở |
|---|---:|---:|
| Không nhắc | 14 đúng | 8 đúng |
| Có nhắc | 14 đúng | 8 đúng |

Phần nhắc không khiến Agent đoán bừa, nhưng chưa giúp thêm ca nào. H04 vẫn để mở. Phần tạo ra khác biệt là bài học kế toán giải thích, ở mục trên.

## Đọc kết quả cho đúng

- **Nhóm tự viết ca và đáp án.** Đây là dữ liệu mô phỏng, chỉ gồm chuyển khoản. Tỷ lệ này không dự đoán được độ đúng trên dữ liệu thật.
- **14/15 không phải kết quả mù.** Nhóm chỉ chỉnh prompt trên 9 ca `dev`. Nhưng sau lần chạy đầu, nhóm đã sửa bộ lọc dữ liệu cá nhân, nhãn người và cách nạp bộ nhớ, khi đã thấy lỗi trên cả bộ. Ba trong bốn ca hụt lần đầu do bộ lọc của Finora chặn nhầm chữ "ghi chú đơn", không phải do mô hình. Kết quả lần đầu được giữ ở `test_first_run` và `learning_first_run`.
- **Kế toán trong phần học là mô phỏng.** Lời giải thích do nhóm viết, phần xác nhận do kịch bản thực hiện.
- Đề xuất ghép tiền chỉ là đề xuất. Số dư không đổi cho tới khi có chứng từ và kế toán xử lý.

## Chạy lại

```bash
python -B -m scripts.hard_cases.build                          # tạo lại dữ liệu và đáp án
python -B -m scripts.hard_cases.evaluate                       # quy tắc và bộ dò từ khóa, không gọi AI
python -B -m scripts.hard_cases.evaluate --live --split test   # 23 ca kiểm tra
python -B -m scripts.hard_cases.evaluate --live --split learning
python -B -m scripts.hard_cases.evaluate --live --split learning --taught
python -B -m scripts.hard_cases.ways --live --workers 4        # nhắc cách làm đã được xác nhận
```

Bản live cần khóa trong `.env` và `FINORA_DECISION2_MODE=enforce`. Thêm `--write` để ghi `results.json`. Giữ tối đa 4 luồng: chạy 8 luồng, Gemini giới hạn lượt gọi và nhiều ca rơi về báo cáo theo quy tắc.
