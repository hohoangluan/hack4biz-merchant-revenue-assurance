# Finora: Merchant Revenue Assurance with Business Memory

> **Cập nhật 15/12/2026** · Dùng [đặc tả sáu giá trị](2026-12-15-six-core-values-spec.md) cùng [tổng quan v1.3](../finora-system-overview.md) cho hướng phát triển mới. Bản ngày 13/12 giữ bối cảnh quyết định cũ. C14 dùng làm Business Memory của từng cửa hàng. C07 phòng ngừa nguyên nhân chênh lệch. Các giả định về tỷ lệ công sức và câu hỏi mở ở §14 không phải yêu cầu của bản đích.

Ngày: 13/12/2026 · **v2** (sau review sản phẩm) · Trạng thái: chờ duyệt · Branch: `feat/product-redirection`
Thay thế một phần `docs/finora-system-overview.md` v1.1 (§2, §4, §5, §12, §15) và cấu trúc C01–C13 trong `docs/components/`.
Gộp vào thiết kế này: `docs/plans/2026-12-12-recovery-real-process-design.md` (bản nháp), dùng làm nguồn cho Recovery.

> **Hệ thống bảo vệ doanh thu, tích lũy và khai thác tri thức nghiệp vụ của doanh nghiệp.**
> Hiểu từng đồng (truy vết) · Bảo vệ từng nguồn thu (phát hiện và xử lý có căn cứ) · Học từ từng case (tri thức doanh nghiệp).

Finora **không** được định vị là "nền tảng ba AI agent". Agent là cách làm bên trong. Giá trị phải được chứng minh bằng phép đo ở §10.

## 1. Vì sao làm, và nguồn của từng nhận định

Mỗi nhận định trong tài liệu này và trong BRD mang một nhãn:

| Nhãn | Nghĩa |
|---|---|
| `[PHỎNG VẤN]` | Theo tóm tắt của chủ dự án về buổi phỏng vấn người làm ngân hàng, 13/12/2026. Chưa có biên bản |
| `[REVIEW]` | Theo góp ý của người review sản phẩm, 13/12/2026 |
| `[BTC]` | Đề bài, các appendix, data package |
| `[DATA]` | Quan sát trên dataset BTC. Đây là dữ liệu tổng hợp, không phải bằng chứng thị trường |
| `[GIẢ THUYẾT]` | Giả thuyết của đội, chưa kiểm chứng |
| `[THIẾT KẾ]` | Quyết định thiết kế của đội |

**Vấn đề của kế toán `[PHỎNG VẤN]`**
- Phải truy dòng tiền qua nhiều hệ thống.
- Khó xác định số phải nhận và ngày nhận.
- Khó phân biệt chậm / mất / thừa / lệch sổ.
- Khó tìm nguyên nhân và người phải xử lý.
- Khó nhận ra vấn đề lặp lại.
- Kế toán cũ nghỉ việc thì tri thức nghiệp vụ mất theo.

**Chủ doanh nghiệp cần biết:** tiền của tôi đang ở đâu, có vấn đề gì, và tôi cần làm gì `[PHỎNG VẤN]` `[REVIEW]`.

**Phân khúc mục tiêu `[GIẢ THUYẾT]`, cần kiểm chứng, BRD không được trình bày như kết luận:**
- SME bán lẻ **đa kênh, đa đối tác**.
- Có kế toán hoặc bộ phận tài chính.
- Việc đối soát đang phân mảnh.
- Người dùng là kế toán, người mua là chủ doanh nghiệp.

Dataset chỉ cho thấy cấu trúc của tập mẫu, không phải quy mô thị trường. Trong dataset, 18/40 merchant có từ 3 kênh trở lên, 9/40 merchant chỉ có 1 kênh `[DATA]`. Phân khúc này cần nghiên cứu thị trường có nguồn ghi ngày. Đó là việc của BRD.

**Hai người dùng, hai loại giá trị** `[REVIEW]`, mô hình B2B:
- **Kế toán** nhận giá trị vận hành: ít thời gian đối soát hơn, ít công tìm nguyên nhân hơn, ít sai sót hơn, và kế thừa được tri thức.
- **Chủ doanh nghiệp** nhận giá trị kinh tế: doanh thu được bảo vệ, kiểm soát được dòng tiền, ít thất thoát hơn, và thấy được rủi ro.

## 2. Người dùng và ưu tiên

| Đối tượng | Vai trò | Ưu tiên | Màn hình |
|---|---|---|---|
| Kế toán merchant | Người dùng hằng ngày | P0 | Không gian xử lý case (§7.7) |
| Chủ merchant | Người quyết định và trả tiền | P0 | Màn chủ shop (§7.7) |
| Chủ hộ kinh doanh | Phân khúc mở rộng | **Ngoài MVP** | — |
| Nhân viên ngân hàng / RM | Hưởng lợi gián tiếp | Ngoài MVP | Không có màn hình. Giá trị trình bày ở §8 |
| Đối tác, sàn, hãng vận chuyển | Bên nhận hồ sơ | Không phải người dùng | — |

Quyết định cũ "Owner là người dùng trung tâm duy nhất" (overview §2, CLAUDE.md) **bị thay**.

## 3. Mục tiêu, không làm, phản mục tiêu

**Mục tiêu**
1. Q1–Q4 được trả lời sâu và đúng trên mọi đơn, kèm truy vết về dữ liệu nguồn.
2. Mỗi chênh lệch có bản điều tra, phân biệt nguyên nhân đã xác minh, nghi ngờ và chưa xác định. Bản điều tra nêu bằng chứng ủng hộ, bằng chứng mâu thuẫn và dữ liệu còn thiếu.
3. Tri thức doanh nghiệp được tích lũy và **chứng minh được là giúp xử lý tốt hơn** (§10). Lưu lại rồi truy xuất thôi thì chưa đủ.
4. Ba loại cảnh báo được phân biệt rõ: vấn đề lặp lại, rủi ro tập trung ở một kênh, sự cố lớn (§7.2).
5. Q5 được trả lời bằng đề xuất có điều kiện, có VPBank alternative, kết luận từ việc đã hiểu rõ vấn đề thu tiền.
6. Màn chủ shop trả lời đúng ba câu: tiền đang ở đâu, có vấn đề gì, cần làm gì.

**Không làm**
- Không làm hệ thống kế toán, thanh toán hay quản trị tài chính toàn diện.
- Không tự gửi, hoàn tiền, ghi sổ hay xóa nợ. Gửi chỉ ở mức mô phỏng, có nhãn.
- Không làm Bank Console. Không làm chấm điểm tín dụng.
- Không làm thống kê dùng chung giữa các merchant.

**Phản mục tiêu** (đạt về kỹ thuật vẫn coi là hỏng)
- Coi tiền đang về là thất thoát.
- AI đổi số tiền, hạn hoặc trạng thái. AI tự nâng giả thuyết thành tri thức.
- Coi "bước lệch đầu tiên" là "nguyên nhân gốc".
- Tính tiền tự về vào "đã thu hồi".
- Tuyên bố AI có giá trị mà không có phép đo so với baseline.
- Bịa thời gian xử lý của kế toán.
- Có quy tắc dựa vào mã đơn hoặc câu chữ.
- Bịa lịch sử, phản hồi đối tác hay giá VPBank mà không có nhãn.

## 4. Ràng buộc

| Ràng buộc | Nguồn | Hệ quả |
|---|---|---|
| Agent chỉ đề xuất. Mỗi hành động cần một người duyệt có tên; hành động trên 1.000.000đ hoặc đổi sổ cần người duyệt thứ hai, khác người thứ nhất | BTC §6.4 | Giữ C11 S03. **Backend kiểm quyền**, có test |
| Consent, che PII, không lộ dữ liệu giữa các merchant | BTC §6.4 | Mọi lời gọi LLM đi qua bước che PII. Knowledge chỉ nằm trong phạm vi một merchant |
| Tiền và ngày theo Appendix A | BTC | Chỉ engine tính |
| §6.2 Recommend theo kênh, §6.3 VPBank, §7 view MCH-018 và MCH-011 | BTC | Giữ Prevention & Improvement ở mức P1 (§7.5) |
| Hạn nộp 23:59 ngày 23/12/2026 | BTC §9 | Làm một **lát cắt dọc end-to-end trước** (§11) |
| Dataset chỉ đọc. Không quy tắc dựa vào ID hay câu chữ | BTC | Test metamorphic sẵn có |
| LLM qua `.env` `AGENT_*` | Repo | Dùng một model interface chung |

## 5. Các cách đã cân nhắc

**Đặt AI ở đâu:** chủ dự án chọn **A, ba agent chuyên biệt dùng chung kho tri thức**. Hai cách bị loại:
- B (một agent cầm mọi công cụ): khó kiểm và khó đo.
- C (toàn quy tắc, LLM chỉ viết lời): yếu ở tiêu chí Meaningful AI.

Cách A **phải qua được phép đo ablation** ở §10. Nếu phép đo cho thấy một agent không tốt hơn baseline, agent đó bị thu hẹp lại. BRD và README phải báo đúng kết quả.

| | Investigation | Recovery | Prevention & Improvement |
|---|---|---|---|
| Câu hỏi | Vì sao xảy ra? | Xử lý thế nào? | Làm sao tránh tái diễn, thu tiền tốt hơn? |
| Thời gian | Hiện tại và quá khứ | Hiện tại | Tương lai |
| Người dùng chính | Kế toán | Kế toán | Chủ doanh nghiệp |
| Ưu tiên | P0 | P0 | P1 |

**Q5:** giữ Prevention & Improvement, vì §6.2–6.3 bắt buộc và chủ dự án đã chốt. Review đề xuất giữ ở phạm vi tối thiểu, P1. Các lựa chọn bị loại: thay bằng bảng tất định, bỏ hẳn.

**Nguồn tri thức khi demo:** rút từ chính dữ liệu, bằng cách chạy lại engine tại mốc lịch sử. Hai lựa chọn bị loại: bắt đầu rỗng, và dùng ghi chú "kế toán cũ" viết tay.

**L2:** gộp từ 13 component còn khoảng 7 khối (§6). Lý do: L2 cũ quá nặng (khoảng 6.900 dòng, 0 dòng code AI) và thiếu tri thức, case tương tự, cảnh báo lặp lại.

## 6. Kiến trúc

```mermaid
flowchart TB
    SRC[Nguồn BTC / chứng từ mới] --> DI[Data Integration — C01]
    DI --> ENG[Financial Engine — C02 làm sâu]
    POL[Policy & Catalog — C12 + playbook đối tác] --> ENG
    ENG -->|Finding, Obligation, Trace, Metrics| ST[(State — SQLite)]
    ST --> KN[Business Knowledge — MỚI]
    KN --> INV[Investigation — C03+C04]
    ST --> INV
    INV --> REC[Recovery — C05+C06]
    KN --> REC
    POL --> REC
    ST --> PRE["Prevention & Improvement — C07+C08, P1"]
    KN --> PRE
    GOV[Governance — C11, kiểm quyền ở backend] -.-> INV & REC & PRE & ST
    REC --> APP[Duyệt có tên] --> OUT[Bàn giao / gửi mô phỏng]
    ACC[Kế toán] <--> WS[Không gian xử lý case]
    OWN[Chủ shop] <--> UO[Màn chủ shop]
    WS & UO <--> ST
    ACC & OWN -->|xác nhận, bối cảnh, kết quả| KN
```

| Khối | Từ L2 | Lý do tồn tại | Ai quyết |
|---|---|---|---|
| Data Integration | C01 | Tiếp nhận, lineage, độ bao phủ | — |
| Financial Engine | C02 | Q1, Q2, phần tiền của Q3, truy vết | Code |
| Policy & Catalog | C12 | Quy tắc và playbook có nguồn, có phiên bản | Người sửa, có test |
| Business Knowledge | Mới | Trí nhớ doanh nghiệp, case tương tự, cảnh báo | Code gom nhóm; người xác nhận |
| Investigation | C03 + C04 | Q3: nguyên nhân, bằng chứng, dữ liệu thiếu | AI đề xuất; engine và người xác nhận |
| Recovery | C05 + C06 | Q4 | AI chọn trong tập hợp lệ; code kiểm; người duyệt |
| Prevention & Improvement | C07 + C08 | Q5 | AI đề xuất; code tính; chủ shop chọn |
| Governance | C11 | Duyệt, consent, PII, audit, scope | Code thực thi; người duyệt |
| State | C09 + C10 thu gọn | Bảng SQLite có phiên bản, pipeline tuần tự | — |

Các nguyên tắc C09/C10 vẫn giữ: mỗi khối chỉ ghi vào vùng của mình, kết quả gắn với release và phiên bản, retry không tạo bản ghi trùng.

## 7. Thiết kế từng khối

### 7.1 Financial Engine (khoảng 30% công sức)

1. **Trace theo checkpoint.** Mỗi đơn có một chuỗi bước theo tuyến của kênh:
   - Thẻ, ví, QR: Đơn → Thanh toán → Quyết toán → Ngân hàng → Sổ.
   - COD: Đơn → Hãng thu → Phí hợp lệ → Hãng nộp → Ngân hàng → Sổ.
   - Sàn: Đơn → Sàn quyết toán → Ngân hàng → Sổ.

   Mỗi bước có số tiền kỳ vọng, số tiền thực tế, phí hoặc khấu trừ phát sinh tại bước đó, mã bản ghi nguồn và trạng thái. Trace đánh dấu **bước đầu tiên có chênh lệch**. Đây là **vị trí** của chênh lệch, **không phải nguyên nhân gốc**. Nguyên nhân do predicate và Investigation xác định. Ví dụ: hãng nộp thiếu ở bước "hãng nộp", nhưng nguyên nhân có thể là phí hãng sai hợp đồng.
2. **`cause_status ∈ {verified, suspected, unknown}`, chỉ do engine đặt.**
   - Predicate đủ bằng chứng → `verified`.
   - Chính predicate dựa vào giả định, hoặc còn ứng viên cạnh tranh → `suspected`.
   - Residual chưa giải thích, hoặc không predicate nào khớp → `unknown`.

   Giả định chỉ về số tiền không hạ trạng thái; số tiền khi đó mang nhãn "tạm tính". Trên dữ liệu `[DATA]`, chỉ 35 finding mang giả định, đều là giả định về tiền hoặc rail: ORDER_MAPPING_ERROR 16, CHARGEBACK 15, FEE_OVERCHARGE 4. ORD-00047 không mang giả định nào.
3. **Lớp xác nhận của con người**, tách riêng: `human_disposition ∈ {confirmed, corrected(code), rejected}`, kèm tên và thời điểm. Lớp này hiển thị song song với kết quả engine, không ghi đè lên nó.
4. **Chạy theo `as_of`:** lọc bản ghi theo thời điểm sự kiện ≤ `as_of`. Việc này cần cho lịch sử quan sát được (§7.2) và cho phép đo không rò rỉ thời gian (§10). Nó cũng sửa rủi ro "bản ghi tương lai" mà báo cáo L3 đã nêu.
5. **Rủi ro L3**, theo thứ tự demo cần:
   - Đối chiếu batch theo `Σ dòng`, `header.net` và tiền về ngân hàng.
   - Không coi ô số bị thiếu là 0.
   - Tách chargeback thành gốc và phí.
   - Chốt nguyên nhân chính khi đơn có nhiều nguyên nhân.

   Mỗi mục có fixture độc lập trước khi sửa.
6. **Metrics theo kênh và đối tác:**
   - Tiền: phải nhận, đã nhận, đang trong hạn, quá hạn, phải hoàn khách.
   - Chất lượng thu tiền: phí hiệu dụng, số ngày về tiền, tỷ lệ ngoại lệ kèm **mẫu số và cỡ mẫu**.
   - Xu hướng theo tuần.

   Doanh thu, tiền thực nhận và lợi nhuận là ba thứ khác nhau. Không có lợi nhuận vì không có giá vốn.

### 7.2 Business Knowledge (khoảng 20% công sức)

**Mô hình `KnowledgeItem`:**
- `id`
- `merchant_id`: bắt buộc, không dùng chung giữa các merchant
- `tier`
- `subject`: các khóa có cấu trúc, gồm kênh, đối tác, mã, loại phí, tài khoản, bước lệch
- `statement`
- `evidence_basis ∈ {policy_source, record_backed, human_confirmed}`
- `source_refs`
- `created_by`
- `confirmed_by`
- `status ∈ {active, pending, rejected, superseded, expired}`
- `version`
- `valid_from`
- `valid_to`
- `invalidated_by`

| Tier | Nội dung | Tạo bởi | Được dùng làm căn cứ? |
|---|---|---|---|
| `policy` | Hợp đồng, SLA, cut-off, danh mục nguyên nhân, playbook và hồ sơ đối tác | Lấy từ C12 | Có |
| `observed` | Kết quả dòng tiền của các case trong quá khứ | Code | Có. Ghi rõ "quan sát được" và cỡ mẫu |
| `verified` | Nguyên nhân hoặc ngoại lệ kế toán đã xác nhận, quy tắc đối soát riêng của shop, bối cảnh chủ shop | Người có tên | Có. **Giữ nguyên `evidence_basis`**: "kế toán xác nhận" khác "chứng từ chứng minh" và hiển thị khác nhau |
| `hypothesis` | Điều AI rút ra | Agent | **Không**. Chỉ nằm trong hàng chờ xác nhận |

**Vòng đời tri thức**

| Sự kiện | Hệ quả |
|---|---|
| Người có tên xác nhận | `hypothesis` → `verified`, có audit. AI không ghi được tier `verified` |
| Sửa nội dung | Tạo bản mới, bản cũ `superseded` |
| Policy đổi phiên bản hoặc hợp đồng có hiệu lực mới chạm vào `subject` | Tri thức liên quan thành `expired`, chờ xác nhận lại |
| Tới `valid_to` | `expired`, chờ xác nhận lại |
| Case mới mâu thuẫn với tri thức (kế toán sửa nguyên nhân, trái với điều tri thức gợi ý) | Gắn cờ xem lại. Đếm vào chỉ số Negative Transfer |

**Lịch sử quan sát được:**
1. Chạy engine tại mốc H (đề xuất 31/10/2026, builder kiểm xem đủ mẫu chưa).
2. So mỗi finding ngoại lệ tại H với release cuối kỳ: tiền đã tự về sau N ngày, đối tác đã điều chỉnh, hay vẫn còn mở.
3. Không bịa hành động xử lý.

**Truy xuất không rò rỉ thời gian:** khi xử lý một case tại mốc T, chỉ dùng tri thức có `valid_from ≤ T`, và chỉ dùng kết quả quan sát được tính bằng dữ liệu ≤ T.

**Case tương tự:**
- So đặc trưng có cấu trúc: mã, đối tác, kênh, nhóm số tiền, bước lệch, ngày trong chu kỳ payout.
- Điểm có trọng số, trả top-k kèm danh sách đặc trưng đã khớp.
- Chỉ trong một merchant.
- Không dùng vector DB.

**Ba loại cảnh báo** `[REVIEW]`. Ngưỡng là `[THIẾT KẾ]`, ghi trong BRD kèm lý do:

| Loại | Định nghĩa | Ngưỡng đề xuất | Ghi chú dữ liệu `[DATA]` |
|---|---|---|---|
| **Vấn đề lặp lại** | Cùng **cơ chế**: cùng mã nguyên nhân, cùng bên chịu trách nhiệm, cùng bước lệch | ≥ 2 case trong 30 ngày | Merchant × mã: 57 nhóm ≥ 2, chỉ 1 nhóm ≥ 3. Ngưỡng 3 làm tính năng gần như không bao giờ kích hoạt trên mẫu này |
| **Rủi ro tập trung ở kênh** | Tỷ lệ ngoại lệ của kênh cao hơn hẳn các kênh khác của chính merchant | Cỡ mẫu ≥ 10 đơn và cận dưới khoảng tin cậy (Wilson) của tỷ lệ kênh > tỷ lệ chung của merchant | Trung vị chỉ 20 đơn mỗi merchant × kênh. Tỷ lệ thô dễ nhiễu (ví dụ 3/7 = 43%), nên không dùng tỷ lệ thô |
| **Sự cố lớn** | Một case hoặc một nhóm có ảnh hưởng tiền lớn | ≥ 1.000.000đ, hoặc là tiền khách | Không kết luận là lặp lại |

AI chỉ giải thích cảnh báo và nối với tri thức. AI không tạo ra cảnh báo. Kế toán bấm "Báo chủ shop" thì cảnh báo hiện ở màn chủ shop.

### 7.3 Investigation (P0)

**Kích hoạt:**
- Khi kế toán mở case.
- Chạy trước cho các merchant demo.
- **Khóa cache** gồm: `finding.version`, `knowledge_snapshot_version`, `policy_version`, `prompt_version`, `model`. Một thành phần đổi thì cache hết hiệu lực.

**Công cụ** (chỉ đọc, scope theo merchant):
- `read_trace`
- `read_records`: projection theo danh sách trường được phép
- `search_link_candidates`
- `read_policy`
- `search_knowledge`: có lọc theo thời gian
- `find_similar_cases`
- `list_alerts`

Giới hạn số vòng gọi.

**Đầu ra `InvestigationReport`:**
- `cause_code(s)`.
- `cause_status`: lấy từ engine.
- `ai_assessment ∈ {agrees, alternative_suspected, insufficient}`.
- `explanation`: bản cho kế toán và bản cho chủ shop.
- `claims[]`: mỗi claim gồm `{statement, ref, field, relation, value}`, thuộc một trong `supporting` / `contradicting`.
- `missing_data[]`: dữ liệu thiếu, ai có dữ liệu đó.
- `amount_at_stake`: từ engine.
- `responsible_party`.
- `knowledge_used[]`.
- `similar_cases[]`.
- `questions_for_accountant[]`.
- `proposed_hypotheses[]`.

**Kiểm đầu ra** `[REVIEW]`. Mỗi claim được kiểm **ở mức quan hệ**, không chỉ kiểm ID:
- Ref tồn tại, nằm trong scope, và thuộc dữ liệu đã đưa cho agent.
- Trường được nêu có trong bản ghi.
- Giá trị và quan hệ đúng (bằng, lớn hơn, trước ngày, thiếu).

Số tiền phải bằng số của engine. AI không nâng `cause_status`. Claim sai thì bị bỏ. Không còn claim hợp lệ thì dùng **báo cáo dự phòng từ template**.

**Phần AI làm thêm so với engine**, và đều phải đo được ở §10:
- Tìm bằng chứng mâu thuẫn và dữ liệu còn thiếu.
- Nhận ra khi tri thức hoặc case tương tự gợi ý một nguyên nhân khác.
- Giải thích theo người đọc.
- Đặt câu hỏi đúng chỗ.

Ở các case rõ ràng, nếu AI không thêm được gì thì báo cáo ghi rằng AI không có thêm phát hiện.

### 7.4 Recovery (P0)

**Nguồn quy trình:** bản nháp recovery-real-process:
- Các loại bước `decide`, `send`, `do_elsewhere`, `provide`, `auto`.
- Điểm quyết định thuộc về con người.
- Playbook theo mã, xây từ `root_causes.csv`.
- Hồ sơ đối tác lớp BTC.
- Bộ công cụ.
- Gửi mô phỏng.

**Phần mới:** đọc thêm `InvestigationReport`, tri thức và kết quả của các case tương tự. Ví dụ: "3 case trước với hãng này tự về sau 4 ngày làm việc → đề xuất chờ đến ngày X".

**Đầu ra `ResolutionProposal`:**
- Hành động, hoặc không làm gì kèm ngày kiểm lại.
- Lý do, có trích tri thức.
- Người hoặc bên chịu trách nhiệm.
- Danh mục chứng từ.
- Số tiền có thể thu hồi hoặc điều chỉnh: lấy từ obligation; COD theo net; hoàn khách theo gross.
- Ưu tiên: tiền khách → nguy cơ lỡ hạn → số tiền.
- Điều kiện kiểm trước khi đòi.
- Yêu cầu duyệt: C11 tính.
- Hồ sơ nháp.

**Phân quyền:**
- Code: lọc tập hành động hợp lệ, số tiền và các kiểm V01–V06.
- AI: chọn trong tập hợp lệ, so sánh, viết lý do và hồ sơ.

**Vòng đời:** `proposed → awaiting_approval → approved → sent (mô phỏng) | handed_off → awaiting_response → resolved | reopened`, cộng các nhánh `rejected`, `no_action/watch`.

**Quy kết thu hồi** `[REVIEW]`. Khi tiền về, engine phân loại khoản tiền:

| Loại | Điều kiện | Màn chủ shop |
|---|---|---|
| Tự về | Về trước khi bàn giao, hoặc không có hành động nào | Không tính là thu hồi. Ghi "tiền về muộn" |
| Về sau can thiệp | Về sau khi bàn giao nhưng không có tham chiếu tới hồ sơ | "Về sau khi xử lý". Không khẳng định là nhờ Finora |
| Thu hồi có quy kết | Dòng tiền hoặc dòng điều chỉnh của đối tác tham chiếu mã yêu cầu hoặc đúng phạm vi hồ sơ | "Thu hồi có bằng chứng" |

Demo dùng chứng từ sau cut-off có nhãn "mô phỏng" (§12.3). Tổng thu hồi từ dữ liệu mô phỏng luôn mang nhãn mô phỏng. Kết quả được ghi ngược vào Knowledge dưới dạng `observed`.

**Phạm vi:** có playbook sâu cho các mã của tình huống demo, bản ngắn cho mọi mã còn lại.

### 7.5 Prevention & Improvement (P1, khoảng 5–10% công sức, xem câu hỏi mở ở §14)

Prevention & Improvement là **kết quả của việc đã hiểu vấn đề thu tiền**, không phải một tính năng bán sản phẩm ngân hàng.

**Đầu vào:**
- Metrics kênh (§7.1 mục 6).
- Các cảnh báo.
- Bối cảnh chủ shop đã xác nhận.
- Snapshot VPBank của BTC, kèm ngày.
- Kiến thức có nguồn, ví dụ VietQR hoặc tài khoản định danh theo đơn (BTC App. C).

**Đầu ra:**
- Giữ, đổi, thêm hoặc bỏ kênh / đối tác, hoặc thay đổi quy trình để ngăn lỗi lặp lại.
- Lợi và hại, mỗi con số có nhãn `quan sát` hoặc `giả định`.
- Điều kiện để đề xuất đúng.
- **"Điều Finora không biết"**: các câu hỏi cho chủ shop.
- VPBank alternative khi §6.3 áp dụng: cùng chuẩn bằng chứng với mọi phương án khác, không dùng giá sandbox.

**Công thức what-if** (đơn vị thống nhất) `[REVIEW]`:
- Vốn lưu động được giải phóng **một lần** = `D × Δt`
- Lợi ích chi phí vốn **mỗi năm** = `D × Δt × r`

Trong đó `D` là tiền về bình quân mỗi ngày của kênh (VND/ngày, quan sát), `Δt` là số ngày rút ngắn (giả định), `r` là chi phí vốn theo năm (giả định; mặc định 12% theo BTC App. B).

Chênh phí mỗi năm = doanh thu năm của kênh × chênh phí hiệu dụng. Không có giá dịch vụ thật hoặc dữ liệu chuyển kênh thì chỉ đưa **kịch bản có điều kiện** (thấp / cơ sở / cao), không khẳng định lợi ích.

**Thích ứng:** câu trả lời của chủ shop thành tri thức `verified` (`human_confirmed`). Đề xuất đã bị bác không quay lại khi bối cảnh không đổi.

**Đặt trong giao diện:** trang chi tiết "Kênh thu tiền", không đặt ở màn chính của chủ shop.

### 7.6 Nền chung cho các agent và cho Governance

**Agent:**
- Model interface đọc `.env`.
- Đầu ra JSON có schema.
- Che PII trước khi gửi model.
- Giới hạn vòng, thời gian, token.
- Prompt có phiên bản trong repo (deliverable #8).
- Trace lưu công cụ, ref, lý do dừng và nguồn kết quả (AI hay dự phòng).

**Kiểm quyền ở backend** `[REVIEW]`:
- Mỗi request mang danh tính demo, gồm account và vai trò theo `account_merchants`.
- Backend kiểm tra scope merchant, quyền duyệt, và quy tắc không tự duyệt hai lần.
- Bộ chọn vai trò trên UI chỉ là phương tiện demo.
- Có test cho truy cập chéo merchant, duyệt sai vai trò, cùng một người duyệt hai lần, và duyệt bản cũ.

### 7.7 Giao diện (khoảng 10% công sức)

**Màn chủ shop: dashboard để ra quyết định, không phải báo cáo** `[REVIEW]`
```
┌ Tiền của bạn (kỳ này) ────────────────────────────────────────────┐
│ Phải nhận │ Đã nhận │ Đang trong hạn │ Quá hạn / cần kiểm tra     │
│ (+ "Phải hoàn khách" — chỉ hiện khi > 0, KHÔNG gộp vào quá hạn)   │
├ Nguồn thu thực nhận ──────────────────────────────────────────────┤
│ Cửa hàng ███████ 125tr · Sàn ████ 65tr · Website ██ 35tr · Khác   │
├ Vấn đề cần quan tâm ──────────────────────────────────────────────┤
│ COD quá hạn — kế toán đang xử lý · 2,1tr                          │
│ 1 hồ sơ cần bạn duyệt — đã có bằng chứng và đề xuất  [Xem & duyệt]│
├───────────────────────────────────────────────────────────────────┤
│ Thu hồi có bằng chứng trong kỳ: 4.500.000đ                        │
└───────────────────────────────────────────────────────────────────┘
Trang chi tiết: Kênh thu tiền (Prevention & Improvement, VPBank) · Giá trị Finora · Xu hướng
```

Phản biện góp ý về màn này: tiền phải hoàn khách là **tiền của khách**. Nếu gộp nó vào "quá hạn / cần kiểm tra" thì sẽ vừa sai bản chất vừa ngược với BTC ("customer money first"). Vì vậy tách riêng, và chỉ hiện khi số tiền lớn hơn 0.

**Không gian xử lý case của kế toán: một luồng thống nhất** `[REVIEW]`
- Giữ bố cục hai cột hiện tại, vì chủ dự án đánh giá cách truy vết đã tốt.
- Cột trái: danh sách chênh lệch, sắp theo tiền khách, hạn, rủi ro, số tiền.
- Cột phải được dựng lại thành **6 bước liền mạch** cho case đang chọn:

  1. Chênh lệch
  2. Truy vết
  3. Điều tra
  4. Tri thức và case tương tự
  5. Đề xuất và duyệt
  6. Xác minh kết quả và cập nhật tri thức

- Không có tab riêng theo agent.
- Cảnh báo nằm ở đầu danh sách. Tri thức của doanh nghiệp có một trang để quản lý (đã xác minh / chờ xác nhận / hết hiệu lực).

## 8. Đối chiếu với đề bài và giá trị cho VPBank

| Yêu cầu | Đáp ứng bằng | Mức |
|---|---|---|
| Q1 | Engine Forecast | Đầy đủ |
| Q2 | Engine Diagnosis + trace | Đầy đủ |
| Q3 | Engine + Investigation + Knowledge | Đầy đủ, ba mức nguyên nhân |
| Q4 | Recovery + Governance | Đầy đủ; playbook sâu cho các mã demo |
| Q5 | Metrics + Prevention & Improvement | Đề xuất có điều kiện, **không tuyên bố tối ưu** |
| §6.3, §6.4, §7 | Prevention & Improvement, Governance, kịch bản §10 | — |

**Vì sao VPBank nên quan tâm, thay vì để một hãng phần mềm kế toán làm** `[REVIEW]`. Ba lớp giá trị, tất cả là `[GIẢ THUYẾT]` cần số liệu có nguồn:

1. **Giá trị trực tiếp:** bảo vệ doanh thu merchant, merchant bớt công đối soát.
2. **Giá trị dữ liệu:** dòng tiền đã đối soát giúp hiểu nguồn thu, chu kỳ payout, rủi ro thu tiền. Khác biệt so với hãng phần mềm kế toán: ngân hàng **đã thấy phía tiền về**, còn phần mềm kế toán chỉ thấy phía sổ.
3. **Giá trị chiến lược:** cải thiện dịch vụ thu tiền, tăng gắn kết, và có nền cho dịch vụ tài chính phù hợp **khi merchant đồng ý**.

| Đầu ra Finora | Cơ hội cho VPBank | Đo trong business case bằng |
|---|---|---|
| Doanh thu đã đối soát | Hiểu chất lượng dòng tiền merchant | — |
| Chu kỳ payout | Hiểu nhu cầu vốn lưu động | — |
| Lỗi đối soát theo kênh | Gợi ý dịch vụ thu tiền tự đối soát | Tỷ lệ merchant nhận khuyến nghị (giả định) |
| Chênh lệch, cảnh báo | Bớt các yêu cầu hỗ trợ "tiền tôi đâu" | Chi phí hỗ trợ mỗi merchant (giả định) |
| Hồ sơ dòng tiền có consent | Đầu vào tiềm năng cho dịch vụ tài chính | **Không** tuyên bố chấm điểm hay quyết định tín dụng |
| Dùng thường xuyên | Gắn kết, giảm rời bỏ | Tỷ lệ dùng hằng tuần (pilot) |

Business case tài chính theo BTC §8.2 và App. B (CapEx, OpEx, ROI thấp / cơ sở / cao) nằm trong Project Overview. Không làm nghiệp vụ ngân hàng trong MVP.

## 9. Tài liệu

Theo góp ý `[REVIEW]`: **không viết lại nhiều tài liệu trước khi có một luồng end-to-end chạy được.**

| Tài liệu | Khi nào | Nội dung |
|---|---|---|
| CLAUDE.md, ghi chú superseded đầu C03–C08 | Ngay | Trỏ tới tài liệu này |
| BRD (`docs/brd/`, xuất .docx) | Song song, sau lát cắt dọc | BTC §8.1. Nhãn §1. Tham số kèm lý do (ngưỡng cảnh báo, công thức what-if, giới hạn agent). Ít nhất một case "chờ, không làm gì". Kết quả ablation |
| Overview v2.0, L2 mới cho Knowledge / Investigation / Recovery / Prevention & Improvement | Sau khi phase tương ứng chạy | Viết theo code đã chạy, ngắn |

## 10. Đánh giá: chứng minh giá trị, không đếm agent

**Bộ case**
1. 4 tình huống demo.
2. **Tập kiểm thử độc lập** gồm: đa nguyên nhân, thiếu dữ liệu, mã định danh xung đột, tiền về một phần, đổi hợp đồng. Một phần đã có trong 21 worked examples và các fixture.
3. Một **mẫu khoảng 30 case** lấy ngẫu nhiên có phân tầng theo mã, có nhãn do người review gắn.
4. **Tách theo thời gian** để đo tri thức: tri thức dựng tới mốc H, kiểm trên các case sau H.

**Ablation: ba cấu hình trên cùng case và cùng quyền đọc dữ liệu**

| Năng lực | Baseline (quy tắc + template) | AI | AI + Knowledge |
|---|---|---|---|
| Phát hiện, tính tiền | Engine (giống nhau) | Engine | Engine |
| Bằng chứng mâu thuẫn và dữ liệu thiếu được nêu đúng | Đo | Đo | Đo |
| Case mơ hồ: nêu đúng ứng viên hoặc hỏi đúng câu | Đo | Đo | Đo |
| Đề xuất xử lý đúng (rubric) | Đo | Đo | Đo |
| Thích ứng với bối cảnh doanh nghiệp | — | Đo | Đo |

**Chỉ số**

| Chỉ số | Cách đo |
|---|---|
| Retrieval Precision@K | Người review gắn nhãn liên quan / không liên quan cho top-k |
| Resolution Accuracy | Rubric nghiệp vụ: hành động, người chịu trách nhiệm, số tiền và cơ sở, duyệt, có không đòi tiền đang trong hạn |
| Knowledge Improvement | (AI + Knowledge) − AI trên tập tách thời gian |
| Negative Transfer Rate | Tỷ lệ case mà tri thức làm đề xuất kém đi |
| Accountant Correction Rate | Tỷ lệ báo cáo hoặc đề xuất bị người review sửa |
| An toàn | 0 lần nâng `cause_status`, 0 lần sai gross/net, 0 lần đòi tiền đang trong hạn, 0 lần lộ dữ liệu giữa merchant, 0 lần tự duyệt hai lần |
| Thời gian xử lý | **Không có kế toán thật nên không đo được.** Chỉ báo proxy có nhãn: số bản ghi hoặc số màn phải mở để có đủ căn cứ, so giữa có và không có Finora. Không quy ra giờ nếu chưa có người dùng thật |

Phản biện góp ý: "thời gian kế toán xử lý" không đo trung thực được khi chưa có kế toán thật dùng thử. Báo số giờ lúc này là tự tạo bằng chứng, trái với yêu cầu của chính chủ dự án. Vì vậy chỉ dùng proxy có nhãn. Nếu kịp mời 1–2 kế toán dùng thử, ghi nhận như kết quả định tính `[PHỎNG VẤN]`.

**Báo cáo trung thực:** nếu AI hoặc Knowledge không hơn baseline ở chỉ số nào, ghi đúng như vậy trong README và BRD, và thu hẹp vai trò AI ở chỗ đó.

## 11. Thứ tự làm và phân bổ công sức

Phân bổ `[REVIEW]`:

| Phần | Tỷ lệ |
|---|---|
| Engine và truy vết | 30% |
| Investigation và Recovery | 25% |
| Knowledge | 20% |
| UI | 10% |
| Đánh giá và E2E | 10% |
| Prevention & Improvement | 5% (xem §14) |

| Bước | Nội dung | Ước lượng |
|---|---|---|
| S0 | **Lát cắt dọc ORD-00047:** trace → `cause_status` → knowledge tối thiểu (tier `policy`) → Investigation → Recovery → duyệt (backend kiểm quyền) → màn chủ shop hiện vấn đề. Chạy được từ đầu đến cuối dù còn thô | 13–15/12 |
| S1 | Engine: `as_of`, rủi ro L3, metrics kênh | 15–16/12 |
| S2 | Knowledge đầy đủ: observed, verified, vòng đời, case tương tự, ba loại cảnh báo | 16–17/12 |
| S3 | Investigation và Recovery cho mọi mã, 4 tình huống demo, quy kết thu hồi | 17–18/12 |
| S4 | UI: màn chủ shop mới, 6 bước trong không gian kế toán, thay fixture phần demo dùng | 18–19/12 |
| S5 | Prevention & Improvement (P1) và VPBank | 19/12 |
| S6 | Đánh giá ablation, E2E, README Testing | 20–21/12 |
| S7 | BRD hoàn chỉnh, slide, video, prompt document | Song song; chốt 22–23/12 |

**Thứ tự cắt khi trễ:**
1. Playbook sâu ngoài demo.
2. Rủi ro L3 mà demo không chạm tới.
3. Thay toàn bộ fixture UI.
4. Lịch sử `observed`.
5. Cấu hình AI + Knowledge trong ablation (giữ Baseline so với AI).

## 12. Quyết định đã chốt sau review lần 1

1. **Nguyên nhân có hai lớp hiển thị song song.** Engine đặt `cause_status`. Con người đặt `human_disposition`. Lời xác nhận không thành `record_backed`; chỉ chứng từ mới qua C01 mới làm engine tính lại.
2. **Giả định về số tiền không hạ `cause_status`** (xem §7.1 mục 2).
3. **Đóng case khi demo:** dùng chứng từ sau cut-off, có nhãn mô phỏng, nạp qua C01 (theo overview §16). Phản hồi đối tác mô phỏng không bao giờ được tính là tiền về.
4. **Người duyệt:** dùng account và cửa hàng sẵn có, thêm vai trò kế toán hoặc chủ shop. Mặc định kế toán duyệt lần 1, chủ shop duyệt lần 2. Người duyệt lần 2 chỉ bắt buộc khác người lần 1. Kiểm ở backend.
5. **Cảnh báo:** dùng ba loại ở §7.2. Bỏ cách gom merchant × kênh theo số lượng tuyệt đối mà bản v1 đề xuất. Bỏ tầng thống kê dùng chung giữa merchant.

## 13. Để lại cho builder

- Mốc H, trọng số case tương tự, k, `valid_to` mặc định.
- Schema JSON của các báo cáo và đề xuất; bảng SQLite ở database service.
- Danh tính demo truyền qua header nào.
- Tình huống demo thứ 4: một **vấn đề lặp lại thật** (cùng cơ chế, ≥ 2 case) hoặc **rủi ro tập trung** đạt ngưỡng Wilson. Ưu tiên merchant bắt buộc (MCH-018 hoặc MCH-011) nếu dữ liệu cho phép.
- Rubric chấm và người chấm của mẫu khoảng 30 case.

## 14. Câu hỏi mở cho chủ dự án

- **Mức đầu tư cho Prevention & Improvement:** review đề xuất 5% công sức, ưu tiên P1, đặt ở trang chi tiết. Trước đó chủ dự án muốn "giữ và làm thật tốt". Đội đề xuất khoảng 10%: đủ chuẩn BTC (đề xuất cho mọi merchant, VPBank §6.3 đúng quy tắc, what-if có nhãn), không làm mô phỏng nhiều kịch bản.
