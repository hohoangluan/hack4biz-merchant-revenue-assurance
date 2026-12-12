# Kiểm chứng kiến trúc L3 — C01 + C02

**Kết luận:** L2 hỗ trợ lõi đối soát của Topic 2: intake có lineage, forecast theo hợp đồng, nhận diện chênh lệch tới cấp cấu phần và sinh nghĩa vụ đề xuất. Core đã tái lập trên BTC; chưa phải MVP end-to-end được mô tả trong Case §6.1–6.4. Không có ground truth phân loại cho tất cả 2.400 đơn trong bộ kiểm thử này.

## 1. Kết quả chạy thực

Từ repo root, với `out` là thư mục tạm (Git Bash):

```bash
PYTHONPATH=src python -B -m backend.cli run --data 'H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance' --out "$out"
python -m pytest -q
node tests/frontend/run.mjs
```

Mốc giá trị **02/12/2026 23:59:59 +07**, engine `c02-core-0.1.1`. Lần chạy CLI ~4,67 giây trên checkout Windows: **40 release, 2.400 order states, 0 lỗi intake blocking, 0 integrity violation, 0 residual**. Acceptance ingest kiểm **18/18 CSV, 36.705 record**. 36 merchant có coverage kiểm quỹ complete, 4 không áp dụng; COD 22 có vận đơn, 1 attested empty và 17 không áp dụng. Có **4 task**, tất cả `rail_unverified`, không có ambiguity. Backend **100 pass**, frontend **5 pass**, practice **50/50**, worked examples **21/21**.

| Chỉ số theo `summary.json` | Kết quả |
|---|---:|
| Dòng bank, đã phân loại | 2.019 |
| Payout / transfer / provider debit | 1.695 / 25 / 15 |
| Lãi / phí tài khoản / góp vốn | 160 / 120 / 4 |
| Shortfall / excess (VND, mỗi chiều riêng) | 55.150.719 / 17.436.254 |
| Open exposure có dấu (VND) | 37.714.465 |
| Transit (VND, không tính vào exposure) | 125.672.038 |
| Gross khách cần hoàn (VND, không phải merchant excess) | 17.890.000 |
| Đơn exposure unknown | 0 |

Primary `NONE` 1.813, `IN_TRANSIT` 219, unpaid kỹ thuật 1; 367 finding ngoại lệ trong run này. `MCH-018` / `MCH-011` mỗi merchant 59 đơn, 14 / 13 finding (gồm cả không-exception), không task. `ORD-00047` COD quá hạn **+418.460đ**; `ORD-00373` thu trùng **−922.807đ** và đề xuất hoàn khách **931.000đ**; `ORD-02186` exposure **0đ**, transit **120.990đ**, hết grace 03/12, recheck **04/12/2026**. Những tổng và phân bố này là kết quả engine, không phải số tiền đã thu hồi hoặc đã được duyệt.

## 2. Điều gì đã được chứng minh

- **Analyze / Forecast:** phân biệt nguồn bán với lãi/phí/góp vốn, nhóm chỉ số theo provider/method, tính net/ngày Appendix A và chọn rail theo bằng chứng phí. Các chỉ số chỉ mô tả batch sandbox; không suy ra hiệu quả dịch vụ hay biểu phí VPBank.
- **Evaluate:** các case tiền, sổ và transit tách rõ; đủ bằng chứng mới kết luận từ vắng mặt. 21 fixture riêng dùng đáp án literal, không tự chấm. Bỏ nguồn có thể làm exposure `null`; đổi dòng, ID hoặc nội dung mô tả không mang ref không đổi kết luận tương ứng.
- **Recommend:** obligation/owner/evidence đủ làm đầu vào case, chưa có action plan/channel ranking, approval/maker-checker, consent hoặc thi hành. Tiền khách chỉ đề xuất hoàn; không có thao tác với hệ thống thật.

## 3. Đề xuất làm rõ L2 (không sửa L2 trong phase này)

| Tham chiếu | Cần chốt ở vòng tiếp theo |
|---|---|
| C01 §4 S04, §5.3, §12 O1/O2 | Đưa attestation per-source và matrix của consumer thành contract; phân biệt expected, attested empty, not applicable, usable-positive và đủ lịch sử. BTC dùng declared window tĩnh; cần cut/temporal fixtures thực. |
| C01 §4 S05–S06, §7, §12 O3/O6; C02 §6.3, §7 | Chuẩn hóa receipt vs artifact vs semantic/provenance revision; replay cùng mode, dedupe outbox, evidence binding và continuation qua C09/C10/C11. CLI chưa đi qua publication/approval contract production. |
| C02 §4 S01/S03, §8, §12 O4/O8/O11 | Bảo toàn allocation theo lớp chưa phát hiện `Σ lines ≠ header.net ≠ bank`; cần reconcile từng batch, xử lý txn/E2E trùng, scope join đầy đủ, fixture bank sai số và GL thiếu lịch sử. Kiểm gate trên dữ liệu có lỗi, không suy từ 0 violation BTC. |
| C02 §4 S02/S04, §5.2, §12 O1/O3/O5/O6 | Chốt net/payout công bố vs net đối chiếu. SAMPLE-09 (credit đã khớp) và SAMPLE-18 (OMS báo thu sai) dùng giá trị giả định đủ điều kiện; public net/ngày vẫn null. Chốt exposure mapping, gross/net partial, phí tranh chấp và primary đa nguyên nhân. |
| C02 §4 S05–S07, §12 O7/O9/O10 | Chốt value match rate, cohort, min sample, KPI tới C07/C08; đưa answers/disposition/verified outcome vào flow, không coi ticket đóng là tiền về. |

## 4. Rủi ro và câu hỏi mở

- **Allocation:** `ORDER_MAPPING_ERROR` giữ exposure 0 và impact ±amount. 8 payment conflict phát 16 finding ở hai đầu; chưa coi đầu OMS là shortfall mới. Cần chính sách khi vừa misallocation vừa thực thiếu tiền.
- **Chargeback:** toàn bộ debit là một shortfall realized; chưa tách principal/phí dispute hay deadline. Refund chưa đủ và nhiều nguyên nhân cùng đơn cần oracle riêng. Priority cấu hình hiện đặt tiền khách trước; chưa có tie-break business đã duyệt cho toàn bộ tổ hợp.
- **25 hay 15:** CLI ra 25 cho mỗi `COD_NOT_REMITTED`, `SETTLEMENT_LATE`, `COMMISSION_NOT_ACCRUED`, `TRANSFER_UNMATCHED`; các mã như `CHARGEBACK`, `DUPLICATE_CAPTURE`, `FEE_OVERCHARGE` ra 15. Không áp quota 15 theo nhóm. 25 link CK có kiểm one-to-one; xác nhận với BTC population và định nghĩa từng mã thay vì xem count của engine là đáp án.
- **Thời gian/nguồn:** code không dựng as-of historical view từ event times, dùng export window và snapshot đã cut; chưa lọc mọi record tương lai hoặc chuẩn hóa offset ngoài +07. Một số phép tính mặc định ô số thiếu về 0 khi so cấu phần sổ; cần kiểm riêng null từng field. Cash shortage dùng variance export chứ chưa tái tổng hợp drawer từ toàn bộ capture.
- **Triển khai VPBank:** cần thử fixture xung đột/đa nguyên nhân và data temporal trước khi mở rộng; approval/consent, retention, mask theo sink, kiểm quyền tenant và latency ngoài sandbox vẫn chưa được chứng minh. `is_sales` với transfer chưa đối ứng không phải xác nhận doanh thu.

Chi tiết: [C01 L3](c01-data-integration/l3-design.md), [C02 L3](c02-financial-intelligence/l3-core-design.md), [validation plan](c02-financial-intelligence/validation-plan.md).
