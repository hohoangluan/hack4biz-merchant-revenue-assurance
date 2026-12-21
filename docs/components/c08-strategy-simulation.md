# Phụ lục C07 · Công thức so sánh phương án

**Cập nhật 20/12/2026.** Mã C08 dưới đây là ký hiệu lịch sử của phần tính toán trong [C07](c07-prevention-improvement-agent.md). C07 sở hữu Z7a và Z7b. Các sơ đồ, hợp đồng đề xuất và tên gọi cũ dưới đây phục vụ truy vết. Phần này dùng chung API, quyền và vòng đời khuyến nghị.

**Finora · Hack4Biz S1 · Round 2 · Topic 2**  
**Version:** 1.4 + vNext · 15/12/2026 · Prevention & Improvement (§0.1–0.3, §12)
**Level:** L2 — Component Architecture  
**Status:** Bản L2 đã chốt ngày 12/12/2026. MVP hiện có mô phỏng độ nhạy và đối chiếu VPBank. Phần vNext là đặc tả mục tiêu, chưa triển khai hay nghiệm thu.
**Parent:** [`finora-system-overview.md`](../finora-system-overview.md) (§5, §8–§14, §16–§18) và [`c02-financial-intelligence.md`](c02-financial-intelligence.md) (§4 S06–S07, §5, §7).

## 0. Phạm vi tài liệu

C08 đặc tả cách tính và kiểm chứng một so sánh chiến lược thu tiền cho Merchant Owner. Tài liệu chốt ranh giới nghiệp vụ và hợp đồng logic đề xuất; không chốt schema vật lý, endpoint, framework, DB hay transport.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora và các component | Ai xác lập sự thật tài chính, ai đề xuất, ai tính kịch bản, ai quyết định? |
| **L2 — Component Architecture** | **C08 và các subsystem** | **Baseline nào được dùng, mô phỏng và so sánh thế nào, khi nào không đủ căn cứ?** |
| L3 — Subsystem & Algorithm Design | Metric, model, validator và monitoring | Công thức, thuật toán, giới hạn, identity và test vector cụ thể ra sao? |
| L4 — Implementation | Code, schema, test và tích hợp | Hiện thực và chứng minh các hợp đồng bằng cách nào? |

- **[BTC]**: Ràng buộc từ Case; nếu có clarifications log chính thức, đối chiếu trước khi freeze.
- **[DATA]**: Quy ước hoặc tài liệu đi kèm gói BTC; phân biệt profile sandbox với snapshot mô tả dịch vụ thị trường.
- **[DESIGN]**: Đề xuất của đội, cần review và kiểm chứng.
- **[OPEN]**: Quyết định hoặc hợp đồng liên component chưa chốt.
- **[PROBE]**: Quan sát thăm dò chưa phải bằng chứng nghiệm thu; bản này không viện dẫn kết quả probe.

### 0.1 PRE-01 · Chọn đúng nhóm để so [vNext]

**[DESIGN · 15/12/2026]** Trong [đặc tả sáu giá trị](../plans/2026-12-15-six-core-values-spec.md), C08 giúp chủ quyết định “Đổi bước này có ngăn đúng lỗi, đáng công thử và an toàn hơn giữ nguyên không?” [C07 · Prevention & Improvement Agent](c07-prevention-improvement-agent.md#prevention-agent) sàng lọc vấn đề trước. C08 dùng hợp đồng §5–§7 để kiểm định lượng và giới hạn của biện pháp. Với kênh không có lỗi đủ căn cứ, vẫn hỗ trợ khuyến nghị giữ nguyên và so sánh theo Topic 2 §6.3.

**[MVP hiện tại]** [Mô phỏng](../../src/backend/prevention/simulation.py) tính độ nhạy theo ba cặp giả định phí và ngày nhận. [So sánh VPBank](../../src/backend/prevention/vpbank.py) nhận diện mức phù hợp theo kênh và phương thức. Các con số này chưa chứng minh đổi quy trình sẽ giảm lỗi. Không dùng mục tiêu tăng doanh số hoặc một mức giảm phí giả định để ước tính số chênh lệch ngăn được.

**[vNext]** C10 chuyển `ScenarioRequest` của C07 kèm phiên bản `baseline_ref`, phạm vi của vấn đề và tiêu chí so. C08 kiểm tra khả năng thực hiện trên đúng doanh nghiệp, cửa hàng nếu có định danh, bước lệch, kênh, phương thức, đối tác, điều khoản và cửa sổ quan sát. Mọi giá trị quan sát phải có nguồn C02 đã công bố. Nếu thiếu chỉ số, yêu cầu bổ sung nguồn qua C01/C02 và trả lý do. Không tự diễn giải chứng từ gốc hay suy từ cảnh báo C14.

| Điều cần đánh giá | Mẫu số đủ điều kiện và điểm dễ sai |
|---|---|
| Thiếu phí giao khách trả | Đơn có phí giao phải được tính theo cùng điều khoản, đã đến mốc kiểm và đủ dữ liệu. Bao gồm cả đơn không lỗi. Không lấy riêng hồ sơ sai làm mẫu số. |
| Thiếu mã ghép khoản chuyển | Khoản chuyển bán hàng thuộc phương thức đã chọn cần mã ghép. Tách khoản ngoài bán hàng và chưa xác định. Không tự biến chuyển khoản cá nhân thành đơn bán. |
| Nhiều đơn cùng lỗi quyết toán | Báo số lô lỗi trên số lô đủ điều kiện và số đơn bị ảnh hưởng trên số đơn đủ điều kiện riêng. Không dùng số dòng bị trừ để đếm sự cố. |
| Khoản đến hạn chưa nhận | Xét toàn bộ khoản đã qua mốc kiểm theo quy tắc C02, cả khoản chưa về đủ. Tách còn trong hạn và thiếu độ phủ. Tốc độ trên mẫu đã nhận đủ chỉ dùng cho câu hỏi về nhóm đó. |

### 0.2 PRE-02 · Đo điều biện pháp có thể thay đổi [vNext]

**[DESIGN]** Mỗi phương án có mốc so giữ nguyên, nguồn giả định và giới hạn riêng. Nếu chưa biết mức giảm lỗi, giữ tác động tài chính ở `unknown`. Có thể kiểm tính khả thi của một thử nghiệm giới hạn bằng thời gian, nhân lực, quyền và dữ liệu. Chỉ trình kế hoạch để chủ chọn sau khi kiểm được các ràng buộc bắt buộc. Không suy một phép đối chiếu sau quyết toán có thể ngăn lỗi trước khi nó xảy ra.

| Can thiệp | Chỉ số chính | Điều kiện dừng hoặc xét lại |
|---|---|---|
| Kiểm thành phần số tiền trước khi gửi sang cổng | Tỷ lệ đơn lệch đúng thành phần trên đơn đủ điều kiện | Đơn đúng bị chặn, nguy cơ thu lặp, thời gian xử lý vượt giới hạn chủ chốt trước |
| So bảng kê khi nhận được lô | Tỷ lệ lỗi phát hiện trong lần đối chiếu đầu và số lỗi còn bỏ sót sau kiểm độc lập | Cảnh báo sai hoặc công kiểm tăng quá mức. Phát hiện thêm lỗi có thể phản ánh độ phủ tốt lên |
| Thử tham chiếu theo đơn ở kênh chủ kiểm soát | Tỷ lệ ghép đúng, công ghép thủ công, tỷ lệ hoàn tất thanh toán nếu có nguồn | Ghép nhầm đơn, mất mã trên sao kê, phát sinh chi phí hoặc gián đoạn thu tiền |

**Chi phí và lựa chọn thay thế.** So cùng khoảng thời gian và lượng có thể chuyển. Tách phí cố định, phí biến đổi, chi phí chuyển đổi một lần, công kiểm, chi phí vốn và khoản vốn được dùng sớm. Thử cả trường hợp nhanh hơn nhưng đắt hơn. Chỉ tính giá trị thời gian khi có đơn giá hợp lệ. Không cộng số tiền từng thiếu, khoản tự về, tiền hoàn khách hay vốn dùng sớm vào lợi ích định kỳ. Nếu có tác động đến bước thanh toán, cần lượng khách đến bước đó và lãi đóng góp của đơn hoàn tất để đánh giá ngưỡng mất đơn. Thiếu dữ liệu thì giữ so sánh định tính.

**Ví dụ giả định ngoài BTC.** Một phép kiểm tốn thêm 2 phút/lô cho 40 lô mỗi tháng. Cần 80 phút/tháng. Nếu người phụ trách chỉ dành được 60 phút, phương án cho toàn bộ 40 lô không đạt ràng buộc. Có thể trình lại phạm vi tối đa 30 lô cùng điều kiện, ưu tiên nhóm có lỗi đã xác nhận. Chủ phải đồng ý phạm vi mới trước khi thử. Giới hạn này không được dùng để bỏ qua kiểm soát bắt buộc hay tiền khách cần xử lý.

**So VPBank đúng chỗ.** C08 đối chiếu đúng `reference_option_ref` và nhóm giao dịch. MerchantQR chỉ có thể giúp giảm lỗi ghép khi luồng cụ thể trả về mã đối chiếu cần thiết. EcomPay không thay thế quyết toán do sàn kiểm soát. Ghi `no_direct_equivalent` nếu không thay được, `incomplete` nếu còn thiếu căn cứ. Trình điều kiện đảo lựa chọn và nguồn có ngày, giữ giá/SLA chưa biết. Không thay phương thức tham chiếu bằng phương thức khác chỉ để có tên sản phẩm.

### 0.3 PRE-03 · Đo sau thử, dừng và học theo từng cửa hàng [vNext]

1. **Trước khi thử**, chốt `ImprovementPlan.target_specs[]` của C07 với chỉ số, hướng tốt lên, đơn vị, đối tượng đủ điều kiện, cách loại trùng, thời gian chờ đủ chứng từ, độ phủ, cách kiểm độc lập và ngưỡng dừng do chủ xác nhận. Đo cả lỗi bỏ sót ở nhóm không bị cảnh báo nếu có thể. Thiếu mẫu kiểm thì không tuyên bố đã hết lỗi.
2. **Khi bắt đầu**, C10 ghi `RolloutRecord` gắn người, mốc triển khai và phạm vi thực tế với đúng bản `StrategySelection`. Chọn kế hoạch chưa chứng minh đã thử. Tách lô chuyển tiếp, nhóm áp dụng một phần và khoảng sau khi dừng. Dùng bản C02 sau triển khai đã commit, không thay mốc bằng ngày người dùng nhập dữ liệu.
3. **Khi đánh giá**, C08 công bố `MonitoringComparison` theo §5.2, gồm tử số, mẫu số, loại trừ, độ phủ và phiên bản của cả hai kỳ. Đối chiếu theo cùng cách đo, cơ cấu và nhịp quyết toán. Nếu đổi hợp đồng, mùa vụ hoặc tỷ trọng kênh làm hai nhóm khác nhau đáng kể, tách nhóm tương đồng hoặc trả `not_comparable`. Số chênh bằng 0 chỉ có nghĩa khi mẫu hợp lệ.
4. **Khi chỉ số xấu đi**, ghi rõ chỉ số nào vượt giới hạn và hồ sơ liên quan để C07 đề xuất dừng, thu hẹp hoặc trở lại cách cũ. Sự cố tiền khách đi ngay theo C02 và C05–C06, không chờ đủ kỳ. Chủ có quyền quyết định và người triển khai xác nhận bên ngoài. C08 không tự thực hiện. C14 chỉ rút quan sát từ bản đã commit qua C09, giữ đúng cửa hàng, phạm vi, phiên bản, thời gian và giới hạn quy kết. Một thử nghiệm bị dừng vẫn phải truy lại được.

## 1. Component Overview

### 1.1 Goal

Trong lớp **Prevention & Improvement**, C08 trả lời các câu hỏi sau bằng cùng một bộ đầu vào có phiên bản:

1. Với cohort và kỳ quan sát nào, ta đang so phương án giữ nguyên với phương án giữ/đổi/thêm/bỏ hoặc đổi tỷ trọng kênh nào?
2. Nếu làm như đề xuất, phí, thời gian tiền về, khoản COD chậm và tỷ lệ lỗi đối soát có thể thay đổi bao nhiêu? Kết quả nhạy nhất với giả định nào?
3. Phương án có vi phạm ràng buộc của merchant, điều khoản hay điều kiện triển khai không? Điều gì chưa đủ chứng cứ?
4. Dịch vụ VPBank nào tương đương với nhu cầu, khác gì so với lựa chọn hiện tại/đề xuất, và trong điều kiện nào có thể tốt hơn?
5. Sau khi merchant thực thi bên ngoài Finora, chỉ số quan sát thực sự thay đổi thế nào so với baseline đã chốt? Có so sánh được không?

### 1.2 Responsibility & boundary

| Trong C08 | Ngoài C08 |
|---|---|
| Consume baseline quan sát bằng `release_id`; ghi tham chiếu, kiểm scope, coverage và khả năng so sánh | C02 phát hành `FinancialStateRelease`, `Finding`, `Obligation`, metrics và `OutcomeEvaluation`; C08 không đối soát nguồn hay xác nhận lại khoản tiền |
| Kiểm `ScenarioRequest`, chuẩn hóa giả định, áp model và tính sensitivity; xuất `ScenarioResult`, `Trade-offs`, `Assumptions`, `VPBankComparison` | C07 khám phá cơ hội, đề xuất hoặc điều chỉnh chiến lược và phát hành `ImprovementPlan`; Merchant Owner đặt mục tiêu và chọn phương án |
| Đánh giá feasibility và điều kiện VPBank tốt hơn theo tiêu chí đã khai báo | C12 cấp policy/capability; C11 xác thực quyền, policy gate, approval, consent và audit; không tự cập nhật hồ sơ dịch vụ |
| So sánh số liệu quan sát trước/sau, báo mức tương thích và giới hạn quy kết | C01 tiếp nhận dữ liệu mới; C02 xác lập observed metrics mới; C06 quản lifecycle Recovery; C05 chọn hành động từ nghĩa vụ, không phải C08 |

C08 là **công cụ tất định**, không gọi LLM và không vận hành agent loop. AI sinh candidate ở C07, code tính và kiểm chứng, người có thẩm quyền duyệt và thực thi **ngoài Finora**. Understand → Resolve → Prevention & Improvement là ba năng lực. C07 và C08 có thể chạy khi còn hồ sơ mở và vẫn phải tuân thủ các điều kiện bảo vệ tiền khách. Kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định; hai UI theo C13 §1.4 (overview v1.2 §2); không có Bank Console.

### 1.3 Design principles

- **Observed ≠ projected:** C02 chỉ cấp baseline quan sát; projection, horizon, tham số hành vi và mọi giả định mô phỏng thuộc C08. Không quay ngược projection thành `Finding`, `Obligation` hoặc verified recovery.
- **Like-for-like:** cùng scope, định nghĩa metric, cửa sổ, mẫu số và lớp dòng tiền; khác biệt bắt buộc phải được tách, giải thích hoặc chặn phép so.
- **Bounded & reproducible:** không dùng giờ hệ thống, mạng, random hay AI trong phép tính; tiền, lịch, model và nguồn đều được pin.
- **Unknown ≠ Zero:** khoảng phải có căn cứ và phạm vi; thiếu dữ liệu thì nêu điều kiện cần kiểm chứng hoặc trả phương án giữ nguyên có nhãn, không hứa tiết kiệm.
- **Decision neutrality:** kết quả là vector trade-offs và điều kiện theo mục tiêu được cung cấp, không tự đặt trọng số hay ưu tiên VPBank.
- **Evidence before benefit:** kịch bản không làm mất nghĩa vụ hoàn khách, không xem tiền về nhanh hơn là doanh thu tăng, không xem ngoại lệ đối soát là loss.

## 2. Component context

```mermaid
flowchart LR
    OWN["Merchant Owner"] --> UI["C13 Merchant Experience"]
    UI --> ORCH["C10 Workflow Orchestrator"]
    DATA["C01 Data Integration"] -->|"Snapshot and monitoring intent"| ORCH
    FIN["C02 Financial Intelligence"] -->|"Committed FinancialStateRelease via C10"| STATE[("C09 Shared State")]
    CAT["C12 Policy and Capability Catalog"] -->|"Versioned policy and profile refs"| ORCH
    STATE -->|"SimulationBaselineView"| ORCH
    ORCH <-->|"Scoped ScenarioRequest and result refs"| AI["C07 · Prevention &amp; Improvement Agent"]
    ORCH -->|"Pinned evaluation context"| SIM["C08 Strategy and Simulation"]
    SIM -->|"Scenario or monitoring result candidate"| ORCH
    ORCH -->|"Scoped publish"| STATE
    STATE -->|"Scoped view"| UI
    GOV["C11 Trust and Governance"] -.-> ORCH
    GOV -.-> SIM
```

| Component | Hướng nhìn từ C08 | Hợp đồng consume / cung cấp và giới hạn |
|---|---|---|
| C01 | Upstream gián tiếp | `NormalizedDataSnapshot`, `CoverageReport`, `NewMonitoringData` theo §5/§10 qua C10/C02; không đọc raw feed hay coi notice là số quan sát. [OPEN] Contract L2. |
| C02 | Upstream | `FinancialStateRelease` đã commit; consume `metrics`, `coverage`, `integrity`, `traces` và refs cần thiết. `Finding` qua `finding_key/version`, `Obligation` và `OutcomeEvaluation` chỉ làm bối cảnh/truy vết khi liên quan; không nhận nhiệm vụ của `VerificationTask`. |
| C07 | Upstream / downstream | Gửi `ScenarioRequest` và consume kết quả; sở hữu `StrategyRecommendation`, `ImprovementPlan` và chọn candidate để đề xuất. [OPEN] Contract L2. |
| C09 | Upstream / downstream | Consume `SimulationBaselineView` (§4 C09); phát hành nội dung số liệu vùng Scenario Z7b qua boundary, không ghi Z7a Strategy, Z7c Strategy decision hoặc MerchantContext. |
| C10 | Upstream / downstream | Nhận context đã pin, trả candidate/diagnostics; C10 route, retry, phối hợp publish và invalidation. [OPEN] Contract L2. |
| C11 | Cross-cutting | Consume `ValidationDecision` cho scope/purpose/publish theo boundary; plan handoff đọc `ApprovalRecord`, `ConsentRecord` khi áp dụng qua C10. Không tái định nghĩa authority. [OPEN] Contract L2. |
| C12 | Upstream | Consume `PolicySnapshot`, `AllowedCapabilities` và refs profile đã duyệt; không ghi policy hay tự lấy báo giá. [OPEN] Contract L2. |
| C13 | Downstream / upstream gián tiếp | Hiển thị kết quả qua scoped view; truyền `Merchant Commands`, goal/constraints, feedback và quyết định qua boundary. Không tự tính số. [OPEN] Contract L2. |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

| ID | Subsystem | Bài toán con | Kết quả |
|---|---|---|---|
| S01 | Baseline & Cohort | Số nào thực sự đã quan sát và có thể so? | Baseline slice và readiness theo metric |
| S02 | Scenario & Profile Validation | Thay đổi gì, trong giới hạn nào, điều khoản nào có hiệu lực? | Input canonical, assumption ledger và constraint report |
| S03 | Impact & Sensitivity | Cùng cohort, tác động và độ nhạy là bao nhiêu? | Observed reference, projections, conditional deltas và ranges |
| S04 | Comparison & VPBank Fit | Đổi lại được gì, mất gì, VPBank tốt hơn khi nào? | Trade-offs, điều kiện và `VPBankComparison` |
| S05 | Integrity & Reproducibility | Kết quả có hợp lệ, truy lại được và không bị nhân đôi không? | `ScenarioResult` candidate hoặc diagnostic |
| S06 | Outcome Monitoring | Có đo được kết quả thực tế sau thay đổi không? | So sánh observed trước/sau có provenance hoặc `not_measurable` |

### 3.2 Architecture overview

```mermaid
flowchart TD
    IN["Pinned evaluation context"] --> S01["S01 Baseline and Cohort"]
    IN --> S02["S02 Scenario and Profile Validation"]
    S01 --> S02
    S02 -->|"Admissible scenario and hold reference"| S03["S03 Impact and Sensitivity"]
    S03 --> S04["S04 Comparison and VPBank Fit"]
    S02 -->|"Unmet checks and data gaps"| S05["S05 Integrity and Reproducibility"]
    S04 --> S05
    POST["Pinned selections and post-period C02 releases"] --> S06["S06 Outcome Monitoring"]
    S01 -->|"Comparable cohort rules"| S06
    S06 --> S05
    S05 --> OUT["Scoped result candidate or diagnostic"]
```

### 3.3 Ownership & interaction contracts

| Subsystem | Input | Output & authority | Không làm |
|---|---|---|---|
| S01 | C02 release/view, metric requirements của capability | Chọn lát cắt tham chiếu, báo có thể so/không thể so từng metric | Tính lại actuals, sửa metric hay rebuild `Finding` |
| S02 | Baseline slice, strategy spec, context, assumptions, profile/policy | Kiểm kiểu, scope, hiệu lực, feasibility; tách hard constraint và preference | Tự dựng báo giá, tự nới constraint hoặc đổi mục tiêu |
| S03 | Input đã kiểm và tập sensitivity points | Tính dự phóng và delta dưới giả định, không tạo financial facts | Ước lượng xác suất hoặc lợi nhuận khi không có căn cứ |
| S04 | Kết quả từng phương án và service fit | Xác nhận trade-offs, break-even, điều kiện còn thiếu | Xếp hạng theo ưu tiên ngầm hoặc chọn plan |
| S05 | Pinned identities, outputs và authorization context | Kiểm tính toàn vẹn, identity, provenance, validity; trả candidate | Lưu trực tiếp, đổi head, ghi approval hoặc phát event bus |
| S06 | Quyết định và tham chiếu triển khai qua C10; baseline và post releases | So sánh chỉ số quan sát có thể so; ghi số liệu trong vùng Scenario | Xác nhận thực thi ngoài Finora, tất toán `Obligation`, hoặc cập nhật `ImprovementPlan` |

## 4. Subsystem & Algorithm Strategy

Các thuật toán dưới đây là **[DESIGN]** ở mức chiến lược. Ngưỡng, precision, formula version và shape chi tiết thuộc L3; ví dụ không phải kết quả chạy.

### S01 — Baseline & Cohort

**Vấn đề:** so phí hoặc thời gian trên cohort khác kỳ/kênh, khác rail, khác mẫu số hoặc khác coverage có thể đảo kết luận.

| ID | Phương pháp đề xuất | Đầu ra / edge cases |
|---|---|---|
| A01.1 | Pin `release_id`, `as_of`, `merchant_scope`, `input_versions`, integrity và refs vào `BaselineRef`. Chỉ dùng release đã commit, đủ quyền/purpose, không trộn views của hai revision. | Release không hợp lệ → chặn; release cũ còn truy cập được → historical có nhãn, không dùng như hiện hành. |
| A01.2 | Dùng `MerchantChannelMetrics` và semantics của C02: metric có numerator, denominator, sample size, coverage và release ref. Khóa cohort, basis, calendar, kỳ quan sát, điều kiện eligible/matured. | Mẫu số 0, coverage thiếu, unsupported metric hoặc slice C02 chưa cấp → `unknown` có lý do, không tự suy từ raw records. |
| A01.3 | Duy trì snapshot quan sát bất biến; tạo `hold` cùng horizon từ chính sách và giả định tiếp tục hiện trạng, không đồng nhất với observations. | Volume lịch sử khác volume dự kiến; mẫu nhỏ, channel mới chưa hoạt động hoặc cohort không đủ maturity chỉ dùng định tính/điều kiện. |

Không lấy mọi đơn làm mẫu số cho mọi KPI. Dùng cohort phù hợp thay vì một giá trị merchant-wide; baseline có dữ liệu thiếu vẫn có thể dùng cho metric khác đủ điều kiện. **[DESIGN]** (chốt theo integration review G09) Chỉ dùng metric IDs, lát cắt và compatibility theo C02 §5/C09 view; sample floors ở mục O01, chưa có phân phối/moment cần thiết thì giảm khả năng tính thay vì reverse-engineer từ median hoặc P90.

### S02 — Scenario & Profile Validation

**Vấn đề:** kịch bản có thể vô tình vượt tỷ trọng dịch chuyển, dựa trên báo giá hết hạn hoặc thay COD bằng phương án khách không chấp nhận.

| ID | Phương pháp đề xuất | Đầu ra / edge cases |
|---|---|---|
| A02.1 | Resolve strategy spec theo capability cho phép (MVP đề xuất: `hold`, dịch chuyển tỷ trọng trong tập eligible, thêm/đổi/bỏ một kênh có mô hình). Giữ demand, eligibility, cohort và các giả định chung giống nhau khi so; shift phải trừ ở nguồn và cộng ở đích đúng một lần. | Tỷ trọng âm, trùng allocation, vượt cohort eligible, amount/currency không tương thích → invalid; no-op chuẩn hóa về hold. |
| A02.2 | Tách hard constraints (quyền/policy, giữ COD tối thiểu, phương thức khách chấp nhận, giới hạn chi phí, feature bắt buộc) khỏi preferences (ưu tiên tốc độ/phí/effort). Kiểm cả trước và sau simulation. | Hard constraint sai → `infeasible`; thiếu điều kiện có thể xác minh → `conditional`; không nâng preference thành hard constraint hay tự nới bound. |
| A02.3 | Pin hồ sơ dịch vụ/hợp đồng, phân vùng `sandbox`/`market`/`merchant_contract`; gắn version, nguồn, ngày kiểm tra, kỳ hiệu lực, rail, merchant eligibility, fee basis, SLA/cutoff/calendar, tính năng và điều kiện triển khai. | Profile hết hạn, xung đột, cùng tên nhưng khác scope → không âm thầm dùng bản gần nhất; trả gap, yêu cầu báo giá hoặc dùng giả định minh họa tách riêng. |
| A02.4 | Ghi assumption theo key, value/range, đơn vị, nguồn/ngày, phạm vi, độ chắc chắn định tính, dependency và cách xác minh. Xếp rõ `sourced`, `merchant_stated`, `illustrative`, `unknown`; điều khoản có nguồn nằm trong profile, không nâng lời AI thành báo giá. | Unknown không tự điền 0; range thiếu căn cứ không được gắn nhãn confident. Quyền privacy và bảo vệ tiền khách không phải tham số sensitivity. |

**Phương án cân nhắc:** một biểu phí chung hoặc copy SLA từ sandbox dễ demo nhưng không hợp lệ cho thị trường. Dùng profile có hiệu lực theo segment, kênh và thời điểm; thiếu thì trả so sánh theo điều kiện. **[OPEN]** C12/BA chốt nguồn và độ ưu tiên khi có báo giá merchant và tài liệu công khai, đơn vị phí, thuế, giới hạn và độ tươi; C07/C13 chốt input constraint có merchant xác nhận.

### S03 — Impact & Sensitivity

**Vấn đề:** một điểm ước lượng có thể che chi phí triển khai, amount chưa nhận và tương quan giữa mức chấp nhận kênh và tỷ trọng dịch chuyển.

| Metric | Phương pháp đề xuất | Guardrail |
|---|---|---|
| Phí thu tiền | So observed effective fee từ C02; với mỗi kịch bản, áp fee model theo fee basis × volume/amount + phần cố định hoặc theo giao dịch, có tier/min/cap/thuế khi profile hỗ trợ. Tách recurring, migration một lần và chi phí chưa biết. | Tính ở granularity cần cho rule (ví dụ fee tối thiểu trên từng giao dịch); aggregate không đủ thì không áp công thức aggregate tùy tiện. Delta cùng horizon; không trộn sandbox và báo giá thật. |
| Cash conversion / days-to-cash | Dùng mốc start/end, calendar và loại ngày đúng theo metric ID. Với phép chuyển cohort có hỗ trợ, tính mean weighted theo basis đã chọn hoặc phân vị từ phân phối gộp có thể truy vết. | Không bình quân median/P90, không coi batch settle là tiền đã vào tài khoản. SLA chỉ là kỳ vọng theo profile, không suy ra delay thực tế hay full cash conversion cycle. |
| COD delay exposure | Observed lấy đúng chiều COD overdue từ C02 khi view hỗ trợ. Projected tính net COD thuộc cohort chưa remitted tại thời điểm đo và đã vượt hạn + grace theo profile/kịch bản; mô hình theo lượng/nhóm kịch bản có giả định delay tường minh. | Không dùng COD gross làm tiền chậm nếu đã có phí; `in_transit` và unknown không phải loss. Snapshot stock không cộng qua các ngày; VND-days nếu có là metric riêng. SLA một mình không cho tỷ lệ trễ. |
| Tỷ lệ lỗi đối soát | Chốt định nghĩa lỗi/eligible và cùng basis count hoặc value; dự phóng số lỗi và mẫu số theo nhóm rail khi có tham số độc lập. | Không coi thay QR/VA là loại bỏ toàn bộ lỗi; không đổi coverage hoặc để denominator 0 thành 0%; không cộng tỷ lệ nhóm. |
| Effort & cost of capital (tùy chọn) | Trình bày effort triển khai ở mức định tính hoặc theo nguồn; nếu có rate merchant cung cấp, dùng riêng metric vốn lưu động/carrying cost theo horizon và day-count đã nêu. | Không cộng amount về sớm vào doanh thu/tiết kiệm phí. Không dùng Appendix B làm rate mặc định của merchant. |

**So sánh và dấu:** xuất `observed_baseline` độc lập với `projected_hold`; `projected_delta = projected_candidate − projected_hold`, kèm chiều tốt/xấu của metric. Ví dụ ngày hoặc phí giảm có delta âm, không đổi dấu nguồn để tạo tổng benefit. Nếu một vế chưa biết thì delta tương ứng chưa biết. Khi chỉ có proxy, ghi tên và đơn vị riêng, không so proxy trực tiếp với KPI quan sát.

**Sensitivity:** dùng các tổ hợp hợp lệ được khai báo (ví dụ mức chuyển thấp/cơ sở/cao × các bracket phí/SLA có nguồn hoặc giả định). So từng candidate với `hold` dưới cùng các giả định ngoại sinh; lấy min/max của **delta ghép cặp** trên tập hợp lệ, giữ refs tới điểm tạo biên, số điểm đã đánh giá, điểm bị loại và reason. Với constraint phụ thuộc kết quả, đánh dấu chỉ khả thi tại một phần miền; nếu mẫu không phủ toàn miền, ghi **range trên điểm đã thử**, không cam kết worst/best case toàn cục. Chỉ báo biên toàn miền khi L3 chứng minh được tối ưu/đơn điệu. Không gọi range là confidence interval.

**Phương án cân nhắc:** deterministic grid/analytic bounds phù hợp với dữ liệu hạn chế và test replay; không dùng Monte Carlo hoặc một ROI point estimate trong MVP. **[OPEN]** Chốt tập tham số, dependency giữa chúng, budget số điểm và fee/timing model; hết budget không được gắn nhãn full-range.

### S04 — Comparison & VPBank Fit

**Vấn đề:** so tên sản phẩm thay vì nhu cầu, điều kiện và phạm vi dịch vụ có thể tạo khuyến nghị thiên lệch hoặc quy VPBank là bên chịu COD/marketplace payout.

| ID | Phương pháp đề xuất | Đầu ra / edge cases |
|---|---|---|
| A04.1 | Ghép `hold` và các candidate trên cùng comparison basis. Tách feasible, conditional và infeasible; hiển thị delta/range, effort, quyền truy cập dữ liệu và điểm đánh đổi. | Metric unknown không tự coi ngang nhau; đánh đổi phí thấp nhưng tiền về chậm không bị gộp thành score ngầm. |
| A04.2 | Với khuyến nghị giữ hoặc dùng dịch vụ thu tiền không phải VPBank, tìm dịch vụ VPBank gần nhất theo chức năng và eligibility; gắn nhãn exact/partial fit theo tiêu chí. | Không có tương đương đầy đủ → nêu phần VPBank có thể thay, phần vẫn cần đối tác và dữ kiện để xác nhận, không ép xếp hạng. Không áp case-level claim/refund. **[BTC]** Case §6.3. |
| A04.3 | Đưa điều kiện kiểm chứng để VPBank tốt hơn theo mục tiêu đã cung cấp: giá, tốc độ tiền về, effort, refs đối soát, eligibility/consent và các hard constraints. So với phương án tham chiếu do C07 chuyển vào, không tự quyết top choice. | Break-even có thể tính chính xác, tính theo bracket, hoặc chưa tính được với danh sách dữ kiện thiếu. Ưu tiên VPBank phải đạt cùng chuẩn chứng cứ như phương án khác. |

**[DATA] Service fit, không phải báo giá:** snapshot BTC ghi đã đọc thông tin công bố ngày **07/12/2026**. Dùng làm điểm xuất phát: MerchantQR / QR Payment cho thu qua QR/chuyển khoản, POS/SmartPOS hoặc SoftPOS cho thanh toán trực tiếp theo thiết bị/rail, EcomPay cho website/app phù hợp. Nhận QR thay một phần COD với khách tự nguyện không biến VPBank thành đơn vị remittance COD. Snapshot không xác nhận mức phí, SLA, điều kiện đăng ký hay khả năng lấy payout file/API/reference; không mặc định có các năng lực đó. Nếu có nguồn ngoài, pin nguồn/ngày cho từng trường; nếu không, hiện `unknown` hoặc giả định minh họa có nhãn và không trộn hai loại.

**[DESIGN] Ví dụ break-even (đại số, không định giá VPBank):** với cùng horizon, fee basis `B > 0` của phần đủ điều kiện, cùng cách tính thuế và fee model tuyến tính, VPBank rẻ hơn khi `rate_vp < (cost_ref − non_rate_cost_vp) / B`. `cost_ref` và `non_rate_cost_vp` phải cùng scope; phần sau gồm fixed/per-transaction/migration đã quy về horizon. Với tier/cap cần so theo bracket, không dùng ngưỡng tuyến tính ngoài miền; với `B = 0` không chia. Rẻ hơn chỉ là một chiều: còn phải đạt ràng buộc days-to-cash, effort và dữ liệu, hoặc ghi rõ trade-off chưa phân định. **[OPEN]** C07/C12 chốt capability mapping, tiêu chí tương đương và cách gửi reference candidate khi merchant đổi mục tiêu.

### S05 — Integrity & Reproducibility

**Vấn đề:** kết quả đúng số học vẫn không dùng được nếu replay khác kết quả, lineage thiếu hoặc baseline đổi giữa lúc đánh giá và công bố.

| ID | Phương pháp đề xuất | Đầu ra / edge cases |
|---|---|---|
| A05.1 | Chuẩn hóa đơn vị và fixed precision, canonical serialization, thứ tự ổn định của tập unordered; giữ ordering khi có ý nghĩa. Hash toàn bộ input có ảnh hưởng theo §5.3. | Input tương đương ngữ nghĩa → cùng identity/output canonical; đổi assumption, profile, horizon hoặc model version → identity khác. Không hash thời gian chạy, trace ID hay PII buyer. |
| A05.2 | Kiểm conservation của lượng dịch chuyển, coverage, sign/basis, validity, lineage, khoảng và chứng cứ của từng field. Kiểm tra scope/purpose sau khi tải refs và với candidate trước publish qua cổng liên quan. | Mơ hồ về schema/basis → diagnostic; sai scope/integrity → fail closed và không tiết lộ refs. Không fallback bằng kiểm soát yếu hơn. |
| A05.3 | Giao candidate bất biến cho C10/C09. Retry cùng request đã pin trả cùng identity; publication dedupe theo scope/identity và kiểm dependency revision để xác định current suitability. | Race không chọn bản mới bằng cách so hash. Cùng identity nhưng canonical digest khác → lỗi toàn vẹn, không overwrite; stale run không được trở thành kết quả hiện hành. |

**Phương án cân nhắc:** UUID theo request có thể hỗ trợ tracing nhưng không chứng minh reproducibility. Dùng identity theo nội dung; audit metadata nằm ngoài payload canonical. **[OPEN]** Chốt canonical encoding, precision, hash algorithm/version, khóa C09 `scenario_key` và replay policy; không chốt cơ chế lưu/transport.

### S06 — Outcome Monitoring

**Vấn đề:** plan được chọn không chứng minh rollout đã diễn ra; thay đổi mix, mùa vụ, maturity hoặc độ phủ dữ liệu có thể tạo chênh lệch giả.

| ID | Phương pháp đề xuất | Đầu ra / edge cases |
|---|---|---|
| A06.1 | Pin exact `RolloutRecord`, `StrategySelection`/baseline, plan/scenario và committed post-release; lấy KPI/target từ exact `ImprovementPlan.target_specs[]` của plan đã chọn (C07 §7) và cohort/window/mốc rollout từ exact `RolloutRecord` (chốt theo integration review V4-03); không lấy KPI từ rollout record. Cắt cửa sổ pre/post tách biệt, xử lý rollout dần theo cohort đã xác nhận. | Không có rollout, post quá sớm hoặc plan đổi giữa kỳ → `not_measurable` hoặc tách window, không gán sai version. |
| A06.2 | Sau `NewMonitoringData`, chỉ tính từ `FinancialStateRelease` post đã commit. So matched basis, horizon/cửa sổ, segmentation, maturity, coverage và kỳ nghỉ; nêu exclusions, sample size và yếu tố nhiễu. | Có thể báo một phần KPI nếu đủ dữ liệu; thay metric definitions hoặc không xác định được nhóm triển khai → `not_comparable` cho metric liên quan. |
| A06.3 | Báo `observed_delta = observed_post − observed_pre`, tách khỏi target và projected range. Chỉ đối chiếu target/projection nếu cùng định nghĩa và comparable exposure. | Báo outcome là so sánh quan sát, không khẳng định nhân quả. `OutcomeEvaluation` của C02 nếu dùng chỉ là outcome nghĩa vụ, không thay bằng chứng cải thiện chiến lược. |

**Phương án cân nhắc:** before/after đơn giản phù hợp MVP với eligibility guardrails; matched comparison group hoặc thiết kế pilot chỉ khi có dữ liệu đủ, quyền và review. Trigger và publication theo C10/C09; comparability do C08. [OPEN] Maturity ngưỡng và lịch có dữ liệu hậu kỳ thực tế.

### Căn cứ cho phép so · vNext 15/12/2026

C08 nhận qua C10 các mục và hồ sơ dịch vụ được bộ tra cứu tất định [C12](c12-policy-capability-catalog.md#policy-agent) chọn từ `PolicySnapshot` đã công bố. C08 không gọi Agent hoặc tìm ngoài. Tách chính sách của kỳ gốc, kỳ sau và ngày dự kiến triển khai. Bản đề nghị thay đổi hay câu trả lời AI không cung cấp đầu vào có tính ràng buộc. Khi thiếu giá hoặc kỳ thanh toán, giữ trường chưa biết và lý do. Mô phỏng có nhãn giả định vẫn tách khỏi báo giá.

Nếu thay đổi điều khoản làm hai kỳ mất tính tương đồng, tách nhóm theo ngày hiệu lực hoặc trả `not_comparable`. Tính lại kịch bản bị ảnh hưởng với phiên bản mới và giữ bản cũ cho truy vết.

## 5. Shared Domain Model & Data Flow

### 5.1 Data transformation

```mermaid
flowchart LR
    REL["C02 FinancialStateRelease"] --> OBS["Pinned observed baseline"]
    OBS --> HOLD["Projected hold"]
    OBS --> CAND["Projected candidate"]
    INPUT["Strategy, constraints, profiles and assumptions"] --> HOLD
    INPUT --> CAND
    HOLD --> DELTA["Paired deltas and sensitivity"]
    CAND --> DELTA
    DELTA --> RESULT["ScenarioResult and VPBankComparison"]
    OBS --> RESULT
    OBS --> MON["Observed performance comparison"]
    NEW["C02 post-period release"] --> MON
    IMP["Selected plan and rollout evidence"] --> MON
```

| Model | Ngữ nghĩa và field thiết yếu |
|---|---|
| `BaselineRef` | `release_id`, merchant scope, `as_of`, metric/cohort selection, policy/config versions, coverage, digest/ref. Ref tới observed slice C02, không copy thành bản tài chính độc lập. |
| `ScenarioRequest` | **[DESIGN]** (chốt theo integration review N04) Dùng đúng C07 §7: exact `baseline_ref`, `merchant_context_ref`, `metric_selection`, `horizon` và `reference_option_ref?` (bắt buộc khi cần so), cùng capability/parameters/constraints đã pin. Đọc committed release/slice qua `baseline_ref`, không tự nâng version. |
| `Assumptions` | Set của C08; key, value/interval/unknown, unit, kind, source ref + date khi có, phạm vi, phụ thuộc, điều kiện xác minh. Giữ bản cũ cho replay. |
| `ServiceProfileRef` | **[DESIGN]** (chốt theo integration review G09) C10 pin exact profile C12 §4 S05, gồm nguồn, version, effective period, scope/eligibility, fee/SLA basis và unknown reason. C08 giữ assumptions/fit riêng, không coi mapping sandbox là quan hệ thương mại thật. |
| `ScenarioResult` | `scenario_id`, `BaselineRef`, metric series và labels, validation status, diagnostics, assumptions/profile refs, trade-offs, phạm vi sensitivity, provenance/version. |
| `VPBankComparison` | Exact versioned Z7b ref, `reference_option_ref`, `alternative_option_ref?` và fit toàn phần/một phần, `status` (`not_applicable`, `no_direct_equivalent`, `incomplete`, `compared`), matched horizon/basis/cohort, điều kiện, fee/timing/effort/fit, provenance `criteria_ref`/result/option/profile refs và gaps. |
| `MonitoringComparison` | C08 author ở Z7b; pin `RolloutRecord`, `StrategySelection`/baseline, selected plan/scenario và committed post-release refs cùng window/cohort. Ghi observed deltas/target check chỉ khi comparable, kèm caveats; không phải `OutcomeEvaluation`. |

**[DESIGN]** (chốt theo integration review M11 / OI-09) `VPBankComparison` là kết quả có identity riêng, ghim đúng phương án ưu tiên, horizon và basis; không suy kết luận từ một ô ref vắng. `not_applicable`: không thuộc phạm vi cần so; `no_direct_equivalent`: đã kiểm fit nhưng không có thay thế trực tiếp, có thể ghi partial fit; `incomplete`: thiếu giá/chứng cứ/mẫu hoặc chưa chạy; `compared`: đã so trên inputs tương thích với điều kiện/gaps công khai. Không dùng phí sandbox thay báo giá VPBank; khi không lượng hóa được, giữ qualitative fit/unknown có lý do. Dùng metric contract C02 §5 và profile C12 có nguồn, hiệu lực.

**[DESIGN]** (chốt theo integration review M10 / OI-10) `RolloutRecord` do C10 ghi Z7c; giữ mốc khai báo, provenance và cohort/window. C08 không suy rollout từ selection hoặc dữ liệu đến; chỉ đo khi có rollout ref, baseline/selection và post-release. Đánh giá maturity, scope, basis và comparable windows; không sửa observed baseline hay kết quả lịch sử.



### 5.2 Trạng thái và khả năng sử dụng

| Trục | Trạng thái logic | Hành vi |
|---|---|---|
| Feasibility | `feasible`, `conditional`, `infeasible` | Feasible khi hard constraints kiểm được và đạt cho scope đã nêu; conditional nếu thiếu chứng cứ hoặc chỉ đạt trong một phần miền. Infeasible nếu binding constraint bị vi phạm trên phương án đang xét. |
| Metric readiness | `quantified`, `limited`, `unknown` | Có thể lượng hóa một metric dù metric khác unknown; `limited` hiện bound/coverage/giả định và không dùng để suy ra kết luận mạnh hơn. |
| Freshness (C10/C09) | eligible current → needs recheck / superseded | Result bất biến, chỉ suitability của tham chiếu đổi. Baseline mới không sửa số cũ; nếu semantics/dependency đổi trọng yếu thì yêu cầu chạy lại. |
| Monitoring | `not_measurable`, `not_comparable`, `partially_measured`, `measured` | Tính lại khi post release hoặc rollout evidence thay đổi. Từng kết quả lưu theo phiên bản, không tự xác nhận plan thành công hoặc đóng case. |

`invalid_input` và `integrity_failure` là diagnostic, không phải scenario publishable. Feasible không đồng nghĩa đủ dữ liệu để kết luận có lợi, càng không đồng nghĩa đã duyệt. **[DESIGN]** (chốt theo integration review G05 / G09 / V3-03) Consumers dùng đúng status §5, freshness theo C09 §5; core không quản trạng thái workflow. [OPEN] Copy hiển thị chi tiết ở C13.

### 5.3 Input identity & lineage

```text
scenario_id = hash(canonical(
  schema_version, simulation_model_version, merchant_scope,
  baseline_release_id, baseline_slice_ref_and_digest,
  strategy_spec, comparison_context, horizon, cohort_rules,
  assumptions_with_provenance, constraint_snapshot,
  policy_and_service_profile_versions_and_digests,
  sensitivity_spec, metric_calendar_and_rounding_versions
))
```

Chỉ đưa goal/preference hoặc reference candidate vào canonical input nếu nó ảnh hưởng kết quả/điều kiện so sánh; dùng immutable ref/content digest, không dùng mutable pointer. Mọi nguồn chuẩn hóa có ý nghĩa trong output đều có lineage; timestamp ghi log/run ID nằm ở envelope. Monitoring identity riêng pin baseline, post releases, selected plan version, rollout evidence, window/cohort và metric comparison version; không tái dùng `scenario_id` làm identity của kết quả thực tế.

## 6. Execution Lifecycle

### 6.1 Scenario evaluation

1. Merchant context đã xác nhận hoặc C07 đề xuất → C10 kiểm quyền/purpose qua C11, resolve scope và pin inputs; không để tool gửi raw buyer data.
2. S01 đọc baseline quan sát đã commit; S02 chuẩn hóa request, profile, assumptions và kiểm eligibility/constraint; ghi dữ kiện thiếu theo metric.
3. S03 chạy hold cùng tập candidate trên sensitivity points tương thích, loại tổ hợp sai và đánh dấu giới hạn; S04 tạo comparison. Với phương án không thể lượng hóa, trả điều kiện kiểm chứng hoặc hold có nhãn và lý do; không biến hold thành bảo đảm an toàn.
4. S05 kiểm output; C08 trả candidate/diagnostics qua C10. C09/C10 phối hợp publish chỉ sau khi kiểm scope, integrity và revision theo contract. C07 consume kết quả để điều chỉnh/đề xuất; C13 hiển thị từ scoped views.
5. Merchant có thể chọn kế hoạch qua C13; C10 commit `StrategySelection` rồi phát `StrategySelected`. Selection không xác nhận rollout/approval. MVP không handoff controlled strategy action; C08 không chuyển plan sang trạng thái đã thực thi.

### 6.2 Monitoring, replay và invalidation

1. C10 nhận `NewMonitoringData`; chờ release C02 mới có đủ phạm vi, sau đó truyền pre/post refs, plan và rollout evidence vào S06. Không có chứng cứ triển khai hoặc post data → trả chưa đo được; retry không tạo outcome thực tế.
2. Khi `FindingsPublished`, `FindingChanged`, `OutcomeVerified` hoặc `GoalsOrConstraintsChanged` ảnh hưởng dependency, C10/C07 kiểm relevance theo scope/ref/version; schedule lại khi cần. Không auto-rerun mọi merchant hoặc mở vòng lặp theo chính output C08. Policy/profile đổi theo dependency qua C10 [OPEN], không tự đặt tên event L1.
3. Retry lỗi transient với context và budget đã pin; không tự nâng giới hạn, lấy hồ sơ mới hoặc đọc clock trong core. Nếu input thay đổi, đánh giá lại như request khác. Timeout bên ngoài không phát partial result dưới cùng `scenario_id` với lần chạy đủ; deterministic partial evaluation chỉ khi budget đóng vào input và output ghi rõ giới hạn. **[DESIGN]** (chốt theo integration review G11) Budget/timeout/retry theo profile C10 §5.
4. Historical replay đọc revision đã pin; không đổi active plan, baseline hay authorizations. Kết quả chạy trễ có thể giữ cho lịch sử theo C09/C10, không được dùng để duyệt hiện tại nếu dependency đã hết hiệu lực.

## 7. Public Interface & Decision Authority

```text
simulate(context: SimulationContext) -> ScenarioResultCandidate | SimulationDiagnostic
compare(context: ComparisonContext) -> VPBankComparisonCandidate | SimulationDiagnostic
measureOutcome(context: MonitoringContext) -> MonitoringComparisonCandidate | MonitoringDiagnostic

SimulationContext = {
  scenario_request: ScenarioRequest, scoped_baseline_slice,
  policy_snapshot, allowed_capabilities,
  service_profiles, assumptions, sensitivity_spec, model_versions
}
ComparisonContext = {
  aligned_result_refs, option_refs, reference_option_ref, criteria_ref, criteria, profile_refs
}
MonitoringContext = { rollout_ref, selection_ref, selected_plan_ref, selected_scenario_ref, baseline_ref,
  committed_post_release_refs, comparison_spec, model_versions }
// comparison_spec = { target_specs_ref (exact ImprovementPlan.target_specs[] version),
//   rollout_cohort, rollout_window, rollout_milestone (từ RolloutRecord), baseline_model_profile }
// C10 dựng và pin; C08 kiểm cùng model/profile. Tách 'chưa đối chiếu target' với 'chưa đo được observed delta'.

ScenarioResultCandidate = {
  scenario_id, baseline_ref, observed_baseline, projected_hold, projected_candidate,
  projected_delta, sensitivity_ranges, assumptions, constraint_report,
  trade_offs, validity, gaps, provenance, versions
}
```

Tên signature là **[DESIGN]**; `compare` biểu diễn khả năng có thể gộp vào một call C07/C10, không hàm ý endpoint mới. `VPBankComparisonCandidate` pin các input theo §5.3; khi publish so sánh tập kết quả phải có identity riêng theo tập canonical và reference/criteria, không overwrite kịch bản thành phần. Mỗi metric output giữ `unit`, `basis`, `cohort`, window, coverage/sample size khi có, nhãn `observed`/`projected`, source/assumption refs và reason nếu không có giá trị. Diagnostics chỉ có lý do có thể xử lý, không echo dữ liệu nhạy cảm.

**[DESIGN]** (chốt theo integration review N04 / G09) Scope, merchant context, exact release/slice, `metric_selection` và `horizon` lấy từ `ScenarioRequest`/`baseline_ref` C07 §7; scoped slice và profile phải khớp pins. C08 sở hữu defaults/assumptions cho tham số mô phỏng được policy cho phép; không tự điền scope, baseline, metric basis hay quote thiếu. Measurement giữ rollout, selection/baseline và post-release exact refs; nếu cohort chưa đủ hoặc basis/window không tương thích, giữ unknown/diagnostic, không đo thành 0 hay suy improvement.

**[DESIGN]** (chốt theo integration review V3-03) `ComparisonContext` nhận exact pins từ `ComparisonRequest` C07 §7 qua mapping C10 §5. `criteria` là nội dung đã resolve của `criteria_ref` theo revision Z8 và policy/descriptor ghim; dùng reference đã chọn và kiểm tương thích theo metric ID/basis/cohort/window và horizon. Thiếu tiêu chí bắt buộc, ref không resolve được hoặc không so được → `SimulationDiagnostic` hoặc `VPBankComparison.status = incomplete` kèm gaps, không suy `not_applicable`. C08 không đổi mục tiêu, tự chọn reference hay thay top choice; kết quả giữ provenance `criteria_ref`, result/option và profile refs.

| Event / command theo overview §10 | Producer | Consume / phản ứng của C08 |
|---|---|---|
| `FindingsPublished` | C02 intent, C09/C10 sau commit | Gián tiếp qua C10: đánh dấu baseline cần xem lại khi release mới ảnh hưởng input; đọc release đã commit, không dùng event payload làm baseline. |
| `FindingChanged` | C02 intent, C09/C10 sau commit | Gián tiếp qua C10/C07: kiểm dependency theo `finding_key/version` nếu được tham chiếu; không tự thay `Finding` hay plan. |
| `OutcomeVerified` | C02 intent, C09/C10 sau commit | C07 dùng outcome cho opportunity; C08 chỉ consume `OutcomeEvaluation` nếu được pin trong lần đánh giá phù hợp, không map trực tiếp thành monitoring improvement. |
| `GoalsOrConstraintsChanged` | Merchant qua C13/C10 | C07 có thể tạo `ScenarioRequest` mới; C08 tính lại theo context version, giữ baseline cũ. |
| `StrategySelected` | C10 theo quyết định merchant qua C13 | Nhận exact `StrategySelection` đã commit; chưa đo nếu thiếu `RolloutRecord` hoặc post-release. |
| `NewMonitoringData` | C01 | C10 route và chờ release C02 post đủ điều kiện; C08 đo sau khi inputs được pin. |

`ScenarioRequest` là hợp đồng khái niệm §5, không phải event mới của §10. C08 produce candidate số liệu (Z7b), không tự sở hữu event §10 hoặc phát `VerificationRequired`, `OutcomeVerified`, `ApprovalRecorded`. `VerificationRequired`/`VerificationTask` thuộc luồng C02–C03/C04; C08 chỉ báo data gap cho C07/C10. Nếu cần notification về candidate sau commit, contract L3 là **[OPEN]**, không tự thêm cam kết L1.

| Decision | Code | AI | Human |
|---|---|---|---|
| Observed baseline và outcome nghĩa vụ | C02 quyết từ evidence, release có version | Không tự xác lập | Bổ sung chứng cứ theo quyền |
| Candidate và mục tiêu | C08 kiểm constraint/logic theo input; không đặt mục tiêu | C07 đề xuất và điều chỉnh | Merchant Owner xác nhận mục tiêu, chọn hoặc không chọn |
| Kịch bản hợp lệ và số liệu | C08 tính, kiểm và giải thích bằng lineage; C11 kiểm scope/governance | Không tự phát minh giá/SLA/số tiền | Xác nhận thông tin/cung cấp báo giá hoặc quyết chấp nhận trade-off |
| Approval, consent và thực thi | C11 kiểm quyền, độc lập, đúng version và audit | Chỉ đề xuất | Người có tên duyệt; người có thẩm quyền thực thi ngoài Finora |

## 8. Integrity, Safety & Failure Handling

| Failure mode / risk | Hành vi và graceful degradation |
|---|---|
| Scope/purpose sai, hồ sơ chứa PII hoặc refs không hợp lệ | Chặn và audit qua C11; giảm/che dữ liệu trước tool, log, export và demo. Không lộ sự tồn tại của record tenant khác. |
| Baseline chưa commit hoặc integrity không đạt | Không xuất kết luận số; đợi release hợp lệ. Nếu hiển thị bản cũ hợp lệ, ghi thời điểm và trạng thái lịch sử. |
| Missing denominator, mẫu nhỏ, SLA/fee không có, nguồn xung đột | Unknown/conditional theo field, kèm nguồn thiếu và câu hỏi kiểm chứng; không lấy 0, phí profile khác hoặc số AI làm mặc định. |
| Constraint sai, range cắt qua ngưỡng, budget không đủ | Infeasible/conditional có reason; không hạ constraint. Không cam kết cận toàn miền nếu chưa kiểm. |
| C07/AI không khả dụng | Core vẫn tính request đã hợp lệ; C07/C10/C13 có thể hiển thị hold hoặc template scenario tất định trong capability cho phép, gắn nhãn fallback, không giả AI live. [OPEN] Routing. |
| Timeout, retry, concurrent publish, baseline bị thay | Giữ kết quả hợp lệ đã công bố; retry cùng input hoặc yêu cầu request phiên bản mới. Dedupe và không duyệt kết quả stale. |
| Chưa rollout / chưa có post data / cohort drift | Chưa đo được hoặc không so được; không báo cải thiện, ROI hay thu hồi thành công. Không thêm công việc xử lý nghĩa vụ. |
| Approval thiếu, stale hoặc trùng người; consent thiếu/đã rút | Giữ pending/chặn handoff hoặc sử dụng tiếp theo theo C11; không carry approval qua version hoặc giả tạo second approver. |

C11 §4 S03 sở hữu gate approval cho exact action, không áp lên savings dự phóng, simulation, hold hoặc `StrategySelected`. MVP không handoff controlled strategy action. C11 giữ audit refs evidence → scenario/plan → quyết định → outcome khi có, và quản consent đúng mục đích trước khi sử dụng doanh thu đã xác minh cho mục đích khác. MVP không cấp tín dụng, gửi dữ liệu sang ngân hàng, chuyển tiền, ghi sổ, gửi claim hay phản hồi tranh chấp tự động.

## 9. Design rationale & alternatives

| Quyết định | Phương án khác | Lý do chọn / giới hạn |
|---|---|---|
| Baseline quan sát bất biến + hold dự phóng riêng | So candidate tương lai trực tiếp với actual lịch sử | Tách ảnh hưởng mix, kỳ và giả định khỏi thay đổi chiến lược; cần hold model rõ ràng. |
| Capability/model versioned, deterministic | LLM tính số hoặc solver tổng quát | Replay và test độc lập được; chỉ thêm capability khi đủ metric/profile và fixture. |
| Paired sensitivity + trade-off vector | Một expected ROI / weighted score mặc định | Không che outlier, blind spot hay lựa chọn của merchant; range trên grid không bảo đảm toàn miền. |
| VPBank fit và break-even theo điều kiện | Luôn ưu tiên VPBank hoặc gán phí sandbox | So đúng nhu cầu và tiêu chuẩn chứng cứ; kết quả có thể là cần báo giá hoặc pilot. |
| Before/after observables, không causal claim | Gọi chênh lệch sau rollout là lợi ích do chiến lược tạo ra | MVP báo đúng thứ đã đo; causal evidence cần thiết kế pilot và đối chứng phù hợp. |

## 10. Validation & acceptance strategy

Tất cả tiêu chí dưới đây là **kế hoạch nghiệm thu**, không phải kết quả test. Core chạy trên fixture độc lập trước khi áp dataset BTC theo profile.

| Lớp kiểm | Test / tiêu chí đạt |
|---|---|
| Independent arithmetic | Hand-check fee fixed/variable/tier/cap, break-even hai phía và đúng tại điểm hòa vốn, window/calendar, phí COD net, delay boundary, denominator 0. Kết quả khớp test vector theo rounding đã chốt; unknown không thành 0. |
| Invariants & metamorphic | Với mọi fixture: dịch chuyển bảo toàn cohort eligible và volume, hold đối chiếu chính nó có delta 0 cho metric biết được, đảo thứ tự tập unordered giữ identity, đổi dependency trọng yếu đổi identity. Replay cùng input/version có payload canonical trùng. |
| Sensitivity & fairness | Kiểm biên delta ghép cặp và refs sinh biên; scenario có interval cắt hard constraint không được gắn feasible toàn miền. Đổi tên provider nhưng giữ evidence/eligibility không đổi số và feasibility; thiếu phí VPBank không ra xếp hạng phí. |
| Monitoring | Selection-only và post chưa mature không ra gain. Fixture happy path có pre/post đủ và expected delta; fixture seasonality/mix shift, coverage drift, rollout dần và duplicate monitoring event phải hiện caveat hoặc not comparable, không causal claim. |
| BTC end-to-end | 40/40 merchant có trạng thái định lượng/conditional/hold/nêu thiếu gì và C07 có khuyến nghị kênh; 100% trường hợp §6.3 áp dụng có VPBank fit/partial fit, so sánh và điều kiện tốt hơn. Demo MCH-018 và MCH-011 theo Case §7; không hồi suy loss từ COD còn hạn, không hy sinh tiền khách. |
| BTC release dependency | Scope hệ thống 2.400/2.400 đơn và bốn demo; consume C02 baseline sau test Phụ lục A, 50 practice cases và các field liên quan trong worked examples. Không chạy lại payout matcher trong C08, không dùng ID/wording/thứ tự dòng làm rule. |
| Governance & failure | Không có publish cross-tenant, không handoff với approval stale/thiếu, hai lần duyệt cùng người bị chặn, > ngưỡng và mọi sửa sổ bắt buộc hai người; test đúng ngưỡng với action không sửa sổ. C11 kiểm consent scope/revocation; timeout, retry, parallel run không nhân bản artifact hiện hành. |
| Eval C07 integration | C08 không có model để eval độc lập. C07 [OPEN] dùng cùng scoped inputs và cùng verifier C08 so với fixed-channel/hold baseline; đo tỷ lệ phương án có evidence và trade-offs, hard-constraint violations trước/sau verifier, thích ứng khi goal đổi, số câu hỏi, latency/cost và useful fallback. Không lấy sandbox làm chứng cứ adoption/ROI. |

**[OPEN]** BA/C02/C07/C10/C11 chốt tolerance, minimum sample, comparison window, budget/latency và cách chấm trước freeze. Metric giảm nhưng denom không cùng basis là fail tính so sánh, không tính pass nhờ có output.

**Fixture tích hợp cần đạt:** thiếu quote/partial fit, cohort nhỏ và fallback định tính không méo basis; post-data trước rollout chưa so, rollout ghi sau cho phép recheck đúng window và trả `not_comparable` nếu lệch cohort/basis. Kết quả không sửa baseline lịch sử.

### 10.1 Fixture đo việc thiếu phí giao hàng [vNext · giả lập, chưa chạy]

Nối ví dụ ở [C07 §0.3](c07-prevention-improvement-agent.md) với hai kỳ thử **hoàn toàn giả định**. Không gán số liệu sau thử cho MCH-018. Mỗi kỳ có 100 đơn đủ điều kiện cùng cơ cấu và bốn lỗi được xác nhận qua kiểm độc lập. Phép kiểm mới chỉ hoạt động khi nhận bảng kê. Chủ đặt giới hạn thử tối đa 60 phút công thêm mỗi kỳ.

| Phép thử | Kết quả đúng |
|---|---|
| Kỳ trước phát hiện ngay 1/4 lỗi. Kỳ sau phát hiện ngay 3/4 lỗi | Tỷ lệ phát hiện ngay tăng từ 25% lên 75%, tức +50 điểm phần trăm. Tỷ lệ phát sinh vẫn 4/100 ở cả hai kỳ. Ghi cỡ mẫu nhỏ, chưa kết luận hiệu quả lâu dài hay số tiền tránh mất. |
| Đã chọn 30 lô theo dự tính ở §0.2, công thực đo tăng lên 80 phút ở kỳ sau | Vượt giới hạn 20 phút dù phát hiện sớm hơn. Chuyển chủ xem lại. Không tự mở rộng phạm vi. |
| Chỉ có lựa chọn, chưa có mốc thử hoặc kỳ sau chưa đủ thời gian | `not_measurable`. Không ghi delta hoặc tự tạo kết quả bằng số 0. |
| Kỳ sau chỉ còn hồ sơ bị cảnh báo và thiếu mẫu kiểm độc lập | Tỷ lệ phát hiện không so được. Nếu còn chỉ số công kiểm đủ nguồn, chỉ báo phần đó với `partially_measured`. |
| Cùng kết quả được phát lại, sau đó có đính chính | Cùng phiên bản chỉ tạo một phép đo. Bản đính chính sinh phiên bản mới và yêu cầu C07/C14 kiểm lại kết luận phụ thuộc. |

**Đối chứng với ca G7 giả lập ở đặc tả sáu giá trị.** Nếu cửa hàng An đổi cách xuất mã kiện thì đo lỗi gán nhầm trên kiện đủ điều kiện. Hai kỳ có 6/200 và 1/100 cho chênh lệch sau trừ trước là −2 điểm phần trăm. Ghi riêng công sửa và tỷ lệ mã đúng bị từ chối. Nếu phạm vi sau chỉ còn một trong ba điểm bán thì không dùng kết quả đó đại diện cho cả ba. Chỉ so lại cửa hàng có đủ dữ liệu ở cả hai kỳ.

**Ca kiểm chính sách [vNext].** Có trang giới thiệu dịch vụ mới nhưng chưa có điều khoản giá đúng đối tượng. `VPBankComparison` giữ `incomplete` khi thiếu giá để so. Đổi giá giữa đợt thử không được quy toàn bộ biến động phí cho biện pháp mới.

## 11. L3 Design Roadmap & Implementation Handoff

| Thứ tự | Workstream | Đầu ra freeze / phụ thuộc |
|---|---|---|
| 1 | Baseline & Metric Contract (S01) | Danh mục metric/cohort/basis, coverage và unknown codes; C02/C09 pin `release_id`, slice và fixtures. Chốt trước khi triển khai model. |
| 2 | Capability, Assumptions & Profiles (S02) | Strategy spec, constraint semantics, profile lifecycle, source precedence và effective date; C07/C12/BA/C11. |
| 3 | Simulation & Sensitivity (S03) | Model sheet, rounding/calendar, worked independent vectors, joint sensitivity bounds và compute budget; phụ thuộc 1–2. |
| 4 | Comparison & VPBank Fit (S04) | Fit matrix, break-even, branch conditional, UI field labels; C07/C12/C13, phụ thuộc 2–3. |
| 5 | Reproducibility, Publish & Governance (S05) | Golden canonical cases, identity, stale gates, event routing, audit; chốt input normalization cùng 1–2 và chạy contract tests trước tích hợp; C09/C10/C11. |
| 6 | Outcome Monitoring (S06) | Post-rollout fixture có nhãn, metric comparability, pre/post lineage, post trigger; C01/C02/C07/C09/C10/C13. Chỉ báo kết quả khi có data và evidence phù hợp. |

**MVP [DESIGN]:** ưu tiên hold, một dịch chuyển có hỗ trợ (gồm COD giữ lại hoặc chuyển phần eligible) và VPBank alternative theo §6.3, có sensitivity và feedback rerun; khuyến nghị cho mọi merchant kể cả khi phải giữ nguyên có lý do. Kiểm chứng monitoring bằng fixture ghi rõ là mô phỏng sau snapshot nếu chưa có feed thật. Sau MVP mới mở rộng catalog, automation theo dõi, review pilot và đối chứng. Không giảm chuẩn approval, isolation hay provenance để chạy demo.

## 12. Open decisions & cross-component sync

**Thay đổi 20/12/2026.** Chuyển hợp đồng tính vào C07. Không còn thành phần độc lập hay luồng chọn kịch bản riêng trên màn chủ. Giữ công thức để đọc bản cũ và đối chiếu bằng chứng.

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** Báo cáo sau triển khai dùng hai kỳ 14 hoặc 28 ngày và ngưỡng mẫu riêng cho từng chỉ số. Phân biệt biến động quan sát, giờ khai báo và mô phỏng. Không cộng vào tiền thu hồi.

| ID | Quyết định [OPEN] | Hợp đồng cần đối chiếu |
|---|---|---|
| O01 | **[DESIGN]** (chốt theo integration review OI-09) Dùng metric IDs/basis/window/cohort/coverage C02 §5. [OPEN] Ngưỡng đủ mẫu theo model/use case. | C02 `FinancialStateRelease`, `MerchantChannelMetrics`, evidence/`OutcomeEvaluation`; C09 `SimulationBaselineView`. Không yêu cầu C02 phát hành scenario inputs giả định. |
| O02 | **[DESIGN]** (chốt theo integration review N04 / G09 / V3-03) Dùng exact `ScenarioRequest` và `ComparisonRequest` C07 §7 qua C10 §5; C08 sở hữu assumptions/hold và `ComparisonContext`. [OPEN] Parameter schemas và targets theo strategy L3. | C07 `StrategyRecommendation`, `ImprovementPlan`; C13 goal/context capture. |
| O03 | **[DESIGN]** (chốt theo integration review G09) Dùng profile/quote provenance và điểm mở BA ở C12 §4 S05; status so sánh ở §5. | C12 cấp profile; C07 chọn option tham chiếu. |
| O04 | **[DESIGN]** (chốt theo integration review M10 / OI-05 / OI-10) Z7b lưu `MonitoringComparison`; dependency classes theo C09 §5. [OPEN] Encoding/precision của scenario key. | C09 Z7a–Z8 và `SimulationBaselineView`; C10 `Task/Event`, `WorkflowStatus`, commit/retry/invalidation; không mặc định event broker. |
| O05 | **[DESIGN]** (chốt theo integration review B01 / OI-07) C11 §4 S03 sở hữu approval; C08 chỉ cấp kết quả mô phỏng, không handoff strategy. | C11 `ValidationDecision`, `ApprovalRecord`, `ConsentRecord`, `AuditTrail`; C10 route; C13 approvals/consent requests theo §5. |
| O06 | **[DESIGN]** (chốt theo integration review M10 / OI-10 / G09) Guard ba ref và comparability ở §5/§7, profiles có nguồn từ C12; C10 sở hữu trigger. | Fixture chung G09: thiếu quote, partial fit, thiếu criteria, cohort nhỏ, post-release đến trước rollout; unknown không là 0. |
| O07 | **[DESIGN]** (chốt theo integration review M11 / OI-09) Giữ observed/projected, unknown có lý do và graceful fallback không lượng hóa; C07/C13 consume, không tính lại. | C07/C10 fallback, C09 `ScopedView<T>`, C13 đọc và hiển thị; consume chỉ số C08, không tính lại. |

Các hợp đồng đã chốt ở §5/§7; chỉ phần L3 được đánh dấu [OPEN]. C08 không có dependency trực tiếp vào C03/C04/C05/C06; dùng facts/outcomes đã commit qua C02 hoặc context được cấp qua C07/C09.

### Thay đổi theo integration review

- B01 — Tham chiếu gate C11, không đánh giá approval trong mô phỏng.
- M10 — Dùng rollout Z7c và publish `MonitoringComparison` Z7b.
- M11 — Định nghĩa exact `VPBankComparison` và bốn status.
- M12 — Dùng profile/policy đã resolve theo C12.
- OI-02 — Tham chiếu policy/profile có hiệu lực của C12.
- OI-05 — Giữ exact baseline và recheck material dependencies.
- OI-07 — Không biến simulation verdict thành sign-off.
- OI-09 — Đồng basis/horizon; không thay giá VPBank bằng phí sandbox.
- OI-10 — Đo trên rollout, baseline/selection và post-release đã pin.

Lần 2:

- M09 — Giữ output mô phỏng ngoài đường handoff.
- M10 — Đo từ three-ref binding; không suy rollout từ dữ liệu đến.
- M11 — Giữ trạng thái comparison có lý do và exact option ref.
- N04 — Consume shape C07; map baseline/metrics/reference và giữ defaults ở C08.
- G09 — Giữ comparability, coverage, provenance và unknown; dẫn profile về C12.

Lần 3:

- M10 — Tách selection/rollout khỏi `MonitoringComparison`; đo khi đủ exact refs.
- M11 — Giữ bốn trạng thái `VPBankComparison`, provenance và gaps.
- V3-03 — Định nghĩa `ComparisonContext`, resolve criteria qua C10, thiếu tiêu chí trả diagnostic/incomplete.
- G05 — Dùng freshness classes C09, không suy current từ event.
- G09 — Gom fixture comparison/monitoring, giữ observed/projected và unknown.
- G11 — Dùng profile budget/timeout/retry C10.

**Lần 4 (freeze 12/12/2026):** 
- V4-03 — monitoring lấy KPI/target từ `ImprovementPlan.target_specs[]`, cohort/window/mốc từ `RolloutRecord`; định nghĩa `comparison_spec`.

### Sửa đổi 13/12/2026 — vai trò người dùng và C14

- Vai trò: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định (overview v1.2 §2). Không đổi hợp đồng khác của file này.

### Sửa đổi 15/12/2026 — Prevention & Improvement [vNext]

- §0.1–0.3 gắn phép so vào chênh lệch đủ căn cứ của C07, tách ngăn phát sinh khỏi phát hiện sớm và quy định cách đọc kết quả theo phạm vi đã thử. §10.1 thêm fixture độc lập.
- Giữ `ScenarioRequest`, `VPBankComparison` và `MonitoringComparison` của §5–§7. Khi triển khai cần kiểm lại metric C02, C07, C09–C13 và đầu vào tri thức C14 theo cửa hàng. Chưa thay đổi API hoặc mã thực thi.

### Sửa đổi 15/12/2026 · Policy Agent [vNext]

Bổ sung nguồn chính sách C12 cho PRE-02/03, tách giả định, báo giá và kỳ chịu tác động. C08 vẫn tất định. Theo [tổng quan v1.4](../finora-system-overview.md), đây là yêu cầu cho bản đích, chưa nghiệm thu trên MVP hiện tại.

### Sửa đổi 20/12/2026 · Kịch bản trong bản xem trước

C08 giữ cùng cách tính kịch bản theo nhóm thanh toán và kỳ quan sát khi C07 chuẩn bị nhiều kênh cùng lúc. Bản xem trước chỉ dùng để đọc, chưa ghi kịch bản hoặc lựa chọn chiến lược. Khi có đề xuất đầy đủ, giao diện lấy lại đúng nhóm và kịch bản của phương án được chọn vì phương án sơ bộ có thể thay đổi.

## 13. Sources & review limitations

- **[DESIGN]** [`CLAUDE.md`](../../CLAUDE.md), [System Overview](../finora-system-overview.md) §5, §8–§14, §16–§18, [C02](c02-financial-intelligence.md) §4 S06–S07, §5, §7 và [C09](c09-shared-state.md) §3.2 (state zones), §4 (scoped views) và §12. Overview ưu tiên khi có khác biệt.
- **[BTC]** `H4B S1_Round 2_Topic 2_Case.md` §5, §6.2–§6.4, §7, §8.1 và Appendix A/B: payout binding của C02, khuyến nghị kênh, so VPBank, user protections, phân tách tham số business case khỏi merchant simulation. Chưa đối chiếu clarifications log chính thức.
- **[DATA]** Gói `ai-merchant-revenue-assurance/`: `README.md`, `FOR_TEAMS.md`, `docs/data-dictionary.md`, `docs/reconciliation-rules.md`, `reference/merchant_provider_contracts.csv`, `reference/sla_policies.csv`, `samples/worked_examples.md`, `practice_set/README.md`. Nguồn profile sandbox và acceptance, không phải luật hard-code, giá thị trường hay căn cứ suy ra xác suất chậm ngoài đời.
- **[DATA]** `docs/vpbank-merchant-services-snapshot.md` trong gói BTC: mô tả dịch vụ theo nguồn BTC ghi đọc ngày 07/12/2026, không có cam kết fee/SLA. **[OPEN]** BA/C12 đối chiếu nguồn chính thức có ngày và báo giá áp dụng cho merchant trước BRD/pilot; không tuyên bố đã có báo giá hoặc tích hợp thật.
- **Giới hạn review:** tài liệu này không báo số trên dataset, KPI sau triển khai, kết quả eval AI, thông số production hay hiệu quả nhân quả. C08 không có UI riêng; C13 sở hữu cách trình bày trade-offs, điều kiện và provenance theo thiết kế trải nghiệm merchant.
