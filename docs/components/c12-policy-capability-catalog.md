# C12 — Policy & Capability Catalog

**Finora · Hack4Biz S1 · Round 2 · Topic 2**  
**Version:** 1.4 · 13/12/2026 — L2 freeze + sửa đổi vai trò và C14 (§12)
**Level:** L2 — Component Architecture  
**Status:** Đã chốt L2 (freeze 12/12/2026) theo integration review lần 1–4; chưa triển khai, chưa nghiệm thu bằng fixture liên component.  
**Parent:** `finora-system-overview.md` (§5, §9–§12, §14, §16–§18); `docs/components/c02-financial-intelligence.md` (§4, S01–S05; §5–§8).

## 0. Phạm vi tài liệu

C12 cung cấp chính sách và năng lực có nguồn, phiên bản và hiệu lực. Tài liệu đặc tả cách đưa thay đổi vào catalog, chọn đúng bản cho từng mục đích và chặn kết luận phụ thuộc policy không đáng tin cậy.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora | Ai cấp policy, ai dùng policy và ai có quyền quyết định? |
| **L2 — Component Architecture** | **C12 và các subsystem** | **Nạp, kiểm, phát hành và truy xuất policy như thế nào?** |
| L3 — Subsystem & Algorithm Design | Resolver, capability matrix, release gates | Phép kiểm, định dạng và quy tắc xung đột cụ thể là gì? |
| L4 — Implementation | Code, schema, fixtures, tests | Hiện thực và chạy bằng công nghệ nào? |

- **[BTC]**: Ràng buộc đề bài; thứ tự theo Case §9: clarifications log công bố > Case > data package.
- **[DATA]**: Dữ liệu, quy ước và hồ sơ tham chiếu trong gói BTC; không mặc nhiên là luật thị trường.
- **[DESIGN]**: Phương án đề xuất của đội; áp dụng cho các hợp đồng mới trong tài liệu này.
- **[OPEN]**: Điểm cần chốt hoặc đồng bộ trước khi freeze.
- **[PROBE]**: Quan sát kiểm tra giới hạn; không thay cho acceptance test.

## 1. Component Overview

### 1.1 Goal

1. **Understand:** Điều khoản nào áp dụng cho merchant, provider, method và rail tại thời điểm nghiệp vụ? Theo lịch nào, và có truy về dòng nguồn không?
2. **Resolve:** Hành động nào có thể xem xét cho nghĩa vụ đã xác lập? Cần điều kiện, chứng cứ và lớp duyệt nào? Tool nào phù hợp với task?
3. **Optimize:** Năng lực và hồ sơ dịch vụ nào phù hợp để C07/C08 đánh giá? Đâu là thông tin có nguồn, đâu là thông số chưa biết?
4. **Reproduce:** Có đọc lại đúng bộ policy đã dùng cho run cũ mà không áp điều khoản công bố sau đó không?

### 1.2 Responsibility & boundary

| Trong C12 | Ngoài C12 |
|---|---|
| Phát hành `PolicySnapshot` và cung cấp `AllowedCapabilities` có scope, hiệu lực và provenance | C09 cung cấp views/history và tham chiếu đã pin; không làm chủ nội dung policy |
| Cấp điều khoản, lịch, SLA, payout/matching rules, chart mapping, taxonomy và detection descriptors | C01 chuẩn hóa nguồn; C02 match, tính tiền, kiểm chứng, phát hành `FinancialStateRelease`, `Finding`, `Obligation` |
| Khai báo tool, action, strategy, service profile và yêu cầu kiểm soát | C03 điều tra; C05 chọn hành động; C07 đề xuất chiến lược; C08 sở hữu assumptions và scenario |
| Kiểm nguồn, validity, conflicts và điều kiện phát hành | C11 kiểm quyền, consent, audit, người duyệt và approval binding; C10 điều phối; C06 quản case/handoff |

C12 không có UI riêng, không Bank Console. Kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định; hai UI theo C13 §1.4 (overview v1.2 §2); quản trị catalog là trách nhiệm kiểm soát cấu hình, không phải persona sản phẩm mới. Code xác lập sự thật tài chính, AI đề xuất, engine kiểm chứng; người có thẩm quyền duyệt và thực thi bên ngoài Finora. C02 chỉ phát hành baseline quan sát; assumptions và kịch bản thuộc C08.

### 1.3 Design principles

- **Profile, không hard-code:** BTC là profile có nguồn và là acceptance suite; core không rẽ nhánh theo mã đơn, wording hay thứ tự dòng.
- **Immutable & effective-dated:** pin bản phát hành; tách hiệu lực nghiệp vụ khỏi thời điểm hệ thống biết/phát hành policy.
- **Fail closed theo dependency:** không đổi thiếu thành 0/default; không dùng thứ tự nạp hay `latest` để dập conflict.
- **Catalog không cấp quyền:** descriptor là trần khả năng; C11 kiểm principal, scope, purpose và phiên bản khi dùng.
- **Declared capability, verified implementation:** trỏ tới implementation đã review/test; không chạy code hoặc prompt lấy từ reference files.

## 2. Component context

```mermaid
flowchart LR
    SRC["Case, reference inputs và nguồn có ngày"] --> CAT["C12 Policy & Capability Catalog"]
    INT["C01 Data Integration"] -->|"Reference inputs có provenance"| CAT
    GOV["C11 Trust & Governance"] -->|"Quyết định quyền và audit"| CAT
    CAT -->|"PolicySnapshot và capability refs"| ORC["C10 Workflow Orchestrator"]
    CAT -->|"Policy và capability gates"| GOV
    ORC -->|"Pin refs và scope"| STA["C09 Shared Financial & Merchant State"]
    ORC -->|"EvaluationContext.policy"| ENG["C02 Financial Intelligence"]
    ORC -->|"Tool và action descriptors"| RES["C03/C04 · C05/C06"]
    ORC -->|"Strategy và service profiles"| OPT["C07/C08 · Optimize"]
```

| Quan hệ | Consume / provide | Biên quyền |
|---|---|---|
| Upstream — C01 | Consume reference inputs có provenance | Raw refs chưa phải policy đã duyệt; C01 giữ `NormalizedDataSnapshot` và `CoverageReport` |
| Hai chiều — C11 | Consume quyết định kiểm quyền phát hành; cung cấp tool/action/approval/consent/privacy policy | Candidate không được tự cấp quyền kích hoạt chính nó |
| Downstream — C02 | Cấp `PolicySnapshot` cho `EvaluationContext.policy` | C02 chọn rail từ evidence, áp rule và kiểm kết luận; không đọc policy mutable khi evaluate |
| Downstream — C03/C04 | C03 consume tool descriptors; C04 consume routing/question policy nếu có **[OPEN]** | `VerificationTask` thuộc C02; C02 kiểm proposal cho financial truth |
| Downstream — C05/C06 | C05 consume action catalog; C06 consume policy refs và review basis đã pin | C05 chọn phương án, C06 quản lifecycle; C12 không duyệt/handoff |
| Downstream — C07/C08 | C07 consume strategy catalog; C08 consume capability và service profile refs | C08 tính feasibility, trade-offs và `VPBankComparison`; C12 không xếp hạng |
| Downstream — C09/C10 | Provide immutable refs, impact scope và diagnostics | C10 pin/recheck; không ghi vùng của component khác hay thêm event mặc định |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

Tách **nguồn nói gì** (raw/lineage), **policy nào được dùng** (scope, thời gian, phát hành) và **consumer được làm gì** (descriptor, runtime gate). Đúng schema chưa đủ nếu thiếu validator hoặc còn điều khoản cạnh tranh.

S01 chuẩn hóa nguồn; S02/S04/S05 tạo typed records; S03 kiểm applicability/consistency; S06 kiểm revision, quyền và phát hành. Resolver đọc bản đã phát hành bằng ref; draft chỉ dùng trong luồng review/test cô lập.

### 3.2 Architecture overview

```mermaid
flowchart TD
    SRC["Nguồn và change request"] --> S01["S01 Source & Profile Intake"]
    S01 --> S02["S02 Financial Policy Registry"]
    S01 --> S04["S04 Tool & Recovery Catalog"]
    S01 --> S05["S05 Strategy & Service Profiles"]
    S02 --> S03["S03 Temporal Resolution & Conflict Control"]
    S04 --> S03
    S05 --> S03
    S03 --> S06["S06 Change Control & Publication"]
    S03 --> DIAG["Scoped diagnostics"]
    GOV["C11 Authorization và audit"] --> S06
    S06 --> SNAP["Immutable PolicySnapshot"]
    SNAP --> VIEW["S03 Scoped effective view"]
    VIEW --> OUT["Policy inputs và AllowedCapabilities"]
```

### 3.3 Ownership & interaction contracts

| Subsystem | Input | Output & authority | Không làm |
|---|---|---|---|
| S01 | Artifact/dòng nguồn, provenance, change request | Chuẩn hóa candidate theo profile; diagnostics nhập | Không coi input là điều khoản đã giải conflict |
| S02 | Contract, calendar, SLA, payout/matching, chart/root causes | Typed financial policy và detection bindings | Không match, tính tiền hay gán nguyên nhân |
| S03 | Candidate hoặc snapshot đã pin, scope, time basis | Effective entries/rails; `Missing`/`Conflict` theo dependency | Không chọn rail bằng số tiền, cấp quyền hay fallback ngầm |
| S04 | Tool/action definitions, verifier refs, governance policy | Descriptor, evidence/approval class và constraints | Không gọi tool, duyệt hay thực thi action |
| S05 | Strategy definition, nguồn hồ sơ, eligibility | Strategy/service descriptors và known/unknown | Không đặt assumptions, xếp hạng hay mô phỏng |
| S06 | Candidate, test evidence, quyết định quyền, base revision | Snapshot, activation revision, change/impact metadata | Không ghi `ApprovalRecord`, `Finding` hay plan |

## 4. Subsystem & Algorithm Strategy

### S01 — Source & Profile Intake

**Vấn đề:** Cùng tên provider có thể chỉ hợp đồng giả lập, hồ sơ công khai hoặc báo giá riêng. Một bảng “giá hiện tại” làm mất nguồn, sai scope và ghi đè điều khoản.

| Bước | Phương pháp đề xuất |
|---|---|
| A01.1 Source registration | Ghi artifact/digest, issuer, version/date, vị trí dòng/trường, lúc tiếp nhận, scope và purpose. ID nguồn dùng truy vết, không là predicate tài chính. |
| A01.2 Typed mappings | Giữ integer VND, bps, local date, cutoff và business days; phân biệt null, zero, không áp dụng và invalid. |
| A01.3 Profile isolation | Tách BTC, `market configuration` và quote scoped; không merge tự động. Market/service profile không sửa quan sát sandbox. |
| A01.4 Authority check | Precedence theo field, profile và purpose; chỉ override khi nguồn có thẩm quyền bao phủ cùng rule, có diff, lý do và test. Cùng cấp mà mâu thuẫn thì chặn scope liên quan. |

**Cân nhắc:** Parse trực tiếp mỗi run đơn giản nhưng khó pin semantics. Giữ raw refs và compile typed records để review/replay. Có thể dedupe artifact trùng digest nhưng giữ lineage; không gộp hai scope chỉ vì payload giống. **[OPEN]** Handoff C01 và cách tiếp nhận clarifications log; không suy diễn nội dung log chưa đối chiếu.

### S02 — Financial Policy Registry

**Vấn đề:** Tái lập quyền lợi và hạn đúng hợp đồng mà không chuyển ownership phép tính từ C02 sang catalog.

| Family | Nội dung phát hành và semantics theo profile BTC |
|---|---|
| Contract terms **[BTC][DATA]** | `merchant_provider_contracts.csv`: merchant/provider/method/rail, ngày hiệu lực, `percent_bps`, `fixed_fee_vnd`, `commission_bps`, `payment_fee_bps`, `withholding_bps`, `sla_business_days`, `cutoff_hour`; không thay bằng phí quan sát. |
| Calendar, cutoff & SLA **[BTC][DATA]** | `Asia/Ho_Chi_Minh`, chốt `02/12/2026 23:59:59`, T2–T6 trừ `02/09/2026`; tại/sau cutoff hoặc ngoài ngày làm việc → ngày làm việc kế tiếp rồi cộng SLA. Giữ cutoff `24` nghĩa hết ngày local, không parse thành timestamp giao dịch. Contract quy định SLA/cutoff; `sla_policies.csv` bổ sung grace và đối chiếu tham chiếu, không ghi đè contract. Quá hạn khi ngày chốt **sau** ngày payout cộng 1 business day. |
| Payout rules **[BTC]** | Bind Appendix A: seller basis = GMV − giảm giá merchant; net = seller basis + trợ giá sàn + ship khách trả − processing fee − commission − payout deduction − ship merchant. Processing theo số khách trả (`percent_bps`, `payment_fee_bps` với sàn) và phí cố định; commission/deduction trên seller basis; làm tròn phí đến VND. `withholding_bps = 150` ở hợp đồng sandbox tương ứng, không là thuế suất. |
| Rail, capture & COD **[BTC]** | Cấp candidates theo rail; C02 đối chiếu phí thực thu trên payout/payment; domestic fallback có cờ assumption khi không xác định rail theo Appendix A/C02. Không ngày payout nếu không có capture thành công hoặc COD chưa xác nhận thu. COD dùng order time, SLA 7 business days, claim net sau phí hãng. Cash không giả định payout ngân hàng. |
| Matching policy **[DESIGN][DATA]** | Versioned source-key relations, normalization, precedence/constraints và tolerance có rationale: `bank_reference` ↔ `end_to_end_id`, `provider_txn_id`, trim `channel_order_ref`, ưu tiên gateway ref khi xung đột OMS theo C02. Không ghép chỉ bằng amount equality hoặc dàn adjustment không có order ref xuống đơn. |
| Root causes & chart **[BTC][DATA]** | `root_causes.csv` là taxonomy/mapping, có `is_exception`, `loss_stage`, `default_owner`; `NONE`/`IN_TRANSIT` không mở case theo catalog. `chart_of_accounts.csv` cấp mã/tên; mapping sang vai trò kế toán có nguồn/phiên bản, không suy từ tên. `default_owner` không là identity hay approval. |
| Detection capability **[DESIGN]** | Bind ID/version → C02 implementation, input schema, evidence prerequisites, scope, params, taxonomy mapping, verifier và fixtures. Thiếu predicate/validator tương thích thì không bật. C02 vẫn quyết `Finding`, impact, `Obligation` và uncertainty. |

**Cân nhắc:** Dùng rule/algorithm refs có phiên bản và typed params thay DSL tổng quát. Mapping thiếu không suy từ `description`, `rule_vi`, `notes` hay `default_action_vi`; lịch chỉ dùng trong coverage công bố. **[OPEN]** C02 chốt rounding nhiều thành phần, tie rail, cash projection, fallback timestamp, tolerance và account roles ở L3.

### S03 — Temporal Resolution & Conflict Control

**Vấn đề:** Một `as_of` có thể xét giao dịch trước/sau đổi phí; hai rail hợp lệ không đồng nghĩa hai điều khoản mâu thuẫn.

1. Kiểm scope, profile và `snapshot_ref` được pin; không lookup `latest` từng record. C12 resolve thuần theo basis yêu cầu: ngày giao dịch C02 cấp cho contract, mốc sử dụng cho action/tool, ngày tham chiếu scenario cho service profile. Không gọi clock/DB trong resolver.
2. Chuẩn hóa `effective_to` inclusive của BTC thành cận trên loại trừ của ngày kế tiếp trong local calendar. Rỗng là không có cận cuối theo nguồn. Dùng `[from, to)`; không trộn date và instant thiếu timezone.
3. Áp dụng precedence có nguồn đã công bố trong `PolicySnapshot` theo từng family; sau khi loại bản không hiệu lực, kiểm uniqueness theo full key gồm rail. Không có precedence hợp lệ giữa điều khoản cạnh tranh → `Conflict`. Rails khác nhau là tập ứng viên; C02 chọn bằng chứng, không chạy resolver thứ hai.
4. Kiểm xung đột liên family: lịch/đơn vị không tương thích, binding lệch schema, action definitions cạnh tranh, policy thấp hơn BTC floor. Giá trị tham chiếu khác nhưng không có quyền ghi đè là diagnostic; conflict thực sự là điều khoản hữu hiệu cạnh tranh không có precedence hợp lệ hoặc ràng buộc không thể đồng thời thỏa.
5. Trả `Resolved`, `Missing` hoặc `Conflict` theo dependency, kèm phạm vi/thời đoạn, lý do và source refs đã lọc quyền. Không chọn dòng đầu, bản nhập mới nhất, giá thấp nhất hay giá trị AI đoán.

**Cân nhắc:** Ưu tiên theo độ cụ thể chỉ hợp lệ nếu hierarchy được công bố và test theo family. Kiểm intervals ở release gate dù chưa có giao dịch; kiểm read gate theo dependency và basis. MoMo `14/10/2026` còn bản cũ, `15/10/2026` sang bản mới **[DATA]**, không chọn theo ngày ingest/payout. **[OPEN]** Coverage windows, slice keys và sửa hồi tố (§6, §12).

### S04 — Tool & Recovery Catalog

**Vấn đề:** Agent cần biết lựa chọn hợp lệ nhưng không được biến danh mục thành quyền gọi tùy ý, luật phán quyết hoặc công cụ thực thi.

| Descriptor | Fields/bindings tối thiểu | Consumer có quyền quyết định |
|---|---|---|
| AI Verification Tool | ID/version, operation/purpose, task kinds, typed input/output, allowed evidence domains và projection, scope, cost/budget hints, verifier ref | C03 chọn tool trong vòng điều tra có budget; C11 kiểm invocation/egress; C02 kiểm proposal |
| Recovery Capability | Obligation kinds, applicability/contraindications, counterparty/owner role, evidence checklist, amount basis ref, tác động sổ, approval class, handoff type, verifier ref | C05 chọn và soạn phương án; C11 validate/approve gate; C06 giữ version và handoff |
| Governance policy | Scope/purpose matrix, approval floor, PII/consent constraints, audit obligations, template refs | C11 thực thi kiểm soát, lưu approval/consent/audit; C12 không ghi các records đó |

**[DESIGN]** Tool candidates cho C03: đọc refs trong `VerificationTask`, truy vết payout/bank, đọc chứng từ đã minimize đúng merchant; dùng structured refs, không raw query/export tùy ý. C05/C07 chỉ dùng tool đọc/soạn/tính đã đăng ký đúng mục đích. `AllowedCapabilities` là giao giữa catalog hiệu lực, implementation tương thích, task/purpose và grant từ C11; C11 tái kiểm tại runtime. Không có tool ghi policy, duyệt, hoàn tiền, ghi sổ, gửi claim hay export trái phép. Thiếu tool/AI không ngăn C02 chạy core; C03/C04 hoặc C05/C07 dùng fallback có nhãn theo overview §12, §16.

| Action family minh họa **[DESIGN]** | Điều kiện / required evidence, không phải chọn mặc định theo root cause | Approval class tối thiểu **[BTC]** |
|---|---|---|
| Refund customer | Consume `Obligation` hoàn khách và remaining có chứng cứ capture/refund; kiểm không trùng refund, tách gross của khách khỏi net merchant; chặn khi chưa đủ verification/evidence | Theo gate C11 §4 S03 |
| Claim provider / COD | Consume obligation còn mở, contract/due basis và proof theo đối tác (capture/COD, payout, bank refs); COD net sau phí; không claim khoản còn trong hạn chỉ vì chưa thấy tiền | Named; dual theo cùng floor |
| Correct books / allocate receipt | Consume finding/obligation và chứng từ + account mapping; phân biệt sửa sổ với liên kết nội bộ không thay sổ | Đổi sổ luôn dual, kể cả cash exposure bằng 0 |
| Watch / request evidence | Thiếu chứng cứ hoặc trong hạn; lý do, owner và mốc xem lại nếu biết; không tạo financial handoff | Không tạo approval giả cho theo dõi/xác minh thuần túy |

**Approval floor.** C11 §4 S03 là định nghĩa duy nhất; descriptor cấp tiêu chí nhóm, effects và eligibility, không quyết số người duyệt hay quyền bàn giao. Ưu tiên tiền khách theo Case §6.2, không bỏ qua verification/approval. Strategy handoff chịu kiểm soát bị khóa trong MVP.

**Cân nhắc:** Bảng `root cause → action` có thể dùng làm fallback mẫu, không đủ cho partial, nhiều nghĩa vụ, đã hoàn tiền một phần hoặc no-action. Descriptor phải biểu diễn guard và lý do không áp dụng. Grouping và approval theo descriptor/§4 S04 và C11 §4 S03. [OPEN] Evidence predicates, tool schemas và verifier bindings theo capability. Vòng agent và eval thuộc consumer.

**[DESIGN]** (chốt theo integration review N06 / G02 / G07 / V3-01) Dùng một descriptor versioned cấp bởi C12: capability/rule identity, scope, effective interval, source/authority refs, evidence predicates và typed input/validator refs, permitted book effects, grouping criteria (cùng đích, loại yêu cầu, scope không thể thực hiện độc lập) và predicate xác định `line_kind`. Descriptor cấp rules cho `monetary` (`line_id` từ obligation + slice nếu có, allowed `MoneyBasis`/currency và allocation/slice evidence) hoặc `non_monetary` (`line_id` ổn định theo capability và subject/scope được tác động, exact `subject_refs[]`/`evidence_refs[]`, `book_effect`; không đòi nghĩa vụ hay basis giả). Không định danh theo amount hiển thị/version mới hoặc tạo hai IDs cho cùng allocation/subject-action. Descriptor cũng khai báo `action_family` và alias của identity `non_monetary` để C06 dùng làm khóa chống trùng chéo case/bản (chốt theo integration review V4-02). C05 author manifest §5; C11 §4 S03 kiểm và tính gate. `AllowedCapabilities` lọc eligibility/provenance, không cấp quyền. C12 resolve/publish; C11 cấp runtime grant; C10 route recheck, không tự đổi grant hay giá trị tài chính.

### S05 — Strategy & Service Profiles

**Vấn đề:** Dùng được hồ sơ tham chiếu để đề xuất mà không trình bày thông số chưa biết như báo giá hay điều khoản thật.

| Nhóm | Phương pháp đề xuất |
|---|---|
| Strategy catalog | ID/version, mục tiêu, segment/kênh, input schema, constraints, facts cần có, simulator/validator ref, consent requirement nếu có, action family refs. Ví dụ: giữ/đổi provider, thêm/bớt kênh, QR động per order. |
| Service profile | Service/version, source/date, scope/segment, rails/fit, fee/SLA/eligibility/reconciliation access theo từng field; validity/độ tươi chưa biết thì ghi rõ. Quote riêng phải đúng tenant và điều kiện. |
| VPBank snapshot **[DATA]** | Nguồn `docs/vpbank-merchant-services-snapshot.md` trong gói BTC, BTC ghi đọc **07/12/2026**. MerchantQR (QR/chuyển khoản), POS/SmartPOS (thẻ tại quầy), SoftPOS (tap-to-phone), EcomPay (gateway online) là ứng viên theo fit. Mapping sandbox chỉ minh họa, không phải giao dịch VPBank. |
| Comparison gate **[BTC]** | Case §6.3: khi khuyến nghị kênh dùng/giữ giải pháp ngoài VPBank, nêu dịch vụ VPBank gần nhất, trade-offs và điều kiện tốt hơn; không bắt buộc cho action theo đơn. Không dùng sandbox để điền fee/SLA, điều kiện đăng ký hay quyền truy cập dữ liệu đối soát. |

C12 cấp capability/profile refs; C07 chọn candidate và C08 đánh giá so sánh, ghi assumptions hoặc `unknown`. Không ưu tiên VPBank vô điều kiện, không tuyên bố tích hợp/báo giá hiện hành. Ngày quan sát hồ sơ không phải ngày hiệu lực biểu phí và không dùng suy ngược cho C02 tại sandbox `as_of`.

**[DESIGN]** (chốt theo integration review G09) Pin profile version và provenance theo từng field, effective interval, scope/eligibility và fee/SLA basis. Quote chỉ ưu tiên cho đúng merchant/use, điều kiện, basis và kỳ hiệu lực; không trộn field trái basis hay thay quote thiếu bằng sandbox. Public profile có thể hỗ trợ qualitative fit, không xác nhận giá/eligibility; thiếu hoặc conflict giữ `unknown` và reason. C08 sở hữu kết quả fit/so sánh và assumptions. [OPEN] Hồ sơ/báo giá thật và fit mapping từng service trước pilot.

### S06 — Change Control & Publication

**Vấn đề:** Thay một điều khoản có thể làm đổi financial results, eligibility hoặc approval path. Không để một run thấy nửa bản mới nửa bản cũ.

| Gate | Điều kiện qua gate |
|---|---|
| G1 — Attribution | Nguồn/trường, lý do, scope/thời gian, version/digest, diff và supersedes; người đề xuất có quyền |
| G2 — Integrity | Schema/mapping/compatibility hợp lệ; không còn conflict trong scope phát hành; dependencies đầy đủ hoặc optional unknown biểu diễn được; không nới BTC floor |
| G3 — Regression | Fixtures độc lập + BTC cases đã map, security/governance negative tests, diff kết quả liên quan, test report gắn exact candidate digest |
| G4 — Authorization | Người có thẩm quyền review exact diff/digest và cho phép qua C11. Draft không cấp quyền cho reviewer; không AI sửa, duyệt hoặc promote |
| G5 — Activation | Kiểm base revision; publish snapshot và activation metadata nguyên tử trong scope; audit provenance và change set; C10 recheck dependencies |

**Cân nhắc:** Không sửa inplace. Tách immutable release và activation; rollback nội dung hợp lệ qua revision mới, kiểm quyền và regression tương ứng. Không khôi phục rule đã thu hồi hoặc consent/approval hết hiệu lực. **[OPEN]** Quyền quản trị/bootstrap, separation of duties, retention và suspend khẩn cấp cần C11/C09/C10 chốt. Quản trị catalog khác approval nghiệp vụ.

### S07 — Knowledge Alert Parameters

Ngưỡng cảnh báo của C14 (vấn đề lặp lại: số case và cửa sổ ngày; rủi ro tập trung: cỡ mẫu tối thiểu và phương pháp khoảng tin cậy; sự cố lớn: số tiền) là tham số có phiên bản, nguồn và lý do trong C12. PolicySnapshot mới chạm `subject` của tri thức → C14 đánh `expired` (C14 §4 S03). C12 không lưu tri thức.

## 5. Shared Domain Model & Data Flow

### 5.1 Domain model

| Model | Semantics và fields thiết yếu **[DESIGN]** |
|---|---|
| `PolicySourceRef` | Artifact digest/version, row/section/field locator, issuer, source/as-of date, ingested_at, scope và authority. |
| `PolicyEntry` | Stable semantic key + immutable version, family, profile, scope, effective interval, typed payload, source refs, precedence/rationale và dependency refs. |
| `PolicySnapshot` (`PolicySnapshot` trong C02) | Ref/digest, profile/scope, base ref, entry versions, mapping/schema/implementation bindings, published_at, coverage. Bất biến; không chứa `FinancialStateRelease`. |
| `PolicyQuery` / effective view | Snapshot ref, authorized scope/purpose, family/key, time basis; trả status và selected entry refs hoặc scoped diagnostics. |
| `AllowedCapabilities` | Projection theo snapshot, effective time, task/purpose và grant; descriptor refs, constraints và reason codes. Không là token quyền hay thay live check. |
| `ServiceProfileRef` | Ref/version tới hồ sơ và field-level source/validity. Trường vắng giữ unknown; assumption ref thuộc C08, không là nguồn fact C12. |
| `PolicyChangeSet` | Candidate digest, base revision, affected families/scopes/intervals, source diffs, test evidence và C11 decision/audit refs; không sao chép approval/consent. |

### 5.2 Hai trục thời gian và state transitions

- **Business time:** `effective_from/to` trả lời áp dụng khi nào; snapshot có thể giữ nhiều phiên bản liên tiếp của cùng điều khoản.
- **Publication time:** `published_at` và activation revision cho biết đã biết/phát hành bản nào. Replay pin ref gốc; re-evaluate hồi tố dùng bản mới với lý do riêng, không sửa lịch sử.
- **Time basis theo task:** C02 chạy với một `as_of` và nhiều transaction dates; pin bộ policy, lookup theo từng record. Duyệt/handoff kiểm freshness hiện hành, không chỉ đọc policy ở lúc giao dịch.

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Validated: G1 G2 G3 passed
    Draft --> Rejected: Invalid or conflicting
    Validated --> Authorized: G4 passed for digest
    Validated --> Rejected: Review denied
    Authorized --> Published: G5 revision check
    Published --> Superseded: Activated replacement
    Published --> Suspended: Authorized safety stop
```

Trạng thái mô tả vòng đời change/activation, không sửa payload khi superseded/suspended. Bản cũ đọc cho replay nếu có quyền, không mở quyền hiện hành. Sau reject hoặc base revision lệch, sửa/rebase thành candidate mới, kiểm diff, gates và decisions gắn digest.

### 5.3 Data transformation

`Source artifact → typed entries + source locators → validated manifest → authorized immutable snapshot → effective scoped view → consumer decision trace`.

C10 pin bundle theo run và scope; C02 tham chiếu policy trong `input_versions` và tính `release_id` theo C02 §7. Consumers ghi refs thực sự dùng để xác định dependency. C12 không tạo `finding_key/version` và không dùng `release_id` để chọn policy hiện hành. C09 có thể giữ refs/metadata để truy lineage mà không nhân bản catalog.

## 6. Execution Lifecycle

### 6.1 Publish và consume

1. Có nguồn mới hoặc đổi điều khoản/lịch/mapping/capability/profile: tạo `PolicyChangeSet` ở revision đã đọc, chỉ rõ ngày áp dụng và tác động dự kiến.
2. Validate/review theo G1–G5. Candidate fail không activate. Một nguồn nhập sai không tự phủ định snapshot cũ; nếu nguồn có thẩm quyền xác nhận bản cũ không còn dùng được, suspend đúng scope qua C11, không dùng nó cho kết luận mới.
3. C10 pin snapshot và authorization context trước run. Resolver trả slice/candidates/diagnostics từ input đã pin. C10 consume change set để recheck vùng/thời đoạn ảnh hưởng, kể cả mốc hiệu lực tới hạn không có dữ liệu mới; MVP có thể explicit recheck thay scheduler thật.
4. **[DESIGN]** (chốt theo integration review G05) C10 dùng dependency classes C09 §5. Thay đổi hiệu lực/predicate/grant dùng trong action phải recheck owner; metadata không ảnh hưởng binding chỉ cập nhật marker. Capability bị thu hồi không đủ quyền runtime/egress. Backdate dùng cut/restatement riêng, không ghi lại lịch sử hoặc tự chuyển chữ ký; conflict cùng rail ở điều khoản cần dùng không fallback.
5. `FindingsPublished`, `VerificationRequired`, `FindingChanged`, `OutcomeVerified` đến từ C02 event intents và quy tắc commit C09/C10. Đổi policy không tự tạo finding, nghĩa vụ hoặc outcome; re-evaluate không nhất thiết đổi finding version nếu kết luận không đổi trọng yếu theo C02.

### 6.2 Retry, đồng thời và historical replay

- **Retry:** Cùng base revision, scope và digest là cùng logical attempt; nếu đã commit thì đọc receipt, không publish lần hai. Timeout không chứng minh thất bại.
- **Concurrency:** Expected revision hoặc tương đương, không so độ mới bằng digest. Hai cập nhật cùng base không ghi đè âm thầm; rebase, kiểm conflict, review lại. Active pointer và publish metadata không lộ candidate dở dang.
- **Replay:** Đọc ref với scope hợp lệ; không cấp capability runtime hoặc đẩy event xử lý. Nếu thiếu dependency đã pin/quyền đọc thì unavailable/denied, không thay bản gần nhất. Correction hồi tố giữ lineage, phân biệt original/reevaluated theo C02/C10.

## 7. Public Interface & Decision Authority

### 7.1 Pseudo-signature

```text
getPolicySnapshot(snapshot_ref, governance_context) -> PolicySnapshot | Denied | Unavailable
pinEffectivePolicy(profile, publication_basis, governance_context) -> PolicySnapshotRef | Blocked
resolvePolicy(pinned_snapshot: PolicySnapshot, scoped_queries_with_effective_at[]) -> ScopedPolicyResolution
getAllowedCapabilities(snapshot_ref, task_scope, purpose, effective_at, governance_context)
  -> AllowedCapabilities | Denied | Blocked
validatePolicyChange(candidate, base_revision, governance_context) -> ValidationReport
publishPolicyChange(candidate_digest, expected_revision, validation_ref, authorization_ref)
  -> PublicationReceipt | Blocked | RevisionConflict
```

Hợp đồng logic **[DESIGN]**, không phải endpoint. C12 kiểm scope bằng grant xác thực từ C11, không tin scope do agent/client tự khai. `ScopedPolicyResolution` trả entries/rail candidates, basis, `policy_refs`, status và diagnostics; chỉ hiện source refs trong scope cho phép. `Blocked` không trả giá trị mặc định. Receipt chứa snapshot ref, revision và scoped change metadata để C10 pin/dedupe; không phát nội dung private qua thông báo.

**[DESIGN]** (chốt theo integration review G02) Change readback trong `PublicationReceipt` giữ exact `PolicySnapshotRef` trước/sau, activation revision, affected policy/descriptor refs, scope và effective interval. C10 dùng readback đã commit để route recheck theo exact affected refs, kể cả revoked/superseded refs; không phát mặc định event policy mới. C12 resolve conflict/backdate theo snapshot pin; C11 cấp hoặc thu runtime grant tại điểm dùng, không suy từ receipt/catalog.

### 7.2 Events/commands và authority

| Event/command hoặc tương tác | Producer → consumer | Hành vi |
|---|---|---|
| `DataSnapshotReady` / `ReconcileRequested` | C01/C13 → C10 | C10 pin `PolicySnapshot` cho C02; C12 không consume event này trực tiếp |
| `FindingsPublished`, `VerificationRequired`, `FindingChanged`, `OutcomeVerified` | Intents C02 → C09/C10 commit/routing → consumers theo §10 | C12 không phát/ghi outputs C02; tool dùng capability đã pin và runtime gate |
| `ResolutionPlanProposed` / `ApprovalRecorded` | C05 hậu commit Z5 → C06, C11 audit / C11 → C06 | C12 cấp versioned policy ref khi gate pre-commit hoặc recheck; không validate plan từ event, không phát approval. |
| Catalog change/pin/recheck | Vai trò quản trị/C10 ↔ C12/C11 **[DESIGN]** (chốt theo integration review G02) | Dùng change readback ở §7.1, không thêm event policy-change vào §10 L1. |

| Quyết định | Code | AI | Human |
|---|---|---|---|
| Phát hành policy | C12 kiểm nguồn, conflict, regression/version; C11 kiểm quyền | Không sửa, merge, activate hay rollback | Người có thẩm quyền cho phép exact change |
| Số tiền/verification | C02 tính và kiểm theo policy/evidence | C03 đề xuất chứng cứ, không đổi policy/kết luận | Bổ sung/xác minh theo quyền qua C04; không thay bằng approval |
| Action/strategy | C11 kiểm gate; C06 quản handoff; C08 kiểm scenario | C05/C07 đề xuất trong scope, không tự mở quyền | Merchant chọn; người có tên duyệt đúng version và thực thi ngoài Finora |

## 8. Integrity, Safety & Failure Handling

| Failure mode | Hành vi bắt buộc |
|---|---|
| Contract thiếu hoặc overlap cùng rail | Chặn activate candidate xung đột. Nếu phát hiện khi đọc, `Missing/Conflict` theo dependency; C02 giữ facts liên quan unknown/null, không kết luận số tiền, hạn hay nghĩa vụ từ slice đó |
| Hai rail hợp lệ nhưng evidence chưa đủ | C02 dùng semantics Appendix A/C02; không đánh đồng rail ambiguity với policy conflict, không fallback để che conflict thật |
| Conflict làm release không thể biểu diễn an toàn hoặc vi phạm invariant | C02 không publish candidate; giữ bản trước với timestamp/stale, không handoff dựa vào dependency invalid. Chỉ giữ facts độc lập nếu release vẫn qua integrity gate |
| Calendar thiếu coverage hoặc timestamp không rõ basis | Không tự chọn lịch thật, ngày mới hay zero SLA; nêu field bị ảnh hưởng, giữ facts độc lập nếu hợp lệ |
| Tool, binding hoặc model không sẵn | Disable capability liên quan; consumer fallback thủ công/tất định có nhãn, không nâng quyền hoặc thay bằng tool thực thi |
| VPBank profile thiếu fee/SLA/quote | C08 so có điều kiện/định tính; numeric assumption phải gắn nhãn, không ghi vào catalog từ model |
| Policy/evidence đổi, thiếu approver hoặc approval stale | C11/C06 revalidate đúng scope/version; giữ pending/blocked, không handoff; không infer outcome từ catalog/case/approval |
| Cross-tenant, grant bị thu hồi, dữ liệu nguồn chèn chỉ dẫn | Deny access và use trái quyền; không leak refs trong lỗi/log, không thực thi nội dung nguồn hay dùng cache như quyền. C11 quản consent và audit |
| Activation race hoặc lỗi transient | Revision guard và readback; retry cùng ref/digest; không chuyển active pointer khi chưa commit đủ |

Graceful degradation theo overview §16: giảm số capabilities, không giảm tính đúng và bảo vệ người dùng. `unknown` không đồng nghĩa không có vấn đề; không dùng bản cũ để che policy hiện hành lỗi. MVP có thể nạp artifact chỉ đọc và review theo quy trình release, không cần UI quản trị hoặc plugin framework.

## 9. Design rationale & alternatives

| Phương án | Chọn / không chọn vì |
|---|---|
| Hard-code BTC trong engine | Không chọn: khó thay hợp đồng/profile, dễ biến acceptance IDs thành luật. Dùng typed configuration + implementation bindings. |
| Resolver tự chọn dòng mới nhất | Không chọn: ingest order khác effective date; conflict bị che. Chọn snapshot pin + resolution theo key/time có provenance. |
| Lấy `latest` trước mỗi lần gọi tool | Không chọn: cùng run trộn policy. Pin để tái lập; live gate kiểm quyền/handoff. Hai việc không thay nhau. |
| Mọi conflict chặn toàn Finora | Không chọn mặc định: cô lập theo dependency. Chặn kết luận bị ảnh hưởng, chặn cả release nếu không bảo đảm integrity. |
| DSL/plugin framework hoặc AI tự chỉnh rule | Không cần và tăng bề mặt rủi ro; rule mới đi qua code/review/test khi domain đòi hỏi. |

**Extension points, overview §14:** Adapter/source semantics với C01; contract/calendar/SLA qua versioned policy; detection với C02; tool với C03/C11; action với C05/C06/C11; strategy với C07/C08; model qua AI Gateway/Model Interface của runtime; người phụ trách/kiểm soát qua C11. C12 đăng ký policy/descriptor, không sở hữu adapter, runtime, financial invariants hay identity. Thay một adapter hoặc thêm một policy/capability phải qua regression và giữ contracts; không giả định nghiệp vụ mới chỉ cần cấu hình.

## 10. Validation & acceptance strategy

| Suite | Tiêu chí pass dự kiến, không phải kết quả |
|---|---|
| Temporal unit tests | Đúng mọi vector trước/đúng/sau cutoff, inclusive dates, open end, gap, MoMo 14/10–15/10, holiday 02/09, grace boundary, cutoff `24`, COD/no capture; không phụ thuộc ngày chạy. |
| Conflict & determinism | Shuffle cùng source records/locators không đổi effective choices hoặc canonical entry digest; raw artifact digest vẫn phản ánh bytes gốc. Đổi order IDs trong fixture không đổi cách chọn policy. Hai rail giữ candidates; key cạnh tranh không publish; override trái scope bị chặn. |
| Replay & concurrency | Pin cũ tái lập cùng effective refs; correction có revision khác; hai publish cùng base không mất update; retry không nhân release; suspended policy không cấp capability runtime. |
| BTC contract practice | C02 integration kiểm **50/50** dòng practice theo từng field, gồm nulls. Projection net trống khi không xác định rail tách khỏi domestic fallback có nhãn; không xóa ngày payout hợp lệ chỉ vì thiếu net. |
| BTC worked examples / full workflow | Đối chiếu fields có đáp án trong **21** worked examples; theo overview §17 chạy **2.400/2.400** đơn và **40/40** merchant, có khuyến nghị kênh và trạng thái phù hợp; bốn tình huống demo và hai merchant views theo Case §7. Loại bỏ luật dựa mã đơn/wording/thứ tự. |
| Governance | Verify đúng 1.000.000, trên ngưỡng, đổi sổ ở 0, cùng identity duyệt hai lần, stale version, unknown basis, no-action, cross-tenant, AI mutate và revoked grant; không cho qua bất kỳ case bị cấm nào. |
| Extension & profile separation | Thêm một typed policy/capability độc lập và chạy fixture khác cấu trúc; input cũ cho kết quả cũ khi pin refs. Market/VPBank fee không lọt vào C02 baseline; C08 không xếp hạng định lượng nếu thiếu basis và chưa có assumption gắn nhãn. |

**AI/governance integration [DESIGN]:** C12 không là agent. Owners so C03 với matching cố định + manual review, C05 với rule-to-action + template, C07 với khuyến nghị cố định trên cùng data/policy/constraints. Đo độ đúng, evidence completeness, effort, latency/cost và khả năng thích ứng. C12 kiểm mọi tool/action/strategy ref có version; integration tests kiểm chặn mọi attempt vượt scope và fallback có provenance. Không coi catalog coverage là độ đúng AI.

**Giới hạn:** Practice/worked examples không phải blind test hay ground truth đầy đủ. Bổ sung fixture độc lập cho overlap, rollback, quote hết hạn, scope gap, downgrade approval và data shape khác. Appendix B không phải SLA, fee hay bằng chứng ROI. Không báo target nào đã đạt.

**Fixture tích hợp cần đạt (M12):** đổi ngày hiệu lực, overlap cùng rail không có precedence, các rail khác nhau cùng hợp lệ, conflict điều khoản bắt buộc không fallback. Kiểm cập nhật policy và grant thu hồi giữa validate/approval/handoff; descriptor không mở quyền tại runtime.

## 11. L3 Design Roadmap & Implementation Handoff

| Thứ tự | Đặc tả L3 | Điều kiện bàn giao |
|---|---|---|
| 1 | Source/profile manifest; contract/calendar/SLA, taxonomy/chart và provenance | BA, C01/C02 thống nhất source basis, map fields Appendix A và negative fixtures. |
| 2 | Temporal resolver & conflict matrix | Sau 1; same-rail vs multi-rail, coverage, replay/canonical refs; C02/C09/C10 review. |
| 3 | Capability/approval/strategy matrices và service-profile fields | Dùng ref schemas từ 1; C02–C08/C11 chốt bindings, guards, validators và scope. |
| 4 | Change authorization, release/activation, revalidation và audit | Sau 2–3; C09/C10/C11 chốt idempotency, revision, failure taxonomy, retention. |
| 5 | Integration regression & acceptance fixtures | Sau 1–4; unit → integration → BTC + independent/governance; trace values/tolerances về BRD Case §8.1. |

Sequence, API, prompts, code, README và demo ở Case §8 phải khớp bản triển khai về sau. L2 này không chốt framework, DB, transport hay tham số chưa duyệt.

## 12. Open decisions & cross-component sync

| ID | Quyết định còn mở | Điều kiện đóng |
|---|---|---|
| O1 | **[DESIGN]** (chốt theo integration review G02) Resolver §4 S03 và change control §6 xử lý authority/conflict hiệu lực và backdate theo exact pins. [OPEN] Clarifications/authority chi tiết từng field. | BA/C01/C02 kiểm với fixtures, không nới Appendix A. |
| O2 **[OPEN]** | Calendar coverage, time basis, rounding nhiều phí, tie rail, cash forecast, tolerance và chart roles | C02 chốt L3/test oracle, tách projection practice khỏi financial facts. |
| O3 | **[DESIGN]** (chốt theo integration review N06 / G02 / G07) Dùng descriptor §4; rule và exact gate chỉ ở C11. [OPEN] Tool bindings/validator schemas L3 theo capability. | C03/C05/C06/C07/C11 giữ BTC floor. |
| O4 | **[DESIGN]** (chốt theo integration review G09) Dùng provenance/validity/unknown ở §4 S05; hồ sơ/báo giá thật theo điểm mở duy nhất ở S05. | BA/C07/C08 không giả định số thật. |
| O5 | **[DESIGN]** (chốt theo integration review OI-02 / G02) Pin policy qua C09/C10; recheck từ exact change readback §7.1, C11 kiểm quyền. [OPEN] Encoding/store L3 của change readback (đầu mối G02). | C09/C10/C11; fixture conflict, backdate và revoke, không tạo event mặc định. |
| O6 | **[DESIGN]** (chốt theo integration review OI-11) Phân quyền/mask theo C11 §5. [OPEN] Bootstrap quản trị và rendering metadata chi tiết. | C04/C11/C13 review; không đổi persona hay thêm Bank Console. |

| Component | Hợp đồng cần đồng bộ |
|---|---|
| C01 | Consume scoped reference inputs có lineage; dữ liệu chuẩn hóa không phải effective policy. Handoff schema **[OPEN]**. |
| C02 | **[DESIGN]** (chốt theo integration review M12) `EvaluationContext.policy` pin `PolicySnapshot`; C02 S02 gọi `resolvePolicy` §7, giữ transaction basis, chọn rail từ chứng cứ và tính tiền/hạn. `Conflict` ở điều khoản cần dùng không được fallback. |
| C03/C04 | `VerificationTask` của C02; C03 consume allowlisted evidence tools, C04 chỉ consume question/routing policy nếu có. Task/binding theo C02/C10; không hỏi merchant để hợp thức hóa policy conflict. |
| C05/C06 | **[DESIGN]** (chốt theo integration review G06 / G11) Dùng action descriptor §4, transition/replan C06 §5 và operating profile C10 §5; không tính lại payout. |
| C07/C08 | **[DESIGN]** (chốt theo integration review G09 / V3-03) Dùng `ScenarioRequest`/`ComparisonRequest` C07 §7 và profile §4 S05; C08 sở hữu `ScenarioResult`, `VPBankComparison` và assumptions. |
| C09/C10 | C09 Z2 giữ pinned refs; C10 pin/recheck/invalidate theo change readback §7.1, không tạo kết luận hay bổ sung event §10. |
| C11 | Consume policy inputs; cấp grant, kiểm runtime/consent, ghi approval/audit và validate freshness trước handoff. Catalog authorization khác action approval; `AllowedCapabilities` không phải quyền tự đủ. Provisioning slot theo C11 §12 O01 (G07). |
| C13 | Consume scoped views qua C09/C10; hiện nhãn stale/unknown/assumption thích hợp, không expose raw refs xuyên tenant hay thêm UI quản trị catalog. Projection **[OPEN]**. |

### Thay đổi theo integration review

- B01 — Khai tiêu chí nhóm theo capability, dẫn rule C11.
- M12 — Sở hữu resolver thuần duy nhất cho hiệu lực/precedence và rail diagnostics.
- OI-02 — Ghim policy và descriptor có nguồn; C11 quyết quyền runtime.
- OI-07 — Tách grouping criteria khỏi approval decision.
- OI-09 — Gắn profile với nguồn, hiệu lực và basis.
- OI-11 — Dẫn quy tắc quyền và mask C11.
- B02 — Phân biệt policy checks khi pre-gate và đọc event hậu commit.

Lần 2:

- B01 — Descriptor chỉ cung cấp criteria; C11 quyết ngưỡng/slot duy nhất.
- B02 — Policy pin ở pre-gate, không lấy proposal event làm lệnh validate.
- M03 — Descriptor công bố `MoneyBasis` được phép, không tính số thay C02/C11.
- M09 — Giữ khóa controlled strategy handoff ở MVP.
- M12 — Không fallback khi điều khoản cần dùng conflict.
- N06 — Chốt line identity, slice predicates, basis và book effects.
- G02 — Một descriptor versioned và ownership resolve/grant/recheck.
- G05 — Phân biệt metadata marker với material dependency đổi.
- G06 — Dẫn transition về C06.
- G07 — Cấp criteria cho manifest, không lặp luật C11.
- G09 — Pin profile provenance/validity và giữ unknown nếu thiếu quote.
- G10 — Áp dụng allowlist/retention của C11.
- G11 — Dẫn cadence về C10.

Lần 3:

- B01 — Descriptor khai tiêu chí nhóm và line identity; gate duy nhất ở C11.
- M09 — Giữ controlled strategy handoff khóa trong MVP.
- M12 — Chốt policy resolve theo exact snapshot pin; không thay lựa chọn rail C02.
- V3-01 — Descriptor xác định `line_kind`, subject/evidence/effect và basis khi cần.
- V3-03 — Dẫn `ComparisonRequest` C07, cung cấp pinned profiles.
- G02 — Chốt change readback và affected refs, gom fixture conflict/backdate/revoke.
- G07 — Dẫn điểm mở provisioning về C11.
- G09 — Pin profile có provenance, không tự điền quote.

**Lần 4 (freeze 12/12/2026):** 
- V4-02 — descriptor khai báo `action_family` và alias identity `non_monetary` cho guard chống trùng C06.

### Sửa đổi 13/12/2026 — vai trò người dùng và C14

- Vai trò: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định (overview v1.2 §2). Không đổi hợp đồng khác của file này.
- Thêm S07: tham số ngưỡng cảnh báo cho C14.

## 13. Sources & review limitations

- `CLAUDE.md`; `finora-system-overview.md` §5–§6, §9–§14, §16–§18; `docs/components/c02-financial-intelligence.md` S01–S05, §5–§8, §10, §12. Overview ưu tiên khi khác biệt; các L2 khác chỉ dùng đối chiếu handoff.
- **[BTC]** `H4B S1_Round 2_Topic 2_Case.md` §5.1–§5.2 (contract vs own method), §6.2–§6.4 (workflow, VPBank, bảo vệ), §7–§9 (demo, bàn giao, precedence), Appendix A (binding payout), Appendix B (chỉ business case).
- **[DATA]** Trong `H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/`: `README.md`, `FOR_TEAMS.md`, `docs/data-dictionary.md`, `docs/reconciliation-rules.md`; `reference/merchant_provider_contracts.csv`, `reference/sla_policies.csv`, `reference/root_causes.csv`, `reference/chart_of_accounts.csv`; `samples/worked_examples.md`, `practice_set/README.md`.
- **[DATA]** `docs/vpbank-merchant-services-snapshot.md` trong cùng gói, ghi đọc ngày 07/12/2026. Không dùng làm biểu phí hiện hành hay cam kết dịch vụ; BA cần đối chiếu nguồn chính thức có ngày trước BRD/pilot.
- **[PROBE]** Đọc schema/reference và đối chiếu hiệu lực, cutoff, rail, practice nulls để lập thiết kế; chưa chạy engine, regression, eval AI, nghiệm thu BTC hay xác minh production.
