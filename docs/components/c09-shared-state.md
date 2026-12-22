# C09 · Shared State

## 1. Mục đích

Trả lời câu hỏi: "Con số và chữ ký này lấy từ bản nào, ai ghi, ghi lúc nào?". C09 lưu mọi kết quả theo phiên bản trong SQLite nhúng ngay trong tiến trình backend. Không có máy chủ cơ sở dữ liệu riêng.

Mã nguồn: [`src/database/store.py`](../../src/database/store.py) và [`shared_state/zones.py`](../../src/backend/shared_state/zones.py). Tệp dữ liệu mặc định là `var/finora.sqlite`.

## 2. Quyết định gì, không quyết định gì

| Quyết định | Không quyết định |
|---|---|
| Ai được ghi vùng nào | Nội dung nghiệp vụ của bản ghi |
| Bản nào đang dùng, bản nào đã cũ | Ai có quyền làm việc gì (C11) |
| Ghi trọn hay không ghi gì | Khi nào tính lại (C10) |

## 3. Đầu vào, đầu ra và quyền ghi

### 3.1 Giao diện

- `ZoneStore`: `put`, `get`, `get_entry`, `list`, `history`, `emit`, `outbox`, `audit`, `audit_trail`, `transaction`, `require_active_release`.
- `Store` trong `store.py` có thêm `publish`, `store_access`, tài khoản và liên hệ cửa hàng.
- `InMemoryZoneStore` thay thế trong kiểm thử.

### 3.2 Bảng chính

`source_snapshots`, `intake_receipts`, `evidence_refs`, `financial_releases`, `active_release`, `ui_views`, `artifacts`, `active_pointers`, `outbox`, `audit_log`, `accounts`, `account_merchants`, `store_access_versions`, `merchant_contacts`.

### 3.3 Ownership: mỗi vùng một nơi ghi

| Vùng | Nội dung | Package | Component ghi |
|---|---|---|---|
| Z1 | Snapshot nguồn, biên nhận nhập | `data_integration` | C01 |
| Z2 | Bản chính sách ghim theo bản chốt | `policy_catalog` | C12 |
| Z3 | Bản chốt tài chính | `financial_intelligence` | C02 |
| Z4a | Báo cáo điều tra | `investigation` | C03 |
| Z4b | Đánh giá của kế toán | `investigation` | C04 |
| Z5 | Đề xuất xử lý | `recovery` | C05 |
| Z6 | Trạng thái hồ sơ, biên nhận bàn giao, phân công | `resolution` | C06 |
| Z7a | Khuyến nghị kênh, câu trả lời của chủ | `channel_review` | C07 |
| Z7b | Kết quả đo sau thay đổi | `channel_review` | C07 |
| Z7c | Lựa chọn của chủ, lần thử, việc được giao | `orchestrator` | C10 |
| Z8 | Mục tiêu và giới hạn do chủ nhập | `orchestrator` | C13 |
| Z9 | Chữ ký, sự đồng ý, phụ lục và nguồn chính sách | `governance` | C11 |
| Z10 | Biên nhận sự kiện, dấu mốc xử lý | `orchestrator` | C10 |
| Z11 | Kinh nghiệm, hồ sơ doanh nghiệp, tùy chọn hiển thị | `knowledge` | C14 |

Z8 thuộc C13 về nội dung, C10 ghi thay. Vùng nội bộ `AI` là bộ nhớ đệm của `agents`, không phải dữ liệu nghiệp vụ. Bảng này được [`test_boundaries.py`](../../tests/backend/architecture/test_boundaries.py) đối chiếu với code.

### 3.4 Quy tắc lưu

Yêu cầu [BR-08](../brd/brd.md#br-08), [US-H5](../brd/brd.md#us-h5), quy tắc R09.

1. **Một nơi ghi cho mỗi vùng.** `validate_artifact_write` từ chối package khác.
2. **Tách theo cửa hàng.** Mọi lệnh đọc và ghi đều có `merchant_id`. Nội dung chứa mã cửa hàng khác bị từ chối (AC-H5.1).
3. **Không ghi đè.** Mỗi lần ghi thêm một phiên bản. Con trỏ chỉ tới bản đang dùng.
4. **Kiểm phiên bản khi ghi.** Người gọi gửi `expected_version`. Bản đã đổi thì nhận `VersionConflict`.
5. **Gắn với bản chốt.** Z4a, Z5, Z7a, Z7b tự gắn bản chốt đang dùng. Bản chốt đã đổi thì không ghi được kết quả cũ.
6. **Ghi trọn gói.** Snapshot, bản chốt, dữ liệu màn hình, biên nhận, nhật ký và sự kiện vào cùng một giao dịch. Chữ ký và trạng thái hồ sơ cũng vậy.
7. **Khóa theo cửa hàng.** `merchant_lock` được lấy trước giao dịch để hai người không ghi xen nhau.
8. **Nhật ký chỉ thêm.** Có người, hành động, đối tượng và thời điểm. Thông tin cá nhân đã được che.

## 4. Lỗi và dự phòng

- `VersionConflict` trả HTTP 409 `stale_version`. Người dùng tải lại, không mất bản đã lưu.
- `DatabaseUnavailable` trả HTTP 503. Không dùng dữ liệu tạm để thay.
- Lỗi giữa giao dịch: hoàn tác toàn bộ, kể cả giao dịch lồng nhau.
- SQLite chạy chế độ WAL và một kết nối ghi. Tiến trình khởi động lại đọc tiếp từ tệp.

## 5. Kiểm thử

- [`tests/database/`](../../tests/database/): `test_store.py`, `test_artifacts.py`, `test_membership_transactions.py`.
- [`test_zones.py`](../../tests/backend/shared_state/test_zones.py): quyền ghi, phiên bản, giao dịch lồng nhau.
- [`test_store_access.py`](../../tests/backend/api/test_store_access.py): cấp và rút quyền kế toán theo cửa hàng.

## 6. Giới hạn

- Thiết kế cho một tiến trình backend. Chạy nhiều máy cần cơ sở dữ liệu khác và khóa phân tán.
- Tệp SQLite chưa được mã hóa. Tách cửa hàng thực hiện ở tầng ứng dụng, chưa ở tầng cơ sở dữ liệu.
- Chưa có chính sách tự xóa bản cũ. Sao lưu mã hóa chạy bằng tay qua [`backup_store.py`](../../scripts/backup_store.py), chưa có lịch tự động.

## 7. Lịch sử thay đổi

- 22/12/2026: viết lại theo SQLite nhúng, cập nhật bảng quyền ghi.
- 22/12/2026: thêm bảng `audit_chain`. Mỗi dòng nhật ký được niêm bằng SHA-256 trong cùng giao dịch, cơ sở dữ liệu từ chối sửa và xóa, `verify_audit()` kiểm cả chuỗi. Kho cũ được niêm một lần khi mở. Hợp đồng `append_audit` và `list_audit` không đổi nên nơi gọi không phải sửa.
