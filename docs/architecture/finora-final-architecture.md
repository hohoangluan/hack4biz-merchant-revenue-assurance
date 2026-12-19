# Finora · Kiến trúc cuối cùng theo sáu trụ giá trị

**Bản gộp 16/12/2026** · Gộp [System Overview 1.4](../finora-system-overview.md), [sáu giá trị cốt lõi](../plans/2026-12-15-six-core-values-spec.md), [kiến trúc bốn Agent](agent-architecture.md), [bản góp ý cuối](final-recommendations.md), [MVP vận hành](operational-mvp.md), [danh mục ca biên](edge-case-catalog.md), [bản đồ triển khai](implementation-map.md) và hai review ngày 14/12. Đối chiếu mã tại `58c132b` cùng thay đổi trong thư mục làm việc.

> **Ngân hàng báo có 950.000 đ cho phiên P42 dự kiến 1.000.000 đ.** Kế toán cần biết 50.000 đ nằm ở dòng nào, căn cứ nào cho phép giữ tiền, hôm nay hỏi ai và bằng hồ sơ gì. Chủ cần biết ai đang theo, đã bù bao nhiêu, có nên sửa quy trình. Khi kế toán nghỉ việc, người mới vẫn phải tiếp quản được mà không gọi người cũ.

**Finora làm gì.** Theo từng khoản tiền của cửa hàng từ đơn hàng đến sổ sách, tìm chênh lệch, xác minh nguyên nhân bằng chứng từ, chuẩn bị hồ sơ xử lý có căn cứ, theo đến khi có kết quả và đề xuất sửa quy trình để lỗi không lặp lại. Người dùng chính là **kế toán merchant**. Người mua và quyết định là **chủ doanh nghiệp**.

**Ràng buộc quan trọng nhất.** Code xác lập sự thật tài chính. AI đề xuất, engine kiểm chứng. Con người duyệt và thực hiện ngoài Finora. Finora không gửi tiền, không sửa sổ, không tự gửi hồ sơ.

**Khoảng cách lớn nhất hiện nay** là tính đúng tiền, chưa phải trí tuệ. Ba số của một lô (tổng chi tiết, tiêu đề lô, báo có) có thể lệch nhau mà vẫn báo khớp. Hồ sơ không tìm được phương án bị diễn đạt thành "không cần làm gì". Xem [§9](#gaps).

**Nhãn trạng thái dùng trong tài liệu**

| Nhãn | Nghĩa |
|---|---|
| **Đang chạy** | Có mã và kiểm thử trong repo, quan sát được |
| **Đích 1.4** | Đã ghi trong Overview và L2, chưa triển khai đủ |
| **Đề xuất** | Bổ sung ngày 14–16/12, chưa ghi changelog L2, chưa có mã |
| **Mô phỏng** | Dữ liệu giả lập hoặc kết quả sandbox, không chứng minh hiệu quả thật |

[Cấu trúc](#structure) · [Sáu trụ](#pillars) · [Lớp nền](#foundation) · [Bốn Agent](#agents) · [Luồng một ca](#flow) · [Triển khai](#deploy) · [Hiện trạng và việc cần làm](#gaps) · [Nghiệm thu](#acceptance) · [Quyết định](#decisions) · [Nguồn](#sources)

<a id="structure"></a>

## 1. Cấu trúc: sáu trụ đứng trên năm lớp nền

**Quyết định đề xuất 16/12.** Tổ chức thiết kế, tên gọi và nghiệm thu quanh **sáu trụ giá trị** người dùng cảm nhận được. Component được xây để phục vụ trụ. Năng lực dùng chung cho mọi trụ nằm ở **lớp nền**, không thành trụ riêng.

```mermaid
flowchart TB
    subgraph P["Sáu trụ giá trị · người dùng thấy"]
        direction LR
        DET["Detection<br/>C02"] --> INV["Investigation<br/>C03 · C04"] --> RES["Resolution<br/>C05"] --> TRK["Tracking<br/>C06"]
        TRK --> PRE["Prevention & Improvement<br/>C07 · C08"]
        MEM["Business Memory<br/>C14"]
    end
    subgraph F["Lớp nền · dùng chung"]
        direction LR
        DATA["Data<br/>C01 · C09"]
        GRD["Grounding<br/>C12 Policy"]
        TRU["Trust<br/>C11"]
        ORC["Orchestration<br/>C10"]
        EXP["Experience<br/>C13"]
    end
    F --> P
```

| Trụ | Câu hỏi người dùng | Kết quả phải dùng được ngay |
|---|---|---|
| **Detection · DET** | Tiền chênh ở đâu, khi nào, bao nhiêu, của ai? | Khoản lệch có mốc, hai vế so sánh và đường đi của tiền |
| **Investigation · INV** | Vì sao lệch, bằng chứng ở đâu, còn thiếu gì? | Nhận định có chứng cứ, phản chứng và bước kiểm phân biệt được các khả năng |
| **Resolution · RES** | Ngay bây giờ làm gì, với ai, bằng hồ sơ nào? | Phương án có căn cứ, tài liệu điền sẵn, nhánh chờ hoặc xin thêm chứng cứ |
| **Tracking · TRK** | Ai đang xử lý, đã hẹn gì, khi nào thật sự xong? | Người nhận việc, hạn, tiến độ và số còn mở đối chiếu được |
| **Prevention & Improvement · PRE** | Cần đổi gì để kỳ sau ít lỗi hơn? | Đề nghị sửa quy trình có căn cứ, kế hoạch thử, cách đo lại |
| **Business Memory · MEM** | Cửa hàng này vận hành thế nào, từng gặp gì, cách nào hiệu quả? | Ngữ cảnh đúng cửa hàng, đúng thời điểm, có nguồn, sửa được |

Năm trụ đầu là chuỗi công việc. **Business Memory là trụ vì người dùng cảm nhận trực tiếp** khi bàn giao và khi không bị hỏi lại. Không bắt người dùng đi qua sáu màn hình. Ca đúng hạn có thể đi thẳng từ Detection sang Tracking.

| Lớp nền | Giá trị cốt lõi | Component |
|---|---|---|
| **Data** | Chứng từ đầy đủ, có phiên bản, biết rõ phần thiếu | C01 Data Integration, C09 Shared State |
| **Grounding** | **Mọi số tiền, hạn, quyền và đề xuất trỏ được về điều khoản cụ thể, còn hiệu lực tại đúng thời điểm** | C12 Policy Intelligence và Policy Agent |
| **Trust** | Đúng người, đúng quyền, đúng phiên bản, có nhật ký | C11 Trust & Governance |
| **Orchestration** | Đúng việc, đúng thứ tự, không trùng, phục hồi được | C10 Workflow Orchestrator |
| **Experience** | Hai vai cùng nhìn một sự thật, khác nhau ở góc nhìn và quyền | C13 Merchant Experience |

### 1.1 Ma trận component × trụ

● chính · ○ phụ. Một component có thể phục vụ nhiều trụ. Không ép mỗi component vào một trụ, vì C02 vừa phát hiện vừa xác nhận kết quả cuối.

| Component | DET | INV | RES | TRK | PRE | MEM |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| C01 Data Integration | ○ | ○ | | ○ | | |
| C02 Financial Intelligence | ● | ○ kiểm lại | ○ nghĩa vụ | ○ xác nhận tiền về | ○ mẫu số | |
| C03 Investigation Agent | | ● | | | | |
| C04 Human Verification | | ● | | | | |
| C05 Recovery Agent | | | ● | | | |
| C06 Resolution Lifecycle | | | | ● | | |
| C07 Prevention & Improvement Agent | | | | | ● | |
| C08 Strategy & Simulation | | | | | ● | |
| C14 Business Memory | | ○ | ○ | ○ | ○ | ● |
| C12 Policy (nền) | ○ | ○ | ○ | ○ | ○ | ○ |
| C11, C10, C09, C13 (nền) | ○ | ○ | ○ | ○ | ○ | ○ |

### 1.2 Grounding · Policy góp gì cho từng trụ

Policy không phải trụ thứ bảy. Nó là lớp nền giúp mọi trụ có căn cứ. Cột "Ai làm" tách phần tất định khỏi phần AI.

| Trụ | C12 đóng góp | Ai làm |
|---|---|---|
| Detection | Điều khoản phí, lịch chi, hạn đã phát hành để C02 tính số kỳ vọng | **S03 bộ phân giải tất định.** C02 không gọi Agent, không chờ mạng |
| Investigation | Căn cứ giải thích chênh lệch, ngoại lệ, điều khoản có thể bác bỏ giả thuyết | S08 Policy Agent qua C10 |
| Resolution | Quyền yêu cầu xử lý, đầu mối, hồ sơ, điều kiện, hạn. Trả `resolution_paths[]` | S08 qua C10 |
| Tracking | Hạn phản hồi, điều kiện chuyển cấp, bước tiếp theo | S03 và S08 |
| Prevention & Improvement | Phát hiện quy trình không còn phù hợp với hợp đồng hoặc chính sách mới | S10 theo dõi thay đổi → C07 |
| Business Memory | Làm mất hiệu lực quy ước C14 phụ thuộc điều khoản đã đổi | S10 → C10 → C14 |

<a id="pillars"></a>

## 2. Sáu trụ

Mỗi trụ ghi: component chịu trách nhiệm, yêu cầu, hiện trạng và việc cần làm. Mã yêu cầu DET/INV/RES/TRK/PRE/MEM giữ nguyên theo [đặc tả sáu giá trị](../plans/2026-12-15-six-core-values-spec.md).

<a id="det"></a>

### 2.1 Detection · Thấy đúng chênh lệch

**Chính:** [C02](../components/c02-financial-intelligence.md) dựng đường tiền theo chặng và sinh **Obligation** (ai nợ ai bao nhiêu). **Phụ:** C01 cung cấp phạm vi nguồn, C12 S03 cấp quy tắc đã phát hành. C02 là nơi duy nhất xác lập kết luận tài chính, không dùng AI.

| ID | Yêu cầu |
|---|---|
| DET-01 | Đường đi theo cửa hàng, kênh, phương thức, đối tác, đơn, lần thu, phiên quyết toán, báo có, sổ. Mỗi chặng có kỳ vọng, thực tế, phần chưa phân bổ, nguồn. Tách ngày kinh doanh, thời điểm sự kiện, hạn, lúc phát hiện, mức đầy đủ dữ liệu |
| DET-02 | Tách tiền khách phải hoàn, tiền còn phải thu đối tác, đang trong hạn, lỗi sổ, thiếu nguồn, chưa rõ. Một vụ có thể nhiều nghĩa vụ. Không bù hai bên hưởng khác nhau |
| DET-03 | Nhóm theo nguyên nhân và đối tác, truy được đến từng dòng. Bản thay thế thì tính lại phần bị ảnh hưởng |

**Phép thử đảo chiều.** Bỏ bảng kê chi tiết P42 thì chỉ còn chênh cấp phiên, không gắn 50.000 đ cho G7. Thiếu một ngày sao kê phải hiện "thiếu dữ liệu", không điền 0.

**Việc cần làm (P0, Đề xuất).**
- So ba số ở cấp lô: tổng chi tiết, tiêu đề lô, báo có có dấu. Hiện [matching.py](../../src/backend/financial_intelligence/matching.py) nối lô với báo có theo mã, [integrity.py](../../src/backend/financial_intelligence/integrity.py) kiểm từng lớp riêng. Biến thể ORD-00215 giảm báo có 1.000 đ vẫn ra `NONE, received, exposure 0`.
- Tiền khách: phân biệt trả nhiều phần, thu vượt, thông báo lặp, trạng thái hoàn từng lần thu. Đạt khi P01 trả đủ, R02 còn 631.000 đ, R03 còn 0 đ, R08 còn 623.000 đ, B06 thiếu 27.000 đ ở lô, B10 giữ cả hai chênh ngược dấu.
- Tách logic nghĩa vụ trả khách và đối soát lô khỏi [diagnosis.py](../../src/backend/financial_intelligence/diagnosis.py).

<a id="inv"></a>

### 2.2 Investigation · Biết đủ để chọn bước tiếp theo

**Chính:** [C03 Investigation Agent](../components/c03-ai-verification.md) điều tra, [C04](../components/c04-human-verification.md) nhận xác minh của người. **Phụ:** C02 kiểm lại mọi đề xuất bằng chứng, C14 cấp tiền lệ và phản ví dụ, C12 cấp căn cứ.

| ID | Yêu cầu |
|---|---|
| INV-01 | Tách phần đã quan sát, nguyên nhân giải thích số tiền, phần chưa giải thích, giả thuyết. Dẫn đúng nguồn, dòng, phiên bản |
| INV-02 | Tìm bằng chứng phân biệt các khả năng. Bằng chứng đối lập chưa phân xử thì giữ cả hai, nêu điều kiện bác bỏ |
| INV-03 | Dùng dữ liệu hợp lệ đã có trước khi hỏi. Chỉ hỏi điều đổi được nhánh xử lý, đúng người, có lựa chọn "chưa biết" |

**Ranh giới.** AI tự chọn công cụ và hướng điều tra. Chứng cứ mới phải qua C02 tính lại. Lời xác nhận của người lưu với nguồn `human_confirmed`, vẫn có thể `unresolved`. Không biến giả thuyết thành yêu cầu đòi tiền.

**Cách hỏi ít (Đề xuất, [chi tiết](final-recommendations.md#questions)).** Xác định quyết định đang chờ, tìm trước khi hỏi, hỏi đúng người giữ thông tin, hỏi ngay tại thao tác, dùng lại đúng phạm vi. Gộp câu hỏi theo khóa: merchant, phạm vi, loại thông tin, nguồn cần lấy, kỳ, người trả lời, phiên bản. Mục tiêu thử nghiệm: 0 câu bắt buộc khi bắt đầu, tối đa 1 gợi ý lưu kinh nghiệm mỗi thao tác, 0 câu lặp khi câu trả lời còn hiệu lực.

**Việc cần làm.** Khép vòng `EvidenceProposed` / `HumanDecisionRecorded` → C02. [Registry](../../src/backend/orchestrator/events.py) hiện đánh dấu chưa triển khai. C04 đã gộp câu hỏi trong một hồ sơ, cần mở rộng gộp theo nguồn thiếu giữa nhiều hồ sơ.

<a id="res"></a>

### 2.3 Resolution · Chuẩn bị sẵn hồ sơ có căn cứ

**Chính:** [C05 Recovery Agent](../components/c05-recovery-agent.md). **Phụ:** C12 cấp hướng xử lý và căn cứ, C11 kiểm quyền và duyệt, C14 cấp quy ước đã xác nhận, C06 cho biết phiếu đang mở.

| ID | Yêu cầu |
|---|---|
| RES-01 | Gói xử lý cho người nhận: danh mục bằng chứng, bảng phân bổ, nội dung xác minh, nháp khiếu nại có điều kiện, hướng theo phản hồi. Tách bản nội bộ và bản ra ngoài |
| RES-02 | Trước khi trình: kiểm cửa hàng, nghĩa vụ, bên hưởng, lần đã gửi, hạn, xung đột. Lưu căn cứ và phiên bản. C11 là nguồn duy nhất về số người duyệt |
| RES-03 | Mỗi loại phản hồi (im lặng, đòi bổ sung, bác, hứa bù, bù một phần) có bước tiếp và điều phải chặn |

**Luồng Policy → Recovery (Đề xuất, [chi tiết](final-recommendations.md#policy-agent)).**

1. C03 xác minh nguyên nhân. C10 gắn báo cáo với đúng hồ sơ, phiên dữ liệu và nghĩa vụ.
2. C05 xin hướng xử lý qua C10. Gửi đối tác, kênh, dịch vụ, sự kiện có chứng từ, thời điểm, phiên hợp đồng trong phạm vi được cấp.
3. C12 trả `resolution_paths[]`. Mỗi hướng gồm mục đích, điều kiện, căn cứ từng ý (`PolicyAnswer`), trình tự, hồ sơ, đầu mối, hạn, ngoại lệ, hướng thay thế, điều kiện kết thúc.
4. C05 **lọc theo điều kiện trước, xếp hạng sau**. Xét tiền khách, rủi ro lỡ hạn, chứng cứ, phiếu đang mở, quy ước C14.
5. Đề xuất một bước chính, lý do, phương án thay thế, nháp, mốc kiểm lại. C11 duyệt, C06 theo dõi.

**Ví dụ đã chạy trong sandbox.** ORD-00655 của MCH-011 giao sớm 20 phút nhưng bị trừ 15.000 đ phạt giao trễ. Tắt AI, kết quả hiện tại là `dispute_penalty`, `deadline=None`, `deadline_risk=True`. Thiết kế đích: thiếu căn cứ thì soạn yêu cầu giải trình ngay. Có điều khoản tính theo giờ giao khách thì lập nháp phản đối. Điều khoản tính theo giờ bàn giao cho hãng thì đi tìm biên nhận lấy kiện và chuyển lại C03.

**Việc cần làm.**
- **P0.** Phân biệt đã khớp, còn hạn, thiếu chứng cứ, chưa có quy trình. 17 hồ sơ (8 ORDER_MAPPING_ERROR, 5 FALSE_PAYMENT_SUCCESS, 4 FEE_OVERCHARGE) hiện ra `no_action` qua [policy.py](../../src/backend/recovery/policy.py). Phải giữ mở, có người nhận và ngày xem lại. 219 ca chờ đúng hạn giữ nguyên.
- **P0.** C05 kiểm lại nghĩa vụ trước khi lập hoặc dùng lại nháp. R05, R10 đang chờ hoàn thì chặn lệnh mới.
- **P1.** Hiện [C05 `propose`](../../src/backend/recovery/api.py) gọi [`options_for`](../../src/backend/recovery/policy.py) trước khi đọc báo cáo C03. Đổi thứ tự: C10 gắn báo cáo và kết quả Policy trước khi lọc. Kiểm cho cả [chế độ AI](../../src/backend/recovery/agent.py) và [dự phòng](../../src/backend/recovery/fallback.py).

<a id="trk"></a>

### 2.4 Tracking · Theo đến khi có kết quả

**Chính:** [C06 Resolution Lifecycle](../components/c06-resolution-lifecycle.md). **Phụ:** C02 xác nhận tiền thực về, C10 nhắc việc và phục hồi, C12 cấp hạn phản hồi.

| ID | Yêu cầu |
|---|---|
| TRK-01 | Mỗi việc mở có người nhận hoặc tuyến giao lại, việc kế tiếp, mốc kiểm, nguồn hạn. Tách hạn bên ngoài, lời hẹn khách, nhắc nội bộ |
| TRK-02 | Phân biệt đã duyệt, đã bàn giao, đối tác tiếp nhận, hứa bù, bù một phần, đã đối chiếu, còn lệch sổ. Chỉ kết thúc từng nghĩa vụ khi có chứng cứ |
| TRK-03 | Đổi ca hoặc nghỉ việc: người mới thấy cả việc ngoài kỳ lọc, mã bên ngoài, việc đã làm. Không sao chép quyền người cũ |

**Vòng đời.** detected → proposed → awaiting approval → approved → handed off → monitoring → resolved / reopened. Nhánh phụ: rejected, superseded, unresolved, watch. Đã duyệt chưa phải đã thực hiện. Đã gửi chưa phải đã thu hồi. Bù một phần thì giữ phần còn mở (P42: bù 30.000 đ, còn 20.000 đ).

**Việc cần làm (P0).** C05/C06 theo từng nghĩa vụ đến khi có chứng cứ kết thúc. F03 còn hai khoản 20.000 đ và 2.000 đ. Thiếu căn cứ thì còn việc xác minh, người phụ trách và ngày xem lại. Thống nhất ngày làm việc với ngày lịch trong gợi ý chờ.

<a id="pre"></a>

### 2.5 Prevention & Improvement · Sửa nguyên nhân gây lặp

**Chính:** [C07 Prevention & Improvement Agent](../components/c07-prevention-improvement-agent.md) (giao diện: **Cải tiến vận hành**, mã `prevention`), [C08 Strategy & Simulation](../components/c08-strategy-simulation.md). **Phụ:** C02 cấp mẫu số, C14 cấp các lần thử trước, C12 S10 báo điều khoản đổi.

| ID | Yêu cầu |
|---|---|
| PRE-01 | Truy được từ đề xuất về sự cố đã quan sát. Nhóm theo cơ chế, có mẫu số, có dòng không lỗi để đối chứng. Chưa rõ nguyên nhân thì đề nghị phép kiểm thu hẹp |
| PRE-02 | Cho chủ so giữ nguyên, thay đổi nhỏ, phương án khác. Nêu ai làm, chi phí, rủi ro, mốc đo, đường quay lại. Chọn thử chưa phải đã áp dụng |
| PRE-03 | Chỉ đo sau `RecordRollout` và đủ dữ liệu kỳ. Kết luận giữ, điều chỉnh, quay lại hoặc chưa đủ căn cứ. Lưu cả thất bại vào C14 |

**Ranh giới Topic 2.** Giữ đánh giá từng merchant và kênh, so VPBank theo UC-F. Thiếu căn cứ thì trả "giữ nguyên". Tư vấn kinh doanh chung nằm ngoài phạm vi.

**Việc cần làm.** Gắn sự cố gốc và mẫu số vào [C07](../../src/backend/prevention/api.py). Thêm lệnh `RecordRollout`, tách khỏi `StrategySelected`. Luồng [owner_advice.v2](../../src/backend/agents/prompts/owner_advice.v2.md) còn phạm vi rộng, cần giới hạn theo nguyên nhân đã kiểm.

<a id="mem"></a>

### 2.6 Business Memory · Đúng bối cảnh của từng cửa hàng

**Chính:** [C14 Business Memory](../components/c14-business-knowledge.md) (package `knowledge`, view V10 trong Z11). **Phụ:** C10 chuyển sự kiện đã commit, C07 hợp nhất bối cảnh chủ theo kênh ở Z7a, C12 S10 làm mất hiệu lực quy ước lỗi thời.

| ID | Yêu cầu |
|---|---|
| MEM-01 | Lọc theo doanh nghiệp, điểm bán đã xác thực, người xem, mục đích, mốc biết, hiệu lực **trước** khi truy xuất |
| MEM-02 | Tách quan sát, nhận định AI, lời kể, quy ước đã xác nhận, ngoại lệ một lần, kết quả thực đo. AI không tự biến giả thuyết thành quy tắc |
| MEM-03 | Agent cho thấy đã dùng tiền lệ nào, khác gì, vì sao ảnh hưởng. Không có ký ức phù hợp vẫn điều tra từ dữ kiện hiện tại |

**Hồ sơ doanh nghiệp cập nhật theo kỳ (Đề xuất).** Bảy nhóm thông tin, tự dựng từ dữ liệu đã kết nối, không có bảng hỏi bắt buộc.

| Nhóm | Nguồn tự lấy |
|---|---|
| Mô hình kinh doanh | C01 loại hình, kênh, tài khoản đã che. C02 kênh có giao dịch, quy mô |
| Luồng tiền và điều khoản | C12 đối tác, phí, hiệu lực, lịch chi. C02 liên kết đã xác nhận |
| Hiện trạng vận hành | C01 kỳ dữ liệu, nguồn thiếu. C02/C06 khoản đến hạn, việc đang giữ |
| Kinh nghiệm kế toán | Chứng từ đã bổ sung, lý do bị trả hồ sơ, cách giải quyết đã xác nhận |
| Kết quả và phản ví dụ | C06 việc đã làm, C02 biến động có chứng từ, C14 ca thành công và thất bại |
| Bối cảnh chủ | Câu trả lời đã xác nhận theo kênh, lý do bác, thời hạn |
| Tùy chọn cá nhân | Lựa chọn hiển thị của từng người trong từng cửa hàng |

**Học trong lúc làm.** Chỉ quan sát sự kiện nghiệp vụ. Đề nghị lưu khi có dấu hiệu tái sử dụng, điền sẵn phạm vi, bước, ngoại lệ, nguồn. Người có tên xác nhận một lần. Gặp phản ví dụ thì tạm dừng. Đổi nhân sự thì bàn giao việc mở và quy ước, không mang sang cửa hàng khác.

**Hai mốc thời gian.** Tái hiện quyết định ngày 14/10 thì loại ghi chú viết ngày 20/10, dù ghi chú nói về giao dịch tháng 9.

**Được phép trả rỗng.** Trên 331 hồ sơ BTC (AI tắt, mốc 02/12), 273 có kết quả khi lấy tối đa 3 ca. **112 kết quả đầu chỉ khớp kênh, khoảng tiền hoặc ngày.** Chỉ 21 trùng mã, 8 khớp đủ mã, đối tác, kênh và bước. 274 quan sát lịch sử chưa có ca nào được xác nhận đã giải quyết. Vì vậy giai đoạn này tập trung **rút ngắn đường tìm chứng từ và tránh hỏi lặp**, chưa dùng lịch sử để khuyên chờ.

**Việc cần làm.**
- **P0.** Kiểm phạm vi ngay khi dựng ngữ cảnh. Quy ước GHN không xuất hiện cho GHTK. [retrieval.py](../../src/backend/knowledge/retrieval.py) hiện chỉ so trường hai phía cùng có. Tách mục `needs_review` khỏi ngữ cảnh khuyến nghị.
- **P1.** `context_ref` trong [profile.py](../../src/backend/knowledge/profile.py) hiện là `None`, cần nối bối cảnh chủ theo kênh và phiên bản. Ghi chú kế toán hiện thành ứng viên với `source_refs=[]`, cần điền sẵn đối tác, bước, chứng từ, phạm vi.

<a id="foundation"></a>

## 3. Lớp nền

### 3.1 Data · C01 và C09

[C01](../components/c01-data-integration.md) chuẩn hóa, định danh, phiên bản, phát hiện trùng và thiếu nguồn. Giữ nguyên chứng từ gốc, không kết luận mất tiền. [C09](../components/c09-shared-state.md) lưu trạng thái theo vùng có chủ sở hữu. Component không ghi vào vùng của nhau.

| Vùng | Nội dung | Chủ ghi |
|---|---|---|
| Z1 Source Snapshot | Bản ghi chuẩn hóa, độ phủ | C01 |
| Z2 Policy | Tham chiếu bản chính sách đã phát hành | C12 (C09 lưu tham chiếu) |
| Z3 Financial State | Trạng thái tiền, Finding, Obligation, Evidence Trace | C02 |
| Z4a/Z4b Verification | Báo cáo điều tra, câu hỏi, xác nhận | C03 / C04 |
| Z5 Resolution Plan | Phương án và nháp | C05 qua cổng kiểm |
| Z6 Resolution State | Vụ việc, bàn giao, kết quả | C06 |
| Z7a/b/c Prevention | Kế hoạch, mô phỏng, lựa chọn của chủ | C07 / C08 / C10 |
| Z8 Merchant Context | Mục tiêu, ràng buộc, phản hồi | C13 qua C10 |
| Z9 Governance | Duyệt, consent, nhật ký | C11 |
| Z10 Workflow | Trạng thái luồng | C10 |
| Z11 Business Memory | Hồ sơ, quy ước, quan sát, phản ví dụ. Cấp V10 | C14 |

### 3.2 Grounding · C12 Policy Intelligence và Policy Agent

**Giá trị:** mọi kết luận trỏ được về điều khoản cụ thể, đúng phạm vi, đúng thời điểm. Giữ C12 là một component vì tra cứu, chọn bản hiệu lực và phát hành dùng chung nguồn và lịch sử.

| Kỹ năng | Việc | Trạng thái |
|---|---|---|
| S01–S07 | Danh mục, phân giải tất định (S03), phát hành (S06) | S03 nội bộ **Đang chạy** qua [policy_catalog](../../src/backend/policy_catalog/__init__.py) |
| S08 Policy Agent | Diễn giải và trả hướng xử lý | [Một phần đã chạy ngày 19/12](implementation-map.md#policy-now). Code lập `resolution_paths[]`, AI giải thích |
| S09 | Đọc nguồn chính thức công khai trong lượt cách ly | Đích 1.4, chưa có |
| S10 | So thay đổi, lập `PolicyChangeProposal`, tìm hồ sơ phụ thuộc | Đích 1.4, chưa có |

**Năm trạng thái `PolicyAnswer`.** `resolved` dùng được cho đúng câu hỏi. `candidate` chờ thẩm định. `conflict` chuyển người phân xử. `insufficient` chỉ rõ phần thiếu. `denied` dừng, không lộ nguồn. Không dùng độ tự tin của mô hình để đổi trạng thái. Trường hạn trống không có nghĩa được phép chờ.

**Tự tìm khi thiếu (Đề xuất).** Tách câu hỏi thành các ý cần kiểm. Đọc bản đã phát hành trước. Thiếu quy định công khai thì S09 tra [Công báo](https://congbao.chinhphu.vn/), [Cổng văn bản Chính phủ](https://vanban.chinhphu.vn/) hoặc trang chính thức của đối tác. C11 kiểm đích và nội dung, **không gửi mã đơn, tên shop, số tiền, hợp đồng ra ngoài**. Lưu ngay phiên bản nguồn, điều khoản, quan hệ sửa đổi. Trả phần đủ, theo dõi phần thiếu, C10 mở lượt mới khi có căn cứ.

**Lưu để lần sau không tra web.** Danh mục nguồn và lần kiểm, phiên bản tài liệu (mã băm, ngày ban hành, dự thảo hay chính thức), điều khoản và quan hệ, hướng xử lý và phụ thuộc, việc đang chờ. Lần hai mục tiêu 0 lượt web. Hợp đồng riêng tách theo doanh nghiệp.

**Tự cập nhật (Đề xuất, chưa bật).** C10 lập lịch, S09 đọc, S10 so thay đổi. Văn bản mới ở URL khác, trang cũ đổi nội dung, bản mới được duyệt, nguồn lỗi: mỗi tình huống có hành động riêng ([bảng](final-recommendations.md#updates)). Thay đổi thực chất chỉ thành căn cứ sau khi người phụ trách duyệt qua C11 và S06 phát hành `PublicationReceipt`. Kế toán không duyệt lại cùng chính sách cho từng đơn.

**Hai kho tri thức.** C12 giữ quy định và hướng dẫn nghề dùng chung, có nguồn, có phiên bản. C14 giữ kinh nghiệm riêng cửa hàng. Quy ước nội bộ mâu thuẫn hợp đồng thì giữ hợp đồng, đưa quy ước ra rà soát. C12 không đọc V10 trực tiếp.

### 3.3 Trust · C11

| Quyết định | Code | AI | Người |
|---|---|---|---|
| Số tiền, hạn, nghĩa vụ | Xác nhận từ dữ liệu và chính sách | Điều tra, đề xuất bằng chứng | Bổ sung, xác nhận có nguồn |
| Phương án Recovery | Hành động hợp lệ, số tiền, điều kiện | Chọn, so sánh, lập hồ sơ | Sửa trong giới hạn, duyệt |
| Biện pháp phòng ngừa | C08 so sánh | C07 đề nghị | Chủ quyết định, người phụ trách xác nhận áp dụng |
| Phê duyệt, consent | Kiểm quyền, phiên bản, nhật ký | Không có quyền | Người có danh tính |
| Thực thi tiền, sổ, khiếu nại | Không có trong MVP | Không được | Ngoài Finora sau khi đủ duyệt |

Xác minh (C04) khác phê duyệt (C11). Quy tắc số tiền xét duyệt chỉ định nghĩa ở [C11 §4 S03](../components/c11-trust-governance.md). C11 cấp `ToolGrant` và `MemoryGrant` cho Agent theo từng lượt.

### 3.4 Orchestration · C10

[C10](../components/c10-workflow-orchestrator.md) ghim merchant, phiên bản dữ liệu, hợp đồng, chính sách, mốc nghiệp vụ và mốc biết cho mỗi tác vụ. Điều phối theo [sổ sự kiện](../../src/backend/orchestrator/events.py): `FindingsPublished`, `VerificationRequired`, `ResolutionPlanProposed`, `ApprovalRecorded`, `HandoffRecorded`, `OutcomeVerified`, `KnowledgeUpdated`… Hợp đồng bổ sung của 1.4: `PolicyQuery → PolicyAnswer`, `PublicationReceipt`, `RecordRollout`.

**Quy tắc nhất quán.** Thử lại không nhân đôi case, hành động hay chữ ký. Ghi đồng thời phải so phiên bản. Không vòng điều tra vô hạn. AI lỗi không làm mất kết quả tài chính đã công bố.

### 3.5 Experience · C13

| Giao diện | Câu hỏi | Trụ dùng |
|---|---|---|
| **Không gian kế toán** | Lệch gì, hỏi ai, lần trước xử lý thế nào? | DET, INV, RES, TRK, MEM |
| **Màn chủ doanh nghiệp** | Khoản nào cần quyết, việc nào chưa xong, sửa gì để ít tái diễn? | DET, RES, TRK, PRE, MEM |

Hai UI dùng chung trạng thái đã công bố, khác ở góc nhìn và quyền. Không có Bank Console. Khi AI ngừng vẫn xem được số liệu, chứng từ, việc đã nhận và biểu mẫu.

<a id="agents"></a>

## 4. Bốn Agent

Bốn vai trò logic, có thể dùng chung bộ chạy và mô hình. Không gọi Agent cho mọi giao dịch hoặc để đọc trạng thái đã có. [Chi tiết kỹ năng và công cụ](agent-architecture.md#investigation).

| Agent | Trụ | Kỹ năng | Không được làm |
|---|---|---|---|
| C03 Investigation | INV | `locate_evidence_gap`, `test_alternatives`, `prepare_verification` | Sửa số, sửa quy định, nâng tiền lệ thành chứng cứ |
| C05 Recovery | RES | `select_next_action`, `assemble_case_pack`, `plan_response_branches` | Gửi, ghi sổ, hoàn tiền, xác lập đã thực hiện |
| C07 Prevention & Improvement | PRE | `test_recurrence`, `design_small_trial`, `review_trial` | Gọi mô phỏng là hiệu quả thật, tự triển khai |
| C12 Policy Agent (S08) | Nền Grounding | `resolve_policy_question`, `research_official_policy`, `assess_policy_change`, `explain_policy_basis` | Tự phát hành, gửi dữ liệu riêng ra ngoài |

**Năm hợp đồng dùng chung.** `AgentTask` (C10 tạo), `SkillSpec` (C12 S04 đăng ký, S06 phát hành), `ToolGrant` và `MemoryGrant` (C11 cấp), `AgentResult` (component kiểm, rồi C11 và C10 kiểm). Câu lệnh trong chứng từ, ghi chú, trang web là dữ liệu, không cấp quyền.

**Chọn đúng phần tri thức cho từng Agent (Đề xuất).**

| Agent | Nhận vào | Điều kiện |
|---|---|---|
| C03 | Điểm lệch đầu tiên, nguồn thiếu, tối đa hai ca đối chiếu kèm điểm khác | Trùng kênh, số tiền hoặc ngày đơn thuần không đủ |
| C12 | Nguyên nhân, đối tác, dịch vụ, mốc, tham chiếu hợp đồng được phép | Kinh nghiệm C14 không xác lập quyền khiếu nại |
| C05 | Nghĩa vụ, bên chịu trách nhiệm, `resolution_paths`, chứng từ, hạn | Không khuyên chờ chỉ vì một lần tiền về sau |
| C07 | Chỉ số theo kỳ, mức đủ dữ liệu, mục tiêu còn hiệu lực, lý do từng bác | Thiếu mục tiêu thì đưa phương án theo giả định |

**Lỗi và chi phí.** C10 đặt trước hạn thời gian, số vòng, lượt công cụ, token, chi phí theo tác vụ gốc. Hết ngân sách thì dùng cách không phụ thuộc AI. Phân biệt "không tìm thấy", "chưa đọc hết", "không có quyền", "mạng lỗi". Fallback gắn nhãn rõ.

<a id="flow"></a>

## 5. Một ca đi qua toàn hệ thống

```mermaid
sequenceDiagram
    participant U as C13 Kế toán
    participant W as C10 Điều phối
    participant G as C11 Kiểm soát
    participant F as C02 Engine
    participant I as C03 Investigation
    participant P as C12 Policy
    participant R as C05 Recovery
    participant T as C06 Lifecycle
    participant M as C14 Memory
    U->>W: Mở hồ sơ
    W->>G: Kiểm người, vai trò, phạm vi
    W->>W: Ghim merchant, phiên bản, hai mốc thời gian
    F-->>W: Finding, Obligation đã phát hành
    W->>I: AgentTask điều tra (kèm V10 đã lọc)
    I-->>W: Nguyên nhân, phản chứng, câu hỏi còn thiếu
    W->>F: Đề xuất bằng chứng để tính lại
    W->>R: Nghĩa vụ + báo cáo C03
    R->>W: Xin hướng xử lý
    W->>P: PolicyQuery
    P-->>W: resolution_paths[] + PolicyAnswer
    W-->>R: Hướng xử lý có căn cứ
    R-->>W: Đề xuất, nháp, mốc kiểm lại
    W->>G: Duyệt đúng phiên bản
    G-->>T: Bàn giao, người thực hiện ngoài Finora
    T->>F: Chứng từ kết quả
    F-->>T: Xác nhận tiền thực về
    W->>M: Sự kiện đã commit → quan sát / ứng viên
```

**P42 qua sáu trụ.** Detection: B91 khớp tổng bảng kê, chênh 50.000 đ ở dòng K9 của G7. Investigation: K9 giải thích phép trừ, chưa chứng minh áp cho G7. Grounding: C12 tra điều khoản K9 ngày phát sinh, phụ lục riêng, mẫu R17 hôm nay. Resolution: bổ sung vào phiếu R17 có sẵn, không mở phiếu mới. Tracking: bù 30.000 đ, giữ 20.000 đ còn mở. Prevention: nếu nhiều phiên chứng minh tệp xuất mất số 0 đầu mã kiện, đề nghị thử giữ mã dạng văn bản. Memory: lưu cho An, không áp cho Bình. [Chi tiết](../plans/2026-12-15-six-core-values-spec.md#case-p42).

<a id="deploy"></a>

## 6. Triển khai

```
Trình duyệt → frontend :8080 (server.mjs, public/) → backend :8000 (Python) → database :8100 (sở hữu SQLite)
```

Ba tiến trình, gọi nhau qua HTTP/JSON. Chạy: `python -B scripts/run_services.py`. Số component không quyết định số tiến trình. 14 trách nhiệm cùng sống trong ba tiến trình. Ánh xạ component → package → route ở [bản đồ triển khai](implementation-map.md).

| Ranh giới | Hiện có | Cần cho thử vận hành |
|---|---|---|
| Trình duyệt → backend | Danh tính demo qua header `X-Finora-Principal` | Xác thực thật, phân quyền theo cửa hàng, tách dữ liệu demo |
| Backend → database | HTTP nội bộ, CAS theo phiên bản, outbox | Ghi nháp và sự kiện nhất quán, phục hồi sau khởi động lại |
| Backend → mô hình AI | Nội dung đã giới hạn, có fallback | Phạm vi, ngân sách, kiểm soát nội dung theo tác vụ |
| C12 → nguồn công khai | Chưa có | Chỉ S09, truy vấn công khai tối thiểu |
| Doanh nghiệp → đối tác, ngân hàng | Bàn giao mô phỏng | Người có quyền tự thực hiện, nhập biên nhận |

**Số đo cục bộ (14/12).** Queue MCH-018 cần 21 lượt gọi DB, 292–328 ms. Hồ sơ ORD-00047 cần 10 lượt. Một `refresh()` từ DB rỗng 1.932 lượt gọi. [Handler chung](../../src/backend/api/server.py) giữ khóa trong lúc chạy, một yêu cầu AI lâu có thể chặn merchant khác.

**Việc cần làm (P1).** Gom lượt đọc theo màn. Tách phần tính lâu khỏi khóa. Dùng chung lớp HTTP phía frontend ([owner-api.js](../../src/frontend/public/js/views/owner-api.js) đang tự gọi fetch). Mô tả route thực bằng OpenAPI ([mẫu hai route](case-workspace.openapi.yaml)). API spec ghi 42 route, registry có 45 mẫu.

<a id="gaps"></a>

## 7. Hiện trạng: đã có gì, còn thiếu gì

| Trụ / nền | Đang chạy | Còn thiếu trước khi dùng thật |
|---|---|---|
| Detection | C01, C02 cho 2.400/2.400 đơn, 40/40 merchant | So ba số cấp lô, nghĩa vụ trả khách nhiều phần |
| Investigation | C03 có công cụ và fallback, C04 gộp câu hỏi trong một hồ sơ | Vòng chứng cứ → C02, gộp câu hỏi nhiều hồ sơ |
| Resolution | C05 đề xuất cho 550 hồ sơ, duyệt hai người qua C11 | Không còn `no_action` cho ca thiếu quy trình, Policy trước khi lọc |
| Tracking | C06 bind đề xuất, bàn giao, kết quả | Theo từng nghĩa vụ đến chứng cứ, nhắc việc sau khởi động lại |
| Prevention | C07, C08, so VPBank cho 40 merchant | Sự cố gốc, mẫu số, `RecordRollout`, đo sau áp dụng |
| Memory | C14 hồ sơ, quan sát, xác nhận, tìm ca tương tự | Lọc phạm vi, `context_ref`, tách `needs_review`, trả rỗng |
| Grounding | S03, phụ lục riêng, `resolution_paths`, S08 diễn giải tại chỗ | Phát hành quy định nội bộ, S09 tra ngoài và S10 giám sát |
| Trust | Duyệt, consent, nhật ký | Danh tính thật, chống hai chữ ký cùng người |

### Thứ tự sửa

| Ưu tiên | Việc | Đạt khi |
|---|---|---|
| **P0 · Tiền khách** | C02 phân biệt trả nhiều phần, thu vượt, hoàn từng lần. C05 kiểm lại nghĩa vụ trước khi dùng nháp | P01 đủ, R02 còn 631.000 đ, R03 còn 0, R08 còn 623.000 đ. R05, R10 chặn lệnh mới |
| **P0 · Tiền cửa hàng** | So ba số cấp lô. Giữ khoản chung kỳ ở lô. Theo từng nghĩa vụ đến chứng cứ | B06 thiếu 27.000 đ ở lô, B10 giữ hai chênh ngược dấu, F03 còn 20.000 đ và 2.000 đ |
| **P0 · Không im lặng** | Ca thiếu quy trình giữ mở, có người nhận, ngày xem lại | 17 hồ sơ có bước tiếp, 219 ca chờ giữ nguyên |
| **P0 · Giới hạn tri thức** | C14 kiểm phạm vi, hiệu lực, bằng chứng | GHN không sang GHTK. ORD-80038 còn hạn được chờ, ORD-80039 quá hạn được truy |
| **P1 · Policy Agent** | `resolution_paths`, lưu theo phiên bản, Policy trước khi lọc | Cùng khoản phạt, đổi mốc tính phạt thì đổi hướng. Lần hai không tra web |
| **P1 · Bớt hỏi** | Hồ sơ tự dựng, gộp yêu cầu cùng nguồn, quy ước từ thao tác | Câu đã trả lời còn hiệu lực không hỏi lại |
| **P1 · API** | Gom đọc DB, lớp HTTP chung, OpenAPI | Route khớp đặc tả. Merchant B không chờ khi A đang gọi AI |
| **P2 · Đo cá nhân hóa** | Bật tắt từng nguồn tri thức trên cùng hồ sơ | Báo cả ca tốt lên, xấu đi, nên trả rỗng |

**Điểm xuất phát.** [52 tình huống mô phỏng](../../datasets/merchant-scenarios/README.md): 25 đạt, 20 cần xem lại, 7 thiếu kết quả cấp lô. Kiểm thử: 265 đạt, 1 bỏ qua (cần AI thật). Frontend 20 đạt.

<a id="acceptance"></a>

## 8. Nghiệm thu

**Thước đo theo trụ** (chưa có kết quả pilot).

| Trụ | Người kiểm | Thước đo |
|---|---|---|
| Detection | Kế toán trưởng | Vụ đúng loại, đúng số, đúng thời điểm. Lấy mẫu cả giao dịch không cảnh báo |
| Investigation | Kế toán đối soát | Phút đến căn cứ, tỷ lệ hỏi lại dữ kiện đã có, kết luận sai khi thiếu bằng chứng |
| Resolution | Người nhận phiếu | Phiếu đủ ngay lần đầu, số lần sửa, phiếu thừa hoặc bị bỏ qua |
| Tracking | Người giao và nhận ca | Việc vô chủ, hẹn bị lỡ, vụ đóng thiếu bằng chứng |
| Prevention | Chủ và vận hành | Tỷ lệ lỗi cùng cơ chế trước và sau, chi phí và tác dụng phụ |
| Memory | Người tiếp quản | Số lần hỏi lại, thời gian dựng lại vụ, lần dùng sai phạm vi |
| Grounding | Người thẩm định | Đúng nguồn và hiệu lực, kết luận sai khi thiếu căn cứ, tỷ lệ dùng lại không cần web |

**Ca Policy bổ sung** cho [POL-01…18](../components/c12-policy-capability-catalog.md#policy-acceptance): đổi mốc tính phạt giữ nguyên số tiền; đổi mốc ghi số dư; hỏi lần đầu, hỏi lại, đổi shop, nguồn bị thu hồi; văn bản sửa đổi hiệu lực lùi kèm dự thảo.

**Thử vận hành.** 12 SME trong 8 tuần theo [BRD §17](../brd/brd.md#pilot). Hai đường bắt buộc: khách báo thu hai lần (931.000 đ) và phiên P42. Chạy lại khi tắt AI, từ chối tra ngoài, thiếu nguồn, thay chính sách. [Ma trận](operational-mvp.md#acceptance), [48 ca biên](edge-case-catalog.md#acceptance).

**Chặn đưa vào dùng** nếu lộ dữ liệu cửa hàng khác, tạo sai nghĩa vụ, xử lý trùng, bỏ qua duyệt, bịa hạn, báo xong thiếu chứng cứ, dùng thông tin tương lai.

**Đo phần việc giảm được.** Cùng hồ sơ, cùng thời điểm, cùng mô hình, so ba nhánh: chỉ chứng từ và chính sách; thêm hồ sơ doanh nghiệp; thêm kinh nghiệm đã xác nhận. Chỉ coi là cải thiện khi bớt hỏi hoặc nhanh hơn **mà vẫn giữ chất lượng chứng từ và quyết định**.

<a id="decisions"></a>

## 9. Quyết định kiến trúc

| Quyết định | Phương án đã cân nhắc | Lý do | Xem lại khi |
|---|---|---|---|
| Sáu trụ giá trị là trục thiết kế và nghiệm thu | Tổ chức theo ba lớp Understand/Resolve/Prevention | Trụ khớp câu hỏi người dùng và thước đo. Ba lớp vẫn đúng như nhóm trụ | Người dùng không phân biệt được hai trụ |
| Policy là lớp nền Grounding, không là trụ | Trụ thứ bảy "Compliance" | Policy góp cho cả sáu trụ. Người dùng không mua "tra quy định" mà mua kết quả có căn cứ | Có người dùng riêng chỉ dùng tra cứu chính sách |
| Map component × trụ nhiều-nhiều | Một component một trụ | C02 vừa phát hiện vừa xác nhận kết quả | — |
| Giữ tên package code (`financial_intelligence`, `knowledge`, `prevention`) | Đổi theo tên trụ | Tránh sửa import, test, API spec, deck sát ngày nộp. Nhãn trụ dùng ở tài liệu, mã yêu cầu, UI | Sau vòng thi, nếu đội thống nhất |
| C12 một component, chưa tách dịch vụ | Tách Policy service | Dùng chung nguồn và lịch sử. Chỉ cần ranh giới mạng cho S09 | Cần cách ly triển khai hoặc tải tra cứu khác hẳn |
| Ba tiến trình HTTP, chưa thêm broker | Tách thêm dịch vụ | Chưa có số đo cho thấy cần | p95 vượt ngưỡng sau khi đã gom đọc |
| C14 tìm theo thuộc tính, chưa dùng ngữ nghĩa | Vector search | Giải thích được, đủ cho mục tiêu tìm chứng từ | Có tập nhãn cho thấy bỏ sót do khác diễn đạt |
| Policy tự tìm nguồn công khai, người duyệt mới phát hành | Agent tự phát hành | Sai căn cứ có thể làm sai tiền và hạn | — |

**Nguyên tắc không đổi.** P01 lấy nghiệp vụ merchant làm trung tâm. P02 tính đúng tiền trước. P03 bằng chứng hơn khẳng định. P04 xác minh dần: code, AI, người. P05 AI tự chủ có giới hạn. P06 tiền khách ưu tiên. P07 trạng thái chung, sở hữu rõ. P08 vòng phản hồi chỉ xác nhận khi có chứng cứ. P09 lõi ổn định, mở rộng có điểm. P10 dataset BTC là nghiệm thu, không phải luật hard-code.

<a id="sources"></a>

## 10. Áp dụng và nguồn

**Để tài liệu này thành hợp đồng chính thức.** Các mục **Đề xuất** cần ghi changelog §12 ở L2 liên quan theo [quy trình đóng băng](../components/_freeze-record.md): C02 (ba số cấp lô, nghĩa vụ trả khách), C05 (thứ tự Policy trước lọc, không `no_action`), C10 (gắn báo cáo và Policy), C12 (`resolution_paths`, lưu và giám sát), C14 (lọc phạm vi, hồ sơ theo kỳ, trả rỗng). Sau đó kiểm lại file consume, [API spec](../submission/api-spec.md), [test kiến trúc](../../tests/backend/architecture/test_boundaries.py) và bản đồ triển khai. Cập nhật [Overview](../finora-system-overview.md) §1 và §4 theo cấu trúc trụ và nền.

**Tài liệu nguồn vẫn giữ phần chi tiết**

| Tài liệu | Giữ gì |
|---|---|
| [finora-system-overview.md](../finora-system-overview.md) | L0–L1 đích 1.4, bảng sự kiện C10, ranh giới quyền, kiến trúc nghiệm thu |
| [six-core-values-spec](../plans/2026-12-15-six-core-values-spec.md) | Yêu cầu DET…MEM, ca P42 đầy đủ, hai giao diện |
| [agent-architecture.md](agent-architecture.md) | Kỹ năng, công cụ, quyền nhớ và quên, kiểm soát chi phí |
| [final-recommendations.md](final-recommendations.md) | Hỏi ít, hồ sơ theo kỳ, L3 luồng đọc học hỏi, Policy Agent chi tiết, ví dụ Shopee, GHN, thuế |
| [operational-mvp.md](operational-mvp.md) | Thử vận hành, dừng an toàn, ma trận nghiệm thu |
| [edge-case-catalog.md](edge-case-catalog.md) | 48 ca biên theo trụ và Agent |
| [implementation-map.md](implementation-map.md) | Component → package → zone → route, khoảng cách với mã |
| [architecture-review-2026-12-14.md](architecture-review-2026-12-14.md) | Cách tái hiện hai lỗi P0 |
| [financial-intelligence-knowledge-api-review.md](financial-intelligence-knowledge-api-review.md) | Số đo DB, tổ chức thư mục, REST và OpenAPI |
| [docs/components/](../components/) | Hợp đồng L2 C01–C14, vẫn là nguồn sự thật cho implementation |
