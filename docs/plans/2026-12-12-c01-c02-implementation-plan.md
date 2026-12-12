# Plan triển khai C01 Data Integration + C02 Financial Intelligence (MVP core)

**Ngày:** 12/12/2026 · **Trạng thái:** Draft chờ duyệt · **Nguồn:** C01 v1.3, C02 v2.3 (L2 freeze), góp ý review C01 (P0 3.1–3.3, P1 3.4–3.7), probe dataset BTC.

**Mục tiêu:** Code C01 + C02 để kiểm chứng kiến trúc L2 có giải được đề (Case §6.2, §7, Appendix A) không. Kết quả phải tái lập, có test oracle độc lập, không hard-code ID/wording.

**Cách làm (cập nhật 12/12):** Claude chọn theo từng phần: Claude tự code phần nặng logic cần ngữ cảnh dataset (engine C02, test oracle C02); codex sol làm phần cơ học (dời cấu trúc, test C01, fixture worked examples, tài liệu L3, tái cấu trúc frontend). Test là gate cho cả hai; Claude review toàn bộ ở vòng cuối.

---

## 1. Cấu trúc thư mục đích

```text
pyproject.toml                 # pytest: pythonpath=["src"], testpaths=["tests/backend"]
src/                           # chỉ source (cập nhật 12/12: không có thư mục finora/)
  frontend/                    # chuyển nguyên từ frontend/ (git mv)
  backend/                     # package `backend` (stdlib only)
    common/                    # money (bps_fee), calendar, canonical digest
    data_integration/          # C01: intake, profiles, normalization, source_registry, coverage, snapshot, evidence, service
    policy_catalog/            # C12 stand-in: PolicySnapshot, contract resolver, calendar
    shared_state/              # C09 stand-in: snapshot/evidence store (in-memory + SQLite, CAS, outbox)
    financial_intelligence/    # C02: context, model, matching, forecast, actuals, diagnosis, verification,
                               #      analytics, integrity, engine
    cli.py                     # PYTHONPATH=src python -m backend.cli run --data <pkg> --out <dir>
  database/
    schema.sql                 # SQLite schema cho shared_state (snapshots, releases, outbox, receipts)
    README.md
tests/
  backend/                     # unit/ data_integration/ financial_intelligence/ acceptance/ test_smoke.py
  frontend/                    # node tests/frontend/run.mjs
```

Code seed đã có ở `backend/finora/` (C01 gần đủ, C02 mới có `model.py`, `context.py`). Phase 0 chuyển + đổi tên theo bảng trên, xóa `backend/`. Sau đó (12/12, theo yêu cầu user) bỏ lớp `finora/`, test ra `tests/` ở root.

Cập nhật đường dẫn: `CLAUDE.md` (frontend), `docs/design/design-system.md`, `scripts/build_ui_data.py` (OUT → `src/frontend/js/data.js`).

## 2. Sự thật dataset đã probe (dùng làm fixture, không làm luật)

| Quan sát | Hệ quả thiết kế |
|---|---|
| 16/18 CSV manifest có UTF-8 BOM (`sales_orders`, `ops_tickets` không) | Đọc `utf-8-sig`; header thiếu cột ⇒ chặn (bắt được BOM sai). Test riêng. |
| 36.705 record = README; MD5 + rows khớp 18/18 | Kiểm manifest theo **record CSV**, không đếm dòng text. |
| 12 `channel_order_ref` có khoảng trắng | Profile cho phép trim field này; giữ `__raw` + rule `TRIM:`. |
| `provider_txn_id` rỗng ở transfer pending | Chuỗi rỗng ⇒ `null`; null **không bao giờ** là khóa join (nếu không sẽ khớp nhầm 24 dòng adjustment). |
| 8 payment có `order_id` ≠ đơn theo `provider_order_ref` | Gateway ref thắng (config); sinh ORDER_MAPPING_ERROR. |
| 15 đơn có 2 capture thành công | DUPLICATE_CAPTURE. |
| Cash drawer có đúng 202/202 ngày có CASH; 4 merchant không có CASH | `cash_drawer_daily` = `not_applicable` cho 4 merchant (có căn cứ), không phải gap. |
| 23 merchant có hợp đồng COD, 22 có vận đơn | 1 merchant `complete` (attested empty). |
| Settlement header = Σ lines (1.695/1.695), mọi header có báo có E2E | Vẫn kiểm conservation; lệch ⇒ discrepancy, không chữa. |
| Sale line = `seller_basis + shipping_customer`; subsidy line = `discount_platform`; phí sàn trên `customer_payable` | So sánh theo **cấu phần** (§4 S04). |
| Bank không-payout: 160 lãi, 120 phí TK, 25 CK khách, 15 chargeback (counterparty = provider), 4 góp vốn (counterparty = tên pháp lý merchant) | Phân loại theo **quan hệ counterparty**, không theo wording description. |
| Practice set: held/partial/failed/pending ⇒ trống cả net & ngày; CARD không xác định rail ⇒ trống net, có ngày; 2 đơn "không payment" có giá trị (payment thuộc đơn theo gateway ref) | Oracle forecast. |

## 3. Giải quyết góp ý review C01

| Góp ý | Quyết định L3 | Nơi code / test |
|---|---|---|
| 3.1 Input Requirement Matrix | C01 báo `CoverageStatus` theo collection; **C02** sở hữu bảng capability → collections cần *usable* (bằng chứng dương) và cần *complete tới as_of* (kết luận dựa trên vắng mặt). Capability thiếu ⇒ kết luận `unknown`, exposure `null`, sinh VerificationTask `coverage_gap`. | `financial_intelligence/context.py::REQUIREMENTS`; test bỏ `bank_statement` ⇒ 0 finding SETTLEMENT_LATE/COD_NOT_REMITTED, exposure null. |
| 3.2 SourceRegistry | Expected source từ cấu hình (hợp đồng/kênh) + phụ thuộc collection (CASH capture ⇒ cần kiểm quỹ). Manifest = attest full export ⇒ 0 dòng là "attested empty"; không manifest ⇒ `unknown`. | `source_registry.py`; test bỏ manifest, merchant COD không vận đơn. |
| 3.3 Merge semantics | `IngestionMode` per collection: FULL_REPLACE (trong export window attested), APPEND, UPSERT (cần source version mới hơn), CORRECTION (identity phải tồn tại), EVIDENCE_ONLY. Không suy ra xóa từ vắng mặt. | `snapshot.py::merge_records`; 1 test/mode + "batch 200 trên 1.000". |
| 3.4 Coupling | C01 nhận `EvidenceBinding` opaque do C06/C11 cấp qua `BindingVerifier` protocol; chỉ kiểm scope/allowlist/size, pin artifact, author `OutcomeEvidenceReceived`. Không đọc state case. | `evidence.py`; test binding sai scope/hết hạn, cùng file hai binding. |
| 3.5 Identity | `artifact_sha256` / `receipt_id` / `semantic_digest` / `snapshot_digest`. Receipt không vào digest. Cùng bytes khác receipt ⇒ không version mới. Khác bytes cùng nghĩa ⇒ revision provenance, **không** `DataSnapshotReady`. | `snapshot.py`, `shared_state`; test 3 kịch bản. |
| 3.6 IntakeIssue | `code, severity(blocking/limiting/warning), retryability(transient/fix_source/user_action/none), collection, merchant, locator, detail (không PII), remediation`. C10/C13 điều phối khắc phục. | `coverage.py`; test mỗi lỗi có code + retryability. |
| 3.7 Run modes | `CURRENT` (có thể active), `REPLAY` (cùng input ⇒ cùng `release_id`, không phát event), `RESTATEMENT` (`may_activate=False`, không phát event lifecycle). | `engine.py`; test. |

## 4. Thiết kế thuật toán C02 (L3 tối thiểu để code)

### S01 Matching (mọi join trong cùng merchant scope, chỉ khóa non-null)
1. `order_by_ref`: `channel_order_ref` (đã trim bởi C01) → order. Ref trùng ⇒ ambiguity.
2. Payment → order: nếu `provider_order_ref` resolve được và `gateway_ref_precedence` ⇒ link theo gateway (`rule MT-REF-01`); nếu khác `payments.order_id` ⇒ Link `conflict` (bằng chứng ORDER_MAPPING_ERROR). Không resolve ⇒ dùng `order_id` (basis `oms_only`).
3. Settlement line → payment theo `provider_txn_id`; → order theo `channel_order_ref`; hai đường khác nhau ⇒ conflict. Không ref ⇒ `settlement->period` (adjustment chi phí kỳ, không chia vào đơn).
4. Settlement header → bank line theo `bank_reference = end_to_end_id`.
5. Bank classification (một nhãn/dòng, theo thuộc tính cấu trúc):

| Điều kiện | Nhãn | is_sales |
|---|---|---|
| E2E khớp settlement | `payout` | ✓ |
| counterparty = ngân hàng của tài khoản merchant, amount > 0 | `bank_interest` | ✗ |
| như trên, amount < 0 | `bank_fee` | ✗ |
| counterparty (bỏ dấu, upper) = tên pháp lý merchant | `owner_funding` (tín hiệu AML, ghi nhận không loại bỏ) | ✗ |
| counterparty = provider_code có trong hợp đồng merchant, amount < 0 | `provider_debit` | ✓ |
| amount > 0 còn lại | `customer_transfer` (ứng viên) | ✓ |
| amount < 0 còn lại | `unclassified_debit` | ✗ |

6. Provider debit → order: token tham chiếu (C01 trích) ∩ ref đơn trong scope, **và** đơn có capture của đúng provider = counterparty. Duy nhất ⇒ link; khác ⇒ ambiguity task.
7. Customer transfer → payment TRANSFER chưa có settlement: ràng buộc cứng cùng merchant, `amount = payment.amount`, `booking_date ∈ [initiated_date, +transfer_window_days]`; counterparty = payer_name là discriminator. Chấp nhận khi duy nhất hai chiều; còn lại ⇒ `ENG_AMBIGUOUS_MATCH` + task, không chọn theo score.
8. Allocation ledger: `bank->settlement`, `settlement->order`, `settlement->period`, `bank->order` (transfer, provider debit), `bank->unapplied`. Bảo toàn có dấu theo từng layer.

### S02 Forecast (Appendix A)
- Capture hợp lệ: `success`; COD: `collected_by_carrier` hoặc `success`. `held`, `partial`, `failed`, `pending` ⇒ `contractual_net=None`, `expected_payout_date=None`, có `reason`. `held` vẫn có `investigation_net` + ngày nội bộ để đánh giá giữ tiền; `partial` có số đã trả.
- Thời điểm: `completed_at` (thiếu ⇒ `initiated_at`); COD: `order_time`. Ngày hiệu lực hợp đồng = ngày giờ +07 của thời điểm này.
- Resolver C12: không thấy ⇒ null + reason; conflict cùng rail ⇒ null, không fallback.
- Rail: một rail ⇒ dùng. Nhiều rail ⇒ so phí thực thu (dòng `payment_fee` của capture, nếu không có thì `payments.fee_vnd`) với phí từng rail; khớp đúng một ⇒ rail đó. Không khớp ⇒ `contractual_net=None` (như practice), `investigation_net` theo rail domestic (`domestic_rail_codes`), assumption ghi rõ.
- Phí: `processing = bps_fee(paid, percent) + fixed + bps_fee(paid, payment_fee_bps)`; `commission = bps_fee(seller_basis, commission_bps)`; `withholding = bps_fee(seller_basis, withholding_bps)`. Kiểm bằng practice set xem làm tròn từng thành phần hay gộp; chọn theo oracle và ghi lại.
- Components kỳ vọng (dấu theo merchant): `sale = seller_basis + shipping_customer` (partial: `paid`), `platform_subsidy = discount_platform`, `payment_fee = -processing`, `commission`, `withholding`, `shipping_fee = -shipping_merchant`. `net = Σ`.
- Ngày: `base_day(t, cutoff_hour)` + `sla_business_days`; COD SLA = `policy.cod_sla_business_days` (7). `due_with_grace = expected + grace` (sla_policies). Overdue khi `as_of_date > due_with_grace`.

### S03 Actuals
Theo đơn: captures theo trạng thái; dòng settlement theo type (có dấu), settlement nào, đã có báo có chưa; refund hoàn tất; provider debit; transfer credit; shipment COD; AR row; GL tổng theo tài khoản. `attributed_receipt = Σ settlement lines (header đã báo có) + bank->order allocations`. Cash: merchant-day.

### S04 Reconciliation & Diagnosis
So **từng cấu phần** actual − expected trên capture chính; mỗi delta giải thích được ⇒ ImpactItem riêng; phần còn lại ⇒ `ENG_UNEXPLAINED_RESIDUAL` (+ task), không ép mã.

| Mã | Predicate (bằng chứng) | exposure (sandbox) | Impact / obligation |
|---|---|---|---|
| DUPLICATE_CAPTURE | ≥2 capture success khác `provider_txn_id` link cùng đơn | −Σ net capture thừa đã nhận | EXCESS + CUSTOMER_REFUND gross; `refund_customer`, customer_money |
| CANCEL_NOT_REFUNDED | đơn `cancelled`, có capture, không refund hoàn tất (cần `refund_absence`) | −net đã nhận | EXCESS + CUSTOMER_REFUND; `refund_customer` |
| FALSE_PAYMENT_SUCCESS | OMS báo đã thu/sổ ghi tiền, không capture success (cần `capture_absence`, `bank_absence`, `payout_absence` — thiếu dòng settlement thì không gán được báo có về đơn) | +customer_payable | SHORTFALL; `investigate_shortfall` |
| PARTIAL_PAYMENT | capture `partial`, đơn đã giao | +(payable − paid) | CUSTOMER_DEBT; `collect_from_customer` |
| COD_NOT_REMITTED | COD carrier đã thu, không có line/payout, quá hạn (cần `cod_remittance`) | +(cod − carrier fee) | SHORTFALL; `collect_from_partner` (carrier) |
| PROVIDER_HOLD | capture `held`, quá hạn theo ngày nội bộ (cần `payout_absence`) | +investigation_net | SHORTFALL; `collect_from_partner` |
| SETTLEMENT_LATE | capture success, không line, quá hạn, không hold (cần `payout_absence`) | +contractual/investigation net | SHORTFALL |
| IN_TRANSIT | chưa có line, chưa quá hạn | 0 | TRANSIT; `watch`, `recheck_on = next_bd(due_with_grace)` |
| FEE_OVERCHARGE | deduction thực (payment_fee/commission/withholding/shipping_fee) vượt hợp đồng | +phần vượt | SHORTFALL; `collect_from_partner` |
| SHIPPING_OMITTED | sale line thiếu đúng `shipping_customer` | +shipping_customer | SHORTFALL |
| PAYOUT_NETTING | dòng penalty và `delivered_at ≤ promise_deliver_by` | +|penalty| | SHORTFALL. Giao trễ ⇒ deduction hợp lệ, không exception. |
| CHARGEBACK | provider_debit link đơn | +|debit| | SHORTFALL realized |
| TRANSFER_UNMATCHED | báo có khớp duy nhất payment transfer chưa đối ứng | 0 | UNAPPLIED; `allocate_receipt` |
| ORDER_MAPPING_ERROR | Link conflict OMS vs gateway | 0 (O1 mở, ghi assumption) | ALLOCATION ±amount; finding trên **cả hai** đơn (đơn OMS: sổ ghi đã thu nhưng không có tiền ⇒ không gắn FALSE_PAYMENT_SUCCESS; đơn cổng: tiền về, sổ chưa thu); `correct_books` |
| CASH_DRAWER_SHORT | variance < 0 merchant-day (cần `cash_drawer`) | +|variance| trên dòng báo cáo = đơn tiền mặt payable lớn nhất, hòa thì order_id lớn nhất ([DATA] quy ước báo cáo, tính một lần) | SHORTFALL realized |
| FEE_NOT_ACCRUED / STALE_FEE_SCHEDULE | phí thực = hợp đồng, sổ ghi thiếu; STALE khi số sổ = phí theo **phiên bản hợp đồng khác** của cùng rail (không hard-code MoMo) | 0 | ACCOUNTING; `correct_books` |
| COMMISSION_/WITHHOLDING_NOT_ACCRUED | line có, sổ ghi thiếu | 0 | ACCOUNTING |
| PLATFORM_SUBSIDY_MISSING | subsidy line > 0 và `liability_3387 > 0` | 0 | ACCOUNTING |
| REFUND_NOT_SYNCED | refund hoàn tất + payout trừ refund, sổ chưa đảo doanh thu | 0 | ACCOUNTING; refund giải thích delta tiền |
| NONE | khớp | 0 | — |

Chung: refund hoàn tất giải thích dòng `refund` (không phải exposure). Không capture + không bằng chứng OMS/sổ ⇒ `ENG_UNPAID_NO_CAPTURE` (không phải exception catalog). Capability thiếu ⇒ `ENG_COVERAGE_UNKNOWN`, `money_state=unknown`, exposure `null`.

State: `money_state ∈ {no_capture,in_transit,received,short,realized_loss,excess,unapplied,misallocated,unknown}`, `books_state ∈ {consistent,pending_expected,mismatch,unknown}`; `primary_code` theo `primary_label_priority` (customer money trước); `open_exposure = Σ SHORTFALL − Σ EXCESS` của finding exception (không cộng chiều khác). Một economic impact một `impact_key`.

### S05 / S06 / Integrity / Release
- S05: uncertainty → `VerificationTask(kind ∈ {ambiguous_match, coverage_gap, rail_unverified, unexplained_residual})`, `task_key` ổn định, `task_version` = hash nội dung trọng yếu.
- S06: theo merchant × provider/method: volume, match rate (count/value), effective fee bps, settlement duration (business days, median/P90, n), on-time rate, exception rate, open shortfall/excess riêng, transit, ageing bucket, non-sales credits theo nhãn. Không simulation.
- Integrity Gate (fail ⇒ `IntegrityFailure`, không publish): mỗi đơn 1 OrderState; mỗi bank line 1 nhãn; conservation từng layer; tenant isolation mọi ref; impact_key duy nhất; exposure null khi capability thiếu; output thứ tự canonical.
- `release_id = sha256(snapshot_digest, policy_id, engine_config, engine_version, as_of, merchant, run_mode, previous_release_id, input digests)`. Event intents: `FindingsPublished`, `VerificationRequired` (task mới/đổi version), `FindingChanged` (so previous_release theo `finding_key`/version). REPLAY/RESTATEMENT không phát.

## 5. Chiến lược kiểm thử (oracle độc lập, không tự chấm bằng chính engine)

| Tầng | Oracle | Gate |
|---|---|---|
| Unit | bps rounding, calendar (lễ 02/09, cutoff 24, cuối tuần), parse null/0/âm/leading zero/offset | 100% pass |
| C01 contract | BOM/không BOM, header thiếu cột, multiline quoted CSV, MD5 sai, rows sai, file thiếu, orphan order_line, identity conflict, empty key không join, registry/attested empty/not_applicable, 5 ingest modes, 3 identity, store CAS conflict, evidence binding | 100% |
| C01 BTC acceptance | manifest 18/18, 36.705 record, 40 snapshot, 2.400 đơn, coverage từng merchant | đúng số |
| C02 forecast | `practice_t2_payouts.csv` 50/50 cả net và ngày, gồm ô trống | 50/50 |
| C02 diagnosis | 21 worked examples dựng thành fixture tổng hợp nhỏ (builder), đúng mã + exposure + net + attributed | 21/21 |
| Demo situations | ORD-00047 COD_NOT_REMITTED +418.460; ORD-00373 DUPLICATE −922.807 + refund gross 931.000; ORD-02186 IN_TRANSIT 0, transit 120.990, payout dự kiến 02/12, hết ân hạn 03/12, recheck 04/12 (= ngày làm việc sau hạn ân) | khớp [PROBE] |
| Invariants full dataset | 2.400 OrderState, 2.019 bank line có nhãn, 0 integrity violation; báo số `ENG_UNEXPLAINED_RESIDUAL` (mục tiêu 0, nếu >0 phải giải thích) | 0 violation |
| Metamorphic | xáo thứ tự dòng ⇒ cùng `semantic_digest` + cùng kết luận (`release_id` ghim `snapshot_digest` gồm locator dòng nên đổi — đúng cho audit; C01 không phát `DataSnapshotReady` nên không có release mới); đổi tên ID bằng song ánh (order/merchant/payment/txn/ref) ⇒ cùng kết luận; đổi `description`/`note` payment & settlement line ⇒ cùng kết luận | đúng |
| Degradation | bỏ `bank_statement` / `settlement_lines` / manifest ⇒ không kết luận thiếu tiền, exposure null, có task coverage_gap | đúng |
| Tenant | snapshot/release không chứa ref merchant khác | đúng |
| Anti-hardcode | `grep -rnE "ORD-[0-9]|MCH-[0-9]|POS0|WEB0" src/backend` rỗng (test `test_no_dataset_ids_hard_coded_in_engine`) | rỗng |

## 6. Phase & subagent (tuần tự, 1 agent/phase)

| Phase | Agent (codex sol) | Việc | Gate Claude review |
|---|---|---|---|
| 0 | A1 · effort medium | Tạo `src/`, `git mv frontend src/frontend`, chuyển seed `backend/finora` → `src/backend/finora` với tên module §1, sửa import, cập nhật đường dẫn CLAUDE.md/design-system/script, `src/database/schema.sql` + README, `shared_state` (in-memory + SQLite tùy chọn). | `pytest` chạy được (smoke), grep không còn `c01`/`c02` trong tên package, frontend mở được. |
| 1 | A2 · effort high | Hoàn thiện `data_integration` + toàn bộ test C01 §5. | Test C01 pass; BTC acceptance đúng số; review merge/identity/coverage. |
| 2 | A3 · effort xhigh | `policy_catalog` + `financial_intelligence` S01–S06, integrity, engine, CLI + test forecast/demo/invariants. | practice 50/50; demo khớp; 0 violation; residual giải trình. |
| 3 | A4 · effort high | Fixture builder 21 worked examples, metamorphic, degradation, tenant, anti-hardcode; L3 docs `docs/components/c01-data-integration/l3-design.md`, `docs/components/c02-financial-intelligence/l3-core-design.md`, `.../validation-plan.md`; báo cáo kiểm chứng kiến trúc với số thật. | Toàn bộ test pass; docs khớp code; báo cáo nêu điểm L2 cần sửa (nếu có). |
| 4 | A5 · effort high | Tái cấu trúc `src/frontend` giữ nguyên hành vi: tách `app.js`/`styles.css` theo trách nhiệm, logic thuần tách khỏi DOM, một lớp truy cập dữ liệu, kiểm data contract + `?debug=1`, test node cho logic thuần, README cấu trúc/debug. | Mở `index.html` như cũ; test node pass; không đổi dữ liệu hiển thị. |

**Chế độ chạy (user chốt 12/12):** các phase chạy liên tục, mỗi agent tự chạy test của phase mình; chuỗi dừng nếu agent lỗi hoặc `pytest` đỏ. Claude **chỉ duyệt vòng cuối** sau Phase 4 (review toàn bộ diff, chạy lại toàn bộ test, báo cáo).

Quy ước prompt cho agent: non-interactive, không hỏi lại; chỉ sửa trong `src/`, `docs/`, `scripts/`, `CLAUDE.md`; **không** sửa dataset BTC; stdlib + pytest; không hard-code ID/wording dataset trong `src/backend/`; không commit; kết thúc bằng báo cáo: file đổi, lệnh test + output, điểm lệch so với plan.

Sau phase 3: Claude cập nhật `_freeze-record.md`/§12 C01 nếu L3 đóng [OPEN] (không đổi hợp đồng L2), hỏi user trước khi commit/PR.

## 7. Rủi ro

- Quy tắc làm tròn phí sàn (gộp hay từng thành phần) — chốt bằng practice set.
- ORDER_MAPPING_ERROR exposure (C02 O1 mở) — giữ 0 + allocation impact, ghi assumption.
- Chargeback = |debit| có thể gồm phí tranh chấp — theo SAMPLE-16, phí không tách được thì giữ một impact, ghi basis.
- Agent lệch plan — gate review mỗi phase; lệch thì agent cùng phase sửa, không mở agent song song.

## 8. Kết quả kiểm chứng (12/12, engine `c02-core-0.1.0`)

| Gate | Kết quả |
|---|---|
| Practice set | 50/50 (net + ngày, gồm ô trống). Làm tròn: từng thành phần phí riêng rồi cộng. |
| Demo | ORD-00047 COD_NOT_REMITTED +418.460; ORD-00373 DUPLICATE −922.807 + hoàn khách 931.000; ORD-02186 IN_TRANSIT, transit 120.990, recheck 04/12. |
| Full dataset | 2.400 OrderState, 2.019 dòng sao kê (1.695 payout, 160 lãi, 120 phí TK, 25 CK khách, 15 provider debit, 4 góp vốn), 0 integrity violation, **0 residual**, 0 ambiguous, 0 PII trong release; 5,7 s cho cả gói. |
| Phân bố primary | NONE 1.813, IN_TRANSIT 219, FEE_NOT_ACCRUED 30, COD/LATE/COMMISSION/TRANSFER 25, REFUND_NOT_SYNCED 20, PARTIAL/SUBSIDY 18, ORDER_MAPPING 16 (8 cặp), các mã còn lại 15, ENG_UNPAID_NO_CAPTURE 1. |
| Degradation | Bỏ `bank_statement`/`settlement_lines`/manifest/`refunds` ⇒ không kết luận dựa trên vắng mặt, exposure null, có task coverage_gap. Test bắt được 1 lỗi thật (FALSE_PAYMENT_SUCCESS khi thiếu settlement_lines) — đã sửa. |
| Metamorphic | Xáo thứ tự dòng, xóa wording mô tả, đổi tên ID song ánh ⇒ cùng kết luận. |
