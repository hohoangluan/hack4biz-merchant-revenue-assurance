# Finora · System Overview và các thành phần hệ thống

**Kiến trúc mục tiêu 1.4 · 15/12/2026 · VPBank Hack4Biz, Chủ đề 2**

Khi ngân hàng báo có 950.000 đ cho một phiên dự kiến 1.000.000 đ, kế toán cần biết **50.000 đ nằm ở khâu nào, căn cứ giữ tiền là gì và hôm nay cần hỏi ai**. Chủ cần biết người nào đang theo, bao nhiêu đã được bù và có cần sửa quy trình cho các kỳ sau. Finora theo dõi từng khoản đến kết quả có chứng cứ. Con người có thẩm quyền duyệt và thực hiện bên ngoài hệ thống.

[MVP và lộ trình triển khai](architecture/judges.md) · [14 thành phần thiết kế](#components) · [Policy Agent](#policy) · [Bộ prompt đang dùng](submission/prompt-engineering.md)

![Bốn bước và hai lớp dùng chung của MVP](architecture/runtime.svg)

## 0. Mục đích và phạm vi tài liệu

**Phạm vi thiết kế ngày 15/12.** Sáu giá trị, hai giao diện, 14 component và bốn vai trò AI. C03 điều tra, C05 chuẩn bị xử lý, C07 đề xuất phòng ngừa. C12 có Policy Agent dùng chung, tra cứu thêm khi thiếu căn cứ. C02 tính tiền bằng quy tắc xác định. C14 ghi nhớ cách làm theo cửa hàng. C11 kiểm quyền và việc phê duyệt.

**Ranh giới phiên bản.** Đây là đặc tả đích L0–L1, thay đổi thiết kế 1.3 về C12 và phạm vi thử vận hành. [MVP trong mã nguồn](architecture/judges.md) dùng danh mục và logic chính sách nội bộ. Tra cứu ngoài, phát hành thay đổi có kiểm soát và giám sát chủ động trong thiết kế này chưa được triển khai bằng việc viết tài liệu. Ví dụ P42 là dữ liệu giả lập.

| Cần quyết định | Nơi đọc |
|---|---|
| Chủ và kế toán cần gì? | [BRD](brd/brd.md) và sáu giá trị cốt lõi |
| Ai sở hữu dữ liệu, giao tiếp và quyết định? | §4–§12 dưới đây và [bảng C01–C14](#components) |
| Đưa một cửa hàng vào thử thế nào, khi nào phải dừng? | [Phạm vi và nghiệm thu MVP vận hành](brd/brd.md) |
| Mã nguồn và demo đã thực hiện đến đâu? | [Bản đồ triển khai](architecture/judges.md), [README](../README.md) và [đánh giá nghiệp vụ](submission/evaluation.md) |

## 1. Problem definition

Merchant thu tiền qua nhiều hệ thống. Đơn hàng, giao dịch thanh toán, quyết toán của đối tác, tiền thực nhận và sổ sách có thể phản ánh những trạng thái khác nhau của cùng một nghiệp vụ. Chênh lệch không mặc nhiên là thất thoát: có thể là tiền đang về, lỗi phân bổ, phí đúng hợp đồng, nghĩa vụ hoàn khách hoặc sai sót ghi sổ.

Sản phẩm có sáu giá trị, với hai người dùng chính trong cùng một luồng bàn giao.

| Giá trị | Quyết định | Thành phần chịu trách nhiệm chính |
|---|---|---|
| Detection · DET | Ở đâu, khi nào, bao nhiêu, tiền của ai? | C01 cung cấp phạm vi nguồn, C02 tính theo chặng và nghĩa vụ |
| Investigation · INV | Vì sao lệch, đã chứng minh được gì, còn thiếu bằng chứng nào? | C03 điều tra, C12 tra căn cứ, C04 nhận xác minh, C02 kiểm lại |
| Resolution · RES | Xử lý gì bây giờ và bằng bộ hồ sơ nào? | C05 lập phương án theo điều kiện từ C12, C11 kiểm quyền và duyệt |
| Tracking · TRK | Ai giữ việc, đã làm tới đâu và còn bao nhiêu? | C06 theo dõi nghĩa vụ, C10 điều phối và C02 kiểm kết quả |
| Prevention & Improvement · PRE | Quy trình nào cần sửa và làm sao biết sửa có ích? | C07 đề xuất, C08 so phương án và đo sau khi áp dụng |
| Business Memory · MEM | Cửa hàng này từng làm gì và nên dùng lại phần nào? | C14 cấp ngữ cảnh có nguồn trong từng lần điều tra, lập hồ sơ và cải tiến |

C09 lưu trạng thái theo phiên bản, C13 trình bày cùng hồ sơ cho kế toán và chủ theo quyền. Finora hỗ trợ công việc đối soát, quyết định và bàn giao. Thực hiện tài chính, kế toán và thay đổi quy trình sản xuất thuộc về con người có thẩm quyền và hệ thống bên ngoài.

## 2. Product focus và các bên liên quan

| Đối tượng | Vai trò | Phạm vi trải nghiệm MVP |
|---|---|---|
| **Kế toán merchant** | **Người dùng chính hằng ngày.** Kiểm nguồn, đối soát, xác minh và lập hồ sơ. Tiếp nhận, bàn giao và chỉnh tri thức theo quyền. | Hàng việc, đường tiền, bằng chứng, tiền lệ đúng cửa hàng, nháp, phê duyệt theo vai, phản hồi và kết quả từng phần. |
| **Chủ doanh nghiệp** | **Người mua và người quyết định.** Duyệt theo quyền, giám sát rủi ro, chấp thuận mục đích dùng dữ liệu và chọn thay đổi quy trình. | Phần cần quyết, người giữ việc, rủi ro tiền khách, kế hoạch phòng ngừa, điều kiện và kết quả thử. |
| Second Approver | Người kiểm soát độc lập đối với hành động cần hai người duyệt. | Màn duyệt tối giản theo đúng danh tính và phạm vi. |
| Payment provider, marketplace, carrier | Nguồn dữ liệu, đối tác có trách nhiệm nghiệp vụ, bên nhận hồ sơ. | Không có account hoặc UI riêng. |
| VPBank | Đối tác cung cấp dịch vụ thu tiền và bên hưởng lợi từ doanh thu được xác minh. | So sánh dịch vụ, khuyến nghị, điểm ghi nhận consent trong trải nghiệm merchant; không có Bank Console riêng. |

Hai giao diện dùng chung trạng thái (§15). [C11](../src/backend/governance/) là nguồn duy nhất về điều kiện, số người và quyền phê duyệt. Khi thiếu người hợp lệ, giữ chờ và làm rõ người thay thế. Không suy quyền từ chức danh, ghi chú hay lịch sử đã từng ký.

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

### 4.1 Hai giao diện, ba lớp nghiệp vụ và bốn Agent

**Understand** gồm Detection và Investigation. **Resolve** gồm Resolution và Tracking. **Prevention & Improvement** giúp chủ thử biện pháp phòng ngừa và đo hiệu quả sau khi áp dụng. Business Memory cấp ngữ cảnh xuyên suốt. Một việc được hẹn theo dõi có thể bỏ qua soạn hồ sơ. Một sự cố nghiêm trọng có thể cần biện pháp phòng ngừa trước khi tất toán. C07 dùng tên sản phẩm **Prevention & Improvement Agent** (trên giao diện là **Cải tiến vận hành**, menu di động dùng **Cải tiến**). Mã kỹ thuật dùng chung là `prevention`.

| Nền tảng | Câu hỏi | Nguồn tin cậy và giới hạn |
|---|---|---|
| C02 · Financial Intelligence | Tiền thực sự đang ở đâu, của ai? | Chứng từ và quy tắc đã phát hành. Khoản chưa phân bổ phải còn nhìn thấy |
| C12 · Policy Intelligence | Quy định nào áp dụng cho giao dịch và thủ tục nào cần dùng hôm nay? | Phiên bản điều khoản đúng phạm vi và hiệu lực. Tài liệu mới tìm chỉ là ứng viên |
| C14 · Business Memory | Cửa hàng đã xử lý vấn đề tương tự thế nào? | Tiền lệ có nguồn, gồm cả thất bại. Không cấp quyền, sửa tiền hay tạo điều khoản |

### 4.2 Luồng nghiệp vụ và phụ thuộc

Sơ đồ biểu diễn trách nhiệm logic. C10 điều phối các chuyển giao, C11 kiểm quyền và C09 lưu trạng thái theo phiên bản. Nét đứt thể hiện ngữ cảnh, yêu cầu hoặc xác minh bổ sung. Tương tác Agent với C12 đi qua C10.

```mermaid
flowchart TB
    U["Kế toán và chủ doanh nghiệp"] <--> UI["C13 · Hai giao diện"]
    UI <--> W["C10 · Điều phối"]
    W <-->|Kiểm quyền và phê duyệt| G["C11 · Kiểm soát"]
    W <-->|Phiên bản và công việc| Z["C09 · Trạng thái dùng chung"]
    X["Đơn, thu tiền, bảng kê, ngân hàng và sổ"] --> D["C01 · Tiếp nhận"]
    D -->|Chứng từ và độ phủ| F["C02 · Tính và đối soát"]
    W --> F
    F -->|Khoản đang mở| T["C06 · Theo dõi"]
    F -->|Điểm chưa rõ| I["C03 · Investigation Agent"]
    I -.->|Hỏi điều còn thiếu| H["C04 · Xác minh của người dùng"]
    H -->|Chứng từ mới| D
    H -.->|Lời xác nhận| F
    I -.->|Bằng chứng đề xuất| F
    F -->|Nghĩa vụ đã xác định| R["C05 · Recovery Agent"]
    R -->|Phương án qua kiểm soát| T
    T -->|Phản hồi mới| D
    T -->|Vụ việc và kết quả| O["C07 · Prevention & Improvement Agent"]
    O <-->|Đánh đổi và kết quả sau thử| S["C08 · Mô phỏng"]
    T -->|Kết quả đã ghi| M["C14 · Business Memory"]
    S -->|Kết quả thực đo| M
    M -.->|Ngữ cảnh qua C09| I & R & O
    W <-->|PolicyQuery và PolicyAnswer| P["C12 · Policy Agent và danh mục"]
    P -->|PolicySnapshot đã phát hành| F
    E["Nguồn chính thức được phép"] -.->|Chỉ đọc khi cần| P
```

C13 mở hồ sơ theo vai. C05 chỉ chuẩn bị nháp. Sau khi đủ duyệt, người có quyền yêu cầu bàn giao riêng qua C13 và C10. C11 kiểm lại, C06 ghi nhận. Người dùng tác nghiệp ngoài Finora rồi đưa số phiếu hoặc chứng từ vào luồng theo dõi. C07 có thể nhận tín hiệu từ phát hiện đã công bố.

### 4.3 Triển khai và ranh giới dữ liệu

| Ranh giới | Đang có trong dự án | Thay đổi để thử vận hành |
|---|---|---|
| Trình duyệt → frontend → backend | Frontend Node phục vụ hai giao diện và chuyển tiếp HTTP JSON tới API Python | Xác thực danh tính bằng dịch vụ tin cậy, phân quyền từng cửa hàng. Chặn danh tính giả lập và tách dữ liệu demo khỏi hồ sơ thử |
| Backend → dịch vụ dữ liệu | HTTP JSON nội bộ, dịch vụ dữ liệu sở hữu SQLite. C09 là hợp đồng trạng thái logic | Lưu thay đổi, nhật ký và ý định phát công việc nhất quán. Có tiến trình tiếp tục nhắc việc và phục hồi sau khởi động lại |
| Backend → mô hình AI | Lớp điều phối AI dùng nội dung đã giới hạn trong những nhánh hỗ trợ | Mỗi tác vụ có phạm vi, thời gian, mức chi phí và đường xử lý khi tắt AI. Nội dung gửi mô hình phải qua kiểm soát riêng |
| C12 → nguồn công khai | Chưa có trong MVP hiện tại | Chỉ S09 được tra nguồn chính thức đã cấp phép bằng truy vấn công khai tối thiểu. Không gửi mã giao dịch, nội dung hồ sơ, tài khoản hay ký ức cửa hàng ra ngoài |
| Doanh nghiệp → đối tác, ngân hàng, ERP | Bàn giao mô phỏng | Người có quyền tự thực hiện trên kênh hiện hữu. Nhập biên nhận rồi đối chiếu với chứng từ độc lập |

Giữ C12 là một component vì tra cứu, chọn bản hiệu lực và kiểm soát phát hành dùng chung nguồn và lịch sử. Đặt ranh giới mạng riêng cho công cụ tra nguồn ngoài. Chỉ cân nhắc tách dịch vụ khi cần cách ly triển khai, đội vận hành hoặc tải tra cứu khác hẳn. Số component không quyết định số tiến trình.

<a id="components"></a>

## 5. Component inventory · 14 thành phần và quyền quyết định

Mỗi output nghiệp vụ gắn merchant scope, nguồn/provenance khi phù hợp, phiên bản dữ liệu/chính sách và trạng thái xác minh. Các tên dưới đây là hợp đồng dữ liệu khái niệm, không phải tên class, endpoint hay bảng DB đã chốt.

| Component và liên kết L2 | Đầu vào | Công việc | Đầu ra | Giới hạn |
|---|---|---|---|---|
| [C01 · Data Integration](../src/backend/data_integration/) | Đơn, giao dịch, bảng kê, lô, sao kê, sổ và chứng từ mới | Chuẩn hóa, định danh, phiên bản, thời điểm, phát hiện trùng và thiếu nguồn | Snapshot và độ phủ | Giữ nguyên chứng từ nguồn. Không kết luận mất tiền. |
| [C02 · Financial Intelligence](../src/backend/financial_intelligence/) | Snapshot, chính sách đã phát hành, xác minh | Truy từng chặng, tính tiền, hạn, phân bổ, nghĩa vụ, kết quả và đường cơ sở | FinancialStateRelease, Finding, Obligation, Evidence Trace | Đầu mối duy nhất xác lập kết luận tài chính. Không thực hiện thanh toán. |
| [C03 · Investigation Agent](../src/backend/investigation/) | Phát hiện, điểm mơ hồ, chứng cứ, quy định và tiền lệ | Điều tra, tìm phản chứng, truy nguồn và câu hỏi còn thiếu | EvidenceProposal, InvestigationResult, HumanQuestion | Tên kỹ thuật AI Verification. Không tự sửa số hay quy định. |
| C04 · Human Verification | Câu hỏi, lời khai, tệp bổ sung | Ghi nhận xác minh từng phần, cho phép chưa biết, chuyển chứng từ về C01 | HumanDecision, Attestation, phản hồi chưa đủ | Xác nhận sự việc theo quyền. Không tự duyệt quy định. |
| [C05 · Recovery Agent](../src/backend/recovery/) | Nghĩa vụ, kết quả điều tra, hành động hợp lệ và lịch sử | Chuẩn bị nháp, danh mục chứng cứ, bảng phân bổ và nhánh phản hồi | Resolution Plan, EvidencePackage, FollowUpProposal | Không tự gửi, hoàn tiền hay sửa sổ. |
| [C06 · Resolution Lifecycle](../src/backend/resolution/) | Phương án, duyệt, phản hồi, kết quả C02 | Theo dõi người giữ việc, hẹn, số đang mở, giao ca, mở lại và kết thúc | Trạng thái vụ, lần bàn giao và kết quả | Xác nhận của đối tác chưa đủ để ghi tiền đã về. |
| [C07 · Prevention & Improvement Agent](../src/backend/prevention/) | Sự cố có nguồn, đối chứng, điều kiện, lịch sử triển khai | Cải tiến vận hành · Tìm khâu gây lỗi lặp lại, đề xuất cách thử và cách quay lại quy trình cũ | Opportunity, Strategy Recommendation, ImprovementPlan | Chủ chọn thử, hoãn hay giữ nguyên. Không tự triển khai. |
| [C08 · Strategy & Simulation](../src/backend/prevention/) | Nhóm so sánh, giả định, phí, dữ liệu sau triển khai | Tính đánh đổi, so kênh và phương án VPBank phù hợp, kiểm sau thử | Scenario Result, VPBank Comparison, MonitoringComparison | Tách số giả định với số thực đo. |
| [C09 · Shared State](components/c09-shared-state.md) | Bản ghi có chủ sở hữu và phạm vi | Lưu theo phiên bản, cấp đúng quyền đọc, giữ vết và bảo đảm ghi nhất quán | Scoped views, lịch sử, tham chiếu, outbox | Không tự kết luận nghiệp vụ. |
| [C10 · Workflow Orchestrator](../src/backend/orchestrator/) | Tác vụ, sự kiện, phụ thuộc và phản hồi | Điều phối, hẹn, phục hồi, phát lại an toàn, chuyển truy vấn chính sách | Trạng thái luồng, công việc, bản ghi điều phối | Không phê duyệt hoặc xác lập số. |
| [C11 · Trust & Governance](../src/backend/governance/) | Danh tính, phân quyền, mục đích, phiên bản và hành động | Kiểm đầu vào, quyền dùng nguồn và công cụ, đầu ra, chữ ký và consent | Quyết định cho phép hoặc từ chối, duyệt, nhật ký | Nguồn duy nhất của quy tắc duyệt. AI không có quyền ký. |
| [C12 · Policy Intelligence & Capability Catalog](../src/backend/policy_catalog/) | Hợp đồng, phụ lục, quy định, nguồn chính thức được phép | Tra điều khoản đúng phạm vi và thời điểm. Policy Agent hỗ trợ khi còn thiếu. Kiểm tra, duyệt và phát hành tách biệt | PolicySnapshot, AllowedCapabilities, PolicyAnswer, PolicyChangeProposal | Chỉ áp dụng quy định đã phát hành, đúng phạm vi và thời điểm. Agent không tự phát hành. |
| [C13 · Merchant Experience](../src/backend/presentation/) | Dữ liệu đã lọc theo quyền, mục tiêu và quyết định người dùng | Hai giao diện kế toán và chủ cùng phiên bản. Mở nguồn, xử lý, bàn giao và theo dõi | Lệnh có danh tính, lựa chọn, phản hồi | Không tự tính lại số hoặc cấp quyền. |
| [C14 · Business Memory](../src/backend/knowledge/) | Hồ sơ, quy ước được xác nhận, lịch sử và kết quả có nguồn | Truy xuất kinh nghiệm theo cửa hàng, hiệu lực và mốc biết. Ghi cả phản ví dụ | KnowledgeView V10, PatternAlert, nguồn và phiên bản | Tên kỹ thuật Business Knowledge. Tiền lệ không thay thế chính sách hoặc chứng cứ. |

<a id="policy"></a>

### 5.1 C12 · Policy Intelligence & Capability Catalog

Bản thiết kế chi tiết C12 giữ S01–S07. S08 là Policy Agent. S09 đọc nguồn chính thức bên ngoài khi được phép. S10 theo dõi thay đổi và đánh giá tác động. Việc tra thêm theo yêu cầu nằm trong phạm vi thử. Giám sát định kỳ trên diện rộng là giai đoạn sau.

| Người dùng kết quả | Câu hỏi điển hình | Quyết định sau khi có căn cứ |
|---|---|---|
| C02 · Máy tính nghiệp vụ | Ngày phát sinh dùng điều khoản phí và lịch nào? | Chỉ dùng bộ quy tắc đã phát hành và chọn đúng qua bộ phân giải tất định. Không gọi mô hình hoặc chờ mạng công khai trong phép tính |
| C03 · Investigation | Phạt dựa trên giờ bàn giao hay giờ giao khách? | Đổi sự kiện cần kiểm và tìm chứng từ của đúng mốc |
| C05 · Recovery | Được phản đối phần nào, theo mẫu nào hôm nay, cần tài liệu gì? | Soạn đúng loại hồ sơ, chỉ hỏi phần còn thiếu, chặn yêu cầu tiền khi chưa đủ căn cứ |
| C07 · Prevention & Improvement | Quy trình nội bộ hay điều khoản vừa đổi gây lỗi lặp? | Chọn cách kiểm và đề nghị sửa phù hợp, đo lại với cùng điều kiện |

### 5.2 Luồng truy vấn và phát hành

```mermaid
sequenceDiagram
    participant A as C13 / C03 / C05 / C07
    participant W as C10 Điều phối
    participant G as C11 Kiểm soát
    participant P as C12 Danh mục và Agent
    participant E as Nguồn chính thức
    A->>W: Câu hỏi và tham chiếu tác vụ
    W->>G: Kiểm người, phạm vi, mục đích và quyền tra
    alt Không có quyền
        G-->>W: denied
    else Được phép
        W->>P: PolicyQuery gắn phiên bản và hai mốc thời gian
        P->>P: Tìm bản nội bộ đã phát hành và kiểm điều kiện
        opt Thiếu căn cứ và được phép tra ngoài
            P->>G: Duyệt nguồn và dữ liệu công khai tối thiểu
            G-->>P: Quyền thao tác cụ thể
            P->>E: S09 chỉ đọc theo phạm vi đã cấp
            E-->>P: Văn bản, ngày, nguồn và phiên bản
        end
        P-->>W: PolicyAnswer có giới hạn sử dụng
    end
    W-->>A: Căn cứ hợp lệ hoặc phần cần dừng
```

Khi đã có điều khoản cấu trúc đủ rõ, trả bằng quy tắc. Chỉ đọc sâu hoặc gọi mô hình khi cần diễn giải. Mỗi kết quả gắn phạm vi, phiên bản, điều kiện, ngoại lệ, nguồn và phần chưa rõ. Tách thời điểm áp dụng cho nghiệp vụ khỏi thời điểm hệ thống biết thông tin. Hỏi riêng thủ tục hiện hành nếu khác ngày giao dịch.

| Trạng thái | Xử lý cho phép |
|---|---|
| `resolved` | Có quy định đã phát hành, bộ phân giải chọn đúng phạm vi và hiệu lực. C02 tính lại nếu cần. Vẫn kiểm quyền, chứng từ và điều kiện hành động riêng |
| `candidate` | Có tài liệu liên quan chưa đủ hiệu lực ràng buộc. Dùng để đặt câu hỏi hoặc đề nghị rà soát, chưa dùng làm phí, hạn hoặc quyền đòi |
| `conflict` | Nêu các điều khoản cạnh tranh theo quyền. Dừng phần phụ thuộc, chuyển người có thẩm quyền phân xử |
| `insufficient` | Nêu trường hoặc phụ lục cần bổ sung, người phụ trách và mốc kiểm nội bộ. Không tự giả định hạn đối tác |
| `denied` | Chặn tác vụ ngoài quyền, không tiết lộ tài liệu hoặc dữ liệu bị hạn chế |

Một `PolicyChangeProposal` đi qua kiểm tra nguồn, xem khác biệt, kiểm phạm vi ảnh hưởng, duyệt đúng thẩm quyền và kiểm thử trước khi phát hành. S06 ghi `PublicationReceipt`. C10 đọc biên nhận đã ghi, chỉ kiểm lại hồ sơ và bản nháp chịu tác động. C14 rà hiệu lực tiền lệ liên quan. Giữ phiên bản đã dùng cho báo cáo cũ. Agent không tự xuất bản hoặc tự áp chính sách mới lên giao dịch lịch sử.

### 5.3 Phiên P42 · Một dữ kiện làm thay đổi cả cách xử lý

Trong ca giả lập, ngân hàng đã chuyển đúng bảng kê. Khoản lệch 50.000 đ nằm ở dòng giữ lại K9 của G7. C14 tìm được cả trường hợp giữ đúng lẫn gắn nhầm trước đây tại An. C03 xin điều kiện áp dụng K9 từ C12 và mã kiện gốc từ chứng từ. Nếu chỉ có thông báo công khai về K9, C05 chuẩn bị câu hỏi qua R17. Khi có căn cứ xác nhận K9 hợp lệ, dừng nháp khiếu nại. Nếu xác minh gắn nhầm và C02 xác nhận nghĩa vụ, C05 chỉ trình đúng phần còn mở.

Khi đối tác hứa trả đủ nhưng mới có 30.000 đ được phân bổ đúng, C06 giữ 20.000 đ cho ca sau. C07 chỉ đề nghị sửa mẫu xuất nếu kiểm được cơ chế làm mất mã. C08 đo trên kỳ sau khi thật sự triển khai. C14 lưu kết quả riêng của An, kể cả khi thử thất bại. Không tự áp cho Bình.

## 6. Layer 1 — Understand: Financial Intelligence & Progressive Verification

**Detection và Investigation.** Dựng hai vế so theo từng chặng, phân biệt thời điểm nghiệp vụ, hạn và thời điểm biết. Tách số đã giải thích, nguyên nhân vận hành còn mở và chứng cứ có thể làm thay đổi kết luận. C03 dùng V10 để tìm nguồn và phản chứng. C04 nhận quyết định theo từng mệnh đề.

Financial Intelligence Engine bao gồm các năng lực nội bộ (chưa chọn thuật toán): xác định quyền lợi và thời điểm dự kiến; đối chiếu và liên kết chứng cứ; xác định trạng thái thu tiền, quyết toán, thực nhận, sổ và nghĩa vụ hoàn khách; phát hiện chênh lệch và nguyên nhân; tổng hợp KPI. Engine tạo kết quả cho mọi đơn, kể cả khi chưa đủ dữ liệu để kết luận.

Một finding cần phân biệt **vấn đề**, **tác động tài chính**, **bằng chứng** và **mức xác minh**. Tiền đang về, tiền quá hạn, tiền đã mất, tiền phải hoàn và lỗi sổ không được trình bày như cùng một loại thất thoát.

```mermaid
flowchart TD
    S["C01 và chính sách đã phát hành"] --> D["C02 đối soát"]
    D --> P["Công bố trạng thái kèm phần chưa đủ chứng cứ"]
    P --> Q{"Có VerificationRequired?"}
    Q -->|Không| F["Dùng kết quả đã công bố"]
    Q -->|Có| T{"C10 chọn tuyến hợp lệ"}
    T -->|Có hướng điều tra| A["C03 kiểm chứng từ và chính sách"]
    T -->|Cần người xác minh| H["C04 nhận câu trả lời"]
    A -->|Đề xuất có bằng chứng| D
    A -->|Còn câu hỏi có ích| H
    A -->|Hết hướng hoặc hết ngân sách| U["Giữ chưa giải quyết và giao theo dõi"]
    H -->|Chứng từ mới qua C01| S
    H -->|Xác nhận có phạm vi riêng| D
    H -->|Chưa biết| U
```

**Decision boundary:** AI có thể tự chọn công cụ và hướng điều tra; khi tìm được chứng cứ mới, engine kiểm tra và tính lại. Case chỉ chuyển thành record-backed khi đủ bằng chứng phù hợp. Lời xác nhận của con người được lưu với provenance riêng (`human_confirmed`); nếu chưa đủ căn cứ, vẫn có thể là `unresolved`. Recovery được chuẩn bị yêu cầu bổ sung chứng từ cho case chưa xác minh, nhưng không biến giả thuyết thành yêu cầu truy thu/hoàn tiền chính thức.

**Success metrics:** tỷ lệ workflow có kết quả; độ đúng trên trường hợp có lời giải hoặc được review; tỷ lệ case mơ hồ được giải quyết bằng chứng; số lần hỏi người dùng; false confirmation và tỷ lệ abstain. Không tối ưu tỷ lệ tự xác minh bằng cách ép AI đoán.

## 7. Layer 2 — Resolve: Context-aware Recovery

**Resolution và Tracking.** C05 lập bộ tài liệu phù hợp gồm danh mục chứng từ, bảng phân bổ, câu hỏi xác minh, bản nháp khiếu nại có điều kiện và cách xử lý từng phản hồi. C06 quản lý người nhận, hạn, lời hẹn, số còn mở và bàn giao cho ca sau. Một việc đã gửi vẫn phải theo đến kết quả.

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
    G -->|Thiếu căn cứ| V["Bổ sung hoặc theo dõi"]
    G -->|Đủ căn cứ| H["C11 kiểm chữ ký cần thiết"]
    H -->|Đã duyệt| B["C13 yêu cầu bàn giao riêng qua C10"]
    B --> J{"C11 kiểm lại quyền, bản và chứng cứ"}
    J -->|Hợp lệ| X["C06 ghi bàn giao"]
    J -->|Thay đổi| V
    H -->|Bị trả lại| V
    X --> M[Monitoring]
    M --> E[Engine re-evaluation]
    E -->|Resolved by evidence| C[Verified outcome]
    E -->|Still open| M
```

Resolution Lifecycle quản lý case và các phiên bản plan. Trạng thái logic: detected → proposed → awaiting approval → approved → handed off → monitoring → resolved / reopened; có nhánh rejected, superseded, unresolved và no-action/watch. Không bắt buộc tạo action cho tiền trong hạn. Hành động đã duyệt không đồng nghĩa đã thực hiện; đã gửi hồ sơ không đồng nghĩa đã thu hồi. Nếu chứng cứ mới chỉ xác nhận một phần nghĩa vụ được xử lý, giữ phần còn mở. Khoản thu hồi, khoản chấp nhận mất có căn cứ và tiền hoàn khách là các outcome riêng biệt.

**Success metrics:** độ đúng của phương án và bằng chứng; tỷ lệ hồ sơ sẵn sàng dùng; thời gian/công sức chuẩn bị; hành động sai hoặc trùng; số case có kết quả kiểm chứng. Không ghi nhận tiền dự kiến thu hồi như tiền thực thu.

## 8. Layer 3 — Prevention & Improvement

C07 tìm vấn đề cần phòng ngừa từ chênh lệch, sự cố hoặc lỗ hổng kiểm soát đã quan sát. Giữ liên kết về phát hiện gốc. Dùng cả giao dịch bình thường làm mẫu số và đối chứng. Một cảnh báo của C14 chỉ mở hướng kiểm tra. C05 tiếp tục chịu trách nhiệm phương án cho từng nghĩa vụ đang mở.

```mermaid
flowchart TD
    F["Phát hiện và kết quả có nguồn"] --> G{"Đủ căn cứ và shop có thể tác động?"}
    G -->|Chưa| W["Giữ nguyên hoặc kiểm một giả thuyết"]
    G -->|Có| A["So giữ nguyên với biện pháp khắc phục"]
    A --> S["C08 tính đánh đổi, kiểm phạm vi và mẫu số"]
    S --> U{"Quyết định của chủ"}
    U -->|Hoãn hoặc từ chối| W
    U -->|Thử| P["Kế hoạch và đường cơ sở"]
    P --> R["Xác nhận thực tế áp dụng"]
    R --> M["So kỳ sau, công phát sinh và lỗi mới"]
    M --> V["Giữ, điều chỉnh, quay lại hoặc chưa đủ dữ liệu"]
    V --> K["C14 lưu kết quả có nguồn"]
```

Mỗi merchant vẫn được đánh giá theo kênh. So giữ, đổi, thêm, bỏ hoặc cải thiện quy trình khi phù hợp. Với phương thức ngoài VPBank, nêu dịch vụ gần nhất nếu áp dụng, điều kiện tốt hơn và điều chưa biết. Không lấy giá sandbox gán cho VPBank. Chưa có lý do thay đổi thì giữ nguyên và nêu rõ phạm vi. Phần so kênh bắt buộc không tự sinh một việc cải tiến hoặc yêu cầu truy thu.

Ví dụ, nếu mã đơn bị cắt khi xuất file làm nhiều lần chuyển khoản không ghép được, ưu tiên thử sửa mẫu xuất. Chỉ so QR có tham chiếu khi cửa hàng kiểm soát cách thu và thay đổi có khả năng xử lý đúng nguyên nhân. Đo tỷ lệ phải ghép tay trên giao dịch đủ điều kiện, số ghép sai, thời gian xử lý và phí tăng thêm. Tư vấn kinh doanh chung nằm ngoài phạm vi.

Tiêu chí thiết kế ở PRE-01 đến PRE-03, [C07](../src/backend/prevention/) và [C08](../src/backend/prevention/).

## 9. Shared State — quyền sở hữu và hợp đồng dữ liệu

Shared State cung cấp một nguồn sự thật logic thống nhất cho các component nhưng chia thành các vùng có chủ sở hữu rõ ràng. Không cho agent đọc/ghi trực tiếp tất cả bảng dữ liệu hay sửa trạng thái của component khác.

| State | Nội dung | Component có quyền phát hành |
|---|---|---|
| Source Snapshot | Records chuẩn hóa, chất lượng, phạm vi nguồn, thời điểm | Data Integration |
| Policy · Z2 | Tham chiếu bản chính sách đã phát hành, giữ tách biệt nguồn riêng, biên nhận và tài liệu đề nghị ở C12 | C12 quản lý nội dung, C09 lưu tham chiếu, C11 kiểm quyền và C10 điều phối |
| Financial State & Findings | Quyền lợi, trạng thái tiền, chênh lệch, nghĩa vụ, metrics và evidence trace | Financial Intelligence Engine |
| Verification State | Giả thuyết, đề xuất bằng chứng, câu hỏi, xác nhận và provenance | AI/Human Verification phát hành proposal/decision; Engine phát hành kết luận tài chính |
| Resolution Plan | Phương án và hồ sơ dự thảo theo finding version | Recovery Agent qua cổng validation |
| Resolution State | Case, handoff, monitoring, outcome dựa trên đánh giá engine | Resolution Lifecycle |
| Prevention & Improvement · Z7 | Kịch bản, kế hoạch, đường cơ sở, lựa chọn và lần áp dụng | C07 lập kế hoạch, C08 tính số, C10 ghi nhận lựa chọn và mốc triển khai riêng |
| Merchant Context | Mục tiêu, ràng buộc, ưu tiên, phản hồi | Merchant Experience qua command hợp lệ; AI chỉ đề xuất cập nhật cần xác nhận |
| Approval / Consent / Audit | Người duyệt, phạm vi, phiên bản, thời điểm, quyết định | Trust & Governance |
| Business Memory · Z11 | Hồ sơ doanh nghiệp, quy ước theo cửa hàng, quan sát, giả thuyết, phản ví dụ và kết quả có nguồn | C14 cấp V10 qua C09. Người có tên xác nhận theo quyền. C06 vẫn giữ trách nhiệm về việc đang mở. |

Các trạng thái mang phiên bản và scope. Mỗi plan tham chiếu các phiên bản finding, evidence, chính sách hoặc baseline liên quan. Engine xuất bản kết quả nhất quán; không để component đọc kết quả đang tính dở. Khi dependency thay đổi đáng kể, plan chuyển thành cần kiểm tra lại hoặc superseded; phê duyệt gắn bản cũ không tự áp sang bản mới. Không làm mất lịch sử hoặc giả định cũ.

## 10. Component interaction & orchestration

C10 nhận yêu cầu từ giao diện hoặc sự kiện dữ liệu. Bảng dưới mô tả các sự kiện và lệnh đã có tên trong [sổ đăng ký của C10](../src/backend/orchestrator/events.py), bao gồm cả đường xử lý còn dành trước. Trước khi thử vận hành, cần khép vòng chứng từ mới, ghi trạng thái cùng ý định phát sự kiện, bảo đảm nhắc việc sau khi khởi động lại, kiểm người duyệt theo danh tính và theo dõi kết quả sau khi áp dụng. [Các khoảng cách so với mã nguồn](architecture/judges.md) phải nghiệm thu riêng.

| Event / command | Producer | Consumer / phản ứng |
|---|---|---|
| DataSnapshotReady / ReconcileRequested | Integration / Merchant Experience | Orchestrator gọi Engine. |
| FindingsPublished | Engine | UI cập nhật; đọc verification task đã có trong release và recheck câu hỏi hiện hữu theo scope liên quan (chỉ VerificationRequired mới mở lượt điều tra); mở/cập nhật case hợp lệ; đánh dấu strategy baseline cần xem lại khi liên quan. |
| VerificationRequired | Engine | AI Verification, hoặc chuyển Human Verification nếu không phù hợp. |
| EvidenceProposed / HumanDecisionRecorded | Verification | Engine kiểm tra và đánh giá lại; không ghi thẳng financial truth. |
| FindingChanged | Engine | Lifecycle kiểm tra plan đang dùng; supersede/duyệt lại nếu dependency thay đổi; C07 cập nhật khi liên quan. |
| VerifiedDraftCandidate (command nội bộ, trước commit) | Recovery | Orchestrator gọi Governance validate đúng digest bản nháp; chưa phải event, chưa ghi plan. |
| ResolutionPlanProposed | Recovery (chỉ sau khi validation pass và plan đã commit) | Lifecycle bind đúng plan version + validation ref, tạo phiên bản chờ duyệt; Governance đối chiếu/audit, không chạy gate lần đầu từ event này. |
| ApprovalRecorded | Governance | Lifecycle kiểm tra đủ người duyệt và đúng version trước handoff. |
| RequestHandoff / ReportProgress (command) | Merchant Experience | Lifecycle kiểm quyền, đủ duyệt, version còn hiệu lực rồi mới ghi handoff; báo tiến độ chỉ cập nhật theo dõi, không cấp quyền hay kích lại handoff. |
| HandoffRecorded | Lifecycle (sau gate và commit handoff record) | Theo dõi case; không phải lệnh bàn giao lại. |
| OutcomeEvidenceReceived | Integration (sau intake chứng cứ) | Lifecycle theo dõi; Engine đánh giá lại nếu có chứng cứ mới. |
| OutcomeVerified | Engine | Lifecycle cập nhật kết quả; C07 dùng outcome để tìm cơ hội phòng ngừa. |
| GoalsOrConstraintsChanged | Orchestrator (sau khi commit Merchant Context do Merchant Experience author theo xác nhận của merchant) | C07 tạo lại kịch bản liên quan; không sửa historical baseline. Merchant là người quyết định, không phải producer event. |
| StrategySelected | C10 sau khi ghi lựa chọn của chủ qua C13 | Gắn lựa chọn Z7c với phiên bản kế hoạch và đường cơ sở đã có ở Z7a/Z7b. Chưa được ghi là đã áp dụng |
| KnowledgeUpdated | C14 sau khi ghi Z11 | Làm mới ngữ cảnh và loại bản lưu tạm bị ảnh hưởng. Kiểm lại khi đọc, trình ký và bàn giao. Không tự lập kế hoạch, ký hoặc thực hiện lại. |
| ConfirmKnowledge / RejectKnowledge / AddBusinessNote / EscalateAlert (command) | Merchant Experience | Governance kiểm quyền theo vai trò; Business Knowledge commit. AI không gửi được command này. |
| NewMonitoringData | Integration | Orchestrator pin đủ refs (lựa chọn, rollout, release sau triển khai) rồi chạy so sánh kết quả khi có dữ liệu đủ. |

**Consistency rules:** retry cùng một tác vụ không nhân đôi case, action hay approval; cập nhật đồng thời phải kiểm tra version; không kích hoạt vòng điều tra vô hạn; lỗi hoặc timeout của AI không làm mất kết quả tài chính đã công bố. Kết quả cũ còn dùng được phải hiện rõ thời điểm; không được duyệt plan lỗi thời. Orchestrator không suy luận lại nghiệp vụ hay tự ghi approval.

### Hợp đồng bổ sung của bản đích 1.4

Hai thao tác với C12 là gọi nội bộ và đọc lại biên nhận. Lệnh ghi nhận triển khai cần bổ sung trước khi thử đo hiệu quả. Cả ba chưa thuộc sổ đăng ký ở trên.

| Hợp đồng | Bên khởi tạo | Trách nhiệm |
|---|---|---|
| PolicyQuery → PolicyAnswer | Người dùng qua C13 hoặc C03, C05, C07 qua C10 và C11 | Hợp đồng gọi nội bộ với C12, có kiểm quyền và phạm vi. Không phát sự kiện tài chính từ lời trả lời |
| PublicationReceipt | C12 sau khi phát hành chính sách | C10 đọc lại đúng tham chiếu, kiểm phụ thuộc và hiệu lực. Không bổ sung sự kiện mặc định hoặc tự gọi lại toàn bộ Agent |
| RecordRollout | Người có quyền qua C13 và C10 | Ghi mốc triển khai thực tế riêng, sau đó mới đủ điều kiện xem xét phép đo sau triển khai |

## 11. Trust & Governance — ranh giới quyền hạn

| Decision | Code | AI | Human |
|---|---|---|---|
| Số tiền, hạn, nghĩa vụ, kết luận tài chính | Xác nhận từ dữ liệu/chính sách | Điều tra và đề xuất bằng chứng | Bổ sung/xác nhận thông tin có provenance |
| Phương án Recovery | Xác định hành động hợp lệ, số tiền, điều kiện và kiểm chứng | Lựa chọn, so sánh, lập hồ sơ phù hợp | Chọn, sửa đề xuất trong giới hạn và duyệt |
| Biện pháp phòng ngừa | C08 so sánh, kiểm ràng buộc | C07 đề nghị thử hoặc giữ nguyên | Chủ quyết định, người phụ trách xác nhận đã áp dụng |
| Phê duyệt, consent | Kiểm quyền, điều kiện, phiên bản, audit | Không có quyền | Người có danh tính thực hiện |
| Thực thi tiền, sổ, claim | Không cung cấp quyền thực thi trong MVP | Không được thực thi | Thực hiện bên ngoài Finora sau khi đủ duyệt |

**Hai checkpoint khác nhau:** Human Verification xác nhận điều hệ thống chưa biết; Human Approval cho phép một hành động cụ thể. Xác minh không thay thế phê duyệt và phê duyệt không chứng minh kết luận tài chính đúng.

**Kiểm soát phê duyệt.** Dùng duy nhất C11 §4 S03 để xác định hành động, nhóm không tách được, số tiền xét duyệt và số người ký độc lập. Kiểm cả danh tính cá nhân khi người dùng có nhiều tài khoản. Theo dõi không tạo chữ ký giả. Chọn chiến lược không cho phép bàn giao hành động tài chính. MVP giữ khóa thực hiện chiến lược có kiểm soát và chỉ nhận xác nhận triển khai bên ngoài.

Governance kiểm tra tenant scope ở UI/API, truy vấn, tool, lưu trữ và export; che/minimize PII trước prompt, log và video; ghi audit liên kết finding → evidence → plan → approvers → outcome; ghi consent theo mục đích trước khi sử dụng doanh thu đã xác minh cho mục đích khác. MVP chỉ ghi nhận consent, không cấp tín dụng hoặc tự chia sẻ dữ liệu. Việc thu hồi consent chặn các sử dụng tiếp theo thuộc phạm vi hệ thống. Agent không được tự mở rộng quyền hoặc gọi công cụ thực thi bên ngoài.

## 12. Meaningful AI — shared agent principles

Bốn vai trò AI dùng chung nguyên tắc làm việc có giới hạn. C03, C05 và C07 chịu trách nhiệm ba quyết định nghiệp vụ. Policy Agent trong C12 là chuyên gia tra cứu dùng chung. Không yêu cầu gọi đủ bốn mô hình cho mỗi giao dịch.

Đọc [đặc tả prompt và công cụ](submission/prompt-engineering.md) để xem kỹ năng có phiên bản, công cụ được phép, bộ nhớ riêng, quyền đọc và ghi, xử lý khi mất quyền giữa lượt và cách đo theo từng quyết định. [Bảng kiểm tình huống biên](../README.md#testing) liên kết ca thử với thao tác an toàn và cách tiếp tục.

| AI component | Mục tiêu tự chủ | Điều kiện kết thúc an toàn | Baseline để kiểm chứng |
|---|---|---|---|
| AI Verification | Tìm chứng cứ phân biệt các giả thuyết, giảm câu hỏi thủ công | Đủ bằng chứng qua engine; không thể điều tra thêm; hết budget; hỏi người dùng | Matching cố định và manual-review queue |
| Recovery | Tìm phương án phù hợp bối cảnh và chuẩn bị hồ sơ có căn cứ | Plan hợp lệ; cần thông tin thêm; không có hành động phù hợp; hết budget | Rule-to-action + template |
| Prevention & Improvement | Chọn biện pháp ngăn cơ chế gây lỗi tái diễn | Kế hoạch có căn cứ, giữ nguyên hay chờ đo | Khuyến nghị cố định theo kênh |
| Policy Agent | Tìm, diễn giải và đối chiếu căn cứ khi danh mục chưa trả lời đủ | Trả kết quả có nguồn, chuyển người duyệt hoặc dừng phần ngoài quyền | Bộ phân giải đã có cùng người tra tài liệu thủ công |

Các component AI chỉ sử dụng công cụ giới hạn theo mục tiêu, scope và quyền; có giới hạn số vòng/thời gian/chi phí xác định ở Component Design. Outputs có cấu trúc và được kiểm tra cả ý nghĩa chứng cứ, số liệu, quyền và ràng buộc. Ghi trace công cụ, evidence, lý do dừng và nguồn kết quả; không yêu cầu xuất chuỗi suy luận nội bộ của mô hình. Fallback được gắn nhãn rõ: review thủ công, phương án mẫu hoặc khuyến nghị tất định; không giả mạo AI live.

## 13. Feedback loop — Observe → Evaluate → Adapt

```mermaid
flowchart LR
    A[Understand: financial truth] --> B[Resolve: current problem]
    A --> C["C07 · Cải tiến vận hành"]
    B -->|Case history and verified outcomes| C
    B --> E[Merchant action outside Finora]
    C --> E
    E -->|New source records and feedback| D[Integration and monitoring]
    D --> A
```

Có hai vòng phản hồi nghiệp vụ, không phải vòng tự huấn luyện mô hình:

- **Recovery loop:** sau handoff, merchant có thể báo đã xử lý; khi có dữ liệu mới, Engine kiểm chứng nghĩa vụ còn lại. Lifecycle cập nhật outcome, nhắc hoặc mở lại case nếu vấn đề chưa được giải quyết.
- **Prevention & Improvement.** Khi chọn thử, gắn quyết định với đường cơ sở và giả định đã có. Chỉ đo sau khi nhận xác nhận triển khai và dữ liệu đủ điều kiện so sánh. Không có dữ liệu mới thì giữ trạng thái chưa đo được.

[C14 Business Memory](../src/backend/knowledge/) hỗ trợ cả hai vòng. Trước khi hỏi, C03 kiểm các tiền lệ và phản ví dụ. Khi soạn, C05 tìm quy trình phù hợp và đối chiếu việc đang mở ở C06. Khi thử phòng ngừa, C07 xem cả các biện pháp từng thất bại. V10 được lọc theo merchant, điểm bán đã xác thực nếu có, vai trò, mục đích, hiệu lực và mốc biết. C03, C05 và C07 ghi phiên bản mục đã dùng. C12 không đọc V10 trực tiếp. Khi cần, C10 chỉ chuyển phần ngữ cảnh tối thiểu đã được C11 cho phép và tách riêng khỏi mọi truy vấn công khai. Đầu ra của Agent không tự thành bằng chứng hay quy tắc áp dụng lần sau.

## 14. Extensibility — stable core & extension points

| Chiều mở rộng | Extension point | Ranh giới cần giữ ổn định |
|---|---|---|
| Thêm POS, marketplace, bank, provider | Data Adapter + source semantics/policy | Provenance, normalized domain contracts, scope |
| Đổi hợp đồng, cutoff, SLA | Versioned Business Policy | Financial invariants và temporal semantics |
| Loại bất thường mới | Detection Capability | Finding, evidence, obligation và uncertainty contracts; mở domain nếu nghiệp vụ mới đòi hỏi |
| Công cụ điều tra mới | AI Verification Tool | Read scope, proposal contract, engine validation |
| Phương án xử lý mới | Recovery Capability | Action plan, policy, approval và lifecycle |
| Chiến lược mới | C07 và C08 | Goals, constraints, scenario, assumptions và plan contracts |
| Mô hình AI mới | AI Gateway / Model Interface | Tool permissions, structured outputs, verifier và eval |
| Người phụ trách/kiểm soát mới | Governance Policy | Identity, scope, independent approval và audit |

MVP chỉ cần các interface rõ ràng và dependency phù hợp, không cần xây plugin framework tổng quát. Khả năng mở rộng được chứng minh bằng thay một input adapter, thêm một policy hoặc capability độc lập và chạy regression; không tuyên bố mọi nghiệp vụ ngoài đời chỉ cần thay adapter. Production cần xác minh quyền truy cập dữ liệu, ý nghĩa nghiệp vụ nguồn, security và thử nghiệm merchant.

## 15. Merchant Experience — hai UI người dùng

| UI | Người dùng | Câu hỏi cần trả lời | Nội dung chính | Năng lực sử dụng |
|---|---|---|---|---|
| **Không gian kế toán** | Kế toán | Lệch gì, phải hỏi ai, vụ tương tự từng xử lý thế nào? | Hàng việc, chứng từ, bảng phân bổ, nháp, phản hồi, ký và bàn giao | Detection, Investigation, Resolution, Tracking, Business Memory |
| **Màn chủ doanh nghiệp** | Chủ | Khoản nào cần quyết, việc nào chưa xong, làm gì để ít tái diễn? | Tiền theo cửa hàng, người phụ trách, duyệt, cải thiện quy trình, so kênh khi thích hợp, consent | Detection, Resolution, Tracking, Prevention & Improvement, Business Memory |

Hai UI dùng chung trạng thái đã công bố, cùng mốc dữ liệu và cùng nguồn số; khác nhau ở projection, thứ tự và quyền (C13 §1.4). Câu hỏi xác minh dùng ngôn ngữ dễ hiểu và có lựa chọn "không biết". Màn chủ không là màn đối soát; chi tiết kế toán chỉ mở khi bấm. Cài đặt quyền duyệt, consent và màn duyệt theo hành động là luồng hỗ trợ, không phải UI thứ ba. Không có Bank Console.

## 16. Phạm vi MVP vận hành và xử lý khi thiếu dữ liệu

Đây là phạm vi mới để thử song song tại cửa hàng. Bản dự thi dùng dữ liệu giả lập và kết quả mô phỏng riêng. [Kịch bản mở ca, nhập lại dữ liệu, đổi quyền, xử lý sự cố và điều kiện dừng](brd/brd.md) là phần bắt buộc trước khi thử bằng dữ liệu thật.

| Năng lực | MVP thử vận hành cần đạt | Mở rộng sau thử |
|---|---|---|
| Detection | Nhận tệp theo kỳ, kiểm đủ nguồn, nhập lặp hoặc thay thế, đối chiếu một lần thu và một lô nhiều đơn | Thêm kết nối tự động |
| Investigation | Mở chứng cứ, đọc phản chứng, yêu cầu xác minh có người phụ trách, tính lại khi nhận phản hồi | Thêm nguồn và loại chứng từ |
| Resolution | Gói xử lý cho đơn hủy hoặc nghi thu trùng và lô bị khấu trừ. Điều kiện bắt buộc kiểm trước duyệt | Bổ sung mẫu và tuyến đối tác |
| Tracking | Mốc thời gian thực, nhận bù một phần, đổi ca, thu hồi quyền người nghỉ, biên nhận ngoài, đối chiếu sổ và mở lại | Tích hợp trực tiếp thông báo theo quyền |
| Prevention & Improvement | Một biện pháp có căn cứ, ghi nhận áp dụng, đo kỳ sau nếu đủ. Giữ phần so kênh và VPBank theo đề | Đo dài hạn qua nhiều cửa hàng |
| Business Memory | Ngữ cảnh đúng đơn vị, sửa và rút, truy lại tiền lệ, kiểm điểm bán khi có liên kết | Mở rộng theo chuỗi có phân cấp đã xác nhận |
| Policy Intelligence | Tra nội bộ, đọc tài liệu được phép, một tuyến nguồn công khai có kiểm soát, chuyển duyệt và phát hành có phiên bản | Giám sát định kỳ nhiều nguồn |
| Governance và hai giao diện | Danh tính thật, phân quyền, nhật ký, tách môi trường, ngừng an toàn, kiểm phục hồi và tác nghiệp thủ công khi mất kết nối | Mở rộng tích hợp sau nghiệm thu |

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
| §6.2 Recommend, customer money first | C05–C08, C11, Recovery và Prevention & Improvement |
| §6.3 VPBank alternative | C07–C08, Merchant Experience |
| §6.4 Human approval, audit, consent, privacy | C11 xuyên suốt, C06, C13 |
| §7 Demo | End-to-end ba lớp theo tình huống thích hợp; không ép mọi case phải gọi AI hoặc có hành động |
| Part C Meaningful AI, UX, feasibility, reliability | Progressive verification, context-aware Recovery, adaptive Prevention & Improvement, governance, benchmark và scope |

**Từ thiết kế sang nghiệm thu.** Dùng đặc tả L2 để kiểm hợp đồng và [ma trận thử vận hành](brd/brd.md#use-cases) để kiểm kết quả. Cùng một bộ hồ sơ phải chạy được khi tắt mô hình, khi từ chối tra nguồn ngoài, khi thiếu căn cứ và khi có bản chính sách thay thế. Ghi cả trường hợp xử lý chậm hơn hoặc phát sinh thêm thao tác.

## 19. Kết luận và nguồn

Kiến trúc 1.4 giữ hai người dùng chính và 14 component. C02 xác lập số tiền. C12 kiểm điều khoản, C14 giữ kinh nghiệm và C11 kiểm quyền. Ba Agent nghiệp vụ sử dụng đúng nguồn để điều tra, chuẩn bị xử lý và ngăn tái diễn. Policy Agent hỗ trợ làm rõ căn cứ theo yêu cầu. Việc mở rộng triển khai phụ thuộc kết quả thử trên quy trình thực tế.

**Nguồn tham chiếu nội bộ:**
- `H4B S1_Round 2_Topic 2_Case.pdf`: §2–5 (bài toán, người dùng, dữ liệu, phương pháp); §6–7 (MVP, bảo vệ, demo); §8–9 và Part C (deliverables, rubric); Appendix A (payout binding), Appendix C (banking practice). Clarifications log chính thức chưa được cung cấp; cần kiểm tra trước khi nộp.
- `finora-architecture-v5.md`: §1–4 (problem, invariants, domain, architecture), §9–12 (AI, strategy, governance, UX), §14–17 (validation, sandbox, delivery và open decisions).
- `FOR_TEAMS.md`, `reconciliation-rules.md`, `data-dictionary.md`, `worked_examples.md`, `vpbank-merchant-services-snapshot.md`, `practice_t2_payouts.csv`: nguồn policy/acceptance sandbox, không phải nghiên cứu thị trường.
- Các quyết định Merchant-centric, ba lớp năng lực, AI Verification tách riêng về mặt trách nhiệm, Bank Console ngoài MVP và feedback loop được chốt theo trao đổi thiết kế với đội trong cuộc trò chuyện.
