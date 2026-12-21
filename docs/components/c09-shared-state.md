# C09 — Shared Financial & Merchant State

**Finora · Hack4Biz S1 · Round 2 · Topic 2**  
**Version:** 1.4 · 13/12/2026 — L2 freeze + sửa đổi vai trò và C14 (§12)
**Level:** L2 — Component Architecture  
**Status:** Đã chốt L2 (freeze 12/12/2026) theo integration review lần 1–4; chưa triển khai, chưa nghiệm thu bằng fixture liên component.  
**Parent:** [`finora-system-overview.md`](../finora-system-overview.md) (§4–5, §9–14, §16–18); consume hợp đồng `c02-financial-intelligence.md` (§6–7, §12 O10).

## 0. Phạm vi tài liệu

Tài liệu định nghĩa C09 — ranh giới dữ liệu logic dùng chung của Finora: các vùng trạng thái (state zones), quyền phát hành từng vùng, mô hình artifact bất biến có phiên bản, con trỏ hiện hành theo merchant scope, công bố nguyên tử, lineage/supersession, scoped views và outbox. Cùng với C10, tài liệu này là phần **State & Orchestration Design** mà overview §18 yêu cầu (data contracts, versioning, ownership, idempotency, failure handling). Đây là bản L2; không chốt database, schema vật lý, transport hay framework.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora và các component | Các component phối hợp giải quyết bài toán tổng thể như thế nào? |
| **L2 — Component Architecture** | **C09 và các subsystem** | **Trạng thái dùng chung được chia vùng, phát hành, phiên bản hóa, đọc và truy vết thế nào?** |
| L3 — Subsystem & Mechanism Design | Từng subsystem, cơ chế con | Cấu trúc dữ liệu, thuật toán CAS/lineage/view, edge case và kiểm thử cụ thể ra sao? |
| L4 — Implementation | Code, schema, storage | Lưu trữ bằng engine nào, schema vật lý, API kỹ thuật nào? |

- **[BTC]**: Ràng buộc đề bài; thứ bậc nguồn: clarifications log > Case > data package (Case §9).
- **[DATA]**: Quy ước của sandbox và data package.
- **[DESIGN]**: Đề xuất của đội, cần review và kiểm chứng.
- **[OPEN]**: Quyết định còn thiếu.
- **[PROBE]**: Quan sát thực nghiệm có phạm vi giới hạn, không thay nghiệm thu. Bản này không báo cáo probe runtime.

## 1. Component Overview

### 1.1 Goal

C09 cung cấp **một nguồn sự thật logic, nhất quán, có chủ sở hữu rõ ràng** cho mọi trạng thái mà nhiều component cùng sử dụng (P07). Nó trả lời:

1. **Active:** với merchant M và loại state Z, phiên bản nào đang hiện hành, được công bố khi nào, dựa trên inputs nào?
2. **Authority:** artifact này do component nào phát hành, qua cổng kiểm tra nào, theo run/command nào?
3. **Access:** principal hoặc component P được đọc gì, cho mục đích nào, ở scope nào, với mức che PII nào?
4. **Lineage:** artifact thay thế bản nào, phụ thuộc phiên bản nào; tham chiếu nào không còn hiện hành?
5. **History:** tại một thời điểm commit trong quá khứ, merchant thấy trạng thái gì (audit, replay, giải trình)?

C09 không tạo nội dung nghiệp vụ. Mọi con số, kết luận, phương án, phê duyệt lưu trong C09 đều do component sở hữu tạo ra; C09 bảo đảm chúng được lưu đúng chủ, đúng scope, không mất và được đọc nhất quán.

**[DESIGN]** C09 phục vụ Understand → Resolve → Prevention & Improvement; không có UI riêng hay Bank Console. Kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định; hai UI theo C13 §1.4 (overview v1.2 §2). Code C02 xác lập financial truth và `Obligation`; C05 chọn đề xuất hành động, code kiểm chứng, người có thẩm quyền duyệt và thực thi **ngoài Finora**. Baseline quan sát thuộc C02; assumptions và số liệu mô phỏng thuộc C08.

### 1.2 Responsibility & boundary

| Trong C09 | Ngoài C09 |
|---|---|
| Lưu artifact bất biến có phiên bản, content digest, provenance | C01–C08, C11–C13: tạo nội dung của từng zone |
| Kiểm tác giả artifact có thuộc owner của zone (ma trận có phiên bản) | C11: quyền của principal/người dùng, approval, consent, chính sách che PII |
| Active pointer theo `(tenant, merchant)`, revision/CAS | C10: điều phối publish, routing, retry, chạy lại khi conflict |
| Commit nguyên tử: artifacts + pointer + outbox records | C10: dispatch event từ outbox tới consumer |
| Lineage, supersession, dependency index; freshness cơ học khi đọc | C02: đánh giá thay đổi trọng yếu (FindingChanged); C06: quyết plan superseded/duyệt lại |
| Scoped views, read consistency, áp hook che PII của C11 | C13: trình bày, ngôn ngữ, UX |
| Kiểm referential integrity và scope integrity của commit | C02 Integrity Gate: kiểm financial invariants |
| History và truy vấn theo thời điểm commit | C11: audit trail nghiệp vụ (C09 cung cấp lineage để dựng) |

C09 không tính hay sửa số tiền, không suy luận root cause, không đánh giá mức "đáng kể" của thay đổi, không ghép dữ liệu giữa các merchant, không cấp quyền ghi toàn cục (overview §5) và không xóa lịch sử (overview §9).

### 1.3 Design principles

- **Immutable artifacts, movable pointers:** chỉ con trỏ hiện hành thay đổi, và chỉ bằng compare-and-set; nội dung đã commit không sửa tại chỗ. Sửa sai bằng phiên bản mới có lineage.
- **Single authority per zone:** mỗi zone (hoặc sub-zone) có đúng một component tác giả; component khác chỉ đọc hoặc gửi proposal vào zone của chính mình.
- **Atomic visibility:** không component nào đọc kết quả tính dở; release candidate chỉ tồn tại ngoài C09 cho đến khi commit thành công (overview §9, C02 §6.1).
- **Reference, don't copy:** zone khác tham chiếu artifact/version. Khi plan trích số để hiển thị, giữ ref nguồn để verifier của owner kiểm; C09 không tự kiểm nghĩa nghiệp vụ hoặc tạo bản sao tài chính có thẩm quyền.
- **Scope-first [BTC §6.4]:** mọi artifact có `merchant_scope`; mọi đọc/ghi lọc theo scope ngay tại C09 như lớp phòng thủ thứ hai sau C11. Dữ liệu của merchant này không bao giờ xuất hiện trong view của merchant khác.
- **No inference:** freshness/staleness là phép so sánh cơ học giữa ref và phiên bản hiện hành; ý nghĩa nghiệp vụ do owner quyết.
- **Logical boundary:** C09 là module logic trong modular monolith MVP; không bắt buộc service hay database riêng (overview §4, §16).

## 2. Component context

```mermaid
flowchart LR
    SRC["C01 Snapshot · C12 PolicySnapshot"] -->|Versioned input refs| ORC["C10 Workflow Orchestrator"]
    ENG["C02 Financial Intelligence"] -->|ReleaseCandidate and intents| ORC
    WORK["C03–C08: verification, recovery, strategy, simulation"] -->|Owner outputs| ORC
    GOV["C11 Trust & Governance"] -->|Approval, consent, audit| ORC
    UI["C13 Merchant Experience"] -->|Merchant Commands| ORC
    ORC -->|Authorized publication| STATE["C09 Shared State"]
    STATE -->|Receipt and committed intents| ORC
    STATE -->|Pinned evaluation input refs| ORC
    STATE -->|Scoped views| WORK
    STATE -->|Scoped views| UI
    STATE -->|Audit refs and history| GOV
    GOV -.->|Scope and masking policy| STATE
```

**[DESIGN]** Một đường commit logic qua C10 trong MVP. C10 là **committer**, không trở thành **author** của payload; quyết định chọn chiến lược chỉ do workflow ghi nhận từ lệnh merchant hợp lệ. Mũi tên C03/C04 → C09 ở C02 biểu thị ownership và luồng logic, không ấn định transport.

| Quan hệ | Consume / cung cấp | Ranh giới |
|---|---|---|
| C01, C12 → C09 | Consume `NormalizedDataSnapshot`, `CoverageReport`, `PolicySnapshot` refs | C01 xác định provenance nguồn và partition; C12 quản chính sách, hiệu lực và capabilities. |
| C02 → C09 | Consume `ReleaseCandidate`, integrity, event intents; phục vụ input refs qua C10 | C02 tính và xác minh; C09 commit, không tính lại. |
| C03, C04 ↔ C09 | Consume `EvidenceProposal`, `HumanDecision / Attestation / Unresolved`; view giới hạn | Không ghi financial truth; không hợp thức hóa attestation thành chứng từ. |
| C05, C06 ↔ C09 | Consume `ResolutionPlan`, `EvidencePackage`, `ResolutionCase`, `ActionStatus`, `CaseOutcome` | View Recovery có evidence/obligation; `CaseOutcome` tách `OutcomeEvaluation` C02. |
| C07 ↔ C09 | Consume `ImprovementPlan`, `ScenarioResult`, `Assumptions`, `VPBankComparison`; view baseline | Observe và simulate tách provenance; C09 không xếp hạng hoặc tính scenario. |
| C10 ↔ C09 | Consume command context đã xác thực; cấp commit receipt và intent records | C10 route, retry, invalidation và ghi nhận lựa chọn merchant. |
| C11 ↔ C09 | Consume `ValidationDecision`, `ApprovalRecord`, `ConsentRecord`, `AuditTrail`; cung cấp lineage | C11 quyết quyền, PII, consent, approval; C09 bảo vệ scope tại đường dữ liệu. |
| C13 ↔ C09 | Consume `Merchant Commands` hợp lệ qua C10; trả view cho ba lớp | C13 trình bày, không tự tính số hoặc cho phép duyệt. |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

| ID | Subsystem | Bài toán con | Cơ chế | Kết quả |
|---|---|---|---|---|
| S01 | Zone Registry & Write Authority | Ai được phát hành vào zone nào? | Ma trận ownership, command binding và gate attestation | Quyết định chấp nhận ghi |
| S02 | Artifact Store | Lưu nội dung bất biến và provenance | Append-only, content digest và typed refs | StateArtifact, ArtifactRef |
| S03 | Publication & Active Pointer | Công bố toàn bộ release khi có run đồng thời | Revision/CAS, read-set checks, idempotency | CommitReceipt, ActivePointer |
| S04 | Lineage & Dependency Index | Bản nào thay bản nào, ai phụ thuộc phiên bản nào? | Supersession, reverse dependencies, freshness cơ học | LineageGraph, FreshnessMarker |
| S05 | Transactional Outbox | Không mất intent, không phát trước commit | Record trong cùng unit; cursor/ack qua C10 | OutboxRecord, EventEnvelope |
| S06 | Scoped Views & Query | Ai đọc được gì, nhất quán tại mốc nào? | View catalog, read token, scope, mask | ScopedView, ReadToken |
| S07 | Schema Evolution & Retention | Đọc tương thích và giữ lịch sử có kiểm soát thế nào? | Versioned decoders, projections, retention classes | Schema compatibility và availability metadata |

**Cross-cutting mechanisms:** Commit Log là nhật ký kỹ thuật append-only, không thay AuditTrail của C11; Store Integrity Checker kiểm các invariant §8.

### 3.2 Architecture overview

```mermaid
flowchart TD
    PU["PublicationUnit from C10"] --> AUTH["S01 Write Authority"]
    AUTH -->|Authorized| PUB["S03 Publication & Active Pointer"]
    AUTH -->|Rejected| REJ["CommitRejection"]
    PUB -->|Revision or ref conflict| REJ
    PUB --> STORE["S02 Artifact Store"]
    PUB --> DEPS["S04 Lineage & Dependencies"]
    PUB --> OUT["S05 Transactional Outbox"]
    PUB --> LOG["Commit Log"]
    STORE --> VIEW["S06 Scoped Views"]
    DEPS --> VIEW
    PUB -->|Active pointers| VIEW
    EVOL["S07 Schema Evolution & Retention"] --> STORE
    EVOL --> VIEW
    GOV["C11 scope and masking policy"] --> VIEW
    VIEW --> RESULT["ScopedView + ReadToken + freshness"]
    OUT --> ROUTE["C10 dispatcher"]
```

S02–S05 và Commit Log cùng tham gia **một đơn vị nguyên tử**. S06 chỉ đọc trạng thái đã commit; không có đường đọc vào candidate hay giao dịch đang mở.

### 3.3 Ownership & interaction contracts

**State zones.** Z1, Z3–Z9 ánh xạ đủ các vùng nghiệp vụ của overview §9, kể cả những vùng tách theo owner. Z2 lưu ref `PolicySnapshot` của C12; Z10 chỉ là projection tùy nhu cầu [OPEN], không sao chép workflow store C10. Trong bảng, `merchant` trong khóa là toàn bộ cặp `tenant_id, merchant_id`.

| Zone | State | Artifact kinds chính | Author (owner) | Điều kiện commit | Active pointer key | Reader chính |
|---|---|---|---|---|---|---|
| Z1 | Source Snapshot | `NormalizedDataSnapshot`, `CoverageReport`, normalized evidence refs | C01 | Schema, provenance và merchant scope do C01 xác lập; evidence-only không tự tạo snapshot | (merchant, source_set) | C02 qua C10; C03/C04 theo task; C11 |
| Z2 | PolicySnapshotRef | Ref đến PolicySnapshot có version và hiệu lực | C12 | Ref đã được C12 công bố và cấp cho scope | (merchant, policy_profile) nếu cần projection | C02, C05, C08, C11 |
| Z3 | Financial State & Findings | `FinancialStateRelease` (C02 §7) | C02 (committer C10) | Integrity Gate pass + base revision khớp | (merchant) → release | Tất cả component, theo view |
| Z4a | Verification proposals | `EvidenceProposal`, `InvestigationResult`, `HumanQuestion` | C03 | Refs đúng task và scope, không coi proposal là evidence đã kiểm; `HumanQuestion` chỉ là hint cho C04 | Append-only theo task | C02 qua C10, C04, C11 kiểm/audit; C13 chỉ đọc provenance projection được phép |
| Z4b | Human verification | `VerificationQuestion`, `HumanDecision`, `Attestation`, `Unresolved` | C04 | C11 kiểm principal/assignment; question đã lọc, decision giữ provenance riêng với chứng từ C01 | (merchant, question_key) → revision/current status; decision append-only theo task | C02 qua C10, C04 và C13 theo quyền |
| Z5 | Recovery plan | `ResolutionPlan`, `EvidencePackage`, `FollowUpProposal` | C05 | Chỉ commit cùng intent `ResolutionPlanProposed` sau `ValidationDecision` C11 pass đúng digest/use; không lưu `VerifiedDraftCandidate` như plan active | (merchant, plan/subject key) → plan version | C06, C11, C13 |
| Z6 | Resolution State | `ResolutionCase`, `PlanBinding`, `ActionStatus`, `HandoffRecord`, `CaseOutcome` | C06 | Commit `plan_bindings[]` của C06 cùng CAS con trỏ active của case/membership; không suy binding từ Z5 hay approval. Handoff hậu gate C11, cùng intent `HandoffRecorded`; outcome tài chính pin `OutcomeEvaluation` của C02 | (merchant, case key); handoff bất biến theo exact action/intent | C05, C07, C11, C13 |
| Z7a | Prevention & Improvement / Plan | StrategyRecommendation, ImprovementPlan | C07 | Refs baseline, scenario, context; không ghi số mô phỏng có thẩm quyền | (merchant, strategy key) | C13 |
| Z7b | Prevention & Improvement / Scenario | `ScenarioResult`, `VPBankComparison`, `MonitoringComparison`; giả định và đánh đổi được ghi riêng | C07 | Giữ validity/assumptions; monitoring pin rollout, baseline/selection và post-release | Append-only theo scenario/comparison | C07, C10, C11, C13 |
| Z7c | Prevention & Improvement / Selection & rollout | `StrategySelection`, `RolloutRecord` | C10 ghi nhân danh merchant từ command C13 | C11 kiểm principal, scope và exact plan/version; selection không phải rollout hoặc approval | (merchant, selection key); exact rollout ref riêng | C07, C10, C13 |
| Z8 | MerchantContext | `MerchantContext` (goals, constraints, priorities, feedback đã xác nhận) | C13 qua command hợp lệ | C11 authz; đề xuất AI nằm trong output của owner đề xuất, không ghi vào Z8 | (merchant, context key) | C05, C07, C08, C13 |
| Z9 | Approval / Consent / Audit | `ApprovalRecord`, `ConsentRecord`, `ValidationDecision`, `GovernedDisposition`, `AuditTrail` | C11 | Binding theo kind; disposition pin obligation/basis và commit cùng continuation §5, consent revision theo purpose; audit giữ links có quyền | Consent active theo purpose; quyết định/audit append-only | C02 qua C10 nhận disposition; C06/C13 đọc projection và refs theo quyền |
| Z10 | WorkflowStatus ref [OPEN] | WorkflowStatus, không phải trạng thái nghiệp vụ | C10 | Nếu cần projection, chỉ C10 phát hành | (merchant, workflow key) | C10, C13 theo quyền |
| Z11 | Business Knowledge | `BusinessProfile`, `KnowledgeItem`, `KnowledgeCandidate`, `PatternAlert` | C14 | Refs nguồn đã commit; `verified` chỉ từ command người dùng đã qua C11; khóa merchant bắt buộc | (merchant, item key) → version; profile theo (merchant, as_of) | C03, C05, C07 qua V10; C13 qua V1; C11 audit |

Ghi chú:

- **Z3 có một tác giả:** C02. `VerificationTask` và verification status phát hành trong `FinancialStateRelease`; proposal/decision Z4 chỉ là input, không được nâng thành kết luận tài chính khi commit.
- **Z7c và Z8 do người quyết:** C10 ghi Z7c chỉ khi có command hợp lệ từ C13 đã qua C11; C10 không chọn chiến lược thay merchant (overview §9 "workflow ghi nhận quyết định merchant").
- **Z9 append-only:** approval gắn phiên bản plan cụ thể; không bao giờ trỏ lại sang phiên bản mới (overview §9, §11).
- **Z3 → Z7:** observed baseline vẫn thuộc Z3; Z7 pin `release_id` nguồn, không tạo hoặc sửa bản baseline quan sát.

**Subsystem contracts.**

| Subsystem | Input chính | Output và authority | Không làm |
|---|---|---|---|
| S01 | PublicationUnit, owner registry | Kiểm tác giả, command, scope, gate binding | Quyết quyền người dùng (C11), chạy lại gate |
| S02 | Artifact của owner | Lưu bất biến, cấp ArtifactRef, kiểm digest | Sửa nội dung, gộp artifact |
| S03 | Pointer moves, expected revisions, read-set guards | Áp dụng hoặc từ chối nguyên tử; cấp revision mới | Tự rerun, chọn bản mới hơn theo hash/thời gian |
| S04 | Input refs, supersedes, dependencies | Lineage, dependents, freshness marker | Quyết plan superseded hay cần duyệt lại |
| S05 | Intent của owner theo unit | Lưu record cùng commit, phục vụ cursor | Sinh event nghiệp vụ, gọi consumer |
| S06 | ViewRequest, policy C11, ReadToken | View nhất quán, đã lọc scope và che PII | Tính metric mới, diễn giải nghiệp vụ |
| S07 | Schema contract của owner, retention policy đã duyệt | Chọn projection hỗ trợ; báo không truy xuất được | Đổi nghĩa dữ liệu, tự quyết thời hạn lưu hoặc xóa audit |

## 4. Subsystem & Algorithm Strategy

Các mã dưới đây là **design inventory** ở L2; L3 phải đặc tả cấu trúc dữ liệu, thuật toán, failure modes và test. Không freeze tham số chưa có căn cứ.

### S01 — Zone Registry & Write Authority

**Purpose:** Chặn đường ghi chéo vùng, giả danh tác giả, và tái sử dụng verdict của bản khác.

| ID | Cơ chế | Phương pháp và đầu ra |
|---|---|---|
| C09-A1.1 | Ownership matrix | Bảng (zone, artifact kind) → author component, committer được phép, gate attestation bắt buộc, chính sách ref currency. Có phiên bản; thay đổi cần review như policy (P09). |
| C09-A1.2 | Author binding | Kiểm caller đã xác thực, capability theo zone/kind, task/run/command binding, principal khi có thao tác người dùng. Không tin `authored_by` trong payload. MVP in-process vẫn cần owner entry point và context không do agent/client tự cấp (O4). |
| C09-A1.3 | Gate attestation check | Ràng Integrity pass của C02 với chính candidate và binding của C11 với plan/digest/version, action/purpose và dependency liên quan. Đổi payload sau validation phải validate lại, không chạy lại gate trong C09. |
| C09-A1.4 | Scope check | Một `merchant_scope` mỗi unit, gồm tenant và merchant; kiểm command, payload, ref, cache key và index. Nguồn chưa có scope không vào view merchant. C12 công bố PolicySnapshot ref được cấp cho scope; không dereference merchant khác. |

Không chọn ACL chỉ ở UI hoặc `owner` tự khai. Edge: command được cấp quyền đọc không có quyền ghi; task khác merchant hoặc verdict đúng schema nhưng sai digest đều bị từ chối. Capability binding theo owner command context §5 và ma trận C11; [OPEN] materialization ở L3.

### S02 — Artifact Store

**Purpose:** Duy trì identity, provenance và section refs mà không thay đổi nội dung do owner phát hành.

| ID | Cơ chế | Phương pháp và đầu ra |
|---|---|---|
| C09-A2.1 | Artifact identity | `ArtifactRef = (zone, kind, merchant_scope, logical_key, artifact_version)`; `content_digest` kiểm nội dung canonical. `release_id` giữ nguyên identity theo inputs của C02, không đồng nghĩa với payload digest hoặc thứ tự commit. |
| C09-A2.2 | Append-only write | Không update/delete. Cùng logical key + cùng digest trong cùng commit idempotent trả về ref cũ. |
| C09-A2.3 | Canonical form & schema | Digest theo canonical contract của schema gốc; lưu nguyên payload nghĩa nghiệp vụ, không thay `unknown`/null thành 0. Schema không hỗ trợ bị từ chối ở đường ghi (S07). |
| C09-A2.4 | Provenance envelope | Owner, command/run, refs + digests, schema/policy/engine version khi phù hợp, `as_of` của payload, lúc commit, loại nguồn và PII class; giữ nguyên nhãn quan sát, attestation, proposal, simulation. |
| C09-A2.5 | Addressable sections | Release lớn chia thành section (orders, findings, obligations, ...) có thể đọc theo khóa; sub-ref dạng `release_ref#finding:{finding_key}@{finding_version}`. Cách băm theo cây là [OPEN] (O6). |

Không chọn bản sao mutable cho mỗi consumer. Edge: cùng `release_id` nhưng payload digest khác là conflict toàn vẹn, không overwrite; nếu tách section thì không được trả release tài chính thiếu part như hợp lệ. **[OPEN]** Canonical bytes và tổ chức sections (O5–O6).

### S03 — Publication & Active Pointer

**Purpose:** Chỉ công bố release đã pass, trên đúng base revision và read set đủ điều kiện publish.

| ID | Cơ chế | Phương pháp và đầu ra |
|---|---|---|
| C09-A3.1 | PublicationUnit | Gói artifacts, pointer moves `(pointer_key, expected_revision, new_ref)`, ref currency checks, outbox records, continuation nội bộ nếu áp dụng và idempotency key; all-or-nothing theo §5. |
| C09-A3.2 | Revision / CAS | Revision là số nguyên đơn điệu theo pointer. `expected_revision` lệch → `revision_conflict` kèm revision hiện tại. Không so độ mới bằng hash hay timestamp (C02 §7). |
| C09-A3.3 | Ref currency check | Trong cùng write boundary, kiểm active revisions của inputs mà workflow yêu cầu còn mới (ví dụ snapshot/policy) và các dependency theo contract. Ref lịch sử dùng làm provenance không mặc định phải current. Guard finding version có thể dùng sub-entity thay vì bắt toàn release không đổi. |
| C09-A3.4 | Idempotent commit | Khóa theo scope, loại operation/owner và idempotency key. Sau auth, cùng key và digest của unit → receipt gốc, kể cả active đã tiến tiếp; khác digest → `idempotency_mismatch`. Cùng release đã active chỉ dedupe nếu publisher chứng minh đúng cùng publication, không có mutation/intent khác. |
| C09-A3.5 | Run mode isolation | Replay chỉ đọc theo C02 §6.3. Nếu lưu kết quả lịch sử phục vụ audit [DESIGN][OPEN], dùng bản append-only riêng, không đổi active, không phát event xử lý hiện hành. |
| C09-A3.6 | Per-merchant unit | Batch nhiều merchant = nhiều unit độc lập; một active financial pointer mỗi scope. Các zone khác có thể có pointer riêng. Không có unit đa merchant. |

Không chọn last-write-wins. Edge: hai candidate khác nhau dùng cùng revision chỉ một thắng; worker cũ không được thay expected revision rồi gửi lại candidate cũ. **[DESIGN]** (chốt theo integration review G04 / G05) Read set và publication ở §5; `ordinal` dùng để ổn định thứ tự trong unit, không là guard freshness. [OPEN] Report batch (O1).

### S04 — Lineage & Dependency Index

**Purpose:** Giữ refs tái lập đúng bản gốc, đồng thời phát hiện dependency không còn hiện hành mà không sửa payload.

| ID | Cơ chế | Phương pháp và đầu ra |
|---|---|---|
| C09-A4.1 | Supersession chain | Phiên bản mới của logical key ghi `supersedes`; chuỗi active là tuyến tính, không chu trình. Lịch sử không bị xóa. |
| C09-A4.2 | Reverse dependency index | Index ngược từ ref (kể cả sub-ref finding/obligation) → artifacts phụ thuộc (plans, approvals, strategies, decisions). |
| C09-A4.3 | Mechanical freshness | So với head của read snapshot; báo `current`, `superseded`, `references_superseded`, `references_absent` hoặc `freshness_unknown` nếu không thể đối chiếu. Không gắn `current` cho ref đã mất/không đọc được. |
| C09-A4.4 | Lineage traversal | Trả typed edges có quyền: plan → finding/evidence, approval → action/plan, outcome → evidence/evaluation. C11 dùng để dựng audit; không yêu cầu chuỗi có đủ mọi node khi chưa duyệt hoặc chưa có outcome. |

Không chọn cờ stale mutable. Edge: ref gốc vẫn resolve dù finding không xuất hiện trong release mới; finding giữ version không có nghĩa mọi dependency khác còn current. C06 quyết supersession nghiệp vụ, C11 kiểm approval trên head tại thời điểm ghi. **[DESIGN]** (chốt theo integration review G05) Dùng read-set tối thiểu theo capability ở §5/O11.

### S05 — Transactional Outbox

**Purpose:** Giữ trạng thái và tín hiệu hậu commit nhất quán khi crash hoặc gửi lại.

| ID | Cơ chế | Phương pháp và đầu ra |
|---|---|---|
| C09-A5.1 | Outbox in unit | Record chỉ được tạo từ event envelope đi kèm PublicationUnit, commit cùng artifact/pointer. Không có đường phát event ngoài commit. |
| C09-A5.2 | Deterministic event id | Tạo từ scope, identity của publication đã commit và khóa intent ổn định trong unit. Phân biệt nhiều intent cùng type; retry cùng publication trả lại event IDs cũ. |
| C09-A5.3 | Cursor & ack | Thứ tự theo `(commit_seq, ordinal)` trong scope. C10 ack sau khi xử lý bền hoặc bàn giao bền theo contract; failure có thể giao lại. Consumer có dedupe theo `event_id`/operation key, không hứa exactly-once delivery. |
| C09-A5.4 | Thin events | Envelope chỉ chứa refs, khóa và tóm tắt không PII; consumer đọc nội dung qua view với ref đã ghim. |

Không chọn dual write hoặc event broker bắt buộc. Crash trước dispatch hoặc sau xử lý nhưng trước ack không tạo case/action/approval trùng; không bỏ cursor qua intent chưa giữ bền. **[DESIGN]** (chốt theo integration review N08 / G04) C10 sở hữu `DurableRouteReceipt`/cursor theo C10 §4/§7; retry profile và phần L3 theo C10 §5/§12.

### S06 — Scoped Views & Query

**Purpose:** Một snapshot nhất quán, đúng principal, purpose, scope và tối thiểu dữ liệu; không cung cấp SQL/raw state cho agent.

| ID | Cơ chế | Phương pháp và đầu ra |
|---|---|---|
| C09-A6.1 | View catalog | View có tên, mục đích, zone/field được phép, reader hợp lệ (bảng dưới). Không có truy vấn tự do vào toàn bộ zone (overview §9). |
| C09-A6.2 | Read token | Resolve pointers tại một `commit_seq`; UI không trộn findings N với metrics N+1. Token ghim snapshot, không phải quyền đọc hay bảo đảm dữ liệu còn current ở head. Token không khả dụng → lỗi có kiểu, không tự nâng sang bản mới. |
| C09-A6.3 | Scope enforcement | Giao scope của principal, purpose, view và task/case với scope yêu cầu. Recheck cả ref/edge và pagination, kể cả cache hit. Nguồn chưa gán scope chỉ ở quarantine của nguồn; không đưa vào agent/UI bằng ngoại lệ. |
| C09-A6.4 | Masking hook | Consume policy từ C11, áp allowlist và che dữ liệu trước khi trả. Kiểm quyền hiện hành cả khi dùng token cũ; quyền/consent thu hồi chặn sử dụng tiếp, không xóa lịch sử. Không lộ raw buyer PII qua prompt, log, video hoặc export không được phép. |
| C09-A6.5 | Freshness metadata | Mỗi view kèm mốc snapshot, refs/revisions, `as_of`/thời điểm publish khi phù hợp, coverage và freshness; consume `WorkflowStatus` [OPEN] từ C10 nếu cần báo lỗi lần cập nhật gần nhất. |

| View | Reader | Nội dung chính |
|---|---|---|
| V1 MerchantStateView | C13 | Không gian kế toán và Màn chủ doanh nghiệp (projection theo vai trò), gồm tri thức/cảnh báo/profile Z11: release, coverage, case/plan/action, scenario và approval summary theo quyền; approver chỉ nhận lát cắt được giao. |
| V2 RecoveryContextView | C05 | Finding, Obligation, evidence theo case; MerchantContext, case history, AllowedCapabilities/PolicySnapshot refs; không có danh bạ approver hoặc công cụ thực thi. |
| V3 VerificationScopeView | C03; C04 theo quyền | Records trong evidence scope của `VerificationTaskBinding`; C04 đọc `HumanQuestion` hint nếu có. C13 nhận projection `VerificationQuestion` đúng assignment, current revision/status và hạn; không nhận hint thô hoặc answer của người khác. |
| V4 PreventionContextView | C07 | Observed metrics + `release_id`, findings/outcomes theo phạm vi, goals/constraints và scenarios tách rõ nhãn; không mặc định cấp buyer-level data. |
| V5 SimulationBaselineView | C07 | Baseline quan sát pin release, policy refs và inputs được phép, assumptions do C07 sở hữu. |
| V6 GovernanceAuditView | C11 | Refs/lineage, plan/action version, approvals, consent theo purpose, evaluation/outcome và mốc commit; export kiểm quyền và mask riêng. |
| V7 WorkflowStatusView [OPEN] | C13 | Trạng thái do C10 cung cấp nếu cần projection: running, pending, degraded; không trả log kỹ thuật thô. |
| V8 EvaluationInputView | C10 thay C02 | Refs bất biến và read-set revisions để dựng `EvaluationContext`; không mở cho agent. |
| V9 ResolutionStateView [OPEN] | C06 | Plan/finding dependencies, case history, decision refs và `OutcomeEvaluation` để C06 xử lý lifecycle. |
| V10 KnowledgeView | C03, C05, C07 | Z11 cắt theo mốc T của task (`valid_from ≤ T`, observed từ dữ liệu ≤ T), lọc `subject`, nhãn tier và "dùng làm căn cứ"; chỉ trong một merchant. C14 đọc committed refs Z1–Z9 qua view nội bộ khi rút tri thức. |

Không chọn một view toàn quyền dùng cho mọi reader. Edge: cursor, token hoặc ref scope cũ không được dùng sau revoke; `not_found` không tiết lộ object của tenant khác. **[OPEN]** Allowlist field và độ dài token L3; mask theo C11 §5.

### S07 — Schema Evolution & Retention

**Purpose:** Cho reader cũ đọc được nghĩa tương thích, giữ lịch sử theo policy mà không rewrite artifact.

| ID | Cơ chế | Phương pháp và đầu ra |
|---|---|---|
| C09-A7.1 | Version envelope | Phân biệt artifact version, `schema_version`, view version và event schema. Owner chốt nghĩa trường; C09 giữ decoder/projection theo kind và version. |
| C09-A7.2 | Compatible evolution | Ưu tiên trường optional, giữ semantics cũ, không bỏ qua trường ảnh hưởng quyền hoặc tiền. Reader cũ chỉ nhận projection không mất nghĩa; trường chưa biết là absent/unknown, không tự sinh default nghiệp vụ. |
| C09-A7.3 | Breaking evolution | Thêm contract version và consumer fixtures; hỗ trợ song song projection/decoder trước khi producer đổi. Reader không tương thích nhận `unsupported_schema`; không âm thầm parse, migrate in-place hay sửa digest cũ. |
| C09-A7.4 | Retention classes | MVP giữ release, refs/inputs, approval/consent và audit chain còn cần cho nghiệm thu; không purge tự động. C11 quyết policy theo loại artifact, PII, purpose và hold [OPEN]; C09 thực thi archive/expiry chỉ khi policy có hiệu lực, không làm mất history tham chiếu cần truy vết. |
| C09-A7.5 | Availability | Archive vẫn đúng ref/digest và kiểm quyền. Nếu payload được phép hết hạn hoặc redact bắt buộc, công bố availability marker tối thiểu theo C11; không thế bằng dữ liệu mới, không tuyên bố replay đầy đủ, không purge record active/đang bị pin hoặc hold. |

Không chọn migration ghi đè hoặc giữ PII vô hạn theo mặc định. Edge: archived evidence chưa sẵn sàng không phải evidence không tồn tại; read token hết hạn khác artifact hết retention. **[OPEN]** C02/C10 chốt compatibility matrix; C11 chốt thời hạn, quyền và thủ tục PII (O5, O7, O12).

<a id="memory-scope"></a>

### MEM-01 và MEM-02 · Phiên bản khi dùng bộ nhớ · vNext 15/12/2026

Thiết kế mục tiêu · Chưa nghiệm thu trên phần mềm.

Z11 thuộc C14. V10 phục vụ C03, C05 và C07. V1 cấp cho C13 phần được phép hiển thị. Áp dụng hợp đồng đọc và ghi của C14 trước khi truy vấn, đếm kết quả hoặc truy tìm theo độ tương đồng. Gắn phạm vi merchant, điểm bán được xác thực nếu có, tác vụ, mục đích, phiên bản quyền, hiệu lực và mốc biết vào các tham chiếu và khóa bộ nhớ đệm liên quan. Thiếu liên kết điểm bán không cho truy vấn mục riêng của điểm khác.

Gắn bản kết quả của Agent với phiên bản mục đã dùng và phần đề xuất phụ thuộc. Khi nguồn, quyền hoặc hiệu lực thay đổi, kiểm tra lại cả lúc phục vụ bản lưu tạm. Ghi thay đổi C14, dấu vết C11 và ý định phát sự kiện theo cùng ranh giới nhất quán. Không cho một lần phát lại tạo hai mục hay hai lần sử dụng. Bản bàn giao lấy trạng thái đang mở mới nhất từ C06 theo quyền và chốt dữ liệu, không đọc tóm tắt lịch sử thay cho trạng thái sống.

### Phiên bản chính sách và phụ thuộc · vNext 15/12/2026

Z2 tiếp tục trỏ tới `PolicySnapshot` bất biến đã được C12 công bố. C09 gắn kết quả của bên sử dụng với tham chiếu truy vấn, trạng thái `PolicyAnswer`, mục và phiên bản thực dùng, phạm vi, thời điểm nghiệp vụ và mốc đã biết. Giữ riêng tham chiếu căn cứ đang thiếu để kiểm lại khi có nguồn mới. Không đưa `PolicyChangeProposal`, tài liệu tìm được hoặc kinh nghiệm Z11 vào danh sách điều khoản đang áp dụng.

Khi C10 nhận `PublicationReceipt`, đối chiếu phiên bản, phạm vi, khoảng hiệu lực và mục bị thay thế hoặc thu hồi với tập phụ thuộc §5. Chỉ đánh dấu phần phải kiểm lại. Khóa tra cứu tách theo doanh nghiệp, cửa hàng có định danh, tác vụ, mục đích, quyền, phiên bản chính sách và hai mốc thời gian. Kiểm quyền cả khi đọc lại. Không cấp thêm quyền V10 cho C12.

**MVP vận hành đích.** Kiểm phiên bản kích hoạt và quyền hiện hành tại lần đọc và lần ghi có bảo vệ, kể cả khi cập nhật vô hiệu bộ nhớ đệm đến chậm. Chưa xác minh được độ mới thì chặn phần phụ thuộc. Bản làm việc thuộc C12, C09 chỉ lưu tham chiếu được cấp phép.

## 5. Shared Domain Model & Data Flow

### 5.1 Core models

| Model | Ngữ nghĩa và field thiết yếu |
|---|---|
| `MerchantScope` | `tenant_id` + `merchant_id` đã được cấp quyền. [DATA] `merchant_id` trong sandbox chỉ là khóa nguồn; mapping tenant do C01/C11 chốt [OPEN]. |
| `ArtifactRef` | zone, kind, merchant_scope, logical_key, artifact_version; sub-ref pin artifact chứa entity, kèm entity key/version nếu contract có. |
| `StateArtifact` | ref, content_digest, schema_version, content, provenance envelope (A2.4), supersedes?, run_mode. |
| `ActivePointer` | pointer_key (zone, merchant_scope, logical_key), current ref, revision, updated_commit_seq. |
| `PublicationUnit` | Scope, owner-bound command context (capability, principal/workload, purpose, task/run/command ref), idempotency key + canonical digest, artifacts[], pointer moves[], read-set guards[], gate bindings[], event intents[], `continuation_intents[]`, run mode. C10 là cửa commit MVP, không đổi owner. |
| `CommitReceipt` | commit_seq, new revisions, refs đã ghi, event_ids, `continuation_refs[]`, no_op flag. |
| `CommitRejection` | code (§7), chi tiết có cấu trúc (revision hiện tại, ref lệch), không có side effect. |
| `DependencyRef` | from ref, to ref/sub-ref, kind (`depends_on`, `approves`, `baseline_of`, `answers`). |
| `FreshnessMarker` | ref, status (A4.3), danh sách dependency lệch kèm phiên bản hiện hành. |
| `EventEnvelope` | `event_id`, `type`, `schema_version`, `producer`, `merchant_scope`, `publication_ref`, `subject_refs[]` (exact versions + roles), `commit_seq`, `ordinal`, `run_mode`, `causation_ref`, `correlation_id`. Outbox commit cùng artifacts/pointer/receipt. `route_id`/delivery key chỉ ở receipt riêng của C10. |
| `ReadToken` | Scope, read cut (`commit_seq`), principal/purpose, view version và giới hạn dùng lại; không phải authorization. |
| `ScopedView<T>` | View name, `ReadToken`, typed payload đã lọc/che, freshness metadata, mask policy version. |
| `OwnershipEntry` | zone, kind, author, committer, required attestations, ref currency policy, matrix version. |

**[DESIGN]** (chốt theo integration review M01) C09 ghim cut và exact refs; C10 dựng một `VerificationTaskBinding` theo C10 §5 từ task C02, cho cả C03/C04. `HumanQuestion` chỉ là hint Z4a; assignment, revision và expiry của câu hỏi đã phát thuộc C04/Z4b.

**[DESIGN]** (chốt theo integration review OI-01) `EvaluationInputView` pin một read cut theo scope merchant, normalized collections, field lineage, coverage từng checkpoint và ba mốc business/source/received. `as_of` là input nghiệp vụ tách cut. Record chưa quy scope không dùng; unknown không là 0. Replay pin cut cũ; restatement có nhãn và cut riêng, không thay lịch sử.

**[DESIGN]** (chốt theo integration review OI-05) Phân loại từng dependency trong read set, không quyết theo zone đơn thuần hoặc theo thứ tự event:

| Loại | Ví dụ và guard |
|---|---|
| `pinned` — exact historical | Exact release/baseline, evidence, validation/approval đã dùng, selection/rollout hoặc evaluation đã ghi giữ cho audit/readback; không auto-upgrade và không đủ cấp quyền hành động. |
| `must_be_current` | Approve/handoff: active `PlanBinding`, exact plan/digest, action slice, policy/capability và material dependencies theo C06/C11; handoff thêm đủ approvals hiện hành. Selection/rollout: expected active plan/context/selection theo lệnh, không ép baseline lịch sử là release mới nhất. Verification: task/question revision tại submit/commit. Mọi read/commit/egress: grant, assignment, consent/mask policy theo purpose/sink tại điểm dùng. |
| `freshness_marker` — không là guard | Tuổi baseline, coverage/availability, release mới ngoài material deps; chỉ báo recheck khi dựng view/selection/handoff, không tự deny/supersede/cấp quyền. Owner quyết materiality trước khi đổi guard. |

C02/C06/C07 xác định thay đổi trọng yếu theo artifact; C11 recheck right-to-use tại commit/egress, C06 recheck khi commit handoff. C09 giữ exact ref và check revision/CAS. Release mới ngoài read set không tự làm stale. Khi conflict, C10 yêu cầu owner đánh giá lại từ cut mới; không rebase candidate cũ.

**[DESIGN]** (chốt theo integration review R-OI05 / G05) C10 dùng đúng bảng này cho read set và readback; không so toàn bộ `release_id` thay dependency. C09 kiểm exact pointers/CAS, C11 kiểm quyền tại điểm dùng kể cả historical view, owner phân biệt thay đổi trọng yếu với marker.

Read-set tối thiểu theo capability: Evaluate pin snapshot/policy/config và effective evidence/decision/outcome inputs theo C02; promote live kiểm base revision. Verify kiểm exact task và current question revision nếu có, evidence theo predicate. Approve/handoff kiểm active binding, action/slice/manifest và dependency trọng yếu theo C06/C11; handoff thêm approvals còn hiệu lực. Simulate/compare pin exact baseline/result/option/profile và context/policy theo request; `compare` pin thêm exact `ComparisonCriteriaSpec` (C07 author, artifact con trong Z7a cùng `ComparisonRequest`, đọc bằng sub-ref/version/digest — chốt theo integration review V3-03 lần 4); selection/rollout kiểm expected active plan/context/selection theo command. Monitoring pin exact rollout, selection/baseline và post-release; các refs historical không bị buộc thành current. Mọi điểm dùng kiểm quyền hiện hành theo lớp `must_be_current` ở trên.

**[DESIGN]** (chốt theo integration review R-M13 / G04) `continuation_intents[]` là carrier bền nội bộ trong `PublicationUnit`, tách `event intents[]`. Với `RecordDisposition`, intent kind `evaluate_disposition` giữ exact `disposition_ref` (gồm version), `correlation_id` và scope của `GovernedDisposition` Z9 cùng unit. C09 kiểm ref khớp artifact, cùng scope, bao intent trong canonical digest và commit nguyên tử artifact/intent/receipt; reject hoặc replay không tạo intent mới. C10 đọc lại và drain hậu commit theo C10 §5; không tạo `EventEnvelope` hay thêm event §10 L1. Receipt không chứng minh đã evaluate.

### 5.2 Hai trục trạng thái

C09 chỉ quản trạng thái **hiển thị/phát hành** (cơ học); trạng thái **nghiệp vụ** do owner phát hành. Một ResolutionPlan có thể `current` trong Z5 dù case ở Z6 đang chờ duyệt hoặc đã từ chối. Superseded release từng active và khác historical result chưa từng active; cả hai chỉ đọc theo lịch sử được cấp quyền.

```mermaid
stateDiagram-v2
    [*] --> Current: committed and selected by pointer
    [*] --> Recorded: append-only zone
    [*] --> Historical: optional historical result
    Current --> Superseded: CAS moves pointer to new release
```

### 5.3 FinancialStateRelease trong C09

- `FinancialStateRelease` giữ nguyên sections của C02 §7: `release_id`, `as_of`, `merchant_scope`, `input_versions`, `orders[]`, `findings[]`, `obligations[]`, `bank_lines[]`, `allocations[]`, `impact_items[]`, `verification_tasks[]`, `outcome_evaluations[]`, `metrics`, `coverage`, `integrity`, `traces`. Tất cả có chung logical release, dù implementation lưu theo section.
- `input_versions` pin các identities/digests chi phối kết quả: snapshot, policy, engine config/version, verification inputs, governance decisions, previous release nếu có; `as_of`, scope và `run_mode` theo `EvaluationContext`. Không suy ra `input_versions` chỉ từ pointer hiện hành lúc đọc.
- Exact Z3 sub-refs theo C02 §5: `Finding` ghim key/version; `Obligation` ghim stable ID và release, giữ nguyên `MoneyBasis`; `VerificationTask` ghim `release_id`, `task_key`, `task_version`; `OutcomeEvaluation` ghim `release_id`, `evaluation_id`, `evaluation_version`. Chỉ C06 author `CaseOutcome` tại Z6. [OPEN] Wire encoding và schema migration cho L3.
- Ref chính xác để audit không đổi. Khi so current, finding cùng key/version qua hai release có thể vẫn current **cho dependency đó**; C09 không tự đánh giá thay đổi tiền hoặc tình trạng xác minh. Scenario luôn pin baseline đúng release và giữ assumptions của C08.
- `release_id` hash inputs theo C02; content digest kiểm payload; revision dùng CAS; `commit_seq` sắp các commit trong scope. `as_of` là thời điểm nghiệp vụ C02 đánh giá, `published_at` là lúc commit, không thay thế nhau.

### 5.4 Data transformation

1. Output owner + command/provenance → canonical payload và refs; giữ nguyên scope, null/unknown và kiểu evidence.
2. Unit hợp lệ → immutable artifacts + pointer moves + dependency edges + intent records trong cùng commit; không biến draft/vết chạy dở thành published result.
3. Read cut + quyền hiện hành → resolve exact refs hoặc active pointers → projection theo view/schema → mask/allowlist → trả freshness và availability. Transformation chỉ là cơ học, không tính KPI hay suy luận tiền.

## 6. Execution Lifecycle

### 6.1 Atomic publication

```mermaid
sequenceDiagram
    participant O as C10 Orchestrator
    participant S as C09 Shared State
    participant E as C02 Engine
    O->>S: Read EvaluationInputView for merchant scope
    S-->>O: Input refs, read-set guards and base revision
    O->>E: evaluate(context built from refs)
    alt IntegrityFailure from C02
        E-->>O: IntegrityFailure
        O->>O: Keep previous release and report status
    else Candidate passed C02 gate
        E-->>O: ReleaseCandidate and event intents
        O->>S: Commit guarded PublicationUnit
        alt Authorized retry of committed unit
            S-->>O: Original CommitReceipt
        else Guards pass
            S->>S: Commit payload, pointer, lineage, receipt and outbox
            S-->>O: CommitReceipt with new revision
        else Scope, gate or version conflict
            S-->>O: Structured CommitRejection, no visible writes
        end
    end
    O->>S: Poll outbox from cursor
    S-->>O: Event envelopes after commit
```

1. C10 là consumer của events/commands ở overview §10; snapshot, recheck hoặc verification inputs mới có thể dẫn tới evaluate. C02 core nhận context rõ ràng, không tự đọc C09 hay clock (C02 §6.3, §7).
2. C02 tạo candidate và intents; candidate fail gate không vào đường commit. Nếu có staging vật lý [OPEN], staging không phải state public và không được query bằng read token.
3. S01 kiểm quyền/binding; S03 kiểm receipt của retry, sau đó lock/guard logic CAS và dependency trong cùng boundary nguyên tử. Nếu đã conflict, C10 reload inputs và yêu cầu owner đánh giá lại có giới hạn, không tự nâng base revision.
4. Chỉ sau commit, dispatcher C10 được đọc outbox và route. Receipt hoặc retry không có nghĩa mọi consumer đã xử lý event.

### 6.2 Scoped read

```mermaid
sequenceDiagram
    participant U as C13 or agent run
    participant S as C09 Scoped View
    participant G as C11 Governance
    U->>S: read_view(principal, purpose, view, merchant, token?)
    S->>G: Check principal, purpose, view and merchant scope
    G-->>S: Authorized scope and mask policy or deny
    alt Allowed
        S->>S: Resolve or reuse ReadToken, build view at commit_seq
        S->>S: Filter scope, apply mask, attach freshness
        S-->>U: ScopedView
    else Denied or C11 unavailable
        S-->>U: access_denied (fail closed)
    end
```

Agent C03/C05/C07 đọc cùng snapshot trong các bước Observe/Act; C10 truyền token do C09 cấp [OPEN], C11 quyết quyền từng lần đọc. Output tools chỉ là scoped references/projection; vòng lặp, budgets, verifier, fallback và eval agent thuộc L2 của từng owner, không chạy trong C09 (overview §12). Khi ghi output, kiểm các dependency bắt buộc current ở head, không tin read token cũ như bằng chứng fresh.

### 6.3 Dependency change & staleness

```mermaid
flowchart TD
    REL["Commit release r+1: finding F v3 → v4"] --> OUT["Committed FindingChanged intent"]
    REL --> VIEW["Latest view flags dependency on F v3"]
    VIEW --> GUARD["C11 checks live versions before approving; C09 enforces commit guards"]
    OUT --> ROUTE["C10 routes to C06"]
    ROUTE --> CHECK["C06 checks dependent plans"]
    CHECK --> DECIDE{"C06 lifecycle decision"}
    DECIDE -->|Superseded| OLD["C06 records state; C05 can prepare a new plan"]
    DECIDE -->|Recheck or re-approve| WAIT["C06 records status; old approvals stay version-bound"]
```

Head read thấy dependency lệch ngay sau commit kể cả khi event chưa route. View đã pin hoặc đang mở có thể cũ; safety nằm ở recheck của C11/C06 và guard commit, không dựa vào UI refresh. Approval cũ vẫn trỏ bản cũ; muốn duyệt lại phải có quyết định mới.

### 6.4 Retry, replay và history

- Timeout hoặc mất response: retry cùng unit/key để phân biệt đã commit với chưa commit, không tạo key mới theo số lần retry. Chỉ sau rejection xác định, C10 mới có thể rerun owner bằng context mới; owner guard chặn vòng lặp vô hạn.
- `historical`/replay không đổi active pointer, không phát event xử lý hiện hành; thiếu coverage lịch sử giữ `historical_unknown` do C02 xác định. Optional archive kết quả replay không phải một publish vào lifecycle.
- `history(...)` và read cut cũ tái dựng **state snapshot** nếu còn đủ refs/decoder. C11 cần lưu version của projection/mask và subject refs trong AuditTrail nếu phải truy vết dữ liệu đã trình khi duyệt; C09 không cam kết tái hiện pixel hoặc vượt quyền hiện tại.

## 7. Public Interface & Decision Authority

```text
commit(unit: PublicationUnit, caller: TrustedCommandContext) -> CommitReceipt | CommitRejection
read_view(request: ViewRequest, caller: TrustedReadContext) -> ScopedView | ReadRejection
history(subject, range, request: ViewRequest, caller: TrustedReadContext) -> HistoryPage | ReadRejection
lineage(ref, direction, depth, request: ViewRequest, caller: TrustedReadContext) -> LineageGraph | ReadRejection
dependents(ref, request: ViewRequest, caller: TrustedReadContext) -> DependencyPage | ReadRejection
outbox_poll(scope, cursor, limit, dispatcher) -> CommittedIntentPage
outbox_ack(scope, cursor, dispatcher) -> OutboxReceipt
continuation_poll(scope, cursor, limit, dispatcher) -> ContinuationPage
continuation_settle(scope, continuation_ref, dispatcher, settle_proof) -> ContinuationReceipt
```

Tên thao tác là **[DESIGN]** ở mức logic, không phải endpoint. `ViewRequest` chỉ chọn view, subject/scope, purpose, read mode (`active` hoặc `historical`) và token/cursor tùy chọn; caller context được xác lập phía hệ thống, không lấy trực tiếp từ input agent/UI. Không có public `get` trả raw artifact. `outbox_*` và `continuation_*` chỉ dành cho dispatcher C10 đã xác thực; **[DESIGN]** (chốt theo integration review R-M13 lần 4) `continuation_*` là kênh riêng cho `continuation_intents[]`, không đi qua `EventEnvelope`: mỗi mục trả `continuation_ref`, kind, exact disposition ref/version, commit position, `correlation_id`; `continuation_settle` chỉ nhận khi `settle_proof` trỏ task handoff hoặc kết quả đã ghi bền, idempotent theo `continuation_ref`, nên C10 truy lại được intent sau crash kể cả khi mất receipt phía caller; `commit` yêu cầu cả committer đúng quyền và binding của owner.

**Output contract:** Receipt trả refs, revisions, `commit_seq` và event IDs của chính unit đã commit, không hứa ref đó còn active. `ScopedView<T>` trả projection version, read cut, refs, freshness, availability và payload đã lọc; thiếu quyền thì deny an toàn, không phân biệt đối tượng tenant khác có tồn tại hay không.

| CommitRejection code | Ý nghĩa | Phản ứng mong đợi của C10 |
|---|---|---|
| `unauthorized_author` | Author không phải owner của zone/kind | Không retry; incident |
| `missing_gate_attestation` | Thiếu Integrity pass / ValidationDecision | Không retry; kiểm workflow |
| `schema_invalid` / `unsupported_schema` | Payload sai hoặc schema không được hỗ trợ | Không retry cùng payload; kiểm compatibility |
| `scope_violation` | Ref hoặc artifact khác merchant scope | Không retry; incident bảo mật |
| `ref_not_found` | Ref không resolve trong scope hoặc unit hợp lệ | Kiểm thứ tự workflow, không tra chéo scope |
| `stale_reference` | Ref currency check thất bại | Re-dispatch owner với token mới |
| `revision_conflict` | Pointer đã đổi revision | Reload inputs, rerun có giới hạn |
| `idempotency_mismatch` | Cùng key khác nội dung | Không retry; incident |
| `identity_conflict` | Cùng artifact/release identity nhưng payload khác | Không overwrite; báo owner kiểm toàn vẹn |
| `historical_pointer_move` | Run lịch sử cố đổi active pointer | Không retry; lỗi cấu hình |

### 7.1 Event & command boundary

C09 **không produce hoặc consume event nghiệp vụ để ra quyết định**. C09 consume lệnh publication nội bộ, lưu intent có binding với unit và cung cấp committed envelope; producer nghiệp vụ và routing giữ nguyên theo overview §10. Command do merchant gửi không biến thành event của C09 chỉ vì được đọc hoặc ghi receipt.

| Hợp đồng overview §10 | Producer → consumer / phản ứng | Vai trò C09 |
|---|---|---|
| `DataSnapshotReady` / `ReconcileRequested` | C01 / Merchant qua C13 → C10 gọi C02 | Snapshot ref sau commit; command route bởi C10. |
| `FindingsPublished` | C02 → C10 route refresh C13, đọc task hiện có, C04 recheck câu hỏi hiện hữu; C06/C05 và C07 khi đủ điều kiện | Chỉ sau release commit; xem C10 §7. Không tạo/dispatch episode. |
| `VerificationRequired` | C02 → C10 route C03 hoặc C04 | Exact `VerificationTask` sub-ref; task mới/đổi `task_version`, không so release hash. |
| `EvidenceProposed` / `HumanDecisionRecorded` | C03 / C04 → C02 kiểm tra và đánh giá lại qua C10 | Trỏ proposal/decision, không đổi Z3. |
| `FindingChanged` | C02 → C10 route C04 recheck câu hỏi hiện hữu, C06 recheck binding, C05 replan khi đủ điều kiện, C07/C11 recheck, C13 refresh | Exact affected refs theo C02; C10 §7, không suy materiality từ revision. |
| `ResolutionPlanProposed` | C05 → C06 bind sau kiểm exact validation; C11 audit, C13 đọc projection | Chỉ hậu commit Z5; pre-gate dùng `VerifiedDraftCandidate` command nội bộ C05/C10 → C11. |
| `ApprovalRecorded` | C11 → C06 kiểm đủ người và đúng version | Chỉ lưu decision refs của C11; event không tự cho phép handoff. |
| `HandoffRecorded` | C06 → C10, C11 audit, C05/C13 qua state | Pin `HandoffRecord` Z6 hậu gate; không tái thực hiện command. |
| `OutcomeEvidenceReceived` | C01 → C10 route C02 và C06 theo dõi; C11 audit | Pin evidence Z1 đã commit và binding case/action/obligation đã kiểm; progress không dẫn tới event. |
| `OutcomeVerified` | C02 → C06 cập nhật outcome; C07 dùng để tìm cơ hội phòng ngừa | Pin `OutcomeEvaluation`; chỉ có intent khi outcome đổi dựa evidence hợp lệ. |
| `GoalsOrConstraintsChanged` | C13 author `MerchantContext` Z8 theo xác nhận merchant (actor), C10 phát sau commit → C07 tạo lại kịch bản liên quan | Context version qua C13; baseline cũ không đổi; owner Z8 không đổi (V4-04). |
| `StrategySelected` | C10 ghi theo quyết định merchant qua C13 → C07/C13 | Hậu commit `StrategySelection` Z7c, không xác nhận rollout. |
| `NewMonitoringData` | C01 → C10 điều phối C02 và chờ đủ refs trước khi route C07 | Giữ committed data refs; không tính kết quả hoặc suy rollout. |
| `KnowledgeUpdated` | C14 → C10 route C13 refresh; C03/C05/C07 dùng ở lượt sau | Hậu commit Z11; không kích hoạt lập lại plan. |

### 7.2 Decision authority

| Quyết định | Code | AI | Human |
|---|---|---|---|
| Financial truth, obligation, outcome evaluation | C02 xác lập; C09 kiểm cấu trúc và công bố | Đề xuất evidence | Bổ sung/xác nhận thông tin, không thay engine |
| Proposal, plan, scenario | C02/C07/C11 kiểm phần có thẩm quyền; C06 quản lifecycle | C03/C05/C07 đề xuất qua tools có scope | Chọn phương án hoặc mục tiêu theo quyền |
| Approval, consent, execution | C11 kiểm và phát hành record; C09 giữ binding/version; C06 kiểm trước handoff | Không có quyền duyệt hay thực thi | Người có tên duyệt, thực thi **bên ngoài Finora** |

**[DESIGN]** (chốt theo integration review B01 / V3-01) Chỉ dùng exact `GateDecision` và binding do C11 §4 S03 xác định. C09 kiểm refs/currentness tại điểm commit, không tính ngưỡng, đếm signer theo tên hiển thị, cấp consent hay cho phép handoff.

## 8. Integrity, Safety & Failure Handling
C11 §4 S03 là rule duy nhất về approval amount, người duyệt và exact action binding. C09 chỉ lưu refs/revision/receipt, không tính ngưỡng, đếm người, cấp consent hay cấp phép handoff.
| ID | Invariant |
|---|---|
| I1 Immutability | Payload và digest của artifact đã commit không sửa tại chỗ; lifecycle retention tách biệt và có policy (§4 S07). |
| I2 Single active | Mỗi pointer key có tối đa một phiên bản current. |
| I3 Monotonic revision | Revision tăng đơn điệu; pointer chỉ đổi qua CAS. |
| I4 Atomicity | Artifacts, pointer moves, lineage, idempotency receipt, outbox và commit log cùng hiển thị hoặc cùng không. |
| I5 Authority | `authored_by` của mọi artifact thuộc owner của zone theo matrix version tại thời điểm commit. |
| I6 Tenant isolation | Mọi ref trong artifact cùng merchant scope; không view nào trả dữ liệu ngoài scope của AccessDecision [BTC §6.4]. |
| I7 Referential integrity | Lúc commit, ref resolve tới artifact đã commit hoặc hợp lệ trong cùng unit; lịch sử có availability marker nếu policy cho payload hết hạn. |
| I8 Commit-before-event | Mọi outbox record thuộc một unit đã commit; không event nào phát trước commit. |
| I9 History completeness | Supersession không xóa bản trước; chuỗi cùng scope/key, không chu trình. |
| I10 Historical isolation | Run lịch sử không đổi active pointer, không phát event xử lý hiện hành. |
| I11 Approval binding | Approval trỏ đúng một plan version; không có thao tác re-point. |
| I12 PII minimization | View cho prompt/log/export đi qua mask policy; PII thô chỉ ở field được gắn `pii_class` và mục đích được phép. |

| Tình huống | Phản ứng |
|---|---|
| Hai run cùng publish cho một merchant | Run sau nhận `revision_conflict`; không có release "nửa nọ nửa kia". |
| Crash giữa commit | Không phần nào hiển thị; retry cùng key trả kết quả nhất quán. |
| Dispatcher lỗi sau commit | Outbox records còn nguyên; dispatch lại từ cursor; consumer dedupe theo event_id. |
| C02 integrity failure / policy xung đột | Không publish candidate; giữ release trước còn đọc được, trả `as_of`, coverage và tình trạng lần cập nhật qua C10. Chưa có bản trước → chưa có kết quả, không trả số 0 mặc định. |
| C11 không khả dụng | Đọc bị từ chối (fail closed); commit cần ValidationDecision/Approval sẽ không đủ attestation. |
| Agent output dựa trên trạng thái cũ | `stale_reference` khi commit; C10 re-dispatch với token mới trong giới hạn guard. |
| Digest sai hoặc thiếu section | Không trả release ghép/thiếu như hợp lệ; quarantine và báo C10. Nếu được phép đọc release nguyên vẹn trước đó, hiển thị rõ là bản cũ, không ngầm đổi pointer. |
| Schema version cũ còn trong lịch sử | Đọc qua adapter phiên bản; không migrate tại chỗ làm đổi digest (O5). |
| Yêu cầu xóa PII / archive unavailable | Áp C11 policy và availability marker; không mở quyền, không hứa replay đầy đủ, không xóa lặng lẽ. |
| AI lỗi, thiếu người duyệt, chưa có evidence outcome | Giữ kết quả đã commit; consume fallback có nhãn của owner, giữ pending/unknown phù hợp; không ghi approval hay outcome giả (§16 overview). |

## 9. Design rationale & alternatives

| Quyết định | Phương án chọn | Phương án không chọn / trade-off |
|---|---|---|
| Mô hình lưu | Artifact bất biến + active pointer | Bảng mutable dùng chung: đơn giản ban đầu nhưng mất lịch sử, dễ hiển thị số lệch phiên bản, khó audit. |
| Thứ tự phiên bản | Revision/CAS theo pointer | So hash hoặc timestamp: hash không có thứ tự; clock lệch gây ghi đè (C02 §12.1). |
| Đơn vị tenancy | Pointer và unit theo từng merchant | Release đa merchant: một lỗi chặn cả batch, scope check phức tạp hơn. |
| Phát event | Transactional outbox | Ghi state rồi gọi consumer trực tiếp (dual write): mất event hoặc phát event cho state chưa commit. |
| Nội dung event | Thin event + đọc qua view | Fat event: nhân bản PII và số liệu, khó áp mask và scope. |
| Staleness | Tính khi đọc từ dependency index | Ghi cờ stale vào artifact: vi phạm bất biến, có cửa sổ trễ giữa commit và cập nhật cờ. |
| Đường ghi | Commit path qua C10 (MVP) | Mỗi component ghi trực tiếp: nhiều đường idempotency/outbox; giữ làm hướng sau MVP (O3). |
| Truy cập | View catalog có mục đích | Agent truy vấn tự do: vi phạm overview §9 và khó kiểm PII. |
| Hạ tầng | [DESIGN] Ví dụ MVP: module trong modular monolith dùng chung transactional store; outbox đọc in-process | Không cần DB riêng, broker hay scheduler thực. Storage nào cũng phải chứng minh cùng boundary CAS/atomicity và restart recovery. |

## 10. Validation & acceptance strategy

| Nhóm | Tiêu chí nghiệm thu đề xuất |
|---|---|
| Atomicity | Fault injection giữa các bước commit: 0 trường hợp pointer đổi mà thiếu artifact/outbox hoặc ngược lại. |
| Concurrency | Hai run đồng thời cùng merchant: đúng một commit thắng, run kia nhận `revision_conflict`; không mất cập nhật. |
| Idempotency | Retry commit N lần cùng key: một artifact, một revision mới, event_id không trùng. |
| Authority | Ma trận âm: mọi cặp (author, zone) không hợp lệ bị từ chối; C10 không commit được nội dung không gắn task của owner. |
| Tenant isolation | 0 ref/field chéo scope qua read, commit, pagination, cache, export và lineage; thử cùng `merchant_id` ở hai tenant và ref nguồn chưa phân scope. |
| PII | View mục đích prompt/log/export không chứa PII người mua thô trên toàn bộ 40 merchant [DATA]. |
| Staleness | Fixture finding v3→v4: plan hiển thị `references_superseded` ngay sau commit; approval trên plan cũ bị chặn; approval cũ không trỏ sang plan mới. |
| Integrity failure | Candidate fail: active release không đổi, view có nhãn stale và thời điểm. |
| Historical | Replay không đổi pointer, không phát event xử lý hiện hành. |
| Read consistency | Khi đổi active giữa hai page/tool reads, cùng token trả đúng một snapshot hoặc lỗi rõ; 0 view trộn sections của nhiều financial release. |
| Schema / retention | Fixture reader cũ đọc field optional đúng nghĩa hoặc reject schema breaking; 0 digest lịch sử đổi; expire token, archive và revoke không cho phép truy ngược trái quyền. |
| Governance | Test 1.000.000 và 1.000.001 VND, ledger change ở mức bất kỳ, trùng người/khác version, stale/revoked token và race approval–release; 0 approval/handoff trái policy. |
| BTC full run | Mục tiêu workflow 2.400/2.400 đơn và 40/40 merchant có kết quả/trạng thái giải thích được; C09 truy đúng owner output theo scope, không ép tạo finding cho mọi đơn. |
| BTC demo và audit | Bốn tình huống §7, gồm ca đội chọn; hai merchant view MCH-018/MCH-011. Trace đúng evidence, plan/approvers/outcome nếu có; ca chờ hoặc chưa xử lý không sinh record giả. |

**[DATA]** Practice set và worked examples kiểm phần số liệu/contract của C02; C09 chỉ regression round-trip, exact refs, null/unknown và scope trên output đã công bố. Fixture độc lập đổi thứ tự dòng, mã nguồn và cách trình bày để kiểm cách ly/identity theo contract, không viết luật dựa trên mã đơn, wording hay thứ tự. Eval giá trị AI (overview §17) do C03/C05/C07 sở hữu; C09 cung cấp cùng read cut, scoped evidence và provenance cho baseline và agent. Chưa có kết quả nghiệm thu.

**Fixture tích hợp cần đạt:** nhiều intent cùng type khác role/subject trong một publication; out-of-order không đổi authority/currentness; crash trước/sau commit và ack không mất hoặc nhân đôi effect; retry khác digest bị chặn; stale writer phải lập candidate mới từ cut mới. Replay không đổi live; release đổi ngoài read-set không invalidate; revoke giữa read và commit/egress chặn dùng mới.

### Tình huống nghiệm thu bổ sung · vNext

Cùng một chủ mở hai cửa hàng có cùng mã phiếu. Truy xuất lần hai không được trúng bộ nhớ đệm lần đầu. Thay quyền trong lúc đọc trang tiếp theo phải chặn dữ liệu đã mất quyền, kể cả số lượng mục. Phát lại cùng lệnh sửa hai lần chỉ có một phiên bản kế tiếp.

**Ca kiểm chính sách.** Cùng mã K9 nhưng khác cửa hàng hoặc kỳ hiệu lực không dùng chung kết quả tra. Thêm bản nháp không đổi Z2. Phát lại cùng biên nhận không đánh dấu lặp hoặc sửa bản đã dùng trong lịch sử.

## 11. L3 Design Roadmap & Implementation Handoff

Cấu trúc tài liệu **đề xuất** (các file L3 chưa được tạo bởi bản L2 này):

```text
components/
  c09-shared-state.md                         # L2 — tài liệu này
  c09-shared-state/
    subsystem-design/
      s01-zone-registry-authority.md          # L3
      s02-artifact-store.md
      s03-publication-pointer.md
      s04-lineage-dependency.md
      s05-outbox.md
      s06-scoped-views.md
      s07-schema-retention.md
    data-contracts.md                         # schema logic từng artifact kind
    ownership-matrix.md                       # bảng có phiên bản
    decisions/                                # ADRs
```

| Phase | Deliverable / gate |
|---|---|
| 0 | Đồng bộ C01/C02/C10/C11: scope, owner binding, canonical payload và `FinancialStateRelease`; chốt acceptance fixtures với BA. |
| 1 | S01–S03, S05: prototype commit có authority, CAS, receipt/outbox cùng boundary; fault injection và kiểm restart trước khi kết nối C10. |
| 2 | S04, S06, S07: exact refs, freshness/read token, allowlist/mask, schema fixtures và history policy. Không mở view nếu thiếu kiểm soát scope. |
| 3 | Nối các owner Z4–Z9: review races approval–publish, handoff/feedback, simulation baseline và version pin trước tích hợp C13. |
| 4 | Test độc lập và BTC theo §10; ghi bằng chứng gắn với bản code/test khi có implementation. |

## 12. Open decisions & cross-component sync

**20/12/2026 · Gửi cải tiến cho chủ.** C10 ghi `ImprovementSuggestion` vào Z7c theo cửa hàng. Khóa gắn với kỳ dữ liệu, quyết định, nội dung đã kiểm tra, căn cứ và nhóm giao dịch. Khi ghi, phải khớp kỳ hiện hành và phiên bản lần phân tích ở Z7a. Bản đầu ghi tài khoản, tên kế toán, thời điểm và lời nhắn. Bản kế tiếp ghi tài khoản chủ và thời điểm xác nhận đã xem. Chỉ hiện trên đề xuất còn hiệu lực. Lịch sử này độc lập với lựa chọn chiến lược và thử nghiệm.

**20/12/2026 · B02.** Ghi `NewMonitoringData` cùng giao dịch công bố nguồn nhập đã xác nhận khi có `StrategyTrial` đang chạy. Sự kiện giữ mã nguồn, bản chốt, dấu vân tay dữ liệu và phiên bản thử nghiệm theo kênh. `MonitoringComparison` Z7b chỉ tạo một lần cho từng cặp sự kiện và kênh. `RecommendationAssignment` Z7c kiểm tra đồng thời bản chốt, phiên bản khuyến nghị Z7a và phiên bản việc. Xem [kiểm thử ghi cạnh tranh và phát lại](../quality/owner-review.md).

**Thay đổi 20/12/2026.** Z7b thuộc C07 cùng với Z7a. Không chuyển dữ liệu vật lý. Tên C08 trong lịch sử chỉ phần tính của C07. Phiên có biên nhận chờ đồng bộ giữ dấu đến khi khôi phục đủ sự kiện và nhật ký.

**17/12/2026 · Cập nhật bản web.** Ghi gói nguồn, cách ghép cột, snapshot, phiên bản tài chính và nhật ký trong cùng giao dịch công bố. Kiểm tra phiên bản tài chính hiện hành khi trình hoặc duyệt phụ lục để tránh ghi trên dữ liệu đã thay đổi.

### 12.1 Open decisions trước freeze

| ID | Nội dung | Owner / next design gate |
|---|---|---|
| O1 | **[DESIGN]** (chốt theo integration review OI-04) Một owner-bound `PublicationUnit` commit nguyên tử artifacts/pointers/receipt/outbox. [OPEN] Cơ chế storage/rollback L3–L4. | C09/C10 |
| O2 | **[DESIGN]** (chốt theo integration review OI-01) Cut theo merchant và record chưa quy scope: xem §5; chi tiết intake ở C01. | C01/C09 |
| O3 | **[DESIGN]** (chốt theo integration review OI-04) Một cửa C10 cho MVP. [OPEN] Commit trực tiếp sau MVP. | C09/C10 |
| O4 | **[DESIGN]** (chốt theo integration review OI-04 / OI-11) Owner command context và kiểm quyền được bind theo §5 và C11 §5. [OPEN] Materialization/L3 identity. | C09/C10/C11 |
| O5 | **[DESIGN]** (chốt theo integration review OI-04) Contract logical `FinancialStateRelease` của C02; [OPEN] compatibility/wire migration L3. | C02/C09 |
| O6 | Băm theo section/cây cho release lớn; đọc từng phần mà vẫn kiểm digest | C09 L3 |
| O7 | **[DESIGN]** (chốt theo integration review OI-11) C11 §5 sở hữu mask/retention; [OPEN] cơ chế xóa vật lý trong giới hạn policy. | C11/C09; cần policy |
| O8 | **[DESIGN]** (chốt theo integration review M12 / OI-02) C12 sở hữu resolve policy; Z2 lưu ref được cấp, không phát event mặc định. | C12/C10/C09 |
| O9 | **[DESIGN]** (chốt theo integration review B02 / OI-04 / OI-06 / R-M13 / G04) `PublicationUnit`, outbox và continuation ở §5; delivery/ack và điểm mở Z10 ở C10 §12 O2. | C05/C10/C11/C09 |
| O10 | **[DESIGN]** (chốt theo integration review G10) C09 enforce allowlist và retention C11 §5; [OPEN] Pagination L3. | C11/C13/C09 |
| O11 | **[DESIGN]** (chốt theo integration review OI-05 / G05) Material read set và ba lớp historical/current/marker theo §5 (đầu mối G05). | Fixture chung C06/C07/C10/C11: unrelated release, đổi dependency trọng yếu, revoke giữa read–commit–egress. |
| O12 | **[DESIGN]** (chốt theo integration review G04 / G10) Retention theo kind/sink C11 §5; C10 giữ receipt/cursor bền theo C10 §4/§7. | C11/C10/C09 |

Các phần tiếp tục **[OPEN]** được đánh dấu riêng; không cần chốt storage hay wire để review L2.

### 12.2 Giả định interface cần đồng bộ

| Component | Giả định của C09 | Trạng thái |
|---|---|---|
| C01 | Consume `NormalizedDataSnapshot`/`CoverageReport` theo mapping và cách ly nguồn chưa gán merchant của C01 §5 | **[DESIGN]** (chốt theo integration review G01) |
| C02 | Giữ `FinancialStateRelease`, `release_id`, Finding key/version, Obligation, VerificationTask, OutcomeEvaluation và bốn event intents; đồng bộ sub-ref wire shape, digest/gate binding, compatibility | §7 đã có; [OPEN] Wire compatibility L3 |
| C03 / C04 | EvidenceProposal / HumanDecision gắn task ref, provenance và scope; C03 chỉ đọc evidence được cấp, C04 chuyển chứng từ mới qua C01 | M01/M02 theo §3/§5 |
| C05 | ResolutionPlan có phiên bản và exact dependencies để bind C11 validation; proposal trước gate không active | B02 theo §3/§7 |
| C06 | `ResolutionStateCandidate` và transition theo C06 §5/§7; commit bindings với CAS theo §3 | **[DESIGN]** (chốt theo integration review G06) |
| C07 / C08 | Pin baseline và scenario refs, giữ historical; measurement/comparison theo C08 §5 | **[DESIGN]** (chốt theo integration review G09) |
| C10 | Owner-bound publication §5; delivery/receipt theo C10 §4/§7 | **[DESIGN]** (chốt theo integration review G04) |
| C11 | Quyền và retention theo C11 §5; exact bindings; không lưu bản sao policy ở view | **[DESIGN]** (chốt theo integration review G10) |
| C12 | Pin `PolicySnapshotRef` của C12, không resolve thay C12 hoặc dùng `AllowedCapabilities` như grant | **[DESIGN]** (chốt theo integration review G02) |
| C13 | Đọc `ScopedView<T>` theo quyền, distinction receipts theo C10; không nâng historical thành active | **[DESIGN]** (chốt theo integration review G04 / G10) |

### Thay đổi theo integration review

- B02 — Giữ Z5 hậu validation, phân biệt command và event.
- M01 — Pin exact task sub-ref cho binding chung.
- M02 — Thêm `VerificationQuestion` và projection revision ở Z4b.
- M03 — Giữ nguyên `MoneyBasis` của C02.
- M04 — Pin exact `OutcomeEvaluation`, phân biệt `CaseOutcome`.
- M05 — Z6 lưu `HandoffRecord` do C06 author; event hậu gate.
- M06 — Route evidence đã commit từ C01, không từ progress.
- M07 — Định nghĩa `EventEnvelope` duy nhất và receipt/outbox ordering.
- M10 — Bổ sung rollout Z7c và comparison Z7b đúng owner.
- M12 — Z2 pin policy ref, không resolve thay C12.
- M13 — Bổ sung `GovernedDisposition` ở Z9.
- OI-01 — Định nghĩa cut theo merchant và ba mốc thời gian.
- OI-02 — Phân vai pin ref C09 và resolver C12.
- OI-04 — Owner-bound publication nguyên tử qua C10.
- OI-05 — Phân loại và recheck dependencies theo contract.
- OI-06 — Ghim plan/case/handoff theo owner.
- OI-11 — Áp dụng quyền/mask/retention của C11 cho state và projections.
- B01 — Chỉ lưu exact decision refs; C11 định nghĩa gate.

Lần 2:

- B02 — Giữ pre-gate ngoài Z5 và event hậu commit.
- M02 — Giữ current question revision ở Z4b, tách hint Z4a.
- M05 — Pin `HandoffRecord` Z6 hậu gate; không tái thực thi.
- M06 — Ghi evidence Z1 độc lập, emit intent C01 sau commit.
- M07 — Giữ một `EventEnvelope`, không trộn receipt route.
- M10 — Phân biệt `RolloutRecord` Z7c và `MonitoringComparison` Z7b.
- M13 — Commit disposition Z9 cùng continuation có thể phục hồi.
- R-B02 — Dùng `VerifiedDraftCandidate` cho gate lần đầu.
- R-M05 — Giữ C06 là author notification handoff.
- R-M13 — Không dùng approval event thay continuation Z9.
- R-OI05 — Map current/pinned/marker theo từng điểm dùng.
- N01 — Commit `plan_bindings[]` cùng CAS con trỏ active Z6.
- N08 — Delivery key nằm ngoài envelope C09.
- G01 — Pin cut và coverage theo C01; không dùng record chưa quy scope.
- G04 — Gắn publication với delivery/receipt của C10.
- G05 — Phân loại dependency tại approve/handoff, selection và readback.
- G06 — Dẫn write-binding/membership về C06.
- G10 — Enforce allowlist và retention C11 ngay tại read/egress.

Lần 3:

- B01 — Tham chiếu gate và binding C11, bỏ bản lặp ngưỡng.
- B02 — Pin pass/digest trong commit Z5 trước khi C06 nhận event.
- M02 — Giữ `VerificationQuestion` versioned ở Z4b do C04 author.
- M07 — Định nghĩa `EventEnvelope` tách receipt/key của C10.
- M10 — Giữ Z7b C08, Z7c C10 ghi theo quyết định merchant.
- M13 — Pin `GovernedDisposition` ở Z9; consumers không coi receipt là outcome.
- R-M13 — Commit `continuation_intents[]` nguyên tử với disposition, không thêm event.
- N09 — Event bảng Z3 chỉ refresh/recheck, không mở episode.
- V3-01 — Dùng C11 cho cả monetary/non-monetary, không suy quyền.
- V3-02 — Tham chiếu route C04 recheck exact câu hỏi Z4b.
- V3-04 — Giữ C10 author `StrategySelected` hậu commit Z7c.
- G04 — Chốt unit/outbox/continuation; wire/delivery trỏ C10.
- G05 — Gom material read-set theo capability và fixture revoke/unrelated release.

**Lần 4 (freeze 12/12/2026):** 
- R-M13 — thêm `continuation_poll` / `continuation_settle` cho `continuation_intents[]`, tách khỏi outbox event.
- V3-03 — `compare` pin exact `ComparisonCriteriaSpec` Z7a.
- V4-04 — `GoalsOrConstraintsChanged`: C13 author Z8 theo xác nhận merchant, C10 phát sau commit.

### Sửa đổi 13/12/2026 — vai trò người dùng và C14

- Vai trò: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định (overview v1.2 §2). Không đổi hợp đồng khác của file này.
- Thêm zone Z11 Business Knowledge (author C14), view V10 KnowledgeView, event `KnowledgeUpdated`. V1 phục vụ hai UI.

### Sửa đổi 15/12/2026 · vNext

[MEM-01 và MEM-02 · Phiên bản khi dùng bộ nhớ](#memory-scope) · Cụ thể hóa Z11, V10 và V1 cho C03, C05, C07, C10, C11, C13 và C14. Bản ghi công việc C06 vẫn độc lập với bản ghi kinh nghiệm.

V4 dùng tên `PreventionContextView` để khớp `PreventionContext` của C07. Giữ quyền đọc, phạm vi và chủ sở hữu các vùng Z7a–Z7c.

### Sửa đổi 15/12/2026 · Policy Agent [vNext]

Giữ Z2 cho tham chiếu đã phát hành, phân biệt hỏi chính sách với dùng điều khoản và bổ sung phụ thuộc theo phạm vi, hiệu lực cho C10. Theo [tổng quan v1.4](../finora-system-overview.md), đây là yêu cầu cho bản đích, chưa nghiệm thu trên MVP hiện tại.

## 13. Sources & review limitations

- `CLAUDE.md` (quyết định chốt); overview §5, §9–14, §16–18 (ownership, orchestration, governance, agent boundaries, extension points và traceability).
- C02 §2, §5, §6.1, §6.3, §7, §8 và §12 O10 (published release, versioning, replay và integrity).
- **[BTC]** `H4B S1_Round 2_Topic 2_Case.md` §4, §6.2–6.4, §7–9 và Part C (nguồn, protections, demo và tiêu chí reliability). Không suy diễn clarifications chưa có trong phạm vi review.
- **[DATA]** Gói `ai-merchant-revenue-assurance`: `README.md`, `FOR_TEAMS.md` (scope, ngày chốt); `docs/data-dictionary.md`, `docs/reconciliation-rules.md` (refs, merchant attribution, nulls); `reference/*.csv` (provenance/effectivity); `docs/vpbank-merchant-services-snapshot.md` (tách dữ liệu quan sát và giả định); `samples/worked_examples.md`, `practice_set/README.md` (fixture acceptance, không là logic C09).
- **Review limitation:** L2 không chọn framework, DB, transport hoặc chính sách retention pháp lý. Các hợp đồng chưa có L2 là giả định [OPEN], không phải triển khai đã nghiệm thu. Không có probe runtime, kiểm thử dữ liệu hay kết quả AI được công bố trong tài liệu này.
