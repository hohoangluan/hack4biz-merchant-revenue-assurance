# Finora — Integration review Component Design L2 · Lần 4

**Có thể freeze L2: Không.** Điều kiện: đóng 5 Major và đồng bộ 2 Minor trong bảng vấn đề, rồi xác nhận các fixture liên component ở cuối. Wire/transport, ngưỡng vận hành và UX có thể chuyển xuống L3 nếu giữ nguyên guard L2 và không bật chức năng chưa được cấp đủ quyền.

## Trạng thái các ID lần 1

Đối chiếu `CLAUDE.md:5`, overview v1.1 và 13 bản C01–C13. `Cnn:dòng` trỏ đến `docs/components/cnn-*.md` duy nhất tương ứng; `L1:dòng` là `finora-system-overview.md`. Resolved nghĩa là hợp đồng đã khớp trong đặc tả, không phải đã chạy fixture hay nghiệm thu triển khai.

| ID | Trạng thái | Bằng chứng hiện hành |
|---|---|---|
| B01 | Resolved | C11:165–194 chốt ngưỡng, amount gộp/slot/exact binding; C05:227–230, C06:158, C13:186 cùng dẫn C11. Field truyền gate là vấn đề riêng V4-01. |
| B02 | Resolved | L1:257–258, C05:327, C09:149, C10:323–324, C06:327 tách pre-gate command và event hậu Z5. |
| M01 | Resolved | C02:486, C10:240, C03:280–289, C04:231 dùng cùng task/version và scope; hint không thay binding. |
| M02 | Resolved | C04:231, C09:147–148, C13:73 tách hint Z4a và question có revision, assignment, deadline Z4b; không đòi hint với tuyến trực tiếp. |
| M03 | Resolved | C02:364–365 khai `MoneyBasis`, tách due basis; C05:229 dùng exact `remaining`/slice; C11:175 tính lại từ nguồn. |
| M04 | Resolved | C02:368–369,507 phát evaluation versioned chứa các dòng nghĩa vụ/correction; C06:185–191,331 chiếu, không cộng lịch sử. |
| M05 | Resolved | L1:260–261, C06:159–161, C10:326–327, C13:357 tách command handoff, progress và notification hậu Z6. |
| M06 | Resolved | L1:262, C01:340,346, C06:330, C10:328: chỉ C01 author hậu evidence Z1; C02 đánh giá, C06 theo dõi. |
| M07 | Resolved | C09:304 là shape `EventEnvelope` duy nhất; C10:302–303 tham chiếu và tách delivery receipt. |
| M08 | Resolved | C05:225,327, C06:247, C13:146: watch không Finding chỉ chiếu `OrderState`, không mở case/plan/approval. |
| M09 | Resolved | C06:333, C10:268, C13:172 chặn controlled strategy handoff MVP; không bind `ImprovementPlan.external_steps[]` vào Z6. |
| M10 | Resolved | C09:152–153, C10:244,268,334, C08:242,246 chốt producer/zone/route rollout và monitoring. Input phép đo là vấn đề riêng V4-03. |
| M11 | Resolved | C08:241–244, C07:183,222, C13:170 pin kết quả và bốn status; ref vắng không phải `not_applicable`. |
| M12 | Resolved | C02:209 gọi resolver trên snapshot pin theo C12:275–287; C12 resolve policy, C02 tính; conflict điều khoản cần dùng không fallback. |
| M13 | Partial | C11:277, C02:492 tách disposition khỏi approval và outcome; atomic commit đã khớp, còn thiếu interface phục hồi (R-M13). |
| m01 | Resolved | C02:408–433,509, C10:175–177 mô tả commit qua C10, không để proposal/decision ghi thẳng Z3. |
| m02 | Resolved | `CLAUDE.md:6` ghi đủ C01–C13 và trạng thái draft. |
| OI-01 | Resolved | C01:233–245,329–338, C09:311, C02:488 dùng scope, coverage/lineage, ba mốc và `as_of` riêng; không ghi đè replay. |
| OI-02 | Resolved | C01:338, C09:145, C12:222–224,287, C10:254 tách raw reference, policy ref, descriptor và grant hiện hành. |
| OI-03 | Partial | Binding/answer/withdrawal khớp (C04:206,231–235, C02:486,494–500). Recheck hậu release đã chốt; nhánh snapshot thô còn lệch (V4-05). |
| OI-04 | Partial | C02:509, C09:299–304, C10:175–182 đóng atomic release/outbox và delivery; thiếu readback/settle carrier disposition (R-M13). |
| OI-05 | Resolved | C09:313–323, C10:141 tách historical/current/freshness marker; không lấy event order hay release hash làm freshness. |
| OI-06 | Partial | C06:239–252,327, C10:267 khớp binding, partial, replan và progress; guard chống trùng thiếu nhánh phi tiền tệ (V4-02). |
| OI-07 | Partial | C11:165–194 chốt amount/slot; C06 chưa mang quyết định C11 vào context chuyển trạng thái (V4-01). |
| OI-08 | Partial | Evidence-only và evaluation khớp (C01:340, C02:490–492, C06:185–191); phục hồi disposition còn thiếu (R-M13). |
| OI-09 | Partial | `ScenarioRequest` và VPBank status khớp (C07:321, C08:237–244,320); thiếu carrier của exact `criteria_ref` (V3-03). |
| OI-10 | Partial | C09:151–154, C10:244,268 khớp Z8/Z7a/Z7b/Z7c và thứ tự đến; KPI/target và `comparison_spec` chưa khép (V4-03). |
| OI-11 | Resolved | C11:273,278, C09:255–258,318, C13:194,342 chốt scope/purpose/assignment tại điểm dùng; chi tiết notice, retention, provisioning còn L3. |
| OI-12 | Resolved | C10:238,242,256 chốt budget/fence/stop/tick; C03:326, C05:207 dùng fallback/review có điều kiện. |

## Tóm tắt

- Ownership, xác minh và cổng duyệt đã hội tụ. Lần 1: **21 Resolved / 8 Partial / 0 Not resolved**.
- **Mới:** 0 Blocker / 3 Major / 2 Minor. **Tồn dư lần 3:** 0 Blocker / 2 Major / 0 Minor. **Tổng:** 0 Blocker / 5 Major / 2 Minor; không đếm lại ID gốc/OI.
- Commit-then-publish release C02 khớp; điểm hở nằm ở interface phục hồi continuation nội bộ, không phải thời điểm lưu Z9.
- Không thấy đặc tả cấp AI quyền ghi financial truth, C05 sửa `Obligation`, C02 sở hữu kịch bản, C10 quyết nghiệp vụ, verification thay approval hoặc Finora tự thực thi.

## Bảng vấn đề

**Major**: lệch hợp đồng ảnh hưởng guard, bàn giao, đánh giá hoặc phục hồi. **Minor**: lệch chỉ mục producer/route mà đường có thẩm quyền đã xác định. Đây là lỗi đặc tả, không phải kết quả chạy hệ thống.

| ID | Mức | Tài liệu & vị trí (file:dòng) | Mâu thuẫn | Đề xuất sửa cụ thể |
|---|---|---|---|---|
| R-M13 | Major | `c09-shared-state.md:242`; `c09-shared-state.md:299`; `c09-shared-state.md:327`; `c09-shared-state.md:442`; `c10-workflow-orchestrator.md:246` | Z9/intent/receipt đã cùng commit. Nhưng sau crash C10 phải đọc lại intent ngay cả khi mất receipt phía caller; C09 §7 chỉ có `outbox_poll/ack`, §4 S05 giới hạn outbox ở event envelope, trong khi continuation bị loại khỏi `EventEnvelope`. Chưa có thao tác truy lại/settle carrier riêng. | C09 §7 thêm `continuation_poll(scope,cursor,limit,dispatcher)` và thao tác settle scoped có `continuation_ref`, kind, exact disposition version, commit position, correlation. C10 §5/§7 sử dụng, chỉ settle sau durable task handoff/result; retry bằng operation key đã chốt, không thêm event L1. |
| V3-03 | Major | `c07-prevention-improvement-agent.md:304`; `c07-prevention-improvement-agent.md:325`; `c08-strategy-simulation.md:305`; `c09-shared-state.md:296`; `c10-workflow-orchestrator.md:252`; `c12-policy-capability-catalog.md:189` | Mapping `criteria_ref` → `criteria` đã có. C07 chọn spec theo Z8/policy/descriptor nhưng không chỉ artifact/sub-ref nào chứa **spec đã chọn**, ai phát hành và version nào để C10 resolve. C12 có descriptor/profile, không xuất spec đã chọn theo mục tiêu. | C07 §5/§7 author `ComparisonCriteriaSpec` bất biến dưới request/operation record, gồm metric/basis/cohort/window/horizon/hướng ưu tiên và exact pins nguồn; `criteria_ref` là exact sub-ref/version/digest. C09 §5 chốt carrier/read-set; C10 §5 đọc và chuyển spec đó cho C08 §7, không tự chọn tiêu chí/reference. |
| V4-01 | Major | `c06-resolution-lifecycle.md:243`; `c06-resolution-lifecycle.md:274`; `c06-resolution-lifecycle.md:299`; `c06-resolution-lifecycle.md:304`; `c10-workflow-orchestrator.md:325`; `c11-trust-governance.md:179`; `c11-trust-governance.md:356` | Transition C06 đòi `GateDecision` để chuyển `awaiting approval` → `approved`/`rejected` và kiểm khi handoff. `ScopedLifecycleContext` chỉ có validation/approval refs và `access_decision`, không mang kết luận slot đủ/pending/revoke/reject theo exact action binding của C11. | C06 §7 thêm `gate_decisions_by_action[]` gắn exact active `PlanBinding`, C11 `ActionBinding`/group version và guard revisions. C10 §7 lấy gate C11 cho `ApprovalRecorded` và lấy lại cho `RequestHandoff`; C06/C09 kiểm guard lúc commit. Thiếu/lệch gate không chuyển `approved` hay handoff; C06 không tự đếm. |
| V4-02 | Major | `c05-recovery-agent.md:228`; `c05-recovery-agent.md:230`; `c06-resolution-lifecycle.md:241`; `c06-resolution-lifecycle.md:288`; `c11-trust-governance.md:177`; `c12-policy-capability-catalog.md:183` | Có action phi tiền tệ chỉ mang typed subject, không có `obligation_ref` và vẫn được duyệt. Guard chống trùng **chéo case/bản** C06 chỉ nêu phần nghĩa vụ + loại action + phạm vi người nhận. Không có thành phần thay nghĩa vụ cho dòng phi tiền tệ hoặc gói hỗn hợp. | C06 §5/§6 dùng stable obligation+slice cho `monetary`, stable subject/scope/capability identity cho `non_monetary`, cùng action family/phạm vi người nhận; không hash version/amount để vượt guard. C12 §4 cấp identity/alias, C11 trả refs đã kiểm qua binding, C06/C10 giữ guard qua replan cho cả hai nhánh; không chế obligation. |
| V4-03 | Major | `c07-prevention-improvement-agent.md:316`; `c08-strategy-simulation.md:208`; `c08-strategy-simulation.md:308`; `c09-shared-state.md:153`; `c10-workflow-orchestrator.md:244`; `c10-workflow-orchestrator.md:332`; `c13-merchant-experience.md:172` | C08 S06 lấy KPI/target từ `RolloutRecord`, `measureOutcome` đòi `comparison_spec`. C13/C10 chỉ ghi mốc/window/cohort/provenance của rollout; C07 đặt `target_specs[]` trong plan. C10 kiểm đủ refs nhưng chưa map phép đo. | C08 §4/§7 lấy KPI/target từ exact `ImprovementPlan.target_specs[]`, cohort/window/mốc từ exact `RolloutRecord`. C10 §5/§7 map thành `MonitoringContext`/`comparison_spec` đã pin, giữ plan/scenario/baseline và post-release cùng model/profile C08; phân biệt chưa đối chiếu target với chưa đo được observed delta. Không để C10/UI tự chọn KPI. |
| V4-04 | Minor | `finora-system-overview.md:241`; `finora-system-overview.md:264`; `c09-shared-state.md:154`; `c09-shared-state.md:304`; `c09-shared-state.md:479`; `c10-workflow-orchestrator.md:330`; `c13-merchant-experience.md:172` | `GoalsOrConstraintsChanged` vẫn ghi producer “Merchant” ở L1/C09 trong khi merchant xác nhận qua C13, C10 phát sau commit Z8. Chưa chốt component author để kiểm envelope, dù `StrategySelected` đã phân actor/author. | L1 §10, C09/C10 §7 và bảng C07/C08/C13 thống nhất: C13 author intent cùng `MerchantContext` Z8 theo xác nhận merchant/C11, C10 commit/dispatch; merchant là actor. Không đổi owner Z8. |
| V4-05 | Minor | `finora-system-overview.md:252`; `c04-human-verification.md:324`; `c04-human-verification.md:337`; `c04-human-verification.md:341`; `c10-workflow-orchestrator.md:316`; `c10-workflow-orchestrator.md:339` | C10 thêm nhánh C04 recheck task trên `DataSnapshotReady`; C04 chỉ định nghĩa route recheck với committed release/affected dependencies từ `FindingsPublished`/`FindingChanged`. Snapshot ready chưa có input cho guard đó; C04:341 chỉ nói tác động scoped. | C10 §7 bỏ recheck trực tiếp từ snapshot: chỉ C02 evaluate. C04 §7 nói tác động gián tiếp qua release C02; giữ resume attachment bằng exact evidence ref riêng và chỉ `VerificationRequired` mở episode. |

## Kiểm các ID mở lần 3

| ID | Trạng thái | Đối chiếu |
|---|---|---|
| R-M13 | Partial | C09:327, C10:246,333, C02:492 thống nhất lưu cùng commit, enqueue hậu commit không đợi chứng từ. C09:242,442–446 chưa có poll/settle riêng. |
| V3-01 | Resolved | C05:228–230, C12:183 cấp typed lines; C11:165–177,190 trả đúng floor/tách `not_applicable`, `unknown`, `no_action`; C06:274, C13:186 dùng gate. V4-01/02 là gap context và chống trùng, không phải thiếu loại dòng/floor. |
| V3-02 | Resolved | C02:511 pin affected refs kể cả ref cũ; C10:318,322,339 gọi C04 trên exact question/revision; C04:324–330 trả `NoChange`/retire có CAS; C13:351,354 refresh, không reask. V4-05 là route snapshot riêng. |
| V3-03 | Partial | C07:304–306,325, C10:252, C08:305–306,322 đã có mapping và `incomplete`; chưa chỉ exact carrier cho spec đã chọn. |
| V3-04 | Resolved | L1:265–266, C09:153,480, C10:331, C13:361 tách C10 author event Z7c theo quyết định merchant và C01 phát monitoring data. |
| N09 | Resolved | L1:253, C02:504–505, C10:318–319, C13:351 chỉ đọc task đã phát; `VerificationRequired` mới enqueue. |
| M13 / OI-04 / OI-08 | Partial | C11:277, C09:327, C10:246, C02:492 nối disposition; còn thiếu interface recovery như R-M13. |
| OI-03 | Partial | V3-02 đã đóng; C10:316 vẫn ghi route snapshot chưa map guard C04:324 (V4-05). |
| OI-07 | Partial | V3-01 đóng manifest/luật; C06:243,304–308 và C11:179,356–357 thiếu field handoff gate (V4-01). |
| OI-09 | Partial | C08:320,322 tách simulate/compare; C07:325/C10:252 còn thiếu nguồn exact criteria (V3-03). |

## Ownership, thẩm quyền và lifecycle

- **Zones:** L1:233–242 khớp C09:144–155: C01/Z1, C12/Z2 (ref), C02/Z3, C03/Z4a, C04/Z4b, C05/Z5, C06/Z6, C07/Z7a, C08/Z7b, C10/Z7c (nhân danh merchant), C13/Z8, C11/Z9. Z10 là projection tùy chọn; Z4/Z7 là tên họ vùng, không phải write target thay subzone (C09:160–163, C11:44). Commit/routing không chuyển ownership (C09:169–175,299,465); V4-04 là issuer của event Z8, không phải quyền ghi Z8.
- **Authority:** C02:486–500 kiểm effective inputs, xác lập truth; C05:204–205 dùng remaining và trả về Understand khi đổi căn cứ; C08:238,320 sở hữu assumptions; C06:159 và C13:377 chỉ ghi bàn giao/progress, không thực hiện. `HumanDecisionRecorded` không thay approval (C10:321); `GovernedDisposition` không cấp quyền sửa sổ (C11:277).
- **Duyệt BTC:** L1:282, C11:165–194: đúng 1.000.000 VND và không đổi sổ → một người; trên ngưỡng hoặc bất kỳ đổi sổ → hai người có tên, đúng quyền, `person_id` khác nhau, exact action/group digest và version. C11:175–177 là **định nghĩa duy nhất** số tiền hồ sơ gộp: cộng độ lớn dòng tiền duy nhất cùng currency/basis, không bù trừ, không chồng slice, không tách để né ngưỡng. Hai dòng 600.000 VND không thể tách → 1.200.000 VND; gói nhiều action độc lập chỉ giao khi mọi gate đủ. C05:227–230 cấp manifest, C06:158–163 và C13:186 không tính lại.
- **State machine:** Bảng C06:237–254 là chuẩn, sơ đồ không thay guard. C05:327, C10:267 chỉ bind plan đã validate/commit; C11:193–194 phân pending/reject/stale; C13:368 tách active binding và lịch sử handoff. `approved` không tự bàn giao, `RequestHandoff` tách progress và recheck khi commit. Partial trước handoff không vào monitoring; replan chỉ phần mở không đang thực hiện, không phục hồi chữ ký. V4-01/02 còn hở input và guard của đường này.

## Glossary hợp đồng thống nhất

Producer là tác giả logic, kể cả khi C10 gửi thay hoặc C09 dựng projection. Biến thể tên trong cột cuối có thể là lớp/ref khác, **không** mặc nhiên là alias có thể thay thế cùng kiểu. Consumers đọc theo scope/purpose qua C09/C10, không được cấp raw state.

| Tên chuẩn đề xuất | Owner | Producer | Consumers | Tên đang dùng / cách phân biệt |
|---|---|---|---|---|
| `NormalizedDataSnapshot` | C01 · Z1 | C01 | C02 qua C10; C03/C04/C11 theo scoped view | Source Snapshot (vùng); `SourceSnapshotCandidate` trước commit; `snapshot_ref` là exact ref, không phải payload (L1:235; C01:329–338; C09:144). |
| `CoverageReport` | C01 · Z1 | C01 | C02, C09/C10, C11, C13 qua projection | `coverage`, coverage ref và quality flags không đồng nghĩa; giữ requested/declared/usable scope/window, gaps và time basis (C01:233; C13:462). |
| `PolicySnapshot` / `PolicySnapshotRef` | C12 · Z2 giữ ref | C12 | C02/C03/C05/C07/C08/C10/C11; C13 projection | Policy/effective contract snapshot khác raw references C01; `PolicySnapshotRef` chỉ ghim bản immutable, `Conflict` không phải snapshot replacement (C09:145; C12:222,275–287). |
| `AllowedCapabilities` | C12 | C12 dựng theo snapshot/task/purpose/grant C11 | C02/C03/C05/C07/C08/C10; C13 projection | Catalog/descriptors, eligibility projection; không đồng nghĩa runtime grant/`AccessDecision` (C12:183,224; C13:79). |
| `FinancialStateRelease` | C02 · Z3 | C02; C10 commit, C09 giữ ref | C03–C08, C10/C11/C13 theo view | Financial State & Findings, release, `ReleaseCandidate` trước commit; ghim `release_id`, `as_of`, input versions và exact sub-refs (L1:236; C09:146,160; C02:488,509). |
| `Obligation` / `MoneyBasis` | C02 · Z3 | C02 | C05/C06/C07/C11/C13 | Obligation amount/remaining có basis/currency và scope; không dùng aggregate `ImpactItem`/exposure hay due basis thay `MoneyBasis` (C02:364–365; C05:229). |
| `VerificationTask` / `VerificationTaskBinding` | C02 · Z3 / C10 binding | C02 author task, C10 dựng binding qua C09 | C03/C04, C11; C05/C13 đọc ref/projection | Ambiguous finding khác task; exact `(release_id, task_key, task_version)`, binding có scope/cut/inputs, hint tùy chọn (C02:486; C10:240). |
| `EvidenceProposal` / `ClaimRef` | C03 · Z4a | C03 | C02, C04, C11; C13 chỉ provenance được phép | Evidence proposal, `EvidenceProposed` là event; `ClaimRef` chỉ exact record/field và basis khi predicate cần, không là chứng cứ đã kiểm (C03:211,280–297; C02:494). |
| `HumanQuestion` | C03 · Z4a | C03 | C04 qua C10 | Wording hint/escalation hint, không phải câu hỏi đã phát hoặc quyền trả lời (C03:213,303; C09:147). |
| `VerificationQuestion` | C04 · Z4b | C04 | C04, C10, C11, C13 theo assignment; C02 kiểm binding liên quan | Issued question/question view khác `HumanQuestion`. Giữ revision, discriminator, option, task, assignment và hạn (C04:231,324; C09:265). |
| `VerificationAnswer` / `DocumentSubmission` | C04 · hợp đồng intake; C01 · evidence Z1 | C13 gửi answer; C04 chuyển document; C01 trả exact evidence ref | C04, C01, C10; C02 chỉ nhận effective inputs | Raw answer/attachment request không phải `HumanDecision`, `Attestation` hay evidence đã commit (C01:79,221; C04:206; C10:335). |
| `HumanDecision` / `Attestation` / `Unresolved` | C04 · Z4b | C04 | C02, C11, C13 scoped | Decision ghi kết quả xác minh; attestation là fact được khai có provenance; unresolved là chưa đủ. Không dùng chữ “decision” để nhập chung `ApprovalRecord` (C04:233–235,340; C10:321). |
| `VerifiedDraftCandidate` → `ResolutionPlan` | C05 · Z5 chỉ plan | C05; C11 validate exact digest | C10/C11 pre-gate; C06/C11/C13 sau commit | Proposed action plan, draft, `EvidencePackage`, `FollowUpProposal`; command trước gate khác event `ResolutionPlanProposed` (C05:226–232,327; C09:149). |
| `ResolutionCase` / `PlanBinding` / `ActionStatus` | C06 · Z6 | C06 | C05/C07/C10/C11/C13 | Case là state/membership; binding là bản dùng được của immutable plan Z5; status theo action, không phải approval (C06:197–205,327). |
| `ActionBinding` / `GateDecision` | C11 | C11 | C06 qua C10; C13 projection | Exact action/group digest khác `PlanBinding` C06; `ApprovalSteps` là slot/CTA projection, không phải authority. V4-01 thiếu field truyền kết luận gate (C11:179,190,274; C13:186,356). |
| `ApprovalRecord` / `ValidationDecision` | C11 · Z9 | C11 ghi lựa chọn người duyệt / validator | C06/C10/C11/C13; C05/C07 dùng validation theo intended use | Approval, human sign-off khác validation pass. Cả hai khác attestation và receipt (C11:275–276,376; C09:155). |
| `ConsentRecord` | C11 · Z9 | C11 theo grant/revoke hợp lệ | C01/C09/C10/C12/C13 theo purpose/use | Consent grant/revoke và consent view; revision theo purpose, khác approval và không thay authorization hiện hành (C11:278; C13:224). |
| `HandoffRecord` | C06 · Z6 | C06 sau `RequestHandoff` hợp lệ | C05/C06/C10/C11/C13 | Receipt bàn giao đúng bản khác `ReportProgress`, không phải execution receipt. V4-02 còn thiếu khóa phi tiền tệ (C06:159–161,205; C10:326–327). |
| `GovernedDisposition` | C11 · Z9 | C11 từ `RecordDisposition` | C02 qua C10, C06/C13 đọc kết quả qua C02 | Chính danh `accepted_loss` input, không phải approval, settlement evidence hay `CaseOutcome`; durable continuation theo R-M13 (C11:277; C02:492). |
| `OutcomeEvaluation` / `ObligationOutcome` / `CaseOutcome` | C02 · Z3 / C06 · Z6 chỉ projection | C02 đánh giá; C06 chiếu | C05/C06/C07/C10/C11/C13 theo quyền | Evaluation chứa dòng obligation; outcome case chiếu và xử lý closure phi tài chính, không cộng lịch sử hoặc xem accepted loss là recovered (C02:368–369,492,507; C06:185–191,318). |
| `MerchantContext` | C13 · Z8 | C13 theo xác nhận merchant; C10 commit | C05/C07/C08/C13 | Goals/constraints/feedback đã xác nhận; `PreventionContext` là view, AI proposal không đổi Z8 (C09:154; C07:218; C13:225). |
| `StrategyRecommendation` / `ImprovementPlan` | C07 · Z7a | C07 | C08/C10/C13, C11 theo validation | Recommendation/plan candidate chưa commit; `external_steps[]` không phải action đã duyệt (C07:222–223,311–318; C06:333). |
| `ScenarioRequest` / `ComparisonRequest` | C07 · request | C07; C10 resolve và map | C08 | Hai input riêng; `SimulationContext` / `ComparisonContext` là context thực thi. Comparison dùng exact option/result/reference/criteria pins, không dùng scenario như request so (C07:299–306,325; C08:300–306; V3-03). |
| `ScenarioResult` | C08 · Z7b | C08 | C07/C10/C11/C13 | `ScenarioResultCandidate` trước commit; observed baseline giữ ref C02, projected hold/delta/assumptions thuộc C08 (C08:236–240,311–320). |
| `VPBankComparison` | C08 · Z7b | C08 | C07/C13; C10/C11 theo route/validation | `VPBankComparisonCandidate` trước commit; bốn status, exact reference option/horizon/basis; không thay bằng optional status suy từ ref (C08:241–244,297; C13:170). |
| `StrategySelection` / `RolloutRecord` / `MonitoringComparison` | C10 · Z7c / C08 · Z7b | C10 ghi lựa chọn/rollout merchant; C08 đo | C07/C08/C10/C13 | Selection khác rollout; monitoring comparison không phải `OutcomeEvaluation`. Ghim exact post-release và inputs phép đo (C09:152–153; C10:244,268; C08:242,308–309; V4-03). |
| `ScopedView<T>` / `ReadToken` | C09 (projection); quyền C11, dữ liệu theo owner | C09 lọc/che theo C11; C13 dựng screen model | C02 qua C10 và C03/C04/C05/C07/C08/C11/C13 theo catalog | Các view cụ thể: `MerchantStateView`, `RecoveryContextView`, `VerificationScopeView`, `PreventionContextView`, `SimulationBaselineView`, `GovernanceAuditView`, `EvaluationInputView`; `ScreenViewModel`, `ScopedEvidenceView` là surface C13, không được dùng token thay quyền (C09:263–270,305–306; C13:214,331–342). |
| `EventEnvelope` / `DurableRouteReceipt` | C09 · envelope / C10 · delivery | Owner author intent; C09 materialize; C10 dispatch/receipt | Consumers theo matrix; C13 readback | `AcceptedReceipt` nhận bền; `CommitReceipt` state đã commit; delivery key `(event_id, route_id, target_key)` tách envelope. `evaluate_disposition` không là envelope (C09:299–304,327; C10:302–310). |

## Event matrix

Mọi event dưới đây dispatch **sau** commit của owner; C09/C10 chỉ commit/transport và dedupe. Consumer trong bảng là consumer nghiệp vụ hoặc consumer projection qua C10, không mặc định có subscriber/transport riêng. Các hàng cuối là command/carrier nội bộ để không nhầm với event L1.

| Event / command | Producer | Consumers / phản ứng | Tài liệu nhắc tới | Ghi chú lệch |
|---|---|---|---|---|
| `DataSnapshotReady` | C01, snapshot usable đã commit | C10 pin snapshot và gọi C02 | L1:252; C01:344; C04:341; C09:469; C10:316; C12:293; C13:350 | V4-05: bỏ nhánh C04 trực tiếp; không phát khi evidence-only. |
| `ReconcileRequested` (command) | Merchant qua C13 | C10 → C02 theo scope/`as_of` | L1:252; C01:345; C09:469; C10:317; C12:293; C13:350 | Không là event snapshot, không mặc định ingest lại. |
| `FindingsPublished` | C02 · Z3 | C13 refresh/đọc task; C04 recheck câu hỏi hiện hữu; C06/C05, C07/C08 theo dependencies, C11 đọc refs theo scope | L1:253; C02:504,511; C04:337; C05:331; C06:324; C08:326; C09:470; C10:318; C13:351 | N09/V3-02 đã đóng. Không enqueue episode. |
| `VerificationRequired` | C02 · Z3 | C10 → C03/C04; C05/C06/C13 chỉ đọc task/projection khi liên quan; C11 kiểm quyền | L1:254; C02:505; C04:336; C05:332; C06:325; C09:471; C10:319; C13:352 | Exact task sub-ref mới/đổi version, không suy từ release hash. |
| `EvidenceProposed` | C03 · Z4a | C02 kiểm exact proposal/claim fields; C11 kiểm/audit | L1:255; C01:348; C03:211,297; C09:472; C10:320; C13:353 | Không ghi trực tiếp vào Z3. |
| `HumanDecisionRecorded` | C04 · Z4b | C02 đánh giá lại effective inputs; C11 audit, C13 refresh | L1:255; C01:348; C04:340; C09:472; C10:321; C13:353 | Không thay approval; withdrawal giữ history, không reask cùng gap. |
| `FindingChanged` | C02 · Z3 | C04 recheck câu hỏi; C06 recheck binding, C05 replan khi được route; C07/C08/C11 recheck; C13 refresh | L1:256; C02:506,511; C04:337; C05:333; C06:326; C08:327; C09:473; C10:322; C13:354 | C04 là nhánh chi tiết L2 dùng affected dependencies, không dispatch AI. |
| `VerifiedDraftCandidate` (command nội bộ) | C05 | C10 → C11 validate exact digest/use | L1:257; C05:327; C09:474; C10:323; C11:385 | Không phải event/plan; reject hoặc stale không ghi Z5. |
| `ResolutionPlanProposed` | C05 · Z5 hậu validation/commit | C06 bind CAS Z6; C11 audit, C13 refresh | L1:258; C05:334; C06:327; C09:474; C10:324; C11:385; C12:295; C13:355 | Không chạy validation lần đầu từ event. |
| `ApprovalRecorded` | C11 · Z9 | C06 đọc exact gate/records; C13 refresh | L1:259; C05:335; C06:328; C09:475; C10:325; C11:386; C13:356 | Không tự bàn giao; cần field gate V4-01. |
| `RequestHandoff` / `ReportProgress` (hai command) | Merchant qua C13 | C06 qua C10; handoff recheck C11, progress chỉ theo dõi | L1:260; C06:159–161,333; C10:326; C13:364 | Tách thao tác; không sinh handoff hoặc quyền hồi tố từ progress. |
| `HandoffRecorded` | C06 · Z6 | C06 theo dõi, C05 đọc history, C11 audit, C13 refresh | L1:261; C06:329; C09:476; C10:327; C11:387; C13:357 | Pin exact `HandoffRecord`; không kích lại command. |
| `OutcomeEvidenceReceived` | C01 · Z1 sau commit evidence | C02 evaluate, C06 theo dõi, C11 audit | L1:262; C01:340,346; C02:490; C06:330; C09:477; C10:328; C11:388; C13:358 | Evidence-only dùng snapshot committed sẵn có, không chế `DataSnapshotReady`. Answer document đi C04. |
| `OutcomeVerified` | C02 · Z3 | C06 chiếu/close/reopen, C05 xem phần mở, C07 phòng ngừa, C08 đọc theo scope nếu cần, C11/C13 đọc refs | L1:263; C02:507; C06:331; C07:333; C08:328; C09:478; C10:329; C11:389; C13:359 | Pin version/evaluation, gồm partial/reversal; không gọi lại C02 từ kết quả của chính C02. |
| `GoalsOrConstraintsChanged` | C13 qua C10 hậu Z8 (đề xuất chuẩn) | C07/C08 đánh giá lại phần liên quan | L1:264; C07:335; C08:329; C09:479; C10:330; C13:360 | V4-04: bảng còn ghi Merchant; tách actor và author. |
| `StrategySelected` | C10 · Z7c theo quyết định merchant qua C13 | C07/C08/C13; C11 guard trước commit | L1:265; C08:330; C09:480; C10:331; C11:390; C13:361 | V3-04 đã đóng. Không phải rollout/approval/handoff. |
| `NewMonitoringData` | C01 | C10 gọi C02 nếu cần post-release; C07/C08 khi đủ điều kiện; C13 đọc projection | L1:266; C01:347; C08:331; C09:481; C10:332; C13:362 | Producer/consumer có; mapping `comparison_spec` còn V4-03. |
| `RecordDisposition` → `evaluate_disposition` (command + continuation) | Merchant qua C13 → C11 author Z9, C10 đưa intent vào unit | C10 drain hậu commit → C02 evaluate, C06 đọc `OutcomeVerified` nếu có đổi | C02:492; C09:327; C10:246,333; C11:277,354; C13:366 | Không phải `ApprovalRecorded` hoặc event L1 mới. R-M13 thiếu interface recovery. |
| `RecordRollout` (command) | Merchant qua C13 | C10/C11 → Z7c, C07/C08 đọc; có thể giải phóng pending monitoring | C08:246; C10:244,334; C13:172 | Không phát `StrategySelected` lần nữa, không tự chứng minh hiệu quả. |
| `VerificationAnswer` / `DocumentSubmission` / `HumanQuestion` (input) | C13 / C04 / C03 | Qua C10 tới C04 / C01 / C04 | C01:79,221; C03:303; C04:206,338–339; C10:335; C13:342 | Không phải event; ghép binding/evidence sau commit, không đợi snapshot giả. |

Không tìm thấy event có tên trong §10 bị thiếu hoàn toàn producer hoặc consumer. Lệch được xác nhận là route C04 từ snapshot và attribution Z8; thiếu input của một route không đồng nghĩa event không có consumer. Policy change dùng readback C12:287/C10:254; không thêm event policy-change mặc định.

## Các nhóm [OPEN] — một quyết định cho mỗi nhóm

Mỗi nhóm có một đầu mối hợp đồng/fixture. Các component khác dẫn về đầu mối, không mở lại các quyết định `[DESIGN]`; các điểm L3 không tính thêm vào số vấn đề.

| Nhóm | Điểm mở trùng / phụ thuộc | Quyết định chung đề xuất |
|---|---|---|
| G01 · Nguồn và coverage | C01:417,420; C13:462–463; C09:295 | **C01** giữ một mapping adapter → fields/lineage/checkpoint và tenant partition, C02 định nghĩa trường dùng được. Fixture GL final-only, late evidence và input chưa map merchant; không dùng unknown như 0. Wire mapping/UX refresh L3. |
| G02 · Policy và descriptor | C12:366–370,375; C03:398; C05:428; C13:469 | **C12** là nơi chốt field authority, effective interval, descriptor và schema validator versioned; C11 cấp grant, C10 route exact change-readback. Một fixture conflict/backdate/revoke, không thêm event. |
| G03 · Verification/upload | C01:221; C03:385; C04:436; C05:439 | **C04** giữ bảng exact binding/answer/evidence/resume/retire với C02/C01/C10; chỉ recheck hậu release (V4-05), không hỏi lại cùng gap. Fixture attachment trước/sau, timeout–submit, withdrawal, retire không tạo task mới. Template, file allowlist và wire reasons L3. |
| G04 · Publication, recovery và delivery | C09:599,603; C10:427,432; C13:467 | **C09/C10** dùng một owner-bound publication contract, poll/settle riêng cho disposition (R-M13). Fixture crash trước/sau Z9, mất response, fan-out lỗi một đích, replay lệch digest; Z10, wire migration và TTL chi tiết L3. |
| G05 · Read-set/currentness | C06:149; C09:221,234; C10:152 | **C09** giữ một bảng material read-set theo capability với owner/cổng C11, thêm exact criteria/gate pins sau khi chốt. Fixture release không liên quan, đổi dependency trọng yếu, revoke giữa read–commit–egress. |
| G06 · Recovery/replan và handoff | C05:207,430,446; C06:149,440; C13:465 | **C06** làm chuẩn state/membership/alias và guard chống trùng hai loại dòng (V4-02). Một fixture replan sau partial, gộp/tách hoặc alias mơ hồ, phi tiền tệ qua hai plan versions và watch không Finding. Priority/owner UI L3. |
| G07 · Rule duyệt và provisioning | C05:428,430; C11:478; C12:368; C13:468 | **C11** giữ schema manifest, floor BTC và slot contract duy nhất; C06/C10 truyền gate versioned (V4-01). Một fixture ba biên ngưỡng, 600.000 + 600.000, đổi sổ 0 VND, unknown, phi tiền tệ, mixed, hai account cùng `person_id`, thiếu slot 2. Provisioning/TTL/maker-checker bổ sung không hạ floor. |
| G08 · Evidence, disposition, closure | C06:425,431,433; C05:439; C13:465 | **C02** chốt correlation evidence-only/disposition-only → evaluation → C06 projection, dùng carrier G04. Fixture tiền tự về trước handoff, partial, accepted loss, reversal và ticket đóng nhưng thiếu evidence. Không sinh obligation cho closure phi tài chính. |
| G09 · Mô phỏng, VPBank và đo | C02:633; C07:185,429; C08:188,212,382,403–408; C12:198 | **C08** giữ một bảng comparability/validity cho cả dự báo và đo; C07 cấp criteria spec (V3-03) và metric targets; C10 map monitoring (V4-03); C12 giữ profile có nguồn. Fixture thiếu quote/criteria, partial fit, cohort nhỏ và post-release đến trước rollout; giá trị ngưỡng/maturity L3. |
| G10 · Quyền, consent, view và retention | C01:420; C09:273,284,604; C11:481,494; C12:371,382; C13:463,468 | **C11** giữ một allowlist purpose × field/sink và retention/notice theo kind; C09/C13 enforce cả token lịch sử, cache, export/log/video. Provisioning admin/pagination L3; không mở Bank Console. |
| G11 · Budget, tick và fallback | C01:305; C03:387; C05:207; C08:290; C10:256,432 | **C10** giữ một operating profile versioned, owners/C12 khai giới hạn và fallback, không reset ledger trên retry. Fixture exhaustion, fence late result, re-arm chỉ khi có thay đổi; MVP dùng tick/drain tường minh, không hứa scheduler. |

**Tiêu chí xác nhận trước freeze:** mỗi Major có fixture contract pass ở cả producer và consumer: phục hồi Z9 khi caller mất receipt; C07 → C08 resolve cùng exact criteria sau replay; C06 dùng gate C11 khi revoke/race và chống handoff lặp dòng phi tiền tệ; C08 đo đúng KPI đã pin khi rollout/post-release đến lệch thứ tự. Với hai Minor, kiểm một issuer Z8 và không có dispatch C04 trực tiếp từ snapshot.
