# C13 — Merchant Experience

**Finora · Hack4Biz S1 · Round 2 · Topic 2**  
**Version:** 1.4 · 13/12/2026 — L2 freeze + sửa đổi vai trò và C14 (§12)
**Level:** L2 — Component Architecture  
**Status:** Đã chốt L2 (freeze 12/12/2026) theo integration review lần 1–4; chưa triển khai, chưa nghiệm thu bằng fixture liên component.  
**Parent:** `finora-system-overview.md` (§2, §5, §9–§12, §14–§18); `docs/components/c02-financial-intelligence.md` (§5–§7, hợp đồng trạng thái tài chính).

## 0. Phạm vi tài liệu

C13 chuyển trạng thái đã công bố thành **hai không gian người dùng**: không gian xử lý của **kế toán merchant** (người dùng chính, hằng ngày) và màn ra quyết định của **chủ doanh nghiệp** (người mua hệ thống), và chuyển ý định của người dùng thành command có scope, phiên bản và kết quả kiểm soát được. Tài liệu không chọn framework, database, transport, schema API hay cơ chế đăng nhập production.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora và các component | Understand → Resolve → Prevention & Improvement phối hợp ra sao? |
| **L2 — Component Architecture** | **C13 và các subsystem** | **Người dùng thấy gì, dựa vào bằng chứng nào, gửi ý định đến ai và thấy kết quả gì?** |
| L3 — Subsystem & Interaction Design | View contracts, journeys, controls | Projection, state transitions, copy, focus và error mapping cụ thể ra sao? |
| L4 — Implementation | UI, integration, tests | Hiện thực và kiểm thử trên stack nào? |

- **[BTC]**: Yêu cầu chính thức; thứ bậc nguồn: published clarifications log > Case > data package (Case §9).
- **[DATA]**: Quy ước, lịch và fixture của sandbox; không phải luật cố định của UI.
- **[DESIGN]**: Thiết kế đề xuất, cần review và kiểm chứng.
- **[OPEN]**: Quyết định hoặc interface còn cần đồng bộ.
- **[PROBE]**: Quan sát/tham chiếu sơ bộ, không phải kết quả đã nghiệm thu.

## 1. Component Overview

### 1.1 Goal

1. **Overview:** Tôi đã bán, thu và nhận bao nhiêu? Khoản nào đang về, đang thiếu, là tiền của khách hoặc chỉ lệch sổ? Việc nào cần làm trước?
2. **Recovery:** Vì sao có việc này, chứng từ nào chứng minh, ai nên làm gì, ai cần duyệt và đang đến bước nào?
3. **Prevention & Improvement.** Bước nào đang gây lỗi lặp? Nên thử sửa, giữ nguyên hay đổi cách thu? Làm sao biết kết quả có tốt hơn?
4. **Kiểm soát:** Tôi đang xác minh thông tin, duyệt đúng một bản hành động, hay cho phép dùng dữ liệu vào một mục đích khác? Sau khi bấm, điều gì thực sự xảy ra?

### 1.2 Responsibility & boundary

| Trong C13 | Ngoài C13 / chỉ consume |
|---|---|
| Hai không gian người dùng (§1.4): Không gian kế toán và Màn chủ doanh nghiệp; panel chứng từ, tìm đơn, lịch sử theo ngữ cảnh; trang tri thức doanh nghiệp | Không có Bank Console, màn riêng cho đối tác, POS, GL editor, kết nối thanh toán hoặc giải ngân |
| Chiếu `ScopedView<T>` được cấp quyền thành view model; format/điều hướng, nhãn và trạng thái tải | C01 xác lập coverage nguồn; C02 xác lập số quan sát, `Finding`, `Obligation`, `VerificationTask` và `OutcomeEvaluation`; C09 cấp read model |
| Thu nhận lựa chọn, xác minh, duyệt, consent, cấu hình quyền, ghi nhận tiến độ qua command | C04 xác nhận câu trả lời; C05 lập plan, C06 quản lý case; C10 route/retry; C11 thực thi quyền, approval/consent/audit phía hệ thống |
| Thu goals, constraints, priorities, feedback; chỉ phát hành MerchantContext qua command hợp lệ | C07 đề xuất, C08 tính kịch bản/giả định; C10 ghi lựa chọn strategy; C12 quản lý policy/capability. C13 không sửa baseline |

**Kế toán merchant là người dùng chính; chủ doanh nghiệp là người mua và người quyết định** (sửa đổi 13/12/2026, thay quyết định cũ "Owner là người dùng trung tâm duy nhất"). Quyền xem và quyền duyệt do C11 cấp theo vai trò trên merchant; người được giao duyệt từ đường dẫn review chỉ nhận lát cắt được giao, không kế thừa quyền đọc toàn shop.

### 1.3 Design principles

- **Kết luận trước, chứng từ theo sau:** mỗi số nghiệp vụ có đường từ card/biểu đồ đến tập contributing records, quy tắc hoặc giả định đúng phiên bản, trong phạm vi được cấp.
- **Không cộng lại tiền ở UI:** tiền bán ≠ tiền thu ≠ tiền nhận; tiền của khách và lệch sổ có basis riêng; mục hiển thị không tự tạo tổng, net, forecast, rank hay kết luận.
- **Không có việc ≠ chưa biết:** chờ trong hạn là kết luận có nguồn; unknown/unresolved, loading, no access và stale là trạng thái riêng, không thay bằng 0 hoặc “đã khớp”.
- **Nhìn nút biết hệ quả:** “Trả lời để kiểm lại”, “Gửi duyệt yêu cầu đối soát”, “Duyệt bản này”, “Ghi nhận đã xử lý bên ngoài” là các việc khác nhau.
- **Không xác nhận thay hệ thống:** AI đề xuất, engine kiểm chứng số và bằng chứng, người duyệt có danh tính và thực thi bên ngoài Finora. C13 không có agent/tool riêng.

### 1.4 Hai không gian người dùng

| | **Không gian kế toán** | **Màn chủ doanh nghiệp** |
|---|---|---|
| Người dùng | Kế toán merchant: người dùng chính, dùng hằng ngày | Chủ doanh nghiệp: người mua, người quyết định |
| Câu hỏi | Lệch ở đâu, vì sao, xử lý thế nào, đã từng gặp chưa? | Tiền của tôi đang ở đâu, có vấn đề gì, tôi cần làm gì? |
| Màn chính | Hàng đợi chênh lệch (cảnh báo C14 ở đầu, sắp theo tiền khách → hạn → rủi ro → số tiền) + panel case 6 bước: **Chênh lệch → Truy vết → Điều tra → Tri thức & case tương tự → Đề xuất & duyệt → Kết quả & cập nhật tri thức** | Tiền của bạn (phải nhận, đã nhận, đang trong hạn, quá hạn/cần kiểm tra; **phải hoàn khách** hiện riêng khi > 0) · nguồn thu theo kênh · vấn đề cần quan tâm · hồ sơ chờ chủ duyệt · thu hồi có bằng chứng |
| Trang phụ | Câu hỏi xác minh, tri thức doanh nghiệp (đã xác minh / chờ xác nhận / hết hiệu lực), chỉ số kênh chi tiết, lịch sử case | Cải tiến vận hành, so kênh thu và phương án VPBank (C07/C08), mục tiêu và ràng buộc (Z8), consent, giá trị Finora, hồ sơ doanh nghiệp |
| Quyền mặc định [DESIGN] | Trả lời xác minh (C04); **duyệt lần 1**; ghi nhận bàn giao và tiến độ; xác nhận tri thức nghiệp vụ; báo cảnh báo lên chủ | **Duyệt lần 2** khi [C11 §4 S03](c11-trust-governance.md) yêu cầu và người duyệt có quyền; consent; chọn chiến lược; xác nhận tri thức bối cảnh |
| Không có | Màn tổng quan kiểu báo cáo cho chủ | Hàng đợi đối soát chi tiết; trace mặc định mở (chỉ mở khi bấm) |

Hai không gian dùng chung C09 view, cùng read cut và cùng nguồn số; khác nhau ở projection, thứ tự và quyền. Quy tắc duyệt không đổi theo UI: người duyệt lần 2 phải khác người lần 1 (C11 S03). Merchant không có kế toán: chủ dùng được cả hai không gian, nhưng hành động cần hai người vẫn chờ người duyệt thứ hai hợp lệ. Bộ chọn vai trò trên UI demo chỉ là phương tiện trình diễn; backend kiểm quyền.

## 2. Component context

```mermaid
flowchart LR
    ACC["Kế toán merchant — người dùng chính"] --> UX["C13: Không gian kế toán / Màn chủ doanh nghiệp"]
    OWNER["Chủ doanh nghiệp — người mua, duyệt lần 2"] --> UX
    KN["C14: tri thức, cảnh báo, hồ sơ"] --> STATE
    SRC["C01–C08: output do từng owner phát hành"] --> STATE["C09: ScopedView<T> / History"]
    GOV["C11: quyền, validation, approval, consent, audit"] --> STATE
    STATE --> UX
    UX -->|"Merchant commands, answers, approval / consent requests"| ORCH["C10: Workflow Orchestrator"]
    ORCH --> GOV
    ORCH -->|"Route tới component có thẩm quyền"| SRC
    ORCH -->|"Receipt / WorkflowStatus"| UX
    OWNER -->|"Thực thi ngoài Finora khi đủ duyệt"| EXTERNAL["Đối tác / hệ thống nghiệp vụ ngoài Finora"]
```

| Hướng | Component | Consume / cung cấp tại ranh giới C13 |
|---|---|---|
| In | C01, C02 qua C09 | CoverageReport; projection từ `FinancialStateRelease` và exact refs; không đọc CSV/raw source để tính dashboard. |
| In / out qua C10 | C04; provenance C03 qua view | **[DESIGN]** (chốt theo integration review M02 / G03) Chỉ đọc `VerificationQuestion` Z4b và scoped decision/provenance; `HumanQuestion` chỉ hint cho C04. Submit `VerificationAnswer` theo shape C04, không author `HumanDecision`/`Attestation`/`Unresolved`. |
| In / out qua C10 | C05, C06 | ResolutionPlan, EvidencePackage, FollowUpProposal; ResolutionCase, ActionStatus, CaseOutcome và version-bound handoff/progress. |
| In / out qua C10 | C07, C08 | StrategyRecommendation, ImprovementPlan, ScenarioResult, Trade-offs, Assumptions, VPBankComparison; goals, selection và phản hồi đi qua workflow. |
| Read | C09 | `ScopedView<T>`, `ReadToken`, freshness/availability, history/lineage theo scope; không có raw get. |
| In / out | C10 | **[DESIGN]** (chốt theo integration review G04) Dispatch, receipts và `WorkflowStatus` theo C10 §7; không cần event broker. |
| In / out qua C10 | C11 | Authorization, ValidationDecision, ApprovalRecord, ConsentRecord, AuditTrail; cấu hình assignment do C11 kiểm soát [OPEN]. |
| In / out qua C10 | C14 | Đọc projection tri thức, case tương tự, cảnh báo và `BusinessProfile` (V1); gửi `ConfirmKnowledge`, `RejectKnowledge`, `AddBusinessNote`, `EscalateAlert` theo C14 §7.1. Không author Z11. |
| In | C12 qua scoped view | **[DESIGN]** (chốt theo integration review G02) `PolicySnapshot` và `AllowedCapabilities` chỉ giải thích/hiển thị descriptor đã cấp; runtime grant từ C11, không có policy editor. |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

| Subsystem | Câu hỏi cần giải |
|---|---|
| S01 — Scoped Views & Evidence | Làm sao mọi thẻ, biểu đồ và panel dùng đúng run, scope và chứng từ? |
| S02 — Overview Journey | Làm sao biết tiền ở đâu và việc gì đáng chú ý mà không đọc sổ? |
| S03 — Recovery & Verification Journey | Làm sao đi từ vấn đề đến câu hỏi, phương án, bàn giao và kết quả đã kiểm? |
| S04 — Cải tiến vận hành · MerchantContext | Lỗi nào cần ngăn, nên thử biện pháp nào và đo lại thế nào? |
| S05 — Approval, Access & Consent | Làm sao hỗ trợ người được giao kiểm soát đúng bản, đúng phạm vi và mục đích? |
| S06 — Interaction & Command Delivery | Làm sao gửi đúng một ý định, phản hồi đúng trạng thái và giữ thao tác có thể tiếp cận? |
| S07 — Business Knowledge Surfaces | Làm sao kế toán dùng, xác nhận và quản lý tri thức; chủ thấy đúng cảnh báo được báo lên? |

### 3.2 Architecture overview

```mermaid
flowchart TB
    STATE["C09: scoped payload, refs, read cut"] --> S01["S01: Projection & evidence navigation"]
    S01 --> S02["S02: Overview"]
    S01 --> S03["S03: Recovery / Verification"]
    S01 --> S04["S04: Cải tiến vận hành / Context"]
    S01 --> S05["S05: Approval / Access / Consent"]
    S02 --> S06["S06: Interaction, scope and command boundary"]
    S03 --> S06
    S04 --> S06
    S05 --> S06
    S06 --> ORCH["C10: Dispatch; C11 enforces authority"]
    ORCH -->|"Receipt / refresh hint, không thay state"| S01
```

### 3.3 Ownership & interaction contracts

| Subsystem | Input | Output & authority | Không làm |
|---|---|---|---|
| S01 | `ScopedView<T>`, refs, lineage, read token | Versioned presentation models, evidence links và availability; projection chỉ cơ học | Merge các release thành một snapshot hoặc resolve raw records ngoài scope |
| S02 | Observed metrics, timing/money states, case priority | Hero, các ô số, MoneyBar/Sankey, “Sắp về”, next-step cards theo thứ tự được cấp | Tính total/exposure, hạn trả, mức ưu tiên hoặc tạo case |
| S03 | Findings, obligations, verification và case/plan views | Chi tiết bằng chứng, input xác minh, yêu cầu xử lý, theo dõi | Xác nhận nghĩa vụ, tự chọn action, tự bàn giao hay kết luận đã thu hồi |
| S04 | MerchantContext, recommendations, scenario/comparison views | Goals/constraints/feedback qua command hợp lệ (Z8), yêu cầu so sánh/chọn strategy | Sinh giả định tài chính, tính delta, ghi plan/selection thay C07/C08/C10 |
| S05 | Exact review binding, policy/assignment và governance views | Bề mặt review, yêu cầu duyệt/đổi quyền/consent; chỉ biểu diễn quyền do hệ thống cấp | Phát hành ApprovalRecord, ConsentRecord, cấp quyền hay quyết đủ duyệt |
| S07 | Projection tri thức/cảnh báo/profile từ C14 | Panel "Tri thức & case tương tự", trang tri thức, cảnh báo ở hai UI; command tri thức | Tạo/sửa tri thức trực tiếp, coi tri thức là chứng từ |
| S06 | Ý định người dùng, scope, version, receipt | Merchant Commands / VerificationAnswer / Approval/Consent Requests; trạng thái tương tác cục bộ | Mutate Shared State ngoài Z8 qua command, tự định tuyến nghiệp vụ, tự cấp quyền |

## 4. Subsystem & Algorithm Strategy

### S01 — Scoped Views & Evidence

**Vấn đề.** Một số trông đúng vẫn sai nếu lấy KPI từ release mới nhưng danh sách trỏ đến release cũ, hoặc ghép số ở các basis khác nhau. Accountant cần ít dữ liệu hơn Owner dù cùng mở một case.

**Phương pháp [DESIGN].** Mỗi surface dùng view đã lọc, gắn read cut và exact refs. Section có mốc riêng phải ghi mốc và dependency riêng; không tạo một tổng chung xuyên các section khác cut. Với số tổng, click mở breakdown có filter/basis tương ứng rồi đến `MoneyTrail` → `WhyPanel` → `SourceRef` đã che. Kịch bản dẫn tới baseline, input, nguồn hoặc giả định của C08; không tạo chứng từ giả cho số mô phỏng. S01 format VND, ngày và đơn vị; renderer có thể quy đổi giá trị/geometry đã cấp thành điểm vẽ, không tự sinh tỷ lệ nghiệp vụ, tổng hay thứ hạng.

**Phương án đã cân nhắc.** Ghép mọi payload ở client dễ làm prototype nhưng không giữ lineage/currency; dashboard gọi raw evidence rộng làm tăng quyền đọc. Ưu tiên projection phía hệ thống + drill-down theo quyền thay vì trả hết dữ liệu ban đầu.

**Edge cases.** Ref lịch sử còn nhưng record không truy cập được: hiện “Chứng từ không còn khả dụng” hoặc “Bạn không có quyền xem” theo phản hồi an toàn, không thay bằng ref mới. Unknown có lý do và scope bị thiếu; provisional không mạo nhận verified. Các checkpoint có nhiều bản ghi/candidate hiển thị riêng, không biến cạnh chưa kiểm thành đường chuyển tiền đã xác nhận.

**Còn mở [OPEN].** C09/C11 chốt metric breakdown, read-cut/pagination, quyền lookup theo `SourceRef` và projection mask cho review/export. Nếu upstream chưa cấp graph weights/segments hợp lệ, dùng bảng truy vết thay vì dựng biểu đồ suy đoán.

### S02 — Overview Journey

**Vấn đề.** Chủ shop cần nhận ra sự khác biệt giữa khoản chưa về, cần đòi, phải hoàn và chỉ lệch sổ. Số tiền nhiều hoặc nút đỏ không tự đồng nghĩa việc khẩn.

**Phương pháp [DESIGN].** Hero trả lời “Phải nhận tính đến ngày nào?”; các ô số và MoneyBar phân biệt tiền đã về, đang về, đang thiếu, tiền của khách hoặc lệch sổ theo design system. Dẫn từ bán/thu/nhận đến breakdown của C02. Chỉ dùng Sankey khi view có flow cùng basis; tiền khách trình riêng ngoài tổng tiền shop. “Việc cần làm” dùng queue được upstream ưu tiên, trong đó tiền khách xử lý trước theo Case §6.2; không lấy card đầu mockup làm policy. Tìm đơn là lối vào evidence, không là màn chính thứ tư.

**Phương án đã cân nhắc.** Bảng đơn làm landing khiến owner phải tự đọc sổ; một số signed exposure che tiền khách hoặc lệch sổ. Giữ headline ngắn, mở chi tiết theo ngữ cảnh.

**Edge cases.** Khoản `in_transit` có chứng cứ và không có việc riêng → “Sắp về / Chưa cần làm gì”, kèm hạn và lý do; chỉ hiện ngày kiểm lại nếu có next review được workflow cấp. Nếu đơn cùng lúc có finding khác cần xử lý, nhãn chờ chỉ áp cho khoản đang về. Không có việc trong phạm vi đã kiểm khác với thiếu nguồn hoặc danh sách tải lỗi. Khi không có CTA phù hợp, bỏ CTA thay vì chọn việc ngẫu nhiên.

**[DESIGN]** (chốt theo integration review M08) Watch không Finding chỉ chiếu `OrderState`, không tạo case hay approval. Hiện hạn nghĩa vụ từ C02; lịch xem lại chỉ hiện nếu owner cấp review ref hợp lệ. [OPEN] Priority/queue presentation chi tiết.

### S03 — Recovery & Verification Journey

**Vấn đề.** “Vì sao thiếu?”, “ai đang nợ ai?” và “nên làm gì?” cần ba câu trả lời khác nhau. Một bản nháp hoặc ticket đóng không chứng minh tiền đã về.

**Phương pháp [DESIGN].** Recovery có danh sách việc, câu hỏi xác minh và case theo dõi. Một `TaskRow` nói việc gì, số tiền theo đúng basis, ai phụ trách và có cần duyệt không. Panel mở theo thứ tự: kết luận ngắn → `MoneyTrail` (đơn → thu → hạn → payout/sao kê → sổ, bỏ mốc không áp dụng) → “Vì sao kết luận vậy?” → `Finding` và `Obligation` → phương án do C05 cấp → `AiDraft`/gói chứng cứ → duyệt → theo dõi. Mã nguyên nhân và rule chỉ xuất hiện khi mở rộng. Plan hợp lệ mới có CTA gửi duyệt; nếu không đủ bằng chứng thì dẫn tới xác minh hoặc review thủ công.

**Câu hỏi xác minh.** Đọc projection `VerificationQuestion` đã commit của C04 ở Z4b, đúng assignment, current `question_version` và hạn; không hiển thị `HumanQuestion` hint C03 như câu hỏi. Cho typed answer, “Tôi không biết” và chứng từ hợp lệ; gửi `VerificationAnswer` theo exact version/binding qua C10. Kiểm assignment, version và hạn khi submit. Evidence-only resume C04 khi có evidence ref C01, không đợi `DataSnapshotReady`. Chỉ C02 xác nhận fact/kết luận; decision C04 không thay approval.

**Theo dõi.** Đọc `ActionStatus`, `HandoffRecord` và `CaseOutcome` C06. Gửi `RequestHandoff` exact binding/version qua C10 sau khi có kết luận gate C11; gửi `ReportProgress` riêng để ghi tiến độ; upload evidence qua C01. UI không phát event hay coi receipt là execution/settlement. Hiện riêng “đủ duyệt, chưa bàn giao”, “đã bàn giao”, “tiến độ được báo” và “kết quả đã kiểm”. `CaseOutcome` pin `OutcomeEvaluation` C02, giữ `MoneyBasis`, remaining, partial/reversal và accepted loss có disposition; không tính accepted loss vào recovered/refunded.

**Phương án đã cân nhắc.** Chat tự do linh hoạt nhưng không bảo đảm binding hoặc sự khác biệt giữa xác minh và duyệt. Ưu tiên câu hỏi có kiểu, phần giải thích có thể mở rộng; không giả làm một agent “đang trả lời” khi chạy fallback.

**Edge cases.** Số thu thừa net khác gross phải hoàn: giữ hai dòng, hai nhãn, hai basis; không đổi dấu để suy ra action amount. `books_state=mismatch` có thể xảy ra với exposure 0; chỉ nêu “chỉ lệch sổ” nếu kết luận C02 hỗ trợ. Finding đổi trọng yếu → đọc case/plan hiện hành theo C06; giữ bản cũ ở lịch sử, không mang chữ ký sang bản mới. Nếu verifier fail, chỉ trình draft dưới dạng “Cần người xem” khi policy cho phép, không đưa tới duyệt. Nếu có fallback hợp lệ, hiển thị nguồn “Phương án mẫu” hoặc “Review thủ công”.

**[OPEN]** Nhóm câu hỏi, priority/queue presentation và copy nguồn AI/template. Handoff/progress và receipt theo C06/C10, C13 không tự đặt phase.

### S04 — Cải tiến vận hành · MerchantContext

**Vấn đề.** So phí hoặc tốc độ nhận tiền thiếu cùng kỳ/basis gây hiểu nhầm; một ước tính hấp dẫn không phải doanh thu đã cải thiện. Chủ shop có thể ưu tiên tiền về sớm hơn phí thấp.

**Phương pháp [DESIGN].** Mở từ nhóm sự cố đủ căn cứ của [C07 · Prevention & Improvement Agent](c07-prevention-improvement-agent.md#prevention-agent). Cho chủ so giữ nguyên với thử một thay đổi, xem đánh đổi, người thực hiện và điều kiện dừng. Lối so kênh độc lập vẫn mở được khi chưa có biện pháp phòng ngừa. Tách vùng “Đã quan sát” (pin `release_id` C02), “Ước tính nếu áp dụng” (C08) và “Kết quả theo dõi” (so sánh được cấp khi có post-data). Hiện window, đơn vị/basis, độ bao phủ và assumptions bên cạnh số, không giấu giả định chỉ trong tooltip. Nếu không comparable hoặc thiếu điều kiện, nói rõ lý do thay vì tự rank hoặc điền 0.

**VPBank alternative [BTC] — Case §6.3.** Hiện exact `VPBankComparison` do C08 cấp và C07 pin cho phương án ưu tiên cùng horizon/basis, kèm điều kiện, provenance và gaps. Phân biệt `not_applicable`, `no_direct_equivalent` (có thể có partial fit), `incomplete` có lý do và `compared`. Ref vắng không nghĩa không áp dụng. Không lấy phí sandbox làm báo giá VPBank, không tự tính/rank; giữ unknown nếu thiếu căn cứ. Không áp dụng yêu cầu này cho claim/refund cấp đơn.

**Goals/constraints.** Owner xác nhận thay đổi trước khi C10 commit `MerchantContext` Z8 và phát `GoalsOrConstraintsChanged`; AI chỉ đề xuất. Form có đơn vị và help text từ contract, cho phép chưa biết. Chọn kế hoạch pin `StrategySelection` Z7c theo exact plan/scenario/baseline/context, không phải approval hay rollout. `RecordRollout` gửi exact selection/plan version, mốc khai báo, window/cohort và provenance/ref C01 nếu có; C10 ghi `RolloutRecord` sau C11. Chỉ hiển thị kết quả theo dõi từ `MonitoringComparison` C08 Z7b có đủ rollout/baseline–selection/post-release. MVP khóa handoff cho controlled strategy action, kể cả có `external_steps[]`.

**Phương án đã cân nhắc.** Dùng một điểm xếp hạng tổng hợp dễ đọc nhưng giấu trade-offs/constraint; ưu tiên cùng basis và một câu tóm tắt, cho xem chi tiết khi cần.

**Edge cases.** Chỉ có baseline → vẫn xem metrics, ghi “Chưa đủ dữ liệu để so”; provider lỗi → fallback tất định có nhãn khi upstream cấp, không mạo nhận AI live. Context đổi lúc xem scenario → đánh dấu cần làm mới, giữ lịch sử; không tự chọn lại. Chưa có dữ liệu sau thay đổi → “Chưa thể đo hiệu quả”.

**[OPEN]** Copy form mục tiêu và trình tự hiển thị recommended options. Comparison/monitoring và binding theo C08/C10; S04 không tính lại kịch bản.

### S05 — Approval, Access & Consent

**Vấn đề.** Một thao tác “Xác nhận” chung dễ làm người bấm hiểu sai. Approval và consent đều cần chủ thể có danh tính, nhưng cấp các quyền khác nhau.

**Review tối giản [DESIGN].** Mở đúng action theo đường dẫn không mang quyền. Sau khi C11/C09 kiểm scope, hiện shop, việc và đối tượng/đích, số tiền + basis, lý do, evidence đã che, tác động lên sổ, bản cụ thể, trạng thái còn thiếu ai; `ApprovalSteps` hiện tên, vai trò và thời điểm theo quyền. Chỉ hiển thị hành động Duyệt/Từ chối khi hệ thống cấp; UI không dùng hidden/disabled như enforcement. Nếu là bản cũ, chỉ cho xem lý do và mở bản hiện hành nếu được cấp quyền; không tự gửi lại quyết định.

**Duyệt.** **[DESIGN]** (chốt theo integration review N06 / N07 / G07 / V3-01) Chỉ trình amount/basis hoặc `not_applicable` đã validate, từng slot/reason/CTA từ `GateDecision` C11 §4 S03 cho exact binding; không tổng hợp từ manifest, exposure hay amount đã format, không hiển thị unknown thành 0. CTA và pending theo từng slot của C11, binding stale buộc refresh, không chuyển chữ ký. C06 recheck gate lúc commit; watch không hành động không mở approval.

**Cài đặt quyền.** Trong ngữ cảnh shop, người có quyền xem người phụ trách/duyệt, phạm vi và trạng thái, gửi yêu cầu đổi assignment version. Owner/Accountant là cách phân vai ưu tiên khi phù hợp, không mặc định gán quyền hoặc buộc luồng này cho mọi merchant. Thiếu Second Approver → pending và hướng dẫn thiết lập nếu được quyền; không hạ yêu cầu duyệt hoặc tự gán account. Revocation/đổi quyền giữa hai lượt phải phản ánh trạng thái C11 trả về.

**Consent riêng [BTC].** Trước khi dùng doanh thu đã xác minh cho tài trợ hoặc mục đích khác, màn consent trình rõ mục đích, phạm vi dữ liệu, bên sử dụng và điều kiện thu hồi theo policy. Không chọn sẵn; cho từ chối hoặc để sau. Hiển thị trạng thái đã ghi nhận, phạm vi, thời điểm và tùy chọn thu hồi nếu được quyền. Rút consent chặn các lần sử dụng tiếp theo trong scope hệ thống theo C11; không hứa thu hồi mọi bản đã dùng. MVP ghi nhận consent, không giải ngân, không tự chia sẻ. Consent không cấp quyền duyệt/action hay mở quyền truy cập dữ liệu chéo shop.

**Phương án đã cân nhắc.** Role switch trong mockup thuận tiện demo nhưng không đủ làm kiểm soát. Dùng các danh tính sandbox riêng, scope hẹp, review đúng version; giữ luồng cấp quyền và consent ngoài ba màn chính.

**Edge cases.** **[DESIGN]** (chốt theo integration review G07 / G10) Từ chối, hết quyền hoặc mất truy cập ref → dùng reason/CTA C11, không lộ nội dung. Review gắn exact binding C06 §5/C11 §4; quyền và invalidation theo C11 §5/C09 §5. Provisioning/notice theo điểm mở C11, không bật review live nếu chưa có enforcement.

### S06 — Interaction & Command Delivery

**Vấn đề.** Click đúp, response muộn, nhiều tab và thay shop có thể khiến UI báo thành công sai hoặc gửi nhầm quyết định. Motion/hình đẹp không được làm mất đường chứng từ.

**Phương pháp [DESIGN].** Ghim scope và expected versions lúc chuẩn bị command. Chặn click đúp như UX; dùng idempotency và currency check phía hệ thống. Không optimistic update số tiền, approval, consent, assignment hay outcome. Hiện bằng chứng đã ghi từ receipt rồi đọc lại view; view phản hồi cũ không được phủ trạng thái của phiên mới. Khi đổi shop, xóa dữ liệu, panel, draft và query/cursor của scope cũ khỏi bề mặt; kết quả muộn được loại khỏi phiên mới. Job đã được nhận vẫn thuộc scope ban đầu, không tự hủy hoặc chạy lại ở shop mới.

**IA và visual mapping [DESIGN].** Giữ hero, ảnh bìa SVG, card, panel phải, thanh hành động tối và tokens/type của design system; gom mockup “Cần làm” vào Recovery, “Kênh thu” vào phần so kênh của S04, “Đơn hàng” vào drill-down, “Chờ duyệt”/“Nhật ký” vào hỗ trợ. Ưu tiên một CTA theo ngữ cảnh; thanh dính đáy không che nút/focus/nội dung. Giữ hướng mobile ở mốc 980/620px; không sao chép mock role toggle, số hard-code, event giả hay timer đối soát.

**Accessibility & copy [DESIGN].** Chữ tương phản ≥ 4,5:1, focus ring 3px theo design system, đích bấm ≥ 40×40px; icon-only có tên đọc được. Status có chữ/icon, không dùng màu đơn lẻ. Dialog có nhãn, focus vào panel, trap khi modal, Esc đóng và trả focus về trigger hoặc vị trí thay thế an toàn; mobile/keyboard không bị sticky bar che. Bảng mô tả Sankey/donut dùng được không cần hover. Dùng live status cho loading/receipt, lỗi form gắn trường và đọc được; tôn trọng `prefers-reduced-motion`. Dùng lời chủ shop (“Chưa có sao kê để kiểm”); không dùng “Đã gửi” cho bản nháp.

**Phương án đã cân nhắc.** Optimistic mutation phù hợp filter/tab chứ không phù hợp nghiệp vụ nhạy cảm; dùng trạng thái chờ minh bạch cho command. Không buộc realtime; nút làm mới hoặc signal từ C10 đều có thể dùng với cùng read contract.

**Edge cases.** **[DESIGN]** (chốt theo integration review G04 / G10) Nếu timeout chưa rõ kết quả, tra theo cùng key/digest và receipts C10 §7/C09 §5; không dùng key mới cho cùng command. Cache/links bị recheck theo C11 §5; có thể triển khai sync trong MVP mà không thay semantics. [OPEN] Presentation của refresh khi mạng lỗi.

### S07 — Business Knowledge Surfaces

**Vấn đề.** Tri thức chỉ có ích nếu kế toán thấy đúng lúc, biết mức căn cứ, và sửa được khi sai. Chủ chỉ cần thấy cảnh báo đáng quyết định, không cần toàn bộ kho tri thức.

**Phương pháp [DESIGN].** Bước 4 của panel case hiển thị tri thức C14 cắt theo mốc của case, mỗi mục có nhãn tier (`chính sách` / `quan sát, n = …` / `đã xác nhận bởi …` / `giả thuyết AI — chưa dùng làm căn cứ`) và nút mở nguồn. Case tương tự hiện danh sách đặc trưng đã khớp và kết quả. Bước 6 cho kế toán: xác nhận/sửa/bác giả thuyết, đánh dấu câu trả lời xác minh "lưu làm tri thức", thêm ghi chú. Trang tri thức chia ba nhóm: đã xác minh, chờ xác nhận, hết hiệu lực/cần xem lại. Cảnh báo C14 ở đầu hàng đợi kế toán; nút "Báo chủ doanh nghiệp" gửi `EscalateAlert`. Màn chủ hiện cảnh báo đã được báo lên và sự cố lớn có tiền khách.

**Edge cases.** C14 không khả dụng → panel ghi "Chưa có tri thức cho case này", không chặn luồng. Mục đã đổi phiên bản khi đang xác nhận → lỗi phiên bản, tải lại. Tri thức `hypothesis` không bao giờ hiển thị như kết luận.

<a id="experience-vnext"></a>

### Hai giao diện cho sáu giá trị · vNext 15/12/2026

[Thiết kế mục tiêu](../plans/2026-12-15-six-core-values-spec.md) · Chưa nghiệm thu trên phần mềm.

Giữ Không gian kế toán và Màn chủ doanh nghiệp. Các bước thao tác trong một hồ sơ có thể đổi theo trạng thái. Không tạo sáu mục điều hướng chỉ để phản ánh sáu giá trị. Phần này thay định hướng tư vấn tự do chung ở các ghi chú trước đối với bản đích.

| Giá trị | Kế toán cần thao tác | Chủ cần quyết định |
|---|---|---|
| Detection | Lọc chặng lệch, mốc phát sinh hoặc đến hạn, mở dòng nguồn từ nhóm và xem số chưa phân bổ | Xem theo cửa hàng, kênh, số đơn và tiền ảnh hưởng. Tách phần phải giữ cho khách khỏi tiền đang chờ hãng |
| Investigation | Mở bằng chứng và phản chứng, trả lời một phần, chuyển người biết hoặc ghi chưa biết | Thấy điều gì đủ căn cứ, còn thiếu gì và việc nào cần chủ lên tiếng |
| Resolution | Kiểm gói nháp, bảng phân bổ, tài liệu thiếu, đối tượng và bản sẽ bàn giao. Sửa, lưu hoặc trình đúng phiên bản | Xem phần khác biệt, ký theo quyền hoặc yêu cầu xem lại có lý do. Không diễn đạt duyệt là đã chi |
| Tracking | Nhận việc, ghi lời hẹn, nối phản hồi, xem phần đã khớp và phần còn mở. Kết ca giữ cả việc ngoài khoảng lọc | Thấy ai giữ việc, mốc bị lỡ, quyết định đang chờ và kết quả có căn cứ |
| Prevention & Improvement | Từ nhóm lỗi, chỉ dòng đúng để so và kiểm kết quả thử trên kỳ sau | Tại khu vực “Cải tiến vận hành”, xem sự cố gốc, giữ nguyên và thử thay đổi, người triển khai, điều kiện dừng và lần đo. Lối so kênh riêng vẫn có khi không cần can thiệp |
| Business Memory | Xem “Lần trước”, “Lần này”, “Việc tiếp theo” cạnh bước cần đến. Kiểm nguồn, đề nghị lưu, sửa hoặc rút theo quyền | Xem bối cảnh đã xác nhận, ràng buộc và biện pháp từng thử riêng của điểm bán. Thông tin bị giới hạn không lọt vào tóm tắt |

**Quy tắc hiển thị.** Luôn giữ tên cửa hàng và mốc dữ liệu gần quyết định. Khi chuyển phạm vi, xóa nội dung cũ khỏi vùng đang xem, hủy hoặc bỏ qua phản hồi cũ, kiểm lại quyền trước khi mở nháp đã lưu. Nếu nguồn trễ, ưu tiên thông báo thiếu nguồn thay vì tạo hàng loạt kết luận thiếu tiền. Nếu thiếu bằng chứng, hiển thị nút xin chứng từ hoặc hẹn kiểm thay nút yêu cầu trả tiền. Khi không có vấn đề đủ căn cứ, nêu phạm vi đã kiểm và giữ nguyên. Không chạy tư vấn để lấp chỗ trống.

### “Căn cứ áp dụng” ngay trong hồ sơ · vNext 15/12/2026

Người dùng chọn “Xem căn cứ” hoặc hỏi thêm ngay tại dòng cần quyết định. C13 chuyển câu hỏi tới C10, C11 kiểm quyền trước khi tra và khi mở nguồn. [Kết quả tra cứu C12](c12-policy-capability-catalog.md#policy-agent) tách riêng từng ý. Kế toán xem nguồn, điều mục, phiên bản, ngày hiệu lực và phạm vi. Chủ xem phần ảnh hưởng tới số tiền, thủ tục hoặc phương án cần chọn. Tách điều khoản của ngày giao dịch khỏi cách nộp hồ sơ hôm nay.

| Kết quả | Cách hiển thị |
|---|---|
| `resolved` | Nêu điều khoản từ bản đã công bố, mở đúng đoạn gốc theo quyền. Tách chứng từ nối điều khoản với giao dịch. |
| `candidate` | “Nguồn đang chờ xác nhận”. Cho người có quyền mở đề nghị xem xét, không cho dùng như quy định đã áp dụng. |
| `conflict` hoặc `insufficient` | Nêu điểm chưa thống nhất hoặc tài liệu thiếu và người cần xác minh. Chỉ chặn thao tác phụ thuộc. |
| `denied` | “Bạn chưa có quyền xem căn cứ này”. Không hiện trích dẫn, tên tệp hoặc số kết quả. |

Khi có bản mới, đánh dấu phần bị ảnh hưởng, lý do và việc cần kiểm lại trước khi ký. Không biến hai màn hiện có thành trình sửa chính sách. Nếu S09 được bật, nêu rõ nguồn chính thức công khai và phạm vi tìm kiếm. Không gửi nội dung hồ sơ ra ngoài.

**MVP vận hành đích.** Màn đang mở nhận thông báo thay đổi hoặc kiểm phiên bản khi nối lại. Nếu bị rút quyền thì xóa phần hiển thị bị hạn chế và từ chối phản hồi cũ. Khi mất kết nối, hiển thị lần kiểm gần nhất và khóa thao tác cần xác nhận lại. C11 vẫn chặn tại máy chủ dù giao diện chưa nhận cập nhật.

## 5. Shared Domain Model & Data Flow

### 5.1 Model và ownership

Tên view model dưới đây là **[DESIGN]** của C13, không thay tên artifact của upstream. Không lưu chúng như state tài chính mới.

| Khái niệm | Thành phần thiết yếu và nguồn |
|---|---|
| `ScreenContext` | Shop hiện tại, surface, scope được phép, read mode, projection version, read cut/token; timestamp `as_of` của release khác thời điểm publish và lần refresh. |
| `MoneyDisplay` | Giá trị/đơn vị/basis, kỳ và coverage, known/unknown/assumed và verification status, owner ref, breakdown/evidence refs, formatter; giữ giá trị machine-readable để so với nguồn. |
| `OverviewViewModel` | Metrics, `OrderState`/timing projections, breakdown, `Sắp về`, cờ coverage và next-step đã cấp; quan sát pin `FinancialStateRelease.release_id`. |
| `RecoveryViewModel` | `finding_key` + version của `Finding`, `Obligation` ref/amount/remaining, `VerificationTask` và question version, ResolutionPlan/Case/ActionStatus, `OutcomeEvaluation` ref nếu có. Order không phải đơn vị mặc định của mọi finding/case. |
| `PreventionViewModel` | `MerchantChannelMetrics` C02; StrategyRecommendation/ImprovementPlan C07; ScenarioResult/Trade-offs/Assumptions/VPBankComparison C08; selection do C10 ghi, context revision. |
| `ActionReviewViewModel` | Case/action + exact plan/version, validations/dependencies, amount/basis, assignment/approver steps, status và reason do C06/C11 cấp; không phải bearer authority. |
| `ConsentViewModel` | Purpose/scope, nội dung đồng ý hiện hành, revision, grant/revoke status, thời điểm và quyền điều khiển theo C11. |
| `MerchantContext` (Z8) | Goals, constraints, priorities và feedback do merchant xác nhận, subject/ref và revision; không chứa số mô phỏng hay role; loại giá trị/đơn vị cụ thể [OPEN] với C05/C07/C08/C09. |
| `InteractionDraft` / receipt | Input cục bộ chưa gửi / kết quả workflow theo command identity và scope; draft không phải publication hoặc action execution. |

`release_id` pin đúng cắt dữ liệu để giải thích và tái đọc. `finding_key` giữ identity theo hợp đồng C02; version mới chỉ khi C02 xác định thay đổi trọng yếu. Một release mới không mặc nhiên làm mọi finding hoặc approval hết hiệu lực: hệ thống kiểm exact action binding và dependency, UI phản ánh quyết định do C06/C11/C10 cấp. Không dùng hash của `release_id` làm thứ tự thời gian.

### 5.2 Transformation và trạng thái trải nghiệm

1. **Request:** surface chọn mục đích, subject và `active`/`historical`; server xác lập principal và scope. Với panel nối tiếp, yêu cầu exact ref/read cut tương ứng, không tự chọn bản mới.
2. **Project:** C09 đọc artifact đã commit và lọc/che theo C11. C13 ánh xạ label, presentation component và đường mở rộng; không tính lại tổng hay suy diễn khả năng duyệt từ role.
3. **Render:** kết luận + trạng thái kiểm + thời điểm → chi tiết cùng basis → chứng từ/assumptions. Khi mốc ngày khác nhau, ghi “Số liệu đến …”, “Bản công bố …” và “Lần kiểm tra cập nhật …” theo metadata thực có.
4. **Capture:** action/answer/selection/context mang subject/version từ view đã trình. Gửi C10 qua C11; chỉ MerchantContext được C13 author qua command hợp lệ. Các quyết định khác do owner tương ứng phát hành.
5. **Read back:** receipt có thể xác nhận đã nhận yêu cầu mà chưa có state mới; chỉ đổi kết luận/approval/outcome sau receipt commit phù hợp hoặc đọc đúng state đã công bố.

| Tình trạng do view/workflow cấp | C13 hiển thị | CTA |
|---|---|---|
| `current`, dữ liệu đủ cho phạm vi nêu | Mốc dữ liệu, số và chứng từ; empty chỉ khi scoped list thật sự rỗng | Theo AllowedCapabilities hiện hành |
| `in_transit`, không có việc cho khoản này | “Sắp về / Chưa cần làm gì” + hạn, lý do; số dự kiến theo hợp đồng không là tiền đã nhận | Xem đường tiền; không gửi duyệt chỉ để chờ |
| Unknown / unresolved / partial coverage | “Chưa đủ dữ liệu để kết luận”, phần đã biết có phạm vi riêng | Trả lời xác minh / xem nguồn thiếu nếu có quyền |
| Superseded / references lệch hoặc freshness không rõ | “Bản cũ” hoặc “Chưa kiểm được phiên bản”; mốc cuối khả dụng | Làm mới; review lịch sử read-only, không ký bản không xác nhận được |
| Historical | “Đang xem số liệu lịch sử” + mốc và exact refs | Không mutation theo workflow hiện hành từ bản lịch sử |
| Pending workflow / chưa có kết quả | “Đang kiểm lại” hoặc “Chưa xác nhận yêu cầu đã được ghi nhận” tùy receipt | Đọc lại/tra cùng request; không tạo ý định trùng |
| Unavailable / denied | Cảnh báo thiếu dữ liệu hoặc phản hồi quyền trung tính, không thay bằng 0 | Thử lại có điều kiện; không bypass scope |

```mermaid
stateDiagram-v2
    state "Đang sửa" as Editing
    state "Đang đợi receipt" as Sending
    state "Chưa rõ kết quả" as Uncertain
    state "Đã nhận, đang xử lý" as Pending
    state "Đọc trạng thái đã công bố" as ReadBack
    state "Bản đã đổi, cần xem lại" as Refresh
    state "Bị từ chối" as Rejected
    [*] --> Editing
    Editing --> Sending: submit
    Sending --> Uncertain: timeout
    Sending --> Pending: accepted
    Sending --> ReadBack: committed
    Sending --> Refresh: stale
    Sending --> Rejected: denied
    Uncertain --> Pending: receipt found
    Uncertain --> ReadBack: commit confirmed
    Uncertain --> Sending: safe retry
    Pending --> ReadBack: published
    Pending --> Refresh: conflict
    Pending --> Rejected: failed
    Refresh --> Editing: explicit user review
    ReadBack --> [*]
    Rejected --> [*]
```

Đây là state machine của **tương tác ghi**, không định nghĩa state machine của verification, case, strategy hay consent. `committed` chỉ nói về thao tác tương ứng; commit approval không đồng nghĩa đủ duyệt, bàn giao hay thực thi.

## 6. Execution Lifecycle

### 6.1 Read → decide → submit → read back

```mermaid
sequenceDiagram
    actor User as Owner or scoped reviewer
    participant UI as C13 Merchant Experience
    participant Views as C09 Scoped Views
    participant WF as C10 Workflow
    participant Gov as C11 Governance
    participant Own as Owning component
    User->>UI: Open a screen or action
    UI->>Views: Read scoped projection
    Views-->>UI: Filtered view, refs, freshness
    User->>UI: Confirm one explicit intent
    UI->>WF: Command with expected refs and idempotency key
    WF->>Gov: Check current scope, permission and binding
    alt Allowed and current
        WF->>Own: Route validated intent
        Own->>Views: Publish through authorized commit path
        WF-->>UI: Receipt or pending workflow status
        UI->>Views: Read committed state
        Views-->>UI: Updated scoped view
    else Stale or denied
        WF-->>UI: Safe error and refresh guidance
        UI-->>User: Show reason, do not auto-resubmit
    end
```

Sơ đồ là thứ tự logic; owner có thể là C11 với approval/consent, C13 với MerchantContext qua command hoặc C06 với progress. C09/C10 vẫn kiểm currency khi commit; pass ở bước kiểm quyền không thay commit guards.

### 6.2 Vòng xác minh, phục hồi và thích ứng

| Vòng | Trigger / feedback | Giới hạn tại C13 |
|---|---|---|
| Understand | `ReconcileRequested` hoặc dữ liệu mới → C02 → `FindingsPublished`; câu trả lời C04 → C02 kiểm lại | Giữ bản đã công bố khi chạy; chỉ trình câu hỏi còn hiệu lực. Không tự áp câu trả lời hoặc hỏi lặp khi unresolved. |
| Resolve | Plan đã validate → C06/C11 duyệt → handoff → theo dõi → chứng cứ mới → `OutcomeVerified` nếu C02 xác nhận | Merchant có thể báo tiến độ; UI không mở lại/đóng case hay báo thu hồi theo click. |
| Prevention & Improvement | Sự cố đủ điều kiện → C07 đề xuất, C08 so sánh → chủ chọn thử, hoãn hoặc giữ nguyên → đo khi có bằng chứng áp dụng và dữ liệu kỳ sau | Không tự thay đổi goals, áp strategy hoặc tạo vòng refresh/replan khi người dùng chỉ xem. |

C03/C05/C07 sở hữu vòng **Goal → Observe → Plan → Act (tools) → Evaluate → Adapt/Stop** theo overview §12. C13 consume output đã kiểm, nguồn/tình trạng verifier, lý do dừng và fallback nếu được phép trình; không hiển thị chain-of-thought hay tool log thô. Budget, tool scopes và stop conditions thuộc L2 của agent [OPEN], không dùng timeout giao diện thay cho budget agent.

### 6.3 Retry, concurrency và lịch sử

- Một ý định logic có một idempotency key trong merchant/operation scope; retry giữ nguyên payload và expected refs. C10/C09/C11 chịu trách nhiệm dedup theo contract. Cùng key khác payload là lỗi, không được ghi đè.
- Nếu request đã được nhận, tra workflow/receipt thay vì gửi command mới. Retry hữu hạn theo chỉ dẫn; deny, schema invalid, policy conflict hoặc version mismatch không retry cùng ý định sau khi nạp bản mới.
- Conflict: giữ văn bản draft không nhạy cảm trong cùng scope nếu an toàn, mở diff/nhắc review, yêu cầu xác nhận lại với phiên bản hiện hành và key mới. Không tái sử dụng sign-off hoặc đổi target ngầm, kể cả khi chỉ khác ở tab khác.
- `FindingsPublished` và các refresh hints làm UI đọc lại C09; thông báo lặp, đến muộn hoặc khác shop không được ghi state vào view. Read-back không dùng ticket, toast, thời gian chạy hay polling timeout để suy ra nội dung nghiệp vụ.

## 7. Public Interface & Decision Authority

### 7.1 Logical interface [DESIGN]

```text
open_surface(request: ViewRequest, caller: TrustedReadContext)
  -> ScreenViewModel | SafeReadError
open_evidence(subject_ref, source_or_lineage_ref, view_binding, caller)
  -> ScopedEvidenceView | SafeReadError
dispatch_intent(intent: UserIntent, caller: TrustedCommandContext)
  -> Receipt | WorkflowStatus | SafeCommandError

UserIntent = Merchant Command | VerificationAnswer | Approval Request | Consent Request | RecordDisposition | KnowledgeCommand
IntentBinding = { subject_refs, expected_versions, idempotency_key, selected_scope }
```

Tên signature chỉ mô tả ranh giới. Đọc qua C09 `read_view` / `history` / `lineage`; `dispatch_intent` chuyển command vào C10. `selected_scope` là yêu cầu chọn scope, không cấp scope. Principal, thời điểm tin cậy, quyền và binding thực do hệ thống xác lập. `VerificationAnswer` consume kiểu của C04; approval/consent dùng refs và revisions C11; không đưa PII buyer hoặc số do client tự tính vào các khóa này.

**Output contract.** View model giữ scope, exact refs, freshness/availability, trạng thái xác minh, basis và provenance. `AcceptedReceipt` chỉ nhận bền, `CommitReceipt` cho biết artifact/ref đã ghi, không phải assurance còn active hay consumer đã áp dụng. Rejected/unknown có hướng refresh hoặc retry cùng key/digest và correlation. [OPEN] Wire/error mapping chi tiết L3.

### 7.2 Event / command boundary (overview §10)

| Event / command | Producer → consumer / vai trò C13 |
|---|---|
| `DataSnapshotReady` / `ReconcileRequested` | C01 / merchant qua C13 → C10 gọi C02. C13 chỉ gửi yêu cầu đối soát, không phát snapshot. |
| `FindingsPublished` | **[DESIGN]** (chốt theo integration review N09 / V3-02) C02 hậu commit → C13 refresh projection và đọc task sẵn có; recheck case/baseline và câu hỏi hiện hữu theo C10 §7. Chỉ `VerificationRequired` enqueue episode. |
| `VerificationRequired` | C02 → C03 hoặc C04 qua C10; C13 chỉ consume question/task projection, không thay routing. |
| `EvidenceProposed` / `HumanDecisionRecorded` | C03/C04 → C02 kiểm tra và đánh giá lại; C13 gửi answer request, không emit decision/evidence intent thay C03/C04. |
| `FindingChanged` | C02 → C10 định tuyến recheck theo §7, gồm C04 nếu ảnh hưởng câu hỏi hiện hữu. C13 đọc lại projection finding/case/strategy/question theo quyền, không tự invalidate version hay hỏi lại. |
| `ResolutionPlanProposed` | C05 hậu commit Z5 → C06 bind exact validation/plan; C13 đọc projection, không gọi gate lần đầu từ event. |
| `ApprovalRecorded` | C11 → C06 kiểm đủ người và đúng bản trước handoff; C13 refresh `ApprovalSteps`, không tự ghi approval hoặc bàn giao. |
| `HandoffRecorded` | C06 hậu commit `HandoffRecord` → C13 refresh; khác `RequestHandoff` và `ReportProgress`. |
| `OutcomeEvidenceReceived` | Chỉ C01 sau commit evidence có binding đã kiểm → C02/C06 qua C10. Merchant nộp qua C13, không phát event. |
| `OutcomeVerified` | C02 → C06/C07; C13 đọc outcome projection và `OutcomeEvaluation` ref, không xác minh thay engine. |
| `GoalsOrConstraintsChanged` | Merchant xác nhận qua C13 → C10 commit `MerchantContext` Z8 rồi phát intent; C07 chạy lại phần liên quan, không đổi baseline cũ. |
| `StrategySelected` | **[DESIGN]** (chốt theo integration review V3-04) Merchant quyết định qua C13; C10 là author sau commit `StrategySelection` Z7c, route C07/C08/C13. C13 refresh, không suy rollout/approval. |
| `NewMonitoringData` | C01 → C10 chờ rollout, baseline/selection và post-release; C13 chỉ đọc `MonitoringComparison` C08 khi được cấp. |

Các command nội bộ **[DESIGN]** gồm `VerificationAnswer`, `RequestHandoff`, `ReportProgress`, `RecordRollout`, `RecordDisposition`, approval/consent requests, đổi assignment, kịch bản và feedback theo quyền. Không tạo event L1 mới từ command; accepted chỉ xác nhận nhận bền.

**[DESIGN]** (chốt theo integration review R-M13 / G08) UI chỉ cho người có quyền gửi `RecordDisposition` theo C11 §7: exact obligation/scope/basis, explicit choice, căn cứ, expected revisions và command identity. C11 author Z9; C10 route evaluate hậu commit. Hiện đã nhận/đã commit riêng với kết quả đã kiểm; chỉ đọc `accepted_loss` từ `OutcomeVerified`/projection C06, không dùng `ApprovalRecorded` hay receipt làm outcome.

**[DESIGN]** (chốt theo integration review N02 / G06) Chiếu active plan/binding mới và khối progress/handoff lịch sử từ C06 riêng biệt, kể cả phần đã giao vẫn đang theo dõi khi case chờ duyệt lại. Partial trước handoff không gắn nhãn monitoring nếu C06 chưa chuyển; không hiển thị lại CTA bàn giao cho slice đã giao hoặc khóa chống trùng của C06.

### 7.3 Decision authority

| Quyết định | Code (owner) | AI | Human |
|---|---|---|---|
| Số tiền, hạn, finding, obligation và outcome tài chính | C02 xác lập/kiểm, C13 chiếu theo C09 | C03 đề xuất chứng cứ | Xác nhận tình huống/chứng từ theo quyền |
| Chọn hành động/kịch bản | C11/C12 kiểm action hợp lệ theo policy; C06 quản lý phiên bản; C08 tính và đối chiếu scenario | C05/C07 đề xuất trong giới hạn | Chọn/sửa trong giới hạn, đặt goals/constraints |
| Approval, assignment, consent | C11 xác minh danh tính, policy, version và audit; C06 kiểm trước handoff | Không có quyền | Người được cấp quyền quyết định tường minh |
| Handoff và thực thi | C06 ghi handoff/progress, không chuyển tiền/gọi hệ thống thật | Không thực thi | Thực hiện bên ngoài Finora sau đủ duyệt; có thể báo trạng thái |

## 8. Integrity, Safety & Failure Handling

| Failure mode | Hành vi C13 (không thay quyết định upstream) |
|---|---|
| Thiếu snapshot/coverage hoặc ngày hạn chưa biết | Hiện phần có nguồn + giới hạn; nhãn “Chưa có dữ liệu” / “Chưa rõ hạn”; không hiển thị 0, quá hạn hoặc đã khớp theo mặc định. |
| C02 integrity fail, rule/policy xung đột, lần reconcile thất bại | Không render candidate như current. Nếu C09/C11 vẫn cho đọc bản đã công bố, giữ read-only và mốc; không hạ gate để duyệt. |
| C03/C05/C07 timeout, hết budget hoặc output reject | Giữ core C02; nếu có output hợp lệ từ upstream thì gắn “Review thủ công”, “Phương án mẫu” hoặc “Khuyến nghị theo quy tắc”; nếu không có, nói chưa có đề xuất. Không giả animation/token AI live hoặc huy hiệu kiểm đã pass. |
| Receipt mất / hai tab / click đúp | Tra cùng key; không optimistic approval, không tạo bản mới hoặc tạo lại case. C10 chịu retry nghiệp vụ. |
| Plan, case, role hoặc policy đổi giữa lúc mở và ký | C11/C06 từ chối thao tác không còn hợp lệ; C13 hiển thị lý do theo quyền, yêu cầu mở đúng bản. Bản cũ chỉ đọc, không mang chữ ký sang. |
| Thiếu người duyệt thứ hai / cùng principal ở hai vai | Giữ pending, hiển thị lý do/thiết lập theo quyền. Không handoff khi chưa có quyết định hợp lệ từ C06/C11. |
| Hồ sơ đã bàn giao nhưng chưa có đối chứng | “Đã ghi nhận, chờ kiểm chứng”, không cộng recovered hoặc báo đóng theo ticket. Show remaining chỉ khi owner cấp. |
| Scenario chưa đủ căn cứ, comparison hết hiệu lực | Giữ baseline quan sát; dán nhãn ước tính/lịch sử/chưa đủ dữ liệu, không hợp nhất số hoặc xếp hạng lại. |
| Consent chưa có/đã rút/khác purpose | Không bật đường sử dụng phụ; C11 kiểm lại tại điểm dùng. UI không hiển thị “đã chia sẻ” chỉ vì đã consent. |
| Link chéo shop, quyền bị rút, response cũ đến muộn | Trả lỗi trung tính; không lộ số, tên, counts hoặc đối tượng tồn tại. Loại dữ liệu ngoài scope hiện hành trước khi render; C09/C11 vẫn kiểm server-side cho mọi read/write/export. |
| Dữ liệu nguồn/chứng từ/copy AI chứa PII hoặc nội dung không tin cậy | Chỉ trình projection đã mask/allowlist; escape nội dung, chặn đường mở ngoài scope. Prompt, log, export, video dùng dữ liệu tối thiểu và che buyer PII; không chỉ che bằng CSS. |
| Biểu đồ, ảnh bìa hoặc motion không khả dụng | Giữ số, nhãn, bảng đọc được và đường chứng từ bằng bàn phím; không chặn luồng nghiệp vụ. |

**Graceful degradation [DESIGN], overview §16.** MVP có thể chạy reconcile/refresh theo yêu cầu, tick và post-snapshot bằng fixture gắn nhãn, không giả scheduler hoặc connector thật. Giảm motion, độ giàu của chart, độ rộng của strategy catalog và tự động hóa thông báo trước khi giảm phạm vi bắt buộc; không giảm tính đúng, scope, audit, independent approval hoặc consent. Nếu nguồn phục vụ demo không đủ, ghi thiếu và không giả kết quả.

## 9. Design rationale & alternatives

| Quyết định [DESIGN] | Phương án cân nhắc | Lý do chọn / chi phí |
|---|---|---|
| Ba màn theo câu hỏi của chủ shop | Giữ nguyên sáu mục mockup như sáu sản phẩm | Giữ mental model Understand → Resolve → Prevention & Improvement; phải thiết kế deep link/surface hỗ trợ rõ ràng. |
| Projection pin ref + progressive disclosure | Dashboard tự join/tính số hoặc tải cả sổ | Giảm divergence và quyền đọc; phụ thuộc C09 cấp breakdown có lineage, cần fallback bảng khi projection thiếu. |
| Hiện chờ/unknown/stale riêng | Duy nhất “đã khớp” / “lỗi” | Không đuổi khoản còn hạn, không che dữ liệu chưa có; tốn thêm trạng thái và copy. |
| Review một action/version, không dashboard kế toán | Bulk sign-off hoặc toggle role tại client | Người duyệt biết đang ký gì; version/scope rõ, đổi lại cần lookup theo binding chính xác. |
| Intent → receipt → state đã commit | Toast thành công ngay hoặc một API thực thi tiền | Tránh nhầm ghi nhận với thực thi; cần thông báo pending và xử lý timeout nhất quán. |
| Cấu hình view/capability theo owner, fallback an toàn | Switch theo order ID/wording, hoặc plugin UI tổng quát | Thêm provider/issue/action/scenario qua contract C01/C12 và owners, không đổi IA. Capability chưa hỗ trợ dùng mô tả an toàn/read-only hoặc báo chưa hỗ trợ; không sinh CTA mặc định. |

## 10. Validation & acceptance strategy

### 10.1 Kiểm độc lập và invariant

Đây là **tiêu chí nghiệm thu đề xuất [DESIGN]**, chưa có kết quả. Dùng scoped fixtures độc lập, sau đó contract/integration với release thật của MVP. Case §6–§7 và overview §17–§18 kiểm trace end-to-end, không dùng label/ID demo để điều khiển UI.

| Nhóm | Fixture / tiêu chí đo được |
|---|---|
| Projection parity | 100% ô số tài chính trong fixtures và các màn demo khớp field đã cấp về value/basis, currency, scope và kỳ; số aggregate có link đến đúng breakdown rồi source refs trong quyền. Kịch bản có assumption refs. |
| Null và basis | 0 chuyển đổi unknown → 0, gross → net, projected → observed, lệch sổ → thất thoát. Test refund khác net thừa, partial outcome, record không áp dụng, nhiều finding cùng khoản. |
| Scope/mask | 0 leak trên deep link đổi shop, sửa subject/cursor, cache/response muộn, export và reviewer scope; kiểm cả payload trước render, không chỉ DOM. Video/log/prompt không chứa buyer PII thô. |
| Approval/consent | Fixture dưới, đúng và trên 1.000.000 VND, sửa sổ mọi mức, cùng principal nhiều vai, thiếu người, mất quyền và bản superseded; 0 handoff khi chưa đủ gate. Grant/revoke và sai purpose không tạo approval hoặc mở đường dùng dữ liệu trái phép. |
| Idempotency và freshness | Click đúp, mất receipt, retry và hai tab: tối đa một logical write cho mỗi intent; 0 ký nhầm version hoặc đổi scope. Dữ liệu cũ phải có mốc và lý do; historical không có mutation CTA. |
| Finance/recovery integrity | C02 từ chối integrity → 0 candidate render như release; no chase không sinh approval; ticket đóng/merchant report không hiện recovered nếu C02 chưa có `OutcomeEvaluation` tương ứng. |
| AI/fallback | Mỗi nhãn AI, verdict, fallback, “Cần người xem” khớp metadata được cấp; 0 số không truy upstream, 0 output reject còn CTA duyệt. Mô phỏng timeout của C03/C05/C07, core Overview vẫn đọc được bản hợp lệ. |
| Accessibility | Kiểm ở 375/768/1024/1440px; hoàn thành tìm chứng từ, trả lời, đọc so sánh và duyệt bằng bàn phím; kiểm screen reader, contrast ≥ 4,5:1, focus 3px, targets ≥ 40×40px, reduced motion, không có focus bị che. |
| UX với merchant | Review theo task: người thử phân biệt chờ/cần làm/chưa biết, chỉ được chứng từ của một số tiền, phân biệt “duyệt”/“đã làm bên ngoài”/“đã kiểm”. Ghi tỉ lệ hoàn thành, thời gian và lỗi hiểu nhầm; mục tiêu không có hiểu nhầm dẫn đến sai hành động trong các lượt nghiệm thu. |

**Eval AI liên component [DESIGN].** C03/C05/C07 chủ trì eval so với matching cố định + review thủ công, rule-to-action + template và khuyến nghị kênh/chiến lược cố định tương ứng (overview §12, §17). C13 trình cùng task, pin cùng read cut/nguồn, ghi số câu hỏi người cần trả lời, tỷ lệ chọn được bước tiếp theo hợp lệ, thời gian tra chứng từ và lỗi hiểu nhầm. Nội dung được chấm kèm provenance/checks, không coi số lần click hoặc fallback là thành công AI. Không có baseline score hay kết quả đã đạt trong L2 này.

### 10.2 BTC acceptance journeys và bằng chứng demo

**[BTC] Case §7:** bốn tình huống phải có trong video và README Testing; thêm hai merchant views có khuyến nghị kênh. Mỗi hàng dưới đây phải cho thấy **vấn đề → bản ghi dùng → phương pháp → finding → hành động hoặc chờ có lý do**, dùng release công bố tại ngày chốt sandbox **02/12/2026** (giờ Việt Nam [DATA]), không diễn như dữ liệu live. Không chốt nhãn hoặc số tiền từ mã đơn; kỳ vọng là đường kiểm, không là kết quả đã chạy.

| Tình huống | Journey và bằng chứng cần trình | Điều kiện pass dự kiến |
|---|---|---|
| Money at risk — `ORD-00047`, `MCH-018` | Overview → việc cần xem → COD `MoneyTrail`: đơn, vận đơn/thu hộ, hạn và giao dịch nộp/ghi nhận nếu có. `WhyPanel` giải thích điều khoản, cutoff/SLA/ân hạn và ngày chốt theo C02. Recovery nêu obligation, net thiếu có nguồn nếu được xác nhận, bên phụ trách và phương án. | Chỉ rõ có quá hạn hay không, số đo và chứng từ; nếu đề xuất tra soát, trình bản nháp/approval phù hợp, không gửi claim thật. |
| Customer money — `ORD-00373`, `MCH-011` | Overview → “Tiền của khách” ưu tiên → đối chiếu captures, refunds và nguồn payout/phí nếu liên quan. Trình net thừa khác gross phải hoàn, đối tượng nhận, plan và màn review đúng bản. | Không bù trừ với thiếu hụt khác hoặc báo đã hoàn; review đúng quy tắc §6.4. Demo approval dùng danh tính đúng scope, không thêm lượt giả để minh họa. |
| No loss, no chase — `ORD-02186`, `MCH-018` | Overview → “Sắp về” → mốc đặt/thu, kỳ vọng từ cutoff/SLA và ngày chốt có bằng chứng → giải thích “Chưa cần làm gì”. | Không mở task đòi tiền hoặc approval chỉ vì chưa nhận; không cam kết hẹn kiểm lại nếu workflow không có lịch. |
| Team-selected — chuyển khoản nghi chưa đối ứng `MCH-012` [DESIGN][PROBE] | Dùng ứng viên từ C02 §10, chọn record cụ thể sau khi replay; xem sao kê/candidate scope, giải thích vì sao chưa đủ đối ứng, hỏi người dùng và cho “Tôi không biết”. Fixture mâu thuẫn độc lập có nhãn nếu cần thử ranh giới. | Không gán receipt cho đơn khi thiếu bằng chứng. Attestation không bị nâng thành chứng từ; chờ release mới để đổi kết luận. Nếu replay không hỗ trợ ứng viên, chọn ca có trace từ release và ghi lại lý do. |
| Merchant view `MCH-018` | Overview đúng shop → S04 xem metrics theo kênh, khuyến nghị giữ/đổi và trade-offs; nối lại tình huống COD/chờ khi phù hợp. | Khuyến nghị có baseline, điều kiện và scope; VPBank alternative nếu Case §6.3 áp dụng, có nguồn/giả định đúng nhãn. |
| Merchant view `MCH-011` | Overview đúng shop → việc tiền khách; S04 trình riêng khuyến nghị kênh theo chính merchant, không suy ra từ một đơn. | Có comparison và VPBank alternative khi áp dụng; đổi danh tính/shop không lộ state của `MCH-018`. |

Test bổ sung ngoài video bắt buộc: sample lệch sổ không coi là mất tiền và đi qua hai người duyệt, missing approver, stale signing, consent và revoke, simulated post-snapshot progress có nhãn. **[DATA]** `samples/worked_examples.md` và practice set giúp kiểm projection từ expected/actual gồm ô trống; C13 không tái hiện thuật toán đáp án. Theo Case §8, README Testing và video 3–5 phút phải liên kết records/finding/lý do đúng, hạn chế và bản commit nộp (kèm state hash trong video); mockup không thay demo chạy thật. Scope MVP vẫn là workflow toàn bộ đơn và khuyến nghị cho mọi merchant; hai view là lát cắt trình diễn, không phải ranh giới coverage.

### Tình huống nghiệm thu bổ sung · vNext

Mở phiên P42 ở hai vai. Hai màn phải cùng hiểu chênh 50.000 đ thuộc dòng khấu trừ, còn 20.000 đ sau lần bù đầu. Chuyển sang Bình khi đang chờ mở hồ sơ An. Không được hiện lại số An hoặc đưa mẫu An vào nháp Bình. Kết ca sau khi đổi kỳ vẫn giữ việc tồn. Nếu hết quyền, chuyển sang trạng thái cần người có quyền, không dùng nội dung được lưu lúc còn quyền.

**Ca kiểm chính sách.** Với P42, hiển thị “Đã tìm thấy quy định K9. Chưa có mã kiện gốc để xác nhận K9 áp cho G7.” Khi đổi sang cửa hàng Bình, bỏ nội dung và phản hồi đến muộn của An. Không hiện nút đòi tiền chỉ vì đã tìm được điều khoản.

## 11. L3 Design Roadmap & Implementation Handoff

Các đặc tả dưới đây **đề xuất**, không tạo file L3 trong lượt này. Gate dữ liệu/quyền làm từ đầu, không ghép sau khi mock xong.

| Phase | Đặc tả L3 và thứ tự | Dependency / gate |
|---|---|---|
| 0 | `scoped-view-contracts` (S01): fields, evidence routing, read cut, version và masking; review IA với BA | C02/C09/C11; có fixture mixed cuts, unknown, unauthorized trước UI. |
| 1 | `interaction-command-contracts` (S06), `overview-journey` (S02): routes, receipts, loading/error/copy, breakpoint và chart fallback | C09/C10/C11; render read-only theo release, money parity và no-chase. |
| 2 | `recovery-verification-journey` (S03) và `approval-access-consent` (S05): sequence, form state, stale diff, entry points, independent review | C03–C06/C10/C11/C12; gate deny/replay hai principal và masking trước handoff. |
| 3 | `prevention-context-journey` (S04): context fields, comparison, assumptions, selection và monitoring | C05/C07–C09/C10/C11/C12; giữ baseline, kiểm VPBank applicability và stale scenario. |
| 4 | `experience-validation-plan`: contract, visual/a11y, security fixtures, README Testing, video journey checklist | Tích hợp các owners; pin scenario, commit/run metadata, proof of source và limitations. |

Template mỗi L3: Goal → View/command contract → Story/state table → Copy/interaction/a11y → Error/version policy → Acceptance cases → Unresolved dependencies. L3 có thể đề nghị đổi L2 nếu source view hoặc kiểm soát không đáp ứng; không sửa nghĩa của artifact upstream tại UI.

## 12. Open decisions & cross-component sync

**20/12/2026 · Cải tiến theo vai.** Kế toán mở `#improvements` từ thanh điều hướng, kiểm tra đơn và lô liên quan, xem cách phòng ngừa rồi chọn **Gửi chủ cửa hàng xem**. Hộp xem trước cho nhập tối đa 500 ký tự. Chủ mở `#owner-prevention`, thấy thẻ **Kế toán [tên] đề xuất** kèm ngày, lời nhắn và quyết định cần cân nhắc ở đầu trang. Mỗi phương án chỉ xuất hiện một lần. Chủ có thể đánh dấu đã xem để kế toán biết. Tiếp theo là rủi ro dòng tiền, phương án kinh doanh và sai lệch báo cáo. Ưu tiên đối soát của chủ có thể đưa sai lệch báo cáo lên nhóm phương án vận hành. Xem [kiểm chứng hai vai](../quality/improve-and-prevent.md).

**20/12/2026 · Cải tiến vận hành.** Tiêu đề hiện trạng nêu thẳng lỗi, đi cùng một dòng bằng chứng đúng loại tiền và số đơn của nhóm. Mỗi giải pháp hiển thị hai mục “Lợi ích” và “Rủi ro”. `verified_plan.vpbank_reference` chỉ dẫn tới nguồn VPBank đã đối chiếu với danh mục khi có phương án MerchantQR có điều kiện cho giao dịch mới. Không đưa đường dẫn từ lời agent vào trang.

**20/12/2026 · [Improve and Prevent](../quality/improve-and-prevent.md).** Hai vai dùng chung bộ hiển thị văn bản đã duyệt. Hỗ trợ danh sách, chữ đậm, đoạn cảnh báo, chữ nghiêng và số liệu nổi bật. Không thay đổi chuỗi gốc của agent khi áp kiểu.

**20/12/2026 · Cải tiến vận hành.** Mỗi bảng ứng với một nhóm vấn đề được duyệt, kể cả khi một kênh có nhiều đối tác hoặc nguyên nhân. Hai vai dùng căn cứ chung từ `verified_plan` và `issue_plans`, với phần hướng dẫn theo vai. Số liệu được ghép đúng nhóm từ C02. Khi agent chọn phép so phí hợp lệ, giao diện hiện cả hai mức phí và nguồn. [Kiểm chứng](../quality/improve-and-prevent.md).

**Rà toàn văn · 20/12/2026.** Các trang liên tiếp trong một vùng cuộn. Mỗi dòng hoặc ô có vị trí riêng để sửa. Hai lần đọc khác nhau được tô màu và giải thích bằng chữ. Nháp tự lưu ở máy chủ. So sánh theo phiên, chọn dòng đã đổi để trở về vị trí gốc. [Ảnh minh họa và kiểm thử](../quality/role-gap-closure.md).

**20/12/2026.** Kho hợp đồng cuộn liên tục, sửa từng vùng ngay trên bản điện tử, chuyển duyệt một lần. Màn đối soát mở chứng từ từ phản hồi, tách tài liệu theo nhánh. Chủ giao việc và đặt hạn trên khuyến nghị, xem biểu phí công khai riêng với báo giá, chọn ghi Có và đơn không cộng trùng. [Báo cáo theo vai](../quality/role-gap-closure.md).

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** Web kế toán bổ sung nhập tệp, việc hôm nay, lịch sử bàn giao, nhớ theo cửa hàng và chế độ đọc. Chủ xem ngưỡng cảnh báo, căn cứ ký, hiệu quả sau áp dụng và các nguồn phí tham khảo.

**17/12/2026.** C13 chỉ cho kế toán chọn giao dịch còn số dư được hoàn. Chủ cửa hàng xem mã phiếu, giao dịch và số tiền của bước đầu trước khi ký. [Xuất hồ sơ](../submission/api-spec.md#get-kexport) dùng đúng phiên dữ liệu, trạng thái và chữ ký đang xem để tạo bảng tính, bản in và gói ZIP nội bộ theo hồ sơ.

| [OPEN] | Đồng bộ với | Cần chốt trước freeze |
|---|---|---|
| O1 — Coverage và freshness | C01/C02/C09/C10 | **[DESIGN]** (chốt theo integration review OI-01) Hiện checkpoint coverage, business/source/received và tách as_of khỏi publication. [OPEN] UX refresh/failure fallback. |
| O2 — Metric/lineage projection | C02/C09/C11 | **[DESIGN]** (chốt theo integration review OI-11) Lineage exact/mask theo purpose/sink và quyền hiện hành; [OPEN] Chart inputs, search/pagination chi tiết. |
| O3 — Verification | C04/C02/C10 | **[DESIGN]** (chốt theo integration review M01 / M02 / OI-03) Question projection Z4b đúng revision, typed answer, refresh decision; hint không phải câu hỏi. |
| O4 — Recovery queue và lifecycle | C05/C06/C11/C10 | **[DESIGN]** (chốt theo integration review B02 / M04 / M05 / M06 / M08 / M13 / OI-06 / OI-08) Exact plan/binding/record/evidence/outcome; watch không mở case; accepted loss tách recovered/refunded. [OPEN] Priority/owner UI. |
| O5 — Prevention & Improvement và Z8 | C07/C08/C09/C10 | **[DESIGN]** (chốt theo integration review M09 / M10 / M11 / OI-09 / OI-10) Context, selection/rollout và monitoring đúng owner; comparison status/ref rõ, handoff Prevention & Improvement khóa. |
| O6 — Dispatch & receipts | C10/C09 | **[DESIGN]** (chốt theo integration review G04) Đọc `AcceptedReceipt`, `CommitReceipt`, `DurableRouteReceipt` theo C10 §7; retry cùng key/digest. [OPEN] Wire/error mapping UI. |
| O7 — Quyền review, assignment & consent | C11/C06/C09/C10 | **[DESIGN]** (chốt theo integration review G07 / G10) Đọc `GateDecision`/slot/CTA và purpose/sink từ C11 §4/§5, không mở dữ liệu sau revoke. [OPEN] Màn hình quản trị quyền/review chi tiết. |
| O8 — Capability & policy metadata | C12/C11 | **[DESIGN]** (chốt theo integration review M12 / OI-02) Render descriptor từ policy gắn version/hiệu lực, quyền do C11 quyết; [OPEN] Copy/rendering capability mới. |

**Hợp đồng mang sang review:** (1) C01/C02 → C09 → C13: Coverage, `FinancialStateRelease`, `Finding`/`Obligation`/`VerificationTask`/`OutcomeEvaluation`; (2) C03/C04 → câu hỏi/bằng chứng và answer via C10; (3) C05/C06/C11 → plan/case/review/handoff; (4) C07/C08/C10 → scenario/selection và monitoring; (5) C09/C10/C11 → scoped read, command, version/receipt, access/consent; (6) C12 → policy/capability metadata. Các thành phần chưa có L2 tại lúc review dùng tên khái niệm overview §5; không coi field gợi ý ở đây là public API đã chốt.

### Thay đổi theo integration review

- B01 — Hiện amount và steps từ C11, không tính gate.
- B02 — Chỉ đọc plan/binding hậu commit.
- M01 — Gửi answer theo exact task binding.
- M02 — Đọc question projection Z4b và kiểm version/hạn.
- M03 — Hiện MoneyBasis của C02.
- M04 — Hiện CaseOutcome và evaluation lineage, không cộng lịch sử.
- M05 — Gửi handoff request và progress riêng; đọc record hậu gate.
- M06 — Upload qua C01; không emit evidence event.
- M08 — Watch chỉ projection khi không Finding.
- M09 — Khóa handoff strategy chịu kiểm soát.
- M10 — Gửi RecordRollout; tách selection và comparison.
- M11 — Hiện exact comparison/status, không suy từ ref trống.
- M12 — Hiện metadata policy từ C12, không resolve.
- M13 — Hiện accepted loss có disposition, tách recovered/refunded.
- OI-01 — Giữ đúng cut và các mốc thời gian.
- OI-02 — Chỉ render metadata/eligibility có nguồn.
- OI-03 — Tách hint, question, answer và chứng từ.
- OI-04 — Phân biệt receipt bền và artifact đã commit.
- OI-06 — Tách UI proposal, gate và bàn giao.
- OI-07 — Đọc gate duy nhất C11.
- OI-08 — Giữ evidence và outcome correlation.
- OI-09 — Giữ projected/observed và comparison caveats.
- OI-10 — Tách context, selection, rollout và kết quả.
- OI-11 — Đọc scoped projections, quyền hiện hành.

Lần 2:

- B01 — Chỉ render số xét duyệt và slot từ C11.
- B02 — Refresh plan hậu commit, không chạy pre-gate từ event.
- M02 — Đọc `VerificationQuestion` Z4b và gửi typed answer.
- M03 — Render amount/basis từ source/gate, không dùng số đã format.
- M04 — Tách exact evaluation/partial/reversal khỏi tiến độ.
- M05 — Tách lệnh handoff, báo tiến độ và notification C06.
- M06 — Submit tài liệu qua C01, UI không phát evidence event.
- M07 — Render receipt đúng loại, không suy downstream thành công.
- M08 — Watch không Finding chỉ đọc `OrderState`.
- M09 — Không mở CTA handoff Prevention & Improvement.
- M10 — Tách selection, rollout và comparison.
- M11 — Hiện status/reason comparison từ C08, không suy từ ref trống.
- M13 — Gửi disposition riêng, chỉ chiếu accepted loss sau evaluate.
- R-B02 — `ResolutionPlanProposed` chỉ refresh bản hậu commit.
- R-M05 — C13 chỉ gửi intent, không author `HandoffRecorded`.
- R-M13 — Thêm `RecordDisposition` và trạng thái readback.
- N02 — Chiếu binding mới và progress lịch sử riêng.
- N06 — Dùng kết quả gate C11, không tính lại manifest.
- N07 — Hiện CTA/reason riêng theo slot.
- N09 — `FindingsPublished` chỉ refresh/recheck, không route verification.
- G01 — Render coverage/lineage từ C01/C09, không đổi unknown thành 0.
- G02 — Render descriptor C12 theo grant C11.
- G04 — Tách receipt accept/commit/route.
- G06 — Dẫn projection phase/binding về C06.
- G07 — Dẫn slot/approval về C11.
- G08 — Tách intake/disposition/progress khỏi outcome.
- G10 — Dùng field/sink allowlist của C11.

Lần 3:

- B01 — Chỉ render exact `GateDecision` và từng slot từ C11.
- M02 — Dùng question projection Z4b đúng revision.
- M05 — Giữ handoff/progress command riêng; nhận hậu commit từ C06.
- M08 — Watch không Finding không tạo case/approval.
- M09 — Không mở strategy handoff MVP.
- M10 — Tách selection, rollout và monitoring; chỉ đọc phép đo của C08.
- M11 — Giữ status và ref `VPBankComparison` riêng.
- M13 — Phân biệt đã nhận/đã commit với disposition outcome kiểm chứng.
- N09 — Chỉ refresh/read task hiện có từ `FindingsPublished`.
- V3-01 — Hiển thị `not_applicable` đúng kết quả C11, không tính amount hoặc slots.
- V3-02 — Refresh scoped projection sau recheck câu hỏi, không reask.
- V3-04 — C10 author event sau commit `StrategySelection`; merchant quyết định.

**Lần 4 (freeze 12/12/2026):** không đổi hợp đồng; chỉ chốt version/status.

### Sửa đổi 13/12/2026 — vai trò, hai UI, C14 (v1.4)

- Kế toán merchant là người dùng chính; chủ doanh nghiệp là người mua và người quyết định. Thay câu "Merchant Owner là người dùng trung tâm duy nhất" (§1.2).
- Thêm §1.4 hai không gian người dùng; ba màn Overview/Recovery/Prevention & Improvement cũ trở thành nội dung của hai không gian: Overview → Màn chủ; Recovery/Verification → Không gian kế toán; Prevention & Improvement → trang phụ của Màn chủ.
- Thêm S07 và giao tiếp với C14 (§2, §3.3, §7.1). Quy tắc duyệt, consent, PII không đổi.

### Sửa đổi 13/12/2026 — Đối soát, khung đơn, gom cụm

- Đổi tên màn "Bàn đối soát" thành "Đối soát". Bỏ màn Tri thức; tri thức hiện thành ghi chú ngắn trong khung đơn (`GET /api/merchants/{mid}/cases/{key}/note`), giả thuyết chờ vẫn phải người có tên xác nhận.
- Khung đơn chỉ có ở Không gian kế toán: số tiền, loại lệch/nguyên nhân/người xử lý, hành trình đơn, đơn hàng, các bước xử lý (gồm biểu mẫu gửi đi), ghi chú, chứng từ. Không gắn nhãn "AI" trên giải pháp.
- Rê chuột vào dòng để mở khung. Gom cụm theo cùng nguyên nhân và cùng đối tác, chung một biểu mẫu.
- Màn chủ: hộp chọn cửa hàng có ô tìm; Hộp duyệt hiện giải pháp đề xuất và "Duyệt & thực hiện", bỏ "Trả lại kế toán".

### Sửa đổi 14/12/2026 — Không gian chủ doanh nghiệp

- **Dòng tiền** tách tiền về trong kỳ khỏi số còn trong hạn, thiếu cần kiểm tra và phải hoàn khách tại ngày chốt. Lịch bảy ngày cho xem từng cửa hàng. Công cụ ước tính dùng số dư chủ nhập sau khi trừ các khoản bắt buộc, có cả tình huống khoản lớn nhất theo cửa hàng về trễ. Chỉ gộp khi có thể chuyển tiền giữa các cửa hàng.
- **Hộp duyệt** chỉ tính hồ sơ cần chữ ký của chủ đăng nhập. Từ khoản cần theo dõi, kiểm tra đúng cửa hàng, mã đề xuất và phiên bản trước khi cho ký. Chủ xem số tiền, người ký bước một, chứng từ hoặc mã tham chiếu. “Yêu cầu xem lại” từ chối phiên bản hiện tại và yêu cầu ghi lý do. “Duyệt và bàn giao” mô phỏng bàn giao, chưa xác nhận giao dịch tiền.
- **Cải tiến vận hành** mở theo từng cửa hàng. Ưu tiên ảnh hưởng tiền thực nhận và lợi ích ròng, sau đó là nhận tiền trễ và sai lệch chi phí. Cùng một lô chỉ tính một sự cố. Biểu đồ kênh ở Dòng tiền. Bảng so sánh chi tiết mở khi cần.
- Chủ đặt mục tiêu, giới hạn và chọn chiến lược trong chi tiết. Trang cải tiến đã bỏ thao tác giao việc. Phần theo dõi vẫn đọc các việc đã giao. Mốc 14 ngày là gợi ý đánh giá, cần xem số mẫu hai kỳ trước khi kết luận.
- **Tư vấn mở** nằm ngay trên các phương án thu tiền. Khi chủ yêu cầu, agent có thể đề xuất theo nhiều vấn đề của cửa hàng và tự chọn bố cục nội dung. Mục tiêu nhập tay và kết quả hiển thị được giữ trong bộ nhớ của trang theo cửa hàng, bản dữ liệu và phiên bản chiến lược. Giao diện tách tư vấn khỏi lệnh lưu chiến lược.
- **Quyền dữ liệu** tách từng mục đích, cửa hàng, trạng thái và lịch sử. Lưu chiến lược không đổi dịch vụ hay cấp quyền dữ liệu cho ngân hàng.

### Sửa đổi 15/12/2026 — Phân tích từng cửa hàng

- `#owner-stores` xếp hạng trong phạm vi được cấp quyền. Cửa hàng được chọn có bốn chỉ số, biểu đồ tuần và danh sách khoản cần xử lý. Hai biểu đồ tỷ trọng dùng chung cách đặt tên nguồn, chẳng hạn Shopee, TikTok Shop, VietQR hoặc COD qua J&T. Mỗi giao dịch chỉ đóng góp một lần vào mỗi tổng liên quan.
- `stores[].sales_mix` tính trên doanh thu trong kỳ. `position.stores[].short_mix` tính trên các nghĩa vụ thiếu đã xác minh và còn mở đến ngày chốt, kể cả kỳ trước. Dùng liên kết thanh toán đã xác nhận, giữ khoản chưa phân loại trong mẫu số. Kênh phát sinh không xác định trách nhiệm. Không bù trừ tiền thu thừa, cộng tiền đang về hoặc tiền hoàn khách.
- Lịch tiền về hiển thị tổng bảy ngày ở cuối. Bỏ hai lối tắt lịch và chênh lệch khỏi thanh bên. C05, C07 cấp nội dung tư vấn. Kế hoạch theo vai trò thay mốc thử cố định. C08 tiếp tục cấp các kịch bản có ghi rõ giả định.

### Sửa đổi 15/12/2026 · vNext

[Hai giao diện cho sáu giá trị](#experience-vnext) · Cập nhật quyết định hiển thị của hai vai cho DET, INV, RES, TRK, PRE và MEM. S04 đồng bộ tên C07 và tách so kênh khỏi phòng ngừa. §1.4 dẫn quy tắc duyệt tại C11 §4 S03. Dùng `PreventionViewModel` cho khu vực “Cải tiến vận hành”, tên tuyến `prevention`.

### Sửa đổi 15/12/2026 · Policy Agent [vNext]

Bổ sung cách hiển thị năm trạng thái tra cứu của C12 trong hai màn, điều kiện mở nguồn và kiểm lại khi bản áp dụng thay đổi. Theo [tổng quan v1.4](../finora-system-overview.md), đây là yêu cầu cho bản đích, chưa nghiệm thu trên MVP hiện tại.

### Sửa đổi 17/12/2026 — Kiểm tra đề xuất trước khi duyệt

Hồ sơ kế toán và hộp duyệt của chủ hiển thị trạng thái và lý do kiểm tra. Cả hai đọc `blocking` từ server. Khi chặn, kế toán được lập lại phiếu, chủ được yêu cầu xem lại. Cụm hồ sơ chỉ đưa phiếu đủ điều kiện vào bước ký. Khi sửa nội dung, phải xem bản mới trước khi ký. [Phạm vi và kiểm thử](../reviews/finora-2026-12-17/live-results.md).

### Sửa đổi 19/12/2026 · Nguồn theo cửa hàng và đối soát

Hai vai mở Nguồn dữ liệu. Tab Hợp đồng nhận PDF. Tab Dữ liệu nhận XLSX, CSV và cho tra cứu chứng từ từ từng đơn. [Hướng dẫn](../examples/policy/README.md).

### Sửa đổi 20/12/2026 · Hồ sơ có nhiều khoản

C13 ghi rõ vấn đề của từng hạn, cho chọn nhánh khi thêm phụ lục, mở đúng phiên điều khoản và ghi nhớ của bản đã ký. Bản trích ZIP đối tác hỗ trợ thêm phí thu vượt có dòng chứng từ, giới hạn trong khoản phí của đúng nghĩa vụ đã duyệt. [Ca kiểm](../quality/policy-review.md).

### Sửa đổi 20/12/2026 · Mở nhanh phần Ngăn ngừa và cải tiến

Trang chủ cửa hàng hiện **Xem trước theo quy tắc** khi AI còn phân tích. Chủ có thể đối chiếu số liệu và chờ bản đầy đủ để lưu chiến lược. Giao diện kiểm tra trạng thái trong nền. Nếu chủ đang nhập liệu, đọc sâu trong trang hoặc mở bảng so sánh, nút **Xem kết quả** cho phép cập nhật khi thuận tiện. Khi có lỗi tạm thời, chủ có thể chọn **Thử phân tích lại**. Xem [hai lượt kiểm tra trên Edge](../quality/prevention-latency.md).

## 13. Sources & review limitations

- **[DESIGN]** `CLAUDE.md`; `finora-system-overview.md` §2, §5, §9–§12, §14–§18 là nguồn sự thật L0–L1; tài liệu này không thay ownership/event registry.
- **[DESIGN]** `docs/components/c02-financial-intelligence.md` §5–§7, §10; đối chiếu draft C04, C06, C08, C09 và C11 về public contracts. `docs/design/design-system.md` §1–§7 là tham chiếu IA/visual/copy, không phải nguồn quyền, số, policy hay trạng thái đã triển khai. “Mockup” nhắc trong tài liệu này là `mockup.html` cũ, đã gỡ khỏi repo (còn trong lịch sử git); giao diện hiện hành ở `src/frontend/index.html`, chưa đối chiếu với L2 này.
- **[BTC]** `H4B S1_Round 2_Topic 2_Case.md` §3, §5, §6.2–§6.4, §7–§9, Part C và Appendix A/C. Bản này không giả định đã đối chiếu published clarifications log; review lại nếu có clarifications mới.
- **[DATA]** Dataset `ai-merchant-revenue-assurance/`: `README.md`, `FOR_TEAMS.md`, `docs/data-dictionary.md`, `docs/reconciliation-rules.md` (ngày payout, exposure, sổ/sao kê), `docs/vpbank-merchant-services-snapshot.md`, headers/taxonomy trong `reference/*.csv`, `samples/worked_examples.md`, `practice_set/README.md`. Dùng để chốt loại chứng từ và acceptance fixtures; không suy biểu phí thật, adoption, ROI hoặc tỷ lệ lỗi production từ sandbox.
- **[PROBE]** Ứng viên demo thứ tư kế thừa C02 §10, chưa replay cho tài liệu này. Chưa xác minh runtime, tính khả dụng thật, kết quả eval, demo hay quyền truy cập production. Các sơ đồ và acceptance gates là thiết kế đề xuất, chưa phải báo cáo thực thi.

### Sửa đổi 20/12/2026 · Tổng quan của chủ: đối chiếu sao kê và tiến độ kế toán

- Thanh bên trên màn rộng chỉ còn biểu tượng kèm chú giải. Bỏ chế độ mở rộng.
- Sao kê không còn hiện tổng ở ngoài. Khi mở, chủ xem cầu nối từ ghi có bán hàng đến “Tiền bán đã về” bằng `bank_credits.batch_offset_vnd` (đối tác cấn trừ trong lô) và `bank_credits.sales_debits_vnd` (ghi nợ gắn với đơn hoặc lô).
- Bỏ “Báo cáo trong kỳ”, gồm cả chỉ số đề xuất hoàn bị từ chối. “Tiền về sau xử lý” chỉ hiện khi lớn hơn 0. API vẫn trả `discrepancies` và `rejected_refunds`.
- Thêm “Kế toán đang xử lý đến đâu” từ `work[]`: mỗi đơn và loại tiền có tình trạng, thao tác gần nhất của kế toán có tên (giờ, người), người phụ trách, hạn. Lọc theo tình trạng, cửa hàng và khoảng ngày (ngày đặt đơn hoặc ngày cập nhật). Chỉ đọc, không đổi hồ sơ.

### Sửa đổi 20/12/2026 (lần 2) · Trang “Tiến độ xử lý” của chủ

- Thêm mục “Tiến độ xử lý” (`#owner-progress`) trên thanh điều hướng của chủ. Trang dùng `work[]` của mọi cửa hàng chủ sở hữu: danh sách cửa hàng bên trái có ô tìm (số hồ sơ, tình trạng, tiền thiếu và phải hoàn chưa xong), bảng đơn của cửa hàng đang chọn bên phải, cuộn ngang và dọc.
- Cột của bảng: Đơn, Vấn đề, Số tiền, Tình trạng, Kế toán làm gần nhất, Kế toán phụ trách. `work[].accountant` là kế toán đầu tiên trong danh sách tài khoản kế toán có quyền ở cửa hàng đó. `assignee` và `deadline` vẫn có trong API nhưng không hiển thị. Chỉ đọc.
- Tổng quan không còn khối tiến độ; vào trang này từ thanh điều hướng. “Tiền về sau xử lý” vẫn ở Tổng quan vì tính theo kỳ.
- Gỡ khối đối chiếu sao kê khỏi Tổng quan của chủ, gồm cả thao tác xác nhận tiền chủ tự nộp và đính chính nguồn tiền; hiện không còn chỗ nào khác trên giao diện làm việc này. API không đổi.
