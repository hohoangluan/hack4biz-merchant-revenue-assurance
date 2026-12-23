# Finora · Ca khó dựng từ tình huống có thật

Chủ cửa hàng, kế toán, hãng vận chuyển và sàn kể những ca này trên diễn đàn, báo và trang hướng dẫn. Nhóm giữ đường dẫn, câu trích nguyên văn, rồi dựng lại thành đơn hàng và sao kê của cửa hàng bán lẻ để thử Investigation Agent. **Đây là bộ kiểm hồi quy.** Phép đo chính, có lặp lại năm lượt, nằm ở [sáu sự cố dựng lại](../incident-cases/README.md). Trên bộ này Agent giải 15/17 ca đủ căn cứ, để ngỏ 28/28 ca thiếu căn cứ, không ghép sai ca nào. Lần chạy đầu tiên, sau khi khóa đáp án, là 14/17 và 28/28.

## Kết quả

| Người đọc | 17 ca đủ căn cứ | 28 ca thiếu căn cứ, phải để ngỏ | Ghép sai |
|---|---:|---:|---:|
| Quy tắc của Finora | 0 | 28 | 0 |
| Dò mã đơn trong nội dung | 3 | 28 | 0 |
| Chọn cách đủ tiền gần ngày nhất | 3 | 13 | **16** |
| Investigation Agent, lần chạy đầu | 14 | 28 | 0 |
| Investigation Agent, `investigation.v11` | 16 | 28 | 0 |
| Investigation Agent, bản hiện hành | **15** | **28** | **0** |

Chạy ngày 23/12/2026 với `cx/gpt-6.1-terra`, prompt `investigation.v12`, Gemini Decision 2 ở chế độ `enforce`, mỗi ca một lượt. Trung vị 22 giây, chậm nhất 52 giây. Kết quả từng ca ở [results.json](results.json), khóa `sourced_v12`, bản trước ở khóa `sourced`. Lần đầu chạy với `investigation.v10`, khóa `sourced_first_run`. Hai cách so sánh không dùng AI ở khóa `baselines`.

**Hai ca chưa giải.**

- **S17.** Khách chuyển lại vì máy thẻ lỗi, đúng như phiếu ghi. Agent nêu ra phiếu đó nhưng vẫn muốn hỏi thêm.
- **S43.** Decision 2 giữ báo cáo của Agent lại, nên kế toán thấy báo cáo theo quy tắc và khoản tiền để ngỏ. Bản trước từng giải được ca này. Một lượt chưa đủ để nói ca nào ổn định.

**Hai ca lần đầu chưa giải, nay đã giải:**

- **S11.** Mã đơn bị cắt còn "DH64", chỉ khớp một đơn. Lần đầu Agent vẫn xin mã đầy đủ.
- **S13.** Lỗi của Finora, không phải của mô hình. Bộ che tên hiểu "phan tien hang" (phần tiền hàng) là một người họ Phan nên chặn báo cáo. S30 và S33 cũng bị chặn vì "phan con lai". Sau khi sửa, cả ba ca chạy lại đều đúng, khóa `sourced_after_filter_fix`.

## 45 ca gồm những gì

| Nhóm | Số ca | Ví dụ |
|---|---:|---|
| Chuyển khoản, mã QR, máy thẻ | 21 | Hai khoản 250.000 đ, ba đơn cùng chờ 250.000 đ |
| Hãng thu hộ COD | 15 | Hãng trừ cước hàng trả của đơn khác, bưu tá giữ tiền, chuyển nhầm tài khoản |
| Sàn Shopee, TikTok Shop | 9 | Tiền hoàn của đơn cũ bị trừ vào đợt trả mới, sàn giữ lại một phần |

Chỉ lấy tình huống của cửa hàng bán cho người tiêu dùng, đúng nhóm khách hàng ở BRD mục 1.4. Nhóm đọc hơn 60 trang rồi bỏ các ca giữa hai doanh nghiệp như công nợ hợp đồng, thưởng đại lý.

## Một cặp ca trông như thế nào

Người bán trên diễn đàn eBay: *"They held the cost of shipping on the second item out of my first payout."* Phí gửi của đơn thứ hai bị trừ vào tiền của đơn thứ nhất.

GHN chuyển 199.600 đ. Có hai đơn cùng thực nhận 245.100 đ và hai đơn hoàn cùng cước 45.500 đ, nên **bốn cách ghép cùng đúng từng đồng**.

| Ca | Nội dung chuyển khoản | Đáp án |
|---|---|---|
| [S38](cases.md#s38) | "GHN COD tru cuoc don hoan" | Để ngỏ, xin bảng kê của GHN |
| [S39](cases.md#s39) | "GHN COD don 8901 tru cuoc don 8904" | Trả đơn 8901, trừ cước đơn 8904 |

## Các tệp

| Tệp | Nội dung |
|---|---|
| [cases.md](cases.md) | Từng ca: câu trích, chứng từ dựng lại, đáp án, câu trả lời của Agent |
| [sources.csv](sources.csv) | 30 tình huống trên 28 trang: đường dẫn, ngày mở, câu trích |
| [provenance.csv](provenance.csv) | Mỗi ca lấy gì từ nguồn, nhóm thêm gì, đáp án dựa vào đâu |
| [answers.csv](answers.csv) | Đáp án, khóa trước khi chạy AI |
| [package](package/data) | Đơn, thanh toán, vận đơn, hoàn tiền, phiếu hỗ trợ và sao kê |

## Đọc kết quả cho đúng

- **Tên, mã, ngày và phần lớn số tiền là giả lập.** Chỉ tình huống và câu trích là thật.
- **Nhóm thêm chi tiết để tạo cặp ca.** 22 ca là biến thể do nhóm đặt, 11 ca có nguyên nhân do nguồn xác nhận, 12 ca chính nguồn nói chưa đủ căn cứ.
- **21 ca chuyển khoản đã chạy trong lúc phát triển.** Prompt không được chỉnh theo từng ca đó. 24 ca hãng và sàn chưa từng chạy trước lần đầu nói trên: giải 9/9, để ngỏ 15/15.
- **Bản hiện hành không phải kết quả mù.** Nhóm đã xem lỗi của lần đầu trước khi sửa.
- **Đáp án do nhóm đặt.** Chưa có kế toán độc lập chấm lại.
- **Một số nguồn là bài của hãng cung cấp dịch vụ,** không phải lời kể của một cửa hàng cụ thể.
- **Mẫu nhỏ,** mỗi ca một lượt. Tỷ lệ này không dự đoán độ đúng trên dữ liệu thật.
- **Agent không học từ bộ này.** Phần học đo riêng ở [bộ ca nhóm viết](../hard-cases/README.md#agent-có-học-được-không).

## Kiểm lại và chạy lại

```bash
python -B -m scripts.hard_cases.build                                   # tạo lại dữ liệu và đáp án
python -B -m scripts.hard_cases.provenance --check                      # mở lại từng trang, tìm câu trích
python -B -m scripts.hard_cases.evaluate --split sourced                # các cách không dùng AI
python -B -m scripts.hard_cases.evaluate --split sourced --live         # thêm Investigation Agent
```

Lần kiểm ngày 23/12/2026 tìm thấy câu trích ở 28/30 nguồn. IN07 và IN08 chặn máy đọc tự động nên phải mở bằng trình duyệt.
