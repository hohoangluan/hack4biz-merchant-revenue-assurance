# C04 · Human Verification

## Mục đích

Trả lời câu hỏi: "Ai đã kiểm nguyên nhân này và kết luận thế nào?". Kế toán đọc phát hiện rồi chọn xác nhận, sửa hoặc bác bỏ. Đây là điểm con người chịu trách nhiệm trước khi có đề nghị nào được ký.

Mã nguồn: [`investigation/human.py`](../../src/backend/investigation/human.py), phần chặn ở [`governance/evidence.py`](../../src/backend/governance/evidence.py).

## Quyết định gì, không quyết định gì

| Quyết định | Không quyết định |
|---|---|
| Nguyên nhân được chấp nhận, sửa hay bác bỏ | Số tiền. Muốn đổi số tiền phải có chứng từ mới để C02 tính lại |
| Chứng từ gốc đã được người xem hay chưa | Hành động và người ký (C05, C11) |
| Có lưu ghi chú thành kinh nghiệm chờ duyệt không | Tự đưa ghi chú vào tri thức đã xác nhận (C14) |

## Đầu vào và đầu ra

- `record_disposition(store, principal, case_key, disposition, ...) -> HumanDisposition`, lưu ở Z4b. Bản ghi có người, thời điểm, bản dữ liệu và lý do.
- `get_questions(scope, report)` gộp việc xác minh của C02 với gợi ý của Agent.
- `finding_basis(ctx, release, case)` tạo mã băm của các dữ kiện đã xem.
- API: `GET .../questions`, `POST .../disposition`.
- Sự kiện: `HumanDispositionRecorded`.

## Quy tắc

Yêu cầu [US-M9](../brd/brd.md#us-m9), quy tắc R13.

| Lựa chọn | Điều kiện | Kết quả |
|---|---|---|
| `confirmed` | Vai trò kế toán | Mở đường ký khi các điều kiện khác đã đủ (AC-M9.1) |
| `corrected` | Có lý do và một mã nguyên nhân hợp lệ | Hồ sơ ở trạng thái còn tranh luận, chỉ còn xin chứng từ 0 đồng. Danh sách chứng từ và nhóm phụ trách lấy theo nguyên nhân đã sửa (AC-M9.3) |
| `rejected` | Có lý do | Như trên, chuyển kiểm thủ công |

1. **Thiếu lý do bị từ chối.** Sửa hoặc bác bỏ mà để trống lý do sẽ báo `ReasonRequired` (AC-M9.4).
2. **Xác nhận gắn với dữ kiện.** Bản dữ liệu mới có cùng dữ kiện thì xác nhận còn hiệu lực. Dữ kiện đổi, hoặc đối tác từ chối yêu cầu đã gửi, thì phải xem lại.
3. **Chưa xác nhận thì chưa ký.** Recovery có thể soạn phương án trước. Ký hoặc bàn giao khi chưa có xác nhận sẽ nhận HTTP 409 `confirmation_required`. Việc kiểm nằm trong cùng giao dịch ghi chữ ký.
4. **Trường hợp không cần xác nhận.** Hẹn kiểm lại, không cần hành động và xin chứng từ 0 đồng không ảnh hưởng sổ.
5. **Hãng báo đã chuyển tiền.** Kế toán ghi `reported_remittance` khi bác phát hiện COD. Hồ sơ chuyển sang xin mã phiên và tài khoản đích, không đòi lại tiền (AC-M5.2).
6. **Gỡ trạng thái giữ.** Cần người xác nhận đã xem bản gốc (`reviewed_original`) kèm ghi chú.

## Lỗi và dự phòng

- Phiên bản hồ sơ đã đổi: trả `stale_version`, người dùng tải lại rồi quyết định.
- AI không chạy: kế toán vẫn đánh giá được vì phát hiện, chứng từ và câu hỏi đến từ C02.
- Ghi chú tối đa 2.000 ký tự và được che thông tin cá nhân trước khi lưu.
- Lần bị chặn vì chưa xác nhận được ghi nhật ký `finding_confirmation_required`.

## Kiểm thử

- [`test_finding_confirmation.py`](../../tests/backend/api/test_finding_confirmation.py): chặn ký, chặn bàn giao, hiệu lực qua bản dữ liệu mới.
- [`test_evidence_gate.py`](../../tests/backend/recovery/test_evidence_gate.py), [`test_review_guards.py`](../../tests/backend/recovery/test_review_guards.py): hồ sơ còn tranh luận hoặc đang giữ.
- [`test_review_work.py`](../../tests/backend/api/test_review_work.py): giao việc kiểm từ khuyến nghị kênh.

## Giới hạn

- Khi kế toán sửa mã nguyên nhân, hệ thống lưu mã mới và lý do nhưng chưa tự lập phương án đòi tiền theo mã đó. Cần chứng từ mới.
- Chưa có hàng đợi riêng cho từng câu hỏi xác minh. Câu hỏi hiển thị trong hồ sơ.
- Demo chọn tài khoản có sẵn, chưa xác minh danh tính người thật.

## Lịch sử thay đổi

- 22/12/2026: viết lại theo mã đang chạy, thêm bước xác nhận bắt buộc trước khi ký.
