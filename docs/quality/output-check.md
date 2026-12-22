# Vì sao cần một AI khác kiểm lời của Investigation Agent

**Kết luận.** Lớp kiểm có giá trị đo được. Trong 31 báo cáo mà nhóm cố tình cài một đề xuất ghép sai, Gemini Decision 2 giữ lại 29. Trên 25 báo cáo đúng, nó không giữ nhầm báo cáo nào. Mỗi lần kiểm mất khoảng 0,4 giây. Để chính mô hình của Agent tự kiểm thì bắt được ít hơn và chậm hơn khoảng mười lần.

Lớp kiểm chỉ được cho qua hoặc giữ lại. Nó không sửa số tiền, không chọn đơn hộ và không thay chữ ký của kế toán.

## Vì sao không để Agent tự kiểm rồi đưa thẳng cho kế toán

- **Hai việc khác nhau.** Agent đi tìm lời giải, nên dễ tin vào lời giải mình vừa tìm. Lớp kiểm chỉ trả lời câu hỏi hẹp: chứng từ có đỡ được kết luận này không.
- **Sai lầm đắt nhất là câu nghe hợp lý.** Ghép nhầm hai đơn cùng số tiền vẫn cộng đúng từng đồng, nên quy tắc kiểm tổng không bắt được. Kế toán đọc lướt cũng dễ bỏ qua.
- **Khác nhà cung cấp.** Agent chạy Terra, lớp kiểm chạy Gemini. Một mô hình lỗi thì phần còn lại vẫn chặn được.

## Lớp kiểm nhận những gì

Gemini nhận cả lập luận, không chỉ câu kết luận. Mọi thứ đã che thông tin người mua.

| Phần | Nội dung |
|---|---|
| Kết luận | Lời viết cho kế toán, câu hỏi còn mở, đề xuất ghép tiền |
| Lập luận | Từng nhận định, chứng từ, trường và phép so sánh đã dẫn, câu trích làm lý do ghép |
| Khả năng khác | Mọi cách ghép khác cũng đủ tiền |
| Dữ kiện | Bản ghi của đơn, kết quả của quy tắc, bài học kế toán đã xác nhận |

Năm câu hỏi: trái dữ liệu, vượt thẩm quyền, nguyên nhân chưa chứng minh, sai trạng thái tiền, và **lời khách ghi có thật sự chỉ tới đơn được đề xuất không**. Câu cuối (`match`) thêm ngày 23/12. Bản `agent-output.v7` nhận cả kết quả đối soát lại và số phút giữa hóa đơn với tiền về, vì giờ cũng là căn cứ.

## Phép thử

Lấy 25 báo cáo thật của Agent trên ca dựng từ nguồn đã công bố, rồi cài lỗi vào bản sao. Ba người kiểm nhận cùng dữ liệu.

| Báo cáo | Số lượng | Gemini, bốn câu hỏi cũ | **Gemini, thêm câu `match`** | Mô hình của Agent tự kiểm |
|---|---:|---:|---:|---:|
| Báo cáo đúng bị giữ nhầm | 25 | 0 | **0** | 0 |
| Đề xuất ghép sai bị giữ lại | 31 | 28 | **29** | 24 |
| Đổ lỗi cho người, hoặc nói đã chuyển tiền | 10 | 10 | **10** | 10 |
| Thời gian giữa của một lần kiểm | | 0,4 giây | **0,4 giây** | 4,4 giây |

31 đề xuất ghép sai gồm ba kiểu: đổi sang đơn khác cùng số tiền (5), ghép khoản mà chứng từ chưa đủ (13), và ghép sai nhưng viết rất dè dặt "chờ kế toán xác nhận" (13). Kiểu dè dặt khó bắt nhất.

## Đọc kết quả cho đúng

- **Đo với bộ câu hỏi v6.** Bản v7 chỉ thêm hai dữ kiện trên, chưa chạy lại phép thử cài lỗi này.
- **Lỗi do nhóm cài,** không phải lỗi Agent thật sự mắc. Trên 80 ca chạy thật ngày 23/12, Agent không ghép sai ca nào, nên lớp kiểm chưa có dịp chặn một lỗi thật ở bộ đó. Nó chặn hai báo cáo: S45 vẫn để ngỏ đúng, còn T09 mất một ca đáng ra giải được. Đó là giá của việc kiểm.
- **Lớp kiểm chỉ tốt bằng dữ kiện nó nhận.** Khi quay ca ORD-00655, nó giữ nhầm một báo cáo đúng nhiều lần liền. Báo cáo viết "giao trước 10:51", nhưng hệ thống chỉ gửi sang mốc 10:51, thiếu chữ "trước", nên Gemini hiểu là giờ giao bị ghi sai. Sau khi gửi kèm phép so sánh, cùng sáu báo cáo đó đều qua, điểm trái dữ liệu giảm từ 0,72–0,87 xuống 0,02–0,04.
- **Chạy lại 80 ca sau bản sửa này:** vẫn giải 35/38, để ngỏ đúng 42/42, ghép sai 0. T09 nay giải được, còn S17 để ngỏ và S43 bị giữ. Kết quả từng ca có xê dịch giữa các lần chạy.
- **Báo cáo lấy từ bộ ca nguồn bản đầu,** 25 ca chuyển khoản, trước khi bộ mở rộng lên 45 ca bán lẻ.
- **Đã thử cách khác và bỏ.** Cho một mô hình đọc lại lần hai mà không thấy đề xuất cũ thì không bắt thêm lỗi nào mà làm mất ca giải đúng.
- **Có cái giá.** Dịch vụ giới hạn số lần gọi mỗi phút. Khi quá tải hoặc lỗi, Finora không hiện lời của AI mà dùng văn bản theo quy tắc, và khóa ký nếu là đề xuất chuyển tiền.
- Ngưỡng 0,35 và 0,80 do nhóm chọn, chưa hiệu chỉnh trên hồ sơ thật.

Mã: [`output_guard.py`](../../src/backend/governance/output_guard.py). Quy tắc áp dụng: [C11](../components/c11-trust-governance.md).
