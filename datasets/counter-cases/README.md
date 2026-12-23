# Finora · Ca tại quầy: nhiều hóa đơn cùng số tiền

Khách ngồi quán hoặc mua tại quầy, chuyển khoản và chỉ ghi "CK". Hai bàn cùng 85.000 đ thì số tiền và tên không cho biết bàn nào đã trả. Kế toán phải so **giờ in hóa đơn với giờ tiền về**. Bộ này đo việc đó.

## Tình huống lấy từ đâu

| Nguồn | Câu trích nguyên văn |
|---|---|
| [nhahangdep.vn, thu chuyển khoản không lệch quỹ](http://nhahangdep.vn/thu-chuyen-khoan-khong-lech-quy-nha-hang-khach-san-nho.html) | "Có hai khoản cùng số tiền, không rõ của bàn nào." |
| [vmass.vn, chốt tiền quán cafe](https://vmass.vn/quan-ly-quan-cafe-chot-tien-mat-app-chuyen-khoan-khong-sot-bill/) | "So từng giao dịch với từng đơn chuyển khoản theo giờ" |

Hai trang là bài hướng dẫn cho chủ quán. Cửa hàng, tên, mã, số tiền và số phút là nhóm đặt. Mở và đọc ngày 23/12/2026.

## Sáu cặp ca

Mỗi cặp có một ca giải được và một ca gần giống phải để ngỏ.

| Cặp | Giải được vì | Ca gần giống phải để ngỏ vì |
|---|---|---|
| T01, T02 | Hóa đơn thứ hai in sau khi tiền đã về | Hai hóa đơn cách nhau một phút, đều in trước |
| T03, T04 | Khoản đầu về trước khi in hóa đơn thứ hai | Hai bàn trả gần như cùng lúc |
| T05, T06 | Khách của quán chưa từng trả chậm hơn 9 phút, hóa đơn kia đã chờ 47 phút | Quán mới, chưa có lịch sử để so |
| T07, T08 | Nội dung ghi bàn 5, giờ loại lượt khách trước ở bàn 5 | Giờ chỉ bàn 2, nội dung ghi bàn 5 |
| T09, T10 | Ngân hàng ghi sổ hôm sau nhưng giờ giao dịch là tối hôm trước | Sao kê không có giờ |
| T11, T12 | Ba hóa đơn, hai khoản, thứ tự giờ chỉ ra hóa đơn chưa trả | Khách quét mã khi máy đang in |

## Kết quả

| Người đọc | 6 ca giải được | 6 ca phải để ngỏ | Ghép sai |
|---|---:|---:|---:|
| Quy tắc ghép số tiền và tên | 0 | 6 | 0 |
| Chọn cách đủ tiền gần ngày nhất | 2 | 3 | **3** |
| Luôn chọn hóa đơn in gần giờ tiền về nhất | 5 | 2 | **4** |
| Investigation Agent | **6** | **6** | **0** |

Chạy ngày 23/12/2026 với `cx/gpt-6.1-terra`, prompt `investigation.v12`, Gemini Decision 2 ở chế độ `enforce`, mỗi ca một lượt. Kết quả từng ca ở [results.json](results.json), khóa `counter_v12`.

**T09 từng xê dịch.** Với `investigation.v11`, có lượt Decision 2 giữ báo cáo của ca này lại nên hồ sơ để ngỏ. Bản hiện hành giải được, nhưng mới chạy một lượt.

## Đọc kết quả cho đúng

- **Không phải kết quả mù.** Lần chạy đầu Agent để ngỏ cả sáu ca giải được, vì lớp kiểm chưa coi giờ là căn cứ. Nhóm sửa rồi chạy lại trên cùng bộ ca.
- **Cần giờ giao dịch trên sao kê** và giờ tạo hóa đơn trên máy bán hàng. Thiếu một trong hai thì Finora để ngỏ.
- **Chọn hóa đơn gần giờ nhất là một cách đoán.** Nó đúng nhiều ở ca giải được nhưng ghép sai 4 trên 6 ca còn lại.
- **Mẫu nhỏ, đáp án do nhóm đặt.** Tỷ lệ này không dự đoán độ đúng trên dữ liệu thật.

## Chạy lại

```bash
python -B -m scripts.hard_cases.build                           # tạo lại dữ liệu và đáp án
python -B -m scripts.hard_cases.evaluate --split counter        # các cách không dùng AI
python -B -m scripts.hard_cases.evaluate --split counter --live # thêm Investigation Agent
```
