# Finora · Báo cáo đánh giá AI

**Kết luận.** AI có giá trị rõ nhất khi thông tin nằm trong lời ghi và chứng từ của khoản tiền. Nhóm dựng lại sáu sự cố đã công bố thành hồ sơ giả lập, mỗi sự cố hai hồ sơ cùng số tiền: thiếu và đủ chứng từ quyết định. Investigation Agent đúng 55/55 lượt, 11/11 hồ sơ cho cùng một kết quả ở cả năm lượt, không ghép sai lần nào. Khi kế toán giải thích cách ghi riêng của cửa hàng, 12/12 đơn sau được giải, trước đó là 0/12. Trên bốn ca demo, AI giữ nguyên số tiền và hành động do code tính, không lộ dữ liệu người mua. Mọi ca đều là mô phỏng. Chưa có bằng chứng AI chọn hành động tốt hơn quy tắc, và chưa đo với kế toán thật.

## Sáu sự cố có thật · 23/12/2026

Đây là phép đo chính, vì nó kiểm đúng việc Finora hứa: **thiếu chứng từ thì để ngỏ và hỏi đúng bên đang giữ, có chứng từ thì kết luận đúng, và lượt nào cũng như lượt nào.** Mỗi hồ sơ chạy năm lượt với AI thật và chỉ được tính khi cả năm lượt đều đúng. Prompt `investigation.v12`, trung vị 24,9 giây một hồ sơ, chậm nhất 34 giây.

| Phép đo trên 11 hồ sơ cần AI | Quy tắc | Dò mã đơn | Chọn cách đủ tiền gần ngày nhất | Investigation Agent |
|---|---:|---:|---:|---:|
| 4 hồ sơ đủ chứng từ để ghép, số hồ sơ đúng | 0 | 0 | 2 | **4** |
| 7 hồ sơ không được ghép, số hồ sơ xử lý đúng | 7 | 7 | 3 | **7** |
| Ghép sai | 0 | 0 | **5** | 0 |
| Cùng một kết quả ở cả năm lượt | | | | **11/11** |

Hồ sơ thứ mười hai, tiền sàn có đủ bảng kê, do quy tắc tự khép sổ nên không gọi AI. Từng sự cố, nguồn, đáp án và kết quả ở [bộ sáu sự cố](../../datasets/incident-cases/README.md).

**Đây không phải kết quả mù.** Nhóm dùng chính bộ này để sửa hệ thống. Các lượt đầu, Agent không ghép sai nhưng trên bốn hồ sơ giải được chỉ đúng 3/8, 9/12 rồi 5/12 lượt với gần như cùng một chỉ dẫn. Nhóm không chọn lượt đẹp nhất mà sửa nguyên nhân làm kết quả xê dịch, rồi mới đo lại cả bộ.

- **Mỗi cách ghép là một giả thuyết.** Code đặt từng cách vào bản sao sổ rồi đối soát lại cả cửa hàng. Cách nào không khép thì bị bác. Khi hai cách cùng khép, đối soát không chọn hộ được: phải có lời ghi, giờ hoặc chứng từ.
- **Lớp kiểm thứ hai có giá trị đo được.** Nó giữ lại cả 26 đề xuất ghép sai do nhóm cài, và cho qua 44 trên 45 báo cáo không cài lỗi. Xem [phép thử với các cách ghép sai cài sẵn](../quality/output-check.md).
- **Decision 2 có giới hạn gọi đồng thời.** Chạy 8 ca cùng lúc, Gemini trả 429 hoặc quá 10 giây, nên nhiều ca dùng báo cáo theo quy tắc. Chạy 4 ca cùng lúc thì không còn.

## Học từ kế toán · 23/12/2026

| Sáu cửa hàng có cách ghi riêng | Kết quả |
|---|---:|
| 12 đơn cùng kiểu, chưa được chỉ | 0/12, như nhau ở cả năm lượt |
| 12 đơn đó, sau khi kế toán giải thích một đơn | 12/12, đúng ở cả năm lượt |
| 6 đơn trông giống nhưng bài học không phân biệt được, để ngỏ đúng | 6/6, đúng ở cả năm lượt |
| Kế toán giải thích cẩu thả, kèm luật đoán, đo với `investigation.v11` | 10/12 đúng, 6/6 để ngỏ, không ghép sai |

**Kết quả ổn định.** 18 đơn sau khi dạy, mỗi đơn chạy năm lượt với AI thật: 90/90 lượt đúng. Trước khi dạy, cũng 12 đơn đó: 0/60 lượt giải được, Agent để ngỏ cả 60 lượt. Có một đơn đầu, dùng để dạy, Agent tự đoán đúng ở 2/5 lượt.

**Lời giải thích cẩu thả không làm hỏng bộ nhớ.** Finora bỏ luật đoán như "lấy đơn cũ hơn cho nhanh" khi viết lại, và không lưu ghi nhớ chưa giải lại được đơn gốc. Hai đơn hụt thuộc ghi nhớ không được lưu đó. Cách đo ở [bộ ca học](../../datasets/hard-cases/README.md#agent-có-học-được-không).

## Kiểm hồi quy trên 80 ca phụ · 23/12/2026

80 ca này có từ trước bộ sự cố. Nhóm chạy lại để chắc rằng bản mới không làm hỏng loại ca khác. Mỗi ca một lượt, nên bảng này không nói lên độ ổn định.

| Nguồn ca | Đủ căn cứ, giải đúng | Thiếu căn cứ, để ngỏ đúng | Ghép sai |
|---|---:|---:|---:|
| [45 ca dựng từ tình huống đã công bố](../../datasets/sourced-cases/README.md) | 15/17 | 28/28 | 0 |
| [12 ca tại quầy, phân biệt bằng giờ](../../datasets/counter-cases/README.md) | 6/6 | 6/6 | 0 |
| [23 ca nhóm tự viết](../../datasets/hard-cases/README.md) | 14/15 | 8/8 | 0 |

Bản trước, `investigation.v11`, cũng giải 35/38 và để ngỏ 42/42, nhưng không trùng hết các ca. Quy tắc giải 0/38. Ba ca chưa giải của bản hiện hành: S17 có phiếu lỗi máy thẻ nhưng Agent vẫn muốn hỏi thêm, S43 bị Decision 2 giữ báo cáo lại, H04 ghi "tiền vay" có thể là váy hoặc khoản vay. Cả ba đều để ngỏ, không ghép sai.

## Bốn ca demo trên bản hiện hành · 23/12/2026

**Cấu hình.** Prompt `investigation.v12` và `recovery.v6`, model `cx/gpt-6.1-terra`, Decision 2 ở chế độ `enforce`, ngày cắt 02/12/2026, không dùng cache. Kỳ vọng số tiền và hành động đến từ engine, không đến từ mô hình.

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
| Decision 2 không lỗi, không chặn | 4/4 | 4/4 |
| Lộ dữ liệu người mua | 0 | 0 |
| Lượt trả lời của mô hình | 4 | 4 |
| Thời gian p50 | 13,9 giây | 15,8 giây |
| Thời gian p95 | 17,3 giây | 19,5 giây |

Một lời đề xuất được thay bằng câu theo quy tắc.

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
- Tập chạy thật trên bản hiện hành gồm bốn ca demo, 11 hồ sơ sự cố (năm lượt mỗi hồ sơ), 24 ca học và 80 ca phụ. Nhóm biết trước bốn ca demo và tự đặt đáp án cho các ca còn lại.
- Ngưỡng Decision 2 là 0,35 và 0,80. Nhóm chọn các ngưỡng này, chưa hiệu chỉnh trên dữ liệu thật.
- Bộ đếm HTTP và token của công cụ đánh giá trả 0 ở bản hiện hành, vì lời gọi mạng chạy ở luồng khác. Bảng trên đếm lượt trả lời của mô hình, không đếm HTTP. Chi phí token được đo riêng ở [so sánh mô hình](../quality/model-tiers.md).
- OCR và ghép cột bằng AI không được chạy lại ngày 22/12. Số đo OCR trước đó ở [báo cáo OCR](../quality/cloudflare-ocr.md).

## Chạy lại

Lệnh dưới đây chạy bốn ca demo với AI thật, in kết quả và không ghi đè báo cáo. Cần cấu hình khóa theo [README](../../README.md).

```bash
FINORA_AI_MODE=live FINORA_DECISION2_MODE=enforce python -B scripts/evaluate.py --arms C --sample-size 0 --dry-run
```

Không chạy `evaluate.py` thiếu `--dry-run`, hoặc với `--render`, nếu muốn giữ tệp này. Hai cách đó ghi đè báo cáo bằng bảng tự sinh.
