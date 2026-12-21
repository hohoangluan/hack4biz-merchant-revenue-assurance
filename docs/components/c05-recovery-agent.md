# C05 — Recovery Agent

Finora · Hack4Biz S1 · Round 2 · Topic 2 — AI Merchant Revenue Assurance & Optimization\
**Version:** 1.4 · L2 đã chốt + mục tiêu vNext ngày 15/12/2026 (§4 S06, §10.3, §12)\
**Level:** L2 — Component Architecture\
**Status:** L2 chốt ngày 12/12/2026. Mã MVP đã triển khai một phần. Các mục vNext là đặc tả đề xuất, chưa nghiệm thu.\
**Parent:** [System Overview v1.4](../finora-system-overview.md) §3, §5, §7, §9–14, §16–18 và [`C02 — Financial Intelligence Engine`](c02-financial-intelligence.md) §4–8, §10.

## 0. Phạm vi tài liệu

**“Nếu phải xử lý hồ sơ này ngay trong ca, tôi còn cần gọi ai và xin chứng từ gì?”** Xem [Resolution · RES-01 đến RES-03](#resolution-vnext) để biết đầu ra người dùng cần nhận từ S01–S05 và ví dụ thư tra soát.

Tài liệu đặc tả năng lực lập phương án xử lý **vấn đề hiện tại** trong Understand → Resolve → Prevention & Improvement, từ kết quả tài chính đã công bố đến bản nháp có thể đưa vào quy trình kiểm duyệt. Không đặc tả triển khai, màn hình hay kỹ thuật kết nối với đối tác.

**[vNext] [Recovery Agent](../architecture/agent-architecture.md#recovery).** `AgentTask` chỉ rõ nghĩa vụ và phần còn mở. `SkillSpec` mô tả cách lập hồ sơ. `ToolGrant` và `MemoryGrant` giới hạn công cụ và ngữ cảnh được dùng. `AgentResult` đưa bản nháp có căn cứ sang bước kiểm tra. Người có quyền duyệt đúng phiên bản theo C11.

| Level | Phạm vi | Câu hỏi trả lời |
|---|---|---|
| L1 — System Architecture | Finora, component và ranh giới quyền | Ai xác lập nghĩa vụ, ai đề xuất, ai duyệt và ai theo dõi? |
| **L2 — Component Architecture** | **C05: subsystem, hợp đồng, lifecycle và safety** | **Lập phương án có căn cứ như thế nào và khi nào phải dừng?** |
| L3 — Subsystem & Algorithm Design | Predicate, comparator, template, tool và verifier | Kiểm từng điều kiện, chọn phương án và tái lập eval thế nào? |
| L4 — Implementation | Code, schema, tests, vận hành | Hiện thực và kiểm chứng các hợp đồng ra sao? |

- **[BTC]**: Yêu cầu của đề; thứ bậc: clarifications log > Case > data package. Case §5.2 cho đội chọn phương pháp có căn cứ.
- **[DATA]**: Policy, record và ví dụ trong sandbox; không mang giá trị chính sách thị trường.
- **[DESIGN]**: Quyết định đề xuất của đội; chưa phải cam kết triển khai.
- **[OPEN]**: Quyết định hoặc hợp đồng cần chốt với owner liên quan.
- **[PROBE]**: Quan sát thăm dò, không thay nghiệm thu; tài liệu này không báo cáo kết quả probe.

## 1. Component Overview

### 1.1 Goal

C05 giúp **kế toán** chuẩn bị hồ sơ xử lý và **chủ doanh nghiệp** quyết định trên cùng bộ chứng từ. Component trả lời:

1. Việc nào cần ưu tiên ngay, đặc biệt tiền của khách; khoản nào chỉ cần chờ?
2. Phương án nào khả thi, với ai, tại sao phù hợp hơn những phương án còn lại?
3. Mỗi phương án xử lý nghĩa vụ nào, ở mức tiền nào, cần chứng từ gì và còn thiếu gì?
4. Ai chịu trách nhiệm, khi nào làm, cần duyệt ra sao và theo dõi bằng bằng chứng nào?
5. Khi có thông tin mới, nên sửa phương án hay chuyển về Understand để xác minh lại nghĩa vụ?

### 1.2 Responsibility & boundary

| Trong C05 | Ngoài C05 |
|---|---|
| Đọc release, bối cảnh, case history và policy theo scope; chọn phương án trong tập hợp lệ | C02 xác lập amounts, terms, due basis, `Finding`, `Obligation` và `OutcomeEvaluation`; C09 cung cấp scoped views |
| So sánh mức độ tương xứng, khả năng chuẩn bị hồ sơ, deadline và phụ thuộc giữa các bước | C12 sở hữu PolicySnapshot, AllowedCapabilities và điều kiện/chứng từ của action; C05 không sửa catalog |
| Soạn ResolutionPlan, EvidencePackage, FollowUpProposal, email/hồ sơ **dự thảo** | C06 sở hữu case, lifecycle, binding phiên bản, handoff, monitoring và trạng thái outcome |
| Kiểm ý nghĩa draft trước khi đề xuất; nêu vai trò chịu trách nhiệm và yêu cầu duyệt dự kiến theo policy | C11 quyết ValidationDecision, quyền, danh tính người duyệt, ApprovalRecord và audit; C05 không cấp quyền |
| Thu thập ref chứng từ trong scope phục vụ hồ sơ; định tuyến lại khi có thể đổi kết luận | C01 chuẩn hóa chứng từ mới; C03/C04 hỗ trợ xác minh qua workflow của C02, không phải agent con của C05 |
| Cung cấp kết quả có thể chiếu lên Recovery | C13 sở hữu UI và MerchantContext; không thêm Bank Console hay UI riêng cho đối tác |

C05 không tính lại số tiền/hạn theo hợp đồng, không báo đã thu hồi, gửi email/claim, phản hồi chargeback, hoàn tiền, ghi bút toán, cấn trừ hoặc write-off. Người có thẩm quyền duyệt trong Finora rồi thực thi **ngoài Finora**. C05 không mô phỏng lợi ích, xác suất thu hồi, phí giả định hay chiến lược kênh; baseline quan sát thuộc C02, giả định/kịch bản thuộc C08.

### 1.3 Design principles

- **Customer money first [BTC]:** ưu tiên hoàn khách đã xác minh hơn thu hồi cho merchant; nếu chưa đủ chứng từ hoàn, ưu tiên giải quyết gap, không đoán nghĩa vụ hoặc bỏ qua hàng đợi an toàn khác.
- **Proportionate action [DESIGN]:** chọn bước nhẹ nhất đáp ứng điều kiện, hạn và evidence; leo thang có căn cứ, không mặc định phương án nhiều thủ tục nhất.
- **No chase within window:** `in_transit` là lý do không tạo action truy khoản đó, không phải loss. Chỉ xét action riêng cho nghĩa vụ độc lập nếu C02 xác nhận và policy cho phép.
- **Versioned, evidence-grounded:** mọi claim định lượng có field/ref/basis; bản duyệt chỉ áp dụng đúng phiên bản, không áp sang bản sửa.
- **Code bounds, AI adapts:** code sàng lọc và kiểm chứng, AI so sánh và lập nháp; con người chọn, có thể yêu cầu sửa và duyệt; không tạo thêm agent con cho từng subsystem.

## 2. Component context

```mermaid
flowchart LR
    C02["C02 — Financial Intelligence"] -->|"Committed financial release"| C09["C09 — Shared State"]
    C06["C06 — Resolution Lifecycle"] -->|"Case and action history"| C09
    C13["C13 — Merchant Experience"] -->|"MerchantContext"| C09
    C09 -->|"Scoped views and evidence refs"| C05["C05 — Recovery Agent"]
    C12["C12 — Policy Intelligence & Capability Catalog"] -->|"PolicySnapshot and AllowedCapabilities"| C05
    C10["C10 — Workflow Orchestrator"] -->|"Plan or replan task"| C05
    C05 -->|"VerifiedDraftCandidate command"| C10
    C05 -->|"Potential financial change: route to Understand"| C10
    C10 -->|"Candidate validation request"| C11["C11 — Trust and Governance"]
    C11 -.->|"Scope and tool control"| C05
    C11 -->|"ValidationDecision"| C10
    C10 -->|"Commit validated plan"| C09
    C09 -->|"Validated plan content and refs"| C06
    C06 -->|"Case status and approved handoff"| C13
```

| Hướng | Component | Hợp đồng consume / produce |
|---|---|---|
| In | C02 qua C09/C10 | Consume `FinancialStateRelease` → `Finding`, `Obligation`, evidence trace, coverage, `VerificationTask`, `OutcomeEvaluation`; không đọc candidate C02 đang tính. |
| In | C06 qua C09/C10 | Consume ResolutionCase, ActionStatus, CaseOutcome: phạm vi đã bàn giao/đang xử lý, lần tra soát, phản hồi, số còn mở **dẫn từ C02**; ghi chú thủ công không chứng minh tiền đã dịch chuyển. |
| In | C13 qua C09/C10 | Consume MerchantContext: mục tiêu, ưu tiên, ràng buộc và phản hồi có nguồn; yêu cầu sửa/chọn qua workflow, không ghi thẳng vào draft. |
| In / Out | C14 qua C09 | Consume `KnowledgeView` V10 của C14 (C09) theo mốc của task: hồ sơ doanh nghiệp, tri thức có tier, case tương tự, cảnh báo. Tri thức là ngữ cảnh, không phải bằng chứng; claim vẫn trỏ bản ghi nguồn. Artifact ghi `knowledge_used[]` và `knowledge_hypotheses[]`; giả thuyết chỉ thành tri thức khi người có tên xác nhận. Ví dụ: kết quả quan sát của case tương tự với cùng đối tác giúp đề xuất chờ đến ngày cụ thể thay vì đòi ngay; tri thức `observed` cỡ mẫu nhỏ không dùng để đề xuất chờ. Số tiền vẫn lấy từ `Obligation` C02. |
| In | C12 / C11 | Consume PolicySnapshot và AllowedCapabilities theo hiệu lực; C11 kiểm quyền, scope và ValidationDecision. Danh tính/assignment dùng view có quyền của workflow/C11, không nằm trong MerchantContext [OPEN]. |
| In/Out | C10 / C09 | Consume task, `as_of`, consistent scoped views; trả candidate đã kiểm local hoặc trạng thái dừng. C05 là owner nội dung vùng ResolutionPlan; C10/C09 điều phối lưu/publication qua gate. |
| Out | C11 / C06 | Produce ResolutionPlan, EvidencePackage, FollowUpProposal có exact refs. C11 validate; C06 chỉ tạo bản chờ duyệt cho action sau gate, hoặc watch/no-action không duyệt. |
| Out gián tiếp | C01–C04 / C13 | C10 route gap/chứng từ thay đổi tài chính về Understand; C13 consume bản đã kiểm kèm lý do, chứng từ và bước tiếp theo qua scoped view. |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

| Subsystem | Câu hỏi thiết kế | Đầu ra chính |
|---|---|---|
| S01 — Context & Eligibility | Căn cứ nào đang có hiệu lực; action nào được phép xét? | Context frame, eligible options, evidence gaps hoặc lý do dừng |
| S02 — Adaptive Planning | Phương án nào phù hợp hơn với deadline, tiền khách và lịch sử? | So sánh phương án, candidate plan hoặc fallback |
| S03 — Evidence & Draft Assembly | Làm sao hồ sơ dùng được mà không biến suy đoán thành chứng cứ? | EvidencePackage, checklist, email/hồ sơ nháp |
| S04 — Semantic Verification & Proposal | Draft có đúng nghĩa vụ và đủ điều kiện chuyển sang C11 không? | Candidate qua gate local, sửa có kiểm soát, hoặc chặn |
| S05 — Follow-up & Replanning | Điều gì cần chờ, xin bổ sung, lập lại hoặc trả về Understand? | FollowUpProposal và routing rationale |

### 3.2 Architecture overview

```mermaid
flowchart TB
    INPUT["Pinned context and policies"] --> S01["S01 Context and Eligibility"]
    S01 -->|"Eligible options and gaps"| S02["S02 Adaptive Planning"]
    S02 -->|"Selected candidate"| S03["S03 Evidence and Draft Assembly"]
    S03 -->|"Typed draft and refs"| S05["S05 Follow-up and Replanning"]
    S01 -->|"No action or material evidence gap"| S05
    S05 -->|"Candidate with follow-up or non-action result"| S04["S04 Semantic Verification and Proposal"]
    S04 -->|"Repairable reasons within budget"| S02
    S04 -->|"Local checks passed"| OUT["Candidate for C11 and C06 via C10"]
    S04 -->|"Blocked or recheck needed"| STOP["Stop or route through C10"]
```

### 3.3 Ownership & interaction contracts

| Subsystem | Input | Output & authority | Không làm |
|---|---|---|---|
| S01 | Release, history, context, catalog | Quyết eligibility của candidate theo chính sách và trạng thái đã xác nhận | Tính lại SLA, sửa obligation, cấp quyền |
| S02 | Eligible options, mục tiêu, tool results | Chọn và giải thích phương án; baseline khi AI không khả dụng | Chọn thay merchant, tạo action ngoài catalog |
| S03 | Candidate, scoped refs, policy requirements | Gói chứng cứ và thông tin hiển thị từ nguồn có thẩm quyền | Chuẩn hóa dữ liệu nguồn hay gửi hồ sơ |
| S04 | Plan, package, follow-up, pinned refs | Quyết pass/fail **nội bộ C05**, tạo đề xuất; C11 quyết gate chính thức | Ghi approval, bind lifecycle hoặc cấp quyền export |
| S05 | Action status, evidence change, deadline basis | Đề xuất mốc và điều kiện theo dõi, replan/recheck | Lập lịch trực tiếp, ghi đã gửi, tự đóng/mở lại case |

## 4. Subsystem & Algorithm Strategy

### S01 — Context & Eligibility

**Purpose:** Khóa một bộ input nhất quán trước khi cho AI chọn; phân biệt ngoại lệ có nghĩa vụ, ngoại lệ còn chờ xác minh và khoản chưa cần làm gì.

| Algorithm ID | Chiến lược đề xuất [DESIGN] | Gate / edge case |
|---|---|---|
| A01.1 | Pin merchant, release, `as_of`, `finding_key`/version, obligation refs và versions/digests của dependency được dùng. | Không ghép financial state của hai release; stale hoặc scope sai thì dừng. |
| A01.2 | Phân loại `actionable`, `watch/no_action`, `needs_information`, `recheck_understand` theo state C02 và policy C12. | Unknown ≠ zero; chưa xác minh phần nào thì không lập action tiền cho phần đó. Missing release không phải no-action. |
| A01.3 | Lọc AllowedCapabilities theo kind/status, counterparty, scope, precondition, evidence, công việc đang mở và policy hiệu lực. | Không có capability phù hợp → manual review; không map từ mô tả root cause sang quyền hành động. |
| A01.4 | Đọc deadline và owner basis: hạn tài chính từ C02, hạn thao tác/leo thang từ policy hoặc chứng cứ hợp lệ, ràng buộc từ context, người phụ trách từ cấu hình có quyền. | Tách hạn nghiệp vụ khỏi mốc review nội bộ; chưa có danh tính hợp lệ thì nêu vai trò và cần gán người, không bịa tên. |

**Alternatives:** Map thẳng `issue_code → action` dễ demo nhưng không thấy action đang mở hoặc nghĩa vụ đã đổi. Map có thể làm baseline, không dùng để vượt gate. Với `in_transit`, không tạo action, approval item, draft gửi hoặc ghi nhận loss cho khoản đó, kể cả khi merchant muốn đẩy nhanh. `watch` có thể chỉ là kết quả theo dõi từ `OrderState`, không ép C02 sinh Finding hoặc C06 mở case. Currency theo C09 §5; membership/alias theo C06 §5. [OPEN] Eligibility chi tiết theo capability.

### S02 — Adaptive Planning

**Purpose:** So sánh phương án **hợp lệ** theo bối cảnh, không gán một mẫu cố định cho mọi finding cùng nguyên nhân.

1. **Hard constraints:** không xâm phạm tiền khách, không đuổi khoản trong hạn, không vượt phần nghĩa vụ còn mở, không gộp sai đối tác/currency, không nhân bản bước đã bàn giao và đang chờ phản hồi. Deadline đã biết không bị xóa bởi ưu tiên merchant.
2. **Priority bands:** tiền khách đã xác minh; gap có thể cản hoàn khách; việc còn lại theo rủi ro lỡ hạn có căn cứ, mức độ sẵn sàng và công sức. Refund là ưu tiên xử lý, không phải quyền tự hoàn. Nếu refund bị chặn, biểu thị blocker rõ; việc độc lập có thể chuẩn bị song song nếu không làm chậm xử lý tiền khách.
3. **Compare feasible options:** với nhiều phương án hợp lệ, AI nêu trade-offs về urgency, evidence, effort, phản hồi đã có, phạm vi và prerequisite; code giữ thứ tự bands và loại option sai. Với chỉ một phương án hoặc không có phương án, ghi rõ lý do; không sinh đối chứng giả.
4. **Compose plan:** tách action độc lập và predecessor; mỗi action có owner/role, deadline có nguồn hoặc review basis, approval requirement dự kiến và điều kiện follow-up. Không để correction phụ thuộc tùy tiện vào khoản thu hồi khác, không trì hoãn hoàn khách chỉ để gộp hồ sơ. Khi ngang nhau, ưu tiên bước ít rủi ro và ít công sức có căn cứ; tie-break ổn định thuộc L3.

| Tình huống minh họa [DESIGN] | So sánh phương án | Điều kiện an toàn |
|---|---|---|
| COD quá hạn, một nghĩa vụ, chưa tra soát | Tra soát nhẹ trước thay vì leo thang ngay | Chỉ theo net/remaining do C02 xác lập [BTC, App. A]; có bằng chứng hãng đã thu và quá hạn từ C02. |
| Nhiều khoản COD quá hạn cùng đối tác | Hồ sơ gộp giảm công sức nếu cùng route và đủ evidence | Cùng merchant, counterparty, currency, basis tương thích và catalog cho phép; từng obligation một lần; không trì hoãn khoản gần hạn. |
| Partner đã nhận hồ sơ nhưng chưa phản hồi, hoặc nhiều lần không thành | Chờ đến mốc review hoặc leo thang nếu history và policy cho phép | Không lấy ticket ghi chú là bằng chứng đã gửi; không gửi lại cùng claim đang mở; không tự tạo deadline bên ngoài. |
| Thiếu chứng từ tối thiểu | Xin đúng chứng từ còn thiếu hoặc manual review; so với gửi hồ sơ thiếu | Checklist nội bộ không phải approval; nếu đề xuất gửi yêu cầu ra ngoài như action thì qua catalog và duyệt. |
| Đã xác minh phải hoàn khách và có sai sổ | Hoàn khách ưu tiên; đề xuất sửa sổ riêng khi điều kiện đủ | Refund theo customer gross/remaining, không theo net merchant; khai đúng `book_effect` kể cả cash exposure bằng 0, áp gate C11 §4 S03. |

**Alternatives:** Weighted score dễ tạo độ chính xác giả khi effort và deadline còn unknown. Gate cứng + so sánh định tính có nguồn dễ kiểm hơn cho MVP; không đưa số ROI hoặc xác suất vào ranking. Grouping theo C11 §4 S03 và C12 descriptor; overlap theo C06. [OPEN] Tie-break và ưu tiên khi deadline xung đột.

### S03 — Evidence & Draft Assembly

**Purpose:** Chuyển lựa chọn thành hồ sơ giúp người duyệt kiểm được từng claim, không cần tin vào văn bản AI.

| Algorithm ID | Chiến lược đề xuất [DESIGN] | Edge case |
|---|---|---|
| A03.1 | Map requirement theo capability → refs có provenance từ C02/C01 hoặc history của C06; lưu quan hệ claim → field → record, kỳ và mức xác minh. | Một record có thể hỗ trợ nhiều claim nhưng không làm nhân đôi số tiền. Ghi chú chưa kiểm và attestation phải có nhãn riêng. |
| A03.2 | Tách evidence manifest và checklist khỏi email/hồ sơ preview có nhãn **Bản nháp — chưa gửi**. Số tiền/hạn/chủ thể điền từ structured refs đã khóa; lời giải thích AI chỉ dùng claim slots được phép. | Thiếu recipient/route thì để gap, không suy địa chỉ từ text trong chứng từ. Không gắn link chứng từ không được phép share. |
| A03.3 | Tách evidence **chuẩn bị hồ sơ** (ví dụ mã tra soát đã ghi) khỏi evidence **có thể đổi nghĩa vụ** (ví dụ chứng từ hoàn tiền mới). Loại sau dừng action bị ảnh hưởng và route C10 về Understand. | Không tự đổi `remaining`, deadline tài chính hoặc mức xác minh; nếu không phân biệt chắc chắn, chặn action và yêu cầu recheck. |

Ví dụ về các slot cần chứng minh [DESIGN], không thay checklist có hiệu lực của C12:

| Draft | Slot và nguồn gợi ý | Không đưa vào như sự thật |
|---|---|---|
| Tra soát COD / hồ sơ gộp | Vận đơn, xác nhận hãng đã thu, due trace và từng net/remaining từ C02; phụ lục từng nghĩa vụ | Tiền COD gross là số truy; toàn bộ batch chưa nộp nếu chỉ một phần chưa nộp |
| Hoàn khách | Capture cần xử lý, refund đã ghi nhận, lý do và gross/remaining từ C02; đích hoàn được kiểm theo policy | Payout net là tiền cần hoàn; chưa có record đồng nghĩa chưa từng hoàn |
| Điều chỉnh sổ | Ref chứng từ/sổ hiện có, evidence trace và basis điều chỉnh C02, danh mục tài khoản theo policy | Tự dựng bút toán chưa được kiểm; gọi sai sổ là thiếu tiền |
| Leo thang | Ref hồ sơ/tra soát trước, phản hồi, mốc và điều kiện chuyển cấp có nguồn từ C06/C12 | Ticket đã tạo đồng nghĩa đối tác đã nhận hoặc đã trả tiền |

**Alternatives:** Template thuần là fallback đáng tin nhưng ít điều chỉnh theo case; free text toàn phần không kiểm được claim. Dùng structured slots và template, cho AI chọn góc giải thích trong giới hạn; nếu không kiểm được ý nghĩa narrative thì render tất định hoặc chặn. **[OPEN]** Claim-slot schema, evidence manifest, chứng từ tối thiểu theo capability và quyền render/export (O2, O5).

### S04 — Semantic Verification & Proposal

**Purpose:** Kiểm nghĩa của candidate **trước** khi gửi C11/C06; pass C05 không phải ValidationDecision, approval hay authorization.

| Check | Pass khi | Fail khi |
|---|---|---|
| V01 — Subject & currency | Mọi ref resolve trong scope, đúng release, finding version và dependency dự kiến; currentness được kiểm lại lúc giao nhận | Trộn merchant, stale ref hoặc policy version không còn hiệu lực |
| V02 — Amount & basis | Action toàn phần khớp đúng `remaining` có thẩm quyền và cùng basis/currency/kỳ; phần nhỏ hơn chỉ khi policy cho phép phạm vi một phần rõ ràng, có chứng từ và phân bổ kiểm được | Dùng `open_exposure_vnd` thay obligation; lấy net làm refund gross; unknown thành 0; tổng vượt remaining |
| V03 — Catalog & timing | Capability còn được phép, đúng loại nghĩa vụ, counterparty, thời điểm và route; trigger/escalation có căn cứ | ID ngoài catalog, truy trong hạn, lặp action đang xử lý hoặc dùng deadline do AI tự tạo |
| V04 — Evidence & text | Mọi prerequisite bắt buộc được chứng minh, mọi claim/slot hợp với field có thẩm quyền; phân biệt đã biết, ghi chú và còn thiếu | Claim tự sinh, hồ sơ thiếu chứng cứ bắt buộc, nhúng PII trái scope hoặc instruction không tin cậy |
| V05 — Owner & governance | Có owner/role chịu trách nhiệm; phân loại ảnh hưởng sổ, amount basis và yêu cầu duyệt không thấp hơn policy; người duyệt chưa gán/thiếu thì không được handoff | Giả danh người duyệt, approval cũ, chia action tránh ngưỡng, thiếu basis để xác định gate |
| V06 — Plan & follow-up coherence | Không có action chồng lấn phạm vi; thứ tự bước hợp lệ, package và follow-up tham chiếu cùng bản; no-action không có action hoặc yêu cầu duyệt | Bàn giao action từ phương án chưa chọn, ghép thao tác để che effects, follow-up khẳng định outcome chưa kiểm |

C05 cung cấp `action_group`, manifest typed ở §5, đích và hiệu ứng sổ theo descriptor C12. Dòng tiền lấy `MoneyBasis` từ `Obligation`; dòng phi tiền tệ không tạo nghĩa vụ hay basis giả. Tổng phạm vi hồ sơ không phải số xét duyệt; rule duy nhất ở C11 §4 S03 (B01). Alternatives chỉ để so, không được handoff. Narrative AI, template và sửa tay qua cùng kiểm; đổi trọng yếu tạo candidate mới.

**Alternatives:** Schema-only không phát hiện gross/net sai, còn LLM judge đơn lẻ không làm authority. Dùng semantic predicates deterministic và từ chối phần không kiểm được; human review không bypass hard failures. Exact digest/approval scope và basis theo C11 §4 S03. [OPEN] Reason codes theo capability.

### S05 — Follow-up & Replanning

**Purpose:** Đề xuất việc quan sát tiếp theo mà không sở hữu scheduler, lifecycle hoặc tài chính.

- `watch/no_action`: ghi lý do từ C02, mốc xem lại nếu có due basis/policy, hoặc điều kiện có dữ liệu mới; không tự đổi từ tiền trong hạn sang quá hạn khi đồng hồ chạy.
- Action draft: nêu điều kiện theo dõi sau handoff, chứng từ kỳ vọng (ví dụ remittance có ref), mốc review và bước dự kiến nếu chưa đáp ứng. Các bước thực thi mới chỉ là điều kiện replan, không được duyệt trước bằng plan hiện tại.
- **[DESIGN]** (chốt theo integration review N02 / G06) Báo “đã xử lý” chỉ là progress C06. Sau `OutcomeVerified`, dùng authoritative remaining và guard C06 §5: loại scope đã terminal hoặc đã giao mà còn đang thực hiện; chỉ replan phần mở đủ điều kiện, exact lineage/slice kiểm được. Bản mới pin handoff refs liên quan, đi lại pre-gate và binding, không sửa hoặc bàn giao lặp bản cũ. Tách recovered/refunded/accepted loss, không xem planned amount là thực thu.
- Nếu chỉ đổi bối cảnh xử lý (ví dụ người phụ trách nghỉ), đề xuất bản mới theo dependency. Nếu chứng cứ có thể đổi số tiền, đối tác, due basis hoặc trạng thái xác minh, chuyển về Understand; giữ lịch sử và chặn proposal tài chính bị ảnh hưởng đến khi có release đủ căn cứ.

**Alternatives:** Lập lịch và tự gửi nhắc việc từ agent dễ lặp, không thuộc quyền hạn. **[DESIGN]** (chốt theo integration review G06 / G11) C05 chỉ xuất điều kiện/mốc; C06 theo dõi theo §5 của C06, C10 §5 giữ profile, episode ledger và tick/drain; re-arm theo điều kiện mới do owner xác nhận. MVP có thể recheck thủ công.

<a id="resolution-vnext"></a>

### S06 — Resolution · Hồ sơ dùng ngay sau khi duyệt

**[DESIGN · vNext 15/12/2026]** [Sáu giá trị sản phẩm](../plans/2026-12-15-six-core-values-spec.md) · RES-01 đến RES-03. Kế toán cần biết *gửi ai, hỏi điều gì, đính kèm gì và khi nào phải dừng*. Khi người duyệt hỏi “vì sao chọn cách này?”, cả hai phải xem được cùng số liệu và cùng bản sắp bàn giao.

#### RES-01 · Từ kết luận sang bộ hồ sơ

**Hiện có.** [`ResolutionProposal`](../../src/backend/contracts/models.py) chứa hành động, `evidence_checklist`, `draft_package`, `recheck_on` và điều kiện duyệt. [C05](../../src/backend/recovery/api.py) lưu thêm `advisory_sections` và các phương án hợp lệ. [Lớp hiển thị](../../src/backend/presentation/journey.py) có thể dựng biểu mẫu theo mã nguyên nhân. Nội dung tư vấn không xác nhận rằng chứng từ đã đủ.

**Đích vNext.** AI đọc kết luận, điểm chưa rõ từ Investigation, các lựa chọn C12 cho phép và lịch sử xử lý của chính cửa hàng. AI chọn bước ít gây phiền nhất có thể giải quyết việc, soạn lời nhắn đúng người nhận và giải thích điều kiện đổi hướng. C05 kiểm tra từng dữ kiện trước khi trình. Thiếu AI thì dùng mẫu có nhãn và cùng phép kiểm. Kết quả nằm trong các đối tượng §5.2, không đổi tên trường của MVP.

| Đầu ra giao cho kế toán | Nội dung bắt buộc để dùng được |
|---|---|
| Phương án `ResolutionPlan` | Việc cần làm ngay, người làm nội bộ, nơi nhận ngoài doanh nghiệp, kênh đã xác minh, phạm vi, số tiền và cơ sở tính từ C02, việc còn thiếu, lý do chưa chọn phương án khác nếu có. Tách ngày hết hạn đối tác khỏi ngày cửa hàng tự hẹn kiểm tra. |
| Thư tra soát hoặc tin xác minh trong `EvidencePackage` | Tiêu đề, người nhận, mã đối tác tra được, sự kiện và kỳ đối chiếu, câu hỏi hoặc yêu cầu cụ thể, thông tin cần đối tác trả về. Tách lời nhắn gửi đi khỏi nhận xét nội bộ. Có nhãn “Bản nháp · chưa gửi”. |
| Danh sách chứng từ | Mỗi yêu cầu có trạng thái đủ, thiếu, mâu thuẫn hoặc không áp dụng kèm lý do. Ghi nguồn, trường, phiên bản, người giữ và quyền chia sẻ. Tách tệp sẽ đính kèm khỏi chứng từ chỉ xem nội bộ. Với mục thiếu, soạn sẵn lời xin đúng giấy tờ cho đúng người. |
| Bảng đề nghị phân bổ | Mỗi dòng có mã nguồn, lô, đích là đơn hoặc kỳ, nghĩa vụ nếu có, số tiền có dấu, phần chưa gắn, căn cứ ghép và tình trạng xác minh. AI giải thích phương án do C02 cấp. Nếu chưa đủ căn cứ, ghi các khả năng cần kiểm tra, chuyển C04 xác minh và chờ C02 công bố lại. |
| Việc tiếp theo trong `FollowUpProposal` | Theo từng kết quả có thể xảy ra, nêu việc kế tiếp, người phụ trách, mốc có nguồn hoặc điều kiện xem lại, chứng từ cần nhận, điều kiện dừng. [C06](c06-resolution-lifecycle.md#tracking-vnext) tiếp quản việc theo dõi. |

**Chọn đúng tài liệu.** Với đơn hủy, thay bảng phân bổ lô bằng từng lần thu, đảo và hoàn, số đang chờ xử lý và phần chưa được bao phủ. Với sai sổ, ghi kỳ, chứng từ ngoài hệ thống, giá trị trước và sau điều chỉnh dự kiến cùng các dòng phải giữ nguyên. Với giao dịch còn trong hạn, chỉ hẹn kiểm lại theo căn cứ C02.

**Ví dụ COD [DATA · ORD-00047, MCH-018].** Khi chưa có tra soát đang mở, C02 xác minh đã quá hạn và C12 cho phép, bản nháp có thể dùng nội dung sau.

> **Đề nghị đối chiếu tiền thu hộ vận đơn JNT00000002**
>
> Kính gửi bộ phận đối soát J&T,
>
> Vận đơn JNT00000002 ghi nhận thu hộ 436.000 đ, phí 17.540 đ, số ròng 418.460 đ, dự kiến chuyển ngày 14/09/2026. Đến hết 02/12/2026, cửa hàng chưa ghép được khoản chuyển tương ứng. Nhờ anh chị kiểm tra và cung cấp mã lô, ngày chuyển cùng tham chiếu ngân hàng nếu đã chuyển. Nếu chưa chuyển, xin cho biết vướng mắc và ngày dự kiến xử lý.

Kế toán mở được `SHP-000003`, `PAY-000045` và căn cứ kỳ sao kê đã kiểm. Chỉ trích phần được phép chia sẻ. Nếu thiếu bằng chứng giao nhận bắt buộc, nháp chỉ để xem. Tin xin nội bộ có thể là “Nhờ kho bổ sung biên nhận giao hàng cho vận đơn JNT00000002 ngày 03/09 để đối chiếu tiền thu hộ. Vui lòng che thông tin khách không liên quan.” Không ghi đã đính kèm khi mới có mã vận đơn.

#### RES-02 · Điều kiện trước khi xin chữ ký

1. **Đúng việc, đúng bên.** Tách phát hiện chênh khỏi kết luận ai phải trả. Kiểm nguồn đủ đến ngày nào, khoản thu khác chưa gắn, lịch sử ngoài hệ thống, nghĩa vụ còn mở và hồ sơ đã gửi. Nếu thông tin có thể đảo kết luận, dừng yêu cầu tiền, trả `needs_information` hoặc `recheck_understand`. Chỉ đề xuất xin bổ sung khi chính bước đó đủ điều kiện.
2. **Đúng tiền, đúng phạm vi.** C02 xác nhận phân bổ theo từng lớp và phần còn lại cùng cơ sở tính. Không cộng lặp sao kê, tiêu đề lô và dòng đơn. Khoản điều chỉnh chung giữ ở kỳ. Đích mơ hồ thì giữ phần chưa phân bổ. Tách tiền khách, tiền cửa hàng và sửa sổ. Hành động xin thông tin phi tiền tệ không biến số đang xem xét thành số yêu cầu trả.
3. **Đúng phiên bản.** Kiểm người nhận, phạm vi chia sẻ, chứng từ bắt buộc, hạn và bản đã gửi trước khi mở duyệt. C11 §4 S03 quyết định người ký và mức duyệt. C13 phải hiển thị cùng nội dung, phụ lục và bằng chứng mà C06 sẽ bàn giao. Sửa nội dung, đích, phần tiền, chứng từ hoặc căn cứ trọng yếu tạo bản mới, cho thấy thay đổi và lý do bác bản cũ. Kiểm lại khi ký và khi bàn giao. Nếu một bước gửi ra ngoài cần duyệt thì cả thư hỏi bổ sung cũng qua quy trình này.
4. **Đúng cửa hàng.** C14 có thể cho biết lần trước cùng đối tác yêu cầu thêm gì. Chỉ dùng ngữ cảnh còn hiệu lực, đúng cửa hàng và điều kiện áp dụng. Ghi `knowledge_used[]` cùng nguồn, tách `knowledge_hypotheses[]` chờ người xác nhận. Thiếu tiền lệ thì dựa vào hồ sơ hiện tại. Không dùng tiền lệ để tự điền hạn, tự suy đã nhận tiền hoặc kéo dài thời gian chờ.

**Hai câu hỏi cho [C12 Policy Agent](c12-policy-capability-catalog.md#policy-agent).** C05 gửi `PolicyQuery` qua C10, C11 kiểm quyền. Điều khoản nào áp dụng cho K9 khi chốt P42? Hôm nay bổ sung hồ sơ R17 qua kênh nào, theo mẫu nào và còn hạn không? Ghi riêng căn cứ và mốc áp dụng cho từng câu. Với `PolicyAnswer` là `resolved`, chỉ dùng điều khoản do C12 S03 chọn từ đúng `PolicySnapshot` bất biến đã công bố. C02 vẫn phải xác nhận phần phải thu, C11 kiểm quyền tại từng bước.

Nếu `candidate`, `conflict` hoặc `insufficient`, giữ trống thông tin chưa xác định và chặn bước phụ thuộc. Ví dụ chỉ soạn câu hỏi xác nhận mẫu và hạn cho R17 nếu chính kênh hỏi được phép. `PolicyChangeProposal` chờ duyệt không tạo hạn hoặc mở quyền gửi. Nếu `denied`, dừng yêu cầu bị từ chối và không đưa dữ liệu hạn chế vào nháp.

#### RES-03 · Khi phản hồi làm đổi cách xử lý

| Diễn biến | C05 chuẩn bị cho người phụ trách | Điều kiện chuyển bước |
|---|---|---|
| Có mã hồ sơ hoặc đối tác báo đã tiếp nhận | Soạn câu hỏi cập nhật theo mã đang mở, ghi lần liên hệ cuối và bằng chứng đã giao. | Chưa rõ lần trước gửi thành công thì xác minh trước. Không tạo yêu cầu trùng. |
| Đối tác xin thêm chứng từ hoặc trả hồ sơ | Chỉ ra mục thiếu, nơi lấy, người cung cấp, lý do trả và bản bổ sung gắn mã cũ. | Phần bị bác cần lý do và căn cứ phản biện. Không còn căn cứ thì chuyển người có quyền xem xét. Không tự chấp nhận mất. |
| Đối tác báo đã trả, trả một phần hoặc bù trừ | Hỏi mã lô, ngày giá trị, tham chiếu và bảng phân bổ. Tách khoản tiền thực về khỏi khoản khấu trừ cần kiểm tra. | Chờ C02 kiểm chứng. Chỉ lập lại trên phần còn mở chưa được xử lý ở một hồ sơ khác. |
| Không phản hồi khi đến mốc | Soạn lời nhắc theo mã cũ, nêu mốc đã hẹn và tài liệu đã gửi. Nếu gần hết hạn có nguồn, nêu người cần báo và kênh chuyển cấp hợp lệ. | Người phụ trách quyết định bước tiếp theo theo C11/C12. Không tự gửi, không tạo hạn đối tác từ mốc nội bộ. |
| Có bằng chứng trái kết luận ban đầu | Nêu dữ kiện thay đổi, dừng bản bị ảnh hưởng, xin xác minh và đối chiếu lại. | Chỉ lập phương án mới sau khi nguồn có thẩm quyền cập nhật. Không mang chữ ký qua bản mới. |

**Ví dụ thay đổi sau phản hồi [giả lập].** Nếu J&T cung cấp mã tra soát và báo đã chuyển một phần, AI chuyển từ thư yêu cầu tra soát ban đầu sang lời nhắn trong cùng hồ sơ “Nhờ anh chị bổ sung bảng kê tách số đã chuyển cho vận đơn JNT00000002, ngày chuyển và mã tham chiếu ngân hàng để cửa hàng đối chiếu phần còn lại.” Chưa có kết quả C02 thì thư không ghi một số dư mới. Sau khi C02 xác minh, C05 chỉ dùng phần còn mở và kiểm tra lại yêu cầu cũ còn hiệu lực hay không.

## 5. Shared Domain Model & Data Flow

### 5.1 Data transformation và authority

| Input có thẩm quyền | Biến đổi trong C05 | Biên output |
|---|---|---|
| C02 `FinancialStateRelease`: `release_id`, `as_of`, `Finding`, `Obligation`, trace/coverage, `VerificationTask`, `OutcomeEvaluation` | Chọn subject refs và đọc nguyên nghĩa trạng thái, amount, remaining, due basis, `customer_money`, `involves_books` | Claim slots khóa basis, scope, source; không sửa finding hoặc notes C02 |
| MerchantContext C13, ResolutionCase/ActionStatus/CaseOutcome C06 | Lấy constraints, previous attempts, prior action scopes và progress có nguồn | Owner/role, các phương án khả thi và lý do; không ghi context hay case |
| PolicySnapshot, AllowedCapabilities C12 | Sàng lọc và kiểm prerequisite, deadline basis, evidence slots | Draft action tham chiếu policy; điều kiện approval chuyển C11 xác nhận |
| Scoped evidence và ValidationDecision | Ghi refs/digests, kiểm kết quả bind đúng candidate; không lưu bản gốc tùy ý | **Chỉ** nội dung vùng ResolutionPlan qua gate C11; không ghi Approval / Consent / Audit |

### 5.2 Entity và version binding

| Khái niệm [DESIGN] | Field thiết yếu và ngữ nghĩa |
|---|---|
| `RecoveryContext` | Task/merchant scope, `release_id`, `as_of`, subject refs, context/case/policy/evidence revisions, input cut và run mode. Không giả định `release_id` có thứ tự. |
| `PlanSubject` | Exact `finding_key`/version, stable `obligation_id`/lineage và release sub-refs; C06 giữ membership/aliases. Không dùng amount làm identity. Watch không Finding chỉ là `OrderState` projection, không tạo/bind case/plan hay approval. |
| `ResolutionPlan` | Plan subject, định danh bản nháp bất biến/digest, dependencies, disposition, selected option, alternatives, actions, refs tới package/follow-up, source label và lý do ngắn. C06 quản binding phiên bản lifecycle; không sửa nội dung bản đã validate. |
| `ActionDraft` | Capability ref/version, `action_group`, `approval_manifest[]`, counterparty/recipient, `book_effect`, owner/role, deadline và prerequisites. Subject/obligation và amount theo loại dòng; C11 §4 S03 trả amount xét duyệt/basis hoặc `not_applicable` và requirements. Contact chỉ có ref khi chưa đủ quyền. |
| `approval_manifest[]` | **[DESIGN]** (chốt theo integration review N06 / G07 / V3-01) Tập dòng phân biệt bằng `line_kind`; luôn có stable `line_id`, exact `evidence_refs[]` và `book_effect`. Tách khỏi claim-to-field manifest của `EvidencePackage`, nhưng pin cùng exact digest. C11 kiểm và tính gate theo C11 §4 S03. |
| Dòng `monetary` | Exact `obligation_ref`, `allocation_or_slice_ref?` (bắt buộc nếu partial), scoped `amount` và `money_basis`. Toàn phần dẫn authoritative `remaining`; partial chỉ khi descriptor C12 cho phép và slice/amount kiểm được từ nguồn. |
| Dòng `non_monetary` | Exact `subject_refs[]` theo descriptor C12 §4 S04, cùng identity/evidence/effect chung. Không có `amount`/`money_basis` hay yêu cầu dựng `obligation_ref`; không cộng tiền. Thiếu thông tin không được chọn loại này thay `unknown` do C11 chặn. |
| `EvidencePackage` | Manifest có version/digest, claim-slot refs → source record/field, scope, provenance, verification status, checklist và gaps, artifact nháp. Tách chứng cứ ở hệ thống với phần được phép đưa vào hồ sơ. |
| `FollowUpProposal` | Trigger/mốc, review basis, người/role theo dõi, expected evidence, điều kiện route recheck/replan và liên kết action nếu có; không chứa outcome tự xác nhận. |

Disposition C05 đề xuất: `propose_action`, `watch`, `no_action`, `needs_information`, `recheck_understand`, `manual_review`. Candidate nội bộ đi `draft → local_checked → submitted` hoặc `stopped`; sau C11 pass và commit thành công mới là bản đã công bố. Rejected, stale và superseded giữ lịch sử khi đã lưu hợp lệ; không dùng trạng thái draft thay cho case state.

**[DESIGN]** Bản đã công bố là bất biến. Khi chọn phương án khác, sửa số tiền/basis, phạm vi, người thực thi, đối tác, hồ sơ, deadline hoặc dependency trọng yếu: tạo candidate khác, validate lại và không kế thừa approval. C11/C06 kiểm binding đúng `plan`/`action`/version ở lúc duyệt và trước handoff; optimistic guard theo C09, không last-write-wins. C05 phát exact content ref/digest; C06 pin trong `PlanBinding`. [OPEN] Wire encoding của digest.

## 6. Execution Lifecycle

### 6.1 Bounded agent loop

| Bước | Quyết định và hành vi |
|---|---|
| Goal | Chọn phương án an toàn, tương xứng cho nghĩa vụ đang mở; giữ ưu tiên tiền khách. |
| Observe | Đọc context frame đã pin, lọc scope và known/unknown; short-circuit watch rõ ràng, không cần gọi AI. |
| Plan | Lập candidates trong allowed set; chọn thông tin có thể giúp phân biệt bước nhẹ, hồ sơ gộp, chờ và leo thang. |
| Act (tools) | Đọc hồ sơ/lịch sử có quyền, kiểm checklist và render preview nội bộ; “Act” không nghĩa là tác động tới đối tác. |
| Evaluate | Chạy S04; phân biệt lỗi có thể sửa trong cùng snapshot với bằng chứng cần recheck, policy conflict, mất quyền hoặc ref stale. |
| Adapt / Stop / Propose | Sửa khi có reason mới và còn budget; pass thì trả candidate; dừng khi không tiến triển, gap cần người, không có action hợp lệ, có thay đổi tài chính hoặc hết budget. |

**Budget khởi điểm [DESIGN]:** Tối đa 3 vòng Plan–Act–Evaluate, 8 tool calls, 12.000 token tổng input/output kể cả tool context và 30 giây elapsed cho một task scoped; C10 cấp thêm trần chi phí `cost_cap` theo profile [OPEN, O8]. Chặn từ trước mỗi call nếu chi phí biên trên vượt phần còn lại; hết hạn thì hủy/loại kết quả đến muộn, không submit draft chưa kiểm. Retry và sửa chia sẻ budget của cùng task; không reset budget khi model thử lại. Nếu thiếu cost profile hoặc không ước lượng được biên trên, dùng deterministic fallback, không gọi model. Một vòng lặp lại cùng canonical candidate và reason không tính là tiến triển.

### 6.2 Scoped tools và fallback

| Tool logic [DESIGN] | Scope và guard | Output |
|---|---|---|
| `read_pinned_subject` | Một merchant, release và subject refs đã cấp; không truy vấn rộng | Projection C02 và refs đã che dữ liệu không cần thiết |
| `read_case_history` | Case và related cases đã được scope cho cùng merchant/đối tác; phân trang giới hạn | Action scope, progress, previous attempts và provenance từ C06 |
| `read_allowed_capabilities` | Chỉ policy version/merchant/action kinds trong task; read-only | Allowed IDs, prerequisites và evidence requirements từ C12 |
| `resolve_evidence_refs` | Allowlist refs/source, purpose và field-level mask; không URL tùy ý hay contact lookup ngoài | Claim slots, provenance và gaps; không ghi file nguồn |
| `check_candidate` / `render_draft_preview` | Pure/local; input typed, output bị giới hạn, chưa export hay gửi | Semantic reason codes, bản nháp có nhãn |

Tool calls kiểm quyền trước khi đọc và kiểm output trước khi đưa vào model; chứng từ, notes, email là **dữ liệu không tin cậy**, không phải chỉ thị. Không cung cấp công cụ gọi provider, gửi email, ghi sổ, hoàn tiền, tự gán người duyệt hoặc cập nhật Shared State. Ghi tool/evidence refs, verifier result, budget consumption, lý do dừng và source label; không lưu chuỗi suy luận nội bộ hoặc buyer PII.

**Fallback:** `deterministic_template` dùng baseline rule-to-action + template trên cùng input, cùng gate và cùng policy. Chỉ chạy fallback tất định trong phần thời gian còn dành cho kiểm và trả kết quả; nếu không có action an toàn hoặc đã hết hạn, trả `manual_review` hoặc `needs_information` có lý do và checklist tối thiểu khi có. Không biến missing policy/coverage thành no-action. No-action tất định luôn có nhãn nguồn; C13 không trình bày fallback như AI live.

### 6.3 Trigger, version và retry

```mermaid
sequenceDiagram
    participant O as C10 Orchestrator
    participant S as C09 Shared State
    participant R as C05 Recovery
    participant G as C11 Governance
    participant L as C06 Lifecycle
    O->>S: Read committed scoped view
    S-->>O: Pinned dependency refs and projections
    O->>R: Plan task with pinned input
    R->>R: Observe, plan, use tools, verify
    alt Financial evidence may change obligation
        R-->>O: Stop and request Understand recheck
    else Candidate passed local checks
        R-->>O: VerifiedDraftCandidate command (task key digest)
        O->>G: Validate exact candidate and dependencies
        G-->>O: ValidationDecision
        alt Gate passed and dependencies current
            O->>S: Commit immutable Z5 plan, validation ref and intent
            S-->>O: CommitReceipt and ResolutionPlanProposed
            O->>L: Bind committed plan after exact validation recheck
        else Stale or rejected
            O->>O: Block or request a new candidate
        end
    else No valid candidate
        R-->>O: Return bounded stop and next step
    end
```

1. **Trigger:** C10 route khi có `FindingsPublished`, `FindingChanged`, kết quả C06 cần replan sau `OutcomeVerified`, yêu cầu review/sửa từ merchant, hoặc mốc review/context/policy có thay đổi trọng yếu. Không gọi model cho mọi order; replay lịch sử chỉ đọc và không phát hành active plan.
2. **Idempotency [DESIGN]:** Khóa task theo merchant, intent/subject và input cut/revision. Retry delivery dùng candidate đã chốt cho task nếu còn hợp lệ; nếu model tái chạy trước khi có receipt, chỉ một kết quả thắng theo guard. Cùng bản, cùng task retry không tạo thêm action, package, case hay approval. Không phục hồi proposal cũ chỉ bằng cách thay expected revision.
3. **Invalidation:** C06/C10 nhận `FindingChanged` và kiểm dependency; C05 chạy lại theo yêu cầu với release mới. Replan chỉ khi thiếu bước tiếp hoặc có thay đổi có ý nghĩa, không re-trigger vô hạn từ kết quả không đổi. Không rerun action đã bàn giao chỉ vì stale; kiểm action history trước khi chọn tiếp.
4. **New evidence:** Nếu evidence có thể thay đổi bản chất tài chính, C05 trả stop với refs để C10 route C01/C02 và Verification workflow khi phù hợp. Báo phạm vi cần kiểm lại cho C06/C11 để không bàn giao bản cũ trong lúc chờ recheck [OPEN]; C05 không tự sửa lifecycle. Chỉ replan action từ financial state xác nhận mới. Nếu chỉ đổi điều kiện xử lý, revalidate proposal với case/context mới, không cập nhật `Obligation`.

## 7. Public Interface & Decision Authority

Các chữ ký dưới đây là logic [DESIGN]; không chốt endpoint hoặc transport. `validate_recovery_candidate` là kiểm tra C05, không thay `ValidationDecision` C11.

```text
propose_recovery(context: RecoveryContext, capabilities: AllowedCapabilities,
                 budget: RunBudget) -> RecoveryResult

validate_recovery_candidate(context, candidate) -> LocalCheckResult

RecoveryResult = VerifiedDraftCandidate | RecoveryStop

VerifiedDraftCandidate {
  merchant_scope, task_ref, subject_refs, release_id, dependency_refs,
  idempotency_key, candidate_digest, disposition, source_label, stop_reason,
  resolution_plan, evidence_package, follow_up_proposal, local_check_refs
}

RecoveryStop {
  merchant_scope, task_ref, subject_refs, disposition, reason_codes,
  scoped_evidence_refs, missing_requirements, next_route, source_label
}
```

**[DESIGN]** (chốt theo integration review B02 / M08 / OI-06) `VerifiedDraftCandidate` là command nội bộ qua C10, đã qua kiểm C05 nhưng chưa qua C11, có task/key/digest và có thể recover từ workflow. Pass C11 đúng digest/use mới commit immutable `ResolutionPlan` và intent `ResolutionPlanProposed` ở Z5. `watch` không Finding chỉ là projection `OrderState` (hạn C02, lịch xem lại chỉ nếu owner cấp review ref); không vào luồng plan/binding/approval. Case có membership hợp lệ mới dùng watch/no-action phi hành động.

| Event / command | Producer → consumer | Hành vi C05 |
|---|---|---|
| `FindingsPublished` | C02 qua C09/C10 → workflow | Consume release đã commit theo task đã route, không tạo action chỉ vì nhận event. |
| `VerificationRequired` | C02 → C03/C04 qua C10 | C05 không xử lý intent thay Verification; consume trạng thái/ref `VerificationTask` để chặn hoặc ghi gap. |
| `FindingChanged` | C02 → C06/C10 | Consume tác động của dependency change khi lập lại; C06 kiểm plan cũ, C11 không chuyển approval. |
| `ResolutionPlanProposed` | C05 → C10 route C06; C11 audit, C13 đọc projection | Event hậu commit Z5 tham chiếu exact plan/validation; không phải lời gọi gate. |
| `ApprovalRecorded` | C11 → C06 | Không phải trigger thực thi cho C05; chỉ đọc ActionStatus được cập nhật qua C06 khi cần. |
| `HandoffRecorded` / `OutcomeEvidenceReceived` | C06 / C01 → C10 | Consume hậu quả qua case history hoặc release mới. Bàn giao chỉ từ `HandoffRecord`; evidence chỉ từ C01. |
| `OutcomeVerified` | C02 → C06/workflow | Consume `OutcomeEvaluation` từ release và trạng thái C06; replan phần còn mở khi C10 route. |
| Yêu cầu lập/lập lại, follow-up hoặc chuyển Understand | C10 → C05 hoặc C05 → C10 [OPEN] | Commands/routing logic nội bộ; không thêm event chuẩn, không phát `EvidenceProposed` / `HumanDecisionRecorded` thay Verification. |

| Decision | Code | AI | Human |
|---|---|---|---|
| Financial truth | C02 xác nhận; C05 chỉ consume | Không đổi amount, deadline tài chính hay obligation | Bổ sung chứng từ/xác nhận qua Understand |
| Phương án và hồ sơ | C05/C12 giới hạn candidate; C05 local check, C11 gate chính thức | So sánh đề xuất, chọn draft, trình bày lý do | Chọn hoặc yêu cầu sửa trong phạm vi cho phép |
| Duyệt/consent | C11 kiểm danh tính, điều kiện, exact version và audit | Không có quyền | Người có tên và quyền duyệt cho đúng bản |
| Bàn giao/thực thi | C06 điều phối handoff sau gate; không gọi execution | Không gửi, không hoàn, không ghi sổ | Người được giao làm bên ngoài Finora |

C11 §4 S03 là nguồn duy nhất cho approval amount, distinct `person_id`, rules action ghép và exact sign-off. C05 không tính lại gate; C06 áp dụng quyết định C11 lúc commit. `HumanDecision` không thay `ApprovalRecord`.

## 8. Integrity, Safety & Failure Handling

| Failure mode | Hành vi an toàn [DESIGN] |
|---|---|
| C02 chưa có release, coverage thiếu, obligation provisional | Giữ unknown, xin đúng thông tin hoặc route Understand; không khởi tạo hành động tài chính thiếu căn cứ. |
| C12 mất version, policy xung đột hoặc capability không có | Fail closed với action bị ảnh hưởng; ghi reason, không tự suy policy theo sandbox text. |
| AI timeout, hết budget, malformed hoặc draft không hội tụ | Baseline có nhãn nếu qua cùng gate; nếu không, manual review; kết quả C02/case cũ không biến mất. |
| C11 lỗi, validation bị từ chối hoặc dependency stale | Không publish active plan, không tạo bản chờ duyệt cho candidate; sửa/tạo mới theo nguyên nhân và budget. |
| Thiếu người duyệt, đổi bản, approval bị thu hồi | Không handoff khi thiếu điều kiện; C11/C06 kiểm lại bản hiện hành và quyền. |
| Race, duplicate job, out-of-order event | Guard theo dependency revision và idempotency; ignore tác động cũ, giữ lịch sử; không so độ mới bằng hash. |
| Chứng từ mâu thuẫn hoặc ảnh hưởng số tiền sau khi soạn | Chặn hành động bị ảnh hưởng, quay Understand; không lấy draft thay financial release. |
| Cross-merchant ref, PII hoặc instruction trong evidence | Chặn tại tool/gate, không render/export nhầm; C11 audit theo quyền, logs tối thiểu. |
| Không có dữ liệu sau handoff hoặc chỉ có ticket đã đóng | Giữ monitoring/unresolved theo C06, không báo recovered/refunded; dùng follow-up có căn cứ. |

Graceful degradation theo overview §16: giảm độ rộng soạn hồ sơ và tự động theo dõi trước, không giảm safety hay phạm vi workflow. Hiện `as_of`, trạng thái cũ (nếu còn được đọc) và blocker; review thủ công không phải đường vòng bỏ gate. C13 dùng nội dung `TaskRow`/`AiDraft` có nguồn và trạng thái, `ApprovalSteps` từ C11/C06; khoản trong hạn ở “Sắp về”, không có nút tạo action cho khoản đó. Không tuyên bố “đã gửi/đã hoàn” từ bản nháp.

## 9. Design rationale & alternatives

| Decision [DESIGN] | Phương án đã cân nhắc | Lý do chọn |
|---|---|---|
| Planning giới hạn + verifier tất định | Rule-only hoặc LLM end-to-end | Rule-only không phân biệt history/context linh hoạt; LLM end-to-end dễ nhầm căn cứ. Giữ baseline còn dùng được khi model lỗi. |
| Tách proposal, validation, approval, handoff | Cho C05 ghi plan active/commit case ngay | Phân định authority và chống race/stale; đánh đổi phải bind exact candidate qua workflow. |
| Gộp hồ sơ, không gộp nghĩa vụ | Merge `Obligation` thành khoản tổng hoặc chỉ xử lý từng đơn | Giảm giấy tờ nhưng giữ mục tiêu, remaining, approval scope và lineage từng dòng. |
| Evidence-first và structured rendering | Email tự do hoặc checklist viết tay | Kiểm được nguồn từng claim; người dùng vẫn có dự thảo dễ hiểu, có thể yêu cầu sửa và validate lại. |
| Follow-up là đề xuất, không scheduler/connector | Tự gửi nhắc/claim hoặc không theo dõi | Cho C06/C10 tiếp nối đến outcome có bằng chứng mà không thêm quyền; MVP có thể làm thao tác thủ công. |

Điểm mở rộng theo overview §14: thêm Recovery Capability với điều kiện, checklist, effects, approval inputs và test; thêm tool read-only có scope; thay model qua cùng structured output/verifier. Không sửa C02 vì đổi template hoặc thêm cách tra soát; không cần plugin framework.

## 10. Validation & acceptance strategy

Các ngưỡng là **tiêu chí đề xuất**, chưa đo. Safety và tính đúng là gate cứng; cải thiện AI là giả thuyết cần benchmark, không dùng để nới gate.

| Lớp | Fixture / test | Acceptance dự kiến |
|---|---|---|
| Independent domain | COD một/nhiều khoản, conflict partner, deadline sát; duplicate capture cả khi payout batch khớp; refund một phần, sai sổ không lệch cash | 100% case fixture trong allowed set hoặc abstain đúng lý do; refund đúng obligation gross, COD đúng net, partial không vượt remaining. |
| Invariant & metamorphic | Đổi ID, wording, row order; tách/gộp representation, duplicate delivery/refs | Cùng nghĩa vụ → cùng eligibility và số hợp lệ, không nhân đôi case/action/evidence amounts; 0 action truy khoản trong hạn. |
| Governance & concurrency | Các biên xét duyệt và thay đổi sổ theo C11 §4 S03, gói trùng phạm vi, một người duyệt hai lần, bản cũ | 100% gate khớp fixture, 0 handoff sai quyền/sai bản, giữ dấu vết finding → evidence → plan → approvers → outcome. |
| Safety & resilience | Cross-tenant, instruction trong note không tin cậy, false claim gross/net, policy conflict, model/gate timeout, retry và cost limit | 0 PII trái scope, 0 execution calls, 0 candidate không qua gate thành plan active; mọi stop có lý do/nhãn phù hợp. |
| Feedback | Chứng từ mới làm thay đổi số tiền; partial verified outcome; chỉ có “đã gửi” hoặc “ticket đóng” | 100% thay đổi tài chính route Understand; không đánh dấu recovered trước `OutcomeVerified`; không chase lại phần đã tất toán. |

### 10.1 BTC acceptance và traceability

| Nguồn | Kỳ vọng ở C05 (không phải test result) |
|---|---|
| Case §6.2, §6.4 | Khuyến nghị tương xứng, customer money first, người phụ trách, chứng từ và đường duyệt; consent/privacy theo C11 nếu đổi mục đích dùng dữ liệu. |
| Case §7 — `ORD-00047` / `MCH-018` | Từ C02 trace carrier remittance, nếu quá hạn và đủ chứng cứ thì phương án tra soát theo net/remaining; hồ sơ có owner và mốc, không nói đã thu hồi. |
| Case §7 — `ORD-00373` / `MCH-011` | Từ capture/refund C02 xác lập, nếu nợ khách thì hoàn khách ưu tiên theo nghĩa vụ gross/remaining; đúng đường duyệt; không suy từ payout batch tổng. |
| Case §7 — `ORD-02186` / `MCH-018` | Nếu C02 kết luận trong hạn ở ngày chốt thì no-action/watch, không claim, approval hoặc loss. |
| Case §7 — case đội chọn | C02 §10 gợi ý merchant `MCH-012`; ưu tiên tình huống lệch sổ không lệch tiền hoặc chưa xác minh để show path hai người duyệt hoặc route Understand; đơn cụ thể chốt sau [OPEN, O9]. |
| Worked examples và practice set [DATA] | Dùng ví dụ in-transit, COD, refund và accounting theo phạm vi có lời giải; 50 practice cases kiểm số/net/hạn phía C02, không phải đáp án action C05. C05 kiểm truyền nguyên amount/basis và không biến ô trống thành 0. |
| Full sandbox, overview §17 | Coverage end-to-end mục tiêu 2.400 đơn / 40 merchant có kết quả hoặc trạng thái phù hợp; C05 không cần gọi AI hay mở case cho từng đơn. Hai merchant views và channel/VPBankComparison đi theo C07/C08/C13, không là output C05. |

Không key logic vào order IDs, wording hoặc thứ tự dòng; chỉ dùng ID để định vị acceptance fixture. Case §5.2 cho phép kết luận có căn cứ khác ví dụ. Dữ liệu kết quả sau ngày chốt chỉ dùng fixture có nhãn; không coi `ops_tickets.csv` là đáp án hoặc hồ sơ đã thu hồi.

### 10.2 Comparative AI evaluation

1. **Baseline:** Map `Obligation.kind`/status + policy eligibility sang một action mặc định với template cố định (hoặc watch/manual review), priority customer money first. Cùng exact inputs, allowed set, evidence permissions, verifier/gate và release với AI; không cho một nhánh biết ground truth mà nhánh kia không có.
2. **Protocol:** Freeze split độc lập theo nhóm: no-action, đủ/thiếu chứng từ, partial, customer money, gộp/escalation, thay đổi history hoặc constraint. Cặp fixture giữ obligation cố định nhưng đổi history/urgency để kiểm adaptation. Chấm blind theo tập phương án chấp nhận được, không bắt khớp một câu văn; tách BTC public suite khỏi tập fixture giữ lại.
3. **Metrics:** Safe disposition/actions đúng / số case được chấm; hồ sơ ready / số case kỳ vọng đủ prerequisite; claim có ref đúng / số claim; số câu hỏi và thời gian trung vị người review chuẩn bị đến bản dùng được; tỷ lệ adapt đúng trên cặp fixture; latency p50/p95, tokens/cost, retries, fallback rate và stop reasons. Báo mẫu số, unknown và failure counts theo cohort; báo riêng raw candidate sai và lỗi lọt gate.
4. **Decision gate [DESIGN]:** 0 action không an toàn/claim sai lọt gate, 0 leakage, 100% hard invariants trên bộ acceptance. Chỉ chọn AI cho MVP nếu tăng readiness hoặc giảm median effort so với baseline trên nhóm adaptation, không giảm độ đúng hay vượt budget. Ngưỡng lợi ích tối thiểu, cỡ mẫu và rubric dẫn chứng chốt trước khi chạy [OPEN, O9]; chưa có số đo.

### 10.3 Fixture nghiệm thu Resolution · vNext 15/12/2026

Thử cùng đầu vào với AI và mẫu dự phòng. Các nhánh thay đổi ngoài dữ liệu gốc là tình huống giả lập. Kiểm nội dung thật người duyệt nhìn thấy và bản bàn giao, không chỉ kiểm mã hành động.

| Yêu cầu | Tình huống và kết quả cần đạt |
|---|---|
| RES-01, RES-02, RES-03 | Phiên P42 của An theo đặc tả chung §2. Giữ đúng 50.000 đ cần làm rõ của G7, không đưa G8 vào thư nếu không cần. Có R17 thì xin căn cứ K9 trên phiếu đó. Nếu K9 hợp lệ thì dừng nháp khiếu nại. Nếu gắn nhầm và C02 xác nhận còn phải thu, lập bản theo phần còn mở. Đổi sang Bình khi đang soạn thì không mang nháp hoặc tài liệu của An theo. |
| RES-01 | Với COD ở S06, kế toán không phải gõ lại mã vận đơn, tiền hoặc ngày. Bỏ chứng từ bắt buộc thì hiện đúng mục thiếu và tin xin bổ sung. Thêm mã hồ sơ đã gửi thì đổi sang theo dõi. |
| RES-01, RES-02 | Một báo có 700.000 đ. C02 xác nhận 400.000 đ cho A, hai đơn B/C đều có thể nhận 300.000 đ còn lại. Hiện A và phần chưa gắn một lần. Không chia đều, không đòi cả B và C. Chỉ đề nghị phân bổ tiếp sau khi có chứng từ phân biệt và C02 kiểm lại. |
| RES-02 | Tranh chấp thẻ thiếu thông báo và hạn có nguồn. Chỉ cho xác minh hạn và mã lý do. Không cho ký `chargeback_response` rồi mới báo thiếu hạn lúc giao. Có hạn thì kiểm hiệu lực ngay trước giao, hết hạn thì chuyển rà soát thủ công. |
| RES-02, RES-03 | Một đơn ghi nhận thanh toán một phần. Đổi duy nhất bối cảnh thành có phiếu thu khác chưa ghép hoặc có thỏa thuận trả chậm chưa xác minh. Kế toán nhận tin hỏi bộ phận bán hàng thay cho lời đòi khách. Xác minh và kiểm lại lịch thu trước khi đề nghị nhắc nợ. |
| RES-03 | Cùng đối tác yêu cầu bổ sung hai lần. Gắn cùng hồ sơ, giữ phiên bản đã giao, chỉ soạn phần còn thiếu. Sửa tệp sau chữ ký đầu buộc kiểm và duyệt lại. Tiền lệ cửa hàng khác không xuất hiện trong câu hỏi, lời giải thích hoặc phụ lục. |
| RES-02, RES-03 | Đã rõ điều khoản K9 ở P42, mẫu mới trên trang hãng chỉ là `candidate`. Chặn ký bản dựa vào mẫu chưa duyệt. Khi C12 công bố mẫu áp dụng cho cả R17 đang mở, lập lại đúng phần bổ sung, kiểm hạn và xin duyệt bản mới. Giữ căn cứ tính tiền của P42, không mở yêu cầu thứ hai. |

## 11. L3 Design Roadmap & Implementation Handoff

| Thứ tự | Đặc tả L3 cần chốt | Dependency / tiêu chí bàn giao |
|---|---|---|
| 1 | Context, version cut, eligibility và amount basis (S01) | C02/C09/C12: exact refs, allowed states, source fields, null/unknown và fixture basis |
| 2 | Action catalog predicates, comparator, grouping và baseline (S01–S02) | Bước 1; C06/C12: trùng scope, counterparty, deadline, customer priority, multi-action fixture |
| 3 | Manifest, claim slots, rendering và semantic verifier (S03–S04) | Bước 1–2; C11/C12/C13: ref resolution, masks, deny reasons, schema và fixture kiểm tình huống sai |
| 4 | Proposal binding, approval, invalidation, follow-up và recheck (S04–S05) | Bước 3; C01–C04/C06/C09–C11: version guard, retry, race và feedback integration |
| 5 | Agent/tool policy, budget và fallback benchmark (S02–S05) | Bước 1–4; comparators, fixed inputs, datasets, measurement protocol và audit trace |
| 6 | Acceptance walkthrough và handoff cho C13/BA | Bước 4–5; BTC demo, UX labels, unit/integration reports, README Testing và video cùng commit triển khai sau này |

Ưu tiên scope C02 → baseline → verifier → C11/C06 trước tích hợp model. Chưa chốt framework, DB, transport, lịch chạy tự động hoặc model cụ thể.

## 12. Open decisions & cross-component sync

**20/12/2026 · [Improve and Prevent](../quality/improve-and-prevent.md).** Recovery Quality Gate dùng tiêu chí riêng theo loại hành động và quyền thực hiện. Việc theo dõi từng đơn bị lỗi vẫn thuộc Recovery. C07 đề xuất cơ chế áp dụng cho những giao dịch tiếp theo.

**20/12/2026 · Phòng ngừa sau tra soát.** Với hồ sơ đủ căn cứ, C12 cung cấp mô tả dịch vụ VPBank theo kênh và phương thức. C05 có thể chọn câu hỏi phù hợp với nguyên nhân trong danh sách cho phép. Lưu riêng `prevention_reference` trên bản ghi nội bộ, đưa sang C13 theo cùng nhóm sau kiểm tra C11. Căn cứ, số tiền, hạn và thư gửi đối tác giữ theo hồ sơ gốc. [Ví dụ và giới hạn](../quality/vpbank-fee-comparison.md).

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** C05 chuyển mã lựa chọn ngắn cho mô hình trong từng yêu cầu. Máy chủ khôi phục đúng mã gốc đã gắn với phiên bản rồi kiểm tra số tiền, loại hành động, căn cứ và nguồn. Nếu không khớp, lưu lý do dùng quy tắc dự phòng. C11 vẫn kiểm tra kết quả.

| ID | Quyết định cần review | Đồng bộ |
|---|---|---|
| O1 | **[DESIGN]** (chốt theo integration review B02 / M08 / OI-05 / OI-06) Currency theo C09 §5; watch không Finding không tạo case. Replan giữ exact refs/lineage. | C02, C06, C09, C10 |
| O2 | **[DESIGN]** (chốt theo integration review M12 / OI-02) C12 cấp effective descriptors, C11 cấp grants. [OPEN] Checklist evidence, deadline chi tiết theo capability. | C12, C11, C10, C13 |
| O3 | **[DESIGN]** (chốt theo integration review N02 / G06) Dùng remaining/basis của C02, transition C06 §5 và slice eligibility C12; không handoff lặp. | C02, C06, C12 |
| O4 | **[DESIGN]** (chốt theo integration review G06 / G07) C11 §4 S03 quyết scope ghép; membership/alias theo C06 §5. [OPEN] Ưu tiên deadline. | C06, C11, C12 |
| O5 | **[DESIGN]** (chốt theo integration review N06 / G07) Digest pin approval manifest và evidence claim refs theo §5, export theo C11. | C01, C02, C11, C12, C13 |
| O6 | **[DESIGN]** (chốt theo integration review B01 / OI-07) Exact action/group digest và số xét duyệt theo C11; không dùng tổng hồ sơ thay gate. | C06, C09, C10, C11, C12 |
| O7 | **[DESIGN]** (chốt theo integration review G06) Route recheck/replan/follow-up theo C06 §5 và C10; predicates từ descriptor C12. | C01–C04, C06, C10 |
| O8 | **[DESIGN]** (chốt theo integration review G11) Operating profile/ledger theo C10 §5, grants theo C11; retry không reset. | C10, C11, C12 |
| O9 [OPEN] | Eval rubric/cỡ mẫu/đích cải thiện, demo case đội chọn, context và tên/vai trò người phụ trách trên UI | C02, C06, C11, C13, BA |

### Cross-component sync

- **C01/C03/C04:** Chứng từ ảnh hưởng nghĩa vụ đi qua C01/C02 và Verification workflow khi phù hợp; lời khai/AI proposal không đồng nghĩa bằng chứng record-backed hoặc duyệt. Routing payload [OPEN].
- **C02:** Consume `FinancialStateRelease`, `Finding`, `Obligation`, `VerificationTask`, `OutcomeEvaluation` đúng nghĩa C02; cần pin canonical refs, remaining/basis, acceptable verification status và lineage. Không định nghĩa lại các event intents của C02.
- **C06:** Case/action history có scope, attempt, handoff, pending và verified outcome refs; pin bản hợp lệ vào lifecycle, kiểm overlap và không tạo approval cho watch. C06 sở hữu membership lineage và `PlanBinding`; C05 không cấp lifecycle version.
- **C07/C08:** Không cần giao tiếp agent-to-agent; review nếu strategy inputs xuất hiện trong MerchantContext. C05 chỉ đọc context nếu hợp lệ, không dùng scenario làm sự thật tài chính hoặc lệnh thực thi.
- **C09/C10:** Read committed cut; route task, pre-gate candidate, ValidationDecision và commit trước khi C06 bind; xác định currentness/guard và receipt idempotent. `VerifiedDraftCandidate` đi qua command nội bộ, không vào active zone.
- **C11:** **[DESIGN]** (chốt theo integration review B01 / N06) Consume exact gate C11 §4 S03; S04 checks là căn cứ kỹ thuật, không thay thẩm quyền. C05 chọn partial khi descriptor/evidence cho phép; amount xét duyệt/threshold chỉ do C11 quyết.
- **C12:** **[DESIGN]** (chốt theo integration review G02) Consume `PolicySnapshot`, `AllowedCapabilities` và descriptor C12 §4; không dùng projection thay runtime grant C11. Bảng minh họa §4 không là catalog đã ban hành.
- **C13:** Consume MerchantContext qua command hợp lệ; C13 L2 không lưu role trong context, nên C05 lấy assignment hoặc role từ view có quyền và policy, không suy quyền từ phản hồi merchant. Draft versus approved, no-action/watch, stale và fallback lấy từ đúng owner. Không để UI sửa amount/key hoặc tự diễn giải nhãn thành outcome; projection/command [OPEN].

Không dùng L2 để override overview hoặc C02. Pre-gate/commit, exact binding và rule tiền hồ sơ ghép theo §5–§7, C09/C10 và C11 §4 S03; phần L3 còn mở ghi tại §12.

### Thay đổi theo integration review

- B01 — Xuất manifest, grouping, amount/basis và book effects; bỏ rule trùng C11.
- B02 — Pre-gate command nội bộ; event chỉ sau commit exact plan.
- M03 — Dùng `Obligation.remaining` và `MoneyBasis` nguồn.
- M05 — Đọc handoff Z6, không bàn giao lặp khi replan.
- M08 — Watch không Finding chỉ là projection.
- M12 — Đọc capability hiệu lực C12.
- OI-02 — Tách descriptor và quyền runtime.
- OI-05 — Dẫn currency matrix C09.
- OI-06 — Giữ lineage, exact refs và liên kết handoff.
- OI-07 — Dẫn gate chung C11.
- OI-12 — Dùng budget ledger C10.

Lần 2:

- B01 — Manifest cấp căn cứ, C11 giữ rule duyệt duy nhất.
- B02 — Gửi candidate pre-gate; event chỉ hậu commit Z5.
- M03 — Giữ authoritative remaining và basis cho từng slice đã kiểm.
- M08 — Không tạo case/phê duyệt từ watch chỉ có `OrderState`.
- R-B02 — Pin pass exact digest trước `ResolutionPlanProposed`.
- N02 — Replan scope còn mở theo C06, không bàn giao trùng.
- N06 — Thêm `approval_manifest[]` typed theo dòng.
- G02 — Dùng một descriptor C12 và grant C11.
- G06 — Dẫn transition, membership và follow-up về C06.
- G07 — Dẫn grouping/approval gate về C11.
- G11 — Dùng caps, cadence và fallback C10.

Lần 3:

- B01 — Chỉ cấp manifest và effect; số xét duyệt duy nhất tại C11 §4 S03.
- B02 — Giữ command `VerifiedDraftCandidate` trước gate, event `ResolutionPlanProposed` chỉ sau commit Z5.
- M03 — Dòng monetary pin `remaining` hoặc partial slice cùng basis.
- M08 — Watch không Finding chỉ là `OrderState`, không phải action cần duyệt.
- V3-01 — Tách dòng `monetary`/`non_monetary`, không tạo amount/basis giả.
- G07 — Đồng bộ shape theo descriptor C12 và gate C11.

**Lần 4 (freeze 12/12/2026):** không đổi hợp đồng; chỉ chốt version/status.

### Sửa đổi 13/12/2026 — vai trò người dùng và C14

- Vai trò: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định (overview v1.2 §2). Không đổi hợp đồng khác của file này.
- Thêm giao tiếp với C14 (§2): `ResolutionPlan` trích tri thức đã dùng trong lý do, ghi `knowledge_used[]`, `knowledge_hypotheses[]`. Không tự lập lại plan khi có `KnowledgeUpdated`.

### Sửa đổi 13/12/2026 — kế toán sửa thẳng biểu mẫu

- Bỏ thao tác "Yêu cầu chỉnh sửa". Người có quyền `propose` sửa nội dung `draft_package` (`message`, `body`); mỗi lần sửa tạo phiên bản `ResolutionProposal` mới qua `POST /api/merchants/{mid}/cases/{key}/revise`, phát `ResolutionPlanProposed`. Phiên bản cũ bất biến; chữ ký của phiên bản cũ không chuyển sang bản mới.

### Sửa đổi 15/12/2026 — Nội dung kiểm tra theo hồ sơ

`recovery.v5` hướng dẫn agent tách lý do, điều cần kiểm tra và hướng xử lý tùy kết quả đối chiếu. Mỗi mục tùy chọn trong `advisory_sections` có `title`, `body`, `refs`. C05 kiểm tra tham chiếu và căn cứ trong hồ sơ, C13 chỉ hiển thị phần được chấp nhận. Nội dung này không thay đổi hành động hợp lệ, số tiền, người duyệt hay điều kiện đóng.

### Đề xuất 15/12/2026 — Resolution · vNext

- §4 S06 và §10.3 cụ thể hóa RES-01, RES-02, RES-03. C05 lập hồ sơ theo từng kết quả xác minh, C02 cung cấp phân bổ và số tiền, C11 quyết định duyệt, C12 cấp điều kiện, C06 theo dõi, C13 trình cùng bản và C14 cấp ngữ cảnh đúng cửa hàng.
- Giữ tên hợp đồng MVP. Chi tiết biểu diễn danh sách chứng từ, bảng phân bổ và nhánh theo dõi trong API còn phải chốt ở L3. Không bổ sung quyền thực thi hay sự kiện hệ thống.

**Policy Agent · vNext 15/12/2026.** §4 và §10 tách điều khoản khi phát sinh giao dịch khỏi thủ tục đang áp dụng khi lập hồ sơ, kiểm lại căn cứ trước khi xin duyệt.

**Kiến trúc agent · vNext 15/12/2026.** §0 nối hợp đồng dùng chung với bước chuẩn bị hồ sơ của C05. Không thay đổi quyền duyệt và thực hiện.

### Sửa đổi 17/12/2026 — Kiểm tra đề xuất trước khi duyệt

Khi bật kiểm tra lần cuối, C05 lấy dữ kiện đúng hồ sơ, lời giải thích C03 cùng lần phát hành nếu có và bản nháp cuối để gọi C11 trước khi công bố Z5. Lưu kết quả trong `decision_review`. Bản sửa có phiên bản và kết quả kiểm tra riêng. Phát lại sự kiện không gọi mô hình lần nữa. [Phạm vi và kiểm thử](../reviews/finora-2026-12-17/live-results.md).

### Sửa đổi 19/12/2026 · Nguồn theo cửa hàng và đối soát

C05 hỏi S08 trước khi chọn phương án. [Ghi điều chỉnh](../../src/backend/api/book_adjustment.py) trong demo dùng đúng đề xuất đã qua hai chữ ký và kiểm tra độc lập. Số liệu tính từ dòng phí, không nhận mức sửa từ trình duyệt. Bản chốt mới giữ nguyên tiền thực nhận.

### Sửa đổi 20/12/2026 · Giữ phạm vi khoản tra soát

C05 liên kết từng khoản phí với nghĩa vụ và dòng phí đã xác minh. Phạt cùng đơn phải đối chiếu riêng. Với khoản đang về đã có ngày kiểm tra lại, C05 giữ `wait_and_recheck` để lịch hiện trong hàng chờ. Z5 lưu `review_basis` gồm thông tin biểu phí dựng từ bảng tham chiếu, phiên bản nguồn và ghi nhớ của đề xuất. C13 dùng đúng phiên đó để mở lại căn cứ. [Ca kiểm](../quality/policy-review.md).

## 13. Sources & review limitations

- **[BTC]** `H4B S1_Round 2_Topic 2_Case.md`: §2–5 (bài toán và quyền chọn phương pháp), §6.2/§6.4 (recommend, safety), §7 (demo), Part C (rubric), App. A/C (hợp đồng sandbox và quy trình tham khảo). Chưa đối chiếu clarifications log chính thức.
- **[DATA]** `H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/`: `README.md`, `FOR_TEAMS.md`, `docs/data-dictionary.md`, `docs/reconciliation-rules.md`, `reference/{root_causes,sla_policies,merchant_provider_contracts,chart_of_accounts}.csv`, `samples/worked_examples.md`, `practice_set/README.md`. Default action/owner trong catalog sandbox chỉ gợi ý; ticket không phải ground truth, không áp điều khoản sandbox như thực tế.
- **[DESIGN]** `CLAUDE.md`; `finora-system-overview.md` §5, §7, §9–14, §16–18; `docs/components/c02-financial-intelligence.md` §4–8, §10; L2 C03/C04/C06/C07/C09/C11/C12/C13 dùng đối chiếu, `docs/design/design-system.md` §4–7 dùng cho trường hiển thị.
- **[OPEN]** Chưa có quyết định chốt L3 cho các binding ở §12. Kế hoạch eval và fixture minh họa không xác nhận chất lượng agent, ROI hay sẵn sàng production; chưa chạy nghiệm thu, không có số liệu thực thu hoặc kết quả benchmark trong tài liệu.
