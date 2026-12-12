# C01/C02 — Kế hoạch và kết quả kiểm thử

**Baseline:** 12/12/2026, `c02-core-0.1.1`. Chạy ở repo root. Oracle là Case Appendix A, các tài liệu CSV BTC, đáp án BTC, phép tính bằng tay hoặc invariant độc lập; không lấy output engine để tạo đáp án known-answer.

## 1. Ma trận kiểm thử

Các đường dẫn trong cột lệnh là đối số thêm vào `python -m pytest -q`, trừ lệnh Node.

| Tầng | Oracle | Lệnh / target | Kết quả |
|---|---|---|---|
| Smoke | Import package `backend`, intake và commit/retry in-memory/SQLite | `tests/backend/test_smoke.py` | Pass |
| Unit | Số VND half-up, lịch nghỉ/cuối tuần/cutoff; parse null/0/âm/leading zero/offset và lỗi kiểu | `tests/backend/unit/` | Pass |
| C01 intake/coverage | CSV nhỏ có bytes/count biết trước: BOM, multiline, lỗi digest/rows/header, trim, parent/tenant, conflict, attested empty và gap | `tests/backend/data_integration/test_intake.py` | Pass |
| C01 merge/CAS | Bản ghi trước/sau theo năm mode, window, revision, receipt và outbox memory/SQLite | `tests/backend/data_integration/test_snapshots.py` | Pass |
| Evidence binding | Binding giả, scope/expiry/file/size và idempotency; cùng bytes khác binding | `tests/backend/data_integration/test_evidence.py` | Pass |
| C01 BTC acceptance | Manifest + CSV gốc, conservation count, merchant/payment/contracts và row scope | `tests/backend/acceptance/` | 18/18 file, 36.705 record, 40 snapshot, 2.400 đơn |
| C02 forecast | `practice_set/practice_t2_payouts.csv`: tiền/ngày, cả ô trống; lý do và giả định rail | `tests/backend/financial_intelligence/test_forecast_practice.py` | 50/50 |
| C02 worked examples | `samples/worked_examples.md`: 21 package tổng hợp riêng; bốn giá trị literal: mã, exposure, net, attributed receipt | `tests/backend/financial_intelligence/worked_examples/` | 21/21 |
| Case §7 demo | Tính tay theo Appendix A: COD quá hạn, thu trùng, COD trong hạn | `tests/backend/financial_intelligence/test_demo_situations.py` | 3/3 |
| Dataset invariants | Populations có thể kiểm từ cấu trúc, conservation, một state/đơn, một nhãn/dòng, scope, exposure, obligations, residual, PII và regex chống dataset ID | `tests/backend/financial_intelligence/test_full_dataset_invariants.py` | 2.400 order state, 2.019 bank line, 0 violation / residual / ambiguity |
| Degradation | Bỏ bank, lines, manifest hoặc refunds: không kết luận thiếu tiền/hoàn dựa vào phần vắng mặt không chứng minh được | `tests/backend/financial_intelligence/test_degradation.py` | Pass |
| Metamorphic | Đảo dòng giữ semantic digest/kết luận (provenance có thể đổi); đổi mô tả không mang ref cần join; đổi ID song ánh | `tests/backend/financial_intelligence/test_metamorphic.py` | Pass |
| Run modes | Determinism, tách receipt, replay/restatement không lifecycle event; CURRENT so baseline | `tests/backend/financial_intelligence/test_run_modes.py` | Pass |
| Regression UI | Data contract và preview hai merchant, format, tính kịch bản thuần | `node tests/frontend/run.mjs` | 5 pass, 0 fail |

Bộ backend `python -m pytest -q`: **100 pass**. BTC tests tìm package tương đối từ file test; nếu không có package thì skip, không tải dữ liệu. Không có đáp án bí mật cho 2.400 đơn: invariant và population checks không thay thế ground truth đầy đủ.

## 2. Oracle worked examples

`builder.py` đọc header và policy inputs từ BTC read-only, ghi 18 CSV khai báo (UTF-8 BOM cho fixture viết mới; collection rỗng chỉ có header), tính manifest MD5/record count và dùng khóa tổng hợp. Khoản tiền contractual/actual trong test được chép riêng từ lời giải, không tính qua engine hay lấy từ builder. Ngày giao dịch tách rõ còn hạn/quá hạn tại cut-off. Net ở SAMPLE-09/11/14/18 được kiểm ở `investigation_net_vnd`; đồng thời assert net/ngày công bố vẫn trống. GL và ticket không cần cho các predicates này nên để header-only.

## 3. Gate tiếp theo trước production

- Tách fixture đa nguyên nhân, contract conflict, nhiều candidate transfer/debit, header/line/bank lệch, và future/late data để kiểm abstention hay chặn publish.
- Dùng oracle GL/VAT và outcome độc lập với status ticket; kiểm authority, approval, consent, sink PII và idempotent delivery khi nối C06/C09/C10/C11.
- Chốt metric cohort/coverage/min sample cho C07/C08; không dùng sandbox fee làm biểu phí VPBank. Xem [báo cáo](../l3-architecture-validation-report.md).
