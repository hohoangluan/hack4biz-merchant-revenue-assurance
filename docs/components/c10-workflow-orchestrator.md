# C10 — Workflow Orchestrator

**Finora · Hack4Biz S1 · Round 2 · Topic 2**  
**Version:** 1.4 · 13/12/2026 — L2 freeze + sửa đổi vai trò và C14 (§12)
**Level:** L2 — Component Architecture  
**Status:** Đã chốt L2 (freeze 12/12/2026) theo integration review lần 1–4; chưa triển khai, chưa nghiệm thu bằng fixture liên component.  
**Parent:** `finora-system-overview.md` (§5, §9–§12, §14, §16–§18); `docs/components/c02-financial-intelligence.md` (§5–§8).

## 0. Phạm vi tài liệu

C10 điều phối **Understand → Resolve → Prevention & Improvement** ở application level. Tài liệu chốt semantics, điểm commit, điều kiện chạy lại và quyền phát hành; không chọn framework, database, transport, broker hay scheduler.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora và các component | Ai sở hữu kết quả, luồng nghiệp vụ và quyết định? |
| **L2 — Component Architecture** | **C10 và các subsystem** | **Khi nào gọi component nào, pin input gì, và phục hồi ra sao?** |
| L3 — Subsystem & Algorithm Design | Router, dispatcher, workflow state | Chuẩn hóa identity, khóa phiên bản, ngân sách và chuyển trạng thái thế nào? |
| L4 — Implementation | Code, schema, tests | Các hợp đồng được hiện thực và kiểm thử trên stack nào? |

- **[BTC]**: Ràng buộc đề bài; thứ bậc nguồn: clarifications log > Case > data package.
- **[DATA]**: Quy ước hoặc fixture sandbox; không dùng wording, mã đơn hay thứ tự dòng làm luật.
- **[DESIGN]**: Đề xuất thiết kế, chưa phải hành vi đã triển khai; nhãn mặc định cho thiết kế C10 dưới đây.
- **[OPEN]**: Điểm cần đồng bộ/chốt trước L3; không mặc nhiên cấp quyền khi chưa chốt.
- **[PROBE]**: Quan sát giới hạn, không phải nghiệm thu; tài liệu này không sử dụng probe thay cho test.

## 1. Component Overview

### 1.1 Goal

1. Khi có yêu cầu hoặc bản dữ liệu mới, bước nào đủ điều kiện chạy và trên tập phiên bản nào?
2. Khi một bước chạy lại, kết quả cũ bị thay thế hay vẫn dùng được có ghi rõ thời điểm?
3. Khi AI lỗi, chứng cứ không tiến triển hoặc chờ con người, dừng ở đâu và cho Merchant Owner thấy gì?
4. Sau crash hoặc giao trùng, làm sao tiếp tục mà không nhân đôi case, action, approval hoặc đánh giá outcome?

### 1.2 Responsibility & boundary

| Trong C10 | Ngoài C10 |
|---|---|
| Nhận command, route event đã commit, kiểm dependency và run mode | C11 xác thực, cấp quyền, validation, approval, consent, audit; owner nghiệp vụ quyết eligibility |
| Pin input, gọi C02, phối hợp C09 công bố release nguyên tử dưới authority C02 | C01 sở hữu snapshot; C02 xác lập financial truth, `Finding`, `Obligation`, `VerificationTask`, `OutcomeEvaluation` |
| Điều phối nhánh, giới hạn workflow, trả `WorkflowStatus`, giữ lịch sử retry | C03/C04 xác minh; C05 chọn phương án từ nghĩa vụ, C06 sở hữu case/action/handoff/outcome |
| Chuyển yêu cầu kiểm lại; ghi lựa chọn merchant hợp lệ và baseline refs theo overview §9 | C13 phát hành MerchantContext qua command hợp lệ; C07 phát hành khuyến nghị/plan, C08 sở hữu giả định và số mô phỏng |
| Theo dõi delivery lỗi, yêu cầu owner recheck, giữ link audit | Không tính tiền, suy luận root cause, xác nhận outcome, chọn strategy, ghi approval hoặc thực thi tiền/sổ/claim |

Kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định; hai UI theo C13 §1.4 (overview v1.2 §2). Người duyệt có tên tham gia bước hỗ trợ theo quyền; không có Bank Console trong MVP. Bàn giao là mốc có kiểm soát, không phải Finora đã thực thi; con người thực hiện ngoài Finora.

### 1.3 Design principles

- **State before signal:** event là tín hiệu về sự kiện đã ghi bền, không phải bằng chứng độc lập hoặc quyền ghi state.
- **Same operation, same inputs:** pin context và base; thay input cần operation mới có lineage, không gọi là retry.
- **Freshness at use:** check phiên bản tại điểm ghi/phê duyệt/bàn giao, không tin thứ tự event hoặc thời điểm render.
- **Progress before repetition:** chỉ nối vòng điều tra khi có input mới có nghĩa; retry và fallback đều có điểm dừng.
- **Keep the published truth:** lỗi downstream không rollback release đã công bố; AI lỗi không trở thành kết luận tài chính.

## 2. Component context

```mermaid
flowchart LR
    UI["C13 Merchant Experience"] -->|Commands| ORCH["C10 Workflow Orchestrator"]
    ORCH -->|WorkflowStatus| UI
    SRC["C01 Data Integration"] -->|Committed snapshot and evidence refs| STATE["C09 Shared State"]
    GOV["C11 Trust and Governance"] -->|Scoped decisions| ORCH
    CAT["C12 Policy Intelligence & Capability Catalog"] -->|Versioned inputs| ORCH
    ORCH <-->|Read cut, commit and outbox| STATE
    ORCH <-->|Evaluation context and candidate| FIN["C02 Financial Intelligence"]
    ORCH <-->|VerificationTask and committed refs| VER["C03 AI / C04 Human Verification"]
    ORCH <-->|Plans, case triggers and receipt refs| REC["C05 Recovery / C06 Lifecycle"]
    ORCH <-->|Sự cố và kết quả kiểm tra| PRE["C07 Prevention &amp; Improvement"]
    STATE -->|Scoped business views| UI
```

| Vai trò | Component | Consume / cung cấp |
|---|---|---|
| Ingress | C01, C13 | Snapshot, input evidence, monitoring refs và Merchant Commands; resolve identity/scope phía hệ thống |
| Financial gate | C02 | `evaluate(context)` trả candidate hoặc lỗi; chỉ C02 quyết kết quả và event intents tài chính |
| Verification | C03, C04 | Consume EvidenceProposal, InvestigationResult, HumanQuestion, HumanDecision / Attestation / Unresolved |
| Resolve | C05, C06 | Consume plan refs, `ResolutionCase`, `ActionStatus` và `CaseOutcome`; C06 sở hữu transition. |
| Prevention & Improvement | C07 | Consume ImprovementPlan, ScenarioResult, Assumptions và kết quả so sánh từ owner; C10 chỉ route và ghi selection |
| State & control | C09, C11, C12 | Consume `ScopedView<T>`/`History`, `CommitReceipt`, `ValidationDecision`, `ApprovalRecord`, `ConsentRecord`, `PolicySnapshot`, `AllowedCapabilities` |
| Experience | C13 | Consume receipt/status/refresh refs và đọc state nghiệp vụ riêng theo quyền; không cần biết transport |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

Tách **yêu cầu** khỏi **thay đổi đã ghi**, **task logic** khỏi **attempt**, và **workflow status** khỏi **trạng thái nghiệp vụ**. Release có thể đã được công bố dù nhánh xác minh đang chờ hoặc Prevention & Improvement thất bại; không dùng một cờ thành công cho cả ba lớp.

| ID | Subsystem | Vấn đề chính |
|---|---|---|
| S01 | Command & Event Routing | Nhận đúng nguồn, đúng scope, fan-out đúng owner |
| S02 | Dependency & Freshness Control | Pin input, chống stale write và recheck khi dependency đổi |
| S03 | Workflow Runtime & Budget | Điều phối task, retry, timeout và chặn vòng điều tra vô hạn |
| S04 | Commit & Reliable Delivery | Nối publication và dispatch có khả năng phục hồi |
| S05 | WorkflowStatus & Recovery Control | Báo tiến độ, cô lập lỗi, redrive và compensation kỹ thuật |

### 3.2 Architecture overview

```mermaid
flowchart TB
    IN["Merchant commands and committed events"] --> S1["S01 Command and Event Routing"]
    S1 --> S2["S02 Dependency and Freshness Control"]
    S2 --> S3["S03 Workflow Runtime and Budget"]
    S3 <-->|Scoped calls| OWN["Component owners"]
    S3 -->|Result and publication context| S4["S04 Commit and Reliable Delivery"]
    S4 <-->|Guarded commit, poll and ack| SH["C09 Shared State"]
    S4 -->|Committed intent| S1
    S3 -->|Task transitions| S5["S05 WorkflowStatus and Recovery Control"]
    S4 -->|Delivery state| S5
    S5 -->|Scoped status| UI["C13 Merchant Experience"]
    S5 -->|Authorized redrive| S1
```

### 3.3 Ownership & interaction contracts

| Subsystem | Input | Output & authority | Không làm |
|---|---|---|---|
| S01 | Command xác thực, event ref đã commit, route registry | Task intent, route key, causal links (C10) | Không diễn dịch chứng từ hoặc mở case theo mã tự đặt |
| S02 | Read cut, refs, currency guard từ owner | Pinned context, technical guard, yêu cầu recheck (C10) | Không quyết thay đổi nào trọng yếu về tài chính/phê duyệt |
| S03 | Task intent, runtime policy, feedback có cấu trúc | Attempt receipt, budget ledger, workflow transitions (C10) | Không chạy tool/agent loop thay C03/C05/C07 |
| S04 | Owner output/intents, receipt và outbox từ C09 | Điều phối commit, delivery checkpoint và durable dedupe (C10) | Không author artifact của owner hay phát event trước commit |
| S05 | Run/task/delivery refs, quyết định scope | WorkflowStatus, dead-letter và yêu cầu redrive (C10) | Không ghi Resolution State, ApprovalRecord hoặc xác nhận thực thi |

## 4. Subsystem & Algorithm Strategy

### S01 — Command & Event Routing

**Vấn đề.** UI có thể gửi lặp yêu cầu, một commit có thể phát nhiều intent và một intent có nhiều consumer. Nếu mọi notification đều gọi lại engine, feedback loop dễ tự kích hoạt.

**Phương pháp [DESIGN].** Dùng registry tường minh theo loại message và schema version: producer được phép, consumer đích, guard, key derivation và quyền cần check. Command yêu cầu một owner thực hiện effect, có thể bị từ chối; event đã ghi thông báo cho các consumer độc lập. Route dùng ref có provenance, không tin payload AI hoặc nhãn UI để cấp quyền.

- `FindingsPublished` refresh UI và yêu cầu owner kiểm phạm vi case/baseline; không trực tiếp gọi AI Verification. `VerificationRequired` khởi tạo nhánh AI Verification mới từ release; luật tiếp tục cùng episode ở S03.
- `HandoffRecorded` không phải command bàn giao lại; `ApprovalRecorded` không phải lệnh thực thi. `OutcomeVerified` không gọi lại C02 nếu không có input mới.
- Cùng snapshot đến từ nhiều tín hiệu (ví dụ ingest và monitoring): dedupe evaluation nếu cùng mục đích và causal input, nhưng giữ intent theo dõi riêng nếu có hiệu ứng khác. Không drop tín hiệu chỉ vì chung `release_id`.

**Phương án / edge cases [OPEN].** Registry hữu hạn thay vì workflow DSL hoặc pub/sub tùy ý. Sai producer/scope bị chặn, ghi lý do đã che PII; schema chưa biết được cô lập. Trigger nội bộ theo đồng hồ, policy/config và fallback không thành event công khai mới nếu chưa đồng bộ §12.

### S02 — Dependency & Freshness Control

**Vấn đề.** Snapshot, finding, plan, policy, consent hoặc goals có thể đổi giữa khi task chạy và khi kết quả được dùng. Một release mới không tất yếu làm mọi finding/plan hết hiệu lực.

**[DESIGN]** (chốt theo integration review R-OI05 / G05) Chụp read cut C09 và dùng bảng C09 §5 cho approve/handoff, selection/rollout, task/answer và readback: `pinned` giữ lịch sử, `must_be_current` là guard tại điểm dùng, `freshness_marker` chỉ cue recheck, không là guard hay lý do tự supersede. Owner quyết materiality; C11 recheck grant/assignment/consent ở read–commit–egress. Pin `previous_release` cùng scope nếu có; C02 nhận đủ `EvaluationContext`, không tự đọc clock hay state mới giữa lần chạy.

| Dependency đổi | C10 xử lý | Owner quyết định |
|---|---|---|
| Snapshot / effective policy / engine config | Pin context mới; công việc cũ không được promote khi currency guard fail | C01/C12 phát hành input thuộc quyền mình; C02 đánh giá lại và xác lập thay đổi tài chính |
| `FindingChanged` / evidence đổi | Chỉ route các binding liên quan; fence task cũ, chuyển recheck | C02 xác định thay đổi finding; C05/C06/C11 quyết plan còn dùng được, cần kiểm lại, supersede hay duyệt lại |
| Goals / constraints / baseline liên quan | Chuyển C07 refresh phần phụ thuộc; không sửa selection hoặc baseline lịch sử | C13 là kênh merchant context; C07 quyết tính phù hợp và validity |
| Quyền / consent / approval revision đổi | Không cho task hoặc artifact được dùng vượt quyền; recheck tại write/egress | C11 quyết authz/consent và approval; C06 áp gate handoff |

Kiểm guard trước dispatch để tránh công thừa và kiểm lại tại commit/use để chống race. Dùng revision/CAS hoặc cơ chế tương đương; hash/`release_id` nhận diện nội dung, không xếp thứ tự mới/cũ. Event đến trễ không thay thế guard. Nếu CAS fail, giữ kết quả cũ và history hợp lệ; tạo operation mới trên cut mới nếu trigger còn hợp lệ và còn budget.

**Phương án / edge cases [OPEN].** Pin scoped read-set thay vì invalidate mọi thứ theo `release_id`. Đổi metrics không liên quan không tự vô hiệu approval; thiếu binding hoặc không chứng minh còn hiệu lực ở bước được bảo vệ thì fail closed. Chốt granularity, first publish và quy tắc coalesce với C02/C05/C06/C07/C09/C11/C12.

### S03 — Workflow Runtime & Budget

**Vấn đề.** Giới hạn một lượt AI không chặn chuỗi C02 → C03 → C02 hoặc retry nối tiếp qua nhiều release. Redelivery không được làm mới budget.

**Phương pháp [DESIGN].** Lưu `workflow_id`, semantic operation key và `attempt` riêng. Giữ budget theo root workflow (chung cho nhánh/attempt phát sinh) và verification episode theo merchant + target/gap do owner nhận diện. Episode có thể đi qua nhiều version của `finding_key` hoặc `release_id` cho cùng khoảng trống; không reset vì version mới, retry, fallback hay redrive.

| Giới hạn | Scope và cách chi tiêu | Khi hết |
|---|---|---|
| Dispatch / re-evaluation cap | Cấp workflow và episode; đếm điều tra, reevaluate sau feedback và rebase tự động; retry có cap riêng và vẫn tính tài nguyên cấp workflow | Không enqueue tự động; manual review có nhãn nếu hợp lệ, nếu không ghi `unresolved` ở workflow |
| Deadline | Deadline tuyệt đối cho active execution tính từ admission/resume segment; deadline attempt không vượt phần còn lại; human wait có freshness/expiry riêng, không giữ worker | Fence kết quả muộn; dừng/hiển thị chờ theo gate, không quyết nghiệp vụ thay người |
| Chi phí AI / fan-out | Reserve hạn mức cấp workflow trước dispatch; cap con không vượt quota còn lại; đối soát usage, giữ reservation bảo thủ nếu timeout chưa biết chi phí | Không dispatch AI khi thiếu quota hoặc không enforce được; dùng fallback của owner |
| No-progress | So refs nội dung/provenance và disposition có cấu trúc; cùng chứng cứ, duplicate decision hoặc rejection không có hướng mới không tính là tiến triển | Dừng tự động; không hỏi lặp trên cùng gap và basis |

C03/C05/C07 sở hữu **Goal → Observe → Plan → Act (tools) → Evaluate → Adapt/Stop**, tool scope, structured outputs, verifier và fallback. C10 truyền scope, cap/deadline rồi nhận reason và refs. C02 quyết proposal có làm đổi kết luận không; C10 không chấm evidence. Khi vòng tự động hết hạn mức, không tự mở workflow khác trên cùng input. Chỉ trigger mới độc lập hoặc resume được cấp quyền với input mới có nghĩa mới được cấp run/budget mới có lineage. Khi chưa hết hạn mức, input mới hợp lệ tiếp tục trong budget còn lại.

**Phương án / edge cases [OPEN].** Lease + attempt fence hoặc primitive tương đương thay cho gọi đệ quy handler. L3 chốt cap hữu hạn, timeout từng handler, accounting khi hủy và fairness giữa merchant; không bật AI automation nếu chưa enforce được giới hạn. Số lần retry, số vòng agent và số re-evaluate là ba đại lượng khác nhau.

### S04 — Commit & Reliable Delivery

**Vấn đề.** Crash sau ghi state nhưng trước dispatch làm mất trigger nếu chỉ gọi callback; dispatch trước commit làm consumer đọc bản dở. Timeout không chứng minh thao tác chưa ghi.

**Phương pháp [DESIGN].** Consume owner-bound `PublicationUnit` C09 §5: artifact/version do owner xác nhận, pointer move và currency guard, idempotency key, outbox intents. Với C02, giữ nguyên input/base, chỉ commit `ReleaseCandidate` pass integrity. C02 author intents; C09 lưu atomically; C10 vận chuyển sau commit, không tự tổng hợp `FindingChanged` hay `OutcomeVerified`.

1. C09 commit state/pointer và intent cùng unit; lỗi thì không dispatch. Nếu outcome chưa rõ, tra receipt theo cùng operation key; không tạo version mới để thử lại.
2. **[DESIGN]** (chốt theo integration review N08 / G04) Dispatcher enumerate tập route/target đã bind từ committed intent, giữ bền tập khóa `(event_id, route_id, target_key)`. `target_key` là identity scope/đích xử lý đã pin, không phải attempt hay worker. Ack chỉ khi mọi khóa có receipt bền đã xử lý hoặc đã bàn giao bền; fan-out lỗi một đích retry đích đó, không chạy lại đích đã xong. Ack tích lũy theo prefix liên tục; không nhảy qua intent chưa giữ bền.
3. Worker có thể nhận giao lại; owner commit/dedupe bằng operation key, C10 lưu delivery/attempt receipt. Crash trước ack hoặc sau owner commit phải replay/reconcile mà không lặp hiệu ứng logic.
4. MVP có thể drain local sau commit, lúc app khởi động/yêu cầu mới, hoặc qua lệnh drain được bảo vệ; không cam kết xử lý nền khi app không chạy. Không cần broker để giữ các invariant này.

**Phương án / edge cases [DESIGN] (chốt theo integration review OI-04).** Outbox ưu tiên hơn dual write. Commit-then-publish không có outbox chỉ tương đương nếu cùng commit lưu intent/marker bền để dựng lại đúng events; callback trong RAM không đủ. Đồng bộ receipt lookup, lease/ack per consumer và khôi phục nhiều instance với C09/owner.

### S05 — WorkflowStatus & Recovery Control

**Vấn đề.** Chặn bởi gate hoặc chờ người không phải lỗi hệ thống; một route lỗi không được làm mất các route đã xử lý hoặc làm UI báo nhầm đã thu hồi.

**Phương pháp [DESIGN].** C10 giữ status từng nhánh, lý do chờ/dừng đã sanitize, release ref còn hiển thị và ref owner để UI đọc trạng thái nghiệp vụ. Lỗi delivery không retry được hoặc hết retry vào dead-letter theo route/scope, với ref, code, attempts, correlation và checkpoint; không lưu raw prompt, PII, credential hay toàn văn chứng từ.

- Redrive cần quyền theo C11, audit và kiểm current guards/receipt; giữ operation key nếu cùng desired effect. Dependency mới cần command mới; không replay mù event cũ. Đã superseded hoặc denied thì không redrive để lách gate.
- Compensation kỹ thuật: hủy/quarantine work chưa commit, fence attempt, giải phóng reservation đã đối soát, hoặc yêu cầu owner recheck/phát version mới. Không xóa lịch sử hay đảo tiền/sổ/approval. Sau handoff, stale chặn dùng lại trong Finora và chuyển C06 review; không giả định thu hồi được gói đã ra ngoài.
- C13 phân biệt “Đang cập nhật”, “Đang dùng kết quả tại …”, “Cần bổ sung bằng chứng”, “AI không khả dụng — xem xét thủ công”. Không dùng success của workflow để gắn nhãn “đã thu hồi”, “đã duyệt” hoặc “đã cải thiện”.

**Phương án / edge cases [OPEN].** Cô lập lỗi theo route thay vì rollback toàn luồng. Projection Z10, freshness wording, quyền redrive, retention và checkpoint cần chốt với C09/C11/C13; không mở Bank Console cho thao tác này.

<a id="routing-vnext"></a>

### TRK-01 đến TRK-03 và MEM-03 · Điều phối theo bằng chứng · vNext 15/12/2026

[Thiết kế mục tiêu](../plans/2026-12-15-six-core-values-spec.md) · Chưa nghiệm thu trên phần mềm.

| Khi có thay đổi | Cách điều phối và giới hạn |
|---|---|
| Nguồn hoặc thông báo mới tới | Xác thực phạm vi, nối phản hồi với đúng hồ sơ. Chứng từ qua C01 và C02. Nếu thay đổi căn cứ, đánh dấu bản phụ thuộc để kiểm lại. C06 giữ nguyên việc và người nhận trong lúc chờ. Không coi lời hứa là tiền về. |
| Đến hạn hoặc đổi người | C06 xác định việc còn mở, mốc và người thay thế. Chống nhắc lặp theo việc, loại hẹn và phiên bản mốc. Đóng một lời hẹn không hủy các hẹn độc lập. Chuyển người không chuyển quyền. |
| Agent hoàn tất | Chỉ chuyển ứng viên có nguồn từ kết quả đã ghi thành công cho C14. Ánh xạ tham chiếu đã dùng và giả thuyết theo [C14 §7.4](c14-business-knowledge.md#memory-contract). Chống xử lý trùng khi nhận lại. |
| `KnowledgeUpdated` | Làm mới V1, vô hiệu phần lưu tạm liên quan. Lần dùng tiếp kiểm lại kể cả khi sự kiện chậm. Không tự gọi Agent lập lại đề xuất, tạo chữ ký hay sinh thêm tiền lệ từ chính sự kiện này. |
| Chủ chọn thay đổi quy trình | Tách lựa chọn khỏi xác nhận triển khai. Chỉ điều phối C08 so kết quả khi có mốc áp dụng và dữ liệu sau áp dụng. Phản hồi về C14 phải phân biệt quyết định, triển khai và kết quả đo. |

### Điều phối tra cứu và kiểm lại chính sách · vNext 15/12/2026

1. **Khi có câu hỏi.** C03, C05, C07 hoặc người dùng qua C13 yêu cầu tra cứu. C10 gắn `PolicyQuery` với công việc, danh tính, phạm vi, mục đích, mốc nghiệp vụ và bản chính sách từ ngữ cảnh đã xác thực. C11 kiểm quyền trước từng bước. C10 chuyển câu hỏi tới [C12 S08](c12-policy-capability-catalog.md#policy-agent) trong ngân sách tác vụ. Không cho Agent tự mở rộng quyền, gọi chéo nhau hoặc lấy toàn bộ V10.
2. **Khi nhận `PolicyAnswer`.** `resolved` dẫn tới mục do bộ tra cứu tất định chọn trong `PolicySnapshot` đã công bố và đúng hiệu lực. `candidate` chỉ cho xem nguồn chờ thẩm định. `conflict` chuyển xung đột cho người có thẩm quyền. `insufficient` chỉ ra nguồn còn thiếu. `denied` dừng truy cập và không tiết lộ tài liệu. Hết thời gian thì giữ kết quả độc lập đã có và chặn riêng quyết định thiếu căn cứ. Không tự gửi lại cùng câu hỏi cho đến khi có dữ kiện mới.
3. **Khi cần nguồn mới.** Thiếu dữ kiện giao dịch thì chuyển C03/C04. Thiếu nguồn công khai thiết yếu thì S08 chỉ yêu cầu S09 tra khi đã bật và C11 cho phép. S10 lập `PolicyChangeProposal` kèm danh sách ảnh hưởng dự kiến để người có quyền xem xét. Nếu được tiếp nhận, C12 S01 lập `PolicyChangeSet` để kiểm theo S06. Đề xuất chưa làm đổi trạng thái hồ sơ. Theo dõi nguồn công khai định kỳ là bước phát triển sau.
4. **Sau phát hành.** Dùng `PublicationReceipt` đã ghi của C12 theo §5, không tạo sự kiện chính sách mới. Chống lặp theo phiên bản kích hoạt, phạm vi và đối tượng cần xét. Đổi quyền hưởng thì C02 đánh giá lại theo kỳ liên quan, C03/C04 kiểm kết luận và câu hỏi phụ thuộc. Đổi thủ tục gửi thì C05/C06 và C11 kiểm bản đang trình. Đổi điều kiện thử thì C07 kiểm lại. C14 xem lại mục phụ thuộc, C13 làm mới phần liên quan. Không chuyển chữ ký sang bản thay đổi trọng yếu, tự gửi hồ sơ hay tự mở lại toàn bộ vụ đã đóng.

**MVP vận hành đích.** Trong thử nghiệm thực tế, nhận biên nhận sau khi phát hành, xử lý cả mốc đến hiệu lực trong tương lai và kiểm lại ngay tại điểm dùng bằng giờ hệ thống đáng tin cậy. Lưu tiến độ bền vững để tiếp tục sau gián đoạn. Nếu bỏ lỡ biên nhận, đối chiếu với phiên bản kích hoạt hiện hành, xử lý bù và đo độ trễ tới lúc hồ sơ được kiểm lại. Không chờ lượt kiểm định kỳ để chặn bản bị thu hồi. MVP hiện tại chưa chứng minh đường xử lý này.

## 5. Shared Domain Model & Data Flow

### 5.1 Các hợp đồng tham chiếu

| Model | Authority và cách dùng trong C10 |
|---|---|
| `FinancialStateRelease` | C02 author: consume `release_id`, `as_of`, `merchant_scope`, `input_versions`, integrity/coverage; không rewrite metrics |
| `Finding`, `Obligation`, `VerificationTask`, `OutcomeEvaluation` | C02 author: pin `finding_key`/version, obligation ref, task ref/basis, previous release và outcome ref theo từng route; không tạo biểu diễn nghiệp vụ thứ hai |
| EvidenceProposal / HumanDecision | C03/C04 author; dùng ref đã commit, target và provenance để C02 kiểm; source evidence mới qua C01 |
| ResolutionPlan / ResolutionCase / ApprovalRecord | C05/C06/C11 author tương ứng; pin version/binding khi chuyển kiểm và không dùng approval bản cũ cho bản mới |
| Observed baseline / ScenarioResult / ImprovementPlan | Baseline quan sát là ref C02; C08 giữ số liệu, assumptions và validity; C07 giữ plan. Selection chỉ ghi refs có version theo lệnh merchant |
| `WorkflowRun`, `WorkflowTask`, `DeliveryReceipt` | C10: mode, scope, correlation/causation, target, versions, task status, deadline/attempt fence, usage, receipt/checkpoint; tên logic [DESIGN] |
| `WorkflowStatus` / dead-letter | C10: projection đã lọc quyền, nhánh, trạng thái, reason, timestamp, release ref còn xem được; dead-letter không phải UI business state |

**Data flow:** command/event ref → scope và route → pinned context + dependency set → owner evaluation/decision → guarded publication qua C09 → committed intents → durable dispatch → status/refresh. Không chuyển observation thành assumption, plan thành approval hay receipt thành cash outcome.

### 5.2 Trạng thái task logic

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running: claim
    queued --> superseded: stale at dispatch
    queued --> stopped: budget exhausted
    running --> succeeded: durable effect or no-op
    running --> retry_wait: transient and eligible
    retry_wait --> queued: due and guarded
    retry_wait --> superseded: binding invalidated
    retry_wait --> failed: retry window expired
    running --> waiting_input: owner requests evidence or human input
    waiting_input --> succeeded: durable handoff to new continuation
    waiting_input --> superseded: binding invalidated
    waiting_input --> stopped: expired or unresolved
    running --> superseded: stale at commit
    running --> stopped: budget or no progress
    running --> failed: terminal technical error
    succeeded --> [*]
    superseded --> [*]
    stopped --> [*]
    failed --> [*]
```

Continuation từ `waiting_input` là task mới có operation key và giữ lineage/budget, không sửa context đã đóng băng; task trước chỉ hoàn tất khi bàn giao bền. Redrive là thao tác tường minh sau `failed`, không tự enqueue. Workflow tổng hợp theo nhánh; Understand có thể `succeeded` trong khi Verify `waiting_input` hoặc Prevention & Improvement `failed`. Status này không thay `Finding`, `ActionStatus` hoặc quyết định của C11.

**[DESIGN]** (chốt theo integration review M01 / M02 / OI-03) C10 dựng một `VerificationTaskBinding` từ C02/C09: `task_ref` = (release_id, task_key, task_version), merchant/target/evidence scope, `read_token`/cut, `as_of`, `run_mode` và pinned input refs (snapshot, policy, config, verification inputs, governance decisions và previous release nếu cần). C03/C04 dùng cùng lõi, `escalation_ref` tùy chọn nằm riêng. C13 đọc exact `VerificationQuestion` Z4b; submit kiểm assignment, current question/task revisions và hạn bằng trusted receipt; guard C04/C09 phân xử trước timeout. C10 chờ essential evidence ref, không chờ snapshot giả và không reask cùng gap.

**[DESIGN]** (chốt theo integration review OI-12) `BudgetLedger` bền theo episode identity (scope, owner/goal, stable subject/gap và run mode); reserve/settle theo operation key và fence revision. Retry, release mới không liên quan và manual resume không reset budget; owner quyết progress/stop, fallback có provenance và late result đã fence không đổi state. Tick/drain logic có thể được gọi thủ công MVP; re-arm chỉ khi dependency/điều kiện mới có căn cứ, không hứa background scheduler. Hết budget không làm mất release.

**[DESIGN]** (chốt theo integration review M10 / OI-10) `RecordRollout` từ C13 mang exact selection/plan version, mốc rollout khai báo, window/cohort và provenance/evidence C01 nếu có. C10 chỉ ghi `RolloutRecord` Z7c nhân danh merchant sau C11 guard, giữ riêng selection/context. Khi đủ refs, C10 map thành `MonitoringContext.comparison_spec` C08 §7: KPI/target từ exact `ImprovementPlan.target_specs[]`, cohort/window/mốc từ exact `RolloutRecord`, giữ plan/scenario/baseline và post-release cùng model/profile C08; không tự chọn KPI (chốt theo integration review V4-03). Dedupe bằng command identity; pending monitoring dùng key theo exact rollout, selection/baseline, post-release và phép đo. C08 author `MonitoringComparison` Z7b.

**[DESIGN]** (chốt theo integration review R-M13 / G04 / G08) `RecordDisposition` từ C13 → C11 kiểm quyền và author `GovernedDisposition` Z9. C10 đưa intent `evaluate_disposition` vào `continuation_intents[]` C09 §5 cùng unit Z9. Chỉ sau commit, drain/recovery đọc intent từ C09 qua `continuation_poll` (C09 §7; không phụ thuộc receipt phía caller), enqueue C02 với operation key ổn định theo `(scope, disposition identity, disposition version)` và exact ref trong `governance_decisions`; giữ `correlation_id`. Chỉ gọi `continuation_settle` (C09 §7) khi task đã được nhận bền hoặc kết quả xử lý đã ghi bền; crash trước commit không có intent, crash sau commit drain lại không nhân đôi task, key cũ lệch digest bị reject. Không đợi upload/attestation, không route từ `ApprovalRecorded`, không tạo event L1 mới. C02 chỉ phát `OutcomeVerified` khi evaluation đổi trọng yếu; C06 chiếu exact evaluation.

**[DESIGN]** (chốt theo integration review N03 / G08) `OutcomeEvidenceReceived` map exact committed `evidence_ref`, checked binding hoặc case/action/obligation refs, scope/basis và `correlation_id` vào `outcome_evidence_inputs[]` theo C02 §7. Nếu evidence-only, pin snapshot committed hợp lệ cùng scope và input digest mới; không synthesize `DataSnapshotReady`. C02 dedupe fact/evidence identity xuyên lane. Chứng từ cho answer đi C04, tiếp tục theo exact ref sau commit.

**[DESIGN]** (chốt theo integration review N04 / G09) C10 pin `ScenarioRequest` đúng C07 §7: exact `baseline_ref`/release slice, `merchant_context_ref`, `metric_selection`, `horizon`, và `reference_option_ref` khi cần so; route sang C08 không tự thêm defaults. Rollout, baseline/selection và committed post-release có thể đến lệch thứ tự, giữ pending nằm ngoài evaluation cho đến khi đủ.

**[DESIGN]** (chốt theo integration review V3-03) Với `ComparisonRequest` C07 §7, C10 kiểm scope/currentness theo C09 §5/C11, đọc exact `ComparisonCriteriaSpec` Z7a mà `criteria_ref` trỏ tới (C07 §7, không tự chọn hay dựng lại tiêu chí), kiểm `source_pins` còn khớp Z8/policy/descriptor đã ghim, rồi chuyển `aligned_result_refs[]` → `aligned_result_refs`, `option_refs[]` → `option_refs`, giữ `reference_option_ref`, `criteria_ref`, `profile_refs[]` → `profile_refs`, đưa spec đã resolve vào `criteria` trong `ComparisonContext` C08 §7. Thiếu/mismatch tiêu chí bắt buộc trả diagnostic hoặc để C08 kết luận `incomplete`; không chế criteria, đổi reference/top choice hay sửa goal.

**[DESIGN]** (chốt theo integration review G02 / G05) Recheck policy/descriptor dùng exact change readback C12 §7.1, giao với material read set C09 §5. Route owner đánh giá compatibility, recheck grant C11 tại điểm dùng; không thêm event policy-change, không invalidate theo mọi thay đổi trên toàn catalog.

**[DESIGN]** (chốt theo integration review G11) Một operating profile versioned theo owner/episode pin call, elapsed/cost caps, trusted deadline, retry/backoff bounded, review tick/cadence và fallback ref. Owner/C12 khai giá trị hợp lệ; C10 enforce ledger, deadline, backoff và fence, C11 recheck grants. Thiếu cap cho AI thì không gọi; hết cap/timeout kết thúc hoặc chuyển fallback owner cho phép (C04 direct, mẫu C05/C07, hoặc safe stop), giữ release đã commit, không promote late result. Review tick chỉ re-arm khi có điều kiện mới; đến hạn có thể xử lý bằng explicit tick/drain trong MVP. [OPEN] Giá trị caps/backoff/cadence, timezone và lịch hiển thị theo profile L3; đây là điểm mở chung.


## 6. Execution Lifecycle

### 6.1 Main evaluation và feedback

1. `DataSnapshotReady` từ C01 hoặc `ReconcileRequested` qua C13 đến C10. Xác thực scope/mode, chọn `as_of` tường minh; resolve snapshot, policy, engine config, verification inputs, governance decisions, engine version và `previous_release` qua C09/các nguồn có thẩm quyền. Không lấy thời điểm retry thay `as_of`.
2. C02 chạy deterministic, trả candidate hoặc lỗi. C10/C09 guard và publish nguyên tử. UI có thể đọc bản đã commit; AI không nằm trên critical path. Historical replay chỉ đọc/đánh giá lịch sử và có status riêng; không đổi active release, phát intent vào workflow hiện hành, mở case hay phát nghĩa vụ hiện hành.
3. Sau `FindingsPublished`, làm mới màn hình và điều phối C06 cùng [C07](c07-prevention-improvement-agent.md#prevention-agent) theo điều kiện riêng của từng nhánh. Dispatch verification từ `VerificationRequired` mới/đổi. Nếu C03 không phù hợp, unavailable hoặc hết budget, consume fallback có nhãn: C04 nếu có câu hỏi được phép, nếu không giữ unresolved. Không trả lời thay merchant.
4. `EvidenceProposed`/`HumanDecisionRecorded` dẫn đến C02 kiểm trên context mới nếu có input eligible. Chứng từ C01 giữ provenance riêng với attestation; chờ exact ref thiết yếu nếu lệch thứ tự, không tự hỏi lại khi no-change/unknown. `OutcomeEvidenceReceived` và disposition-only có continuation riêng theo §5, không đợi verification hoặc snapshot mới. C02 quyết kết quả; C10 không publish candidate lỗi.
5. Resolve: C05 trả `VerifiedDraftCandidate` nội bộ đã qua local checks. C10 gọi C11, chỉ commit exact plan/pass refs và `ResolutionPlanProposed` tại Z5 sau gate. C06 author `plan_bindings[]` và commit cùng CAS Z6 trước khi readback. Khi C06 yêu cầu replan, route C05 phần còn mở theo C06 §5 và đi lại pre-gate; không dùng progress/handoff cũ để giao lại. C13 gửi `RequestHandoff` riêng với `ReportProgress`; C06 recheck gate/currentness, author Z6 và event hậu commit. Watch không Finding chỉ chiếu `OrderState`.
6. Prevention & Improvement: context đã xác nhận ở Z8; `StrategySelected` chỉ thông báo Z7c sau commit selection. `RecordRollout` command riêng, C10 giữ ref đã commit. `NewMonitoringData` hoặc post-release đến trước rollout thì giữ pending theo selection và ghép lại khi có rollout, baseline/selection và committed post-release. Chỉ C08 quyết comparability; không ghi đè baseline. MVP không route controlled strategy handoff.

### 6.2 Identity, concurrency và retry

| Key / guard | Bất biến |
|---|---|
| Command key | Merchant scope + authenticated actor/issuer scope + command kind + caller request key. Bind digest của command (target, purpose, requested mode, version refs); cùng key khác digest → conflict, không overwrite; trả receipt cũ chỉ khi còn quyền đọc |
| Operation key | Merchant scope + kind + target/effect identity + pinned dependencies, gồm version, `as_of`, mode, `previous_release` nếu ảnh hưởng; owner giữ business identity độc lập để không tạo case/action mới chỉ vì release đổi |
| Event / delivery identity | `event_id` theo C09; delivery key `(event_id, route_id, target_key)` theo §4 S04, một khóa cho mỗi bound route/target |
| Attempt / base guard | Attempt token/lease khác nhau cho retry; writer đã bị fence không promote. Check head/CAS và currency refs tại commit; version conflict là rebase có chủ đích, không retry mù |

- Chỉ retry lỗi transient, dùng backoff hữu hạn (jitter nếu cần), cùng pinned input/key. Deadline không tự thu hồi công việc bên dưới: late result không được commit qua lease hết hạn; nếu đã commit trước timeout thì readback receipt, không chạy lại hiệu ứng.
- Denial, invalid payload, policy conflict và integrity failure không retry tự động. Thiếu dependency có thể đợi đến expiry; stale task được supersede. Hết retry kỹ thuật → dead-letter; hết budget hoặc không tiến triển → stopped có lý do, không biến thành dead-letter hàng loạt.
- Retry không thay previous release ngầm. `ReconcileRequested` khác request key nhưng cùng operation pin có thể join run hiện hành/reuse receipt còn hợp lệ. Không loại chứng từ thật khác identity chỉ vì trùng số tiền hoặc văn bản.

## 7. Public Interface & Decision Authority

Tên API dưới đây là **[DESIGN]** ở mức logic, không phải endpoint hoặc schema đã freeze.

```text
submit(command: MerchantCommand, caller: AuthorizedContext)
  -> AcceptedReceipt | PriorReceipt | Denied | Conflict | InvalidInput

dispatch(event: CommittedEventRef, dispatcher: AuthorizedContext)
  -> DurableRouteReceipt | Defer | Quarantined

get_workflow_status(scope, workflow_id, caller: AuthorizedContext)
  -> WorkflowStatus | UnavailableToCaller

redrive(dead_letter_ref, reason, caller: AuthorizedContext)
  -> AcceptedReceipt | PriorReceipt | Denied | Superseded

CommandEnvelope = { kind, request_key, merchant_scope, target_refs,
                    expected_versions, purpose, run_mode, input_refs }
EventEnvelope = C09 §5.1
DurableRouteReceipt = { event_id, route_id, target_key, delivery_key, result_ref?, status }
WorkflowStatus = { workflow_id, stage_states, safe_reason, status_revision,
                   updated_at, view_refs, visible_release_ref?, visible_as_of? }
```

Caller context do hệ thống xác lập, không tin principal/scope do payload tự khai. `AcceptedReceipt` chỉ nghĩa nhận bền yêu cầu; không có nghĩa release, approval, handoff hoặc outcome đã commit. UI chỉ đọc refs theo quyền; refresh signal không chứa kết luận chưa commit.

Ghi receipt và task đầu tiên trong cùng ranh giới bền, hoặc ghi intent có thể khôi phục task từ receipt. Không trả `AcceptedReceipt` nếu crash có thể làm mất yêu cầu đã nhận. Quyết định được bảo vệ (approval, handoff, selection) vẫn chỉ có hiệu lực sau commit của owner với current guards.

### 7.1 Event / command matrix (overview §10)

| Tên | Loại / producer nghiệp vụ | Route của C10 và guard |
|---|---|---|
| `DataSnapshotReady` | Event — C01 | C02 evaluate từ snapshot usable đã commit theo scope/mode. Không route trực tiếp sang C04: câu hỏi hiện hữu chỉ recheck gián tiếp qua release C02 (`FindingsPublished`/`FindingChanged`) (V4-05). |
| `ReconcileRequested` | Command — merchant qua C13 | C02 evaluate theo scope/`as_of` được phép; accept/deny và dedupe trước work, không mặc định ingest lại. |
| `FindingsPublished` | Event intent — C02 | C13 refresh/đọc task sẵn có; C06/C05 recheck case/plan đủ điều kiện, C07 recheck baseline theo dependencies, C11 đọc refs theo scope; C04 recheck câu hỏi hiện hữu nếu affected dependencies giao nhau. Không enqueue episode. |
| `VerificationRequired` | Event intent — C02 | Route task mới/đổi `task_version` qua `VerificationTaskBinding` tới C03 hoặc C04 trực tiếp; C11 kiểm scope quyền, C13 chỉ đọc projection. |
| `EvidenceProposed` | Event — C03 | Pin exact proposal/task và `ClaimRef` C03 §7 cho C02 kiểm field/basis; C11 kiểm/audit. |
| `HumanDecisionRecorded` | Event — C04 | C02 đánh giá lại decision có provenance; C11 audit, C13 refresh question/decision theo quyền. Không thay approval; unresolved không lặp hỏi. |
| `FindingChanged` | Event intent — C02 | C06 recheck binding; C05 replan khi được route, C07 recheck deps, C11 recheck gate, C13 refresh, C04 recheck câu hỏi hiện hữu theo affected dependencies. Không suy event từ đổi `release_id` hay tự gọi AI. |
| `VerifiedDraftCandidate` | Command nội bộ — C05 | C10 gọi C11 validate exact digest trước commit Z5; chưa phải plan hay event. |
| `ResolutionPlanProposed` | Event — C05, hậu commit Z5 | C06 bind exact plan/pass refs và currentness; C11 chỉ đối chiếu/audit, C13 refresh projection. |
| `ApprovalRecorded` | Event — C11 | C10 lấy `GateDecision` C11 theo exact action binding đưa vào `gate_decisions_by_action[]` của C06 (V4-01); C06 đọc exact records/gate, C13 refresh; event không tự bàn giao. |
| `RequestHandoff` / `ReportProgress` | Hai command — merchant qua C13 | C06 xử lý riêng: handoff cần exact binding, gate/currentness (C10 lấy lại `GateDecision` C11 tại thời điểm handoff, V4-01), anti-duplicate; progress chỉ cập nhật theo dõi, không grant hoặc kích lại handoff. |
| `HandoffRecorded` | Event — C06, hậu commit Z6 | Pin `HandoffRecord`; C06 theo dõi, C05 đọc state/history, C13 refresh, C11 audit; không dispatch lại handoff. |
| `OutcomeEvidenceReceived` | Event — C01 duy nhất, hậu commit evidence Z1 | Route C02 qua `outcome_evidence_inputs[]` §5/C02 §7; C06 theo dõi, C11 audit. Không chờ snapshot với evidence-only; chứng từ answer đi C04. |
| `OutcomeVerified` | Event intent — C02 | Pin `OutcomeEvaluation`; C06 close/reopen, C05 replan phần mở, C07 tìm cơ hội phòng ngừa, C11/C13 đọc scoped refs. Không gọi lại C02 trên input cũ. |
| `GoalsOrConstraintsChanged` | Intent theo xác nhận merchant qua C13, phát qua C10 sau commit Z8 | C07 tạo lại kịch bản liên quan với C08 theo `MerchantContext` đã commit; không sửa historical baseline. |
| `StrategySelected` | Event — C10 theo quyết định merchant qua C13 | Tách command chọn với event hậu commit `StrategySelection`; C07/C13 đọc refs, C11 guard quyền/version. Không phải rollout, approval hay handoff. |
| `NewMonitoringData` | Event — C01 | Điều phối C02 khi cần post-release; giữ pending đến đủ `RolloutRecord`, baseline/selection và committed post-release. Route C07, C13 chỉ đọc projection; không suy rollout từ thứ tự event. |
| `KnowledgeUpdated` | Event — C14 sau commit Z11 | Route C13 refresh. Không route C05/C07 lập lại plan; tri thức mới dùng ở lượt chạy sau. |
| Gọi C14 | Sau commit `FindingsPublished`, `FindingChanged`, `HumanDecisionRecorded`, `HandoffRecorded`, `OutcomeVerified`, `GoalsOrConstraintsChanged`, `StrategySelected`, `ResolutionPlanProposed`, `EvidenceProposed`, PolicySnapshot mới | Truyền exact committed refs; idempotent theo (merchant, ref, version). C14 lỗi không chặn luồng chính. |
| `ConfirmKnowledge` / `RejectKnowledge` / `AddBusinessNote` / `EscalateAlert` | Command — người dùng qua C13 | C11 kiểm quyền (A01.5) rồi gọi C14 commit Z11. |
| `RecordDisposition` | Command — merchant qua C13 | C11 author Z9; lưu intent cùng commit Z9, enqueue C02 sau commit theo §5. Không tạo event L1. |
| `RecordRollout` | Command — merchant qua C13 | C10 ghi Z7c sau C11 guard, C07 đọc exact `RolloutRecord`; có thể giải phóng pending monitoring. |
| `VerificationAnswer` / `DocumentSubmission` / `HumanQuestion` | Input lần lượt từ C13 / C04 / C03 | C10 route C04 / C01 / C04 theo scope; không phải ba event mới. |

`HandoffRecorded` thuộc C06; `StrategySelected` là intent C10 author theo lựa chọn merchant đã xác thực. C10 chỉ dispatch intent sau commit; C09 lưu outbox, không author event nghiệp vụ.

**[DESIGN]** (chốt theo integration review N09 / V3-02) C02 đã author `VerificationTask` trong `FinancialStateRelease`; chỉ `VerificationRequired` enqueue episode mới. Với `FindingsPublished`/`FindingChanged`, C10 tìm câu hỏi Z4b hiện hữu theo exact affected dependency refs trong scope, lấy `question_ref`/revision qua C09 rồi gọi `C04.evaluate_trigger` với committed release và các refs bị ảnh hưởng. Dedupe route theo `target_key` định danh question/revision; C04 quyết `NoChange` hoặc retire và guard CAS. Không gọi `prepare_questions`, không reask.

### 7.2 Decision authority

| Quyết định | Code / owner | AI | Human |
|---|---|---|---|
| Số tiền, hạn, nguyên nhân, nghĩa vụ, outcome | C02 kiểm và phát hành; C10 chỉ route | C03 đề xuất evidence | Bổ sung chứng từ/xác nhận có provenance qua C04 |
| Action/strategy và scenario | C11 kiểm plan/policy; C08 xác nhận số mô phỏng; C06 quản lifecycle | C05 chọn phương án trong tập hợp lệ; C07 đề xuất chiến lược | Merchant chọn, không bị C10/AI chọn thay |
| Approval/consent và handoff | C11 sở hữu Approval/Consent/Audit; C06 gate handoff; C10 chỉ chuyển refs | Không có quyền | Người có tên duyệt; thực thi ngoài Finora khi đủ điều kiện |

C11 §4 S03 là nguồn duy nhất cho amount/approval steps và exact binding; C10 vận chuyển quyết định, không tính ngưỡng, đếm người, handoff hoặc auto-execute. Verification không thay approval. MVP không có route `ControlledStrategyAction`; muốn mở phải có exact artifact C07 và owner/commit gate duyệt theo B01.

## 8. Integrity, Safety & Failure Handling

| Failure mode | Hành vi và hiển thị đề xuất |
|---|---|
| C02 integrity failure / policy conflict | Không promote candidate hoặc phát intent của nó; nếu bản trước vẫn được phép dùng, hiển thị `as_of`/freshness và lỗi lần cập nhật. Không dùng bản cũ vượt gate current |
| Không đủ snapshot/evidence/coverage | Route theo gap từ owner; hiển thị unknown/không đủ bằng chứng, không thay bằng 0 hoặc “không có lỗi” |
| C03/C05/C07 lỗi, timeout, hết budget | Giữ release; chỉ dùng fallback có nhãn do owner kiểm (manual review, phương án mẫu, khuyến nghị tất định); không báo AI live, không tự đổi finding/plan/strategy |
| Crash ở commit/dispatch, duplicate hoặc out-of-order | Tra receipt/outbox, redeliver idempotent, guard current refs; thiếu dependency thì đợi hữu hạn; cô lập route lỗi |
| Thiếu người duyệt, sai version hoặc revoke quyền ngay trước dùng | C11/C06 chặn tại use/commit, pending hoặc recheck theo owner; không auto-handoff, không áp duyệt cũ cho bản mới |
| Evidence outcome đến trễ hoặc chưa đủ | Không báo đã thu hồi, refund, ghi sổ hoặc cải thiện; giữ monitoring và chỉ chuyển C02 khi evidence có scope/binding hợp lệ |
| Wrong tenant, scope hay purpose | Chặn đọc/ghi/tool/export, sanitize status/log; từ chối không tiết lộ sự tồn tại/nội dung ref trái quyền |
| Consent thiếu/bị rút | Recheck C11 ở use/egress; chặn sử dụng doanh thu đã xác minh cho mục đích khác nếu không được phép. MVP ghi nhận consent, không cấp tín dụng hay tự chia sẻ |

Audit qua C11 liên kết snapshot/release → finding/evidence → plan/action → approvers → handoff/outcome; C10 bổ sung correlation/attempt refs đã minimize. Che PII trước prompt, log, video và projection. C13 áp dụng `docs/design/design-system.md` khi hiện status: câu chữ nêu đúng bản nháp/đề xuất, không hứa thực thi thay merchant.

## 9. Design rationale & alternatives

| Quyết định [DESIGN] | Phương án khác | Lý do |
|---|---|---|
| Application-level routes, local dispatch có durable boundary | Broker + microservices + workflow engine ngay MVP | MVP cần nhất quán và khả năng khôi phục, không cần hạ tầng phân tán; khi tách runtime giữ semantics và tests |
| C02 publish trước, AI chạy sau release | Pipeline đồng bộ chờ AI rồi mới publish | Không chặn số liệu tất định khi AI lỗi hoặc chờ người; Understand hoạt động độc lập |
| At-least-once delivery, idempotent effect và guarded commit | Hứa exactly-once end-to-end / dedupe theo body | Crash biên commit/ack vẫn có thể giao lại; semantic key phân biệt replay và evidence thật mới |
| Pin refs + check currency tại lúc dùng | Tin thứ tự event hoặc reset mọi plan khi có release mới | Tránh race; không bắt duyệt lại khi dependency không liên quan |
| Bounded workflow và fallback owner | Retry vô hạn hoặc để agent tự dừng | Vòng liên component vượt budget của một agent, cần giới hạn bên ngoài |
| Compensation kỹ thuật, giữ history | Rollback toàn chuỗi hoặc đảo giao dịch ngoài hệ thống | Giữ lineage và không vượt quyền con người; kết quả cũ còn dùng được có mốc thời gian rõ |

Extension point theo overview §14: thêm route/version và owner handler sau khi có contract, scope, budget và regression. Đổi adapter, policy hoặc model không đổi commit/approval invariants. Không xây plugin engine tổng quát trong MVP.

## 10. Validation & acceptance strategy

Mọi tiêu chí dưới đây là **đề xuất nghiệm thu**, chưa có kết quả chạy. Dùng doubles cho owner/C09 để test router/runtime độc lập, sau đó test tích hợp với owner guards thật; mock không chứng minh financial correctness hoặc an toàn production.

| Test | Fixture / stimulus | Tiêu chí đạt |
|---|---|---|
| Route contract | Mỗi tên §7.1, producer đúng/sai, version lạ và refs thiếu | 100% case route đúng owner hoặc deny/defer có lý do; 0 route trái scope |
| Replay / crash matrix | Duplicate command/event; crash trước commit, sau commit trước poll, sau durable enqueue trước ack, sau owner commit trước checkpoint | Không event trước commit; mỗi route hợp lệ có đúng một hiệu ứng logic hoặc dead-letter truy vết được; 0 case/action/approval nhân đôi |
| Concurrency / invalidation | Release đảo thứ tự, write race, đổi finding/evidence/policy/context trong khi chờ duyệt, đổi dependency không liên quan | 0 stale promotion/handoff; không kế thừa approval cũ; unrelated release không reset binding hợp lệ |
| Budget / liveness | AI trả cùng proposal, đổi wrapper không đổi evidence, rớt phản hồi, kết quả muộn, người trả lời “không biết” | Dispatch/retry/re-evaluate và chi phí được admit không vượt cap; dừng có lý do; không hỏi trùng gap/basis; không promote late attempt |
| History / fallback | Historical replay, AI offline sau C02 commit, Prevention & Improvement thiếu outcome mới | 0 active write do replay; release vẫn đọc được theo quyền; fallback có nhãn; không báo cải thiện/thu hồi thiếu chứng cứ |
| Governance | Đúng 1.000.000, trên ngưỡng, đổi sổ dù giá trị thấp, lặp cùng principal, revoke consent, cross-tenant | Hai approver khác nhau khi bắt buộc; 0 handoff thiếu gate hoặc sai version; 0 đọc/log/export ngoài scope. C11/C06 là oracle, C10 chứng minh không bypass |
| Recovery / compensation | Dead-letter rồi redrive, route khác đã xong, stale sau handoff | Giữ lịch sử và receipts; không lặp hiệu ứng đã commit; 0 thao tác ghi tiền/sổ/approval do C10 |

**[BTC][DATA]** Case §6.2–§6.4, §7 và overview §17: nghiệm thu tích hợp **2.400/2.400 đơn, 40/40 merchant** có kết quả hoặc trạng thái phù hợp và khuyến nghị kênh; kiểm bốn tình huống, view MCH-018/MCH-011 và VPBank alternative khi §6.3 áp dụng. Mã sau chỉ dùng chọn fixture:

| Acceptance path | Điều C10 cần chứng minh |
|---|---|
| ORD-00047 — COD | Release và provenance truy được; route theo kết quả C02/C05 tới owner phù hợp, không tự gửi claim |
| ORD-00373 — tiền khách | Từ obligation của C02 đến proposal được kiểm và đúng version approval; không tự refund, thử duplicate và stale decision |
| ORD-02186 — chờ đúng hạn | Không tự tạo hành động truy thu/duyệt giả; theo dõi hoặc recheck theo owner/policy, không dựa mã đơn để route |
| Tình huống đội chọn — ví dụ xung đột định danh | Chỉ route xác minh nếu có gap/task; không biến proposal thành kết luận khi C02 chưa kiểm |
| Hai merchant views / channel recommendation | Prevention & Improvement đọc đúng scope và observed baseline; goals đổi không mutate historical baseline; trace refs lựa chọn và nguồn so sánh |

Practice 50 case và 21 worked examples kiểm phần C02 có đáp án, không đo AI accuracy. C10 kiểm refs/version/route và giữ kết quả nullable; fixture độc lập đổi tên ID, thứ tự dòng, cách diễn đạt để phát hiện luật hard-code. Outcome sau snapshot dùng fixture có nhãn, không trình bày như dữ liệu thực.

**Eval AI liên component [DESIGN].** C10 cung cấp cùng read cut, fixture và trace để owner so với baseline overview §12: C03 matching cố định + manual review; C05 rule-to-action + template; C07 khuyến nghị cố định. Đo evidence/plan được verifier chấp nhận, số câu hỏi, effort, latency/cost, stop reasons và fallback rate. C10 kiểm không bypass và so route/delivery, không chấm relevance thay owner. Ngưỡng giá trị tăng thêm và p95 runtime/chi phí [OPEN] sau benchmark L3; không tuyên bố đã đạt.

**Fixture tích hợp cần đạt:** crash trước/sau durable receipt/ack, event cùng type nhiều subject và delivery out-of-order không nhân route effects; post-release đến trước rollout giữ pending; late agent result bị fence, hết budget không mất release, re-arm chỉ khi có điều kiện mới.

### Tình huống nghiệm thu bổ sung · vNext

Phiếu R17 bị nhận hai lần khi đổi ca và có báo có muộn. Chỉ xử lý một lần cho mỗi sự kiện có định danh nguồn, giữ riêng hẹn khách. Khi sự kiện cập nhật bộ nhớ đến trễ, kiểm lại quyền và phiên bản trước khi bàn giao vẫn chặn bản cũ. Không được kích hoạt vòng C14 → Agent → C14 không có dữ kiện mới.

**Ca kiểm chính sách.** Thủ tục gửi hồ sơ đổi sau phiên P42. Nhận hai lần cùng `PublicationReceipt` chỉ kiểm lại một lần đối với bản nháp phụ thuộc. Giữ nguyên phép tính phiên cũ nếu quyền hưởng không đổi. Khi từ chối truy cập nội bộ, không tự chuyển sang tìm công khai.

**Ca kiểm vận hành.** Dừng bộ xử lý trước giờ chuyển hiệu lực rồi thử bàn giao ngay sau mốc đó. Bản cũ phải bị chặn tại điểm dùng nếu điều kiện gửi đã đổi. Khởi động lại phải tìm đủ hồ sơ bỏ lỡ, không gửi lặp và truy được độ trễ từ mốc hiệu lực đến lúc kiểm xong.

## 11. L3 Design Roadmap & Implementation Handoff

| Thứ tự | Đặc tả L3 | Phụ thuộc / gate |
|---|---|---|
| 1 | Message/route registry, authority, typed envelopes, causal/operation keys | C01–C09/C11–C13; freeze route table và permission matrix |
| 2 | Publication transaction, outbox/inbox, checkpoints, receipt lookup và crash recovery | C09/C02; test cut points trước tích hợp agent |
| 3 | Dependency binding, version/currency guard và invalidation triggers | C02/C05/C06/C07/C09/C11/C12; test race approval/handoff và historical isolation |
| 4 | Runtime state, budget ledger, timeout/fencing, backoff, stop và resume | C03/C04/C05/C07/C11; chọn caps bằng benchmark, test vòng lặp và late result |
| 5 | WorkflowStatus projection, errors, dead-letter/redrive và UI | C09/C11/C13; kiểm wording, scope và giữ release ở nhánh lỗi |
| 6 | End-to-end scenarios, sequence diagrams, README Testing và video | Case §7–§8, overview §17–§18; chỉ báo kết quả khi chạy trên commit nghiệm thu |

Test scope/authority và trace từ bước đầu; không đợi UI hoặc agent hoàn thiện. Không chọn hạ tầng trước khi chốt semantics và điểm lỗi.

## 12. Open decisions & cross-component sync

**20/12/2026 · Kế toán gửi cải tiến cho chủ.** [Luồng C10](../../src/backend/orchestrator/suggestions.py) nhận `POST /api/merchants/{id}/recommendations/suggest`. Chỉ kế toán của cửa hàng được `send` một phương án đã kiểm tra. Chỉ chủ được `seen`. C10 xác minh lại vai, cửa hàng, kỳ dữ liệu, đề xuất và phạm vi cho phép ở thời điểm ghi. Lặp lại cùng yêu cầu trả về trạng thái hiện có. Không cho đổi người gửi hoặc ghi đè lời nhắn. Nhật ký ghi `improvement_sent` và `improvement_seen`, không lưu lời nhắn vào audit. Cả hai thao tác không tạo chữ ký, giao việc, chọn chiến lược hay bắt đầu thử nghiệm.

**20/12/2026 · [Improve and Prevent](../quality/improve-and-prevent.md).** C10 cung cấp cho C07 đúng một hàm chỉ đọc `policy_agent.improvement.answer`. Mỗi lô câu hỏi gắn với cửa hàng, kỳ, kênh, phương thức, đối tác. Khi điều tra, phản hồi của người kiểm tra hoặc chính sách đổi, bản đề xuất cũ cần được kiểm tra lại.

**20/12/2026 · Nguyên nhân lặp lại.** C10 đối chiếu nhóm C02 với hồ sơ điều tra, kiểm tra chính sách và chuyển thống kê cho C07. Một hồ sơ kế toán có thể bao phủ nhiều đơn. Các kết luận điều tra khác kỳ, khác phạm vi, bị phản đối hoặc còn thiếu kết quả kiểm duyệt không được dùng làm xác nhận nguyên nhân. Chi tiết ở [Improve and Prevent](../quality/improve-and-prevent.md).

**20/12/2026 · B02.** Lệnh giao việc lưu `RecommendationAssignment` Z7c theo cửa hàng và việc C07. Chỉ chủ giao cho chính mình hoặc kế toán cùng cửa hàng. Lệnh độc lập với chọn phương án, bắt đầu thử nghiệm và duyệt chi. MVP tiếp nhận `NewMonitoringData` khi nhập nguồn trên thử nghiệm đã xác nhận, kiểm tra bản chọn cùng phiên bản thử nghiệm tại lúc ghi nguồn và cho phép đọc lại để khôi phục phép đo của bản chốt đang dùng. Chưa xử lý ngược các nguồn có trước mốc xác nhận. Xem [kiểm thử](../quality/owner-review.md).

**Thay đổi 20/12/2026.** Định tuyến thay đổi mục tiêu, lựa chọn và dữ liệu theo dõi tới C07 một lần. Mã C08 trong lịch sử chỉ phép tính bên trong C07. Z7c vẫn tách chọn và áp dụng.

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** Theo dõi triển khai và thời gian thực hiện theo cửa hàng, kênh, lựa chọn đã lưu và phiên bản. Chỉ chủ xác nhận thay đổi thực tế. Kế toán xem cùng số liệu.

| ID | Điểm cần chốt [OPEN] | Owner / gate |
|---|---|---|
| O1 | **[DESIGN]** (chốt theo integration review N08 / G04) `EventEnvelope` C09 §5; delivery/receipt/ack cùng tập khóa `(event_id, route_id, target_key)` theo §4/§7. [OPEN] Wire evolution. | C01–C09/C11–C13; fan-out/dedupe |
| O2 | **[DESIGN]** (chốt theo integration review G04 / R-M13) Ack sau durable route receipt/handoff; disposition carrier theo C09 §5, dispatch hậu commit theo §5; CAS conflict owner recompute cut mới. [OPEN] Z10 projection và TTL L3 theo policy C11 (đầu mối G04). | Fixture chung: crash trước/sau commit Z9, fan-out lỗi một đích, key cũ lệch digest. |
| O3 | **[DESIGN]** (chốt theo integration review OI-05) Dùng dependency classes C09 §5 và materiality của owners; không dùng event order. | C02/C05–C09/C11/C12; test stale plan và unrelated change |
| O4 | **[DESIGN]** (chốt theo integration review G11) Operating profile và điểm mở numeric tại §5 (đầu mối G11); ledger theo episode, late result bị fence. | Fixture chung: retry không reset, late result không promote, hết budget không mất release; MVP tick/drain tường minh. |
| O5 | **[DESIGN]** (chốt theo integration review B02 / M05 / M08 / OI-06) MVP đi qua command pre-gate, event hậu commit, C06 bind và handoff riêng; watch không tạo case. | C05/C06/C09/C11/C13; governance trace |
| O6 | **[DESIGN]** (chốt theo integration review M04 / M06 / M10 / M13 / OI-08 / OI-10) Ghim evidence/evaluation/disposition và monitoring three-ref binding. | C01/C02/C06–C09/C13; test late inputs và thiếu evidence |
| O7 | **[DESIGN]** (chốt theo integration review G04 / G11) Durable route §4/§7, tick/drain và retry profile §5, retention theo C11 §5. [OPEN] Provisioning redrive chi tiết. | C09/C10/C11/C13; fault tests và UX |

**Hợp đồng cần đối chiếu trước freeze** (overview §5/§9/§10 và C02 §7 ưu tiên hơn chi tiết draft khác):

- **C01:** consume NormalizedDataSnapshot, CoverageReport và evidence/monitoring refs đã commit; chốt khi nào hai intent cùng input, không coi ticket đã đóng là outcome.
- **C02:** consume `evaluate`, `FinancialStateRelease`, `finding_key`/version, `Obligation`, `VerificationTask`, `OutcomeEvaluation` và bốn event intents; chốt ref/disposition, integrity/previous-release guard và replay mode; không đổi tên intent.
- **C03 / C04:** `VerificationTaskBinding` dùng chung; hint tùy chọn, câu hỏi versioned Z4b, answer/evidence và decision exact refs theo §5. Scope và purpose theo C11.
- **C05 / C06:** `VerifiedDraftCandidate` pre-gate, `ResolutionPlanProposed` hậu commit Z5; C06 bind, author `HandoffRecord` và `HandoffRecorded` hậu gate; không dùng progress hoặc delivery receipt làm outcome.
- **C07 / C08:** `ScenarioRequest` do C07 author; C10 chỉ pin refs, không tạo assumptions. `MonitoringComparison` thuộc C08 Z7b; selection/rollout thuộc Z7c theo §5.
- **C09:** `PublicationUnit`, `ScopedView<T>`, `History`, outbox và `CommitReceipt`; C10 là cửa commit MVP (không đổi ownership) và ack chỉ sau durable routing. C10 ghi Z7c và chuyển context Z8 theo lệnh merchant, không mở quyền author artifact của owner khác.
- **C11 / C12:** consume ValidationDecision, ApprovalRecord, ConsentRecord, AuditTrail, PolicySnapshot và AllowedCapabilities. Chốt audit/authorization tại write, dispatch/redrive và egress; không suy quyền từ event hoặc attempt count.
- **C13:** consume Merchant Commands/VerificationAnswer theo caller xác thực; phân biệt command response, WorkflowStatus và view nghiệp vụ. C13 qua command hợp lệ sở hữu MerchantContext theo §9; C10 chuyển yêu cầu, không đổi authority. Chốt display freshness, selection request và pending states.

### Thay đổi theo integration review

- B01 — Chuyển gate C11, không tính/ngầm cấp approval.
- B02 — Gọi C11 bằng command pre-gate, route event hậu commit đến C06.
- M01 — Dựng binding chung C03/C04 từ task version C02.
- M02 — Đọc question revision Z4b, guard submit/timeout.
- M04 — Route exact evaluation hiện hành đến C06.
- M05 — Tách request, record/event C06 và progress.
- M06 — Route duy nhất từ evidence commit C01, không đợi snapshot giả.
- M07 — Dùng envelope C09; route/delivery key ở receipt riêng.
- M08 — Không mở case cho watch không Finding.
- M09 — Không route controlled strategy handoff MVP.
- M10 — Commit rollout Z7c qua C11 và chờ đủ ba refs.
- M13 — Pin disposition trong context C02.
- OI-03 — Gắn hint/question/answer/decision và chứng từ exact.
- OI-04 — Một cửa commit, route/ack bền và phân biệt receipt.
- OI-05 — Dùng matrix C09 và owner materiality.
- OI-06 — Điều phối đúng phase proposal/binding/handoff.
- OI-07 — Dẫn gate C11 và khóa handoff Prevention & Improvement.
- OI-08 — Giữ correlation từ evidence tới case outcome.
- OI-10 — Giữ pending monitoring tới đủ inputs.
- OI-12 — Định nghĩa episode ledger và tick/drain.

Lần 2:

- B02 — Route `VerifiedDraftCandidate` pre-gate; không validate từ event hậu commit.
- M01 — Pin exact task và claim refs cho C02.
- M02 — Route question revision Z4b, không dùng hint thay câu hỏi.
- M04 — Route exact evaluation C06; không evaluate lặp input cũ.
- M05 — Route riêng handoff/progress và notification của C06.
- M06 — Route evidence C01 vào lane C02.
- M07 — Reuse envelope C09, receipt/ack theo route/target.
- M09 — Giữ khóa handoff Prevention & Improvement.
- M10 — Pin đủ rollout/baseline/post-release, giữ pending lệch thứ tự.
- M13 — Nối disposition-only đến C02.
- R-B02 — Pre-gate trước Z5, bind hậu commit.
- R-M05 — Không gán tác giả `HandoffRecorded` cho merchant.
- R-M13 — Durable continuation theo exact disposition version.
- R-OI05 — Dùng đủ pinned/current/marker từ C09.
- N01 — Chờ commit exact binding Z6 trước readback.
- N02 — Route replan phần mở về C05/C06.
- N03 — Map evidence-only, pin snapshot hợp lệ và digest mới.
- N04 — Pin đúng request C07 §7 cho C08.
- N05 — Pin `ClaimRef`, không nâng basis AI thành authority.
- N08 — Một khóa delivery cho mỗi event/route/target.
- N09 — Chỉ `VerificationRequired` enqueue verification.
- G03 — Chờ exact attachment và không reask cùng gap.
- G04 — Chốt dispatch/ack, retry, receipts và fail từng target.
- G05 — Dùng guard C09 và materiality owner, recheck quyền tại điểm dùng.
- G06 — Dẫn transition/replan bên C06, không tự quyết lifecycle.
- G08 — Nối correlation evidence/disposition → evaluate → projection.
- G09 — Pin comparison và measurement refs.
- G11 — Một operating profile dùng chung và guard episode.

Lần 3:

- B02 — Giữ đường C05 candidate → C11 pre-gate → commit và route C06.
- M01 — Giữ một exact task binding cho C03/C04.
- M04 — Dùng exact evaluation refs để route projection C06, không lặp evaluate input cũ.
- M05 — Giữ command merchant tách khỏi event C06 hậu commit.
- M06 — Route evidence hậu commit Z1 đúng lane C02.
- M07 — Dùng envelope C09 và bộ khóa delivery/receipt/ack riêng.
- M08 — Không enqueue Recovery cho watch không Finding.
- M09 — Giữ khóa controlled strategy handoff MVP.
- M10 — Thêm registry `RecordRollout`; monitoring pin đủ ba nhóm refs.
- M13 — Sửa thời điểm ghi intent Z9, drain và dedupe theo version.
- m01 — Giữ evaluate qua committed inputs, không chuyển authority khỏi C02.
- R-M13 — Registry và §5 cùng quy tắc lưu intent trước dispatch.
- N09 — Bỏ diễn giải L1 cũ; chỉ `VerificationRequired` enqueue episode.
- V3-02 — Route recheck C04 cho exact question/revision ở cả hai release/finding events.
- V3-03 — Resolve `criteria_ref` và map `ComparisonRequest` → `ComparisonContext`.
- V3-04 — Phân biệt actor merchant, author C10 và event evidence C01.
- G02 — Route policy recheck từ change readback C12, không thêm event.
- G04 — Gom fixture crash Z9, fan-out, digest mismatch và điểm mở delivery.
- G05 — Route theo exact material read-set, không invalidate toàn catalog.
- G11 — Gom fixture ledger/fence, retry và tick/drain.

**Lần 4 (freeze 12/12/2026):** 
- R-M13 — drain/settle continuation qua `continuation_poll` / `continuation_settle` C09 §7.
- V3-03 — đọc `ComparisonCriteriaSpec` mà `criteria_ref` trỏ tới, không tự dựng tiêu chí.
- V4-01 — lấy `GateDecision` C11 cho `ApprovalRecorded` và lấy lại tại `RequestHandoff`.
- V4-03 — map `MonitoringContext.comparison_spec` từ plan target_specs + RolloutRecord.
- V4-05 — bỏ route trực tiếp `DataSnapshotReady` → C04.

### Sửa đổi 13/12/2026 — vai trò người dùng và C14

- Vai trò: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định (overview v1.2 §2). Không đổi hợp đồng khác của file này.
- §7.1: thêm route tới C14, event `KnowledgeUpdated`, command tri thức.

### Sửa đổi 15/12/2026 · vNext

[TRK-01 đến TRK-03 và MEM-03 · Điều phối theo bằng chứng](#routing-vnext) · Đồng bộ đường đi giữa C01, C02, C03, C05–C09, C11, C13 và C14. Đây là hành vi mục tiêu, không bổ sung tên sự kiện vào registry đang chạy.

### Sửa đổi 15/12/2026 · Policy Agent [vNext]

Đồng bộ [C12 S08–S10](c12-policy-capability-catalog.md#policy-agent) và C11. Gọi theo công việc, dùng biên nhận hiện có để điều phối kiểm lại từng phụ thuộc. Theo [tổng quan v1.4](../finora-system-overview.md), đây là yêu cầu cho bản đích, chưa nghiệm thu trên MVP hiện tại.

### Sửa đổi 20/12/2026 · Dùng chung lượt phân tích đang chạy

C10 gộp yêu cầu khởi động, mở trang và tính lại khi cùng cửa hàng, bản chốt, phiên mục tiêu và chính sách kiểm. Đổi mục tiêu rồi quay về giá trị cũ vẫn tạo phiên mới, nên lượt trước không được công bố thay thế. Kiểm tra trạng thái không khởi chạy mô hình. [Kiểm thử C07](../../tests/backend/prevention/test_fast_prevention.py) bao gồm hai lượt mở đồng thời và thử lại một kênh bị gián đoạn.

## 13. Sources & review limitations

- `CLAUDE.md` và `finora-system-overview.md` §5, §9–§12, §14–§18: ownership, event semantics, governance, extension points, MVP và validation. `docs/components/c02-financial-intelligence.md` §5–§8: release, verification, publish guard và event intents.
- **[BTC]** `H4B S1_Round 2_Topic 2_Case.md` §5, §6.2–§6.4, §7–§9, Part C, Appendix A: bảo vệ người dùng, demo và acceptance. Chưa có clarifications log trong các nguồn review; kiểm lại trước nộp.
- **[DATA]** Dataset `ai-merchant-revenue-assurance/`: `README.md`, `FOR_TEAMS.md`, `docs/data-dictionary.md`, `docs/reconciliation-rules.md`, `docs/vpbank-merchant-services-snapshot.md`, `reference/*.csv`, `samples/worked_examples.md`, `practice_set/README.md`. Ngày chốt sandbox cuối 02/12/2026 giờ Việt Nam, không hard-code vào workflow. Ticket và nhãn catalog không phải kết luận tài chính hay policy điều phối.
- `docs/design/design-system.md` và draft L2 lân cận để đối chiếu UX/contract, không thay thế nguồn cha. Thiết kế chưa triển khai, chưa đo latency/chi phí và chưa chạy acceptance; không chứng minh hiệu quả AI hoặc business outcome.
