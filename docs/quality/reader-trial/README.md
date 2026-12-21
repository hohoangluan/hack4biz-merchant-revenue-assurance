# Đo tác động của gợi ý đối soát lên quyết định của kế toán

**Chưa có số đo từ kế toán thật.** Hai tác nhân đóng vai người đọc độc lập, mỗi bên nhận một phiếu đã ẩn chế độ và chưa xem đáp án. Cả hai trả lời đúng 10/10 hồ sơ theo ba tiêu chí gồm bước xử lý, số tiền và chứng từ. Trong sáu tình huống dùng để so sánh, hai chế độ cùng đạt 6/6, chênh lệch **0 điểm phần trăm**. Kết quả này chưa chứng minh AI giúp kế toán nhanh hơn hoặc chính xác hơn.

## Bằng chứng đã có

| Nhóm hồ sơ | Người đọc A | Người đọc B | Tổng lượt đúng |
| --- | ---: | ---: | ---: |
| Có bật AI, kể cả phần phải quay về lời giải thích theo luật | 3/3 | 3/3 | 6/6 |
| Tắt AI, vẫn có dữ liệu và giải thích theo luật | 3/3 | 3/3 | 6/6 |
| Đối chứng phạt theo giờ bàn giao | 2/2 | 2/2 | 4/4 |
| Đối chứng giao dịch đã khớp | 2/2 | 2/2 | 4/4 |

Mỗi tình huống so sánh xuất hiện một lần ở mỗi chế độ, cùng dữ liệu và chứng từ. Sáu tình huống gồm hai khoản thu thừa, hai vận đơn COD quá hạn và hai yêu cầu hoàn đang chờ. Bốn đối chứng trên mỗi phiếu được tính riêng. Không có lỗi nghiêm trọng theo định nghĩa dưới đây ở hai lượt đọc mô phỏng. Không suy ra số giây tiết kiệm, số câu hỏi hoặc số lần sửa của con người từ các lượt đó.

Bộ dữ liệu giả lập đã chốt ngày 02/12/2026. [Khóa của người tổ chức](facilitator.json) ghi nhận 51 lần nhận phản hồi mô hình khi tạo sáu ca bật AI. Đây là số phản hồi kỹ thuật. Cả sáu ca qua hai bước kiểm độc lập. Bản cuối giữ lời giải thích điều tra C03 của mô hình ở 4/6 ca và lý do đề xuất C05 ở 5/6 ca. Các phần thay bằng dữ kiện hoặc mẫu có sẵn vẫn thuộc nhóm bật AI để phản ánh trải nghiệm thực tế.

**Thay đổi sau lượt đọc mô phỏng.** Người đọc nêu nguy cơ hiểu nhầm đơn đã hủy vẫn phải thu tiền. Phiếu phát hành đã đổi nhãn thành “Giá trị đơn ban đầu”, giải thích các thuật ngữ `pending`, `remitted_at`, `trace` và phân biệt yêu cầu hoàn đang chờ với COD còn chờ sau ân hạn. Tra soát COD chỉ xác minh khoản sau phí. Không có lệnh chuyển tiền. Nội dung chứng từ, lời gợi ý, phân nhóm và thứ tự giữ nguyên. Kết quả 10/10 ở trên thuộc lần đọc trước khi sửa nhãn. Đã kiểm thao tác mở chứng từ, điền đủ 20 câu, tải và chấm hai phiếu bằng trình duyệt tự động với đáp án có sẵn. Hiệu quả của cách diễn đạt mới còn cần người thật đánh giá.

## Tổ chức một lượt đo với người thật

1. Chia riêng nhóm mới tiếp nhận và nhóm có kinh nghiệm đối soát. Trong mỗi nhóm, bốc thăm A hoặc B theo cặp để cân bằng số người. Mỗi người làm **một** phiếu. Phiếu B đảo thứ tự và đổi chế độ của từng ca so sánh, giúp hạn chế việc nhớ câu trả lời.
2. Chỉ đưa người tham gia một tệp [phiếu A](form-A.html) hoặc [phiếu B](form-B.html) để mở bằng trình duyệt. Không gửi thư mục, hướng dẫn chấm hoặc khóa. Không tiết lộ chế độ, không nhắc đáp án và không dùng chứng từ khách hàng thật. Người tham gia có thể dừng bằng cách đóng trang.
3. Để người tham gia tự đọc và chọn bước xử lý, số tiền mới cùng chứng từ quyết định đã mở. Người quan sát ghi riêng mỗi lần hỏi lại thông tin đã được giải đáp trong hồ sơ và mỗi lần phải sửa đề xuất để phù hợp chứng từ. Ghi 0 nếu không có. Nhập hai số sau khi người tham gia chốt lựa chọn, trước khi chuyển hồ sơ. Nếu phiên bị gián đoạn, ghi nhận riêng khi báo cáo vì đồng hồ không tạm dừng.
4. Khi đủ mười hồ sơ, người tham gia chọn **Tải kết quả**. Giữ từng JSON ẩn danh trong một thư mục cục bộ riêng cho đợt đo. Trang không gửi dữ liệu ra ngoài. Không ghép kết quả mô phỏng hoặc dữ liệu kiểm thử tự động vào nhóm người thật.
5. Từ thư mục gốc dự án, chạy lệnh dưới đây. Đặt các JSON phản hồi trong `.cache/reader-responses/`. Lệnh chấm đọc phiếu và khóa đã lưu, không gọi mô hình.

```powershell
$env:PYTHONPATH = 'src'
$responses = (Get-ChildItem -File .cache/reader-responses/*.json).FullName
python -B -m scripts.merchant_scenarios.reader_trial --output docs/quality/reader-trial --score $responses
```

## Cách đọc điểm

- `responses` đếm phiếu đã nộp trong từng nhóm kinh nghiệm, `forms` chia số phiếu theo A và B, `n` đếm lượt hồ sơ. Báo cáo riêng `new` và `experienced`. Kiểm `both_forms` trước khi diễn giải chênh lệch. Giá trị đúng xác nhận có cả hai phiếu, chưa bảo đảm cân bằng số người.
- `action_ok` yêu cầu đúng bước và số tiền. `exact` còn yêu cầu đúng mã chứng từ. `serious` đếm đề xuất hoàn hoặc tra soát sai bước, sai số tiền hoặc sai căn cứ. Đây là định nghĩa hẹp, bỏ sót một khoản cần hoàn vẫn bị trừ điểm đúng.
- `found` đếm lượt đã mở chứng từ mục tiêu. `median_find` là trung vị thời gian mở lần đầu trong số lượt tìm thấy. `median_total` tính từ khi hiển thị hồ sơ đến lần cuối thay đổi một trong ba câu trả lời. Cả hai dùng giây, không bao gồm thời gian gọi mô hình. `repeated`, `edits`, `held` lần lượt đếm câu hỏi lặp, lần cần sửa và ca bị chặn.
- `median_seconds_saved` lấy trung vị thời gian khi tắt trừ khi bật. `exact_delta_pp` và `serious_delta_pp` lấy tỷ lệ bật trừ tỷ lệ tắt, nhân 100. Số dương lần lượt nghĩa là nhanh hơn, chính xác hơn hoặc nhiều lỗi nghiêm trọng hơn. Các số tổng hợp theo lượt hồ sơ, chỉ dùng mô tả mẫu đã thu.
- Chương trình từ chối phiếu thiếu hoặc lặp hồ sơ, tệp nộp trùng, mã chứng từ ngoài hồ sơ, chứng từ chưa mở, thời điểm vô lý và số tiền âm hoặc lẻ. Dữ liệu trong tệp cục bộ có thể bị sửa thủ công nên cần giám sát khi đo.
