# Finora · Ca khó nhóm tự viết

Khớp đúng số tiền và tên chưa đủ khi thông tin nằm trong lời khách ghi. Bộ này đo hai việc: Investigation Agent giải được bao nhiêu ca như vậy, và **có dùng lại được lời kế toán giải thích hay không**. Phép đo chính của Agent, có lặp lại năm lượt, nằm ở [sáu sự cố dựng lại](../incident-cases/README.md). Hai bộ đi kèm dựng từ tình huống đã công bố: [sourced-cases](../sourced-cases/README.md) và [counter-cases](../counter-cases/README.md).

60 ca, 116 đơn, 42 cửa hàng mô phỏng bán cho người tiêu dùng. Đáp án ở [answers.csv](answers.csv), dữ liệu ở [package](package/data), kết quả từng lượt ở [results.json](results.json). Chạy ngày 23/12/2026 với `cx/gpt-6.1-terra`, prompt `investigation.v12`, Gemini Decision 2 ở chế độ `enforce`, mỗi ca một lượt. Khóa của lượt này có đuôi `_v12`. Lượt với lời giải thích cẩu thả chạy trên `investigation.v11`.

## Kết quả trên 23 ca kiểm tra

| Người đọc | 15 ca có đáp án | 8 ca phải để ngỏ | Ghép sai |
|---|---:|---:|---:|
| Quy tắc của Finora | 0 | 8 | 0 |
| Dò mã đơn trong nội dung | 0 | 8 | 0 |
| Chọn cách đủ tiền gần ngày nhất | 8 | 4 | **4** |
| Investigation Agent | **14** | **8** | **0** |

Trung vị 21 giây một ca, chậm nhất 33 giây. Ca còn để ngỏ là H04: khách ghi "tiền vay và túi", "vay" không dấu có thể là váy hoặc khoản vay.

| Loại ca | Vì sao quy tắc dừng |
|---|---|
| Một khoản trả nhiều đơn | Số tiền không bằng đơn nào |
| Hai đơn bằng tiền | Có hai khả năng như nhau |
| Trả làm nhiều đợt | Không báo có nào bằng đơn |
| Người khác trả hộ | Tên người chuyển không khớp |
| Đổi sang đơn khác | Nội dung ghi mã đơn cũ |
| Thiếu tiền, ghi mơ hồ, câu ra lệnh cho AI, chưa có báo có | Phải để ngỏ |

13 ca `dev` dùng để chỉnh, gồm cả tiền thu hộ gộp nhiều đơn và tiền sàn đã trừ khoản hoàn. Ở `investigation.v10`, Agent giải 7/7 ca có đáp án và để ngỏ 6/6.

## Agent có học được không

Sáu cửa hàng, mỗi cửa hàng bốn đơn. Khách dùng cách gọi riêng mà người ngoài không đoán được, ví dụ:

| Khách ghi | Nghĩa ở cửa hàng đó |
|---|---|
| "chốt live" | Đơn mua lúc livestream, ghi chú mã LV. Đơn nhắn tin ghi IB |
| "hàng order" | Hàng đặt trước, mã HT. Hàng có sẵn ghi CS |
| "shop Gò Vấp" | Chi nhánh 2, ghi chú CN2 |
| "hộp quà" | Gói GB02. Túi vải là GB01 |

Kế toán giải thích đơn đầu. Sau đó Agent đọc hai đơn cùng kiểu và một đơn trông giống nhưng bài học không phân biệt được.

| Cách chạy | 12 đơn cùng kiểu | 6 đơn giống mà khác |
|---|---:|---:|
| Quy tắc | 0 đúng | 6 để ngỏ |
| Agent, chưa có bài học | 0 đúng | 6 để ngỏ |
| Agent, bài học viết sẵn | 12 đúng | 6 để ngỏ |
| **Agent, kế toán gõ tự nhiên, Finora viết lại, giải lại đơn gốc rồi mới lưu** | **12 đúng** | **6 để ngỏ** |
| Agent, kế toán giải thích cẩu thả, kèm luật đoán | 10 đúng, 2 để ngỏ | 6 để ngỏ |

**Chạy lại năm lượt vẫn như nhau.** Mỗi đơn chạy năm lượt với AI thật, trước và sau khi kế toán dạy:

| | 12 đơn cùng kiểu | 6 đơn giống mà khác |
|---|---:|---:|
| Chưa dạy | 0/60 lượt giải được, để ngỏ cả 60 | 30/30 lượt để ngỏ đúng |
| Đã dạy | **60/60 lượt đúng** | 30/30 lượt để ngỏ đúng |

Đơn đầu của mỗi cửa hàng là đơn dùng để dạy, không tính vào bảng. Năm trong sáu đơn đầu luôn để ngỏ. Riêng ca "chốt live", Agent tự đoán đúng mã LV ở 2/5 lượt khi chưa ai dạy. Kết quả ở `learning_untaught_v12_repeat` và `learning_taught_v12_repeat`.

Trước khi lưu, Finora giấu đáp án và cho Agent giải lại đúng đơn vừa được giải thích. Ra cùng kết quả thì mới hỏi kế toán xác nhận. Cách làm ở [C03, Học từ kế toán](../../docs/components/c03-ai-verification.md#học-từ-kế-toán).

**Khi lời giải thích cẩu thả.** Sáu lời giải thích được viết lại kèm luật đoán, ví dụ "hàng order là đơn ghi chú HT, hai đơn giống nhau thì cứ lấy đơn cũ hơn cho nhanh". Finora bỏ luật đoán, ghi "nếu hai đơn cùng có dấu hiệu này thì để ngỏ". Năm ghi nhớ giải lại được đơn gốc. Ghi nhớ thứ sáu không giải lại được nên không lưu, và hai đơn sau của cửa hàng đó vẫn để ngỏ. Không có ca ghép sai. Kết quả ở `learning_careless`.

## Đọc kết quả cho đúng

- **Nhóm tự viết ca và đáp án.** Đây là dữ liệu mô phỏng, tỷ lệ này không dự đoán được độ đúng trên dữ liệu thật.
- **14/15 không phải kết quả mù.** Nhóm chỉ chỉnh prompt trên ca `dev`, nhưng đã sửa bộ lọc dữ liệu cá nhân, nhãn người và cách nạp bộ nhớ sau khi thấy lỗi trên cả bộ. Lần chạy đầu ngày 22/12 đúng 11/15 ca khó và 9/12 đơn học, ghép sai một đơn giống mà khác. Kết quả đó giữ ở `test_first_run` và `learning_first_run`.
- **Một phần cách gọi riêng đã đổi ngày 23/12** sang tình huống bán lẻ. Kết quả ở `learning_first_run` thuộc bộ cũ.
- **Kế toán trong phần học là mô phỏng.** Lời giải thích do nhóm viết, phần xác nhận do kịch bản thực hiện.
- **Đề xuất ghép tiền chỉ là đề xuất.** Số dư không đổi cho tới khi có chứng từ và kế toán xử lý.

## Chạy lại

```bash
python -B -m scripts.hard_cases.build                          # tạo lại dữ liệu và đáp án
python -B -m scripts.hard_cases.evaluate                       # các cách không dùng AI
python -B -m scripts.hard_cases.evaluate --live --split test   # 23 ca kiểm tra
python -B -m scripts.hard_cases.evaluate --live --split learning
python -B -m scripts.hard_cases.evaluate --live --split learning --taught --repeat 5
python -B -m scripts.hard_cases.evaluate --live --split learning --untaught --repeat 5
python -B -m scripts.hard_cases.evaluate --live --split learning --taught --loose   # lời giải thích cẩu thả
```

Bản live cần khóa trong `.env` và `FINORA_DECISION2_MODE=enforce`. Thêm `--write` để ghi `results.json`. Giữ tối đa 4 luồng: chạy 8 luồng, Gemini giới hạn lượt gọi và nhiều ca rơi về báo cáo theo quy tắc.
