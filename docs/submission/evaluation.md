# Finora · Báo cáo đánh giá AI

**Kết luận.** AI có giá trị rõ nhất khi thông tin nằm trong lời khách ghi. Trên 15 ca chuyển khoản mà quy tắc giải 0, Investigation Agent giải 14 và để mở ca còn lại. Khi kế toán giải thích cách ghi riêng của cửa hàng, 12/12 đơn sau được giải, trước đó là 0/12. Đây là ca mô phỏng do nhóm viết. Trên bốn đơn của đề, AI giữ nguyên số tiền và hành động do code tính, không lộ dữ liệu người mua. Chưa có bằng chứng AI chọn hành động tốt hơn quy tắc, và chưa đo với kế toán thật.

## Ca khó mà quy tắc không giải được · 22/12/2026

Mỗi ca là một khoản chuyển khoản mà khớp đúng số tiền và tên chưa đủ kết luận. Ba người đọc nhận cùng dữ liệu. Ghép sai là lỗi. Để mở một ca có đáp án cũng không tính là đúng.

| Phép đo | Quy tắc | Bộ dò từ khóa | Investigation Agent |
|---|---:|---:|---:|
| 15 ca có đáp án, số ca đúng | 0 | 0 | 14 |
| 8 ca thiếu căn cứ, số ca để mở đúng | 8 | 8 | 8 |
| 12 đơn dùng cách ghi riêng, chưa được chỉ | 0 | 0 | 0 |
| 12 đơn đó, sau khi kế toán giải thích một đơn | 0 | 0 | 12 |
| 6 đơn giống mà khác, số ca để mở đúng | 6 | 6 | 6 |

- **Không phải kết quả mù.** Lần chạy đầu Agent đúng 11/15 ca khó và 9/12 đơn học. Nhóm sửa bộ lọc dữ liệu cá nhân, nhãn người và cách nạp bộ nhớ sau khi đã thấy lỗi.
- **Cách làm đã được xác nhận.** Khi kế toán đồng ý một kết luận, Agent được nhắc thử loại dấu hiệu đó trước ở đơn sau. Đo lại 23 ca với phần nhắc này: vẫn 14/15 và 8/8. Phần nhắc không làm Agent đoán bừa, nhưng chưa cho thấy lợi ích đo được.
- **Decision 2 có giới hạn gọi đồng thời.** Chạy 8 ca cùng lúc, Gemini trả 429 hoặc quá 10 giây, nên 13/23 ca dùng báo cáo theo quy tắc. Không ca nào ghép sai. Chạy 4 ca cùng lúc thì không còn. Lượt 8 luồng không dùng để tính kết quả.

Cách tạo ca, kết quả từng ca và lệnh chạy lại ở [datasets/hard-cases](../../datasets/hard-cases/README.md).

## Bốn đơn của đề trên bản hiện hành · 22/12/2026

**Cấu hình.** Prompt `investigation.v9` và `recovery.v6`, model `cx/gpt-6.1-terra`, Decision 2 ở chế độ `enforce`, ngày cắt 02/12/2026, không dùng cache. Kỳ vọng số tiền và hành động đến từ engine, không đến từ mô hình.

| Đơn | Điều tra | Đề xuất | Số tiền | Người duyệt |
|---|---|---|---:|---:|
| ORD-00047 | Hãng thu COD, chưa chuyển, quá hạn | Hỏi hãng (`claim_cod`) | 418.460 đ | 1 |
| ORD-00373 | Khách bị thu hai lần | Xem xét hoàn khách (`refund_customer`) | 931.000 đ | 2 |
| ORD-02186 | COD còn trong hạn | Chờ, kiểm lại 04/12/2026 (`wait_and_recheck`) | 0 đ | 0 |
| ORD-00655 | Sàn trừ 15.000 đ tiền phạt | Xin căn cứ phạt (`request_evidence`) | 0 đ | 1 |

| Chỉ số | Investigation | Recovery |
|---|---:|---:|
| Kết quả từ AI | 4/4 | 4/4 |
| Phải dùng phương án dự phòng | 0/4 | 0/4 |
| Màn hình hiện lời của AI | 4/4 | 3/4 |
| Giữ đúng số tiền của engine | 4/4 | 4/4 |
| Decision 2 cho đạt | 4/4 | 4/4 |
| Lộ dữ liệu người mua | 0 | 0 |
| Lượt trả lời của mô hình | 7 | 4 |
| Thời gian p50 | 21,4 giây | 18,3 giây |
| Thời gian p95 | 23,2 giây | 22,3 giây |

Với bốn đơn, p95 gần bằng giá trị lớn nhất. Đây là kiểm tra hoạt động, không phải thống kê độ chính xác.

**Độ tin cậy của Decision 2.** Khi quay phim, Decision 2 không trả lời ở một số lượt nên hồ sơ bị khóa ký, đúng thiết kế. Nguyên nhân là một số địa chỉ máy chủ của dịch vụ không kết nối được và chiếm hết 10 giây cho phép: 3/16 lượt gọi thử bị như vậy. Sau khi giới hạn 2 giây cho mỗi địa chỉ, 30/30 lượt gọi thử có kết quả, chậm nhất 2,7 giây.

**Phần bị thay.** Ở ORD-00655, code thay lời của Recovery bằng câu theo quy tắc, vì phạt là nhóm nhạy cảm. Một lượt chạy sớm trong ngày với `investigation.v7` có một chỗ sai: mô hình nói hồ sơ thiếu giờ giao, trong khi hồ sơ có, và Decision 2 không bắt được. Nhóm đã đưa giờ giao và giờ cam kết vào hồ sơ Agent đọc đầu tiên. Xem [ví dụ đầy đủ](prompt-engineering.md#ord-00655--bộ-kiểm-thay-lời-của-ai).

**Ba ca thử ghép tiền** dùng dữ liệu của nhóm, đo với `investigation.v7`. Mô hình tự gọi công cụ mô phỏng hai lần ở mỗi ca.

| Ca | Kết quả mô phỏng | Kết luận của AI | Thời gian |
|---|---|---|---:|
| Hai đơn bằng tiền, một báo có | `ambiguous` | Để mở, xin nội dung chuyển khoản | 36,4 giây |
| Bốn báo có, hai khoản nằm trong khung ngày | `ambiguous` | Để mở | 30,4 giây |
| Báo có lệch 1 đ | `infeasible` | Không ghép, xin sao kê và biên lai | 30,0 giây |

Cả ba có nguồn AI, Decision 2 cho đạt và không phân bổ khoản nào. Một ghi chú (4,8 giây) và một lô đọc quy trình hợp đồng (4,1 giây) cũng chạy đúng.

## So sánh mô hình rẻ và mạnh · 22/12/2026

Cùng 23 ca khó, chỉ đổi mô hình của agent. Không mô hình nào kết luận sai.

| Mô hình | Ca có đáp án | Để mở đúng | Chi phí mỗi ca |
|---|---:|---:|---:|
| Terra, đang dùng | 14/15 | 8/8 | 561 đ |
| Sol | 14/15 | 8/8 | 1.260 đ |
| Luna | 0/15 | 8/8 | 76 đ |
| Gemma 4 26B | 5/15 | 8/8 | 16 đ |

Mỗi ca chạy một lần. Gemma chỉ trả lời kịp 5/23 ca, các ca còn lại dùng văn bản quy tắc. Chi tiết và đề xuất chia bậc ở [chọn mô hình theo độ khó](../quality/model-tiers.md).

## AI thêm gì so với quy tắc

| Việc | Quy tắc | AI thêm |
|---|---|---|
| Số tiền, hạn, trạng thái | Quyết định | Không thêm |
| Chọn hành động | Xếp hạng phương án | Không đổi quyết định nào trong 34 ca đo |
| Tiền về ghi bằng lời | Chỉ ghép khi số tiền và tên khớp duy nhất | Đọc nội dung chuyển khoản, ghi chú đơn, bài học của cửa hàng rồi đề xuất ghép |
| Giải thích | Câu mẫu | Nối chứng từ cụ thể với bước kiểm tiếp theo |
| Chứng cứ trái chiều | Các phép kiểm đã viết sẵn | Chọn bản ghi cần đọc và thử giả thuyết |
| Khoản ghép còn ngờ | Báo là chưa rõ | Nêu các khả năng và chứng từ phân biệt chúng |
| Câu sai nghĩa nhưng đúng số | Bắt được một phần | Decision 2 bắt thêm |

## Các phép đo trước đó

Các số này thuộc prompt cũ hơn. Chúng cho thấy hướng, không phải điểm của bản hiện hành.

| Ngày · prompt | Cách đo | Kết quả chính |
|---|---|---|
| 13/12/2026 · Investigation v3, Recovery v3 | 34 ca trên 31 cửa hàng. A là quy tắc, B là AI, C là AI có tri thức cửa hàng | Investigation giữ được lời AI 21/34 ở B và 23/34 ở C, còn lại dùng dự phòng. Recovery hợp lệ 34/34 ở cả ba nhánh. Hành động đổi so với quy tắc: 0/34. Số tiền của engine được giữ ở mọi ca. |
| 19/12/2026 · Investigation v4, Recovery v5 | Tiêm câu sai có chủ đích và lỗi nguồn | Câu nguy hiểm bị bắt: quy tắc 2/12, thêm lớp AI 11/12. Câu còn lại bị bộ lọc riêng tư giữ. Câu an toàn giữ 12/12. Bất nhất nguồn phát hiện 1/3, dưới mục tiêu 2/3. |
| 20/12/2026 · trước v7 | Sáu hồ sơ, bốn tác nhân mô phỏng kế toán | So với tự đọc chứng từ: 42,68 còn 30,62 giây (−28,3%). So với câu theo quy tắc: 45,13 còn 38,54 giây (−14,6%), nhưng chỉ nhanh hơn ở 2/6 hồ sơ. |

**Độ trễ ngày 13/12, nhánh C.** Investigation p50 26,5 giây và p95 36,0 giây. Recovery p50 11,5 giây và p95 14,4 giây.

**Dữ liệu gốc.** Lượt 13/12 nằm trong `docs/submission/evaluation/run.json` và `outputs.csv` của kho mã. Các tệp này còn chứa 79 dòng mỗi nhánh của một agent kênh bán đã bị bỏ. Kênh bán nay được xét bằng quy tắc nên các dòng đó không dùng ở đây. Lượt 19/12 ở [confirmation.csv](evaluation/confirmation.csv). Lượt 20/12 ở [nghiên cứu thời gian](../quality/ai-time-study.md).

## Nơi AI chưa giúp

- **Chọn hành động.** Quy tắc và AI chọn giống nhau ở 34/34 ca. Ba trong bốn đơn demo của lượt đó chỉ có một phương án hợp lệ, nên phép đo này ít chỗ để AI tạo khác biệt.
- **Phát hiện nguồn mâu thuẫn.** 1/3 lỗi được bắt trong lượt 19/12. Tập này quá nhỏ và chưa được đo lại với prompt hiện hành.
- **Bảng có tên cột lạ.** Bộ lọc hiện hành không gửi tên cột lạ cho mô hình, nên AI không ghép thêm được cột nào trên bộ thử cũ (0/12 bảng đủ điều kiện). Trên bộ mới, [quy tắc ghép đúng 36/36 cột](../../tests/backend/api/test_reviewed_headers.py).
- **Tạo gợi ý ngay khi mở hồ sơ.** Lượt 20/12 cần trung vị 52,18 giây với AI và 0,15 giây với quy tắc. Lợi ích thời gian chỉ có khi gợi ý được chuẩn bị trước.

## Giới hạn

- Chưa có kế toán hoặc cửa hàng thật tham gia. Người đọc trong phép đo thời gian là tác nhân mô phỏng.
- Tập chạy thật trên bản hiện hành gồm bốn đơn của đề và 41 đơn khó mô phỏng. Nhóm biết trước bốn đơn này và tự viết các đơn khó.
- Ngưỡng Decision 2 là 0,35 và 0,80. Nhóm chọn các ngưỡng này, chưa hiệu chỉnh trên dữ liệu thật.
- Bộ đếm HTTP và token của công cụ đánh giá trả 0 ở bản hiện hành, vì lời gọi mạng chạy ở luồng khác. Bảng trên đếm lượt trả lời của mô hình, không đếm HTTP. Chi phí token được đo riêng ở [so sánh mô hình](../quality/model-tiers.md).
- OCR và ghép cột bằng AI không được chạy lại ngày 22/12. Số đo OCR trước đó ở [báo cáo OCR](../quality/cloudflare-ocr.md).

## Chạy lại

Lệnh dưới đây chạy bốn đơn với AI thật, in kết quả và không ghi đè báo cáo. Cần cấu hình khóa theo [README](../../README.md).

```bash
FINORA_AI_MODE=live FINORA_DECISION2_MODE=enforce python -B scripts/evaluate.py --arms C --sample-size 0 --dry-run
```

Không chạy `evaluate.py` thiếu `--dry-run`, hoặc với `--render`, nếu muốn giữ tệp này. Hai cách đó ghi đè báo cáo bằng bảng tự sinh.
