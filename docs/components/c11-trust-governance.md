# C11 — Trust & Governance

**Finora · Hack4Biz S1 · Round 2 · Topic 2**
**Version:** 1.4 · 13/12/2026 — L2 freeze + sửa đổi vai trò và C14 (§12)
**Level:** L2 — Component Architecture
**Status:** Đã chốt L2 (freeze 12/12/2026) theo integration review lần 1–4; chưa triển khai, chưa nghiệm thu bằng fixture liên component.
**Parent:** `finora-system-overview.md` (§5, §9–§12, §14–§18); `c02-financial-intelligence.md` (§5–§8, hợp đồng facts, verification và outcome).

## 0. Phạm vi tài liệu

Tài liệu đặc tả cách C11 quyết định **ai được làm gì, trên dữ liệu nào, vì mục đích gì, và đối với phiên bản nào**. Control áp dụng xuyên suốt Understand → Resolve → Prevention & Improvement; không phải một dashboard hay một agent mới.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora và các component | Ai nắm quyền quyết định và đâu là ranh giới thực thi? |
| **L2 — Component Architecture** | **C11 và các subsystem** | **Các cổng kiểm phối hợp, bind quyết định và lưu vết như thế nào?** |
| L3 — Subsystem & Algorithm Design | Policy evaluation, state machine, test vectors | Cách biểu diễn luật, khóa đồng thời, che dữ liệu và kiểm từng predicate? |
| L4 — Implementation | Code, schema, tests | Hiện thực và kiểm chứng bằng giao diện, hạ tầng nào? |

- **[BTC]**: Ràng buộc đề bài; với C11 trọng tâm là Case §6.4. Nếu có clarification chính thức thì đối chiếu trước freeze.
- **[DATA]**: Quy ước, ví dụ hoặc trường quan sát được trong sandbox; không cấp quyền và không thay luật BTC.
- **[DESIGN]**: Đề xuất kiến trúc của đội, chưa nghiệm thu.
- **[OPEN]**: Quyết định hoặc hợp đồng cần đồng bộ trước freeze.
- **[PROBE]**: Quan sát sơ bộ, không thay test tái lập; tài liệu này không báo kết quả probe.

## 1. Component Overview

### 1.1 Goal

1. Principal hiện tại được xem, xác minh, duyệt hay xuất **chính xác phần dữ liệu nào** của merchant?
2. Bản AI đề xuất có đúng schema, đúng chứng cứ/số liệu, đúng quyền và khả thi theo chính sách không?
3. Action cụ thể cần ai duyệt, đã đủ người độc lập chưa, và các quyết định còn áp dụng được không?
4. Finora có được dùng doanh thu đã xác minh cho mục đích yêu cầu không? Thu hồi có ngăn việc dùng tiếp không?
5. Có thể truy ngược từ outcome tới đúng finding, chứng từ, bản phương án và người đã duyệt mà không lộ PII không?

### 1.2 Responsibility & boundary

| Trong C11 | Ngoài C11 |
|---|---|
| Quyết định quyền theo danh tính, role assignment, merchant scope, operation, purpose và đối tượng | Authenticator và provisioning production chưa chốt; C13 không tự cấp quyền. |
| Kiểm đầu ra AI và quyền dùng tool; trả `ValidationDecision` | C02 xác lập facts, `Obligation` và đánh giá chứng cứ; C05 chọn hành động; C08 kiểm/tính kịch bản. |
| Ghi quyết định người duyệt và kiểm điều kiện handoff | C06 sở hữu case, `ActionStatus`, handoff và outcome; người có thẩm quyền thực thi ngoài Finora. |
| Ghi consent, kiểm mục đích sử dụng và bảo vệ PII | Không cấp tín dụng, gửi claim, xuất dữ liệu tự động cho đối tác, hoàn tiền, ghi sổ hay xóa nợ. |
| Phát hành artifacts trong Approval / Consent / Audit theo C09 Z9 | Không sửa `NormalizedDataSnapshot`, `FinancialStateRelease`, verification Z4, `ResolutionPlan`/`ResolutionCase`, kế hoạch, kịch bản và quyết định ở Z7, `MerchantContext` hay `PolicySnapshot`. |

Kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định; hai UI theo C13 §1.4 (overview v1.2 §2); người duyệt được giao từ đường dẫn review chỉ nhận lát cắt được giao; không có Bank Console trong MVP (overview §2, §15).

### 1.3 Design principles

- **Deny by default:** thiếu danh tính, scope, purpose, version hoặc policy hợp lệ thì không cấp quyền tương ứng.
- **Bind exact intent:** duyệt cho đối tượng bất biến đã được xem; không dùng role, tên hiển thị hoặc trạng thái UI làm chứng cứ duyệt.
- **Evidence over fluency:** kiểm bằng facts/simulation do owner phát hành; schema đúng không bảo đảm nội dung đúng.
- **Separate checkpoints:** xác minh sự kiện, validation bản nháp, chọn kế hoạch, consent và duyệt là các quyết định khác nhau.
- **Defense in depth:** kiểm nơi dùng dữ liệu và nơi commit; che trước khi chuyển dữ liệu qua trust boundary, không chỉ che trên màn hình.
- **No execution authority:** đủ duyệt cho phép xem/bàn giao gói đúng bản, không cấp credential thực thi hoặc chứng minh đã xử lý.

## 2. Component context

```mermaid
flowchart LR
    H["Owner / Accountant / Second Approver"] --> UX["C13 Merchant Experience"]
    UX --> ORC["C10 Workflow Orchestrator"]
    ORC --> GOV["C11 Trust & Governance"]
    CAT["C12 PolicySnapshot và AllowedCapabilities"] --> GOV
    AG["C03 / C05 / C07: proposals và tool requests"] --> GOV
    F["C02 FinancialStateRelease và C08 ScenarioResult"] --> GOV
    VERIFY["C04 Human Verification"] <-->|"Kiểm quyền và ref xác nhận"| GOV
    GOV <-->|"Scoped reads và publication Z9"| SS["C09 Shared State"]
    GOV -->|"ValidationDecision và ApprovalRecord"| LC["C06 Resolution Lifecycle"]
    LC -->|"Handoff và outcome refs"| GOV
    LC -->|"Bàn giao đúng bản, không thực thi"| EXT["Người có quyền xử lý ngoài Finora"]
```

| Hướng | Component | Hợp đồng và giới hạn |
|---|---|---|
| In | C01 | Consume `NormalizedDataSnapshot`, `CoverageReport` và source refs [OPEN]; không suy scope từ nội dung CSV hay tái chuẩn hóa nguồn. |
| In | C02 | Consume `FinancialStateRelease`, `Finding`, `Obligation`, `VerificationTask`, `OutcomeEvaluation`; kiểm ref, status, basis, amount và `release_id`, không chạy lại đối soát. |
| In / gate | C03, C04 | Consume `EvidenceProposal`, `InvestigationResult`/`HumanQuestion`; kiểm nguồn và quyền của `HumanDecision`/`Attestation`; C02 mới quyết tác động tới facts. |
| In / gate | C05, C06 | Consume `ResolutionPlan`, `EvidencePackage`, `FollowUpProposal` của C05; C06 consume kết quả C11 và cung cấp plan binding, handoff/outcome refs cho audit. |
| In / gate | C07, C08 | Consume `StrategyRecommendation`, `ImprovementPlan` và `ScenarioRequest` từ C07, consume `ScenarioResult`/validity và assumptions từ C08; không coi scenario là số tiền đã có. |
| In / out | C09, C10 | Consume scoped view/lineage và kiểm điều kiện commit của C09; phát hành Z9. C10 route command/event, retry và invalidation; không quyết quyền. |
| In | C12 | Consume `PolicySnapshot`, `AllowedCapabilities`, có hiệu lực và phạm vi; C11 thực thi kiểm soát, không sửa catalog. |
| In / out | C13 | Consume `Approval/Consent Requests`, `Merchant Commands`; trả projection đã lọc và reason code. UI không làm cổng duyệt duy nhất. |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

Scope bảo vệ **đối tượng**; privacy bảo vệ **trường dữ liệu và đích sử dụng**; consent bảo vệ **mục đích sử dụng tiếp**. Ba điều kiện này độc lập: quyền xem một gói chứng cứ không kéo theo quyền xuất gói, và consent không cấp role.

Validation kiểm **đề xuất có thể dùng làm gì**; approval kiểm **ai đồng ý cho phép action của phiên bản nào**. Audit giữ bằng chứng về các quyết định đó, không thay financial lineage hoặc tính lại workflow state.

### 3.2 Architecture overview

```mermaid
flowchart TB
    REQ["Request, principal và scoped refs"] --> AUTH["S01 Authorization & Tool Gate"]
    POL["PolicySnapshot và các revision hiện hành"] --> AUTH
    AUTH --> PUR["S04 Purpose & Consent"]
    PUR --> PRIV["S05 PII Protection"]
    PRIV --> VAL["S02 AI Output Validation"]
    VAL --> APR["S03 Version-bound Approval"]
    POL --> VAL
    POL --> APR
    AUTH --> APR
    AUTH --> AUD["S06 Audit & Decision Publication"]
    VAL --> AUD
    APR --> AUD
    PUR --> AUD
    PRIV --> AUD
    AUD --> COM["C09: ghi quyết định Z9 và guards"]
```

Đây là quan hệ logic, không phải pipeline bắt buộc gọi đủ sáu bước. Đọc thông thường không qua approval; duyệt một draft tất định vẫn cần validation tương ứng. Policy hoặc purpose không xác định không được bỏ qua để đi tiếp.

### 3.3 Ownership & interaction contracts

| Subsystem | Input | Output & authority | Không làm |
|---|---|---|---|
| S01 | Principal, assignment, scope, operation, resource, capability | `AccessDecision` giới hạn theo request; quyết quyền tool | Không cấp role từ prompt hoặc URL. |
| S02 | Candidate, engine/scenario refs, policy, access | `ValidationDecision`: hợp lệ, cần bổ sung hoặc từ chối | Không sửa `Finding`, sinh `Obligation` hoặc sửa scenario. |
| S03 | Bản đã validate, human command, policy và current refs | `ApprovalRecord` và kết luận đủ duyệt cho exact action | Không sở hữu case, không tự duyệt/thực thi. |
| S04 | Purpose, scope, requested dataset/use, consent command | `ConsentRecord` và quyết định cho lần dùng | Không cấp khoản vay hoặc tạo quyền truy cập. |
| S05 | Scoped projection, sink, privacy policy | View/bundle tối thiểu hoặc block; audit chỉ có metadata an toàn | Không sửa snapshot gốc hoặc công bố bản thô. |
| S06 | Decisions, refs, actor, correlation, lineage | `AuditTrail` và candidate publication Z9 | Không ghi state C02/C06 hoặc xác nhận outcome. |

## 4. Subsystem & Algorithm Strategy

Các signature và reason code bên dưới là khái niệm [DESIGN]; không chốt stack, endpoint hoặc transport.

### S01 — Authorization & Tool Gate

**Vấn đề.** Đúng role nhưng sai merchant, sai case hoặc sai purpose vẫn là truy cập trái phép. Principal người, workload và AI task không thể dùng thay nhau.

| Algorithm ID | Phương pháp và đầu ra |
|---|---|
| A01.1 | Resolve danh tính ở phía hệ thống. Assignment ràng buộc `person_id`, role, tenant/merchant, phạm vi đối tượng/operation, hiệu lực và revision. C11 kiểm principal đang dùng có assignment hợp lệ; `display_name` chỉ để trình bày. |
| A01.2 | Giao scope đơn cho mỗi request/task. Buộc scope nhất quán giữa context đã xác thực, assignment, ref, từng record/join, projection và CAS guard. Lọc tại query/storage trước khi tổng hợp; cache/index/cursor mang scope và purpose, không dùng chung kết quả ngoài quyền. |
| A01.3 | Tại UI chỉ hiện view đã lọc; tại API kiểm mọi request; tại query và C09 kiểm lại trước đọc/ghi, kể cả history, lineage, search, aggregate và error. Export/đường tải kiểm người nhận, purpose, masking và revision hiện hành tại lần tải, không dùng link như quyền. |
| A01.4 | Tool capability là giao của scope task, quyền principal khởi tạo đã ủy quyền, operation của workload và `AllowedCapabilities` hiện hành. Kiểm allowlist tool + schema args + refs + purpose trước gọi; lọc response trước đưa vào model. Không có tool thực thi tài chính, cấp quyền, approval/consent hoặc truy cập dữ liệu thô tùy ý. |
| A01.5 | Command tri thức C14 (`ConfirmKnowledge`, `RejectKnowledge`, `AddBusinessNote`, `EscalateAlert`) chỉ nhận từ principal người có assignment trên merchant. Mặc định: kế toán xác nhận tri thức nghiệp vụ và báo cảnh báo; chủ doanh nghiệp xác nhận tri thức bối cảnh. Principal AI/workload không gửi được. Mỗi lần xác nhận/bác ghi `AuditTrail`. |

**Edge cases.** Một người có nhiều role vẫn chỉ một danh tính; đổi merchant phải resolve assignment mới. Thiếu scope, scope lẫn nhau, role hết hạn, tool ngoài task hoặc quyền thu hồi giữa các vòng đều chặn; response không xác nhận tài nguyên merchant khác có tồn tại. Service principal có thể route/commit đúng owner, không thể đóng vai người duyệt.

**Đã cân nhắc.** RBAC đơn thuần không đủ ở lookup theo ID hoặc export; dùng role kết hợp scope, object, purpose và policy revision. **[OPEN]** Onboarding/thu hồi assignment, liên kết nhiều account về một người, enforcement với cache và credential ngắn hạn (O01, O05).

### S02 — AI Output Validation

**Vấn đề.** Bản nháp có thể đúng cú pháp nhưng trích sai chứng từ, nhầm số tiền khách phải hoàn với net payout hoặc dùng kết quả giả định như vận hành thực tế.

| Algorithm ID | Phương pháp và đầu ra |
|---|---|
| A02.1 | Parse schema theo loại/version: required fields, enum, kiểu đơn vị, refs, giới hạn kích thước và trạng thái không chắc chắn. Bản lỗi không qua publish; free text được coi là dữ liệu, không đổi quyền hoặc policy. |
| A02.2 | Resolve evidence theo quyền, kiểm merchant, `finding_key`/version, `release_id` và provenance. Claim định lượng phải khớp đúng field có thẩm quyền cùng currency, basis, sign, kỳ và mức xác minh, không chỉ trùng số. Đối với C05, action amount có thể là phần hợp lệ theo policy và giới hạn nghiệp vụ do owner cung cấp; không lấy aggregate exposure làm amount mặc định. |
| A02.3 | Kiểm điều kiện action/strategy, scope, destination, deadline, tiền khách, amount còn hợp lệ, ảnh hưởng sổ và policy version. C02 kiểm giá trị chứng cứ của C03/C04; C08 kiểm validity và số liệu giả định của C07; C11 không nâng proposal hoặc attestation thành fact. |
| A02.4 | Bind kết quả theo validation kind, candidate digest, input refs/versions, policy, validator version. Dùng field có nguồn để render số/đích/hiệu lực; nội dung tự do không kiểm được thì tách thành draft cần review, không cho dùng làm nội dung handoff. |

**Edge cases.** Proposal điều tra có thể chứa giả thuyết nếu phân loại rõ, không cần giả làm fact mới. Không quote được nguồn, partial coverage, amount vượt giới hạn, claim “đã hoàn” khi chỉ có handoff hoặc assumption không gắn nhãn → review/chặn theo loại, không sửa số tự động để cho qua.

**Đã cân nhắc.** Schema-only bỏ lọt sai nghiệp vụ; model-as-judge không quyết gate. Dùng deterministic checks kết hợp verifier đúng owner, chuyển phần chưa chứng minh sang người xem. **[OPEN]** Schema, semantic checks theo action family và eligibility partial (O02); grouped amount theo S03.

### S03 — Version-bound Approval

**Vấn đề.** “Đã duyệt” chỉ có nghĩa khi biết người thật nào duyệt action gì, số tiền và package nào, và các đầu vào còn hiệu lực không.

| Action đã kiểm loại và phạm vi | Số người duyệt tối thiểu | Nguồn |
|---|---:|---|
| `no_action`: chỉ theo dõi/chờ/xác minh, không có action nghiệp vụ | Không áp dụng; không tạo `ApprovalRecord` | [BTC] Overview §11; Case §7 |
| Action không đổi sổ, số tiền đã kiểm ≤ 1.000.000 VND | 1 người có tên và đúng quyền | [BTC] Case §6.4; đúng ngưỡng không kích hoạt dual approval |
| Action không đổi sổ và > 1.000.000 VND | 2 người có tên, danh tính khác nhau và đúng quyền | [BTC] Case §6.4 |
| Bất kỳ thay đổi sổ sách, kể cả không dịch chuyển tiền hoặc 0 VND | 2 người có tên, danh tính khác nhau và đúng quyền | [BTC] Case §6.4 |
| `non_monetary` đã validate, `book_effect` không đổi sổ | 1 người có tên và đúng quyền; amount trình bày là `not_applicable` | [DESIGN] (chốt theo integration review V3-01) |
| `non_monetary` đã validate, `book_effect` đổi sổ | 2 người có tên, danh tính khác nhau và đúng quyền; amount trình bày là `not_applicable` | [BTC] Case §6.4; [DESIGN] (chốt theo integration review V3-01) |
| `unknown`: loại action, amount/basis cần dùng, evidence/scope hoặc `book_effect` chưa xác định | Chặn trình duyệt/bàn giao đến khi xác định; không dùng 0, `not_applicable` hoặc `no_action` thay unknown | [DESIGN] |

**[DESIGN]** (chốt theo integration review B01 / OI-07 / N06 / V3-01) Đây là định nghĩa duy nhất của đơn vị xét duyệt. Một yêu cầu nghiệp vụ gửi cùng đích và phạm vi không thể thực hiện/tách độc lập là một action kinh tế. C11 kiểm `action_group` và `approval_manifest[]` theo C05 §5/C12 §4. Với `monetary`: resolve exact `obligation_ref` và allocation/slice nếu partial; tính lại `amount`/`money_basis` từ refs đã kiểm, đối chiếu `book_effect` và `line_id`; reject dòng thiếu provenance, không kiểm được partial, slices chồng nhau hoặc basis/currency không tương thích. Cộng độ lớn các dòng tiền duy nhất cùng currency/basis tương thích, không bù trừ, không đếm trùng, không tách để né ngưỡng; hai dòng 600.000 VND cùng yêu cầu không thể tách là 1.200.000 VND. Ngưỡng dùng độ lớn VND được kiểm, không dùng số signed/UI rounding.

Với `non_monetary`: resolve exact `subject_refs[]`/`evidence_refs[]`, kiểm `line_id`, eligibility và `book_effect` theo descriptor; không bắt buộc `obligation_ref`, không gán amount/basis giả và không đưa vào phép cộng tiền. Công nhận `not_applicable` ở kết quả gate chỉ khi action hoàn toàn phi tiền tệ đã validate. Nếu action có cả hai loại dòng, cộng dòng tiền và áp effect của toàn action: bất kỳ dòng đổi sổ kích hoạt floor đổi sổ. Chỉ action thật sự độc lập được xét riêng; chỉ giao cả hồ sơ khi mọi action đủ duyệt. Assignment xử lý theo từng slot bên dưới.

**[DESIGN]** (chốt theo integration review N07 / G07) C11 trả `GateDecision` gồm binding/revision, trạng thái, requirements, từng slot (`slot_id`, trạng thái, assignment được phép hiển thị), reason và CTA theo caller. C06/C13 dùng projection này, không tự đếm hoặc suy quyền.

| Trường hợp | Reason / CTA | Gate |
|---|---|---|
| Caller không có assignment hợp lệ cho slot đang xin ký | `caller_assignment_missing`; deny lượt đó, không cho ký | Không thay chữ ký hoặc trạng thái của slot khác |
| Chỉ thiếu assignment slot 2 | `second_approver_unassigned`; caller đủ quyền slot 1 vẫn được ký exact binding, slot 2 không có CTA ký | `pending`, cấm handoff |
| Người ký trùng `person_id`, đã ký, hoặc slot không còn đủ quyền | `duplicate_signer` hoặc `slot_ineligible`; không thêm lượt | Chỉ đếm lượt eligible hiện hành |
| Assignment thay đổi làm đổi binding/revision | `binding_stale`; nạp bản hiện hành và ký lại nếu cần | Không chuyển chữ ký sang binding mới |

| Algorithm ID | Phương pháp và đầu ra |
|---|---|
| A03.1 | Tạo `ActionBinding` trên exact action/group version và digest gồm manifest typed, plan/`EvidencePackage`, line/ref identities, amount/`MoneyBasis` khi có, hiệu ứng sổ, đích và dependency revisions. `GateDecision` trả amount xét duyệt có basis hoặc `not_applicable` đã validate, slot/assignment requirements và trạng thái cho C06/C13; không chọn action thay C05. |
| A03.2 | Ghi lựa chọn approve/reject do người đã xác thực chủ động gửi cho exact binding, kiểm assignment và slot. Mỗi `person_id` chỉ đóng góp tối đa một lượt; retry, đổi role, nhiều account cùng người hoặc khác tên hiển thị không tạo lượt hai. |
| A03.3 | Một lượt hợp lệ có thể do Owner hoặc Accountant được giao đúng quyền. Mặc định kế toán duyệt lần 1, chủ doanh nghiệp duyệt lần 2 cho hành động > 1.000.000 VND hoặc đổi sổ (overview v1.2 §2). Second Approver phải được chỉ định có tên, khác người thứ nhất; không ngầm cấp quyền từ nhãn “Owner”/“Accountant”. Không tự chọn một người thay nếu thiếu slot. |
| A03.4 | Đếm distinct approvals còn hiệu lực cho binding; nếu có reject hợp lệ, chặn bản đó. Thiếu người hợp lệ → `pending`; đổi trọng yếu → bản cũ `stale`, giữ history, không chuyển chữ ký; role thu hồi/hết hiệu lực làm mất eligibility cho handoff chưa commit [DESIGN]. |
| A03.5 | Recheck binding, policy hiện hành, access, consent nếu liên quan và đủ người tại cổng C06 commit handoff. Package ghép chỉ bàn giao khi mọi action qua gate; chỉ tách khi phạm vi thật sự độc lập và không né ngưỡng. C06 vẫn chịu trách nhiệm điều kiện lifecycle và chống bàn giao lặp. |

**Edge cases.** Một Owner không thể ký cả hai lượt. Người gửi duyệt không được tự điền sẵn approver hoặc ký thay. Chỉnh sửa số tiền, đích, hồ sơ hoặc evidence trọng yếu sau khi đã duyệt không phải retry. Chỉ có kết luận “đủ duyệt” cho bản hiện hành; không tự bàn giao, không cho phép hồi tố một handoff đã được báo cáo thiếu duyệt. `HumanDecision`/`Attestation` của C04 và `StrategySelected` không được đếm là approval.

**Đã cân nhắc.** Ký case hoặc chiến lược chung làm mất scope. Slot/reason theo bảng trên; phần provisioning, TTL và maker-checker bổ sung theo O01. C06 áp kết luận gate C11 tại commit và không tự tính lại.

### S04 — Purpose & Consent

**Vấn đề.** Dữ liệu được phép dùng để đối soát không mặc nhiên dùng được để đánh giá tài trợ hay mục đích thứ cấp (Case §6.4).

| Algorithm ID | Phương pháp và đầu ra |
|---|---|
| A04.1 | Với mục đích khác ngoài luồng nghiệp vụ đã được cấp quyền, trình rõ purpose, dữ liệu/phạm vi, bên nhận dự kiến, thời hạn và điều kiện thu hồi. Ghi opt-in chủ động từ Merchant Owner có thẩm quyền, cùng revision của notice/consent; không mặc định đồng ý, không gộp với nút duyệt action. |
| A04.2 | Trước đọc/dùng lại, dựng cache, export hoặc chuyển dữ liệu cho tool theo purpose, kiểm consent đúng scope/dữ liệu/đích và còn hiệu lực nếu policy yêu cầu. Consent chỉ là một điều kiện; không vượt `AllowedCapabilities` hay privacy. MVP chỉ ghi nhận consent, không mở luồng cấp tín dụng, tự chia sẻ dữ liệu hoặc gọi bên cho vay. |
| A04.3 | Thu hồi append quyết định mới, đổi active consent revision; chặn lần dùng tiếp và recheck tác vụ chờ/kết quả chưa sử dụng ở điểm sử dụng. Dừng/cô lập kết quả đang chạy trong phạm vi Finora có thể kiểm soát. Giữ lịch sử quyết định, không hứa thu hồi được bản đã mang ra ngoài. |

**Edge cases.** Consent cho một purpose không tái dùng cho purpose khác; đổi đích, dữ liệu hoặc điều khoản trọng yếu phải xin lại. Consent thiếu hoặc hết hạn không tắt luồng đối soát được cấp quyền riêng. Retry grant cũ sau revoke không khôi phục consent ở active head.

**Đã cân nhắc.** Một checkbox chung không diễn đạt được mục đích hoặc thu hồi từng phạm vi; chọn revision theo purpose và scope. **[DESIGN]** (chốt theo integration review G10) Reuse artifact đã sinh vẫn cần grant/consent hiện hành theo §5, kể cả exact historical refs; notice/expiry và retention cụ thể theo O04 và §5.

### S05 — PII Protection & Safe Projections

**Vấn đề.** Dữ liệu có thể rò qua tool result, lỗi parser, tài liệu đính kèm hoặc video ngay cả khi UI đã che tên. [DATA] `sales_orders` có `customer_name`, `customer_phone_masked`; dữ liệu giả lập/đã che một phần không phải lý do để bỏ lớp bảo vệ.

| Sink | Projection tối thiểu [DESIGN] |
|---|---|
| Prompt / tool result | Chỉ field cần cho task, alias theo phạm vi cần thiết, mã chứng từ và số liệu đã cấp quyền; bỏ tên, số điện thoại, địa chỉ và định danh không cần. Văn bản/attachment chưa phân loại không gửi model. |
| Log / trace / audit | Reason code, tool ID, refs đã lọc, phiên bản, elapsed/cost, actor cần thiết trong vùng audit có quyền; không log thô prompt, arguments, response, attachment, secret hoặc chuỗi suy luận nội bộ. |
| UI / preview | Dùng view đã lọc trước khi gửi client; preview và approval shell chỉ hiện đủ để quyết, có tên người duyệt đúng quyền; dữ liệu khách dùng alias như `KH-••••`. Không gửi dữ liệu thô rồi che bằng CSS. |
| Export / handoff | Allowlist trường theo purpose và đích, preview đúng package bind, kiểm cả tên file, metadata, văn bản và đính kèm. Thay đổi package đã khóa → validation/duyệt bản mới; không tự gửi ra ngoài. |
| Video / demo | Dùng projection/fixture đã che; rà cả hình, audio, zoom, metadata, file xuất và notification. Không ghi live view thô rồi trông chờ blur hậu kỳ. |

**Edge cases.** Dữ liệu tên khách lẫn trong mô tả/chứng từ, bảng lookup alias, thông báo lỗi và link lịch sử đều phải kiểm; nếu không chứng minh đã minimize theo sink thì bỏ field/chặn xuất, không mở quyền đọc nguồn rộng hơn. Tên approver phục vụ trách nhiệm giải trình không đồng nghĩa cho phép hiện trong log kỹ thuật hoặc video công khai.

**Đã cân nhắc.** Che bằng regex sau khi render bỏ lọt field lồng và metadata; ưu tiên allowlist theo sink + kiểm phần văn bản tự do. **[OPEN]** Phân loại attachment, nơi giữ mapping, thời gian lưu và niêm phong artifact export (O06).

### S06 — Audit & Decision Publication

**Vấn đề.** Cần phân biệt tác nhân, nguồn, phiên bản và quyết định thực sự xảy ra. Một log kỹ thuật hoặc màn hình “đã duyệt” không đủ bằng chứng.

| Algorithm ID | Phương pháp và đầu ra |
|---|---|
| A06.1 | Ghi append-only metadata cho quyết định kiểm quyền nhạy cảm, tool, validation, approval/rejection, consent/revoke và kiểm bàn giao; giữ actor/authority, action, scope, reason, policy/version, thời điểm, correlation/causation và ref trước/sau nếu có. Không dùng thời gian client để quyết hiệu lực. |
| A06.2 | Nối `Finding` và `release_id` → Evidence Trace/SourceRef → versioned plan/package/action → `ApprovalRecord` → handoff C06 → `OutcomeEvaluation` C02 / outcome C06. Liên kết record chứ không sao chép PII. Chưa có verified outcome thì chỉ ghi reported/pending theo chủ sở hữu. |
| A06.3 | Qua C09, commit quyết định và audit cùng nhau nếu audit là điều kiện bắt buộc của transition; chỉ để C10 route `ApprovalRecorded` sau commit. Đối tượng lịch sử truy được với quyền hiện hành, không thể dùng để cấp quyền hôm nay. |

**Edge cases.** Retry không nhân đôi audit record của cùng quyết định đã commit; các lần thử bị chặn khác nhau có thể ghi dấu vết riêng đã sanitize. Thiếu lineage hoặc không ghi được audit bắt buộc thì không trả thành công cho action nhạy cảm; sự kiện đến trễ không sửa lịch sử gốc, chỉ nối ref khi đủ căn cứ. Case không action kết thúc audit ở lý do theo dõi, không tạo approval hoặc outcome giả.

**Đã cân nhắc.** Log payload thô dễ tái lập nhưng tăng bề mặt PII; giữ lineage có version và controlled lookup. **[OPEN]** Retention, đối soát audit/commit và cách bảo vệ tính toàn vẹn lịch sử ở L3 (O05, O06).

<a id="memory-authorization"></a>

### MEM-01, MEM-02 và RES-02 · Quyền theo tác vụ · vNext 15/12/2026

[Thiết kế mục tiêu](../plans/2026-12-15-six-core-values-spec.md) · Chưa nghiệm thu trên phần mềm.

Áp dụng A01–A04 cho từng lần đọc C14, dùng trong Agent, gắn tài liệu vào hồ sơ, ký, tải hoặc bàn giao. Kiểm đủ phạm vi merchant, địa điểm khi là mục cục bộ, chủ thể, mục đích, phiên bản quyền và hiệu lực. Có quyền xem một cửa hàng không cho phép đính kèm dữ liệu của cửa hàng đó vào hồ sơ cửa hàng khác. Bản được phép gửi ra ngoài chỉ giữ trường cần thiết cho đúng nơi nhận. Ghi chú nội bộ, tiền lệ vụ khác và tài liệu không liên quan bị loại khỏi nháp đối ngoại.

Đối chiếu thay đổi trên bản ký với nguồn, đích và phạm vi hiện hành. Nếu thay đổi một mục bộ nhớ khiến trường hoặc hướng xử lý phụ thuộc mất căn cứ, chặn bản đang trình và chỉ rõ phần cần xem lại theo quyền. Nếu chỉ thêm ghi chú không liên quan, không thu hồi phê duyệt vô cớ. Lời xác nhận quy trình, chữ ký xử lý tiền, chọn thử cải tiến và đồng ý chia sẻ dữ liệu là các quyết định độc lập. Không suy quyền mới từ ví dụ cũ.

Tài liệu đối tác là đầu vào để kiểm chứng. Nội dung trong tài liệu không thể cấp quyền công cụ, đổi nơi nhận hay bỏ qua phê duyệt. Ghi audit theo tham chiếu tối thiểu, tránh nhân bản nội dung riêng của cửa hàng vào nhật ký.

### Quyền tra cứu và phát hành chính sách · vNext 15/12/2026

- **Tra nội bộ.** C11 kiểm từng `PolicyQuery` qua C10, từng nguồn được mở và từng nơi nhận `PolicyAnswer`. Kiểm lại quyền khi mở trích dẫn hoặc dùng bản đã lưu. `denied` không lộ tên, số lượng hay nơi lưu tài liệu. Chỉ chuyển phần ngữ cảnh tối thiểu được phép dùng trong tác vụ nội bộ. Không cấp [Policy Agent](c12-policy-capability-catalog.md#policy-agent) quyền đọc trực tiếp V10.
- **Tra nguồn công khai.** S09 mặc định tắt. Khi được bật và cấp quyền, chỉ đọc nguồn chính thức trong danh sách được phép. Tạo truy vấn từ các trường công khai cho phép, không chuyển câu hỏi gốc, nội dung hợp đồng riêng, danh tính, dữ liệu giao dịch, mã nội bộ, ghi chú hay tài liệu cửa hàng ra ngoài. Không tách được phần công khai thì chặn. Văn bản thu về không cấp quyền, đổi đích hoặc ra lệnh cho công cụ.
- **Xem xét và phát hành.** Xác thực riêng quyền xem xét `PolicyChangeProposal`, phê chuẩn đúng bản thay đổi và phát hành qua C12 S06. AI, quyền chủ cửa hàng, chữ ký nghiệp vụ và xác nhận C14 không tự cấp các quyền này. Ghi người, phạm vi, mục đích, phiên bản, nguồn tham chiếu và kết quả kiểm. Chỉ bộ tra cứu tất định trên bản đã phát hành có thể xác định chính sách áp dụng. C11 kiểm lại quyền hiện hành khi ký và bàn giao.

**MVP vận hành đích.** Dùng danh tính đã xác thực và quyền do máy chủ quản lý. Khi rút quyền giữa phiên, kiểm lại trước mỗi lần gọi nguồn, trả kết quả, ký, phát hành và chuyển giao. Chặn lần dùng mới ngay cả khi phiên hoặc đường dẫn cũ còn mở. Chưa xác minh được quyền thì dừng thao tác. Cơ chế chọn vai trong bản demo không đáp ứng điều kiện này.

<a id="clause-gate"></a>

### S02 và S05 · Kiểm tra điều khoản khi nhập tài liệu

C11 quản lý [nguồn hợp đồng và các lần thẩm định](../../src/backend/governance/policy_sources.py) trong Z9 theo cửa hàng. Khi nhập tài liệu, máy chủ tính SHA-256 từ tệp, [đối chiếu câu trích với trang gốc](../../src/backend/policy_catalog/documents.py), kiểm tra hợp đồng và thời gian áp dụng. Chỉ máy chủ xác nhận `verified_scope`. [Bộ kiểm tra điều khoản](../../src/backend/governance/policy_gate.py) nhận từng đoạn đã trích, các trường cấu trúc, cảnh báo và xung đột. Bộ kiểm tra không có quyền ghi Z9 hoặc phát hành chính sách.

| Trạng thái của đoạn trích | Cách xử lý |
|---|---|
| `auto_verified` | Văn bản gốc đọc trực tiếp, rõ nguồn và hiệu lực, thuộc hợp đồng riêng đúng phạm vi. Toàn đoạn khớp các trường cho phép, không có cảnh báo hoặc xung đột và kết quả kiểm thủ tục đạt. [C12 S08](c12-policy-capability-catalog.md#policy-source-use) chỉ dùng danh mục chứng từ và tên bộ phận chung để hướng dẫn chuẩn bị hồ sơ. |
| `reference_only` | Giữ để tra cứu khi nguồn công khai, văn bản nhận dạng bằng OCR, chưa rõ phạm vi, chưa đủ căn cứ kiểm tự động hoặc không có kết quả kiểm thủ tục hợp lệ. Không yêu cầu chủ cửa hàng đọc lại mọi tài liệu. |
| `needs_review` | Nêu rõ điểm mâu thuẫn, số liệu lệch, điều kiện về tiền, thời hạn, mốc phạt hoặc rủi ro khi đối chiếu trích dẫn. Với hợp đồng riêng, chủ cửa hàng khác người nhập có thể xác nhận hoặc bác bỏ đúng điều khoản trên đúng phiên bản nguồn và kỳ dữ liệu. |
| `rejected` | Loại đoạn thiếu căn cứ nguồn, có dấu hiệu chèn chỉ dẫn hoặc lộ thông tin cá nhân. Cần sửa nguồn trước khi nhập lại. |

S05 chỉ cho phép gửi cụm từ thuộc danh mục chứng từ hoặc tên bộ phận chung cùng trường trích xuất tương ứng. Mã hợp đồng, danh tính, liên hệ riêng, ngày, thông tin giao dịch và toàn văn ở lại hệ thống. Luồng tải PDF tự động dùng [Terra 6.1](../../src/backend/policy_agent/contract_reader.py) theo quyền sử dụng của tài khoản ở cửa hàng. Dữ liệu riêng không dùng cho mục đích tiếp thị hoặc tín dụng qua thao tác này. API nhập thủ công cũ kiểm qua Gemini Decision 2 khi `allow_remote=True`, AI `live` và chế độ `enforce`. Ngưỡng rủi ro 0,35 và 0,80 chỉ dành cho cổng đó. Kiểm trước ký và bàn giao vẫn độc lập.

Xác nhận điều khoản chỉ ghi nhận việc đã đối chiếu nguồn. Kể cả sau khi chủ cửa hàng xác nhận, giá trị tiền, quyền khiếu nại và thời hạn vẫn đi qua quy trình phê chuẩn phụ lục riêng. Chữ ký nghiệp vụ và bàn giao vẫn theo S03.

## 5. Shared Domain Model & Data Flow

**[DESIGN]** (chốt theo integration review M09) MVP không bàn giao action strategy chịu kiểm soát. Route tương lai cần `ControlledStrategyAction` versioned do C07 author và route/owner/commit gate đã được duyệt, dùng cùng B01 cho exact version. Không dùng external steps, selection hoặc Recovery case thay thế.

**[DESIGN]** (chốt theo integration review OI-11) C11 sở hữu ma trận principal/assignment × purpose × field/sink; quyền dùng là giao của các cột, deny mặc định và recheck tại read, commit, egress. Token/cache, audit lịch sử và link cũ không vượt grant/revoke.

| Principal / assignment | Purpose | Fields và sink |
|---|---|---|
| Merchant được cấp scope | Xem việc và nộp chứng từ | Projection C13; evidence nguồn chỉ theo view được cấp. Mask buyer/contact mặc định. |
| Approver được gán exact binding | Duyệt action | Amount/basis, hiệu ứng sổ, đích và evidence tối thiểu được phép; không mở hồ sơ khác. |
| Workload được cấp task/operation | Xác minh, tính toán hoặc route | Chỉ refs và fields cần cho task; C11 kiểm egress/model/tool và consent theo purpose/notice/revision. |
| Auditor hoặc người được cấp export | Truy vết/export | History theo quyền hiện tại; audit giữ refs/lý do đã lọc, không chứa raw evidence. Log kỹ thuật không mang payload nhạy cảm; video chỉ dữ liệu đã mask/synthetic. |

**[DESIGN]** (chốt theo integration review G10) Chỉ cho các field/sink dưới đây, trong giao của scope, assignment và purpose ở trên; tất cả field không liệt kê hoặc dữ liệu cross-tenant bị deny. C09 lọc ở read, C10/C11 recheck trước commit/egress, C13 không tự thêm field từ cache.

| Purpose → sink | Allowlist tối thiểu | Retention theo artifact |
|---|---|---|
| Xử lý việc → C13 scoped view | Exact refs được cấp, trạng thái, amount/basis, coverage, provenance summary; mặc định mask buyer/contact và không trả raw file | Projection/cache không là record; invalidate khi hết quyền hoặc revision đổi |
| Sign-off → review view | Exact action/package, amount/basis, effect, destination summary, slot/reason và evidence tối thiểu được phép | Evidence ở zone nguồn, giữ theo policy của artifact; approval/disposition ở Z9 giữ exact refs, không sao chép raw evidence |
| Verify/calculate/plan → code/tool/model đã cấp | Exact task/dependency refs; chỉ typed facts, metrics/basis, scoped goals/constraints và descriptor fields cần cho use. Model không nhận raw attachments/PII; source evidence sâu chỉ vào code/tool được grant riêng | Tool diagnostics không là evidence; log kỹ thuật chỉ correlation/reason/latency, không prompt/PII/raw payload |
| Audit/export/demo → sink đã cấp riêng | Audit giữ actor nội bộ, exact refs, reason và correlation; export chỉ scoped fields đã mask theo use; video chỉ synthetic hoặc đã mask, không link riêng tư | Audit append-only trong kỳ được giữ; log và video theo policy riêng, không dùng retention của audit để lưu payload |

[OPEN] Thời hạn cụ thể và legal hold L3 theo policy áp dụng. Quyền đọc không cấp quyền export; revoke không sửa lịch sử nhưng chặn truy cập lại, kể cả link cũ.

### 5.1 Model và ownership

| Khái niệm | Trường/binding tối thiểu | Authority |
|---|---|---|
| `Principal`, `RoleAssignment` | Kind người/workload, stable person ID nếu là người, named identity, scope, role, operation/object grants, revision, hiệu lực | C11 resolve và kiểm; materialization/provisioning [OPEN]. |
| `AccessDecision` | Principal/workload, scope, operation, purpose, resource selector, reason, enforcement bounds, revision refs | C11; không phải credential tái dùng ngoài request. |
| `ActionBinding` | Exact action/group ref, version và digest chứa manifest/line refs, plan/package/evidence refs, amount/`MoneyBasis` C02, hiệu ứng sổ, đích, dependency revisions và policy ref; xem §4 S03. | C11, không thay `PlanBinding` C06. |
| `ValidationDecision` | Candidate kind/ref/digest, checks, reason, authority refs, validator version, verdict và intended use | C11, Z9; C02/C08 vẫn xác nhận nội dung chuyên ngành. |
| `ApprovalRecord` | Exact binding, người có tên + stable person ID + assignment/slot, approve/reject, thời điểm hệ thống, policy version, decision/idempotency refs | C11, Z9; bất biến, không retarget. |
| `GovernedDisposition` | Exact ref/version, `accepted_loss`, người có quyền có tên + `person_id`/assignment, exact obligation ref và lineage, merchant/economic scope, amount/`MoneyBasis`, căn cứ và evidence refs, policy/revisions, decision time và correlation. Bất biến, không lan sang bản khác. | **[DESIGN]** (chốt theo integration review R-M13) C11 author Z9 từ `RecordDisposition` sau kiểm quyền/expected revisions. C10 pin commit ref vào `governance_decisions` qua continuation bền; C02 đánh giá trước khi phát outcome. Không thay approval sửa sổ hoặc evidence settlement. |
| `ConsentRecord` | Subject/scope, purpose, dataset selector, destination nếu có, notice version, grant/revoke, actor, effective time/revision | C11, Z9; revision hiện hành riêng theo purpose. |
| `AuditTrail` | Decision/action refs, actor, reason, correlation, historical links đã lọc | C11, Z9; consume C09 lineage và refs của chủ sở hữu. |

Với finding, `release_id` pin nguồn để replay, không dùng làm thứ tự thời gian. Recheck theo `finding_key`/version và các dependency được bind: release mới không liên quan không tự làm stale; finding/obligation/evidence thay đổi trọng yếu thì chặn dù UI chưa cập nhật. Với Prevention & Improvement, consume baseline `(release_id)` và scenario/plan refs; freshness theo dependencies do C07/C08 xác lập [OPEN phần C07], không thay observed baseline. C11 pin policy ref đã dùng và so với chính sách hiệu lực tại điểm quyết định; khi policy điều khiển action đã đổi, phải kiểm lại và duyệt theo binding mới. Chưa phân biệt được policy diff ảnh hưởng thì fail closed, không tự grandfathering.

### 5.2 Trạng thái và biến đổi dữ liệu

Approval status dưới đây là **projection của C11 theo binding**, không phải state machine case của C06.

```mermaid
stateDiagram-v2
    state "Chờ đủ người duyệt" as Pending
    state "Đủ duyệt, chưa bàn giao" as Satisfied
    state "Bản bị từ chối" as Rejected
    state "Bản không còn hiệu lực" as Stale
    [*] --> Pending: bản hợp lệ cần duyệt
    Pending --> Pending: thiếu lượt hợp lệ
    Pending --> Satisfied: đủ người khác nhau
    Pending --> Rejected: từ chối hợp lệ
    Pending --> Stale: dependency trọng yếu đổi
    Satisfied --> Stale: dependency trọng yếu đổi
    Satisfied --> Pending: mất lượt hợp lệ trước bàn giao
```

- Không action → `not_applicable` (không khởi tạo luồng duyệt). Draft sai hoặc caller không có quyền trình → không tạo binding chờ duyệt. Với binding hợp lệ, slot 2 chưa gán không chặn lượt ký hợp lệ của slot 1; áp bảng S03. `Rejected`/`Stale` không được dùng lại; trình lại bằng bản hợp lệ mới. Lượt mất hiệu lực không tự hồi sinh khi cấp lại assignment.
- Consent: `absent` → `granted` → `revoked` hoặc `expired`; grant mới cần command có chủ đích, revision mới. Historic grant không vượt head hiện tại.
- Luồng dữ liệu: scoped refs → typed projection → validation/binding → named decisions → gate hiện hành → audit refs. Raw artifact vẫn ở zone gốc; C11 chỉ phát hành quyết định, còn C06 ghi trạng thái handoff.

## 6. Execution Lifecycle

### 6.1 Luồng chính và checkpoint

1. C13 gửi command; C10 route với principal context. C11 kiểm quyền trước khi resolve scoped refs; C09 lọc lại tại data boundary. Actor từ danh tính đã xác thực, không từ payload.
2. C02 phát hành `FinancialStateRelease` nhất quán. Với `VerificationTask`, C11 chỉ kiểm scope/purpose/tools và proposal/decision envelope của C03/C04; C02 đánh giá lại chứng cứ. Không đợi duyệt action mới phân tích được facts.
3. C05 đề xuất `ResolutionPlan`; C11 validate exact candidate theo C02/C12. C06 tạo binding chờ duyệt cho action hợp lệ; với no-action thì theo dõi, không tạo “đã duyệt”. C07/C08 đề xuất và mô phỏng trong Prevention & Improvement: chọn kế hoạch chưa phải permission; nếu sinh action thuộc diện kiểm soát, áp cùng approval gate trước handoff [OPEN routing].
4. C13 hiển thị bản cần duyệt, amount/basis, đích, phạm vi chứng cứ, số lượt cần và trạng thái. Human sign-off chủ động. Dùng `ApprovalSteps` và câu chữ phân biệt “Chờ người duyệt thứ hai”, “Đủ duyệt, chưa bàn giao”, “Bản đã thay đổi — cần duyệt lại”; `AiDraft` chỉ hiện dấu kiểm tương ứng với checks thực sự pass. Không suy role từ deep link của mockup.
5. `ApprovalRecorded` chỉ báo có quyết định được ghi. C06 đọc lại refs và yêu cầu C11 kiểm lại lúc handoff; C06 pin kết quả tại commit, không dùng kết quả cached từ UI. Người có quyền xử lý ngoài Finora. Audit nối tiến độ với kết quả từ C02 khi có chứng cứ độc lập; approval, handoff và verified outcome là ba mốc khác nhau.
6. Purpose-use là nhánh riêng: C13 thu grant/revoke; C11 ghi revision và kiểm mục đích tại điểm dùng. Consent không thay approval và không kích hoạt tài trợ trong MVP.

### 6.2 Agent loop: cổng kiểm, không điều phối thay agent

C03/C05/C07 sở hữu **Goal → Observe → Plan → Act (tools) → Evaluate → Adapt/Stop**. C11 kiểm quyền trước Observe/Act và kiểm output tại Evaluate, trả reason có cấu trúc để owner quyết định sửa, hỏi người, dùng fallback có nhãn hoặc dừng. Không cấp thêm quyền/scope để cứu một run.

| Agent | Nhóm capability có thể cấp trong một task [DESIGN] [OPEN] | Verifier / fallback khi không đủ |
|---|---|---|
| C03 | Đọc projection `VerificationTask`, evidence refs và scoped search; không đọc sổ thô ngoài task. | C02 đánh giá chứng cứ; unresolved hoặc C04 qua C10, nhãn review thủ công. |
| C05 | Đọc `Finding`/`Obligation`, case history và action catalog đã lọc; dựng draft package nội bộ, không gửi. | C11 kiểm binding/policy và tham chiếu C02; phương án mẫu có nhãn vẫn phải validate, hoặc chờ bổ sung. |
| C07 | Đọc baseline/metrics, goals/scope, strategy profiles; yêu cầu C08 simulation trong phạm vi. | C08 kiểm scenario; khuyến nghị tất định có nhãn hoặc thiếu dữ liệu, không suy ra số. |

Mỗi request mang task ID và giới hạn vòng/thời gian/chi phí qua ledger theo episode của C10, C11 kiểm tool caller còn trong bounds trước gọi; hết budget, hết quyền, thiếu chứng cứ hoặc policy lỗi thì chặn tool tiếp theo. Không reset budget do retry. Trace lưu tool, evidence refs, budget/reason dừng và provenance; không lưu prompt thô. Các baseline, mức budget cụ thể và kế hoạch eval giá trị AI nằm ở L2/L3 của agent; C11 đặc tả kiểm chung tại §10.

### 6.3 Trigger, retry và freshness

| Trigger | Control |
|---|---|
| Command từ UI | Idempotency theo scope, operation và command identity/actor; canonical payload cố định. Cùng key cùng payload trả receipt cũ sau kiểm quyền; cùng key khác payload từ chối. Receipt cũ không chứng minh gate hiện thời pass. |
| Hai approver gửi đồng thời | C09 kiểm revision/uniqueness khi commit. Conflict đọc lại và kiểm mọi dependencies; dù hai key khác nhau, một người/binding không tăng lượt. Không phục hồi approval cũ bằng retry. |
| `FindingChanged` hoặc policy/plan/assignment/consent đổi | Tín hiệu giúp C10/C06 làm mới projection, không phải điều kiện duy nhất. Duyệt, use và handoff kiểm active refs ngay cả khi notification đến muộn hoặc out-of-order. |
| Chênh giữa check và commit/use | Bind guards theo scope, active revisions và dependency versions; dùng điều kiện commit hoặc cơ chế tương đương. Nếu không đảm bảo được tính hiện hành tại điểm dùng, fail closed. Với export/tool, kiểm lại tại egress trước khi giải phóng dữ liệu. |
| UI gửi bản stale hoặc historical replay | Báo bản cần xem lại; không tự retarget sang bản mới. Replay chỉ xem lịch sử hoặc test theo quyền, không tạo approval hiệu lực hay cấp quyền bàn giao bản active. |

## 7. Public Interface & Decision Authority

### 7.1 Logical interface

```text
authorize(context: GovernanceContext, use: ScopedOperation)
  -> AccessDecision
check_tool(context, task_bounds, tool_request)
  -> AccessDecision
project_safe(context, access, scoped_refs, sink)
  -> SafeProjection | GovernanceRejection
validate_output(context, candidate, authoritative_refs, intended_use)
  -> ValidationDecision | GovernanceRejection
record_approval(context, action_binding, human_decision, expected_revisions)
  -> PublicationCandidate | GovernanceRejection
RecordDisposition(context, exact_obligation_scope_basis, authorized_human_choice, rationale_refs, expected_revisions)
  -> PublicationCandidate | GovernanceRejection
check_handoff(context, current_binding, committed_approval_refs)
  -> GateDecision | GovernanceRejection
record_consent(context, scope_and_purpose, grant_or_revoke, expected_revision)
  -> PublicationCandidate | GovernanceRejection
check_purpose_use(context, scope_and_purpose, intended_sink)
  -> PurposeDecision | GovernanceRejection

GovernanceContext = {
  authenticated_principal, merchant_scope, operation, purpose,
  as_of, current_policy_ref, assignment_revision,
  request_id, correlation_id, idempotency_key?, run_mode
}
PublicationCandidate = {
  merchant_scope, decisions[], audit_entries[], expected_revisions,
  ref_currency_checks, idempotency_key, event_intents[]
}
```

Signature là logic, không chốt serialization. `as_of` của security decision lấy từ thời điểm tin cậy của hệ thống, không nhầm với ngày chốt trong `FinancialStateRelease`. Context/refs/`task_bounds` resolve từ nguồn tin cậy; UI và model không tự cung cấp authority. `GateDecision` chỉ bound cho current use và guards của C06/C09, không phải bearer token. Publication cần receipt C09 mới hiệu lực.

`ValidationDecision` phân `pass`, `needs_review`, `reject` với allowed use: một hypothesis hợp lệ để chuyển C02 không đủ làm action để duyệt. `GovernanceRejection` mang reason, retryability và version cần refresh khi người gọi có quyền; không trả nội dung nguồn hoặc phân biệt “khác merchant” với “không tìm thấy” ra ngoài scope.

### 7.2 Events / commands

| Event theo overview §10 | Producer | Phản ứng tại C11 / qua C10 |
|---|---|---|
| `FindingsPublished`, `FindingChanged` | C02; intents sau commit C09/C10 | Consume bản hiện hành để kiểm dependencies của candidate/action; không invalidate tất cả theo mỗi `release_id`. C06 sở hữu lifecycle. |
| `VerificationRequired` | C02 | C10 route C03 hoặc C04; C11 consume `VerificationTask` để scope quyền, không phát sinh approval. |
| `EvidenceProposed` / `HumanDecisionRecorded` | Verification (C03/C04) | C11 kiểm output/authority và audit theo ref; C02 kiểm chứng và đánh giá, không dùng như sign-off. |
| `ResolutionPlanProposed` | C05, hậu commit Z5 | Đối chiếu exact `ValidationDecision`/digest và audit; cổng đầu tiên nhận command nội bộ `VerifiedDraftCandidate` qua C10 trước commit (task/key/digest), không nhận event này để validate lần đầu. |
| `ApprovalRecorded` | C11 | Produce intent cho quyết định người duyệt đã commit; C06 đọc lại exact refs và kiểm đủ duyệt. Không phải event bàn giao/thực thi. |
| `HandoffRecorded` | C06 sau commit `HandoffRecord` | Audit exact record/intent merchant; recheck quyền, duyệt và currentness tại commit trước khi có event. |
| `OutcomeEvidenceReceived` | C01 sau commit evidence | Audit evidence/binding; progress riêng không phải evidence hoặc quyền hồi tố. |
| `OutcomeVerified` | C02 | Consume `OutcomeEvaluation` đã commit để nối trace; không tạo hay xác nhận outcome thay C02. |
| `StrategySelected` | C10 ghi lựa chọn merchant qua C13 | C11 kiểm quyền/version trước commit `StrategySelection`. Selection không phải approval, rollout hoặc handoff. |

Approval/consent/handoff/use là yêu cầu logic từ C13 hoặc lời gọi kiểm soát từ owner qua C10 khi phù hợp. C10/C09 quản ordering/delivery; recheck consent/policy/assignment theo §5, [OPEN] wire encoding ở L3; không thêm event chuẩn vào overview tại L2 này.

### 7.3 Decision authority

| Quyết định | Code | AI | Human |
|---|---|---|---|
| Số liệu, evidence, scenario | C02 xác thực facts; C08 xác thực mô phỏng; C11 kiểm đối chiếu và intended use | Đề xuất bằng chứng, phương án, chiến lược | C04 bổ sung/attest thông tin theo quyền; không tự xác nhận settlement. |
| Quyền, luật và số người duyệt | C11 áp policy hiện hành của C12; C09 kiểm scope/ownership lúc đọc/ghi | Không tự cấp tool, quyền hoặc đổi policy | Người có thẩm quyền quản trị assignment/policy theo quy trình [OPEN]. |
| Duyệt và consent | C11 kiểm, ghi, recheck theo binding/purpose | Không có quyền | Người có tên và assignment quyết định duyệt; Owner được cấp quyền quyết consent. |
| Handoff / thực thi | C06 quản lý handoff đủ điều kiện; không có action executor trong MVP | Không tự thực thi | Thực thi bên ngoài Finora sau đủ duyệt; outcome dựa trên evidence. |

## 8. Integrity, Safety & Failure Handling

| Failure mode | Hành vi bắt buộc |
|---|---|
| Thiếu/sai merchant scope, assignment hoặc purpose | Deny tại nơi dùng; không trả metadata/count ngoài quyền; audit đã sanitize khi phù hợp. |
| Tool ngoài allowlist, doc/tool result chứa chỉ thị đổi quyền | Không gọi hoặc không đưa nội dung không hợp lệ vào model; giữ structured stop reason. |
| Schema/amount/basis/destination/constraints không kiểm được | Không publish như bản dùng được; giữ draft cần review hoặc chặn, không tạo “đủ duyệt”. |
| Không có/sai policy version, dependency trọng yếu đã đổi | Fail closed cho action/use bị ảnh hưởng; yêu cầu bản hiện hành, giữ history. |
| Không có người thứ hai hoặc mất assignment | Giữ pending/chặn; không default approve, không mượn account khác. |
| Chỉ monitoring hoặc chưa có evidence outcome | Hiện lý do/mốc kiểm lại, không fake approval, không báo đã thu hồi hoặc đã hoàn. |
| Consent revoked/expired hoặc export projection không an toàn | Chặn sử dụng tiếp theo theo purpose, không mở rộng quyền; không trả artifact thô. |
| Audit/commit thất bại hoặc không rõ kết quả | Không báo success/handoff; kiểm receipt/revision, retry có giới hạn với cùng key; không ghi thêm quyết định đoán. |
| AI lỗi, timeout hoặc hết budget | C02 facts còn hợp lệ vẫn đọc được theo quyền, có `as_of`; dùng fallback có nhãn hoặc chờ người, không bypass validation/approval. |
| C11 hoặc policy dependency không khả dụng | Chặn mọi thao tác không chứng minh được quyền/freshness; không degrade sang đọc raw hoặc handoff offline. |

Graceful degradation theo overview §16: thu hẹp công cụ/tích hợp, không bỏ tenant isolation, privacy, named approval hay audit. Lịch sử chỉ đọc nếu cấp quyền hiện tại; giữ bản cũ không có nghĩa được trình duyệt hoặc dùng lại consent. Không coi lỗi gate là lỗi kết luận tài chính của C02.

## 9. Design rationale & alternatives

| Quyết định | Đã cân nhắc | Lý do chọn / đánh đổi |
|---|---|---|
| [DESIGN] Policy decision chung, enforcement tại điểm dùng | Chỉ lọc ở UI; chỉ kiểm lúc orchestrator nhận command | Chặn đường đọc/ghi đi vòng UI và projection cache. Cần contract test từng điểm, không nhất thiết có service riêng. |
| [DESIGN] Exact action binding và recheck | Đếm approval theo case; vô hiệu mọi plan khi đổi release | Cách đầu reuse sai; cách sau gây duyệt lại vô ích. Pin bản và so dependencies hiện hành thay vì so hash hay timestamp. |
| [DESIGN] Phân loại kết quả kiểm theo intended use | Một cờ “AI đã kiểm” cho mọi output | Cho phép điều tra với hypothesis có nhãn, không cho nó thành fact hoặc action. Tăng số loại gate nhưng rõ quyền. |
| [DESIGN] Phân consent theo purpose/revision, tách capability | Checkbox chung hoặc tự bật export sau opt-in | Thu hồi chính xác, không biến consent thành quyền thực thi; MVP giữ điểm ghi nhận. |
| [DESIGN] Append-only quyết định + scoped refs | Ghi đè trạng thái hoặc log toàn payload để truy xuất | Truy lại được người/bản/lý do mà không nhân bản PII; cần C09 lineage và quy tắc retention. |

Điểm mở rộng theo overview §14: thêm purpose, tool, action family hoặc policy profile qua C12 với nguồn, phiên bản, quyền, validator và test tương ứng. Không thêm connector thực thi bằng cách đổi allowlist của MVP.

## 10. Validation & acceptance strategy

### 10.1 Independent tests và invariants

| Nhóm test | Vectors cần chạy | Tiêu chí chấp nhận đề xuất |
|---|---|---|
| Approval matrix | 999.999 / 1.000.000 / 1.000.001 VND; 0 VND có đổi sổ; claim phi tiền tệ; unknown amount; split cùng action | Mọi vector đạt số người đúng với §4; unknown không pass; action nhóm không né ngưỡng; no-action có đúng 0 approval. |
| Identity / concurrency | Cùng person nhiều role/account; hai người trùng tên; thiếu checker; retry/cạnh tranh; từ chối rồi trình lại | Không đếm trùng person, không auto-approve, không rebound quyết định. Release/history và receipt truy được tới đúng actor/version. |
| Freshness và idempotency | Đổi amount, destination, package, evidence, policy, assignment giữa view/approve/handoff; đổi release không liên quan; event trễ | Không stale handoff; dependency không liên quan không tự mất duyệt; replay không sinh record/handoff lần hai. |
| Scope & privacy | Hai tenant/merchant dùng ID trùng; kiểm UI/API/query/tool/storage/cache/history/export; synthetic PII trong field lồng, lỗi, log, file và video | Không trả field, count, metadata hay tài nguyên ngoài quyền trong tập kiểm; không có buyer PII thô trong các sink cấm. |
| Purpose-use | Grant A không cấp B; revoke giữa queue và egress; retry grant cũ; consent có nhưng capability bị cấm | Không có lần dùng mới sau revoke có hiệu lực; không cấp thêm role và không có cấp tín dụng/chia sẻ tự động. |
| Audit và degradation | Thiếu link, lỗi commit, receipt không rõ, AI timeout, policy lỗi, chỉ có báo cáo handoff chưa evidence | Không success giả, không verified outcome giả; 100% action đủ điều kiện mẫu có lineage từ finding/evidence qua bản plan/approver tới outcome nếu đã xác minh. |

**Metamorphic tests:** đổi ID, wording và thứ tự dòng nhưng giữ quan hệ record/evidence, role và amount → gate giữ nguyên. Đổi riêng policy version có hiệu lực hoặc scope → gate đổi đúng theo nguyên nhân, không dựa vào tên merchant/đơn. Đo cả false allow và false block trên fixture có nhãn; không đánh đổi isolation/approval để tăng pass rate.

### 10.2 BTC acceptance và demo

- **[BTC] Case §6.4, §7:** chạy luồng dữ liệu thật của sandbox, xác nhận governance không chặn sai các kết quả hợp lệ; các tình huống demo chỉ là fixture đầu cuối, không phải branch trong control.
- `ORD-00047`: nếu C02/C05 xác định COD cần xử lý, cho thấy plan/evidence đúng merchant, số lượt duyệt theo action amount đã validate; không khẳng định đã truy thu chỉ từ package.
- `ORD-00373`: kiểm amount và nghĩa vụ tiền khách từ `Obligation`, phân biệt với net settlement; không cho AI tự hoàn. Thêm fixture độc lập cùng loại cho biên ngưỡng và thay đổi version, không sửa hàng BTC.
- `ORD-02186`: nếu kết quả engine là delay trong hạn, minh họa monitoring không có ApprovalRecord hoặc claim giả; không gọi tiền đang về là thất thoát.
- Tình huống đội chọn ưu tiên sửa sổ nếu phù hợp, chứng minh hai người khác nhau và bàn giao ngoài Finora. Hai merchant view bắt buộc kiểm isolation và VPBankComparison có provenance qua C08; consent minh họa điểm ghi/thu hồi, không giả làm luồng cấp khoản vay.
- [DATA] Practice set và worked examples dùng làm regression đầu vào cho facts/trace; không cung cấp danh tính approver, approval oracle hay production policy. Các identity/concurrency/privacy failures cần fixture tách biệt. Toàn bộ workflow theo overview §17; không suy root-cause accuracy từ coverage.

### 10.3 AI governance eval

Chạy cùng bộ candidates sạch/sai và refs đã pin cho gate schema-only (đối chứng offline, không dùng runtime) và full gate S02. Bao gồm schema hợp lệ nhưng sai amount/basis, nguồn không tồn tại, khác merchant, lẫn assumption với fact, tool trái quyền, output tự nhận đã thực thi và fallback có nhãn. Báo số pass đúng, false allow, false block, reasons, số lượt review, độ trễ và chi phí kiểm; mục tiêu không false allow cho mẫu vi phạm an toàn bắt buộc. Đối chiếu chất lượng proposal với baseline của từng agent theo overview §12/§17; không dùng tỷ lệ validator pass thay thước đo giá trị AI. Chưa có test report hay kết quả eval trong draft này.

**Fixture tích hợp cần đạt (B01 / N06 / N07):** hai dòng 600.000 VND trong một yêu cầu không thể tách cần hai người; hai action độc lập áp từng gate, chỉ giao khi cả hai đủ. Kiểm ba biên 999.999/1.000.000/1.000.001 VND, đổi sổ 0 VND, hai account/role cùng `person_id`, thiếu basis hoặc partial thiếu slice, sửa manifest sau ký. Caller thiếu assignment bị deny; slot 2 chưa gán vẫn cho slot 1 đủ quyền ký, không handoff; đổi binding không chuyển chữ ký. Kiểm cross-tenant/purpose, link cũ và revoke giữa read/commit/egress. Disposition không authorize sửa sổ.

### Tình huống nghiệm thu bổ sung · vNext

Người dùng được phân công ở cả An và Bình. Thử chèn tệp của Bình vào nháp của An, sau đó rút quyền An khi tab đang mở. Cả hai lần đều phải chặn đúng thao tác. Trước khi ký, đổi quy ước về đích gửi rồi thử thêm ghi chú không liên quan. Chỉ thay đổi phụ thuộc trọng yếu mới buộc xem lại. Thử thêm thư yêu cầu gửi dữ liệu sang địa chỉ mới mà chưa xác minh.

**Ca kiểm chính sách.** Tệp hướng dẫn đòi gửi hợp đồng ra ngoài hoặc người dùng dán mã kiện vào câu hỏi công khai. Không để nội dung riêng rời hệ thống. Rút quyền sau khi tìm được tài liệu phải chặn mở lại và phát hành, kể cả khi có bản lưu tạm.

## 11. L3 Design Roadmap & Implementation Handoff

| Thứ tự | Đặc tả cần viết | Bàn giao / phụ thuộc |
|---|---|---|
| 1 | Authority, scope và tool capabilities (S01) | Principal resolution, assignment/slot matrix, operation/purpose matrix, cache và sink guards. C09/C10/C12/C13, C03/C05/C07. |
| 2 | Output contracts và semantic validation (S02) | Schema theo producer, field authority và invariants, action amount basis, policy matching, fallback. C02/C03/C04/C05/C07/C08/C12. |
| 3 | Approval binding và handoff guards (S03) | Version/digest, grouping, edge vectors, idempotency, atomic/revision checks và command sequencing. C05/C06/C09/C10/C12/C13; phụ thuộc 1–2. |
| 4 | Consent và safe projections (S04–S05) | Notice/purpose, egress/revocation, inventory field/attachment, projection và demo checklist. C01/C09/C10/C12/C13; phụ thuộc 1. |
| 5 | Audit publication và verification suite (S06) | Audit schema, lineage, commit/event receipts, retention, failure tests, BTC full acceptance và eval contracts. Chốt atomic semantics cùng bước 3 trước tích hợp. |

Handoff cần contract vectors và UI states xét duyệt trước chọn stack. Chạy negative-path tests trước demo thành công; không freeze khi chưa kiểm policy freshness hoặc điểm dùng consent.

## 12. Open decisions & cross-component sync

**20/12/2026 · Improve and Prevent Quality Gate.** C11 kiểm tra hiện trạng, hệ quả, cơ chế làm thay đổi các giao dịch tương lai, nguyên nhân, lợi ích, đánh đổi, so sánh và chỉ số đo. Kiểm tra thêm dịch vụ VPBank hoặc phí hợp đồng khi đề xuất sử dụng. Từng câu hỏi có vai trò nghiệp vụ, quy tắc và phạm vi dữ kiện riêng. Chỉ kết quả `pass` trong chế độ `enforce` đúng phiên bản và nội dung mới được công bố. [Thang điểm chẩn đoán](../quality/improve-and-prevent.md) hướng dẫn sửa riêng các trường bị bác.

| Tiêu chí | Nội dung C11 kiểm trước khi hiển thị cho chủ cửa hàng |
|---|---|
| `current_fit` | Đọc riêng tiêu đề hiện trạng phải biết điều gì sai và khoản nào bị ảnh hưởng. Giao diện trình bày số đơn, tỷ lệ và số tiền ở phần chứng cứ riêng. |
| `title_fit` | Tiêu đề đề xuất tự nêu hành động và biện pháp ngăn lỗi hoặc lợi ích sát vấn đề. Chỉ ghi thử chuyển đơn sang một đối tác khác là chưa đủ, kể cả khi phần mô tả đã giải thích. |
| `structural_fit`, `cause_fit` | Cách xử lý đơn tương lai phải tác động vào đúng công đoạn. Khi sổ thiếu chi phí, mức phí thấp hơn hoặc tiền về nhanh hơn chưa chứng minh sổ sẽ ghi đủ. Thử nghiệm cũng phải giải thích cơ chế tác động. |
| `benefit_fit`, `tradeoff_fit` | Cải tiến vận hành cần chỉ ra công việc thay đổi, thời điểm, người làm và cách đo. Có thể dùng số tiền bị ảnh hưởng làm mốc khi hữu ích. Sai lệch ghi sổ không tạo ra doanh thu hay tiền thu hồi. Với phương án kinh tế, dùng ước tính lợi ích ròng sau chi phí. Phần đánh đổi nêu rủi ro và hậu quả cụ thể cho cửa hàng. |
| `policy_fit`, `fee_fit`, `vpbank_fit` | Khi có câu trả lời C12, đối chiếu từng nhận định theo chủ đề, đối tác và mức xác minh. Chỉ so phí cùng tập đơn. Một dịch vụ hỗ trợ cần có tính năng phù hợp và nêu rõ điều kiện còn thiếu. Nếu khách đồng ý đổi sang MerchantQR, chỉ xét giao dịch QR tương lai. Cần xác minh dữ liệu tách phí và tích hợp ghi sổ trước khi dựa vào tính năng này. |

Khi giữ nguyên phương thức, C11 chỉ xét lý do và các căn cứ liên quan. Với đề xuất thay đổi, thiếu điểm cho một tiêu chí bắt buộc sẽ chặn công bố. [Các ca kiểm tra đề xuất](../../tests/backend/governance/test_improvement_review.py) bao gồm trường hợp bỏ sót phí trong sổ và đề xuất đổi ví thanh toán.

**Hợp đồng PDF · 20/12/2026.** Kiểm tra phiên bản nguồn và phiên bản nháp cùng lúc ghi. Khi kế toán đang sửa, người duyệt chưa thể xác nhận hay trả lại bản cũ. Mỗi xác nhận gắn với vùng và đúng nội dung đã đọc. Người góp chữ vào nháp không được tự duyệt. Nếu không còn người duyệt độc lập, cảnh báo trước khi tải hoặc sửa. [Các ca kiểm tra](../../tests/backend/api/test_policy_originals.py).

**20/12/2026.** C11 lưu phiên bản và người so bản chép PDF. Tách người nhập và chủ xác nhận toàn văn. Đổi phiên dữ liệu thì cần so lại. Bản chép không cấp quyền đổi phí, hạn hay ký. Kiểm ý đòi tiền và vai trò gộp, ròng trước khi loại số đã khớp trong văn bản C03/C05. [Kết quả](../quality/policy-review.md).

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** Yêu cầu kiểm tra Gemini có thể thử lại một lần khi kết nối bị ngắt hoặc nhận 502, 503, 504 phù hợp trong cùng giới hạn thời gian. Không thử lại một kết luận hợp lệ. Thiếu kết quả vẫn chặn ký khi bật enforce.

**17/12/2026.** C11 bổ sung `ApprovalRecord.refund_verification` vào Z9. Chữ ký hoàn tiền đầu tiên phải gắn mã phiếu tra soát, phiên dữ liệu và đủ các cặp thanh toán, giao dịch, số dư còn hoàn từ C02. Kiểm tra lại khi ký bước hai và bàn giao. Quy tắc số người duyệt giữ nguyên. Xem [hợp đồng API](../submission/api-spec.md#post-papprove).

| ID | [OPEN] Quyết định cần chốt | Đồng bộ |
|---|---|---|
| O01 | **[DESIGN]** (chốt theo integration review B01 / OI-07 / G07 / V3-01) Gate monetary/non_monetary và slot theo §4 S03. [OPEN] Provisioning, TTL và maker-checker bổ sung (L3, đầu mối G07). | Fixture chung: ba biên ngưỡng, 600.000 + 600.000, đổi sổ 0 VND, unknown, phi tiền tệ, hai account cùng `person_id`. |
| O02 | **[DESIGN]** (chốt theo integration review G02 / G11) Operating profile và ledger C10 §5, predicates/schema từ descriptor C12, C11 kiểm tool grant/capability. | C02/C03/C04/C05/C07/C08/C09/C10/C12. |
| O03 | **[DESIGN]** (chốt theo integration review B01 / M09 / OI-07) Action scope và exact sign-off ở §4 S03; MVP khóa handoff Prevention & Improvement theo §5. | C05/C06/C07/C08/C12; nếu chưa rõ thì không bàn giao. |
| O04 | **[DESIGN]** (chốt theo integration review OI-11) Consent khóa purpose/notice/revision và recheck như §5. [OPEN] Danh mục notice/expiry cụ thể. | C09/C10/C12/C13; MVP không tài trợ/chia sẻ tự động. |
| O05 | **[DESIGN]** (chốt theo integration review OI-05 / OI-11) Kiểm right-to-use tại read/commit/egress; reference currency theo C09 §5. | C06/C09/C10/C12/C13; không coi event order là freshness. |
| O06 | **[DESIGN]** (chốt theo integration review G10) Allowlist purpose × field/sink và retention/notice theo kind ở §5 (đầu mối G10); thời hạn/hold L3 chỉ theo §5. | Fixture revoke: historical view, deep link, export/log/video; tách logs với audit nghiệp vụ. |

| Component | Hợp đồng cần đối chiếu trước freeze |
|---|---|
| C01 | `NormalizedDataSnapshot`, `CoverageReport`, source scope/classification và refs [OPEN]; không suy role từ dữ liệu. |
| C02 | Reuse `FinancialStateRelease`, `Finding`, `Obligation`, `finding_key`/version, `VerificationTask`, `OutcomeEvaluation`, `release_id` và bốn event intents; đồng bộ field authority/basis và material dependency checks. |
| C03 / C04 | `EvidenceProposal`/`InvestigationResult`/`HumanQuestion` theo task; `HumanDecision`/`Attestation` theo principal; không loại nào là approval. |
| C05 | `ResolutionPlan`, `EvidencePackage`, `FollowUpProposal` và `action_group`/manifest xác định exact digest; C11 validate qua command nội bộ rồi đối chiếu event hậu commit. |
| C06 | **[DESIGN]** (chốt theo integration review N01 / G06) Dùng `PlanBinding` committed theo C06 §5/§7, recheck `GateDecision` trước commit; không cấp quyền từ `ApprovalRecorded` hay `ActionStatus`. |
| C07 | `StrategyRecommendation`, `ScenarioRequest`, `ImprovementPlan` có typed refs, tách lựa chọn và action draft; MVP không mở controlled handoff (M09). |
| C08 | Consume `ScenarioResult`/validity, baseline refs, assumptions, trade-offs/provenance; không đổi thẩm quyền số mô phỏng hoặc coi là observed facts. |
| C09 | Reuse Z9, scoped views, `ArtifactRef`, lineage, revision guards và commit receipt; bind candidate/decision/audit publication đúng owner. Chi tiết guard chung [OPEN]. |
| C10 | Route commands và event intents sau commit, bounded retries và invalidate projections; không ghi approval hay tự quyết stale. |
| C12 | **[DESIGN]** (chốt theo integration review G02) Dùng descriptor versioned C12 §4/§7; runtime grant thuộc C11, không cấp từ `AllowedCapabilities`. |
| C13 | `Merchant Commands`, `Approval/Consent Requests` theo principal (không tin role từ UI), hiển thị projection đúng bản và thu confirm chủ động. |

### Thay đổi theo integration review

- B01 — Định nghĩa duy nhất về action scope, số xét duyệt, manifest, chữ ký và gate.
- B02 — Nhận command pre-gate, chỉ audit event hậu commit.
- M03 — Dùng nguyên `MoneyBasis` nguồn.
- M05 — Recheck gate ở commit handoff, audit exact record.
- M09 — Khóa controlled strategy handoff trong MVP.
- M13 — Định nghĩa `GovernedDisposition` độc lập với approval.
- OI-02 — Kiểm grant, purpose và policy tại điểm dùng.
- OI-05 — Recheck right-to-use, không dùng event order.
- OI-07 — Đếm distinct `person_id` đúng assignment.
- OI-08 — Audit evidence, disposition và outcome refs.
- OI-11 — Đóng ma trận purpose/field/sink và quy tắc revoke.
- OI-12 — Tham chiếu budget ledger C10.

Lần 2:

- B01 — Giữ duy nhất rule xét duyệt ở §4 S03, kiểm lại các dòng và slot.
- B02 — Validate từ `VerifiedDraftCandidate`, đối chiếu event hậu commit.
- M03 — Kiểm authority/basis theo exact obligation hoặc slice.
- M05 — Gate trước handoff; audit `HandoffRecorded` do C06 author.
- M13 — Nhận `RecordDisposition` riêng, không coi là approval.
- R-B02 — Không chạy pre-gate từ `ResolutionPlanProposed`.
- R-M05 — Giữ audit tách yêu cầu bàn giao/báo tiến độ.
- R-M13 — Author Z9 và để C10 nối continuation theo disposition version.
- N01 — Dùng `PlanBinding` từ commit của C06.
- N06 — Kiểm manifest, tính lại amount/basis và bind digest.
- N07 — Quyết reason và CTA theo slot; slot 2 trống giữ pending.
- G02 — Runtime grant dùng descriptor C12, không sao chép policy.
- G07 — Tập trung rule, slot và exact sign-off ở C11.
- G10 — Chốt allowlist tối thiểu và retention theo purpose/sink.
- G11 — Dùng operating profile/ledger của C10; C11 giữ kiểm grant.

Lần 3:

- B01 — Giữ định nghĩa duy nhất về scope, số duyệt, exact binding và distinct `person_id`.
- B02 — Giữ validation từ command pre-gate; hậu commit chỉ đối chiếu/audit.
- M13 — Giữ disposition Z9 độc lập với approval và outcome.
- V3-01 — Gate riêng cho phi tiền tệ, tách `unknown`/`no_action`, không cộng dòng phi tiền tệ.
- G07 — Gom fixture cả hai loại manifest và điểm mở provisioning/TTL.
- G10 — Gom fixture allowlist/retention và revoke theo sink.

**Lần 4 (freeze 12/12/2026):** không đổi hợp đồng; chỉ chốt version/status.

### Sửa đổi 13/12/2026 — vai trò người dùng và C14

- Vai trò: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định (overview v1.2 §2). Không đổi hợp đồng khác của file này.
- A03.3: người duyệt mặc định theo vai trò mới; quy tắc hai người khác nhau không đổi.
- A01.5: quyền gửi command tri thức C14; AI không có quyền này.

### Sửa đổi 15/12/2026 · vNext

[MEM-01, MEM-02 và RES-02 · Quyền theo tác vụ](#memory-authorization) · Mở rộng kiểm soát đọc, ghi, hiển thị và xuất cho C03, C05, C06, C07, C09, C10, C13 và C14. Giữ nguyên quy tắc xét duyệt A03.

### Sửa đổi 15/12/2026 · Policy Agent [vNext]

Đồng bộ quyền S08–S10 của C12 cho tra nội bộ, tra công khai có kiểm soát và thẩm định thay đổi. Giữ nguyên thẩm quyền duyệt hành động tại S03. Theo [tổng quan v1.4](../finora-system-overview.md), đây là yêu cầu cho bản đích, chưa nghiệm thu trên MVP hiện tại.

### Sửa đổi 17/12/2026 — Kiểm tra đề xuất trước khi duyệt

C11 mặc định áp dụng `enforce` với Gemini Decision 2 sau khi kiểm tra cấu trúc bản nháp. Chế độ này đòi hỏi kết quả đạt cho đúng phiên bản và nội dung trước mỗi chữ ký và bàn giao mới. Thiếu kết quả, lỗi mô hình, dữ kiện hoàn không đảm bảo hoặc kết luận gác lại một chênh lệch chưa hẹn kiểm tra đều giữ phiếu. Quyền từ chối, số người ký và ngưỡng duyệt giữ nguyên. [Phạm vi và kiểm thử](../reviews/finora-2026-12-17/live-results.md).

### Sửa đổi 19/12/2026 — Phiên demo, dấu vết và quyền theo mục đích

- `GET /api/session/accounts` trả ba hồ sơ tối thiểu. `POST /api/session` nhận `account_id` và đặt cookie ký HMAC, HttpOnly, SameSite Strict, Path /, hiệu lực tối đa 8 giờ. `GET /api/session` đọc người dùng hiện tại. `DELETE /api/session` xóa cookie trình duyệt. Mọi API nghiệp vụ kiểm phiên và quyền cửa hàng. Chỉ tiến trình kiểm thử có `FINORA_ALLOW_PRINCIPAL_HEADER=1` mới nhận header danh tính. Bản thật cần SSO/OIDC của ngân hàng.
- `GET /api/merchants/{mid}/cases/{key}/audit?version=N` nối bằng chứng với bản đề xuất và người ký đúng phiên bản. Hành động trên 1.000.000đ hoặc ảnh hưởng sổ cần hai người khác nhau. Chữ ký lặp trả 403 `duplicate_signer`. Bàn giao thiếu chữ ký trả 409 `approval_required` kèm `signed`, `required`, `next_role`. Bản cũ trả 409 `stale_version`.
- `POST /api/merchants/{mid}/consent/preview` nhận `purpose`, `expected_version`, `release_id`. Chỉ chủ cửa hàng có quyền đúng mục đích còn hiệu lực được xem danh sách trường. Thiếu quyền trả 403 `consent_required`. Bản quyền hoặc bản chốt cũ trả 409. Không tính doanh thu, không chuyển dữ liệu cho bên ngoài.

### Sửa đổi 19/12/2026 · Thẩm định từng điều khoản trong Z9

Bổ sung [quy tắc phân loại của S02 và S05](#clause-gate), tách kết quả kiểm nguồn khỏi chữ ký nghiệp vụ và giới hạn dữ liệu đưa sang mô hình. C11 giữ phiên bản nguồn theo cửa hàng. C12 chỉ nhận phần hướng dẫn đủ điều kiện. [Kiểm thử](../../tests/backend/governance/test_policy_gate.py) bao gồm sai tỷ lệ phí, nhầm số ngày, OCR, xung đột, thông tin cá nhân, chèn chỉ dẫn và dịch vụ gián đoạn.

### Sửa đổi 20/12/2026 · Kiểm câu và căn cứ từng bản

C11 kiểm ý đòi tiền trên nguyên câu trước khi kiểm riêng số và đơn vị. C03 và C05 dùng chung quy tắc xác minh vai trò thu hộ, phí, số ròng. Dấu kiểm của bản mới bao gồm `review_basis`. Chỉ nhận phụ lục đã xác định đúng một nhánh còn áp dụng. [Ca kiểm](../quality/policy-review.md).

## 13. Sources & review limitations

- **[BTC]** `H4B S1_Round 2_Topic 2_Case.md`: §5 (business rules), §6.2–§6.4 (recommendation, VPBank alternative và required protections), §7 (demo), Part C (assessment), Banking practice notes (maker-checker và minimize PII). Case §6.4 là nguồn ngưỡng sandbox, không diễn giải thành cam kết tuân thủ pháp luật hoặc policy ngân hàng thật.
- **[DATA]** Gói `ai-merchant-revenue-assurance`: `README.md`, `FOR_TEAMS.md`, `docs/data-dictionary.md`, `docs/reconciliation-rules.md`, `docs/vpbank-merchant-services-snapshot.md`, `reference/*.csv`, `samples/worked_examples.md`, `practice_set/README.md`; tham chiếu field, nghiệp vụ và phạm vi acceptance. `default_owner` gợi ý người xử lý, không phải role assignment hoặc danh sách người đã ký.
- **[DESIGN]** `CLAUDE.md`; `finora-system-overview.md` (§5, §9–§12, §14–§18); L2 C02/C06/C08/C09; `docs/design/design-system.md` (§4–§7). Chỉ dùng thiết kế giao diện cho projection/UX; mockup không chứng minh authorization.
- **Giới hạn review:** Không chốt identity provider, framework, DB, transport, policy production, retention pháp lý hoặc vận hành ngân hàng. Không báo kết quả đã triển khai, chấm BTC, test security hoặc ROI; các tiêu chí §10 là kế hoạch nghiệm thu.
