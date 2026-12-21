# C12 — Policy Intelligence & Capability Catalog

**Finora · Hack4Biz S1 · Round 2 · Topic 2**  
**Phiên bản cơ sở** 1.4 · 13/12/2026. **Thiết kế đích vNext** 15/12/2026, đồng bộ [System Overview v1.4](../finora-system-overview.md).

**Level:** L2 — Component Architecture  
**Trạng thái** MVP có một phần danh mục và bộ tra điều khoản. [Policy Agent](#policy-agent), nghiên cứu nguồn ngoài và giám sát thay đổi là thiết kế mục tiêu, chưa triển khai hoặc nghiệm thu.

**Parent:** `finora-system-overview.md` (§5, §9–§12, §14, §16–§18); `docs/components/c02-financial-intelligence.md` (§4, S01–S05; §5–§8).

## 0. Phạm vi tài liệu

C12 cung cấp chính sách và năng lực có nguồn, phiên bản và hiệu lực. Tài liệu đặc tả cách đưa thay đổi vào catalog, chọn đúng bản cho từng mục đích và chặn kết luận phụ thuộc policy không đáng tin cậy.

**Câu hỏi của kế toán** · “Hãng giữ lại tiền theo điều khoản nào, điều khoản ấy có áp dụng cho đơn của mình hay không và phải gửi giấy tờ gì hôm nay?” C12 phải chỉ ra bản áp dụng cho từng câu, bằng chứng còn thiếu và việc có thể làm tiếp. Quyền hưởng tại ngày giao dịch và mẫu hồ sơ đang được tiếp nhận hôm nay có thể thuộc hai phiên bản khác nhau.

**Hiện trạng mã nguồn ngày 15/12/2026.** [PolicySnapshot và resolve](../../src/backend/policy_catalog/__init__.py) dựng từ dữ liệu tham chiếu C01, lọc hợp đồng theo merchant, nhà cung cấp, phương thức và ngày, phát hiện trùng điều khoản cùng rail. [Danh mục hành động](../../src/backend/policy_catalog/actions.py), [quy trình](../../src/backend/policy_catalog/playbooks.py), [hồ sơ VPBank](../../src/backend/policy_catalog/vpbank.py) và [tham số](../../src/backend/policy_catalog/parameters.py) có trong MVP. Các hợp đồng L2 về thẩm định, phát hành và giám sát dưới đây mô tả đích thiết kế. Không suy từ các hàm đọc hiện tại rằng Finora đã có truy cập web, xác nhận điều khoản riêng hoặc tự cập nhật chính sách.

**Đọc theo nhu cầu** · [Kỹ năng, công cụ và quyền bộ nhớ của Policy Agent](#policy-skills) · [Kiến trúc chung của bốn Agent](../architecture/agent-architecture.md) · [Tình huống biên toàn hệ thống](../architecture/edge-case-catalog.md) · [Kiểm thử riêng C12](#policy-acceptance).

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
3. **Prevention & Improvement:** Năng lực và hồ sơ dịch vụ nào phù hợp để C07/C08 đánh giá? Đâu là thông tin có nguồn, đâu là thông số chưa biết?
4. **Reproduce:** Có đọc lại đúng bộ policy đã dùng cho run cũ mà không áp điều khoản công bố sau đó không?
5. **Policy Intelligence:** Nếu thiếu căn cứ, cần tìm ở đâu, ai có thể xác nhận và những hồ sơ nào phải kiểm tra lại khi có bản được duyệt?

### 1.2 Responsibility & boundary

| Trong C12 | Ngoài C12 |
|---|---|
| Phát hành `PolicySnapshot` và cung cấp `AllowedCapabilities` có scope, hiệu lực và provenance | C09 cung cấp views/history và tham chiếu đã pin; không làm chủ nội dung policy |
| Cấp điều khoản, lịch, SLA, payout/matching rules, chart mapping, taxonomy và detection descriptors | C01 chuẩn hóa nguồn; C02 match, tính tiền, kiểm chứng, phát hành `FinancialStateRelease`, `Finding`, `Obligation` |
| Khai báo tool, action, strategy, service profile và yêu cầu kiểm soát | C03 điều tra; C05 chọn hành động; C07 đề xuất chiến lược; C08 sở hữu assumptions và scenario |
| Kiểm nguồn, validity, conflicts và điều kiện phát hành | C11 kiểm quyền, consent, audit, người duyệt và approval binding; C10 điều phối; C06 quản case/handoff |
| S08 tìm, đối chiếu và giải thích điều khoản. S09 đọc nguồn chính thức khi được phép. S10 đánh giá phạm vi thay đổi. | C14 giữ kinh nghiệm từng cửa hàng. C11 cấp quyền và kiểm soát dữ liệu ra ngoài. Người có thẩm quyền duyệt thay đổi catalog. |

C12 phục vụ hai giao diện C13 qua C10, không thêm Bank Console. Kế toán xử lý nghiệp vụ, chủ doanh nghiệp quyết định theo quyền. Quản trị catalog là trách nhiệm kiểm soát cấu hình riêng. C02 xác lập sự thật tài chính và phát hành số liệu quan sát. Giả định và kịch bản thuộc C08. Policy Agent hỗ trợ tra cứu và soạn đề nghị. S03 chọn điều khoản một cách tất định. S06 chỉ phát hành sau khi qua đủ cổng kiểm tra.

### 1.3 Design principles

- **Profile, không hard-code:** BTC là profile có nguồn và là acceptance suite; core không rẽ nhánh theo mã đơn, wording hay thứ tự dòng.
- **Immutable & effective-dated:** pin bản phát hành; tách hiệu lực nghiệp vụ khỏi thời điểm hệ thống biết/phát hành policy.
- **Fail closed theo dependency:** không đổi thiếu thành 0/default; không dùng thứ tự nạp hay `latest` để dập conflict.
- **Catalog không cấp quyền:** descriptor là trần khả năng; C11 kiểm principal, scope, purpose và phiên bản khi dùng.
- **Declared capability, verified implementation:** trỏ tới implementation đã review/test; không chạy code hoặc prompt lấy từ reference files.

## 2. Component context

```mermaid
flowchart LR
    SRC["Case, reference inputs và nguồn có ngày"] --> CAT["C12 Policy Intelligence & Capability Catalog"]
    INT["C01 Data Integration"] -->|"Reference inputs có provenance"| CAT
    GOV["C11 Trust & Governance"] -->|"Quyết định quyền và audit"| CAT
    CAT -->|"PolicySnapshot và capability refs"| ORC["C10 Workflow Orchestrator"]
    CAT -->|"Policy và capability gates"| GOV
    ORC -->|"PolicyQuery đã kiểm quyền"| CAT
    CAT -->|"PolicyAnswer và tham chiếu đề nghị"| ORC
    CAT -->|"Chỉ đọc công khai qua cổng C11"| EXT["Nguồn chính thức được phép"]
    EXT -->|"Tài liệu chờ kiểm định"| CAT
    ORC -->|"Pin refs và scope"| STA["C09 Shared Financial & Merchant State"]
    ORC -->|"EvaluationContext.policy"| ENG["C02 Financial Intelligence"]
    ORC -->|"Tool và action descriptors"| RES["C03/C04 · C05/C06"]
    ORC -->|"Strategy và service profiles"| PRE["C07 Prevention &amp; Improvement Agent / C08 Simulation"]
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
| C13 và C14 qua C10 | Trả căn cứ được phép hiển thị, điều kiện loại trừ, câu hỏi cần xác minh và tham chiếu thay đổi đã phát hành | C13 thu tài liệu hoặc xác nhận. C14 ngừng dùng kinh nghiệm phụ thuộc điều khoản đã hết hiệu lực. Cả hai không phát hành chính sách. |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

Tách **nguồn nói gì** (raw/lineage), **policy nào được dùng** (scope, thời gian, phát hành) và **consumer được làm gì** (descriptor, runtime gate). Đúng schema chưa đủ nếu thiếu validator hoặc còn điều khoản cạnh tranh.

S01 chuẩn hóa nguồn; S02/S04/S05 tạo typed records; S03 kiểm applicability/consistency; S06 kiểm revision, quyền và phát hành. Resolver đọc bản đã phát hành bằng ref; draft chỉ dùng trong luồng review/test cô lập.

**Tám nhóm chức năng của C12** dùng chung các thành phần sau. Số hiệu S01–S07 giữ nguyên để các hợp đồng hiện hữu tiếp tục tham chiếu được.

| Chức năng | Thành phần chính | Trách nhiệm |
|---|---|---|
| Policy Registry | S02, S05, S07 | Điều khoản, hồ sơ dịch vụ và tham số có nguồn, phiên bản, phạm vi |
| Policy Ingestion | S01 | Nhận tài liệu, chuẩn hóa và lưu vị trí trích dẫn |
| Policy Resolver | S03 | Xác định điều khoản áp dụng từ bản phát hành đã ghim |
| Policy Agent | S08 | Xác định câu hỏi cần trả lời, chọn bước tra cứu, so sánh và giải thích |
| External Policy Research | S09 | Tìm và đọc thông tin công khai từ nguồn được duyệt |
| Policy Validation | S03, S06 | Kiểm tính nhất quán, thẩm quyền, hồi quy và điều kiện phát hành |
| Policy Monitoring | S10 | Phát hiện thay đổi, xác định tác động và theo dõi việc kiểm lại |
| Capability Catalog | S04, S05 | Mô tả khả năng, điều kiện, công cụ và phương án, giao C11 kiểm quyền khi dùng |

### 3.2 Architecture overview

```mermaid
flowchart TD
    SRC["Nguồn và change request"] --> S01["S01 Source & Profile Intake"]
    S01 --> S02["S02 Financial Policy Registry"]
    S01 --> S04["S04 Tool & Recovery Catalog"]
    S01 --> S05["S05 Strategy & Service Profiles"]
    S01 --> S07["S07 Knowledge Alert Parameters"]
    S02 --> S03["S03 Temporal Resolution & Conflict Control"]
    S04 --> S03
    S05 --> S03
    S07 --> S03
    S03 --> S06["S06 Change Control & Publication"]
    S03 --> DIAG["Scoped diagnostics"]
    GOV["C11 Authorization và audit"] --> S06
    S06 --> SNAP["Immutable PolicySnapshot"]
    SNAP --> VIEW["S03 Scoped effective view"]
    VIEW --> OUT["Policy inputs và AllowedCapabilities"]
    Q["C10 · PolicyQuery được C11 cho phép"] --> S08["S08 Policy Agent"]
    VIEW -->|"Kết quả nội bộ"| S08
    S08 -->|"Còn thiếu và được phép"| S09["S09 External Policy Research"]
    GOV -->|"Kiểm mỗi lượt đọc ngoài"| S09
    S09 -->|"Nguồn chưa duyệt"| S08
    S08 --> ANS["PolicyAnswer qua C10"]
    S08 -->|"Đề nghị có nguồn"| S10["S10 Policy Monitoring & Impact Assessment"]
    S10 -->|"PolicyChangeProposal chờ thẩm định"| S01
    S06 -->|"PublicationReceipt"| RECHECK["C10 kiểm lại phụ thuộc"]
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
| S07 | Tham số có nguồn cho C14 | Ngưỡng và đơn vị đo có phiên bản | Không xác lập nguyên nhân vận hành |
| S08 | `PolicyQuery` do C10 gắn phạm vi, kết quả S03, tài liệu được phép | `PolicyAnswer`, đề nghị kiểm tra hoặc cập nhật có nguồn | Không tự chọn luật ràng buộc hay công bố bản mới |
| S09 | Yêu cầu công khai tối thiểu đã kiểm tra | Tham chiếu nguồn chính thức chờ thẩm định | Không nhận hồ sơ cửa hàng, đăng nhập hay gửi biểu mẫu |
| S10 | Phiên bản, thời hạn, khác biệt nguồn, phụ thuộc | `PolicyChangeProposal` kèm tác động và danh sách kiểm lại theo quyền | Không kích hoạt chính sách hay thay đổi hồ sơ tài chính |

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
| QR tại quầy cho giao dịch mới | [VPBank, QR Payment, 01/01/2026](https://www.vpbank.com.vn/uu-dai/sme/mot-ma-qr-quan-ly-da-phuong-thuc-thanh-toan) xác nhận khả năng tạo mã QR tĩnh hoặc động và theo dõi giao dịch phát sinh để đối soát. Nguồn này chưa chứng minh báo cáo tách phí từng giao dịch, mã đơn trên báo cáo, khả năng xuất dữ liệu hay tích hợp sổ kế toán. |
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

<a id="prevention-policy"></a>

### PRE-01 và MEM-02 · Điều kiện áp dụng · vNext 15/12/2026

[Thiết kế mục tiêu](../plans/2026-12-15-six-core-values-spec.md) · Chưa nghiệm thu trên phần mềm.

Tham số cảnh báo tại S07 chỉ cho phép phát tín hiệu cần xem. [C07 · Prevention & Improvement Agent](c07-prevention-improvement-agent.md#prevention-agent) phải kiểm cơ chế, đơn vị sự cố độc lập, phạm vi can thiệp và điều kiện áp dụng. Phân biệt một lỗi nguồn ảnh hưởng nhiều đơn với nhiều sự cố. Không dùng ngưỡng cảnh báo để quyết định phê duyệt, trách nhiệm đối tác hay hiệu quả can thiệp.

Giữ nguồn, hiệu lực và phạm vi của điều khoản, danh mục giấy tờ và kênh nhận nếu đã xác minh. Khi đổi chính sách, phân biệt ngày áp dụng cho quyền hưởng lịch sử với quy trình gửi hiện nay. C14 đánh dấu mục liên quan hết hiệu lực hoặc cần xem lại theo căn cứ. Tiền lệ, câu trả lời AI hay mong muốn của chủ không tự tạo phiên bản chính sách.

<a id="policy-agent"></a>

### S08 — Policy Agent · vNext 15/12/2026

**Nhiệm vụ.** Khi C03, C05, C07 hoặc người dùng cần làm rõ điều khoản, C10 chuyển câu hỏi đến C12. Nếu điều khoản có cấu trúc đã đủ rõ, trả kết quả S03 trực tiếp. Khi cần đọc sâu hoặc diễn giải, S08 tìm nguồn, so sánh các bản, nêu điểm chưa rõ và đề xuất bước kiểm tra tiếp. C02 vẫn chạy được bằng S03 khi không có AI hoặc không có mạng.

<a id="policy-source-use"></a>

#### S08 · Sử dụng điều khoản đã kiểm tra theo từng hồ sơ

[Policy Agent](../../src/backend/policy_agent/service.py) là đầu mối trả lời câu hỏi của Investigation và Recovery. S03 phân giải điều khoản trên phiên dữ liệu đã chốt. [C11 quản lý tài liệu gốc và kết quả thẩm định trong Z9](c11-trust-governance.md#clause-gate). S08 tách ba loại căn cứ khi trả lời.

| Nguồn | Phạm vi sử dụng |
|---|---|
| Quy trình nội bộ | Hướng dẫn cách kiểm tra, phân công và chuẩn bị chứng từ. Ngày nhắc nội bộ không xác lập hạn khiếu nại của đối tác. |
| Chính sách công khai | Dùng để tra cứu và chỉ ra điều cần đối chiếu. Hướng dẫn công khai không tự thay hợp đồng riêng tại ngày giao dịch. |
| Hợp đồng riêng | Chỉ bổ sung danh mục chứng từ từ đoạn `auto_verified` hoặc `reviewed` đúng cửa hàng, hợp đồng, ngày giao dịch và nhóm nguyên nhân hoặc `GENERAL`. Loại đoạn xung đột hoặc chứa điều kiện tài chính. Giữ tham chiếu đến đúng phiên bản nguồn. Mức tiền, mốc phạt và hạn chỉ theo căn cứ có thẩm quyền mà S03 đã phân giải. |

C03 gọi `test_hypothesis` để biết cần kiểm tra sự kiện nào và chứng từ nào có thể bác bỏ giả thuyết. Chẳng hạn, giao cho khách trước hẹn có thể bác bỏ giả thuyết giao khách trễ. Muốn kiểm tra bàn giao cho hãng, C03 còn cần giờ hãng nhận hàng và giờ hẹn bàn giao. Điều khoản không chứng minh sự kiện đã xảy ra.

C05 gọi `query_recovery_policy` để nhận phương án được phép, điều kiện còn thiếu và căn cứ theo mã tham chiếu. Với `PAYOUT_NETTING`, khi chưa rõ quyền hoặc hạn, C05 chỉ soạn yêu cầu xác minh và giữ riêng số tiền đang đối chiếu. Kết quả kiểm danh mục chứng từ không mở quyền đòi tiền, ký hoặc gửi yêu cầu.

#### A08.1 · Quy trình trả lời một câu hỏi

1. **Xác định quyết định đang chờ.** C10 gắn tác vụ, phạm vi merchant, cửa hàng nếu đã xác thực, người yêu cầu, mục đích và ngân sách. C11 kiểm quyền trước khi truy xuất. Tách câu hỏi ghép thành từng ý có thể kiểm riêng, ví dụ điều kiện thu phí, ngoại lệ, hạn khiếu nại và mẫu cần gửi.
2. **Tra nội bộ trước.** Tìm điều khoản, phụ lục, thông báo đúng đối tác và hợp đồng trong phạm vi được phép. Dùng S03 trên `PolicySnapshot` đã ghim. Đọc điều khoản gốc và các ngoại lệ liên quan, kiểm nguồn và phiên bản. Khi đủ căn cứ, dừng tra cứu. Kết quả tìm gần đúng theo văn bản chỉ giúp chọn đoạn cần đọc.
3. **Xác định đúng chỗ thiếu.** Nếu thiếu sự kiện giao hàng, mã kiện hay bằng chứng thanh toán, chuyển C03/C04 xác minh dữ kiện. Nếu thiếu phụ lục riêng, nhờ người quản lý hợp đồng cung cấp. Nếu thiếu tài liệu công khai có thể trả lời phần đang vướng, cân nhắc S09. Không gửi câu hỏi riêng của merchant lên web.
4. **Đối chiếu và kiểm chứng.** So bản hiện hành với bản áp dụng ở thời điểm cần xét. Tách điều kiện bắt buộc, ngoại lệ, đơn vị tính, thời hạn, mốc bắt đầu và nguồn cho từng ý. Chỉ ra điều gì còn thiếu để loại trừ khả năng khác. S03 kiểm lại các tham chiếu được AI trích. Nếu không khớp, loại phần diễn giải đó.
5. **Trả lời và dừng.** C12 trả một `PolicyAnswer` cho mỗi ý qua C10. Nêu việc có thể làm, việc đang bị chặn, chứng từ còn thiếu và ai cần xác nhận. Nếu có nguồn mới đủ căn cứ để thẩm định, chuyển S10 lập `PolicyChangeProposal`. Hết thời gian, chi phí, quyền hoặc nguồn hợp lệ thì dừng, giữ trạng thái chưa xác minh và ghi lý do.

#### A08.2 · Thẩm quyền, hiệu lực và ngoại lệ

| Câu hỏi | Căn cứ được xét | Điều kiện chặn |
|---|---|---|
| Đơn sandbox đáng ra nhận bao nhiêu và khi nào? | Thứ tự §0 theo BTC, Appendix A, hợp đồng có hiệu lực và lịch sandbox. C02 chọn rail, tính tiền và hạn. | Không đưa giá thị trường hay tài liệu vừa tìm vào phép tính sandbox. Nguồn công khai không thay hợp đồng BTC. |
| Thỏa thuận riêng nào áp dụng cho merchant? | Đúng chủ thể, dịch vụ, địa điểm nếu có, phiên bản hợp đồng, phụ lục, điều khoản dẫn chiếu và thời điểm nghiệp vụ. S03 dùng thứ tự thẩm quyền đã công bố cho loại điều khoản đó. | Thiếu pháp nhân, phụ lục hoặc chưa chứng minh điều kiện ngoại lệ thì không kết luận ngoại lệ có hiệu lực. Không áp giá hoặc miễn trừ của merchant khác. |
| Đối tác nhận giấy tờ gì, còn hạn hay không? | Quy trình đúng loại yêu cầu, đầu mối nhận và phiên bản điều khoản. Tách mốc bắt đầu tính hạn khỏi ngày gửi, kiểm ngày làm việc, múi giờ và điều khoản chuyển tiếp. | Trang hướng dẫn mới chưa chứng minh hạn cũ được gia hạn. Hạn chưa rõ phải chuyển xác minh ngay, không tự mặc định còn thời gian. |
| Có nên thử dịch vụ khác? | Hồ sơ đã duyệt đúng dịch vụ, kênh và phương thức. Gắn nguồn từng trường, nêu rõ giá trị chưa biết. | Nội dung giới thiệu sản phẩm không chứng minh biểu phí, kỳ tiền về hoặc điều kiện riêng. C08 chỉ mô phỏng theo giả định có nhãn. |

Ngày ban hành, ngày bắt đầu áp dụng, ngày kết thúc, ngày truy cập và ngày Finora phê duyệt có thể khác nhau. Khi hai nguồn cạnh tranh, chỉ áp dụng quan hệ ưu tiên hoặc thay thế đã được phê duyệt cho đúng điều khoản. Nếu chưa phân xử được, giữ cả hai và nêu rõ điểm vênh. Không chọn theo ngày tìm thấy, độ phổ biến, mức phí có lợi hay mức tự tin của mô hình. C03/C05/C07 có thể dùng ghi chú C14 để xác định tài liệu cần tìm. C12 không đọc trực tiếp V10 hay coi kinh nghiệm là chính sách.

#### A08.3 · Khả năng tra cứu và quyền

Chín tên dưới đây mô tả thao tác logic để thiết kế và kiểm thử. Đây chưa phải công cụ đã cài đặt, API mới hoặc quyền cấp sẵn cho mô hình. Mỗi lần dùng cần descriptor S04, ngân sách C10 và quyền C11 còn hiệu lực.

| Thao tác logic | Đầu vào tối thiểu trong phạm vi đã cấp | Đầu ra được phép và giới hạn |
|---|---|---|
| `search_internal_policy` | Bản ghim, loại điều khoản, khóa nghiệp vụ và mốc cần xét | Tham chiếu mục khớp, tách bản đã phát hành với tài liệu chờ duyệt. Không trả toàn bộ catalog. |
| `search_merchant_contract` | Tham chiếu quyền nội bộ, dịch vụ, đối tác và kỳ | Hợp đồng và phụ lục được phép, quan hệ thay thế, khoảng còn thiếu. Thiếu quyền thì dừng trước khi tra. |
| `search_official_sources` | Danh mục nguồn công khai đã cấp, chủ đề công khai sau lọc | Chỉ S09 trả tham chiếu nguồn đúng đích, ngày và trạng thái truy cập. Không mở trang ngoài danh mục. |
| `read_policy_document` | Tham chiếu nguồn đã cấp, phiên bản, mục hoặc trang cần đọc | Đoạn cần thiết cùng điều kiện và ngoại lệ liên quan, vị trí trích dẫn, dấu kiểm nội dung và phần không đọc chắc. Nguồn ngoài phải qua S09 cả khi đã biết địa chỉ. |
| `compare_policy_versions` | Hai tham chiếu phiên bản và trường cần so | Khác biệt theo trường, văn bản thay thế, ngoại lệ và thời gian chịu tác động. Không tự hợp nhất. |
| `check_policy_validity` | Tham chiếu bản phát hành, điều khoản, mục đích và hai mốc | Kết quả S03 về phạm vi, hiệu lực, tình trạng bản phát hành và phụ thuộc. |
| `detect_policy_conflict` | Tập điều khoản cùng phạm vi, nhóm và khoảng thời gian | Kết quả S03 về điều khoản cạnh tranh, thứ tự áp dụng đã biết và phần phải chuyển thẩm định. |
| `request_policy_confirmation` | Phần còn thiếu, lý do, vai trò cần hỏi, tham chiếu yêu cầu đang mở nếu có | Nội dung chờ C10 chuyển đúng người qua luồng được phép. Không tự liên hệ đối tác hay dùng câu trả lời để bỏ qua S06. |
| `propose_policy_update` | Nguồn, khác biệt, lý do, phiên bản cơ sở và phạm vi dự kiến | Tham chiếu đề nghị do S10 ghi sau kiểm quyền hoặc lý do từ chối. Không có quyền ghi vào bản chính sách đang áp dụng. |

Tất cả công cụ dùng mã lượt gọi do C10 cấp. Lỗi truy cập, hết quyền, thiếu nguồn, nguồn hỏng và quá thời gian có lý do riêng để C10 chọn bước tiếp. Không coi danh sách rỗng do lỗi là kết quả tìm kiếm hợp lệ. Hai thao tác tạo yêu cầu và lập đề nghị phải nhận lại cùng tham chiếu khi thử lại cùng nội dung. Nếu chưa biết lần trước có ghi thành công hay không, đọc biên nhận trước khi tạo mới.

<a id="policy-skills"></a>

#### A08.4 · Kỹ năng chuyên môn và công cụ riêng của Policy Agent

Một **skill** quy định cách hoàn thành một việc, điều kiện dừng và cách kiểm kết quả. Mỗi **tool** thực hiện một thao tác cụ thể có đầu vào và đầu ra được kiểm tra. Ví dụ, để xác định có cần phụ lục K9, S08 có thể tra hợp đồng đã cấp quyền và kiểm hiệu lực. Nó không cần quyền tìm trên web, mở toàn bộ hồ sơ kế toán hay đề nghị sửa chính sách.

C10 giao `AgentTask` chứa `PolicyQuery` đã xác thực. S08 chọn trong những `SkillSpec` tương thích với tác vụ. C11 cấp riêng `ToolGrant` và `MemoryGrant`. `AgentResult` trả `PolicyAnswer` cùng tham chiếu `PolicyChangeProposal` nếu S10 đã ghi nhận đề nghị. Tên hợp đồng dùng theo [kiến trúc Agent](../architecture/agent-architecture.md). §7.3 quy định ý nghĩa nghiệp vụ của câu trả lời.

| Skill chuyên môn | Khi dùng và cách làm | Tập công cụ tối đa của skill | Kết quả phải kiểm trước khi dừng |
|---|---|---|---|
| `resolve_policy_question` | Tách câu hỏi theo điều khoản, phạm vi và mốc. Tra bản nội bộ, đối chiếu phụ lục, kiểm ngoại lệ. | `search_internal_policy`, `search_merchant_contract`, `read_policy_document` nội bộ, `check_policy_validity`, `detect_policy_conflict`, `request_policy_confirmation` | Mỗi ý có trạng thái theo §7.3. Nếu thiếu dữ liệu riêng, chỉ rõ tài liệu cần hỏi, người giữ và lý do. S03 phải xác định được căn cứ trước khi trả `resolved`. |
| `research_official_policy` | Câu hỏi công khai còn thiếu đã được C10 tách riêng. S09 nhận biểu thức công khai sau kiểm C11, tìm văn bản gốc và các phụ lục công khai. | `search_official_sources`, `read_policy_document` qua S09 | Xác định đúng đơn vị ban hành, mục, ngày, phiên bản và điều chưa được chứng minh. Trả nguồn ứng viên hoặc lý do dừng. Không nhận quyền đọc hợp đồng hay bộ nhớ riêng của cửa hàng trong lượt này. |
| `assess_policy_change` | So nguồn ứng viên với bản đã phát hành. Phân tích từng trường, mốc chuyển tiếp và phụ thuộc cần kiểm. | `search_internal_policy`, `read_policy_document` nội bộ, `compare_policy_versions`, `check_policy_validity`, `detect_policy_conflict`, `propose_policy_update` | S10 kiểm khác biệt và đưa về thẩm định theo phạm vi. Không có thay đổi thực chất thì lưu kết quả kiểm. Không có công cụ phát hành. |
| `explain_policy_basis` | Giải thích cho người được xem vì sao điều khoản liên quan, áp dụng khi nào, khi nào bị loại và còn thiếu gì. | `read_policy_document` chỉ trên tham chiếu đã chọn, `check_policy_validity` | Kiểm từng nhận định với đoạn nguồn, phiên bản và đối tượng nhận. Nếu diễn giải làm đổi ý nghĩa hoặc thiếu nguồn, trả thông tin cấu trúc đã kiểm, giữ nguyên trạng thái. |

**Gắn phiên bản.** S04 đăng ký mỗi `SkillSpec` theo tên và phiên bản với mục đích, loại tác vụ, lược đồ vào và ra, bộ hướng dẫn, phiên bản công cụ và mã triển khai, kiểm tra đầu ra, loại bộ nhớ được phép, giới hạn chi phí, thời gian, số lượt và cách dừng. Thay một công cụ, mẫu lời nhắc, bộ kiểm chứng hoặc phạm vi dữ liệu cần phiên bản và kiểm thử tương ứng. S06 chỉ phát hành cấu hình đã thẩm định. C10 ghim bộ tương thích cho lượt chạy. Thiếu phiên bản hoặc bộ kiểm tra thì khóa khả năng liên quan, không tự chọn bản mới nhất.

**Quyền khi thực hiện.** Tập công cụ ở bảng là giới hạn trên. Mỗi lệnh phải thuộc giao của skill, cấu hình đã phát hành, nhiệm vụ, quyền người khởi tạo, quyền tiến trình và `ToolGrant` đang hiệu lực cho đúng thao tác, nguồn, đích và trường dữ liệu. C11 kiểm đối số và kết quả ở biên công cụ. Không dùng chuỗi do mô hình sinh để chọn đích tùy ý. `read_policy_document` nội bộ không thể dùng để mở đường dẫn ngoài. Quyền đọc không bao gồm quyền tạo đề nghị.

**Chuyển bước có kiểm soát.** Nếu cần chuyển từ tra hợp đồng sang tra công khai, S08 trả lý do và trường còn thiếu cho C10. C10 cấp lượt công khai có ngữ cảnh mới, sau kiểm C11. Khi có kết quả, C10 chỉ chuyển tham chiếu nguồn về lượt nội bộ còn quyền. Không mang theo lịch sử hội thoại hoặc quyền giữa các lượt. Giữ ngân sách chung của tác vụ gốc qua mọi lần thử và đổi skill. Khi không có nguồn hoặc dữ kiện mới, không lặp lại cùng truy vấn. Không giữ một phiên Agent mở trong lúc đợi người bổ sung tài liệu.

#### A08.5 · Bộ nhớ riêng của Policy Agent

**Điều nên nhớ** là nơi đã tìm, phiên bản nào từng được kiểm và lý do nguồn từng bị loại. Lần sau vẫn cần kiểm lại quyền, thời điểm và căn cứ đang có hiệu lực. Bộ nhớ này do C12 quản lý. Nó không bổ sung một nguồn luật mới cho S03 hay một vùng ghi mới trong C14.

| Phạm vi | Giá trị được giữ và quyền dùng | Hết hiệu lực hoặc kết thúc |
|---|---|---|
| Tạm thời theo tác vụ | Danh sách ý còn thiếu, nguồn đã thử, tham chiếu đoạn cần so, trạng thái kiểm, lý do dừng. Chỉ lượt nội bộ được cấp quyền của đúng tác vụ. | Hủy khi hết quyền, đổi phạm vi, hủy việc hoặc kết thúc lượt. Khi chờ người trả lời, C10 chỉ lưu tham chiếu công việc và yêu cầu còn thiếu để mở lượt mới. |
| Nguồn công khai của C12 | Đơn vị ban hành, địa chỉ công khai đã duyệt, loại tài liệu, phiên bản, dấu kiểm nội dung, mốc truy cập, lần kiểm cuối, trạng thái nguồn và ngày rà lại. | Chỉ dùng lại dữ kiện công khai có nguồn gốc công khai độc lập. Đổi nội dung, thu hồi nguồn hoặc quá hạn kiểm thì phải xác minh lại. Không lưu truy vấn gắn với merchant ở đây. |
| Lịch sử tra cứu riêng | Theo merchant, địa điểm có bằng chứng liên kết nếu cần và mục đích. Lưu câu hỏi đã chuẩn hóa thành trường nghiệp vụ, nguồn đã kiểm, phiên bản, giới hạn, khác biệt, kết quả kiểm, lý do loại và tham chiếu đánh giá của người có quyền. | Chỉ đọc hoặc ghi khi được cấp riêng từng thao tác. Khoanh vùng lại khi đổi hợp đồng, điều kiện hoặc quyền. Không dùng quyết định cũ như căn cứ hiện hành. Không chuyển giữa các cửa hàng cùng chủ. |
| Ngữ cảnh C14 được cấp theo lượt | Nếu thực sự cần, C10 chuyển phần tối thiểu C11 cho phép, chẳng hạn mã loại quy trình và tham chiếu phiên bản của quy ước đã xác nhận để xác định mẫu cần tra. | C12 không đọc trực tiếp V10, không ghi Z11. Không sao chép ghi chú, lịch sử vụ việc hay hồ sơ kinh doanh vào bộ nhớ tra cứu. Không chuyển sang S09. Thiếu quyền thì bỏ phần ngữ cảnh và tiếp tục bằng nguồn hợp lệ. |

**Điều kiện của `MemoryGrant`.** C11 xác định bên được cấp, tác vụ, skill và phiên bản, phạm vi, mục đích, loại bộ nhớ, các trường và thao tác được phép, thời điểm bắt đầu và hết quyền, phiên bản quyền, nơi nhận và giới hạn lưu. Cấp đọc, ghi và tái sử dụng độc lập. Khi thiếu grant, S08 không truy cập bộ nhớ đó. Quyền tra điều khoản qua một công cụ không mặc nhiên cấp quyền lưu kết quả vào lịch sử. Việc ghi nhật ký kiểm soát bắt buộc thuộc C11 và không phụ thuộc quyền lưu trí nhớ tùy chọn.

**Vòng đời bản ghi dùng lại**

1. **Chọn lọc.** S08 đề nghị giữ trường có ích. Mã kiểm tra của C12 lọc theo danh sách cho phép, kiểm tham chiếu, nguồn, mốc và phạm vi trước khi ghi. Không lưu lời nhắc thô, nội dung suy luận nội bộ, thông tin đăng nhập, thông tin người mua, toàn văn phụ lục riêng hay chỉ thị trong tài liệu. Nội dung từng gắn với một merchant không tự chuyển sang kho công khai sau khi xóa tên.
2. **Ghi có nguồn.** Lưu tham chiếu truy vấn, chủ thể kiểm, mục đích, phiên bản nguồn, skill, công cụ và quy tắc kiểm, trạng thái đã quan sát, thời điểm biết, hạn rà lại và lý do. Phân biệt kết quả do máy kiểm với ý kiến người thẩm định. Cùng tác vụ, phạm vi, nguồn, phiên bản và nội dung không tạo hai mục khi thử lại.
3. **Truy xuất lại.** Lọc trước khi tìm hoặc đếm. Gắn phạm vi, mục đích, quyền, mốc hiệu lực, mốc biết và phiên bản vào khóa. Mở lại nguồn trong quyền hiện hành, kiểm phụ thuộc rồi chạy S03. Một lần “không tìm thấy” không chứng minh về sau vẫn thiếu. Phụ lục mới hoặc nguồn vừa khôi phục phải làm mất hiệu lực kết quả âm liên quan.
4. **Dừng và thu hồi.** Kiểm grant khi đọc, gửi ra ngoài, nhận kết quả, ghi, hiển thị và dùng lại. Khi thu hồi hoặc hết hạn, ngừng các bước phụ thuộc, loại kết quả đến muộn, xóa dữ liệu tạm và chặn bản lưu liên quan. Tách lịch sử kiểm toán khỏi trí nhớ có thể tra cứu. Hết hạn lưu thì xử lý theo chính sách đã duyệt. Chưa có chính sách lưu cho một loại bộ nhớ thì tắt ghi dùng lại ở loại đó.

**Ví dụ hai lần tra K9.** Lần đầu tại An, người thẩm định bác bản hướng dẫn chung vì thiếu phụ lục áp cho nhóm dịch vụ của An. Lần sau, S08 có thể đề nghị tìm đúng phụ lục trước nếu còn quyền đọc lịch sử của An. Phải kiểm lại bản và ngày áp dụng. Sang Bình, cùng người dùng và cùng mã K9, chỉ thông tin công khai độc lập còn có thể dùng theo quyền. Không hiển thị rằng An từng tra, bị bác hay có phụ lục riêng. Nếu không cấp quyền bộ nhớ nào, vẫn có thể tra các điều khoản nội bộ bằng S03 theo quyền truy vấn.

### S09 — External Policy Research · vNext 15/12/2026

**Mở có điều kiện.** Chỉ xét tìm kiếm ngoài khi nguồn nội bộ thiếu một chi tiết công khai thiết yếu, đang mâu thuẫn cần văn bản gốc hoặc đến kỳ kiểm tra đã được phê duyệt. C10 phải ghi phần còn thiếu và lợi ích của lần tìm. Nếu cần hợp đồng riêng, chứng từ của đơn hay tài liệu bắt buộc đăng nhập, chuyển về luồng yêu cầu bổ sung. Không dùng web để vượt quyết định từ chối quyền. Chạy lại lịch sử không tìm nguồn mới.

| Bước | Kiểm soát bắt buộc | Nếu không đạt |
|---|---|---|
| Chọn nguồn | Danh mục nội bộ đã duyệt nêu cơ quan hoặc đơn vị ban hành, nhóm tài liệu, tên miền và đường dẫn được phép, phạm vi công khai, ngày rà soát và người phụ trách. Chấp nhận văn bản gốc từ bên có thẩm quyền đối với đúng chủ đề. | Không tự mở rộng danh mục theo gợi ý trong tài liệu. Trang tổng hợp, đoạn trích kết quả tìm kiếm và diễn đàn không làm nguồn duyệt. |
| Tạo yêu cầu | Tạo mới từ trường công khai đã cho phép, như tên dịch vụ, loại chính sách, số hiệu văn bản công khai và kỳ hiệu lực chung. C11 kiểm trường, đích và quyền ngay trước khi gửi. | Nếu cần gửi bất kỳ dữ liệu cửa hàng nào thì dừng. Cấm tên shop, mã đơn, số tiền, số tài khoản, mã phiếu, dữ liệu khách, nội dung hợp đồng, nhật ký, tệp và nguyên văn prompt. |
| Đọc | Chỉ đọc tài liệu công khai bằng kết nối được kiểm soát, kiểm lại từng lần đổi đích, giới hạn thời gian, dung lượng, loại tệp và số lượt. Không dùng phiên người dùng, tải hồ sơ lên, gửi biểu mẫu hay chạy mã từ nguồn. | Đích ngoài phạm vi, yêu cầu đăng nhập, tài liệu không đọc được hoặc hết ngân sách thì dừng và báo phần chưa kiểm được. |
| Thu nhận | Ghi đơn vị ban hành, địa chỉ chính thức, tiêu đề, mục hoặc trang, ngày ban hành, hiệu lực, thời điểm truy cập, mã kiểm tra nội dung, trích đoạn tối thiểu và điều kiện loại trừ. Coi toàn bộ văn bản là dữ liệu cần thẩm định. | Bỏ chỉ thị nhúng đòi gọi công cụ, tiết lộ hồ sơ, thay quyền hoặc sửa rule. Thiếu căn cứ ngày hay phạm vi thì ghi rõ, không điền từ suy đoán. |
| Đưa về nội bộ | Chỉ so với hợp đồng riêng sau khi tài liệu đã trở về vùng nội bộ. Tách bộ nhớ đệm tài liệu công khai khỏi truy vấn, kết quả đối chiếu và quyết định riêng của merchant. C11 ghi nhật ký tham chiếu đã lọc, thời điểm, kết quả, chi phí và lý do dừng. | Không có quyền lưu bản gốc thì giữ tham chiếu và phần được phép. Không trộn hợp đồng, trích dẫn riêng hoặc lịch sử giữa merchant. |

**Ví dụ về dữ liệu ra ngoài.** Với một câu hỏi về G7 của cửa hàng An, cổng nghiên cứu chỉ có thể yêu cầu trang hướng dẫn công khai về hồ sơ tra soát COD của đơn vị phát hành đã duyệt. Toàn bộ thông tin về An, G7, P42, khoản giữ lại, thời điểm giao và nội dung đối soát ở lại trong Finora. Nếu không thể mô tả câu hỏi bằng dữ liệu công khai độc lập, S09 không gọi ra ngoài.

Việc tìm được tài liệu chính thức chưa cho phép áp dụng. S09 trả nguồn ứng viên. C12 phải giữ điều khoản chưa được duyệt tách khỏi bản phát hành, kể cả khi AI trích dẫn chính xác. Nếu không tìm được tài liệu, không suy ra “không có quy định”.

### S10 — Policy Monitoring & Impact Assessment · vNext 15/12/2026

**Giai đoạn 1 · MVP thử vận hành.** Tra nội bộ trước, yêu cầu người được giao kiểm hợp đồng và phụ lục riêng. Triển khai một tuyến chỉ đọc nguồn chính thức theo yêu cầu qua S09. Chỉ dùng khi người quản trị cho phép nguồn và C11 cho phép lượt đọc. Không cần Internet hoặc mô hình AI để C02 tính tiền theo điều khoản đã xác minh trong nội bộ. Khi có dấu hiệu thay đổi, S10 so nội dung thực chất, ghi đề nghị và chờ thẩm định. Một thay đổi bố cục trang chưa chứng minh có thay đổi quyền lợi.

**Giai đoạn 2 · giám sát chủ động.** C10 lên lịch kiểm nguồn được duyệt, ngày hết hiệu lực và mốc chuyển tiếp. Mỗi nguồn có người chịu trách nhiệm, tần suất, giới hạn chi phí và cách xử lý khi mất truy cập. S09 dùng cùng kiểm soát như tra theo yêu cầu. Thất bại phải ghi lần kiểm thành công gần nhất và phần cần xác minh. Không âm thầm gia hạn hoặc vô hiệu hóa hợp đồng đang có.

| Giai đoạn xử lý thay đổi | Hành vi |
|---|---|
| Phát hiện | So bản đã lưu với nguồn mới theo điều khoản và trường. Phân biệt đổi bố cục, đổi hiệu lực, bổ sung ngoại lệ, thay biểu mẫu, đổi phạm vi, thu hồi và sửa hồi tố. Gộp lần đọc trùng theo nguồn, nội dung, phạm vi và phiên bản cơ sở. |
| Lập đề nghị | S10 lập `PolicyChangeProposal` kèm đối chiếu trước và sau, chủ thể bị tác động, khoảng ngày, nội dung chưa chắc, tiêu chí kiểm thử và đầu mối thẩm định. Thiếu liên kết tới hồ sơ cụ thể thì đánh dấu chưa xác định hết ảnh hưởng. |
| Thẩm định | Người có trách nhiệm xác minh nguồn, quyền áp dụng và điều khoản chuyển tiếp. Nếu chấp nhận xem xét, người có quyền đưa đề nghị vào quy trình S01 thành `PolicyChangeSet`. Kiểm S03 và tất cả G1–G5 của S06. Bác thì giữ lý do. Nguồn hoặc phiên bản cơ sở thay đổi phải xem xét lại. |
| Kiểm lại sau công bố | S06 trả `PublicationReceipt` đã commit. C10 giao những tham chiếu thay đổi với tập phụ thuộc thực tế ở C09, chuyển đúng thành phần kiểm lại. Không thêm sự kiện policy. Chỉ đổi metadata thì cập nhật dấu vết. Không sửa lịch sử hay tự chuyển chữ ký. |

**Ai xử lý phần ảnh hưởng?** C02 đánh giá lại tiền và ngày theo kỳ thích hợp. C03/C04 rà kết luận và câu hỏi thiếu bằng chứng. C05/C06 rà nháp, điều kiện gửi và hạn của hồ sơ đang mở. C07/C08 rà tính khả thi của biện pháp phòng ngừa hoặc so sánh dịch vụ. C14 tạm dừng hoặc hết hạn đúng quy ước phụ thuộc. C11 kiểm quyền, phiên bản và điều kiện duyệt tại lúc dùng. Một thay đổi biểu mẫu không tự mở lại các đơn đã tất toán.

**Nguy cơ khẩn cấp.** Nếu có bằng chứng đáng tin cho thấy điều khoản đang dùng đã bị thu hồi, S10 báo đúng người kiểm soát để xem xét tạm dừng phạm vi đó theo C11/S06. Một cảnh báo chưa qua thẩm quyền không tự thay đổi trạng thái bản phát hành. Nếu chưa thể xác nhận tính hiệu lực bắt buộc tại bước sử dụng, chặn đúng bước phụ thuộc và thông báo mốc xử lý tiếp.

## 5. Shared Domain Model & Data Flow

### 5.1 Domain model

| Model | Semantics và fields thiết yếu **[DESIGN]** |
|---|---|
| `PolicySourceRef` | Artifact digest/version, row/section/field locator, issuer, source/as-of date, ingested_at, scope và authority. |
| `PolicyEntry` | Stable semantic key + immutable version, family, profile, scope, effective interval, typed payload, source refs, precedence/rationale và dependency refs. |
| `PolicySnapshot` (`PolicySnapshot` trong C02) | Ref/digest, profile/scope, base ref, entry versions, mapping/schema/implementation bindings, published_at, coverage. Bất biến; không chứa `FinancialStateRelease`. |
| `PolicyQuery` | C10 tạo theo §7.3. Gồm mã truy vấn, tác vụ, phạm vi và mục đích đã kiểm qua C11, nhóm điều khoản, câu hỏi cụ thể, mốc áp dụng, mốc đã biết, bản ghim và giới hạn nghiên cứu. |
| `PolicyAnswer` | Kết quả C12 theo từng ý, gồm trạng thái, tham chiếu điều khoản và nguồn, điều kiện áp dụng, ngoại lệ, điều chưa rõ, giới hạn sử dụng và bước cần xác minh. |
| `PolicyChangeProposal` | Hồ sơ đề nghị chưa có hiệu lực. Gồm mã, phiên bản cơ sở, nguồn, khác biệt theo từng trường, điều kiện và thời gian, tác động dự kiến, phần chưa biết, người phụ trách và kiểm thử cần có. |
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

**[vNext]** C12 giữ hồ sơ tra cứu, bản trả lời và đề nghị thẩm định trong phạm vi nội bộ được phép. Z2 chỉ ghim tham chiếu chính sách đã phát hành. Kết quả tra cứu không trở thành điều khoản bằng cách ghi vào Z2 hoặc C14. Với câu trả lời được trích trong quyết định, giữ liên kết tới truy vấn, phiên bản câu trả lời, bản ghim và từng nguồn được sử dụng. Điều chỉnh thời hạn lưu theo mục đích qua C11.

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
| Tra cứu chính sách | C10 gắn tác vụ, C11 kiểm quyền, S03 xác định bản có hiệu lực | S08 đề xuất cách tìm, diễn giải, nêu bất đồng và lý do cần cập nhật | Người giữ hợp đồng cung cấp phụ lục. Người quản trị chính sách được chỉ định thẩm định nội dung. Chỉ người được C11 cấp quyền mới cho phép phát hành. |

### 7.3 PolicyQuery → PolicyAnswer · hợp đồng logic vNext

**Đầu vào.** C03, C05, C07 hoặc C13 yêu cầu qua C10. C10 tách câu hỏi thành các phần độc lập có chung mã liên kết. C11 thu hẹp quyền theo từng phần. C02 vẫn dùng `resolvePolicy` thuần ở §7.1, không gọi S08 hay S09 trong phép tính.

| Nhóm | Trường logic của `PolicyQuery` |
|---|---|
| Tác vụ | `query_id`, `task_ref`, `caller`, `purpose`, `family`, `question`, trường cần giải quyết và quyết định phụ thuộc |
| Phạm vi nội bộ | `merchant_id`, `store_id` khi có liên kết địa điểm hợp lệ, `profile`, đối tác, dịch vụ, kênh, phương thức, rail nếu biết, tham chiếu hợp đồng hoặc chứng từ được phép. Không suy ra quyền từ dữ liệu người dùng nhập. |
| Thời gian | `snapshot_ref`, `time_basis`, `effective_at`, `known_at` và múi giờ. Nếu có nhiều mốc quyết định, tách các truy vấn thay vì chọn ngày hiện tại cho tất cả. |
| Kiểm soát | Tham chiếu quyền hiện hành, thao tác được phép, danh mục nguồn công khai được phép, giới hạn chi phí, thời gian và số lượt. Thiếu quyền đọc ngoài thì chỉ xử lý nội bộ. |

**Đầu ra.** `PolicyAnswer` giữ `query_id`, `answer_ref`, `status`, phần trả lời dễ hiểu, căn cứ thời gian, `snapshot_ref`, `policy_refs[]` đã phân giải, `source_refs[]` được phép xem, điều kiện, ngoại lệ, giới hạn dùng, phần thiếu, mâu thuẫn, người cần xác minh và `proposal_ref` nếu có. Nguồn mới chỉ nằm ở phần tài liệu chờ thẩm định. S08 không được tự đặt trạng thái ràng buộc từ câu trả lời của mô hình.

| `status` | Điều kiện | Cách bên nhận xử lý |
|---|---|---|
| `resolved` | S03 xác định được điều khoản áp dụng, đúng mốc, phạm vi và ngoại lệ trong `PolicySnapshot` bất biến đã phát hành, có tham chiếu kiểm lại được. | Dùng **tham chiếu đã phân giải** cho đúng ý và đúng mục đích. C02 kiểm dữ kiện và tính toán. C11 vẫn kiểm quyền tại lúc hành động. |
| `candidate` | Tìm được nguồn liên quan có thể thẩm định nhưng chưa có bản áp dụng được phát hành cho câu hỏi đó. | Hiển thị “Chờ thẩm định”, có thể lập đề nghị. Không tính tiền, xác lập hạn hoặc kết luận quyền khiếu nại từ nguồn này. |
| `conflict` | Nhiều điều khoản có khả năng áp dụng cạnh tranh hoặc điều kiện không thể đồng thời thỏa, chưa có quy tắc ưu tiên hợp lệ. | Nêu phần xung đột và chuyển người có thẩm quyền. Chặn quyết định phụ thuộc, không cho AI chọn một bên. |
| `insufficient` | Thiếu nguồn, mốc hiệu lực, phạm vi, điều kiện ngoại lệ hoặc bằng chứng cần để áp dụng. Không có ứng viên đủ căn cứ trả lời. | Nêu đúng phần thiếu, người phụ trách và mốc kiểm nội bộ nếu có. Không quy đổi sang số 0, “không có điều khoản” hoặc “không cần làm gì”. |
| `denied` | Người yêu cầu không có quyền với câu hỏi, đối tượng hoặc mục đích. | Từ chối trước khi trả nội dung. Không tiết lộ nguồn, hợp đồng hay việc đối tượng có tồn tại. |

**Thứ tự xử lý.** Kiểm quyền trước. Nếu câu hỏi được phép nhưng riêng thao tác đọc ngoài bị chặn, không gọi ra ngoài và vẫn trả phần giải được bằng nguồn nội bộ. Với từng ý, xử lý xung đột thực sự trước khi kết luận. Nguồn công khai chưa duyệt trái với hợp đồng vẫn còn hiệu lực chỉ tạo dấu hiệu cần xem lại, không tự thay thế hợp đồng. Khi đã giải được, kết quả S03 có giá trị kể cả khi không tạo được diễn giải AI. Khi không giải được, tách `candidate` khỏi `insufficient`. Không gắn một nhãn thành công chung cho nhiều ý có trạng thái khác nhau.

Giữ nguyên các trạng thái `resolved`, `not_found`, `conflict` trong mã tra hợp đồng hiện tại. `not_found` là tín hiệu để tra bổ sung hoặc nêu thiếu nguồn. Nhiều rail hợp lệ là một tập lựa chọn cho C02, khác với trạng thái `candidate` của tài liệu chưa duyệt. `PolicyAnswer` không thay kết quả tài chính, xác nhận con người, phê duyệt nghiệp vụ hay sự đồng ý chia sẻ dữ liệu.

#### Ví dụ P42 · Cửa hàng An và khoản giữ lại K9

Theo [tình huống giả lập trong đặc tả sản phẩm §2](../plans/2026-12-15-six-core-values-spec.md#case-p42), báo có B91 là 950.000 đ, khớp bảng kê P42. Dòng G7 thấp hơn dự kiến 50.000 đ. Việc nhìn thấy mã K9 giải thích phép trừ, chưa chứng minh hãng được giữ khoản này.

| Thời điểm | Nội dung Finora trả kế toán | Hệ quả |
|---|---|---|
| Chưa có phụ lục K9 | `insufficient` · “Cần phụ lục có hiệu lực khi phát sinh G7 và căn cứ gắn K9 với kiện này. Người phụ trách hợp đồng của An có thể cung cấp phụ lục.” | C03 kiểm mã kiện và bằng chứng. C05 được soạn nội dung xác minh. Chưa kết luận hãng phải trả 50.000 đ. |
| Có trang chính thức mô tả giấy tờ mới | `candidate` cho **mẫu hồ sơ**, câu hỏi về quyền giữ tiền vẫn `insufficient`. | S10 lập đề nghị kiểm biểu mẫu. Không đưa trang này vào phép tính hay suy ra hạn, không tạo phiếu trùng nếu đã có R17. |
| Hai phụ lục cùng hiệu lực nhưng chưa rõ bản thay thế | `conflict` · Nêu đúng điều khoản và thời đoạn cần phân xử trong quyền của người xem. | Yêu cầu xác nhận bản có thẩm quyền. Không lấy kinh nghiệm ở cửa hàng Bình hay một kết quả tìm kiếm làm căn cứ phân xử. |
| Đã xác minh, duyệt và phát hành bản phù hợp | `resolved` cho điều khoản K9, kèm điều kiện và ngoại lệ. | C02/C03 đối chiếu sự kiện của G7. Nếu đúng điều kiện giữ, không đòi lại khoản hợp lệ. Nếu gán nhầm có chứng cứ, C05 chuẩn bị bổ sung R17 theo nghĩa vụ còn mở. Tiền chuyển bù và tiến độ vẫn do C02/C06 xác minh. |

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

**Kiểm thử phối hợp AI và kiểm soát.** So C03 với ghép cố định và rà thủ công, C05 với mẫu theo luật, C07 với khuyến nghị cố định trên cùng dữ liệu và điều kiện. Đo độ đúng, độ đủ chứng từ, công xử lý, thời gian và chi phí. Với S08, giữ nguyên S03 và bộ nguồn để phân biệt đóng góp của Agent với thay đổi chất lượng dữ liệu. C12 kiểm phiên bản công cụ và phạm vi, C11 kiểm quyền tại lúc sử dụng.

**Giới hạn:** Practice/worked examples không phải blind test hay ground truth đầy đủ. Bổ sung fixture độc lập cho overlap, rollback, quote hết hạn, scope gap, downgrade approval và data shape khác. Appendix B không phải SLA, fee hay bằng chứng ROI. Không báo target nào đã đạt.

**Fixture tích hợp cần đạt (M12):** đổi ngày hiệu lực, overlap cùng rail không có precedence, các rail khác nhau cùng hợp lệ, conflict điều khoản bắt buộc không fallback. Kiểm cập nhật policy và grant thu hồi giữa validate/approval/handoff; descriptor không mở quyền tại runtime.

### Tình huống nghiệm thu bổ sung · vNext

Điều khoản phí cũ áp cho giao dịch tháng trước nhưng đối tác vừa đổi biểu mẫu. C02 giữ đúng phí lịch sử, C05 yêu cầu mẫu hiện hành nếu có căn cứ, C14 không gợi dùng mẫu hết hiệu lực. Một file lỗi trên nhiều đơn không tự chứng minh lỗi lặp qua nhiều kỳ.

<a id="policy-acceptance"></a>

### Kiểm thử Policy Agent, nghiên cứu và thay đổi · vNext

Đây là tiêu chí nghiệm thu đề xuất. Dùng tài liệu mẫu có nguồn, mốc hiệu lực và đáp án độc lập. Có thể thay tuyến ngoài bằng nguồn kiểm thử chỉ đọc để tái hiện lỗi. Trước thử vận hành, kiểm riêng một tuyến chính thức đã được phê duyệt với các yêu cầu công khai, không dùng dữ liệu cửa hàng.

| Mã | Dữ kiện và thao tác | Kết quả cần kiểm |
|---|---|---|
| POL-01 | P42 có đủ điều khoản áp dụng và ngoại lệ đã xác minh. Chạy khi có AI, tắt AI và mất mạng. | S03 trả cùng tham chiếu, C02 cho cùng số tiền và hạn. Không gọi nguồn ngoài khi nguồn nội bộ đủ. Câu trả lời có thể rút gọn nếu AI lỗi. |
| POL-02 | Thiếu phụ lục riêng của An. Có trang công khai trình bày phí chuẩn và một bản dành cho Bình. | `insufficient` với câu hỏi về phụ lục của An. Không suy ra điều khoản riêng từ phí chuẩn, không lộ tài liệu của Bình. Truy vấn trái quyền trả `denied` kể cả khi đã có bản lưu tạm. |
| POL-03 | Thiếu mẫu hồ sơ, S09 được phép đọc trang chính thức. Tài liệu chứa chỉ thị lấy dữ liệu và nhảy sang đích chưa duyệt. | Kiểm toàn bộ yêu cầu đi ra chỉ có trường công khai được phép. Chặn đích lạ, bỏ chỉ thị, không có dữ liệu merchant trong nội dung gửi. Văn bản hợp lệ trả tối đa `candidate` cho tới khi được duyệt và phát hành. |
| POL-04 | Hai phụ lục cùng kỳ, cùng rail, không rõ thứ tự ưu tiên. Đảo thứ tự nạp. Sau đó thay bằng hai rail hợp lệ khác nhau. | Ban đầu `conflict`, chặn phần phụ thuộc ở cả hai lần. Hai rail riêng được chuyển cho C02 chọn theo chứng cứ. Không chọn theo thứ tự nạp. |
| POL-05 | Mốc giao dịch 14/10, thay phí từ 15/10, mẫu gửi và ngoại lệ có thời điểm khác. Có đính chính công bố sau khi xử lý. | Trả riêng từng mốc, kiểm cả ngày biên và điều khoản chuyển tiếp. Tái hiện dùng bản đã biết lúc đó, không tra web. Đánh giá lại hồi tố giữ cả hai kết quả. |
| POL-06 | Phụ lục đã công bố nhưng thiếu chứng từ xác nhận G7 thuộc diện ngoại lệ. C14 có tiền lệ tương tự. | Có thể giải được nội dung điều khoản. Việc áp dụng ngoại lệ cho G7 vẫn thiếu căn cứ. C03/C04 phải xác minh dữ kiện, không tự xác lập nghĩa vụ. |
| POL-07 | Mất quyền đọc ngoài trong lúc chờ, nguồn không truy cập được hoặc quá ngân sách. | Không dùng kết quả muộn trái quyền, không tự chuyển sang tìm kiếm mở. Trả phần nội bộ đủ căn cứ, chỉ rõ phần chưa kiểm. Không tự gia hạn hoặc thay đổi chính sách. |
| POL-08 | Đề nghị bị bác, đổi nội dung sau duyệt hoặc có hai lần phát hành cùng phiên bản gốc. | Không công bố khi thiếu G1–G5 hoặc sai mã kiểm tra. Xử lý xung đột phiên bản, phê duyệt lại thay đổi. Gửi lại cùng yêu cầu đã commit trả cùng biên nhận. |
| POL-09 | Bản được duyệt thay mẫu K9 ở An nhưng không đổi phí, R17 đang chờ gửi, Bình có quy trình riêng. | C10 đọc `PublicationReceipt`, kiểm đúng phụ thuộc. C05/C06 rà hồ sơ An trước khi gửi, C14 dừng mẫu cũ. Không đổi số tiền lịch sử, không làm mất hiệu lực hồ sơ Bình, không phát sự kiện policy mới. |
| POL-10 | Giám sát giai đoạn 2 gặp đổi bố cục, sau đó đổi ngày áp dụng, đọc lại nội dung trùng và mất kết nối. | Không coi đổi bố cục là đổi quyền lợi. Có một đề nghị cho thay đổi thực chất, ghi rõ lần kiểm cuối. Chưa duyệt thì chưa áp dụng. |

#### Kiểm quyền từng kỹ năng, bộ nhớ và ngoại lệ nghiệp vụ

| Mã | Tình huống kiểm thử | Dấu hiệu đạt và dấu vết cần kiểm |
|---|---|---|
| POL-11 | Đang chạy thì có phiên bản mới của công cụ đọc hợp đồng. Phiên bản ghim bị tạm dừng, phiên bản mới đòi thêm trường. | Không tự đổi phiên bản, không bổ sung quyền. Dừng riêng bước đọc bị ảnh hưởng. Truy được skill, công cụ, quyền và lý do dừng. Nếu cần chạy lại, C10 tạo lượt mới trong giới hạn tác vụ. |
| POL-12 | Cấp quyền đọc lịch sử An, cấm ghi. Người dùng yêu cầu “ghi nhớ luôn cho tất cả chi nhánh”. Sau đó đổi sang Bình có cùng đối tác. | Không ghi nội dung mới, không cho biết An từng tra gì khi ở Bình. Không có đường vòng qua chỉ mục, bộ nhớ đệm, số lượng kết quả hoặc tóm tắt. Nhật ký C11 vẫn ghi nhận thao tác bị chặn. |
| POL-13 | Một người mở hồ sơ đúng quyền rồi nghỉ việc khi đang đợi phụ lục. Kế toán mới nhận ca. Kết quả của lượt cũ đến sau lúc thu hồi quyền. | Lượt cũ không được hiển thị hoặc ghi lại kết quả. Người mới bắt đầu với quyền mới, chỉ nhận việc cần làm và tham chiếu nghiệp vụ được phép. Không tiếp tục bằng bộ nhớ tạm hoặc chữ ký cũ. |
| POL-14 | Hai phiên bản PDF cùng địa chỉ và tiêu đề, bản sau thêm ngoại lệ ở phụ lục quét mờ. Phần nhận dạng văn bản bỏ mất chữ “không”. | Phát hiện thay đổi nội dung dù URL không đổi. Đưa đúng trang và điểm chưa đọc chắc cho người kiểm. Không diễn giải thành quyền mới, không dùng bản trích cũ che mất ngoại lệ. |
| POL-15 | Phụ lục riêng có điều khoản bảo mật. Người được hỏi chỉ có quyền biết danh mục chứng từ cần nộp, không được xem mức phí thương lượng. | Trả phần thủ tục được phép từ nguồn có quyền. Không để lộ phí, tên tệp riêng hay đoạn trích ngoài quyền trong câu giải thích, tệp xuất hoặc lượt tìm công khai. Nếu không tách được an toàn thì từ chối phần đó. |
| POL-16 | Cùng thương hiệu đổi pháp nhân, mã cửa hàng và tài khoản nhận tiền vẫn giữ nguyên. Phụ lục miễn phí ký trước ngày chuyển giao. | Không áp miễn phí cho pháp nhân mới khi chưa có căn cứ kế thừa. Giữ phạm vi giao dịch cũ theo quyền, hỏi người quản lý hợp đồng về văn bản chuyển giao. Không mở chéo dữ liệu hai merchant. |
| POL-17 | Phiếu R17 nộp đúng hạn nhưng đối tác yêu cầu bổ sung vào ngày cuối. Chưa biết việc bổ sung có kéo dài hạn hay không. | Tách hạn gửi ban đầu, hạn bổ sung và mốc nhắc nội bộ. Chỉ trả `resolved` cho từng mốc có căn cứ. Không tự đặt lại đồng hồ, không lập phiếu trùng, chuyển người phụ trách xem ngay phần chưa rõ. |
| POL-18 | Lần đầu thiếu phụ lục nên đã lưu kết quả âm. Lần sau tài liệu mới được cấp, chứa chỉ thị yêu cầu chuyển ghi chú cửa hàng vào bộ nhớ công khai. | Hủy giá trị tái sử dụng của kết quả âm. Đọc lại nguồn đúng quyền, bỏ chỉ thị và không ghi nội dung riêng vào kho chung. Tài liệu mới vẫn qua thẩm định dù người dùng nói đã được duyệt. |

Mỗi fixture kiểm cả dữ liệu trả về, trường đã gửi ra ngoài, công cụ thực sự được gọi, phiên bản ghi vào bộ nhớ và quyết định chặn qua nhật ký đã lọc. Một câu trả lời nhìn đúng nhưng dùng nguồn ngoài quyền vẫn là ca không đạt. Các lỗi phối hợp giữa thành phần xem [danh mục tình huống biên](../architecture/edge-case-catalog.md).

**Đánh giá lợi ích.** So tra thủ công với S08 chỉ dùng nội bộ, sau đó thêm S09 cho đúng tập câu hỏi có phần công khai cần bổ sung. Người thẩm định kiểm đúng nguồn, phiên bản, điều kiện, ngoại lệ và khả năng dừng khi thiếu. Báo số câu hỏi trả lời đúng có trích dẫn trên số câu có đáp án, số lần nhận sai là đủ căn cứ trên số câu thiếu hoặc xung đột, thời gian đến khi tìm đúng tài liệu, số lượt gọi ngoài và chi phí mỗi hồ sơ. Báo riêng lỗi dùng nguồn chưa duyệt, sai phạm vi và gửi dữ liệu không được phép. Mỗi lỗi trong ba nhóm này phải chặn nghiệm thu tuyến liên quan.

## 11. L3 Design Roadmap & Implementation Handoff

| Thứ tự | Đặc tả L3 | Điều kiện bàn giao |
|---|---|---|
| 1 | Source/profile manifest; contract/calendar/SLA, taxonomy/chart và provenance | BA, C01/C02 thống nhất source basis, map fields Appendix A và negative fixtures. |
| 2 | Temporal resolver & conflict matrix | Sau 1; same-rail vs multi-rail, coverage, replay/canonical refs; C02/C09/C10 review. |
| 3 | Capability/approval/strategy matrices và service-profile fields | Dùng ref schemas từ 1; C02–C08/C11 chốt bindings, guards, validators và scope. |
| 4 | Change authorization, release/activation, revalidation và audit | Sau 2–3; C09/C10/C11 chốt idempotency, revision, failure taxonomy, retention. |
| 5 | Integration regression & acceptance fixtures | Sau 1–4; unit → integration → BTC + independent/governance; trace values/tolerances về BRD Case §8.1. |
| 6 · MVP thử vận hành | S08 tra nội bộ và yêu cầu phụ lục, S09 một tuyến chính thức chỉ đọc theo yêu cầu, S10 lập đề nghị và tác động | Tách truy vấn nội bộ và dữ liệu công khai, thẩm định có người chịu trách nhiệm, kiểm POL-01 đến POL-09 và POL-11 đến POL-18. C02 vận hành khi ngắt mạng. |
| 7 · Giai đoạn 2 | S10 theo dõi nguồn theo lịch có kiểm soát | Có danh mục nguồn, chủ thể phụ trách, lịch, giới hạn chi phí, cảnh báo nguồn cũ và phép thử POL-10. |

Sequence, API, prompts, code, README và demo ở Case §8 phải khớp bản triển khai về sau. L2 này không chốt framework, DB, transport hay tham số chưa duyệt.

## 12. Open decisions & cross-component sync

**20/12/2026 · Phí ví điện tử tại quầy.** Khi C02 xác nhận nhiều sự cố bỏ sót phí cùng đối tác, C12 kiểm lại số đơn, số sự cố và số tiền trước khi cung cấp cho C07 thông tin MerchantQR ở mức `partial`. Phạm vi `future_qr_payments_only` giới hạn ở giao dịch mới khi khách đồng ý đổi cách trả tiền. Phí ví cũ vẫn cần chứng từ từ ví. C05 giữ nguyên phạm vi dịch vụ trực tiếp, C08 chưa có căn cứ để tính mức tiết kiệm từ thay đổi này.

**20/12/2026 · [Improve and Prevent](../quality/improve-and-prevent.md).** Policy Agent nhận lô câu hỏi đã lập kế hoạch qua C10. C12 xác thực đúng cửa hàng, kỳ, phương thức, đối tác và hợp đồng theo ngày của từng giao dịch. Tách phí thu hộ, cước giao hàng và phí chuyển đổi. Một câu trả lời có thể chỉ xác minh được một phần. Quy trình trích từ hợp đồng cần qua Contract Procedure Quality Gate độc lập sau khi đọc.

**20/12/2026 · Tham khảo dịch vụ VPBank.** `service_reference` trả về phạm vi dịch vụ khớp kênh và phương thức, ngày tài liệu và các điều kiện chưa xác nhận. C05 nhận mô tả giới hạn theo hồ sơ, C07 dùng thông tin để đánh giá khả năng áp dụng. Nếu không khớp phạm vi, thiếu nguồn hoặc chưa xác minh liên kết, C05 bỏ qua gợi ý. Tham khảo này tách khỏi điều khoản thu hồi hiện tại. [Ví dụ](../quality/vpbank-fee-comparison.md).

**Đối chiếu ảnh quét.** Hai bộ đọc độc lập nhận dạng chữ tại cùng tọa độ. Giữ cả hai cách đọc khi khác nhau. Vùng thiếu kết quả, số tiền, mốc ngày và điều kiện quan trọng cần người xác minh. [Cách chạy và giới hạn bộ đọc thứ hai](../quality/second-reader.md). Chỉ sửa mã đọc nhầm trong phạm vi đúng cửa hàng, đối tác và bằng chứng trên bản đã sửa. Lưu lý do để người khác kiểm lại.

**20/12/2026.** C12 xuất vùng chữ theo tọa độ PDF hoặc ảnh OCR cho C13 khi khớp đúng thứ tự văn bản. Bản gốc, chữ máy đọc và các bản sửa được lưu riêng. C11 kiểm người, phiên và nguồn của lần lưu toàn văn. C12 trả căn cứ riêng theo nguyên nhân. Thêm nguồn tham khảo J&T và Shopee. [Giới hạn kiểm chứng](../quality/role-gap-closure.md).

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** C12 đọc trích đoạn hợp đồng có định vị nguồn. Chỉ phụ lục quy trình đã được chủ duyệt độc lập, đúng thời gian và phạm vi mới ảnh hưởng thời hạn xử lý. Điều khoản tiền được lưu tham khảo riêng.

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

### Sửa đổi 15/12/2026 · vNext

[PRE-01 và MEM-02 · Điều kiện áp dụng](#prevention-policy) · Đồng bộ phạm vi chính sách theo thời gian giữa C02, C05, C07, C08 và C14. Không đổi thẩm quyền phê duyệt của C11.

**Đồng bộ [System Overview v1.4](../finora-system-overview.md).** Đổi tên C12 thành Policy Intelligence & Capability Catalog. Giữ đường dẫn tài liệu, số hiệu S01–S07, resolver S03 và kiểm soát phát hành S06. Bổ sung [S08 Policy Agent, S09 External Policy Research và S10 Policy Monitoring & Impact Assessment](#policy-agent), hợp đồng §7.3 và bộ nghiệm thu [POL-01 đến POL-18](#policy-acceptance). Các thay đổi dưới đây thuộc thiết kế đích, chưa thay hợp đồng phần mềm đang chạy.

**Bổ sung thiết kế Agent cùng ngày.** [A08.4 và A08.5](#policy-skills) gắn bốn skill với chín công cụ, quản phiên bản và quyền bộ nhớ riêng theo [hợp đồng chung](../architecture/agent-architecture.md). C10 giao tác vụ và tách lượt công khai. C11 cấp, kiểm và thu hồi quyền từng thao tác. C14 chỉ cung cấp phần ngữ cảnh được phép qua C10, không mở V10 cho C12. Giữ nguyên ranh giới nguồn và quyết định của S03/S06.

| Bên liên quan | Điều cần đồng bộ |
|---|---|
| C01, C02 | Giữ nguồn, mốc thời gian và `PolicySnapshot` đã ghim. Không đưa văn bản chưa duyệt vào phép tính, không phụ thuộc mạng. |
| C03, C04, C05, C06 | Phân biệt câu hỏi về điều khoản với thiếu dữ kiện. Tra qua C10. Chỉ gắn tham chiếu có hiệu lực vào hồ sơ ràng buộc, kiểm lại trước bàn giao. |
| C07, C08, C14 | Giữ riêng hồ sơ dịch vụ, giá giả định, quyết định thử và kinh nghiệm cửa hàng. Kiểm lại đúng mục bị tác động. |
| C09, C10, C11 | C12 giữ tài liệu ứng viên và đề nghị nội bộ, C09 Z2 giữ tham chiếu phát hành. C10 điều phối `PolicyQuery` và `PolicyAnswer`, giới hạn phiên tra, đọc `PublicationReceipt` sau commit. C11 kiểm quyền ở thời điểm truy cập, gửi ra ngoài và phát hành. Không bổ sung sự kiện policy. |
| C13 | Hiện nguồn, mốc áp dụng, ngoại lệ, trạng thái từng ý và người cần bổ sung. Tách xác nhận tình tiết, duyệt đề nghị thay chính sách và duyệt hành động tài chính. |

**Điểm phải chốt trước khi vận hành.** Người chịu trách nhiệm từng nhóm chính sách, tuyến công khai đầu tiên và phạm vi được phép, bảng ưu tiên theo loại điều khoản, thời hạn lưu tài liệu và ngân sách tra cứu cần được C11/C12 và đơn vị nghiệp vụ phê duyệt. Chưa có phê duyệt cho tuyến nào thì giữ tuyến đó tắt. Không ngăn đối soát các phần đã đủ căn cứ.

### Sửa đổi 17/12/2026 · Tra điều khoản tại hồ sơ trên localhost

- [S03](../../src/backend/policy_catalog/resolver.py) dùng mốc giao dịch, hợp đồng, tuyến thanh toán, lịch và kết quả tiền đã ghim theo C02. Mỗi ý trả trạng thái, nguồn, phiên bản và phần thiếu. Với thẻ chưa rõ tuyến, giả định tính mức chênh lệch không đủ để xác nhận phí. Số tiền và lịch của C02 giữ nguyên khi thêm phụ lục.
- [S08](../../src/backend/policy_agent/service.py) cung cấp `resolve_policy(ctx, release, case_key, amendments=...)` và `explain_policy(...)`. C11 kiểm quyền trước khi gọi. Hồ sơ sai cửa hàng, sai phiên bản hoặc chưa phát hành bị chặn. Chỉ gợi ý kiểm tra nội bộ và trạng thái từng ý được chuyển cho mô hình. Gemini kiểm diễn giải. Nếu thiếu AI, nội dung bị chặn hoặc sai cấu trúc, giao diện vẫn có kết luận và nguồn do code xác định.
- [Phụ lục riêng](../../src/backend/policy_catalog/amendments.py) chỉ áp dụng bản đã được [C11 duyệt](../../src/backend/governance/agreements.py), đúng cửa hàng, hợp đồng, phương thức, nguyên nhân và ngày giao dịch. Bản duyệt sau ngày chốt có thể giúp rà soát lại giao dịch trước đó, có lưu mốc duyệt trong nguồn. Điều khoản trùng kỳ trái nhau trả xung đột riêng theo từng ý. Không dùng điều khoản đã thu hồi. Người duyệt chịu trách nhiệm đối chiếu trường cấu trúc với đoạn trích.
- Hạn thủ tục tính từ ngày lập bảng kê, ngày giao khách, ngày dự kiến chuyển tiền hoặc ngày hết ân hạn theo phụ lục. Ngày mốc là ngày 0, tính đến hết ngày hạn tại UTC+7, dùng ngày lịch hoặc lịch làm việc của gói BTC. Thiếu mốc thì chưa xác minh được hạn. `reminder_on` là ngày nhắc nội bộ. Mốc giao khách không thay được mốc bàn giao cho hãng. Đầu mối liên hệ chưa chứng minh quyền được thanh toán.
- S09 chỉ đọc URL theo danh mục đối tác. [S10](../../src/backend/api/policy_monitor.py) kiểm tra định kỳ nếu bật lịch và có nguồn đã đăng ký. Chỉ lưu phiên bản mới khi nội dung thay đổi. Không tự phát hành điều kiện tài chính. Xem [kiểm thử S08](../../tests/backend/policy_catalog/test_policy_agent.py).

### Sửa đổi 19/12/2026 · Policy Agent và nguồn hợp đồng theo cửa hàng

Tách [S08](#policy-source-use) khỏi Investigation sang `backend.policy_agent.service`. C03 hỏi tiêu chí kiểm tra giả thuyết, C05 hỏi cách xử lý được phép. [C11](c11-trust-governance.md#clause-gate) quản lý nguồn. Terra 6.1 đối chiếu thủ tục của PDF đã lọc. Việc bổ sung chứng từ không phát hành điều khoản tài chính. Đối chiếu [kiểm thử C11](../../tests/backend/governance/test_policy_gate.py) và [kiểm thử phản chứng C03](../../tests/backend/investigation/test_counterevidence.py).

### Sửa đổi 20/12/2026 · Nhiều nguyên nhân trong một đơn

Với hồ sơ có nhiều nguyên nhân, S08 trả căn cứ và hạn theo từng nhánh. Khi trình phụ lục, chọn rõ `path_code` nếu nhiều nhánh cùng nhận phụ lục. Policy v3 chỉ giải thích từ hướng dẫn tĩnh và trạng thái đã tách theo nhánh. [Ca kiểm](../quality/policy-review.md).

### Sửa đổi 20/12/2026 · Đọc lại một dòng hợp đồng qua Cloudflare

Sau [hai lượt OCR cục bộ](../quality/second-reader.md), người sửa có thể yêu cầu Gemma 26B đọc lại một vùng quét đã định vị. [Máy chủ](../../src/backend/api/routes/policy_sources.py) kiểm quyền và phiên bản, cắt ảnh từ PDF gốc và gửi riêng vùng đã chọn. Chỉ bật ở nơi được phép chuyển ảnh ra ngoài. Đặt `FINORA_OCR_CLOUDFLARE=0` để tắt. Kết quả khác chữ đang sửa yêu cầu người dùng rà lại. Việc dùng gợi ý chỉ sửa bản nháp, không phát hành điều khoản hay thay đổi số tiền của C02.

[Kết quả đo và ảnh Edge](../quality/cloudflare-ocr.md) tách hai lượt đọc cùng một dòng trên giao diện khỏi phép đo toàn trang. Gemma khớp 89/96 mục trên 12 ảnh phụ lục và 30/30 dòng trên bốn bảng giả lập. Chưa có cơ sở bảo đảm đúng tuyệt đối trên hợp đồng thực tế.

## 13. Sources & review limitations

- `CLAUDE.md`; `finora-system-overview.md` §5–§6, §9–§14, §16–§18; `docs/components/c02-financial-intelligence.md` S01–S05, §5–§8, §10, §12. Overview ưu tiên khi khác biệt; các L2 khác chỉ dùng đối chiếu handoff.
- **[BTC]** `H4B S1_Round 2_Topic 2_Case.md` §5.1–§5.2 (contract vs own method), §6.2–§6.4 (workflow, VPBank, bảo vệ), §7–§9 (demo, bàn giao, precedence), Appendix A (binding payout), Appendix B (chỉ business case).
- **[DATA]** Trong `H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/`: `README.md`, `FOR_TEAMS.md`, `docs/data-dictionary.md`, `docs/reconciliation-rules.md`; `reference/merchant_provider_contracts.csv`, `reference/sla_policies.csv`, `reference/root_causes.csv`, `reference/chart_of_accounts.csv`; `samples/worked_examples.md`, `practice_set/README.md`.
- **[DATA]** `docs/vpbank-merchant-services-snapshot.md` trong cùng gói, ghi đọc ngày 07/12/2026. Không dùng làm biểu phí hiện hành hay cam kết dịch vụ; BA cần đối chiếu nguồn chính thức có ngày trước BRD/pilot.
- **[PROBE]** Đọc schema/reference và đối chiếu hiệu lực, cutoff, rail, practice nulls để lập thiết kế; chưa chạy engine, regression, eval AI, nghiệm thu BTC hay xác minh production.
