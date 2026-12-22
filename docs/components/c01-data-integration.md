# C01 · Data Integration

## Mục đích

Trả lời câu hỏi của kế toán: "Dữ liệu nào đã vào, đến ngày nào, còn thiếu gì?". C01 nhận tệp của cửa hàng, gắn nguồn cho từng dòng và ghi mức bao phủ của từng nguồn. Các bước sau chỉ kết luận trong phạm vi bao phủ đó.

Mã nguồn: [`src/backend/data_integration/`](../../src/backend/data_integration/) và phần nhập tệp trong [`api/source_import.py`](../../src/backend/api/source_import.py).

## Quyết định gì, không quyết định gì

| Quyết định | Không quyết định |
|---|---|
| Dòng nào hợp lệ, dòng nào bị trả lại và vì sao | Đơn có thiếu tiền hay không (C02) |
| Mỗi nguồn đủ kỳ, thiếu một phần, thiếu hẳn hay chưa rõ | Điều khoản nào áp dụng (C12) |
| Bản dữ liệu mới có khác bản cũ không | Sửa số tiền trong tệp gốc |

## Đầu vào và đầu ra

- **Gói BTC:** `ingest_package(root, receipt_id, received_at, ...)` đọc CSV, kiểm mã MD5 và số dòng theo manifest, trả `PackageResult` gồm một `NormalizedDataSnapshot` cho mỗi merchant.
- **Tệp của cửa hàng:** Excel hoặc CSV, tối đa 2 MB mỗi tệp, 1 đến 12 tệp mỗi lần. Có 8 loại nguồn: `bank_statement`, `sales_orders`, `payments`, `cod_shipments`, `settlements`, `settlement_lines`, `ar_subledger`, `cash_drawer_daily`. Người dùng xem trước rồi mới áp dụng.
- **Kết quả hoàn tiền:** CSV 7 cột, tối đa 48 KB, ba trạng thái `Đã hoàn`, `Đang chờ`, `Thất bại`.
- **Chứng từ kết quả:** `prepare_evidence` nhận csv, pdf, png, jpg, tối đa 10 MB và gắn với đúng hồ sơ.
- **Đầu ra:** snapshot có `snapshot_digest`, các `Record` kèm `SourceRef` (tệp, dòng, mã băm), `CollectionCoverage` và danh sách `IntakeIssue`. Snapshot nằm ở vùng Z1 của [C09](c09-shared-state.md).

## Quy tắc

Yêu cầu [BR-02](../brd/brd.md#br-02), quy tắc R01.

1. **Ngày chốt.** Dữ liệu demo chốt lúc 23:59:59 ngày 02/12/2026, giờ Việt Nam. `slice_snapshot` cắt mọi dòng xảy ra sau mốc cần xem.
2. **Năm mức bao phủ.** `complete`, `partial`, `missing`, `unknown`, `not_applicable`. Tệp trống có xác nhận khác với tệp chưa nhận. Chỉ mức `complete` cho phép kết luận "không có dòng nào".
3. **Nguồn bắt buộc theo cách bán.** `cash_drawer_daily` chỉ cần khi có tiền mặt. `cod_shipments` chỉ cần khi có COD. Phiếu hỗ trợ là tùy chọn.
4. **Phát lại.** Cùng mã và cùng nội dung chỉ tính một lần (AC-M2.3). Cùng mã nhưng khác nội dung bị giữ lại, trừ khi người dùng chọn "đính chính".
5. **Đúng cửa hàng.** Tệp chứa mã merchant khác bị từ chối toàn bộ (AC-H5.1).
6. **Tên cột.** Code tự nhận tên cột quen thuộc. AI có thể gợi ý cột còn lại. Gợi ý qua kiểm tra đầu ra và người dùng phải chọn trước khi áp dụng.
7. **Năm chế độ ghi.** `full_replace`, `append`, `upsert`, `correction`, `evidence_only`. Bản cũ luôn được giữ.

## Lỗi và dự phòng

- Sai mã băm, sai số dòng, thiếu cột hoặc sai bảng mã dừng bộ nguồn đó với mã lỗi như `INTEGRITY_DIGEST_MISMATCH`, `SCHEMA_MISSING_COLUMN`. Không đoán giá trị.
- `IntakeIssue` có ba mức: chặn, giới hạn kết luận, cảnh báo. Mỗi lỗi ghi có nên thử lại không.
- Bản xem trước có chữ ký. Dữ liệu đổi giữa lúc xem và lúc áp dụng thì phải xem lại.
- AI không gợi ý được cột thì người dùng tự chọn. Việc nhập không phụ thuộc AI.

## Kiểm thử

- [`tests/backend/data_integration/`](../../tests/backend/data_integration/): `test_intake.py`, `test_snapshots.py`, `test_evidence.py`.
- [`test_btc_ingest.py`](../../tests/backend/acceptance/test_btc_ingest.py): toàn bộ gói BTC.
- [`tests/backend/api/`](../../tests/backend/api/): `test_source_import.py`, `test_auto_source_import.py`, `test_source_files.py`, `test_reviewed_headers.py`, `test_import_examples.py`, `test_refund_receipts.py`, `test_payment_notifications.py`.

## Giới hạn

- Chưa có kết nối trực tiếp tới ngân hàng, cổng thanh toán, hãng vận chuyển hay sàn. Dữ liệu vào bằng tệp.
- Mức bao phủ của tệp cửa hàng dựa vào xác nhận "đủ kỳ" của người dùng.
- Tệp mẫu để thử nằm ở [`docs/examples/`](../examples/).

## Lịch sử thay đổi

- 22/12/2026: viết lại theo mã đang chạy, gộp tài liệu L3.
