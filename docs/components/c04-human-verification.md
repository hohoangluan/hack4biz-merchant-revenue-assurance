# C04 — Human Verification

**Finora · Hack4Biz S1 · Round 2 · Topic 2**

**Version:** 1.4 · 13/12/2026 — L2 freeze + sửa đổi vai trò và C14 (§12)

**Level:** L2 — Component Architecture

**Status:** L2 chốt ngày 12/12/2026. MVP đã triển khai một phần. Phần vNext ngày 15/12/2026 chưa nghiệm thu.

**Parent:** [System Overview v1.4](../finora-system-overview.md) (§2, §5–6, §9–12, §14–18) và [C02](c02-financial-intelligence.md) (§4 S05/S07, §5–8).

## 0. Phạm vi tài liệu

C04 biến khoảng trống bằng chứng thành câu hỏi có mục tiêu, thu phản hồi đúng quyền và bàn giao đầu vào có provenance cho C02. Đây là thiết kế Xác minh trong **Understand**, không phải Human Approval, UI độc lập hay API/DB.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora và các component | Xác minh nằm ở đâu trong Understand → Resolve → Prevention & Improvement? |
| **L2 — Component Architecture** | **C04 và các subsystem** | **Hỏi gì, hỏi ai, ghi với quyền và provenance nào, bàn giao ra sao?** |
| L3 — Subsystem & Algorithm Design | Câu hỏi, routing, evidence, decision lifecycle | Định danh, guard, transition và fixtures cụ thể thế nào? |
| L4 — Implementation | Code, schema, tests, UI tích hợp | Hiện thực và nghiệm thu bằng giao diện kỹ thuật nào? |

- **[BTC]**: Ràng buộc từ Case, trích theo §; data package không ghi đè đề bài.
- **[DATA]**: Quy ước/ví dụ sandbox; dùng cho acceptance, không làm luật theo mã đơn, wording hay thứ tự dòng.
- **[DESIGN]**: Đề xuất cần review và kiểm chứng; mặc định cho các cơ chế bên dưới.
- **[OPEN]**: Quyết định/hợp đồng chưa chốt; pseudo-signature không phải API đã duyệt.
- **[PROBE]**: Quan sát giới hạn chưa tái lập bằng test; không dùng như kết quả nghiệm thu.

## 1. Component Overview

### 1.1 Goal

Khi record chưa đủ, người xác minh cần biết:

1. **Thiếu điều gì?** Ví dụ, cổng đã cấp mã giao dịch hoàn tiền chưa, không phải “đã giải quyết đơn này chưa?”.
2. **Ai có thể trả lời và dựa vào đâu?** Owner biết việc vận hành; Accountant có thể biết chứng từ/sổ trong phạm vi được giao.
3. **Cần cung cấp gì?** Một lựa chọn cụ thể, chứng từ liên quan, hoặc **Không biết**; không buộc chọn một giả thuyết.
4. **Trả lời xong thì sao?** Finora ghi nhận phản hồi, engine kiểm lại; chưa mặc nhiên có kết luận, hành động hay tất toán.

Chỉ hỏi khi câu trả lời/chứng từ có thể phân biệt giả thuyết, bổ sung đầu vào đánh giá hoặc chỉ rõ vì sao chưa thể đánh giá. Mục tiêu là giảm số lượt làm phiền mà không đánh đổi độ tin cậy.

### 1.2 Responsibility & boundary

| Trong C04 | Ngoài C04 |
|---|---|
| Nhận gap qua `VerificationTask` của C02 hoặc `HumanQuestion` của C03, kiểm binding hiện hành | C02 xác định gap, kiểm predicate và phát hành `FinancialStateRelease`; C03 điều tra AI, đề xuất bằng chứng/câu hỏi |
| Chuẩn hóa câu hỏi, gộp/ưu tiên, định tuyến, thu câu trả lời | C13 sở hữu trải nghiệm/command; C11 quyết quyền, mục đích, privacy và audit |
| Ghi lời khai `human_confirmed`; bàn giao chứng từ | C01 phát hành nguồn chuẩn hóa; C02 quyết chứng từ có hỗ trợ `record_backed` hay không |
| Phát hành `HumanDecision` / `Attestation` / `Unresolved` trong Verification State | C05 chọn hành động dựa trên `Obligation` của C02; C06 quản case; C11 sở hữu Human Approval/Consent |
| Xác định hiệu lực phản hồi và đề xuất bước tiếp theo | C10 điều phối trigger/retry/timeout; C09 lưu phiên bản và scoped views |

Kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định; hai UI theo C13 §1.4 (overview v1.2 §2). Không có Bank Console. C04 không sửa nguồn, Finding, Obligation, trạng thái tài chính, case hay kịch bản. C02 chỉ phát hành baseline quan sát; giả định/kịch bản thuộc C08. C04 không hoàn tiền, ghi sổ, gửi claim hay thực thi nghiệp vụ.

### 1.3 Design principles

- **Ask for a fact, not a verdict:** hỏi sự kiện quan sát được và nguồn biết; không hỏi “chọn root cause” hay đề nghị xác nhận mức thất thoát gợi ý.
- **Provenance trước mức xác minh:** lưu ai nói gì, khi nào, dựa vào đâu; nhiều người cùng nói không biến lời khai thành chứng từ độc lập.
- **Abstain an toàn:** không biết, thiếu người có quyền, hết hạn và mâu thuẫn có lý do riêng; không suy ra `false`, 0 hoặc approval.
- **Version trước reuse:** đối chiếu merchant, sự kiện, thời kỳ, quyền và phiên bản trước khi dùng; thay đổi trọng yếu phải kiểm lại.
- **Gộp không mất ngữ nghĩa:** gộp cùng mệnh đề; gom hiển thị không nhập nhiều quyết định vào nút “Xác nhận tất cả”.
- **Deterministic C04:** không có agent loop/LLM hay tool thực thi; vẫn hỏi trực tiếp từ task C02 khi C03 vắng mặt, với nhãn fallback.

## 2. Component context

```mermaid
flowchart LR
    C02["C02 Financial Intelligence"] -->|VerificationRequired| C10["C10 Workflow Orchestrator"]
    C03["C03 AI Verification"] -->|HumanQuestion| C10
    C10 -->|Scoped dispatch and timeout| C04["C04 Human Verification"]
    C11["C11 Trust and Governance"] -->|Authorization and privacy decisions| C04
    C13["C13 Merchant Experience"] -->|VerificationAnswer| C10
    C04 -->|Scoped question view| C13
    C04 -->|Document handoff via C10| C01["C01 Data Integration"]
    C01 -->|DataSnapshotReady| C10
    C04 -->|Decision candidate and event intent| C10
    C10 -->|Atomic publication| C09["C09 Shared State"]
    C09 -->|Versioned verification inputs| C02
    C10 -->|Re-evaluate on committed inputs| C02
```

Mũi tên là phụ thuộc logic, không giả định gọi đồng bộ, message broker hay scheduler. Hợp đồng chưa chốt xem §12.

| Component | C04 consume / cung cấp | Điều kiện và quyền |
|---|---|---|
| C02 — upstream/downstream | Consume release, task, finding refs khi có và kết quả kiểm lại; bàn giao decisions qua C09/C10 | C02 giữ authority; C04 không kết luận gap đã đủ cho sự thật tài chính |
| C03 — upstream tùy chọn | Consume `HumanQuestion` qua C10 | Phải truy về task C02; wording và hypothesis AI không phải evidence |
| C01 — downstream | Bàn giao chứng từ; consume reference/receipt có scope | File tải lên ≠ `SourceRef` chuẩn hóa ≠ chứng cứ engine chấp nhận |
| C09/C10 — hai chiều | Consume scoped view/task dispatch; trả publication candidate | C04 author Z4b, C10 committer, C09 giữ phiên bản/refs/commit/outbox |
| C11/C12 — upstream | Consume quyết định quyền/privacy từ C11; `PolicySnapshot` nếu có policy hỏi/route có phiên bản | C04 không cấp quyền theo `default_owner` hoặc tự nới policy |
| C13 — hai chiều | Cung cấp view theo quyền; consume `VerificationAnswer`, sửa/rút qua C10 | Luồng hỗ trợ; không dùng chung thao tác với Approval/Consent |
| C05/C06 — downstream gián tiếp | Dùng release của C02 và trạng thái qua workflow | Không trigger hành động, đóng case hay invalidate approval trực tiếp từ lời khai |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

| Subsystem | Vấn đề | Phương pháp đề xuất | Output nội bộ |
|---|---|---|---|
| S01 — Verification Intake | Gap có thật, còn cần hỏi và đúng phiên bản không? | Kiểm nguồn, scope, version và khả năng phân biệt; loại dispatch cũ/trùng | Scoped question seed |
| S02 — Question Composition & Triage | Hỏi ít, dễ hiểu, không dẫn dắt | Template có phiên bản; dedup theo mệnh đề; xếp hàng theo tiêu chí công khai | Question revision và grouping |
| S03 — Responder Routing & Delivery | Ai được xem và trả lời? | Lọc quyền C11, định tuyến theo loại gap và quyền | Scoped question view và routing result |
| S04 — Response & Evidence Intake | Thu phản hồi mà không nâng provenance thế nào? | Typed input, nguồn biết, receipt và bàn giao C01 | Validated response hoặc document handoff |
| S05 — Decision & Revision Control | Khi nào dùng, sửa, rút hoặc giữ unresolved? | Append-only, version guard và conflict fail closed | Z4b candidate và `HumanDecisionRecorded` intent |

### 3.2 Architecture overview

```mermaid
flowchart TD
    IN["C02 task or C03 question via C10"] --> S01["S01 Verification Intake"]
    S01 --> S02["S02 Question Composition and Triage"]
    S02 --> S03["S03 Responder Routing and Delivery"]
    S03 --> UI["C13 Scoped Question View"]
    UI -->|Answer via C10| S04["S04 Response and Evidence Intake"]
    G["C11 Authorization and privacy"] --> S03
    G --> S04
    G --> S05["S05 Decision and Revision Control"]
    S04 --> S05
    S04 -->|Document handoff| D["C01 via C10"]
    D -->|Intake result or scoped reference| S05
    S03 -->|No eligible responder| S05
    T["C10 Timeout or dependency change"] --> S05
    S05 -->|Decision candidate| P["C10 and C09 Publication"]
```

### 3.3 Ownership & interaction contracts

| Subsystem | Input | Output & authority | Không làm |
|---|---|---|---|
| S01 | Committed release/task refs, C03 hint nếu có | Nhận/từ chối yêu cầu trong scope; giữ nguồn gap | Tạo Finding, hợp thức hóa hint không có task gốc |
| S02 | Seed, template revision, dữ kiện ưu tiên có nguồn | Soạn wording/options, gộp và ưu tiên câu hỏi | Suy luận lại số, mặc định đáp án, xếp hạng Recovery |
| S03 | Question, principals có quyền, scope/mask, workflow status | Đề xuất người phụ trách; trả view giới hạn | Tự cấp quyền, mở kênh cho bank/provider |
| S04 | Answer/attachment ref, expected revision, principal, intake receipt | Kiểm cấu trúc/phạm vi; tách lời khai khỏi chứng từ | Xác thực sự kiện tài chính, tự phát hành `SourceRef` |
| S05 | Response, versions, dispute/withdraw/timeout, intake ref | Quyết ngữ nghĩa decision, hiệu lực và provenance | Ghi Approval, Financial State, OutcomeEvaluation, workflow state hay audit chính thức |

**[DESIGN]** (chốt theo integration review M02) C04 author bản `VerificationQuestion` đã lọc trong Z4b, C10 commit qua C09. Ref bất biến theo `question_key`/`question_version`, có con trỏ/current status; resume đọc đúng bản được giao. Không ghi đè hint `HumanQuestion` Z4a hoặc trộn answer vào question.

## 4. Subsystem & Algorithm Strategy

Các mã dưới đây là design inventory. L3 phải chốt input/output, decision table, pseudocode, failure modes và test, không freeze tham số chưa có căn cứ.

### S01 — Verification Intake

**Vấn đề:** AI và engine có thể chỉ cùng một gap; event cũ có thể đến khi chứng từ đã về. Không hỏi chỉ vì nhận event.

| Algorithm ID | Phương pháp đề xuất | Đầu ra |
|---|---|---|
| A01.1 | Kiểm task thuộc release đã commit, merchant và allowed evidence scope; đối chiếu active release, `finding_key`/version khi có | Task hợp lệ hoặc `stale_task`, `scope_mismatch`, `missing_task_ref` |
| A01.2 | Lấy mệnh đề phân biệt từ fact, đối tượng, thời kỳ và loại chứng từ; giữ candidates để biết mục tiêu, không tự chọn candidate | Một seed mỗi mệnh đề độc lập, kèm task ref |
| A01.3 | Giữ origin `engine_direct` hoặc `ai_escalation`; C03 không khả dụng/hết budget thì dùng task qua C10, nhãn `fallback_deterministic` | Cùng pipeline, không giả mạo AI live |

**Phương án:** dispatch ngay theo từng upstream nhanh hơn nhưng hỏi trùng hoặc hỏi từ release cũ. Chọn admission có version guard; không suy đoán từ mô tả đơn.

**Edge cases:** task cấp batch/ca kiểm quỹ không bị ép về cấp đơn; task không có Finding thì không bịa `finding_key`. Thiếu mệnh đề an toàn → `question_not_actionable`, không yêu cầu tải “toàn bộ thông tin”.

**[DESIGN]** (chốt theo integration review M01) Dùng discriminator/fact window/evidence scope do C02 §5 cấp; direct route không cần hint. C03 chỉ trả escalation ref riêng.

### S02 — Question Composition & Triage

**Vấn đề:** câu dẫn dắt có thể tăng tỷ lệ trả lời nhưng giảm độ tin cậy. Một câu hỏi mang một mệnh đề và có lối thoát.

| Algorithm ID | Phương pháp đề xuất | Đầu ra |
|---|---|---|
| A02.1 | Điền template từ refs được phép hiện; nêu lý do, mốc và loại chứng từ cần tìm; option code ổn định, luôn có `unknown` | Question revision với options và evidence hints |
| A02.2 | Dedup cùng merchant, mệnh đề, đối tượng, thời kỳ, yêu cầu bằng chứng và quyền. Cùng số tiền/ngày hoặc wording giống không đủ; quyền khác thì không gộp dispatch | Một câu hỏi với nhiều task refs, mỗi task được kiểm riêng |
| A02.3 | Gom câu hỏi độc lập theo principal, giữ đáp án riêng. Xếp trước gap tiền khách có nguồn C02, rồi xét deadline đã biết, khả năng bổ sung chứng từ và tuổi chờ; tie-break ổn định | Hàng chờ có lý do ưu tiên, không xếp hạng Recovery |

**Ví dụ [DESIGN]:** “Cổng thanh toán đã cấp mã hoàn tiền cho giao dịch này chưa?” → “Có mã”, “Đã kiểm tra nhưng chưa thấy mã”, “Không biết”. “Chưa thấy” chỉ mô tả phạm vi đã kiểm, không có nghĩa “chưa hoàn”; có mã cũng không chứng minh khách đã nhận.

**Phương án:** chat tự do linh hoạt nhưng khó kiểm scope/ý nghĩa; ưu tiên template có cấu trúc, ghi chú chỉ là lời kể. Không dedup theo similarity hoặc tái sử dụng câu trả lời của giao dịch khác.

**Edge cases:** ba gap có thể chung một lượt nhưng có ba lựa chọn riêng; không để lộ câu hỏi sổ cho người không có scope. Số tiền trích từ C02 giữ ref và basis; không chọn một số làm kết luận khi evidence cạnh tranh.

**[OPEN]** Taxonomy, templates, cách xếp gap chưa biết deadline và chống bỏ đói cần review với C12/C13 và BA.

### S03 — Responder Routing & Delivery

**Vấn đề:** thấy câu hỏi không mặc nhiên có quyền trả lời; người phụ trách có thể đổi quyền trước khi submit.

| Algorithm ID | Phương pháp đề xuất | Đầu ra |
|---|---|---|
| A03.1 | Consume quyền xem, trả lời, đính kèm, sửa/rút từ C11 theo principal, merchant, mục đích và loại dữ kiện. Kiểm lúc render, submit và trước commit | Eligible scope hoặc deny |
| A03.2 | Mặc định gửi kế toán (người dùng chính) cho chứng từ, sổ và đối soát; gửi chủ doanh nghiệp cho sự kiện vận hành hoặc bối cảnh kinh doanh chỉ chủ biết. Chỉ chuyển người nếu còn đúng quyền và phù hợp | Routing có provenance, không đồng nghĩa vai trò duyệt |
| A03.3 | Dùng deadline C10 và scoped view đã mask; C13 hiện “Trả lời câu hỏi”, “Gửi chứng từ”, “Không biết” | View và assignment cho lượt hỏi |

**Phương án:** broadcast nhanh hơn nhưng làm lộ dữ liệu và tăng xung đột phản hồi. Chọn một người phụ trách mỗi lượt; chuyển giao có guard và budget.

**Edge cases:** link cũ/bị chuyển tiếp, chủ shop không có quyền trên trường kế toán, Accountant đã bị thu quyền: từ chối hoặc che theo C11. Không có người phù hợp → `no_eligible_responder`; không mở scope để đạt tỷ lệ trả lời.

**[DESIGN]** (chốt theo integration review G03 / G10 / G11) Kiểm quyền theo loại fact/assignment ở C11 §5; deadline/reminder theo profile C10 §5. Chi tiết template/reassign ở O04-07. MVP không cần kênh thông báo ngoài ứng dụng.

### S04 — Response & Evidence Intake

**Vấn đề:** cần lưu “ai nói gì”, tách lời khai, file upload và record độc lập.

| Algorithm ID | Phương pháp đề xuất | Đầu ra |
|---|---|---|
| A04.1 | Parse option/typed value theo question revision; tách `occurred_at` nếu biết và `recorded_at` do hệ thống cấp; lưu basis như trực tiếp quan sát hay thông tin tự khai | Draft `Attestation` hoặc abstention có scope |
| A04.2 | Kiểm quyền/scope và bàn giao chứng từ nguyên gốc qua C10 đến C01. Chỉ dùng `SourceRef` của C01; không tin issuer/metadata tự khai như dữ kiện đã kiểm | Handoff/receipt và trạng thái intake, không `record_backed` |
| A04.3 | Lời khai và file là hai nhánh độc lập. Retry theo receipt; file tự lập chỉ là vật mang lời khai nếu thiếu nguồn độc lập được C02 chấp nhận | Phản hồi không trộn cấp provenance |

**Phương án:** attachment-only tăng ma sát; lời khai-only không đủ cho nghiệp vụ cần record. Cho cả hai, không buộc chọn Có để gửi file; submission-only không sinh `Attestation` giả.

**Edge cases:** file lỗi, trùng, sai thời kỳ; ảnh hoặc ticket “đã xử lý” nhưng thiếu link đến record. Không log/prompt nội dung thô. Không thông báo “đã ghi nhận” trước khi đúng bước có receipt; gửi được file không có nghĩa nhận được tiền.

**[DESIGN]** (chốt theo integration review G03) C01 nhận `DocumentSubmission` qua C10 và trả exact committed evidence ref. `VerificationAnswer` giữ current question revision, exact task, typed choice, evidence refs và correlation; nếu attachment đến trước/sau answer, chỉ ghép cùng exact refs/binding sau commit, chờ evidence bắt buộc, không tự retarget sang revision mới. Evidence-only không đợi `DataSnapshotReady`; C02 kiểm eligibility theo §7, no-change không hỏi lại cùng gap. Timeout/withdraw vẫn theo trusted receipt và guard §7. Loại file theo intake C01, hạn mức theo C10, quyền/mask theo C11.

### S05 — Decision & Revision Control

**Vấn đề:** cần giữ cả lịch sử phản hồi lẫn hiệu lực hiện hành, không che mâu thuẫn do người dùng sửa hoặc trả lời cạnh tranh.

| Algorithm ID | Phương pháp đề xuất | Đầu ra |
|---|---|---|
| A05.1 | Append decision theo task/mệnh đề; sửa/rút trỏ `supersedes`/`withdraws` đúng predecessor, kiểm actor và revision | `HumanDecision` và lineage của `Attestation` |
| A05.2 | So giá trị chuẩn hóa cùng mệnh đề/thời kỳ. Khi có phản hồi đối lập hoặc C02 báo xung đột record, giữ refs bị tranh chấp; không chọn theo lần gửi sau, vai trò, biểu quyết hay AI | `Unresolved(conflicting_answers)` hoặc `Unresolved(engine_conflict)` |
| A05.3 | Không biết, hết hạn, thiếu người có quyền hoặc không còn phản hồi hữu dụng sau khi rút → ghi lý do; mở lại có căn cứ, question revision mới | `Unresolved` hoặc đề xuất lượt hỏi mới có giới hạn |

**Phương án:** last-write-wins che xung đột, hai người luôn xác nhận vừa tăng ma sát vừa dễ nhầm Approval. Chọn đánh dấu conflict và hỏi dữ kiện phân biệt hoặc chờ record.

**Edge cases:** người có quyền sửa câu của chính mình thì thay thế bản đích, không sửa thay người khác. Một `unknown` không phủ định lời người khác. Timeout lượt phụ không xóa phản hồi hữu dụng. Rút lời khai không xóa lịch sử, không hồi sinh bản superseded và không xóa record C01; tính lại tập phản hồi còn hiệu lực.

**[DESIGN]** (chốt theo integration review OI-03) Ghim từng exact task ref và kiểm all-or-reject khi commit bundle; rút/tranh chấp làm attestation mất hiệu lực ở `verification_inputs`, giữ history. C02 dedupe fact chung và quyết mức chứng cứ.

<a id="verification-vnext"></a>

### INV-03 và MEM-02 · Xác nhận có giới hạn · vNext 15/12/2026

[Thiết kế mục tiêu](../plans/2026-12-15-six-core-values-spec.md) · Chưa nghiệm thu trên phần mềm.

Trên câu hỏi ghi đúng điều đang cần kiểm, điều đã biết, cửa hàng, người trả lời được phép, phạm vi tác động và nguồn có thể xem. Ví dụ kế toán có thể xác nhận công ty thường xuất file bằng Excel mà chưa thể xác nhận đối tác đã trừ nhầm tiền. Cho phép cung cấp chứng từ, trả lời một phần, chưa biết hoặc chuyển đúng người tiếp nhận. Phần còn thiếu giữ mở theo mệnh đề. Chứng từ mới đi qua C01 để C02 kiểm tra.

Mặc định lời trả lời chỉ phục vụ vụ hiện tại. Khi người dùng muốn lưu kinh nghiệm, tách quyết định xác nhận sự việc và ý định `save_as_knowledge` kèm nguồn, phạm vi áp dụng, hiệu lực, ngoại lệ. C14 nhận đề nghị sau khi có bản ghi, C11 kiểm quyền theo loại thông tin. Không ngầm nâng ngoại lệ một lần thành quy định. Sửa hoặc rút lời xác nhận giữ lịch sử, thông báo phụ thuộc qua C10 và kiểm lại đề xuất liên quan.

**Làm rõ căn cứ cho [C12 Policy Agent](c12-policy-capability-catalog.md#policy-agent).** Khi thiếu phụ lục, hỏi người giữ hợp đồng “Anh chị có bản áp dụng cho cửa hàng An vào ngày chốt phiên P42, gồm điều khoản K9 và ngày hiệu lực không?”. Tách câu hỏi đó khỏi việc mã kiện nào thực sự bị trừ. Tệp đi qua C01, C10 chuyển tham chiếu theo quyền C11. Xác nhận của kế toán hoặc chủ chỉ ghi nhận lời khai và phạm vi chứng từ. Duyệt `PolicyChangeProposal` và công bố `PolicySnapshot` thuộc quy trình C12 riêng, kể cả khi cùng người có quyền ở cả hai bước.

Khi C10 yêu cầu kiểm lại sau công bố, nếu phụ lục đã đủ thì dừng nhắc xin phụ lục. Vẫn giữ câu hỏi về kiện gốc nếu chưa có chứng từ nối K9 với G7.

## 5. Shared Domain Model & Data Flow

### 5.1 Domain model

| Model | Ý nghĩa và field thiết yếu [DESIGN] |
|---|---|
| `VerificationTaskBinding` | Lõi duy nhất ở C10 §5, dùng task sub-ref C02 §5; `escalation_ref` nằm riêng ngoài lõi, chỉ có khi chuyển từ C03. |
| `VerificationQuestion` | `question_key`, `question_version`, fact discriminator, subject, fact time/window, template revision, options gồm `unknown`, evidence request, task bindings, assignment ref/revision, current status và deadline ref; không phải Z4a `HumanQuestion` |
| `VerificationAnswer` | Command từ C13: question/version, option, typed value, source basis, attachment refs, cờ `save_as_knowledge` (tùy chọn, C14 tạo candidate), idempotency key; principal/thời điểm nhận do hệ thống xác lập |
| `HumanDecision` | Kết quả ghi nhận `attested`, `abstained`, `evidence_submitted`, `revised`, `withdrawn` hoặc `unresolved`; kèm refs, question revision, actor, timestamps, lineage và reason |
| `Attestation` | Mệnh đề/giá trị đã khai, basis, principal ref, `recorded_at`, `occurred_at` nếu biết, scope và binding; provenance `human_confirmed`, không phải xác nhận tài chính |
| `Unresolved` | Mệnh đề còn thiếu hoặc contested, reason, affected refs, last attempt/revision; abstention có actor nhưng không xác nhận fact |
| `DocumentSubmission` | Receipt/handoff logic, issuer tự khai nếu có, attachment ref giới hạn quyền, intake status, C01 ref nếu được cấp; không phải normalized record |

`question_key` ổn định theo scope/mệnh đề. `question_version` nhận diện bản đã hiển thị, gồm binding, options, evidence request, assignment và hạn. C04 author revision bất biến và cập nhật current pointer/status Z4b qua C10/C09; decision/answer không ghi đè question. Bundle nhiều task pin từng ref nhưng dùng một fact identity.

### 5.2 Trạng thái và hiệu lực

```mermaid
flowchart TD
    D["Draft"] -->|Authorized routing| W["Awaiting answer"]
    D -->|No eligible responder| U["Unresolved"]
    W -->|Accept attestation| R["Response recorded"]
    W -->|Submit document| P["Evidence pending"]
    W -->|Unknown or timeout| U
    R -->|Conflict or withdrawal without alternative| U
    R -->|Submit additional document| P
    P -->|Intake receipt and source reference| R
    P -->|Intake fails without other usable input| U
    P -->|Intake fails with unaffected attestation| R
    P -->|Attestation becomes contested| U
    D -->|Binding no longer valid| S["Superseded"]
    W -->|Binding no longer valid| S
    P -->|Binding no longer valid| S
    R -->|Binding no longer valid| S
    W -->|Gap resolved on scoped release recheck| T["Retired"]
    P -->|Gap resolved on scoped release recheck| T
    U -->|New authorized attempt and revision| D
```

Đây là trạng thái **lượt hỏi**, không phải Finding, Obligation, outcome hay active pointer C09. `Response recorded` chỉ nghĩa có đầu vào đã ghi để bàn giao; `Evidence pending` không xóa attestation độc lập còn hiệu lực. Sửa/rút/conflict cập nhật projection từ lịch sử, không sửa bytes artifact. C02 báo không cần hỏi nữa → retire cả draft đang chờ, không bắt merchant trả lời nốt.

### 5.3 Transformation và provenance

| Từ | C04 chuyển thành | C02 nhận và tự quyết |
|---|---|---|
| Lời khai hợp lệ | `Attestation(human_confirmed)` và `HumanDecision` có lineage | Có xét lời khai không; vẫn có thể `unresolved`. Không nâng `record_backed` từ lời khai |
| Không biết, timeout, conflict, rút | `Unresolved`/transition có reason, không điền value giả | Đánh giá trên tập inputs hiệu lực; giữ pending/unresolved nếu thiếu |
| Chứng từ mới | Receipt bàn giao C01; tách riêng attestation nếu có | C01 phát hành nguồn/snapshot; C02 kiểm refs, scope, thời kỳ và predicate trước khi công bố `record_backed` |

Artifact cũ đọc được khi historical replay có quyền, dù không còn hiệu lực hiện hành. Phân biệt thời điểm nghiệp vụ với thời điểm ghi nhận; không dùng phản hồi nhận sau ngày chốt như vốn đã có ở release lịch sử.

## 6. Execution Lifecycle

### 6.1 Luồng chính

1. C10 nhận `VerificationRequired` từ C02 đã publish, route C03 nếu phù hợp hoặc gọi C04 trực tiếp. Escalation dùng `HumanQuestion` có task binding; C04 kiểm lại refs.
2. C04 chuẩn hóa câu hỏi, dedup/gom lượt và chọn người từ scope C11. C13 chỉ nhận view được phép; nhìn thấy câu hỏi không cấp quyền submit.
3. C13 gửi `VerificationAnswer` qua C10. C04 kiểm quyền, version, schema và thời hạn; nếu có chứng từ thì bàn giao C01, giữ lời khai tách khỏi receipt.
4. C04 tạo decision candidate; C10 ghi qua `PublicationUnit` C09. Chỉ phát `HumanDecisionRecorded` sau commit thành công, không phát từ draft hoặc upload chưa được ghi nhận.
5. C10 yêu cầu C02 đánh giá lại bằng inputs bất biến. Với chứng từ mới, `DataSnapshotReady` cũng trigger riêng theo overview §10. Hai đường có thể đến khác lúc; mỗi evaluation dùng snapshot/decision refs thực có.
6. C02 là nơi duy nhất sinh `FindingsPublished`, `VerificationRequired`, `FindingChanged` và `OutcomeVerified` theo C02 §7. C04 xử lý câu hỏi hiện hữu qua recheck §7; chỉ `VerificationRequired` có thể enqueue episode verification mới qua C10.

### 6.2 Retry, race và vòng lặp an toàn

- **Idempotency:** dedup dispatch theo scope, task và binding; dedup submit theo merchant, command identity và payload fingerprint. Retry cùng payload trả receipt cũ sau kiểm quyền; cùng key khác payload thì reject. Không gửi lại file đã có receipt.
- **Response vs timeout:** C10 dùng trusted receive time và durable receipt. Cùng question revision, answer được nhận hợp lệ trước hạn phải được phân xử trước timeout dù xử lý chậm; tick không thắng một receipt đã được xếp trước cutoff. Commit có guard current revision/status; late/stale không làm sống lại câu hỏi, retry trả cùng receipt.
- **Concurrent writes:** dùng revision guard/CAS hoặc tương đương. Thua race thì đọc lại, không replay ghi đè. Nếu cùng mệnh đề/question revision còn hợp lệ, đánh giá phản hồi cạnh tranh để lộ conflict; nếu stale thì yêu cầu refresh có kiểm quyền.
- **Material changes:** dùng tiêu chí `task_version` C02 §7. `release_id` đổi không tự làm stale; khi task đổi trọng yếu, đóng/rebind revision câu hỏi, không carry-forward answer.
- **Bounded work:** C04 không chạy agent loop. Deadline và số nhắc/giao lại hữu hạn theo policy. Reopen khi có record mới, quyền phù hợp mới, conflict có câu hỏi phân biệt hoặc yêu cầu có quyền và đã revalidate. Decision event, retry hay reevaluation không đổi gap không tự tạo lượt hỏi mới.
- **Withdrawal vs source:** rút dừng sử dụng lời khai hiện hành; không xóa record của C01. Yêu cầu rút/giới hạn dùng chứng từ đi theo C01/C11; C10 gọi C02 khi dependency thay đổi.

## 7. Public Interface & Decision Authority

### 7.1 Hợp đồng logic [DESIGN]

```text
prepare_questions(bindings: VerificationTaskBinding[], hint?: HumanQuestionRef, context)
  -> QuestionViewCandidate[] | RoutingFailure

record_answer(answer: VerificationAnswer, context)
  -> ResponseCandidate | VerificationRejection

revise_or_withdraw(question_ref, decision_ref, expected_revision, change, context)
  -> DecisionCandidate | VerificationRejection

evaluate_trigger(question_ref, trigger, expected_revision, context)
  -> DecisionCandidate | RetireQuestionCandidate | QuestionViewCandidate | NoChange | VerificationRejection

ResponseCandidate { decision_candidate?, document_handoff? }

DecisionCandidate {
  authored_by: C04, merchant_scope, task_bindings, question_ref,
  decisions[], attestations[], unresolved[], input_refs[],
  expected_revision, idempotency_key, event_intent?
}
```

`context` mang principal/actor hệ thống, authorization refs, phiên bản policy, trusted time, scoped state refs và workflow identity. Đây không phải endpoint/schema đã chốt. Rejection có mã máy đọc; khi deny không trả thông tin lộ ref ngoài scope. Candidate chỉ thành output dùng chung sau commit.

**[DESIGN]** (chốt theo integration review V3-02 / G03) Nhánh recheck từ `FindingsPublished`/`FindingChanged` chỉ nhận exact `question_ref`/`expected_revision`, committed release và affected dependency refs đã scope từ C10 §7. C04 kiểm revision/CAS và task/gap theo C02 §7. `RetireQuestionCandidate` đề nghị kết thúc revision hiện hữu ở Z4b (`Retired` nếu gap đã hết, `Superseded` nếu binding mất hiệu lực), mang reason và exact release/dependency refs; không tự sinh decision/evidence hay hỏi lại.

| Predicate | Kết quả resume/retire |
|---|---|
| Còn đúng revision, dependency không làm đổi gap/hiệu lực | `NoChange`; giữ câu hỏi và budget, không reask. |
| Gap đã được release giải quyết hoặc binding bị supersede | Retire revision cũ; không carry answer, không tự mở episode kể cả không có task mới. |
| Question revision đã đổi | Không ghi đè; stale hoặc `NoChange`, nếu còn ảnh hưởng thì C10 đọc lại scoped revision. |
| Attachment/answer đến lệch thứ tự | Chỉ resume đúng binding khi evidence C01 đã commit và predicate C02 §7 cho phép; không retarget. |
| Timeout cạnh tranh submit; decision bị withdraw | Áp trusted receipt/guard §6.2; withdraw loại khỏi effective inputs, giữ lịch sử, không tự reask. |

| Event / command logic | Quan hệ với C04 | Ghi chú |
|---|---|---|
| `VerificationRequired` | Consume từ C02 qua C10 | Task mới/đổi; kiểm binding hiện hành trước khi hỏi |
| `FindingsPublished` / `FindingChanged` | C10 gọi `C04.evaluate_trigger` nếu ảnh hưởng câu hỏi hiện hữu | `NoChange`/retire theo guard; không reask. C06 xử lý lifecycle và C11 kiểm approval version. |
| `HumanQuestion` | Consume output C03 qua C10 | Không đặt tên event L1 mới; C03 không bắt buộc |
| `VerificationAnswer`, sửa/rút, timeout | Consume từ C13/C10 | Capabilities logic **[OPEN]**; không phải Approval/Consent Requests |
| `HumanDecisionRecorded` | Produce intent của C04; phát sau commit C09/C10 | Decision mới về attestation, abstain/unresolved, sửa/rút hoặc ghi nhận nộp chứng từ; C02 đánh giá lại, không ghi thẳng financial truth |
| `DataSnapshotReady`, `OutcomeVerified` | Không produce, không được route trực tiếp; tác động tới câu hỏi chỉ đến gián tiếp qua release C02 (`FindingsPublished`/`FindingChanged`) (V4-05) | C01 phát hành snapshot; C02 phát hành `OutcomeEvaluation`. Resume chứng từ đính kèm vẫn theo exact evidence ref riêng; chỉ `VerificationRequired` mở episode. “Đã xử lý” không đủ phát outcome |

**Output contract:** mỗi decision có merchant, task/release binding, question/revision, nguồn, timestamps, lineage và reason/provenance. Event chỉ mang refs có scope và revision, không raw PII; dedup theo transition đã commit. Khi có conflict, projection gửi dấu tranh chấp cho C02 và ngừng cung cấp các attestation đó như giá trị hiện hành; history vẫn giữ để review. C09 Z4b giữ `human_confirmed` cho attestation; output máy tạo vì hết hạn không gắn nhãn này như một fact người xác nhận.

### 7.2 Verification khác Approval

| Quyết định | Code | AI | Human |
|---|---|---|---|
| Hỏi và ghi phản hồi | C04 kiểm cấu trúc/lineage, C11 kiểm quyền, C09/C10 commit | C03 chỉ đề xuất câu hỏi/evidence, không trả lời thay | Owner/Accountant có quyền cung cấp, sửa hoặc rút lời khai đúng phạm vi |
| Kết luận tài chính | C02 xác lập Finding/Obligation/OutcomeEvaluation | Đề xuất, không công bố | Bổ sung chứng từ, không tự đổi mức `record_backed` |
| Cho phép hành động | C11 ghi `ApprovalRecord`; C06 kiểm đủ duyệt đúng version trước handoff | Không phê duyệt | Người có danh tính duyệt phương án/version theo quyền; thực thi ngoài Finora sau khi đủ duyệt |

Hai `Attestation` không phải hai `ApprovalRecord` và approval không chứng minh tiền đã về. Quy tắc duyệt duy nhất ở C11 §4 S03; consent mục đích khác do C11 quản lý riêng.

## 8. Integrity, Safety & Failure Handling

| Failure mode | Hành vi và cơ sở phục hồi |
|---|---|
| Cross-merchant ref, assignment chuyển tiếp, quyền bị thu hồi | Fail closed ở view/command/handoff/commit; không lộ tồn tại chéo tenant. Consume quyền C11; không giao lại ngoài scope |
| AI offline, hint không có ref hoặc dẫn dắt | Dùng task C02 và template `fallback_deterministic` nếu đủ; nếu không giữ chưa giải. Không làm mất release đã công bố |
| Không có người có quyền, từ chối, không biết, không phản hồi | Lý do tách biệt (`no_eligible_responder`, `declined`, `unknown`, `no_response`); không auto-confirm |
| Lời khai mâu thuẫn hoặc xung đột record | Giữ lineage, không last-write-wins; gửi unresolved cho C02, không sửa record; hỏi thêm có mục tiêu nếu còn căn cứ |
| Stale version, commit race hoặc mất ACK | Refresh hoặc đọc lại rồi revalidate; tra receipt khi mất ACK. Không emit trước commit hoặc nhân đôi event |
| Chứng từ lỗi, receipt không rõ, chưa có snapshot | Không báo đã kiểm chứng. Kiểm receipt, retry có giới hạn; giữ pending/unresolved nếu thiếu evidence khác |
| C09/C10 lỗi, C11 không khả dụng, policy xung đột | Không nới quyền hay báo “đã ghi nhận” khi chưa có receipt. Giữ release đã công bố có thời điểm; retry/review đúng cổng |
| Rút lời khai sau khi có plan | Ghi transition, yêu cầu đánh giá lại; downstream xử lý dependency/version đúng authority; C04 không thu hồi hoặc cấp lại approval |
| Thiếu approver hoặc chưa có outcome | Không hạ chuẩn handoff; giữ pending ở component sở hữu. Không hiện “đã hoàn tiền/thu hồi/sửa sổ” từ lời khai |

**MVP (§16):** hỏi/trả lời trong C13; timeout/recheck có thể tick bằng command mô phỏng có nhãn, không bắt buộc scheduler. Scope ở view, truy vấn, handoff, log và export; che PII theo C11 và design system. C13 hiển thị trạng thái có chữ, support bàn phím và tách nút xác minh khỏi nút duyệt.

## 9. Design rationale & alternatives

| Quyết định [DESIGN] | Thay thế đã cân nhắc | Lý do và giới hạn |
|---|---|---|
| Hỏi một mệnh đề bằng template có version | Chat tự do, checklist cho mọi đơn | Kiểm đúng field và tránh dẫn dắt; taxonomy chưa phủ thì giữ unresolved |
| Tách lời khai, chứng từ và kết luận | Tăng confidence chung sau khi người dùng bấm Có | Provenance kiểm toán được; câu trả lời không thay thế record/predicate |
| Dedup theo sự kiện, gom hiển thị theo principal | Similarity theo text hoặc gom theo mã đơn | Giảm lượt hỏi không mất ngữ nghĩa; tránh nhân bản khi task gốc thay đổi |
| Append-only và conflict explicit | Update-in-place, ưu tiên Owner tuyệt đối hoặc bỏ phiếu | Giữ lịch sử, sửa/rút có kiểm soát; chưa giải là kết quả hợp lệ |
| Re-evaluation qua C10/C02 | Ghi thẳng Finding từ C04 để UI phản hồi nhanh | Có thể hiện receipt sau commit; kết luận vẫn cần engine và phiên bản nhất quán |
| Consume quyền/policy có phiên bản | Hard-code người nhận, hoặc Accountant luôn có quyền | Mở rộng vai theo overview §14 mà không tạo hệ thống phân quyền thứ hai |

## 10. Validation & acceptance strategy

### 10.1 Kiểm độc lập, invariant và governance

| Nhóm | Fixture / phép đo | Tiêu chí nghiệm thu đề xuất |
|---|---|---|
| Admission và fallback | Task trực tiếp; escalation có/không ref; AI unavailable; task cũ hoặc scope batch | 100% fixture khớp expected behavior; không sinh task/finding thay C02; fallback có nhãn |
| Dedup và grouping | Cùng fact qua hai đường; hai đơn cùng tiền/ngày; quyền khác; đảo thứ tự dispatch | Một câu mỗi dedup group hợp lệ; 0 gộp sai; reorder không đổi membership/priority cùng inputs |
| Version và hiệu lực | Hai đáp án trái nhau, sửa đúng revision, rút, stale form, late answer, response–timeout race | 0 ghi đè im lặng; 0 tái kích hoạt attestation đã vô hiệu; timeout/unknown không mang khẳng định tài chính |
| Handoff và provenance | Lời khai kèm ảnh tự tạo, upload lỗi/trùng, record C01, ticket đóng, C02 reject predicate | 0 trường hợp C04 xuất `record_backed`; chỉ C02 công bố nếu có đủ chứng cứ |
| Scope | Cross-merchant, Accountant bị revoke, PII trong file/ghi chú, replay user khác | 0 đọc/ghi/export trái quyền; từ chối có mã an toàn và trace đúng scope |
| Approval và consent | Attestation xong chưa duyệt; đúng/trên 1.000.000 VND; sửa sổ dưới ngưỡng; cùng người duyệt hai lần; plan đổi version | 0 bypass C11/C06; đúng số người/version; không tạo consent hoặc action từ verification |
| Retry và convergence | Duplicate command/event, mất ACK, phản hồi đồng thời, gap không đổi sau re-run | Một commit/event logic mỗi transition; không hỏi lặp trên input không đổi; không mutate release đã commit |
| UX | Owner/Accountant đọc và diễn giải lại; kiểm phím, masking và nhãn | Mọi câu có đối tượng, lý do và “Không biết”; không có nút xác minh mang nghĩa duyệt/thực thi |

### 10.2 BTC acceptance và đánh giá so baseline

| Case / nguồn | Kỳ vọng tích hợp, không phải luật đặc biệt |
|---|---|
| **[BTC]** §7, `ORD-00047` — COD; **[DATA]** `SAMPLE-08` | Nếu có gap, hỏi biên nhận/mã nộp COD; “đã chuyển” không chứng minh tiền nhận. Không ép hỏi nếu release đủ record |
| **[BTC]** §7, `ORD-00373` — customer money; **[DATA]** `SAMPLE-10` | Nếu cần hỏi về hoàn tiền, phân biệt giao dịch thu với chứng từ hoàn; attestation không đóng Obligation, không mở handoff |
| **[BTC]** §7, `ORD-02186` — no loss, no chase; **[DATA]** `SAMPLE-02` | Khi C02 xác định còn trong hạn và không có gap, không hỏi và không tạo yêu cầu truy thu |
| **[BTC]** §7, ca đội chọn và views MCH-018/MCH-011; **[DATA]** `SAMPLE-07/09/18`, `ops_tickets.csv` | Fixture có nhãn cho tham chiếu mơ hồ, báo đã hoàn/đã thu nhưng thiếu record hoặc ticket đã đóng; kiểm visibility theo merchant |
| **[DATA]** 50 practice rows | Tham chiếu net/ngày payout cho C02 ở `as_of` sandbox; ô trống không phải 0/false, không phải ground truth lời người |

- **Baseline [DESIGN]:** manual-review queue cố định, một câu/lượt cho mỗi task đủ quyền, không gộp. Dùng cùng gaps, quyền, chứng từ, timeout và phản hồi mô phỏng. Đo riêng C04 khi giữ input C03 cố định; so có/không C03 với cùng C04 mới đo giá trị C03 end-to-end.
- **Metrics:** số câu và số lượt trên merchant/nhóm gap, tỷ lệ hỏi trùng, tỷ lệ phản hồi hữu dụng qua C02, false confirmation trên fixture có nhãn, abstain/unresolved theo reason, thời gian và công sức trả lời. Báo coverage riêng; tỷ lệ trả lời không phải accuracy.
- **Gates đề xuất:** fixture gap trùng giảm ít nhất một câu so baseline; fixture gap không trùng giữ đủ mệnh đề và không tăng false confirmation; 0 vi phạm scope/provenance/approval trong fixtures đánh dấu. Chốt mục tiêu tổng thể sau review UX, không suy rộng từ sandbox.

**Fixture tích hợp cần đạt:** C04 trực tiếp không có hint; C03 fallback giữ binding; timeout–submit cạnh tranh cùng revision; attachment commit đến trước/sau answer và evidence-only không phát snapshot giả; withdrawn/contested loại khỏi effective inputs nhưng còn history.

### Tình huống nghiệm thu bổ sung · vNext

Kế toán gửi tệp trước khi biết nguyên nhân, chủ xác nhận riêng một ngoại lệ. Không sinh lời khai giả khi chỉ nhận tệp. Lần sau không mặc định lặp ngoại lệ. Khi người cũ rút xác nhận, hiển thị phần nhu cầu cần xác minh lại cho người mới, không xóa quyết định lịch sử.

Chủ xác nhận qua lời kể “hãng thường giữ K9”, không có phụ lục. C04 lưu lời khai, không kích hoạt điều khoản hay đổi nghĩa vụ. Khi nhận bản ký chỉ áp dụng cho Bình, câu hỏi của An vẫn mở và người chỉ có quyền tại An không thấy nội dung của Bình.

## 11. L3 Design Roadmap & Implementation Handoff

| Thứ tự | Đặc tả cần viết | Nội dung và dependency |
|---|---|---|
| 1 | Task binding & revision protocol | Mapping C02/C03, semantic equivalence, current/historical, ref currency; đồng bộ C02/C03/C09/C10 |
| 2 | Permission, routing & view | Ma trận quyền, masking, giao lại và vòng đời trên C13; phụ thuộc C11/C12/C13 |
| 3 | Question catalogue & queue | Templates, option types, dedup/grouping, priority và bounded reminders; phụ thuộc 1–2 |
| 4 | Provenance & document intake | Typed schema, receipt, attachment scope/retention, liên kết C01 `SourceRef`; phụ thuộc 1–2 |
| 5 | Decision transitions & publication | Conflict/withdrawal/timeout, idempotency, `PublicationUnit`, effective view và event/recheck; phụ thuộc 1, 3–4 |
| 6 | Fixtures, UX & E2E acceptance | Golden event/decision traces, fixtures độc lập, BTC, governance và baseline. Thiết kế fixtures từ bước 1, chạy tích hợp sau bước 5 |

Không freeze schema, framework, DB, transport hoặc tham số timeout trước review. Handoff ghi rõ authority của từng guard và hành vi khi dependency vắng mặt.

## 12. Open decisions & cross-component sync

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** Thông tin hãng báo đã chuyển do kế toán ghi nhận có thể chặn bản nháp đòi tiền cũ. Chỉ dữ liệu chứng từ sau đối soát mới xác lập tiền đã nhận.

| ID | [OPEN] — Quyết định/hợp đồng cần review | Đồng bộ |
|---|---|---|
| O04-01 | **[DESIGN]** (chốt theo integration review M01 / OI-03) Binding do C10 dựng từ task/version C02; không effective hóa attestation bị rút/tranh chấp. | C02 S05/S07, C09, C10 |
| O04-02 | **[DESIGN]** (chốt theo integration review M02 / OI-03) Hint `HumanQuestion` tùy chọn; C04 phát hành bản `VerificationQuestion` riêng. | C03, C10 |
| O04-03 | **[DESIGN]** (chốt theo integration review M06 / OI-03) C01 receipt/ref qua C10, không đợi snapshot mới; C11 kiểm quyền link và revoke. | C01, C10, C11 |
| O04-04 | **[DESIGN]** (chốt theo integration review M02 / OI-03) Question immutable/current pointer ở Z4b. Dedupe fact chung; service timeout output không gắn `human_confirmed`. | C09, C10, C11 |
| O04-05 | **[DESIGN]** (chốt theo integration review M02 / OI-03 / OI-12) Submit–timeout theo trusted receipt và revision, budget ledger C10; late commit bị fence. | C09, C10, C13 |
| O04-06 | **[DESIGN]** (chốt theo integration review G03 / G10 / V3-02) Exact evidence ref theo S04, resume/retire theo bảng §7 (đầu mối G03); purpose/assignment và allowlist fact/attachment theo C11 §5. | Fixture chung: attachment trước/sau answer, timeout–submit, withdrawal, gap hết hiệu lực không task mới. C01/C02/C03/C10/C11/C13. |
| O04-07 | **[DESIGN]** (chốt theo integration review G11) Dùng operating profile C10 §5; không hỏi lại cùng gap. [OPEN] Template taxonomy và presentation reminder/reassign. | C10, C12, C13 |
| O04-08 | Scoped view và commands C13: mask, receipt, từ chối, sửa/rút và refresh khi stale; không hiện “đã kiểm chứng” khi chỉ mới nhận | C13, C10, C11 |
| O04-09 | C05 consume Finding/Obligation từ C02; gap chưa xác minh chỉ chuẩn bị bổ sung evidence khi phù hợp. C06 nhận thay đổi từ C02 và kiểm approval version qua C11, không nhận `HumanDecisionRecorded` làm lệnh hành động/handoff | C05, C06, C02, C10, C11 |

**Trước freeze:** C02/C03 chốt nghĩa đầu vào; C01 chốt chứng từ; C09/C10 chốt projection và sequencing; C11/C12 chốt quyền/policy cho C13. C05/C06 rà ranh giới `HumanDecisionRecorded` với action, Approval và `OutcomeVerified`. Không có interface riêng với C07/C08.

### Thay đổi theo integration review

- M01 — Consume binding chung và material task version.
- M02 — Author `VerificationQuestion` Z4b với current pointer và guard submit.
- M06 — Resume answer bằng committed evidence ref không cần snapshot.
- OI-03 — Tách typed answer, decision, evidence và effective attestations.
- OI-11 — Áp dụng role/purpose và mask của C11.
- OI-12 — Phân xử timeout, retry và reopen theo ledger C10.
- B01 — Dẫn gate C11 và tách attestation với approval.

Lần 2:

- M01 — Dùng exact binding và không retarget khi evidence đến lệch thứ tự.
- M02 — Giữ `VerificationQuestion` Z4b độc lập với `HumanQuestion`.
- G03 — Ghim exact attachment cho typed answer, giữ withdraw và timeout guard.
- G10 — Dùng allowlist và retention C11.
- G11 — Dùng deadline/tick/ledger chung của C10.

Lần 3:

- M01 — Giữ exact `VerificationTaskBinding` trong recheck và submit.
- M02 — Cập nhật revision hiện hữu của `VerificationQuestion` ở Z4b, không biến hint thành câu hỏi.
- V3-02 — Thêm route guard `evaluate_trigger`, `NoChange`/retire và cấm reask.
- G03 — Gom bảng predicate và fixture attachment, timeout, withdrawal, retire.
- G10 — Tham chiếu quyền/assignment và allowlist C11.
- G11 — Dùng deadline/reminder theo operating profile C10.

**Lần 4 (freeze 12/12/2026):** 
- V4-05 — `DataSnapshotReady` không route trực tiếp tới C04; câu hỏi chỉ recheck gián tiếp qua release C02.

### Sửa đổi 13/12/2026 — vai trò người dùng và C14

- Vai trò: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định (overview v1.2 §2). Không đổi hợp đồng khác của file này.
- A03.2: routing mặc định theo vai trò mới.
- `VerificationAnswer` thêm cờ `save_as_knowledge`; C14 đọc `HumanDecisionRecorded` và tạo candidate. Cờ không đổi giá trị bằng chứng của câu trả lời.

### Sửa đổi 15/12/2026 · vNext

[INV-03 và MEM-02 · Xác nhận có giới hạn](#verification-vnext) · Đồng bộ xác minh theo mệnh đề với C03 và C02, tách ý định lưu vào C14 khỏi phê duyệt phương án C05 và tiếp nhận việc C06.

**Policy Agent · vNext 15/12/2026.** §4 và §10 tách xác nhận chứng từ tại C04 khỏi thẩm quyền phê duyệt và công bố tại C12.

## 13. Sources & review limitations

- `CLAUDE.md`; `finora-system-overview.md` §2, §5–6, §9–12, §14–18: product scope, contracts, ownership, events, governance, MVP và acceptance.
- `docs/components/c02-financial-intelligence.md` §4 S05/S07, §5–8: verification controls, `SourceRef`, release/outcome và event intents. `docs/components/c09-shared-state.md` §2–3, §5–7: Z4b, scoped reads và publication.
- **[BTC]** `H4B S1_Round 2_Topic 2_Case.md` §3, §5, §6.2–6.4, §7, Part C và Appendix C: users, rules, MVP, demo, reliability/UX và quy trình tham chiếu.
- **[DATA]** `H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/`: `README.md`, `FOR_TEAMS.md`, `docs/data-dictionary.md`, `docs/reconciliation-rules.md`, `reference/root_causes.csv`, `samples/worked_examples.md`, `practice_set/README.md`. `default_owner` là gợi ý nghiệp vụ, không là quyền; ticket là dấu vết quy trình, không chứng minh tiền đã về.
- `docs/design/design-system.md` §5–7: trạng thái có chữ, giọng chủ shop, động từ đúng việc, bàn phím và masking.
- Chưa có ground truth đầy đủ cho lời người trả lời trong BTC; chưa chạy tests/benchmark nghiệp vụ, chưa xác nhận hiệu quả production. Fixture bổ sung phải gắn nhãn mô phỏng; không suy diễn adoption hay accuracy từ độ bao phủ dataset.
