# Độ trễ khi C03 đọc trước chứng từ

Hai lượt chạy độc lập ngày 20/12/2026 dùng cùng sáu hồ sơ giả lập. **Số phản hồi từ nhà cung cấp giảm từ 49 xuống 40, tương đương 18,4%.** Trung vị thời gian tạo trọn bộ điều tra C03 và phương án C05 giảm từ **52,18 xuống 50,90 giây mỗi hồ sơ**. Bốn hồ sơ nhanh hơn và hai hồ sơ chậm hơn. Mẫu nhỏ và thời điểm gọi khác nhau, nên chưa thể tách riêng tác động của việc đọc trước khỏi biến động khi gọi mô hình.

## Thời gian từng hồ sơ

Đơn vị là giây. Số dương ở cột chênh lệch nghĩa là lượt sau mất ít thời gian hơn. Hai cột phản hồi đếm sự kiện `received` ở cả C03 và C05, kể cả bước kiểm độc lập. Số này không cho biết riêng từng mô hình mất bao lâu hay có bao nhiêu lần thử thất bại.

| Ca | Trước | Có đọc trước | Chênh lệch | Phản hồi trước → sau | Quyết định giữ nguyên | Số người cần duyệt |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| P06 | 49,427 | 51,025 | −1,598 | 7 → 7 | Trình hoàn 500.000 đ | 2 |
| C08 | 54,130 | 54,967 | −0,837 | 9 → 8 | Tra soát COD 550.450 đ | 1 |
| R05 | 51,869 | 51,076 | +0,793 | 8 → 6 | Chờ hoàn, đề nghị mới 0 đ | 0 |
| R01 | 52,490 | 50,774 | +1,716 | 8 → 7 | Trình hoàn 931.000 đ | 2 |
| C06 | 59,623 | 45,835 | +13,788 | 9 → 6 | Tra soát COD 530.750 đ | 1 |
| R10 | 51,099 | 37,474 | +13,625 | 8 → 6 | Chờ hoàn, đề nghị mới 0 đ | 0 |

Tổng sáu thời lượng giảm từ 318,64 xuống 291,15 giây, tương đương 8,63%. Phần giảm tập trung ở C06 và R10. Chương trình chạy tối đa hai hồ sơ cùng lúc nên tổng này không thể hiện thời gian chờ thực tế của cả lô. Chênh lệch giữa hai trung vị là 1,28 giây, tương đương 2,45%. Khi tắt mô hình, trung vị hai lượt lần lượt là 0,146 và 0,145 giây với 0 phản hồi từ nhà cung cấp.

**Mốc 30,62 giây** trong [bài đo thao tác của người đọc mô phỏng](ai-time-study.md) là tổng thời gian xử lý sáu hồ sơ sau khi đã có gợi ý. Đồng hồ của bài này dừng khi gợi ý vừa tạo xong. Chưa đo lại tốc độ đọc trên nội dung của lượt sau.

## Thay đổi và giới hạn kiểm tra

- [Hàm `_first_reads`](../../src/backend/investigation/agent.py) cho Terra nhận ngay kết quả đọc dấu vết và chứng từ đã che dữ liệu nhạy cảm. Chỉ áp dụng cho hồ sơ một đơn, tối đa 12 bước truy vết và 1–16 tham chiếu đủ điều kiện. Nếu hai phần đọc vượt 12.000 byte hoặc bị từ chối, C03 bỏ cả gói và dùng cách đọc thông thường. Hai lần đọc trước dùng hai trong sáu lượt công cụ. Nhật ký riêng từng lượt công cụ không có trong bản đo thời gian nên chưa xác định được mức sử dụng cho từng ca.
- [Chương trình đo](../../scripts/merchant_scenarios/time_study.py) dùng Terra `cx/gpt-6.1-terra` và Gemini `gemini-decision-2` với kiểm bắt buộc. Đồng hồ bao gồm dựng hồ sơ, nạp tri thức, gọi mô hình, kiểm C11 và tạo lời giải thích cuối. Hai lượt bắt đầu lúc 13 giờ 28 và 14 giờ 25 giờ Việt Nam. Mỗi chế độ chỉ chạy một lần cho mỗi hồ sơ.
- Cả hai lượt có cùng mã đơn, trạng thái, giá trị, hạn chờ và chứng từ. Hành động, số tiền đề nghị mới và số người cần duyệt khớp giữa hai lượt và giữa hai chế độ. Đã đối chiếu với [kỳ vọng nghiệp vụ](../../datasets/merchant-scenarios/expected.csv). Đây là số chữ ký được yêu cầu, chưa có ai ký hay thực hiện giao dịch.
- Ở mỗi lượt bật AI, cả 6/6 hồ sơ đạt kiểm C11 ở C03 và C05. Lời giải thích C03 giữ câu của AI ở 4/6 ca. R05 và R10 dùng dữ kiện theo luật. Phần lý do C05 giữ câu của AI ở 6/6 ca trước và 5/6 ca sau. C06 ở lượt sau dùng lời giải thích dự phòng vì ngày nêu ra thiếu căn cứ (`ungrounded_date`). Không suy ra mọi câu do mô hình sinh đều đúng từ kết quả kiểm cuối.
- Không có ca bị chặn trong hai lượt đo. Để kiểm nhánh từ chối, 11 kiểm thử ngoại tuyến dùng phản hồi giả đã đạt, gồm giới hạn công cụ, quyền đọc, dữ liệu ngoài phạm vi, sửa tối đa một lần và loại kết luận khi C11 chặn.

## Đối chiếu ngoại tuyến

[Số đo và trường kiểm tra đã chọn](investigation-latency.json) giữ số giây chưa làm tròn của từng ca, số phản hồi, nguồn, trạng thái kiểm và quyết định. Tệp không chứa văn bản hồ sơ, nội dung gửi đi hay câu trả lời tự do. Hai nguồn là [lượt trước](ai-time-study/generation.json) và tệp cục bộ `.cache/cloudflare-ocr/timing-preload/generation.json`. Có thể tính lại từ `runs.before.records` và `runs.first_reads.records` bằng cách lấy trung vị `live_elapsed_s` và cộng `live_audit.calls`. Kiểm tra nhánh chặn mà không gọi nhà cung cấp bằng lệnh sau từ thư mục gốc.

```powershell
python -B -m pytest -q tests/backend/investigation/test_first_reads.py tests/backend/investigation/test_investigation.py::test_investigation_holds_after_at_most_one_correction
```
