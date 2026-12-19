# Finora — Integration review Component Design L2, lần 3

## Kết luận và trạng thái lần 1

**Có thể freeze L2: Không.** Đóng các Major về continuation Z9, recheck câu hỏi, manifest phi tiền tệ và đầu vào so sánh; đồng bộ hai hàng event ở overview §10. Đối chiếu bằng fixture liên component trước khi freeze. Wire format, tham số và chi tiết UI không đổi hợp đồng có thể để L3.

Nguồn ưu tiên theo `CLAUDE.md:5` và `CLAUDE.md:6`. `L1` là `finora-system-overview.md` v1.1; `V1`/`V2` là `_integration-review.md`/`_integration-review-v2.md`; `Cnn:dòng` là số dòng trong file `docs/components/cnn-*.md` tương ứng. **Resolved**: đã chốt hợp đồng L2, không hàm ý đã chạy fixture; **Partial**: đã sửa nhưng còn lệch; **Not resolved**: chưa thấy sửa có hiệu lực. Changelog không thay bằng chứng từ hợp đồng đang áp dụng.

| ID lần 1 | Trạng thái | Bằng chứng và kết luận |
|---|---|---|
| B01 (V1:17) | Resolved | C11:165–190 chốt amount xét duyệt, `person_id`, slot và exact binding; C05:194, C06:158–163, C13:186 dẫn C11. Nhánh phi tiền tệ là V3-01, không đổi ngưỡng BTC. |
| B02 (V1:18) | Resolved | L1:257–258, C05:325, C09:149, C10:319–320, C06:327 tách command trước gate khỏi event hậu commit Z5. |
| M01 (V1:19) | Resolved | C02:367,486; C10:240; C03:280–289; C04:230,299: cùng task sub-ref/version; escalation ref/hint không thay binding. |
| M02 (V1:20) | Resolved | C04:231,299; C09:148,265; C13:154: `VerificationQuestion` riêng ở Z4b, current revision/assignment/hạn, không bắt buộc hint. |
| M03 (V1:21) | Resolved | C02:364–365; C05:187–188,227–228: `remaining` cùng `MoneyBasis`, due basis riêng; không dùng exposure thay amount. |
| M04 (V1:22) | Resolved | C02:368–369,507; C06:185–189; C10:325: exact evaluation version, obligation sub-refs/lineage/correction, không cộng lịch sử. |
| M05 (V1:23) | Resolved | L1:260–262, C06:159–161, C10:322–323, C13:156,357: merchant gửi command, C06 author `HandoffRecorded` hậu commit; `ReportProgress` riêng. |
| M06 (V1:24) | Resolved | L1:262, C01:340,346, C06:330, C10:324: C01 là producer duy nhất hậu commit Z1; C06 theo dõi, C02 đánh giá. |
| M07 (V1:25) | Resolved | C09:304 định nghĩa `EventEnvelope`; C10:298–299 tham chiếu và tách delivery receipt. |
| M08 (V1:26) | Resolved | C05:225,325, C06:247, C10:263, C13:465: watch không Finding chỉ chiếu `OrderState`, không mở case/plan/approval. |
| M09 (V1:27) | Resolved | C06:333, C10:341, C12:179, C13:172: khóa controlled strategy handoff MVP, không bind `ImprovementPlan.external_steps[]` vào Recovery. |
| M10 (V1:28) | Resolved | C09:152–153, C10:244,264,328, C08:242,246, C13:172: rollout/selection/monitoring tách owner, chỉ đo khi đủ refs. |
| M11 (V1:29) | Resolved | C08:241,244, C07:183,222, C13:170: exact `VPBankComparison` và bốn status; ref vắng không suy ra không áp dụng. |
| M12 (V1:30) | Resolved | C02:209; C12:275–285: C12 resolve policy đã pin, C02 chọn rail theo chứng cứ và tính; không fallback khi điều khoản cần dùng conflict. |
| M13 (V1:31) | Partial | C11:273,350, C02:332,492, C06:186 chốt disposition và authority. C10:246/C09:325 yêu cầu continuation cùng commit nhưng C10:329 ghi lưu hậu commit: R-M13. |
| m01 (V1:32) | Resolved | C02:408–433,509; C10:175–179: proposal/decision/evidence qua C10 và committed refs, không ghi thẳng Z3. |
| m02 (V1:33) | Resolved | `CLAUDE.md:5` và `CLAUDE.md:6` ghi đủ C01–C13, bản draft và thứ tự nguồn. |
| OI-01 (V1:95) | Resolved | C01:233–239,329–338; C09:311; C02:488: coverage, lineage và ba mốc, `as_of` tách cut, replay/restatement không ghi đè lịch sử. |
| OI-02 (V1:96) | Resolved | C01:44; C09:145; C12:170,222–224,275–285 tách raw reference, effective policy và runtime grant. |
| OI-03 (V1:97) | Partial | Binding/claim, answer/attachment, withdrawal và timeout đã có (C03:285,297; C04:206,231–236; C02:486,494; C10:240). Route recheck câu hỏi hiện hữu vẫn lệch: V3-02. |
| OI-04 (V1:98) | Partial | C09:299–304 và C10:175–182,299 đóng envelope/outbox/delivery key; exception disposition ở C10:329 còn lệch: R-M13. |
| OI-05 (V1:99) | Resolved | C09:313–323, C10:141,420 thống nhất historical/current/marker, owner quyết materiality, C11 kiểm right-to-use. |
| OI-06 (V1:100) | Resolved | L1:257–261; C06:240–254,312,327; C05:204; C10:263: exact binding hậu gate, replan phần mở, watch đúng scope và không giao trùng. |
| OI-07 (V1:101) | Partial | C11:165–190, C05:228, C12:183, C06:243, C13:186 đóng manifest tiền và slot; nhánh phi tiền tệ chưa khớp shape/gate: V3-01. |
| OI-08 (V1:102) | Partial | C01:340, C02:490,507, C06:185–191, C10:324–325 nối evidence-only và outcome; chưa thống nhất lúc lưu continuation disposition: R-M13. |
| OI-09 (V1:103) | Partial | C07:299–317, C08:237,244,318 khớp request mô phỏng, metric pins và status VPBank; thiếu mapping `ComparisonContext.criteria`: V3-03. |
| OI-10 (V1:104) | Resolved | C09:151–154; C10:244,264; C08:242,246 tách plan/context/selection/rollout/monitoring, giữ pending cho dữ liệu đến lệch thứ tự. |
| OI-11 (V1:105) | Resolved | C11:196–236,274; C09:318,396–402; C13:190: purpose/sink, consent revision, recheck và mask; retention duration/notice catalog còn L3. |
| OI-12 (V1:106) | Resolved | C10:238,242,252; C03:255–256; C04:422,424: ledger/fence, retry không reset, tick/drain MVP, owner quyết fallback/stop. |

## Tóm tắt

- Ownership và cổng nghiệp vụ chính đã hội tụ. Lần 1: **23 Resolved / 6 Partial / 0 Not resolved**.
- **Mới:** 0 Blocker / 3 Major / 1 Minor. **Tồn dư trực tiếp:** 0 Blocker / 1 Major / 1 Minor. **Tổng:** 0 Blocker / 4 Major / 2 Minor; không đếm lặp `OI-*`.
- C02/C09/C10 nhất quán cho commit-then-publish của Engine. Ngoại lệ là lúc **lưu continuation** disposition, không phải lúc dispatch event C02.
- Quy tắc BTC thống nhất về số lượt, exact version và phép cộng hồ sơ gộp. Không thấy tài liệu cấp AI quyền ghi financial truth, C05 sửa nghĩa vụ, C02 sở hữu scenario, C10 quyết nghiệp vụ, verification thay approval hay thực thi trong Finora.

## Bảng vấn đề

`R-M13`, `N09` giữ ID lần 2; `V3-*` là lỗi mới. Major ảnh hưởng tính đúng hoặc khả năng duy trì trạng thái; Minor là bảng nguồn/đích lệch dù L2 đã có đường xử lý rõ.

| ID | Mức (Blocker/Major/Minor) | Tài liệu & vị trí (file:dòng) | Mâu thuẫn | Đề xuất sửa cụ thể (sửa ở file nào, thành gì) |
|---|---|---|---|---|
| R-M13 | Major | `docs/components/c10-workflow-orchestrator.md:246`; `docs/components/c10-workflow-orchestrator.md:329`; `docs/components/c09-shared-state.md:299`; `docs/components/c09-shared-state.md:325` | C10 §5/C09 yêu cầu lưu continuation **cùng commit** disposition Z9; ma trận C10 §7 ghi «lưu continuation hậu commit». Hai cách không tương đương khi crash giữa hai lần ghi. Shape `PublicationUnit` chưa chỉ rõ carrier cho continuation không phải business event. | C10 §7 ghi «lưu intent cùng commit Z9; enqueue C02 sau commit». C09 §5 chỉ rõ carrier dùng chung (continuation nội bộ kèm exact disposition ref/version, hoặc marker bền có quy tắc dựng lại duy nhất). C10 drain/dedupe theo version, không thêm event L1. |
| V3-01 | Major | `docs/components/c05-recovery-agent.md:227`; `docs/components/c05-recovery-agent.md:228`; `docs/components/c11-trust-governance.md:165`; `docs/components/c11-trust-governance.md:173`; `docs/components/c11-trust-governance.md:434`; `docs/components/c12-policy-capability-catalog.md:183` | C05/C11 cho phép `amount = not_applicable` với action phi tiền tệ đã validate; C11 còn yêu cầu fixture claim phi tiền tệ. Dòng manifest C05 lại bắt buộc `obligation_ref`, `amount`, `money_basis`; C11 yêu cầu resolve/tính lại và không có hàng gate riêng cho ngoại lệ này. Không thể lấy unknown hay 0 giả làm basis. | C05 §5/C12 S04 chốt dòng typed `non_monetary`: exact subject/evidence refs, identity, `book_effect`, không đi vào phép cộng tiền. C11 S03 thêm hàng 1 người có tên nếu không đổi sổ, 2 nếu đổi sổ; phân biệt `unknown` (chặn) và `no_action` (không duyệt). C06/C13 chỉ đọc gate. |
| V3-02 | Major | `docs/components/c04-human-verification.md:283`; `docs/components/c04-human-verification.md:308`; `docs/components/c04-human-verification.md:325`; `docs/components/c10-workflow-orchestrator.md:129`; `docs/components/c10-workflow-orchestrator.md:314`; `docs/components/c10-workflow-orchestrator.md:318` | C04 consume tác động `FindingsPublished`/`FindingChanged` qua C10 để giữ/retire/xét mở lại câu hỏi. Registry C10 không liệt kê C04 ở cả hai hàng. Submit guard vẫn chặn bản stale, nhưng chưa có đường gọi C04 cập nhật câu hỏi đã phát khi release giải quyết gap mà không tạo task mới. | C10 §7 thêm route có điều kiện cho **câu hỏi hiện hữu** đến `C04.evaluate_trigger`, exact question ref/revision theo affected dependencies. C04 §7 trả `NoChange`/retire theo guard; không reask. Chỉ `VerificationRequired` enqueue episode mới. |
| V3-03 | Major | `docs/components/c07-prevention-improvement-agent.md:156`; `docs/components/c07-prevention-improvement-agent.md:170`; `docs/components/c07-prevention-improvement-agent.md:299`; `docs/components/c07-prevention-improvement-agent.md:317`; `docs/components/c08-strategy-simulation.md:184`; `docs/components/c08-strategy-simulation.md:305`; `docs/components/c10-workflow-orchestrator.md:250` | C07 chọn tiêu chí, C08 `compare` bắt buộc `criteria` để so theo mục tiêu. `ScenarioRequest` có goal/constraint refs và phép đo nhưng không chỉ `criteria` lấy từ field/ref nào; C10 chỉ pin request mô phỏng. Chưa có mapping cho `compare` dù `simulate` đã khớp. | C07 §7 author `ComparisonRequest` với exact result/option refs, `reference_option_ref`, `criteria_ref` từ revision Z8 và policy/descriptor đã pin, profile refs. C10 §5 resolve rồi map sang `ComparisonContext` C08 §7; thiếu tiêu chí cần thiết → diagnostic/`incomplete`. C08 không tự đổi mục tiêu hay top choice. |
| N09 | Minor | `finora-system-overview.md:253`; `docs/components/c02-financial-intelligence.md:479`; `docs/components/c02-financial-intelligence.md:505`; `docs/components/c10-workflow-orchestrator.md:314`; `docs/components/c13-merchant-experience.md:351` | C13 đã bỏ route verification khỏi `FindingsPublished`, L1 vẫn nói «tạo verification task nếu cần». C02 author task trong release; C10 chỉ dispatch episode mới qua `VerificationRequired`. | L1 §10 đổi thành refresh/đọc task sẵn có và recheck scope liên quan; ghi rõ chỉ `VerificationRequired` enqueue episode. Tách recheck câu hỏi ở V3-02 khỏi dispatch task. |
| V3-04 | Minor | `finora-system-overview.md:240`; `finora-system-overview.md:265`; `docs/components/c09-shared-state.md:153`; `docs/components/c10-workflow-orchestrator.md:327`; `docs/components/c13-merchant-experience.md:361` | L1 §10 đặt Merchant ở ô producer `StrategySelected`, trong khi §9 giao workflow ghi lựa chọn và L2 phân rõ C10 author event hậu commit Z7c. Danh tính người quyết định không phải producer mà registry kiểm. | L1 §10 tách `StrategySelected` — C10 hậu commit `StrategySelection` theo lựa chọn merchant qua C13 → C07/C08/C13; `NewMonitoringData` — C01 → C10 pin đủ refs rồi route C07/C08. |

## Kiểm lại các ID mở ở lần 2

| ID lần 2 | Trạng thái | Đối chiếu hợp đồng hiện hành |
|---|---|---|
| R-B02 (V2:56) | Resolved | L1:257–258 tách command C05 → C10 → C11 khỏi event hậu commit; C09:149, C10:319–320, C06:327 khớp. |
| R-M05 (V2:57) | Resolved | L1:260–262 tách command/notification/evidence; C10:322–324, C06:159–161, C13:156,357–358 đúng producer và ngữ nghĩa. |
| R-M13 (V2:58) | Partial | C13:366, C11:273, C02:492 nối intent → Z9 → evaluate chỉ với disposition; C09:325 và C10:246,329 chưa cùng chỉ dẫn durable commit. |
| R-OI05 (V2:59) | Resolved | C10:141 dùng đủ ba lớp C09:313–323, không lấy release ID/order làm freshness; đã phân owner và điểm sử dụng. |
| N01 (V2:60) | Resolved | C06:203,311–314,327 xuất `plan_bindings[]`; C09:150/C10:263 đồng bộ active CAS/readback; C11:487 dùng binding committed. |
| N02 (V2:61) | Resolved | C06:241,246 có replan từ `monitoring`/`unresolved` và partial trước handoff không vào monitoring; C05:204/C10:263 loại scope đang thực hiện; C13:156 tách progress. |
| N03 (V2:62) | Resolved | C01:336,340,346 → C10:248,324 → C02:466,490: typed evidence-only, pin snapshot hợp lệ cũ, digest mới, dedupe liên lane, không snapshot giả. |
| N04 (V2:63) | Resolved | C07:299–302,317; C08:237,300–303,318; C10:250: `ScenarioRequest`/metric pins, horizon và `reference_option_ref` khi cần so đã khớp. V3-03 là input của `compare` riêng. |
| N05 (V2:64) | Resolved | C03:280–285,297 định nghĩa exact record/field, provenance và basis khi predicate cần; C10:316 pin; C02:494,498–500 kiểm lại nguồn. |
| N06 (V2:65) | Resolved | C05:228 xuất dòng tiền full/partial; C12:183 cấp ID/slice predicate; C11:173,186 tính lại, chống trùng/chồng slice và bind digest. V3-01 là nhánh phi tiền tệ. |
| N07 (V2:66) | Resolved | C11:175–182,298 tách caller thiếu quyền và slot 2 chưa gán; slot 1 đủ quyền vẫn ký, pending cấm handoff. C06:243/C13:186 không tự đếm. |
| N08 (V2:67) | Resolved | C10:178,272,299,418 dùng `(event_id, route_id, target_key)` cho cùng tập route/receipt/ack; C09:304 không trộn key vào envelope. |
| N09 · Minor (V2:68) | Partial | C13:351 và C10:314–315 đã đúng; L1:253 vẫn gán bước tạo task cho `FindingsPublished`. |
| OI-03 Partial (V2:32) | Partial | N05 đóng; C04:206 và C02:486,494 nối answer/evidence/withdraw. C04:325 còn thiếu route recheck ở C10:314,318 (V3-02). |
| OI-04 Partial (V2:33) | Partial | N08 đóng; C10:175–182 khớp C09:299–304, nhưng C09:325 và C10:329 lệch thời điểm lưu disposition continuation (R-M13). |
| OI-05 Partial (V2:34) | Resolved | C09:313–323/C10:141,420 có cùng ba lớp và guard tại điểm dùng; không dùng event order. |
| OI-06 Partial (V2:35) | Resolved | R-B02/R-M05/N01/N02 đóng; C06:241–254,327 và C10:263 bảo toàn membership/binding/handoff khi replan. |
| OI-07 Partial (V2:36) | Partial | N06/N07 đóng; C11:173 so với C05:227–228 còn nhánh phi tiền tệ V3-01. |
| OI-08 Partial (V2:37) | Partial | N03 đóng (C02:490); C06:185–191 tách closure/outcome, nhưng C10:246,329 chưa thống nhất continuation (R-M13). |
| OI-09 Partial (V2:38) | Partial | N04 đóng; tại C07:299–317/C08:305 vẫn thiếu mapping tiêu chí của compare (V3-03). |

## Ownership, authority và state machine

- **Ownership §9:** C09:140–155 ánh xạ `Z1/C01`, `Z3/C02`, `Z4a/C03`, `Z4b/C04`, `Z5/C05` qua C11, `Z6/C06`, `Z7a/C07`, `Z7b/C08`, `Z7c/C10` ghi lựa chọn/khai báo, `Z8/C13` qua command, `Z9/C11`. `Z2` chỉ pin ref C12, `Z10` là projection tùy chọn C10. Các mã khớp L1:235–242 và các điểm phát hành/ghi chính (C02:509; C03:302; C04:281; C05:325; C06:327; C07:224,319; C08:242; C10:244–246,263–264; C11:266–274; C13:172). Phân biệt author với C10 là cửa commit và C09 là store; V3-04 là lệch **producer event**, không phải C13 ghi sang Z7c.
- **Authority:** C02 phát financial truth/baseline; C03/C04 chỉ thêm proposal/decision, C05 dùng remaining không sửa nghĩa vụ; C08 sở hữu giả định và tính scenario; C11 xác nhận quyền/approval, C06 quyết lifecycle/handoff, C10 điều phối; thực thi ngoài Finora. Căn cứ: L1:271–281; C02:323–332,509; C03:295; C04:233–235; C05:188; C07:317; C08:318; C10:334–341; C11:189–192; C13:154,156.
- **BTC:** `> 1.000.000 VND` hoặc **bất kỳ** đổi sổ (kể cả 0 VND) → hai người có tên và `person_id` khác nhau; đúng 1.000.000 VND, không đổi sổ → một người có quyền. C11 §4 S03 (C11:165–190) là nguồn duy nhất về **số tiền xét duyệt hồ sơ gộp**: cộng độ lớn dòng duy nhất cùng basis/currency tương thích trong một yêu cầu kinh tế không thể tách, không bù trừ; hai dòng 600.000 VND → 1.200.000 VND. Action thật sự độc lập xét riêng nhưng chỉ giao cả gói khi mọi action đủ. C05:194,228 cấp manifest, C12:183 cấp tiêu chí, C06:158–163 và C13:186 áp kết quả theo exact action/group/digest. Không mang chữ ký qua bản mới; thiếu slot hai thì pending, không bàn giao nhưng slot một đủ quyền vẫn có thể ký. Ngoại lệ phi tiền tệ xem V3-01.
- **State machine:** C06:211,239–254 tách phase case, status plan/action và outcome C02. `proposed` có thể chỉ là mốc logic; chỉ plan đã pass/commit mới bind để vào `awaiting approval`; `approved` chưa bàn giao. `RequestHandoff` có gate/currentness và chống trùng mới vào `handed off` → `monitoring`. Mất lượt hữu hiệu mà binding chưa đổi → quay chờ/chặn; thay đổi trọng yếu → supersede, giữ lịch sử. Partial trước handoff giữ phase mở hoặc về `detected`/`unresolved`; partial sau handoff giữ progress, chỉ replan slice còn mở không đang thực hiện. Terminal đã kiểm có thể đóng trước handoff; reversal có thể `reopened`, không phục hồi approval. C05:204, C10:263, C11:281–298 và C13:156,186 cùng mô hình; lấy bảng guards C06 làm chuẩn, không chỉ dựa sơ đồ.

## Glossary hợp đồng thống nhất

Owner là authority về nội dung, producer là bên author hoặc tạo projection; C10/C09 commit và route không làm đổi authority. Consumers dưới đây là các bên chính trong scope, không phải danh sách grant.

| Tên chuẩn đề xuất | Owner | Producer | Consumers | Biến thể tên đang dùng / phân biệt |
|---|---|---|---|---|
| `NormalizedDataSnapshot` | C01 · Z1 | C01 | C02 qua C09/C10, C11 theo scope | `Normalized Data Snapshot`, `Source Snapshot` (tên vùng); `SourceSnapshotCandidate` chưa commit. C01:234,326–338; C09:144. |
| `CoverageReport` | C01 · Z1 | C01, pin cùng snapshot | C02, C09/C13, C11 | `Coverage Report`, `coverage_ref` (ref); `FinancialStateRelease.coverage` không thay báo cáo nguồn. C01:233,329–331; C02:480; C13:462. |
| `PolicySnapshot` / `PolicySnapshotRef` | C12 · ref ở Z2 | C12 publish/resolve | C02, C03–C08 theo nhu cầu, C09–C11; C13 đọc metadata | `Policy Snapshot`, `effective view`; `ScopedPolicyResolution` là kết quả resolve, không phải snapshot. C09:145; C12:222,275–285; C13:79. |
| `AllowedCapabilities` | C12 projection; C11 runtime grant | C12 lọc catalog hiệu lực với grant C11 | C03/C05/C07 dùng tool/descriptor; C08 mô phỏng, C10 pin, C13 hiển thị theo scope | `Allowed Capabilities`, capability/descriptor refs; không phải `AccessDecision` hay token. C12:170,224,278–279; C08:300–303; C13:79. |
| `FinancialStateRelease` | C02 · Z3 | C02 author, C10 commit qua C09 | C03/C04 theo task; C05/C06/C07/C08/C11/C13 qua view | `Financial State`, `ReleaseCandidate` trước commit; `BaselineRef` chỉ trỏ observed slice. C02:463–481,509; C09:146; C07:219. |
| `Obligation` / `MoneyBasis` | C02 · Z3 | C02 | C05/C06/C11/C13, C07 theo scope | `remaining`, amount có basis; không thay bằng `ImpactItem`/exposure hoặc due basis. C02:364–365; C05:188; C13:221. |
| `VerificationTask` / `VerificationTaskBinding` | C02 task · Z3; C10 binding | C02 author sub-ref; C10 ghim cut/scope/inputs | C03/C04; C13 đọc projection | `Verification Tasks`; exact task sub-ref không phải binding runtime. C02:367,486; C10:240. |
| `EvidenceProposal` / `ClaimRef` | C03 · Z4a | C03 | C02 qua C10; C11 kiểm/audit | `Evidence Proposal`, proposed link; `InvestigationResult`/source evidence là loại khác. C03:275–285,297; C02:494; C09:147. |
| `HumanQuestion` (hint) / `VerificationQuestion` (câu hỏi) | C03 · Z4a / C04 · Z4b | C03 hint tùy chọn; C04 câu hỏi versioned | C04 đọc hint, C13 đọc projection câu hỏi, C10 route | `Human Question`, wording hint, `QuestionViewCandidate` chưa commit. C03:287–289; C04:230–231,299; C09:265. |
| `VerificationAnswer` / `HumanDecision` / `Attestation` / `Unresolved` | C04 định nghĩa input và author output · Z4b | Merchant qua C13 gửi answer; C04 ghi decision/attestation; C01 commit chứng từ | C04 consume answer, C02 consume effective refs, C11/C13 đọc theo quyền | `Human Decision`, `DecisionCandidate`, `DocumentSubmission` là intake handoff; không phải approval. C04:232–236,302–316; C13:154. |
| `ResolutionPlan` / `EvidencePackage` | C05 · Z5, gate C11 | C05 sau exact validation pass | C06 bind, C11 audit, C13 đọc | `Resolution Plan`, hồ sơ/phương án; `VerifiedDraftCandidate` là pre-gate. C05:226–230,325; C09:149. |
| `ResolutionCase` / `PlanBinding` / `HandoffRecord` | C06 · Z6 | C06 | C05/C07/C11/C13, C10 route | `Resolution Case`, `ResolutionStateCandidate`, case phase không là status approval; `PlanBinding` khác `ActionBinding` C11. C06:203–207,311–318; C09:150; C11:270. |
| `ApprovalRecord` / `GateDecision` | C11 · record ở Z9 | C11 ghi lựa chọn của người có tên; C11 đánh giá gate theo binding | C06/C13, C09/C10 qua refs/guards | `Approval Record`, `ApprovalSteps` là view; `ApprovalRecorded` là notification, không là record/permission. C11:175–190,272,348–353; C13:184–186. |
| `ConsentRecord` | C11 · Z9 | C11 từ grant/revoke có quyền qua C13/C10 | C09/C10, C13, C01 nếu áp dụng | `Consent Record`, `ConsentViewModel` chỉ projection; không dùng như approval hay quyền tài trợ. C01:432; C11:274,354–357; C13:190,224. |
| `GovernedDisposition` | C11 · Z9 | C11 từ `RecordDisposition` | C02 qua C10; C06/C13 chỉ đọc outcome kiểm chứng | Quyết định `accepted_loss`, không là approval sửa sổ. C11:273,350; C02:492; C13:366; R-M13. |
| `OutcomeEvaluation` / `ObligationOutcome` | C02 · Z3 | C02 | C06/C05/C07/C11; C13 qua projection | `CaseOutcome` là projection Z6; `OutcomeVerified` là event; progress không là outcome. C02:368–369,507; C06:185–189,207. |
| `ScenarioRequest` / `ScenarioResult` | C07 request / C08 result · Z7b | C07 yêu cầu, C10 pin, C08 tạo kết quả | C08 consume request, C07/C13 consume result, C11 kiểm | `SimulationContext` là input nội bộ C08; `ScenarioResultCandidate` chưa commit; observed baseline khác projected `hold`. C07:219,299–317; C08:237–240,296–318. |
| `VPBankComparison` | C08 · Z7b | C08 `compare` | C07 pin, C13 hiển thị, C11 kiểm theo scope | `VPBankComparisonCandidate` chưa commit; `vpbank_comparison_ref?` và status riêng, không suy status từ ref vắng. C08:241,244,297; C07:183,307–309; C13:170; V3-03. |
| `StrategySelection` / `RolloutRecord` / `MonitoringComparison` | C10 · Z7c ghi nhân danh merchant / C08 · Z7b đo | C10 từ command C13; C08 từ exact rollout/selection/post-release | C07/C08/C13, C11 kiểm quyền | `StrategySelected` là notification, `RecordRollout` là command; không phải `ImprovementPlan`, approval hay `OutcomeEvaluation`. C09:151–153; C10:244,327–328; C08:242. |
| `ScopedView<T>` / `ReadToken` | C09 view/cut; C11 quyền/mask; field nghiệp vụ theo owner | C09 tạo payload đã lọc | C02–C08/C10/C11 theo view; C13 tạo presentation models | `Scoped State Views`, `EvaluationInputView`, `VerificationScopeView`, `MerchantStateView`; UI view model không là artifact chính, token không là grant. L1:130,134; C09:263–269,305–311; C13:342–344. |

## Event matrix

Bảng tách author nghiệp vụ khỏi C10 dispatcher. C02 author bốn intent (C02:502–509); C09 commit artifacts/pointer/receipt/outbox nguyên tử (C09:299–304,386–387); C10 dispatch hậu commit, ack sau xử lý hoặc bàn giao bền theo route/target (C10:175–182,272,299). Có producer và consumer cho mọi tên event §10; không đồng nghĩa mọi nhánh consumer đã nối (V3-02). Nhắc tới không có nghĩa subscribe trực tiếp.

| Event / command | Producer | Consumers / route | Tài liệu nhắc tới | Ghi chú lệch |
|---|---|---|---|---|
| `DataSnapshotReady` | C01, hậu commit snapshot usable | C10 → C02 evaluate; C04 recheck có scope nếu liên quan | L1:252; C01:344; C04:329; C09:467; C10:312; C12:291; C13:350 | Evidence-only không tự tạo snapshot; partial có nhãn. |
| `ReconcileRequested` | Merchant qua C13 · command | C10 → C02 | L1:252; C01:345; C09:467; C10:313; C13:350 | Không bắt buộc ingest lại; không phải notification. |
| `FindingsPublished` | C02 | C13 refresh; C06/C05 và C07/C08 recheck; C11 đọc refs; C04 cần recheck câu hỏi hiện hữu | L1:253; C02:504; C03:305; C04:325; C05:329; C06:324; C07:325; C09:468; C10:314; C13:351 | N09: không tạo/dispatch task từ event này. V3-02: thiếu route recheck C04, không mở episode. |
| `VerificationRequired` | C02, task mới/đổi material `task_version` | C10 → C03 hoặc C04; C11 kiểm scope, C13 đọc projection | L1:254; C02:505; C03:301; C04:324; C05:330; C06:325; C10:315; C13:352 | Không suy từ đổi `release_id`; không thay approval. |
| `EvidenceProposed` | C03 | C10 → C02; C11 kiểm/audit | L1:255; C01:348; C03:302; C09:470; C10:316; C13:353 | Exact committed proposal và `ClaimRef`; không phát cho hint/abstain. |
| `HumanDecisionRecorded` | C04 | C10 → C02; C11 audit, C13 refresh scoped state | L1:255; C01:348; C03:304; C04:328; C09:470; C10:317; C13:353 | Decision/revision có provenance; withdraw đổi effective inputs, không xóa lịch sử. |
| `FindingChanged` | C02 | C06 recheck binding, C05 replan khi route, C07/C08/C11 recheck, C13 refresh; C04 cần recheck scoped dependency | L1:256; C02:506; C03:254; C04:325; C05:331; C06:326; C08:289; C10:318; C13:354 | V3-02: registry thiếu nhánh C04; không tự gọi AI từ event này. |
| `VerifiedDraftCandidate` | C05 · command nội bộ | C10 → C11 validate exact digest/use | L1:257; C05:313–325; C09:149; C10:319; C06:327 | Trước commit; C06 chưa bind. R-B02 đã đóng. |
| `ResolutionPlanProposed` | C05, hậu commit Z5 | C06 bind, C11 đối chiếu/audit, C13 refresh | L1:258; C05:325,332; C06:327; C09:149; C10:320; C12:293; C13:355 | Không chạy validation đầu từ event. |
| `ApprovalRecorded` | C11, hậu commit quyết định | C06 recheck gate; C13 refresh | L1:259; C05:333; C06:328; C09:473; C10:321; C11:382; C13:356 | Không đặt case `approved` chỉ vì nhận event, không tự handoff. |
| `RequestHandoff` | Merchant qua C13 · command | C10 → C06, gate C11 | L1:260; C06:159,244; C10:322; C13:156,357 | Exact current binding, đủ duyệt, anti-duplicate. |
| `ReportProgress` | Merchant qua C13 · command riêng | C10 → C06 | L1:260; C06:161,333; C10:322; C13:156,357 | Chỉ cập nhật progress, không tạo handoff/approval/outcome. |
| `HandoffRecorded` | C06, hậu commit Z6 | C10 route theo dõi; C05 lịch sử, C13 refresh, C11 audit | L1:261; C05:334; C06:159,329; C09:474; C10:323; C13:357 | Không phải command; R-M05 đã đóng. |
| `OutcomeEvidenceReceived` | C01 duy nhất, hậu commit Z1 | C02 lane outcome qua C10; C06 theo dõi, C11 audit | L1:262; C01:340,346; C05:334; C06:330; C10:324; C13:358 | Exact checked binding/scope; attachment answer tiếp tục C04 riêng, không chờ snapshot mới. |
| `OutcomeVerified` | C02 | C06 project/close/reopen; C05 phần mở, C07 phòng ngừa, C11/C13 đọc scoped refs | L1:263; C02:507; C05:335; C06:331; C10:325; C13:359 | Evaluation đổi trọng yếu, kể cả partial/reversal; không quay lại C02 với input cũ. |
| `GoalsOrConstraintsChanged` | Merchant xác nhận qua C13; intent sau commit Z8 qua C10 | C07 → C08 khi liên quan | L1:264; C07:329; C08:325; C09:477; C10:326; C13:172,360 | Không đổi baseline lịch sử. |
| `StrategySelected` | C10 hậu commit Z7c, theo lựa chọn merchant | C07/C08/C13; C11 kiểm trước commit | L1:240,265; C07:330; C08:326; C09:478; C10:327; C11:386; C13:361 | V3-04: ô producer L1 chưa tách actor và author. Không rollout/approval. |
| `NewMonitoringData` | C01 | C10 điều phối C02 nếu cần; C07/C08 khi đủ refs, C13 đọc kết quả | L1:265; C01:347; C07:331; C08:327; C09:479; C10:328; C13:362 | Giữ pending đến đủ rollout/baseline–selection/post-release. Không suy cải thiện từ event. |
| `RecordDisposition` | Merchant qua C13 · command nội bộ | C11 author, C10 continuation → C02 | C02:492; C09:325; C10:246,329; C11:350; C13:366 | R-M13: chỉ dispatch sau commit, marker phải bền cùng commit; không thêm event L1. |
| `RecordRollout` | Merchant qua C13 · command nội bộ | C10 ghi Z7c sau C11; C07/C08 đọc exact ref | C07:435; C08:246; C09:153; C10:244,264; C13:172 | Có thể giải phóng pending monitoring; không đồng nghĩa thực thi đã kiểm chứng. |
| `VerificationAnswer` / `DocumentSubmission` / `HumanQuestion` | C13 (answer), C04 (handoff intake), C03 (hint) | C10 route C04 / C01 / C04 tương ứng | C01:221,340; C03:303; C04:206,232,236,326–327; C13:154 | Command/handoff input, không phải ba event mới; authority các outputs không đổi. |

## Các nhóm [OPEN] — một quyết định cho mỗi nhóm

Giữ một đầu mối và một bộ fixture chung cho mỗi nhóm; các bảng cross-sync chỉ trỏ về quyết định, không mở lại phần đã `[DESIGN]`. Các nhóm dưới đây không làm tăng số lỗi trong bảng vấn đề.

| Nhóm | Điểm mở trùng hoặc còn phụ thuộc | Quyết định chung đề xuất |
|---|---|---|
| G01 · Dữ liệu, scope, coverage | C01:417,420,428; C02:625–632; C13:462–463 | **C01/C02/C09:** một mapping adapter → field/lineage/checkpoint coverage với thời gian và mức bắt buộc. Đưa GL final-only, nguồn chưa map merchant và lịch sử thiếu vào cùng fixture; giữ unknown, không suy từ cut/as_of. Chi tiết mapping L3. |
| G02 · Policy/descriptor và invalidation | C01:433; C12:364–368,373,378; C11:475; C13:469 | **C12/C11/C10:** một versioned descriptor và change-readback contract theo exact affected refs; C12 resolve, C11 cấp runtime grant, C10 route recheck, không thêm event mặc định. Fixture conflict/backdate/revoke. |
| G03 · Verification, upload và retire | C01:221,428; C03:383–386; C04:190,424–425; C13:464 | **C04/C02/C10 cùng C01/C03:** một bảng theo predicate cho eligible evidence, exact question và resume/retire; chốt V3-02. Fixture attachment trước/sau, timeout–submit, withdrawal và gap hết hiệu lực không có task mới. Định dạng/cỡ file và template chi tiết L3. |
| G04 · Publication và delivery | C01:419; C09:221,299,325,601,604; C10:418–419,424; C13:467 | **C09/C10:** một unit contract có carrier continuation nội bộ và cùng tập route/receipt/ack; chốt R-M13, đồng bộ N09/V3-04 ở L1. Fixture crash trước/sau commit Z9, fan-out lỗi một đích, key cũ lệch digest. Z10/wire/TTL L3. |
| G05 · Read-set và freshness | C06:149; C09:221,234,603; C07:420; C10:420 | **C09/C10 và owners:** một danh sách material dependencies tối thiểu theo capability, dùng ba lớp đã chốt và right-to-use hiện hành; không biến mọi ref lịch sử thành current. Fixture unrelated release, đổi dependency trọng yếu, revoke giữa read–commit–egress. |
| G06 · Recovery lifecycle và follow-up | C05:207,336; C06:149,177,253; C10:422; C13:465 | **C06/C05/C10:** một bảng follow-up/replan với membership/alias, exact slice và handoff dedupe. Fixture replan sau partial, alias mơ hồ và watch không finding. Không mở controlled strategy route MVP. |
| G07 · Duyệt, line manifest và provisioning | C05:227–228; C11:173,194,474; C12:181,366,379; C13:468 | **C11/C05/C12 cùng C06/C13:** một schema monetary/non-monetary và slot contract, chốt V3-01. Fixture ba biên ngưỡng, 600.000 + 600.000, đổi sổ 0 VND, unknown, phi tiền tệ và hai account cùng `person_id`. Provisioning/TTL L3, không hạ floor. |
| G08 · Evidence, disposition và closure | C02:634; C06:191,425,431; C10:423; C13:465 | **C02/C06/C11 cùng C01/C10:** một correlation chain evidence-only/disposition-only → evaluation → projection, dùng carrier G04; thống nhất taxonomy ca lệch sổ không có `Obligation`. Fixture tiền tự về trước handoff, partial, accepted loss không tính recovered, reversal và ticket đóng nhưng chưa có chứng cứ. |
| G09 · Mô phỏng, VPBank và đo | C02:631; C07:160,419; C08:143,156,188,259,290; C12:367; C13:466 | **C07/C08/C12/C02:** một spec cho `ScenarioRequest` và `ComparisonRequest` (V3-03), profile có nguồn, metric compatibility và monitoring eligibility. Fixture thiếu quote, partial fit, thiếu tiêu chí, cohort nhỏ, post-release đến trước rollout; không lấy 0 thay unknown. |
| G10 · Consent, view và retention | C01:420,428; C04:423; C09:602,604; C11:477–479; C12:369; C13:463,468 | **C11/C09/C13:** một allowlist purpose × field/sink và retention/notice theo kind; giữ kiểm thu hồi hiện hành cho view lịch sử, deep link, export/log/video. Pagination/rendering L3. |
| G11 · Budget, ticks và fallback | C01:305; C04:424; C05:207; C08:290; C10:252,421,424; C11:475 | **C10 và owners/C12:** một profile vận hành versioned cho caps, timeout, backoff, review cadence và fallback, giữ ledger/fence đã chốt. Fixture retry không reset, late result không promote, hết budget không mất release; MVP dùng tick/drain tường minh. |
