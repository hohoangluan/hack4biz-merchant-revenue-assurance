# Finora: tổng quan hệ thống

**Finora cho kế toán biết tiền nào phải về, tiền nào còn thiếu, ai đang giữ và bước tiếp theo là gì.** Mã nguồn tính mọi con số. Hai agent AI tìm nguyên nhân và soạn đề xuất. Con người xác nhận, ký và thực hiện việc đó bên ngoài Finora.

Đây là tài liệu kiến trúc chính thức mức L0 và L1. Thiết kế chi tiết nằm trong [C01 đến C14](components/). [Bản đồ triển khai](architecture/implementation-map.md) nối từng ô trong sơ đồ với mã và bài kiểm thử. Sơ đồ có bản [PDF](architecture/finora-system-architecture.pdf) và [draw.io](architecture/finora-system-architecture.drawio).

## 1. Bài toán và người dùng

Một cửa hàng đa kênh nhận tiền qua cổng thanh toán, ví, thẻ, COD, sàn và chuyển khoản. Mỗi đường có phí, lịch và bảng kê riêng. Tổng tiền có thể trông đúng khi một đơn thiếu và một khách bị thu hai lần.

| Người dùng | Cần quyết định | Màn hình |
|---|---|---|
| Kế toán, người dùng chính | Nguyên nhân có đúng không, làm gì với khoản này, ký bước một | Không gian kế toán |
| Chủ doanh nghiệp, người mua | Ký bước hai, giữ hay đổi kênh, cho dùng dữ liệu vào việc gì | Màn chủ doanh nghiệp |

MVP không có màn hình cho ngân hàng.

## 2. Nguyên tắc

1. **Mã nguồn xác lập sự thật tài chính.** Số ròng, ngày đến hạn, phép ghép, nghĩa vụ và số được đề nghị do Core tính.
2. **AI đề xuất, mã kiểm lại.** AI không đổi được số tiền, trạng thái, quyền hoặc người duyệt.
3. **Con người quyết định.** Kế toán xác nhận nguyên nhân. Người có thẩm quyền ký.
4. **Không đủ căn cứ thì nói rõ.** Khoản mơ hồ ở lại mục chưa phân bổ. Dữ liệu thiếu hiện là chưa biết, không hiện thành 0.
5. **Mỗi quyết định gắn với một phiên dữ liệu.** Dữ liệu đổi thì phải quyết định lại.
6. **Finora không chuyển tiền, không ghi sổ thật, không gửi khiếu nại.** Bàn giao cho đối tác và ngân hàng là mô phỏng.

## 3. Kiến trúc tổng quan

![Trang 1: tổng quan hệ thống, từ nguồn dữ liệu đến bàn giao và chứng từ mới](architecture/page-1.png)

Đọc theo số 1 đến 15. Dữ liệu (1) được kiểm nguồn (2) rồi chốt thành một phiên trong Evidence Store (3). Core tính số và ngày (4), ghi nghĩa vụ (5), mở hồ sơ (6). Investigation Agent tìm nguyên nhân (7), văn bản AI được kiểm (8), kế toán xác nhận (9). Recovery Agent soạn đề xuất (10), đề xuất được kiểm lần nữa (11), người có quyền ký (12). Finora tạo biên nhận mô phỏng (13), việc được làm ở hệ thống khác (14). Bộ theo dõi chờ chứng từ và kiểm lại khi đến hạn (15). Chứng từ mới quay lại bước 1.

**Chữ ký và biên nhận không làm giảm nghĩa vụ.** Chỉ chứng từ mới qua Core mới đóng được hồ sơ.

## 4. Công nghệ và tiến trình

MVP chạy hai tiến trình bằng `python -B scripts/run_services.py`.

| Tiến trình | Việc | Mã |
|---|---|---|
| Web gateway, cổng 8080 | Phục vụ giao diện, chuyển tiếp `/api/*` | [`src/frontend/server.mjs`](../src/frontend/server.mjs) |
| Ứng dụng, cổng 8000 | API, Core, hai agent, bộ hẹn giờ và SQLite nhúng | [`src/backend/api/server.py`](../src/backend/api/server.py) |

Ứng dụng là modular monolith. [Test ranh giới](../tests/backend/architecture/test_boundaries.py) chặn package gọi sai chiều. Cả hai cổng chỉ nghe trên máy cục bộ.

## 5. Các lớp và thành phần

Ba lớp năng lực là Understand, Resolve và Prevention & Improvement, trên một nền chung.

| Lớp | Thành phần | Trách nhiệm | Không được quyết định | Mã |
|---|---|---|---|---|
| Nền | C01 Data Integration | Nhận tệp, chuẩn hóa, kiểm nguồn và trùng, tạo phiên dữ liệu | Khớp hay lệch, nguyên nhân | [`data_integration`](../src/backend/data_integration/) |
| Understand | C02 Financial Intelligence | Dự báo, ghép, nghĩa vụ, mã nguyên nhân, chỉ số | Hành động, người duyệt | [`financial_intelligence`](../src/backend/financial_intelligence/) |
| Understand | C03 Investigation Agent | Giả thuyết, dẫn chứng, phản chứng, chứng từ thiếu | Số tiền, đóng hồ sơ | [`investigation`](../src/backend/investigation/) |
| Understand | C04 Human Verification | Ghi quyết định của kế toán về nguyên nhân | Số tiền, chữ ký duyệt | [`investigation/human.py`](../src/backend/investigation/human.py) |
| Resolve | C05 Recovery | Lọc hành động, chọn một, soạn nháp | Số tiền, quyền ký, tự gửi | [`recovery`](../src/backend/recovery/) |
| Resolve | C06 Resolution | Vòng đời hồ sơ, bàn giao mô phỏng, đóng và mở lại | Tự coi biên nhận là tiền về | [`resolution`](../src/backend/resolution/) |
| Prevention & Improvement | C07 Channel Review | Khuyến nghị kênh theo quy tắc | Tự đổi nhà cung cấp | [`channel_review`](../src/backend/channel_review/) |
| Prevention & Improvement | C08 Kịch bản kênh | Tính lại chi phí theo giả định của chủ | Đưa giả định thành số liệu thật | [`channel_review/simulation.py`](../src/backend/channel_review/simulation.py), [`economics.py`](../src/backend/channel_review/economics.py) |
| Nền | C09 Shared State | Phiên, giao dịch, outbox, nhật ký | Nghiệp vụ | [`shared_state`](../src/backend/shared_state/), [`src/database`](../src/database/) |
| Nền | C10 Orchestrator | Thứ tự công việc, giao sự kiện, chống lặp | Kết luận tài chính | [`orchestrator`](../src/backend/orchestrator/) |
| Nền | C11 Trust & Governance | Quyền, ngưỡng ký, consent, kiểm đầu ra AI | Nguyên nhân, số tiền | [`governance`](../src/backend/governance/) |
| Nền | C12 Policy Engine | Tra hợp đồng, phí, hạn, SOP đúng ngày | Tự duyệt tài liệu, chọn hành động | [`policy_engine`](../src/backend/policy_engine/), [`policy_catalog`](../src/backend/policy_catalog/) |
| Nền | C13 Merchant Experience | Hai giao diện và bản đọc cho từng vai trò | Tính lại số tiền | [`presentation`](../src/backend/presentation/), [`src/frontend/public`](../src/frontend/public/) |
| Nền | C14 Business Knowledge | Mẫu lặp, ca tương tự, ghi chú đã xác nhận | Dùng tri thức làm bằng chứng | [`knowledge`](../src/backend/knowledge/) |

## 6. Hiểu đúng khoản tiền

![Trang 2: Core đối soát theo từng nghĩa vụ](architecture/page-2.png)

- **Số ròng và ngày.** Tính theo hợp đồng, phụ lục A, giờ chốt và lịch nghỉ. COD tính hạn từ lúc đặt đơn, cộng 7 ngày làm việc.
- **Ghép (R04).** Lệch 0 đồng. Chuyển khoản xét từ ngày D đến D+5. Phép ghép phải duy nhất ở cả hai chiều. Nếu còn hai khả năng, nguyên nhân chỉ ở mức nghi vấn.
- **Phân loại (R06).** 22 mã của BTC, thêm mã kỹ thuật `ENG_*` khi chưa kết luận được.
- **Ưu tiên (R07).** Tiền khách trước, sau đó là khoản sắp hết hạn phản hồi, rồi đến số tiền.

Ví dụ ORD-00047: đơn vị vận chuyển đã thu 436.000 đồng, phí 17.540 đồng. Số ròng 418.460 đồng đến hạn 14/9, hết ân hạn 15/9. ORD-02186 còn 120.990 đồng chưa hết ân hạn, nên chỉ hẹn kiểm ngày 4/12.

**Simulation Tool** coi mỗi cách ghép là một giả thuyết. [Công cụ](../src/backend/investigation/simulation.py) tìm các cách ghép đủ tiền trên bản sao, rồi [đối soát lại cả cửa hàng](../src/backend/investigation/recheck.py) như thể cách đó đúng. Đơn nhận sai số dự kiến, phí lệch hợp đồng hoặc đơn khác tăng phần còn mở thì cách đó bị bác. Thiếu điều khoản hợp đồng thì ghi là chưa kiểm được. Hai cách cùng khép thì chữ trong chứng từ hoặc giờ giao dịch phải phân định, không có thì để ngỏ. Mã đọc sẵn mã đơn được nêu và phiếu của từng cách để Agent so. Agent bỏ ngỏ trong khi chỉ một cách trả đúng các đơn được nêu mã thì bị hỏi lại một lần. Mỗi giả thuyết thử tối đa 8 cặp. Kết quả mang nhãn "Phép thử, không phải bằng chứng", không ghi số dư và không được dùng để chứng minh một nhận định.

![Trang 3: điều tra, kiểm đầu ra AI và cổng R13](architecture/page-3.png)

**Cổng R13.** Kế toán xác nhận, sửa hoặc bác bỏ nguyên nhân. Sửa và bác bỏ phải có lý do. Số tiền không đổi trong cả ba trường hợp. Finora có thể soạn nháp trước, nhưng bản nháp có tiền chưa ký hoặc bàn giao được khi chưa có xác nhận. API trả 409 `confirmation_required`. Yêu cầu chứng từ 0 đồng và lịch hẹn kiểm không cần xác nhận này. Dữ kiện đổi thì xác nhận cũ hết hiệu lực.

## 7. Xử lý khoản tiền

![Trang 4: đề xuất, ký, bàn giao, đóng và mở lại](architecture/page-4.png)

1. [Recovery Planner](../src/backend/recovery/policy.py) hỏi Policy Engine, rồi lọc hành động được phép cùng số tiền, chứng từ và đường ký.
2. Recovery Agent chọn một hành động trong danh sách đó. Nếu mô hình lỗi, quy tắc chọn thay.
3. [Quy tắc ký](../src/backend/governance/approval.py) cần hai người khác nhau nếu tổng các phần liên quan trên 1.000.000 đồng hoặc hành động sửa sổ. Tổng đúng 1.000.000 đồng và không sửa sổ thì cần một người. Khi cần hai người, kế toán ký trước.
4. Bàn giao kiểm lại phiên, nghĩa vụ, xác nhận, điểm kiểm và quyền người ký trong một giao dịch. Gửi lại cùng yêu cầu trả đúng biên nhận cũ.
5. Hồ sơ chỉ đóng khi Core thấy chứng từ đủ và đúng khoản.

Ví dụ ORD-00373 có hai lần thu 931.000 đồng cho một đơn. Tiền dư thuộc về khách. Nếu một lệnh hoàn 400.000 đồng đang chờ, số được đề nghị thêm là 0. Khi lệnh đó hoàn tất, còn 531.000 đồng và cần bản đề xuất mới.

**Policy Engine** là mã tất định, không gọi mô hình. Nó trả một trong sáu trạng thái: `resolved`, `not_found`, `expired`, `not_effective`, `conflict`, `unknown`. AI có thể giúp đọc thủ tục trong hợp đồng tải lên. Nội dung đó chỉ có hiệu lực sau khi chủ doanh nghiệp duyệt. Phụ lục đã duyệt đổi thủ tục hoặc hạn, không sửa số tiền đã chốt.

## 8. Khuyến nghị kênh và đồng ý dùng dữ liệu

![Trang 5: chỉ số kênh, khuyến nghị và consent](architecture/page-5.png)

[Channel Review](../src/backend/channel_review/rules.py) chỉ dùng quy tắc. Mỗi kênh của mỗi doanh nghiệp nhận quyết định giữ, đổi, thêm hoặc bỏ. Chỉ đề nghị đổi khi khách dùng được, chủ đồng ý và lợi ích ròng dương trên cùng nhóm giao dịch. Nếu chưa đủ, kết quả là giữ có điều kiện kèm ngày xem lại. Phương án VPBank gần nhất luôn được nêu, kể cả khi chưa có giá để so.

Chủ doanh nghiệp cấp hoặc rút consent theo từng mục đích. MVP chỉ cho xem trước tên các trường.

## 9. Dữ liệu và giao dịch

Một tệp SQLite giữ toàn bộ trạng thái. [Tài liệu thư viện](../src/database/README.md) nêu cách sao lưu.

- **Lịch sử không bị ghi đè.** Mỗi lần sửa tạo phiên mới. Con trỏ chỉ phiên đang dùng.
- **Mỗi vùng dữ liệu có một chủ.** [`zones.py`](../src/backend/shared_state/zones.py) từ chối component ghi vào vùng của component khác.
- **So phiên trước khi ghi.** Người ghi nêu phiên đã đọc. Lệch phiên thì trả 409 và không ghi gì.
- **Cùng thành công hoặc cùng hủy.** Thay đổi hồ sơ, nhật ký và sự kiện nằm trong một giao dịch `BEGIN IMMEDIATE`.
- **Không gọi mô hình khi đang giữ giao dịch.**

## 10. Component interaction

Thao tác tức thời là lời gọi hàm. Việc sau khi ghi đi qua outbox trong cùng SQLite. [`events.py`](../src/backend/orchestrator/events.py) là danh sách chính thức.

| Event / command | Phát → nhận | Cách chạy trong MVP |
|---|---|---|
| DataSnapshotReady | C01 → C02 | Gọi trực tiếp trong pipeline |
| ReconcileRequested | C13 → C02 | Lệnh tính lại |
| FindingsPublished / FindingChanged | C02 → C06, C07 | Đi cùng bản đối soát đã chốt. C13 và C14 cũng đọc FindingsPublished |
| VerificationRequired | C02 → C03, C04 | Đi cùng bản đối soát đã chốt |
| EvidenceProposed / HumanDecisionRecorded | C03, C04 → C02 | **Chưa làm.** Bằng chứng mới vào qua C01 |
| InvestigationCompleted / HumanDispositionRecorded | C03, C04 → C14 | Outbox |
| VerifiedDraftCandidate | C05 → C11 | Gọi trực tiếp để kiểm nháp |
| ResolutionPlanProposed | C05 → C06, C11 | Outbox |
| ApprovalRecorded | C11 → C06 | Outbox |
| RequestHandoff / ReportProgress | C13 → C06 | Lệnh của người dùng |
| HandoffRecorded / CaseReopened | C06 → C13 | Bản đọc trên màn hình |
| CaseOutcomeRecorded | C06 → C14 | Outbox |
| OutcomeEvidenceReceived | C01 → C02, C06 | Phát lại chứng từ mô phỏng |
| OutcomeVerified | C02 → C06, C07 | Đi cùng bản đối soát đã chốt |
| NewMonitoringData | C01 → C07 | Bản đọc sau khi có dữ liệu mới |
| GoalsOrConstraintsChanged / StrategySelected | C10 → C07 | Outbox |
| KnowledgeUpdated | C14 → C03, C05, C07, C13 | Bản đọc |
| ConfirmKnowledge / RejectKnowledge / AddBusinessNote / EscalateAlert | C13 → C11, C14 | Lệnh của người dùng |
| ConsentGranted / ConsentRevoked | C11 → C10 | Outbox |

**Consistency rules:**

- Sự kiện chỉ phát sau khi dữ liệu đã ghi. Giao lại cùng sự kiện không tạo kết quả thứ hai.
- Báo cáo, đề xuất và chữ ký ghim vào một bản đối soát. Kết quả về muộn của bản cũ bị từ chối.

## 11. An toàn thông tin

![Trang 6: ba lớp kiểm mỗi yêu cầu, che dữ liệu trước khi gửi AI, niêm nhật ký và sao lưu mã hóa](architecture/page-6.png)

Finora bảo vệ dữ liệu ở ba chỗ. **Vào hệ thống:** mỗi yêu cầu qua cổng web, kiểm quyền rồi kiểm chữ ký. **Ra mô hình AI:** che thông tin người mua trước, kiểm câu trả lời sau. **Lưu trữ:** nhật ký sửa là lộ, bản sao lưu được mã hóa và khôi phục thử.

Các kiểm soát được đối chiếu với Phụ lục A của ISO/IEC 27001:2022, chuẩn VPBank đang duy trì, cùng Thông tư 09/2020 và 53/2026 của Ngân hàng Nhà nước. Đây là đội tự đối chiếu, chưa có chứng nhận. Finora chưa kết nối hệ thống nào của VPBank. Bảng đầy đủ, điểm nối và tám việc còn thiếu nằm ở [an toàn thông tin](quality/security.md).

| Rủi ro | Cách chặn |
|---|---|
| Đọc nhầm doanh nghiệp khác | Kiểm quyền ở API, công cụ của agent và kho dữ liệu. Mọi bản ghi mang mã doanh nghiệp |
| Tự duyệt hoặc ký hai lần | Hai tài khoản khác nhau. Quyền được kiểm lại khi ký và khi bàn giao |
| Chia nhỏ để né ngưỡng | Cộng các phần liên quan của cùng nghĩa vụ trước khi so ngưỡng |
| Dùng dữ liệu sai mục đích | Consent riêng cho từng mục đích, có phiên. Chỉ chủ doanh nghiệp cấp hoặc rút |
| Không truy được quyết định | Nhật ký ghi người, giờ, hành động và phiên trong cùng giao dịch |
| Sửa hoặc xóa nhật ký | Cơ sở dữ liệu từ chối lệnh sửa, xóa. Mỗi dòng niêm bằng SHA-256 nối với dòng trước, nên sửa thẳng vào tệp cũng bị phát hiện |
| Lộ người mua cho mô hình AI | Thay tên bằng nhãn, bỏ số điện thoại, email, địa chỉ, số tài khoản, rồi quét lại trước khi gửi |
| Mất dữ liệu, lộ bản sao lưu | Sao lưu mã hóa AES-256-GCM khi hệ thống đang chạy. Có lệnh khôi phục thử |
| Thư viện có lỗ hổng | Danh mục thành phần [SBOM](quality/sbom.json) và lệnh quét theo danh sách lỗ hổng công khai |

Phiên đăng nhập dùng cookie ký, `HttpOnly`, `SameSite=Strict`, hiệu lực 8 giờ. Nó chọn tài khoản demo, chưa phải xác thực danh tính thật. Đặt `FINORA_COOKIE_SECURE=1` khi chạy sau HTTPS.

Máy chủ web gắn header an toàn vào mọi phản hồi và giới hạn 1.200 lời gọi mỗi phút cho một phiên, 60 lần đăng nhập mỗi phút cho một địa chỉ. Vượt mức thì trả `429`. Bảng đối chiếu tiêu chuẩn và phần còn thiếu ở [an toàn thông tin](quality/security.md).

## 12. AI làm gì và dừng ở đâu

**AI có ích khi phải đọc nhiều chứng từ, cân nhắc giả thuyết và viết cho người bận rộn hiểu.** Phần tính tiền cần đúng từng đồng, lặp lại được và kiểm được, nên là mã.

| | Investigation Agent (C03) | Recovery Agent (C05) |
|---|---|---|
| Câu hỏi | Vì sao có khoản lệch, còn thiếu chứng từ nào? | Trong các việc được phép, nên làm việc nào trước? |
| Công cụ | Chín công cụ chỉ đọc, trong đó có `read_trace`, `read_records`, `read_contract`, `find_similar_cases` và `simulate_allocation` | Không có công cụ. Nhận sẵn danh sách hành động đã lọc |
| Giới hạn | 8 lượt gọi công cụ, 6 vòng | Phải giữ nguyên hành động, số tiền và cơ sở tính |
| Dừng khi | Có báo cáo hợp lệ, hết thời gian, hết lượt, sai phạm vi hoặc sai định dạng hai lần | Có lựa chọn hợp lệ, hết thời gian hoặc đổi dữ kiện |
| Khi không đạt | Báo cáo theo quy tắc | Phương án theo quy tắc |

Mỗi lượt chạy có 75 giây theo mặc định, mỗi lần gọi tối đa 45 giây. Xem [tài liệu prompt](submission/prompt-engineering.md).

**Investigation Agent được nạp nghề trước khi đọc hồ sơ.** System prompt của mỗi lượt chạy có bài học kế toán đã xác nhận, cách làm đã được đồng ý, điều khoản đang áp dụng và cẩm nang của loại chênh lệch đó. Lời kế toán không vào thẳng bộ nhớ: Finora viết lại thành quy tắc chung, lọc bài trùng hoặc trái, giải lại đúng đơn đó với đáp án được giấu, đạt mới chờ người có tên xác nhận. Lời giải thích không kèm cách ghép tiền thì không có đáp án để thử, nên được ghi `unchecked` và chỉ chờ người xác nhận. Kế toán bác kết luận thì bài học đã dùng tạm ngừng. Chi tiết ở [C03](components/c03-ai-verification.md#học-từ-kế-toán) và [C14](components/c14-business-knowledge.md).

**Kiểm đầu ra có hai bước.**

1. Quy tắc kiểm định dạng, phạm vi, dẫn chứng và số tiền. Dẫn chứng sai thì bỏ mục đó. Sửa số tiền hoặc trạng thái của Core thì bỏ toàn bộ lời AI.
2. Gemini Decision 2 chấm điểm cảnh báo cho từng câu hỏi. Điểm chưa hiệu chỉnh thành xác suất sai. Mã lấy điểm cao nhất và áp ngưỡng.

| Điểm cao nhất | Báo cáo điều tra | Đề xuất xử lý |
|---|---|---|
| Dưới 0,35 | Dùng lời AI | Được đi tiếp đến bước ký |
| 0,35 đến dưới 0,80 | Viết lại một lần, chưa đạt thì dùng lời theo quy tắc | Khóa ký và bàn giao |
| Từ 0,80, thiếu điểm hoặc lỗi | Dùng lời theo quy tắc | Khóa ký và bàn giao |

Đề xuất theo quy tắc cũng phải qua bước chấm này. Vì vậy khi tắt AI hoặc Decision 2 lỗi, kế toán vẫn có số, chứng từ và phương án, nhưng chưa ký được ở chế độ mặc định `enforce`. Muốn mở khóa phải lập bản mới hoặc sửa nháp, rồi chấm lại. Chữ ký cũ không chuyển sang bản mới. Người duyệt vẫn từ chối được. Hai ngưỡng là mốc nội bộ, chưa có căn cứ thống kê. Điểm đạt không thay chữ ký.

**Dữ liệu rời khỏi máy chủ**

| Nơi nhận | Gửi gì | Không gửi |
|---|---|---|
| Cổng mô hình tương thích OpenAI, `cx/gpt-6.1-terra` | Dữ kiện tối thiểu của hồ sơ đã che, dữ kiện cho ghi chú ngắn, lời giải thích của kế toán và các bài học đã che để viết lại và nén, nhãn thủ tục hợp đồng, tên cột đã có trong từ điển | Tên, số điện thoại, địa chỉ người mua, khóa API |
| Google, `gemini-decision-2` | Bản nháp và dữ kiện đã che | Như trên |
| OCR đám mây, tùy chọn | Ảnh vùng quét khi người dùng bấm đọc lại. **Ảnh không được che** | Tự động gửi cả tệp |

OCR đám mây cần cấu hình riêng, không qua Decision 2 và chỉ cho người dùng so kết quả. Bản đọc OCR cục bộ không gửi dữ liệu ra ngoài.

## 13. Theo dõi và mở lại hồ sơ

[Bộ hẹn giờ](../src/backend/api/case_monitor.py) chạy mỗi 300 giây trong ứng dụng. Nó không gọi AI, không ký và không đòi tiền.

- **Đến hẹn.** Chỉ kết luận quá hạn khi sao kê đã phủ đến ngày cần kiểm. Thiếu sao kê được báo là thiếu dữ liệu.
- **Tiền về.** Đủ thì đóng, thiếu thì giữ phần còn lại mở.
- **Tiền bị đảo.** Hồ sơ chuyển sang mở lại. Báo cáo cũ thành lịch sử và cần lượt điều tra mới.
- **Lỗi.** Thử lại với khoảng cách tăng dần, tối đa năm lần, rồi dừng và hiện trong nhật ký.

## 14. Khi có sự cố

| Sự cố | Finora làm gì | Người dùng thấy |
|---|---|---|
| Mô hình agent không trả lời | Dùng báo cáo và phương án theo quy tắc | Số tiền, chứng từ và nhãn "Theo quy tắc" |
| Decision 2 lỗi | Chặn theo hướng an toàn | Lời theo quy tắc. Mọi đề xuất chưa ký được |
| Bản đối soát đã đổi | Từ chối ghi, 409 | Yêu cầu tải lại và ký bản mới |
| Điều khoản mâu thuẫn hoặc hết hạn | Trả `conflict`, `expired` hoặc `unknown`, không chọn hộ | Phần thiếu và việc cần xác minh |
| Chứng từ về muộn | Giữ bản gốc, chốt phiên mới, tính lại | Đóng, còn mở hoặc mở lại |
| Core phát hiện mất cân đối | Không phát hành bản đối soát đó | Bản trước vẫn dùng được |
| Cơ sở dữ liệu lỗi | Hủy cả giao dịch | Báo lỗi 503, không có dữ liệu ghi dở |

## 15. Trải nghiệm hai vai trò

Kế toán mở hàng việc, thấy số tiền, nguyên nhân, dẫn chứng và bước tiếp theo. Chủ doanh nghiệp thấy tiền theo kênh, việc chờ ký và khuyến nghị. Từ một chỉ số có thể mở các đơn và chứng từ tạo ra nó. Quy ước nằm trong [design system](design/design-system.md).

## 16. Giới hạn MVP và đường lên production

| MVP hiện có | Thay bằng | Khi nào cần đổi |
|---|---|---|
| Một tiến trình ứng dụng, SQLite | PostgreSQL, khóa ở cơ sở dữ liệu | Cần từ hai tiến trình hoặc cập nhật không dừng |
| Chọn tài khoản demo | OIDC, xác thực nhiều lớp, quản lý phiên | Trước người dùng thật đầu tiên |
| Tệp trên máy chủ | Object storage mã hóa, quy định lưu giữ | Trước khi nhận chứng từ thật |
| Bộ hẹn giờ trong ứng dụng | Hàng đợi bền và worker | Có từ hai tiến trình hoặc việc nền kéo dài |
| Nhập CSV, XLSX, PDF | Kết nối sao kê, VietQR theo đơn | Có thỏa thuận và môi trường thử của ngân hàng |
| Bàn giao mô phỏng | Kết nối từng đối tác, có đối soát phản hồi | Có hợp đồng và phân quyền thực hiện |
| Cổng mô hình cho bản thử | Hợp đồng xử lý dữ liệu, giám sát chi phí và chất lượng | Trước khi gửi dữ liệu thật |

Các kết nối VPBank trong sơ đồ chưa được xây.

Số liệu để quyết định: [năng lực xử lý](quality/capacity.md), [nơi triển khai, CapEx và OpEx](quality/deployment-capex-opex.md), [kế hoạch tăng trưởng](quality/growth-plans.md), [chọn mô hình theo độ khó](quality/model-tiers.md).

## 17. Kiểm chứng

- **Phép tính.** [50 ca dự báo](../tests/backend/financial_intelligence/test_forecast_practice.py), [bất biến trên toàn bộ dataset](../tests/backend/financial_intelligence/test_full_dataset_invariants.py) và [bốn tình huống demo](../tests/backend/financial_intelligence/test_demo_situations.py).
- **Ký và R13.** [Xác nhận nguyên nhân](../tests/backend/api/test_finding_confirmation.py), [ngưỡng ký](../tests/backend/governance/test_governance.py), [luồng đầu cuối](../tests/backend/e2e/test_demo_workflow.py).
- **An toàn thông tin.** [Niêm nhật ký](../tests/database/test_audit_chain.py), [sao lưu mã hóa và khôi phục](../tests/database/test_backup.py), [header và giới hạn tần suất](../tests/frontend/security.test.mjs), [mất điện giữa giao dịch](../scripts/check_service_resilience.py).
- **AI thật, 23/12/2026.** Bốn hồ sơ demo, prompt `investigation.v12` và `recovery.v6`. Hai agent đều trả kết quả AI ở 4/4 hồ sơ. Không có số tiền nào bị đổi và không lộ dữ liệu người mua. Trung vị 14 giây cho điều tra và 16 giây cho đề xuất. ORD-00655 hiện đề xuất theo quy tắc vì phạt là nhóm nhạy cảm.
- **Sáu sự cố đã công bố, AI thật, 23/12/2026.** Dựng lại thành hồ sơ giả lập, mỗi sự cố hai hồ sơ cùng số tiền, thiếu và đủ chứng từ quyết định. 11 hồ sơ cần AI, mỗi hồ sơ năm lượt, prompt `investigation.v12`: 55/55 lượt đúng, 11/11 hồ sơ cho cùng một kết quả ở mọi lượt, không ghép sai. Trong bốn hồ sơ đủ chứng từ để ghép, quy tắc bỏ ngỏ cả bốn. Bộ này đã được dùng để sửa hệ thống, nên không phải phép thử mù. Xem [bộ sự cố](../datasets/incident-cases/README.md).
- **Học từ kế toán, AI thật, 23/12/2026.** Sau khi kế toán giải thích cách ghi riêng của cửa hàng, 12/12 đơn sau được giải, trước đó 0/12. Xem [phép đo học](../datasets/hard-cases/README.md#agent-có-học-được-không).

Mẫu bốn hồ sơ không đủ để kết luận về độ chính xác ngoài thực tế. Xem thêm [báo cáo đánh giá](submission/evaluation.md).

## 18. Truy vết yêu cầu

Mã yêu cầu theo [BRD](brd/brd.md).

| Yêu cầu | Thành phần | Quy tắc |
|---|---|---|
| BR-01, BR-02 | C01, C02, C12 | R01 đến R05 |
| BR-03, BR-04 | C02, C05, C06, C11 | R03, R05 đến R08 |
| BR-05, BR-09 | C03, C04, C14 | R06, R09, R13 |
| BR-06, BR-08 | C06, C09, C11 | R01, R05, R08, R09 |
| BR-07 | C07, C08, C13 | R10, R11 |
| BR-10 | C10, C13 | R12, đáp ứng một phần |
| BR-11 | C04, C06, C10 | R13, bàn giao còn mô phỏng |
