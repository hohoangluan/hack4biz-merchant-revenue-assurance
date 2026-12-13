# Finora — System Overview Architecture

**AI Merchant Revenue Assurance & Optimization**  
Hack4Biz S1 · Round 2 · Topic 2  
**Phiên bản:** 1.2 · 13/12/2026 · L0–L1 (Product & System Architecture) — 1.2: kế toán là người dùng chính, chủ doanh nghiệp là người mua; hai UI; thêm C14 Business Knowledge (§2, §4, §5, §9, §10, §13, §15). 1.1: đồng bộ §10 theo integration review L2  
**Trạng thái:** Đặc tả thiết kế đề xuất, chưa phải báo cáo triển khai.

> Understand → Resolve → Optimize. Hiểu đúng tình trạng tài chính, hỗ trợ giải quyết vấn đề hiện tại và chủ động cải thiện hiệu quả thu tiền trong tương lai.

## 0. Mục đích và phạm vi tài liệu

Tài liệu chốt kiến trúc tổng quan, các component, trách nhiệm, input/output, quyền quyết định, luồng tương tác và ranh giới MVP. Đây là tài liệu định hướng cho Component Design và Algorithm Design, không phải đặc tả thuật toán hay implementation blueprint.

Tài liệu kế thừa nguyên tắc problem-driven, financial truth, evidence-grounded AI và governance của `finora-architecture-v5.md`, đồng thời điều chỉnh ba quyết định ở cấp sản phẩm: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định, hai UI người dùng (sửa đổi v1.2; thay quyết định cũ "Merchant Owner là người dùng trung tâm duy nhất"); AI Verification là năng lực riêng trong lớp Understand; Bank Console không thuộc MVP. Khi có khác biệt về các quyết định tổng quan này, dùng tài liệu này làm định hướng cho lần cập nhật V5 tiếp theo. Không mặc nhiên coi các thuật toán V5 đã được duyệt hoặc sửa đổi bởi tài liệu này.

**Không chốt tại đây:** phương pháp matching, công thức exposure, predicate phát hiện bất thường, ngưỡng confidence, chiến lược xếp hạng, công thức mô phỏng, prompt, API schema, database schema, framework, hạ tầng hoặc cấu trúc thư mục. Các thiết kế chi tiết phải được kiểm chứng riêng. Nghiên cứu thị trường, phân khúc cụ thể và business case do BA hoàn thiện song song.

## 1. Problem definition

Merchant thu tiền qua nhiều hệ thống. Đơn hàng, giao dịch thanh toán, quyết toán của đối tác, tiền thực nhận và sổ sách có thể phản ánh những trạng thái khác nhau của cùng một nghiệp vụ. Chênh lệch không mặc nhiên là thất thoát: có thể là tiền đang về, lỗi phân bổ, phí đúng hợp đồng, nghĩa vụ hoàn khách hoặc sai sót ghi sổ.

Kế toán (người xử lý) và chủ doanh nghiệp (người quyết định) cần ba năng lực liên tiếp nhưng có thể hoạt động độc lập, cộng một trí nhớ nghiệp vụ chung (Business Knowledge, C14):

| Nhu cầu | Câu hỏi của kế toán / chủ doanh nghiệp | Năng lực Finora |
|---|---|---|
| **Understand** | Tiền của tôi đang ở đâu? Có vấn đề gì? Vì sao? | Xác lập tình trạng tài chính, phát hiện và xác minh bất thường. |
| **Resolve** | Tôi nên làm gì bây giờ? Làm với ai, cần giấy tờ gì? | Lập phương án xử lý phù hợp bối cảnh, hỗ trợ chuẩn bị hồ sơ và theo dõi kết quả. |
| **Optimize** | Làm sao giảm chi phí, hạn chế thất thoát và nhận tiền nhanh hơn? | Khám phá cơ hội, xây dựng và mô phỏng chiến lược phù hợp doanh nghiệp. |

Finora là trợ lý bảo vệ doanh thu và tối ưu dòng tiền, không phải hệ thống kế toán, POS hay nền tảng thanh toán. Sản phẩm tự động hóa phần lớn công việc điều tra, đối soát và chuẩn bị phương án; không thay thế trách nhiệm chuyên môn của kế toán, trách nhiệm phê duyệt hay quyền thực thi của con người.

## 2. Product focus và các bên liên quan

| Đối tượng | Vai trò | Phạm vi trải nghiệm MVP |
|---|---|---|
| **Kế toán merchant** | **Người dùng chính, hằng ngày.** Đối soát, điều tra chênh lệch, trả lời xác minh, chuẩn bị hồ sơ, duyệt lần 1, ghi nhận bàn giao/tiến độ, xác nhận tri thức nghiệp vụ. Có thể xử lý sổ ở hệ thống bên ngoài. | **Không gian kế toán**: hàng đợi chênh lệch + case 6 bước (chênh lệch → truy vết → điều tra → tri thức & case tương tự → đề xuất & duyệt → kết quả & cập nhật tri thức); trang tri thức. |
| **Chủ doanh nghiệp (Merchant Owner)** | **Người mua hệ thống và người quyết định.** Xem tiền đang ở đâu, có vấn đề gì, cần làm gì; duyệt lần 2; consent; chọn phương án kênh; cung cấp mục tiêu/ràng buộc; xác nhận tri thức bối cảnh. | **Màn chủ doanh nghiệp**: tiền của bạn, vấn đề cần quan tâm, hồ sơ chờ duyệt; trang phụ kênh thu tiền/VPBank, consent, giá trị Finora. |
| Second Approver | Người kiểm soát độc lập đối với hành động cần hai người duyệt. | Màn duyệt tối giản theo đúng danh tính và phạm vi. |
| Payment provider, marketplace, carrier | Nguồn dữ liệu, đối tác có trách nhiệm nghiệp vụ, bên nhận hồ sơ. | Không có account hoặc UI riêng. |
| VPBank | Đối tác cung cấp dịch vụ thu tiền và bên hưởng lợi từ doanh thu được xác minh. | So sánh dịch vụ, khuyến nghị, điểm ghi nhận consent trong trải nghiệm merchant; không có Bank Console riêng. |

Hệ thống có **hai UI người dùng** dùng chung một nguồn trạng thái (§15). Mặc định kế toán duyệt lần 1, chủ doanh nghiệp duyệt lần 2 cho hành động > 1.000.000 VND hoặc đổi sổ. Đây là cấu hình mặc định khi merchant có kế toán, không phải quy tắc cứng cho mọi hành động. Người duyệt thứ nhất phải phù hợp với trách nhiệm nghiệp vụ; nếu thiếu người duyệt hợp lệ, hành động ở trạng thái chờ, không bỏ qua kiểm soát. Vai trò là quyền được giao cho danh tính, không nhất thiết là một loại tài khoản sản phẩm hay một dashboard mới.

## 3. Nguyên tắc kiến trúc

| ID | Nguyên tắc | Hệ quả ở cấp hệ thống |
|---|---|---|
| P01 | Problem-driven, merchant-centric | Thiết kế theo nghiệp vụ thực tế và mục tiêu merchant, không theo cấu trúc CSV hay nhóm người dùng phụ. |
| P02 | Financial correctness first | Code xác nhận số liệu, hợp đồng, nghĩa vụ và các nguyên tắc bảo toàn tiền; không lấy văn bản AI làm sự thật tài chính. |
| P03 | Evidence over assertion | Finding có bằng chứng, nguồn, thời điểm và trạng thái xác minh. Thiếu dữ liệu không đồng nghĩa với 0 hoặc không có lỗi. |
| P04 | Progressive verification | Code xử lý trường hợp rõ; AI điều tra phần mơ hồ; con người chỉ được hỏi khi cần. Cho phép chưa xác định. |
| P05 | Bounded autonomy | AI tự chủ trong điều tra và lập kế hoạch trong giới hạn công cụ, chính sách và bằng chứng; không tự thực hiện hành động tài chính. |
| P06 | Customer protection | Tiền của khách ưu tiên trước; tiền trong hạn không bị coi là thất thoát hay bị truy thu nhầm. |
| P07 | Shared state, explicit ownership | Component dùng cùng trạng thái có phiên bản nhưng không ghi tùy ý vào trạng thái của nhau. |
| P08 | Continuous feedback | Kết quả xử lý và triển khai chiến lược trở lại vòng phân tích; chỉ xác nhận hiệu quả khi có chứng cứ. |
| P09 | Stable core, extensible capabilities | Tách domain, dữ liệu nguồn, chính sách, công cụ và năng lực AI; chỉ mở rộng tại điểm cần thiết. |
| P10 | Validate, do not overfit | Dataset BTC là môi trường đầu vào và acceptance test bắt buộc; test độc lập kiểm tra khả năng tổng quát hóa. |

## 4. System architecture

Ba lớp Understand – Resolve – Optimize là ba lớp **năng lực nghiệp vụ**, không phải ba tầng hạ tầng hay ba service bắt buộc triển khai độc lập. Recovery và Optimization đều có thể hoạt động từ kết quả Understand; Optimization không cần đợi toàn bộ case được đóng.

```mermaid
flowchart TB
    ACC[Kế toán merchant] <--> UX[Merchant Experience: 2 UI]
    U[Chủ doanh nghiệp] <--> UX
    A[Named Approvers] <--> UX
    UX <--> W[Workflow Orchestrator]
    subgraph L1[1. Understand]
        D[Deterministic Financial Intelligence]
        V[AI Verification]
        H[Human Verification]
        D -->|Ambiguous finding| V
        V -->|Evidence proposal| D
        V -->|Still unresolved| H
        H -->|Evidence or attestation| D
    end
    subgraph L2[2. Resolve]
        R[Recovery Agent]
        C[Resolution Lifecycle]
        R -->|Proposed action plan| C
    end
    subgraph L3[3. Optimize]
        O[Optimization Agent]
        S[Strategy and Simulation]
        O <-->|Scenarios and results| S
    end
    W <--> D
    W <--> V
    W <--> H
    W <--> R
    W <--> C
    W <--> O
    D <-->|Financial facts and findings| SS[(Shared Financial and Merchant State)]
    R -->|Drafts| SS
    SS -->|Verified facts and context| R
    O -->|Strategies and plans| SS
    SS -->|Financial history and context| O
    C -->|Case outcomes| SS
    SS -->|State đã commit + hồ sơ doanh nghiệp| K[Business Knowledge]
    K -->|Tri thức, case tương tự, cảnh báo| SS
    X[External Sources] --> I[Data Integration]
    I -->|Normalized records and coverage| D
    P[Policies and Capability Catalog] --> D
    P --> R
    P --> S
    G[Trust and Governance] -.-> W
    G -.-> D
    G -.-> V
    G -.-> C
    G -.-> O
    C -->|Approved handoff only| E[Merchant executes outside Finora]
    O -->|Accepted plan for external execution| E
    E -->|New records or outcome evidence| I
```

Governance áp dụng xuyên suốt mọi component, quyền đọc/ghi, AI tool, bản nháp, phê duyệt và export; các đường nét đứt chỉ minh họa những điểm chính, không giới hạn phạm vi kiểm soát. Shared State là ranh giới logic dữ liệu, không bắt buộc một service hoặc database riêng. External execution do người có thẩm quyền thực hiện ngoài Finora; agent không tự gửi khiếu nại, hoàn tiền, ghi sổ hay phản hồi tranh chấp.

## 5. Component inventory và public contracts

Mỗi output nghiệp vụ gắn merchant scope, nguồn/provenance khi phù hợp, phiên bản dữ liệu/chính sách và trạng thái xác minh. Các tên dưới đây là hợp đồng dữ liệu khái niệm, không phải tên class, endpoint hay bảng DB đã chốt.

| ID / Component | Input | Responsibility | Output | Quyền quyết định |
|---|---|---|---|---|
| C01 Data Integration | Đơn, payment, payout, bank, sổ, COD, hợp đồng, bằng chứng mới | Tiếp nhận, chuẩn hóa, bảo toàn nguồn và báo chất lượng/độ bao phủ | Normalized Data Snapshot, Coverage Report | Không tự suy ra thất thoát hoặc sửa dữ liệu nguồn. |
| C02 Financial Intelligence Engine | Snapshot, policies, evidence, human decisions | Analyze, Forecast, Evaluate; xác lập financial state, truy vết, nghĩa vụ và finding | Financial State, Findings, Evidence Trace, Metrics, Verification Tasks | Nguồn xác nhận kết luận tài chính bằng code; không chọn thay merchant việc thực thi. |
| C03 AI Verification | Finding mơ hồ, gaps, scoped evidence, tools | Lập kế hoạch điều tra, tìm bằng chứng, điều chỉnh giả thuyết | Evidence Proposal, Investigation Result hoặc Human Question | Đề xuất kết nối/kết luận ứng viên; không tự ghi kết quả tài chính chính thức. |
| C04 Human Verification | Câu hỏi còn mở, chứng từ, thông tin merchant | Bổ sung chứng cứ hoặc xác nhận tình huống chưa thể tự giải | Human Decision / Attestation / Unresolved | Xác nhận thông tin theo quyền; không biến lời khai thành chứng từ độc lập. |
| C05 Recovery Agent | Finding, nghĩa vụ, evidence, merchant context, case history, action catalog | Xây dựng, so sánh và thích ứng phương án xử lý hiện tại | Resolution Plan, Evidence Package, Follow-up Proposal | Được chọn phương án trong tập hành động hợp lệ; không thay đổi nghĩa vụ hoặc tự thực thi. |
| C06 Resolution Lifecycle | Finding, plan, approval, handoff và chứng cứ kết quả | Quản lý phiên bản phương án, trạng thái case, theo dõi và yêu cầu đánh giá lại | Resolution Case, Action Status, Outcome | Không tự xác nhận thu hồi nếu engine chưa kiểm chứng. |
| C07 Optimization Agent | Financial State, metrics, findings, outcomes, goals, constraints | Khám phá cơ hội, sinh và so sánh chiến lược, tương tác và điều chỉnh | Strategy Recommendation, Scenario Request, Improvement Plan | Được đề xuất chiến lược; không tự sửa chính sách, chọn thay merchant hoặc phát minh số liệu. |
| C08 Strategy & Simulation | Baseline, strategy, assumptions, constraints, market/service profiles | Tính tác động, so sánh, kiểm tra điều kiện và tính hợp lệ | Scenario Result, Trade-offs, Assumptions, VPBank Comparison | Xác nhận kết quả tính toán theo đầu vào; không quyết định mục tiêu kinh doanh. |
| C09 Shared Financial & Merchant State | Outputs do component sở hữu phát hành | Lưu và cung cấp trạng thái dùng chung có scope, phiên bản và provenance | Scoped State Views, History | Không chứa logic suy luận tài chính mới hoặc cấp quyền ghi toàn cục. |
| C10 Workflow Orchestrator | Commands, events, trạng thái và dependency | Điều phối thứ tự, routing, trigger, retry, invalidation, timeout và feedback | Task/Event, Workflow Status | Chỉ điều phối, không quyết số tiền, root cause, strategy hay approval. |
| C11 Trust & Governance | Principal, scope, evidence, plan, action policy, consent | Kiểm quyền, kiểm đầu ra, phê duyệt, bảo vệ PII, audit và kiểm tra phiên bản | Validation Decision, Approval Record, Consent Record, Audit Trail | Cho phép/chặn theo policy; không thay người duyệt hoặc sửa kết luận tài chính. |
| C12 Policy & Capability Catalog | Hợp đồng, lịch, quy tắc, action/strategy/tool definitions có nguồn | Cung cấp các extension point và chính sách có hiệu lực | Policy Snapshot, Allowed Capabilities | Không được AI tự sửa; thay đổi phải có nguồn, phiên bản, quyền và test. |
| C14 Business Knowledge | State đã commit của các component, hồ sơ doanh nghiệp, policy, xác nhận của người dùng | Rút tri thức có nguồn, quản vòng đời, cảnh báo vấn đề lặp lại/rủi ro tập trung/sự cố lớn, truy xuất có cắt thời gian và case tương tự trong một merchant | Business Profile, Knowledge Items, Pattern Alerts, Knowledge View | Code rút và cảnh báo; AI chỉ đề xuất giả thuyết; người có tên xác nhận. Không đổi sự thật tài chính, policy hay quyền |
| C13 Merchant Experience | Scoped State Views, questions, plans, approvals | Trình bày bằng ngôn ngữ dễ hiểu, thu nhận goals/decisions/feedback | Merchant Commands, Verification Answers, Approval/Consent Requests | Không tự tính hay sửa số liệu nguồn; quyền phải được thực thi phía hệ thống. |

## 6. Layer 1 — Understand: Financial Intelligence & Progressive Verification

**Goal:** tạo bức tranh tài chính đáng tin cậy, xác định vấn đề và giảm khối lượng xác minh thủ công.

Financial Intelligence Engine bao gồm các năng lực nội bộ (chưa chọn thuật toán): xác định quyền lợi và thời điểm dự kiến; đối chiếu và liên kết chứng cứ; xác định trạng thái thu tiền, quyết toán, thực nhận, sổ và nghĩa vụ hoàn khách; phát hiện chênh lệch và nguyên nhân; tổng hợp KPI. Engine tạo kết quả cho mọi đơn, kể cả khi chưa đủ dữ liệu để kết luận.

Một finding cần phân biệt **vấn đề**, **tác động tài chính**, **bằng chứng** và **mức xác minh**. Tiền đang về, tiền quá hạn, tiền đã mất, tiền phải hoàn và lỗi sổ không được trình bày như cùng một loại thất thoát.

```mermaid
flowchart TD
    S[Normalized snapshot and policies] --> D[Deterministic engine]
    D --> Q{Sufficient evidence?}
    Q -->|Yes| F[Record-backed finding or normal state]
    Q -->|No| A[AI Verification: investigate and revise]
    A -->|Evidence proposal| V[Engine validates and recomputes]
    V -->|Sufficient| F
    V -->|Insufficient and budget remains| A
    V -->|Insufficient after budget| H[Targeted human question]
    A -->|No viable evidence or AI unavailable| H
    H -->|New evidence or attestation| D
    H -->|Unknown or no response| U[Unresolved state]
    F --> P[Publish shared state]
    U --> P
```

**Decision boundary:** AI có thể tự chọn công cụ và hướng điều tra; khi tìm được chứng cứ mới, engine kiểm tra và tính lại. Case chỉ chuyển thành record-backed khi đủ bằng chứng phù hợp. Lời xác nhận của con người được lưu với provenance riêng (`human_confirmed`); nếu chưa đủ căn cứ, vẫn có thể là `unresolved`. Recovery được chuẩn bị yêu cầu bổ sung chứng từ cho case chưa xác minh, nhưng không biến giả thuyết thành yêu cầu truy thu/hoàn tiền chính thức.

**Success metrics:** tỷ lệ workflow có kết quả; độ đúng trên trường hợp có lời giải hoặc được review; tỷ lệ case mơ hồ được giải quyết bằng chứng; số lần hỏi người dùng; false confirmation và tỷ lệ abstain. Không tối ưu tỷ lệ tự xác minh bằng cách ép AI đoán.

## 7. Layer 2 — Resolve: Context-aware Recovery

**Goal:** giúp merchant giải quyết vấn đề hiện tại đúng cách, đúng người và với ít công sức nhất.

Recovery Agent nhận kết quả từ Understand, thêm bối cảnh merchant, lịch sử xử lý, thời hạn, đối tác, điều khoản và các phương án hợp lệ. Agent có thể tìm thêm chứng từ phục vụ phương án, nhưng nếu chứng từ thay đổi bản chất tài chính, phải chuyển về Understand xác minh lại.

| Bước logic | Trách nhiệm |
|---|---|
| Observe | Hiểu finding, nghĩa vụ, độ chắc chắn, bối cảnh và case history. |
| Plan | Xác định mục tiêu xử lý và phương án khả thi, kể cả chờ hoặc yêu cầu bổ sung chứng từ. |
| Act / Investigate | Dùng công cụ được phép để thu thập thông tin phục vụ hồ sơ hoặc so sánh phương án. |
| Evaluate & Adapt | Kiểm tra điều kiện, ưu tiên, độ đầy đủ chứng cứ; điều chỉnh nếu chưa phù hợp. |
| Propose | Đưa ra kế hoạch, người chịu trách nhiệm, căn cứ, thời hạn, hồ sơ/email dự thảo, điều kiện duyệt và theo dõi. |

Ví dụ minh họa độc lập: với COD quá hạn, một đơn mới chậm có thể cần tra soát nhẹ; nhiều đơn cùng đối tác có thể cần hồ sơ gộp; nếu đã khiếu nại nhiều lần có thể đề xuất leo thang; nếu thiếu chứng từ thì ưu tiên bổ sung. Agent được quyền chọn và giải thích phương án khác nhau trong phạm vi cho phép, thay vì luôn dùng một template theo root cause.

```mermaid
flowchart LR
    F[Finding and context] --> R[Recovery Agent]
    R --> P[Resolution plan draft]
    P --> G{Evidence and policy valid?}
    G -->|No| R
    G -->|Yes| H[Named human approval]
    H -->|Approved| X[Handoff to merchant]
    H -->|Rejected or revised| R
    X --> M[Monitoring]
    M --> E[Engine re-evaluation]
    E -->|Resolved by evidence| C[Verified outcome]
    E -->|Still open| M
```

Resolution Lifecycle quản lý case và các phiên bản plan. Trạng thái logic: detected → proposed → awaiting approval → approved → handed off → monitoring → resolved / reopened; có nhánh rejected, superseded, unresolved và no-action/watch. Không bắt buộc tạo action cho tiền trong hạn. Hành động đã duyệt không đồng nghĩa đã thực hiện; đã gửi hồ sơ không đồng nghĩa đã thu hồi. Nếu chứng cứ mới chỉ xác nhận một phần nghĩa vụ được xử lý, giữ phần còn mở. Khoản thu hồi, khoản chấp nhận mất có căn cứ và tiền hoàn khách là các outcome riêng biệt.

**Success metrics:** độ đúng của phương án và bằng chứng; tỷ lệ hồ sơ sẵn sàng dùng; thời gian/công sức chuẩn bị; hành động sai hoặc trùng; số case có kết quả kiểm chứng. Không ghi nhận tiền dự kiến thu hồi như tiền thực thu.

## 8. Layer 3 — Optimize: Adaptive Financial Strategy

**Goal:** cải thiện hiệu quả thu tiền và bảo vệ doanh thu tương lai theo mục tiêu thực tế của merchant.

Optimization Agent khai thác cả dữ liệu tài chính bình thường và lịch sử bất thường, không chỉ nhận case từ Recovery. Agent tìm cơ hội giảm phí, cải thiện kỳ thu tiền, giảm lỗi đối soát, giảm nguy cơ tái diễn và điều chỉnh cơ cấu kênh/đối tác. Không mở rộng MVP thành trợ lý marketing hoặc dự báo doanh số tổng quát.

```mermaid
flowchart TD
    B[Financial state, history and merchant goals] --> O[Discover opportunities]
    O --> G[Generate candidate strategies]
    G --> S[Strategy and Simulation]
    S --> V{Valid under constraints?}
    V -->|No or needs revision| G
    V -->|Yes| C[Compare trade-offs]
    C --> U[Merchant feedback]
    U -->|Adjust goals or constraints| G
    U -->|Select plan| P[Improvement plan with baseline and target]
    P --> M[Observe actual outcomes from new data]
    M --> O
```

Agent lựa chọn chiến lược, điều chỉnh tham số kịch bản theo mục tiêu và phản hồi của người dùng. Strategy & Simulation là công cụ tất định xác nhận số liệu, kiểm tra ràng buộc và tách tác động giả định khỏi kết quả quan sát. Nếu không đủ dữ liệu, trả điều kiện cần kiểm chứng, kịch bản có nhãn giả định hoặc khuyến nghị giữ nguyên; không ép merchant đổi kênh.

Mỗi merchant cần khuyến nghị kênh giữ/đổi/thêm/bỏ theo trường hợp. Khi phương án thu tiền không phải VPBank, trình bày dịch vụ VPBank gần nhất khi áp dụng, so sánh và điều kiện để dịch vụ đó tốt hơn; phí/SLA phải có nguồn ghi ngày hoặc nhãn giả định, không lấy giá sandbox gán cho VPBank. Không cần Bank Console để cung cấp năng lực này.

Ví dụ minh họa độc lập: merchant muốn giảm tiền COD bị chậm nhưng không muốn bỏ COD. Agent có thể so sánh đổi hãng, thay đổi tỷ trọng giữa hãng hoặc áp dụng QR cho nhóm khách tự nguyện; dùng simulation đánh giá tác động, loại phương án vi phạm ràng buộc và điều chỉnh khi merchant phản hồi.

**Success metrics:** tỷ lệ khuyến nghị có dữ liệu, giả định và trade-offs; số vi phạm ràng buộc; khả năng thích ứng khi mục tiêu đổi; tính hữu ích so với khuyến nghị cố định. Hiệu quả thực tế chỉ được báo sau khi có dữ liệu triển khai, có baseline phù hợp; không coi tương quan trước/sau là bằng chứng nhân quả chắc chắn.

## 9. Shared State — quyền sở hữu và hợp đồng dữ liệu

Shared State cung cấp một nguồn sự thật logic thống nhất cho các component nhưng chia thành các vùng có chủ sở hữu rõ ràng. Không cho agent đọc/ghi trực tiếp tất cả bảng dữ liệu hay sửa trạng thái của component khác.

| State | Nội dung | Component có quyền phát hành |
|---|---|---|
| Source Snapshot | Records chuẩn hóa, chất lượng, phạm vi nguồn, thời điểm | Data Integration |
| Financial State & Findings | Quyền lợi, trạng thái tiền, chênh lệch, nghĩa vụ, metrics và evidence trace | Financial Intelligence Engine |
| Verification State | Giả thuyết, đề xuất bằng chứng, câu hỏi, xác nhận và provenance | AI/Human Verification phát hành proposal/decision; Engine phát hành kết luận tài chính |
| Resolution Plan | Phương án và hồ sơ dự thảo theo finding version | Recovery Agent qua cổng validation |
| Resolution State | Case, handoff, monitoring, outcome dựa trên đánh giá engine | Resolution Lifecycle |
| Optimization State | Kịch bản, khuyến nghị, kế hoạch và baseline | Optimization Agent phát hành plan; Simulation phát hành số liệu; workflow ghi nhận quyết định merchant |
| Merchant Context | Mục tiêu, ràng buộc, ưu tiên, phản hồi | Merchant Experience qua command hợp lệ; AI chỉ đề xuất cập nhật cần xác nhận |
| Approval / Consent / Audit | Người duyệt, phạm vi, phiên bản, thời điểm, quyết định | Trust & Governance |
| Business Knowledge | Hồ sơ doanh nghiệp, tri thức (policy / observed / verified / hypothesis chờ xác nhận), cảnh báo | Business Knowledge; người có tên xác nhận qua Merchant Experience |

Các trạng thái mang phiên bản và scope. Mỗi plan tham chiếu các phiên bản finding, evidence, chính sách hoặc baseline liên quan. Engine xuất bản kết quả nhất quán; không để component đọc kết quả đang tính dở. Khi dependency thay đổi đáng kể, plan chuyển thành cần kiểm tra lại hoặc superseded; phê duyệt gắn bản cũ không tự áp sang bản mới. Không làm mất lịch sử hoặc giả định cũ.

## 10. Component interaction & orchestration

Orchestrator nhận yêu cầu từ UI hoặc sự kiện dữ liệu, gọi đúng component, điều phối trạng thái và phản hồi lỗi. Đây là năng lực application-level; MVP không yêu cầu event broker, microservices hay scheduler thực. Sự kiện trong bảng là hợp đồng logic, không phải lựa chọn transport.

| Event / command | Producer | Consumer / phản ứng |
|---|---|---|
| DataSnapshotReady / ReconcileRequested | Integration / Merchant Experience | Orchestrator gọi Engine. |
| FindingsPublished | Engine | UI cập nhật; đọc verification task đã có trong release và recheck câu hỏi hiện hữu theo scope liên quan (chỉ VerificationRequired mới mở lượt điều tra); mở/cập nhật case hợp lệ; đánh dấu strategy baseline cần xem lại khi liên quan. |
| VerificationRequired | Engine | AI Verification, hoặc chuyển Human Verification nếu không phù hợp. |
| EvidenceProposed / HumanDecisionRecorded | Verification | Engine kiểm tra và đánh giá lại; không ghi thẳng financial truth. |
| FindingChanged | Engine | Lifecycle kiểm tra plan đang dùng; supersede/duyệt lại nếu dependency thay đổi; Optimization cập nhật khi liên quan. |
| VerifiedDraftCandidate (command nội bộ, trước commit) | Recovery | Orchestrator gọi Governance validate đúng digest bản nháp; chưa phải event, chưa ghi plan. |
| ResolutionPlanProposed | Recovery (chỉ sau khi validation pass và plan đã commit) | Lifecycle bind đúng plan version + validation ref, tạo phiên bản chờ duyệt; Governance đối chiếu/audit, không chạy gate lần đầu từ event này. |
| ApprovalRecorded | Governance | Lifecycle kiểm tra đủ người duyệt và đúng version trước handoff. |
| RequestHandoff / ReportProgress (command) | Merchant Experience | Lifecycle kiểm quyền, đủ duyệt, version còn hiệu lực rồi mới ghi handoff; báo tiến độ chỉ cập nhật theo dõi, không cấp quyền hay kích lại handoff. |
| HandoffRecorded | Lifecycle (sau gate và commit handoff record) | Theo dõi case; không phải lệnh bàn giao lại. |
| OutcomeEvidenceReceived | Integration (sau intake chứng cứ) | Lifecycle theo dõi; Engine đánh giá lại nếu có chứng cứ mới. |
| OutcomeVerified | Engine | Lifecycle cập nhật kết quả; Optimization dùng outcome để tìm cơ hội phòng ngừa. |
| GoalsOrConstraintsChanged | Orchestrator (sau khi commit Merchant Context do Merchant Experience author theo xác nhận của merchant) | Optimization tạo lại kịch bản liên quan; không sửa historical baseline. Merchant là người quyết định, không phải producer event. |
| StrategySelected | Orchestrator (sau khi commit lựa chọn của merchant gửi qua Merchant Experience) | Ghi kế hoạch và baseline; Optimization/Simulation/UI cập nhật. Merchant là người quyết định, không phải producer event. |
| KnowledgeUpdated | Business Knowledge (sau commit, phản ứng các event đã commit ở trên và PolicySnapshot mới) | UI cập nhật; Recovery/Optimization/Verification dùng ở lượt chạy sau, không tự lập lại kế hoạch. |
| ConfirmKnowledge / RejectKnowledge / AddBusinessNote / EscalateAlert (command) | Merchant Experience | Governance kiểm quyền theo vai trò; Business Knowledge commit. AI không gửi được command này. |
| NewMonitoringData | Integration | Orchestrator pin đủ refs (lựa chọn, rollout, release sau triển khai) rồi chạy so sánh kết quả khi có dữ liệu đủ. |

**Consistency rules:** retry cùng một tác vụ không nhân đôi case, action hay approval; cập nhật đồng thời phải kiểm tra version; không kích hoạt vòng điều tra vô hạn; lỗi hoặc timeout của AI không làm mất kết quả tài chính đã công bố. Kết quả cũ còn dùng được phải hiện rõ thời điểm; không được duyệt plan lỗi thời. Orchestrator không suy luận lại nghiệp vụ hay tự ghi approval.

## 11. Trust & Governance — ranh giới quyền hạn

| Decision | Code | AI | Human |
|---|---|---|---|
| Số tiền, hạn, nghĩa vụ, kết luận tài chính | Xác nhận từ dữ liệu/chính sách | Điều tra và đề xuất bằng chứng | Bổ sung/xác nhận thông tin có provenance |
| Phương án Recovery | Xác định hành động hợp lệ, số tiền, điều kiện và kiểm chứng | Lựa chọn, so sánh, lập hồ sơ phù hợp | Chọn, sửa đề xuất trong giới hạn và duyệt |
| Chiến lược Optimization | Tính scenario và kiểm ràng buộc | Sinh và điều chỉnh chiến lược | Xác lập mục tiêu, chọn kế hoạch |
| Phê duyệt, consent | Kiểm quyền, điều kiện, phiên bản, audit | Không có quyền | Người có danh tính thực hiện |
| Thực thi tiền, sổ, claim | Không cung cấp quyền thực thi trong MVP | Không được thực thi | Thực hiện bên ngoài Finora sau khi đủ duyệt |

**Hai checkpoint khác nhau:** Human Verification xác nhận điều hệ thống chưa biết; Human Approval cho phép một hành động cụ thể. Xác minh không thay thế phê duyệt và phê duyệt không chứng minh kết luận tài chính đúng.

**Quy tắc BTC bắt buộc:** hành động cần người duyệt có tên; hành động trên 1.000.000 VND hoặc bất kỳ thay đổi sổ sách nào cần hai người duyệt có tên, khác nhau. Gắn approval với phương án/version; không chấp nhận self-approval hai lần. Theo dõi/chờ không tạo hành động tài chính thì không phát sinh duyệt giả. Nếu chiến lược dẫn đến hành động nghiệp vụ thuộc diện kiểm soát, action đó phải qua cùng cổng duyệt trước handoff.

Governance kiểm tra tenant scope ở UI/API, truy vấn, tool, lưu trữ và export; che/minimize PII trước prompt, log và video; ghi audit liên kết finding → evidence → plan → approvers → outcome; ghi consent theo mục đích trước khi sử dụng doanh thu đã xác minh cho mục đích khác. MVP chỉ ghi nhận consent, không cấp tín dụng hoặc tự chia sẻ dữ liệu. Việc thu hồi consent chặn các sử dụng tiếp theo thuộc phạm vi hệ thống. Agent không được tự mở rộng quyền hoặc gọi công cụ thực thi bên ngoài.

## 12. Meaningful AI — shared agent principles

AI Verification, Recovery và Optimization dùng cùng mô hình hành vi logic **Goal → Observe → Plan → Act (tools) → Evaluate → Adapt/Stop**. Đây là nguyên tắc điều phối năng lực AI, không chốt framework hoặc buộc phải có ba runtime agent độc lập. Hai agent hướng người dùng là Recovery và Optimization; AI Verification là component riêng của Understand, có thể dùng chung hạ tầng AI.

| AI component | Mục tiêu tự chủ | Điều kiện kết thúc an toàn | Baseline để kiểm chứng |
|---|---|---|---|
| AI Verification | Tìm chứng cứ phân biệt các giả thuyết, giảm câu hỏi thủ công | Đủ bằng chứng qua engine; không thể điều tra thêm; hết budget; hỏi người dùng | Matching cố định và manual-review queue |
| Recovery | Tìm phương án phù hợp bối cảnh và chuẩn bị hồ sơ có căn cứ | Plan hợp lệ; cần thông tin thêm; không có hành động phù hợp; hết budget | Rule-to-action + template |
| Optimization | Khám phá cơ hội và tìm kịch bản phù hợp mục tiêu/ràng buộc | Kịch bản hợp lệ; merchant chọn hoặc không chọn; thiếu dữ liệu; hết budget | Khuyến nghị kênh/chiến lược cố định |

Các component AI chỉ sử dụng công cụ giới hạn theo mục tiêu, scope và quyền; có giới hạn số vòng/thời gian/chi phí xác định ở Component Design. Outputs có cấu trúc và được kiểm tra cả ý nghĩa chứng cứ, số liệu, quyền và ràng buộc. Ghi trace công cụ, evidence, lý do dừng và nguồn kết quả; không yêu cầu xuất chuỗi suy luận nội bộ của mô hình. Fallback được gắn nhãn rõ: review thủ công, phương án mẫu hoặc khuyến nghị tất định; không giả mạo AI live.

## 13. Feedback loop — Observe → Evaluate → Adapt

```mermaid
flowchart LR
    A[Understand: financial truth] --> B[Resolve: current problem]
    A --> C[Optimize: future improvement]
    B -->|Case history and verified outcomes| C
    B --> E[Merchant action outside Finora]
    C --> E
    E -->|New source records and feedback| D[Integration and monitoring]
    D --> A
```

Có hai vòng phản hồi nghiệp vụ, không phải vòng tự huấn luyện mô hình:

- **Recovery loop:** sau handoff, merchant có thể báo đã xử lý; khi có dữ liệu mới, Engine kiểm chứng nghĩa vụ còn lại. Lifecycle cập nhật outcome, nhắc hoặc mở lại case nếu vấn đề chưa được giải quyết.
- **Optimization loop:** khi merchant chọn kế hoạch, lưu baseline, mục tiêu và giả định. Khi có dữ liệu phù hợp sau triển khai, so sánh chỉ số, tìm dấu hiệu tái diễn và đề xuất điều chỉnh. Nếu không có dữ liệu mới, trạng thái là chưa đo được, không tạo kết quả thực tế giả.

Mỗi vòng để lại tri thức cho doanh nghiệp: Business Knowledge rút kết quả quan sát được từ case/outcome, nhận xác nhận của kế toán/chủ, và trả lại cho Verification, Recovery, Optimization ở lượt sau. Recovery và Optimization trao đổi thông qua Shared State, không cần agent-to-agent chat. Optimization có thể phát hiện nguyên nhân tái diễn từ history/outcome; chiến lược được chọn có thể cung cấp bối cảnh cho Recovery, nhưng không tự thay đổi hợp đồng, quy tắc hay nghĩa vụ. Thay đổi policy/AI cần review và test có phiên bản, không tự học rồi sửa hệ thống đang chạy.

## 14. Extensibility — stable core & extension points

| Chiều mở rộng | Extension point | Ranh giới cần giữ ổn định |
|---|---|---|
| Thêm POS, marketplace, bank, provider | Data Adapter + source semantics/policy | Provenance, normalized domain contracts, scope |
| Đổi hợp đồng, cutoff, SLA | Versioned Business Policy | Financial invariants và temporal semantics |
| Loại bất thường mới | Detection Capability | Finding, evidence, obligation và uncertainty contracts; mở domain nếu nghiệp vụ mới đòi hỏi |
| Công cụ điều tra mới | AI Verification Tool | Read scope, proposal contract, engine validation |
| Phương án xử lý mới | Recovery Capability | Action plan, policy, approval và lifecycle |
| Chiến lược mới | Optimization Capability + Simulation | Goals, constraints, scenario, assumptions và plan contracts |
| Mô hình AI mới | AI Gateway / Model Interface | Tool permissions, structured outputs, verifier và eval |
| Người phụ trách/kiểm soát mới | Governance Policy | Identity, scope, independent approval và audit |

MVP chỉ cần các interface rõ ràng và dependency phù hợp, không cần xây plugin framework tổng quát. Khả năng mở rộng được chứng minh bằng thay một input adapter, thêm một policy hoặc capability độc lập và chạy regression; không tuyên bố mọi nghiệp vụ ngoài đời chỉ cần thay adapter. Production cần xác minh quyền truy cập dữ liệu, ý nghĩa nghiệp vụ nguồn, security và thử nghiệm merchant.

## 15. Merchant Experience — hai UI người dùng

| UI | Người dùng | Câu hỏi cần trả lời | Nội dung chính | Năng lực sử dụng |
|---|---|---|---|---|
| **Không gian kế toán** | Kế toán merchant (người dùng chính) | Lệch ở đâu, vì sao, xử lý thế nào, đã từng gặp chưa? | Cảnh báo ở đầu; hàng đợi chênh lệch sắp theo tiền khách → hạn → rủi ro → số tiền; case 6 bước; câu hỏi xác minh; duyệt lần 1; bàn giao/tiến độ; trang tri thức doanh nghiệp | Understand, Verification, Recovery, Lifecycle, Business Knowledge |
| **Màn chủ doanh nghiệp** | Chủ doanh nghiệp (người mua) | Tiền của tôi đang ở đâu, có vấn đề gì, tôi cần làm gì? | Phải nhận / đã nhận / đang trong hạn / quá hạn; phải hoàn khách hiện riêng; nguồn thu theo kênh; cảnh báo được báo lên; hồ sơ chờ duyệt lần 2; trang phụ kênh thu tiền + VPBank alternative, mục tiêu, consent, giá trị Finora | Understand (metrics), Approval, Optimization, Business Knowledge (cảnh báo, hồ sơ) |

Hai UI dùng chung trạng thái đã công bố, cùng mốc dữ liệu và cùng nguồn số; khác nhau ở projection, thứ tự và quyền (C13 §1.4). Câu hỏi xác minh dùng ngôn ngữ dễ hiểu và có lựa chọn "không biết". Màn chủ không là màn đối soát; chi tiết kế toán chỉ mở khi bấm. Cài đặt quyền duyệt, consent và màn duyệt theo hành động là luồng hỗ trợ, không phải UI thứ ba. Không có Bank Console.

## 16. MVP scope và graceful degradation

| Năng lực | MVP cần có | Sau MVP |
|---|---|---|
| Integration & Understand | Nguồn BTC chỉ đọc, policy sandbox, workflow toàn bộ đơn, bằng chứng và unknown states; fixture độc lập | Connector thật, đồng bộ tăng dần, nguồn lịch sử đầy đủ |
| AI Verification | Điều tra có giới hạn trên chứng cứ sẵn có, hỏi người khi không đủ | Điều tra trên nhiều nguồn được cấp quyền |
| Recovery | Hành động tương xứng cho mọi ngoại lệ; thể hiện AI thích ứng theo các nhóm case trọng tâm | Thêm phương án, tích hợp hỗ trợ tra soát được cấp quyền |
| Optimization | Khuyến nghị cho mọi merchant, VPBank alternative khi cần, simulation và điều chỉnh theo phản hồi | Thêm chiến lược và pilot theo dõi dài hạn |
| Governance | Phê duyệt độc lập, audit, privacy, consent; không tự thực thi | Identity assurance, kiểm soát production và bank-assisted workflows |
| Feedback & UI | Ba màn chính; chạy lại khi có dữ liệu mới; fixture có nhãn cho outcome sau snapshot | Theo dõi tự động, thông báo, Bank Console nếu có nhu cầu được xác thực |

Giảm độ rộng của tích hợp, danh mục chiến lược và hạ tầng, không giảm độ đúng, yêu cầu bảo vệ hay phạm vi workflow bắt buộc. Khi thiếu dữ liệu, báo độ bao phủ và unknown; khi AI lỗi, core vẫn chạy và đưa fallback có nhãn; khi policy xung đột hoặc kiểm soát toàn vẹn không đạt, không xuất bản kết luận sai; khi thiếu người duyệt, giữ pending; khi chưa có outcome mới, không báo đã thu hồi hay cải thiện thực tế. Chạy MVP với nguồn mô phỏng không chứng minh sẵn sàng production.

## 17. Validation architecture — dataset BTC là bằng chứng, không phải định hướng

Core được đặc tả từ vấn đề và invariants trước; sandbox đi vào hệ thống qua adapter và policy profile. Điều khoản, lịch, quy tắc payout bắt buộc và catalog/mapping của BTC được áp dụng trong profile. Không dùng mã đơn đặc biệt, wording mô tả hay thứ tự dòng làm luật phát hiện. Các tình huống bắt buộc là acceptance cases, không phải nhánh xử lý hard-code.

| Lớp kiểm chứng | Mục đích | Evidence cần thu |
|---|---|---|
| Independent domain tests | Tính đúng và độ mạnh ngoài đặc điểm sandbox | Case tự thiết kế có expected behavior: split/merge, partial refund, thiếu dữ liệu, nhiều lỗi, đổi hợp đồng, giao dịch trùng |
| Invariant & metamorphic tests | Bảo toàn tiền, không cộng trùng, nhất quán khi đổi cách biểu diễn | Assertions và regression với dữ liệu biến đổi giữ nguyên ý nghĩa nghiệp vụ |
| BTC contract practice & worked examples | Kiểm tra hợp đồng/payout và các ví dụ có lời giải | 50 practice cases; 21 worked examples trong phạm vi trường có đáp án |
| BTC full acceptance | Workflow thực tế trên gói đề, tính phù hợp và độ bao phủ | 2.400/2.400 đơn, 40/40 merchant có kết quả hoặc trạng thái phù hợp, khuyến nghị kênh cho mỗi merchant, bốn tình huống demo và hai merchant view bắt buộc |
| AI comparative evaluation | Chứng minh giá trị tăng thêm, không chỉ viết lại báo cáo | So với baseline cố định trên cùng inputs: độ đúng, evidence completeness, số câu hỏi, effort, latency/cost, khả năng thích ứng |
| Governance & failure tests | Chứng minh an toàn và tính bền vững | Cross-tenant, PII, stale approval, duplicate retry, false claim, model unavailable |
| Applicability checks | Kiểm tra mức độ chuyển được sang thực tế | Thử adapter/fixture khác cấu trúc, review nghiệp vụ và UX với merchant/BA; pilot thật nếu có điều kiện và quyền |

Các chỉ số trên là kế hoạch nghiệm thu, không phải kết quả đã đạt. Không có ground truth đầy đủ cho toàn bộ dataset, không tuyên bố root-cause accuracy 100% chỉ vì mọi đơn có kết quả. Public dataset không phải tập test mù; nếu dùng lỗi phát hiện trên đó để sửa thiết kế, ghi rõ và bổ sung regression độc lập. Dataset giả lập không chứng minh adoption, ROI, xác suất thất thoát hay hiệu quả thật ngoài thị trường. Các probe V5 trước đây chỉ là bằng chứng giới hạn cho các phép kiểm đã chạy, không xác nhận kiến trúc này đã triển khai.

## 18. Traceability với đề và bàn giao thiết kế chi tiết

| Yêu cầu chính thức | Component / năng lực đáp ứng |
|---|---|
| §6.2 Analyze, Forecast, Evaluate | C01–C04, C09, Overview |
| §6.2 Recommend, customer money first | C05–C08, C11, Recovery và Optimization |
| §6.3 VPBank alternative | C07–C08, Merchant Experience |
| §6.4 Human approval, audit, consent, privacy | C11 xuyên suốt, C06, C13 |
| §7 Demo | End-to-end ba lớp theo tình huống thích hợp; không ép mọi case phải gọi AI hoặc có hành động |
| Part C Meaningful AI, UX, feasibility, reliability | Progressive verification, context-aware Recovery, adaptive Optimization, governance, benchmark và scope |

**Các đặc tả cần viết tiếp:**

| Tài liệu / workstream | Nội dung cần chốt |
|---|---|
| Financial Intelligence Component Design | Domain states, evidence/matching, forecast, anomaly, exposure, uncertainty, financial invariants. |
| AI Verification Design | Tools, investigation loop, evidence acceptance, human escalation và eval. |
| Recovery Component Design | Context, allowed actions, planning, semantic verification, resolution lifecycle. |
| Optimization Component Design | Opportunity discovery, scenarios, objectives/constraints, simulation, adaptation và monitoring. |
| State & Orchestration Design | Data contracts, versioning, ownership, event/command semantics, idempotency, failure handling. |
| Governance & Experience Design | Authorization, approval rules, privacy, consent, audit, user journey. |
| Implementation & Validation | API, schema, stack, actual prompts, test report, README, sequence diagrams và video cùng commit. |

Mỗi Component Design nên theo khuôn: Goal → Responsibility → Input → Output → Decision Authority → Dependencies → Failure Handling → Success Metrics. Sau đó mới chốt thuật toán và implementation. BA và Tech thống nhất merchant persona, quy trình, các ngưỡng nghiệp vụ và tiêu chí chấp nhận trước khi freeze; chưa xác định đủ năng lực đội, repo hay mô hình AI để cam kết mọi hạng mục đã khả thi.

## 19. Kết luận và nguồn

Finora tập trung vào một người dùng chính và ba năng lực có mục tiêu khác nhau. Code tạo sự thật tài chính và kiểm chứng; AI Verification giảm gánh nặng xác minh; Recovery giúp giải quyết vấn đề hiện tại; Optimization cải thiện tương lai. Shared State, Orchestrator và Governance giữ hệ thống nhất quán, an toàn; feedback loop kết nối kết quả thực tế với lần phân tích tiếp theo. Không cần tăng số agent, dashboard hoặc service để tạo giá trị.

**Nguồn tham chiếu nội bộ:**
- `H4B S1_Round 2_Topic 2_Case.pdf`: §2–5 (bài toán, người dùng, dữ liệu, phương pháp); §6–7 (MVP, bảo vệ, demo); §8–9 và Part C (deliverables, rubric); Appendix A (payout binding), Appendix C (banking practice). Clarifications log chính thức chưa được cung cấp; cần kiểm tra trước khi nộp.
- `finora-architecture-v5.md`: §1–4 (problem, invariants, domain, architecture), §9–12 (AI, strategy, governance, UX), §14–17 (validation, sandbox, delivery và open decisions).
- `FOR_TEAMS.md`, `reconciliation-rules.md`, `data-dictionary.md`, `worked_examples.md`, `vpbank-merchant-services-snapshot.md`, `practice_t2_payouts.csv`: nguồn policy/acceptance sandbox, không phải nghiên cứu thị trường.
- Các quyết định Merchant-centric, ba lớp năng lực, AI Verification tách riêng về mặt trách nhiệm, Bank Console ngoài MVP và feedback loop được chốt theo trao đổi thiết kế với đội trong cuộc trò chuyện.
