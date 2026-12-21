# C02 — Financial Intelligence Engine

**Finora · Hack4Biz S1 · Round 2 · Topic 2**  
**Version:** 2.3 · 12/12/2026 — L2 freeze
**Level:** L2 — Component Architecture  
**Status:** L2 chốt ngày 12/12/2026. MVP đã triển khai một phần. Phần vNext ngày 15/12/2026 chưa nghiệm thu.\
**Parent:** [System Overview v1.4](../finora-system-overview.md) (§5 C02, §6 Understand, §9 Shared State, §11 Governance, §17 Validation).

## 0. Phạm vi tài liệu

Tài liệu định nghĩa cách C02 phân rã bài toán, kiến trúc nội bộ, chiến lược thuật toán của từng subsystem, hợp đồng dữ liệu và cách chúng phối hợp để tạo ra trạng thái tài chính đáng tin cậy. Đây là bản thiết kế L2, không phải đặc tả chi tiết từng thuật toán.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora và các component | Các component phối hợp giải quyết bài toán tổng thể như thế nào? |
| **L2 — Component Architecture** | **C02 và các subsystem** | **C02 phân rã bài toán ra sao, dùng phương pháp gì, các subsystem trao đổi dữ liệu và phối hợp thế nào?** |
| L3 — Subsystem & Algorithm Design | Từng subsystem, thuật toán con | Thuật toán cụ thể hoạt động ra sao, quyết định thế nào, xử lý edge case và kiểm thử ra sao? |
| L4 — Implementation | Code, schema, tests | Hiện thực thiết kế bằng cấu trúc và giao diện kỹ thuật nào? |

Quy tắc chi tiết trong `c02-financial-intelligence.md` v1.0 được giữ làm nguồn yêu cầu cho L3, không coi mọi quyết định của v1 là đã duyệt. Các thay đổi so với v1 được ghi tại §12.

- **[BTC]**: Ràng buộc đề bài; thứ bậc nguồn: clarifications log > Case > data package. Case §5.2 cho phép đội tự chọn phương pháp đối soát.
- **[DATA]**: Quy ước của sandbox, data dictionary, worked examples và practice set.
- **[DESIGN]**: Đề xuất của đội, cần review và kiểm chứng.
- **[OPEN]**: Quyết định còn thiếu.
- **[PROBE]**: Quan sát chưa tái lập bằng test; không dùng như kết quả đã nghiệm thu.

## 1. Component Overview

### 1.1 Goal

C02 tạo ra **sự thật tài chính có bằng chứng** cho merchant tại một ngày chốt (`as_of`). Nó trả lời:

1. **Forecast:** Merchant đáng lẽ nhận bao nhiêu, theo điều khoản nào và khi nào?
2. **Actuals:** Tiền thực tế đã được thu, quyết toán, chuyển về và ghi sổ như thế nào?
3. **Reconciliation & Diagnosis:** Sai lệch phát sinh tại đâu, do nguyên nhân nào và tác động bao nhiêu?
4. **Verification:** Bằng chứng có đủ để kết luận không; còn cần xác minh điều gì?
5. **Analyze:** Tình trạng tài chính và hiệu quả từng merchant/kênh như thế nào?
6. **Outcome:** Khi có dữ liệu mới, nghĩa vụ tài chính trước đó đã được tất toán đến mức nào?

C02 là nguồn số quan sát chính thức cho Analyze, Forecast và Evaluate. Số liệu dự phóng giả định thuộc C08. Recovery Agent, [Prevention & Improvement Agent](c07-prevention-improvement-agent.md#prevention-agent), Governance và UI sử dụng release của C02, không tự tính lại số tài chính nghiệp vụ.

### 1.2 Responsibility & boundary

| Trong C02 | Ngoài C02 |
|---|---|
| Liên kết record, xác định phân bổ tiền, phân loại sao kê | C01: tích hợp và chuẩn hóa dữ liệu gốc |
| Tính quyền lợi hợp đồng và thời hạn | C12: quản lý policy, hợp đồng và tham số |
| Tái dựng payment, settlement, bank, cash, books | C03: AI chủ động điều tra, tìm bằng chứng |
| Đối soát, suy luận root cause, định lượng, sinh nghĩa vụ | C04: thu nhận xác nhận/chứng từ của người |
| Kiểm chứng proposal, ghi nhận mức xác minh | C05: chọn hành động, lập hồ sơ và ưu tiên xử lý |
| Đánh giá tất toán, tổng hợp chỉ số quan sát | C06: quản lý trạng thái case; C07/C08: khuyến nghị và simulation |
| Kiểm tra integrity, tạo release candidate | C09/C10: lưu, điều phối, công bố release; C11: approval/consent |

C02 không gọi LLM, không gửi claim, hoàn tiền, ghi sổ hoặc đóng case; không sửa nguồn và không sử dụng biểu phí ngoài đời để thay thế hợp đồng sandbox.

### 1.3 Design principles

- **Evidence-first:** kết luận truy được về `SourceRef`, quy tắc và giả định; không dựa wording `description`, pattern ID hay thứ tự dòng để suy luận nhãn.
- **Expected ≠ Actual:** số tiền theo hợp đồng không bị thay thế bằng số thực tế, ngoại trừ sử dụng phí thực thu để xác định rail theo đề.
- **Unknown ≠ Zero:** chỉ coi không có tiền khi coverage đủ để kết luận; không biến thiếu dữ liệu thành thất thoát.
- **Separate financial dimensions:** tiền thiếu, tiền đang về, tiền khách phải hoàn, phân bổ và điều chỉnh sổ là các chiều khác nhau; không netting tiền khách với tiền merchant.
- **Deterministic core:** tiền nguyên VND; thời gian +07; input có version; không đọc clock, DB, mạng hoặc dùng random trong nghiệp vụ.
- **Human authority:** AI chỉ đề xuất bằng chứng; human attestation khác chứng từ; kết luận và hành động tài chính là hai loại quyết định khác nhau.
- **Modular monolith:** subsystem là module logic cùng package, không mặc định triển khai thành service hoặc agent độc lập.

## 2. Component context

```mermaid
flowchart LR
    C01[C01 Data Integration] -->|NormalizedSnapshot| C02[C02 Financial Intelligence]
    C12["C12 Policy Intelligence & Capability Catalog"] -->|PolicySnapshot| C02
    C10[C10 Orchestrator] -->|Evaluate request and as_of| C02
    C09[(C09 Shared State)] -->|Previous release and versioned inputs| C02
    C02 -->|Release candidate and event intents| C10
    C10 -->|Atomic publish| C09
    C09 -->|VerificationTask| C03[C03 AI Verification]
    C03 -->|EvidenceProposal| C09
    C03 -.->|Escalation via C10| C04[C04 Human Verification]
    C04 -->|Human attestation| C09
    C04 -->|New document| C01
    C09 --> C05[C05 Recovery]
    C09 --> C06[C06 Lifecycle]
    C09 --> C07["C07 · Prevention &amp; Improvement Agent"]
    C09 --> C08[C08 Simulation]
    C09 --> C11[C11 Governance]
    C09 --> UI[UI / C13]
```

C03/C04 không ghi trực tiếp vào `FinancialStateRelease` của C02. C02 chỉ đánh giá lại qua C10 từ refs đã commit: `EvidenceProposal` C03, `HumanDecision`/`Attestation` hiệu lực C04 hoặc chứng từ C01. Tên hợp đồng ở §7; transport để L3.

## 3. Internal Component Architecture

### 3.1 Problem decomposition

| ID | Subsystem | Bài toán con | Chiến lược thuật toán | Kết quả |
|---|---|---|---|---|
| S01 | Evidence & Matching | Record nào liên quan nhau? Tiền thuộc về đâu? | Indexed graph matching, constraint matching, allocation ledger | EvidenceGraph, BankLineClassification, AllocationLedger |
| S02 | Forecast | Merchant đáng lẽ nhận gì và lúc nào? | Deterministic contract and calendar computation | ExpectedFacts |
| S03 | Actuals | Tiền đã thực sự đi qua những đâu? | Transaction reconstruction, checkpoint aggregation | ActualFacts |
| S04 | Reconciliation & Diagnosis | Sai ở đâu, vì sao, bao nhiêu? | Multi-checkpoint reconciliation, evidence-based rule inference, impact decomposition | Discrepancies, Findings, ImpactLedger, OrderState, Obligations |
| S05 | Verification Control | Kết luận nào thiếu bằng chứng? Proposal có hợp lệ không? | Constraint validation, uncertainty tracking, evidence verification | ValidatedEvidenceInputs, VerificationTask, verification status |
| S06 | Financial Analytics | Trạng thái merchant/kênh nhìn tổng thể ra sao? | Cohort-based aggregation, ageing and performance analysis | MerchantChannelMetrics |
| S07 | Outcome Evaluation | Nghĩa vụ trước đã được tất toán chưa? | Evidence-based obligation comparison and lifecycle projection | ObligationOutcomes |

S01–S06 là core MVP đề xuất; S07 là extension cho vòng theo dõi xử lý, nhưng nếu C06 cần outcome trong demo thì triển khai tối thiểu ngay trong MVP. S07 giữ ID riêng để không trộn hai trách nhiệm khác nhau của §6.10 và §6.11 v1.

### 3.2 Architecture overview

```mermaid
flowchart TD
    IN[EvaluationContext] --> CO[Evaluation Coordinator]
    subgraph C02[Financial Intelligence Engine]
        CO --> V0[S05a Evidence input validation]
        V0 --> S01[S01 Evidence and Matching]
        S01 -->|Evidence and fee observations| S02[S02 Forecast]
        S01 -->|Evidence and allocations| S03[S03 Actuals]
        S02 -->|ExpectedFacts| S04[S04 Reconciliation and Diagnosis]
        S03 -->|ActualFacts| S04
        S01 -.->|Uncertainty| U[Uncertainty Register]
        S02 -.->|Uncertainty| U
        S03 -.->|Uncertainty| U
        S04 -.->|Uncertainty| U
        U --> V1[S05b VerificationTask and status]
        S04 -->|Findings and obligations| S07[S07 Outcome Evaluation]
        S04 --> S06[S06 Financial Analytics]
        S07 --> S06
        S01 --> G[Financial Integrity Gate]
        S04 --> G
        V1 --> G
        S06 --> G
        S07 --> G
        G -->|Pass| R[Release candidate]
        G -->|Fail| X[Integrity failure]
    end
    R --> STATE[C09 via C10]
    STATE -->|VerificationTask| AI[C03 AI Verification]
    AI -.->|EvidenceProposal through C09 and C10| IN
    AI -.->|Insufficient evidence via C10| H[C04 Human Verification]
    H -.->|Attestation or new NormalizedDataSnapshot| IN
```

**Cross-cutting mechanisms:** Evaluation Coordinator điều phối DAG; EvaluationContext cung cấp policy, clock và provenance; Trace Recorder thu trace có cấu trúc từ từng subsystem; Financial Integrity Gate kiểm tra toàn bộ kết quả. Đây là cơ chế dùng chung, không phải subsystem nghiệp vụ mới.

Các mũi tên liền trong C02 là dependency dữ liệu của một evaluation. Mũi tên đứt từ S01–S04 là báo cáo uncertainty; vòng C03/C04 chỉ quay về **evaluation mới**, không tạo cycle trong một run.

### 3.3 Ownership & interaction contracts

| Subsystem | Input chính | Output và authority | Không làm |
|---|---|---|---|
| S01 | Snapshot, matching policy, evidence inputs | Quyết liên kết/allocate khi đủ bằng chứng; giữ ứng viên chưa chốt | Tính entitlement, quyết root cause cuối |
| S02 | Order, linked captures/COD, observed fees, contract/calendar | Quyết contractual forecast, due basis, investigation estimate | Sửa actual, suy đoán loss |
| S03 | EvidenceGraph, AllocationLedger, source facts | Quyết observed facts theo checkpoint và coverage | So sánh expected hoặc gán root cause |
| S04 | ExpectedFacts, ActualFacts, graph, catalog | Quyết finding, impact, financial states, obligation | Chọn action, approval hoặc truy thu |
| S05 | Evidence inputs, uncertainty register, local rule validators | Kiểm provenance và điều kiện sử dụng; tạo task/status | Thực hiện điều tra LLM; thay số bằng lời AI |
| S07 | Previous obligations, new facts/impacts, authorized decisions | Quyết outcome và số còn mở | Tự đóng case hoặc chấp nhận loss |
| S06 | Final states, impacts, allocations, outcomes | Quyết observed metrics | Simulation và khuyến nghị kênh |

S02 và S03 có thể chạy độc lập sau S01. S02 cần phí quan sát phục vụ rail inference, lấy từ record đã liên kết của S01, không phụ thuộc ngược vào S03. S05 kiểm tra sơ bộ evidence input trước S01; subsystem sở hữu predicate/constraint kiểm lại ngay tại nơi dùng. S05 không tự thay đổi kết quả tiền sau khi S04 đã tính.

## 4. Subsystem & Algorithm Strategy

Các mã thuật toán dưới đây là **design inventory**: chỉ định mục tiêu và phương pháp ở L2, không phải thuật toán đã hoàn thiện. L3 phải đặc tả input/output, data structure, workflow, decision table, pseudocode, failure modes và test. Không freeze tham số chưa có căn cứ.

### S01 — Evidence & Matching

**Purpose:** Dựng đồ thị record và sổ phân bổ tiền có chứng cứ, không tự ghép khi mơ hồ. Matching thực hiện theo các pha hữu hạn, không lặp đến hội tụ.

```mermaid
flowchart LR
    A[Scoped source records] --> B[Exact linkage]
    B --> C[Classify remaining bank lines]
    C --> D[Generate and evaluate candidates]
    D --> E[Resolve conflicts]
    E --> F[Signed allocation ledger]
    E -.-> U[Uncertainty]
    F --> G[EvidenceGraph and allocation output]
```

| Algorithm ID | Thuật toán | Phương pháp và đầu ra |
|---|---|---|
| A01.1 | Source indexing & scope | Index theo merchant, provider, account, structured keys; lineage cho record không có merchant_id trực tiếp. |
| A01.2 | Exact evidence linking | Nối order–payment–settlement–bank bằng khóa; mã phía cổng thắng khi lệch OMS theo sandbox; giữ conflict evidence. |
| A01.3 | Bank classification | Phân loại payout, interest/fee, owner funding, dispute, customer transfer, unclassified bằng thuộc tính cấu trúc; một nhãn/record. |
| A01.4 | Candidate matching | Hard constraints về scope, amount, thời gian, allocation; scoring chỉ để xếp hạng, không là xác suất. |
| A01.5 | Conflict & ambiguity resolution | Chọn khi đủ chứng cứ và không có xung đột toàn cục; nếu không giữ candidate/unresolved. |
| A01.6 | Money allocation | Phân bổ theo layer, ký dấu, residual, kiểm split/merge và chống double allocation. |

**Design decisions:** payout exact match trước phân loại phần còn lại; xử lý chuyển khoản/chargeback sau khi có candidate graph; finalize allocation một lần. Không pro-rate batch thiếu tiền về các đơn nếu không có căn cứ. Adjustment không có mã đơn ở cấp merchant-period. Ngưỡng, cửa sổ và tie-break còn cần L3 kiểm chứng.

### S02 — Forecast

**Purpose:** Xây expected financial facts theo điều kiện capture, điều khoản có hiệu lực và thời hạn hợp đồng.

```mermaid
flowchart LR
    A[Order and capture evidence] --> B[Eligibility and transaction basis]
    B --> C[Effective contract candidates]
    C --> D[Rail resolution]
    D --> E[Fee and net computation]
    D --> F[Calendar and SLA computation]
    E --> G[ExpectedFacts]
    F --> G
```

| Algorithm ID | Thuật toán | Phương pháp và đầu ra |
|---|---|---|
| A02.1 | Capture eligibility & basis | Xác định capture/COD hợp lệ, số tiền và transaction time; không tự coi partial/held là success. |
| A02.2 | Effective contract resolution | [DESIGN] (chốt theo integration review M12) Gọi resolver thuần C12 §4 S03 trên `PolicySnapshot` đã pin, với scope/provider/method và ngày nghiệp vụ C02 xác lập. Dùng tập rail và diagnostics; `Conflict` ở điều khoản cần dùng chặn tính theo hợp đồng, không fallback. |
| A02.3 | Card rail inference | Trong tập rail C12 trả, C02 so bằng chứng phí thực thu với biểu phí từng rail; domestic fallback theo Appendix A chỉ dùng khi thiếu chứng cứ nhận diện rail, không che `Conflict`. |
| A02.4 | Entitlement computation | Tính seller basis, payable, fee, commission, withholding, shipping, subsidy theo Appendix A; làm tròn VND. |
| A02.5 | Payout scheduling | Business calendar, cutoff, SLA và grace; COD dùng order time và SLA 7 ngày làm việc. |
| A02.6 | Expectation construction | Tách contractual forecast, investigation estimate, assumptions và null reason theo từng field. |

**Design decisions:** ngày chốt mặc định 02/12/2026 23:59:59 +07. Practice set để trống net khi không xác định rail, nhưng không mặc định xóa ngày payout nếu capture hợp lệ và lịch xác định được. Theo Appendix A vẫn dùng domestic fallback; giữ số fallback có cờ assumption, tách khỏi cột practice projection. Với CASH, không giả định có chuyển payout ngân hàng; quy ước forecast/timing riêng cần đối chiếu practice set. Refund/hủy tác động quyền lợi còn phải nhận tại S04, không làm mất forecast hợp đồng gốc.

### S03 — Actuals

**Purpose:** Tái dựng trạng thái dòng tiền quan sát được tại từng checkpoint, không chỉ một tổng `attributed_receipt_vnd`.

```mermaid
flowchart LR
    O[Order facts] --> P[Payment / capture]
    P --> S[Settlement components]
    S --> B[Bank receipts and debits]
    P --> C[Cash drawer or COD facts]
    P --> R[Refund and dispute facts]
    O --> L[GL and AR books]
    B --> A[ActualFacts]
    S --> A
    C --> A
    R --> A
    L --> A
    P --> A
```

| Algorithm ID | Thuật toán | Phương pháp và đầu ra |
|---|---|---|
| A03.1 | Payment reconstruction | Tách payment attempts, captures, partial, held, failed, nhiều capture và transaction lineage. |
| A03.2 | Settlement reconstruction | Tổng hợp sale, subsidy, fees, commission, withholding, shipping, refund, penalty theo đơn/batch. |
| A03.3 | Receipt attribution | Chỉ quy tiền về đơn theo allocation có bằng chứng sao kê; tách settled-but-not-received và unapplied. |
| A03.4 | Refund / dispute reconstruction | Tách gross refund, payout debit, chargeback và phí; tránh tính trùng refund record với settlement line. |
| A03.5 | COD & cash reconstruction | Vận đơn/thu hộ/nộp tiền; kiểm quỹ ở merchant-day; không biến remittance status thành bank receipt khi thiếu chứng cứ. |
| A03.6 | Accounting reconstruction | Dựng observed AR/GL/VAT/111/112/3387 và thời điểm ghi nhận; coverage theo từng nguồn. |

S03 không gán lỗi sổ hay so phí đúng/sai. S04 so observed facts với expected/financial obligations. Cash drawer thuộc phạm vi merchant-day do dữ liệu không có store_id riêng; quy ước chọn một đơn báo cáo thiếu quỹ thực hiện ở S04, không giả lập tiền đã nhận theo từng đơn.

### S04 — Reconciliation & Diagnosis

**Purpose:** Xác định sai lệch xuất hiện ở checkpoint nào, nguyên nhân có bằng chứng nào, tác động kinh tế bao nhiêu và nghĩa vụ gì còn mở. Đây là subsystem nghiệp vụ trung tâm của C02.

```mermaid
flowchart TD
    E[ExpectedFacts] --> D[Discrepancy detection]
    A[ActualFacts] --> D
    G[EvidenceGraph] --> L[Fault localization]
    D --> L
    L --> R[Root cause inference]
    R --> M[Multi-cause resolution]
    M --> I[Financial impact decomposition]
    I --> S[State and obligation construction]
    S --> O[Findings / ImpactLedger / OrderState / Obligations]
    R -.-> U[Unknown or competing hypotheses]
    M -.-> U
    I -.-> U
```

| Algorithm ID | Thuật toán | Phương pháp và đầu ra |
|---|---|---|
| A04.1 | Discrepancy detection | So từng fact có cùng cơ sở đo, tạo discrepancy về gross, fee, net, timing, allocation và books. |
| A04.2 | Fault localization | Định vị cạnh/checkpoint nơi chênh lệch xuất hiện, phân biệt lỗi nguồn, lỗi liên kết và lỗi tiền thực. |
| A04.3 | Root cause inference | Registry predicate dựa evidence; kết quả true/false/unknown kèm rule_id và refs; map vào catalog BTC. |
| A04.4 | Multi-cause resolution | Giữ các nguyên nhân độc lập, giải quyết overlap hoặc giả thuyết mâu thuẫn; chọn primary label cho báo cáo nhưng không xóa finding phụ. |
| A04.5 | Financial impact decomposition | Phân rã theo cấu phần kinh tế, tạo ImpactItem duy nhất; tách gross customer liability, net exposure, books, transit và unapplied. |
| A04.6 | State & obligation construction | Tạo money/books state sau khi biết impacts; sinh nghĩa vụ theo counterparty và số tiền đã xác minh, không chọn action. |

**Checkpoint model** — không phải mọi đơn đều đi tuyến giống nhau; CASH, COD, transfer, card và marketplace dùng các checkpoint phù hợp.

| Checkpoint / đối chiếu | Câu hỏi chẩn đoán | Root-cause examples |
|---|---|---|
| Order / fulfillment ↔ Payment | Thu đúng số? Thu trùng? POS báo sai? Đơn hủy/hoàn? | PARTIAL_PAYMENT, DUPLICATE_CAPTURE, FALSE_PAYMENT_SUCCESS, CANCEL_NOT_REFUNDED |
| OMS ↔ Provider references | Tiền có được gắn đúng đơn không? | ORDER_MAPPING_ERROR |
| Expected fees / timing ↔ Provider settlement | Phí vượt? Thiếu thành phần? Hold? Quá hạn? | FEE_OVERCHARGE, SHIPPING_OMITTED, PROVIDER_HOLD, PAYOUT_NETTING, SETTLEMENT_LATE |
| Settlement / COD ↔ Bank | Payout có thực về? Có thiếu hoặc debit tranh chấp? | COD_NOT_REMITTED, SETTLEMENT_LATE, CHARGEBACK |
| Direct transfer ↔ Order / AR | Tiền đã về nhưng chưa đối ứng? | TRANSFER_UNMATCHED |
| Cash expected ↔ Cash counted | Kiểm quỹ có thiếu? | CASH_DRAWER_SHORT |
| Expected/Actual ↔ Books | Sổ đã ghi đúng phí, hoa hồng, trợ giá, refund, VAT chưa? | FEE_NOT_ACCRUED, STALE_FEE_SCHEDULE, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, PLATFORM_SUBSIDY_MISSING, REFUND_NOT_SYNCED |

Fault localization là cách tổ chức chẩn đoán, không phải điều kiện loại bỏ mọi rule ở checkpoint khác. Lỗi sổ có thể cùng tồn tại với lỗi tiền. Không suy root cause chỉ từ dấu của chênh lệch; khi thiếu bằng chứng, giữ `unknown`/`unresolved`, không ép mã. NONE và IN_TRANSIT không phải exception theo catalog. Mã cho trường hợp chưa có trong catalog cần quyết định L3/Q&A, không tự thêm vào CSV nộp.

**Ví dụ minh họa thiết kế (không phải dataset result):** expected 1.000.000 VND, received 900.000 VND. Bằng chứng độc lập xác nhận fee vượt 30.000 và thiếu ship 70.000. S04 sinh hai finding với hai ImpactItem tương ứng, tổng thiếu đúng 100.000; không ghi 100.000 cho mỗi finding. Nếu sổ còn thiếu ghi phí, tạo accounting impact riêng, không cộng thêm vào cash exposure. Nếu chỉ giải thích được 30.000 thì phần 70.000 giữ residual chưa giải thích, không ép gán nguyên nhân.

### S05 — Verification Control

**Purpose:** Kiểm soát mức xác minh xuyên suốt C02. AI Verification Agent là C03 **bên ngoài C02**; S05 không tự điều tra bằng LLM.

| Algorithm ID | Thuật toán | Phương pháp và đầu ra |
|---|---|---|
| A05.1 | Evidence input validation | Kiểm refs, merchant scope, provenance, schema, version, quyền sử dụng. |
| A05.2 | Uncertainty assessment | Chuẩn hóa uncertainty từ S01–S04: missing evidence, competing candidates, coverage gap, policy conflict, assumption. |
| A05.3 | Verification task generation | Sinh task với mệnh đề phân biệt (không phát câu hỏi C04), candidate hypotheses, evidence gap, phạm vi đọc an toàn; stable task key. |
| A05.4 | Proposal acceptance protocol | Tái kiểm predicate/constraint tại subsystem sở hữu quyết định; reject có mã lý do; không lấy lời giải AI làm evidence. |
| A05.5 | Attestation & status | Phân biệt record_backed, human_confirmed, pending_verification và unresolved; quản provenance, mask buyer data. |

**Authority:** S05 kiểm chứng điều kiện chấp nhận bằng chứng, không override S01/S02/S03/S04. C03 tìm evidence/hypotheses; C04 xác nhận hoặc nộp chứng từ. Chỉ khi chứng từ qua C01 và predicate hợp lệ mới trở thành `record_backed`. Lời xác nhận người không nâng thành record-backed. Không mở nghĩa vụ chắc chắn hoặc KPI verified từ candidate chưa giải quyết.

### S06 — Financial Analytics

**Purpose:** Tổng hợp các financial facts đã đánh giá thành góc nhìn merchant × channel × provider, cung cấp baseline quan sát cho C07/C08.

| Algorithm ID | Thuật toán | Phương pháp và đầu ra |
|---|---|---|
| A06.1 | Cohort & denominator selection | Xác định tập đơn đủ điều kiện, ngày đến hạn, coverage, mẫu số và unknown. |
| A06.2 | Financial aggregation | Tổng sales/non-sales, matched rate theo count/value, deductions, effective fees; không sum trùng allocation layers. |
| A06.3 | Exposure & ageing analysis | Aggregate ImpactItem duy nhất, theo loss_stage, status và nhóm tuổi nợ. |
| A06.4 | Settlement performance | Business-day duration, median/P90, on-time SLA; xác định mốc quan sát và số mẫu. |
| A06.5 | Channel baseline & outcome metrics | Khối lượng, phí, timing, exception rate, unapplied, verified recovery/refund; tách kết quả mô phỏng. |

Không tính cost of capital, phí VPBank giả định, cost_per_1m, kịch bản hay chọn channel tốt nhất. Các ngưỡng mẫu nhỏ thuộc engine_config; chưa chốt `min_sample`. Dùng cùng quy ước grace/overdue với S02/S04, không tính in-transit là loss.

### S07 — Outcome Evaluation

**Purpose:** Đánh giá nghĩa vụ tài chính của release trước bằng evidence và facts mới. Tách kết quả tất toán khỏi lifecycle case.

| Algorithm ID | Thuật toán | Phương pháp và đầu ra |
|---|---|---|
| A07.1 | Obligation identity & correspondence | Nối nghĩa vụ cũ/mới bằng stable ID và supersession lineage, không dùng số tiền mutable làm khóa. |
| A07.2 | Settlement evidence evaluation | Kiểm khoản thu, hoàn tiền, cấn công nợ, sửa sổ hoặc kiểm quỹ theo loại nghĩa vụ. |
| A07.3 | Remaining amount & state transition | Tính remaining, partially_settled, settled, accepted_loss, superseded; tách recovered/refunded/accepted loss. |
| A07.4 | Ticket consistency & outcome diff | So ticket với kết luận tài chính; tạo OutcomeVerified intent khi có thay đổi hợp lệ. |

Ticket đóng hoặc báo tiến độ không chứng minh tiền về. `accepted_loss` cần `GovernedDisposition` hợp lệ do C11 cấp cho đúng obligation/scope/basis và được C10 pin trong `governance_decisions`. Không tính accepted loss là recovered/refunded hoặc dùng thay approval sửa sổ. C06 chỉ chiếu outcome và quyết phase case. Nếu chưa có bằng chứng kết quả, S06 phân biệt chỉ số nghĩa vụ đang mở với chỉ số recovery chưa quan sát được.

<a id="detection-vnext"></a>

### Detection · DET-01 đến DET-03 · vNext 15/12/2026

[Thiết kế mục tiêu](../plans/2026-12-15-six-core-values-spec.md) · Chưa nghiệm thu trên phần mềm.

Duy trì một đường truy vết từ nghĩa vụ đến bản ghi ở mỗi chặng có liên quan. Đây là yêu cầu đối với dữ liệu đã phát hành và phép chiếu của nó. Không phát hành lớp tính tiền thứ hai cho UI hay AI.

| Đầu ra | Nội dung cần kiểm tra |
|---|---|
| DET-01 · Chặng và mốc | Nêu cửa hàng đã xác định, đối tác, chặng đầu có hai vế so được, khóa đơn, giao dịch, phiên và sổ theo quyền. Tách thời điểm phát sinh, hạn theo chính sách, lúc phát hiện, giờ ghi có, mốc tính và độ phủ từng nguồn. Nếu chỉ có ngày hạn, không tự thêm giờ làm căn cứ kết luận trễ. |
| DET-02 · Phân bổ | Trên cùng bên hưởng, cơ sở tiền và loại tiền, giữ số phải có, số quan sát, phần đã phân bổ hợp lệ, phần chờ xác nhận, chưa phân bổ và phần còn mở. Khoản đang chờ không phải kết quả đã tất toán. Kiểm tổng theo giao dịch nguồn, phiên, đơn và nghĩa vụ, gồm hoàn hoặc đảo đúng lần thu. Khi có nhiều cách ghép hợp lý, giữ phần chưa xác định ở cấp có bằng chứng. |
| DET-03 · Tổng hợp | Đếm riêng các đơn, vụ và phiên duy nhất. Chỉ cộng nghĩa vụ không trùng trong cùng nhóm. Tách phải trả khách, phải thu đối tác, đang trong hạn, thiếu nguồn và sai sổ. Không cộng cùng một chênh ở cả đơn lẫn lô. Không triệt tiêu hai sai lệch khác đối tượng khi tổng phiên bằng 0. |

**Đầu vào cho C07 và C08.** Tách lý do loại khỏi mẫu nhận đủ với trạng thái thực nhận một phần. Đơn hủy, nhiều lần thu hoặc nghĩa vụ hoàn có thể không có ngày đủ điều kiện tính tốc độ. Chỉ gắn “nhận một phần” khi có số phải nhận xác định, số nhận đã phân bổ dương và thấp hơn số phải nhận trên cùng nghĩa vụ. Báo số đã đến hạn, đang trong hạn, quá hạn chưa đủ, đã nhận trễ và không đủ dữ liệu. Mẫu đã nhận đủ phải ghi rõ giới hạn.

**Khi C06 chuyển phản hồi.** Phản hồi dẫn tới đề nghị xác minh hoặc đến C01 nếu có chứng từ. C02 đối chiếu theo phiên bản mới, phát hành lại căn cứ đúng phần bị ảnh hưởng. Lịch sử C14 không tự tạo `Finding`, phân bổ hay quyền đòi. Không quy toàn bộ chênh lệch cho cửa hàng con khi chỉ có nguồn cấp doanh nghiệp.

**Điều khoản dùng để tính tiền.** C02 chỉ gọi hàm tất định `resolvePolicy` của C12 S03 trên đúng `PolicySnapshot` bất biến đã công bố, theo phạm vi và mốc nghiệp vụ. C02 không hỏi [Policy Agent](c12-policy-capability-catalog.md#policy-agent), LLM hay web. Câu trả lời `PolicyAnswer` không thay điều khoản đã công bố. Nếu thiếu hoặc xung đột, vẫn hiện số quan sát được, chặn kết luận phụ thuộc và chỉ rõ căn cứ cần bổ sung. Sau khi C12 công bố, C10 dùng `PublicationReceipt` chọn đúng phạm vi và thời đoạn bị ảnh hưởng để C02 tính lại. Giữ kết quả cũ cho lần xem lịch sử.

## 5. Shared Domain Model & Data Flow

### 5.1 Data transformation

```mermaid
flowchart LR
    N[NormalizedSnapshot] --> E[EvidenceGraph + AllocationLedger]
    E --> F[ExpectedFacts]
    E --> A[ActualFacts]
    F --> D[Discrepancies]
    A --> D
    D --> C[Findings + ImpactLedger]
    C --> O[OrderState + Obligations]
    O --> M[Metrics and Outcomes]
    M --> R[FinancialStateRelease]
```

Đây là data lineage chính; release còn giữ bank classifications, VerificationTask, coverage, integrity và traces. Mỗi intermediate model có version/schema logic, không phải nhất thiết là bảng DB.

| Model | Ngữ nghĩa và field thiết yếu |
|---|---|
| `SourceRef` | source system, table, record key, merchant, snapshot provenance; composite key khi cần (GL journal_id + line_no). |
| `Fact<T>` | value hoặc null, known/unknown/assumed, verification status, refs, null_reason, assumptions, coverage scope. |
| `EvidenceGraph` | Node là record, edge gồm relation, refs, match basis, rule_id, status và candidates. Không bắt buộc graph DB. |
| `AllocationLedger` | Source layer/ref, target, signed amount, rule, lineage, residual; bảo toàn tiền ở từng layer. |
| `ExpectedFacts` | payable gross, seller basis, contract/rail, fee components, contractual net, expected date, grace, investigation basis. |
| `ActualFacts` | captured/partial/refunded gross, settlement components, confirmed bank amount, cash/COD facts, dispute events, GL/AR facts, coverage per checkpoint. |
| `Discrepancy` | scope, checkpoint, component, expected và actual cùng basis, delta, timing, refs và uncertainty. |
| `ImpactItem` | stable impact key, scope, dimension, amount/basis, cause refs, source lineage, ageing, certainty, economic group. |
| `Finding` | stable finding key/version, issue code, rule, role, catalog metadata, evidence, assumptions, impact refs, verification status, obligation refs. |
| `MoneyBasis` | `currency`, `basis` (ví dụ `customer_refund_gross`, `merchant_settlement_net`, `accounting_adjustment`), phạm vi kinh tế/kỳ và refs có thẩm quyền. Không đồng nhất gross/net hoặc nhiều kỳ chỉ vì trùng currency. |
| `Obligation` | `obligation_id` ổn định; exact sub-ref `(release_id, obligation_id)`; finding/impact refs, kind, counterparty, `amount`, `remaining` cùng `MoneyBasis`, due basis riêng, customer_money, involves_books, status và lineage. Nếu chưa có số cùng basis xác lập được, giữ unknown có reason; không cho lập action tiền bằng cách suy từ exposure hay impact đa basis. |
| `OrderState` | expectation, attributed receipt, money_state, books_state, finding refs, impact refs, verification summary. |
| `VerificationTask` | Exact sub-ref `(release_id, task_key, task_version)`; stable `task_key`, target/scope, mệnh đề phân biệt `discriminator`, `fact_window`, gaps/candidates, allowed evidence scope, dependency refs trọng yếu và reason/status. |
| `OutcomeEvaluation` | Exact sub-ref `(release_id, evaluation_id, evaluation_version)`; `ObligationOutcome[]`, provenance/read-set và correlation refs. `evaluation_id` ổn định cho cùng mục tiêu đánh giá; `evaluation_version` đổi khi nghĩa vụ liên kết, bằng chứng, amounts/basis, trạng thái hoặc correction thay đổi trọng yếu. |
| `ObligationOutcome` | Exact prior/current obligation refs và stable lineage, trạng thái, remaining và số recovered/refunded/accepted loss cùng `MoneyBasis`, evidence refs, disposition ref nếu `accepted_loss`, correction/reversal ref nếu đính chính. Gộp/tách ghi alias/supersession tường minh; lineage mơ hồ không cho auto-apply. |
| `MerchantChannelMetrics` | `metric_id`, numerator, denominator, sample size, value/unknown reason, basis, `window`, `cohort`, coverage/maturity, observed assumptions/limitations và exact release ref. IDs L2: `eligible_volume`, `effective_fee`, `settlement_duration`, `on_time_rate`, `exception_rate`, `open_exposure`, `verified_recovered`, `verified_refunded`; C08 dùng cùng ID/basis/cohort/window khi so, không ghi projected metrics vào C02. |

### 5.2 Financial Impact Model

AllocationLedger mô tả **tiền đã dịch chuyển và được phân bổ như thế nào**; ImpactLedger mô tả **chênh lệch kinh tế và nghĩa vụ phát sinh**. Hai ledger không thể thay thế nhau.

- Allocation có layer riêng: bank → settlement batch; settlement line → order/period; direct bank → order/unapplied. Không cộng các layer thành một tổng tiền nhận.
- ImpactItem có các chiều: merchant cash shortfall, merchant cash excess, customer refund gross, transit, unapplied, allocation correction, accounting adjustment. Không cộng tất cả chiều thành loss.
- Một economic discrepancy chỉ có một ImpactItem có thể aggregate; nhiều finding có thể tham chiếu cùng item. Residual chưa giải thích là một trạng thái riêng.
- `open_exposure_vnd` là projection tương thích quy ước sandbox: dương thiếu, âm thừa, 0 nếu tiền không lệch hoặc còn trong hạn theo rule. Nếu chưa đủ bằng chứng thì null/unknown hoặc provisional, không 0. Report gross shortfall và excess riêng, không dùng signed net để che lấp tiền khách.
- Gross phải hoàn có thể khác net merchant đang giữ (do phí); điều chỉnh sổ không phải exposure; không cộng cả hai chân debit/credit thành hai lần adjustment.

`money_state` kế thừa v1: `no_capture`, `in_transit`, `received`, `short`, `realized_loss`, `excess`, `unapplied`, `misallocated`, `unknown`. `books_state`: `consistent`, `pending_expected`, `mismatch`, `unknown`. Với nhiều tác động cùng tồn tại, state đơn nhất là projection có policy rõ ràng; ImpactLedger mới là nguồn đầy đủ. Trạng thái không được làm mất finding phụ.

`Obligation.kind` kế thừa v1: collect_from_partner, refund_customer, collect_from_customer, allocate_receipt, correct_books, investigate_shortfall, watch. Số tiền/chứng cứ và approval flags do C02 cung cấp; C05/C11 quyết hành động và người duyệt. Pending impact không tự biến thành nghĩa vụ chắc chắn.

## 6. Execution & Verification Lifecycle

### 6.1 Main evaluation

1. C10 nạp snapshot/policy/config/verification inputs và previous release bất biến từ các nguồn có thẩm quyền; chọn scope và as_of.
2. S05 kiểm tra evidence inputs; Coordinator lập evaluation context.
3. S01 xây evidence graph, bank labels và allocations.
4. S02/S03 xây ExpectedFacts và ActualFacts độc lập trên graph đã finalize.
5. S04 đối soát, định vị, suy luận nguyên nhân, phân rã impact, tạo state và obligations.
6. S05 tổng hợp uncertainty thành tasks, kiểm status; không chờ AI để hoàn tất run. S07 đánh giá prior obligations nếu có. S06 tổng hợp metrics đã tách uncertainty/coverage.
7. Integrity Gate kiểm toàn bộ release candidate. C10/C09 chỉ publish nguyên tử sau khi pass và base revision còn hợp lệ.

### 6.2 AI-assisted verification loop

```mermaid
sequenceDiagram
    participant O as C10 Orchestrator
    participant R as C09 Shared State
    participant E as C02 Engine / S05
    participant A as C03 AI Verification
    participant H as C04 Human Verification
    participant D as C01 Data Integration
    participant G as C11 Trust & Governance
    O->>E: evaluate(context)
    E-->>O: ReleaseCandidate and event intents
    O->>R: Commit Z3 release, pointer, receipt and outbox
    R-->>O: CommitReceipt and VerificationRequired
    alt C03 route allowed
        O->>A: Dispatch VerificationTaskBinding
        A->>A: Investigate hypotheses / retrieve scoped evidence
        A-->>O: EvidenceProposal or HumanQuestion hint
        O->>R: Commit scoped Z4a output and eligible intent
    end
    opt C04 direct route or escalation
        O->>H: Dispatch VerificationTaskBinding and optional hint
        H-->>O: Publish VerificationQuestion
        O->>R: Commit Z4b question revision
        alt New document
            H-->>O: Route DocumentSubmission
            O->>D: Normalize document
            D-->>O: Evidence ref and optional snapshot candidate
            O->>R: Commit Z1 evidence and applicable intent
            R-->>O: CommitReceipt with exact evidence ref
            O->>H: Resume with committed evidence ref
        end
        H-->>O: HumanDecision with provenance
        O->>R: Commit Z4b decision and intent
    end
    opt Standalone outcome evidence or governed disposition
        alt Outcome evidence
            D-->>O: Checked Z1 evidence candidate and event intent
            O->>R: Commit Z1 evidence and outbox
        else Governed disposition
            G-->>O: GovernedDisposition candidate
            O->>R: Commit Z9 disposition with recoverable continuation
        end
    end
    R-->>O: CommitReceipt and committed input refs
    O->>R: Load new immutable input versions
    O->>E: evaluate(new context)
    E->>E: Revalidate predicates / recompute dependent facts
    E-->>O: New release candidate or structured rejection
    O->>R: Publish if valid and current
```

- C03 có thể tìm evidence mà deterministic pass chưa sử dụng, nhưng phải trỏ tới record thật, cùng merchant, thỏa rule có thẩm quyền. Proposal không hợp lệ trả lý do như `ref_not_found`, `cross_merchant`, `amount_mismatch`, `already_allocated`, `description_only_evidence`.
- Nếu chỉ xếp hạng được ứng viên, chưa đủ bằng chứng để chọn thì giữ pending/unresolved; không dùng điểm similarity như xác suất chính xác. AI offline không block release.
- MVP chạy lại toàn bộ merchant scope với input version mới. Incremental recompute chỉ là hướng tối ưu sau khi L3 dependency/integrity được chứng minh. Không sửa release cũ tại chỗ.
- Ví dụ mô phỏng: hai đơn cùng 500.000 VND; S01 phát hiện ambiguity → S05 tạo task → C03 tìm bằng chứng phân biệt → C02 chạy lại và kiểm constraint; nếu không có bằng chứng phân biệt, C04 hỏi người. Không kết luận chỉ vì AI chọn một ứng viên.

### 6.3 Trigger, retry và historical run

Trigger: snapshot mới, policy/config thay đổi, evidence/decision mới (kể cả evidence-only và `GovernedDisposition` độc lập theo §7), ngày recheck hoặc `as_of` được yêu cầu. Retry dùng lại cùng context và base release. Historical replay chỉ đọc, không phát nghĩa vụ mới vào lifecycle hiện hành; không dùng trạng thái tương lai để suy ngược bảng final-only. Coverage lịch sử không đủ phải có `historical_unknown`.

## 7. Public Interface & Decision Authority

```text
evaluate(context: EvaluationContext) -> ReleaseCandidate | IntegrityFailure

EvaluationContext = {
  snapshot, policy, engine_config, verification_inputs, outcome_evidence_inputs[],
  as_of, merchant_scope, previous_release?,
  governance_decisions, engine_version, run_mode
}
```

Core không tự đọc DB/clock/LLM. `previous_release` và `governance_decisions` (gồm `GovernedDisposition` exact refs khi áp dụng) là input tường minh vì S07, finding versions và event diffs phụ thuộc chúng. Cùng input và phiên bản thuật toán → output canonical giống nhau. `release_id` là hash của tất cả input identities/content digests ảnh hưởng kết quả, gồm config, as_of, scope, previous_release, run_mode và engine version.

```text
FinancialStateRelease {
  release_id, as_of, merchant_scope, input_versions,
  orders[], findings[], obligations[],
  bank_lines[], allocations[], impact_items[],
  verification_tasks[], outcome_evaluations[],
  metrics, coverage, integrity, traces
}
```

Giữ các output chính của v1; `impact_items` và `input_versions` là phần bổ sung đề xuất. Schema chi tiết và backward compatibility cần đồng bộ C09. `finding_key` ổn định theo merchant/scope/scope_id/issue_code; version thay đổi khi kết luận, số tiền, nghĩa vụ hoặc mức xác minh thay đổi trọng yếu. Obligation identity không chứa amount mutable.

**[DESIGN]** (chốt theo integration review M01 / OI-03) C02 tăng `task_version` khi canonical discriminator/target, fact window, gaps/candidates, evidence scope hoặc giá trị/phiên bản dependency trọng yếu thay đổi. Cùng nội dung qua release mới giữ version; `release_id` chỉ pin đường truy vết. C09 §5 / C10 §5 ghim `VerificationTaskBinding`; C03/C04 không tự đặt version. `verification_inputs` chỉ lấy refs đã commit, loại attestation bị rút/tranh chấp khỏi tập effective nhưng giữ lịch sử; dedupe theo fact/evidence identity dù nhiều task cùng tham chiếu, C02 kiểm lại predicate và mức chứng cứ.

**[DESIGN]** (chốt theo integration review OI-01 / OI-04) Dùng input cut C09 §5, pin `as_of` riêng trong context. Replay ghim input cũ; restatement có nhãn và bộ input riêng, không tự cập nhật live. Retry cùng key/digest; CAS conflict tạo evaluation mới từ cut mới, không rebase candidate cũ. 

**[DESIGN]** (chốt theo integration review N03 / G08) `outcome_evidence_inputs[]` là lane độc lập vào S07. Mỗi phần tử gồm exact `evidence_ref` đã commit Z1, exact `binding_ref` hoặc các refs case/action/obligation đã kiểm theo loại chứng cứ, `scope`, `basis` khi predicate cần và `correlation_id`. C10 pin snapshot committed hợp lệ của cùng scope nếu intake không xuất snapshot mới; không phát `DataSnapshotReady` giả. C02 kiểm lại binding, scope, basis, lineage và predicate từ nguồn. Canonical input digest gồm cả lane này và `governance_decisions`; cùng fact/evidence identity xuất hiện ở hai lane chỉ tính một lần, không nhân đôi allocation hay outcome.

**[DESIGN]** (chốt theo integration review R-M13 / G08) C02 nhận exact `GovernedDisposition` ref/version trong `governance_decisions` từ continuation nội bộ C09 §5 do C10 drain sau commit Z9; không đợi chứng từ mới. Correlation từ evidence/disposition qua evaluation sang projection C06 giữ exact refs và lineage. C02 kiểm lại hiệu lực, exact obligation/scope/basis và phát `OutcomeVerified` chỉ khi evaluation đổi trọng yếu. Ca lệch sổ không có `Obligation` giữ loại finding, không sinh obligation giả; closure phi tài chính thuộc C06 §5, không tính recovered/refunded.

**[DESIGN]** (chốt theo integration review N05 / G03) C02 kiểm `ClaimRef` theo C03 §7 từ exact record/field, không nâng basis AI thành authoritative. Với C04 chỉ dùng typed `VerificationAnswer` đã thành effective `HumanDecision`/`Attestation`, không dùng câu trả lời thô thay nguồn.

| Predicate | Điều kiện dùng | Nếu không đạt |
|---|---|---|
| Identity / join | Same scope, exact source ref và khóa hoặc discriminator phân biệt được | `ref_not_found`, `cross_merchant`, `description_only_evidence` hoặc giữ ambiguity; không tự chọn bằng score |
| Amount / allocation / timing | Nguồn đúng field, basis và window cần thiết, không trùng allocation; attestation chỉ hỗ trợ nơi policy cho phép | Reject thiếu/lệch basis, `amount_mismatch` hoặc `already_allocated`; giữ pending nếu thiếu fact |
| Confirmation / correction | Question revision và task còn hiệu lực, evidence bắt buộc đã commit, không withdrawn/disputed | Không promote; đánh giá lại tập effective input khi có rút lời khai, không hỏi lặp cùng task nếu không đổi trọng yếu |

| Event intent | Điều kiện |
|---|---|
| `FindingsPublished` | Release đã commit; refresh/read task hiện có, case đủ điều kiện, baseline và recheck câu hỏi hiện hữu theo scope qua C10 §7. Không mở episode. |
| `VerificationRequired` | Task mới hoặc `task_version` đổi; pin exact task sub-ref, không so `release_id` hay dispatch từ `FindingsPublished`. |
| `FindingChanged` | Đổi trọng yếu so với previous release, pin exact affected refs; C10 §7 route recheck, gồm câu hỏi hiện hữu bị ảnh hưởng (V3-02). |
| `OutcomeVerified` | Evaluation thay đổi trọng yếu; mang exact `OutcomeEvaluation` sub-ref(s), kể cả partial, correction/reversal hoặc supersession. C06 dùng snapshot hiện hành, không cộng evaluation lịch sử. |

C02 tạo candidate và event intents. C09/C10 commit rồi mới phát event. Concurrent runs dùng revision/CAS hoặc cơ chế tương đương, không so độ mới bằng hash. Historical run không đổi active release hoặc phát event xử lý hiện hành.

**[DESIGN]** (chốt theo integration review N09 / V3-02) Cho recheck câu hỏi, `FindingsPublished`/`FindingChanged` pin committed release và exact affected dependency refs qua `EventEnvelope.subject_refs[]` (C09 §5), gồm ref trước đổi hoặc đã mất hiệu lực nếu có. C10 định tuyến theo các refs này; C02 không tạo episode từ event refresh và không suy materiality từ `release_id` mới.

## 8. Financial Integrity & Failure Handling

| Control | Invariant / yêu cầu |
|---|---|
| Completeness | Mỗi đơn trong scope có một OrderState; mỗi dòng sao kê một classification; unknown vẫn được biểu diễn. |
| Tenant isolation | Mọi liên kết, allocation và evidence có đúng merchant scope. |
| Signed conservation | Mỗi nguồn tiền theo layer: signed source = signed allocated + signed residual; kiểm cùng dấu và giới hạn phù hợp. Không cộng trùng layer. |
| Settlement reconciliation | Tổng signed settlement lines so với header net; lệch nguồn phải có discrepancy/residual, không phân bổ bừa. |
| No double counting | Một economic impact chỉ aggregate một lần; cash variance merchant-day chỉ tính một lần. |
| Null & timing | Null không coi là 0; capture/contract/rail/calendar quyết forecast từng field; overdue dùng đúng grace. |
| State consistency | State nhất quán với impact dimensions; với multi-effect không ép dấu tổng signed net theo một primary label. |
| Evidence & policy | Finding có refs đúng merchant, code/metadata theo catalog; record-backed không chỉ dựa description/lời người. |
| Release integrity | Deterministic output, canonical order, stable IDs, trace; không publish trạng thái trung gian. |

| Tình huống | Phản ứng |
|---|---|
| Thiếu nguồn/quarantine | Giữ facts bị ảnh hưởng ở unknown, report coverage; không kết luận thiếu tiền chỉ vì không thấy record. |
| Không có contract hoặc conflict trong cùng rail | Null/unknown với reason; báo C12; không chọn bừa. |
| Rail không xác định | Domestic assumption theo sandbox; giữ investigation basis và projection practice tách riêng. |
| Mơ hồ hoặc proposal sai | Pending/unresolved; structured reason; C03/C04 có thể bổ sung evidence. |
| Nguồn settlement/bank/GL tự lệch | Biểu diễn sai lệch nguồn an toàn; không tự chữa số. |
| Engine vi phạm invariant hoặc không thể biểu diễn an toàn | Không publish, giữ previous release và timestamp/stale status, tạo integrity incident. |
| Retry/concurrent run | Idempotency và revision check; không nhân bản finding/obligation. |

Nguồn dữ liệu có sai lệch chính là đối tượng cần phát hiện; không đồng nhất lỗi nghiệp vụ với lỗi integrity của engine. Trace per fact/order/finding phải có rule ID, input refs, expected/actual basis, giả định, candidates, quyết định, impact formula và policy/config versions; mask buyer PII khi đưa vào prompt/log/demo.

## 9. Design rationale & alternatives

| Design decision | Phương án chọn | Phương án không chọn / trade-off |
|---|---|---|
| Internal architecture | Modular monolith, typed contracts | Microservice/agent cho từng step: tăng orchestration và deployment cost, không cần với scope hiện tại. |
| Matching | Exact keys + constrained candidates + explicit residual | Fuzzy-only hoặc LLM-only: khó chứng minh, dễ ghép sai và double count. |
| Forecast/Actuals | Hai mô hình độc lập | Một bảng net tổng: mất checkpoint, khó phân biệt phí đúng với lỗi sổ hoặc thiếu tiền. |
| Diagnosis | Checkpoint localization + predicate registry | Flat if-else chỉ lấy rule thắng: dễ bỏ mất nguyên nhân độc lập. Không loại bỏ rule registry hiện tại. |
| Impact | Decomposition theo economic item | Mỗi root cause tính toàn bộ net delta: double counting khi nhiều lỗi. |
| Verification | C03 điều tra, S05 + local validator kiểm chứng | AI quyết định tiền hoặc chỉ giải thích lại report: không bảo đảm độ đúng hoặc giá trị điều tra. |
| State publication | Immutable release, full rerun MVP | Mutable shared state/incremental phức tạp: dễ hiển thị số không đồng bộ; full rerun đổi lại tốn compute nhưng đơn giản hơn. |
| Outcome | S07 riêng | Trộn xác minh evidence với theo dõi nghĩa vụ: khác input, lifecycle và authority. |

## 10. Validation & acceptance strategy

| Nhóm | Tiêu chí nghiệm thu đề xuất |
|---|---|
| Forecast | 50/50 practice rows đúng cả net và payout date, gồm ô trống; cutoff, holiday, MoMo 14/10–15/10, rail ambiguity. |
| Diagnosis | 21/21 worked examples trên trường có đáp án; kiểm gross/net và case chỉ lệch sổ. |
| Coverage | 2.400 OrderState/2.400 orders; 40 merchant có metrics; mọi bank line trong scope có nhãn. |
| Multi-cause & allocation | Fixtures fee+shipping+book error, split/merge payout, duplicate payment, refund một phần, ambiguous transfers; không trùng impact. |
| Uncertainty & AI boundary | Không xác nhận sai trên fixture có nhãn; reject cross-merchant, missing ref, description-only, already allocated; đo câu hỏi người giảm so baseline. |
| Integrity/determinism | 0 engine invariant violations; reorder records và đổi description không đổi kết luận nghiệp vụ; cùng context có output canonical giống nhau. |
| Lifecycle | Dữ liệu mô phỏng có nhãn: partial → settled, ticket đóng nhưng chưa có tiền, accepted loss không tính recovered. |
| Demo | ORD-00047, ORD-00373, ORD-02186, case đội chọn MCH-012; trace rõ nguồn → phương pháp → finding → obligation. |

Demo target kế thừa v1 [PROBE, chưa nghiệm thu]: COD ORD-00047 exposure +418.460 VND; duplicate ORD-00373 exposure −922.807 VND và gross refund 931.000 VND; ORD-02186 IN_TRANSIT, exposure 0, transit 120.990 VND; MCH-012 có ca chuyển khoản chưa đối ứng và fixture ambiguity. Không trình bày các số này như output đã test. Merchant views MCH-018/MCH-011 và channel recommendation thuộc end-to-end integration; C02 cung cấp baseline.

**Fixture tích hợp cần đạt:** late evidence, partial và final-only không dùng dữ liệu đến sau cut; release đổi ngoài task dependencies không phát `VerificationRequired`; attestation rút/tranh chấp hoặc một fact qua hai task không đếm trùng. Kiểm evidence đến trước/sau progress, partial → settled, reversal → reopened, tiền tự về trước handoff và `accepted_loss` có/không có disposition đúng scope/basis.

### Tình huống nghiệm thu bổ sung · vNext

- P42 có dự kiến 1.000.000 đ, bảng kê và ngân hàng cùng 950.000 đ. Với dòng K9 có liên kết G7, chỉ có 50.000 đ cần làm rõ, không có 50.000 đ thiếu ở ngân hàng lần thứ hai. Thiếu chi tiết thì để cấp phiên, không đẩy xuống G7.
- Khi chỉ có lời hứa bù đủ, số còn đối chiếu là 50.000 đ. Khi chứng từ bù 30.000 đ đã gắn đúng G7, số còn lại là 20.000 đ. Nếu bản ghi bị đảo, mở lại đúng phần bị đảo.
- Hai đơn có số thực nhận thấp hơn và cao hơn kỳ vọng 50.000 đ. Tổng phiên khớp, cả hai sai lệch vẫn hiện. Một đơn hủy đã nhận đúng thuần không tự thành “nhận một phần” hay “thu trùng”.

- Thêm một đề xuất đổi điều khoản K9 khi chưa công bố. Kết quả G7 giữ nguyên. Công bố bản chỉ áp dụng cho An từ kỳ sau thì không tính lại P42. Nếu sửa hồi tố có hiệu lực với P42, phát hành kết quả mới cho phần liên quan, giữ bản gốc để tái hiện và không thay dữ liệu Bình.

## 11. L3 Design Roadmap & Implementation Handoff

Cấu trúc tài liệu **đề xuất** (các file L3 chưa được tạo bởi bản L2 này):

```text
components/
  c02-financial-intelligence.md                 # L2 — tài liệu này
  c02-financial-intelligence/
    subsystem-design/
      s01-evidence-matching.md                   # L3
      s02-forecast.md
      s03-actuals.md
      s04-reconciliation-diagnosis.md
      s05-verification-control.md
      s06-financial-analytics.md
      s07-outcome-evaluation.md
    domain-model.md                              # schema/contract chi tiết
    financial-integrity.md
    validation-plan.md
    decisions/                                   # ADRs
```

Template L3: Goal → Problem decomposition → Input/Output contract → Internal architecture & algorithm map → Alternative analysis → Algorithm specification (workflow, pseudocode, decision tables, data structure) → Failure/uncertainty → Complexity → Unit/fixture/integration tests → Open decisions. Mỗi algorithm có ID ổn định theo §4, trace được requirement và test.

| Phase | Deliverable / gate |
|---|---|
| 0 | Review L2: subsystem boundaries, dependency DAG, AI loop, public interface và Impact Model với L1/C09. |
| 1 | Thiết kế L3 shared model, S01 exact linking, S02 Forecast; chạy practice set. |
| 2 | S01 candidate/allocation, S03 Actuals; kiểm conservation và coverage theo nguồn. |
| 3 | S04 Diagnosis/Impact; ưu tiên fault localization và multi-cause; worked examples và independent fixtures. |
| 4 | S05 Verification Control + phối hợp C03/C04; kiểm AI boundary và rerun. |
| 5 | S06 Analytics, Integrity Gate, atomic publication, end-to-end demo. |
| 6 | S07 outcome extension theo dependency C06; historical replay/incremental sau khi core ổn định. |

Gate integrity và trace phải được xây từ đầu cùng từng module, không đợi phase 5 mới kiểm soát. Các phase có thể song song sau khi typed contracts được review. L3 có quyền đề xuất sửa L2 nếu phát hiện dependency hoặc nghiệp vụ không đáp ứng.

## 12. Review decisions & open issues

**20/12/2026 · Bằng chứng theo nguồn thu.** C02 cung cấp `rails[].causes` theo kênh, phương thức và đối tác. Đếm riêng số đơn, số sự cố độc lập và số tiền theo từng loại ảnh hưởng. `timing` tách lần ghi Có đầu tiên, nhận đủ và chưa nhận. C13 dùng các số này để nhận diện lỗi lặp lại. [Ví dụ OnePay](../quality/vpbank-fee-comparison.md).

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** C02 tính số dư hoàn gộp và phân bổ về từng lần thu. Tách số đã hoàn, phần còn chờ và giới hạn yêu cầu mới. Khi chứng từ đổi, C06 đánh giá lại trước khi cho mở hoặc đóng hồ sơ.

### 12.1 Thay đổi kiến trúc so với v1

| Vấn đề ở v1 | Đề xuất v2 |
|---|---|
| Một flow 13 trách nhiệm trên cùng cấp độ | 7 subsystem có thuật toán con và hợp đồng riêng; tách L2 khỏi L3. |
| EvidenceGraph ↔ bank classification cycle | Pha exact linkage, remaining classification, candidates, conflict resolution, allocation hữu hạn trong S01. |
| Resolver coi nhiều rail là conflict quá sớm | Lọc effective candidates rồi resolve rail; conflict chỉ khi không xác định được điều khoản hợp lệ theo policy. |
| Receipt một số tổng; books check trộn observation và diagnosis | S03 tái dựng checkpoint facts; S04 thực hiện comparison. |
| State có trước detection/quantification | State projection sau diagnosis và ImpactLedger. |
| Rule priority dễ che lỗi đồng thời | Localize + rule registry + multi-cause resolution; primary label không thay thế financial impacts. |
| Mỗi root cause có thể dùng toàn bộ net delta | ImpactItem độc lập, economic key, residual và no-double-count. |
| Verification ở cuối flow; ambiguity rules mâu thuẫn | S05 xuyên suốt, một acceptance protocol thống nhất; C03 ngoài core, rerun với evidence mới. |
| Outcome trộn chung verification; previous release input thiếu | S07 riêng, previous_release và governance decision tường minh. |
| Hash dùng như thứ tự mới/cũ; release hash thiếu config | Hash nhận diện context; revision/CAS để publish; config/scope/base version trong identity. |
| Invariant không xử lý nguồn âm/thiếu contract | Signed conservation từng layer, fact-level null/coverage, tách discrepancy nguồn với engine integrity. |

### 12.2 Open decisions trước freeze

| ID | Nội dung | Owner / next design gate |
|---|---|---|
| O1 | Exposure ORDER_MAPPING_ERROR và quy ước đơn bị gắn nhầm | S04; Q&A BTC và fixture |
| O2 | Returned order chưa hoàn đủ, root cause mapping | S04; đối chiếu catalog |
| O3 | Phí chargeback, deadline, refund fee không hoàn | S02/S04; policy/Q&A |
| O4 | Matching window, score, margin, duplicate candidates, batch allocation | S01/S05; fixture độc lập và precision/abstention test |
| O5 | Cash forecast, rail timing khi không xác định, rounding nhiều khoản phí | S02; practice và policy verification |
| O6 | Multi-cause impact allocation, primary state/label priority, partial capture gross/net basis | S04; worked examples + multi-cause fixtures |
| O7 | **[DESIGN]** (chốt theo integration review OI-09) C02 cấp metric IDs, basis/cohort/window/coverage theo §5; C08 so và sở hữu giả định. [OPEN] Giá trị `min_sample`, eligibility ngưỡng và ageing buckets cho từng profile. | S06; đồng bộ C07/C08 |
| O8 | **[DESIGN]** (chốt theo integration review G01) Dùng mapping lineage/coverage C01 §5 và cut C09 §5; GL thiếu lịch sử là unknown, không điền 0. | C01/S03/S07; temporal fixture |
| O9 | **[DESIGN]** (chốt theo integration review G03) Exact task, `ClaimRef` và eligibility theo §7; predicate cụ thể pin descriptor C12, reviewer gate thuộc C11. | S05/C05/C11; authority contract |
| O10 | **[DESIGN]** (chốt theo integration review G08 / R-M13) Correlation chain từ evidence-only/disposition-only tới exact evaluation §5/§7 và projection C06; continuation theo C09 §5/C10 §5. | Fixture chung: tiền tự về trước handoff, partial, accepted loss không tính recovered, reversal, ticket đóng thiếu evidence, lệch sổ không obligation. |
| O11 | Quy tắc source discrepancy chưa có mã catalog; impact projection provisional | S04/S05; policy review |

### Thay đổi theo integration review

- M01 — Định nghĩa exact task sub-ref và tiêu chí đổi `task_version`.
- M03 — Gắn `MoneyBasis` có thẩm quyền với `Obligation`.
- M04 — Định nghĩa `OutcomeEvaluation`, lineage/correction và ref của `OutcomeVerified`.
- M12 — Gọi resolver C12, giữ quyền chọn rail và tính tiền ở C02.
- M13 — Chỉ phát `accepted_loss` với `GovernedDisposition` hợp lệ.
- m01 — Vẽ commit Z1/Z4 qua C10 và nhận receipt trước rerun.
- OI-01 — Pin input cut và `as_of`; tách replay/restatement.
- OI-03 — Chọn effective inputs, loại attestation bị rút và chống đếm trùng.
- OI-04 — Retry cùng key/digest; conflict đánh giá từ cut mới.
- OI-08 — Gắn kết quả với evidence/obligation/disposition refs.
- OI-09 — Xuất metric contract quan sát, không phát số giả định.

Lần 2:

- M01 — Kiểm lại exact task và source claim ở engine.
- M03 — Áp dụng `MoneyBasis` có thẩm quyền khi kiểm amount/basis.
- M04 — Giữ `OutcomeEvaluation` exact refs ở hai lane đánh giá mới.
- M06 — Tiêu thụ evidence độc lập của C01 mà không tạo snapshot giả.
- M12 — Giữ resolver C12 là nguồn duy nhất cho hiệu lực/precedence.
- M13 — Nối disposition-only đến S07 và `OutcomeVerified`.
- m01 — Vẽ commit evidence/disposition qua C10 rồi mới evaluate.
- R-M13 — Pin disposition exact ref trong `governance_decisions`.
- N03 — Thêm `outcome_evidence_inputs[]`, digest và dedupe liên lane.
- N05 — Kiểm `ClaimRef`, basis và provenance từ nguồn.
- G01 — Dẫn mapping coverage/lineage C01 và cut C09.
- G03 — Chốt eligibility/feedback cho claim và typed answer.
- G08 — Nối evidence/disposition → evaluate → case; không tính loss là recovery.
- G09 — Giữ metric quan sát, không phát hành giả định/kịch bản của C08.

Lần 3:

- M01 — Giữ exact task sub-ref/version từ Z3 cho binding C10.
- M03 — Giữ `Obligation.remaining` có `MoneyBasis`, tách due basis.
- M04 — Giữ exact `OutcomeEvaluation` sub-refs, lineage và correction.
- M12 — Giữ C12 resolve policy đã pin; C02 chọn rail và tính, không fallback khi conflict.
- M13 — Nhận exact disposition ref qua continuation nội bộ.
- m01 — Nêu đường evaluate lại qua C10 với refs đã commit, không ghi thẳng Z3.
- R-M13 — Nhận input disposition-only sau drain Z9, không đợi chứng từ mới.
- N09 — Phân biệt refresh/read task hiện có với enqueue episode mới.
- V3-02 — Pin exact affected dependency refs cho recheck câu hỏi hiện hữu.
- G08 — Nối correlation chain và fixture outcome/closure, không tạo nghĩa vụ giả.

**Lần 4 (freeze 12/12/2026):** không đổi hợp đồng; chỉ chốt version/status.

### Sửa đổi 15/12/2026 — Doanh thu theo phương thức và đối tác

`channel_baseline.daily_rails` bổ sung các tổng theo ngày đặt đơn, phương thức và đối tác. S06 ghi nhận đúng một lần cùng số doanh thu đã giới hạn theo số khách phải trả. Khi không xác định được một cặp duy nhất, giữ nhóm `unknown`. C13 lấy `stores[].sales_mix` theo kỳ của chủ cửa hàng. Tổng các nhóm phải khớp doanh thu cửa hàng. Không dùng phí, tiền hoàn hay chênh lệch để suy ngược doanh thu.

### Sửa đổi 15/12/2026 · vNext

[Detection · DET-01 đến DET-03](#detection-vnext) · Bổ sung yêu cầu phát hành bằng chứng, mốc, phân bổ và mẫu số cho C03, C05, C06, C07, C08, C13 và C14. Giữ nguyên doanh thu theo phương thức và đối tác của bản ngày 15/12.

**Policy Agent · vNext 15/12/2026.** §4 và §10 giữ C02 tất định, chỉ đánh giá lại theo phiên bản C12 đã công bố và phạm vi C10 xác định.

### Sửa đổi 17/12/2026 — Kiểm tra đề xuất trước khi duyệt

C02 kiểm giới hạn số tiền có thể đề nghị hoàn trên một đơn cho C05 khi bật kiểm tra lần cuối. Thiếu độ phủ, mã giao dịch thu trùng hoặc thiếu mã để phân biệt lần thu, yêu cầu hoàn đang chờ và số đề nghị vượt phần còn có thể hoàn được chuyển thành lý do giữ phiếu. Phép kiểm chỉ đọc, không thay số trên nghĩa vụ hoặc tạo phiếu thay thế. [Phạm vi và kiểm thử](../reviews/finora-2026-12-17/live-results.md).

### Sửa đổi 17/12/2026 · Đối soát lần thu, lần hoàn và lô chuyển tiền

Phiên bản `c02-core-0.2.0` áp dụng cho bản chạy localhost. M1 tính tất định trên dữ liệu đã nhập. C05 và bước kiểm cuối đọc cùng một phép tính.

**Tiền khách.** Trong một cửa hàng, khóa của một lần thu là cặp `provider_code` và `provider_txn_id`. Với lần hoàn, lấy nhà cung cấp từ giao dịch gốc và đối chiếu `provider_refund_id`. Giữ liên kết tới thông báo lặp. Hai thông báo mâu thuẫn về tiền, đơn, giao dịch gốc hoặc trạng thái kết thúc phải được xác minh. Một giao dịch đã hoàn tất thay thế thông báo đang chờ cùng mã. Lần hoàn thất bại không làm giảm nợ.

M1 phân bổ các lần thu thành công theo thời điểm vào phần chưa trả của hóa đơn. Đơn hủy có giá trị cần thu bằng 0. Tính phí xử lý theo từng giao dịch thanh toán hợp lệ và ghi mốc của từng giao dịch trong `ExpectedFacts.capture_schedule`. Các khoản theo hóa đơn chỉ tính một lần. Chỉ khấu trừ hoàn thành công đúng lần thu có phần thừa. Dòng trừ hoàn trên bảng kê dùng để kiểm tra và không trừ lần thứ hai. Nếu chứng từ này mâu thuẫn với kết quả hoàn, phải kiểm tra trước khi lập phiếu.

| Trường | Ý nghĩa |
|---|---|
| `OrderState.refund_balance` | Lưu cả khoản đã hoàn đủ. Khi thiếu căn cứ, trạng thái là `unverified`, các số chưa xác định để trống và trần lập mới bằng 0. |
| `Obligation.original_vnd`, `settled_vnd`, `pending_vnd` | Tiền gốc phải trả khách, đã hoàn thành công, đang chờ. Phí thanh toán do bên bán chịu được theo dõi riêng. |
| `Obligation.amount_vnd` | Còn phải hoàn bằng tiền gốc trừ phần đã hoàn thành công. Hết nghĩa vụ thì không sinh phiếu hoàn. |
| `Obligation.max_new_request_vnd` | Có lệnh đang chờ thì trần bằng 0. Khi chứng từ đầy đủ và không có lệnh chờ, trần bằng phần còn phải hoàn. |
| `Obligation.version`, `Finding.details.refund_allocations` | Phiên bản thay đổi khi trạng thái hoặc bằng chứng thay đổi. Mỗi dòng phân bổ chỉ rõ lần thu, lần hoàn và số còn mở. |

**Lô chuyển tiền.** Cùng một tham chiếu ngân hàng thuộc duy nhất một lô và tài khoản phù hợp thì cộng tất cả biến động có dấu. Khi tham chiếu thuộc nhiều lô, giữ lại để xác minh. Lô đã quyết toán, có chi tiết cộng đúng 0, tiêu đề 0 và không có tham chiếu chuyển tiền được ghi nhận là bù trừ đủ. So riêng hai chặng trong `Finding.details` cấp `settlement`.

| Mã | Số tiền có dấu | Phạm vi |
|---|---|---|
| `ENG_BATCH_HEADER_GAP` | Tổng chi tiết trừ tiêu đề | Giữ ở lô, truy các đơn liên quan bằng `order_ids`. |
| `ENG_BATCH_BANK_GAP` | Tiêu đề trừ tổng sao kê có dấu | Giữ ở lô. Khi có nhiều đơn và chưa thể phân bổ, tiền nhận từng đơn để trống. |
| `ENG_PAYOUT_REVERSAL` | Tiền đã chuyển và bị đảo hết | Chỉ gắn vào đơn khi toàn bộ lô thuộc đúng một đơn. Khoản chuyển bù cùng tham chiếu được cộng lại. |

Hai chênh lệch trái dấu đều được giữ lại. Các nghĩa vụ `verify_settlement` phục vụ xác minh. Phần trợ giá thiếu có chênh lệch và nhiệm vụ xác minh riêng. Quỹ dùng số đếm trừ số dự kiến, giữ cột chênh do nguồn báo để so sánh. Cặp bút toán gắn sai đơn liên kết chung một nghĩa vụ `correct_books` theo giao dịch gốc.

**Giới hạn áp dụng.** Thứ tự phân bổ theo thời điểm, khóa giao dịch theo nhà cung cấp và cách nhận biết lô bù trừ 0 là các giả định của nguồn CSV hiện tại. Cần xác nhận lại với đối tác khi đưa vào nguồn khác. Tệp chưa chứng minh được một lần hoàn bị đảo thì yêu cầu xác minh. Xem [kiểm thử phần tiền và các biến thể](../../tests/backend/financial_intelligence/test_customer_and_settlement.py).

## 13. Sources & review limitations

- `c02-financial-intelligence.md` v1.0: yêu cầu, thuật toán dự kiến, domain contracts, invariants, validation và demo targets. Giữ bản gốc làm nguồn L3; bản v2 không thay thế các business rule chi tiết chưa được thiết kế lại.
- Case chính thức §5.1–5.2, §6.2–6.4, §7, §9, Appendix A: phạm vi bắt buộc, phương pháp đội tự chọn, user protections, thứ bậc nguồn và hợp đồng payout.
- `reconciliation-rules.md`, `data-dictionary.md`, `root_causes.csv`, `worked_examples.md`, `practice_t2_payouts.csv`, `FOR_TEAMS.md`: quy ước dữ liệu và acceptance fixtures.
- `finora-system-overview.md` và `CLAUDE.md` là nguồn L0–L1; `reviews/integration-review-v1.md` … `-v4.md` là lịch sử quyết định tích hợp; trạng thái chốt ở `_freeze-record.md`. Chưa đối chiếu clarifications log. S01–S07, algorithm IDs và invariants là thiết kế, không phải yêu cầu nguyên văn của BTC hay kết quả nghiệm thu.
