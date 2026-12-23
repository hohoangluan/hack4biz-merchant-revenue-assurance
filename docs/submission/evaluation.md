# Finora · Báo cáo đánh giá AI

**Kết luận.** AI có giá trị rõ nhất khi thông tin nằm trong lời ghi của khoản tiền. Trên 80 ca tiền về khó đối chiếu, Investigation Agent giải 35/38 ca đủ căn cứ, quy tắc giải 0. Nó để ngỏ đúng 42/42 ca thiếu căn cứ và không ghép sai ca nào. Khi kế toán giải thích cách ghi riêng của cửa hàng, 12/12 đơn sau được giải, trước đó là 0/12. Trên bốn ca demo, AI giữ nguyên số tiền và hành động do code tính, không lộ dữ liệu người mua. Mọi ca đều là mô phỏng. Chưa có bằng chứng AI chọn hành động tốt hơn quy tắc, và chưa đo với kế toán thật.

## Ca khó mà quy tắc không giải được · 23/12/2026

Mỗi ca là một khoản tiền về mà khớp đúng số tiền và tên chưa đủ kết luận. Bốn người đọc nhận cùng dữ liệu. Ghép sai là lỗi. Để ngỏ một ca có đáp án cũng không tính là đúng. Prompt `investigation.v11`, trung vị 20 giây một ca, chậm nhất 46 giây.

| Phép đo | Quy tắc | Dò mã đơn | Chọn cách đủ tiền gần ngày nhất | Investigation Agent |
|---|---:|---:|---:|---:|
| 38 ca đủ căn cứ, số ca đúng | 0 | 3 | 13 | **35** |
| 42 ca thiếu căn cứ, số ca để ngỏ đúng | 42 | 42 | 20 | **42** |
| Ghép sai trên 80 ca | 0 | 0 | **23** | 0 |

| Nguồn ca | Đủ căn cứ | Thiếu căn cứ | Lượt chạy đầu tiên |
|---|---:|---:|---|
| [45 ca dựng từ tình huống đã công bố](../../datasets/sourced-cases/README.md) | 16/17 | 28/28 | 14/17 và 28/28, `investigation.v10` |
| [12 ca tại quầy, phân biệt bằng giờ](../../datasets/counter-cases/README.md) | 5/6 | 6/6 | 0/6 và 6/6, trước khi Agent đọc được giờ hóa đơn |
| [23 ca nhóm tự viết](../../datasets/hard-cases/README.md) | 14/15 | 8/8 | 11/15 và 8/8, ngày 22/12 |

**Đây không phải kết quả mù.** Đáp án khóa trước khi chạy, nhưng nhóm đã sửa hệ thống theo lỗi của các lượt trước. Cột cuối cho thấy điểm xuất phát.

| Học từ kế toán, sáu cửa hàng có cách ghi riêng | Kết quả |
|---|---:|
| 12 đơn cùng kiểu, chưa được chỉ | 0/12 |
| 12 đơn đó, sau khi kế toán giải thích một đơn | 12/12 |
| 6 đơn trông giống nhưng bài học không phân biệt được, để ngỏ đúng | 6/6 |
| Kế toán giải thích cẩu thả, kèm luật đoán | 10/12 đúng, 6/6 để ngỏ, không ghép sai |

- **Mỗi cách ghép là một giả thuyết.** Code đặt từng cách vào bản sao sổ rồi đối soát lại cả cửa hàng. Cách nào không khép thì bị bác. Khi hai cách cùng khép, đối soát không chọn hộ được: phải có lời ghi, giờ hoặc chứng từ.
- **Ba ca chưa giải.** H04 ghi "tiền vay", có thể là váy hoặc khoản vay. S17 có phiếu lỗi máy thẻ nhưng Agent vẫn muốn hỏi thêm. T09 Agent chỉ đúng nhưng Decision 2 chặn báo cáo.
- **Lời giải thích cẩu thả không làm hỏng bộ nhớ.** Finora bỏ luật đoán như "lấy đơn cũ hơn cho nhanh" khi viết lại, và không lưu ghi nhớ chưa giải lại được đơn gốc. Hai đơn hụt thuộc ghi nhớ không được lưu đó.
- **Lớp kiểm thứ hai có giá trị đo được.** Xem [phép thử với các cách ghép sai cài sẵn](../quality/output-check.md).
- **Decision 2 có giới hạn gọi đồng thời.** Chạy 8 ca cùng lúc, Gemini trả 429 hoặc quá 10 giây, nên nhiều ca dùng báo cáo theo quy tắc. Chạy 4 ca cùng lúc thì không còn.

## Bốn ca demo trên bản hiện hành · 23/12/2026

**Cấu hình.** Prompt `investigation.v11` và `recovery.v6`, model `cx/gpt-6.1-terra`, Decision 2 ở chế độ `enforce`, ngày cắt 02/12/2026, không dùng cache. Kỳ vọng số tiền và hành động đến từ engine, không đến từ mô hình.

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
| Màn hình hiện lời của AI | 4/4 | 2/4 |
| Giữ đúng số tiền của engine | 4/4 | 4/4 |
| Decision 2 không lỗi, không chặn | 4/4 | 4/4 |
| Lộ dữ liệu người mua | 0 | 0 |
| Lượt trả lời của mô hình | 5 | 4 |
| Thời gian p50 | 11,8 giây | 15,8 giây |
| Thời gian p95 | 28,6 giây | 19,0 giây |

Hai lời đề xuất được thay bằng câu theo quy tắc: ORD-00655 vì phạt là nhóm nhạy cảm, và một lời gọi khoản đang trên đường về là mất. Quy tắc bắt được lời này trước khi hiện.

Với bốn đơn, p95 gần bằng giá trị lớn nhất. Đây là kiểm tra hoạt động, không phải thống kê độ chính xác.

**Độ tin cậy của Decision 2.** Khi quay phim, Decision 2 không trả lời ở một số lượt nên hồ sơ bị khóa ký, đúng thiết kế. Nguyên nhân là một số địa chỉ máy chủ của dịch vụ không kết nối được và chiếm hết 10 giây cho phép: 3/16 lượt gọi thử bị như vậy. Sau khi giới hạn 2 giây cho mỗi địa chỉ, 30/30 lượt gọi thử có kết quả, chậm nhất 2,7 giây.

**Phần bị thay.** Ở ORD-00655, code thay lời của Recovery bằng câu theo quy tắc, vì phạt là nhóm nhạy cảm. Một lượt chạy sớm trong ngày với `investigation.v7` có một chỗ sai: mô hình nói hồ sơ thiếu giờ giao, trong khi hồ sơ có, và Decision 2 không bắt được. Nhóm đã đưa giờ giao và giờ cam kết vào hồ sơ Agent đọc đầu tiên. Xem [ví dụ đầy đủ](prompt-engineering.md#ord-00655--bộ-kiểm-thay-lời-đề-xuất-khi-chưa-đủ-căn-cứ).

**Ba ca thử ghép tiền** dùng dữ liệu của nhóm, đo với `investigation.v7`. Mô hình tự gọi công cụ mô phỏng hai lần ở mỗi ca.

| Ca | Kết quả mô phỏng | Kết luận của AI | Thời gian |
|---|---|---|---:|
| Hai đơn bằng tiền, một báo có | `ambiguous` | Để mở, xin nội dung chuyển khoản | 36,4 giây |
| Bốn báo có, hai khoản nằm trong khung ngày | `ambiguous` | Để mở | 30,4 giây |
| Báo có lệch 1 đ | `infeasible` | Không ghép, xin sao kê và biên lai | 30,0 giây |

Cả ba có nguồn AI, Decision 2 cho đạt và không phân bổ khoản nào. Một ghi chú (4,8 giây) và một lô đọc quy trình hợp đồng (4,1 giây) cũng chạy đúng.

## So sánh mô hình rẻ và mạnh · 22/12/2026

Cùng 23 ca khó của ngày 22/12, chỉ đổi mô hình của agent. Không mô hình nào kết luận sai.

| Mô hình | Ca có đáp án | Để mở đúng | Chi phí mỗi ca |
|---|---:|---:|---:|
| Terra, đang dùng | 14/15 | 8/8 | 561 đ |
| Sol | 14/15 | 8/8 | 1.260 đ |
| Luna | 0/15 | 8/8 | 76 đ |
| Gemma 4 26B | 5/15 | 8/8 | 16 đ |

Mỗi ca ghi một kết quả cuối. Khi dịch vụ lỗi, kịch bản thử lại tối đa hai lần: Terra 2 lượt, Luna 2, Sol 0 và Gemma 40. Chi phí và thời gian chỉ tính lượt cuối. Gemma chỉ trả lời kịp 5/23 ca, các ca còn lại dùng văn bản quy tắc, gồm cả 8 ca để mở đúng. Chi tiết và đề xuất chia bậc ở [chọn mô hình theo độ khó](../quality/model-tiers.md).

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
- Tập chạy thật trên bản hiện hành gồm bốn ca demo và 104 ca khó mô phỏng (80 ca đo chính, 24 ca học). Nhóm biết trước bốn ca demo và tự đặt đáp án cho các ca khó.
- Ngưỡng Decision 2 là 0,35 và 0,80. Nhóm chọn các ngưỡng này, chưa hiệu chỉnh trên dữ liệu thật.
- Bộ đếm HTTP và token của công cụ đánh giá trả 0 ở bản hiện hành, vì lời gọi mạng chạy ở luồng khác. Bảng trên đếm lượt trả lời của mô hình, không đếm HTTP. Chi phí token được đo riêng ở [so sánh mô hình](../quality/model-tiers.md).
- OCR và ghép cột bằng AI không được chạy lại ngày 22/12. Số đo OCR trước đó ở [báo cáo OCR](../quality/cloudflare-ocr.md).

## Chạy lại

Lệnh dưới đây chạy bốn ca demo với AI thật, in kết quả và không ghi đè báo cáo. Cần cấu hình khóa theo [README](../../README.md).

```bash
FINORA_AI_MODE=live FINORA_DECISION2_MODE=enforce python -B scripts/evaluate.py --arms C --sample-size 0 --dry-run
```

Không chạy `evaluate.py` thiếu `--dry-run`, hoặc với `--render`, nếu muốn giữ tệp này. Hai cách đó ghi đè báo cáo bằng bảng tự sinh.
