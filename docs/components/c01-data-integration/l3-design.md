# C01 — Thiết kế triển khai L3

**Phạm vi:** BTC CSV package và batch incremental theo merchant. Tài liệu mô tả code hiện có, không thay hợp đồng [L2](../c01-data-integration.md).

## 1. Module map

| Module (`src/backend/`) | Trách nhiệm |
|---|---|
| `data_integration/profiles.py`, `models.py` | Profile BTC: file, field/type, khóa, cha, field thời gian, quy tắc trim/token, role và mode; kiểu dữ liệu bàn giao. |
| `intake.py`, `normalization.py` | Pin bytes, đọc CSV/manifest, chuyển kiểu, phân scope, quarantine và thống kê record. |
| `source_registry.py`, `coverage.py` | Tính nguồn được kỳ vọng và trạng thái usable theo merchant × collection. |
| `snapshot.py`, `service.py` | `ingest_package` trả intake, normalized batch, registry, snapshot và issues; `apply_batch` tạo candidate mới; `seal` tính digest. |
| `evidence.py`, `shared_state/` | Chuẩn bị chứng từ gắn binding; store in-memory/SQLite cho snapshot, in-memory cho evidence. Publish intent sau commit, không gọi C02 trực tiếp. |

## 2. Mô hình dữ liệu và intake

- `Record`: collection, key, merchant, fields đã chuẩn hóa, `SourceRef`, transforms, tokens, revision. `SourceRef` ghim system, collection, key, merchant, SHA-256 artifact, mapping version và `row:n` (số **record** sau header, không phải số dòng vật lý).
- `CollectionCoverage`: expected/basis, attestation, declared/usable window, observed min/max, status/reasons và số record. `rows_seen = rows_accepted + rows_duplicate + rows_quarantined + rows_out_of_scope`. Observed min/max không chứng minh export đầy đủ.
- `IntakeIssue`: code, severity `blocking|limiting|warning`, retryability `transient|fix_source|user_action|none`, collection, merchant, locator, detail, remediation. Không đưa giá trị PII thô vào issue; snapshot chỉ giữ issue của merchant hoặc issue chung đã bỏ locator.
- `SourceArtifact` pin SHA-256 bytes và metadata receipt; `NormalizedDataSnapshot` tách `collections`, `reference_inputs`, `coverage`, lineage/artifacts, evidence refs, cut-off và timezone. Hợp đồng lọc theo merchant; tham chiếu chung có scope `None`. C12 stand-in resolve các tham chiếu này thành policy, không phải C01.

Intake đọc các file khai báo trong profile bằng `utf-8-sig` và strict CSV (nhận file có/không BOM, hỗ trợ record quoted nhiều dòng). BOM kép, encoding, header thiếu cột bắt buộc hoặc trùng, cú pháp CSV hỏng chặn collection; cột lạ cảnh báo. Nếu đọc được manifest, kiểm khai báo, MD5 **bytes** và count **record parsed** riêng từng file. File không qua kiểm không trở thành bằng chứng usable. Thiếu manifest không biến dữ liệu dương thành vắng mặt; profile BTC đặt cửa sổ 01/09–02/12/2026, không suy từ `received_at`. Không đọc SQLite đi kèm gói BTC.

Chuẩn hóa `""` thành `None`, không thành 0; khóa text giữ số 0 đầu. VND là số nguyên có dấu, BPS không âm, giờ cutoff 0–24; timestamp ISO phải có offset, không tự gán timezone. Chỉ trim field profile cho phép (ví dụ `channel_order_ref`), lưu `__raw` và `TRIM:<field>` khi đổi. Field được bật tokens tách dãy ASCII chữ+số, khử lặp; token không tự tạo match. Khóa identity theo collection × merchant × key; payload tương đương giữ một, payload xung đột quarantine toàn nhóm. `order_lines` kế thừa scope từ đúng một owner của order cha; orphan/đa owner quarantine, lỗi chưa định scope làm giảm coverage liên quan. Merchant chưa onboard không đi vào snapshot.

## 3. Registry và coverage

Registry lấy merchant onboarded và nguồn core mặc định; CASH contract hoặc CASH capture `success`/`partial` đòi `cash_drawer_daily`, COD contract hoặc COD payment đòi `cod_shipments`; `ops_tickets` là tùy chọn. Với nguồn có điều kiện không cần dùng, `not_applicable` khác `missing`. `complete` cần attestation profile + manifest kiểm riêng collection, không có quarantine, usable window phủ requested window; file header-only đã xác thực có thể là `ATTESTED_EMPTY`. `partial` khi quarantine hoặc cửa sổ thiếu; `missing` khi nguồn expected không đến/bị chặn; `unknown` khi chưa chứng minh completeness. `export_windows` có thể thu hẹp phạm vi. C02 định nghĩa capability và tự quyết dùng bằng chứng dương hay kết luận từ vắng mặt.

## 4. Incremental, identity và CAS

| Mode | Điều kiện và hiệu ứng |
|---|---|
| `FULL_REPLACE` | Cần cửa sổ attest hợp lệ và time field; chỉ thay bên trong window. Batch mâu thuẫn, record ngoài window hoặc đè khóa đang giữ ngoài window bị từ chối. |
| `APPEND` | Thêm key mới; payload giống là duplicate, đổi payload là conflict. |
| `UPSERT` | Thêm key mới; đổi payload chỉ khi version field ở hai bản đều có và bản đến mới hơn nghiêm ngặt. |
| `CORRECTION` | Key phải tồn tại; payload đổi tăng record revision. |
| `EVIDENCE_ONLY` | Không qua `merge_records`; gắn ref độc lập, không thay collection giao dịch. |

`apply_batch` kiểm tenant/lineage, không sửa base, không mở rộng coverage cũ chỉ vì append/upsert/correction, giữ trạng thái partial. Chỉ `FULL_REPLACE` suy xóa do vắng mặt trong chính phạm vi attest.

Ba danh tính cần phân biệt: **bytes** (`artifact_sha256`), **lần nhận** (`receipt_id`), **nghĩa** (`semantic_digest`). `semantic_digest` băm payload sắp theo key, policy inputs thô, coverage/cửa sổ, profile/merchant/cut và evidence IDs; bỏ receipt, record revision và `__raw` do trim. `snapshot_digest` bổ sung tên/hash artifact và locator lineage để pin revision audit. Store CAS so `base_version` với head cùng merchant, trừ re-submit đúng digest (no-op, vẫn ghi receipt); khác digest cùng nghĩa tạo revision nhưng không phát `DataSnapshotReady`. Khi nghĩa đổi, commit mới và intent outbox, kèm cờ partial nếu coverage expected chưa complete. SQLite làm trong transaction; in-memory là stand-in. CLI batch hiện đọc candidate trực tiếp, không ghi store.

## 5. Evidence-only và review 3.1–3.7

`BindingVerifier` xác minh token opaque theo thời điểm caller cấp. `prepare_evidence` kiểm scope, target/binding/purpose, expiry, tên file và extension CSV/PDF/PNG/JPEG, file không rỗng và tối đa 10 MiB (không kiểm nội dung/magic bytes). Identity chứng từ theo bytes × merchant × binding: cùng file hai binding là hai ref. Store idempotent theo ref; chỉ `outcome` có intent `OutcomeEvidenceReceived`, đưa vào outbox sau commit. `verification_answer` trả exact ref để bên gọi tiếp tục; không đọc case state và không phát snapshot giao dịch giả. Chưa có upload service, retention hay C11 gate production.

| Điểm | Quyết định và kiểm chứng |
|---|---|
| 3.1 Input Matrix | Coverage ở C01; capability và chặn kết luận vắng mặt ở C02. `test_degradation.py`. |
| 3.2 Registry | Expected/attested empty/not applicable có basis. `test_intake.py`, `test_btc_ingest.py`. |
| 3.3 Merge | Năm mode, có test giữ phần ngoài export window và chống vượt scope. `test_snapshots.py`. |
| 3.4 Coupling | Opaque binding, evidence store và intent độc lập. `test_evidence.py`. |
| 3.5 Identity | Receipt dedupe, provenance revision, semantic change; CAS + outbox cả memory/SQLite. `test_snapshots.py`. |
| 3.6 Issues | Lỗi có mã, mức, cách khắc phục và retryability; C10/C13 chưa được nối. `test_intake.py`. |
| 3.7 Run mode | C01 giữ revision để pin; CURRENT/REPLAY/RESTATEMENT do C02 xử lý. `test_run_modes.py`. |

`tests/backend/unit/test_common.py` kiểm parse/lịch/tiền; `tests/backend/acceptance/test_btc_ingest.py` kiểm 18/18 manifest, 36.705 record, 40 snapshot, 2.400 đơn, CASH/COD theo scope. Xem [lệnh và oracle](../c02-financial-intelligence/validation-plan.md).
