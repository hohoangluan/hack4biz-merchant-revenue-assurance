# C10 · Workflow Orchestrator

## Mục đích

Trả lời câu hỏi: "Khi có dữ liệu mới hoặc có người bấm nút, việc nào chạy tiếp và có bị chạy hai lần không?". C10 gọi các component theo đúng thứ tự, chuyển sự kiện và chạy tiếp phần dở dang. C10 không chứa quy tắc tính tiền.

Mã nguồn: [`src/backend/orchestrator/`](../../src/backend/orchestrator/), sổ sự kiện ở [`events.py`](../../src/backend/orchestrator/events.py), chạy nền ở [`api/background.py`](../../src/backend/api/background.py).

## Quyết định gì, không quyết định gì

| Quyết định | Không quyết định |
|---|---|
| Thứ tự gọi, khi nào thử lại | Số tiền, nguyên nhân, hành động |
| Sự kiện đã xử lý hay chưa | Quyền của người dùng (C11) |
| Ghi lựa chọn và giới hạn của chủ | Khuyến nghị kênh (C07) |

## Đầu vào và đầu ra

**Luồng chính**

1. Nhập dữ liệu (C01) → tính bản chốt (C02) → ghi một giao dịch (C09).
2. `publish`: dựng kinh nghiệm (C14), đánh giá kết quả và đồng bộ hồ sơ (C06).
3. Với hồ sơ demo và hồ sơ đầu hàng đợi: điều tra (C03) rồi soạn phương án (C05).
4. Tính khuyến nghị kênh (C07).
5. Người dùng xác nhận, ký, bàn giao mô phỏng. Chứng từ mới đưa hồ sơ về bước 1.

Hàm chính của `Orchestrator`: `publish`, `investigate`, `propose`, `revise`, `dispose`, `decide_step_two`, `change_context`, `select_strategy`, `change_consent`, `settle`, `drain`.

**Sự kiện đi qua outbox**

| Sự kiện | Nơi phát | Việc xử lý |
|---|---|---|
| `ResolutionPlanProposed` | C05 | Gắn phương án vào hồ sơ |
| `ApprovalRecorded` | C11 | Cập nhật trạng thái theo chữ ký |
| `InvestigationCompleted` | C03 | Đưa giả thuyết vào danh sách chờ duyệt của C14 |
| `HumanDispositionRecorded` | C04 | Ghi phản hồi về kinh nghiệm đã dùng |
| `CaseOutcomeRecorded` | C06 | Lưu kết quả đã có chứng từ vào C14 |
| `GoalsOrConstraintsChanged` | C10 | Lưu giới hạn của chủ, tính lại C07 |
| `StrategySelected` | C10 | Lưu lựa chọn kênh |
| `ConsentGranted`, `ConsentRevoked` | C11 | Cập nhật trạng thái đồng ý |

Các sự kiện còn lại trong `EVENTS` là lệnh gọi trực tiếp hoặc dữ liệu đọc kèm bản chốt. Hai tên `EvidenceProposed` và `HumanDecisionRecorded` được ghi rõ là `not_implemented`.

## Quy tắc

Yêu cầu [BR-06](../brd/brd.md#br-06), [BR-11](../brd/brd.md#br-11).

1. **Mỗi sự kiện xử lý một lần.** Biên nhận `event_receipt` ở Z10 chặn chạy lại.
2. **Đúng thứ tự trong một cửa hàng.** `drain` xử lý từ cũ đến mới dưới khóa cửa hàng.
3. **Kiểm bản chốt trước khi ghi.** Kết quả tính trên bản cũ bị bỏ.
4. **Không giữ khóa khi chờ mô hình.** Màn hình vẫn đọc được trong lúc AI chạy.
5. **Không soạn trùng.** `Progress` từ chối yêu cầu thứ hai trên cùng hồ sơ và cho màn hình biết đang chờ bao lâu.
6. **Chạy lại không đổi kết quả.** `settle` trên cùng dữ liệu không ghi thêm gì.

**Hai việc chạy nền**

| Việc | Biến môi trường | Mặc định |
|---|---|---|
| Kiểm hồ sơ đến hẹn, đóng hoặc mở lại ([C06](c06-resolution-lifecycle.md)) | `FINORA_MONITOR_SECONDS` | 300 giây, 0 là tắt |
| Đọc lại trang chính sách công khai đã đăng ký ([C12](c12-policy-engine.md)) | `FINORA_POLICY_REFRESH_HOURS` | Tắt |

Cả hai không gọi Agent, không ký, không bàn giao.

## Lỗi và dự phòng

- AI lỗi: ghi cửa hàng ở trạng thái suy giảm, dùng bản quy tắc. Bản chốt không bị ảnh hưởng.
- C14 lỗi: các bước khác vẫn chạy, sự kiện giữ lại để thử lần sau.
- Sự kiện bắt buộc lỗi: dừng tại đó, không bỏ qua. Kiểm tra nền thử lại và báo lỗi nếu vẫn hỏng.
- Tiến trình dừng giữa chừng: lần sau chạy tiếp các sự kiện chưa có biên nhận.

## Kiểm thử

- [`test_boundaries.py`](../../tests/backend/architecture/test_boundaries.py): sự kiện đăng ký khớp nơi phát và nơi xử lý.
- [`test_case_monitor.py`](../../tests/backend/api/test_case_monitor.py): chạy tiếp sau gián đoạn, giãn lượt khi lỗi.
- [`test_case_flow.py`](../../tests/backend/api/test_case_flow.py), [`test_demo_workflow.py`](../../tests/backend/e2e/test_demo_workflow.py): luồng đầy đủ.
- [`test_policy_monitor.py`](../../tests/backend/api/test_policy_monitor.py): việc đọc lại nguồn chính sách.

## Giới hạn

- Chạy trong một tiến trình, không có hàng đợi tin nhắn riêng.
- Chỉ hồ sơ demo và hồ sơ đầu hàng đợi được soạn sẵn. Hồ sơ khác chạy AI khi người dùng mở và yêu cầu.
- `replay_outcome` phát lại chứng từ giả lập cho bản demo. Kết quả gắn nhãn mô phỏng, số thu hồi bằng 0 và không tạo kinh nghiệm.

## Lịch sử thay đổi

- 22/12/2026: viết lại theo mã đang chạy, thêm hai việc chạy nền.
