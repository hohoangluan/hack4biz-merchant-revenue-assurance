# Chọn mô hình theo độ khó

**Kết luận.** Mô hình rẻ làm được hồ sơ thường, không làm được ca khó. Nên dùng ba bậc: quy tắc trước, mô hình rẻ cho hồ sơ thường, mô hình mạnh cho tiền chưa nối được với đơn. Nếu 80% hồ sơ là hồ sơ thường, chi phí AI còn khoảng 175 đồng mỗi hồ sơ, giảm 66%.

Đây là **đề xuất**. Bản thi vẫn dùng một mô hình là Terra cho cả hai agent.

## Kết quả đo ngày 22/12/2026

Mọi mô hình nhận cùng ca, cùng prompt, cùng công cụ và cùng bước kiểm. Chỉ đổi tên mô hình. Có 23 ca khó do đội viết: 15 ca giải được, 8 ca thiếu chứng cứ nên phải để ngỏ. Phép đo dùng prompt `investigation.v9` và bộ ca ngày 22/12.

| Mô hình | Giải đúng | Kết luận sai | Để ngỏ đúng | AI trả lời kịp | Trung vị | Chi phí mỗi ca khó |
|---|---:|---:|---:|---:|---:|---:|
| **Terra** (đang dùng) | **14/15** | 0 | 8/8 | 23/23 | 28 giây | 561 đ |
| Sol (mạnh hơn) | 14/15 | 0 | 8/8 | 23/23 | 39 giây | 1.260 đ |
| Luna (rẻ) | 0/15 | 0 | 8/8 | 22/23 | 34 giây | 76 đ |
| Gemma 4 26B (Cloudflare) | 5/15 | 0 | 8/8 | 5/23 | 45 giây | 16 đ |

- **Sol không đáng tiền.** Đắt gấp hơn hai lần, kết quả bằng Terra.
- **Luna an toàn nhưng dừng sớm.** Nó không kết luận sai ca nào, chỉ là không tìm ra.
- **Gemma đúng cả năm lần trả lời kịp.** Ở 18 ca còn lại nó quá giờ hoặc không có kết luận hợp lệ, và Finora dùng văn bản quy tắc. Cần thử lại trên máy chủ nhanh hơn trước khi loại.

**Bốn đơn demo.** Terra, Sol và Luna đều chọn đúng cả bốn hành động: đòi COD, chờ, hoàn tiền, xin chứng từ. Gemma quá giờ ở cả bốn, nên hành động do quy tắc chọn.

| Mô hình | Chi phí mỗi hồ sơ demo, cả hai agent |
|---|---:|
| Terra | 507 đ |
| Sol | 1.438 đ |
| Luna | 78 đ |

## Đề xuất ba bậc

| Bậc | Việc | Mô hình | Vì sao |
|---|---|---|---|
| 0 | Tính tiền, ngày, phí, tra hợp đồng, xếp ưu tiên, khuyến nghị kênh | Không dùng AI | Quy tắc đúng và không tốn phí |
| 1 | Hồ sơ đã rõ số và mã đơn: giải thích nguyên nhân, soạn đề nghị | Luna | Đúng 4/4 hành động demo, rẻ hơn Terra sáu lần |
| 2 | Tiền chưa nối được với đơn, nhiều đơn cùng số tiền, chứng từ mâu thuẫn | Terra | Rẻ nhất trong nhóm giải được 14/15 |

**Ai chọn bậc?** Quy tắc chọn, dựa trên kết quả đối soát: còn tiền chưa nối được với đơn thì lên bậc 2. Không hỏi AI xem việc khó hay dễ. Bậc 1 không ra kết luận hợp lệ thì chuyển lên bậc 2. Mọi bậc đều qua cùng bước kiểm và Gemini Decision 2.

| Tỷ lệ hồ sơ thường | Chi phí trung bình mỗi hồ sơ | So với chỉ dùng Terra |
|---:|---:|---:|
| 90% | 126 đ | −75% |
| 80% | 174 đ | −66% |
| 60% | 271 đ | −49% |

Tỷ lệ hồ sơ thường là giả định, chưa đo ở cửa hàng thật. [Kế hoạch tài chính](growth-plans.md) dành 1.000 đồng mỗi hồ sơ, nên cả Terra lẫn ba bậc đều nằm trong ngân sách.

## Trước khi bật trong sản phẩm

1. Đo Luna trên ít nhất 50 hồ sơ thường. Hiện mới có bốn.
2. Chạy lại đủ 23 ca khó qua bộ chọn bậc. Không được có kết luận sai.
3. Ghi tên mô hình đã dùng vào nhật ký từng hồ sơ. Phần này đã có.

## Giới hạn của phép đo

- Mỗi ca ghi một kết quả cuối. Khi dịch vụ lỗi, kịch bản thử lại tối đa hai lần: Terra 2 lượt, Luna 2, Sol 0 và Gemma 40. Chi phí và thời gian chỉ tính lượt cuối. Cả 8 ca Gemma để mở đúng đều do văn bản quy tắc. Ba ca của Terra bị gián đoạn do cổng AI ngừng, nên được chạy lại.
- Đội tự viết ca khó và đã chỉnh prompt trên Terra. Mô hình khác có thể tốt hơn nếu được chỉnh prompt riêng.
- Chi phí tính theo giá niêm yết ngày 22/12/2026, tỷ giá 26.250 đồng, không tính giảm giá bộ nhớ đệm và phí Gemini Decision 2.
- Chưa đo đủ trên Cloudflare: GLM 4.7 Flash (mới 7 ca, chỉ một ca trả lời kịp), GPT-OSS 20B và 120B, Qwen 3.8. DeepSeek V4.1 Flash, Inkling 2 Small và GLM 5.3 cần gói trả phí.

Gemma và GPT-OSS là mô hình mở. Về sau có thể đặt chúng trên máy chủ trong nước để dữ liệu không ra nước ngoài.

## Chạy lại

```bash
python -B -m scripts.hard_cases.tiers --models luna terra --write
```

Số liệu từng ca: [model-tiers-results.json](model-tiers-results.json).
