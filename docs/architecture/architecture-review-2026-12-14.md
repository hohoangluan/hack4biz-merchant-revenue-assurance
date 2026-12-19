# Finora · Review kiến trúc và tài liệu ngày 14/12/2026

**Đọc trước** · [Bản góp ý cuối về kiến trúc và cá nhân hóa từng cửa hàng](final-recommendations.md). Tài liệu dưới đây giữ kết quả của lần rà soát đầu tiên.

**Quyết định đề xuất** — Giữ cấu trúc hiện tại. Ưu tiên hai lỗi có thể làm kế toán bỏ qua tiền thiếu, sau đó đồng bộ tài liệu nộp và bổ sung L3 theo luồng. Chưa có cơ sở để mở rộng thêm dịch vụ hoặc agent.

**Phạm vi** — Đọc trên thư mục làm việc có thay đổi chưa commit, HEAD `58c132b`, engine `c02-core-0.1.3`. Đối chiếu đề §5–8, Part C, Phụ lục A với BRD, overview, bản đồ triển khai, các hợp đồng và đường code trọng yếu. Đã rà cấu trúc 14 tài liệu L2, kiểm thử có chọn lọc các giao điểm rủi ro cao. Không phải nghiệm thu từng điều khoản L2, kiểm định thị trường, kiểm thử tải hay đánh giá hệ thống ngân hàng thật. Chưa có nhật ký giải đáp chính thức trong phạm vi đối chiếu. P0/P1/P2 dưới đây là ưu tiên review của người viết.

## 1. Đọc đúng tài liệu cho từng quyết định

| Cần biết | Nguồn ưu tiên | Giới hạn |
|---|---|---|
| BTC bắt buộc điều gì? | [Đề PDF](../competition/H4B%20S1_Round%202_Topic%202_Case.pdf), trang 3–8. Thông báo giải đáp chính thức có ưu tiên cao hơn nếu được công bố. | BTC yêu cầu kiến trúc trong slide, business flow, sequence, API, prompt và bằng chứng chạy. Không quy định mỗi component phải có một tệp L3. |
| Ai gặp vấn đề, vì sao, tiêu chí đạt là gì? | [BRD](../brd/brd.md) §04–09, §13–17 và [nghiên cứu](../brd/research/market-research.md) | BRD đánh dấu giả thuyết và giới hạn phỏng vấn. Cần kiểm chứng thêm với người trực tiếp đối soát. |
| Hệ thống muốn đạt gì? | [L0–L1](../finora-system-overview.md) §2–5, §9–11, §16–18 | Bản 1.2 là thiết kế mục tiêu. “Layer 3 — Prevention & Improvement” là nhóm năng lực, khác với cấp chi tiết thiết kế L3. |
| Ai sở hữu quyết định nào? | [L2 C01–C14](../components/) và [bản chốt](../components/_freeze-record.md) | Xem cả sửa đổi cuối ngày 13/12. Đã chốt hợp đồng chưa đủ để kết luận đã triển khai. |
| Mã đang chạy làm được gì? | [Bản đồ triển khai](implementation-map.md), [README](../../README.md), code, test, [đặc tả API](../submission/api-spec.md) | Bản đồ là điểm vào tốt nhất cho lập trình viên. Đọc cả mục “Thu gọn chủ động và phần còn thiếu”. Khi khác thiết kế, ghi nhận chênh lệch và cần người phụ trách quyết định. |
| Thuật toán và điều kiện sai thế nào? | [L3 C01](../components/c01-data-integration/l3-design.md), [L3 C02](../components/c02-financial-intelligence/l3-core-design.md), [kế hoạch kiểm chứng](../components/c02-financial-intelligence/validation-plan.md) | C02 L3 hiện gắn phiên bản 0.1.1. Các phần còn lại có chi tiết trong code, API, prompt, kế hoạch và test nhưng chưa có một lối tra cứu thống nhất. |
| Giám khảo thấy gì? | [Slide 5](../submission/deck/slides/05-architecture.html), [As-Is](../submission/diagrams/business-flow-as-is.svg), [To-Be](../submission/diagrams/business-flow-to-be.svg), [điều tra](../submission/diagrams/sequence-investigation.svg), [xử lý](../submission/diagrams/sequence-recovery.svg), [chọn kênh](../submission/diagrams/sequence-owner.svg) | Slide là bản trình bày rút gọn. Các liên kết này chỉ dẫn tới tài liệu, chưa đánh giá hình thức bản render. |

### Cơ sở thiết kế

1. **Nghiệp vụ quyết định trách nhiệm.** Kế toán phải biết ai nợ ai, dựa vào chứng từ nào và bước tiếp theo. Chủ doanh nghiệp cần biết rủi ro nào phải duyệt và phương thức thu nào đáng giữ. Ngân hàng cần hồ sơ có căn cứ để hỗ trợ merchant. Việc chọn kế toán làm người dùng chính, chủ làm người mua và VPBank làm đối tác là quyết định của Finora cần xác thực qua pilot.
2. **Đề và hợp đồng quyết định giới hạn.** Lịch, hợp đồng có hiệu lực, công thức payout và sàn kiểm soát duyệt là ràng buộc của bài thi. Đưa tham số theo nguồn và thời điểm vào C12. C11 quyết định quyền duyệt. C02 dùng các điều khoản để xác lập nghĩa vụ.
3. **Dữ liệu kiểm tra tính khả thi.** C01 xử lý cột, định dạng, độ bao phủ và tham chiếu. Nếu nguồn thiếu dữ kiện, sản phẩm phải nói rõ chưa xác minh được gì. Mã đơn mẫu chỉ dùng để chọn ví dụ hoặc kiểm thử. Cần thử cả dữ liệu mới giữ nguyên ý nghĩa và dữ liệu thay đổi bản chất giao dịch.
4. **Bằng chứng người dùng quyết định có tối ưu hay chưa.** Cho kế toán xử lý cùng nhóm hồ sơ bằng quy trình hiện tại và Finora, đo thời gian, số lần truy sai, số lần bỏ sót tiền khách và khả năng giải thích bằng chứng. Với chủ cửa hàng, kiểm tra họ có phân biệt tiền đang về với tiền quá hạn và có hiểu vì sao cần duyệt hay không. Mẫu sandbox không trả lời được các câu hỏi này.

## 2. Hai phát hiện cần ưu tiên

### P0 · Trùng mã tham chiếu có thể che khoản báo có bị thiếu

**Ảnh hưởng** — Kế toán có thể bỏ qua khoản tiền đã được thông báo chuyển đủ nhưng ngân hàng thực nhận ít hơn. Liên quan BR-01/02, §6.2 Evaluate.

Tạo bản sao độc lập của gói BTC trong thư mục tạm, cập nhật manifest cho từng biến thể để kiểm logic nghiệp vụ trên nguồn hợp lệ. Giữ nguyên giao dịch, phí và tham chiếu của MCH-018, ORD-00215. Mỗi dòng sau là một lần chạy C01 → C02.

| Biến thể | Tổng dòng quyết toán | Tổng lô STL-00159 | Báo có BNK-000860 | Kết quả đơn |
|---|---:|---:|---:|---|
| Ban đầu | 364.470 đ | 364.470 đ | 364.470 đ | NONE, received, exposure 0 |
| Báo có giảm 1.000 đ | 364.470 đ | 364.470 đ | 363.470 đ | NONE, received, exposure 0 |
| Tổng lô cũng giảm 1.000 đ | 364.470 đ | 363.470 đ | 363.470 đ | NONE, received, exposure 0 |

Cả ba lần đều được phép phát hành, cùng 14 phát hiện của merchant, 0 tác vụ xác minh. Đây là phép thử tạo thêm, không phải lỗi quan sát trên dữ liệu gốc. [Báo cáo L3 cũ](../components/l3-architecture-validation-report.md) §3 đã nêu rủi ro này. Lần này đã tái hiện trên phiên bản hiện tại.

**Đường mã** — [matching.py](../../src/backend/financial_intelligence/matching.py) dòng 85–86, 166–180 nối lô với một báo có theo mã. [actuals.py](../../src/backend/financial_intelligence/actuals.py) hàm `order_actuals` cộng dòng quyết toán thuộc lô đã nối. [integrity.py](../../src/backend/financial_intelligence/integrity.py) hàm `check_integrity` kiểm bảo toàn từng lớp riêng. Từng lớp có thể cân trong khi ba nguồn lệch nhau.

**Điều kiện sửa đạt** — Đối soát ba số ở cấp lô, gồm cả điều chỉnh hợp lệ. Khi lệch chưa giải thích được, lưu phần chênh, bằng chứng và bên cần xác minh. Không xác nhận đã nhận đủ. Lô nhiều đơn chưa đủ căn cứ phân bổ thì giữ lệch ở lô, tránh gán tùy tiện hoặc cộng lặp vào từng đơn. Kiểm thêm khoản chuyển tách, nhiều đơn chung lô, khoản điều chỉnh cả kỳ và số tiền khớp nhưng khách bị thu trùng.

### P0 · Không tìm được phương án bị diễn đạt thành không cần làm gì

**Ảnh hưởng** — BR-02/05 và §6.2 Recommend cần hướng xử lý, người chịu trách nhiệm và chứng từ cho từng ngoại lệ. Với AI tắt, 17 hồ sơ dưới đây có phương án `no_action` khác hẳn 219 hồ sơ đang chờ đúng hạn.

| Nhóm | Số hồ sơ | Ví dụ | Bước nghiệp vụ thích hợp |
|---|---:|---|---|
| ORDER_MAPPING_ERROR | 8 | MCH-015, hồ sơ gộp các liên kết sai | Giao người kiểm hai đầu mã. Một thanh toán chỉ tính một lần. Nếu sửa sổ phải qua hai người duyệt. |
| FALSE_PAYMENT_SUCCESS | 5 | MCH-009, ORD-01866, 635.000 đ, WEB, OMS báo đã trả còn lần thử VietQR thất bại | Giao người xác minh giao dịch và sao kê. Chưa yêu cầu khách thanh toán lần nữa. |
| FEE_OVERCHARGE | 4 | MCH-028, ORD-00223, 20.000 đ, nguyên nhân ở mức nghi ngờ | Xác minh biểu phí và loại thẻ trước khi đề xuất đòi tiền. |

[policy.py](../../src/backend/recovery/policy.py) dòng 93–95 và 168 trả `no_action_option` khi tập hợp lệ rỗng. [checks.py](../../src/backend/recovery/checks.py) dùng lời giải thích không cần hành động. [binding.py](../../src/backend/resolution/binding.py) chuyển trạng thái theo loại đề xuất. Ở các mẫu đã kiểm, đề xuất có điều kiện cần thêm bằng chứng nhưng thiếu người nhận việc và ngày kiểm lại. [actions.py](../../src/backend/policy_catalog/actions.py) giới hạn `investigate_pos` ở POS, trong khi ví dụ trên phát sinh trên WEB.

**Điều kiện sửa đạt** — Phân biệt đã khớp, còn hạn, thiếu chứng cứ và chưa có quy trình xử lý phù hợp. Hai tình huống sau cần giữ hồ sơ mở, nêu khoảng trống, người nhận và điều kiện xem lại. Không tự nâng nghi ngờ thành kết luận. Kiểm cả 17 hồ sơ đã nêu và 219 ca chờ để tránh biến việc chờ hợp lệ thành tra soát.

## 3. Độ phủ thực tế và các khoảng cách thiết kế

| Phép kiểm | Kết quả trên bản đang làm | Giới hạn |
|---|---|---|
| `python -B -m pytest -q --tb=short` | 265 đạt, 1 bỏ qua do yêu cầu bật thử AI thật | Có test DB tạm qua HTTP. Chưa chạy lại mô hình thật. |
| `node tests/frontend/run.mjs` | 20 đạt | Chưa thao tác trên trình duyệt trong lượt review. |
| `FinoraApi.refresh()` trong bộ nhớ, demo bật, AI tắt | 40 merchant, 2.400 kết quả đơn, 367 phát hiện ngoại lệ. Tài khoản demo mặc định có 5 merchant, tạo sẵn 13 khuyến nghị và 8 đề xuất | [server.py](../../src/backend/api/server.py) chỉ publish trong phạm vi vai trò demo. [service.py](../../src/backend/orchestrator/service.py) ưu tiên ca cấu hình và đầu hàng đợi. Đây là phạm vi tạo sẵn, không phải giới hạn xử lý của engine. |
| Gọi `publish` cho các merchant còn lại, sau đó `propose` cho các hồ sơ chưa có bản nháp | 40/40 merchant, 99 khuyến nghị có trường so sánh VPBank, 550 hồ sơ có đề xuất gồm 219 chờ và 17 no_action. Mọi khóa của 367 phát hiện ngoại lệ đều liên kết đến ít nhất một hồ sơ có đề xuất | Đây là kiểm thử nội bộ trên bộ nhớ, không cấp thêm quyền UI. Hồ sơ có thể gộp nhiều lỗi sổ. Có đề xuất chưa chứng minh đề xuất đúng, có trường VPBank chưa chứng minh so sánh phù hợp. |
| Chạy handler thực của kế toán và chủ trên ORD-00373 | Đề xuất hoàn gross 931.000 đ, `involves_books=true`, lý do `books_change`, ACC-MAI ký lần 1, ACC-LEHA ký lần 2 qua route của chủ, bàn giao mô phỏng thành công | Kết quả xác nhận cấu hình Finora. Số tiền 931.000 đ riêng lẻ chưa vượt ngưỡng. Không thực hiện hoàn tiền thật. |

**Những điểm nên giữ.** C01/C02/C12 tách nguồn, tính toán và chính sách. C03–C04 tách nhận định AI và ý kiến con người. C05–C06 tách phương án với kết quả thực hiện. C07–C08 tách số quan sát và giả định. C09–C11 quản lý trạng thái, điều phối và quyền. C13 phục vụ hai vai trò. C14 cung cấp ngữ cảnh. [Test kiến trúc](../../tests/backend/architecture/test_boundaries.py) đối chiếu một phần quyền ghi với L2 và registry sự kiện. 14 trách nhiệm này có thể cùng sống trong ba tiến trình hiện tại.

**Đánh đổi.** DB qua HTTP thêm điểm lỗi và chi phí gọi khi xử lý hàng loạt. Trước khi tách thêm, đo số lượt gọi DB, thời gian chờ và thời gian phản hồi ở phân vị 95 cho refresh, mở hồ sơ và duyệt. Chưa có benchmark so sánh phương án triển khai. C14 là Should trong BRD, nên giữ khả năng tắt khi lỗi và ưu tiên tính đúng trước mở rộng tri thức.

| Ưu tiên | Chênh lệch cần quản lý | Việc nên làm |
|---|---|---|
| P1 | [Registry](../../src/backend/orchestrator/events.py) đánh dấu `EvidenceProposed`, `HumanDecisionRecorded`, `NewMonitoringData` chưa triển khai. Xác nhận của người có thể cập nhật ngữ cảnh, chưa tự chạy lại C02. | Ghi rõ đường nào đã chạy, đường nào mô phỏng. Khi có chứng từ mới, nêu cách tái đối soát và làm mất hiệu lực đề xuất cũ. Không hứa tự học từ hiệu quả triển khai thật. |
| P1 | [C11 §4](../components/c11-trust-governance.md) quy định nhóm hành động, dòng tiền và kiểm nguồn. [approval.py](../../src/backend/governance/approval.py) xét `recoverable_vnd` và tác động sổ của đề xuất sau khâu chọn phương án. Chưa thấy C11 tự tái lập manifest nhiều dòng như thiết kế. | Giới hạn rõ một đề xuất hỗ trợ phạm vi nào. Thêm test hai khoản 600.000 đ cùng yêu cầu không tách được, dòng lặp, sai căn cứ và thay phiên bản. Đây là khoảng cách so với thiết kế, chưa chứng minh có hành vi duyệt sai trên dữ liệu BTC. |
| P1 | Ghi bản nháp Z5 và phát sự kiện là hai thao tác. [Bản đồ triển khai](implementation-map.md) đã ghi nhận thu gọn. | Mô tả cách thử lại, xử lý sự kiện trùng, mất kết nối giữa hai bước, trạng thái người dùng thấy. Test phục hồi khi lưu được bản sửa nhưng chưa phát sự kiện. |
| P1 | [API](../submission/api-spec.md) thiếu mục riêng cho `GET K/note` và `POST K/revise` đang có trong [workspace.py](../../src/backend/api/routes/workspace.py). [Prompt document](../submission/prompt-engineering.md) chưa mô tả [note.v1](../../src/backend/agents/prompts/note.v1.md) được gọi từ [case_note](../../src/backend/presentation/note.py). | Đồng bộ input, output, lỗi, phiên bản, fallback, giới hạn 280 ký tự và thời gian 30 giây của luồng note. So lại với commit nộp vì đây là phần đang thay đổi. |
| P1 | [Báo cáo đánh giá AI](../submission/evaluation.md) ghi rõ số liệu trước hai chỉnh sửa C03. Danh tính demo giả lập qua header. | Nêu đúng phiên bản đã đo. Đánh giá lại trước khi dùng số liệu cho bản mới. Không suy từ kiểm thử phân quyền demo ra xác thực triển khai thật. |

## 4. Chất lượng tài liệu cho người và agent

**Người đọc nghiệp vụ.** [BRD §9](../brd/brd.md) nối vấn đề P → yêu cầu BR → năng lực → tình huống UC. Đây là điểm mạnh. Một người mới có thể hiểu vì sao cần đối soát. Chỗ dễ hiểu sai là UC-B nói điều kiện “nếu không đổi sổ” bên cạnh ví dụ thực tế đã gắn đổi sổ. Nên nêu kết quả quan sát của ORD-00373 trước, sau đó mới giải thích biến thể. Ví dụ ORD-00315 trong bản đọc hiểu là ví dụ học nghiệp vụ. Ca thứ tư của sản phẩm là ORD-00655 theo [README](../../README.md) và [cấu hình demo](../../src/backend/api/demo-cases.txt).

**Người bảo trì và agent.** 14 tài liệu L2 có cấu trúc nhất quán, 7.258 dòng, đều có §11 hướng dẫn phần L3 cần viết. Có thể tìm được nơi chứa quyết định. Chưa dễ biết quyết định đó đã áp dụng ở phiên bản đang chạy đến đâu.

- Các tiêu đề L2 như [C02](../components/c02-financial-intelligence.md) và [C13](../components/c13-merchant-experience.md) vẫn ghi chưa triển khai. [Overview §18](../finora-system-overview.md) vẫn liệt kê component design trong danh sách cần viết. [Báo cáo L3](../components/l3-architecture-validation-report.md) ghi 100/5 test cho một mốc cũ. Giữ lịch sử và đặt liên kết tới trạng thái hiện hành ở đầu tài liệu.
- Rà 160 liên kết tương đối dạng Markdown nội tuyến trong README, CLAUDE.md và docs trước khi thêm báo cáo này cho thấy 8 lượt trỏ sai đường dẫn ở C01, C03, C06, C08, C09. Bảy lượt cần đổi `../../finora-system-overview.md` thành `../finora-system-overview.md`. Một lượt trong C03 cần trỏ đến [case ở docs/competition](../competition/H4B%20S1_Round%202_Topic%202_Case.md). Phép kiểm này không bao gồm anchor hoặc tham chiếu đặt trong dấu nháy mã.
- [CLAUDE.md](../../CLAUDE.md) nên trỏ chính xác `docs/finora-system-overview.md` và [bản đồ triển khai](implementation-map.md). Đường dẫn V5 được overview nhắc đến chưa có trong cây tài liệu đang xem. Phân loại là tham chiếu lịch sử.
- Đặt tại đầu [bản đồ triển khai](implementation-map.md) các cột **chức năng → trạng thái hiện tại → quy tắc gốc → hàm xử lý → test → giới hạn**. Đưa trạng thái triển khai vào một nơi. Giữ bản chốt như biên bản thiết kế. Đánh dấu rõ “đang chạy”, “chạy khi yêu cầu”, “mô phỏng”, “chưa triển khai”.
- [Test kiến trúc](../../tests/backend/architecture/test_boundaries.py) đọc tiêu đề và bảng Markdown của overview và C09. Đổi tên mục hoặc cấu trúc bảng cần chạy lại test này. Về sau có thể chuyển registry sang nguồn có cấu trúc và sinh bảng từ đó.

## 5. L3 nên bổ sung đến đâu?

Theo [định nghĩa nội bộ tại C02 §0](../components/c02-financial-intelligence.md), L3 mô tả quyết định và thuật toán của subsystem, L4 là code, schema và test. Mục §11 trong các L2 là danh sách công việc, chưa phải kết quả thiết kế L3. Nên tổ chức theo quyết định có rủi ro, một nơi sở hữu quy tắc, các thành phần khác dẫn link.

| Thứ tự | Đầu mối | Phần cần chốt | Bằng chứng hoàn tất |
|---|---|---|---|
| 1 | C02 phối hợp C01, C12 | Cập nhật L3 sẵn có về khớp lô ba chiều, trường hợp không đủ bằng chứng, chênh không phân bổ được và kiểm chứng sau kỳ chốt | Hai biến thể ORD-00215, lô nhiều đơn, hoàn một phần, sai khác theo thời điểm |
| 2 | C05 phối hợp C03, C04, C06 | Bảng quyết định khi không có phương án, quyền yêu cầu bổ sung, khi nào quay lại C02 | 17 ca ngoài nhóm chờ được giải thích và phân công, 219 ca còn hạn giữ nguyên ý nghĩa |
| 3 | C11 phối hợp C05, C06, C09, C10, C13 | Căn cứ số tiền, ảnh hưởng sổ, người duyệt, đổi bản, ghi dở dang, thử lại, bàn giao và kết quả | Ca biên ngưỡng, hai người, bản cũ, ngắt kết nối, mô phỏng không tạo doanh thu |
| 4 | C07–C08 cùng C12 | Kênh bán so với phương thức thu, mẫu số, độ tin cậy, chi phí chuyển đổi, điều kiện đảo lựa chọn VPBank | Mẫu nhỏ, thiếu phí/SLA, không so COD như dịch vụ thay thế trực tiếp, thay ràng buộc đổi được kết quả |
| 5 | C03–C04 cùng C14 | Ranh giới bằng chứng và tri thức, thời hạn ngữ cảnh, bác đầu ra AI, vòng xác minh | Thiếu nguồn, giả thuyết sai, AI tắt, sửa bởi người, sai merchant, không phát hành lại khi chưa có chứng từ |

### Mẫu L3 rút gọn · Phê duyệt đề xuất hoàn tiền

**Nhu cầu** — Kế toán soạn đúng khoản phải hoàn. Người thứ hai chỉ duyệt bản mà mình xem. Không ai được hiểu nhầm duyệt xong nghĩa là đã hoàn.

**Quy tắc gốc** — [BR-03, BR-06, UC-B, UC-E](../brd/brd.md), [C11 §4 S03](../components/c11-trust-governance.md). Mô tả dưới đây ghi nhận MVP, không thay đổi hợp đồng L2.

| Bước | Dữ liệu và kết quả | Đường mã, điểm cần giữ |
|---|---|---|
| Đề xuất | ORD-00373 có 931.000 đ cần hoàn và 922.807 đ net thừa. Bản nháp xét số gross. | [C05 propose](../../src/backend/recovery/api.py) lấy giá trị phương án và cờ ảnh hưởng sổ từ action hoặc obligation. Ghi Z5 theo version. |
| Kiểm yêu cầu | Cờ đổi sổ bật nên cần hai chữ ký. Nếu chỉ chờ, không tạo hành động để ký. | [C11 approval_requirement](../../src/backend/governance/approval.py) và nhánh disposition của C05. Phần ngưỡng chỉ do C11 quyết định. |
| Sửa và ký | Sửa văn bản hợp lệ tạo version mới. Ký trên phiên bản cũ bị từ chối. | [UI kế toán](../../src/frontend/public/js/views/accountant-case.js) → [revise](../../src/backend/api/routes/workspace.py) hoặc [approve](../../src/backend/api/routes/resolution.py). Kiểm phiên bản và đánh giá lại trước khi ký. |
| Ký lần hai | UI chủ dùng `proposal_id`, `proposal_version`, `decision`, `note`. Kiểm đúng chủ, bản và chữ ký trước. | [UI chủ](../../src/frontend/public/js/views/owner-api.js) → [step_two](../../src/backend/api/routes/owner.py) → [decide_step_two](../../src/backend/resolution/api.py). Route duyệt chung còn hỗ trợ kế toán khác đủ quyền theo [API](../submission/api-spec.md). |
| Bàn giao | Kiểm lại đúng bản và đủ chữ ký. Bàn giao mô phỏng. Không ghi tiền đã về chỉ vì được duyệt. | [C06 handoff](../../src/backend/resolution/api.py) kiểm lại người ký. Tiến độ, chứng từ kết quả và số tiền thu hồi là ba dữ kiện riêng. |

**Kiểm lại từ thư mục gốc** — Trong PowerShell đặt `$env:FINORA_AI_MODE='off'`, chạy lệnh dưới. Bộ E2E dùng mô hình giả và đường duyệt chung ở bước hai. Lần review này kiểm riêng đường chủ bằng handler, nên bổ sung test hồi quy tự động cho đường đó.

```powershell
python -B -m pytest -q tests/backend/governance tests/backend/recovery tests/backend/api/test_case_flow.py tests/backend/e2e/test_demo_workflow.py tests/backend/architecture
```

**Khi thay đổi** — Đổi điều kiện duyệt thì cập nhật C11 và test biên. Đổi payload thì kiểm route, API và cả hai UI. Đổi hợp đồng liên thành phần thì ghi §12 theo quy ước dự án. Khi đổi thông điệp demo phải kiểm lại README, BRD, slide và video trên cùng commit.

## 6. Cách tái hiện hai phát hiện P0

Từ thư mục gốc dùng PowerShell với Python của dự án. Đoạn này chạy cục bộ trên bản sao tạm để kiểm tiền và kiểm lại tập phương án khi chưa có hành động bị khóa. Dùng manifest mới cho bộ thử riêng để C01 có thể phân biệt thay đổi nghiệp vụ với hỏng tệp. Không sửa gói BTC, không đọc DB demo và không cần gọi mô hình. Đầu ra hiện tại là ba dòng kết luận giống nhau cho ORD-00215 và phân bố 8/5/4. Sau khi sửa, kết quả mong đợi mô tả tại §2.

```powershell
$env:PYTHONPATH='src'
@'
import csv
import hashlib
import json
import os
import shutil
import tempfile
from collections import Counter
from datetime import datetime
from pathlib import Path

os.environ["FINORA_AI_MODE"] = "off"
from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.contracts.cases import case_refs
from backend.recovery.context import bind_context
from backend.recovery.fallback import fallback
from backend.recovery.policy import options_for

stamp = datetime.fromisoformat("2026-12-02T23:59:59+07:00")


def inspect_order(path):
    run = run_pipeline(path, stamp, {"MCH-018"})
    if run.failures:
        print("blocked", run.failures)
        return
    entry = run.results[0]
    release = entry.release
    order = next(o for o in release.orders if o.order_id == "ORD-00215")
    print(order.primary_code, order.money_state, order.open_exposure_vnd,
          "findings", len(release.findings), "tasks", len(release.verification_tasks))


with tempfile.TemporaryDirectory() as folder:
    package = Path(folder) / "copy"
    shutil.copytree(DEFAULT_DATASET, package, ignore=shutil.ignore_patterns("*.sqlite"))
    inspect_order(package)
    for name, key, field in [
        ("bank_statement", "BNK-000860", "amount_vnd"),
        ("settlements", "STL-00159", "net_vnd"),
    ]:
        file = package / "data" / (name + ".csv")
        with file.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream))
        col = rows[0].index(field)
        row = next(r for r in rows if r[0] == key)
        assert int(row[col]) == 364470
        row[col] = "363470"
        with file.open("w", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream).writerows(rows)
        manifest = package / "data/_manifest.json"
        meta = json.loads(manifest.read_text(encoding="utf8"))
        meta["files"]["data/" + file.name]["md5"] = hashlib.md5(file.read_bytes()).hexdigest()
        manifest.write_text(json.dumps(meta), encoding="utf8")
        inspect_order(package)

by_cause = Counter()
for entry in run_pipeline(DEFAULT_DATASET, stamp).results:
    ctx, release = entry.context, entry.release
    for ref in case_refs(release):
        if ref.primary_code == "IN_TRANSIT":
            continue
        bound = bind_context(ctx, release, ref.case_key)
        options = options_for(ctx, bound, set(), dataset=DEFAULT_DATASET)
        if fallback(options, release.release_id)["action_code"] == "no_action":
            by_cause[(ref.primary_code, ref.money_state)] += 1
print(by_cause)
'@ | python -B -
```
