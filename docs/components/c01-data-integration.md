# C01 — Data Integration

**Finora · Hack4Biz S1 · Round 2 · Topic 2**  
**Version:** 1.4 · 13/12/2026 — L2 freeze + sửa đổi vai trò và C14 (§12)
**Level:** L2 — Component Architecture  
**Status:** L2 chốt ngày 12/12/2026. MVP đã triển khai một phần. Phần vNext ngày 15/12/2026 chưa nghiệm thu.\
**Parent:** [System Overview v1.4](../finora-system-overview.md) (§5–§6, §9–§14, §16–§18) và [C02](c02-financial-intelligence.md) (§5–§8, §12.2).

## 0. Phạm vi tài liệu

Tài liệu định nghĩa cách C01 biến dữ liệu đa nguồn và chứng từ đến sau thành đầu vào có thể truy vết, tái lập và đánh giá độ bao phủ. Đây là hợp đồng kiến trúc, không phải schema vật lý hay mô tả tích hợp đã vận hành.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora và các component | Integration đứng ở đâu trong Understand → Resolve → Prevention & Improvement? |
| **L2 — Component Architecture** | **C01 và các subsystem** | **C01 nhận, kiểm tra, chuẩn hóa và phát hành gì; giới hạn thẩm quyền ở đâu?** |
| L3 — Subsystem & Algorithm Design | Adapter, normalization, coverage, snapshot, evidence | Mapping, canonicalization, kiểm tra, versioning và retry cụ thể thế nào? |
| L4 — Implementation | Code, schema, tests | Hiện thực bằng công nghệ nào và kiểm chứng ra sao? |

- **[BTC]**: Yêu cầu đề bài; ưu tiên clarifications log chính thức nếu có, sau đó Case, rồi data package.
- **[DATA]**: Quy ước hoặc fixture của sandbox, không mặc nhiên áp dụng cho nguồn thật.
- **[DESIGN]**: Đề xuất của đội để review, không phải cam kết triển khai.
- **[OPEN]**: Quyết định hoặc hợp đồng chưa chốt.
- **[PROBE]**: Quan sát thăm dò, không thay thế test tái lập; tài liệu này không dùng probe làm bằng chứng nghiệm thu.

## 1. Component Overview

### 1.1 Goal

C01 trả lời các câu hỏi về **đầu vào**, trước khi C02 kết luận về tiền:

1. Nguồn, tài khoản, merchant, phạm vi thời gian và mốc chốt nào đã được nhận?
2. Record chuẩn hóa đến từ artifact, dòng/trường và phiên bản mapping nào?
3. Phần nào đọc được, thiếu, lỗi, xung đột hoặc chưa rõ độ đầy đủ? Số 0 nào là giá trị nguồn thực sự cung cấp?
4. Có thể đọc lại đúng bộ input của lần đánh giá trước khi nguồn bổ sung hoặc sửa bản xuất không?
5. Chứng từ mới là dữ liệu có cấu trúc hay tài liệu cần xác minh? Nó đến lúc nào và được dùng ở đâu?

### 1.2 Responsibility & boundary

| Trong C01 | Ngoài C01 |
|---|---|
| Tiếp nhận dữ liệu được cấp quyền; kiểm artifact, scope, schema và source keys. | Không ghi ngược POS, marketplace, ngân hàng, sổ hoặc file BTC. |
| Chuẩn hóa kiểu, đơn vị, thời điểm và references; giữ các lời khai khác nhau của nguồn. | Không match, phân bổ, chọn nguồn thắng khi mâu thuẫn hay phân loại báo có doanh thu. |
| Phát hành `NormalizedDataSnapshot` và `CoverageReport` trong vùng `Source Snapshot`; chuẩn bị reference inputs có provenance. | C02 sinh `Finding` và `Obligation`; C12 sở hữu `PolicySnapshot` có hiệu lực. |
| Ghi nhận chứng từ mới dưới dạng source evidence, không coi nhận file là xác minh nghiệp vụ. | C03/C04 sở hữu verification proposal/decision; C06 sở hữu case/handoff/outcome lifecycle. |
| Cung cấp dữ liệu quan sát, không tạo hành động, giả định hay kịch bản. | C05 chọn hành động; C07/C08 xây chiến lược/kịch bản; C11 kiểm quyền, consent, approval và audit. |

Kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định; hai UI theo C13 §1.4 (overview v1.2 §2). C01 không có UI hay Bank Console; trải nghiệm upload thuộc C13. Code xác lập sự thật tài chính ở C02, AI đề xuất và engine kiểm chứng; con người duyệt và thực thi **ngoài** Finora. C02 chỉ phát hành baseline quan sát, giả định/kịch bản thuộc C08.

### 1.3 Design principles

- **Source assertion ≠ financial fact:** OMS báo thành công, payout `paid`, sổ cân và ticket `closed` là trạng thái do nguồn khai báo.
- **No silent repair:** không biến null thành 0, đổi dấu, điền khóa thiếu hay sửa reference tranh chấp.
- **Provenance by construction:** record và field biến đổi truy ngược được; consumer không có quyền đọc raw trên toàn hệ thống.
- **Scoped and immutable:** mỗi evaluation pin snapshot đã commit, không thấy staging hay nguồn đang thay đổi.
- **Unknown is explicit:** nguồn vắng, kỳ thiếu, lịch sử không biết và quarantine có nghĩa khác nhau; không suy ra mất tiền.
- **Adapter, not sandbox logic:** BTC là acceptance fixture; không dùng mã đơn, wording hay thứ tự dòng làm luật.

## 2. Component context

```mermaid
flowchart LR
    SRC["Nguồn nghiệp vụ / BTC profile"] --> C01["C01 Data Integration"]
    UI["C13 Merchant Experience"] -->|Upload| C01
    HV["C04 Human Verification"] -->|Chứng từ| C01
    GOV["C11 Trust & Governance"] -.-> C01
    C01 -->|NormalizedDataSnapshot and CoverageReport| SS["C09 Shared State"]
    C01 -->|Reference inputs có nguồn| POL["C12 Policy Intelligence & Capability Catalog"]
    C01 -->|Event intents| WF["C10 Workflow Orchestrator"]
    SS -->|Snapshot đã commit| WF
    POL -->|PolicySnapshot riêng| WF
    WF -->|EvaluationContext| ENG["C02 Financial Intelligence Engine"]
    WF -->|Outcome evidence reference| LIFE["C06 Resolution Lifecycle"]
```

| Upstream / downstream | C01 consume / cung cấp | Ranh giới hợp đồng |
|---|---|---|
| Nguồn / fixture BTC | Consume batch chỉ đọc, khai báo schema và kỳ nguồn. | Adapter BTC không đại diện API production. |
| C13 / C04 | Consume chứng từ và ngữ cảnh upload đã được ủy quyền theo C04 §7. | C13 chuyển `VerificationAnswer` tới C04; C04 giữ `HumanDecision`/`Attestation`/`Unresolved` và chuyển `DocumentSubmission` tới C01 qua C10. **[DESIGN]** (chốt theo integration review G03) |
| C11 | Consume `ValidationDecision`, phạm vi quyền, `ConsentRecord` khi áp dụng; cung cấp audit refs. | C11 sở hữu Approval/Consent/Audit và allowlist/retention §5. **[DESIGN]** (chốt theo integration review G10) |
| C12 | Cung cấp raw reference inputs có provenance. | Workflow/C02 consume `PolicySnapshot` riêng của C12, theo C12 §7 và O5. **[DESIGN]** (chốt theo integration review G02) |
| C09 / C10 | C01 author `SourceSnapshotCandidate`; C09/C10 commit và định tuyến. | `PublicationUnit` C09 §5, delivery C10 §7. C01 không ghi state khác. **[DESIGN]** (chốt theo integration review G04) |
| C02 / C06 | C02 consume snapshot đã pin; C06 nhận outcome evidence refs qua workflow. | C02 §5–§8 định nghĩa evaluation; binding case/action/obligation theo C06 §5/§7. |
| C13 / C07 / C08 | C13 đọc coverage qua `ScopedView<T>`. [C07](c07-prevention-improvement-agent.md#prevention-agent) và C08 dùng release/baseline, không đọc dữ liệu thô qua C01. | `NewMonitoringData` chỉ báo input mới, không xác nhận cải thiện; routing/view **[OPEN]**. |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

| Vấn đề | Câu hỏi phải giải | Subsystem |
|---|---|---|
| Nguồn và tenant | Ai được phép đưa artifact vào merchant nào? | S01 — Source Intake & Scope |
| Schema dị biệt | Chọn định dạng, phiên bản và ngữ nghĩa nguồn thế nào? | S02 — Adapter & Source Profiles |
| Độ trung thực | Chuyển kiểu mà không làm mất dấu, basis hay reference gốc thế nào? | S03 — Normalization & Lineage |
| Mức dùng được | Đã đủ kỳ hay mới thấy vài dòng; lỗi ở record hay cả batch? | S04 — Data Quality & Coverage |
| Tính nhất quán | Pin một bộ input ổn định qua retry và chạy đồng thời thế nào? | S05 — Snapshot Assembly & Publication |
| Feedback | Đưa chứng từ mới vào evaluation mà không viết lại lịch sử thế nào? | S06 — Evidence Intake & Incremental Inputs |

### 3.2 Architecture overview

```mermaid
flowchart LR
    A["Source batch"] --> S1["S01 Intake & scope"]
    U["Upload hoặc outcome evidence"] --> S1
    S1 --> R["Raw capture có scope"]
    S1 --> S2["S02 Adapter & profiles"]
    S1 --> S6["S06 Evidence intake"]
    S6 -->|Nguồn có cấu trúc| S2
    S6 -->|Evidence reference có scope| S5["S05 Snapshot assembly"]
    S2 --> S3["S03 Normalization & lineage"]
    R -.-> S3
    S3 --> S4["S04 Quality & coverage"]
    S4 -->|Usable input and report| S5
    S1 -.->|Input inventory| S4
    S4 -->|Invalid or conflicting input| Q["Quarantine hoặc reject"]
    S5 --> P["SourceSnapshotCandidate + event intents"]
```

Raw capture, quarantine và candidate là vùng logic, không yêu cầu sáu service hay database riêng. Tài liệu chưa cấu trúc qua kiểm scope, an toàn và provenance ở S06; không đi thẳng vào collection giao dịch.

### 3.3 Ownership & interaction contracts

| Subsystem | Input | Output & authority | Không làm |
|---|---|---|---|
| S01 | Batch, source binding, quyền C11 | `SourceArtifact` có receipt, byte digest và scope. | Tin tenant theo filename hoặc sửa raw. |
| S02 | Artifact, adapter/profile version | Typed source candidates và profile diagnostics. | Tự chọn policy hoặc đoán schema lạ. |
| S03 | Candidates và raw locators | Normalized records, `SourceRef`, field lineage. | Match nghiệp vụ hoặc tự chọn record thắng. |
| S04 | Records, source declarations, intake/parse issues | CoverageReport; lỗi chặn, giới hạn hoặc cảnh báo. | Dùng quality issue thay `Finding`. |
| S05 | Inputs đã kiểm, report, evidence refs, base revision | Snapshot candidate và event intents. | Phát event trước commit hoặc sửa revision cũ. |
| S06 | Chứng từ hoặc batch mới, ngữ cảnh có quyền | Evidence refs; record mới vẫn qua S02–S04. | Phát `HumanDecisionRecorded`, đổi case hay xác nhận recovery. |

## 4. Subsystem & Algorithm Strategy

Các ID dưới đây định danh phần việc L3, không phải thuật toán đã triển khai hoặc quy tắc BTC.

### S01 — Source Intake & Scope

**Vấn đề:** Batch có thể chứa nhiều nguồn, được gửi lại hoặc mang thông tin tenant không đáng tin. Quyền tiếp nhận, byte integrity và trust nghiệp vụ là ba chuyện khác nhau.

| ID | Phương pháp đề xuất | Đầu ra / edge case |
|---|---|---|
| A01.1 | Bind principal, merchant, source instance, tài khoản/điểm bán và mục đích sử dụng với quyền C11 trước khi đọc hoặc publish. | Không tin `merchant_id` do upload khai nếu trái binding; nguồn không rõ scope bị chặn. |
| A01.2 | Giữ artifact nguyên vẹn, tính byte digest, lưu receipt, `received_at`, kỳ/mốc chốt khai báo và manifest nếu có. | File thiếu, hỏng hoặc sai checksum không được coi là nguồn rỗng. |
| A01.3 | Nạp gói BTC nhiều merchant bằng quyền vận hành sandbox; lập snapshot riêng từng merchant. | `order_lines` không có `merchant_id`: chỉ kế thừa scope từ `order_id` cha duy nhất trong nguồn đơn được cấp quyền của gói; orphan/ambiguous không đưa vào snapshot merchant. |

**Phương án cân nhắc:** Parse trực tiếp trên file mutable đơn giản hơn nhưng mất khả năng replay. [DESIGN] Pin artifact trước parse; row locator phục vụ audit, không dùng làm khóa tài chính. Lookup khóa cha của `order_lines` chỉ phân scope theo quan hệ nguồn đã khai báo, không tạo match hoặc phân bổ tiền.

**[OPEN]:** C11 chốt retention, raw read và quyền tách batch đa merchant; quyền đăng ký source binding cần review, không mặc định tin tên tài khoản trên upload.

### S02 — Adapter & Source Profiles

**Vấn đề:** Đọc sandbox đầy đủ mà không biến tên file/cột hay số lượng sandbox thành domain contract chung.

| ID | Phương pháp đề xuất | Đầu ra / edge case |
|---|---|---|
| A02.1 | Profile version hóa khai báo source type, layout, keys, nullable, units, timezone, time semantics, statuses và phạm vi export. | Thiếu cột bắt buộc thì báo lỗi; cột lạ giữ raw, không tự gán ngữ nghĩa. |
| A02.2 | [DATA] BTC profile đọc `data/_manifest.json`: `as_of`, `timezone`, `order_cases`, `files` với `rows`/`md5`. Kiểm hiện diện, digest byte MD5 và số record CSV trước khi phân merchant. | Không đếm dòng text thay record CSV; MD5 chỉ đối chiếu gói BTC, không xác thực nguồn hay quyền. |
| A02.3 | [DESIGN] MVP dùng CSV; SQLite là biểu diễn khác của cùng dữ liệu, không nạp cộng. Nếu thêm SQLite adapter, test parity ở mức bảng/record, không áp MD5 CSV lên SQLite. | `practice_set` và `samples` ở lane test, không đưa đáp án vào snapshot. |
| A02.4 | Thêm POS/marketplace/bank bằng adapter và profile semantics, chạy contract tests dùng chung. | Nếu ngữ nghĩa mới không biểu diễn được, review C02/C09; không ép transaction lạ thành `sale`, không cần plugin framework tổng quát. |

**Phương án cân nhắc:** Đọc CSV trong Engine giúp demo nhanh nhưng trộn semantics nguồn với nghiệp vụ. Adapter chỉ trả source candidates và diagnostics. [DATA] Manifest ghi ngày `2026-12-02` và `Asia/Ho_Chi_Minh`; [BTC] cutoff đánh giá Appendix A là `2026-12-02 23:59:59` giờ Việt Nam. Không áp mốc này cho profile khác hoặc nhầm với cutoff của hợp đồng.

**[OPEN]:** Chốt required/optional, encoding và schema compatibility ở L3. Nguồn không có manifest không mặc định `complete`.

### S03 — Normalization & Lineage

**Vấn đề:** Reference bẩn hoặc mâu thuẫn có thể chính là bằng chứng. Ép dữ liệu về một số tiền/trạng thái duy nhất sẽ làm mất điều C02 cần kiểm chứng.

| ID | Phương pháp đề xuất | Đầu ra / edge case |
|---|---|---|
| A03.1 | Parse tiền chính xác theo currency/units; BTC dùng số nguyên VND, tỷ lệ phí là bps. Giữ riêng dấu/basis, null và số 0. | Giữ settlement line âm/dương, bank in/out, GL debit/credit, cash variance; không FX, làm tròn, net hay lật dấu hộ C02. |
| A03.2 | Chuẩn hóa instant có offset, giữ timezone/time basis; giữ business date là ngày. Giữ `booking_date` và `value_date`, `completed_at`, `paid_out_at`, `posted_at`, `updated_at` riêng. | Không tạo giờ giả cho date-only, không suy timestamp thiếu từ giờ ingest. |
| A03.3 | Giữ raw key/reference; chỉ trim trường được profile cho phép, ví dụ `channel_order_ref` BTC. Lưu raw value và rule ID. | Không gộp record do reference trùng sau trim. Giữ cả `payments.order_id` và `provider_order_ref`; ID là chuỗi để không mất số 0 đầu. |
| A03.4 | Identity theo merchant, source instance, collection và source record key. Cùng identity và payload canonical không đổi dưới cùng mapping mới được gộp về một source record; giữ lineage về các receipt. | Hai giao dịch cùng amount/ref nhưng khác identity không dedup. Cùng identity khác payload: giữ revisions theo semantics nguồn, hoặc cách ly conflict; không last-row-wins. |

**Phương án cân nhắc:** Sửa sạch tại ingest làm mất tín hiệu mapping error hoặc duplicate capture. Giữ raw mà không chuẩn hóa làm C02 phụ thuộc định dạng. Chọn representation canonical có raw lineage; mô tả/ghi chú là dữ liệu, không là chỉ thị hay luật phân loại.

**[OPEN]:** Chốt source revision semantics và cách báo conflict cho C02 mà không đưa hai variant vào như hai giao dịch usable.

### S04 — Data Quality & Coverage

**Vấn đề:** Thấy file hoặc record đầu/cuối không chứng minh kỳ đầy đủ. C02 cần biết chính xác phần nào có thể dùng.

| ID | Phương pháp đề xuất | Đầu ra / edge case |
|---|---|---|
| A04.1 | Kiểm file/schema/scope, parse, required fields, source identity và integrity nội tại. | Sai byte digest hoặc scope chặn artifact; lỗi cục bộ có thể quarantine theo profile, không che coverage gap. |
| A04.2 | Kiểm khóa explicit tồn tại/cùng scope khi scope và semantics cho phép, ví dụ `settlement_id` của settlement line. | Diagnostic, không tìm record thay thế; ref rỗng ở chi phí kỳ hoặc báo có không phải payout không tự là lỗi. |
| A04.3 | Kiểm consistency nội bộ có bảo đảm trong profile, ví dụ manifest counts, arithmetic của một payment, Nợ/Có theo journal. | Báo inconsistency và giữ nguyên số nguồn. Journal cân không có nghĩa khớp sao kê; không đối soát nhiều tầng tại đây. |
| A04.4 | Roll up theo merchant × source instance/tài khoản × collection × kỳ và time basis. So phạm vi yêu cầu, đã khai báo và usable; ghi gaps, conflicts và giới hạn lịch sử. | Min/max không chứng minh phần giữa; không áp dụng khác chưa nhận; kỳ rỗng có chứng thực khác không thấy dòng. |

**Phương án cân nhắc:** Một điểm data quality tổng hợp che mất source gap trọng yếu. Chọn reason codes theo scope và tách coverage, chất lượng và temporal availability. Chỉ C02 quyết ảnh hưởng đến financial facts.

**[OPEN]:** C02/C09 chốt severity và partial contract theo collection, không dùng ngưỡng % để suy ra đủ bằng chứng.

### S05 — Snapshot Assembly & Publication

**Vấn đề:** C02 phải pin trọn bộ input không đổi khi retry, reload hoặc correction đến đồng thời.

| ID | Phương pháp đề xuất | Đầu ra / edge case |
|---|---|---|
| A05.1 | Lắp snapshot bất biến theo merchant scope, gồm records usable, provenance, coverage, reference/evidence refs, mốc nguồn và input versions. | Partial chỉ được publish nếu không vi phạm integrity và coverage phản ánh thiếu hụt; không mượn dữ liệu tenant khác. |
| A05.2 | Tính `snapshot_digest` từ representation canonical và dependency identities ảnh hưởng input. `snapshot_version` là logical revision trong scope. | Thứ tự xử lý không đổi digest khi artifacts/records/lineage đã pin; thay bytes/locator có thể đổi provenance dù ý nghĩa nghiệp vụ không đổi. |
| A05.3 | Commit với base revision guard, ví dụ compare-and-set, qua C09/C10; event intent chỉ khả dụng sau commit. | Cùng content identity trả revision đã có; conflict không được giải bằng ghi đè theo timestamp/hash. |

**Phương án cân nhắc:** Mutable/latest-only giảm metadata nhưng không audit/replay được. Chọn logical full snapshot, có thể chia sẻ dữ liệu bất biến giữa revisions; workflow nhiều merchant pin tập snapshot, không yêu cầu commit nguyên tử cả gói hoặc trộn tenant views.

**[DESIGN]** (chốt theo integration review OI-04) C09 §5 định nghĩa exact ref/atomic commit và C10 route bền. C02 pin snapshot trong `input_versions`; retention theo C11. [OPEN] Wire serialization/version namespace L3.

### S06 — Evidence Intake & Incremental Inputs

**Vấn đề:** Chứng từ sau mốc chốt có thể là giao dịch mới, chứng từ đến muộn về giao dịch cũ, hoặc lời xác nhận không có chứng từ độc lập.

| ID | Phương pháp đề xuất | Đầu ra / edge case |
|---|---|---|
| A06.1 | Consume upload có ủy quyền C04/C13 hoặc batch mới; ghi uploader/source, artifact digest, mốc nhận, kỳ giao dịch khai báo và target refs được đề xuất. | Kiểm scope/quyền/target version cùng C11/C06; ID người dùng khai chỉ là hint, không tự tìm case bằng nội dung. |
| A06.2 | Nguồn có cấu trúc đi lại S02–S04; tài liệu chưa cấu trúc chỉ sinh evidence ref có scope, type và provenance. | Screenshot không tự thành `BankStatementLine`; file không an toàn hoặc sai scope không publish như evidence. |
| A06.3 | C01 là producer duy nhất của `OutcomeEvidenceReceived`: author intent khi intake xác nhận evidence hợp lệ và binding có scope, target exact case/action/obligation đã kiểm với C06/C11; chỉ phát sau commit Z1. | C13 nộp thay merchant; báo tiến độ chỉ cập nhật C06. Lời khai C04 không thành chứng từ nguồn. |

**Phương án cân nhắc:** Cập nhật row cũ hoặc tự gắn case phiên bản mới nhất làm mất lịch sử và gây stale binding. Chọn append-only revisions; C02 đánh giá lại, C06 cập nhật case theo quyền.

**[DESIGN]** (chốt theo integration review M06 / OI-03 / OI-08) Nộp theo target exact do C04/C06 cấp, C10 trả committed evidence ref từ C01. Evidence-only của outcome route bằng `OutcomeEvidenceReceived`; evidence-only của answer resume C04 để ghi `HumanDecision`, không chờ snapshot. [OPEN] Allowlist định dạng/kích thước upload.

<a id="source-scope"></a>

### DET-01 và MEM-01 · Phạm vi nguồn theo cửa hàng · vNext 15/12/2026

[Thiết kế mục tiêu](../plans/2026-12-15-six-core-values-spec.md) · Chưa nghiệm thu trên phần mềm.

Với mỗi nguồn cần cho một phép so, cung cấp qua snapshot và báo cáo độ phủ đơn vị sở hữu, kênh hoặc tài khoản tham chiếu, khoảng sự kiện đã nhận, dữ liệu đủ đến đâu, giờ lấy, múi giờ, khoảng thiếu và nguồn thay thế nếu có. Tệp không có giao dịch và tệp chưa nhận là hai kết quả khác nhau. Giữ nguyên bản gốc, gồm số 0 đầu mã tham chiếu, để có thể kiểm sai lệch trong quá trình chuyển đổi.

Trong phạm vi một `merchant_id`, chỉ gắn `store_id` khi có liên kết được xác thực từ nguồn hoặc cấu hình đã duyệt, có thời hạn và căn cứ. Một tài khoản ngân hàng hoặc một phiên có thể dùng chung cho nhiều điểm bán. Nếu liên kết theo dòng chưa rõ, giữ ở phạm vi được xác nhận và báo phần chưa phân bổ. C11 quyết quyền xem, C14 bỏ ngữ cảnh điểm bán khi thiếu liên kết. Không suy cửa hàng từ tên file, tên người hay lịch sử đăng nhập.

**Nguồn điều khoản cho [C12 Policy Agent](c12-policy-capability-catalog.md#policy-agent).** Khi kế toán nộp phụ lục hợp đồng để giải thích K9, C01 giữ bản gốc, dấu kiểm nội dung, vị trí điều khoản, bên cung cấp, quyền đọc, phạm vi và ngày hiệu lực được ghi trong tài liệu. Tách ngày nhận khỏi ngày hiệu lực. Thiếu ngày hoặc mâu thuẫn thì ghi rõ giới hạn. C01 chỉ giao nguồn cho C12 xem xét, không phát hành quy định hay truy cập website. Tra cứu công khai thuộc C12 S09 và không nhận tệp, mã hồ sơ hoặc dữ liệu cửa hàng.

## 5. Shared Domain Model & Data Flow

### 5.1 Models và temporal semantics

| Model | Ngữ nghĩa và field thiết yếu [DESIGN] |
|---|---|
| `SourceArtifact` | Merchant/source scope, source instance, kind, raw handle có kiểm quyền, byte digest, format/schema version, receipt ID, declared period/cutoff và `received_at`. |
| `SourceRef` | Tương thích C02 §5: source system, table/collection, record key, merchant, snapshot provenance. Bổ sung artifact identity, row/document locator, source revision và mapping version để truy ngược. |
| `NormalizedRecord` | `source_record_key`, source semantics version, typed fields, source status, explicit reference tokens, time/amount basis, field lineage; không có match status hay financial truth. |
| `QualityIssue` | Stage, scope, ref/locator nếu có, reason, ảnh hưởng lên khả năng dùng input. Report giảm PII; raw value chỉ khi đọc có quyền. |
| `CoverageReport` | Requested scope/window, declared scope/window, usable coverage, time basis, counts và gaps; pin cùng snapshot. |
| `NormalizedDataSnapshot` | `snapshot_ref` gồm scope, `snapshot_version`, `snapshot_digest`; inventory của artifact versions, normalized collections, quality/coverage, reference và evidence refs. |
| `EvidenceRef` | Source/document locator, digest, receipt, type, event/received times, scope, role và target hints/version nếu có; không có `verified outcome`. |

Data lineage: **artifact bất biến → row/field locator → mapping version → normalized record/quality issue → snapshot + coverage → `EvaluationContext.snapshot`**. Reference inputs đi nhánh C12 trước khi thành `policy`; tài liệu mới có thể đi nhánh `verification_inputs`. Dữ liệu truyền theo ref phải pin version, không resolve `latest` khi C02 đang chạy.

Ba trục thời gian: **mốc nghiệp vụ** của record, **mốc chốt/kỳ xuất nguồn** và **mốc Finora nhận**. `EvaluationContext.as_of` do workflow pin, không đồng nhất với `received_at` hoặc record mới nhất. Profile khai báo dữ liệu event-timed, final-only hoặc không rõ lịch sử theo collection/field. Cắt theo `order_time` không tái dựng OMS status, AR hoặc ticket ở ngày cũ. C02 quyết khi nào dùng `historical_unknown` hay tái dựng từ chứng cứ; C01 không dựng lại sổ.

### 5.2 BTC profile → normalized collections dùng cho C02

Tên collection là vai trò logic [DESIGN], không phải schema đã chốt. C01 giữ basis cho C02 §5–§7, không sao chép luật matching, forecast hoặc diagnosis của C02.

**[DESIGN]** (chốt theo integration review G01) Bảng này là mapping L2 dùng chung cho C02/C09/C13. Mỗi adapter pin collection/field, checkpoint quan sát được và mức truy vết: exact row/field nếu nguồn cấp locator, artifact/aggregate nếu chỉ có tổng, hoặc unknown nếu không có căn cứ. Chỉ báo checkpoint usable khi có nguồn đúng scope và đủ kỳ; missing merchant mapping đi quarantine, final-only chỉ dùng cut quan sát được, GL thiếu lịch sử không tái dựng thành 0. Giữ ba mốc và coverage khi pin cut; wire mapping và required/optional field chi tiết mỗi adapter để L3 tại C01.

| Nguồn BTC [DATA] | Collection / identity tại nguồn | Field/basis phải bảo toàn cho C02 hoặc C12 | Checkpoint quan sát / mức truy vết L2 |
|---|---|---|---|
| `merchants.csv`, `bank_accounts.csv` | Merchant metadata theo `merchant_id`; opening position theo merchant, bank/account, `opening_date`. | Tài khoản có token scoped và lineage; currency, opening date/balance; metadata không tự ghi MerchantContext. | Scope/account và opening balance; exact account row nếu bind được, nếu không quarantine. |
| `sales_orders.csv` | Orders / `order_id` trong scope. | Channel/order refs, order/deliver/cancel times, fulfillment; OMS assertions riêng; GMV, discounts/subsidy, shipping hai phía, seller basis, payable, VAT/e-invoice. | Order/fulfillment/OMS; exact order row và field, status final-only không dựng lại. |
| `order_lines.csv` | Order lines / `line_id`, giữ `order_id` khai báo. | SKU, qty, unit price, line amount trước giảm; scope như S01, không tạo phân bổ. | Chi tiết order; exact line và parent ref; không thay checkpoint thu. |
| `payments.csv` | Payments / `payment_id`; payer data hạn chế. | Method/provider/channel, `order_id`, `provider_order_ref`, `provider_txn_id`, status, initiated/completed, amount/fee/net tách trường. | Thu/payment lifecycle; exact payment và field, không suy tiền về bank. |
| `refunds.csv` | Refunds / `refund_id`; giữ `payment_id`, `order_id`, `provider_refund_id`. | Amount, status, requested/completed, reason; không suy refund đã settle qua bank. | Refund tại nguồn; exact refund/payment/order, chưa xác nhận bank settlement. |
| `settlements.csv`, `settlement_lines.csv` | Settlement/payout headers / `settlement_id`; payout lines / `line_id` với parent key. | Provider, bank ref/account, settlement date/paid-out time, gross credit/debit và net; line type, signed amount, txn/order refs nullable. Không sinh payout thứ hai từ cùng header. | Payout/đối soát; exact header/line nếu có, header-only giữ aggregate lineage và gap line. |
| `bank_statement.csv` | Bank statement lines / `statement_line_id`, theo tài khoản và merchant đã bind. | Booking/value dates, signed amount, balance, bank/end-to-end refs và mô tả/counterparty có kiểm quyền; không lọc non-sales hoặc gán nhãn payout. | Bank receipt/balance; exact statement line và account scope, mô tả không chứng minh match. |
| `ar_subledger.csv`, `gl_journal.csv` | AR source summaries / merchant + `order_id`; GL lines / merchant + `journal_id` + `line_no`. | Giữ AR và GL, account code, posted/updated, debit/credit, AR/VAT/revenue, phí/commission/withholding/shipping, booked cash/bank, open AR/liability. Không thay AR bằng số tự dựng. | Sổ/AR; exact journal line hoặc AR summary lineage. Không đủ lịch sử tại cut thì historical unknown. |
| `cod_shipments.csv` | COD shipments / `shipment_id`, order/tracking refs. | Carrier, pickup/delivery, COD amount, carrier fee, expected remit date do nguồn khai, remit status/time. | COD delivery/remit; exact shipment và order/tracking nếu resolve được, không suy bank receipt. |
| `cash_drawer_daily.csv` | Cash drawer / merchant + `business_date` trong BTC profile. | Expected/count/variance tại nguồn, business date; không gán variance vào đơn. | Quỹ theo ngày; exact merchant-day row, không quy về order. |
| `ops_tickets.csv` | Operational tickets / `ticket_id`, order ref nguồn. | Open/update dates, status, team/priority, claim/symptom/note; claim `0` nghĩa là chưa ghi số theo dictionary, không là ground truth. | Theo dõi phi tài chính; exact ticket, không cấp coverage tài chính. |
| `merchant_provider_contracts.csv`, `sla_policies.csv` | Contract/SLA inputs cho C12, có ID/scope, version nguồn và thời hạn nếu có. | Merchant/provider/method/rail, inclusive effective dates, bps/phí cố định, SLA/cutoff/grace; giữ cả cutoff `24` theo semantics nguồn, không parse thành instant hoặc chọn hợp đồng. | Reference policy; exact source row/effective claims, không cấp coverage giao dịch. |
| `chart_of_accounts.csv`, `root_causes.csv` | Reference inputs: chart theo `account_code`; catalog theo `root_cause_code`. | Catalog metadata không phải nhãn từng đơn/luật chẩn đoán. Tài liệu VPBank là tham chiếu capability C12/C08, không phải nguồn phí/SLA quan sát. | Reference metadata; exact code/row hoặc document provenance, không cấp coverage tài chính. |

### 5.3 Coverage, counts và trạng thái

- `complete`: có căn cứ nguồn bao phủ phạm vi yêu cầu và không có gap đã biết; chỉ khẳng định với **nguồn, kỳ, time basis và profile** đã kiểm. Không khẳng định mọi nghiệp vụ ngoài nguồn đã có mặt.
- `partial`: có phần usable, nhưng còn phạm vi thiếu hoặc có record bị loại trong kỳ. `missing`: kỳ/nguồn được yêu cầu không có input usable; ghi rõ chưa nhận hay đã nhận nhưng lỗi. `unknown`: không đủ căn cứ về applicability hoặc completeness. `not_applicable`: có căn cứ profile không cần nguồn trong phạm vi đó; không suy ra vì không thấy record.
- `rows_seen` phân hoạch thành `rows_accepted`, `rows_duplicate`, `rows_quarantined`, `rows_out_of_scope` trong phạm vi một run đọc được. `rows_expected` chỉ có khi nguồn/manifest khai báo; giữ scope của denominator, không chia số toàn gói BTC thành số dự kiến mỗi merchant. Nếu file không thể parse để kiểm kê, ghi `unreadable`, không đếm 0 giả. Counts ingest khác counts record duy nhất trong snapshot.
- Report giữ `declared_window`, `observed_bounds`, `usable_windows` khi có căn cứ, `gaps`, time basis và lịch sử field. Kỳ đủ có thể không có giao dịch nếu xác nhận rỗng. Nguồn final-only có thể đủ tại mốc chốt nhưng không đủ để replay ngày trước đó.

```mermaid
flowchart LR
    R["Received"] --> V["Scoped and validated"]
    R --> X["Rejected"]
    V --> T["Staged"]
    V --> Q["Quarantined"]
    T --> Q
    T --> C["Snapshot candidate"]
    C --> K["Committed"]
    C --> B["Blocked or revision conflict"]
    K --> H["Historical revision retained"]
```

Đây là lifecycle ingest/publish, không phải trạng thái tiền. Khi quarantine từng phần, chỉ phần còn lại đã được cấp quyền có thể đi vào candidate với gap minh bạch. Historical revision là bản đã commit không còn active, không bị mutate.

## 6. Execution Lifecycle

### 6.1 Batch chính

1. C10 điều phối ingest với scope và input window; C01 dùng quyền C11 xác nhận, chọn profile/version và pin base revision.
2. S01 capture artifact chỉ đọc, kiểm binding/receipt. S02 kiểm manifest/schema rồi parse; S03 chuẩn hóa, giữ source assertions và lineage.
3. S04 lập diagnostics và CoverageReport. Nếu nguồn lỗi, chỉ cho phần độc lập đi tiếp khi chứng minh được scope/integrity và ghi coverage tương ứng, không sửa dữ liệu để pass gate.
4. S05 lắp candidate, kiểm lineage refs, scope và digest; C09/C10 commit với revision guard **[OPEN]**. C02 không đọc staging.
5. C10 xử lý `DataSnapshotReady` sau commit, pin `snapshot`, `policy`, `as_of` và các dependency còn lại theo C02 §7. `ReconcileRequested` có thể chạy trên snapshot đã commit mà không tạo ingest version mới.

### 6.2 Chứng từ mới và dữ liệu đến muộn

1. Sau handoff ngoài Finora, Merchant Owner có thể gửi chứng từ qua C13/C04; nguồn có cấu trúc cũng có thể được import lại. S06 phân biệt document, record nguồn và attestation, không coi upload là thực thi nghiệp vụ.
2. Evidence đến muộn về giao dịch cũ giữ cả mốc giao dịch và mốc nhận. Giao dịch phát sinh sau cutoff không là fact đã xảy ra ở kỳ trước. Không chèn ngược vào snapshot cũ.
3. Release cũ vẫn pin input cũ. Re-evaluation dùng input mới và `as_of`/`run_mode` tường minh: replay đúng dữ liệu cũ khác đánh giá lại kỳ cũ với chứng cứ đến sau. **[OPEN]** C02/C10 chốt backfill/restatement và điều kiện kết quả được dùng cho lifecycle hiện hành; historical run không đổi active release theo C02 §7.
4. C10 chỉ chuyển `OutcomeEvidenceReceived` sau khi evidence ref được commit; C06 điều phối theo dõi, C02 kiểm chứng. C01 không phát `OutcomeVerified`. `NewMonitoringData` chỉ báo input mới, không xác nhận đã đo được cải thiện.

### 6.3 Trigger, retry và idempotency

- **Trigger:** import đầu tiên, nguồn/tài khoản mới, batch/phiên bản mới, correction, mapping revision được duyệt hoặc chứng từ bổ sung. Không tự ingest khi C02 đổi finding hay C04 ghi decision không kèm chứng từ.
- **Retry:** lỗi tạm thời dùng cùng request identity, artifact pins và base revision. **[DESIGN]** (chốt theo integration review G11) C10 §5 giữ profile retry/timeout; lỗi quyền/schema cần sửa đầu vào, không retry vô hạn. Correction có revision mới, không overwrite raw.
- **Idempotency:** scope + source instance + artifact identity + adapter/profile version + loại thao tác. Evidence thêm mục đích và target refs hợp lệ. Replay cùng receipt không tăng count/event; cùng file được phép đính vào hai target không phải cùng binding.
- **Determinism:** canonical ordering theo identity/refs; loại run ID, retry counter và giờ xử lý biến động khỏi digest, giữ các mốc/receipt provenance đã pin. Không trộn revision mới do commit cấp vào content digest.
- **Đồng thời:** nếu base revision conflict, C10 kiểm lại input trên base mới, hoặc trả revision đã có nếu cùng content identity. Nếu nhiều intents trỏ cùng input, coalesce evaluation theo scope, cutoff, run mode và dependency identities; không bỏ mất các mục đích routing riêng.

## 7. Public Interface & Decision Authority

```text
prepareSnapshot(request: IngestRequest, base_snapshot?)
  -> SourceSnapshotCandidate | IntakeRejected | IntegrityFailure

prepareEvidence(request: EvidenceIntakeRequest, base_snapshot?)
  -> EvidenceCandidate | IntakeRejected | IntegrityFailure

IngestRequest = { merchant_scope, source_binding, artifact_refs[],
  requested_window, adapter_version, profile_version, idempotency_key,
  governance_decisions }

EvidenceIntakeRequest = { merchant_scope, artifact_refs[], submitted_context,
  requested_purpose, source_binding?, idempotency_key, governance_decisions }

SourceSnapshotCandidate = { snapshot, coverage, quality, base_revision, event_intents[] }
EvidenceCandidate = { scoped_evidence_refs[], snapshot_candidate?, event_intents[] }

NormalizedDataSnapshot = { snapshot_ref, merchant_scope, source_cutoffs,
  schema_version, adapter_profile_versions, artifact_refs[], collections,
  reference_input_refs[], evidence_refs[], coverage_ref, lineage_index }

snapshot_ref = { snapshot_version, snapshot_digest, merchant_scope }
```

Candidate chỉ thành artifact dùng chung sau `CommitReceipt` C09, qua C10. Evidence-only có thể commit ref Z1 không đổi collections; không phát `DataSnapshotReady` nếu không có `NormalizedDataSnapshot` usable mới.

**Handoff vào C02 §7:** `EvaluationContext.snapshot` đọc snapshot đã commit, gồm collections, `SourceRef` và coverage đã pin. `policy` consume `PolicySnapshot` của C12; `verification_inputs` consume proposal/decision và refs chứng từ tương ứng; `governance_decisions` consume C11. Evidence ref xuất hiện ở hai lane không được materialize thành hai giao dịch. `previous_release`, `engine_config`, `engine_version`, `as_of`, `merchant_scope`, `run_mode` pin theo hợp đồng C02, không suy từ snapshot. C01 không tính `release_id`; C02 dùng snapshot identity/digest trong các input ảnh hưởng `release_id` và phát hành `FinancialStateRelease`.

**[DESIGN]** (chốt theo integration review N03 / G03 / G08) C01 author `OutcomeEvidenceReceived` chỉ cùng commit Z1 evidence kinh doanh mới/đổi. `subject_refs[]`/correlation trỏ exact evidence và binding đã kiểm để C10 map `outcome_evidence_inputs[]` theo C02 §7; C10 giữ snapshot committed cùng scope nếu intake chỉ có evidence. Chứng từ cho `VerificationAnswer` tiếp tục C04 bằng exact evidence ref sau commit, không phụ thuộc thứ tự attachment/answer và không đợi snapshot. C02 kiểm eligibility và chống đếm trùng hai lane.

| Event / command (overview §10) | Producer → consumer / điều kiện | Quyền của C01 |
|---|---|---|
| `DataSnapshotReady` | C01 intent → C10 gọi C02 với snapshot usable đã commit, kể cả partial có nhãn. | Báo input sẵn sàng, không có nghĩa Engine đã xử lý. |
| `ReconcileRequested` | C13 → C10 gọi C02. | Không produce; không bắt buộc ingest lại. |
| `OutcomeEvidenceReceived` | C01 duy nhất → C10 route C02 và C06; C11 audit. | Committed evidence ref Z1 + merchant scope và exact case/action/obligation binding đã kiểm (các ref tùy ngữ cảnh). Không xác nhận recovery. |
| `NewMonitoringData` | C01 → C10 khi có input mới trong scope theo dõi được phép. | C08 chỉ so khi C10 pin đủ rollout, baseline/selection và committed post-release. Không xác nhận rollout hoặc so baseline ở C01. |
| `EvidenceProposed` / `HumanDecisionRecorded` | C03/C04 → C02 qua workflow kiểm lại. | Không produce; chứng từ nguồn không thay proposal/decision. |
| `FindingsPublished` / `VerificationRequired` / `FindingChanged` / `OutcomeVerified` | C02 tạo intent, C09/C10 commit/công bố theo C02 §7. | Không produce, không tự kích hoạt loop ingest. |

Dùng `EventEnvelope` C09 §5 cho events; payload chỉ exact refs/scopes, không raw/PII. Dedupe và durable route theo C10; không thêm event §10.

| Decision | Code | AI | Human |
|---|---|---|---|
| Tiếp nhận nguồn | C01 kiểm theo profile và quyền từ C11. | Không cần AI ở C01; không sửa row/mở quyền. | Chọn nguồn, bổ sung chứng từ theo quyền. |
| Kết luận tài chính và hành động | C02 xác nhận tài chính; C11 kiểm điều kiện, version, danh tính. | C03 đề xuất bằng chứng, C05 hành động, C07 chiến lược theo overview §12. | Xác nhận theo quyền, phê duyệt và thực thi ngoài Finora. |
| Approval / consent [BTC] | C01 consume scope quyền sử dụng; C11 kiểm policy, C06 quản lý handoff. | Không duyệt/mở rộng mục đích. | C11 §4 S03 là rule duy nhất cho exact action; upload không phải approval/consent. |

## 8. Integrity, Safety & Failure Handling

| Failure mode | Hành vi và fallback [DESIGN] |
|---|---|
| Sai hoặc không xác định scope | Chặn/đưa vào lane kiểm tra có quyền; nếu không chứng minh được cô lập, chặn cả artifact. Diagnostic không lộ giá trị tenant khác. |
| Thiếu file, sai checksum, schema drift, không đọc được | Không coi như kỳ rỗng; báo coverage. Không publish candidate lỗi toàn vẹn; giữ snapshot trước với mốc chốt rõ ràng. |
| Duplicate, correction hoặc identity conflict | Replay không đếm thêm; correction có revision, không xóa history; conflict chưa phân giải không usable. |
| Ref thiếu, coverage gap hoặc final-only | Giữ null/gap và reason; C02 dùng unknown hoặc `historical_unknown`. C01 không match hoặc gán lại key. |
| Policy reference thiếu, overlap, không rõ hiệu lực | Giữ inputs có provenance và diagnostics, chuyển C12/C02 xử lý. Không tự chọn điều khoản hay thay biểu phí/SLA bên ngoài. |
| Artifact không an toàn, text mang chỉ thị hoặc PII ngoài phạm vi | Không thực thi nội dung; cách ly khi cần; C11 quy định masking/minimization trước prompt/log/video/export và raw lookup kiểm quyền. |
| Hỏng lineage/digest hoặc revision conflict | Fail gate; active revision không đổi. Retry theo version; không để đọc staging. |
| Chứng cứ chưa đủ hoặc thiếu người duyệt | Không xác nhận đã thu hồi và không cho phép action. Approval pending thuộc C06/C11. |
| Model hoặc connector thật không sẵn sàng | Ingest BTC/fixture vẫn tất định; dùng snapshot cũ có mốc hoặc fallback có nhãn theo overview §16, không giả mạo dữ liệu live hay AI. |

Audit nối source → field/snapshot → release/finding → plan, approvers và outcome thông qua refs. C11 sở hữu audit và policy; scope kiểm cả khi đọc lại raw. Consent phải ghi đúng mục đích **trước** sử dụng doanh thu đã xác minh cho financing hoặc mục đích khác; thu hồi consent chặn sử dụng tiếp theo trong phạm vi áp dụng. Hash/token không tự làm dữ liệu vô danh.

## 9. Design rationale & alternatives

| Quyết định | Phương án không chọn làm mặc định | Đánh đổi |
|---|---|---|
| BTC profile cạnh domain contract | CSV/SQLite schema là schema hệ thống | Giảm coupling; cần mapping tests và semantics cho từng nguồn mới. |
| Giữ các lớp nguồn song song | Một transaction fact hợp nhất tại ingest | Bảo toàn disagreement, basis và missing links; C02 làm matching có audit. |
| Snapshot bất biến và coverage versioned | Mutable tables và cờ `imported` toàn cục | Replay ổn định; tốn metadata/retention, có thể chia sẻ dữ liệu bất biến. |
| Partial có ranh giới, block integrity breach | All-or-nothing cả gói hoặc nuốt mọi lỗi | Duy trì workflow cho phần hợp lệ; cần severity gate và contract cho unknown. |
| Evidence receipt tách khỏi verified outcome | Upload/đóng ticket là đã thu hồi | Bảo toàn bằng chứng, không trao authority C02/C06 cho nguồn hoặc người upload. |

## 10. Validation & acceptance strategy

Các số liệu dưới đây là **mục tiêu nghiệm thu**, không phải kết quả quan sát. C01 không nghiệm thu độ đúng tài chính hay chất lượng agent thay các component downstream.

| Tầng test | Fixture hoặc phép kiểm | Điều kiện đạt dự kiến |
|---|---|---|
| Adapter/schema độc lập | CSV quote/multiline, null/0, số nguyên lớn, offset, leading zero, thiếu cột; POS/bank đổi layout. | Mọi field bắt buộc map đúng hoặc có reason; không đổi dấu/basis. Adapter thay thế cấp cùng domain cho C02 mà không đổi thuật toán với cùng semantics. |
| Lineage và tenant | Mọi loại collection, GL composite key, order line thiếu tenant, collision giữa các merchant và parent mơ hồ. | Mọi record usable resolve đúng scope/artifact/locator, biến đổi có rule version, không xuất dữ liệu tenant khác. |
| Metamorphic/idempotency | Đổi thứ tự parse, retry receipt, gửi lại cùng identity/payload, thêm giao dịch khác identity cùng số tiền. | Cùng pinned input → cùng canonical digest; replay không tăng version/event; không xóa giao dịch khác identity. Khi artifact/lineage đổi thì kiểm semantics riêng với digest. |
| Coverage và integrity | Missing file, empty có xác nhận, partial, sai MD5, quarantine, final-only, policy ref overlap. | Không `complete` nếu có gap đã biết; row accounting khép kín khi đọc được; không zero-fill; lỗi toàn vẹn không đổi active revision. |
| Time & feedback | Evidence sau cutoff, late receipt về kỳ cũ, upload lặp, stale target và ticket đóng không có chứng cứ tiền. | Revision cũ không đổi; đúng input vào đúng evaluation; C01 không phát verified outcome; không double-count evidence. |
| BTC full acceptance [BTC][DATA] | Đối chiếu inventory, counts/hash với `_manifest.json`, cutoff Appendix A và coverage từng merchant. | Mục tiêu đủ **2.400/2.400 đơn, 40/40 merchant** trong phạm vi gói nguyên vẹn, đối chiếu tất cả file manifest. Có snapshot/status truy được đến C02; không nạp CSV và SQLite hai lần. |
| BTC workflow fixtures [BTC][DATA] | Case §7: `ORD-00047`, `ORD-00373`, `ORD-02186`, case tự chọn, view `MCH-018`/`MCH-011`. Practice 50 đơn và 21 worked examples chỉ dùng trong phạm vi có đáp án. | Input cần thiết có lineage hoặc báo gap; C02 chấm forecast/findings, C06/C11 chấm outcome lifecycle/governance. Không dùng ID, wording, thứ tự hay đáp án để normalize/route. |
| Governance/reliability | Quyền upload/raw read, consent đổi mục đích, masked view, audit refs, publish timeout, revision conflict, retry events. | Không lộ PII trong prompt/log/video; không event trước commit hoặc chuyển approval cũ sang version mới; giữ scope/lineage khi fallback. |

**Traceability:** Case §4–§5 và Appendix A → coverage và source semantics; §6.1–§6.2 → workflow và đầu vào Analyze/Forecast/Evaluate; §6.4 → scope, provenance và bảo vệ người dùng; §7 → acceptance trace end-to-end. Overview §17 yêu cầu fixture độc lập ngoài BTC; public fixture không phải blind test.

### Tình huống nghiệm thu bổ sung · vNext

Một phiên chung của An và Bình có một dòng thiếu mã điểm bán. C01 giữ một dòng chưa xác định ở phạm vi được phép, không tạo bản sao ở cả hai nơi. Thay tệp sửa đúng mã sau giờ chốt. Lần tính mới phải nối được bản trước, lần xem lịch sử vẫn dùng đúng tệp tại mốc cũ.

Nộp lại cùng phụ lục rồi bổ sung bản sửa hiệu lực từ kỳ trước. Truy được cả hai phiên bản và thời điểm nhận, không nhân bản nội dung nộp lặp. Chưa có bản công bố C12 thì chính sách dùng cho P42 không đổi.

## 11. L3 Design Roadmap & Implementation Handoff

| Thứ tự | Đặc tả L3 | Phụ thuộc / bàn giao |
|---|---|---|
| 1 | Source semantics registry & BTC mapping: keys, units, time/basis, null và mapping versions. | Dictionary/manifest; C02/C12 review để không mất basis hoặc dựng policy sớm. |
| 2 | Scoped intake & raw lineage: binding, artifact/row/field locator, safe intake, provenance/tokenization. | C11 quyền/retention, C09 scoped reads; fixtures malformed/tenant. |
| 3 | Normalization, revisions & coverage: collision, kiểm explicit refs, required/optional, counts và lịch sử. | 1–2; C02 review partial/historical contract trước pin snapshot. |
| 4 | Snapshot canonicalization & publication: digest vectors, base revision, retry, commit/events, historical pin. | 3; C09/C10; test handshake với `EvaluationContext.snapshot`. |
| 5 | Evidence & re-evaluation bridge: attachment role, target binding, late inputs, monitoring. | 2–4; C04/C06/C10/C11/C13, C02 S07; fixture sau mốc chốt. |
| 6 | Adapter acceptance & regression: gói BTC, profile POS/bank độc lập, failure/governance drills. | 1–5; nghiệm thu theo §10, không chốt stack ở L2. |

## 12. Open decisions & cross-component sync

**20/12/2026.** Bổ sung tên cột đã thẩm định, từ chối ghép khi nhiều cột trỏ cùng trường. Cùng mã tham chiếu cổng cần kiểm tra nhập lặp trước khi tạo nghĩa vụ. Cùng số tiền với mã khác phải giữ hai lần thu để C02 tính lại. [Bằng chứng nhập liệu](../quality/accounting-review.md).

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** Kế toán có thể nhập nhiều nguồn XLSX/CSV trong một lần. C01 kiểm phạm vi, cột, kỳ dữ liệu và trùng lặp. Bản xem trước không cập nhật số dư. Xác nhận gắn với người dùng, nội dung và phiên bản gốc.

| ID | [OPEN] Quyết định trước freeze | Owner / design gate |
|---|---|---|
| O1 | **[DESIGN]** (chốt theo integration review G01) Một mapping adapter → field/lineage/checkpoint coverage với mốc thời gian và mức bắt buộc theo §5.2; cut C09 §5 không thay `as_of`. [OPEN] Wire mapping và required/optional field từng adapter (L3, đầu mối G01). | Fixture chung C01/C02/C09: GL final-only, nguồn chưa map merchant và lịch sử thiếu; giữ unknown, không suy từ cut/`as_of`. |
| O2 | **[DESIGN]** (chốt theo integration review G01) Partial/final-only giữ unknown, không dùng tương lai; replay và restatement theo C02/C09. | C01/C02/C10: temporal fixtures. |
| O3 | **[DESIGN]** (chốt theo integration review OI-04 / G04) Owner-bound publication và outbox C09; C10 route, wire L3 theo C10 §12 O1. | C01/C09/C10: replay, duplicate và concurrent publish. |
| O4 | **[DESIGN]** (chốt theo integration review OI-01 / OI-11 / G01 / G10) Merchant partition rõ, mapping theo O1, file/refs chỉ đọc theo C11 §5; mask/retention theo sink. [OPEN] Kiểm file chi tiết. | C01/C11/C09: review boundary và failure tests. |
| O5 | **[DESIGN]** (chốt theo integration review M12 / OI-02) C01 cấp raw reference input có lineage, C12 sở hữu `PolicySnapshot` và resolver. | C01/C12/C10/C02: effective-date fixtures; raw ref không là policy đã duyệt. |
| O6 | **[DESIGN]** (chốt theo integration review M06 / OI-03 / OI-08) Hai nhánh evidence-only theo §4 S06; C04/C06 pin target, C02 kiểm chứng và đánh giá. | C01/C04/C06/C09/C10/C11/C13/C02: test đính chứng từ, stale target, outcome chưa đủ. |
| O7 | **[DESIGN]** (chốt theo integration review M10 / OI-10) Chỉ báo input mới; C10 ghim trigger, C08 quyết comparability. | C01/C07/C08/C09/C10/C13: không đổi historical baseline. |

**Danh sách hợp đồng cần đồng bộ:**

- **C02:** Consume snapshot + coverage + source lineage; `input_versions` pin snapshot identity; consume evidence refs tường minh khi phù hợp. `FinancialStateRelease`, `Finding` (`finding_key`/version), `Obligation`, `VerificationTask`, `OutcomeEvaluation` và các intent §7 của C02 không thuộc C01.
- **C03 / C04 / C13:** C03/C04 phát `EvidenceProposed`/`HumanDecisionRecorded` riêng, không qua C01. **[DESIGN]** (chốt theo integration review G03 / G04) Dùng exact `VerificationAnswer`/`DocumentSubmission` C04 §7 và readback C10 §7. C13 chỉ đọc scoped `CoverageReport`, không ghi sửa nguồn.
- **C06:** Đọc `ResolutionCase`, `ActionStatus`, `CaseOutcome` theo scope; dùng exact target/binding được cấp khi intake, không lấy case state làm chứng từ.
- **C07 / C08:** **[DESIGN]** (chốt theo integration review M10 / G04) `NewMonitoringData` theo C10 §5/§7; downstream dùng baseline quan sát C02, giả định/kịch bản thuộc C08. C01 không so kết quả chiến lược.
- **C09/C10:** Dùng `ScopedView<T>`, `History`, `PublicationUnit` và `EventEnvelope` theo C09 §5; C10 route/ack bền. Không cấp quyền ghi mọi state cho C01.
- **C11:** **[DESIGN]** (chốt theo integration review G10) Consume `ValidationDecision`/`ConsentRecord` khi cần; quyền, mask và retention theo C11 §5. `ApprovalRecord` không phải field status của evidence.
- **C12:** **[DESIGN]** (chốt theo integration review G02) Nhận raw reference inputs theo O5; `PolicySnapshot`/`AllowedCapabilities` thuộc C12, không phải kết quả chuẩn hóa của C01. Wire mapping nguồn theo O1.

### Thay đổi theo integration review

- M06 — C01 phát outcome evidence duy nhất; evidence-only answer resume C04.
- M10 — Tách monitoring-data cue khỏi rollout và phép đo.
- M12 — Chỉ bàn giao reference input, không resolve policy.
- OI-01 — Giữ normalized lineage, coverage và ba mốc trong input cut.
- OI-02 — Tách raw reference input với policy hiệu lực.
- OI-03 — Trả exact evidence ref cho answer.
- OI-04 — Dùng atomic commit/receipt/event C09/C10.
- OI-08 — Kiểm binding evidence với case/action/obligation.
- OI-10 — Dẫn trigger đủ refs ở C10.
- OI-11 — Dẫn scope/mask theo purpose và sink C11.
- B01 — Dẫn gate C11; upload không phải approval.
- M07 — Dùng envelope C09 cho event intake, C10 quản delivery.

Lần 2:

- M06 — Giữ C01 là tác giả duy nhất của `OutcomeEvidenceReceived` hậu commit.
- M10 — Dẫn route `NewMonitoringData` về C10.
- N03 — Map evidence-only vào lane C02, không phát snapshot giả.
- G01 — Đặt mapping nguồn, coverage và lineage cho consumer tại §5.2.
- G03 — Trả exact evidence ref cho typed answer sau intake.
- G04 — Publication/receipt và delivery theo C09/C10.
- G08 — Nối evidence độc lập đến evaluate và outcome.
- G10 — Dùng allowlist và retention C11.

Lần 3:

- M06 — Giữ C01 là author duy nhất của `OutcomeEvidenceReceived` hậu commit Z1, tách evidence-only cho answer.
- G01 — Gom mapping adapter, checkpoint coverage, lineage và fixture GL final-only/thiếu scope/lịch sử.
- G02 — Trỏ raw reference inputs về C12, không coi là effective policy.
- G03 — Dùng typed `DocumentSubmission` và exact target C04/C06.
- G04 — Dùng `PublicationUnit` C09 và readback C10.
- G10 — Tham chiếu allowlist và retention duy nhất tại C11.
- G11 — Dùng operating profile C10 cho retry/timeout.

**Lần 4 (freeze 12/12/2026):** không đổi hợp đồng; chỉ chốt version/status.

### Sửa đổi 13/12/2026 — vai trò người dùng và C14

- Vai trò: kế toán merchant là người dùng chính, chủ doanh nghiệp là người mua và người quyết định (overview v1.2 §2). Không đổi hợp đồng khác của file này.
- Hồ sơ merchant chuẩn hóa là nguồn của `BusinessProfile` C14.

### Sửa đổi 15/12/2026 · vNext

[DET-01 và MEM-01 · Phạm vi nguồn theo cửa hàng](#source-scope) · Đồng bộ nguồn, thời điểm, liên kết điểm bán và phần chưa gắn với C02, C09, C11 và C14. Không tự thêm trường vào dữ liệu BTC.

**Policy Agent · vNext 15/12/2026.** §4 và §10 tách tiếp nhận chứng từ tại C01 khỏi tra cứu nguồn công khai và phát hành tại C12.

### Sửa đổi 19/12/2026 · Nguồn theo cửa hàng và đối soát

[Kho bảng gốc](../../src/backend/data_integration/table_archive.py) giữ các cột riêng của doanh nghiệp ở Z1. Luồng tự động chỉ bổ sung dòng đủ trường, đúng cửa hàng, đúng kỳ. Số đã ghi thay đổi phải qua luồng điều chỉnh riêng.

### Sửa đổi 20/12/2026 · Dòng thanh toán lặp

[Nhập bổ sung](../../src/backend/data_integration/merchant_files.py) kiểm cặp mã đối tác và mã giao dịch trong một cửa hàng. Khi cùng trạng thái và các trường giao dịch khớp, dòng lặp dưới mã thanh toán khác không tạo lần thu. Mâu thuẫn về đơn, phương thức hoặc số tiền chặn cả tệp. C02 xử lý chuyển trạng thái và xác định phần thu thừa trên từng giao dịch riêng. Biên nhận hoàn thiếu liên kết chỉ hiển thị các lần thu cần kiểm tra, không tự gắn theo số tiền.

## 13. Sources & review limitations

- **Kiến trúc:** `CLAUDE.md`; overview §5–§6, §9–§14, §16–§18; C02 §1.2, §5–§8, §12.2 (final-only và release/contract sync). Overview là nguồn sự thật L0–L1; C02 là hợp đồng consumer L2.
- **[BTC]:** `H4B S1_Round 2_Topic 2_Case.md` §4–§5, §6.1–§6.4, §7, Appendix A. Chưa có clarifications log để chốt điểm tranh chấp; không thay quy tắc bắt buộc bằng note trong dataset.
- **[DATA]:** `H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/`: `README.md`, `FOR_TEAMS.md`, `data/_manifest.json`, `docs/data-dictionary.md`, `docs/reconciliation-rules.md`, `docs/vpbank-merchant-services-snapshot.md`, `reference/*.csv`, `samples/worked_examples.md`, `practice_set/README.md`.
- **Giới hạn:** Nguồn giả lập không chứng minh quyền truy cập API, đầy đủ lịch sử, biểu phí/SLA VPBank, hiệu quả tài chính hay sẵn sàng production. Contract shapes, gates và tiêu chí là [DESIGN]; không báo test đã pass hay connector đã triển khai.
