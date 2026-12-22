# C06 · Resolution Lifecycle

## Mục đích

Trả lời câu hỏi: "Hồ sơ đang ở bước nào, việc gì làm trước, khi nào được đóng?". C06 giữ trạng thái hồ sơ, xếp hàng đợi, lập biên nhận bàn giao mô phỏng, theo dõi phản hồi và đóng khi có chứng từ.

Mã nguồn: [`src/backend/resolution/`](../../src/backend/resolution/), bảng chuyển trạng thái ở [`lifecycle.py`](../../src/backend/resolution/lifecycle.py), kiểm tra định kỳ ở [`api/case_monitor.py`](../../src/backend/api/case_monitor.py).

## Quyết định gì, không quyết định gì

| Quyết định | Không quyết định |
|---|---|
| Bước tiếp theo hợp lệ, thứ tự hàng đợi | Số tiền còn mở (C02) |
| Đóng hoặc mở lại theo chứng từ | Ai được ký, cần mấy chữ ký (C11) |
| Phân công và bàn giao ca giữa kế toán | Gửi yêu cầu cho đối tác |

## Đầu vào và đầu ra

- `sync_cases`, `queue`, `approve`, `reject`, `handoff`, `report_progress`, `evaluate_outcomes`. Trạng thái lưu ở Z6.
- `HandoffRecord` có mã `HOF-…` và nhãn mô phỏng, ghi rõ Finora không gửi thật.
- API: `GET .../queue`, `POST .../approve`, `/reject`, `/handoff`, `/progress`, `GET .../audit`.
- Sự kiện: `HandoffRecorded`, `CaseReopened`, `CaseOutcomeRecorded`.

## Quy tắc

Yêu cầu [BR-11](../brd/brd.md#br-11), [US-M4](../brd/brd.md#us-m4), [US-M10](../brd/brd.md#us-m10), quy tắc R07 và R13.

### Trạng thái và bước chuyển

| Từ | Sang |
|---|---|
| `open` | `proposed`, `resolved` |
| `proposed` | `awaiting_confirmation`, `awaiting_approval`, `watching`, `no_action`, `resolved`, `reopened` |
| `awaiting_confirmation` | `awaiting_approval`, `proposed`, `resolved`, `reopened` |
| `awaiting_approval` | `approved`, `rejected`, `proposed`, `resolved`, `reopened` |
| `approved` | `sent_simulated`, `handed_off`, `awaiting_approval`, `proposed`, `resolved`, `reopened` |
| `sent_simulated`, `handed_off` | `awaiting_response`, `resolved`, `reopened` |
| `awaiting_response` | `resolved`, `reopened` |
| `watching`, `no_action` | `proposed`, `resolved`, `reopened` |
| `rejected` | `proposed`, `resolved`, `reopened` |
| `resolved` | `reopened` |
| `reopened` | `proposed`, `resolved` |

Bước ngoài bảng ném `InvalidTransition`. `awaiting_confirmation` là phương án đã soạn nhưng kế toán chưa xác nhận nguyên nhân.

### Hàng đợi (R07)

Nhóm 1 là tiền của khách, mọi giá trị. Nhóm 2 là phạt sàn và tranh chấp thẻ chưa biết hạn hoặc còn không quá 2 ngày làm việc. Nhóm 3 là phần còn lại. Trong mỗi nhóm: chưa biết hạn đứng trước, rồi hạn sớm, số tiền lớn, cuối cùng là mã hồ sơ.

### Bàn giao và phản hồi

1. **Một yêu cầu, một biên nhận.** Gọi lại cùng yêu cầu trả cùng mã (AC-H2.6).
2. **Kiểm lại trước khi bàn giao:** xác nhận nguyên nhân, chữ ký, vai trò người ký, bản dữ liệu, điều khoản, Decision 2 và hạn.
3. **Sáu phản hồi do kế toán ghi:** `submitted`, `partner_acknowledged`, `partner_requested_evidence`, `partner_declined`, `partner_reported_paid`, `no_response`. Phản hồi không làm giảm số còn mở.
4. **Trả một phần.** Số còn mở giảm theo ghi Có đã phân bổ. Hồ sơ vẫn mở (AC-M10.1).
5. **Đối tác từ chối.** Hồ sơ quay lại điều tra, giữ nguyên số còn mở và lần bàn giao cũ. Kế toán phải xem và xác nhận lại nguyên nhân trước khi ký đề nghị mới (AC-M10.2). Riêng yêu cầu hoàn tiền khách chỉ được coi là thất bại khi có bản ghi hoàn thất bại.
6. **Đối tác im lặng.** Sau 5 ngày làm việc kể từ bàn giao, hoặc khi đến hạn hợp đồng nếu hạn đó sớm hơn, hồ sơ trở lại danh sách việc cần làm với tiêu đề “Nhắc đối tác” và tên người nhận chuyển cấp (AC-M10.3). Finora không tự gửi tin nhắn.

### Đóng và mở lại

- Chỉ đóng khi C02 thấy đủ chứng từ thực hiện. Biên nhận mô phỏng không tính là tiền thu hồi. Riêng nút phát lại chứng từ của bản demo có thể đóng hồ sơ với nhãn mô phỏng và số thu hồi bằng 0.
- Kết quả ghi một trong ba loại: tiền tự về, về sau khi can thiệp, thu hồi có liên hệ trực tiếp.
- Mở lại khi: nghĩa vụ xuất hiện lại, giao dịch bị đảo (AC-M10.4), hoàn tiền thất bại, đến ngày kiểm, bản dữ liệu của phương án đã đổi, hoặc đánh giá nguyên nhân thay đổi.

### Kiểm tra định kỳ

Tiến trình backend chạy lại mỗi `FINORA_MONITOR_SECONDS` giây, mặc định 300, giá trị 0 để tắt. Mỗi lượt kiểm hồ sơ đến hẹn, đóng khi có chứng từ, dời ngày khi còn ân hạn, mở lại khi có đảo. Ngày nghiệp vụ lấy theo mức bao phủ của dữ liệu, không theo đồng hồ máy. Lượt chạy không gọi mô hình, không ký và không bàn giao.

## Lỗi và dự phòng

- Hai người cùng thao tác: phiên bản cũ bị từ chối, không ghi đè.
- Ghi chữ ký, trạng thái, nhật ký và sự kiện nằm trong một giao dịch. Lỗi giữa chừng thì không phần nào được lưu.
- Lượt kiểm định kỳ lỗi thì giãn dần 1, 2, 4, 8 lượt. Việc lỗi hiện cho người dùng, không bị giấu.

## Kiểm thử

- [`test_resolution_domain.py`](../../tests/backend/resolution/test_resolution_domain.py): bảng chuyển trạng thái và mở lại.
- [`test_partner_response.py`](../../tests/backend/recovery/test_partner_response.py): đối tác từ chối, im lặng, và nguyên nhân do kế toán sửa.
- [`tests/backend/api/`](../../tests/backend/api/): `test_case_flow.py`, `test_case_monitor.py`, `test_handoff_audit_matrix.py`, `test_receipt_recovery.py`, `test_daily_work.py`, `test_owner_results.py`.
- [`test_demo_workflow.py`](../../tests/backend/e2e/test_demo_workflow.py): bốn hồ sơ demo từ đầu đến cuối.

## Giới hạn

- Chưa có biên bản chuyển kỳ gộp nhiều hồ sơ (AC-K2.2). Hiện xuất từng hồ sơ và giao việc theo người.
- Bàn giao luôn là mô phỏng. Người có quyền thực hiện ngoài Finora.

## Lịch sử thay đổi

- 22/12/2026: thêm bước quay lại điều tra khi đối tác từ chối và lịch nhắc sau 5 ngày làm việc. Xếp hàng đợi theo hạn thật.
- 22/12/2026: viết lại theo mã đang chạy, thêm `awaiting_confirmation` và kiểm tra định kỳ.
