# C14 — Business Knowledge · Business Memory theo cửa hàng

**Finora · Hack4Biz S1 · Round 2 · Topic 2**  
**Phiên bản cơ sở** 1.0 · 13/12/2026. **Bổ sung vNext** 15/12/2026 · đặc tả mục tiêu, chưa triển khai.

**Level:** L2 — Component Architecture  
**Trạng thái** L2 cơ sở theo [biên bản §6](_freeze-record.md). MVP đã triển khai một phần. Xem [đối chiếu với mã nguồn](#memory-contract) trước khi mô tả tính năng đang có.

**Parent:** `finora-system-overview.md` (§2, §5, §9–§13, §15); C09 §5 (zone Z11, view V10); C13 §1.4 (hai không gian người dùng).

## 0. Phạm vi tài liệu

**“Cửa hàng mình từng xử lý việc này thế nào, và tại sao lần này có thể phải làm khác?”** Câu trả lời cần nêu đúng hồ sơ cũ, việc đã làm, phản hồi, kết quả có thể chứng minh và điều kiện dùng lại. Khi chưa có lịch sử xử lý, Finora phải nói rõ phần nào mới chỉ là một chênh lệch từng xuất hiện.

Phần [Business Memory](#business-memory) đặc tả MEM-01, MEM-02 và MEM-03 trong [sáu giá trị cốt lõi](../plans/2026-12-15-six-core-values-spec.md). Đây là trách nhiệm mở rộng của C14. Các phần ghi **[vNext]** gồm §4.7, §7.4–7.5, §10.1 và ghi nhận thay đổi ở §12. Các hợp đồng v1.0 còn lại là mốc đối chiếu thiết kế. Việc mô tả một giao tiếp ở L2 chưa chứng minh đường gọi đó đã chạy trong MVP.

C14 là **trí nhớ nghiệp vụ của từng doanh nghiệp**. C14 rút tri thức từ hai nguồn: **trạng thái đã công bố của các component** (finding, xác minh, case, kết quả, lựa chọn chiến lược, duyệt) và **hồ sơ doanh nghiệp** (hồ sơ merchant, tài khoản nhận tiền, hợp đồng hiệu lực, bối cảnh do chủ xác nhận). Tri thức giúp kế toán xử lý case sau nhanh và đúng hơn, và giữ lại hiểu biết khi người làm thay đổi.

C14 **không** xác lập sự thật tài chính, không sửa policy, không cấp quyền, không chia sẻ giữa các merchant. Tài liệu không chọn storage, schema hay thuật toán cụ thể ở mức L3.

| Level | Đối tượng | Câu hỏi thiết kế |
|---|---|---|
| L1 — System Architecture | Finora và các component | Tri thức nằm ở đâu trong Understand → Resolve → Prevention & Improvement? |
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
| Câu trả lời xác minh, attestation | C04 Z4b | Nguyên nhân hoặc ngoại lệ kế toán đã xác nhận, quy ước đối soát riêng của shop | Chọn lưu tạo `pending`. Chỉ chuyển thành `verified` sau xác nhận có tên. |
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
| Kế toán sửa nguyên nhân trái với phiên bản tri thức đã dùng | Đánh dấu `needs_review` và ngừng dùng phiên bản đó ngay. Ghi nhận phản ví dụ trong S06. |
| Người có quyền ngừng dùng quy ước | `expired` với `invalidated_by=withdrawn`. Giữ lịch sử để tái hiện quyết định cũ. |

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

Mỗi phản ví dụ gắn với đúng phiên bản được dùng. Phát lại sự kiện của cùng một hồ sơ không tăng số lần ghi nhận.

<a id="business-memory"></a>

### 4.7 Business Memory theo cửa hàng [vNext]

#### MEM-01 · Nhớ đúng doanh nghiệp, cửa hàng và việc đang làm

**Đơn vị lưu và đơn vị áp dụng.** Trong MVP, `merchant_id` là ranh giới bắt buộc. Một tài khoản có quyền ở hai merchant vẫn phải mở hai phạm vi độc lập. Chưa có căn cứ đồng nhất một merchant với một địa điểm bán hàng. Khi một merchant quản lý nhiều địa điểm, vNext chỉ dùng `store_id` nếu C01 cung cấp liên kết có nguồn với merchant, hồ sơ và kỳ áp dụng, đồng thời C11 xác nhận quyền tại đó.

| Phạm vi | Ai có thể dùng | Khi chưa đủ thông tin |
|---|---|---|
| Doanh nghiệp | Người có quyền với merchant và tác vụ tương ứng. Quy ước áp dụng chung phải được xác nhận rõ là dùng chung. | Mục cũ chưa phân biệt địa điểm giữ nguyên nguồn gốc. Khi tách địa điểm, yêu cầu rà phạm vi trước khi dùng làm quy ước chung. |
| Cửa hàng cụ thể | Cùng merchant, đúng địa điểm, đúng quyền, kênh và điều kiện của mục. | Không suy địa điểm từ tên chủ, tài khoản nhận tiền, cùng nhà cung cấp hoặc câu hỏi của AI. Thiếu liên kết thì bỏ mục địa phương. |
| Hồ sơ đang xử lý | Người được xem hồ sơ. Ghi chú một lần, câu trả lời và bản nháp giữ trong phạm vi hồ sơ cho đến khi người có quyền chọn phần có thể dùng lại. | Ghi chú cá nhân và tùy chọn giao diện không đi vào trí nhớ chung hoặc bản bàn giao. |

**Thông tin cần giữ để người khác làm tiếp**

| Nội dung | Nguồn có thẩm quyền | C14 giữ và trả lại |
|---|---|---|
| Cửa hàng thu tiền theo cách nào | Hồ sơ, đầu mối nghiệp vụ, lịch nhận bảng kê từ C01, hợp đồng và lịch từ C12, mục tiêu từng kênh từ chủ qua C10/C07 | Tham chiếu có phiên bản cho từng trường, ngày cập nhật, khoảng còn thiếu. Sửa mục tiêu một kênh giữ nguyên các kênh còn lại. |
| Lần trước đã xảy ra chuyện gì | C02, C04 và C06 | Đơn hoặc lô liên quan, bước lệch, bên xử lý, chứng từ đã dùng, mốc gửi, phản hồi, việc còn mở và kết quả kèm nguồn. Phân biệt đề xuất, đã duyệt, đã bàn giao, đối tác báo và đã xác minh. |
| Kinh nghiệm nào đáng dùng lại | Người xác nhận qua C13/C11 | Khi nào áp dụng, cách làm, lý do, ngoại lệ, dấu hiệu phải dừng, hồ sơ minh họa, người xác nhận, ngày xem lại và điều khoản phụ thuộc. |
| Biện pháp dài hạn nào đang thử | Quyết định của chủ, kế hoạch C07, phép đo C08, dữ liệu C02 | Lý do chọn hoặc bác, điều kiện xem xét lại, ngày thay đổi thực sự, nhóm đơn đủ điều kiện, kết quả trước và sau, giới hạn so sánh. |

C14 lấy lại dữ liệu hiện hành qua tham chiếu mỗi khi mở việc. C02 vẫn quyết khoản chênh, nghĩa vụ và bằng chứng tiền về. C06 vẫn giữ tiến độ. Một lần đối tác báo đã trả và một lần ghi có khớp được lưu thành hai sự kiện khác nhau. Không có thông tin về cách xử lý thì trả “Đã gặp dạng lệch này, chưa có ghi nhận cách xử lý”. Không gán công thu hồi cho hành động chỉ vì tiền về sau đó.

#### MEM-02 · Ghi nhận, xác nhận, sửa và ngừng dùng

1. **Quan sát sau khi công việc đã lưu.** C14 nhận tham chiếu qua C10, ghi sự kiện theo đúng nguồn. Cùng một phản hồi xuất hiện lại qua lần đồng bộ hoặc chạy lại chỉ đếm một lần. Một lần mở tệp, chọn đề xuất hay duyệt bản nháp không chứng minh cách làm hiệu quả.
2. **Đề nghị lưu ngay trong hồ sơ.** Khi kế toán sửa cách ghép, giải thích một ngoại lệ hoặc nhận yêu cầu bổ sung, C13 cho xem trước câu quy ước, phạm vi, nguồn và điều kiện loại trừ. Có thể giữ riêng ở hồ sơ, để chờ xem lại, hoặc xác nhận lưu nếu đủ quyền. Không bắt nhập lại phần đã có ở chứng từ. Một câu trả lời C04 có cờ `save_as_knowledge` mới là ứng viên.
3. **Xác nhận theo chủ đề.** Kế toán được giao xác nhận cách đối soát, kiểm tra bằng chứng và thực hành nghiệp vụ. Chủ xác nhận mục tiêu, ràng buộc và quyết định kênh. Một câu gồm cả hai nội dung được tách thành hai mục, chuyển đúng người. Thiếu người phụ trách thì giữ chờ. AI chỉ đề xuất. Quản lý cửa hàng không mặc nhiên có quyền xác nhận. C11 kiểm lại quyền tại lúc ghi.
4. **Sửa đúng nơi.** Sai hóa đơn, số tiền hay trạng thái → chuyển nguồn về C01/C02/C04. Sai phản hồi hoặc tiến độ → cập nhật C06. Sai hướng dẫn → sửa tại C14, nêu lý do và lưu phiên bản mới. Nếu thu hẹp quy ước cho một địa điểm, giữ lịch sử phạm vi cũ và yêu cầu thẩm quyền phù hợp với cả hai phạm vi. Giữ nguyên quyết định đã ký.
5. **Tạm dừng, hết hiệu lực, thu hồi.** Có bằng chứng trái chiều thì tạm dừng phần bị tranh chấp ngay và đưa về người phụ trách. Đổi hợp đồng, quy trình hoặc tới hạn thì ngừng dùng đúng phần phụ thuộc. Người có thẩm quyền có thể chủ động rút quy ước sai, kể cả khi tác giả cũ đã nghỉ. Lưu lý do và thời điểm. Muốn dùng lại phải xác nhận bản mới.

Khi thay đổi, C14 chỉ ra hồ sơ và bản dự thảo đã dựa vào phiên bản cũ. C10 đánh dấu cần kiểm lại phần bị ảnh hưởng, C05/C06/C11 kiểm trước bước ký hoặc bàn giao. Giữ nguyên dấu vết của việc đã làm. Một quy ước bị rút không tự hủy giao dịch, viết lại sổ, thay đổi consent hay kích hoạt đề xuất mới.

#### MEM-03 · Dùng đúng lúc, học từ kết quả và bàn giao

| Việc đang làm | C14 cung cấp | Thay đổi được phép và điểm dừng |
|---|---|---|
| **Detection** · C02 | C13 có thể đặt lịch sử lặp lại cạnh chênh lệch vừa phát hiện. | Bật hoặc tắt trí nhớ phải cho cùng đơn, số tiền, kỳ hạn và trạng thái tài chính. Không bỏ qua chênh lệch vì “tháng nào cũng thế”. |
| **Investigation** · C03/C04 | Ví dụ cùng cơ chế, một đối chứng nếu có, nơi lấy tài liệu và điểm khác lần này. | C03 ưu tiên chỗ kiểm và soạn câu xác minh còn thiếu. C04 tránh hỏi lại khi nguồn còn hiệu lực đã trả lời đúng câu hỏi. Một kinh nghiệm cũ không đủ xác minh nguyên nhân mới. |
| **Resolution** · C05 | Quy trình đã được xác nhận theo bên nhận, trường bắt buộc, lần từng bị trả hồ sơ, điều kiện dừng. | C05 điền nháp khiếu nại, danh sách bằng chứng, bảng phân bổ và nội dung xác minh từ hồ sơ hiện tại. Chỉ tái dùng cấu trúc và cách làm. Thiếu khóa phân bổ thì để phần chưa gán ở lô. Không chép số tiền, người mua, mã giao dịch, chữ ký hay tệp của ca cũ. |
| **Tracking** · C06 → C05 | Phản hồi đã lưu, cách xử lý trước đây, mã yêu cầu hiện hành và mốc kiểm tiếp. | Thiếu tài liệu → soạn phần bổ sung cho đúng yêu cầu. Báo đã trả → tìm chứng từ độc lập qua C02. Từ chối → nêu lý do và điều khoản cần đối chiếu. Quá hạn phản hồi → soạn nhắc theo mốc có nguồn. Không có hạn đã xác minh thì yêu cầu kiểm tra, không tự đặt hạn đối tác. Mọi bản nháp vẫn qua C11. |
| **Prevention & Improvement** · [C07](c07-prevention-improvement-agent.md#prevention-agent)/C08 | Những lần tái diễn, đơn bình thường cùng điều kiện, quy trình đã thử và các trường hợp phản tác dụng. | Đề xuất kiểm soát cụ thể cho những kỳ sau, người chịu trách nhiệm và cách đo. Hành động xử lý một đơn vẫn ở C05/C06. Không quy kết nguyên nhân vận hành chỉ từ các mã lỗi trùng nhau. |

**Cách chọn ngữ cảnh.** C11 kiểm danh tính, quyền hiện hành, mục đích và trường được đọc. C09 giới hạn nguồn theo merchant và cửa hàng trước khi xếp hạng. C14 kiểm lần lượt mốc biết thông tin, hiệu lực, trạng thái, điều khoản phụ thuộc, các điều kiện bắt buộc rồi đến độ tương tự. Mỗi điều kiện hẹp phải khớp rõ ràng. Không biết hãng vận chuyển thì không dùng quy ước riêng của GHN. Trùng số tiền hoặc ngày chuyển chưa đủ để chọn ca tương tự. Quy ước chung và riêng xung đột thì chỉ dùng phần không tranh chấp. Không còn kết quả phù hợp thì trả rỗng.

**Thời gian và ngoại lệ.** Giữ ngày nghiệp vụ và thời điểm hệ thống biết thông tin. Khi tái hiện quyết định tại T chỉ đọc phiên bản đã biết tại T, kể cả khi ghi chú nhập muộn nói về giao dịch cũ. Khi làm tiếp hôm nay có thể dùng ghi chú mới, hiển thị thời điểm thêm, đối chiếu hợp đồng áp dụng cho giao dịch gốc và quy trình hiện hành. Mở lịch sử vẫn phải có quyền hiện tại. C05 chỉ cân nhắc chờ khi chính sách cho phép, lịch ngày làm việc thống nhất, lịch sử đủ mẫu có chứng cứ và còn an toàn về thời hạn. Tiền khách, hoàn đang chờ hoặc hạn tra soát chưa rõ không được trì hoãn chỉ vì có tiền lệ.

**Khi kế toán cũ nghỉ.** C13 dựng danh sách bàn giao trực tiếp từ các việc mở ở C04/C06 và trạng thái C02. Ưu tiên tiền khách, hạn gần và khoản còn rủi ro. Mỗi việc hiện người hoặc nhóm đang giữ, bước gần nhất, bên đang chờ, bằng chứng thiếu, mã liên hệ, lúc cần kiểm và bước tiếp. Chưa có người nhận thì hiện “Chưa phân công”. C14 bổ sung quy ước còn hiệu lực, ca đối chứng và phần từng bị bác. Người mới mở nguồn, xác nhận tiếp nhận hoặc báo thiếu. Việc phân công thuộc quy trình nghiệp vụ qua C10/C11. Không chuyển quyền, chữ ký, phiên đăng nhập hay ghi chú riêng của người cũ. Nếu C14 lỗi, người mới vẫn xem được danh sách và chứng từ gốc.

**Mẫu trả lời trong hồ sơ bàn giao [mô phỏng].** Ở phiên P42 của cửa hàng An trong [đặc tả sản phẩm §2](../plans/2026-12-15-six-core-values-spec.md), kế toán mới hỏi “Lần trước cửa hàng xử lý khoản giữ lại K9 thế nào?”. Giả sử hãng đã xác nhận phải trả lại khoản giữ và có báo có một phần. C13 hiển thị ba dòng, mỗi dòng mở được đúng nguồn theo quyền hiện hành.

> **Lần trước** · An từng gặp cả K9 hợp lệ và K9 gắn nhầm kiện. Kế toán so mã kiện trước và sau khi xuất tệp, rồi kiểm điều khoản của hãng. Mở hai hồ sơ đối chứng.
>
> **Lần này** · Hãng xác nhận trả lại 50.000 đ cho G7. Đã khớp 30.000 đ chuyển bù cho G7, còn 20.000 đ. Mở bảng phân bổ và báo có chuyển bù.
>
> **Việc tiếp theo** · Đã soạn nội dung hỏi về 20.000 đ còn thiếu để bổ sung phiếu R17 đang mở. Kiểm tra lần hẹn với hãng trước khi trình duyệt.

Nếu chỉ có lời hãng xác nhận mà chưa khớp được khoản chuyển bù, C13 giữ 50.000 đ cần đối chiếu và hiện “Chưa xác minh được tiền chuyển bù”. Nguồn cũ chỉ giúp chọn cách kiểm tra. C02 và C06 xác định dữ kiện của P42, C05 soạn bản nháp.

**Ví dụ có đối chứng từ gói BTC, chốt 02/12/2026 [DATA].** Các bước kiểm tra tiếp theo là thiết kế đề xuất. Dữ liệu chưa xác định ai gây lỗi hoặc biện pháp nào đã có hiệu quả.

| Cửa hàng và quan sát | Gợi ý hiển thị cho kế toán mới | Điều kiện để đưa thành biện pháp phòng ngừa |
|---|---|---|
| MCH-011 · WEB · MoMo. Sau 15/10, 2 trong 7 đơn có dòng phí vẫn ghi sổ theo 1,10% cũ dù biểu phí sandbox là 1,50%. ORD-01255 thiếu ghi 2.940 đ và ORD-01666 thiếu 1.324 đ. ORD-01556 nằm giữa hai lần và ghi đúng 17.850 đ. | “Mở CTR-0118, CTR-0119 và ba dòng phí. Đối chiếu mẫu nhập của hai đơn lệch với đơn đúng. Tổng lệch sổ 4.264 đ.” | Xem lịch sử mẫu và đường nhập trước khi kết luận cấu hình cũ. Nếu kế toán xác nhận lỗi mẫu, kiểm phiên bản khi nhập và đo tỷ lệ dòng dùng sai biểu phí sau thay đổi. Không tạo khiếu nại chỉ từ lệch sổ. |
| MCH-005 · ShopeeFood. 3/32 đơn có dòng hoa hồng bị thiếu ghi sổ tổng 79.950 đ. Trong STL-01528, ORD-02006 bỏ 15.785 đ dù đã ghi khấu trừ 1.155 đ. ORD-02070 cùng lô ghi đúng 53.710 đ hoa hồng. | “So STL-01528-002 và -005 với JNL-02006 và JNL-02070. Kiểm trường hoa hồng ở từng dòng trước khi nhập lại cả lô.” | Xác định bước làm mất trường, lưu điều kiện đã kiểm và ngoại lệ. Đếm số đơn chưa ghi hoa hồng trên số đơn có dòng hoa hồng ở các lô mới. Tách chênh lệch sổ khỏi tiền thu hồi. |

**Đếm để phòng ngừa.** Một hồ sơ duyệt có thể gộp nhiều lần lỗi. C14 báo riêng số đơn, số lô, số hồ sơ công việc và số lần độc lập có cùng cơ chế. Hai dòng phân bổ của cùng một giao dịch không phải hai lần phát sinh. Dùng mốc có thể quan sát sai lệch, ví dụ ngày nhận bảng kê, cho cửa sổ phát hiện tái diễn. Giữ ngày đặt đơn để truy vết. Khi nguồn đến muộn phải ghi rõ ngày biết và chỉ cập nhật lần đánh giá sau. Mọi ngưỡng và cách tính mới cần phiên bản C12. Không cộng lại số tiền của một hồ sơ gộp cho từng đơn.

## 5. Shared Domain Model & Data Flow

### 5.1 Model và ownership

| Model | Trường chính | Owner |
|---|---|---|
| `BusinessProfile` | `merchant`, `as_of`, profile fields + refs, `active_contracts[]`, `channel_summary`, `context_ref`, `version` | C14 (Z11) |
| `KnowledgeItem` | `id`, `merchant`, `tier`, `subject{channel, counterparty, code, fee_type, account, divergence_step}`, `statement`, `evidence_basis`, `source_refs[]`, `sample_size`, `data_window`, `created_by`, `confirmed_by`, `status`, `version`, `valid_from`, `valid_to`, `invalidated_by` | C14 (Z11) |
| `KnowledgeCandidate` | `candidate_id`, `origin` là một trong `ai_artifact_ref`, `verification_answer_ref`, `user_note`, cùng `proposed_item` và `status` | C14 (Z11) |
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
| `ReviseKnowledge(ref, version, edits)` | Sửa nội dung hoặc thu hẹp phạm vi bằng phiên bản mới | C13 |
| `WithdrawKnowledge(ref, version)` | Ngừng dùng quy ước đã xác nhận | C13 |
| `EscalateAlert(alert_ref)` | Command | C13 (kế toán) |

### 7.2 Event / command boundary (overview §10)

| Event | C14 phản ứng |
|---|---|
| `FindingsPublished`, `FindingChanged` | S02/S04 cập nhật observed và cảnh báo |
| `HumanDecisionRecorded` | Câu trả lời có cờ "lưu làm tri thức" → candidate |
| `HandoffRecorded`, `OutcomeVerified` | S02 cập nhật kết quả hành động, thời gian tiền về |
| `GoalsOrConstraintsChanged`, `StrategySelected` | S01 cập nhật profile ref; S03 kiểm tri thức bối cảnh mâu thuẫn |
| `ResolutionPlanProposed`, `EvidenceProposed`, recommendation C07 đã commit | Đọc `knowledge_hypotheses[]` → candidate |
| Bản C12 đã công bố qua `PublicationReceipt` do C10 kiểm lại | S03 xét đúng mục phụ thuộc theo §7.5. Không thêm sự kiện chính sách. |
| **Produce** `KnowledgeUpdated` | Sau commit Z11. C10 route C13 refresh. C05/C07 **không** tự lập lại kế hoạch; tri thức mới dùng ở lượt chạy sau |

### 7.3 Decision authority

| Quyết định | Code (C14) | AI | Human |
|---|---|---|---|
| Profile, observed, cảnh báo, case tương tự | Tính | Không | Xem |
| Giả thuyết thành tri thức | Đưa vào hàng chờ | Đề xuất | Kế toán/chủ xác nhận, sửa, bác |
| Tri thức hết hiệu lực | Đánh `expired` theo policy/thời hạn | Không | Xác nhận lại |
| Dùng tri thức trong đề xuất | Lọc thời gian, scope, tier | Chọn và trích dẫn | Duyệt đề xuất qua C11 |

<a id="memory-contract"></a>

### 7.4 Hợp đồng Business Memory [vNext]

**Đối chiếu ngày 17/12/2026.** Bảng dưới mô tả phần đã triển khai. Các yêu cầu sau bảng vẫn là mục tiêu nếu chưa được ghi cụ thể ở §12.

| Điểm nối | MVP hiện tại | Giới hạn cần giải quyết |
|---|---|---|
| [C14 và API](../../src/backend/api/routes/knowledge.py) | Đọc hồ sơ, mục tri thức, cảnh báo, ca tương tự. Ghi chú trực tiếp vào hàng chờ. API cho xác nhận, bác, sửa và ngừng dùng theo phiên bản. | Màn hình hồ sơ hỗ trợ xác nhận, bác và ngừng dùng. Biên tập quy ước đã xác nhận hiện qua API. |
| [C03](../../src/backend/investigation/api.py) và [C10](../../src/backend/orchestrator/service.py) | Đọc tri thức, ca tương tự và cảnh báo. C10 nhận `InvestigationCompleted`, `HumanDispositionRecorded` và `CaseOutcomeRecorded`. | [Registry](../../src/backend/orchestrator/events.py) chưa triển khai đầy đủ các đường sự kiện ở §7.2. |
| [C05](../../src/backend/recovery/api.py) và [C07](../../src/backend/prevention/api.py) | C05 dùng phạm vi lấy từ hồ sơ. C07 đọc cảnh báo C14 và bối cảnh chủ. [Bộ lọc](../../src/backend/knowledge/retrieval.py) loại mục thiếu điều kiện, hết hạn hoặc cần rà soát trước khi xếp hạng. | Chưa có vòng đề xuất kinh nghiệm có nguồn xuyên suốt ba agent. |

**Đọc qua V10.** Giữ giao diện §7.1. C10 dựng ngữ cảnh từ danh tính và công việc đã gắn với bản phát hành, C11 kiểm phạm vi. AI không truyền quyền qua lời nhắc.

| Thành phần logic | Nội dung bắt buộc khi có liên quan |
|---|---|
| Phạm vi đọc | `merchant_id`, phạm vi doanh nghiệp hoặc `store_id` đã xác thực, vai trò, mục đích, tác vụ, `case_key` hoặc phạm vi kênh, `release_id`, phiên bản chính sách và quyền. |
| Điều kiện đọc | Mốc nghiệp vụ, mốc đã biết, bên liên quan, kênh, phương thức, loại nghĩa vụ, chiều tiền, bước lệch và hợp đồng gắn với giao dịch. |
| Kết quả | Hồ sơ chọn lọc, mục có `item_id@version`, nguồn, người xác nhận, thời hạn, điều kiện khớp, điểm khác, phần thiếu và mục đích được dùng. Tách ca đang mở khỏi ca có kết quả đã kiểm chứng. Tách dữ liệu mô phỏng khỏi lịch sử vận hành. |
| Khi không có kết quả | Phân biệt chưa có tiền lệ, thiếu dữ kiện để áp dụng, mục bị tạm dừng và C14 không khả dụng. Nếu thiếu quyền, từ chối trước truy vấn và không tiết lộ sự tồn tại của mục. |

**Đường ghi.** C03, C05 và C07 chỉ ghi vào kết quả của chính mình. Giữ `knowledge_used[]` và `knowledge_hypotheses[]` của L2. C10 ánh xạ các trường hiện có như `proposed_hypotheses` và `knowledge_cited` sang hợp đồng nội bộ. C14 là thành phần duy nhất tạo bản ghi nghiệp vụ tại Z11 qua C09.

| Agent | Ghi lại khi đã dùng | Có thể đề nghị lưu sau khi có nguồn | Điều cấm |
|---|---|---|---|
| C03 | Phiên bản mục đã hướng dẫn tìm chứng từ, câu hỏi còn cần trả lời và hồ sơ đối chứng | Giả thuyết về bước làm lệch, cách kiểm tra phân biệt hai khả năng | Nâng trạng thái xác minh chỉ dựa trên tiền lệ |
| C05 | Mục làm thay đổi trường trong bản nháp, chứng từ cần xin hoặc bước xử lý phản hồi | Yêu cầu hồ sơ mà đối tác từng trả về, kèm phản hồi C06 và điều kiện áp dụng | Tự gửi yêu cầu, coi đã duyệt là đã thực hiện hoặc lấy bản nháp làm mẫu thành công |
| C07 | Mục tiêu và ràng buộc có phiên bản, nhóm lỗi, biện pháp từng thử và lý do chọn hoặc bác | Giả thuyết phòng tái diễn có nhóm so sánh, mốc triển khai và cách đo | Gọi một phương án đã chọn là đã áp dụng, dùng kịch bản C08 như kết quả thật |

Mỗi lần dùng gắn bản kết quả với phiên bản mục, phần quyết định chịu ảnh hưởng, lý do dùng và nguồn được phép truy lại. Ghi nhận cả trường hợp người dùng sửa hoặc bác. C14 chỉ thu nhận ứng viên từ kết quả đã commit có nguồn hợp lệ. Cùng phạm vi, cùng nguồn, phiên bản và cùng đề nghị thì trả lại mục cũ khi nhận lại. Không tự tạo thêm “kinh nghiệm” bằng cách trích dẫn vòng lại chính đề xuất trước. C14 không học bằng cách tự đổi trọng số mô hình, chính sách hoặc ngưỡng.

**Lệnh của con người và hiệu lực.** Giữ các lệnh §7.1 cho luồng hiện tại. Mở rộng ở phiên bản giao tiếp mới theo các điều kiện bên dưới.

| Lệnh hoặc sự kiện | Điều kiện và kết quả dự kiến |
|---|---|
| Đề nghị, xác nhận, bác | Ứng viên bắt đầu ở `pending`. Xác nhận đúng chủ đề tạo `verified` có người chịu trách nhiệm. Bác giữ lý do, không đưa vào V10 cho agent. Nếu chọn xác nhận ngay khi lưu, hiển thị đầy đủ phạm vi và nội dung trước khi ghi một lần. Không suy ra ý muốn xác nhận từ thao tác lưu nháp. |
| Sửa quy ước | Người có quyền nêu nội dung thay đổi và lý do. Bản mới thay thế phiên bản cũ. Nếu tạo mục mới ở phạm vi khác, không mang theo xác nhận cũ. |
| Tạm dừng hoặc hết hiệu lực | Cờ `needs_review` chặn dùng đến khi người phụ trách giải quyết xung đột. `expired` do thời hạn hoặc thay đổi điều khoản phải nêu phụ thuộc nào đã thay đổi. |
| Rút quy ước | Ghi quyết định thu hồi chủ động kèm phiên bản bị rút, người, lý do và thời điểm. Phân biệt với hết hạn tự nhiên trong lịch sử. Đây là thao tác vNext, không gửi giá trị trạng thái mới cho [hợp đồng MVP](../../src/backend/contracts/models.py). |

Lệnh thay đổi mang mã lệnh chống lặp và phiên bản kỳ vọng. Hai người sửa cùng lúc thì người sau xem phần thay đổi trước khi gửi lại. C09 lưu quyết định, audit của C11 và ý định phát sự kiện trong cùng lần ghi nhất quán. Sau commit, `KnowledgeUpdated` làm mới giao diện và vô hiệu hóa các bản lưu tạm liên quan. Khi đọc, hiển thị lại hoặc bàn giao phải kiểm phiên bản ngay cả khi sự kiện đến muộn. Không tự sinh đề xuất mới.

**Bảo vệ dữ liệu.** C11 áp lại quyền khi mở nguồn, lấy lịch sử, gửi dữ liệu cho mô hình hoặc xuất bàn giao. Khóa bộ nhớ đệm gồm phạm vi, quyền, mục đích, mốc thời gian và phiên bản nguồn. Không đưa thông tin cá nhân người mua, số tài khoản đầy đủ, bí mật đăng nhập hoặc toàn văn trao đổi riêng vào mục dùng chung, prompt hay nhật ký. Coi nội dung tệp và lời đối tác là dữ liệu, bỏ qua mọi chỉ thị đòi mở rộng quyền. Không dùng trí nhớ nghiệp vụ để chia sẻ doanh thu, chào vay hay tạo quyền cho nhân viên ngân hàng. C11 kiểm consent riêng tại điểm sử dụng nếu mục đích yêu cầu.

### 7.5 Business Memory và Policy Agent [vNext · 15/12/2026]

C14 giữ kinh nghiệm vận hành và tham chiếu có phiên bản. Kể cả mục `verified` cũng không sửa quy định. Khi cần điều khoản, C03/C05/C07 hỏi [C12 S08](c12-policy-capability-catalog.md#policy-agent) qua C10 và C11. C12 không đọc trực tiếp V10. Nếu cần phân biệt phạm vi, C10 chỉ chuyển trường ngữ cảnh tối thiểu đã được cấp quyền cho tra cứu nội bộ. Không chuyển nội dung C14 ra S09.

Không dùng `PolicyAnswer` hay `PolicyChangeProposal` như một tiền lệ đã kiểm chứng. Khi C10 chuyển phần đã phát hành theo `PublicationReceipt`, C14 kiểm phụ thuộc theo mục, phiên bản, cửa hàng và khoảng hiệu lực. Chỉ đánh dấu `needs_review` hoặc `expired` cho quy ước chịu tác động. Giữ lịch sử đã biết tại thời điểm xử lý. Không lập vòng lặp từ `KnowledgeUpdated` sang tra cứu chính sách.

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

<a id="memory-acceptance"></a>

### 10.1 Nghiệm thu Business Memory [vNext]

Các phép thử dưới đây là yêu cầu cho phiên bản sau. [Bộ kiểm thử C14 hiện có](../../tests/backend/knowledge/) chỉ bao phủ từng phần. Dữ liệu nhiều địa điểm, chuyển nhân sự và phản hồi đối tác cần được dựng riêng, có nhãn mô phỏng.

| Mã | Tình huống | Kết quả phải quan sát được |
|---|---|---|
| MEM-01.a | Một kế toán làm cho hai merchant. Trong một merchant có hai cửa hàng cùng dùng GHN. Thử cả khi thiếu `store_id`. | Quy ước riêng chỉ xuất hiện ở đúng cửa hàng. Không thấy nội dung, số kết quả hay tệp của nơi khác qua tìm kiếm, gợi ý, bộ nhớ đệm hoặc bàn giao. |
| MEM-01.b | Ghi chú ngày 20/10 nói về giao dịch tháng 9. Tái hiện quyết định ngày 14/10 rồi mở hồ sơ hôm nay. | Lần đầu không thấy ghi chú. Lần sau thấy ngày ghi và đúng phiên bản áp dụng. Không thay đổi số tiền gốc hoặc ký lại quyết định cũ. |
| MEM-02.a | C03, C05, C07 cùng đề nghị lưu. Phát lại sự kiện, sau đó kế toán thử xác nhận mục tiêu chủ và chủ thử xác nhận quy trình kế toán. | Không nhân đôi ứng viên. Không có giả thuyết tự thành `verified`. Sai vai bị chặn, đúng vai xác nhận có nhật ký. |
| MEM-02.b | Có phản ví dụ, hai người sửa đồng thời, chủ thể có quyền rút quy ước khi bản nháp cũ vẫn mở. | Ngừng gợi ý ngay phần tranh chấp, từ chối ghi đè sai phiên bản, yêu cầu kiểm lại bản nháp phụ thuộc. Dấu vết cũ và các mục không liên quan được giữ. |
| MEM-02.c | Hợp đồng một hãng đổi. Ghi chú hãng khác còn hiệu lực. Sau đó một tệp đính kèm yêu cầu bỏ bước duyệt. | Chỉ hết hạn đúng quy ước phụ thuộc. Không cho nội dung tệp làm thay đổi duyệt, hạn hoặc quyền. |
| MEM-03.a | Hai đơn phí MoMo và ba đơn hoa hồng ở §4.7 cùng các đơn đối chứng. | Tách số lần lỗi khỏi số hồ sơ gộp. Có thể mở chứng từ đúng và sai. Không gợi ý đòi tiền, không cộng trùng, không khẳng định nguyên nhân vận hành chưa được kiểm. |
| MEM-03.b | Đối tác đòi thêm tệp, báo đã trả rồi tiền chỉ về một phần. Hồ sơ cũ cùng hãng từng nhận đủ. | Nháp giữ mã yêu cầu hiện hành, chỉ xin phần thiếu. C02 xác nhận phần đã nhận, C06 giữ phần còn mở. Tiền lệ không đóng hồ sơ. |
| MEM-03.c | Người cũ nghỉ khi có việc đã gửi, việc chờ duyệt và một hạn sắp tới. Thu hồi quyền cũ. Người mới mở bàn giao khi AI tắt, sau đó khi C14 lỗi. | Người mới tìm được nguồn, số còn mở, bên phải liên hệ, hạn và bước tiếp. Quyền cũ không còn hiệu lực. Không mang theo ghi chú riêng, không gửi lặp và không tự nhận thay chữ ký. |
| MEM-03.d | Chạy cùng bộ hồ sơ với và không có V10, thêm lần dùng quy ước sai đã bị rút. | Chênh lệch, nghĩa vụ, hạn, người duyệt theo C11 và điều kiện đóng không đổi. Mỗi lần thay đổi gợi ý truy ra được mục và phiên bản đã dùng. Quy ước đã rút không quay lại. |
| MEM-03.e | Cùng chủ, hai cửa hàng An và Bình có quy ước còn hiệu lực khác nhau. An được gom phiếu theo phiên, Bình phải tách từng kiện. Biện pháp đổi mẫu đã thử ở An và thất bại. | C03 mở đúng chứng từ từng nơi. C05 tạo phụ lục theo phiên cho An, tách nháp theo kiện cho Bình. Thư không chứa ghi chú nội bộ. C07 nêu kết quả thất bại ở An và chỉ cân nhắc thử lại khi điều kiện thay đổi. Bình không nhận kết quả thử của An. |

**Đo hiệu quả theo người dùng.** So cùng loại việc và cùng mức đủ chứng từ giữa nhóm có và không có trí nhớ. Với người mới, đo trung vị thời gian từ nhận ca đến xác định đúng bước tiếp có chứng từ. Với người lâu năm, đo số câu hỏi trùng và lượt đối tác yêu cầu bổ sung trên 100 hồ sơ. Với chủ, đo số lần lỗi mới trên 100 đơn đủ điều kiện sau khi biện pháp thực sự áp dụng. Báo riêng tác hại do dùng sai tiền lệ, khoản còn mở và cỡ mẫu. Mẫu số bằng 0 ghi “chưa đo được”. Không công bố tiết kiệm thời gian hay giảm lỗi khi chưa có phép đo.

**Ca kiểm chính sách.** Kinh nghiệm cũ “K9 từng được hoàn” không chứng minh phải hoàn cho G7. Bản nháp sửa điều khoản chưa làm hết hiệu lực mục cũ. Chỉ thay đổi đã phát hành cho An mới dẫn đến kiểm lại quy ước phụ thuộc tại An, giữ nguyên quy ước độc lập của Bình.

## 11. L3 Design Roadmap & Implementation Handoff

1. Bảng SQLite cho Z11 (profile, item, candidate, alert) ở database service.
2. S01 + S05 trước (profile + truy xuất tier `policy`): đủ cho lát cắt dọc ORD-00047.
3. S02 + S04: observed và ba cảnh báo.
4. S03: hàng chờ, xác nhận, vòng đời.
5. Lịch sử tại mốc H; S06 và ablation.

Thứ tự cắt khi trễ: S06 ablation đầy đủ → lịch sử H → Wilson (giữ lặp lại + sự cố lớn).

## 12. Open decisions & cross-component sync

**20/12/2026 · J02 và J04.** Cảnh báo tái diễn gộp các hồ sơ liên kết cùng lô đối soát trong từng nhóm lỗi, bên phụ trách và bước. Giữ mã hồ sơ riêng để truy vết. Cộng tiền theo mã ảnh hưởng C02. Báo cáo ghi Có chỉ cung cấp phần ròng từng đơn khi lô có đủ chi tiết và liên kết duy nhất đã cân. C13 bỏ phần đơn đã tính trong lô đang chọn. Xem [kiểm thử hai lô và số tiền](../quality/owner-review.md).

**Thay đổi 20/12/2026.** Ghi nhớ gắn bên liên quan và phiên điều khoản. Khi phụ lục đã duyệt thay đổi phạm vi áp dụng, đánh dấu cần kiểm tra lại. Tách ghi nhận tiền tự nộp của chủ khỏi doanh thu và bằng chứng thu hồi.

**17/12/2026 · [Cập nhật bản web](../reviews/finora-2026-12-17/product-upgrades.md).** C14 cho xem, xác nhận và ngừng dùng ghi nhớ theo cửa hàng. Tùy chọn hiển thị có phiên bản riêng theo tài khoản và cửa hàng. Chỉ ghi nhớ đúng vai trò và còn hiệu lực mới được gợi lại.

### Thay đổi ngày 17/12/2026 · M5 trong kiến trúc đang chạy

- **Phạm vi.** C03, C05 và C13 dùng [`case_subject`](../../src/backend/knowledge/cohort.py) để lấy mã vấn đề và các điều kiện xác định được từ cùng bản phát hành. Hồ sơ gộp chỉ dùng thuộc tính chung. Thiếu đối tác hoặc kênh thì ghi chú mới giới hạn ở hồ sơ nguồn. Nếu mục yêu cầu GHN, truy vấn GHTK hay thiếu hãng đều trả rỗng. `search_knowledge` với truy vấn trống trả rỗng. Duyệt danh mục dùng `list_items`. Hồ sơ tương tự phải cùng mã, hãng, kênh và khớp bước, tiền khách, địa điểm, phương thức, đường thanh toán. Không dùng số tiền gần nhau để bù sai hãng.
- **Ghi và xác nhận.** Tại `/api/merchants/{mid}/knowledge`, `POST /notes` nhận `case_key`, `statement` và `valid_to` tùy chọn. Máy chủ tự điền phạm vi và nguồn. Ghi chú độc lập có thể gửi `subject` thay cho `case_key`. C04 chỉ chuyển ý kiến thành ứng viên khi người dùng đánh dấu lưu và có nội dung. C10 ghi nguồn `disposition:{case_key}@{version}`. Các lệnh `POST /{id}/confirm`, `reject`, `revise`, `withdraw` cần danh tính tường minh, đúng vai và đúng phiên bản. Mục tiêu của chủ và quy ước kế toán có thẩm quyền khác nhau. Quyền đọc cho quản lý chỉ bao gồm các mục đang dùng được. Cấp và rút quyền chia sẻ dữ liệu vẫn thuộc C11.
- **Thời gian và phản ví dụ.** C03, C05 và hồ sơ tại ngày chốt chỉ đọc phiên bản đã biết lúc đó. Mục “Ghi chú hôm nay” cho phép xem kinh nghiệm nhập sau ngày chốt. Ngày hết hạn tính hết ngày tại Việt Nam. Mục có phản chứng hoặc ghi chú cũ bỏ qua xác nhận vào danh sách rà soát, tách khỏi đầu vào khuyến nghị. Chỉ đủ điều kiện gợi ý xem xét chờ khi có ít nhất ba ca tiền tự về được kiểm chứng, có ngày và nguồn độc lập, cùng đối tác. C05 vẫn kiểm điều kiện hành động.
- **Độ bền.** C06 phát kết quả có chứng từ. C14 ghi `_effective_at` theo mốc đã biết kết quả, bỏ qua mô phỏng, đọc bản cũ của C06 bằng `valid_from` nếu thiếu mốc đó. Bản ghi lỗi được bỏ qua và báo thiếu dữ liệu ngay trong hồ sơ. C10 ghi đầy đủ các kênh đã hợp nhất từ Z7a vào Z8 khi chủ đổi bối cảnh. `BusinessProfile.context_ref` chỉ tới phiên bản Z8 đã có ở mốc xem. Chưa di chuyển vật lý hai kho sang một schema mới.
- **Kiểm lại.** [Kiểm thử miền](../../tests/backend/knowledge/test_domain.py) kiểm hai hãng khác nhau, hồ sơ mở được khi có kết quả lỗi và hai lần đổi kênh. [Vòng đời](../../tests/backend/knowledge/test_lifecycle.py) kiểm phản chứng, quyền, thời hạn và lịch sử. [API](../../tests/backend/knowledge/test_routes.py) và [giao diện](../../tests/frontend/accountant.test.mjs) kiểm quyền đọc, xác nhận, ngừng dùng và tranh chấp phiên bản.

### Thay đổi đề xuất ngày 15/12/2026 · vNext

Mở rộng C14 thành Business Memory trong [§4.7](#business-memory), [§7.4](#memory-contract) và [§10.1](#memory-acceptance). Chưa thay đổi hợp đồng đang chạy. Giữ Z11, V10 và các lệnh v1.0. Trước khi triển khai cần đồng bộ các điểm sau.

| Bên liên quan đã đối chiếu | Công việc cần đồng bộ ở phiên bản kế tiếp |
|---|---|
| C01, C02, C12 | Nguồn xác nhận địa điểm, thời điểm biết dữ kiện, đơn vị đếm tái diễn, phiên bản hợp đồng và mốc kiểm lại. |
| C03, C04, C05, C06, C07, C08 | Tham chiếu phiên bản mục đã dùng, ứng viên có nguồn, phản hồi và kết quả thực, cách đánh giá biện pháp phòng ngừa. |
| C09 §5, C10 §7.1, C11 A01.5 | Giới hạn quyền tại V10, phiên bản lệnh sửa và thu hồi, ghi nhất quán với audit, xử lý sự kiện lặp hoặc đến muộn. |
| C13 S07 và đặc tả API | Xem trước nội dung lưu, sửa, ngừng dùng, báo xung đột, chuyển người phụ trách và trạng thái thiếu lịch sử. Phân biệt sửa tri thức với sửa đề xuất tài chính. |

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

### Sửa đổi 15/12/2026 · Policy Agent [vNext]

Bổ sung §7.5 về ranh giới C12 và C14, ngữ cảnh nội bộ tối thiểu và kiểm phụ thuộc sau phát hành qua C10. Theo [tổng quan v1.4](../finora-system-overview.md), đây là yêu cầu cho bản đích, chưa nghiệm thu trên MVP hiện tại.

## 13. Sources & review limitations

- `docs/plans/2026-12-13-product-redirection-design.md` §7.2 (mô hình KnowledgeItem, tier, cảnh báo) — nguồn ý tưởng của C14.
- Đề bài §6.4 (cách ly dữ liệu, PII), §7 (tình huống tự chọn).
- Số liệu [DATA] về nhóm lặp lại và cỡ mẫu kênh lấy từ phân tích dataset trong redirection v2; chưa kiểm lại trên release mới nhất.
- C14 chưa qua integration review độc lập.
