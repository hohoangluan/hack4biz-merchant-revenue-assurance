# Finora · Kiến trúc v2 cho production

**17/12/2026 · Đích production, đã triển khai một phần ngày 19/12.** Thay cách tổ chức 14 component C01–C14 bằng **6 trụ giá trị trên lớp nền**, gộp còn **10 module**, lưu trữ thống nhất trên PostgreSQL và chạy nền mọi việc gọi AI. Kế thừa toàn bộ bất biến nghiệp vụ của [kiến trúc 1.4](../finora-system-overview.md) và [bản gộp 16/12](finora-final-architecture.md). Brief quyết định: [00-brief](../plans/2026-12-17-architecture-v2/00-brief.md). Ba mục cần chủ dự án chốt nằm ở [§12](#decisions-open).

**Bổ sung ngày 19/12.** Bản thi có [bốn bước trên hai lớp nền](judges.md) và [ba dịch vụ HTTP](implementation-map.md). Sáu trụ dưới đây mô tả giá trị khi vận hành lâu dài. Việc theo dõi thuộc bước Thu hồi, còn trí nhớ hỗ trợ xuyên suốt. Mười module là ranh giới sở hữu dữ liệu bên trong cùng ứng dụng. Đã tích hợp phần nghiệp vụ của F2, M2, M3, F3, F1 và E1 trong [ba dịch vụ hiện có](implementation-map.md#policy-now). Các sơ đồ hạ tầng bên dưới là mục tiêu chuyển đổi. Xem [phân quyền theo cửa hàng](#store-access), [phân loại Policy](#policy-scope), [theo dõi đơn và phát hiện bất thường](#monitor) và [điều kiện chuyển đổi](#migration).

> **Thứ Hai, kế toán của một chuỗi 3 cửa hàng mở Finora lúc 8 giờ.** Sao kê VPBank đến 23:59 hôm qua đã tự nhập. Bảng kê GHN của tuần trước về lúc 6 giờ. Finora đã đối soát xong trong đêm: 2 khoản tiền khách phải hoàn, 1 lô COD thiếu 50.000 đ, 14 khoản đang về đúng hạn. Lô COD đã có sẵn dòng khấu trừ, điều khoản hợp đồng GHN đúng phiên bản và lần trước cửa hàng xử lý thế nào. Kế toán mở hồ sơ trong dưới nửa giây vì không có lời gọi AI nào nằm trên đường mở màn hình.

**Bất biến giữ nguyên.** Code xác lập tiền. AI đề xuất, engine kiểm. Người có tên duyệt và thực hiện ngoài Finora. Tri thức là ngữ cảnh, không phải bằng chứng. Tiền khách ưu tiên. Thiếu dữ liệu không bằng 0.

[Thay đổi](#changes) · [Bản đồ](#map) · [Module](#modules) · [Lưu trữ](#storage) · [Sự kiện](#events) · [Agent](#agents) · [Bảo mật](#security) · [Vận hành](#ops) · [Dataset](#datasets) · [Chuyển đổi](#migration) · [Quyết định](#decisions)

<a id="changes"></a>

## 1. Thay đổi so với 1.4

| Khía cạnh | 1.4 | v2 |
|---|---|---|
| Trục thiết kế | 14 component theo ba lớp Understand / Resolve / Prevention | 6 trụ giá trị người dùng + 5 lớp nền |
| Số đơn vị sở hữu dữ liệu | 14 component, 11 vùng Z1–Z11 | 10 module, schema theo chủ sở hữu |
| Tri thức doanh nghiệp | Tách giữa C14 (Z11), Merchant Context (Z8 do C13 author) và tùy chọn trên UI | Một module **M5 Business Knowledge** |
| Kết quả xử lý | C05 ghi Z5, C06 ghi Z6, hai lần ghi + outbox | Một aggregate `Case` trong **M3**, một transaction |
| Lưu trữ | SQLite sau dịch vụ HTTP :8100 | PostgreSQL, schema theo module, RLS, outbox cùng transaction, object storage cho tệp |
| Chạy việc | Mốc 17/12 trước tối ưu khởi động, nhiều tác vụ đồng bộ | `api` stateless + `worker` chạy nền mọi việc dài và mọi lời gọi AI |
| Màn hình | Đọc nhiều artifact mỗi request (queue 21 lượt) | Read model theo màn, một truy vấn |
| Dataset | Gói BTC là nguồn demo mặc định | Mọi bộ dữ liệu là fixture kiểm thử có manifest |

<a id="map"></a>

## 2. Bản đồ hệ thống

### 2.1 Sáu trụ trên lớp nền

```
        Detection │ Investigation │ Resolution │ Tracking │ Prevention & Improvement │ Business Memory
           M1     │      M2       │         M3          │            M4             │       M5
───────────────────────────────────────────────────────────────────────────────────────────────
Lớp nền:  F1 Data Platform · F2 Policy & Grounding · F3 Trust · F4 Agent & Workflow Runtime · E1 Experience
```

| Module | Gộp từ | Trụ / lớp | Package |
|---|---|---|---|
| M1 Reconciliation | C02 | Detection | `reconciliation` |
| M2 Investigation | C03 + C04 | Investigation | `investigation` |
| M3 Case Resolution | C05 + C06 | Resolution + Tracking | `cases` |
| M4 Improvement | C07 (gồm các phép so sánh trước đây ở C08) | Prevention & Improvement | `improvement` |
| M5 Business Knowledge | C14 + Z8 + hồ sơ + tùy chọn | Business Memory | `knowledge` |
| F1 Data Platform | C01 + C09 | Data | `data` |
| F2 Policy & Grounding | C12 | Grounding | `policy` |
| F3 Trust | C11 | Trust | `trust` |
| F4 Agent & Workflow Runtime | C10 + runner + AI gateway | Orchestration | `runtime` |
| E1 Experience | C13 phần trình bày | Experience (biên) | `experience`, `src/frontend` |

**Ba thứ không gộp và lý do.** M1 tính tiền tất định, không trộn với AI. F3 cấp quyền, không module nào tự cấp quyền cho mình. F2 quản lý căn cứ theo phạm vi và quy trình phát hành. Chỉ bản công khai được chia sẻ. M5 giữ kinh nghiệm riêng của từng doanh nghiệp.

**Vì sao E1 không gộp vào M5.** E1 không giữ trạng thái nghiệp vụ, scale theo lượng người dùng và đứng ở biên. Agent đọc tri thức mà không đi qua UI. Phần "hiểu biết về doanh nghiệp" từng nằm ở C13/Z8 nay thuộc hẳn M5. Lệnh sửa bối cảnh, tùy chọn, ghi chú từ UI đều đi vào M5.

### 2.2 Container

```mermaid
flowchart LR
    ACC["Kế toán"] --> WEB
    OWN["Chủ doanh nghiệp"] --> WEB
    WEB["web · UI tĩnh"] -->|HTTPS JSON| API["api · modular monolith<br/>BFF + lệnh"]
    API -->|SQL, RLS| PG[("PostgreSQL<br/>schema theo module")]
    API -->|URL ký| OBJ[("Object storage<br/>tệp gốc theo sha256")]
    API -->|job| PG
    WRK["worker · đối soát, Agent,<br/>nhập liệu, lịch, read model"] -->|SQL| PG
    WRK --> OBJ
    WRK -->|AI gateway, egress allowlist| LLM["Nhà cung cấp mô hình"]
    WRK -->|S09, mạng ra riêng| SRC["Nguồn chính thức<br/>Công báo, đối tác"]
    BANK["Ngân hàng, cổng TT, sàn,<br/>hãng VC, OMS, phần mềm KT"] -->|tệp hoặc API| WRK
    IDP["Nhà cung cấp danh tính OIDC"] --> API
```

Finora chỉ **nhận** dữ liệu từ đối tác. Không có đường ghi ra ngân hàng, sàn hay sổ kế toán. Bàn giao là gói hồ sơ cho người có quyền thực hiện ở kênh chính thức.

<a id="modules"></a>

## 3. Đặc tả module

Mỗi module mô tả phần mình sở hữu gì, nhận gì, phát gì, không được làm gì. Tên bảng là logic, chốt ở L2 v2.

### M1 Reconciliation · Detection

**Câu hỏi:** tiền chênh ở đâu, khi nào, bao nhiêu, của ai?

| Mục | Nội dung |
|---|---|
| Sở hữu | `release` (bản phát hành tài chính bất biến theo kỳ), `money_path` (đơn → lần thu → phiên quyết toán → báo có → sổ), `finding`, `obligation`, `evidence_trace`, `batch_check` |
| Nhận | Lô nguồn đã chuẩn hóa từ F1, bản chính sách đã phát hành từ F2 (qua bộ phân giải S03), đề xuất bằng chứng từ M2 |
| Phát | `ReleasePublished`, `ObligationChanged`, `VerificationRequested`, `OutcomeVerified` |
| Không làm | Gọi AI, gọi mạng ngoài, đọc tri thức M5, tự sửa dữ liệu nguồn |

**Nghiệp vụ phải đúng.**
- **Ba số cấp lô**: tổng chi tiết, tiêu đề lô, báo có ngân hàng có dấu. Lệch chưa giải thích thì giữ chênh ở lô, không chia tùy tiện cho đơn.
- **Tiền khách**: trả nhiều phần, thu vượt, thu trùng, hoàn một phần, hoàn bị đảo. Mỗi lần thu và lần hoàn có trạng thái riêng.
- **Thời gian**: ngày kinh doanh, thời điểm sự kiện, hạn theo hợp đồng (lịch làm việc, giờ chốt, múi giờ), lúc phát hiện, mốc dữ liệu đầy đủ.
- **Phân loại nghĩa vụ**: phải hoàn khách, phải thu đối tác, đang trong hạn, lỗi sổ, thiếu nguồn, chưa rõ. Không bù trừ giữa hai bên hưởng khác nhau.
- Kết quả chạy lại cùng đầu vào phải giống hệt (tất định, có `engine_version`).

### M2 Investigation · Investigation

**Câu hỏi:** vì sao lệch, đã chứng minh được gì, còn thiếu gì?

| Mục | Nội dung |
|---|---|
| Sở hữu | Aggregate `investigation`: giả thuyết, bằng chứng đề xuất, phản chứng, câu hỏi (`question`), câu trả lời có nguồn (`attestation`), kết luận |
| Nhận | `VerificationRequested` từ M1. Ngữ cảnh đã lọc từ M5. Căn cứ từ F2 qua F4 |
| Phát | `EvidenceProposed` (M1 kiểm và tính lại), `QuestionRaised`, `AnswerRecorded`, `InvestigationConcluded` |
| Agent | Investigation Agent: `locate_evidence_gap`, `test_alternatives`, `prepare_verification` |
| Không làm | Sửa số tiền, coi lời kể là chứng từ, coi tiền lệ là bằng chứng |

**Hỏi Policy trước khi kết luận.** M2 gửi giả thuyết và chứng cứ qua F4. F2 trả mốc nghiệp vụ, ngoại lệ và phép thử có thể bác từng giả thuyết. M2 tìm chứng từ rồi đối chiếu. M3 hỏi lại về hành động được phép, dùng cùng phiên nếu còn hợp lệ. [Hai hợp đồng nghiệp vụ](../components-v2/f2-policy-grounding.md#two-consumers) dùng chung giao diện Policy. Không Agent nào trong hai bên này tự đọc kho quy định.

**Hỏi ít.** Một câu hỏi chỉ được tạo khi câu trả lời đổi được nhánh xử lý. Gộp theo khóa `(tenant, merchant, loại thông tin, nguồn cần lấy, kỳ, người trả lời)`. Mười hai đơn thiếu cùng bảng kê GHN là một câu hỏi. Hai khoản hoàn cùng mệnh giá khác mã giao dịch là hai câu hỏi. Câu trả lời còn hiệu lực không hỏi lại. Mọi câu hỏi có lựa chọn "chưa biết" và "chuyển người khác".

### M3 Case Resolution · Resolution + Tracking

**Câu hỏi:** làm gì bây giờ, với ai, bằng hồ sơ nào? Ai đang giữ, khi nào thật sự xong?

| Mục | Nội dung |
|---|---|
| Sở hữu | Aggregate `case`: các nghĩa vụ liên quan (tham chiếu M1), `plan` có phiên bản, `pack` (bảng phân bổ, danh mục chứng từ, nháp), `handoff`, `commitment` (hẹn khách, hạn đối tác, nhắc nội bộ), `follow_up`, `outcome` theo từng nghĩa vụ |
| Nhận | `ObligationChanged`, `InvestigationConcluded`, `resolution_paths[]` từ F2, quyết định duyệt từ F3, chứng từ kết quả qua F1 → M1 |
| Phát | `CaseOpened`, `PlanProposed`, `HandoffRecorded`, `FollowUpDue`, `CaseResolved`, `CaseReopened` |
| Agent | Recovery Agent: `select_next_action`, `assemble_case_pack`, `plan_response_branches` |
| Không làm | Gửi hồ sơ, chi tiền, sửa sổ, đánh dấu đã thu khi M1 chưa xác nhận tiền về |

**Vòng đời.** `open → planned → awaiting_approval → approved → handed_off → monitoring → resolved | reopened`, nhánh `watch` (đang trong hạn), `blocked` (thiếu căn cứ, có người nhận và ngày xem lại), `superseded`. **Không có trạng thái "không cần làm gì" cho ca chưa có quy trình.** Ca đó là `blocked` với lý do.

**Thứ tự quyết định.** F4 gắn báo cáo M2 và `resolution_paths[]` của F2 **trước** khi Recovery lọc. Lọc theo điều kiện trước, xếp hạng sau. Trước khi dùng lại nháp, kiểm lại số còn mở với M1. Bù một phần thì giữ phần còn lại.

### M4 Improvement · Prevention & Improvement

**Quyết định ngày 20/12.** Bỏ khối Strategy & Simulation độc lập. Khuyến nghị kênh, đối chiếu báo giá VPBank và kiểm lại kết quả dùng chung dữ liệu, quyền và vòng đời phương án trong M4. Phép tính nằm trong `prevention`. C02 giữ số quan sát, mô hình chỉ diễn giải. Giao diện chủ bỏ các máy tính giả định phí và tăng doanh thu. Phân tích độ nhạy của dự án ngân hàng ở mô hình tài chính vẫn tách riêng.

**Câu hỏi:** cần đổi gì để kỳ sau ít lỗi hơn, và đổi rồi có hiệu quả thật không?

| Mục | Nội dung |
|---|---|
| Sở hữu | `opportunity` (cơ chế gây lỗi, sự cố gốc, mẫu số), `scenario` (giữ nguyên, sửa nhỏ, đổi kênh, so VPBank), `decision` của chủ, `rollout`, `measurement` |
| Nhận | `CaseResolved`, `ReleasePublished` (mẫu số), bối cảnh chủ và các lần thử trước từ M5, `PolicyPublished` hoặc `PolicyWithdrawn` từ F2 |
| Phát | `OpportunityFound`, `TrialSelected`, `RolloutRecorded`, `TrialMeasured` |
| Agent | Prevention & Improvement Agent: `test_recurrence`, `design_small_trial`, `review_trial` |
| Không làm | Gọi mô phỏng là hiệu quả thật, đo trước khi có `RolloutRecorded`, tư vấn kinh doanh chung |

### M5 Business Knowledge · Business Memory

**Câu hỏi:** cửa hàng này vận hành thế nào, mục tiêu của chủ là gì, lần trước xử lý ra sao, cách nào từng hiệu quả?

| Mục | Nội dung |
|---|---|
| Sở hữu | `business_profile` (pháp nhân, cửa hàng, kênh, phương thức, đối tác, tài khoản nhận đã che, kỳ quyết toán), `owner_context` (mục tiêu, ràng buộc theo kênh, lý do bác, thời hạn), `convention` (quy ước xử lý đã xác nhận), `precedent` (ca đã xử lý, cả thất bại), `observation`, `preference` (theo người, theo cửa hàng), `handover_doc` |
| Nhận | Sự kiện đã commit của M1–M4, lệnh từ E1 (sửa bối cảnh, ghi chú, xác nhận, bác) |
| Phát | `KnowledgeChanged` (confirmed / suspended / retired), `ContextChanged` |
| Cấp | `KnowledgeView` theo tác vụ: lọc theo tenant, merchant, điểm bán đã xác thực, vai trò, mục đích, hiệu lực, mốc biết **trước** khi xếp hạng. Được phép trả rỗng |
| Không làm | Cấp quyền, sửa số, tự nâng giả thuyết AI thành quy ước, đưa dữ liệu doanh nghiệp này sang doanh nghiệp khác |

**Học trong lúc làm.** Quan sát sự kiện nghiệp vụ, không ghi mọi thao tác. Khi có dấu hiệu dùng lại, đề nghị lưu với phạm vi, bước, ngoại lệ, nguồn điền sẵn. Người có tên xác nhận một lần. Gặp phản ví dụ thì `suspended`. Điều khoản F2 đổi thì quy ước phụ thuộc bị `suspended` tự động. Đổi kế toán thì người mới nhận việc mở (từ M3) cùng quy ước đã xác nhận (từ M5).

### F1 Data Platform · nền Data

| Mục | Nội dung |
|---|---|
| Sở hữu | `source` (khai báo nguồn và ngữ nghĩa), `ingest_batch` (biên nhận, sha256, khoảng thời gian, độ phủ), `raw_document` (metadata, con trỏ object storage), `normalized_record`, outbox relay, audit storage |
| Adapter | Sao kê ngân hàng (tệp Excel/CSV của ngân hàng, API ngân hàng khi có), cổng thanh toán, sàn TMĐT, hãng vận chuyển (bảng kê COD), OMS/POS, phần mềm kế toán (sổ), tệp gói fixture (`csv_package`) |
| Phát | `SourceBatchIngested`, `SourceBatchSuperseded`, `SourceGapDetected` |
| Quy tắc | Tệp trùng trả lại biên nhận cũ. Tệp sửa có phiên bản mới, giữ bản cũ, chỉ tính lại phần bị ảnh hưởng. Không kết luận mất tiền |

<a id="policy-scope"></a>

### F2 Policy & Grounding · nền Grounding

**[Policy Agent xây dựng hai kho nguồn](../components-v2/f2-policy-grounding.md#source-building)** từ tài liệu riêng (PDF có chữ hoặc OCR trang scan) và nguồn công khai có giám sát. Người có quyền thẩm định trước phát hành.

**Một bộ phân giải, hai nguồn.** Internal Policy trả lời ai cần làm gì trong nội bộ và khi nào chuyển cấp. External Policy trả lời điều khoản nào của bên ngoài áp dụng. Hợp đồng riêng là nguồn bên ngoài chỉ đúng cho bên ký. S09 chỉ tra văn bản công khai. Mọi kết quả áp vào hồ sơ đều riêng theo doanh nghiệp. Xem [thiết kế F2, quy tắc xung đột và ca kiểm thử](../components-v2/f2-policy-grounding.md).

| Câu hỏi khi sàn trừ 15.000 đ | Chủ quyết định |
|---|---|
| Có bị trừ thật và chênh bao nhiêu? | M1 đối chiếu bảng kê. M2 kiểm chứng mốc giao hoặc bàn giao |
| Còn quyền phản đối không? | F2 xét hợp đồng và thủ tục đúng kỳ. Thiếu mốc thì yêu cầu chứng từ ngay, giữ trống hạn ngoài |
| Giao ai, nhắc khi nào? | M3 dùng quy trình nội bộ đã ban hành qua F2. M5 gợi ý nơi tìm chứng từ. F3 quyết định quyền, người duyệt và consent |

| Mục | Nội dung |
|---|---|
| Sở hữu | `policy_source` (đơn vị ban hành, URL được duyệt, lịch kiểm), `policy_document@version` (sha256, ngày ban hành, hiệu lực, dự thảo hay chính thức), `clause` (điều khoản, đối tượng, ngoại lệ, quan hệ sửa đổi), `contract` riêng theo tenant, `resolution_path`, `capability` (hành động hợp lệ), `publication_receipt` |
| Kỹ năng | S03 phân giải tất định (M1 dùng). S08 Policy Agent. S09 đọc nguồn chính thức trong lượt cách ly. S10 so thay đổi |
| Phát | `PolicyChangeDetected`, `PolicyPublished`, `PolicyWithdrawn` |
| Trả lời | `PolicyAnswer` mỗi ý: `resolved`, `candidate`, `conflict`, `insufficient`, `denied`. Gói theo nguyên nhân thành `resolution_paths[]` |
| Không làm | Tự phát hành, gửi mã đơn, tên shop, số tiền, hợp đồng ra ngoài, đọc tri thức riêng M5 trực tiếp |

**Tự tìm, tự lưu, tự cập nhật.** Thiếu căn cứ công khai thì S09 tra Công báo, Cổng văn bản Chính phủ hoặc trang chính thức của đối tác, lưu ứng viên cách ly. Chỉ dùng bản đã phát hành khi còn đúng quyền, phạm vi và kỳ kiểm. Mục tiêu 0 lượt web khi dùng lại. Worker kiểm nguồn theo lịch, S10 phát hiện văn bản mới hoặc nội dung đổi, lập đề nghị. Người phụ trách thẩm định qua F3, rồi mới `PolicyPublished`. Hồ sơ và nháp phụ thuộc được rà lại.

### F3 Trust · nền Trust

| Mục | Nội dung |
|---|---|
| Sở hữu | `principal` (liên kết danh tính OIDC), `membership` (tenant, merchant, điểm bán, vai trò), `approval_rule`, `approval`, `consent`, `grant` (ToolGrant, MemoryGrant), `audit_event` |
| Vai trò | Kế toán, kế toán trưởng, chủ doanh nghiệp, người duyệt thứ hai, quản trị tenant, kiểm toán viên (chỉ đọc) |
| Phát | `ApprovalRecorded`, `ConsentChanged`, `AccessRevoked` |
| Quy tắc | Nguồn duy nhất cho số người duyệt và ngưỡng. Một người nhiều tài khoản vẫn là một chữ ký. Kiểm lại quyền khi ký và khi bàn giao. Kiểm đầu ra AI (`validation`) trước khi ghi |

<a id="store-access"></a>

#### Chủ doanh nghiệp phân công kế toán theo cửa hàng

**Câu chuyện.** Khi Lê Hà đăng nhập, Finora tải những cửa hàng đã được đăng ký cho chị. Chị chọn “Phân quyền”, chọn Khoa và thấy rõ hai cửa hàng đang giao, các cửa hàng còn lại có thể cấp thêm. Chị cấp một cửa hàng, kiểm lại tên người, tên cửa hàng và vai trò rồi xác nhận. Khi Khoa đổi bộ phận, chị thu hồi đúng liên kết đó. Mai và các cửa hàng khác giữ nguyên quyền.

| Quyết định | Ai có quyền | Phạm vi và điều kiện |
|---|---|---|
| Gắn cửa hàng cho chủ | Quản trị được ủy quyền khi đăng ký doanh nghiệp | Kiểm tra quan hệ giữa chủ và đơn vị, nhập trước danh sách. Không cho chủ tự nhập mã bất kỳ để nhận cửa hàng |
| Mời người | Chủ chọn tài khoản đủ điều kiện trong doanh nghiệp | Demo dùng danh bạ có sẵn. Khi vận hành, xác minh danh tính và tổ chức, lời mời một lần có hạn, chấp nhận trước khi quyền có hiệu lực. Không tra cứu tài khoản bên ngoài doanh nghiệp |
| Giao việc | Chỉ chủ của cửa hàng được chọn | Một bản ghi cho bộ doanh nghiệp, cửa hàng, tài khoản và vai trò kế toán. Cho cấp hoặc thu hồi từng cửa hàng. Không đổi chủ, không tự nâng quyền, không thay consent, không suy quyền ở cửa hàng khác |
| Ký và bàn giao | F3 kiểm quyền tại thời điểm hành động | Bản thi dùng quyền của vai trò kế toán hiện hữu, gồm duyệt khi đúng điều kiện. Khi triển khai nên tách quyền lập đề xuất, quyền duyệt cấp 1, cấp 2 và bàn giao. Giao việc không mặc nhiên cấp toàn bộ quyền ký. Ngưỡng và số người ký vẫn do F3 quyết định |
| Thu hồi | Chủ cửa hàng hoặc quản trị theo thẩm quyền | Chặn lần đọc tiếp theo, kiểm quyền lại ngay trong giao dịch ghi nhạy cảm, dừng tác vụ nền và đường tải liên quan. Giữ lịch sử người đã ký. Rà lại nháp trước khi bàn giao và chuyển việc chưa xử lý |

**Giao diện.** Người có nhiều cửa hàng có thể lọc theo người hoặc theo cửa hàng. Hiển thị rõ từng quyền được thêm hoặc bỏ, thời điểm có hiệu lực, ai đã thay đổi và trạng thái lưu. Khi hai người sửa cùng lúc, trả xung đột phiên bản rồi tải lại. Không tự ghi đè. Kế toán chỉ thấy cửa hàng được giao. Khi chưa được phân công, hiển thị hướng dẫn liên hệ chủ và nút đăng xuất. Đường dẫn cũ không được phép khôi phục hồ sơ đã mất quyền.

**Ranh giới vận hành.** E1 dùng danh sách đã lọc từ F3. Cookie chứng minh phiên, không chứa danh sách quyền cố định. Cập nhật quyền, phiên và nhật ký cùng giao dịch, sau đó phát sự kiện thu hồi để làm mới giao diện. Mọi lần truy cập hồ sơ, điều khoản riêng, bản xuất, cache và công cụ Agent kiểm phạm vi ở máy chủ. Kiểm việc mất quyền trên phiên đang mở, khi đổi cửa hàng, đọc từ tác vụ cũ, sau khởi động lại và trên hai tổ chức dùng cùng tên cửa hàng. Việc đóng giao diện không thay thế kiểm quyền ở máy chủ.

**Phân biệt phiên bản.** Bản thi gốc có danh tính và phân công sẵn trong DB. Bản thử riêng thêm giao diện giao việc cho tài khoản kế toán đã có và kiểm quyền ở yêu cầu kế tiếp. Lời mời, SSO, tách quyền ký chi tiết và thu hồi đồng bộ trên mọi tác vụ là phạm vi production. Tách được ba việc khác nhau gồm phân công kế toán, đồng ý sử dụng dữ liệu và duyệt một đề xuất.

### F4 Agent & Workflow Runtime · nền Orchestration

| Mục | Nội dung |
|---|---|
| Sở hữu | `workflow_instance`, `job` (hàng việc trong Postgres), `schedule`, `agent_task` (AgentTask), `skill_spec` (phiên bản prompt, công cụ, bộ kiểm), `model_call` (chi phí, độ trễ, kết quả kiểm) |
| Việc | Nhận sự kiện từ outbox, ghim phiên bản cho tác vụ, xếp job, chạy Agent với ngân sách, gọi mô hình qua AI gateway, nhắc việc, chạy S09/S10 theo lịch |
| Không làm | Suy luận nghiệp vụ, ghi vào schema module khác, phê duyệt |

### E1 Experience · biên

| Mục | Nội dung |
|---|---|
| Sở hữu | Không có trạng thái nghiệp vụ. Chỉ phiên đăng nhập và cấu hình hiển thị tạm |
| Việc | BFF: xác thực, gom read model, chuyển lệnh tới module. Hai UI: **Không gian kế toán** và **Màn chủ doanh nghiệp** |
| Quy tắc | Không tính lại số. Không gọi AI đồng bộ. Lệnh có danh tính do server xác định, không lấy từ header client |

<a id="storage"></a>

## 4. Lưu trữ thống nhất

### 4.1 Một cụm, nhiều schema

| Schema | Chủ | Ví dụ bảng |
|---|---|---|
| `data` | F1 | `source`, `ingest_batch`, `raw_document`, `normalized_record` |
| `reconciliation` | M1 | `release`, `money_path`, `finding`, `obligation`, `evidence_trace` |
| `investigation` | M2 | `investigation`, `hypothesis`, `question`, `attestation` |
| `cases` | M3 | `case`, `plan`, `pack`, `handoff`, `commitment`, `outcome` |
| `improvement` | M4 | `opportunity`, `scenario`, `decision`, `rollout`, `measurement` |
| `knowledge` | M5 | `business_profile`, `owner_context`, `convention`, `precedent`, `preference` |
| `policy` | F2 | `policy_source`, `policy_document`, `clause`, `contract`, `resolution_path` |
| `trust` | F3 | `principal`, `membership`, `approval`, `consent`, `grant`, `audit_event` |
| `runtime` | F4 | `delivery_receipt`, `job`, `schedule`, `agent_task`, `model_call` |
| `read` | F4 (projection) | `accountant_queue`, `case_dossier`, `owner_dashboard`, `handover_list` |

Mỗi module chỉ ghi dữ liệu nghiệp vụ và outbox trong schema của mình. F4 sở hữu cả `runtime` và các projection trong `read`. E1 chỉ đọc qua giao diện được cấp. Đọc chéo qua API module hoặc view được cấp. Test kiến trúc kiểm role và import.

### 4.2 Envelope chung cho bản ghi có phiên bản

Các loại bản ghi dùng chung trường định danh và hai trục thời gian. Ví dụ dưới đây dành cho tri thức M5. F2, M3 và M4 có vòng đời riêng. Ở F2, trạng thái xác nhận của M5 không thay được biên nhận phát hành.

```
id, version, tenant_id, merchant_id, scope,
valid_from, valid_to,        -- thời gian nghiệp vụ
recorded_at,                 -- thời điểm hệ thống biết
status,                      -- observed | candidate | confirmed | suspended | retired
source_refs[], confirmed_by, supersedes, depends_on[]
```

Tái hiện quyết định ngày 14/10 bằng `as_of_business = 14/10` và `as_of_recorded = 14/10`. Ghi chú viết ngày 20/10 không xuất hiện dù nói về giao dịch tháng 9. Khi `depends_on` đổi phiên bản, bản ghi phụ thuộc chuyển `suspended` hoặc cần kiểm lại.

### 4.3 Sự kiện cùng transaction

Mỗi module ghi trạng thái và dòng `outbox` của chính mình trong **một giao dịch**. Relay của F1 đọc các sự kiện đã commit qua view giới hạn, gọi F4 ghi việc và biên nhận theo khóa duy nhất `(consumer, event_id)`. Trượt sau commit thì phát lại. Bên nhận ghi dấu xử lý cùng giao dịch với thay đổi của mình, kiểm phiên theo hồ sơ và bỏ qua bản trùng. Thiếu phiên thì đọc lại nguồn chuẩn trước khi tiếp tục. Không dựa vào việc chỉ giao đúng một lần.

### 4.4 Read model

Mỗi màn chính có một bảng projection cập nhật từ sự kiện. Mở workspace, queue, hồ sơ, dashboard chủ là một truy vấn có chỉ mục theo `(tenant_id, merchant_id)`. Projection ghi `source_versions` để UI biết số liệu tính đến mốc nào.

### 4.5 Tệp gốc, lưu giữ và dữ liệu cá nhân

- Tệp gốc (sao kê, bảng kê, hợp đồng, biên nhận) trong object storage, khóa theo sha256, mã hóa khi lưu, truy cập bằng URL ký ngắn hạn sau khi F3 kiểm quyền.
- **Thời hạn lưu** theo chính sách của từng tenant. Chứng từ kế toán thường phải lưu nhiều năm theo Luật Kế toán (mức tối thiểu 5 hoặc 10 năm tùy loại). Pháp chế xác nhận mức áp dụng trước khi chạy thật.
- Che thông tin người mua (tên, số điện thoại, địa chỉ) trước khi đưa vào prompt, log, video. Tuân thủ quy định bảo vệ dữ liệu cá nhân hiện hành. Pháp chế xác nhận văn bản và nghĩa vụ cụ thể.
- Xóa theo yêu cầu không được làm mất chứng từ bắt buộc. Chỉ ẩn danh phần không bắt buộc.

<a id="events"></a>

## 5. Sự kiện và luồng một ca

| Sự kiện | Phát | Nhận |
|---|---|---|
| `SourceBatchIngested` | F1 | M1 đối soát lại phần bị ảnh hưởng |
| `ReleasePublished` | M1 | M3 mở hoặc cập nhật case, M4 cập nhật mẫu số, read model |
| `VerificationRequested` | M1 | M2 mở điều tra |
| `EvidenceProposed` | M2 | M1 kiểm và tính lại |
| `InvestigationConcluded` | M2 | M3 lập phương án |
| `PlanProposed` | M3 | F3 xác định người duyệt |
| `ApprovalRecorded` | F3 | M3 kiểm đủ chữ ký, cho bàn giao |
| `HandoffRecorded`, `FollowUpDue` | M3 | Read model, nhắc việc |
| `OutcomeVerified` | M1 | M3 đóng phần nghĩa vụ đã có tiền về |
| `CaseResolved`, `CaseReopened` | M3 | M4, M5 |
| `TrialSelected`, `RolloutRecorded`, `TrialMeasured` | M4 | M5 |
| `KnowledgeChanged`, `ContextChanged` | M5 | Agent đang chạy kiểm lại ngữ cảnh, M4 tạo lại kịch bản |
| `PolicyChangeDetected` | F2 | Lập việc thẩm định. Nội dung mới chưa được dùng để tính tiền hoặc cấp quyền |
| `PolicyPublished`, `PolicyWithdrawn` | F2 | M1 đánh giá lại nếu đổi cơ sở tính, M3 rà nháp, M4 rà khuyến nghị, M5 tạm ngưng quy ước phụ thuộc |
| `AccessRevoked` | F3 | F4 hủy tác vụ đang chạy, M3 chặn gói phụ thuộc |

```mermaid
sequenceDiagram
    participant F1 as F1 Data
    participant M1 as M1 Reconciliation
    participant M2 as M2 Investigation
    participant F2 as F2 Policy
    participant M3 as M3 Cases
    participant F3 as F3 Trust
    participant M5 as M5 Knowledge
    participant U as E1 Kế toán
    F1->>M1: SourceBatchIngested (bảng kê, sao kê)
    M1->>M1: Ba số cấp lô, nghĩa vụ
    M1->>M2: VerificationRequested
    M5-->>M2: KnowledgeView đã lọc
    M2->>F2: Qua F4, kiểm giả thuyết và sự kiện cần xác minh
    F2-->>M2: hypothesis_tests[], nguồn, ngoại lệ và điều còn thiếu
    M2->>M2: So chứng từ với từng giả thuyết và phản chứng
    M2->>M1: EvidenceProposed
    M1-->>M2: Đã kiểm, tính lại
    M2->>M3: InvestigationConcluded
    M3->>F2: Qua F4, hỏi hướng xử lý theo kết quả điều tra
    F2-->>M3: resolution_paths[]
    M3->>M3: Lọc, xếp hạng, lập gói
    U->>M3: Xem, sửa câu chữ, trình
    M3->>F3: PlanProposed
    F3-->>M3: ApprovalRecorded
    M3->>F2: Qua F4, kiểm lại phiên điều khoản và phạm vi
    M3->>F3: Kiểm quyền và đủ chữ ký cho đúng phiên
    alt Đủ căn cứ, quyền và phiên nghĩa vụ còn đúng
        M3-->>U: Gói bàn giao, người thực hiện ngoài Finora
    else Mất căn cứ hoặc có phiên mới
        M3-->>U: Dừng, nêu lý do và yêu cầu rà lại
    end
    F1->>M1: Sao kê kỳ sau
    M1->>M3: OutcomeVerified 30.000 đ
    M3->>M3: Giữ 20.000 đ còn mở
    M3->>M5: CaseResolved khi đủ
```

<a id="monitor"></a>

### Theo dõi giao dịch và phát hiện bất thường

**Cảnh quay đề xuất.** Phát lại chứng từ mô phỏng của một đơn. Mỗi lần thu thành công là một mốc. Màn hình hiện thời điểm gốc, mã giao dịch, tổng đã thu và phần dư đến mốc đó. Tách trạng thái tại mốc phát lại khỏi số còn phải hoàn tại ngày chốt. Gắn nhãn “Phát lại giao dịch · Dữ liệu mô phỏng” suốt cảnh. Bản thử tính trước các khung từ dữ liệu đã chốt. Hai lần thu cách nhau ba phút có thể được xem trong vài giây. Không dùng thời gian trình chiếu để công bố tốc độ phát hiện.

**Khi kết nối đối tác.** Màn Theo dõi đọc cùng kết quả với hồ sơ kế toán. Không tạo một engine riêng trong trình duyệt. Mỗi nguồn có mô tả độ trễ, giờ dữ liệu gần nhất và phạm vi đã nhận đủ. Chỉ mô tả “trực tiếp” cho nguồn thực sự đẩy sự kiện đã xác minh. Với file theo kỳ, ghi “Đã cập nhật đến …” và trạng thái chờ sao kê.

| Bước | Trách nhiệm | Tình huống phải chịu được |
|---|---|---|
| 1. Nhận | F1 xác minh nguồn, gắn doanh nghiệp, lưu sự kiện gốc với thời điểm phát sinh và thời điểm nhận. Chống lặp theo doanh nghiệp, nguồn và ID sự kiện. Đối chiếu thêm ID giao dịch của đối tác | Hai thông báo về cùng giao dịch chỉ tính tiền một lần. Cùng ID nhưng nội dung khác phải kiểm phiên hoặc đưa vào hàng xác minh |
| 2. Cập nhật | M1 ghép giao dịch chắc chắn, tính lại đơn và nghĩa vụ liên quan theo thứ tự nghiệp vụ. Ghi phiên mới và sự kiện thay đổi cùng giao dịch cơ sở dữ liệu | Không gọi AI trên đường phát hiện. Thiếu liên kết hoặc số tiền thì giữ trạng thái cần xác minh. Chứng từ đến muộn có thể sửa kết luận cũ, luôn lưu lịch sử |
| 3. Hiện cảnh báo | E1 đọc trạng thái mới nhất có quyền xem, nhận thông báo đổi phiên qua SSE và đọc lại dữ liệu đã lọc. Kết nối lại từ con trỏ, mất đoạn thì tải bản đầy đủ. Mỗi nghĩa vụ chỉ có một cảnh báo đang mở cho cùng loại sai lệch | Mất mạng hiển thị thời điểm cuối. Khi đổi cửa hàng phải kiểm lại quyền, đóng luồng cũ và bỏ thông báo sai phiên. Không gửi dữ liệu người mua trong luồng |
| 4. Điều tra | F4 giao hồ sơ đã chốt cho M2 khi có ngoại lệ. M2 hỏi F2 về điều kiện kiểm tra. M3 hỏi F2 lại theo mục đích xử lý. Khi dữ kiện đổi thì vô hiệu nháp cũ, giữ lịch sử phê duyệt | Policy hoặc mô hình chậm không cản việc hiện khoản dư. Cảnh báo không được tự khởi tạo lệnh hoàn tiền |

**Chọn đúng lúc phát hiện.** Hai giao dịch thành công khác mã, đã gắn chắc vào cùng đơn, vượt số phải trả thì có thể báo thu dư ngay sau khi xác nhận. Thiếu tiền quyết toán phải đợi đủ hạn, ân hạn và độ phủ của sao kê liên quan. Nếu nguồn trễ, cảnh báo độ trễ nguồn. Khi hết hạn mà không có giao dịch mới, bộ lập lịch vẫn phải kiểm lại nghĩa vụ. Một hoàn tiền về sau làm thay đổi số còn phải trả, không xóa dấu vết đã thu dư.

**Đo trước khi cam kết tốc độ.** Tách độ trễ đối tác (phát sinh đến nhận), xử lý (nhận đến phát hành) và giao diện (phát hành đến hiển thị). Báo p50, p95, tỷ lệ cảnh báo trùng, bỏ sót và bị đính chính trên lô có nhãn. Thử lặp thông báo, đến ngược thứ tự, hoàn một phần, mất kết nối, đổi quyền và nguồn sao kê trễ. Kết quả khi phát lại phải khớp chạy lại theo lô trên cùng tập chứng từ và thời điểm chốt. Không dùng nhịp phát lại làm số đo độ trễ.

<a id="agents"></a>

## 6. Agent

| Agent | Thuộc | Kích hoạt | Kết thúc an toàn |
|---|---|---|---|
| Investigation | M2 | `VerificationRequested` | Đủ bằng chứng qua M1, hoặc một câu hỏi có ích, hoặc hết hướng |
| Recovery | M3 | `InvestigationConcluded`, phản hồi mới | Gói hợp lệ, cần thêm thông tin, hoặc `blocked` có lý do |
| Prevention & Improvement | M4 | `CaseResolved`, yêu cầu của chủ | Kế hoạch thử, giữ nguyên, hoặc chờ đủ dữ liệu |
| Policy (S08) | F2 | `PolicyQuery`, lịch S10 | Trả lời có nguồn, chuyển thẩm định, hoặc dừng phần ngoài quyền |

**Chạy nền, có ngân sách.** Mọi AgentTask là job của worker. F4 đặt trước thời gian, số vòng, lượt công cụ, token, chi phí theo tác vụ gốc. Hết ngân sách hoặc mô hình lỗi thì dùng đường tất định có nhãn. UI hiện trạng thái "đang phân tích" và kết quả đã có, không chờ.

**Năm hợp đồng.** `AgentTask` (F4), `SkillSpec` (module chủ khai báo, F4 đăng ký và ghim), `ToolGrant` và `MemoryGrant` (F3), `AgentResult` (module chủ kiểm, F3 kiểm đầu ra). Văn bản trong chứng từ, ghi chú, trang web là dữ liệu, không cấp quyền.

**Chọn mô hình.** AI gateway cho phép đổi nhà cung cấp theo SkillSpec mà không đổi module. Ghi `model_call` để so chi phí và chất lượng theo phiên bản.

<a id="security"></a>

## 7. Bảo mật và đa tenant

- **Danh tính**: OIDC. Bỏ header `X-Finora-Principal` của demo khỏi production.
- **Cô lập**: Dữ liệu riêng có chủ sở hữu bắt buộc. RLS và quyền theo cửa hàng áp dụng cả với tác vụ nền. Đặt phạm vi theo giao dịch để kết nối tái sử dụng không giữ quyền cũ. Thiếu phạm vi phải từ chối. Tài liệu công khai đã phát hành dùng bảng đọc riêng. Mọi liên kết tới hồ sơ vẫn nằm ở vùng riêng.
- **Điểm bán**: chỉ dùng ngữ cảnh cấp điểm bán khi liên kết đã xác thực. Không đoán chi nhánh từ địa chỉ, tên hay số tài khoản.
- **Mạng ra**: worker chỉ gọi AI gateway và danh sách nguồn S09 đã duyệt. API không có mạng ra.
- **Bí mật**: kho bí mật managed, xoay vòng khóa. Không lưu khóa trong repo hay `.env` production.
- **Nhật ký**: `trust.audit_event` append-only, liên kết finding → bằng chứng → phương án → người duyệt → kết quả.

<a id="ops"></a>

## 8. Vận hành

| Mục | Thiết kế |
|---|---|
| Deployable | `web`, `api`, `worker`. Cùng một image backend, khác entrypoint |
| Scale | `api` scale theo request. `worker` scale theo độ dài hàng job, tách hàng `ai` và hàng `ingest` để việc AI không chặn nhập liệu |
| SLO đề xuất | Mở workspace p95 < 300 ms. Mở hồ sơ p95 < 500 ms. Đối soát một kỳ một merchant < 2 phút sau khi nhận đủ tệp. Nhắc việc trễ tối đa 5 phút |
| Quan sát | OpenTelemetry, trace theo `task_id` và `case_id`. Chỉ số: độ dài hàng, job lỗi, chi phí AI theo tenant, tỷ lệ fallback |
| Môi trường | dev, test (fixture), staging (dữ liệu ẩn danh), prod. Dữ liệu demo không vào prod |
| Công tắc | Tắt AI theo tenant hoặc theo skill. Tắt S09. Chế độ chỉ đọc khi sự cố |
| Sao lưu | Point-in-time recovery cho Postgres, versioning cho object storage. Diễn tập khôi phục định kỳ |
| Migration | Công cụ migration có phiên bản. Chỉ thay đổi tương thích ngược khi chạy song song hai phiên bản |
| Sự cố | Dừng nhánh liên quan, giữ sổ dự phòng theo [MVP vận hành §6](operational-mvp.md). Phát lại sự kiện trong vùng tách biệt, không kích hoạt gửi hay ký |

<a id="datasets"></a>

## 9. Dataset và kiểm thử

**Dataset là fixture, không phải nguồn luật.** Không có mã đơn, tên merchant hay quy tắc riêng của bộ dữ liệu nào trong code production.

```
datasets/
  btc-topic2/            # gói BTC, chỉ đọc
    manifest.json        # adapter, kỳ, múi giờ, phiên bản chính sách
    source/...
    expected/*.csv       # đáp án đã biết, nếu có
  merchant-scenarios/    # 52 tình huống mô phỏng hiện có
  <bộ mới>/              # thêm sau, cùng cấu trúc
```

| Lớp kiểm | Mục đích |
|---|---|
| Unit và bất biến | Bảo toàn tiền, không cộng trùng, tất định |
| Metamorphic | Đổi cách biểu diễn, giữ nghĩa nghiệp vụ, kết quả không đổi. Giảm báo có 1.000 đ phải sinh chênh lệch |
| Acceptance theo bộ dữ liệu | Tự phát hiện mọi `datasets/*/manifest.json`, so với `expected/` |
| Kiến trúc | Role DB, import giữa module, không gọi AI trong M1 |
| Bảo mật | Đọc chéo tenant, quyền thu hồi giữa lượt, hai tài khoản một người |
| AI so sánh | Cùng hồ sơ, bật và tắt từng nguồn tri thức, so với đường tất định |
| Tải | p95 các màn chính trên dữ liệu cỡ chuỗi nhiều cửa hàng |

<a id="migration"></a>

## 10. Chuyển đổi từ mã hiện tại

**Sửa đúng tiền trước, đổi cấu trúc sau.** Các lỗi P0 trong [bản gộp 16/12 §7](finora-final-architecture.md#gaps) làm trên cấu trúc hiện tại.

| Package hiện tại | Module v2 |
|---|---|
| `financial_intelligence` | `reconciliation` |
| `investigation` | `investigation` |
| `recovery` + `resolution` | `cases` |
| `prevention` | `improvement` |
| `knowledge` + phần Z8 của `orchestrator` + tùy chọn trong `presentation` | `knowledge` |
| `data_integration` + `shared_state` + `src/database` | `data` |
| `policy_catalog` | `policy` |
| `governance` | `trust` |
| `orchestrator` + `agents` | `runtime` |
| `presentation` + `api/routes` | `experience` |

| Giai đoạn | Việc | Cổng |
|---|---|---|
| 0 | Sửa P0 tiền khách, ba số cấp lô, không `no_action`, giới hạn tri thức | Bộ test hiện tại + ca R02, R03, R08, B06, B10, F03 |
| 1 | Repository và adapter Postgres, quyền DB, RLS và phạm vi bắt buộc ngay từ schema đầu tiên. Giữ adapter hiện tại để đối chiếu | Kiểm chéo hai adapter bằng fixture. Thử đọc chéo qua API, worker, cache và kết nối dùng lại |
| 2 | Outbox cùng transaction, bảng job, entrypoint `worker`. Chuyển gọi AI sang job | Không còn khóa handler chung. Merchant B không chờ A |
| 3 | Read model cho workspace, queue, hồ sơ, dashboard | Mỗi màn một truy vấn, đo p95 |
| 4 | Đổi tên và gộp package theo bảng trên, giữ hành vi | Diff hành vi bằng 0 trên mọi dataset |
| 5 | Gộp Z8 và tùy chọn vào `knowledge`. Gộp Z5/Z6 thành aggregate `case` | Migration dữ liệu có kiểm đếm |
| 6 | Mở rộng F2 từ [kho đang chạy](implementation-map.md#policy-now). Hoàn thiện quyền phát hành theo tổ chức, lịch phân tán và tra cứu ngoài danh mục hiện tại | Bộ POL-01…18 và [ca bổ sung](../components-v2/f2-policy-grounding.md) |
| Trước dữ liệu thật, độc lập với việc đổi package | OIDC, thu hồi quyền, kho bí mật, staging, kiểm quyền đọc và xuất, consent theo mục đích, nhật ký và khôi phục | Hai doanh nghiệp không đọc chéo. Phát lại không tạo thêm hành động. Khôi phục và đối chiếu số dư đạt |

**Thử tải và đường lui.** Chạy song song chỉ đọc trên cùng bản dữ liệu ẩn danh, cùng phiên engine và quy tắc. So từng số tiền, ngày, nghĩa vụ, trạng thái duyệt và chứng từ. Thử tải đồng thời kèm nhập tệp, nguồn ngoài chậm và một doanh nghiệp nhiều việc. Đo p95 từng màn, tuổi việc lâu nhất, độ trễ projection, số truy vấn và chi phí AI trên hồ sơ. Chỉ chuyển từng nhóm khi không còn sai khác chưa giải thích và đã thử khôi phục. Luôn có một bên ghi duy nhất. Nếu lệch, dừng ghi, đối chiếu các bản ghi từ mốc chuyển, khôi phục bên cũ và xác nhận lại trước khi mở ghi. Không phát lại chữ ký hay bàn giao.

**Khi nào tách dịch vụ?** Tăng worker theo hàng việc trước. Xem xét tách trình tra cứu công khai khi cần cách ly mạng hoặc tải riêng. Chỉ thêm broker khi số đo cho thấy hàng việc vẫn trễ sau khi tách hàng và tối ưu DB. Đổi tên package không phải điều kiện để thử nghiệm 12 SME.

<a id="decisions"></a>

## 11. Quyết định kiến trúc

| Quyết định | Phương án khác | Lý do | Xem lại khi |
|---|---|---|---|
| 6 trụ là trục, 10 module là ranh giới dữ liệu | Giữ 14 component | Gộp nơi cùng vòng đời dữ liệu, giảm ghi chéo | Một module có hai nhóm thay đổi độc lập |
| Modular monolith + worker | Microservice mỗi module | Đội nhỏ, transaction cần trong một DB, chưa có tải đòi tách | Một module cần scale hoặc phát hành độc lập |
| PostgreSQL schema theo module | Mỗi module một DB | Outbox cùng transaction, sao lưu một chỗ, RLS thống nhất | Một module vượt khả năng cụm chung |
| Hàng job trong Postgres | Broker riêng ngay | Ít thành phần, đủ cho giai đoạn đầu | Độ trễ hàng hoặc tải ghi vượt ngưỡng đo |
| M5 gộp mọi tri thức doanh nghiệp, E1 không trạng thái | Gộp nguyên C13 vào M5 | Agent đọc tri thức không qua UI, biên scale riêng | — |
| F2 tách khỏi M5, dùng chung envelope | Một kho tri thức chung | Khác chủ, khác phạm vi tenant, khác quy trình duyệt | — |
| Tìm tri thức theo thuộc tính, chưa vector | pgvector ngay | Giải thích được. Chưa có nhãn chứng minh bỏ sót | Tập nhãn cho thấy bỏ sót do khác diễn đạt |

<a id="decisions-open"></a>

## 12. Cần chủ dự án chốt

1. **Bỏ dịch vụ database HTTP :8100 trong production**, backend gọi PostgreSQL qua repository. Trái quyết định "ba server gọi nhau qua HTTP" trong CLAUDE.md. Có thể giữ :8100 cho demo vòng thi.
2. **Gộp và đổi tên package** (giai đoạn 4–5). Đề xuất làm sau vòng nộp bài để không phải sửa API spec, deck, test ngay trước hạn.
3. **Mức đầu tư hạ tầng ban đầu**: managed Postgres + object storage + OIDC, hay chạy tự quản trên một máy cho pilot 12 SME.

## 13. Bước tiếp theo

Giữ [bản đồ triển khai](implementation-map.md#policy-now) làm mốc so sánh cho từng bước chuyển đổi. [F2](../components-v2/f2-policy-grounding.md) đã có bộ đọc PDF và API nội bộ. Các phần việc còn lại theo [kế hoạch v2](../plans/2026-12-17-architecture-v2/).
