# C02 — Thiết kế core L3

**Phiên bản:** `c02-core-0.1.1` · **Phạm vi:** sandbox batch S01–S06, theo [L2](../c02-financial-intelligence.md) và Case Appendix A. Không triển khai S07 outcome hay quyền thực hiện hành động.

## 1. Pipeline và Input Requirement Matrix

`evaluate(EvaluationContext)` nhận snapshot đã partition, `PolicySnapshot`, `as_of`, config và run mode. `context` đánh giá capability → `matching` lập index/links/allocations → `forecast` và `actuals` cấp facts cho `diagnosis` → `verification` và `analytics` → `integrity` chặn hoặc `engine` trả `FinancialStateRelease`. Hàm chạy thuần theo input, không I/O/clock/random. Mốc BTC mặc định: 02/12/2026 23:59:59 +07.

| Capability | Collection cần usable | Cần complete đến `as_of` |
|---|---|---|
| `forecast` | `sales_orders`, `payments` | — |
| `capture_absence` | `payments` | `payments` |
| `payout_absence` | `settlements`, `settlement_lines`, `bank_statement` | Cả ba |
| `cod_remittance` | `cod_shipments` | `cod_shipments`, `settlements`, `settlement_lines`, `bank_statement` |
| `settlement_components` / `bank_receipt` | `settlement_lines` / `bank_statement` | — |
| `bank_absence` / `refund_absence` | `bank_statement` / `refunds` | Tương ứng |
| `books` | `ar_subledger` | — |
| `cash_drawer` | `cash_drawer_daily` | `cash_drawer_daily` |

Usable nếu có accepted rows, `complete` (kể cả attested empty) hoặc `not_applicable`. Complete check bỏ qua `not_applicable`; còn lại kiểm status và `usable_window.end`. Kết luận phụ thuộc dữ liệu vắng mặt mà thiếu capability thì dùng `ENG_COVERAGE_UNKNOWN`, exposure `null` và task; không biến mọi capability thiếu thành lỗi ở mọi đơn. Attributed receipt cần hai capability `settlement_components` và `bank_receipt`. Forecast/positive matching vẫn dùng record hiện có và policy resolve được; matrix không phải một gate chặn toàn bộ run.

## 2. S01 — Matching và dòng tiền

- Join trong merchant bằng khóa non-null. Ref đơn chuẩn hóa trùng sinh ambiguity. Gateway `provider_order_ref` thắng `payments.order_id` theo config (`MT-REF-01`, `MT-OMS-01` fallback); mâu thuẫn có link riêng `MT-REF-02`. Primary capture ưu tiên successful theo thời điểm hoàn tất/khởi tạo rồi key.
- Settlement line nối `provider_txn_id` (`MT-TXN-01`), sau đó đến order theo payment hoặc `channel_order_ref` (`MT-LINE-01`). Nếu khác, giữ link conflict và chọn đường payment. Không resolve được order thì đưa vào period, có task nếu line đã cung cấp ref. Header nối bank khi `bank_reference = end_to_end_id` hit duy nhất (`MT-E2E-01`).
- Bank phân loại theo thứ tự: E2E của settlement → `payout` (kể cả khoản trừ refund); đối tác là bank tài khoản/statement → `bank_interest` nếu dương, `bank_fee` nếu không; tên pháp lý/tên tài khoản merchant → `owner_funding`; đối tác là provider có hợp đồng và số âm → `provider_debit`; dương còn lại → `customer_transfer`; còn lại → `unclassified_debit`. So tên sau chuẩn hóa dấu/case/khoảng trắng, không dùng từ khóa description. Payout, transfer, provider debit có `is_sales=True`, không đồng nghĩa toàn bộ credit đã thuộc order.
- Transfer (`MT-TRF-01`): credit bằng số tiền payment `TRANSFER` chưa capture thành công, không có settlement line, booking trong 0–`transfer_window_days` **ngày lịch** từ khởi tạo. Khi nhiều ứng viên mới dùng tên người trả; chỉ chấp nhận duy nhất hai chiều. Debit (`MT-DEBIT-01`): token ref đơn trùng và đơn có capture thành công cùng provider với counterparty; không duy nhất thì task, không đoán.
- Allocation ledger: `bank->settlement`, `bank->order`, `bank->unapplied`, `bank->non_sales`; `settlement->order`, `settlement->period`. Giữ dấu và phân lớp để không cộng payout bank hai lần với line settlement. Chưa đối chiếu chênh lệch tổng tiền header/line/bank cho từng batch.

## 3. S02 — Forecast theo policy hiệu lực

`success` / `collected_by_carrier` là capture đủ điều kiện. Resolve provider/method theo ngày timestamp của `completed_at`, fallback `initiated_at`; COD dùng `order_time`. Cùng rail có nhiều term hiệu lực hoặc không có contract thì không forecast. Khi có nhiều rail: so processing fee với tổng `payment_fee` line của capture, fallback `payments.fee_vnd` nếu không có line. Khớp duy nhất mới công bố net; không khớp thì giữ net công bố `null`, dùng rail domestic cho investigation (hoặc candidate đầu nếu không có domestic), kèm giả định/task.

```text
fee(x, bps) = (x * bps + 5000) // 10000
processing = fee(paid, percent_bps) + fixed_fee_vnd + fee(paid, payment_fee_bps)
commission = fee(seller_basis, commission_bps)
withholding = fee(seller_basis, withholding_bps)
net = seller_basis + shipping_customer + discount_platform
      - processing - commission - withholding - shipping_merchant
```

Làm tròn half-up **từng cấu phần** rồi cộng; kiểm bằng practice 50/50. Sale không dùng `customer_payable`; subsidy có line riêng. Ngày làm việc T2–T6 trừ holiday policy; đến/qua cutoff hoặc rơi ngày nghỉ chuyển ngày làm việc kế, cộng SLA hợp đồng (COD 7), cộng grace từ policy. Overdue khi `as_of_date > due_with_grace`. Không có SLA grace thì không kết luận overdue. Giờ đã có offset nhưng code dùng ngày/giờ theo offset nguồn, không tự chuyển timestamp ngoài +07.

`held`, `partial`, `pending`, `failed`: net/ngày công bố đều `null`. Held giữ net/ngày nội bộ; partial tính phí theo số đã trả, rồi reconciliation thay `sale` kỳ vọng bằng phần đã trả. Với transfer đã gắn bank credit hoặc false success đủ bằng chứng, giữ net đối chiếu **toàn đơn** theo contract đã resolve và `customer_payable_vnd`, không coi là lịch payout hoặc dùng net đó thay exposure. Không đoán khi thiếu contract hoặc payable.

## 4. S03–S04 — Actuals và predicates

Actuals gom capture, refund `completed`, shipment, AR, debit và transfer theo đơn; phân settlement lines thành đã tới bank và pending theo header đã nối E2E. `attributed_receipt_vnd` = tổng line có dấu đã tới bank + transfer + provider debit đã link; CASH không có bank payout. Kiểm sổ dùng AR; chưa đối chiếu GL. So sánh `actual − expected` theo **từng** component, loại capture thừa khỏi phép so cho capture chính. Refund đúng tổng đã hoàn và penalty khi giao trễ giải thích được delta; sai refund, thiếu thời điểm penalty hoặc phần còn lại tạo residual, không ép catalog.

| Mã / rule ID | Predicate thực thi | Exposure / impact | Obligation kind |
|---|---|---|---|
| `DUPLICATE_CAPTURE` / `DX-DUP-01` | Nhiều capture thành công; capture sau có txn khác capture chính | −net thừa (net nội bộ nếu chưa nhận); `EXCESS` và `CUSTOMER_REFUND` gross | `refund_customer` |
| `CANCEL_NOT_REFUNDED` / `DX-CANC-01` | Cancelled, có capture, complete refunds nhưng không refund completed | −net đơn chính (net nội bộ nếu chưa nhận); `EXCESS` và `CUSTOMER_REFUND` gross | `refund_customer` |
| `FALSE_PAYMENT_SUCCESS` / `DX-FPS-01` | Không capture thành công, OMS paid và AR ghi bank/cash; qua `capture_absence`, `bank_absence`, `payout_absence` | +payable, `SHORTFALL` | `investigate_shortfall` |
| `PARTIAL_PAYMENT` / `DX-PART-01` | Partial, đã giao và paid < payable | +(payable − paid), `SHORTFALL` và `CUSTOMER_DEBT` (không cộng hai lần) | `collect_from_customer` |
| `COD_NOT_REMITTED` / `DX-COD-01` | Capture COD, chưa có line được ghi nhận, quá grace; `cod_remittance` và `payout_absence` | +net sau phí, `SHORTFALL` | `collect_from_partner` |
| `PROVIDER_HOLD` / `DX-HOLD-01` | Held, chưa nhận, quá grace lịch nội bộ; `payout_absence` | +investigation net, `SHORTFALL` | `collect_from_partner` |
| `SETTLEMENT_LATE` / `DX-LATE-01` | Capture đủ điều kiện, chưa nhận, quá grace; `payout_absence` | +investigation net, `SHORTFALL` | `collect_from_partner` |
| `IN_TRANSIT` / `DX-TRANSIT-01`, `DX-TRANSIT-02` | Chưa nhận, còn grace; gate COD/payout theo nhánh, rule 02 cho held | 0, `TRANSIT` theo net, recheck ngày làm việc sau grace | `watch` |
| `FEE_OVERCHARGE` / `DX-FEE-01` | Dòng phí/hoa hồng/khấu trừ/ship shop trừ nhiều hơn kỳ vọng | +phần vượt, `SHORTFALL` mỗi component | `collect_from_partner` |
| `SHIPPING_OMITTED` / `DX-SHIP-01` | Sale hụt đúng ship khách trả | +ship, `SHORTFALL` | `collect_from_partner` |
| `PAYOUT_NETTING` / `DX-NET-01` | Có penalty, delivered ≤ promise | +khoản bị trừ, `SHORTFALL` | `collect_from_partner` |
| `CHARGEBACK` / `DX-CB-01` | Provider debit đã link đơn | +trị tuyệt đối debit, `SHORTFALL`; không tách phí | `dispute_debit` |
| `TRANSFER_UNMATCHED` / `DX-TRF-01` | Không capture thành công, credit khớp transfer duy nhất | 0, `UNAPPLIED` | `allocate_receipt` |
| `ORDER_MAPPING_ERROR` / `DX-MAP-01` | OMS và gateway trỏ hai đơn khác nhau | 0 ở cả hai, `ALLOCATION` ±amount | `correct_books` |
| `CASH_DRAWER_SHORT` / `DX-CASH-01`, `DX-CASH-02` | Coverage quỹ complete, variance âm. Quy về đơn CASH lớn nhất theo payable rồi key; nếu không có đơn, scope merchant-day | +trị tuyệt đối variance một lần, `SHORTFALL` | `recover_cash_shortage` |
| `FEE_NOT_ACCRUED` / `BK-FEE-01`; `STALE_FEE_SCHEDULE` / `BK-FEE-02` | Fee nhận khác số sổ; sổ bằng 0, hoặc số sổ bằng fee của term khác cùng rail trong nhánh kiểm phiên bản | 0, `ACCOUNTING` | `correct_books` |
| `COMMISSION_NOT_ACCRUED` / `BK-COMM`; `WITHHOLDING_NOT_ACCRUED` / `BK-WITH` | Payout đã trừ nhưng sổ ghi 0 | 0, `ACCOUNTING` | `correct_books` |
| `PLATFORM_SUBSIDY_MISSING` / `BK-SUB-01` | Subsidy nhận dương và sổ treo 3387 dương | 0, `ACCOUNTING` số dư 3387 | `correct_books` |
| `REFUND_NOT_SYNCED` / `BK-REF-01` | Payout đã trừ refund, có refund completed, doanh thu sổ vẫn dương | 0, `ACCOUNTING` bằng khoản refund payout | `correct_books` |
| `ENG_BOOKS_MISMATCH` / `BK-GEN-01` | Các lệch fee/commission/withholding/shipping phí sổ khác | 0, `ACCOUNTING` | `correct_books` |
| `ENG_UNEXPLAINED_RESIDUAL` / `DX-RES-01` | Delta component không giải thích được | 0, `RESIDUAL` có dấu + task | — |
| `ENG_COVERAGE_UNKNOWN` / `CV-01`; `ENG_UNPAID_NO_CAPTURE` / `DX-NOCAP-01` | Không đủ coverage/lịch để kết luận; hoặc không capture và không rơi nhánh OMS/AR đã thu | `null` / 0, không impact | — |
| `NONE` | Không có finding cấp đơn, chỉ là primary label mặc định | 0 | — |

## 5. State, impact ledger và verification

Một `OrderState` cho mỗi order: expected facts, attributed receipt, money/books state, primary code, exposure, transit, gross khách cần hoàn, finding keys, verification và recheck. Money state có `no_capture`, `in_transit`, `received`, `short`, `realized_loss`, `excess`, `unapplied`, `misallocated`, `unknown` (unknown override, chargeback/cash shortage thành realized loss trừ khi excess). Books state `unknown` khi thiếu AR; `mismatch` khi có mã sai sổ trong tập books codes; `pending_expected` khi in transit; còn lại `consistent` không có nghĩa GL đã được kiểm. Primary theo `primary_label_priority`, không loại finding phụ.

`Finding` dùng merchant/scope/code và suffix theo component/debit nếu cần, version băm code, exposure, impacts, evidence, assumptions. Catalog C12 cấp `is_exception`, stage/owner; code kỹ thuật không tự thành case BTC. `ImpactItem` dùng `<finding_key>:<dimension>:<component>`, pin amount, basis, evidence và certainty. Exposure cấp đơn là tổng exposure của finding exception và gate kiểm lại bằng `SHORTFALL − EXCESS`; không cộng refund gross, transit, nợ khách, unapplied, allocation, accounting hoặc residual lần nữa. `Obligation` mang counterparty, amount, flags customer money/books, finding/impact refs; đây là đề xuất, không phải phê duyệt hoặc lệnh thực hiện.

S05 hợp nhất `ambiguous_match`, `coverage_gap`, `rail_unverified`, `unexplained_residual` thành task theo merchant × kind × target; version băm discriminator/candidates/gaps. Capability unavailable cũng có task riêng. Không gọi AI để chọn match và chưa có loop xử lý answer. Có thể có ambiguity task mà không có primary `ENG_AMBIGUOUS_MATCH`.

## 6. Analytics, integrity và phát hành

- S06 theo merchant × provider/method của primary payment: orders, captured/received amount, match rate **theo số đơn có line nhận**, effective payment fee bps trên capture có line, thời gian từ ngày capture đến settlement đầu tiên (business days, median/P90 theo phần tử được chọn, `n`), on-time rate trên mẫu có due, exception rate, shortfall/excess, transit và ageing theo grace (`0-5`, `6-20`, `>20`). Có signed period cost và non-sales theo nhãn; chưa có value match rate, cohort/min-sample contract hay simulation. Direct bank credit không tính là order có payout line trong match rate này.
- Integrity: mỗi order đúng một state, mỗi bank line một class và một allocation; số dòng/tổng signed allocation settlement phải khớp input của lớp tương ứng; finding evidence có scope đúng (ngoại lệ refs `contracts:`); impact key không trùng; exposure khớp impact, `unknown` phải `null`. Không chứng minh tổng từng settlement khớp bank chỉ từ các kiểm tra này. Vi phạm ném `IntegrityFailure`, không trả release merchant đó. Lists được sort trước serialize.
- `release_id` = `REL-` + 24 hex đầu của SHA-256 canonical input: snapshot/semantic digest, policy id, config, engine version, `as_of`, merchant, mode, previous release id, verification/outcome/governance inputs. Input lanes sau chỉ được pin, chưa tự kích hoạt workflow. Receipt không vào identity. Row reorder giữ nghĩa nhưng đổi provenance digest, do đó có thể đổi release id.

| Mode | Active và event intents |
|---|---|
| `CURRENT` | `may_activate=True`; `FindingsPublished`, `FindingChanged` khi có baseline và key/version đổi hoặc rút, `VerificationRequired` khi task mới/đổi version. |
| `REPLAY` | Không activate/event. Cùng bộ input **và mode** tái lập cùng id; không dùng lại id CURRENT. |
| `RESTATEMENT` | Không activate/event; mode được pin riêng, không sửa historical release. |

`EngineConfig` pin gateway precedence (`True`), transfer window (5 ngày lịch), tập trạng thái OMS đã thu (`paid`, `cod_collected`), giao (`delivered`), hủy (`cancelled`), self-custody (`CASH`), carrier (`COD`) và thứ tự primary (hủy chưa hoàn, thu trùng, chargeback trước). **[DATA]** là từ vựng profile như status/method/line type, domestic rail, holiday/cutoff và quy ước report thiếu quỹ; không phải ID của merchant/order, từ khóa diễn giải, biểu phí thật hay ngày đổi phí hard-code. Rate và phiên bản lấy từ policy. Xem [kết quả kiểm chứng](../l3-architecture-validation-report.md).
