# C07 — Prevention & Improvement Agent

**Finora · Hack4Biz S1 · Round 2 · Topic 2**

**Version:** 1.4 + vNext · 15/12/2026 · Prevention & Improvement (§0.1–0.4, §12)

**Level:** L2 — Component Architecture

**Status:** Bản L2 đã chốt ngày 12/12/2026. MVP hiện có tư vấn và lựa chọn theo kênh. Phần vNext dưới đây là đặc tả mục tiêu, chưa triển khai hay nghiệm thu.

**Parent:** [Tổng quan hệ thống](../finora-system-overview.md) (§5, §8–§18) và [C02](c02-financial-intelligence.md) (§4 S06–S07, §5, §7).

## 0. Phạm vi tài liệu

Từ chênh lệch đã phát hiện, C07 giúp chủ doanh nghiệp chọn một bước có thể sửa để tránh tái diễn và theo dõi kết quả cùng C08. C05 và C06 tiếp tục xử lý từng khoản đang mở.

**Tên trên giao diện** là “Cải tiến vận hành”, rút gọn thành “Cải tiến” trên thanh điều hướng di động. Chủ cần biết khâu nào gây chênh lệch lặp lại, nên sửa gì và kỳ sau kiểm kết quả ra sao. Tên rút gọn `prevention` dùng cho mô-đun `backend.prevention`, bộ định tuyến `backend.api.routes.prevention` và các phiên bản lời nhắc `prevention.v1` đến `prevention.v6`. Giữ đường dẫn `/channels`, `/recommendations` và `/strategy/select` dưới tiền tố của từng doanh nghiệp.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora, Understand → Resolve → Prevention & Improvement | Bên nào xác lập sự thật, đề xuất, kiểm và quyết định? |
| **L2 — Component Architecture** | **C07 và các subsystem** | **Từ baseline quan sát đến lựa chọn và theo dõi chiến lược như thế nào?** |
| L3 — Subsystem & Algorithm Design | Thuật toán, tool, schema logic, eval | Chọn tín hiệu, kiểm trade-off và dừng ra sao? |
| L4 — Implementation | Code, config, test, UI | Hiện thực và tái lập bằng môi trường nào? |

- **[BTC]**: Yêu cầu đề bài; clarifications log > Case > gói dữ liệu.
- **[DATA]**: Quy ước, fixture và tài liệu tham chiếu trong gói BTC, không mặc nhiên là dữ liệu thị trường.
- **[DESIGN]**: Đề xuất cần review và kiểm chứng; mặc định cho kiến trúc dưới đây.
- **[OPEN]**: Quyết định chưa chốt hoặc hợp đồng cần đồng bộ.
- **[PROBE]**: Quan sát thăm dò có giới hạn, không phải kết quả nghiệm thu; tài liệu không dựa vào probe để cam kết hiệu quả.

<a id="prevention-agent"></a>

### 0.1 Phạm vi vNext · Ngăn chênh lệch tái diễn

**[DESIGN · 15/12/2026]** Chủ cần biết “Lần sau làm khác đi ở bước nào, ai làm và dựa vào đâu để biết có hiệu quả?” [Đặc tả sáu giá trị](../plans/2026-12-15-six-core-values-spec.md) đặt PRE-01–03 trong lớp Prevention & Improvement. Phần này thu hẹp phạm vi đề xuất mới ở §1–§11.

**[Prevention & Improvement Agent](../architecture/agent-architecture.md#prevention).** `AgentTask` gắn với nhóm sự cố và cửa hàng. `SkillSpec` mô tả cách kiểm nguyên nhân, so biện pháp và đo lại. `ToolGrant` và `MemoryGrant` giới hạn công cụ và ngữ cảnh được dùng. `AgentResult` trả đề xuất có căn cứ hoặc lý do dừng. Chủ quyết định có thử hay không.

| Việc cần làm | Điều kiện và nơi xử lý |
|---|---|
| Xử lý tiền của đơn hiện tại | C02 xác lập nghĩa vụ. C05–C06 lập và theo dõi hồ sơ, C11 kiểm duyệt. Mọi khoản liên quan tiền khách vẫn được ưu tiên. Chủ từ chối thử biện pháp phòng ngừa cũng không đóng hồ sơ. |
| Ngăn lỗi cho những đơn tiếp theo | C07 chỉ mở đề xuất khi PRE-01 xác nhận vấn đề cụ thể và có một bước có thể tác động. Có thể bắt đầu khi hồ sơ cũ còn mở. C07 không tạo thêm yêu cầu tra soát hoặc đòi cùng khoản tiền lần hai. |
| Khuyến nghị kênh bắt buộc của Topic 2 | Giữ kết quả ở cấp merchant và đối chiếu VPBank theo §10.1, kể cả khi khuyến nghị giữ nguyên. Kênh bình thường có thể kết thúc ở “Giữ cách thu hiện tại” kèm căn cứ. Không sinh kế hoạch phòng ngừa chỉ để đủ số kênh. |

**[MVP hiện tại]** [Tư vấn toàn cửa hàng](../../src/backend/prevention/advice.py) nhận câu hỏi tự do. [Bộ chọn phương án](../../src/backend/prevention/recommend.py) xét mục tiêu và các quyền thay đổi trên cả kênh. Khi AI tắt, [C07](../../src/backend/prevention/agent.py) chọn ứng viên đầu. **[vNext]** Một câu hỏi tăng doanh số, tồn kho, tiếp thị hay “muốn giảm phí” tự nó không mở đề xuất. Khi không có chênh lệch phù hợp, trả lý do ngắn và giữ các số quan sát. Không chạy AI để lấp chỗ trống.

### 0.2 PRE-01 · Khi nào đáng can thiệp?

1. **Tìm tín hiệu.** Đọc cùng cửa hàng và đúng mốc dữ liệu từ bản C02 đã công bố. Dùng `Finding`, lịch sử xử lý C06 và cảnh báo `PatternAlert` của C14 nếu có. `recurring` hiện nhóm theo mã, bên chịu trách nhiệm và bước lệch với [tham số C12](../../src/backend/policy_catalog/parameters.py) mặc định 2 hồ sơ trong 30 ngày. Đây là ngưỡng mời kiểm tra. `channel_concentration` chỉ chỉ ra nơi cần xem, `major_incident` có thể là một sự cố đơn lẻ.
2. **Kiểm lại từng lần.** Truy về đúng `release_id`, `finding_key/version` và chứng từ đã che. Tính cửa sổ từ mốc có thể quan sát chênh lệch, giữ riêng ngày đặt đơn và lúc hệ thống biết dữ liệu. Không dùng chứng từ đến sau để biện minh cho quyết định cũ. Không đếm bản sửa, tái mở, thanh toán từng phần hoặc phát lại như lần mới. Một lỗi chung của một lô ảnh hưởng 20 đơn được ghi là một sự cố và 20 đơn chịu ảnh hưởng. Không gộp trùng giá trị trên dòng lô và dòng đơn. C02 cấp số tiền theo từng chiều, gồm cả trường hợp chỉ sai sổ và tác động tiền bằng 0.
3. **Tách nhóm có thể sửa cùng cách.** Phân biệt doanh nghiệp, cửa hàng có định danh nếu được cấp, kênh bán, phương thức, đối tác thực hiện bước lệch, loại khoản và phiên bản điều khoản liên quan. Cùng số tiền, cùng tên cổng hay cùng mã lỗi chưa đủ. Nếu tách nhóm làm mất điều kiện lặp, chỉ quan sát. Không suy diễn lỗi thuộc về bên nhận thanh toán. Trường thiếu quyết định cách can thiệp phải được xác minh trước.
4. **Tách sự kiện khỏi giả thuyết.** So với đơn bình thường cùng điều kiện nếu có. C07 nêu bước sai quan sát được, cách giải thích có thể kiểm tra, chứng từ phân biệt và điều có thể bác bỏ. Nếu chưa rõ, chỉ đề xuất phép kiểm an toàn ở bước quan sát được. Không chuyển nghi ngờ thành lỗi của nhân viên hoặc nhà cung cấp. Tiền đang trong hạn, dữ liệu thiếu và phí đúng hợp đồng đứng riêng.

| Kết quả sàng lọc của `Opportunity` | Phản hồi vNext |
|---|---|
| Lỗi lặp độc lập trong nhóm tương đồng hoặc một sự cố nghiêm trọng có điểm kiểm soát cụ thể | Trình một biện pháp có thể thử và lựa chọn giữ nguyên. Ghi rõ căn cứ “lặp lại” hoặc “sự cố đơn lẻ nghiêm trọng”. |
| Điểm yếu kiểm soát đã tái hiện từ chênh lệch, chưa đủ số lần để gọi là lặp | Đề xuất phép kiểm hẹp với một dòng đúng và một dòng sai. Nếu xác nhận được nơi làm mất thông tin, có thể thử biện pháp tại đúng bước đó. |
| Thiếu chứng từ phân biệt, phạm vi hoặc người kiểm soát | Giao đúng người một câu hỏi có thể đổi quyết định. Không hỏi lại câu còn hiệu lực trong cùng phạm vi. |
| Chưa có cơ chế can thiệp, lỗi không còn hiệu lực, đã bác hoặc đã thử thất bại trong cùng bối cảnh, hoặc chỉ có số liệu chung | Ghi lý do dừng. Không phát thông báo phòng ngừa mới. Nếu hồ sơ hiện tại còn nghĩa vụ, giữ nguyên ở C06. |

### 0.3 PRE-02 · Từ dấu hiệu đến quyết định của chủ

**[DESIGN]** Mỗi phương án dẫn từ `Opportunity` đến nhóm ảnh hưởng, chứng từ, giả thuyết, thao tác cần đổi, người thực hiện, thời điểm kiểm, chi phí và rủi ro phát sinh, chỉ số đích, điều kiện dừng và cách trở lại quy trình cũ. Hỏi chủ về giới hạn có thể đảo lựa chọn. Kế toán kiểm tính khả thi của chứng từ. Ưu tiên biện pháp hẹp, có thể đảo ngược. Phân biệt ngăn phát sinh, phát hiện sớm và giảm hậu quả.

**[DATA + DESIGN] Ví dụ kiểm lại ngày 14/10/2026.** [Hồ sơ MCH-018](../architecture/final-recommendations.md) có ORD-00394 và ORD-01107, cùng WEB, thẻ qua OnePay, mỗi đơn lệch đúng 35.000 đ phí giao hàng. Đối chiếu hai dòng `STL-00877-001/002` của ORD-01107 với đơn và hồ sơ trước. Kiểm riêng lô, điều khoản và nguồn độc lập trước khi gọi là tái diễn. Mốc đọc lịch sử này không còn nằm trong cửa sổ 30 ngày tại ngày chốt 02/12.

| Câu hỏi của chủ | Kết quả cần trình |
|---|---|
| “Hai khoản cũ ai xử lý?” | Giữ hai hồ sơ C06 và chứng từ riêng. Hai chênh lệch chưa chứng minh đã thu hồi được tiền hoặc quy trình mới sẽ tiết kiệm 70.000 đ. |
| “Thiếu ngay khi gửi đơn hay lúc quyết toán?” | Kế toán so phí giao khách trả với số gửi sang cổng, số cổng xác nhận và dòng bán trên bảng kê. Nếu thiếu nhật ký gửi, ghi rõ chưa phân định được. Nếu số gửi đã đủ, bác giả thuyết bỏ sót tại bước gửi. |
| “Ngày mai làm gì khác?” | Nếu số gửi thiếu, thử kiểm thành phần trước khi xác nhận đơn WEB có thu phí giao hàng. Nếu số gửi đủ, đối chiếu riêng thành phần này khi nhận bảng kê để phát hiện sớm. Giữ luồng bán và duyệt hiện tại. Đổi nhà cung cấp cần bằng chứng riêng. |
| “Khi nào tôi dừng?” | Chủ chọn thử trong một phạm vi có người phụ trách hoặc hoãn. Chốt trước mức công kiểm, số cảnh báo sai chấp nhận được và cách phục hồi. Nếu phép kiểm tạo nguy cơ thu trùng hoặc chặn nhầm đơn, yêu cầu dừng thử và báo chủ ngay. |

**[DATA + DESIGN] Đối chứng sai sổ.** Trong [ví dụ MCH-011 của C14](c14-business-knowledge.md), hai đơn WEB qua MoMo dùng biểu phí cũ ở bước ghi sổ nhưng ORD-01556 nằm giữa lại ghi đúng. Hỏi kế toán về mẫu nhập và phiên bản được dùng cho từng đơn. Nếu xác nhận mẫu cũ, thử kiểm ngày hiệu lực trước khi nhập. Đo số dòng dùng sai biểu phí trên số dòng đủ điều kiện. Giữ khiếu nại nhà cung cấp ngoài phương án này khi chỉ có bằng chứng sai sổ.

**Điều kiện đổi kênh.** Quyền đổi nhà cung cấp chỉ mở một lựa chọn để kiểm tra. Với từng phương thức trong cùng kênh, C08 kiểm tính thay thế, báo giá, khả năng trả mã đơn, công tích hợp và rủi ro khách bỏ thanh toán. Ví dụ chuyển khoản thiếu mã lặp lại có thể thử mã theo đơn, đối chiếu MerchantQR nếu chứng minh được khả năng giữ mã về sao kê. Thiếu phí giao hàng qua thẻ WEB chưa đủ để nói EcomPay sẽ khắc phục. Khi áp dụng §6.3, ghim so sánh cho đúng phương thức kể cả khi giữ nguyên. Không mượn so sánh ví để giải thích tiền mặt hoặc đưa dịch vụ ngân hàng vào yêu cầu hoàn theo đơn.

### 0.4 PRE-03 · Người quyết định, người kiểm và lần xem lại

**[DESIGN]** C07 giữ nhóm sự cố và phiên bản chứng từ trong `Opportunity`, truyền phạm vi qua `baseline_ref`, `metric_selection[]` và `strategy_parameters` của §7.1. C08 kiểm cả phương án giữ nguyên. `ImprovementPlan.target_specs[]` xác định chỉ số, mẫu số, cửa sổ và ràng buộc an toàn trước khi thử. Chưa có số dự báo vẫn có thể mô tả cách kiểm. Chưa có `scenario_ref` hợp lệ thì chỉ là bản nháp.

- Chủ có tên chọn thử, hoãn, bác hoặc yêu cầu thêm dữ liệu qua C13. C10 ghi quyết định đúng phiên bản, lý do và người chịu trách nhiệm. `StrategySelection` chỉ ghi lựa chọn kế hoạch. Mọi hành động tài chính liên quan đi qua C11 riêng. Người được giao triển khai bên ngoài Finora và xác nhận mốc thực tế bằng `RolloutRecord`.
- C07 đọc [kết quả đo C08](c08-strategy-simulation.md) để đề nghị duy trì, sửa, dừng hoặc chưa kết luận. Nếu chạm điều kiện dừng thì báo chủ, nêu bước quay lại, ai kiểm tra những đơn đã đi qua thử nghiệm. Người có quyền quyết định và xác nhận việc thực hiện. Không tự đổi cấu hình, đóng hồ sơ hoặc xác nhận kết quả.
- C14 rút quan sát từ bản đã commit của kế hoạch, quyết định, rollout và phép đo vào Z11 theo đúng doanh nghiệp, cửa hàng và hiệu lực. V10 cấp lại kết quả, gồm cả lần thất bại, hoãn, bác và lý do. `knowledge_used[]` giữ tham chiếu đúng phiên bản và mốc đọc. `knowledge_hypotheses[]` chờ người có tên xác nhận. Khi thay hợp đồng hoặc thay cách thu, xét lại phạm vi áp dụng. Không lấy kết quả của cửa hàng khác làm bằng chứng.

## 1. Component Overview

### 1.1 Goal

C07 trả lời cho Merchant Owner:

1. **Cơ hội ở đâu?** Phí, tốc độ tiền về, lỗi đối soát hoặc vấn đề tái diễn nằm ở lát cắt nào; dữ liệu có đủ để ưu tiên không?
2. **Có thể thay đổi gì?** Nên giữ, đổi nhà cung cấp, thêm hay bỏ kênh nào; phần nào có thể chuyển mà vẫn phục vụ khách?
3. **Đổi lại điều gì?** So với giữ hiện trạng, phí, ngày tiền về, công chuyển đổi và khả năng đối soát thay đổi thế nào theo mô phỏng? VPBank phù hợp khi nào?
4. **Nếu ưu tiên hoặc giới hạn thay đổi thì sao?** Phương án nào còn hợp lệ, cần mô phỏng lại gì, còn thiếu thông tin gì?
5. **Làm sao biết kế hoạch có tiến triển?** Chốt baseline, target, phạm vi rollout và dữ liệu cần thu; chỉ báo thay đổi quan sát khi đủ căn cứ.

### 1.2 Responsibility & boundary

| Trong C07 | Ngoài C07 |
|---|---|
| Đọc dữ liệu bình thường và lịch sử bất thường; tìm cơ hội, đề xuất ứng viên | C02 xác lập `FinancialStateRelease`, metrics, `Finding`, `Obligation` và `OutcomeEvaluation`; C05 chọn hành động Recovery cho vấn đề hiện tại |
| Yêu cầu simulation, lọc theo validity, diễn giải trade-offs | C08 sở hữu giả định, tính scenario, kiểm constraints, tính so sánh VPBank và số liệu monitoring |
| Phát hành `StrategyRecommendation` và `ImprovementPlan` có phiên bản | Merchant Owner xác nhận goals/constraints, chọn hoặc không chọn; C10 ghi quyết định merchant |
| Đặc tả cách đo và đề xuất điều chỉnh khi có quan sát mới | C11 kiểm quyền, approval, consent, audit; người có thẩm quyền triển khai ngoài Finora |

C07 không đợi toàn bộ case đóng mới phân tích, nhưng không được dùng tiền của khách làm doanh thu hoặc đánh đổi nghĩa vụ hiện tại lấy lợi ích tương lai. Không sửa policy, hợp đồng, sổ hoặc payout; không mở case/claim thay C05–C06. Kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định; hai UI theo C13 §1.4 (overview v1.2 §2); không có Bank Console, trợ lý marketing hoặc dự báo doanh số tổng quát trong MVP.

### 1.3 Design principles

- **Observed ≠ projected ≠ target:** baseline và forecast theo hợp đồng của C02 không phải tác động giả định; C08 sở hữu projection, Merchant Owner xác nhận target.
- **Feasibility before preference:** không bù hard constraint bằng lợi ích; chưa kiểm được không phải pass; không ép đổi kênh để đạt coverage.
- **Evidence-first:** chỉ dùng release đã commit và scoped refs; unknown khác 0; không dựa vào mã, wording hay thứ tự dòng để quyết định.
- **Human agency:** giữ lựa chọn hiện trạng; tách chọn chiến lược, duyệt hành động và triển khai.
- **Versioned and replayable:** pin input/result refs, không viết lại lịch sử; log căn cứ và lý do dừng, không lưu chuỗi suy luận nội bộ của model.

## 2. Component context

```mermaid
flowchart LR
    C02["C02: FinancialStateRelease"] --> C09["C09: scoped state và history"]
    C06["C06: case history và outcomes"] --> C09
    C12["C12: PolicySnapshot và AllowedCapabilities"] --> C10["C10: workflow và version checks"]
    C01["C01: NewMonitoringData"] --> C10
    C09 --> C10
    C13["C13: Merchant Owner"] -->|"Goals, feedback, selection"| C10
    C10 --> C07["C07 · Prevention &amp; Improvement Agent"]
    C07 <-->|"Scoped requests và verified result refs"| SIM["Hàm so sánh trong C07"]
    C11["C11: authorization, validation và approval"] -.-> C10
    C11 -.-> C07
    C07 -->|"Recommendation và ImprovementPlan"| C09
    C09 -->|"Read model"| C13
```

Mũi tên là hợp đồng logic; gọi công cụ qua boundary có kiểm quyền và workflow, không hàm ý C07 đọc DB hay triển khai service riêng.

| Hướng | Component | Hợp đồng C07 sử dụng |
|---|---|---|
| In | C02 qua C09 | Release đã commit: `release_id`, `as_of`, `MerchantChannelMetrics`, `Finding` với `finding_key/version`, coverage/traces, `OutcomeEvaluation`; `Obligation`/`VerificationTask` là read-only context nếu được cấp. |
| In | C06 qua C09 | Consume ResolutionCase, ActionStatus, CaseOutcome; chỉ coi outcome tiền đã kiểm chứng khi truy được về C02. |
| In | C13 / C10 | Consume goals, constraints, preferences, quyết định và feedback của merchant; `StrategySelection`/`RolloutRecord` theo C10 §5. |
| In / Out | C14 qua C09 | Consume `KnowledgeView` V10 của C14 (C09) theo mốc của task: hồ sơ doanh nghiệp, tri thức có tier, case tương tự, cảnh báo. Tri thức là ngữ cảnh, không phải bằng chứng; claim vẫn trỏ bản ghi nguồn. Artifact ghi `knowledge_used[]` và `knowledge_hypotheses[]`; giả thuyết chỉ thành tri thức khi người có tên xác nhận. Cảnh báo vấn đề lặp lại và rủi ro tập trung theo kênh là đầu vào tìm cơ hội phòng ngừa; phương án chủ đã bác không đề xuất lại khi bối cảnh không đổi. |
| In | C12 qua C10 | Consume `PolicySnapshot`, `AllowedCapabilities`, profile refs có nguồn và hiệu lực; [OPEN] registry/projection chi tiết. |
| In / Out | C08 | Gửi `ScenarioRequest`; consume `ScenarioResult`, `Trade-offs`, `Assumptions`, `VPBankComparison` và MonitoringComparison của C08. |
| In / Out | C11 / C10 / C09 | Quyền đọc/gọi tool, ValidationDecision, trace; C07 phát hành artifact vùng của mình, workflow ghi selection. C01 báo dữ liệu mới qua C10, không cấp raw data trực tiếp cho C07. |
| Out | C13 qua C09 | Read view của recommendation, plan, gaps, status và monitoring refs; C13 render và nhận feedback. |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

| Subsystem | Vấn đề | Phương pháp đề xuất |
|---|---|---|
| S01 — Context & Opportunity Discovery | Tín hiệu nào đáng xem, kể cả không có exception? | Evidence gates, phân lát cắt, gom tín hiệu và kiểm coverage |
| S02 — Strategy Synthesis & Simulation | Thử được thay đổi nào trong giới hạn nào? | Bounded agent loop, capability instances, simulation C08 |
| S03 — Trade-off & VPBank Recommendation | Phương án nào phù hợp hơn, ở điều kiện nào? | Filter validity, dominance có điều kiện, ưu tiên của merchant |
| S04 — Feedback & Improvement Planning | Merchant muốn điều chỉnh/chọn gì và cần đo thế nào? | Versioned feedback, recheck, plan và targets |
| S05 — Monitoring & Adaptation | Sau triển khai quan sát được gì và khi nào cần xem lại? | Pin rollout/pre/post, consume measurement, trigger có giới hạn |

### 3.2 Architecture overview

```mermaid
flowchart TD
    CTX["Committed evidence và merchant context"] --> DISC["S01: Discover opportunities"]
    DISC --> SYN["S02: Generate and simulate"]
    SYN <-->|"ScenarioRequest / Result"| SIM["Kiểm chứng bằng quy tắc"]
    SYN --> COMP["S03: Filter and compare"]
    SIM --> COMP
    COMP --> GATE["C11: output validation"]
    GATE --> PLAN["S04: Recommend và prepare plan"]
    HUMAN["Merchant feedback và selection qua workflow"] --> PLAN
    PLAN -->|"Confirmed context revision"| DISC
    PLAN -->|"Selected plan ref"| MON["S05: Monitor and adapt"]
    NEW["Post-rollout evidence và C02 release"] --> MON
    MON <-->|"Monitoring inputs / comparison ref"| SIM
    MON -->|"Review trigger nếu đủ căn cứ"| DISC
```

Gate áp dụng trước Observe/Act và trước publish; sơ đồ lược các bước recheck qua C10. Feedback quay lại theo request có input mới hoặc bước còn budget, không tự kích hoạt từ output.

### 3.3 Ownership & interaction contracts

| Subsystem | Input | Output & authority | Không làm |
|---|---|---|---|
| S01 | C02 metrics/findings/outcomes, C06 history, merchant context | Tập cơ hội với evidence refs, gaps và priority reasons | Tính lại fees/exposure; xác minh root cause |
| S02 | Cơ hội, hard constraints, capability/profile refs, budget | Strategy candidate và `ScenarioRequest`; refs kết quả C08 | Tự điền phí/SLA, tạo `Assumptions` có thẩm quyền hay nới bound |
| S03 | Kết quả C08, priority, reference candidate | `StrategyRecommendation` candidate; lý do và điều kiện so sánh | Override validity, đổi tiêu chí, chọn thay Owner |
| S04 | Recommendation đã kiểm, feedback, quyết định qua workflow | `ImprovementPlan` candidate có baseline/target; đề nghị replan | Ghi selection, context, approval hoặc xác nhận rollout |
| S05 | Plan/selection, rollout, post release, C08 monitoring | Đề nghị review/recommendation revision; liên kết monitoring ref qua workflow | Ghi số C08, outcome C02/C06 hay kích hoạt rollout |

## 4. Subsystem & Algorithm Strategy

### S01 — Context & Opportunity Discovery

**Vấn đề:** Phí hợp đồng cao, phí tính sai, payout trong hạn và payout trễ là các tín hiệu khác nhau. C07 cũng phải phục vụ merchant không có finding mở.

| ID | Phương pháp đề xuất | Đầu ra / edge cases |
|---|---|---|
| A01.1 | Pin release, coverage, policy/context versions; lọc lát cắt merchant × channel × provider/rail C02 công bố. Phân biệt gross/net, count/value, ngày làm việc và window. | `BaselineRef`; thiếu mẫu số hoặc chưa đủ mẫu → gap; không tự tính từ raw records. |
| A01.2 | Đọc phí hiệu dụng/deductions, SLA/tốc độ tiền về, lỗi đối soát, exposure/ageing và cơ cấu kênh theo semantics C02. | Phí cơ cấu có thể đưa vào what-if; sai phí hiện tại thuộc Recovery. `in_transit`/unknown không phải loss. |
| A01.3 | Tìm tái diễn từ findings, `OutcomeEvaluation` và C06 history có provenance; không đếm lại cùng `finding_key` qua các release; phân biệt correction, partial settlement và một case kéo dài. | Gợi ý phòng ngừa, không sinh nghĩa vụ; tách recovered/refunded/accepted loss; ticket đóng không chứng minh tiền về. |
| A01.4 | Ưu tiên theo mục tiêu, coverage và mức liên quan; tách data gaps, bảo vệ tiền khách ở mọi phương án. | Có thể chỉ khuyên giữ có điều kiện; không tuyên bố hiện trạng là phương án tốt nhất. |

**Phương án cân nhắc:** chỉ dùng exception bỏ sót kênh khỏe nhưng phí cao; tổng merchant che khác biệt cohort. MVP dùng tín hiệu có giải thích, không học xác suất thất thoát từ snapshot. **[OPEN]** C02/C06 chốt metric IDs, maturity, min sample và lineage đủ phân biệt các lần tái diễn.

### S02 — Strategy Synthesis & Simulation

**Vấn đề:** Template cố định khó thích ứng, nhưng candidate tự do không kiểm được. Tách strategy intent khỏi số mô phỏng.

| ID | Phương pháp đề xuất | Đầu ra / edge cases |
|---|---|---|
| A02.1 | Khởi tạo `hold`, sinh ứng viên giữ/đổi/thêm/bỏ hoặc dịch chuyển tỷ trọng trong cohort đủ điều kiện; thử biện pháp phòng ngừa như tăng ref đối soát nếu được catalog cho phép. | Đổi provider, rail, sales channel không mặc định tương đương; bỏ chỉ khi đường thu còn lại đáp ứng hard constraints. |
| A02.2 | Chọn capability/version, scope, horizon, tham số hoặc bounds được phép, criteria và refs; muốn đổi ràng buộc thì hỏi merchant. | `ScenarioRequest` typed; không gửi phí, SLA hay adoption do model nghĩ ra. Giá trị/range/unknown của giả định thuộc C08. |
| A02.3 | Gọi C08 `simulate` với bối cảnh pin qua C10; giữ cohort/horizon/basis nhất quán; dedupe và dành budget cho VPBank alternative khi áp dụng. | Hard fail → loại; thiếu dữ kiện → conditional/gap. `hold` không pass thì chỉ là tham chiếu, không là option feasible. |
| A02.4 | Dựa vào diagnostics để sửa trong bound, tìm ref qua scoped tools hoặc hỏi/dừng. | Không lặp candidate bị loại khi input không đổi; không nâng số mô phỏng thành dự báo chắc chắn. |

**Phương án cân nhắc:** enumerate toàn tổ hợp dễ tái lập nhưng bùng nổ khi mix nhiều kênh; AI tự tính không audit được. MVP giới hạn ứng viên theo cơ hội/capability. **[OPEN]** C08/C12 chốt tham số, model hỗ trợ và cách đưa prevention option chưa lượng hóa.

### S03 — Trade-off & VPBank Recommendation

**Vấn đề:** Phí thấp hơn không luôn tốt hơn nếu thời gian nhận tiền, effort, dữ liệu đối soát hoặc trải nghiệm khách kém hơn.

| ID | Phương pháp đề xuất | Đầu ra / edge cases |
|---|---|---|
| A03.1 | Lọc feasibility C08 và gate C11 trước khi so; tách khả thi, có điều kiện và bị loại. | Không xếp unknown như 0/pass; vi phạm hard constraint không hiện như lựa chọn khả thi. |
| A03.2 | So phí, timing, risk/quality, effort và fit trên cùng basis. Ưu tiên option không bị option khác tốt hơn trên ít nhất một chiều mà không kém ở các chiều còn lại; sau đó áp ưu tiên merchant đã xác nhận. | Không kết luận dominance nếu thiếu chiều quyết định, khác cohort hoặc kết luận đổi theo sensitivity. Nếu hòa/chưa rõ ưu tiên, show song song và hỏi đúng trade-off. |
| A03.3 | Với recommendation nêu dịch vụ non-VPBank hoặc giữ setup non-VPBank, gửi C08 phương án tham chiếu ưu tiên và profile VPBank. Dùng cùng chuẩn evidence, constraint và horizon. | [BTC §6.3] Đặt phương án gần nhất cạnh top choice và nêu điều kiện tốt hơn. Không áp cho claim/refund theo đơn; không ưu ái VPBank vì rubric. |
| A03.4 | Diễn giải so sánh C08: phí, timing, công triển khai, giá trị thu tiền và quyền/khả năng lấy dữ liệu đối soát. Giữ giả định/unknown ngay tại số. | Báo giá/SLA có nguồn ghi ngày và scope hoặc giả định minh họa có nhãn. Thiếu cả hai thì không lượng hóa. Chỉ dùng break-even nếu C08 cung cấp. |

**[DATA] Định hướng fit theo snapshot BTC đọc ngày 07/12/2026** (không phải báo giá hoặc cam kết VPBank):

| Nhu cầu | Dịch vụ cần kiểm fit | Không được suy diễn |
|---|---|---|
| QR / chuyển khoản tương tự | MerchantQR / QR Payment | Cùng nhãn VietQR không chứng minh cùng phí, SLA hay refs đối soát. |
| Thu thẻ tại quầy | POS và SmartPOS | Không khẳng định điều kiện đăng ký, thiết bị hoặc file/API đối soát có sẵn. |
| Thu thẻ chạm di động | SoftPOS | Kiểm NFC và cách dùng phù hợp; không coi thay mọi kiểu chấp nhận thẻ. |
| Checkout web/app | EcomPay | Kiểm phương thức và công tích hợp; không suy quyền can thiệp settlement của marketplace. |
| COD, marketplace hoặc cash không tương đương trực tiếp | Chỉ so phần thu thực sự đủ điều kiện, ví dụ MerchantQR cho khách đồng ý chuyển | Không gán VPBank là hãng COD/marketplace; nếu không có substitute trực tiếp, ghi lý do và điều kiện của phương án gần nhất nếu có. |

Dùng `VPBankComparison` C08 §5: pin exact comparison ref cho phương án ưu tiên cùng horizon/basis; nếu cần so nhưng chưa có ref, giữ `incomplete` + reason. Không suy `not_applicable` từ ref vắng. Partial fit, `no_direct_equivalent` và `compared` theo status C08; không dùng phí sandbox thay báo giá VPBank, chỉ lượng hóa phần C08 xác nhận.

`merchant_provider_contracts.csv` và `sla_policies.csv` chỉ dùng theo scope sandbox dù provider có tên giống ngoài đời; không gán giá sandbox cho VPBank, không dùng giá thị trường thay observed baseline. **Phương án cân nhắc:** điểm ROI duy nhất giấu trade-off và unknown. **[OPEN]** C08/C12/BA chốt fit, quote freshness, tie và trường hợp không thay trực tiếp được.

### S04 — Feedback & Improvement Planning

**Vấn đề:** Cần thích ứng khi merchant đổi mục tiêu mà không mất baseline cũ hoặc ngầm duyệt/chuyển kênh.

| ID | Phương pháp đề xuất | Đầu ra / edge cases |
|---|---|---|
| A04.1 | Tách goals, hard constraints, preferences và evidence mới. Hỏi một điểm có thể đổi feasibility/trade-off; chỉ consume context revision xác nhận qua C13/C10. | “Giữ COD” và “bỏ COD” → hỏi lại bound, không giải ngầm. Dismiss/defer hợp lệ. |
| A04.2 | Chỉ đổi thứ tự ưu tiên → so lại nếu results còn hợp lệ với cùng constraints/horizon. Đổi scope, bounds, profile hoặc tham số ảnh hưởng số → mô phỏng lại. | Thay đổi trọng yếu tạo version mới; không ghi đè baseline/assumptions hoặc chuyển approval. |
| A04.3 | Pin baseline, scenario/recommendation refs, mục tiêu/constraints, KPI/target, cohort/window, rollout evidence cần thu và owner/bước ngoài Finora. | Target do merchant xác nhận; khi thiếu, ghi pending trong draft, không tạo target giả. |
| A04.4 | Kiểm `StrategySelection` đúng bản qua workflow; giữ cờ controlled action để giải thích hạn chế. | MVP không handoff action strategy; selection không phải approval hoặc rollout. |

**Projection C13.** Khu vực “Cải tiến vận hành” và phần so kênh phân biệt “đã quan sát”, “mô phỏng”, “mục tiêu”, “chưa biết” bằng chữ và mở được nguồn/giả định. CTA “Chọn kế hoạch để theo dõi” không có nghĩa “Đã chuyển kênh”. Không chỉ dùng màu; che PII theo design system. **Phương án cân nhắc:** auto-select làm mất quyền merchant. **[OPEN]** C13/C10 chốt payload, C11 chốt routing action.

### S05 — Monitoring & Adaptation

**Vấn đề:** Chọn plan không chứng minh rollout; mix, mùa vụ, maturity và coverage có thể tạo chênh lệch trước/sau không do chiến lược.

| ID | Phương pháp đề xuất | Đầu ra / edge cases |
|---|---|---|
| A05.1 | Pin selection, plan/scenario version, baseline và mốc/cohort rollout theo evidence hoặc attestation có nguồn. Chờ `NewMonitoringData` và C02 post release đã commit. | Chưa rollout, chưa đủ kỳ hoặc mơ hồ scope → chưa đo được; rollout dần tách nhóm theo mốc có chứng cứ. |
| A05.2 | Workflow gọi C08 `measureOutcome`; consume `MonitoringComparison`, comparability, coverage và caveats. | C08 tính observed delta và target check; không so được ≠ 0. `OutcomeEvaluation` của C02 là kết quả nghĩa vụ, không phải tác động chiến lược. |
| A05.3 | Hiện pre/post, target và projected range riêng. Nếu vượt review bound đã xác nhận hoặc lỗi tái diễn thì đề nghị xem lại, không tự sửa plan. | Correction/reversal → revision mới; thiếu dữ liệu hậu rollout → không báo cải thiện hay thất bại. |

**Phương án cân nhắc:** MVP so trước/sau có guardrail; pilot đối chứng chỉ khi đủ quyền/dữ liệu. Không suy nhân quả hay ROI thực. Rollout và readiness theo C10/C08. [OPEN] Ngưỡng review và maturity chi tiết.

### Tra điều khoản trước khi khuyên đổi quy trình · vNext 15/12/2026

C07 yêu cầu tra khi thiếu căn cứ quyết định phạm vi thử, quyền chọn kênh hoặc điều kiện so VPBank. C10 lập `PolicyQuery` theo quyền C11 rồi chuyển tới [C12 · Policy Agent](c12-policy-capability-catalog.md#policy-agent). Tách điều khoản khi phát sinh lỗi với điều khoản cho lần thử tới. Với `PolicyAnswer` ở trạng thái `resolved`, ghim đúng mục của `PolicySnapshot` đã công bố mà bộ tra cứu tất định chọn, kèm mốc hiệu lực. Việc điều khoản tồn tại chưa chứng minh đơn cụ thể vi phạm.

Nếu chỉ có nguồn chờ xác nhận, còn xung đột hoặc thiếu căn cứ, giữ phương án liên quan ở mức cần kiểm. Không biến thông báo công khai thành giá của cửa hàng. Từ chối truy cập thì dừng phần đó. Khi C10 báo thay đổi trọng yếu, kiểm lại đúng nhóm, giả thuyết và lựa chọn bị ảnh hưởng trước khi trình chủ. Không tự chọn lại kế hoạch.

## 5. Shared Domain Model & Data Flow

### 5.1 Entities và lineage

| Model | Nội dung tối thiểu / authority |
|---|---|
| `PreventionContext` | [DESIGN] Input projection chứa `merchant_scope`, principal/purpose binding, release/context/policy refs, capabilities, metrics/findings/outcomes, gaps và budget; không phải bản ghi merchant context mới. |
| `BaselineRef` | Ref bất biến tới C02: `release_id`, `as_of`, scope, cohort/window, metric basis, coverage, input versions. Observed baseline tách projected `hold` của C08. |
| `Opportunity` / `StrategyCandidate` | Artifact nội bộ: cơ hội có theme, evidence refs và readiness; candidate có intent, capability/version, cohort, bound/parameter refs, dependency set và lý do. |
| `ScenarioRequest` | C07 author shape chuẩn §7; C10 pin inputs, C08 kiểm và sở hữu assumptions. |
| `StrategyRecommendation` | C07 ref/version, baseline/context/policy, options, rationale, gaps, scenario refs, exact `VPBankComparison` ref và status cùng horizon/basis nếu có; nếu còn thiếu, `incomplete` có reason khi phải so, không suy status từ ref vắng. |
| `ImprovementPlan` | C07: ref/version; pin recommendation, baseline, scenario và assumptions refs; goals/constraints, KPI/target provenance/cohort/window, điều kiện rollout và cờ cần duyệt. |
| Selection, rollout & monitoring | C10 ghi `StrategySelection` và `RolloutRecord` của merchant ở Z7c; C08 author `MonitoringComparison` Z7b từ exact rollout, baseline/selection và committed post-release. C07 chỉ consume. |

`Finding` pin theo `finding_key/version` và release nguồn; `Obligation` dùng identity của C02, không dùng amount mutable làm khóa. `VerificationTask` thể hiện còn cần kiểm chứng, không phải evidence xác nhận; C07 không tạo task này. Profile/policy, `OutcomeEvaluation` và C06 outcomes có refs độc lập để đánh giá lại khi cần, không sửa lịch sử.

### 5.2 Trạng thái logic

| Trục | Giá trị đề xuất | Owner / chuyển trạng thái |
|---|---|---|
| Recommendation | `candidate` → `validated` hoặc `blocked` | C07 chuẩn bị; C08 xác nhận số/validity, C11 gate; chỉ đọc như bản phát hành sau commit. Fallback là mode, không phải bypass. |
| Freshness | `current` → `needs_recheck` → current nếu xác nhận lại cùng dependencies, hoặc `superseded` | Workflow kiểm relevance; thay đổi trọng yếu tạo bản mới. Giữ nội dung và lịch sử bản cũ; không dùng bản stale để chọn/duyệt. |
| Merchant decision | `not_selected`, `selected`, `deferred` / `declined` | Workflow ghi theo command merchant đã xác thực, không thay trạng thái duyệt C11. [OPEN] Enum C09/C10. |
| Monitoring | `not_measurable`, `not_comparable`, `partially_measured`, `measured` | Consume C08. `measured` không đồng nghĩa đạt target, thành công hay quan hệ nhân quả. |

### 5.3 Data transformation

`Committed scoped views` → `Opportunity` → candidate + `ScenarioRequest` → C08 result refs → recommendation đã kiểm → versioned plan → workflow selection và rollout evidence → C08 MonitoringComparison → review nếu cần. Không dùng số trong text model làm input tài chính.

C07 trình `projected_delta` của C08 theo `projected_candidate` so với `projected_hold` cùng horizon; không suy chênh lệch bằng cách lấy số giả định trừ observed baseline. Khi theo dõi, `observed_delta` là số so kỳ quan sát do C08 phát hành, độc lập với target và khoảng mô phỏng.

**[DESIGN] Ví dụ độc lập:** Owner muốn giảm chậm thu COD nhưng giữ COD cho khách không chấp nhận trả trước. So giữ nguyên với đổi hãng hoặc dùng QR cho nhóm đồng ý; C08 loại bỏ hết COD nếu vi phạm bound. Khi Owner ưu tiên effort hơn thời gian, C07 so lại option còn hợp lệ; nếu nhóm được phép chuyển hẹp hơn, mô phỏng lại. Thiếu post data thì chưa đo được. Ví dụ không xác lập phí, SLA hay outcome nào cho merchant BTC.

## 6. Execution Lifecycle

### 6.1 Luồng chính

1. C10 resolve scope, permissions, data currency và snapshot dependencies; C07 Observe qua projection đã commit.
2. C07 tìm cơ hội và gọi C08. Kiểm capability, validity/constraints rồi so theo mục tiêu. Trả disposition khuyến nghị kênh cho mọi merchant, kể cả giữ/chờ có điều kiện, không chỉ merchant có issue.
3. C11 kiểm output và freshness trước khi C10 điều phối commit qua C09. C13 hiển thị kết quả từ refs và nhận feedback; C07 chuẩn bị plan theo yêu cầu hợp lệ.
4. Merchant chọn qua C13; C10 commit `StrategySelection` pin đúng plan/baseline/version rồi phát `StrategySelected`. Chỉ chọn để theo dõi, không handoff controlled action. Bản plan mới không tự chọn successor.
5. Sau rollout và post data đủ, C10 gọi C08 measurement; C07 có thể đề nghị giữ hoặc xem lại. Không tự re-run vì vừa phát hành recommendation.

### 6.2 Bounded agent loop

| Bước | C07 thực hiện | Gate / stop |
|---|---|---|
| **Goal** | Nhận mục tiêu, ưu tiên, constraints và purpose theo context version. | Thiếu hard constraint quyết định → hỏi hoặc trả chưa đủ dữ liệu. |
| **Observe** | Đọc metrics/findings/outcomes và capabilities qua scoped tools. | Sai scope/quyền/integrity → chặn; thiếu evidence hợp lệ → ghi gap. |
| **Plan** | Sinh structured candidates, chọn comparator và tool trong budget. | Không dùng free text từ chứng từ/profile làm instruction; schema/capability sai → sửa hoặc loại. |
| **Act (tools)** | Chỉ đọc hoặc yêu cầu C08 đánh giá. | C11 authorize từng call/purpose; không leo quyền, không thao tác bên ngoài. |
| **Evaluate** | Code đối chiếu validity, claims, refs, điều kiện VPBank, labels và quyền publish. | Hard fail → loại; conditional → hiện điều kiện, không coi là feasible. |
| **Adapt / Stop** | Đổi option trong bounds, hỏi điểm có thể đổi quyết định hoặc dừng với kết quả đã kiểm. | Dừng khi đủ lựa chọn có ích, chờ merchant, thiếu dữ liệu, không còn phương án, không tiến triển, hết budget hoặc lỗi không hồi phục. |

| Tool logic | Scope và giới hạn |
|---|---|
| `readPreventionView` | Một merchant, pin release/context; aggregate và scoped finding/outcome refs đã che PII. Không SQL/raw attachments. |
| `readAllowedCapabilities` | Policy/profile projection có version và source date qua C10/C12; không web/network tùy ý, không ghi policy. |
| `simulateScenario` | C08 `simulate` với request typed, baseline pin và capability cho phép; nhận diagnostic/result refs. |
| `compareScenarios` | C08 `compare` qua C10 theo exact `ComparisonRequest` §7; chỉ so aligned result/option refs dưới criteria đã resolve. |

`measureOutcome` do workflow gọi theo post inputs, không là tool tự do của model. Hỏi người và ghi artifacts qua workflow đã kiểm; không cấp tool ghi context, selection, approval, gửi claim, tạo giao dịch hoặc export ngoài scope.

**Budget MVP [DESIGN]:** một merchant/version mỗi run; tối đa 3 vòng Plan–Act–Evaluate, 12 tool calls (tối đa 6 `simulate` và 2 `compare`, tính cả retry), 30 giây xử lý, 12.000 model tokens input + output và `max_cost` theo config phiên bản. Dừng ở giới hạn đầu tiên; reserve quota trước call, không gọi live AI nếu thiếu cap/biểu giá kiểm được. [OPEN] Chốt cap tiền và tuning bằng eval, không coi đây là latency/cost đã đo. Không chờ phản hồi người trong một run; input mới mở run khác có giới hạn, không reset quota của retry.

**Structured output & verifier:** nhận enums, capability refs, metric/result IDs và reason refs theo §7. Dựng số/đơn vị/nhãn từ refs có thẩm quyền; không hiển thị claim tự do không kiểm được. Kiểm schema, scope/version, semantic claim, constraints và governance trước publish. Ghi stop code, tool/model versions, usage, refs và lý do loại, không yêu cầu chain-of-thought.

### 6.3 Trigger, retry và idempotency

- Key theo merchant, operation, command/request identity, pinned inputs và config; cùng key khác payload → conflict. Replay artifact đã commit, không đòi LLM sinh bytes giống nhau.
- C08 có identity tất định riêng; lookup trước khi gọi lại. Retry lỗi transient trong budget gốc; không retry mù lỗi validation/quyền. Phần đã kiểm nếu còn hữu ích có thể hiện với nhãn giới hạn, không trình bày như full result.
- C09/C10 recheck revision lúc commit; run cũ không overwrite active recommendation hoặc selection. Release mới không liên quan không tự hủy plan; không xác định được relevance thì cần recheck. Không sắp release theo hash `release_id`.
- Dedupe event theo source identity/version và consumer task. Invalidation theo scope, `finding_key/version`, metric/cohort, context và policy/profile deps; coalesce theo revision, không fan-out toàn bộ merchant. Historical replay không ghi active state, selection hay approval.

## 7. Public Interface & Decision Authority

### 7.1 Logical interface

Signature **[DESIGN]** không chốt HTTP API. C10 enrichment `ScenarioRequest` thành `SimulationContext` của C08, không trao quyền cho C07 phát hành giả định.

```text
recommend(context: PreventionContext) -> RecommendationCandidate | PreventionDiagnostic
prepareImprovementPlan(context, validated_recommendation_ref, option_ref,
  target_decision_ref?) -> ImprovementPlanCandidate | PreventionDiagnostic
reviewMonitoring(selected_plan_ref, monitoring_comparison_ref,
  verified_context) -> ReviewSuggestion | NoReview

ScenarioRequest = { merchant_scope, baseline_ref, merchant_context_ref, capability_ref,
  metric_selection[], horizon, parameter_bounds, strategy_parameters,
  goal_refs, constraint_refs, profile_refs, reference_option_ref? }
metric_selection[] = [{ metric_id, basis, cohort, window }]

ComparisonRequest = { merchant_scope, aligned_result_refs[], option_refs[],
  reference_option_ref, criteria_ref, merchant_context_ref, policy_ref,
  descriptor_refs[], profile_refs[] }
ComparisonCriteriaSpec = { spec_ref (artifact/sub-ref, version, digest), request_ref,
  criteria[]: { metric_id, basis, cohort, window, horizon, direction, required },
  source_pins: { merchant_context_ref, goal_refs, constraint_refs, policy_ref, descriptor_refs[] } }

AgentProposal = { opportunity_refs, candidates[], reference_option_ref,
  evidence_refs, unresolved_inputs[], clarification_intent?, stop_reason }

RecommendationCandidate = { scope, version, baseline_ref, context_ref,
  policy_ref, dependency_refs, options[], suggested_option_ref?, evidence_refs,
  comparison_refs, vpbank_comparison_ref?, vpbank_comparison_status, vpbank_incomplete_reason?, gaps[], mode, stop_reason }
RecommendationOption = { intent, candidate_ref, scenario_ref?, feasibility,
  trade_off_refs, reason_refs, conditions[] }
ImprovementPlanCandidate = { scope, plan_ref, version, recommendation_ref,
  baseline_ref, scenario_ref, assumptions_ref, confirmed_context_ref,
  target_specs[], rollout_requirements, external_steps[], controlled_action_flags }
```

**[DESIGN]** (chốt theo integration review N04 / G09) C07 author `ScenarioRequest`; `baseline_ref` pin exact C02 release/slice và `as_of`; `merchant_context_ref` pin exact Z8, `goal_refs`/`constraint_refs` trỏ cùng revision. `metric_selection[]` chọn IDs/basis/cohort/window của observed slice C02 §5 qua `baseline_ref`; không thay basis hay ghép cửa sổ không tương thích. `horizon` là kỳ forecast riêng, không thay observed window. `reference_option_ref` bắt buộc nếu request cần so; thiếu thì báo lý do/incomplete, không suy `not_applicable`. C10 kiểm pins; C08 sở hữu assumptions/defaults.

Thiếu `scenario_ref` chỉ cho fallback/option định tính “chưa kiểm được”, không chọn như plan sẵn sàng. `target_specs` mang metric, basis/unit/cohort/window, target hoặc pending và ref xác nhận. `mode` tách live AI và fallback; không thay `feasibility`. C07 chỉ phát hành khuyến nghị và kế hoạch ở Z7a theo C09. C10 ghi quyết định của chủ ở Z7c.

**[DESIGN]** (chốt theo integration review V3-03 / G09) C07 author `ComparisonRequest` riêng cho `compare`: exact committed `ScenarioResult` refs gắn với exact option refs, `reference_option_ref` thuộc tập option, exact profiles. `criteria_ref` là exact sub-ref/version/digest của `ComparisonCriteriaSpec` bất biến do C07 author dưới chính `ComparisonRequest` (Z7a, C09 §5; chốt theo integration review V3-03 lần 4), chứa spec C07 chọn theo mục tiêu/ràng buộc của revision Z8 và policy/descriptor đã ghim: tiêu chí bắt buộc, metric/basis/cohort/window, horizon và hướng ưu tiên theo mục tiêu. C10 resolve và map sang `ComparisonContext` C08 §7; thiếu tiêu chí bắt buộc → diagnostic/`incomplete`, không tự chọn mục tiêu/reference khác, không suy `not_applicable` từ ref vắng. C08 tính và phát `VPBankComparison`, không chọn top choice thay C07 hay quyết định thay merchant.

### 7.2 Events / commands

| Event / command theo overview §10 | Producer | C07 produce / consume |
|---|---|---|
| `FindingsPublished` | C02 intent; C09/C10 sau commit | Consume qua C10: recheck baseline nếu release liên quan; không lấy số từ payload. |
| `FindingChanged` | C02 intent; C09/C10 sau commit | Consume qua C10: recheck `finding_key/version` liên quan, không ghi finding/case. |
| `OutcomeVerified` | C02 intent; C09/C10 sau commit | Consume `OutcomeEvaluation` cho cơ hội phòng ngừa; không coi là cải thiện do strategy. |
| `VerificationRequired` | C02 intent; C09/C10 sau commit | Không trigger C07; chỉ consume uncertainty/`VerificationTask` được cấp, không route C03/C04. |
| `GoalsOrConstraintsChanged` | Merchant qua C13/C10 | Consume context đã xác nhận; so/mô phỏng lại phần bị ảnh hưởng, giữ historical baseline. |
| `StrategySelected` | C10 theo quyết định merchant qua C13 | Consume committed `StrategySelection` Z7c; không phải approval/rollout. |
| `NewMonitoringData` | C01 qua C10 | C10 giữ pending tới khi đủ rollout, baseline/selection và committed post-release; C08 quyết comparability. |

`ScenarioRequest` là output §5, không phải public event mới. C07 produce recommendation/plan candidate và tool request; không phát `ApprovalRecorded` hoặc `OutcomeVerified`. Policy/profile change qua dependency checks [OPEN] routing L3, không thêm event L1.

### 7.3 Decision authority

| Decision | Code | AI | Human |
|---|---|---|---|
| Baseline, nghĩa vụ, tình trạng tiền | C02 xác lập; C09 cấp refs đã commit | Consume evidence | Bổ sung thông tin có provenance |
| Cơ hội, khả thi, trade-offs | C08 tính/kiểm constraints; C07 kiểm refs; C11 gate | Sinh/sửa option và đề xuất có căn cứ | Chốt mục tiêu/bounds; cân nhắc đánh đổi |
| Lựa chọn, target và rollout | C10 ghi quyết định sau kiểm; C08 đo từ evidence | Chuẩn bị plan, đề nghị review | Merchant Owner chọn hoặc không; người có quyền triển khai ngoài Finora |
| Hành động kiểm soát | C11 kiểm policy, named approvers, version, audit và consent | Không duyệt, ký, gửi hoặc thực thi | Người có tên và quyền duyệt |

**[DESIGN]** (chốt theo integration review M09 / B01 / OI-07) MVP chỉ chọn kế hoạch để theo dõi; khóa handoff action strategy chịu kiểm soát. `ImprovementPlan.external_steps[]` không phải action đã duyệt. Chỉ mở route tương lai khi C07 author `ControlledStrategyAction` versioned và có owner/commit gate được duyệt; dùng exact action qua C11 §4 S03, không gắn vào Recovery case.

## 8. Integrity, Safety & Failure Handling

| Failure mode / risk | Hành vi và graceful degradation |
|---|---|
| Sai scope/purpose, PII hoặc prompt injection từ chứng từ/profile | Fail closed; C11 kiểm query, tool, prompt, log, export/video. Che PII và coi nội dung nguồn là data. Consent theo mục đích trước khi dùng verified revenue cho mục đích khác; financing ngoài MVP. |
| Baseline chưa commit, integrity fail hoặc cohort thiếu | Không xếp hạng trên baseline không hợp lệ. Bản cũ còn quyền chỉ hiện kèm thời điểm và stale/read-only. Metric chưa đủ → unknown, không 0. |
| Model timeout, schema fail, hết budget | Fallback tất định có nhãn: giữ có điều kiện kèm evidence/gaps, hoặc option đã kiểm nếu còn hợp ngữ cảnh. Không giả AI live, không mất release C02 hay hạ guardrail. |
| C08 timeout, request invalid hoặc result sai refs | Không công bố số chưa verify. Chỉ hiện phần đã kiểm có nhãn giới hạn hoặc giữ/chờ có điều kiện; không xếp giữ nguyên lên đầu khi chưa có căn cứ. |
| Hard constraint fail, unknown eligibility hoặc policy conflict | Loại option sai, tách conditional và yêu cầu xác minh. Nếu giữ cũng vi phạm, báo chưa có phương án khả thi. |
| Báo giá/SLA hết hạn hoặc thiếu điều khoản VPBank | Không lấy giá sandbox hoặc gán 0; trả fit định tính, điều kiện có căn cứ từ C08 hoặc yêu cầu nguồn ghi ngày. |
| Race, stale approval, thiếu người duyệt hoặc chưa rõ routing | Chặn quyết định hiện hành/handoff theo quyền, revision và binding; pending hoặc đánh giá/duyệt lại. |
| Event trùng, lệch thứ tự hoặc publish lỗi một phần | Dedupe/recheck qua C10/C09; không thêm selection/plan do retry; không hiện bản chưa commit như active. |
| Không rollout/post data hoặc coverage/maturity không tương đương | Chưa đo được/không so được theo C08; không báo ROI thực, recovered amount hay quan hệ nhân quả. |

## 9. Design rationale & alternatives

| Quyết định | Phương án khác | Lý do chọn và giới hạn |
|---|---|---|
| AI khám phá + simulator/verifier tất định | AI tự tính hoặc khuyến nghị cố định | Giữ authority/audit; AI chỉ có giá trị nếu tốt hơn baseline về thích ứng hoặc hữu ích sau gate. |
| So nhiều mục tiêu, có `hold` | Điểm ROI duy nhất, luôn buộc đổi kênh | Nêu trade-off, không quy tiền về sớm thành tiết kiệm/thu nhập; có thể không có top choice rõ. |
| Profile có nguồn và thời hạn; so sánh theo điều kiện | Cố định phí provider/VPBank | Hạn chế claim sai, giảm mức lượng hóa khi thiếu căn cứ. |
| Tách selection, approval, rollout | Chọn là duyệt và tự onboard | Giữ quyền người dùng, replay đúng version, không cần Bank Console hay agent-to-agent chat. |
| Giới hạn catalog; trước/sau có eligibility gates | Tìm phương án tốt nhất trên toàn bộ tổ hợp, causal inference hoặc scheduler | Phù hợp MVP, không cam kết causal lift; thêm capability qua C12/C08 với model, provenance và regression. |

## 10. Validation & acceptance strategy

Đây là **tiêu chí đề xuất**, chưa có số liệu chạy. Kiểm contract tất định trước agent eval; dùng fixtures độc lập để tránh điều chỉnh theo ID/label BTC.

| Lớp | Thiết kế ca kiểm | Tiêu chí nghiệm thu đề xuất |
|---|---|---|
| Independent domain | Merchant khỏe nhưng phí cao; giữ COD tối thiểu; kênh mới; thiếu denominator, quote hết hạn; vấn đề tái diễn hoặc partial outcome | Khớp expected feasibility, evidence/unknown và disposition; có ca giữ, chưa đủ dữ liệu và dịch chuyển hợp lệ. Không tính lại fee/loss. |
| Invariant / metamorphic | Đổi ID/wording không nghiệp vụ, đảo row order; replay; đổi preference rồi đổi hard constraint; release unrelated | 0 thay đổi quyết định tất định do ID/wording/order, 0 duplicate publish/selection; revalidate đúng dependency và giữ historical baseline. |
| Contract và provenance | Fixture C02/C08, conditional/unknown, stale refs, model sinh số trái kết quả | 100% giá trị hiển thị có producer/source ref và nhãn quan sát/mô phỏng/target phù hợp; 0 hard-constraint fail ghi feasible; 0 projection ghi thực thu. |
| Governance | 1.000.000 và > 1.000.000 VND, action sổ dưới ngưỡng; trùng approver; stale selection; PII/cross-tenant | 0 handoff sai quyền/version/approval; đúng hai người khác nhau khi bắt buộc; 0 leak, 0 false approval, 0 auto-execution. |
| Monitoring | Chọn nhưng chưa rollout, post thiếu mẫu, mix đổi, rollout dần, plan đổi giữa kỳ và correction/replay | Chỉ dùng pre/post đủ điều kiện theo C08; 0 causal claim; 0 thông báo cải thiện khi chưa có quan sát hợp lệ. |
| Failure / degradation | Model/C08 unavailable, budget thiếu, retry/out-of-order, profile xung đột | 100% fallback có nhãn; 0 bypass gate/vượt budget; không mất release đã commit. |

### 10.1 BTC acceptance và traceability

| Nguồn | Cách dùng cho C07 | Kỳ vọng |
|---|---|---|
| Case §6.2; overview §17 | E2E 2.400 đơn/40 merchant cấp hệ thống; C07 kiểm merchant views, không đối soát lại từng đơn. | 40/40 merchant có giữ/đổi/thêm/bỏ với lý do hoặc giữ/chờ có điều kiện kèm gap; không tính placeholder trống là đạt. |
| Case §6.3, §8.1; VPBank snapshot [DATA] | Kiểm cả giữ setup non-VPBank và kênh không thay trực tiếp. | 100% view áp dụng có alternative gần nhất nếu fit, so với top choice và điều kiện tốt hơn; nếu không thay được, nêu rõ điều kiện/lý do. 0 phí/SLA sandbox gán cho VPBank. |
| Case §7; worked examples [DATA] | `MCH-018`: trace COD/payout và fee findings; `MCH-011`: trace web/marketplace và tiền khách. Dùng evidence C02, không dùng ID làm luật. | Hai merchant views có baseline, khuyến nghị, trade-off, feedback và VPBankComparison khi áp dụng. Bốn tình huống theo đơn thuộc E2E; không tạo strategy bắt buộc cho từng case. |
| Practice set và reconciliation rules [DATA] | Dùng fixture payout để kiểm C07 giữ cutoff/grace, in-transit và nguồn contract đã được C02 đánh giá. | Không xem tiền còn trong hạn là thất thoát; không dùng practice answer làm luật strategy. |
| Case §6.4; Part C; overview §18 | Kiểm audit, privacy, thiếu người duyệt và trace proposal → evidence/assumption → scenario → plan → selection → post result. | Demo/README tách dữ liệu BTC, mô phỏng và fixture hậu snapshot có nhãn; không claim hiệu quả ngoài đời. |

### 10.2 AI comparative evaluation

**Baseline cố định:** rule → recommendation templates, không lập kế hoạch đa vòng; fallback `hold` nếu thiếu căn cứ. Hai nhánh dùng cùng scope, releases, capability set, verifier C08/C11, điều kiện VPBank, chuỗi feedback và budget; baseline chỉ áp bảng quy tắc định trước. Freeze baseline trước eval.

- Bộ test ghép cặp gồm đủ/thiếu dữ liệu, kênh giữ nguyên, COD có bound, mục tiêu xung đột, feedback đổi hard constraint, VPBank thiếu quote. Fixture giữ lại không dùng tuning; BTC chỉ là acceptance công khai.
- Hai reviewer nghiệp vụ chấm ẩn danh: option phù hợp (kể cả no-change), trade-off có căn cứ, evidence/assumption completeness, câu hỏi hữu ích và thích ứng đúng khi goals/bounds đổi. Báo mẫu số, phân phối và bất đồng; hard fail không được bù bởi UX tốt.
- Báo paired pass rate, feasibility trên số candidate đã thử, coverage khuyến nghị có nguồn, số câu hỏi, effort/time, p50/p95 latency, tokens/chi phí, timeout/fallback và tỷ lệ replan đúng. Tách live AI khỏi fallback.
- **Release gate đề xuất:** đạt invariants 0 lỗi an toàn; agent phải cải thiện tỷ lệ thích ứng hợp lệ hoặc usefulness chấm ẩn danh so với baseline, không giảm grounding và không vượt budget. **[OPEN]** Chốt mức cải thiện, cỡ mẫu, rubric và cap chi phí trước run chính thức. Không suy ROI/adoption từ eval sandbox.

### 10.3 Ca nghiệm thu PRE-01–03 [vNext · chưa chạy]

| Đầu vào | Kết quả phải kiểm |
|---|---|
| Một lỗi được phát lại, hai đơn cùng một sự cố lô, hai cửa hàng trùng mã | Không sinh tái diễn giả. Mỗi bản phát hành sửa hoặc rút bằng chứng làm đánh giá phụ thuộc cần kiểm lại. |
| Cửa hàng An trong ví dụ G7 của đặc tả sáu giá trị. File làm mất số 0 đầu mã kiện ở nhiều phiên | Đề xuất thử xuất mã dạng văn bản, đối chiếu chiều dài và mã trước và sau xuất. Giữ bước đối chứng với kiện đúng. Nếu không mất số 0 và K9 hợp lệ thì loại đề xuất. Không áp sang cửa hàng Bình. |
| Hai lần lệch phí giao độc lập trong cửa sổ hợp lệ, chưa có nhật ký gửi | Hiện chứng từ từng lần, hỏi đúng bước thiếu. Cho thử kiểm bảng kê, không kết tội cổng. Bổ sung nhật ký gửi thiếu tiền làm đổi vị trí kiểm soát. |
| Một ca tiền khách nghiêm trọng và một đơn trong hạn | Ưu tiên hồ sơ tiền khách dù chưa lặp. Chỉ xem biện pháp cho tương lai nếu có điểm can thiệp. Không gộp đơn trong hạn. |
| Chủ chỉ yêu cầu tăng doanh số, hoặc thay mục tiêu khi chưa có bằng chứng mới | Không phát sinh kế hoạch phòng ngừa. Khuyến nghị kênh và so sánh bắt buộc vẫn có căn cứ độc lập. |
| Chủ hoãn, dữ liệu đến lại hoặc người mới tiếp quản | Không nhắc lại cùng đề xuất vô cớ. Truy được lý do, người quyết định và mốc xem lại. Chưa có rollout thì chưa báo cải thiện. |

**Ca kiểm chính sách [vNext].** Điều khoản cho phép K9 nhưng thiếu liên kết với kiện G7. Không kết luận hãng gán nhầm. Chỉ đề xuất kiểm cặp mã nguồn và mã xuất. Khi chứng từ xác nhận K9 đúng và mã không mất ký tự, bỏ biện pháp sửa mẫu.

## 11. L3 Design Roadmap & Implementation Handoff

| Thứ tự | Đặc tả L3 cần viết | Phụ thuộc / bằng chứng bàn giao |
|---|---|---|
| 1 | Typed context, baseline/metric semantics, availability, candidate IDs và dependencies | C02/C06/C09/C10; fixtures stale, scope, cohort và history replay. |
| 2 | Capability/strategy schema, profiles, fit/eligibility, C08 simulate/compare | C08/C12/C11; hold/shift/unknown/constraints và VPBank alternative. |
| 3 | Agent loop, structured outputs, scoped tools, verifier, budget và fixed baseline | Bước 1–2; C10/C11; ca kiểm stops, semantic claims, fallback và audit. |
| 4 | Recommendation/plan state, feedback, selection, action gate và UX projection | C09/C10/C11/C13; hai merchant views, accessibility, đúng version và handoff ngoài Finora. |
| 5 | Rollout evidence, comparable windows, target checks và paired eval harness | C01/C02/C08/C10/C13; fixtures độc lập/hậu snapshot, trace BTC §6–§7. |

Scope/safety/provenance được đưa vào contracts ngay từ đầu. BA/Tech freeze sau khi có fixtures và kiểm tái lập; L2 không chốt stack.

## 12. Open decisions & cross-component sync

**20/12/2026 · [Improve and Prevent v14](../../src/backend/agents/prompts/prevention.v14.md).** C07 viết cho hai vai từ cùng một nguyên nhân đã xác minh. `owner` nêu quyết định vận hành, người phụ trách và thời điểm cần báo chủ. `accountant` nêu chứng từ, khóa đối chiếu, thời điểm kiểm và cách tách ngoại lệ. C11 kiểm tra bản đề xuất trước khi hiển thị. C13 chỉ đưa hướng dẫn chi tiết và đường mở đơn lên màn kế toán. Lời nhắn gửi chủ thuộc C10, tách khỏi nội dung AI và số liệu C02.

**20/12/2026 · [Improve and Prevent v13](../../src/backend/agents/prompts/prevention.v13.md).** Agent xác định mục tiêu từ hậu quả của sự cố. Kế hoạch hỏi Policy Agent được lập trước khi viết giải pháp. Gửi một lô câu hỏi chính và tối đa một lô bổ sung nếu thiếu căn cứ. `structural_fit` kiểm tra thay đổi đối với các đơn tương lai. `policy_fit` kiểm tra việc dùng các câu trả lời của Policy Agent. Hai tiêu đề lần lượt nêu sự cố và hành động xử lý nguyên nhân. Số liệu thuộc dòng bằng chứng riêng. Lợi ích phải giảm đúng ảnh hưởng quan sát được. Với chênh lệch sổ đã xác minh, agent có thể lượng hóa sai lệch tránh được nếu áp dụng đúng quy tắc trên nhóm đơn cũ. Phương án tài chính có đủ căn cứ dùng lợi ích ròng dự kiến sau chi phí. Mỗi phiên lưu dấu kiểm tra nội dung hai prompt và cấu trúc công cụ, tránh dùng lại bản cũ khi các trường này thay đổi.

**20/12/2026 · Improve and Prevent.** [Prompt v12](../../src/backend/agents/prompts/prevention.v12.md) nhận doanh thu, nguyên nhân lặp theo đối tác và phương thức, trạng thái dòng tiền, mức bao phủ điều tra C03, điều kiện C12 và các phép so phí trên cùng tập đơn. Agent chọn thay đổi có tác dụng với giao dịch tương lai. Việc theo dõi từng vận đơn hoặc đòi khoản đã thiếu thuộc Recovery. Có thể đề xuất thử nghiệm giới hạn trước khi đổi đối tác. Mỗi nhóm có một lần gọi `submit_improvement` và một kết quả kiểm duyệt riêng. C11 cho phép sửa tối đa ba lần với cùng bằng chứng. Khi không có bản đạt, C13 chỉ hiện các số liệu quan sát được. Xem [luồng và kiểm chứng](../quality/improve-and-prevent.md).

**20/12/2026 · Phí VPBank.** C07 giữ nguyên bằng chứng phí thực trả, điều kiện đủ và các giá trị báo giá chưa biết. Lớp trình bày bổ sung `fee_reference` theo sản phẩm để C13 minh họa riêng, kể cả khi hình thức thu mới không thay được hình thức đang dùng. Không dùng mức công bố để duyệt thay đổi hoặc cộng vào tiền thu hồi. [Ví dụ và giới hạn](../quality/vpbank-fee-comparison.md).

**20/12/2026 · B02.** C07 tạo việc rà soát theo kênh và từng khoản ưu tiên từ số liệu đã công bố, độc lập với lời giải thích do AI sinh. C10 ghi người nhận và hạn ở Z7c. Trong MVP, phần đo lường nằm trong cùng gói triển khai với C07. Khi nhập nguồn đã xác nhận cho thử nghiệm đang chạy, phần này lưu `MonitoringComparison` Z7b theo công thức C02. Xem [phạm vi và kiểm thử](../quality/owner-review.md).

**Thay đổi 20/12/2026.** Gộp phép so sánh C08 vào C07. Mọi tham chiếu C08 trong đặc tả gốc chỉ nhóm hàm nội bộ. C07 sở hữu Z7a và Z7b. So đúng phương thức và phạm vi, giữ giả định tách khỏi kết quả đo. C10 giữ lựa chọn của chủ.

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** Phân biệt lựa chọn chiến lược với ngày chủ xác nhận đã áp dụng. C08 so nhóm đơn tương đương. Số giờ do người dùng khai được hiển thị riêng.

| ID | Quyết định còn mở | Owner phối hợp / tiêu chí chốt |
|---|---|---|
| O1 | **[DESIGN]** (chốt theo integration review G09) Dùng metric IDs/basis/coverage C02 §5, comparability/ngưỡng đo theo C08 §5/§12. [OPEN] Semantics cơ hội tái diễn. | C02/C06/C09/C08: replay changed finding, case kéo dài và genuine repeat. |
| O2 | **[DESIGN]** (chốt theo integration review M11 / OI-09 / V3-03) `ScenarioRequest`/`ComparisonRequest` ở §7; status/ref C08, profile có provenance theo C12 §4 S05. Không ghi giả định của C08. | C08/C12/C10: không nhận phí/SLA từ model; pin reference, criteria và profile. |
| O3 | **[DESIGN]** (chốt theo integration review OI-05) Currency theo C09 §5; C07 xác định baseline/context/plan dependency trọng yếu, không dùng event order. | C09/C10/C11: Z7a/Z7b/Z7c, out-of-order, ref currency và visibility. |
| O4 | **[DESIGN]** (chốt theo integration review M10 / OI-10) Confirmed context Z8, plan Z7a, selection/rollout Z7c, comparison Z7b. | C10/C11/C13: tách context, selection, approval, rollout; rõ nguồn attestation. |
| O5 | **[DESIGN]** (chốt theo integration review B01 / M09 / OI-07) Không handoff strategy MVP; tương lai dùng exact controlled action và gate C11. | C05/C06/C10/C11/C12: không mở Recovery case vô căn cứ; không handoff nếu gate chưa rõ. |
| O6 | **[DESIGN]** (chốt theo integration review G09 / G11) Monitor theo refs/window/cohort C08, readiness và operating profile theo C10 §5. [OPEN] Paired eval targets. | C01/C02/C08/C10/C11/C13. |

| Component | Contract cần đồng bộ / giả định tích hợp |
|---|---|
| C01 | `NewMonitoringData` có scope và source identity/version; chỉ báo có dữ liệu, không xác nhận rollout hay cải thiện; C10 đợi release C02. |
| C02 | Consume `FinancialStateRelease` đã commit, `MerchantChannelMetrics`, `Finding` theo `finding_key/version`, `Obligation` để bảo vệ tiền khách, `VerificationTask` cho uncertainty, `OutcomeEvaluation` cho nghĩa vụ. [OPEN] Metric slices và mức sẵn có MVP. |
| C05 / C06 | **[DESIGN]** (chốt theo integration review G08) Recovery chọn hành động cho finding hiện tại; C07 consume C06 `CaseOutcome`/history và exact `OutcomeEvaluation` qua C10 §7. Plan C07 không thay `ResolutionPlan`. |
| C08 | **[DESIGN]** (chốt theo integration review N04 / G09) C08 nhận exact `ScenarioRequest` §7, sở hữu số, assumptions, validity và monitoring theo C08 §5/§7. [OPEN] Wire condition refs L3. |
| C09 | **[DESIGN]** (chốt theo integration review G05 / G09) Z7a C07, Z7b C08, Z7c C10; giữ exact baseline/monitoring refs theo C08 và ref currency theo C09 §5. |
| C10 | **[DESIGN]** (chốt theo integration review G05 / G09) Pin inputs, route/budget/invalidation và kiểm readiness theo C10 §5; không quyết strategy. |
| C11 | Gate tool và proposal/selection; named approval độc lập trên exact action/version, audit/consent. MVP chặn controlled strategy handoff; tương lai theo §7/C11. |
| C12 | **[DESIGN]** (chốt theo integration review G09) Dùng `PolicySnapshot`, `AllowedCapabilities` và `ServiceProfileRef` theo validity/eligibility C12 §4 S05; fit result từ C08. |
| C13 | Merchant Commands cho confirmation, feedback và selection qua workflow; UI tách baseline, simulation, target, VPBank conditions và stale/fallback. `RecordRollout` và `RolloutRecord` theo C10 §5. |

Không thấy mâu thuẫn ownership trong các bản L2 đã đối chiếu. C08 dự kiến đo trong Z7b, C09 có Z7c cho selection và refs: cần đồng bộ schema/link, không cho C07 ghi hộ. C11 để mở action routing sau lựa chọn; luồng Review của C13 không hàm ý mọi plan đi qua C06. Theo C13, alternative áp dụng nhưng chưa có kết quả phải hiện “so sánh chưa hoàn tất”. Khi tích hợp bản L2 khác, dùng overview và hợp đồng C02 để phân xử; ghi [OPEN] nếu chưa đồng thuận.

### Thay đổi theo integration review

- B01 — Dẫn gate duy nhất C11.
- M09 — Chỉ chọn để theo dõi; khóa controlled handoff MVP.
- M10 — Dùng rollout và monitoring refs đúng zone.
- M11 — Pin exact comparison cùng horizon/basis; giữ incomplete có lý do.
- OI-05 — C07 quyết material deps, C09 giữ refs/markers.
- OI-07 — Không biến selection thành approval.
- OI-09 — Chuẩn hóa request/metric/profile và fallback.
- OI-10 — Tách context, plan, selection/rollout và monitored results.
- OI-12 — Dùng budget ledger C10.

Lần 2:

- M04 — Dùng outcome có provenance cho phòng ngừa, không suy số thu thực tế.
- M09 — Giữ strategy selection ngoài handoff và Recovery.
- M10 — Dùng rollout/baseline/post-release bindings của C10/C08.
- M11 — Pin exact comparison hoặc hiện incomplete có reason.
- N04 — Chốt shape `ScenarioRequest` §7 và mapping metric/baseline/reference.
- G05 — Dùng dependency classes C09.
- G08 — Dẫn financial outcome về C02/C06.
- G09 — Đồng nhất request, profile, comparison và measurement.
- G11 — Dẫn caps/readiness về C10.

Lần 3:

- M11 — Pin exact `VPBankComparison` và status, không suy trạng thái từ ref vắng.
- V3-03 — Author `ComparisonRequest` và tiêu chí pin theo revision Z8/policy/descriptor.
- G09 — Tách request simulate/compare, cùng profile có provenance và guard metric.

**Lần 4 (freeze 12/12/2026):** 
- V3-03 — thêm `ComparisonCriteriaSpec` bất biến do C07 author; `criteria_ref` là exact sub-ref/version/digest.

### Sửa đổi 13/12/2026 — vai trò người dùng và C14

- Vai trò: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định (overview v1.2 §2). Không đổi hợp đồng khác của file này.
- Thêm giao tiếp với C14 (§2): đọc V10, ghi `knowledge_used[]`, `knowledge_hypotheses[]` trong recommendation.

### Sửa đổi 14/12/2026 — Tư vấn theo bối cảnh toàn cửa hàng

C07 bổ sung `backend.prevention.advice.advise` và prompt `owner_advice.v1.md` khi chủ yêu cầu tư vấn. Agent đọc các phân khúc của cùng cửa hàng, kỳ quan sát, cảnh báo, loại hình nếu có và mục tiêu đã xác nhận. Chủ có thể nhập bối cảnh riêng. Đó là thông tin chưa kiểm chứng, không dùng để xác nhận số liệu.

Agent tự chọn vấn đề, thứ tự, số lượng và cách lập luận. Có thể đề xuất về vận hành, giữ khách, bán hàng, tồn kho hoặc dòng tiền. Giao diện sử dụng tiêu đề và phần nội dung tự do, tóm tắt tùy chọn. Các đoạn văn, danh sách, bảng và mục do agent tự đặt đều được giữ nếu qua kiểm tra. Nội dung riêng tư, con số thiếu căn cứ hoặc cam kết không hợp lệ có thể bị lược bỏ. Đây là kiểm tra theo quy tắc, chủ vẫn cần đánh giá tính khả thi.

Tư vấn mở không ghi lựa chọn chiến lược, thực thi hành động hay thay đổi C08. Lệnh chọn chiến lược thu tiền vẫn dùng các phương án hợp lệ của từng kênh. Khi AI tắt hoặc chưa có kết quả dùng được, giao diện thông báo và giữ các phương án có căn cứ hiện có. Yêu cầu có bối cảnh riêng không ghi bộ nhớ đệm AI.

### Sửa đổi 15/12/2026 — Kế hoạch theo vai trò

`prevention.v6` trả thêm `plan_vi` cho quyết định được chọn, gồm `title`, `owner`, `accountant` và `measure`. Mỗi trường được duyệt độc lập, có nguồn trong `trace.narrative`. C13 không ghép kế hoạch vào lựa chọn khác. `owner_advice.v2` trả danh sách `plans`. Mỗi phương án có thể kèm `actions` gồm `owner`, `accountant`, `measure` và `stop`. Phản hồi cũ vẫn đọc được. [Đánh giá đầu ra](../design/agent-output-review.md) ghi lại các lần thử và giới hạn.

### Sửa đổi 15/12/2026 — Prevention & Improvement [vNext]

- Đổi tên C07 thành **Prevention & Improvement Agent**. §0.1 nối với hợp đồng agent dùng chung. Dùng `PreventionContext`, `readPreventionView` và `PreventionDiagnostic`, đồng bộ với V4 của C09 và S04 của C13. Giữ định danh C07 và Z7a.
- §0.1–0.4 và §10.3 thu hẹp đầu vào kế hoạch vào chênh lệch đã phát hiện. Tách xử lý hiện tại C05–C06, quyết định của chủ C10/C13, so sánh và đo C08, ngữ cảnh theo cửa hàng C14.
- Giữ hợp đồng logic §7 và truy vết bắt buộc §10.1. Khi triển khai cần kiểm lại nguồn C02, chính sách C12, quyền C11, phiên bản C09 và các nơi đọc nêu trên. Việc đổi tên chưa xác nhận luồng PRE-01–03 đã chạy trên MVP.

### Sửa đổi 15/12/2026 · Policy Agent [vNext]

Bổ sung tra cứu C12 qua C10/C11 trước PRE-02 và kiểm lại điều kiện khi thay chính sách. Giữ trách nhiệm xác nhận con số ở C02/C08. Theo [tổng quan v1.4](../finora-system-overview.md), đây là yêu cầu cho bản đích, chưa nghiệm thu trên MVP hiện tại.

### Sửa đổi 17/12/2026 · Khuyến nghị theo nhóm thanh toán trên localhost

- C07 giữ `decision` và `valid_actions` để C10 nhận lựa chọn hiện hành. Trên màn chủ, `channel_decision` là giữ, đổi nhà cung cấp, thêm hoặc bỏ kênh. `process_change` có nghĩa là giữ kênh và thử sửa quy trình. Nếu chủ chọn giữ nguyên, `process_trial.recommended=false` chỉ biểu thị một phương án có thể xem thêm. Ràng buộc của chủ loại phương án trước khi gửi AI.
- `prevention/signals.py` chỉ ghép các phát hiện C02 đã có chứng từ và cùng loại, cùng kênh, phương thức và đối tác. Một lần thử cần ít nhất hai đơn ở ít nhất hai lô, dòng ngân hàng hoặc vận đơn xác định được và có đơn còn lại để đối chiếu. Mẫu số gồm toàn bộ đơn cùng nhóm trong kỳ. Các đơn còn lại vẫn có thể mắc lỗi khác. Nhiều đơn trong một lô chỉ tính một lô. Số tiền là tổng độ lớn các dòng chênh cùng loại, tách lệch sổ, tiền thiếu và tiền đã ghi có chờ ghép. Mã đơn dùng để truy vết trong Z7a, được loại khỏi tín hiệu gửi mô hình và màn tổng hợp.
- `vpbank_alternative` chỉ khớp đúng nhóm đang phân tích. `vpbank_comparisons` giữ các dịch vụ khác thành từng dòng có mẫu số, bằng chứng và điều kiện ưu tiên riêng. Tiền mặt không có đối tượng so trực tiếp. Không dùng phí hoặc lịch của hợp đồng giả lập làm giá hay cam kết VPBank.
- Sau khi kiểm từng đoạn, C07 chuyển khuyến nghị kênh và tư vấn mở qua C11. Khi bị chặn, khuyến nghị được dựng lại từ đầu theo quy tắc, tư vấn mở trả danh sách rỗng. `trace.decision_review` lưu biên nhận kiểm tra. Phiên bản kiểm tra thuộc khóa bộ nhớ đệm.
- Lưu lựa chọn chưa xác nhận đã áp dụng. Kế hoạch nêu việc cần thử, cách theo dõi và điều kiện dừng. MVP chưa thu phút làm thêm hoặc đo hiệu quả sau áp dụng. Kịch bản phí và thời gian không đại diện cho khoản thu hồi nhờ sửa quy trình.

### Sửa đổi 20/12/2026 · Xem trước và tính đồng thời theo kênh

C07 dựng bản sơ bộ theo luật từ số liệu C02 để chủ cửa hàng xem ngay. Khi bật AI, các kênh được phân tích đồng thời và kiểm riêng trước khi công bố cả lượt. Khi thử lại sau lỗi tạm thời, kênh đã đạt được giữ nguyên nếu đầu vào chưa đổi. [Phép đo hai cửa hàng](../quality/prevention-latency.md) tách việc mở bản sơ bộ khỏi thời gian chờ kết quả đầy đủ.

Với câu hỏi riêng có nội dung, C07 có thể dùng lại câu trả lời đã qua kiểm tra trong tối đa 90 giây trên cùng tiến trình khi cửa hàng, phiên dữ liệu, chủ đề và cấu hình kiểm vẫn khớp. Không lưu câu trả lời bị chặn vào bộ nhớ đệm này.

## 13. Sources & review limitations

- **Kiến trúc:** `CLAUDE.md`; `finora-system-overview.md` §5, §8–§18; C02 §4 S06–S07, §5–§7; draft C01/C05/C06/C08/C09/C11/C12/C13 để đối chiếu boundary. `docs/design/design-system.md` §4–§7 cho projection/giọng văn, không phải đặc tả UI mới.
- **[BTC]** `H4B S1_Round 2_Topic 2_Case.md` §5, §6.2–§6.4, §7, §8.1, Part C và Appendix A. Clarifications log không có trong nguồn soạn; đối chiếu trước freeze.
- **[DATA]** Trong `H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/`: `README.md`, `FOR_TEAMS.md`, `docs/data-dictionary.md`, `docs/reconciliation-rules.md`, `reference/merchant_provider_contracts.csv`, `reference/sla_policies.csv`, `reference/root_causes.csv`, `reference/chart_of_accounts.csv`, `samples/worked_examples.md`, `practice_set/README.md`. Dùng cho scope, trace và acceptance; không sửa dataset.
- **[DATA]** `docs/vpbank-merchant-services-snapshot.md` trong gói BTC: tham chiếu khả năng theo lần đọc ngày 07/12/2026, không xác nhận phí, SLA, đăng ký hay API đối soát. L2 không dùng báo giá thị trường.
- Không xác nhận implementation, benchmark, pilot hay VPBank tốt hơn ngoài đời. Mọi số kết quả cần report có thể tái lập ở giai đoạn sau.
