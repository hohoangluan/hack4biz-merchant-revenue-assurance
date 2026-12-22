# C02 · Financial Intelligence

## Mục đích

Trả lời ba câu hỏi của kế toán: "Mỗi đơn phải nhận bao nhiêu, ngày nào? Đã nhận bao nhiêu? Lệch vì đâu?". Đây là lõi tính tiền của Finora. Toàn bộ là code, không gọi mô hình AI. Cùng dữ liệu vào luôn cho cùng kết quả.

Mã nguồn: [`src/backend/financial_intelligence/`](../../src/backend/financial_intelligence/), hàm chính ở [`engine.py`](../../src/backend/financial_intelligence/engine.py).

## Quyết định gì, không quyết định gì

| Quyết định | Không quyết định |
|---|---|
| Số ròng, ngày phải nhận, ân hạn, quá hạn | Hành động nào nên làm (C05) |
| Ghép giao dịch, dòng kê, phiên và sao kê | Ai duyệt (C11) |
| Phát hiện, nghĩa vụ và nguyên nhân có đủ chứng từ | Kịch bản giả định (C08) |
| Chỉ số theo kênh | Khuyến nghị kênh (C07) |

## Đầu vào và đầu ra

`evaluate(ctx: EvaluationContext) -> FinancialStateRelease`. `EvaluationContext` gồm snapshot của C01, `PolicySnapshot` của C12 và ngày chốt. Hàm không đọc đồng hồ hay mạng.

`FinancialStateRelease` chứa:

- `OrderState`: số phải nhận, đã nhận, còn mở và trạng thái tiền của từng đơn.
- `Finding`: phát hiện, mã nguyên nhân, dẫn chứng.
- `Obligation`: ai nợ ai bao nhiêu.
- `ImpactItem`: số tiền theo từng loại, ví dụ thiếu của cửa hàng, tiền phải hoàn khách, tiền đang về, lệch sổ. Các loại không được cộng vào nhau.
- `Allocation`: khoản tiền nào đã gắn với đơn nào.
- `VerificationTask`, `metrics`, mức bao phủ và kết quả tự kiểm.

Chỉ lần chạy `current` được làm bản đang dùng. `replay` và `restatement` chỉ để xem lại.

## Quy tắc

Yêu cầu [BR-01](../brd/brd.md#br-01), [BR-02](../brd/brd.md#br-02), [BR-03](../brd/brd.md#br-03), [BR-04](../brd/brd.md#br-04).

| Mã | Cách tính trong code |
|---|---|
| R02 | Số ròng = cơ sở bán + vận chuyển khách trả + trợ giá sàn − phí xử lý − hoa hồng − khấu trừ − vận chuyển cửa hàng chịu. Phí theo bps làm tròn nửa đồng lên: `(số tiền × bps + 5000) // 10000`, riêng từng thành phần. |
| R03 | Ngày làm việc là thứ Hai đến thứ Sáu, trừ 02/09/2026. Giao dịch từ giờ chốt trở đi dời một lần sang ngày làm việc kế tiếp. COD tính từ giờ đặt đơn, cộng 7 ngày làm việc. Ân hạn 1 ngày làm việc. Chỉ quá hạn khi ngày chốt sau ngày hết ân hạn. Kiểm lại vào ngày lịch liền sau. |
| R04 | Dung sai 0 đồng. Chuyển khoản trực tiếp chỉ xét ngày ngân hàng từ D đến D+5 và phải duy nhất hai chiều. Tên người trả chỉ giúp thu hẹp. Nhiều khả năng cùng khớp thì tạo việc xác minh. Mỗi dòng tiền chỉ phân bổ một lần. Một khoản chuyển mà nhiều đơn chờ tiền cùng có thể nhận thì mở hồ sơ `ENG_AMBIGUOUS_MATCH` cho từng đơn, trạng thái nghi vấn, không gán cho đơn nào. |
| R05 (sổ) | Đối chiếu sổ phụ phải thu với sổ cái (`BK-GL-01`). Sổ phụ đúng mà bút toán sai số tiền hoặc sai tài khoản thì mở hồ sơ `ENG_BOOKS_MISMATCH` để sửa sổ, không đòi thêm tiền (AC-K1.2). Bỏ qua khi sổ phụ được cập nhật sau bút toán cuối. |
| R05 | Số khách còn được hoàn = đã thu thừa − đã hoàn tất, tính theo từng lần thu. Lệnh hoàn đang chờ không làm giảm nghĩa vụ này. Khi còn lệnh chờ hoặc chứng từ mâu thuẫn, số được đề nghị mới bằng 0. |
| R06 | 22 mã của `reference/root_causes.csv` và các mã `ENG_*` cho trường hợp thiếu nguồn hay chưa giải thích được. Mức chắc chắn: `verified`, `suspected`, `unknown`. |
| R10 | Tỷ lệ khớp, phí hiệu dụng, tốc độ P50 và P90, đúng hạn, tuổi khoản mở 0–5, 6–20, trên 20 ngày làm việc sau ân hạn. Tốc độ đếm từ ngày gốc đã dời theo R03. |

**Ví dụ kiểm được bằng tay** (quan sát từ dữ liệu BTC):

- ORD-00047: hãng thu 436.000, phí 6.540 + 11.000 = 17.540, còn 418.460 đồng. Phải nhận 14/09, hết ân hạn 15/09. Quá hạn.
- ORD-02186: 134.000 − 13.010 = 120.990 đồng. Phải nhận 02/12, hết ân hạn 03/12. Còn trong hạn, kiểm lại 04/12.
- ORD-00373: thu hai lần, phải hoàn khách 931.000 đồng, không trừ phí cổng.

**Hồ sơ.** `case_refs` gom phát hiện thành hồ sơ. Khóa là mã đơn, `BOOKS-<mã>` cho nhóm lệch sổ hoặc `BATCH-<phiên>` cho phiên quyết toán.

**Thẻ chưa rõ nội địa hay quốc tế.** Code thử khớp phí để nhận ra tuyến. Không khớp thì dùng biểu nội địa theo Phụ lục A của đề và ghi rõ là giả định.

**Đối soát thử.** Agent điều tra đưa ra một cách ghép tiền, C02 chạy lại trên bản sao với tham số `assumed` của [`matching.build_index`](../../src/backend/financial_intelligence/matching.py). Bản phát hành không bao giờ dùng tham số này, nên kết quả thử không vào sổ và không đổi baseline. Cách dùng ở [C03](c03-ai-verification.md).

## Lỗi và dự phòng

- Thiếu nguồn hoặc nguồn chưa đủ kỳ cho kết quả "chưa biết" (`null`), không thay bằng 0.
- `check_integrity` kiểm phân bổ trùng, cộng dồn sai và số tiền không có nguồn. Sai thì ném `IntegrityFailure`, bản mới không được phát hành, bản cũ vẫn dùng.
- Hai nguồn mâu thuẫn thì giữ cả hai dẫn chứng và hạ mức chắc chắn xuống `suspected`.

## Kiểm thử

- [`tests/backend/financial_intelligence/`](../../tests/backend/financial_intelligence/): `test_demo_situations.py`, `test_forecast_practice.py` (bộ luyện tập của BTC), `test_full_dataset_invariants.py`, `test_metamorphic.py`, `test_refund_matrix.py`, `test_rail_evidence.py`, `test_degradation.py`, `test_customer_and_settlement.py`, `test_run_modes.py`, `test_contract_metrics.py`, `test_general_ledger.py`, `test_review_analytics.py` và `worked_examples/`.
- [`test_recheck.py`](../../tests/backend/investigation/test_recheck.py): đối soát thử khép sổ, không khép, và không đổi bản phát hành.
- [`test_cases.py`](../../tests/backend/contracts/test_cases.py): gom hồ sơ và mức chắc chắn.

## Giới hạn

- Lịch nghỉ chỉ có ngày 02/09/2026 theo đề. Dùng thật cần lịch đầy đủ.
- Mã chính của hồ sơ chọn theo một thứ tự cố định trong `EngineConfig`, không xếp lại theo hạn và số tiền.

## Lịch sử thay đổi

- 23/12/2026: thêm tham số `assumed` cho đối soát thử của C03. Hợp đồng dữ liệu phát hành không đổi.
- 22/12/2026: sửa mô tả R05 cho đúng `customer_balance.py`. Lệnh hoàn đang chờ chặn đề nghị mới, không làm giảm số khách còn được hoàn. Hợp đồng dữ liệu không đổi.
- 22/12/2026, engine `c02-core-0.5.0`: thêm DX-TRF-03, mở hồ sơ khi đơn đã giao còn chờ chuyển khoản mà có khoản báo có chưa phân bổ gần đó. Khoản duy nhất khớp số tiền nhưng ghi tên người khác thì không tự ghép.
- 22/12/2026, engine `c02-core-0.4.0`: thêm đối chiếu sổ cái, hồ sơ cho khoản chuyển có nhiều đơn cùng nhận, tốc độ quyết toán đếm từ ngày gốc theo R03.
- 22/12/2026: viết lại theo mã đang chạy, gộp tài liệu L3 và kế hoạch kiểm chứng.
