# Finora v2 · Những điểm nên sửa trước khi giao viết mã

Đề xuất cho [kiến trúc ngày 17/12](../../architecture/finora-architecture-v2.md). [Bằng chứng](README.md) · [Kết quả AI thật](live-results.md). Bản này để thảo luận, chưa thay thế tài liệu kiến trúc đang dùng.

## 1. Giữ mô hình, đổi tiêu chí hoàn thành

Giữ 6 trụ, 10 module trong một backend, cùng một kho giao dịch và tiến trình xử lý nền. Một kế toán phải trả lời được bốn câu khi mở bất kỳ chênh lệch nào.

1. Chênh giữa hai nguồn nào, tính tại thời điểm nào và còn thiếu nguồn nào?
2. Còn nghĩa vụ bao nhiêu và **ngay bây giờ** được phép đề nghị xử lý bao nhiêu?
3. Ai đang giữ việc, hành động tiếp theo là gì, khi nào kiểm tra lại?
4. Chứng từ mới nhất thay đổi điều gì trên phiếu đã lập, đã ký hoặc đã bàn giao?

Đưa bốn câu vào §1. Mục tiêu của demo localhost là người khác tự nhập, xử lý và kiểm lại được một vụ xuyên kỳ. Độ trễ mở hồ sơ giữ là mục tiêu cần đo. Không mặc định có sẵn đồng bộ ngân hàng, sàn hoặc hãng vận chuyển ngoài bộ thử.

## 2. Sửa §3 và §5 theo một ví dụ xuyên suốt

Một đơn 931.000 đ có hai lần thu thành công, mỗi lần 931.000 đ. Giả sử đã xác minh đúng đơn, hai mã giao dịch khác nhau, nguồn đủ, không có lần đảo. Các dòng dưới là trạng thái của cùng nghĩa vụ khi chứng từ đến dần. Đây là **kỳ vọng thiết kế**, chưa phải kết quả engine hiện tại.

| Chứng từ vừa biết | Còn phải hoàn | Đang chờ | Có thể đề nghị mới tối đa | Việc trên màn hình |
|---|---:|---:|---:|---|
| Hai lần thu, chưa hoàn | 931.000 | 0 | 931.000 | Chuẩn bị đề xuất, kiểm hai người duyệt theo quy tắc sổ |
| Nhận biên nhận đã hoàn 300.000 | 631.000 | 0 | 631.000 | Dừng phiếu 931.000 nếu chưa bàn giao. Làm rõ phần thay đổi và ký lại |
| Đã gửi yêu cầu cho 631.000 còn lại | 631.000 | 631.000 | 0 | Theo dõi đúng mã hoàn, giao người kiểm kết quả |
| Có chứng từ hoàn thành 631.000 | 0 | 0 | 0 | Đóng phần tiền khách. Phí hoặc chỉnh sổ còn thiếu tiếp tục theo việc riêng |
| Nhập lại biên nhận cuối | 0 | 0 | 0 | Không tạo việc mới hoặc tính thêm tiền |

Nếu nguồn cho biết khoản đang chờ thất bại thì xác minh trạng thái cuối trước khi cho lập lại. Nếu chỉ thiếu tệp hoàn tiền thì số có thể đề nghị là **chưa xác định** và tạm dừng thao tác. Nếu đã bàn giao phiếu cũ, giữ nguyên lịch sử, tìm kết quả ngoài Finora trước khi phát sinh bất kỳ yêu cầu thay thế nào.

### Hợp đồng tối thiểu cần ghi rõ

| Ranh giới | Phần bổ sung vào v2 | Phép thử quyết định |
|---|---|---|
| F1 → M1 | Nhập bản sửa phải chỉ ra bản bị thay thế, phạm vi, độ phủ, thời điểm nghiệp vụ và lúc hệ thống biết. | Tệp tới trễ làm thay đổi đúng nghĩa vụ. Phát lại không sinh bản sao. |
| M1 → M3 | Mã nghĩa vụ ổn định qua các lần tính, phiên bản, bên hưởng, số gốc, đã xử lý, đang chờ, còn mở, trần đề nghị mới, nguồn và độ chắc chắn. Có thể mở việc ở cấp giao dịch, lô, ngày quỹ. | Tách phần trả hợp lệ khỏi thu trùng. Lô còn thiếu 30.000 đ giữ một việc 30.000 đ. Hai vế sửa sổ 64.000 đ tạo một việc. |
| M2 ↔ M1 | Phản chứng có mã nguồn và mệnh đề bị phản bác. M1 trả nhận, bác có lý do, hoặc cần bổ sung. Nếu còn mâu thuẫn ảnh hưởng tiền, chỉ mở việc xác minh. | Hai lần trả vừa đủ không được sinh phiếu hoàn. Một bảng kê cho 12 đơn chỉ cần hỏi một lần. |
| M3 ↔ F3 | Phiếu ghi rõ nghĩa vụ nào, phiên bản nào và số nào. Tính lại quyền, kiểm phiên bản và rủi ro khi trình, ký và bàn giao. | Chứng từ đến giữa hai chữ ký làm mất hiệu lực phiếu liên quan. Nghĩa vụ độc lập trong cùng hồ sơ vẫn xử lý được. |
| F4 → F3 | Mô hình chỉ kiểm tính hợp lý. Mọi chốt tiền bắt buộc thuộc mã nghiệp vụ ngay cả khi không bật Gemini. Kết quả AI tới trễ không áp vào bản mới. | Cùng hồ sơ khi tắt AI, lỗi mạng và AI đồng ý sai vẫn cho cùng số tiền tối đa. Khi bật chế độ bắt buộc, lỗi AI giữ nháp chờ kiểm. |
| F2 → M1/M3 | Phân biệt tín hiệu thay đổi với phiên bản điều khoản đã phê duyệt và có hiệu lực. | Thay văn bản dự thảo không làm đổi số hoặc mất chữ ký. |
| M4 → chủ | Tách quyết định giữ, đổi, thêm, bỏ kênh khỏi thử nghiệm cải tiến. Nêu mẫu số và nhóm so sánh. | Dòng tiền mặt không dùng kết quả của MoMo. Dù chưa đóng vụ nào, chủ vẫn có đánh giá từng kênh đủ dữ liệu. |

Ở §5 bổ sung hai nhánh sau khi M1 phát hành. Ca đủ căn cứ đi thẳng M3. Ca cần xác minh đi M2 rồi quay về M1 khi có bằng chứng mới. M3 có thể mở việc thu thập chứng từ trong khi chờ. Ghi rõ bên nhận cho `SourceBatchSuperseded`, `ObligationChanged`, `AnswerRecorded` và `ConsentChanged`. Tách `PolicyChangeDetected` khỏi `PolicyPublished`. Mỗi lần xử lý kiểm mã sự kiện và phiên bản nguồn.

## 3. Sửa §2, §3 và §11 về C13

Đề nghị bỏ câu “Lệnh sửa bối cảnh, tùy chọn, ghi chú từ UI đều đi vào M5”. Hãy để kế toán thao tác một lần trong hồ sơ. E1 chuyển nội dung cho nơi chịu trách nhiệm về tác động của nó.

- “Tôi muốn bảng gọn hơn” lưu thành tùy chọn cá nhân ở E1, tách khỏi dữ liệu đưa cho AI.
- “Quầy báo đã hoàn” là lời xác nhận ở M2. Tệp biên nhận đi qua F1 và M1 đối chiếu.
- “Hãng hẹn thứ Sáu” đi vào M3 kèm người theo dõi. Đổi kế toán vẫn nhận lại việc.
- “Hãng này thường cần bảng kê kèm mã vận đơn” có thể lưu thành quy ước M5 sau khi người có quyền xác nhận. Thiếu tên hãng thì không tự áp dụng.
- Chủ chọn thử quy trình mới thuộc M4. M5 chỉ giữ mục tiêu, ràng buộc và kinh nghiệm tái sử dụng. Chữ ký và đồng ý chia sẻ thuộc F3.

## 4. Sửa §4, §7–8 và §10–13 về phạm vi

**Đã rõ từ chủ dự án.** Ưu tiên localhost. Có thể bỏ dịch vụ HTTP cơ sở dữ liệu khi cần. Được đổi tên package ngay trong vòng này. Chưa cần pilot. Tách rõ các quyết định đó khỏi đề xuất kỹ thuật còn phải chọn.

**Đề xuất kỹ thuật.** Dùng một giao dịch cho ghi trạng thái, nhật ký và sự kiện. Chọn SQLite truy cập trực tiếp hoặc PostgreSQL cục bộ theo phép thử ghi đồng thời và khôi phục. Chưa cần hai hệ quản trị song song. Không để tác vụ mô hình giữ khóa phục vụ toàn bộ merchant. Tách việc chuyển kho khỏi bước gộp `recovery` và `resolution` thành `cases`. Giữ đường dẫn API và so đầu ra sau từng bước. Chỉ mở tunnel khi có kiểm soát người truy cập.

**Thứ tự kiểm chứng sau khi chốt.** Đúng tiền và giới hạn hành động → một hồ sơ đi hết từ nhập bổ sung tới phần còn mở → quyền và hành vi khi mất kết nối → trải nghiệm hai vai, tri thức và so sánh kênh → đồng bộ demo, tài liệu và bằng chứng cho giám khảo. Việc gộp package có thể tiến hành ngay khi đã có kiểm thử bảo vệ hành vi phần tương ứng.

Bộ 01–08 hiện giao viết tài liệu L2. Khi chuyển sang giao viết mã, cần đổi tiêu chí hoàn thành của từng việc thành thay đổi chạy được, ca kiểm thử độc lập và kết quả trên luồng thật. Chỉ chuẩn bị phân công sau khi thống nhất các thay đổi kiến trúc.
