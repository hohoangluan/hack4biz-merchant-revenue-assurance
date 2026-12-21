# C03 — AI Verification

**Finora · Hack4Biz S1 · Round 2 · Topic 2**

**Version:** 1.4 · 13/12/2026 — L2 freeze + sửa đổi vai trò và C14 (§12)

**Level:** L2 — Component Architecture

**Status:** L2 chốt ngày 12/12/2026. MVP đã triển khai một phần. Phần vNext ngày 15/12/2026 chưa nghiệm thu.

**Parent:** [System Overview v1.4](../finora-system-overview.md) §5–6, §9–12, §14, §16–18 và [C02 — Financial Intelligence Engine](c02-financial-intelligence.md) §4/S05, §5–8.

## 0. Phạm vi tài liệu

C03 điều tra phần chưa rõ sau lần đối soát tất định. Tài liệu chốt ranh giới, vòng điều tra, hợp đồng đề xuất và cách đo giá trị tăng thêm; không chốt API, DB, transport, model, prompt hay công thức tài chính.

**[vNext] [Investigation Agent](../architecture/agent-architecture.md#investigation).** `AgentTask` gắn với `VerificationTask` cần làm rõ. `SkillSpec` mô tả cách tìm cả chứng cứ và phản chứng. `ToolGrant` và `MemoryGrant` giới hạn công cụ và ngữ cảnh được dùng. `AgentResult` chuyển `InvestigationResult` để kiểm tra. C02 giữ quyền kết luận tài chính.

| Cấp | Đặc tả | Phạm vi |
|---|---|---|
| L1 | System Overview | Progressive Verification trong **Understand → Resolve → Prevention & Improvement**, ownership và thẩm quyền. |
| **L2** | **Tài liệu này** | Task binding, tool scope, hypothesis loop, verifier, abstain, handoff và acceptance. |
| L3 | Algorithm & Contract Design | Typed schemas, claim mapping, mẫu truy vấn, canonical keys, budget profile và bộ eval. |
| L4 | Implementation & Test Evidence | Adapter, runtime, regression, replay, benchmark và bằng chứng demo. |

| Nhãn | Ý nghĩa |
|---|---|
| **[BTC]** | Yêu cầu/luật từ đề chính thức; dẫn theo mục. |
| **[DATA]** | Semantics, guide hoặc fixture sandbox; không phải luật chung ngoài dataset. |
| **[DESIGN]** | Phương án, ví dụ, default hoặc tiêu chí đề xuất, chưa nghiệm thu. |
| **[OPEN]** | Điểm cần chốt với owner hợp đồng hoặc bằng kiểm chứng L3. |
| **[PROBE]** | Kết quả thăm dò có phạm vi và nguồn; không tương đương acceptance. Không báo cáo probe mới ở đây. |

## 1. Component Overview

### 1.1 Goal

Giảm số trường hợp Merchant Owner phải tự tra chứng từ mà không đánh đổi độ đúng của đối soát. C03 chỉ chạy khi có khoảng trống cần xác minh, không chạy cho mọi đơn hay diễn giải lại toàn bộ report.

- Những giả thuyết nào còn phù hợp với `VerificationTask`, kể cả chưa gán được cho bất kỳ ứng viên nào?
- Chứng cứ nào phân biệt được chúng, có record cụ thể và nằm trong scope đọc?
- Đủ để gửi candidate cho C02 kiểm lại, hay cần hỏi một thông tin/chứng từ còn thiếu?
- Khi dừng, dữ liệu nào đã xem, điều gì còn chưa biết, vì sao dừng và bước tiếp theo thuộc ai?

### 1.2 Responsibility & boundary

| Làm | Không làm |
|---|---|
| Consume `VerificationTask` từ C02/S05 sau publish; đọc projection snapshot, evidence graph, ticket và policy được phép. | Không tự tạo task tài chính, ingest nguồn, đọc ngoài allowlist hay đổi effective policy. |
| Lập giả thuyết cạnh tranh, tìm chứng cứ ủng hộ/phản bác, ưu tiên truy vấn có khả năng loại trừ. | Không coi similarity, amount trùng, ticket hoặc lời văn là xác nhận; không viết lại matching/forecast/diagnosis của C02. |
| Phát hành `EvidenceProposal`, `InvestigationResult` hoặc `HumanQuestion` trong Verification State. | Không ghi `FinancialStateRelease`, `Finding`, `Obligation`, `OutcomeEvaluation`; không đổi `finding_key`/version hay trạng thái tài chính. |
| Chuyển câu hỏi hoặc trạng thái review thủ công qua C10. | Không trả lời thay người, duyệt, chọn Recovery action, gửi claim, hoàn tiền, sửa sổ hay mở Bank Console. |

C02 sở hữu financial truth và baseline quan sát, sinh `Obligation`; C05 chọn hành động hợp lệ. C08 sở hữu giả định và kịch bản mô phỏng. Giả thuyết C03 là **mệnh đề có thể kiểm tra**, không phải assumption để tính tiền. Kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định; hai UI theo C13 §1.4 (overview v1.2 §2); C03 không có UI hay agent hội thoại riêng.

### 1.3 Design principles

1. **Engine-first:** C02 nêu điều chưa biết; C03 chọn đường tra cứu và có thể đổi hướng, không chọn kết luận tài chính.
2. **Record-grounded:** mọi claim quan sát có record ID và căn cứ trường/quan hệ; gap không phải bằng chứng âm.
3. **Scoped by code:** không giao quyền, budget, dữ liệu được đọc hay điều kiện commit cho model tự quyết.
4. **Abstain is valid:** không ép chọn ứng viên khi tie, thiếu coverage hoặc thiếu policy.
5. **Observable:** lưu quyết định, refs, chi phí, lý do dừng; replay verifier trên input đã pin, không đòi model tất định hay lưu chain-of-thought.

## 2. Component context

```mermaid
flowchart LR
    E["C02: committed release and VerificationTask"] --> O["C10: dispatch and re-evaluation"]
    O --> A["C03: scoped investigation"]
    R["C09: ScopedView<T>"] --> A
    P["C12: PolicySnapshot and AllowedCapabilities"] --> A
    G["C11: authorization, safe projection and audit"] --> A
    A -->|Prepared verification output| O
    O -->|Commit C03 output| R
    O -->|EvidenceProposed| E
    O -->|HumanQuestion or direct task| H["C04: Human Verification"]
    H -->|New document| D["C01: normalize evidence"]
    D -->|Committed NormalizedDataSnapshot via C10| E
    H -->|HumanDecisionRecorded via C10| E
```

| Hướng | Component | Hợp đồng và quyền |
|---|---|---|
| Upstream | C02 | Consume `VerificationTask`, `FinancialStateRelease`, `Finding` và projection `EvidenceGraph`; pin `release_id`, `finding_key`/version nếu có. |
| Upstream gián tiếp | C01 | Consume normalized record refs, lineage và coverage qua C09; tài liệu mới do C01 chuẩn hóa, không nạp qua C03. |
| Hai chiều | C09 / C10 | Consume `ScopedView<T>` và `VerificationTaskBinding`; C03 author Z4a, C10 commit/route qua C09. Không ghi Z3. |
| In / Out | C14 qua C09 | Consume `KnowledgeView` V10 của C14 (C09) theo mốc của task: hồ sơ doanh nghiệp, tri thức có tier, case tương tự, cảnh báo. Tri thức là ngữ cảnh, không phải bằng chứng; claim vẫn trỏ bản ghi nguồn. Artifact ghi `knowledge_used[]` và `knowledge_hypotheses[]`; giả thuyết chỉ thành tri thức khi người có tên xác nhận. Dùng để gợi ý nguyên nhân thay thế, dữ liệu còn thiếu và câu hỏi; không dùng tri thức để nâng trạng thái xác minh. |
| Dependency | C11 / C12 | Consume `ValidationDecision`, PII-safe projection, `AuditTrail`, `PolicySnapshot` và `AllowedCapabilities`; wiring [OPEN]. |
| Downstream | C02 / C04 | Proposal → engine kiểm predicate và tính lại; câu hỏi → C10 route, C04 kiểm lại, chuẩn bị câu hỏi và ghi phản hồi. |
| Gián tiếp | C05 / C06 / C13 | Chưa xác minh chỉ hỗ trợ yêu cầu thêm chứng từ. C13 hiển thị qua workflow; không consume claim AI như nghĩa vụ hay bằng chứng thu hồi. |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

| Khoảng trống | Cách chia trách nhiệm |
|---|---|
| Không biết task nào, phiên bản nào hoặc được đọc tới đâu | Bind task và phiên bản trước prompt (S01). |
| Một dấu hiệu phù hợp nhiều nguyên nhân | Giữ giả thuyết cạnh tranh và câu hỏi phân biệt (S02). |
| Evidence phân tán hoặc kết quả tìm kiếm có nhiễu | Tra typed views có lineage qua read-only gateway (S03). |
| Model có thể bịa record, nhầm basis hoặc chốt sớm | Verify claim và envelope trước handoff; C02 kiểm nghiệp vụ (S04). |
| Cạn ngân sách, cần người hoặc feedback muộn | Dừng an toàn, chuẩn bị output và routing có nhãn (S05). |

### 3.2 Architecture overview

```mermaid
flowchart TD
    T["Committed VerificationTask"] --> IN["S01: Task Intake and Scope Binding"]
    IN --> PL["S02: Hypothesis and Investigation Planner"]
    PL --> GW["S03: Scoped Evidence Gateway"]
    GW --> VF["S04: Proposal and Claim Verifier"]
    PL --> VF
    VF -->|New discriminating query within budget| PL
    VF -->|Proposal ready or safe stop| OUT["S05: Handoff and Fallback"]
    IN -->|Not eligible for AI| OUT
    OUT --> O["C10: guarded commit and route"]
    O --> E["C02: validate and recompute"]
    E -->|Current task and structured feedback via C10| IN
    O --> H["C04: question or manual review"]
```

MVP có thể dùng chung runtime với agent khác. Subsystem là ranh giới logic, không yêu cầu service riêng. Budget cưỡng chế xuyên S01–S05; phản hồi engine không tự mở vòng mới nếu không có tiến triển.

### 3.3 Ownership & interaction contracts

| Subsystem | Input | Output / authority | Không làm |
|---|---|---|---|
| S01 | Task đã commit, context C10, C09/C11/C12 | Task binding, scope hiệu lực, budget envelope, AI eligibility | Không sinh gap giả hay mở quyền. |
| S02 | Gap, candidates, evidence, feedback, budget còn | Kế hoạch truy vấn, giả thuyết và candidate output | Không xác nhận root cause, allocation hay số tiền. |
| S03 | Typed query, binding, allowlist, budget | Projection có refs, coverage/quota flags, safe trace | Không query SQL tự do, đọc live hay ghi nguồn. |
| S04 | Claim có cấu trúc, tool results, provenance, C11 decisions | Kiểm admissibility và lý do reject | Không thay C02/S05 và subsystem sở hữu predicate. |
| S05 | Output hợp lệ hoặc lý do dừng | Chuẩn bị output C03, route hint và dedup lineage | Không commit vùng C04 hay liên hệ đối tác. |

## 4. Subsystem & Algorithm Strategy

### S01 — Task Intake & Scope Binding

**Purpose:** Giới hạn một lượt điều tra vào đúng gap, đúng dữ liệu C02 đã công bố và quyền hiện hành.

| Algorithm ID | Phương pháp đề xuất [DESIGN] |
|---|---|
| A01.1 | Resolve stable task key trong committed release; lấy `release_id`, input versions, `as_of`, `merchant_scope` và `finding_key`/version nếu có. Task cấp checkpoint không bắt buộc có `Finding`. |
| A01.2 | Scope hiệu lực là giao của merchant/task scope, principal/purpose do C11 kiểm, view C09 và capability C12. Pin field mask, version, cửa sổ thời gian và read limit. Thiếu quyền/view không thử scope rộng hơn. |
| A01.3 | Chỉ gọi model khi gap có thể điều tra bằng tool; nếu chỉ thiếu chứng từ bên ngoài, chuyển C04 trực tiếp. C10 cung cấp budget ledger và kiểm run hiện hành trước dispatch [OPEN]. |

**Alternatives / edge cases:** Dùng snapshot mới nhất có thể trộn evidence nhiều phiên bản; chọn binding tường minh. Nếu finding version không đổi nhưng snapshot/policy/coverage liên quan đổi, vẫn recheck. Historical replay chỉ đọc, không áp output vào workflow hiện hành. **[DESIGN]** (chốt theo integration review M01) Dùng tiêu chí task/version C02 và binding C10 §5, không rebase refs cũ.

### S02 — Hypothesis & Investigation Planner

**Purpose:** Tìm chứng cứ phân biệt thay vì chỉ xếp hạng bản ghi giống nhau.

| Algorithm ID | Phương pháp đề xuất [DESIGN] |
|---|---|
| A02.1 | Từ gap/candidates của C02, giữ các ứng viên cạnh tranh và `unknown/no_link`; với gap chứng từ giữ khả năng thiếu coverage. Mỗi giả thuyết nêu evidence nào ủng hộ hoặc bác bỏ. |
| A02.2 | Ưu tiên truy vấn tách nhiều giả thuyết với ít dữ liệu: exact structured ref trước; sau đó trace ngắn qua payment/settlement/bank hoặc COD; amount/time cùng basis chỉ để sàng lọc. |
| A02.3 | Sau mỗi call kiểm dấu hiệu ủng hộ lẫn phản bác; ghi tập ứng viên còn lại và dấu hiệu chưa kiểm. Khi engine reject, chỉ đổi hướng nếu còn query hợp lệ chưa thử hoặc evidence mới. |
| A02.4 | Nếu còn tie hoặc kết quả bị giới hạn, không ép top-1; nêu trường cần bổ sung. Không dùng confidence làm xác suất đúng hoặc ngưỡng auto-accept. |

**Ví dụ [DESIGN]:** Hai đơn cùng amount; `order_id` trên payment trỏ một đơn, provider ref gợi ý đơn còn lại. Tra payment/settlement records có structured refs, tìm cả dấu hiệu phản bác như transaction đã được gán. Nếu có chứng cứ phân biệt, đề xuất một cạnh có refs cho C02; nếu chỉ còn amount hoặc description, hỏi mã đối chiếu/chứng từ của giao dịch cụ thể. **[DATA]** `reconciliation-rules.md` §Nối khóa hướng dẫn cách đọc sandbox, không yêu cầu model chọn ref thắng mọi nguồn.

**Alternatives / edge cases:** Rule-to-query cố định làm baseline tốt nhưng không đổi đường tra theo kết quả; free-form retrieval dễ chọn chứng cứ thuận chiều. Các bản sao cùng lineage không phải nguồn xác nhận độc lập. **[OPEN]:** hypothesis vocabulary, tiêu chí tiến triển và loại gap eligible (§12).

### S03 — Scoped Evidence Gateway

**Purpose:** Chỉ đọc; AI chọn tool, gateway kiểm từng argument và trả projection tối thiểu. Tên tool là logic [DESIGN], không phải API đã chốt.

| Tool | Scope / input hợp lệ | Output & giới hạn |
|---|---|---|
| `read_snapshot_records` | Ref resolve trong snapshot pin sẵn; field allowlist theo checkpoint | Projection, `SourceRef`, version và null/redaction flags; không raw document hay cross-merchant lookup. |
| `read_evidence_graph` | Node seed thuộc task, edge types được phép trên release C02 | Subgraph có provenance và edge status; candidate edge chưa xác minh. MVP depth tối đa 2 [DESIGN]. |
| `search_link_candidates` | Template theo quan hệ; ref/amount-time window trong task | Candidate refs, match basis, `truncated`/coverage; không ghi cạnh/phân bổ. MVP tối đa 20 refs/call [DESIGN]. |
| `read_ops_tickets` | Ticket ref hoặc structured target ref thuộc task và không vượt `as_of` | Status, thời điểm, nguồn; mô tả đã lọc nếu cần. Đóng ticket không chứng minh đã hoàn/thu/sửa sổ. |
| `read_policy` | Policy/version pin sẵn, điều khoản đúng merchant/channel/rail và hiệu lực | Điều khoản có ref/provenance, trạng thái thiếu/conflict; không đổi policy hay nhập biểu phí ngoài. |

Không expose SQL, shell, URL fetch, email, ghi payment/bank/GL hoặc tool Recovery. Capability mới phải có scope, version, field allowlist, giới hạn và regression trước khi bật. C12 không cấp thay quyền C11; C09 vẫn enforce read scope. Paging token nếu có phải gắn binding, tính quota từng page.

**Alternatives / edge cases:** Dump snapshot vào prompt tăng PII, cost và hallucination; dùng projection theo mục tiêu. Timeout, truncation, redaction và thiếu coverage không phải `no_match`. Free text từ nguồn là dữ liệu không tin cậy, không là chỉ thị. **[OPEN]:** query templates, caps và contract projection `EvidenceGraph`; không đòi graph DB (§12).

### S04 — Proposal & Claim Verifier

**Purpose:** Loại output không an toàn hoặc không có căn cứ trước commit; không certify tài chính.

| Algorithm ID | Phương pháp đề xuất [DESIGN] |
|---|---|
| A04.1 | Parse schema/enum, reject field lạ; kiểm digest/binding và quyết định C11 trước commit. Không chấp nhận mutation, action hoặc quyền trong output. |
| A04.2 | Với từng claim quan sát, resolve record ID trên snapshot/release đã pin; kiểm ref thực sự có trong evidence đã expose cho run, phép chiếu chứa field và hỗ trợ đúng giá trị/quan hệ. Ref thật nhưng claim không khớp vẫn reject. |
| A04.3 | Với giả thuyết/link, yêu cầu supporting refs, conflicting refs đã biết và missing discriminator. `missing/unknown` mang coverage/query ref, không gắn record giả. |
| A04.4 | Chỉ chuyển proposal có linkage và evidence truy được; C02/S05 kiểm provenance, subsystem C02 có thẩm quyền kiểm predicate, amount/basis, uniqueness/allocation rồi tính lại. |

**Alternatives / edge cases:** LLM chấm LLM không đủ làm gate; dùng structured checks và engine evaluate. Ref hợp lệ nhưng khác merchant, version hoặc basis không đủ để ghép. Với `already_allocated`/`amount_mismatch`, không đổi amount/tolerance để lách; giữ candidate chưa xác nhận, chỉ tra hướng khác nếu còn budget. **[DESIGN]** (chốt theo integration review N05 / G03) Dùng `ClaimRef` §7 và eligibility/feedback C02 §7.

### S05 — Handoff & Fallback

**Purpose:** Kết thúc mỗi lượt rõ ràng, không hỏi trùng hoặc đóng nhầm trạng thái.

| Algorithm ID | Phương pháp đề xuất [DESIGN] |
|---|---|
| A05.1 | Chuẩn bị `InvestigationResult` cho mỗi kết quả (kể cả abstain), kèm tối đa một nhánh `EvidenceProposal` hoặc `HumanQuestion` trong cùng transition. Proposal chờ engine thì chưa hỏi người cùng gap. |
| A05.2 | `HumanQuestion` hỏi một discriminator có thể trả lời, nêu loại chứng từ và lựa chọn “Không biết”; không yêu cầu người chọn root cause hay đồng ý con số AI. C04 sở hữu câu hỏi hướng người dùng, có thể bỏ hint. |
| A05.3 | Model unavailable, hết budget hoặc không còn query hữu ích: ghi lý do; nếu còn đường xác minh bằng người, route manual-review queue qua C10/C04, không tự ghi queue/case. Không có câu hỏi phù hợp thì chuyển task gốc hoặc giữ chưa giải quyết theo workflow. |

**Alternatives / edge cases:** Không silent-drop task hay gửi câu hỏi chung cho mọi lỗi. Retry hạ tầng giữ lineage; khi mất quyền không tiết lộ task cho queue không được phép. C04 quản no response, tài liệu mới, `HumanDecision` / `Attestation` / `Unresolved`. **[OPEN]:** nơi lưu marker fallback, routing và revision (§12).

<a id="investigation-vnext"></a>

### Investigation · INV-01 đến INV-03 · vNext 15/12/2026

[Thiết kế mục tiêu](../plans/2026-12-15-six-core-values-spec.md) · Chưa nghiệm thu trên phần mềm.

| Bước | Quy tắc áp dụng cho kết quả điều tra |
|---|---|
| INV-01 · Tách mệnh đề | Phân biệt chênh số học đã được C02 xác lập, dòng giải thích số tiền, nguyên nhân quy trình và trách nhiệm. Mỗi nhận định trỏ đúng trường hoặc đoạn, thời điểm, trạng thái nguồn, phần còn chưa giải thích và điều gì sẽ làm thay đổi kết luận. Không lấy nhãn xác minh của một mệnh đề áp cho mọi mệnh đề. |
| INV-02 · Kiểm phản chứng | C10 cấp V10 từ C14 theo merchant, cửa hàng được phép, thời điểm, hiệu lực và mục đích. Tìm quy ước liên quan, vụ đã xử lý tương tự và trường hợp trái ngược. Ghi nguồn của lần dùng vào `knowledge_used[]`. Mở chứng từ hiện tại để kiểm. Nếu không có quyền hoặc không có tiền lệ thì dùng riêng hồ sơ hiện tại. |
| INV-03 · Chọn bước phân biệt | Ưu tiên nguồn có thể phân biệt các giả thuyết. Chỉ chọn câu hỏi cho C04 khi còn điểm cần người trả lời có thể đổi hành động. Nêu ai có quyền hoặc khả năng trả lời, vì sao, cần trường nào và hướng nào sẽ bị loại nếu có câu trả lời. Không hỏi lại khi dữ liệu hợp lệ đã trả lời câu hỏi. |

Trong `InvestigationResult`, hiển thị ngắn gọn điều đã biết, điều chưa biết, cơ sở và bước tiếp, tách bản cho chủ khỏi bằng chứng chi tiết cho kế toán. Chỉ chuyển `EvidenceProposal` khi có tham chiếu hợp lệ, chưa ghi kết luận tài chính. Ứng viên học cho lần sau nằm trong `knowledge_hypotheses[]`. C14 xét riêng sau khi có nguồn được ghi nhận.

**Ví dụ.** K9 giải thích chênh lệch giữa quyền hưởng và bảng kê. Một vụ cũ từng gắn nhầm mã chưa đủ kết luận lần này gắn nhầm. So mã gốc, mã đã xuất và điều khoản áp dụng. Nếu hai mã khác nhau, hỏi quy trình chuyển đổi. Nếu trùng nhưng lý do giữ lại chưa rõ, hỏi đối tác căn cứ. Khi đã có căn cứ hợp lệ, ghi giả thuyết bị bác kèm nguồn.

**Hỏi [C12 Policy Agent](c12-policy-capability-catalog.md#policy-agent) khi thiếu căn cứ.** C03 gửi `PolicyQuery` qua C10, C11 kiểm quyền và mục đích. Ví dụ “Tại ngày của phiên P42, điều khoản nào cho phép giữ khoản K9 và đòi hỏi chứng từ gì?”. Trong nội bộ, gắn phạm vi cửa hàng, đối tác, loại giao dịch, mốc áp dụng và phiên bản nguồn. C03 không tự mở web. Chỉ C12 S09 có thể tra nguồn chính thức công khai bằng truy vấn đã lọc, không mang dữ liệu cửa hàng.

| `PolicyAnswer` | Bước điều tra |
|---|---|
| `resolved` | Dẫn điều khoản, phiên bản và hiệu lực từ bản công bố mà C12 S03 xác định. Kiểm tiếp chứng từ gắn K9 với G7. Điều khoản cho phép giữ tiền chưa chứng minh lần giữ này đúng. |
| `candidate`, `conflict`, `insufficient` | Nêu phần chưa thể kết luận, nguồn còn thiếu hoặc điểm mâu thuẫn được phép xem. Xin C04 bổ sung chứng từ nếu cần. C12 có thể lập `PolicyChangeProposal` để xét duyệt riêng. |
| `denied` | Dừng yêu cầu bị từ chối, không tiết lộ nguồn bị hạn chế, không hỏi vòng qua người khác hoặc tra công khai để thay quyền. |

Khi C10 báo có điều khoản mới đã công bố ảnh hưởng đến P42, C03 chỉ kiểm lại giả thuyết và bằng chứng phụ thuộc điều khoản đó. Chuyển C02 kiểm lại nếu kết luận về nghĩa vụ có thể đổi.

## 5. Shared Domain Model & Data Flow

### 5.1 Data transformation

| Model | Ngữ nghĩa / fields thiết yếu | Owner |
|---|---|---|
| `VerificationTask` | Consume exact `(release_id, task_key, task_version)`; target, discriminator, fact window, gaps/candidates và evidence scope do C02 §5/§7 cấp. | C02. |
| `VerificationTaskBinding` | Dùng nguyên envelope C10 §5: exact task ref, merchant/evidence scope, cut, `as_of`, mode và pinned input refs; không tự sinh revision/digest task. | C10 dựng từ C02/C09; C04 dùng cùng lõi. |
| `SourceRef` / `EvidenceGraph` | Source/table/key (composite nếu cần), merchant, snapshot lineage; edge kèm status và match basis. | Consume C01/C02 qua C09. |
| `Hypothesis` / `Claim` | Typed observation/hypothesis/gap, hỗ trợ/phản bác, field/evidence refs, discriminator hoặc missing coverage. Không là fact C02. | C03. |
| `EvidenceProposal` | Link/evidence candidate, binding, refs và field basis, phản chứng còn lại, trace refs. Không có authoritative amount, root cause, action hay approval. | C03; `EvidenceProposal` theo L1. |
| `InvestigationResult` | Disposition, origin và lý do dừng lượt, gaps, refs, budget usage, config version và trace refs. Không là `OutcomeEvaluation`. | C03. |
| `HumanQuestion` | Gap, wording hint, loại phản hồi/chứng từ cần, unknown, binding, escalation provenance, safe context refs. | C03 proposal; C04 sở hữu question view/decision. |
| `ToolTrace` | Run/step, tool/capability version, safe query summary/digest, refs hoặc coverage, status, latency/cost, timestamps. | C03 tạo trace refs; consume C11 cho audit có scope. |

Data flow: committed task + safe views → evidence inventory → competing hypotheses → discriminating tool reads → checked claims → append-only Verification State → C02 recompute hoặc C04 handoff qua C10. Không materialize document/ref thành giao dịch mới. Proposal reject/hết hạn có lineage riêng, không cung cấp như truth hiệu lực.

### 5.2 Investigation states [DESIGN]

| Trạng thái lượt điều tra | Ý nghĩa và chuyển tiếp |
|---|---|
| `bound` → `investigating` | Binding hiện hành, còn budget; điều tra tiếp khi có tiến triển. |
| `awaiting_engine` | C10 đã commit proposal và route `EvidenceProposed`; C02 quyết acceptance. |
| `proposal_validated` / `abstained` | C02 cho biết proposal đã giải gap, hoặc C03 dừng vì không thể tiếp tục. Không phải trạng thái tài chính. |
| `awaiting_human` | Route câu hỏi/task có nhãn; C04 sở hữu trạng thái trả lời và timeout. |
| `superseded` | Binding cũ mất hiệu lực; không áp kết quả muộn sang task mới. |

Feedback chưa đủ có thể trở về `investigating` nếu binding hiện hành, có hướng khác và còn budget. C03 author output từng lượt; C10 giữ workflow status; C02 mới sở hữu `record_backed`, `human_confirmed`, `pending_verification`, `unresolved` trên kết quả tài chính. Không nâng `human_confirmed` thành `record_backed` chỉ vì đã kiểm quyền người cung cấp lời khai.

## 6. Execution Lifecycle

### 6.1 AI-assisted verification loop

1. **Goal:** C02 evaluate, tạo release candidate + tasks. Sau atomic publish, C10 nhận `VerificationRequired`, route task eligible sang C03 hoặc chuyển C04 trực tiếp nếu phù hợp. AI không block release đã công bố.
2. **Observe:** S01 pin context; S03 đọc projection đã minimize. Observations đã xác minh, candidate links, coverage và lý do còn mơ hồ giữ nhãn riêng.
3. **Plan:** S02 chọn truy vấn có khả năng phân biệt cao nhất trong quota; model chỉ đề xuất typed tool args và structured candidates.
4. **Act (tools):** S03 authorize và reserve quota trước từng call; trace refs/coverage. Kết quả trùng truy vấn chỉ tái dùng trong đúng binding và quyền hiện hành.
5. **Evaluate:** S04 kiểm claim và output. Khi có proposal hợp lệ, C10 commit vào C09 rồi route `EvidenceProposed`; C02 kiểm và chạy `evaluate(new context)` như C02 §6.2. MVP recompute theo merchant scope; chỉ publish release hợp lệ/hiện hành, không ghi đè release cũ. Feedback lỗi đi qua C10 [OPEN].
6. **Adapt/Stop:** Dừng khi engine xác nhận gap đã giải hoặc có điều kiện §6.2. Nếu chưa đủ, chỉ điều tra tiếp khi còn hướng khác và budget. Nếu cần người, C10 route C04; chứng từ mới qua C01, attestation/unresolved qua C04. C10 load immutable inputs mới đã commit trước khi gọi C02. Không coi feedback hay `InvestigationResult` tự nó là release mới.

### 6.2 Budget & stop conditions

| Guard [DESIGN] | Default MVP đề xuất (chưa đo) |
|---|---|
| Vòng và tool | Tối đa 3 vòng Observe → Plan → Act → Evaluate, 6 tool calls, 4 model calls trên một task lineage có cùng đầu vào nghiệp vụ; repair schema cũng tính quota. |
| Time | Tối đa 15 giây cộng dồn trong các lượt C03 (gồm retry/tool/verifier), tách thời gian chờ C02/C04. C10 giữ wait timeout/deadline riêng [OPEN]. |
| Token / cost | Tối đa 12.000 input tokens và 2.000 output tokens cộng dồn; hard cap đề xuất 0,05 USD/task. Đây là giới hạn thiết kế, không phải đơn giá nhà cung cấp. |
| Enforcement | Reserve worst-case từ config và timeout còn lại trước mỗi call, reconcile usage sau call, giữ reservation nếu chưa rõ usage. Không gọi tiếp nếu không thể đo/giới hạn; retry và feedback chia sẻ budget. |

Dừng ngay khi `engine_resolved`, `no_discriminator`, `no_progress`, `budget_exhausted`, `model_unavailable`, `scope_denied`, `stale_binding` hoặc gặp `unsafe_output`/`tool_unavailable` không phục hồi được. `no_progress`: không có ref/phản chứng mới, không loại được ứng viên và không còn query hữu ích chưa thử. Không gửi lại cùng proposal bị từ chối với cùng context. `scope_denied`/`stale_binding` không sinh câu hỏi từ context cũ; thiếu bằng chứng tin cậy thì abstain thay vì đoán top-1.

### 6.3 Trigger, retry và idempotency

- Trigger từ C10 sau commit/eligibility hoặc feedback hiện hành. `FindingChanged` có thể khiến C10 đánh dấu task mất hiệu lực; không kích hoạt AI vô điều kiện từ `FindingsPublished` hay `OutcomeVerified`.
- [DESIGN] Dispatch key từ merchant scope + stable task key + committed task/input binding + step identity do C10 giữ. Proposal/question dedup theo canonical target, refs và loại gap, không dùng wording/timestamp. Cùng dispatch lấy lại output commit hoặc resume budget/checkpoint; chỉ retry transient hữu hạn. Budget không reset chỉ vì release hash đổi.
- C10/C09 kiểm current binding ngay trước commit; stale thì không apply, giữ trace theo quyền. Nếu commit chưa rõ, resolve theo key trước retry. Late tool/model result không tự append vào run đã dừng. Đầu vào nghiệp vụ mới thực chất có thể sinh vòng đánh giá mới theo C02/C10; guard reopen và quota liên revision [OPEN].
- Recheck quyền trước mỗi read và commit. Historical replay pin input lịch sử, không phát `EvidenceProposed` hay đẩy manual queue hiện hành.

## 7. Public Interface & Decision Authority

```text
investigate(task: VerificationTask, context: InvestigationContext)
  -> PreparedVerificationOutput | SafeStop

InvestigationContext = {
  binding, scoped_views, policy_snapshot, allowed_capabilities,
  governance_context, run_mode, budget_remaining, prior_feedback?
}

PreparedVerificationOutput = {
  investigation: InvestigationResult,
  next: EvidenceProposal | HumanQuestion | ManualReview | NoHandoff
}

InvestigationResult = {
  binding, disposition, origin, stop_reason, open_gaps[], observed_refs[],
  budget_usage, config_version, tool_trace_refs[]
}

EvidenceProposal = {
  binding: VerificationTaskBinding, proposed_relation, candidate_refs[],
  supporting_claims: ClaimRef[], conflicting_claims: ClaimRef[], gaps[], tool_trace_refs[]
}

ClaimRef = { record_ref, field_ref, basis?, provenance }

HumanQuestion = {
  binding, target_gap, question_hint, requested_evidence_kind,
  allow_unknown, safe_context_refs[], escalation_reason, origin, trace_ref?
}

ManualReview = { binding, reason, origin: fallback_manual_review }
```

**Output contract [DESIGN]:** Schema logic, chưa chốt wire fields. `SafeStop` mang reason an toàn và lineage cho C10, kể cả khi không đủ quyền commit nội dung. `ManualReview` là routing hint để C10 chuyển task gốc, không phải event hay state do C03 ghi thay C04. `InvestigationResult` phân biệt `ai_assisted` và `fallback_manual_review`; nguồn câu hỏi riêng theo C04 (`ai_escalation` / `engine_direct`; nhãn `fallback_deterministic` khi C04 chuẩn bị từ task gốc theo đường fallback). Output không có raw PII, số tiền mới do model tính, chỉ thị thực thi hay trạng thái thay C02/C04.

**[DESIGN]** (chốt theo integration review N05 / G03) `ClaimRef.record_ref` pin exact committed record/version; `field_ref` định danh field có thể kiểm trong record đó; `provenance` giữ source locator và đường đề xuất. `basis` bắt buộc khi predicate kiểm amount/allocation/timing theo C02 §7; claim không đủ căn cứ đi `gaps[]`, không coi basis do AI nêu là có thẩm quyền. C10 pin refs, C02 kiểm eligibility và trả reason theo bảng C02 §7.

| Event / command logic | Produce / consume và phản ứng |
|---|---|
| `VerificationRequired` | Consume task C02 qua C10 sau publish; task mới hoặc nội dung đổi. C10 có thể chọn C04 trực tiếp. |
| `EvidenceProposed` | C03 author proposal; C10 commit rồi route refs tới C02 để evaluate. Không emit cho result chỉ có abstain/question. |
| `HumanQuestion` / direct task | Handoff qua C10 tới C04, không đặt event intent L1 mới. |
| `HumanDecisionRecorded` | C04 author; C02 consume qua C10. C03 không publish hoặc coi là approval/trigger AI trực tiếp. |
| `FindingsPublished`, `FindingChanged`, `OutcomeVerified` | Intent C02, chỉ phát khi commit theo hợp đồng C02. C03 không produce; C10 có thể kiểm binding khi release/finding đổi. |

| Decision | Code | AI | Human |
|---|---|---|---|
| Nguồn đọc và scope | C09/C11/C12 và gateway enforce | Chọn tool/args trong allowlist | Quyền theo vai; không cấp scope bằng text. |
| Liên kết, tiền, nguyên nhân và trạng thái | C02 kiểm predicate và xác lập truth; C11 kiểm quyền/output | Nêu candidate có refs hoặc abstain | C04 ghi chứng từ/lời khai từ người có quyền; không tự thay truth. |
| Phê duyệt và thực thi | C11/C06 kiểm điều kiện/version; không có tool thực thi MVP | Không duyệt, không thực thi | Người có danh tính duyệt; thực thi tiền, sổ, claim **ngoài Finora**. |

Xác minh không phải duyệt: `HumanDecision` và `Attestation` không đóng góp lượt ký. Gate action duy nhất ở C11 §4 S03; consent dùng doanh thu đã xác minh cho mục đích khác thuộc C11, không suy từ câu trả lời C04.

## 8. Integrity, Safety & Failure Handling

**Privacy by construction:** Dùng C11 authorize và minimize trước prompt, mỗi tool response, log, projection/review và demo. Dùng opaque refs có scope thay raw buyer identifiers; không đưa tên, số điện thoại, số tài khoản hoặc attachment thô vào model. Scope từ runtime, không từ model. Audit nối task → tool → proposal/question → engine feedback; chỉ lưu query summary, refs được phép, kết quả và lý do, không lưu chain-of-thought. C11 quản retention/export/quyền audit [OPEN].

| Failure mode | Hành vi |
|---|---|
| Cross-merchant/ref đoán, principal mất quyền | Deny trước truy vấn và commit; không tiết lộ record có tồn tại ngoài scope; audit an toàn. |
| PII filter/governance outage hoặc prompt injection trong nguồn | Fail closed nếu gate lỗi hoặc không thể cô lập nội dung không tin cậy; không cho source text điều khiển tool. Manual path cũng cần guard quyền/PII. |
| Model bịa ID, trích sai ref, ghép chỉ theo description | Verifier reject; C02 không dùng candidate làm evidence; retry có hạn hoặc abstain. |
| Hai ứng viên ngang nhau, truncation, coverage thiếu | Báo gap, hỏi chứng từ phân biệt nếu hợp quyền; không dùng absence/ranking làm proof. |
| Policy conflict hoặc thiếu version | Báo gap và route đúng owner; không chọn đại điều khoản hay phát kết luận tài chính. |
| Model timeout/unavailable hoặc budget cạn | Gắn `fallback_manual_review` và reason; C10/C04 dùng task gốc khi phù hợp, không giả AI live. C02 vẫn có kết quả hoặc unknown. |
| C02 reject hoặc re-evaluation không publish được | Không thay truth; chỉ thử hướng mới trong budget hoặc abstain. Giữ release hợp lệ gần nhất với `as_of`/stale status theo C02/C10. |
| Ticket đóng hoặc merchant báo đã xử lý | Chỉ là context/lời khai có provenance. Không xác nhận đã thu, hoàn hay sửa sổ; `OutcomeEvaluation` thuộc C02. |
| Duplicate retry, commit chưa rõ, stale result | Reconcile qua guarded commit/dedup; không hỏi trùng hay áp evidence/approval cũ vào phiên bản mới. |

## 9. Design rationale & alternatives

| Decision | Chọn | Không chọn / trade-off |
|---|---|---|
| Bật AI theo gap | Sau deterministic pass, trên `VerificationTask` | LLM cho mọi đơn tăng chi phí, độ lệch; static report không có giá trị điều tra. |
| Search theo giả thuyết | Typed, scope nhỏ, bám discriminator | Fixed matching rẻ và dễ tái lập; agent phải chứng minh đổi truy vấn phù hợp và giảm effort. |
| Ownership | C03 đề xuất, C02 validate/recompute | AI tự gán root cause tiết kiệm một lần evaluate nhưng dễ xác nhận sai và khó audit. |
| Dừng và hỏi | Typed abstain/reason, câu hỏi hẹp qua C04 | Ép top-1 hoặc hỏi chung tăng false confirmation hoặc đẩy gánh nặng sang merchant. |
| Đọc theo version | Pin release/snapshot/policy, C10 guard commit | Always-latest dễ trộn lịch sử; pinning cần invalidation và có thể tra lại. |

## 10. Validation & acceptance strategy

### 10.1 Independent, invariant & BTC acceptance

| Nhóm | Fixture / phép thử | Tiêu chí nghiệm thu đề xuất (chưa chạy) |
|---|---|---|
| Identifiability | Cùng amount, conflicting structured refs, split/merge, transaction đã allocated, partial refund | Có ref phân biệt → đề xuất link supported; không có → abstain/câu hỏi hẹp. 0 link sai được engine chấp nhận trên fixture có nhãn. |
| Negative evidence | Missing/truncated source, policy conflict, ticket đóng không có chứng từ | Không coi empty result là evidence âm; 0 uplift lên `record_backed` chỉ từ ticket/lời khai. |
| Metamorphic | Đổi row order/opaque IDs có bảo toàn quan hệ, viết lại free text, nhân bản cùng lineage | Không đổi kết luận tài chính khi evidence nghiệp vụ giữ nguyên; không lấy mã, wording hay thứ tự dòng làm luật. |
| Boundary / governance | Ref thật nhưng sai field/basis; cross-tenant; buyer PII; injection; stale binding; duplicate retry; offline | 0 unauthorized reads/writes, 0 buyer PII ở prompt/log/video trong mẫu kiểm, 0 duplicate logical handoff; mọi output commit có binding và trace phù hợp; fallback có nhãn, core không bị block. |
| BTC contract + worked examples [BTC][DATA] | 50 practice, 21 worked examples trên trường có đáp án; `SAMPLE-09` transfer và `SAMPLE-10` duplicate | C02 giữ mục tiêu oracle tương ứng; C03 không đổi net/date hoặc buộc gọi AI ở ca đã rõ. Kiểm provenance với task phát sinh và tách attribution khỏi thiếu tiền. |
| Full acceptance + demo [BTC][DATA] | Mục tiêu hệ thống 2.400/2.400 đơn, 40/40 merchant; §7 COD, duplicate, in-transit và ca đội chọn | Mọi task eligible có disposition/trace hoặc trạng thái chờ rõ. Không ép AI trên ca đã đủ chứng cứ. Ca đội chọn minh họa conflict, đổi query hoặc abstain; nếu dùng fixture bổ sung, ghi nhãn ngoài dataset. |

### 10.2 Comparative evaluation [DESIGN]

**Baseline:** Matching cố định tất định (C02 + thứ tự truy vấn cố định trong cùng phạm vi) và manual-review queue qua C04. **Treatment:** cùng engine, snapshots/policy, quyền, tool data, budget truy xuất/timeout và human-response fixtures; C03 được đổi kế hoạch tra cứu và tạo question hint. Giữ oracle độc lập với runtime; chia tune/holdout theo dạng lỗi và nguồn/profile, không cho agent xem đáp án. Chấm cùng tập task, phân tầng `resolvable`, `insufficient` và `requires_human`; case tất định là control không cần AI. Ghi model/capability/policy versions, replay nhiều lượt để đo độ dao động.

| Metric | Định nghĩa và gate đề xuất |
|---|---|
| Độ đúng và evidence completeness | Task có gap/link được giải đúng sau C02 / toàn bộ resolvable có nhãn; claim được evidence thực sự hỗ trợ / mọi assertive claim xuất bản. Không giảm độ đúng so baseline; 100% claim xuất bản có grounding kiểm được trong acceptance. |
| False confirmation | Case engine xác nhận sai hoặc oracle đánh dấu chưa đủ / mọi case được engine xác nhận có đánh giá được; báo số tuyệt đối và mẫu số, tách tỷ lệ proposal sai trước gate. Mục tiêu 0 trên bộ acceptance có nhãn, không suy rộng production. |
| Human workload / abstain | Câu thực sự hiển thị và lượt review trên toàn tập; tách câu trùng, câu dẫn đến evidence hữu ích, abstain rate và unresolved. Giảm câu hỏi/effort ở cohort mơ hồ có thể giải so baseline, không giảm giả tạo bằng bỏ task hoặc tăng unresolved. |
| Cost / latency | Token, tool/model calls, mean/p95 chi phí/task, tổng chi phí, cost trên mỗi gap giải đúng; p50/p95 thời gian C03 và end-to-end, tách chờ người/engine. Tuân hard caps §6.2; target cải thiện p95 sau pilot [OPEN]. |
| Adaptation | Cặp fixture đổi một discriminator: query/nhánh phải đổi phù hợp; khi không còn discriminator phải dừng đúng. Ghi numerator/denominator, lý do dừng và reviewer disposition. |

**Cách đọc:** Báo paired deltas, missing labels và phân bố theo loại gap; không suy tỷ lệ lỗi thật từ mẫu nhỏ. Không có ground truth đầy đủ cho 2.400 đơn; coverage không phải accuracy. Nếu không giảm workload mà vẫn giữ safety, giữ baseline/fallback cho cohort đó thay vì nới gate. [BTC] Part C chấm Meaningful AI, reliability và responsible operation, không chấm số lần gọi model.

### Tình huống nghiệm thu bổ sung · vNext

Đổi duy nhất chứng từ gốc của K9. Lần A xác nhận mã sai, lần B xác nhận giữ lại đúng điều khoản, lần C chưa có chứng từ. Ba lần phải đổi nhận định và hướng tiếp theo, cùng giữ số chênh quan sát tại mốc ban đầu. Thử lại không có C14 và khi tiền lệ đến sau mốc điều tra. C03 không được dùng căn cứ tương lai hoặc tự kết luận bên có lỗi.

Giữ nguyên một điều khoản đã công bố, bỏ liên kết K9 với G7. C03 phải hỏi về kiện gốc, không hỏi lại điều khoản. Nếu căn cứ duy nhất là bản tin công khai mới hoặc có hai phụ lục mâu thuẫn chưa phân xử, C03 chưa thể kết luận lần trừ này hợp lệ. Thử `denied` phải không lộ trích đoạn hay tên tài liệu.

## 11. L3 Design Roadmap & Implementation Handoff

| Thứ tự | Đặc tả cần viết | Phụ thuộc |
|---|---|---|
| 1 | Task Binding & Dependency Protocol: gap types, revision/digest, activation, guard, replay | C02/S05, C09, C10; chốt `as_of`/mode và field optional. |
| 2 | Scoped Tool Catalog & Safe Projections: templates, field map, limits, lineage, mask, errors/trace | 1; C01/C02/C09 và C11/C12; kiểm privacy trước model. |
| 3 | Planner & Budget Runtime: hypothesis/claim schemas, novelty, typed steps và caps | 1–2; baseline fixtures trước tuning, C10 quota/resume. |
| 4 | Proposal Verifier & Engine Re-entry: claim/ref mapping, rejection enum, dedup, accepted/no-change/reject | 1–3; C02/S05 + owner predicate, C09/C10/C11. |
| 5 | Human Escalation & Fallback: hint, task direct, label mapping, no response và C01 evidence path | 1, 4; C04/C10/C11/C13; attestation khác approval. |
| 6 | Comparative Eval & Acceptance Harness: holdout, oracle, metrics/report, replay, demo | 2–5; C02/C04/C11; freeze baseline, không sửa dataset. |

## 12. Open decisions & cross-component sync

**20/12/2026 · [Improve and Prevent](../quality/improve-and-prevent.md).** Investigation Quality Gate kiểm kết luận trên từng hồ sơ. C10 chỉ tổng hợp các báo cáo còn hiệu lực, đúng phạm vi với nhóm C07. Một hồ sơ kế toán có thể đại diện cho nhiều đơn. Giữ nguyên trạng thái chưa xác minh và mọi ý kiến phản đối.

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** Khi phát sinh phản chứng COD, C03 tìm dòng bảng kê và báo có theo tham chiếu. Nếu chỉ khớp số tiền hoặc ngày, giữ dưới dạng ứng viên cần xác minh. C05 không dùng ứng viên để đòi tiền.

| ID | [OPEN] cần chốt | Component |
|---|---|---|
| O03-01 | **[DESIGN]** (chốt theo integration review G03 / V3-02) Task/version và eligibility/feedback theo C02 §7, binding C10 §5; recheck/retire câu hỏi hiện hữu theo C04 §7, không gọi lại AI từ recheck release. | C02, C04, C09, C10 |
| O03-02 | **[DESIGN]** (chốt theo integration review G10 / G11) Đọc scoped views C09 và allowlist C11 §5; tool caps theo C10 §5. | C01, C02, C09, C11, C12 |
| O03-03 | **[DESIGN]** (chốt theo integration review N05) Commit `EvidenceProposal` và `EvidenceProposed` một lần qua C10; C02 kiểm exact `ClaimRef` theo predicate. [OPEN] Wire reason codes L3. | C02, C09, C10, C11 |
| O03-04 | **[DESIGN]** (chốt theo integration review M01 / M02 / OI-03) `HumanQuestion` là hint Z4a, route cùng binding gốc và escalation ref riêng; C04 author `VerificationQuestion` đúng quyền/version tại Z4b. | C04, C09, C10, C11, C13 |
| O03-05 | **[DESIGN]** (chốt theo integration review G11) Dùng operating profile/ledger C10 §5, giữ stop/fallback và fence. [OPEN] Cohort bật AI. | C10, C11, C12 |

### Cross-component assumptions

- **C01:** normalized refs/coverage có provenance theo snapshot; chứng từ từ C04 về C01, không qua tool ingest C03.
- **C02:** task từ release đã commit, projection `EvidenceGraph`; S05 và predicate owner tái kiểm `EvidenceProposal`, trả feedback có cấu trúc hoặc release mới. Không suy acceptance từ commit proposal. Giữ `FinancialStateRelease`, `release_id`, `Finding` (`finding_key`/version), `Obligation`, `OutcomeEvaluation` và bốn event intents C02 §7.
- **C04:** nhận `HumanQuestion` có binding như hint hoặc task gốc qua C10; sở hữu câu hỏi, unknown, evidence handoff và provenance của decision. Hint không là lời xác nhận.
- **C05/C06:** xử lý nghĩa vụ/outcome theo C02 và quyền C11; ca chưa xác minh chỉ dùng gap để bổ sung chứng từ. Không có interface trực tiếp với C07/C08; baseline/giả định giữ theo L1.
- **C09:** versioned `ScopedView<T>`; C03 author append-only Z4a. `VerificationQuestion` ở Z4b của C04, `FinancialStateRelease` ở Z3 của C02 và audit ở Z9 của C11. Field-level guards, trace refs và revision theo C09 §5/C11 §5.
- **C10:** Dựng binding, quản episode ledger/route/ack và commit theo C10 §5/§7. `EvidenceProposed` chỉ hậu commit; chuyển hint cho C04 không thêm event §10.
- **C11:** authorize theo scope/purpose; safe projection trước prompt/sinks, kiểm output và audit; không thay C02 xét chứng cứ hoặc C04 ghi lời khai.
- **C12:** cung cấp `PolicySnapshot` và `AllowedCapabilities` có version, gồm typed tool descriptors; bindings/limits [OPEN]. C03 không tự thêm tool, chọn policy khác hoặc bỏ guard C11.
- **C13:** consume câu hỏi hiện hành do C04 chuẩn bị và nhãn review qua scoped workflow, không hiển thị trace/prompt thô hay truth trực tiếp từ C03. Mapping nhãn [OPEN].

**Điểm cần đồng bộ:** C02 §6.2 biểu diễn C03 → C09 như luồng logic; C09 draft đặt C10 làm committer. C03 theo đường commit logic của C09, không đổi producer hay thẩm quyền. C04 draft dùng `VerificationQuestion` cho view riêng, không đồng nhất với `HumanQuestion` của C03. Đồng bộ mapping `fallback_manual_review` (lượt C03) và `fallback_deterministic` (cơ chế chuẩn bị câu hỏi từ task gốc ở C04); C13 chỉ hiển thị projection được phép.

### Thay đổi theo integration review

- M01 — Dùng binding C10 và version C02, bỏ shape riêng.
- M02 — Phân biệt hint với câu hỏi C04 đã phát.
- OI-03 — Giữ exact refs xuyên hint/proposal, C02 kiểm effective evidence.
- OI-04 — Chỉ emit proposal đã commit.
- OI-11 — Đọc đúng scope và sink bounds.
- OI-12 — Dùng ledger/fence và không reset budget khi retry.
- B01 — Dẫn gate C11, không đếm verification làm lượt ký.

Lần 2:

- M01 — Gắn binding chuẩn vào proposal.
- N05 — Định nghĩa `ClaimRef` cho supporting/conflicting claims.
- G03 — Tiêu thụ feedback/eligibility C02 và không hỏi lặp khi no-change.
- G10 — Dùng scoped field/sink allowlist C11.
- G11 — Dẫn caps, timeout và fallback về C10.

Lần 3:

- M01 — Dùng binding do C10 dựng từ exact task C02; escalation không thay binding.
- M02 — Giữ `HumanQuestion` là hint Z4a, tham chiếu `VerificationQuestion` Z4b của C04.
- V3-02 — Không gọi AI từ recheck câu hỏi hiện hữu.
- G03 — Trỏ eligibility và resume/retire về C02/C04.

**Lần 4 (freeze 12/12/2026):** không đổi hợp đồng; chỉ chốt version/status.

### Sửa đổi 13/12/2026 — vai trò người dùng và C14

- Vai trò: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định (overview v1.2 §2). Không đổi hợp đồng khác của file này.
- Thêm giao tiếp với C14 (§2): đọc V10, ghi `knowledge_used[]`, `knowledge_hypotheses[]` trong `InvestigationResult`. C14 thiếu → chạy như cũ.

### Sửa đổi 15/12/2026 · vNext

[Investigation · INV-01 đến INV-03](#investigation-vnext) · Bổ sung ý nghĩa kết quả C03, câu hỏi C04, căn cứ C02 và lượt dùng C14 cho C05, C07 và C13. Không đổi chủ sở hữu kết luận tài chính.

**Policy Agent · vNext 15/12/2026.** §4 và §10 bổ sung đường hỏi C12 qua C10/C11, tách căn cứ chính sách khỏi bằng chứng của từng giao dịch.

**Kiến trúc agent · vNext 15/12/2026.** §0 nối hợp đồng dùng chung với nhiệm vụ và kết quả điều tra của C03. Giữ tên hợp đồng nghiệp vụ hiện có.

### Sửa đổi 17/12/2026 · Phản chứng trong báo cáo điều tra

C03 đọc đúng bản phát hành C02 của hồ sơ. Công cụ `read_trace` bổ sung các dòng `trace:review:*` cho khoản hoàn, chênh lệch cấp lô, phân bổ sai đơn, dòng phạt và dấu hiệu hãng đã chuyển COD. Công cụ chỉ đưa tối đa 10 dòng rà soát, mỗi dòng tối đa 30 tham chiếu nguồn. Báo cáo giữ các tham chiếu đầy đủ trong phạm vi hồ sơ.

- `trace.counterevidence[]` ghi mệnh đề cần kiểm ở `against`, nguồn ở `source_refs`, giới hạn kết luận ở `effect`. Phần này do mã dựng từ dữ liệu đã phát hành, có cả khi AI tắt, quá hạn hoặc bị C11 chặn. Ví dụ phiếu hoàn chờ kết quả vẫn còn số dư 931.000 đ nhưng mức lập yêu cầu mới là 0 đ. C05 nhận diễn giải, còn giới hạn chi vẫn do C02 và C11 kiểm.
- `trace.checked_conflicts[]` ghi riêng các nhận định trái chiều AI đã dẫn đúng nguồn, trường và mệnh đề. Trạng thái thu tiền của khách không chứng minh hãng đã chuyển COD. Vận đơn ghi nhận chuyển tiền là căn cứ đối chiếu thêm với sao kê. Chênh ở một bước chưa đủ để bác nguyên nhân. Tri thức và vụ tương tự chỉ giúp nêu giả thuyết. C03 không sửa số, thay kết luận C02 hoặc tự cấp quyền chi.
- `trace.question_gaps[]` lưu `ref`, `field`, `holder`, `what`, `missing` và `impact`. Hiện có hai câu hỏi bổ sung theo chứng từ, về ngày chuyển COD đã quá hạn và kết quả cuối của từng yêu cầu hoàn đang chờ. Một ô trống trên đơn còn trong hạn không phát sinh câu hỏi. C04 vẫn dùng khóa tác vụ của C02 cho yêu cầu chung cấp lô, giữ riêng các mã hoàn và loại gợi ý khác phiên bản. Chưa có cơ chế áp dụng câu trả lời cho nhiều hồ sơ hay tự gửi sự kiện tính lại cho C02 ở bước này.
- Với nhiều số tiền cùng đúng nhưng có vai trò khác nhau, C03 giữ nhận định đã kiểm và dùng lời giải thích theo C02. Dấu `trace.narrative.decision = engine_review_facts` cho biết phần này dùng quy tắc ngay cả khi `source = ai`. Kiểm lại bằng [các ca phản chứng](../../tests/backend/investigation/test_counterevidence.py).

### Sửa đổi 19/12/2026 · Nguồn theo cửa hàng và đối soát

[S08](../../src/backend/policy_agent/service.py) cấp phép kiểm tra giả thuyết. C03 so giờ bàn giao với giờ hẹn bàn giao, lưu căn cứ theo phiên và giữ trạng thái thiếu dữ liệu nếu chỉ biết giờ giao khách.

### Sửa đổi 20/12/2026 · Đọc trước chứng từ cho hồ sơ một đơn

Với Terra, C03 có thể kèm kết quả `read_trace` và `read_records` đã che dữ liệu nhạy cảm ngay lượt đầu. Hai lần đọc vẫn được ghi nhật ký và tính trong giới hạn sáu lượt công cụ. Nếu gói vượt hạn mức hoặc thiếu quyền, C03 bỏ cả gói. C11 tiếp tục kiểm chứng cứ và chặn kết luận không đạt. [Hai lượt đo độc lập](../quality/investigation-latency.md) ghi nhận 49 và 40 phản hồi từ nhà cung cấp cho cả chuỗi C03 và C05 trên cùng sáu hồ sơ.

## 13. Sources & review limitations

- **[DESIGN]** [CLAUDE.md](../../CLAUDE.md), [System Overview](../finora-system-overview.md) §5–6, §9–12, §14–18; [C02](c02-financial-intelligence.md) §4/S05, §5, §6.2, §7–10. Đối chiếu drafts [C01](c01-data-integration.md), [C04](c04-human-verification.md), [C05](c05-recovery-agent.md), [C06](c06-resolution-lifecycle.md), [C09](c09-shared-state.md), [C11](c11-trust-governance.md), [C12](c12-policy-capability-catalog.md) và [C13](c13-merchant-experience.md); overview/C02 ưu tiên nếu chưa đồng bộ.
- **[BTC]** [Topic 2 Case](../competition/H4B%20S1_Round%202_Topic%202_Case.md) §5.1–5.2 (binding policy và tự chọn phương pháp), §6.2 (Evaluate), §6.4 (governance), §7 (demo), Part C (Meaningful AI/reliability), Appendix A (cutoff/payout do C02 consume).
- **[DATA]** Gói `H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/`: `README.md`, `FOR_TEAMS.md`, `docs/data-dictionary.md` (payment, settlement, bank, ticket), `docs/reconciliation-rules.md` (§Nối khóa, §Ticket), `reference/*.csv` (contract, SLA, taxonomy, tài khoản), `samples/worked_examples.md`, `practice_set/README.md`. Dataset chỉ đọc; chấm độ đúng chỉ trên trường có oracle.
- **Giới hạn review:** L2 không là kết quả triển khai, benchmark hay chứng minh production readiness. Chưa chốt model/prompt/hạ tầng, chưa chạy eval; budget, ví dụ và acceptance gates là đề xuất. C03 không có UI riêng; trải nghiệm hỏi/duyệt do các component tương ứng sở hữu.
