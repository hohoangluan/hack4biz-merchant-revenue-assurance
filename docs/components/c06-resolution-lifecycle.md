# C06 — Resolution Lifecycle

**Finora · Hack4Biz S1 · Round 2 · Topic 2**  
**Version:** 1.4 · L2 đã chốt + mục tiêu vNext ngày 15/12/2026 (§4 S06, §10, §12)\
**Level:** L2 — Component Architecture  
**Status:** L2 chốt ngày 12/12/2026. Mã MVP đã triển khai một phần. Các mục vNext là đặc tả đề xuất, chưa nghiệm thu.\
**Parent:** [System Overview v1.4](../finora-system-overview.md) (§5, §7, §9–§14, §16–§18) và [`c02-financial-intelligence.md`](c02-financial-intelligence.md) (§4 S07, §5–§7).

## 0. Phạm vi tài liệu

**“Người phụ trách cũ đã nghỉ. Tôi cần tiếp tục việc nào và việc nào tuyệt đối không được làm lại?”** Xem [Tracking · TRK-01 đến TRK-03](#tracking-vnext) để biết cách áp dụng S01–S05 khi xử lý phản hồi và chuyển người phụ trách.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora, Understand → Resolve → Prevention & Improvement | Trách nhiệm và quyền quyết định nằm ở đâu? |
| **L2 — Component Architecture** | **C06 và các subsystem** | **Quản lý case, phiên bản phương án, duyệt, bàn giao và kết quả ra sao?** |
| L3 — Subsystem & Algorithm Design | Transition guards, dependency diff, correlation, replay | Cập nhật và kiểm thử từng tình huống cụ thể thế nào? |
| L4 — Implementation | Code, schema, tests | Hiện thực bằng cấu trúc và giao diện kỹ thuật nào? |

- **[BTC]**: Ràng buộc đề bài; thứ bậc nguồn: clarifications log > Case > data package.
- **[DATA]**: Quy ước hoặc ví dụ trong sandbox, không phải luật suy luận tổng quát.
- **[DESIGN]**: Đề xuất của đội; các lựa chọn L2 không gắn nhãn riêng cũng được hiểu theo nghĩa này.
- **[OPEN]**: Quyết định hoặc hợp đồng cần đồng bộ trước freeze.
- **[PROBE]**: Quan sát chưa tái lập bằng test trong phạm vi này, không phải bằng chứng nghiệm thu.

## 1. Component Overview

### 1.1 Goal

Giúp kế toán đang phụ trách, người tiếp quản và chủ doanh nghiệp biết việc nào cần làm tiếp, ai chịu trách nhiệm, bản nào được phép mang đi xử lý và phần nào **thực sự** đã được giải quyết.

| Câu hỏi | C06 trả lời bằng |
|---|---|
| Hai cảnh báo có phải cùng một việc không? | Case và membership theo finding/obligation có lineage; không nhân đôi tác vụ khi chạy lại. |
| Đang chờ ai và duyệt cho bản nào? | Trạng thái theo plan/action version và tham chiếu quyết định C11. |
| Đã bàn giao, đã gửi hay đã thấy tiền về? | Handoff, báo cáo thực thi bên ngoài và outcome kiểm chứng là ba mốc khác nhau. |
| Chứng cứ mới thay đổi gì? | Plan bị chặn, phần đã xử lý, phần còn mở và việc cần làm tiếp. |

### 1.2 Responsibility & boundary

| C06 làm | C06 không làm |
|---|---|
| Mở, liên kết, gộp hoặc mở lại `ResolutionCase`; quản lý vòng đời bản plan đã qua validation. | Không tạo `Finding`, `Obligation`, `VerificationTask` hay quyết định thay C02 tiền còn bao nhiêu. |
| Chiếu `ActionStatus` từ plan hiện hành, quyết định C11 và bằng chứng bàn giao. | Không chọn hành động, viết claim hay sinh `ResolutionPlan`, `EvidencePackage`, `FollowUpProposal` thay C05. |
| Đặt mốc theo dõi, nhắc, yêu cầu đánh giá lại và ghi `CaseOutcome` dựa trên C02. | Không phát hành Approval/Consent/Audit thay C11; không gửi claim, hoàn tiền, phản hồi chargeback, sửa sổ hay xóa nợ. |

Kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định; hai UI theo C13 §1.4 (overview v1.2 §2); mặc định kế toán duyệt lần 1, chủ doanh nghiệp duyệt lần 2, đúng phạm vi được giao; không có Bank Console. C02 phát hành baseline quan sát; mọi giả định/kịch bản thuộc C08. C06 không dùng payout kỳ vọng hay lợi ích mô phỏng làm bằng chứng thực tế.

### 1.3 Design principles

1. **Version trước quyền thực hiện:** duyệt trỏ chính xác nội dung được duyệt; không chuyển approval sang bản mới.
2. **Trạng thái không thay thế chứng cứ:** handoff hoặc ticket đóng không phải khoản thu; thiếu dữ liệu là chưa biết.
3. **Theo dõi là kết quả hợp lệ:** không ép tạo action hay duyệt cho tiền đang trong hạn; ưu tiên tiền của khách khi trình bày việc cần làm [BTC, Case §6.2].
4. **Một nghĩa vụ, một nơi theo dõi chính:** một case có thể gộp nhiều finding, nhưng không cộng trùng tiền hay bàn giao action trùng scope.
5. **Deterministic lifecycle:** cùng đầu vào có version cho cùng quyết định; C06 không chạy agent hay truy cập công cụ thực thi bên ngoài.

## 2. Component context

```mermaid
flowchart LR
    E["C02: FinancialStateRelease và event intents"] --> W["C10: routing và retry"]
    P["C05: ResolutionPlan và EvidencePackage"] --> G["C11: validation, approval và audit"]
    P --> W
    G --> W
    H["Merchant qua C13; evidence mới qua C01"] --> W
    W --> R["C06: Resolution Lifecycle"]
    R --> W
    W --> E
    W --> P
    R --> S["C09: Resolution State có scope"]
    S --> V["C13: Recovery view"]
    S --> O["C05 và C07: case history và outcome"]
```

| Hướng | Component | Hợp đồng consume / cung cấp |
|---|---|---|
| In | C02, C09 | Consume `FinancialStateRelease` đã commit, `Finding`, `Obligation`, `OutcomeEvaluation` và scoped history/lineage. Không đọc candidate chưa phát hành. |
| In | C05, C11 | Consume `ResolutionPlan`, `EvidencePackage`, `FollowUpProposal`, `ValidationDecision`, `ApprovalRecord`; **[DESIGN]** (chốt theo integration review N01 / G06) C06 author `PlanBinding` theo §5/§7, không tạo artifact nguồn của C05/C11. |
| In | C01, C04, C12, C13 | Consume refs chứng cứ đã chuẩn hóa, attestation nếu có, policy/capability hiệu lực và merchant commands. Attestation không phải approval. [OPEN] |
| Hai chiều | C10 | Nhận event/command đã route; trả kết quả chuyển trạng thái và intent recheck/replan/follow-up để C10 điều phối. [OPEN] |
| Out | C09 → C05, C07, C11, C13 | Phát hành case, action status, handoff và outcome; C11 sở hữu audit, C13 sở hữu UI. [OPEN] Projection cho từng consumer. |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

- **Identity:** ổn định qua release; giữ quan hệ nhiều finding–một hồ sơ.
- **Plan integrity:** khóa dependency, xác định khi nào chặn bản cũ và duyệt lại.
- **Execution boundary:** chỉ bàn giao bản đủ duyệt, lưu thực thi như sự kiện bên ngoài có provenance.
- **Feedback:** theo dõi có giới hạn, gửi đúng chứng cứ cho C02 và đóng/mở lại theo kết quả đã kiểm.

### 3.2 Architecture overview

```mermaid
flowchart TD
    I["Scoped event hoặc merchant command"] --> K["S01: Case Identity and Membership"]
    K --> B["S02: Plan Version and Dependency Control"]
    B --> G["S03: Approval Gate and Handoff"]
    G --> M["S04: Monitoring and Follow-up"]
    I --> M
    I --> O["S05: Outcome Projection and Closure"]
    M --> W["C10: yêu cầu đánh giá lại qua C02"]
    O --> T["C06: chuyển trạng thái và chuẩn bị publication"]
    K --> T
    B --> T
    G --> T
    M --> T
    T --> S["C09: commit Resolution State"]
```

Đây là phân rã trách nhiệm, không phải pipeline bắt buộc: `OutcomeVerified` có thể đến trước handoff khi tiền tự về. C06 quyết nghiệp vụ, C09 kiểm publication, C10 điều phối.

### 3.3 Ownership & interaction contracts

| Subsystem | Input chính | Output & authority trong C06 | Không làm |
|---|---|---|---|
| S01 | Financial release, membership, đề nghị gộp | `ResolutionCase`, membership, alias và case revision | Không gộp nghĩa vụ hoặc thay đổi matching. |
| S02 | Plan C05, validation C11, versioned dependencies | `PlanBinding`, trạng thái plan/action, invalidation | Không ghi ResolutionPlan zone. |
| S03 | Approval C11, merchant command, current binding | Gate tại thời điểm bàn giao, `HandoffRecord` | Không nhận lời khai làm duyệt, không thực thi. |
| S04 | Handoff, policy, deadline, feedback/receipt refs | `MonitoringItem`, lý do chờ, intent recheck/remind | Không tự đặt SLA hay thực hiện follow-up bên ngoài. |
| S05 | `OutcomeVerified` và `OutcomeEvaluation` C02 | `CaseOutcome`, `resolved` / `reopened` / phần còn mở | Không tự matching, phân bổ hay xác nhận tiền. |

## 4. Subsystem & Algorithm Strategy

### S01 — Case Identity & Membership

**Vấn đề.** Release có thể lặp finding cũ; nhiều finding có thể cùng trỏ một nghĩa vụ hoặc cần hồ sơ gộp. Dedupe theo ticket, đối tác hoặc số tiền có thể gộp nhầm hai việc độc lập.

| Algorithm ID | Phương pháp và đầu ra |
|---|---|
| A01.1 | Kiểm merchant scope và active run. Mở/cập nhật case cho ngoại lệ đủ điều kiện C02; thiếu chứng cứ có thể hiện case `detected` bị chặn, liên kết `VerificationTask` nếu có. Không bắt buộc tạo case cho trạng thái bình thường. |
| A01.2 | Tìm case chính qua stable `Obligation` ID/lineage; chưa có nghĩa vụ thì dùng `finding_key` cùng phạm vi nghiệp vụ. Khóa membership theo merchant và định danh chuẩn; version, amount, wording và thứ tự dòng không nằm trong khóa. |
| A01.3 | Gộp khi scope tương thích và có lý do kiểm được, ví dụ hồ sơ chung đối tác và cùng loại xử lý. Dùng plan C05 hoặc merchant command làm đề nghị; giữ membership từng finding/obligation và alias case nguồn → case đích. |

**Edge cases.** Một finding có nhiều nghĩa vụ: giữ riêng identity từng nghĩa vụ. Nhiều finding cùng nghĩa vụ: thêm refs, không nhân impact. Khi có nghĩa vụ sau giai đoạn chỉ có finding, chuyển membership theo lineage C02. Không gộp qua merchant hoặc tự chuyển approval/handoff sang case đích; có xung đột handoff thì giữ riêng và review. Alias chỉ điều hướng/lưu lịch sử, không đếm như case hoạt động thứ hai.

**Đã cân nhắc:** một case mỗi finding dễ nhân đôi việc; một case mỗi đối tác dễ trộn hoàn tiền, tra soát và sửa sổ. **[DESIGN]** (chốt theo integration review G06) Dùng membership/alias theo §5; lineage mơ hồ giữ riêng và mở blocker, không tự tie-break.

### S02 — Plan Version & Dependency Control

**Vấn đề.** Số tiền, đối tượng, deadline hoặc chứng cứ có thể đổi giữa các lần duyệt. `release_id` đổi không có nghĩa mọi finding đã đổi.

| Algorithm ID | Phương pháp và đầu ra |
|---|---|
| A02.1 | Pin artifact/version/digest C05 đã qua C11, `finding_key`/version, obligation refs, evidence/policy refs, action scope và `release_id` truy vết. Sửa mục tiêu, số tiền, package hoặc scope đã khóa cần bản C05 mới. |
| A02.2 | Khi `FindingChanged` hoặc dependency khác lệch, tra `dependents` của C09 và đọc bản hiện hành. Chỉ đổi release ngoài read-set thì giữ bản cũ; dependency đã pin không còn hợp lệ hoặc chưa chứng minh tương thích thì chặn duyệt/handoff. |
| A02.3 | Dependency trọng yếu thay đổi: đánh dấu binding `superseded`, lưu lý do, yêu cầu C10 gọi C05 nếu còn cần xử lý. Bản mới dù cùng loại action vẫn phải duyệt lại. Thiếu evidence thì giữ chặn và chuyển về verification qua C10. |

**Edge cases.** Nếu C02 supersede nghĩa vụ, không suy ra remaining bằng chênh hai phiên bản. Event đến muộn không làm tụt state; kiểm active refs cả khi submit duyệt và handoff. Bản đã bàn giao không bị xóa: đánh dấu cần đối chiếu ngoài Finora; không bàn giao lại cùng phần nghĩa vụ khi chưa rõ đã thực hiện hay chưa.

**Đã cân nhắc:** invalidate cả release quá rộng; chỉ so nội dung action bỏ sót evidence/authorization. Dùng dependency classes C09 §5 và gate commit C11. [OPEN] Read-set tối thiểu theo capability.

### S03 — Approval Gate & Handoff

**Vấn đề.** C06 quyết khi nào bàn giao được; danh tính, quyền và hồ sơ duyệt do C11 xác nhận/phát hành.

| Algorithm ID | Phương pháp và đầu ra |
|---|---|
| A03.1 | `ApprovalRecorded` kích hoạt đọc lại `ApprovalRecord` và `ValidationDecision`, không tự chuyển `approved`. Dùng đúng bản, scope/action và kết luận C11; duyệt lặp một người không tăng số người duyệt. |
| A03.2 | Consume gate của C11 §4 S03 cho exact action/group digest, assignment và cả package; chỉ C11 xác định amount/approval steps. Gate status không phải phase case. |
| A03.3 | Nhận `RequestHandoff` qua C10, recheck right-to-use/currentness và quyết định C11 ngay khi commit. Commit Z6 `HandoffRecord`, phase và intent `HandoffRecorded` nguyên tử, chống trùng theo intent và economic action scope. Thực thi ngoài Finora. |

**Edge cases.** Từ chối hợp lệ chặn đúng bản; đổi trọng yếu supersede, không chuyển chữ ký. Hồ sơ ghép chỉ giao khi C11 trả gate đủ cho mọi action. `ReportProgress` độc lập, không tạo `HandoffRecord` hoặc quyền hồi tố.

**Đã cân nhắc:** Không giữ counter duyệt C06; dùng C11 §4 S03, recheck tại commit. Maker-checker bổ sung/TTL theo C11 §12.

### S04 — Monitoring & Follow-up

**Vấn đề.** Chờ chứng từ, chờ tiền và chờ người xử lý có lý do và mốc khác nhau; reminder không phải action tài chính.

| Algorithm ID | Phương pháp và đầu ra |
|---|---|
| A04.1 | Gắn mốc theo nghĩa vụ/action, owner có quyền, `next_review_at`, lý do và nguồn hạn. Consume mốc/điều kiện từ C02/C12/plan; không tính lại SLA hoặc payout. |
| A04.2 | Đến hạn hoặc có phản hồi: đối chiếu bản hiện hành trước khi tạo reminder nội bộ hay yêu cầu đánh giá lại. Nhắc theo người, loại và mốc; overdue/unresolved không đồng nghĩa mất tiền. |
| A04.3 | Chứng từ mới có provenance đi qua C01/C04 và C02 qua C10. C05 có thể đề xuất follow-up; action mới (ví dụ gửi claim lần nữa) qua version, validation và approval riêng trước bàn giao. |

**Edge cases.** Không có mốc hợp lệ thì báo thiếu dữ liệu; hết budget thì giữ phần mở và next step thủ công. Ticket `closed` mà chưa có chứng cứ tiền thì giữ monitoring/unresolved. Hủy reminder triển khai cho bản superseded nhưng giữ mốc đối chiếu với handoff đã xảy ra.

**Đã cân nhắc:** auto-send giảm thao tác nhưng vượt MVP; chọn refresh/manual recheck và reminder trong Recovery. **[DESIGN]** (chốt theo integration review G06 / G11) C06 giữ owner/điều kiện follow-up; cadence, timezone và retry budget theo C10 §5.

### S05 — Outcome Projection & Closure

**Vấn đề.** Thực thu, hoàn khách, chấp nhận mất và sửa sổ phải tách riêng; trạng thái case không phải kết luận tài chính.

| Algorithm ID | Phương pháp và đầu ra |
|---|---|
| A05.1 | Chỉ cập nhật kết quả kiểm chứng từ `OutcomeVerified` liên kết `OutcomeEvaluation` trong committed `FinancialStateRelease`; kiểm merchant, lineage, refs, version và run mode. Ticket/lời báo chỉ cập nhật progress. |
| A05.2 | Chiếu từng `ObligationOutcome` theo exact `OutcomeEvaluation` hiện hành và lineage C02; tách recovered/refunded/accepted loss. `accepted_loss` chỉ hiển thị khi C02 phát với `GovernedDisposition` C11; không đóng theo báo merchant hoặc dùng thay gate sửa sổ. |
| A05.3 | Với case có nghĩa vụ, chỉ `resolved` khi mọi nghĩa vụ có kết quả terminal hợp lệ và không còn phần cần xử lý. Partial/reversal theo bảng §5; partial trước handoff không tự vào `monitoring`. |

**Edge cases.** Tiền tự về trước handoff: có thể đóng theo evidence mà không tạo duyệt giả hay gán công cho claim. Obligation `superseded` không đồng nghĩa tất toán; nối successor hoặc hiện chưa xác định. Không cộng cumulative totals của nhiều evaluation; chỉ chiếu kết quả authoritative hiện hành. Không dùng `accepted_loss` của merchant để đóng phần tiền khách chưa xử lý.

**[DESIGN]** (chốt theo integration review G08) Case lệch sổ không có `Obligation` giữ loại finding C02, chỉ đóng phi tài chính nếu `FinancialStateRelease` hiện hành chứng minh finding đã được sửa/hết hiệu lực theo exact lineage và không còn membership/blocker mở. Giữ correlation từ input evidence-only/disposition-only qua exact evaluation hoặc release C02 đến projection; không tạo `ObligationOutcome`, ghi recovered/refunded hoặc coi ticket/receipt là chứng minh. Watch không tự là `resolved`. Nếu thiếu kết luận nguồn, giữ mở hoặc `unresolved`; reversal theo lineage mở lại.

<a id="tracking-vnext"></a>

### S06 — Tracking · Theo đến khi có kết quả, kể cả khi đổi người

**[DESIGN · vNext 15/12/2026]** [Sáu giá trị sản phẩm](../plans/2026-12-15-six-core-values-spec.md) · TRK-01 đến TRK-03. Chủ cần biết “đã nhận lại bao nhiêu, còn mắc ở đâu?”. Kế toán ca sau cần biết “hôm nay tôi phải gọi ai, đã hứa điều gì, làm sao tránh gửi lần hai?”. Hai câu trả lời phải xuất phát từ cùng hồ sơ.

**Hiện có.** [`CaseLifecycle`](../../src/backend/contracts/models.py) và [C06](../../src/backend/resolution/api.py) lưu phiên bản, `HandoffRecord`, `ProgressRecord` cùng kết quả đối chiếu. MVP mô phỏng bàn giao và chỉ ghi phản hồi sau khi bàn giao. [Kết ca](../../src/frontend/public/js/views/followup.js) xuất CSV theo ngày bán hoặc ghi có. Những yêu cầu dưới đây mở rộng hành vi và bằng chứng cần lưu. Tên trạng thái trong §5.2 là khái niệm L2, không tự bổ sung giá trị vào API hiện tại.

#### TRK-01 · Giao việc và đặt mốc

Mỗi `MonitoringItem` gắn đúng cửa hàng, hồ sơ, nghĩa vụ hoặc phần đang theo dõi, phiên bản phương án và lần bàn giao nếu có. Tại mọi thời điểm, kế toán phải đọc được một dòng như sau.

> **J&T · đang chờ bảng kê cho vận đơn JNT00000002.** Kế toán phụ trách đối chiếu mã lô với sao kê. Đối tác báo đã trả, chưa có chứng từ ngân hàng. Còn 418.460 đ cần xác minh theo lần chốt gần nhất. Không mở yêu cầu mới khi chưa kiểm tra mã đang theo dõi.

Đây là phản hồi giả lập. Giao diện cần hiện người cụ thể và mốc theo các quy tắc sau.

| Nội dung lưu và hiển thị | Cách xử lý khi có thay đổi |
|---|---|
| Người phụ trách có quyền, người phải phản hồi, việc tiếp theo, tài liệu đang đợi và nơi lấy | Nếu thiếu người phụ trách hoặc người cũ đã mất quyền, đưa vào danh sách cần phân công của chủ, giữ nguyên hạn. Người phụ trách không mặc nhiên có quyền duyệt. |
| Hạn tiền về từ C02, hạn phản hồi có nguồn, ngày đối tác hẹn, giờ hứa cập nhật cho khách và `next_review_at` nội bộ | Lưu từng mốc riêng kèm nguồn, múi giờ, lần cập nhật. Khi đối tác dời hẹn, giữ cả hẹn cũ và mới. Hẹn mới không kéo dài hạn tranh chấp hoặc tự lùi lời hứa với khách. Thiếu hạn thì nêu người cần xác minh và mốc kiểm nội bộ theo chính sách hoặc do người có quyền đặt. Nếu chưa có mốc, hiện việc cần đặt lịch ngay. |
| Lần liên hệ cuối, mã yêu cầu ngoài hệ thống, trạng thái được báo, người ghi, lúc xảy ra, lúc nhập, tài liệu và mốc phản hồi | Cùng sự kiện nhập lại trả kết quả cũ. Nếu không đủ căn cứ nhận diện trùng hoặc phản hồi mâu thuẫn, giữ cả hai nguồn để rà soát. Sự kiện đến muộn không tự thay thế kết luận tài chính mới hơn. |
| Việc đến mốc hoặc quá mốc | C10 kích hoạt theo §5 của C10 hoặc người dùng làm mới. C06 kiểm lại phiên bản, quyền, bằng chứng và phần còn mở. Nhắc một lần cho cùng người, việc, mốc và phiên bản. Hủy nhắc hết lý do khi phản hồi đến sớm. Quá hẹn thì báo người phụ trách hoặc tuyến dự phòng. Mốc đến trước dữ liệu mới thì yêu cầu cập nhật nguồn. |

**Hai loại bàn giao khác nhau.** `RequestHandoff` tạo bản giao phương án đã duyệt cho người thực hiện. Chuyển việc giữa hai kế toán theo TRK-03 chỉ đổi trách nhiệm theo dõi. Nếu ký thành công nhưng chưa rõ kết quả bàn giao, hiển thị “Đủ chữ ký, đang kiểm tra bàn giao”, đọc lại đúng phiên bản và biên nhận trước khi thử lại. Không ký lại hoặc tạo yêu cầu mới để xử lý lỗi kết nối.

**Yêu cầu đã mở trước khi dùng Finora.** Kế toán có thể khai báo mã tra soát cũ, ngày liên hệ, phạm vi và nơi lưu bằng chứng khi nhận việc. Lưu nguồn khai báo trong lịch sử hồ sơ, đánh dấu chờ xác minh và tạm dừng lập yêu cầu trùng. Nếu thiếu quyền xem, giao người có quyền kiểm tra. Không tạo `HandoffRecord`, chữ ký hoặc báo cáo thực thi hồi tố. Khi có chứng từ, đưa qua C01/C02 nếu liên quan đến kết quả tài chính.

**Khi điều khoản thay đổi.** Phát hiện của [C12 Policy Agent](c12-policy-capability-catalog.md#policy-agent) hoặc `PolicyChangeProposal` từ C12 S10 chưa làm đổi hạn. Sau khi C12 S06 công bố, C10 dùng `PublicationReceipt` để chọn đúng hồ sơ theo điều khoản, phạm vi và thời gian hiệu lực. C06 kiểm lại mốc bị ảnh hưởng theo nguồn có thẩm quyền, giữ mốc cũ, mốc mới và lý do. Nếu chưa xác định được hạn mới, báo người phụ trách xác minh ngay. Không đặt lại ngày hẹn của đối tác hay thời điểm đã nhận hồ sơ.

Khi căn cứ trọng yếu thay đổi, chặn bàn giao bản cũ, chuyển C05 lập lại phần cần sửa và kiểm quyền C11 khi duyệt, khi giao. Với bản đã giao, giữ biên nhận và mã đang mở, theo dõi yêu cầu bổ sung. Chỉ điều chỉnh số còn mở sau khi C02 kiểm lại.

#### TRK-02 · Phản hồi, kết quả và mở lại

C06 lưu diễn biến theo từng lần liên hệ. [C05 RES-03](c05-recovery-agent.md#resolution-vnext) soạn bước thích hợp khi cần, C11 kiểm duyệt hành động mới. C01 tiếp nhận chứng từ, C02 kiểm lại. Không dùng diễn giải AI, nhãn đối tác hoặc số ghi trong ghi chú để giảm số dư.

| Sự kiện | Việc C06 giao tiếp theo | Điều chưa được kết luận |
|---|---|---|
| `submitted`, `partner_acknowledged` | Lưu mã, kênh, thời điểm và hẹn. Thiếu biên nhận thì hỏi lại theo yêu cầu cũ. | Tiếp nhận hồ sơ chưa xác nhận số tiền. |
| `partner_requested_evidence` | So tài liệu yêu cầu với bản đã giao, giao đúng người bổ sung phần thiếu. Bản bổ sung có phiên bản riêng và trỏ về yêu cầu trước. | Không mở thêm yêu cầu đòi cùng khoản. |
| `partner_declined`, `no_response` | Ghi lý do từ chối hoặc lần liên hệ không thành. Trước khi hết hạn, chuyển người có quyền cân nhắc bằng chứng mới hoặc chuyển cấp. Chưa có căn cứ thì giữ phần đang tranh chấp. | Không tự xóa công nợ hay chấp nhận mất tiền. |
| `partner_reported_paid`, kể cả báo trả một phần | Đợi tham chiếu, bảng phân bổ, kỳ sao kê đủ bao phủ và đối chiếu sổ. Nếu còn phần chưa rõ, gắn việc kiểm tra ngay trên hồ sơ cũ. | Chưa ghi nhận thực thu, chưa tự trừ số được báo. |
| C02 phát kết quả mới hoặc đính chính | Đối chiếu đúng nghĩa vụ và phiên bản đánh giá. Hiện riêng đã xác minh, còn mở, chưa đủ dữ liệu. Giữ kết quả cũ trong lịch sử, bỏ nhắc đã hết hiệu lực. | Không cộng lũy kế hai phiên bản hoặc phục hồi chữ ký cũ. |

**Điều kiện xong theo nghiệp vụ**

- **Tra soát, công nợ, tạm giữ.** Được gỡ giữ hoặc đối tác đóng phiếu thì chuyển sang kiểm tra tiền. Chỉ ghi đã về phần C02 phân bổ được. Nếu bù trừ, tách tiền thực nhận và khoản điều chỉnh có căn cứ. Khi phát sinh lệch sổ độc lập, giữ riêng việc sửa sổ. Thiếu kết quả cho một phần thì hồ sơ liên quan vẫn mở.
- **Tiền khách.** Kiểm mã giao dịch gốc, mã hoàn thành công, số đã hoàn, phần đang chờ, số còn phải hoàn và tác động sổ. Có báo cáo đã yêu cầu hoàn nhưng chưa có kết quả thì chặn lặp và giao việc xác minh. Ghi riêng kết quả hoàn, không tính vào tiền thu hồi. Lời hứa cập nhật cho khách được theo dõi đến khi có người ghi thời điểm, kênh và căn cứ đã thông báo. Tiền đã hoàn vẫn có thể còn việc báo khách.
- **Sổ và phân bổ.** Cần chứng từ điều chỉnh ngoài hệ thống và kết luận đối chiếu mới theo từng dòng, từng kỳ. Một kỳ đã sửa không đóng hộ kỳ khác. Khoản sửa phân bổ không tăng tiền thực nhận. Chấp nhận tổn thất phải có quyết định C11 và kết quả C02 theo S05.
- **Đảo giao dịch.** Khi C02 xác lập nghĩa vụ mở lại cùng nguồn gốc, chuyển `reopened`, nêu phần bị đảo, giao người kiểm tra, giữ mã hồ sơ và lịch sử đã gửi. Chặn lập lại hành động trên phần chưa rõ kết quả. Nếu chỉ có phản ánh chưa kiểm chứng, tạo việc xác minh và giữ nguyên số đã công bố.

**Báo cáo cho chủ.** Phân biệt tiền tự về (`self_arrived`), tiền về sau xử lý (`after_intervention`) và tiền thu hồi gắn được với đúng yêu cầu (`attributed_recovery`). Không đủ căn cứ quy kết thì ghi chưa xác định. Tách dữ liệu mô phỏng khỏi hiệu quả thực tế. Một khoản tiền có thể đã về dù việc sửa sổ vẫn còn.

#### TRK-03 · Bàn giao ca và tiếp quản sau khi nhân sự nghỉ

1. **Chốt việc tồn xuyên kỳ.** Từ mọi nghĩa vụ, hồ sơ và việc xem lại đang mở của cửa hàng tại thời điểm bàn giao, tách việc mới trong kỳ và việc còn từ kỳ trước. Đưa cả đơn chưa có ngày ghi có, khoản khách đang chờ, việc thiếu bằng chứng, việc chưa có người nhận và hạn sắp tới vào phần tồn. Hiện số việc ngoài bộ lọc báo cáo. Khử trùng theo thành viên hồ sơ và phần nghĩa vụ. Nếu thiếu quyền hoặc nguồn, ghi rõ phạm vi chưa kiểm được.
2. **Bàn giao đủ để tiếp tục.** Lưu trong hệ thống bản có phiên bản gồm người giao, người nhận, mốc cắt, căn cứ số dư, việc đã làm, bản đã gửi, mã ngoài hệ thống, lần hẹn gần nhất, chứng từ còn thiếu, lần từ chối và lý do, việc tiếp theo, hạn và việc cần tránh làm lại. Mỗi dòng mở được nguồn theo quyền. Không lưu thông tin đăng nhập của người cũ. CSV chỉ là bản trích có ngày và phạm vi.
3. **Xác nhận trách nhiệm.** Người nhận xem từng việc, nhận hoặc ghi vướng mắc như thiếu quyền truy cập cổng đối tác. Nếu người cũ đã nghỉ, chủ có quyền khởi tạo từ trạng thái đã lưu và ghi phần chưa rõ. Chủ theo dõi phần chưa có người nhận. Biên nhận theo người, thời điểm và phiên bản không xác nhận số dư lịch sử. Việc đổi sau mốc chốt hiển thị chênh lệch để nhận lại phần thay đổi. Chuyển giao hoàn tất khi mọi việc có người nhận hợp lệ và mốc hoặc điều kiện theo dõi.
4. **Giữ lịch sử đúng cửa hàng.** Kiểm quyền lại theo C11 ngay khi nhận việc và khi sử dụng bản đã duyệt. Nếu thay đổi người thực hiện làm mất hiệu lực bản ký, chặn giao và lập bản mới. [C14](c14-business-knowledge.md#business-memory) chỉ rút kinh nghiệm từ trạng thái đã lưu trong phạm vi được phép. Ghi chú riêng của hồ sơ không tự trở thành quy ước chung. Người mới thấy nguồn, ai xác nhận, khi nào còn áp dụng và cả tiền lệ chưa thành công.

## 5. Shared Domain Model & Data Flow

### 5.1 Model và lineage

Các model dưới đây là khái niệm, không phải schema lưu trữ. C06 chỉ ghi Resolution State (C09 Z6). `PlanBinding` trong Z6 giữ refs và trạng thái sử dụng; nội dung `ResolutionPlan` ở Z5 thuộc C05. `ApprovalRecord` ở Z9 thuộc C11, `OutcomeEvaluation` nằm trong release C02.

| Model C06 | Ngữ nghĩa và dữ liệu thiết yếu |
|---|---|
| `ResolutionCase` | `case_id`, merchant scope, revision, trạng thái, membership refs, active binding nếu có, owner/next step, lý do chuyển trạng thái, history refs. |
| `CaseMembership` | `finding_key`/version, stable `obligation_id` và exact release ref/lineage, fallback finding scope, canonical case anchor và alias. Uniqueness theo merchant + stable member; merge/split ghi alias/supersession và preserve handoff refs đã có, không relink tự động khi lineage mơ hồ. |
| `PlanBinding` | C06 Z6: exact version/ref, case và expected active revision, immutable plan ref/version, package refs, dependency read-set, exact validation ref/digest, scoped action refs và status; giữ cả bản superseded. |
| `ActionStatus` | Action scope/version trong binding, progress, approval refs, handoff refs, blocker, trạng thái reported nếu có và khóa chống trùng nghiệp vụ. Không chứa quyết định duyệt mới. |
| `HandoffRecord` | C06 author tại Z6; exact intent/key/digest, actor và assignment, case/action/group/binding/version và package đã giao, C11 approval/gate refs, người nhận, thời điểm, kênh/hạn và external ref nếu có. Reported progress lưu ở `ActionStatus`, không phải record này. |
| `MonitoringItem` | Scope obligation/action, owner, due/review basis, `next_review_at`, reason, tiến độ, reminder history, refs chứng cứ/receipt, lý do dừng. |
| `CaseOutcome` | Evidence-backed projection theo nghĩa vụ, evaluation ref, `release_id`, loại outcome, amount/basis và remaining từ C02, coverage/unknown, correction lineage; có thể không có attribution tới handoff. |

### 5.2 State machine

Ba trục không đồng nhất: **case phase** cho việc tiếp theo; **plan/action status** theo phiên bản; **obligation/outcome status** do C02 xác lập. Sơ đồ chỉ mô tả phase của case, bảng bổ sung guards và nhánh. `superseded` là trạng thái bản plan/action, không phải kết luận case đã đóng.

```mermaid
flowchart LR
    D["detected"] --> P["proposed"]
    P --> A["awaiting approval"]
    A --> V["approved"]
    V --> H["handed off"]
    H --> M["monitoring"]
    M --> R["resolved"]
    R --> Q["reopened"]
    Q --> D
    A --> J["rejected"]
    J --> P
    D --> N["no-action / watch"]
    N --> D
    N --> R
    M --> U["unresolved"]
    U --> M
    M -->|Remaining scope, new plan pass| P
    U -->|Remaining scope, new plan pass| P
    D -->|Verified closure before handoff| R
    A -->|Verified closure before handoff| R
    V -->|Verified closure before handoff| R
```

| Từ → Đến | Trigger và guard | Tác động |
|---|---|---|
| Không có → `detected` | Finding hợp lệ, membership chưa có case theo dõi chính | Tạo case hoặc gắn case hiện có atomically; nếu thiếu chứng cứ ghi rõ blocker. |
| `detected` / `rejected` / `reopened` → `proposed` | Có plan C05 cho scope còn mở | `proposed` có thể chỉ là mốc logic khi validation và binding hoàn tất cùng lượt; draft chưa qua C11 không thành bản chờ duyệt. |
| `monitoring` / `unresolved` → `proposed` | **[DESIGN]** (chốt theo integration review N02 / G06) Còn scope mở kiểm được, exact plan mới đã pass gate và committed Z5; loại slice đã terminal hoặc đang được thực hiện theo handoff cũ | Commit binding mới với CAS; giữ records/progress/monitoring của bản đã giao riêng. Bản mới đi approval mới; khóa chống giao trùng áp qua versions. |
| `proposed` → `awaiting approval` | C11 validate, refs còn hiệu lực, có action cần duyệt | Pin bản plan/action; hiện approval path theo C11. |
| `awaiting approval` → `approved` / `rejected` | C11 `GateDecision` đủ duyệt hoặc reject đúng scope/bản, đọc từ `gate_decisions_by_action[]` khớp exact active `PlanBinding` | **[DESIGN]** (chốt theo integration review N07, V4-01) Dùng slot/reason của C11 §4 S03, pending không handoff; không tự tính số lượt. Thiếu hoặc lệch gate (binding/version/guard revision) → giữ nguyên phase. |
| `approved` → `handed off` | `RequestHandoff` có quyền, C11 gate đủ và exact `PlanBinding` hiện hành, chưa có record tương đương | Commit một `HandoffRecord` và intent `HandoffRecorded`; retry trả record cũ, không đánh dấu thực thi. |
| `handed off` → `monitoring` | Có việc theo dõi bên ngoài hoặc chờ evidence | Có thể cùng lượt với handoff; cho phép reported execution nhưng chưa kiểm chứng. |
| Phase mở, chưa handoff → phase mở sau partial | Exact `OutcomeEvaluation` C02 cho thấy còn remaining | Không vào `monitoring` vì partial. Nếu binding còn exact/materially valid thì giữ phase; nếu amount/slice đổi, supersede binding, về `detected` để replan hoặc `unresolved` nếu chưa đủ căn cứ. Partial sau handoff giữ progress lịch sử và monitoring phần đang giao. |
| `detected` / `proposed` → `no-action` / `watch` | Case đã có membership hợp lệ; không có action hoặc chưa cần hành động theo C02/C05 | Watch không Finding không đi state machine, chỉ projection `OrderState`; case watch dùng review ref nếu có. Không tạo approval giả. |
| Phase mở → `unresolved` | Blocker không thể xử lý ở lượt hiện tại, ví dụ thiếu evidence/approver hết hạn xử lý | Không waive obligation; khi blocker được gỡ quay `detected` hoặc `monitoring` tùy có handoff. |
| Phase mở → `resolved` | C02 xác nhận đủ điều kiện đóng theo S05; ca không Obligation dùng exact finding lineage và không còn phần mở | Có thể đóng trước handoff, dừng việc thừa; partial không đóng, closure phi tài chính không có recovered/refunded. |
| `resolved` → `reopened` | Kết quả C02 bị đảo hoặc có phần mở lại cùng lineage | Không phục hồi quyền của plan cũ; quay `detected` để đánh giá, hoặc `monitoring` để đối chiếu handoff cũ. Phát sinh độc lập thì case khác. |
| Bản plan chưa bàn giao → `superseded` | Dependency không còn hợp lệ, hoặc bản mới đã thay thế | Chặn action cũ; case về `detected` nếu cần replan, hoặc `unresolved` khi không đủ căn cứ. |
| Bản plan đã bàn giao → `superseded` | Dependency thay đổi sau handoff | Giữ record và tiến độ ngoài hệ thống; case tiếp tục monitoring/review, chặn bàn giao trùng. |
| Merge/split, alias hoặc follow-up → giữ phase hoặc recheck | Unique membership và lineage đủ rõ; follow-up theo descriptor C12 và tick C10 | Ghi CAS cùng membership/binding, bảo toàn handoff history; alias mơ hồ giữ case riêng/blocker, không tự chọn. Follow-up không phải action mới; nếu cần action đi lại pre-gate/approval. |
| `approved` → `awaiting approval` hoặc chặn | C11 xác nhận số duyệt hiệu lực giảm nhưng nội dung và dependencies vẫn không đổi | Không tái dùng approval hết hiệu lực; nếu nội dung hoặc dependency trọng yếu đổi thì supersede, không backdate. |

### 5.3 Data transformation

```text
FinancialStateRelease + Finding/Obligation refs → CaseMembership
Validated ResolutionPlan + exact dependencies → PlanBinding + ActionStatus
ApprovalRecord + current gate + merchant command → HandoffRecord
External progress / evidence refs → MonitoringItem → C10 → C02
OutcomeVerified + OutcomeEvaluation → CaseOutcome → case phase / recheck
```

Mỗi bước giữ merchant scope, input refs/version, actor/authority, source event/command, thời điểm ghi nhận và lý do. Lưu cả bản cũ để truy finding → evidence → plan → approvers → handoff → outcome. C11 giữ audit chính thức; C06 giữ các mốc nghiệp vụ và refs, không ghi thay audit.

## 6. Execution Lifecycle

### 6.1 Luồng chính

1. C02 tạo event intents; C09/C10 chỉ phát/routing sau commit. C06 consume release active có provenance, resolve membership rồi tạo/cập nhật case nếu đủ điều kiện. Case không action-ready giữ blocker, watch hoặc đi verification.
2. C05 đề xuất phương án từ finding/obligation/context; C11 validate. C06 pin bản hợp lệ, cho C13 hiển thị bản cần duyệt. Không coi `VerificationRequired` hay attestation là phê duyệt.
3. C11 ghi quyết định của người có tên; `ApprovalRecorded` dẫn tới đọc lại `GateDecision` C11 §4 S03 trên exact binding, kể cả nhánh phi tiền tệ (V3-01). Thiếu duyệt giữ pending; C06 không tính amount/slot. Chỉ `RequestHandoff` đúng quyền mới dẫn đến handoff.
4. Handoff cung cấp hồ sơ đã duyệt cho người thực hiện ngoài Finora. Merchant báo tiến độ/chứng từ, hoặc C01 tiếp nhận dữ liệu mới. C06 ghi mốc; C10 điều phối C02 đánh giá khi có input phù hợp.
5. C06 cập nhật `CaseOutcome` từ `OutcomeVerified`, đóng khi đủ điều kiện, giữ phần mở khi partial; C05/C07 consume lịch sử theo scope, không diễn giải dự kiến thu hồi là thực thu.

### 6.2 Vòng theo dõi tất định

**Observe → Evaluate → Adapt/Stop:** đọc authority/current refs và mốc đến hạn → quyết có đổi trạng thái/nhắc/yêu cầu recheck không → cập nhật mốc hoặc dừng lượt. Recheck chỉ khi có evidence, decision, mốc nghiệp vụ mới hoặc thao tác rõ ràng. Kết quả không đổi không tự kích hoạt thêm lượt. Dừng khi resolved/no-action, mất quyền, hết budget vận hành hoặc thiếu input không thể bổ sung tự động; giám sát phần còn mở qua thao tác thủ công. Không chạy agent loop trong C06; proposal/adaptation của AI thuộc C05.

### 6.3 Trigger, retry, idempotency và concurrency

| Cấp bảo vệ | Quy tắc |
|---|---|
| Delivery | Dedupe `event_id` hoặc logical command id cùng merchant + consumer; pin input digest. Cùng key/cùng digest trả receipt cũ; khác digest là xung đột, không ghi đè. |
| Case/membership | Unique claim cho active membership identity, reserve cùng publication của case. Hai workers tạo đồng thời chỉ một commit; worker còn lại đọc lại và gắn vào case chính. |
| Plan/action/handoff | Dedupe bản theo exact plan/action ref; handoff duy nhất theo operation scope đã duyệt. Guard chống trùng chéo case/bản dựa trên **identity ổn định** + loại action nghiệp vụ (action family) + phạm vi bên nhận. **[DESIGN]** (chốt theo integration review V4-02) Identity: dòng `monetary` dùng stable obligation + slice; dòng `non_monetary` dùng stable subject/scope/capability identity do C12 S04 cấp (kèm alias), refs do C11 trả qua binding đã kiểm; gói hỗn hợp áp guard cho từng dòng. Không hash version/amount vào identity, không chế obligation cho dòng phi tiền tệ; version mới không vượt guard nếu lần trước còn chưa rõ. |
| Reminder/evaluation | Một reminder mỗi scope, loại và mốc review; replay chỉ đọc. Evaluation lặp cùng ref không cộng tiền; event cũ không ghi đè evaluation mới authoritative. |
| Concurrent changes | C09 `PublicationUnit` với revision/CAS và ref currency checks. Chấp nhận transition và intents cùng commit; invalidation và gates không chỉ dựa vào thứ tự event. |

C10 retry có giới hạn với failure tạm thời và giữ cùng identity cho cùng nghĩa định trước. Sau timeout, kiểm receipt hoặc đọc lại commit, không cấp key mới để thực hiện lại. Nếu CAS/ref check fail, nạp read-set mới, kiểm command còn đúng bản và diễn giải lại hoặc trả conflict; không tự sửa approval/command sang phiên bản khác. `historical`/`replay` của C02 không mở/sửa live case, không nhắc và không handoff.

## 7. Public Interface & Decision Authority

### 7.1 Logical interface

```text
transition(input: LifecycleInput, context: ScopedLifecycleContext)
  -> ResolutionStateCandidate | NoChange | LifecycleRejection

LifecycleInput = CommittedEventRef | AuthorizedMerchantCommand | ReviewTick

ScopedLifecycleContext = {
  merchant_scope, as_of, current_case?, expected_case_revision?,
  active_financial_release_ref, current_dependency_refs, scoped_history,
  plan_ref?, validation_decision_refs, approval_record_refs,
  gate_decisions_by_action[],
  policy_ref, evidence_refs, access_decision, run_mode
}
// gate_decisions_by_action[] = [{ plan_binding_ref (exact active PlanBinding),
//   action_binding_ref / action_group_version (C11), gate_status: satisfied|pending|rejected|revoked,
//   slot_refs[], reason, guard_revisions }]  — C11 author; C06 không tự đếm người duyệt.

ResolutionStateCandidate = {
  resolution_case, plan_bindings[], action_statuses, handoff_records, monitoring_items,
  case_outcomes, membership_changes, expected_revisions,
  ref_currency_checks, idempotency_key, downstream_intents, provenance
}
```

`transition` không tự đọc clock hay phát side effect. C06 map candidate sang publication hợp lệ của C09; kết quả nghiệp vụ chỉ có hiệu lực khi commit thành công. `NoChange` có reason và receipt cũ nếu là retry; `LifecycleRejection` phân biệt scope/authority, stale version, missing dependency và conflict. `CaseOutcome` là projection có nguồn, không phải event C02 mới.

### 7.2 Events / commands

| Event theo overview §10 | Producer | Phản ứng C06 / qua C10 |
|---|---|---|
| `FindingsPublished` | C02; C09/C10 commit/route intents | Consume để mở/cập nhật case hợp lệ, không mở theo mọi order. |
| `VerificationRequired` | C02 | Không phải trigger duyệt. C10 route C03/C04; C06 chỉ consume trạng thái/ref `VerificationTask` khi relevant. |
| `FindingChanged` | C02 | Consume: kiểm dependencies, block/supersede, replan nếu cần. |
| `ResolutionPlanProposed` | C05, hậu commit Z5 | Kiểm exact plan ref/version, `ValidationDecision` pass cùng digest/use và dependency guards; **[DESIGN]** (chốt theo integration review N01) author `plan_bindings[]` theo §5 và commit Z6 cùng CAS con trỏ active/membership trước readback C11/C06. Không suy binding từ Z5, approval hay `VerifiedDraftCandidate`. |
| `ApprovalRecorded` | C11 | Consume: resolve refs và kiểm đủ duyệt, exact version, scope trước handoff. |
| `HandoffRecorded` | C06 | Notification hậu commit ghim `HandoffRecord`; C06 theo dõi state đã ghi, không xử lý như command hoặc progress. |
| `OutcomeEvidenceReceived` | C01 duy nhất | Pin evidence ref Z1 và checked case/action/obligation binding; C10 route C02, C06 chỉ theo dõi, không coi evidence receipt là kết quả. |
| `OutcomeVerified` | C02 | Consume evaluation đã commit; cập nhật kết quả và close/reopen. [C07](c07-prevention-improvement-agent.md#prevention-agent) dùng kết quả để tìm cách ngăn lỗi tái diễn. |

**Commands logic [DESIGN]:** C10 chuyển `RequestHandoff` và `ReportProgress` riêng theo intent merchant; C06 author record/transition, C10 không author Z6. Group/recheck/tick là trigger nội bộ, không thêm event §10. `EvidenceProposed`/`HumanDecisionRecorded` đi C02. MVP không bind `ImprovementPlan.external_steps[]`, selection hay action strategy vào Recovery case (M09).

### 7.3 Decision authority

| Quyết định | Code | AI | Human |
|---|---|---|---|
| Nghĩa vụ, số tiền, remaining, outcome tài chính | C02 xác nhận | Đề xuất evidence, không ghi truth | Nộp evidence/attestation theo quyền |
| Chọn và sửa phương án | C02 cung cấp căn cứ; C11 kiểm quyền/điều kiện và version | C05 đề xuất trong tập hợp lệ | Chọn/yêu cầu sửa hoặc không hành động |
| Duyệt | C11 kiểm quyền, điều kiện, định danh và ghi approval; C06 áp gate | Không có quyền | Người có tên duyệt đúng version của action; hai người độc lập khi thuộc ngưỡng/quy tắc sổ |
| Bàn giao và thực thi | C06 ghi handoff sau gate, không cung cấp quyền thực thi | Không tự gửi hay thực thi | Người được giao thực hiện bên ngoài, báo tiến độ/cung cấp chứng cứ |
| Đóng/mở lại case | C06 quyết phase theo outcome C02, không tự kết luận tài chính | Không tự đóng case | Có thể chọn no-action hợp lệ hoặc yêu cầu review, không đánh dấu thu hồi bằng lời báo |

## 8. Integrity, Safety & Failure Handling

| Failure mode | Hành vi C06 |
|---|---|
| Cross-merchant refs / thiếu quyền | Từ chối trước khi lộ case, package, approver hoặc evidence. Dùng AccessDecision C11 và scoped/masked views C09; yêu cầu audit theo C11. |
| Duplicate event / ambiguous commit | Trả receipt hoặc resolve từ state; không nhân case, action, handoff, reminder, outcome. Cùng key khác payload là lỗi. |
| Approval đến sau khi finding/plan đổi | Lưu lịch sử ở authority C11; không áp sang bản mới. Chặn handoff bằng current-ref checks kể cả khi `FindingChanged` chưa được xử lý. |
| Approval thiếu hoặc hai lượt cùng người | Giữ pending, nêu thiếu điều gì; không hạ guard vì merchant không có người thứ hai. |
| Policy không rõ, validation lỗi, read-set cũ | Fail closed cho action; giữ state/evidence đã công bố có thời điểm và blocker. Không bỏ qua gate bằng fallback. |
| Handoff đã có, chứng cứ mâu thuẫn | Giữ bản ghi đã bàn giao; cảnh báo cần đối chiếu, chặn bàn giao thay thế trùng scope trước khi rõ tình trạng. |
| Ticket đóng / merchant báo đã làm, không có evaluation | Hiện reported và chưa kiểm chứng; không báo recovered, refunded, resolved tài chính. `amount_claimed_vnd = 0` chỉ là chưa ghi số tiền [DATA]. |
| Coverage thiếu, kiểm chứng lỗi hoặc chưa triển khai đầy đủ | Phần chưa biết giữ `monitoring`/`unresolved`; không mặc định remaining bằng 0 hay tạm lấy số C05/C08. |
| AI/C05 timeout | Giữ finding/case, hiện manual review hoặc phương án mẫu có nhãn nếu C05 cung cấp. Mọi action vẫn qua C11. |
| Thiếu scheduler hoặc nguồn tự động | C13 cho mở lại kiểm tra thủ công; mốc review chỉ là lời nhắc, không hứa đã gửi thông báo. Gói demo dùng fixture outcome có nhãn (§10). |
| Evidence/export chứa PII | Chỉ hiển thị/xuất đúng mục đích và scope, dùng bản đã lọc/che theo C11. Không tự mở consent, chia sẻ bên thứ ba hay gắn verified revenue vào mục đích khác. |

**Projection cho C13, không phải UI mới.** Theo `design-system.md` §4–§7: mặt Recovery hiện lý do chờ, next step/owner, trạng thái chữ + icon và đường dẫn bằng chứng; `ApprovalSteps` chỉ hiện tên/thời điểm khi có quyền. Tách “Đã bàn giao hồ sơ”, “Merchant báo đã gửi”, “Chưa kiểm chứng tiền về” và “Đã xác minh”; không dùng nhãn giao dịch đã hoàn tất chỉ từ plan hoặc handoff. Case watch hiện “chưa cần làm gì” và mốc review nếu có; tránh biến khoản đang về thành cảnh báo thất thoát. Tiền trên UI lấy theo C02/projection có nguồn, không tự tính mới.

## 9. Design rationale & alternatives

| Quyết định | Lựa chọn đề xuất | Phương án không chọn ở MVP |
|---|---|---|
| State | Case phase + versioned action status + engine outcome | Một enum chung: dễ biến `approved`/ticket `closed` thành `resolved` và mất partial. |
| Grouping | Một case chính cho cùng nghĩa vụ; hỗ trợ gộp có căn cứ | Một ticket/case cho mỗi order hoặc/provider: không phản ánh nghĩa vụ tách/gộp. |
| Invalidation | Pin read-set + CAS/check tại commit, giữ lịch sử | Chỉ chờ event hoặc reset mọi plan theo `release_id`: race hoặc reapproval vô ích. |
| Approval/handoff | Gate lại đúng bản; artifact duyệt do C11 sở hữu | Dùng cached approval count hoặc auto-handoff sau approval: không giữ scope và quyền. |
| Follow-up | Monitoring thủ công/tự recheck qua C10 khi có trigger | Scheduler/connector thực thi bắt buộc: tăng phạm vi và không cần cho MVP. |
| Outcome | Project theo obligation/evaluation từ C02, tách attribution | Đóng theo ticket hoặc tự suy ra ROI: thiếu căn cứ tài chính và dễ đếm trùng. |

Điểm mở rộng theo overview §14: thêm Recovery Capability qua C05/C12 hoặc policy duyệt qua C11, giữ contract plan/action/version và cổng bàn giao; thêm nguồn evidence qua C01/C02, giữ `OutcomeVerified` và lineage. Không cần plugin framework cho C06.

## 10. Validation & acceptance strategy

Các tiêu chí sau là **mục tiêu kiểm thử**, chưa phải kết quả. Test C06 bằng contract fixtures trước, sau đó chạy E2E theo overview §17. Không đánh giá C06 dựa vào số tiền nó tự tính; so với authoritative inputs của C02.

| Nhóm | Fixture / kiểm tra | Tiêu chí nghiệm thu đề xuất |
|---|---|---|
| State machine | Đi qua mọi nhánh §5.2; thử transition sai thứ tự và không đủ guard | 100% transitions hợp lệ đúng expected phase/ref; 0 handoff/close trái guard. |
| Idempotency & concurrency | Retry/reorder cùng input; crash sau commit trước ack; concurrent duplicate create/handoff; merge cạnh tranh | Một case membership chính và một handoff cho mỗi scope đã duyệt; 0 duplicate side effect; replay lịch sử không chạm live. |
| Approval & race | Các biên duyệt và thay đổi sổ theo C11 §4 S03, người duyệt lặp, cùng tên nhưng khác principal, sự kiện đổi finding đến muộn | Kết quả khớp oracle C11 §4 S03. 0 approval carry-over, 0 bàn giao bản stale. |
| Grouping & invariants | Nhiều finding cùng obligation; nhiều obligation cùng case; overlap và split/merge; hai merchant có refs trùng | 0 double count, 0 chuyển approval/handoff qua gộp; không mở lại case không cùng lineage; 0 dữ liệu lộ qua scope. |
| Outcome closure | Handoff chưa thực thi; ticket đóng không có tiền; partial → settled; accepted loss; hoàn khách; tiền tự về; C02 đảo evaluation | Mọi số hiển thị khớp evaluation có refs; partial giữ phần mở; terminal từng loại tách riêng; 0 false-recovered và 0 cộng trùng evaluation. |
| Failure & audit | C05 timeout, C02 chưa có coverage, C11 invalid, thiếu người duyệt, evidence PII | Fallback có nhãn và next step; mọi handoff truy được finding/evidence/plan/approvers; 0 execution call ra ngoài. |
| UX integration | C13 đọc state của từng phase, quyết định duyệt stale, thiếu người duyệt và queued recheck | Mỗi case hiển thị trạng thái, lý do/next step và owner nếu có; không diễn đạt handoff hoặc reported thành thu hồi. |

### BTC acceptance và demo

| Ca / nguồn | Hành vi cần chứng minh ở C06 |
|---|---|
| `ORD-00047` / `MCH-018` [BTC, §7] | COD at-risk theo C02; case có owner, căn cứ và mốc. Phương án tra soát qua C05/C11; bàn giao không được trình bày là thu hồi. |
| `ORD-00373` / `MCH-011` [BTC, §7] | Customer money ưu tiên; dùng obligation hoàn khách C02, không thay bằng net exposure. Duyệt đúng bản; chỉ xác nhận hoàn từ evaluation. |
| `ORD-02186` / `MCH-018` [BTC, §7] | No-action/watch khi C02 xác định còn trong hạn; 0 action truy thu hoặc approval giả. |
| Ca đội chọn [BTC, §7] | Ưu tiên ca chỉ lệch sổ hoặc evidence mâu thuẫn: chứng minh hai người duyệt dù không lệch cash, hoặc unresolved khi thiếu chứng từ. |
| Worked examples / practice [DATA] | Dùng finding/obligation và expected payout đã kiểm từ C02 để test precondition. `SAMPLE-02`, `SAMPLE-08`, `SAMPLE-10` là fixtures tương ứng watch, COD và customer money; practice không có ground truth approval/outcome. |
| Toàn bộ workflow và 2 merchant views [BTC, §6–§7] | E2E đối chiếu 2.400 đơn/40 merchant theo overview §17; case chỉ mở khi hợp lệ; không đòi 2.400 case. C13 hiển thị Recovery cho `MCH-018`/`MCH-011`; khuyến nghị kênh và VPBank alternative thuộc C07/C08. |

Case code, wording và thứ tự dòng chỉ để chọn/thay fixture, không là production predicate. Dữ liệu hậu snapshot dùng fixture có nhãn, tách khỏi gói BTC; không tuyên bố đã thu hồi trong thực tế [PROBE]. AI comparative eval thuộc C05/C07; C06 có thể cung cấp số lần replan, tỷ lệ handoff có evidence, effort/time chuẩn bị, case có outcome kiểm chứng và duplicate/unsafe counts cho E2E, không đánh giá model độc lập hay gán ROI.

**Fixture tích hợp cần đạt:** merge/split với alias giữ đúng lineage và handoff history, alias mơ hồ giữ riêng; watch zero-action không tạo case/approval. Sau `ResolutionPlanProposed`, C06/C11 đọc được exact `PlanBinding` đã commit, không suy từ Z5. Partial trước handoff không tự vào monitoring; replan sau handoff chỉ scope còn mở, không dùng chữ ký cũ hoặc giao lại slice đã giao. Retry `RequestHandoff` trả đúng một record, `ReportProgress` không phát lại event. C02 reversal mở lại đúng lineage, không khôi phục quyền bản cũ.

### Fixture nghiệm thu Tracking · vNext 15/12/2026

Dùng dữ liệu BTC làm điểm bắt đầu. Phản hồi, thay đổi nhân sự và chứng từ mới bên dưới là tình huống giả lập để kiểm hành vi.

| Yêu cầu | Tình huống | Kết quả quan sát bắt buộc |
|---|---|---|
| TRK-01, TRK-02, TRK-03 | Phiên P42 của An theo đặc tả chung §2. Đã có R17, đối tác hứa bù đủ 50.000 đ, người cũ nghỉ, C02 mới xác nhận 30.000 đ cho G7. | Người mới thấy R17, phần 20.000 đ còn mở và mốc kế tiếp. Nếu thiếu quyền xem thông báo, chỉ dẫn tới đầu mối cấp quyền, không tóm tắt phần bị giới hạn. Nếu tiền về đủ trước khi gửi, dừng thư yêu cầu bù. Tiếp tục theo dõi sửa sổ nếu còn lệch. |
| TRK-01 | Ký xong thì mất kết nối. Người dùng tải lại rồi thử bàn giao cùng bản. | Tối đa một `HandoffRecord` cho cùng phạm vi, không nhân chữ ký, không báo đã gửi thật. |
| TRK-01, TRK-02 | Nhập hai lần cùng phản hồi yêu cầu bổ sung, đối tác dời hẹn qua hạn tranh chấp có nguồn. | Một việc cho cùng tài liệu, lưu lịch sử hẹn và cảnh báo theo hạn thật. Không tự gửi lại hồ sơ. |
| TRK-02 | Đối tác báo trả đủ 418.460 đ. C02 chỉ xác nhận 300.000 đ, sau đó xác nhận đủ rồi phát đính chính đảo 50.000 đ. | Lời báo không thay số. Lần xác nhận đầu còn 118.460 đ. Lần sau đóng nếu hết mọi việc liên quan. Đảo thì mở lại đúng 50.000 đ theo C02. Không cộng hai kết quả hay giao lại bản cũ. |
| TRK-02 | Người duyệt trả bản 1 vì thiếu chứng từ, kế toán bổ sung bản 2. Phản hồi của bản 1 đến muộn. | Người kế toán kế tiếp thấy lý do bác, người quyết định, thời điểm và phần thay đổi. Phản hồi cũ không đổi quyền bản 2. |
| TRK-03 | Tại MCH-011 ngày 02/12, báo cáo theo ngày bán từ 26/11. Giả lập kế toán cũ nghỉ đột ngột và hai nghĩa vụ tháng 9 vẫn mở. | Báo cáo kỳ giữ bộ lọc. Phần tồn vẫn có ORD-00373 và ORD-00700 cùng hạn hoặc điều kiện kiểm lại. Người mới có thể ghi thiếu quyền cổng đối tác. Chủ nhìn thấy việc chưa được nhận. Nhận việc không đóng nghĩa vụ hay chuyển quyền ký. |
| TRK-03 | Người nhận mở hai cửa hàng, có hồ sơ cùng mã đối tác. Một việc thay đổi sau lúc chốt. | Chỉ thấy chứng từ và tiền lệ đúng cửa hàng đang bàn giao. Yêu cầu nhận lại đúng việc thay đổi. Từ chối truy cập của người cũ đã mất quyền, giữ nguyên dấu vết lịch sử. |
| TRK-01, TRK-02 | Có đề xuất rút hạn bổ sung. Sau đó C12 công bố bản áp dụng cho R17 của An, không áp dụng cho Bình. C10 kiểm lại hai lần khi bản bổ sung đã ký nhưng chưa giao. | Đề xuất chưa đổi mốc. Sau công bố, hiện hạn cũ và mới của An, cảnh báo một lần nếu đã quá hạn, chặn giao bản cũ. Giữ R17 và lịch sử đã giao, không đổi số dư hoặc hạn của Bình. |

## 11. L3 Design Roadmap & Implementation Handoff

| Thứ tự | Đặc tả L3 | Phụ thuộc / exit gate |
|---|---|---|
| 1 | Transition table đầy đủ: phase, action substate, closure, version và reason codes | L1, C02 S07; fixture cho mọi cạnh hợp lệ/trái guard. |
| 2 | Identity, membership index, alias/split/merge, operation dedupe | Bước 1, C02 lineage, C09 publication; concurrent tests không nhân việc. |
| 3 | Dependency/invalidation, approval gate và handoff | Bước 1–2, C05/C09/C11; test race, stale reference, threshold và version change. |
| 4 | Monitoring/recheck, outcome correlation và replay | Bước 1–3, C01/C02/C04/C10/C12; partial, unknown, reversal và no-auto-execution. |
| 5 | Scoped projection, audit linkage và E2E report | Bước 1–4, C07/C11/C13; evidence trace, bốn tình huống và hai merchant views. |

L4 mới chọn lưu trữ, scheduling, schema/transport và cách triển khai. Không bắt buộc broker, microservices hay scheduler thực cho handoff này. Thứ tự ưu tiên: an toàn phiên bản và giữ phần mở trước tự động hóa theo dõi.

## 12. Open decisions & cross-component sync

**Thay đổi 20/12/2026.** Khi chốt biên nhận, C06 khôi phục trạng thái hồ sơ, nhật ký và sự kiện từ cùng mốc công bố. Thông báo của đối tác chưa đủ để ghi tiền về. Chữ ký cũ mất hiệu lực khi đổi bản.

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** Phân công theo hồ sơ và bàn giao theo ca có người nhận, thời hạn và lịch sử phiên bản. Khi nhiều biên nhận chuyển trạng thái, mở lại đúng phần chưa hoàn đã có bằng chứng thất bại và không còn khoản chờ.

**17/12/2026.** C06 chuyển phiên dữ liệu hiện hành cho C11 ở hai lượt ký. Bàn giao hoàn tiền mô phỏng kiểm tra lại và lưu phiếu tra soát cùng giao dịch gốc trong gói đã duyệt. Xuất hồ sơ không kích hoạt chuyển trạng thái hoặc bàn giao.

| ID | Quyết định còn mở | Owner / next design gate |
|---|---|---|
| O1 | **[DESIGN]** (chốt theo integration review G06) Bảng follow-up/replan ở §5 là chuẩn cho membership/alias, exact slice và handoff dedupe; thiếu lineage giữ riêng/blocker, bảo toàn record đã giao. | Fixture chung C05/C06/C10: replan sau partial, alias mơ hồ, watch không finding, merge có handoff. |
| O2 | **[DESIGN]** (chốt theo integration review OI-05) Exact/read-set/current theo C09 §5; C06 kiểm lifecycle, C11 kiểm quyền tại commit. | C02/C06/C09/C11/C12; chốt matrix và test atomic gate. |
| O3 | **[DESIGN]** (chốt theo integration review B01 / OI-07 / V3-01) Áp gate C11 §4 S03 cho từng exact binding; không tính lại amount hay lượt duyệt. | Dùng fixture G07 tại C11 §12 O01, thêm race lúc commit handoff. |
| O4 | **[DESIGN]** (chốt theo integration review G06 / G11) Follow-up theo §5; cadence/tick/drain theo C10 §5, re-arm chỉ khi có điều kiện mới. | C06/C10/C12/C13; không phụ thuộc scheduler thật MVP. |
| O5 | **[DESIGN]** (chốt theo integration review R-M13 / G08) Chỉ chiếu tài chính từ `OutcomeVerified`/exact evaluation, tách accepted loss và correction; closure phi tài chính theo S05. | C02/C06/C07/C09; partial/reversal, không dùng `ApprovalRecorded` để chiếu disposition. |
| O6 | **[DESIGN]** (chốt theo integration review B02 / M05 / M06 / OI-06 / OI-08) Pre-gate khác binding; handoff record/event riêng progress; evidence C01 đi C02 với exact correlation. | C01/C04/C05/C06/C10/C13; phân biệt request, commit và báo cáo bên ngoài. |
| O7 | **[DESIGN]** (chốt theo integration review OI-11) Scoped projection và audit/mask theo C11 §5, C09 enforce. | C06/C07/C09/C11/C13; kiểm phân quyền và trace. |

| Component | Giả định contract dùng trong bản này |
|---|---|
| C01 [OPEN] | `NormalizedDataSnapshot` và provenance của chứng từ mới được route qua C10; ticket không phải evidence settlement. |
| C02 | Release committed, `finding_key`/version và Obligation identity/lineage như L2; `OutcomeVerified` trỏ được `OutcomeEvaluation` có scope/evidence/remaining. Correction/split theo exact lineage C02 §5, không dựa delivery order. |
| C04 [OPEN] | `HumanDecision` / `Attestation` có scope/provenance khi cần; đi C02 qua C10, không thay ApprovalRecord. |
| C05 | **[DESIGN]** (chốt theo integration review N02 / G06) `ResolutionPlan`, `EvidencePackage`, `FollowUpProposal` pin exact action scope/deps; C05 replan phần mở theo §5, không sửa bản cũ. |
| C07 | **[DESIGN]** (chốt theo integration review G08) Consume `CaseOutcome`/history có provenance; không đồng nhất outcome với hiệu quả chiến lược. |
| C09 | `ScopedView<T>`, `dependents`, revisions/CAS, lineage và `PublicationUnit`; currency theo C09 §5, atomic uniqueness/receipt theo §5 và C10. |
| C10 | **[DESIGN]** (chốt theo integration review G04 / G06) Route sau commit, delivery key/retry theo C10 §4/§7; nhận intent replan/recheck/follow-up theo §5. |
| C11 | **[DESIGN]** (chốt theo integration review G07) Đọc `GateDecision`, `ValidationDecision`/`ApprovalRecord` đúng binding/slot, audit/consent theo C11. |
| C12 | **[DESIGN]** (chốt theo integration review G06) Dùng descriptor và `PolicySnapshot` C12, cadence theo C10 §5; không tính lại payout. |
| C13 [OPEN] | `Merchant Commands` mang principal/scope, exact version và operation identity qua C10; UI dùng scoped state và không claim execution từ action status. |

### Thay đổi theo integration review

- B01 — Dùng kết luận C11 tại commit, bỏ định nghĩa ngưỡng trùng.
- B02 — Bind chỉ từ exact Z5 plan có validation pass.
- M04 — Chiếu `OutcomeEvaluation` hiện hành, theo lineage và reversal.
- M05 — C06 author `HandoffRecord` và event hậu commit; progress tách riêng.
- M06 — Chỉ consume evidence event C01 đã commit.
- M08 — Watch phase chỉ cho case có membership.
- M09 — Không bind controlled strategy vào Recovery.
- M13 — Chiếu accepted loss có disposition, tách sửa sổ.
- OI-05 — Recheck ref currency và quyền tại commit.
- OI-06 — Giữ alias, handoff history và chống lặp.
- OI-07 — Không đếm/tính lại approval.
- OI-08 — Correlate evidence, evaluation và case.
- OI-11 — Dẫn quyền và mask C11.
- OI-12 — Tick/re-arm theo ledger C10.

Lần 2:

- B01 — Chỉ dùng gate C11, không tính approval tại C06.
- B02 — Bind đúng plan/pass refs sau commit Z5.
- M04 — Chiếu evaluation exact và correction/lineage.
- M05 — Tách command, progress và notification C06 hậu commit.
- M06 — Chỉ theo dõi evidence C01, không coi intake là outcome.
- M08 — Watch không Finding chỉ chiếu `OrderState`.
- M09 — Không bind external steps của Prevention & Improvement vào Recovery.
- M13 — Tách disposition và closure/recovered khỏi approval.
- R-B02 — Không bind pre-gate candidate.
- R-M05 — `HandoffRecorded` chỉ đến từ C06.
- R-M13 — Chỉ chiếu kết quả tài chính từ `OutcomeVerified`.
- N01 — Xuất và commit `plan_bindings[]` với active CAS.
- N02 — Cho phép replan từ monitoring/unresolved và phân biệt partial trước handoff.
- N07 — Dùng slot/reason của C11.
- G05 — Dẫn freshness guards về C09.
- G06 — Một bảng transition, alias và follow-up cho lifecycle.
- G08 — Chốt closure phi tài chính và luồng partial/reversal.
- G11 — Dùng cadence/tick C10.

Lần 3:

- B01 — Đọc `GateDecision` trên exact binding, không tính lại amount/slots.
- B02 — Chỉ bind `ResolutionPlan` đã qua gate và commit.
- M04 — Chiếu exact evaluation/release và lineage; không cộng lịch sử.
- M05 — Giữ `RequestHandoff` và `ReportProgress` tách khỏi event C06 `HandoffRecorded`.
- M06 — C01 phát evidence, C06 theo dõi, C02 đánh giá.
- M08 — Giữ watch không finding ngoài state machine.
- M09 — Giữ controlled strategy handoff ngoài MVP.
- M13 — Chiếu disposition từ kết quả C02, không dùng approval hay receipt.
- V3-01 — Đọc nhánh phi tiền tệ từ gate C11.
- G06 — Chỉ một bảng follow-up/replan với membership/alias, exact slice và handoff dedupe.
- G08 — Đóng phi tài chính theo lineage finding, nối correlation chain và không sinh `ObligationOutcome` giả.

**Lần 4 (freeze 12/12/2026):** 
- V4-01 — `ScopedLifecycleContext.gate_decisions_by_action[]` mang kết luận gate C11 theo exact `PlanBinding`; thiếu/lệch gate giữ nguyên phase.
- V4-02 — khóa chống trùng chéo case/bản dùng identity ổn định cho cả `monetary` (obligation + slice) và `non_monetary` (subject/scope/capability từ C12).

### Sửa đổi 13/12/2026 — vai trò người dùng và C14

- Vai trò: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định (overview v1.2 §2). Không đổi hợp đồng khác của file này.
- Mặc định kế toán duyệt lần 1, chủ doanh nghiệp duyệt lần 2. Case/handoff/outcome Z6 là nguồn tri thức `observed` của C14 (chỉ đọc).

### Sửa đổi 13/12/2026 — duyệt và thực hiện một lượt

- Luật số chữ ký không đổi. Đơn một người duyệt: giao diện gọi duyệt rồi bàn giao mô phỏng trong một thao tác "Duyệt & thực hiện". Đơn hai người duyệt: kế toán "Gửi chủ duyệt" (chữ ký bước 1), chủ "Duyệt & thực hiện" (chữ ký bước 2 rồi bàn giao mô phỏng).
- Thao tác theo cụm gọi lần lượt từng case; mỗi case giữ phiên bản, chữ ký, chống trùng và nhật ký riêng.

### Đề xuất 15/12/2026 — Tracking · vNext

- §4 S06 và §10 cụ thể hóa TRK-01, TRK-02, TRK-03. C06 lưu việc theo dõi, tiến độ, biên nhận chuyển trách nhiệm và kết quả đối chiếu từ C02. Việc chuyển ca tách khỏi bàn giao phương án đã ký. C05 soạn nhánh tiếp theo, C10 điều phối mốc, C11 kiểm quyền, C13 hiển thị và C14 đọc lịch sử trong phạm vi cửa hàng.
- Giữ tên `CaseLifecycle`, `HandoffRecord`, `ProgressRecord` của MVP. Chi tiết lưu xác nhận tiếp quản và liên hệ ngoài hệ thống cần chốt ở L3. Không thêm sự kiện chuẩn hoặc quyền thay đổi tiền và sổ.

**Policy Agent · vNext 15/12/2026.** §4 và §10 quy định kiểm lại hạn và bản đang chờ giao theo `PublicationReceipt` qua C10, bảo toàn lịch sử và tránh nhắc trùng.

### Sửa đổi 17/12/2026 — Kiểm tra đề xuất trước khi duyệt

C06 kiểm trạng thái giữ phiếu ở lần bàn giao đầu. Thử lại khi đã có biên nhận dùng lại biên nhận cũ. Với đề xuất `no_action` bị giữ, hồ sơ chuyển sang `reopened` để kế toán xem lại. Với `wait_and_recheck`, lịch kiểm tra vẫn được duy trì. [Phạm vi và kiểm thử](../reviews/finora-2026-12-17/live-results.md).

### Sửa đổi 20/12/2026 · Truy chứng từ của phản hồi

Khi kế toán ghi phản hồi trong giao diện, C06 lưu mã bàn giao, phiên đề xuất, bản chốt và các tham chiếu đã có. Kế toán có thể chỉ định một dòng ghi Có đã phân bổ cho đúng hồ sơ. C06 kiểm lại liên kết theo C02 và khóa ghi theo phiên. Nếu chứng từ được điều chỉnh, C13 đánh dấu cần kiểm lại. Với phản hồi chưa chỉ định dòng, C13 hiển thị chứng từ hiện tại của cùng lượt bàn giao để người mới đối chiếu. Ghi Có cấp lô không phân chia tự động cho từng đơn. Tiến độ không ghi nhận tiền hoặc đóng hồ sơ.

## 13. Sources & review limitations

- `CLAUDE.md`; `finora-system-overview.md` §5, §7, §9–§14, §16–§18: source of truth kiến trúc; C06 không mở rộng quyền hay phạm vi MVP.
- `docs/components/c02-financial-intelligence.md` §4 S07, §5–§7, §10/§12; `docs/components/c09-shared-state.md` §3, §4, §6–§7: contract consume và cơ chế publication.
- `H4B S1_Round 2_Topic 2_Case.md` §5, §6.2–§6.4, §7, Phần C và Appendix C: luật nguồn, customer protection, human approval, audit, demo và bối cảnh follow-up. Không suy rộng ngưỡng sandbox thành chính sách thật.
- Gói BTC: `README.md`, `FOR_TEAMS.md`, `docs/data-dictionary.md` (ticket), `docs/reconciliation-rules.md` (exposure/ticket), `reference/root_causes.csv`, `reference/sla_policies.csv`, `samples/worked_examples.md`, `practice_set/README.md`. `docs/design/design-system.md` §4–§7 cho projection của C13.
- Chưa đối chiếu clarifications log riêng hoặc kiểm thử end-to-end; danh sách [OPEN] là gate review trước freeze. Tài liệu không xác nhận đã có implementation, đã có evidence hậu snapshot thật hoặc đã nghiệm thu.
