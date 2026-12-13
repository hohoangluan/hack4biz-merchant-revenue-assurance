# C14 — Business Knowledge

**Finora · Hack4Biz S1 · Round 2 · Topic 2**  
**Version:** 1.0 · 13/12/2026 — bổ sung sau freeze L2
**Level:** L2 — Component Architecture  
**Status:** Bổ sung vào bộ L2 đã chốt theo quy trình ở `_freeze-record.md` §6; chưa triển khai.  
**Parent:** `finora-system-overview.md` (§2, §5, §9–§13, §15); C09 §5 (zone Z11, view V10); C13 §1.4 (hai không gian người dùng).

## 0. Phạm vi tài liệu

C14 là **trí nhớ nghiệp vụ của từng doanh nghiệp**. C14 rút tri thức từ hai nguồn: **trạng thái đã công bố của các component** (finding, xác minh, case, kết quả, lựa chọn chiến lược, duyệt) và **hồ sơ doanh nghiệp** (hồ sơ merchant, tài khoản nhận tiền, hợp đồng hiệu lực, bối cảnh do chủ xác nhận). Tri thức giúp kế toán xử lý case sau nhanh và đúng hơn, và giữ lại hiểu biết khi người làm thay đổi.

C14 **không** xác lập sự thật tài chính, không sửa policy, không cấp quyền, không chia sẻ giữa các merchant. Tài liệu không chọn storage, schema hay thuật toán cụ thể ở mức L3.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora và các component | Tri thức nằm ở đâu trong Understand → Resolve → Optimize? |
| **L2 — Component Architecture** | **C14 và các subsystem** | **Tri thức đến từ đâu, ai được tạo/xác nhận, ai được dùng, khi nào hết hiệu lực?** |
| L3 — Subsystem Design | Luật rút tri thức, điểm tương tự, ngưỡng cảnh báo | Công thức, trọng số, schema cụ thể? |
| L4 — Implementation | Code, test | Hiện thực trên stack nào? |

Nhãn: **[BTC]** yêu cầu chính thức · **[DATA]** quan sát trên dataset · **[DESIGN]** thiết kế đề xuất · **[OPEN]** cần chốt ở L3.

## 1. Component Overview

### 1.1 Goal

1. **Kế toán hỏi:** case này đã từng gặp chưa, lần trước xử lý thế nào, kết quả ra sao? Shop này có quy ước riêng nào?
2. **Hệ thống cần:** ngữ cảnh doanh nghiệp có nguồn để điều tra (C03), đề xuất xử lý (C05) và tư vấn kênh (C07) thích ứng với từng merchant.
3. **Chủ doanh nghiệp cần:** biết vấn đề nào đang lặp lại, kênh nào rủi ro tập trung, sự cố nào lớn.
4. **Doanh nghiệp cần:** tri thức không mất khi kế toán nghỉ việc; tri thức sai hoặc cũ bị phát hiện và loại bỏ.

### 1.2 Responsibility & boundary

| Trong C14 | Ngoài C14 / chỉ consume |
|---|---|
| Dựng `BusinessProfile` của merchant tại `as_of` từ hồ sơ và hợp đồng hiệu lực | C01 chuẩn hóa hồ sơ nguồn; C12 sở hữu hợp đồng, SLA, catalog, playbook |
| Rút tri thức `observed` bằng code từ trạng thái đã commit của C02/C04/C06/C07/C08/C11 | C02 sở hữu số tiền, finding, obligation, outcome. C14 không tính lại |
| Hàng chờ xác nhận: giả thuyết AI, câu trả lời được đánh dấu "lưu làm tri thức", ghi chú của người dùng | C03/C05/C07 chỉ đề xuất giả thuyết trong artifact của mình; C13 thu lệnh xác nhận; C11 kiểm quyền |
| Vòng đời tri thức: phiên bản, thay thế, hết hạn, mâu thuẫn | C11 audit; C09 lưu và công bố |
| Ba loại cảnh báo: vấn đề lặp lại, rủi ro tập trung theo kênh, sự cố lớn | C13 hiển thị; C05 quyết hành động |
| Truy xuất có cắt thời gian và case tương tự trong một merchant | Không thống kê chung giữa merchant; không vector DB bắt buộc |

### 1.3 Design principles

- **Tri thức là ngữ cảnh, không là bằng chứng.** Claim trong điều tra hoặc hồ sơ đòi tiền vẫn phải trỏ tới bản ghi nguồn. Tri thức chỉ gợi ý nơi tìm, nguyên nhân thay thế, hoặc cách xử lý đã từng hiệu quả.
- **Mọi mục có nguồn và mức căn cứ.** `evidence_basis ∈ {policy_source, record_backed, human_confirmed}`. "Kế toán xác nhận" khác "chứng từ chứng minh" và hiển thị khác nhau.
- **AI không tự nâng giả thuyết thành tri thức.** Chỉ người có tên, có quyền mới chuyển `hypothesis` → `verified`.
- **Không rò rỉ thời gian.** Xử lý case tại mốc T chỉ dùng tri thức có `valid_from ≤ T` và tri thức `observed` tính từ dữ liệu ≤ T.
- **Một merchant, một trí nhớ.** Mọi mục mang `tenant_id, merchant_id`. Không có tri thức dùng chung giữa merchant.
- **Thiếu tri thức không làm hỏng luồng.** Không có tri thức → C03/C05/C07 chạy bằng policy và dữ liệu như bình thường.

### 1.4 Hai nguồn tri thức

| Nguồn | Owner / zone | Tri thức rút ra | Tier |
|---|---|---|---|
| Hồ sơ merchant: pháp lý, ngành, loại hình, VAT, quy mô, kênh bán, tài khoản nhận tiền (che số), liên hệ | C01 Z1; hồ sơ tài khoản/cửa hàng | `BusinessProfile` | `profile` (`record_backed`) |
| Hợp đồng, SLA, lịch, catalog nguyên nhân, playbook và hồ sơ đối tác | C12 Z2 | Điều khoản đang hiệu lực theo kênh/đối tác | `policy` (`policy_source`) |
| Finding, obligation, `OutcomeEvaluation` | C02 Z3 | Lịch sử chênh lệch theo kênh × đối tác × mã × bước lệch; tiền tự về sau bao lâu; đối tác đã điều chỉnh hay chưa | `observed` (`record_backed`) |
| Câu trả lời xác minh, attestation | C04 Z4b | Nguyên nhân hoặc ngoại lệ kế toán đã xác nhận; quy ước đối soát riêng của shop | `verified` khi được đánh dấu lưu (`human_confirmed`) |
| Case, hành động, bàn giao, kết quả | C06 Z6 | Hành động nào đã làm với đối tác nào, phản hồi, kết quả | `observed` |
| Phương án chọn/bác, rollout, monitoring | C07/C08/C10 Z7 | Phương án đã thử, đã bác và lý do; hiệu quả quan sát | `observed` / `verified` |
| Mục tiêu, ràng buộc, ưu tiên | C13 Z8 (`MerchantContext`) | Bối cảnh chủ doanh nghiệp đã xác nhận (C14 chỉ tham chiếu, không sao chép quyền sở hữu) | `verified` (ref) |
| Duyệt, bác, disposition | C11 Z9 | Đề xuất bị bác và lý do, để không đề xuất lại khi bối cảnh không đổi | `observed` |
| Giả thuyết AI | C03 Z4a, C05 Z5, C07 Z7a | Điều AI rút ra từ case | `hypothesis`, **không** làm căn cứ |

## 2. Component context

```mermaid
flowchart LR
    C01["C01 hồ sơ nguồn"] --> C09
    C12["C12 policy"] --> C09
    C02["C02 finding, outcome"] --> C09
    C04["C04 xác minh"] --> C09
    C06["C06 case, kết quả"] --> C09
    C07["C07/C08 chiến lược"] --> C09
    C09[("C09 state")] -->|"committed refs"| C14["C14 Business Knowledge"]
    C14 -->|"Z11: profile, knowledge, alerts"| C09
    C09 -->|"V10 KnowledgeView"| C03["C03 điều tra"]
    C09 -->|"V10"| C05["C05 xử lý"]
    C09 -->|"V10"| C07b["C07 tư vấn kênh"]
    C09 -->|"V1 projection"| C13["C13 hai UI"]
    C13 -->|"xác nhận / bác / ghi chú / báo chủ"| C10["C10"] --> C14
    C11["C11"] -.->|"authz, mask, audit"| C14
```

| Hướng | Component | Hợp đồng |
|---|---|---|
| In | C09 / C10 | Consume committed refs của Z1–Z9 qua view nội bộ V10-src; C10 gọi C14 sau các event ở §7.2. C14 author Z11, C10 commit qua C09. |
| In | C13 qua C10 / C11 | Command `ConfirmKnowledge`, `RejectKnowledge`, `AddBusinessNote`, `EscalateAlert` có danh tính, scope, phiên bản mục. |
| Out | C03 / C05 / C07 | V10 `KnowledgeView`: tri thức dùng được tại mốc T, case tương tự, cảnh báo, profile. Chỉ đọc. |
| Out | C13 | Projection trong V1: trang tri thức (kế toán), cảnh báo (cả hai UI), profile. |
| Out | C11 | Audit mọi lần xác nhận/bác; C11 áp mask trước khi trả view. |

## 3. Internal Component Architecture

### 3.1 Problem decomposition

| Câu hỏi | Subsystem |
|---|---|
| Doanh nghiệp này là ai, thu tiền qua đâu, theo hợp đồng nào tại `as_of`? | S01 Business Profile |
| Từ dữ liệu đã có, rút ra được điều gì có thể kiểm lại? | S02 Knowledge Harvest |
| Ai biến giả thuyết thành tri thức; khi nào tri thức hết đúng? | S03 Confirmation & Lifecycle |
| Vấn đề nào lặp lại, kênh nào rủi ro, sự cố nào lớn? | S04 Pattern Alerts |
| Khi xử lý case, đưa tri thức nào cho ai, cắt thời gian thế nào? | S05 Retrieval & Similar Cases |
| Tri thức có thực sự giúp, hay làm hỏng đề xuất? | S06 Knowledge Quality |

### 3.2 Architecture overview

```mermaid
flowchart TB
    SRC["Committed refs Z1–Z9"] --> S01["S01 Profile"]
    SRC --> S02["S02 Harvest"]
    HYP["Giả thuyết AI / câu trả lời đánh dấu / ghi chú"] --> S03["S03 Confirm & Lifecycle"]
    S02 --> S03
    POL["Policy/contract đổi"] --> S03
    S02 --> S04["S04 Alerts"]
    S01 & S03 & S04 --> S05["S05 Retrieval"]
    S05 --> V10["V10 KnowledgeView"]
    S03 & S05 --> S06["S06 Quality"]
```

### 3.3 Ownership & interaction contracts

| Subsystem | Input | Output và authority | Không làm |
|---|---|---|---|
| S01 | Hồ sơ C01, hồ sơ tài khoản, PolicySnapshot C12, ref Z8 | `BusinessProfile` tại `as_of` | Sửa hồ sơ nguồn, lộ số tài khoản đầy đủ |
| S02 | Release C02, Z4b, Z6, Z7, Z9 | `KnowledgeItem` tier `observed` kèm cỡ mẫu | Tính lại tiền; suy nguyên nhân mới |
| S03 | Candidate, command của người, thay đổi policy | Chuyển trạng thái, phiên bản, `superseded`/`expired`, cờ mâu thuẫn | Tự xác nhận; ghi đè finding |
| S04 | Finding/obligation đã commit, ngưỡng từ C12 | `PatternAlert` | Kết luận nguyên nhân; quyết hành động |
| S05 | Yêu cầu có task/case, mốc T | V10 đã lọc thời gian và scope | Trả dữ liệu merchant khác; trả `hypothesis` như căn cứ |
| S06 | Lượt dùng tri thức, sửa của người dùng | Chỉ số chất lượng, danh sách tri thức cần xem lại | Tự xóa tri thức |

## 4. Subsystem & Algorithm Strategy

### S01 — Business Profile

**Purpose:** một thẻ hồ sơ có nguồn cho mỗi merchant tại `as_of`, để agent và người dùng hiểu doanh nghiệp trước khi đọc case.

| ID | Cơ chế | Đầu ra |
|---|---|---|
| C14-A1.1 | Gộp hồ sơ C01 (pháp lý, ngành, loại hình, VAT, quy mô, kênh) với hồ sơ tài khoản/cửa hàng | Trường có ref nguồn; số tài khoản chỉ 4 số cuối |
| C14-A1.2 | Chọn hợp đồng hiệu lực tại `as_of` theo kênh × đối tác × phương thức × rail từ C12 | Bảng điều khoản đang áp dụng, ngày hiệu lực, thay đổi gần nhất |
| C14-A1.3 | Thêm chỉ số kênh từ C02 (`MerchantChannelMetrics`) và ref `MerchantContext` | Kênh chính theo tiền thực nhận; mục tiêu/ràng buộc đã xác nhận |

Hồ sơ đổi (hợp đồng mới, kênh mới) → profile phiên bản mới; tri thức có `subject` chạm vào phần đổi chuyển sang `expired` qua S03.

### S02 — Knowledge Harvest

**Purpose:** rút tri thức có thể kiểm lại bằng code, không dùng AI.

| ID | Luật rút [DESIGN] | Ví dụ tri thức |
|---|---|---|
| C14-A2.1 | Thời gian tiền về thực tế theo đối tác × phương thức, từ obligation đã đóng | "COD qua hãng X: 5 case quá hạn trước đây, 4 tự về trong 1–4 ngày làm việc sau hạn" |
| C14-A2.2 | Kết quả hành động theo mã × đối tác, từ Z6 + `OutcomeEvaluation` | "Claim phí vượt hợp đồng với đối tác Y: 2/2 được điều chỉnh trong kỳ quyết toán sau" |
| C14-A2.3 | Đề xuất bị bác và lý do, từ Z9/Z7 | "Chủ đã bác đổi kênh Z ngày …, lý do: hợp đồng thuê mặt bằng ràng buộc" |
| C14-A2.4 | Lỗi sổ lặp lại theo tài khoản kế toán | "Phí sàn chưa ghi sổ: 6 lần trong 60 ngày, tài khoản 6422" |

Mỗi mục `observed` có: `subject` có cấu trúc (kênh, đối tác, mã, loại phí, tài khoản, bước lệch), cỡ mẫu, khoảng thời gian dữ liệu, refs. Cỡ mẫu < ngưỡng [OPEN] → hiển thị "ít dữ liệu", không dùng để đề xuất chờ.

**Lịch sử quan sát được [DESIGN]:** để có tri thức khi demo mà không bịa, chạy lại C02 tại mốc lịch sử H (đề xuất 31/10/2026, [OPEN] kiểm đủ mẫu), so finding tại H với release cuối kỳ: tiền tự về sau N ngày, đối tác đã điều chỉnh, hay còn mở. Không bịa hành động xử lý đã làm.

### S03 — Confirmation & Lifecycle

**Tier và quyền:**

| Tier | Nội dung | Tạo bởi | Dùng làm căn cứ đề xuất? |
|---|---|---|---|
| `profile` | Hồ sơ doanh nghiệp | S01 | Có |
| `policy` | Ref điều khoản C12 | S01 | Có |
| `observed` | Kết quả quan sát được | S02 | Có, kèm cỡ mẫu và nhãn "quan sát" |
| `verified` | Nguyên nhân/ngoại lệ đã xác nhận, quy ước riêng, bối cảnh chủ | Người có tên | Có, giữ `evidence_basis` |
| `hypothesis` | Điều AI rút ra | C03/C05/C07 đề xuất | **Không**. Chỉ nằm trong hàng chờ |

**Vòng đời:** `pending → active | rejected`; `active → superseded | expired`.

| Sự kiện | Hệ quả |
|---|---|
| Người có quyền xác nhận | `hypothesis`/ghi chú → `verified active`, audit C11 |
| Sửa nội dung | Bản mới; bản cũ `superseded` |
| Policy hoặc hợp đồng mới chạm `subject` | `expired`, đưa vào hàng chờ xác nhận lại |
| Tới `valid_to` [OPEN mặc định] | `expired` |
| Case mới mâu thuẫn (kế toán sửa nguyên nhân trái với tri thức gợi ý) | Cờ `needs_review`; đếm vào Negative Transfer (S06) |

**Ai được xác nhận [DESIGN]:** kế toán xác nhận tri thức nghiệp vụ (nguyên nhân, quy ước đối soát). Chủ doanh nghiệp xác nhận tri thức bối cảnh (mục tiêu, ràng buộc kinh doanh, quyết định kênh). Quyền do C11 cấp theo vai trò trên merchant; C14 không tự suy quyền.

### S04 — Pattern Alerts

Code tạo cảnh báo. AI chỉ giải thích và nối với tri thức. Ngưỡng là tham số có phiên bản trong C12, ghi lý do ở BRD.

| Loại | Định nghĩa | Ngưỡng đề xuất [DESIGN] | Ghi chú [DATA] |
|---|---|---|---|
| Vấn đề lặp lại | Cùng cơ chế: cùng mã, cùng bên chịu trách nhiệm, cùng bước lệch | ≥ 2 case trong 30 ngày | Merchant × mã: 57 nhóm ≥ 2, 1 nhóm ≥ 3. Ngưỡng 3 gần như không kích hoạt |
| Rủi ro tập trung theo kênh | Tỷ lệ ngoại lệ của kênh cao hơn hẳn các kênh khác của chính merchant | Cỡ mẫu ≥ 10 và cận dưới Wilson của kênh > tỷ lệ chung của merchant | Trung vị ~20 đơn/merchant × kênh; tỷ lệ thô dễ nhiễu |
| Sự cố lớn | Một case hoặc nhóm có tác động tiền lớn | ≥ 1.000.000 VND, hoặc là tiền khách | Không gắn nhãn "lặp lại" |

Cảnh báo hiện ở **không gian kế toán**. Kế toán bấm "Báo chủ doanh nghiệp" (`EscalateAlert`) thì cảnh báo hiện ở **màn chủ**. Sự cố lớn có tiền khách hiện ở cả hai ngay.

### S05 — Retrieval & Similar Cases

| ID | Cơ chế | Đầu ra |
|---|---|---|
| C14-A5.1 | Cắt thời gian theo mốc T của task/case | Chỉ tri thức `valid_from ≤ T`, `observed` tính từ dữ liệu ≤ T |
| C14-A5.2 | Lọc theo `subject` của case (kênh, đối tác, mã, bước lệch) | Tri thức liên quan, xếp theo tier rồi độ khớp |
| C14-A5.3 | Case tương tự: so đặc trưng có cấu trúc (mã, đối tác, kênh, nhóm số tiền, bước lệch, ngày trong chu kỳ payout) | Top-k [OPEN k] kèm danh sách đặc trưng đã khớp và kết quả của case đó |
| C14-A5.4 | Gắn nhãn sử dụng | Mỗi mục trả về có `tier`, `evidence_basis`, cỡ mẫu, "dùng làm căn cứ: có/không" |

Chỉ trong một merchant. Không dùng mã đơn, câu chữ mô tả hay thứ tự dòng làm đặc trưng.

### S06 — Knowledge Quality

| Chỉ số | Cách đo |
|---|---|
| Retrieval Precision@k | Người review gắn nhãn liên quan cho top-k |
| Knowledge Improvement | (AI + tri thức) − (AI không tri thức), trên tập tách thời gian |
| Negative Transfer Rate | Tỷ lệ case tri thức làm đề xuất kém đi |
| Correction Rate | Tỷ lệ tri thức bị sửa hoặc bác |

Tri thức có Negative Transfer lặp lại → `needs_review`, không tự xóa.

## 5. Shared Domain Model & Data Flow

### 5.1 Model và ownership

| Model | Trường chính | Owner |
|---|---|---|
| `BusinessProfile` | `merchant`, `as_of`, profile fields + refs, `active_contracts[]`, `channel_summary`, `context_ref`, `version` | C14 (Z11) |
| `KnowledgeItem` | `id`, `merchant`, `tier`, `subject{channel, counterparty, code, fee_type, account, divergence_step}`, `statement`, `evidence_basis`, `source_refs[]`, `sample_size`, `data_window`, `created_by`, `confirmed_by`, `status`, `version`, `valid_from`, `valid_to`, `invalidated_by` | C14 (Z11) |
| `KnowledgeCandidate` | `candidate_id`, `origin{ai_artifact_ref | verification_answer_ref | user_note}`, `proposed_item`, `status` | C14 (Z11) |
| `PatternAlert` | `alert_id`, `kind{recurring, channel_concentration, major_incident}`, `subject`, `members[]` (finding refs), `metric`, `threshold_ref`, `visibility{accountant, owner}`, `status` | C14 (Z11) |
| `KnowledgeView` (V10) | `as_of_T`, `profile`, `items[]`, `similar_cases[]`, `alerts[]`, mỗi mục kèm nhãn sử dụng | C09 cấp, C14 định nghĩa nội dung |

`statement` không chứa PII người mua. Đối tượng tri thức là kênh, đối tác, tài khoản kế toán, quy trình, không phải khách hàng.

### 5.2 Luồng dữ liệu

1. Event đã commit (§7.2) → C10 gọi C14 với refs.
2. S01/S02/S04 tính lại phần bị ảnh hưởng → C14 publish Z11 qua C09.
3. C03/C05/C07 đọc V10 khi chạy task; artifact của họ ghi `knowledge_used[]` và `knowledge_hypotheses[]`.
4. C14 đọc `knowledge_hypotheses[]` đã commit → `KnowledgeCandidate` `pending`.
5. Kế toán/chủ xác nhận qua C13 → C10 → C11 authz → C14 commit `verified`.

## 6. Execution Lifecycle

| Bước | Hành động | Bảo đảm |
|---|---|---|
| Trigger | Event §7.2 hoặc command người dùng | Idempotent theo (merchant, source ref, version) |
| Đọc | Committed refs tại một `commit_seq` | Không đọc candidate chưa commit |
| Tính | S01–S04 | Tất định với cùng input |
| Publish | Z11 qua C09, intent `KnowledgeUpdated` | Retry không tạo mục trùng |
| Dùng | V10 theo mốc T | Không rò rỉ thời gian |

Concurrency: hai người xác nhận cùng một mục → C09 kiểm phiên bản; người sau nhận lỗi "mục đã đổi", không ghi đè.

## 7. Public Interface & Decision Authority

### 7.1 Logical interface [DESIGN]

| Interface | Kiểu | Caller |
|---|---|---|
| `get_knowledge_view(task_or_case_ref, as_of_T)` | Read (V10) | C03, C05, C07 |
| `get_business_profile(merchant, as_of)` | Read | C03, C05, C07, C13 |
| `list_alerts(merchant, visibility)` | Read | C13 |
| `ConfirmKnowledge(item_or_candidate_ref, version, edits?)` | Command | C13 (kế toán/chủ) |
| `RejectKnowledge(ref, version, reason)` | Command | C13 |
| `AddBusinessNote(subject, statement, source_refs?)` | Command → candidate `pending` | C13 |
| `EscalateAlert(alert_ref)` | Command | C13 (kế toán) |

### 7.2 Event / command boundary (overview §10)

| Event | C14 phản ứng |
|---|---|
| `FindingsPublished`, `FindingChanged` | S02/S04 cập nhật observed và cảnh báo |
| `HumanDecisionRecorded` | Câu trả lời có cờ "lưu làm tri thức" → candidate |
| `HandoffRecorded`, `OutcomeVerified` | S02 cập nhật kết quả hành động, thời gian tiền về |
| `GoalsOrConstraintsChanged`, `StrategySelected` | S01 cập nhật profile ref; S03 kiểm tri thức bối cảnh mâu thuẫn |
| `ResolutionPlanProposed`, `EvidenceProposed`, recommendation C07 đã commit | Đọc `knowledge_hypotheses[]` → candidate |
| PolicySnapshot mới (C12) | S03 đánh `expired` tri thức chạm `subject` |
| **Produce** `KnowledgeUpdated` | Sau commit Z11. C10 route C13 refresh. C05/C07 **không** tự lập lại kế hoạch; tri thức mới dùng ở lượt chạy sau |

### 7.3 Decision authority

| Quyết định | Code (C14) | AI | Human |
|---|---|---|---|
| Profile, observed, cảnh báo, case tương tự | Tính | Không | Xem |
| Giả thuyết thành tri thức | Đưa vào hàng chờ | Đề xuất | Kế toán/chủ xác nhận, sửa, bác |
| Tri thức hết hiệu lực | Đánh `expired` theo policy/thời hạn | Không | Xác nhận lại |
| Dùng tri thức trong đề xuất | Lọc thời gian, scope, tier | Chọn và trích dẫn | Duyệt đề xuất qua C11 |

## 8. Integrity, Safety & Failure Handling

| Rủi ro | Guard |
|---|---|
| Tri thức ghi đè sự thật tài chính | C14 không ghi Z3; V10 không có trường số tiền có thẩm quyền; số tiền luôn lấy từ C02 |
| AI tự nâng giả thuyết | Chỉ command người dùng qua C11 tạo `verified`; test âm |
| Lộ dữ liệu giữa merchant | Khóa merchant ở mọi model; V10 kiểm scope như C09-A6.3; test truy cập chéo |
| Rò rỉ thời gian | Cắt T ở S05; test case trước H không thấy tri thức sau H |
| Tri thức cũ sau đổi hợp đồng | S03 expire theo `subject`; profile phiên bản mới |
| Tri thức sai lan rộng | Cờ mâu thuẫn, Negative Transfer, trang xem lại |
| PII | Statement không chứa dữ liệu người mua; mask C11 trước khi vào prompt |
| C14 lỗi hoặc chưa chạy | V10 trả rỗng kèm trạng thái `knowledge_unavailable`; C03/C05/C07 chạy bằng policy và dữ liệu |

## 9. Design rationale & alternatives

| Phương án | Kết luận |
|---|---|
| Không có tri thức, mỗi case xử lý từ đầu | Loại: mất hiểu biết khi đổi người; không phát hiện vấn đề lặp lại |
| Tri thức nằm trong từng agent | Loại: trùng lặp, khó kiểm, khó xác nhận |
| Vector DB + RAG trên ghi chú tự do | Loại cho MVP: khó kiểm nguồn, dễ rò rỉ thời gian; đặc trưng có cấu trúc đủ dùng |
| Tri thức dùng chung giữa merchant | Loại: vi phạm cách ly dữ liệu [BTC §6.4] |
| **Component riêng, rút từ state + hồ sơ, người xác nhận** | Chọn |

## 10. Validation & acceptance strategy

| Nhóm | Kiểm |
|---|---|
| Invariant | AI không tạo `verified`; không truy cập chéo merchant; `hypothesis` không xuất hiện như căn cứ; expired không được trả |
| Thời gian | Tri thức dựng tới H, kiểm trên case sau H; không mục nào có `valid_from > T` |
| Lifecycle | Đổi hợp đồng → expire đúng `subject`; xác nhận đồng thời → lỗi phiên bản |
| Cảnh báo | Ngưỡng biên: 1 vs 2 case/30 ngày; cỡ mẫu 9 vs 10; 999.999 vs 1.000.000 VND |
| Đánh giá giá trị | Ablation: baseline (quy tắc + template) / AI / AI + tri thức trên cùng case; báo cả kết quả xấu |
| Demo [BTC §7] | Tình huống tự chọn có thể là vấn đề lặp lại thật (cùng cơ chế, ≥ 2 case) hoặc rủi ro tập trung đạt ngưỡng Wilson; ưu tiên MCH-018 hoặc MCH-011 nếu dữ liệu cho phép |

## 11. L3 Design Roadmap & Implementation Handoff

1. Bảng SQLite cho Z11 (profile, item, candidate, alert) ở database service.
2. S01 + S05 trước (profile + truy xuất tier `policy`): đủ cho lát cắt dọc ORD-00047.
3. S02 + S04: observed và ba cảnh báo.
4. S03: hàng chờ, xác nhận, vòng đời.
5. Lịch sử tại mốc H; S06 và ablation.

Thứ tự cắt khi trễ: S06 ablation đầy đủ → lịch sử H → Wilson (giữ lặp lại + sự cố lớn).

## 12. Open decisions & cross-component sync

| ID | [OPEN] | Component |
|---|---|---|
| O14-01 | Mốc H, `valid_to` mặc định, k và trọng số case tương tự, cỡ mẫu tối thiểu cho `observed` | C14, C12 |
| O14-02 | Ngưỡng cảnh báo là tham số C12 có phiên bản | C12 |
| O14-03 | Trường `knowledge_used[]`, `knowledge_hypotheses[]` trong artifact C03/C05/C07 | C03, C05, C07 |
| O14-04 | Cờ "lưu làm tri thức" trên câu trả lời C04 | C04, C13 |
| O14-05 | Quyền xác nhận theo vai trò (kế toán: nghiệp vụ; chủ: bối cảnh) | C11 |

### Đồng bộ khi bổ sung (13/12/2026)

- Overview v1.2: §2 vai trò, §4–§5 thêm C14, §9 zone Z11, §10 event `KnowledgeUpdated` và command tri thức, §15 hai UI.
- C09 v1.4: zone Z11, view V10. C10 v1.4: route event tới C14. C13 v1.4: hai không gian người dùng, command tri thức.
- C03/C05/C07 v1.4: consume V10, ghi `knowledge_used[]`, `knowledge_hypotheses[]`. C04 v1.4: cờ lưu tri thức. C06 v1.4: kế toán duyệt lần 1 mặc định. C11 v1.4: quyền xác nhận tri thức.

## 13. Sources & review limitations

- `docs/plans/2026-12-13-product-redirection-design.md` §7.2 (mô hình KnowledgeItem, tier, cảnh báo) — nguồn ý tưởng của C14.
- Đề bài §6.4 (cách ly dữ liệu, PII), §7 (tình huống tự chọn).
- Số liệu [DATA] về nhóm lặp lại và cỡ mẫu kênh lấy từ phân tích dataset trong redirection v2; chưa kiểm lại trên release mới nhất.
- C14 chưa qua integration review độc lập.
