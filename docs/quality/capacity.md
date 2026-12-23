# Finora xử lý được bao nhiêu đơn, đúng đến đâu?

Đo ngày 22/12/2026 trên một laptop (Intel i5-12500H, 16 GB RAM), dữ liệu mô phỏng của đề. Phần đối soát chạy trên **một nhân CPU**.

**Kết luận.** Finora đối soát xong **12.000 đơn của 200 cửa hàng trong 51 giây**, tức khoảng 233 đơn mỗi giây. Kết quả của từng cửa hàng không đổi khi khối lượng tăng năm lần. AI không chạy trên mọi đơn: chỉ 23% đơn thành hồ sơ, và quy tắc đã xác định được nguyên nhân của 546/550 hồ sơ đó.

## Đối soát bằng quy tắc

| Khối lượng | Đọc và kiểm tệp | Tính tiền, tìm lệch | Ghi cơ sở dữ liệu | Tổng | Tốc độ | Cửa hàng ra kết quả khác |
|---|---:|---:|---:|---:|---:|---:|
| 40 cửa hàng, 2.400 đơn, 550 hồ sơ | 1,7 giây | 0,7 giây | 3,1 giây | **5,5 giây** | 436 đơn/giây | 0 |
| 200 cửa hàng, 12.000 đơn, 2.750 hồ sơ | 12,5 giây | 4,6 giây | 34,4 giây | **51,5 giây** | 233 đơn/giây | 0 |

- **Nút thắt là ghi đĩa**, chiếm hai phần ba thời gian. Phần tính tiền chỉ mất trung vị 0,02 giây một cửa hàng.
- **Phép thử chất lượng khi tải tăng.** Bản 200 cửa hàng là bộ dữ liệu của đề nhân năm. Mỗi bản sao phải ra đúng số hồ sơ, nguyên nhân, trạng thái và số tiền như bản gốc. Không cửa hàng nào lệch.
- **Dao động giữa các lượt.** Khi máy chạy pin và gần hết RAM, cùng khối lượng 12.000 đơn mất 72 giây. Một lượt khác bị máy ngủ giữa chừng nên bị loại.

**Quy đổi.** Ở 233 đơn mỗi giây, một nhân CPU xử lý được khoảng 840.000 đơn mỗi giờ. Kịch bản cơ sở có 4.400 cửa hàng hoạt động ở năm thứ ba. Nếu mỗi cửa hàng nạp lại 60 đơn mỗi ngày thì có 264.000 đơn, mất khoảng 19 phút. Đây là phép suy ra, chưa chạy thử ở quy mô đó.

## Nhiều người mở cùng lúc

Mỗi người gọi API liên tục, không nghỉ. Người dùng thật có lúc dừng đọc, nên mỗi luồng ở đây nặng hơn một người thật.

| Số luồng gọi liên tục | Yêu cầu mỗi giây | 95% mở hồ sơ công việc trong | 95% đọc tiến độ trong | Yêu cầu lỗi |
|---:|---:|---:|---:|---:|
| 5 | 125 | 0,13 giây | 0,10 giây | 0 |
| 20 | 167 | 0,43 giây | 0,26 giây | 0 |
| 50 | 437 | 0,25 giây | 0,22 giây | 0 |

Lần đo đầu có 10 yêu cầu bị từ chối ở mức 50 luồng, do hàng chờ kết nối chỉ có 5 chỗ. Đã tăng lên 128 trong [server.py](../../src/backend/api/server.py), đo lại còn 0. Mức 20 luồng chậm hơn mức 50 vì máy còn chạy việc khác lúc đo.

## Phần có AI

| Câu hỏi | Trả lời |
|---|---|
| Bao nhiêu đơn cần AI? | 2.400 đơn sinh 550 hồ sơ (23%). Trong đó 219 khoản còn đang trên đường về, chỉ cần theo dõi |
| Một hồ sơ mất bao lâu? | Trung vị 14 giây điều tra và 16 giây soạn đề xuất, đo trên bốn ca demo |
| Một giờ được bao nhiêu? | Khoảng 440 hồ sơ khi chạy bốn hồ sơ cùng lúc, suy ra từ hai số trên |
| Giới hạn nằm ở đâu? | Hạn mức gọi của nhà cung cấp mô hình. Chạy tám hồ sơ cùng lúc thì Gemini từ chối và Finora chuyển về quy tắc. Cần hạn mức riêng khi mở rộng |
| Người dùng có phải chờ AI không? | Không. Số tiền, hạn và chứng từ có ngay từ quy tắc. Lời AI đến sau |

## Chất lượng

| Phép thử | Kết quả | Nói lên điều gì |
|---|---|---|
| 50 đơn thực hành có đáp án của đề | 50/50 dòng khớp: 41/41 số tiền và 42/42 ngày có đáp án, tám dòng để trống cả hai | Quy tắc tính tiền đúng với đề |
| 2.400 đơn của đề | 100% có kết quả. 82 đơn chưa thể dự báo, có ghi lý do | Không bỏ sót đơn |
| 4 hồ sơ sự cố đủ chứng từ để ghép, năm lượt mỗi hồ sơ | Quy tắc bỏ ngỏ cả 4, AI đúng 20/20 lượt | AI giải phần quy tắc bỏ ngỏ, lượt nào cũng như nhau |
| 7 hồ sơ sự cố không được ghép, năm lượt mỗi hồ sơ | 35/35 lượt để ngỏ hoặc bác đúng | AI không đoán bừa |
| 12 đơn sau khi kế toán dạy cách ghi riêng | 0/12 lên 12/12 | Finora học được từ kế toán |

Ba dòng cuối dùng hồ sơ giả lập, không phải độ đúng trên dữ liệu thật. [Sáu sự cố dựng lại](../../datasets/incident-cases/README.md). Chi tiết ở [báo cáo đánh giá](../submission/evaluation.md).

## Giới hạn

- Một tiến trình và SQLite. Đủ cho đợt thử 12 cửa hàng. Từ hai tiến trình trở lên cần PostgreSQL, chưa đo.
- Khối lượng lớn là dữ liệu nhân bản, không phải cửa hàng khác nhau thật.
- Chưa đo một cửa hàng có hàng chục nghìn đơn mỗi tháng, chưa đo ghi đồng thời từ nhiều kế toán.

## Chạy lại

```bash
python -B scripts/measure_capacity.py --part orders --copies 1 5
python -B scripts/measure_capacity.py --part users
```

Mỗi lệnh mất khoảng một phút, không gọi mô hình. Số gốc ở [capacity-results.json](capacity-results.json).
