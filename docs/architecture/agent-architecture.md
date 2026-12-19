# Finora · Kiến trúc bốn Agent

**Thiết kế 1.4 · 15/12/2026** · [System Overview](../finora-system-overview.md#components) · [Hiện trạng mã nguồn](implementation-map.md#pilot-gaps) · [Thử vận hành](operational-mvp.md#acceptance)

Một kế toán nhận bàn giao thấy ngân hàng đã báo có đúng bảng kê nhưng cửa hàng vẫn thiếu 50.000 đ. Người này cần biết **dòng nào đã được xác minh, tài liệu nào còn thiếu, ai đang giữ phiếu và có thể làm gì tiếp**. Từ cùng sự cố đó, chủ cửa hàng cần biết có nên thay đổi quy trình. Mỗi Agent chỉ nhận phần quyết định mình có thể hỗ trợ.

| Câu hỏi người dùng | Nơi nhận | Đầu ra người dùng kiểm được | Người hoặc hệ thống có quyền chốt |
|---|---|---|---|
| Bảng kê đúng với ngân hàng, vì sao vẫn hụt? | [C03 · Investigation](#investigation) | Chặng lệch, nguồn ủng hộ và bác bỏ, một câu hỏi có khả năng đổi kết luận | C02 tính lại theo chứng cứ. C04 ghi nhận trả lời của người có thẩm quyền |
| Căn cứ nào cho phép khoản trừ, gửi mẫu nào hôm nay? | [C12 · Policy Agent](#policy) | Trạng thái, điều khoản, đoạn nguồn, thời điểm và giới hạn cho từng ý | S03 phân giải theo bản phát hành. Người phụ trách thẩm định thay đổi qua S06 và C11 |
| Với số còn mở, tôi cần bổ sung gì vào phiếu cũ? | [C05 · Recovery](#recovery) | Danh sách chứng từ, phân bổ, lời xác minh, nháp và nhánh theo phản hồi | C11 kiểm quyền và duyệt, C06 theo dõi. Người có trách nhiệm thực hiện ngoài hệ thống |
| Lần sau nên sửa khâu nào và biết có hiệu quả bằng cách nào? | [C07 · Prevention & Improvement](#prevention) | Màn **Cải tiến vận hành** nêu cơ chế gây lỗi, cách thử nhỏ, chi phí, khi nào dừng và đo lại | Chủ quyết định. C08 tính theo giả định và đo sau áp dụng. C10 ghi nhận riêng từng mốc |

**Phạm vi.** Đây là bốn vai trò logic, có thể dùng chung bộ chạy và mô hình. C02 xác lập số tiền, C06 giữ tiến độ, C14 giữ trí nhớ theo cửa hàng. Không cần gọi Agent cho từng giao dịch hoặc để đọc một trạng thái đã có. Bản chạy hiện tại có [ReadTool và AgentResult](../../src/backend/agents/runner.py), [công cụ điều tra](../../src/backend/investigation/tools.py), [C05](../../src/backend/recovery/api.py), [C07](../../src/backend/prevention/api.py) và [danh mục nội bộ](../../src/backend/policy_catalog/__init__.py). Đến 19/12, [S03 và một phần S08 đã chạy cục bộ](implementation-map.md#policy-now). S09 tra cứu theo danh mục. S10 chạy tùy chọn trong tiến trình API. Phân quyền bộ nhớ theo lượt và phát hành đa tổ chức cần nghiệm thu riêng. Tên công cụ trong bảng là giao diện logic của L2.

### Gemini Decision 2 kiểm tra đề xuất trước khi ký

Trong MVP, [C11 Trust](../../src/backend/governance/decision_review.py) dùng Gemini Decision 2 để rà từng bản đề xuất C05 và bản sửa của kế toán. Vai trò này thuộc lớp kiểm soát F3 trong thiết kế v2. C11 đối chiếu lý do, hành động và nháp với dữ kiện hồ sơ và báo cáo C03 cùng phiên bản nếu có. Gemini chấm rủi ro mâu thuẫn chứng từ, suy luận quá chắc, chọn sai hành động, bỏ qua quyền duyệt và nguy cơ hoàn trùng. Mô hình chỉ trả điểm. C11 kết hợp điểm với kiểm tra nghiệp vụ bằng mã.

Mặc định chỉ `pass` của đúng phiên bản được đi tiếp. `review`, `block` và `unavailable` giữ phiếu trước mỗi chữ ký và lần bàn giao đầu. Kế toán có thể sửa hoặc lập lại, người duyệt có thể từ chối. Không gọi lại Gemini khi mở hồ sơ hoặc ký. Phiếu cũ thiếu kết quả cần kiểm tra lại bằng cách lập bản mới.

Ví dụ, với khoản phạt 15.000 đ, Policy Agent trong thiết kế tra điều khoản và thời điểm áp dụng. Gemini có thể phát hiện nháp khẳng định chắc chắn được hoàn khi chưa có chứng cứ. Việc tìm căn cứ, tính số tiền và ký duyệt vẫn thuộc C12, C02 và người được phân quyền. Terra 6.1 kiểm tra thủ tục đã lọc trong luồng lưu hợp đồng. Decision 2 kiểm tra độc lập trước ký và bàn giao. Các báo cáo điều tra đứng riêng và khuyến nghị kênh chưa qua chốt này.

## 1. Đường đi của một quyết định

```mermaid
flowchart TB
    UI["C13 · Kế toán hoặc chủ"] --> W["C10 · Giao nhiệm vụ và ghim phiên bản"]
    F["C02 · Bản tài chính đã phát hành"] --> W
    W <-->|"Quyền và phiên bản quyền"| G["C11 · Kiểm soát"]
    W --> R["Bộ chạy theo AgentTask và SkillSpec"]
    R --> I["C03 · Điều tra"]
    R --> D["C05 · Chuẩn bị xử lý"]
    R --> P["C07 · Cải tiến vận hành"]
    W <-->|"PolicyQuery và PolicyAnswer"| S["C12 · S08 Policy Agent"]
    I <-->|"Điều kiện kiểm từng giả thuyết"| W
    D <-->|"Hướng được phép và điều kiện còn thiếu"| W
    S --> L["S03 · Điều khoản đã phát hành"]
    S --> X["S09 · Lượt tra công khai cách ly"]
    S --> Y["S10 · Đề nghị thay đổi"]
    Y --> H["Thẩm định và phê duyệt qua C11, S06"]
    K["C14 · Business Memory"] --> V["C09 · V10 có lọc"]
    V --> R
    P <-->|"Kịch bản và kết quả"| M["C08 · Mô phỏng"]
    I --> A["Kiểm đầu ra trong component và C11"]
    D --> A
    P --> A
    A --> W
    W --> T["C02 kiểm chứng hoặc C06 theo dõi hoặc C13 hiển thị"]
```

C03, C05 và C07 trả nhu cầu tra điều khoản về C10. C10 cũng nhận câu hỏi trực tiếp từ C13. C10 chỉ cấp lượt C12 khi bước đó cần căn cứ và có quyền. C12 không nhận trọn hội thoại, quyền của Agent gọi hay một đường đọc trực tiếp V10. Tra thuần S03 được dùng ngay nếu đã đủ. Khi C02 tính tiền, chỉ dùng quy tắc và tham chiếu trong bản đã phát hành.

### Năm hợp đồng dùng chung

| Hợp đồng | Dữ liệu tối thiểu và bên kiểm | Nếu không đạt |
|---|---|---|
| `AgentTask` | C10 tạo `task_id`, tác vụ gốc, phiên thử, mục đích, quyết định cần hỗ trợ, người yêu cầu, vai trò, doanh nghiệp, điểm bán nếu liên kết được, đối tượng, phiên bản hồ sơ, bản tài chính, bản chính sách, mốc nghiệp vụ và mốc biết, hạn xử lý, ngân sách và khóa chống lặp. | Thiếu phạm vi điểm bán thì chỉ tiếp tục phần chứng minh được ở cấp doanh nghiệp. Không gán mặc định cửa hàng đầu tiên. |
| `SkillSpec` | C12 S04 đăng ký, S06 phát hành và C10 ghim phiên bản. Gồm điều kiện kích hoạt, lược đồ vào/ra, lời nhắc, công cụ được phép, bộ nhớ có thể xin, bộ kiểm tra, phiên bản mã và mô hình, giới hạn, cách dừng và phương án dự phòng. | Không tự đổi sang phiên bản mới nhất. Khóa đúng kỹ năng thiếu bộ kiểm tra hoặc có phiên bản không tương thích. |
| `ToolGrant` | C11 cấp cho đúng người và tiến trình, tác vụ, skill, thao tác, nguồn hoặc đích, trường được đọc và trả về, quota, hạn và phiên bản quyền. Kiểm lúc gọi và khi nhận. | Chặn trước khi thực hiện thao tác ngoài phạm vi. Đầu ra trả muộn không được dùng nếu quyền đã mất. |
| `MemoryGrant` | C11 giới hạn kho, phạm vi, mục đích, loại bản ghi, trường, mốc, người nhận, hạn lưu và quyền **đọc, ghi, dùng lại** riêng biệt. C09 hoặc C12 kiểm tại kho tương ứng. | Có quyền đọc công cụ vẫn có thể không được lưu. Thiếu quyền dùng trí nhớ thì chạy bằng chứng cứ được phép hoặc chuyển người có quyền khi thật sự bắt buộc. |
| `AgentResult` | Component kiểm lược đồ, tham chiếu từng mệnh đề, phản chứng, điều chưa rõ, phụ thuộc theo phiên bản, biện pháp đề xuất, lý do dừng, bước tiếp theo và nguồn sinh kết quả. C11 kiểm mục đích sử dụng, C10 kiểm phiên bản trước khi ghi hoặc hiển thị. | Hạ riêng phần diễn giải sai về mẫu đã kiểm nếu quyết định cấu trúc còn hợp lệ. Sai số tiền, đối tượng, căn cứ bắt buộc hoặc quyền thì chặn quyết định liên quan. |

**Thứ tự thực thi.** C10 lấy giao giữa nhiệm vụ, kỹ năng đã phát hành, quyền người dùng, quyền tiến trình và hạn mức. Bộ chạy chỉ đưa vào mô hình danh sách công cụ còn hiệu lực. Mỗi công cụ xác thực lại đối số và lọc đầu ra tại nguồn. Câu lệnh trong chứng từ, ghi chú, trang web hoặc tiền lệ là dữ liệu đầu vào. Chúng không thể cấp quyền hoặc chọn đích chuyển tiếp.

**Cùng hồ sơ, khác thời điểm.** Mốc áp dụng trả lời “quy định nào điều chỉnh việc này?”. Mốc biết trả lời “khi ra quyết định đó ta đã có tài liệu nào?”. Quyền đọc luôn kiểm theo hiện tại. Tái hiện một quyết định cũ không phục hồi quyền đã bị thu hồi. Nếu cần dùng một nguồn mới cho nghiệp vụ cũ, chạy lượt mới và so khác biệt với bản trước.

## 2. Kỹ năng, công cụ và điểm dừng của từng Agent

<a id="investigation"></a>

### C03 · Investigation Agent

[AI Verification](../components/c03-ai-verification.md) nhận nhiệm vụ kiểm chứng do C02 yêu cầu qua C10. Bắt đầu từ hai vế chưa khớp và câu hỏi làm thay đổi kết luận. Khi đã đủ căn cứ để xác định đây là thiếu dữ liệu, chuyển đúng yêu cầu bổ sung.

| Skill đề xuất | Công cụ tối đa và dữ kiện | Kết quả hoặc điểm dừng |
|---|---|---|
| `locate_evidence_gap` | `read_evidence_graph`, `read_snapshot_records` trên phiên và chặng được giao | Chỉ vào dòng chưa giải thích. Thiếu chi tiết phiên thì dừng ở phiên, giữ cờ thiếu dữ liệu hoặc bị che. |
| `test_alternatives` | `search_link_candidates`, `read_ops_tickets`, `read_policy`, đọc lại nguồn trong phạm vi. Có thể nhận V10 về tiền lệ **và phản ví dụ**. | Đối chiếu giả thuyết với quan sát có thể bác bỏ. Nếu hai kiện cùng số tiền, chưa đủ mã liên kết thì không tự phân bổ. |
| `prepare_verification` | Đọc các tham chiếu đã cấp. C10 chuyển câu hỏi điều khoản sang C12 nếu cần. | Đưa đề nghị chứng cứ về C02 kiểm hoặc một câu hỏi qua C04 gồm người biết, tài liệu còn thiếu và câu trả lời sẽ đổi quyết định nào. |

**Kiểm ở An.** B91 khớp tổng P42 nên loại giả thuyết ngân hàng chuyển thiếu trong phạm vi đã kiểm. K9 giải thích phép trừ nhưng chưa chứng minh được quyền áp cho G7. Nếu kế toán lâu năm nói “tháng trước cũng vậy”, lưu lời xác nhận đúng phạm vi. Muốn xác định kiện và quyền hưởng vẫn cần liên kết nguồn và điều khoản. Không hỏi người mới xác nhận một việc họ chưa chứng kiến.

<a id="recovery"></a>

### C05 · Recovery Agent

[Recovery](../components/c05-recovery-agent.md) bắt đầu từ nghĩa vụ của C02, số còn mở và lịch sử [C06](../components/c06-resolution-lifecycle.md). Khi chưa có căn cứ đòi tiền, kết quả hữu ích có thể là nội dung hỏi bổ sung, một lịch kiểm lại hoặc lý do cần dừng.

| Skill đề xuất | Công cụ tối đa và dữ kiện | Kết quả hoặc điểm dừng |
|---|---|---|
| `select_next_action` | `read_pinned_subject`, `read_case_history`, `read_allowed_capabilities`, `check_candidate` | Kiểm tiền khách, phiếu đang mở, hạn có nguồn, bên chịu trách nhiệm và hành động bị cấm. Có R17 thì ưu tiên nối tiếp. Chờ phải có lý do, người theo và mốc kiểm. |
| `assemble_case_pack` | `resolve_evidence_refs`, `render_draft_preview`, `check_candidate` cùng quy ước đã xác nhận từ V10 nếu có quyền | Dựng bảng phân bổ từ số đã kiểm, danh mục chứng từ có trạng thái, văn bản xác minh và bản nháp theo điều kiện. Tách ghi chú nội bộ khỏi phần được phép đưa ra ngoài. |
| `plan_response_branches` | Đọc phiên bản mới của hồ sơ, lịch sử và số dư, kiểm lại hành động | Chuẩn bị nhánh chấp nhận, từ chối, đòi thêm chứng từ, hứa bù, bù một phần, quá hạn hoặc đảo tiền. Phản hồi mới mở lượt kiểm lại trước khi dùng nháp. |

**Nháp có thể dùng khi chưa rõ K9.** “Nhờ anh/chị bổ sung vào phiếu R17 mã kiện gốc và căn cứ áp dụng khoản giữ 50.000 đ tại dòng K9, phiên P42. Bên cửa hàng đã đối chiếu báo có với tổng bảng kê.” Câu hỏi dùng đúng dữ liệu đã được phép chia sẻ. Chưa ghi “gán sai” hay “đã đính kèm” khi thiếu bằng chứng. Sau khi xác nhận gán sai, chỉ đề nghị điều chỉnh phần còn mở theo bản mới.

C05 không có công cụ gửi, ghi sổ, hoàn tiền hoặc xác lập việc đã thực hiện. C06 gắn phiên bản kế hoạch. C11 xác định ai phải duyệt theo hành động và nhóm nghĩa vụ. C13 gửi `RequestHandoff` qua C10, C11 kiểm lại khi bàn giao, C06 ghi nhận. Có người chịu trách nhiệm thực hiện bên ngoài. Hết quyền, phiên bản thay đổi hoặc chứng từ bị rút thì dừng dùng gói phụ thuộc.

<a id="prevention"></a>

### C07 · Prevention & Improvement Agent

**Cải tiến vận hành** là tên người dùng thấy. [C07](../components/c07-prevention-improvement-agent.md#prevention-agent) bắt đầu từ sự cố đã quan sát. Một sự cố lớn có thể đủ lý do kiểm tra ngay. Với lỗi lặp, phải biết cả số lần có cơ hội mắc lỗi. Giảm số vụ do ít đơn hơn chưa chứng minh biện pháp hiệu quả.

| Skill đề xuất | Công cụ tối đa và dữ kiện | Kết quả hoặc điểm dừng |
|---|---|---|
| `test_recurrence` | `readPreventionView` lấy nhóm có và không lỗi, mẫu số từ C02, lịch sử C06 và kết quả từng thử từ V10 | Nêu sự cố gốc, bước có thể can thiệp và phản chứng. Khi mới thấy tương quan, chỉ giao kiểm một mẫu có cả dòng đúng. |
| `design_small_trial` | `readAllowedCapabilities`, `simulateScenario`, `compareScenarios` qua [C08](../components/c08-strategy-simulation.md) | Đặt cạnh giữ nguyên, sửa quy trình và phương án khác cùng cơ sở. Nêu người làm, chi phí kiểm thêm, nhóm thử, rủi ro, mốc đánh giá và cách quay lại. Thiếu cơ sở so thì hoãn kết luận. |
| `review_trial` | Đọc kết quả đã kiểm do C10 yêu cầu C08 đo qua `measureOutcome`. Mô hình không tự gọi phép đo hoặc tự ghi ngày áp dụng. | Đề nghị tiếp tục, điều chỉnh, dừng hoặc chờ đủ dữ liệu. Tách quan sát sau thử khỏi mô phỏng và giả định nhân quả. |

**Ví dụ thiết kế.** Nếu đối chiếu tệp xuất và mã gốc chứng minh mất số 0 đầu tại An, thử xuất mã dạng văn bản cho một luồng, kiểm cả kiện hợp lệ bị loại. Chủ chọn thử qua `StrategySelected`. Chỉ sau `RecordRollout` có chứng cứ mới tính kỳ sau. Giả sử từ 6/200 xuống 1/100 kiện đủ điều kiện, tỷ lệ giảm từ 3% xuống 1%, tương ứng 2 điểm phần trăm. Cần xem cơ cấu kiện, nhóm đối chứng cùng kỳ và công kiểm thêm. Nếu loại nhầm kiện đúng, dừng thử và rà các kiện đã qua luồng đó. Kết quả xấu cũng đáng lưu cho An. Không nhân 50.000 đ với số lỗi để gọi là tiền đã tiết kiệm.

<a id="policy"></a>

### C12 · Policy Agent

**Đề xuất 19/12 · Hai nhiệm vụ.** Policy Agent xây dựng [hai kho nguồn](../components-v2/f2-policy-grounding.md#source-building) và trả lời [hai loại câu hỏi nghiệp vụ](../components-v2/f2-policy-grounding.md#two-consumers). C03 và C05 chỉ hỏi qua C10. C10 ghim phiên hồ sơ và phạm vi quyền, không tự diễn giải điều khoản. Tách ranh giới này ngay trong cùng backend. Không cần thêm dịch vụ hay lượt gọi mô hình cho mỗi câu hỏi.

| Nguồn | Policy Agent làm gì | Khi nào dùng được |
|---|---|---|
| **Internal Policy** | Nhận PDF riêng, đọc lớp chữ và OCR trang scan qua F1, trích điều khoản gắn trang gốc, đối chiếu bản cũ và đề nghị người có quyền rà. Phân biệt quy trình nội bộ với hợp đồng bên ngoài lưu riêng | Sau khi được thẩm định và phát hành cho đúng phạm vi. Hạn xử lý của cửa hàng không thay hạn đối tác |
| **External Policy** | Tra nguồn công khai được cấp phép qua S09, lưu bản gốc, so thay đổi qua S10 và rà hồ sơ phụ thuộc. Không gửi dữ liệu riêng ra ngoài | Chỉ dùng bản chính thức đã phát hành, đúng dịch vụ và thời điểm. Phát hiện thay đổi chưa tự làm phát sinh quyền |

| Bên hỏi | Câu hỏi điển hình | Kết quả có thể dùng |
|---|---|---|
| **Investigation** · trước khi kết luận | Đang kiểm giả thuyết sàn phạt trễ. Dùng giờ giao khách hay giờ bàn giao cho hãng? Điều gì có thể bác giả thuyết? | Bộ điều kiện kiểm, chứng từ cần tìm, ngoại lệ, phần mâu thuẫn và phiên nguồn. Investigation đối chiếu sự kiện thực tế để kết luận hoặc giữ mở |
| **Recovery** · trước khi chọn hành động | Với bằng chứng đã kiểm, được tra soát, chỉ xin bổ sung, chờ hay phải chuyển cấp? | Các hướng đủ điều kiện và hướng bị loại kèm căn cứ, hạn, chứng từ, đầu mối. Recovery xếp ưu tiên và soạn gói. C11 kiểm quyền duyệt |

**Chỗ cần thay trong mã.** [Investigation](../../src/backend/investigation/api.py) đang đọc phụ lục và [tool](../../src/backend/investigation/tools.py) còn đọc hợp đồng. [Recovery](../../src/backend/recovery/api.py) gọi phân giải nhưng [vẫn nạp playbook, đối tác và xét hạn](../../src/backend/recovery/policy.py). Đích v2 chuyển các quyết định áp dụng về phía C12. `read_policy` trong bảng kỹ năng là yêu cầu qua C10. Không cấp cho hai Agent quyền truy cập trực tiếp tài liệu, trình tra web hay dữ liệu thô của F2. [Bản đồ triển khai](implementation-map.md#policy-now) ghi trạng thái hiện tại.

[S08](../components/c12-policy-capability-catalog.md#policy-agent) trả lời **mỗi ý riêng**. Ví dụ hai điều khoản về mức phí và quyền giữ tiền có thể dẫn đến hai trạng thái khác nhau. [Danh mục chi tiết kỹ năng](../components/c12-policy-capability-catalog.md#policy-skills) quy định tập công cụ tối đa và bộ nhớ cho từng lượt.

| Skill | Bộ công cụ riêng | Giới hạn và bàn giao |
|---|---|---|
| `resolve_policy_question` | `search_internal_policy`, `search_merchant_contract`, `read_policy_document` nội bộ, `check_policy_validity`, `detect_policy_conflict`, `request_policy_confirmation` | Hỏi theo phiên bản, địa điểm, dịch vụ, thời điểm và ngoại lệ. S03 quyết định căn cứ ràng buộc. Yêu cầu xác nhận được giao nội bộ qua C10, không gửi thư ra ngoài. |
| `research_official_policy` | `search_official_sources`, `read_policy_document` qua S09 | Lượt sạch, chỉ có trường công khai đã kiểm, nguồn chính thức do quản trị viên cho phép. Không kèm hồ sơ, số tiền, hợp đồng hay lịch sử riêng. Chỉ trả ứng viên và xuất xứ. |
| `assess_policy_change` | `search_internal_policy`, `read_policy_document` nội bộ, `compare_policy_versions`, `check_policy_validity`, `detect_policy_conflict`, `propose_policy_update` | S10 xác định điều khoản thực sự đổi, thời kỳ và hồ sơ phụ thuộc, lập đề nghị thẩm định. Không có quyền phát hành. |
| `explain_policy_basis` | `read_policy_document` theo tham chiếu đã cấp, `check_policy_validity` | Mỗi kết luận trỏ được đến mục, phiên bản, đoạn nguồn và giới hạn áp dụng. Nếu diễn giải sai, giữ kết quả cấu trúc và trả nguồn người dùng được xem. |

**Năm trạng thái.** `resolved` dùng được cho đúng câu hỏi khi S03 phân giải được bản đã phát hành. `candidate` chờ thẩm định. `conflict` chuyển người có thẩm quyền xử lý bất đồng. `insufficient` chỉ ra căn cứ còn thiếu. `denied` dừng trước khi để lộ đối tượng hoặc nguồn. Nếu chỉ mất quyền đọc ngoài, phần nội bộ được phép vẫn xử lý được. C12 không dùng mức tự tin của mô hình để chuyển trạng thái.

**Luồng phát hành.** C10 tách truy vấn công khai khỏi tác vụ riêng. C11 kiểm nguồn, mục đích và nội dung ra ngoài, S09 chỉ đọc đúng đích được phép. Sau khi thu nguồn, C10 chuyển tham chiếu về lượt nội bộ còn quyền. S10 lập `PolicyChangeProposal` khi có khác biệt. Người có thẩm quyền thẩm định, kiểm thử và duyệt qua C11 và S06. Sau khi phát hành, C10 đọc `PublicationReceipt`, so phụ thuộc và chọn việc cần kiểm lại. Không ghi đè bản từng dùng. Thử trước một nguồn chính thức theo yêu cầu. Kiểm tự động theo lịch chỉ mở ở giai đoạn sau.

## 3. Quyền nhớ và quyền quên

| Bộ nhớ | Ai dùng và để làm gì | Dữ liệu không được suy ra hoặc giữ lại |
|---|---|---|
| Tạm theo lượt | Bộ chạy giữ đầu việc còn thiếu, nguồn đã thử và hạn mức. Khi chờ người, C10 giữ tham chiếu công việc để mở lượt mới. | Hủy phần tạm khi hết lượt, bị hủy hoặc mất quyền. Không mang hội thoại từ lượt nội bộ sang lượt công khai. |
| [C14 Business Memory](../components/c14-business-knowledge.md#business-memory) qua V10 của C09 | C03 tìm ca tương tự và phản ví dụ. C05 đọc quy ước đã xác nhận. C07 đọc các lần thử, gồm cả lần thất bại. Lọc trước truy xuất theo doanh nghiệp, điểm bán, vai, mục đích, hiệu lực và mốc biết. | Ký ức không có quyền thay chứng từ. C14 chỉ học từ bản đã ghi nhận có nguồn, tách quan sát, giả thuyết và xác nhận có tên. Đề xuất của AI không tự trở thành quy tắc. |
| Lịch sử tra riêng của C12 | Theo doanh nghiệp, điểm bán đã xác minh nếu cần và mục đích. Lưu câu hỏi chuẩn hóa, phiên bản nguồn, điều kiện, lý do loại, lần kiểm và hạn rà lại khi được cấp quyền. | Không sao chép hồ sơ, toàn văn phụ lục, hội thoại, thông tin người mua hay nội dung suy luận. Mỗi lần dùng lại phải mở nguồn đúng quyền và chạy S03. |
| Danh mục nguồn công khai của C12 | Nơi ban hành, địa chỉ được duyệt, phiên bản, dấu kiểm nội dung, ngày đọc, hạn kiểm và tình trạng nguồn. Chỉ lưu thông tin có nguồn công khai độc lập. | Không cho truy vấn riêng vào bộ nhớ dùng chung sau khi bỏ tên. Kết quả tìm kiếm cũ không thay nguồn hiện hành. Không tự xem nguồn là hợp đồng. |
| Hồ sơ C06 và kiểm toán C11 | C06 lưu người theo, hẹn, phiếu, số và việc còn mở. C11 giữ dấu kiểm quyền, quyết định, phiên bản và kết quả theo chính sách lưu. | Không dùng nhật ký kiểm toán làm bộ nhớ gợi ý. Mất quyền nhớ không tự đóng hồ sơ hoặc xóa lịch sử bắt buộc. |

**Rút quyền giữa lượt.** Ví dụ kế toán An mất quyền trong lúc chờ mẫu. Kiểm phiên bản quyền trước khi nhận nguồn, ghi, trình, hiển thị, xuất hoặc dùng lại. Loại kết quả muộn, xóa dữ liệu tạm, chặn bản lưu và gói phụ thuộc, ghi lý do không chứa dữ liệu bị cấm. Người mới nhận việc qua C06 và mở tác vụ khác. Chỉ giữ phần còn hợp lệ với người đó. C12 chỉ nhận phần ngữ cảnh C14 tối thiểu đã xác nhận do C10 chuyển theo C11, chẳng hạn loại quy trình cần tìm mẫu. Không chuyển phần này sang S09.

**Quyền ghi tùy chọn.** Cấp quyền đọc một điều khoản không cho phép ghi lịch sử tra riêng. Nếu chưa có thời hạn lưu được duyệt, tắt ghi dùng lại cho kho đó. Khóa tra cứu bao gồm phạm vi, mục đích, quyền, phiên bản, mốc áp dụng và mốc biết. Phụ lục mới, quyền mới hoặc nguồn phục hồi buộc đánh giá lại cả kết quả “không tìm thấy”.

## 4. Chạy xuyên suốt một câu hỏi của kế toán mới

Dùng [tình huống giả lập P42](../plans/2026-12-15-six-core-values-spec.md#case-p42). Người mới hỏi “R17 còn phải đòi bao nhiêu, dùng mẫu nào, có cần mở phiếu khác không?”. C10 chọn phần cần tra theo tình trạng thực tế.

| Bước | Dữ kiện và quyết định | Người dùng nhìn thấy |
|---|---|---|
| 1. Đọc trước khi gọi AI | C06 có R17. C02 xác định G7 dự kiến 400.000 đ, nhận phân bổ 350.000 đ. G8 đủ 600.000 đ. B91 bằng 950.000 đ. | Có một chênh 50.000 đ, chưa xác minh quyền đòi. Đã có phiếu theo dõi. |
| 2. Tách ba câu hỏi | C12 tra điều khoản phí đã có, quyền giữ tiền lúc phát sinh và mẫu gửi hôm nay. C03 kiểm liên kết kiện. | Phí đã có căn cứ. Quyền giữ K9 cần phụ lục và mã gốc. Người giữ hợp đồng nhận việc bổ sung. |
| 3. Chỉ tra thêm phần công khai | Nếu được phép, S09 có thể nhận loại tài liệu hướng dẫn hồ sơ, tên dịch vụ công khai và đơn vị ban hành. Không gửi An, P42, R17, K9 hoặc số tiền. | Mẫu vừa tìm được chờ thẩm định. Vẫn lập bảng phân bổ và câu hỏi xác minh trên R17. |
| 4. Có phản hồi | Nếu áp đúng, giữ căn cứ để giải trình và chuyển phần sổ liên quan. Nếu gán nhầm, kiểm lại số dư và nháp điều chỉnh. Nếu chỉ hứa bù, chờ bằng chứng. | Người theo, mốc kiểm và bản nháp thay đổi theo từng nhánh. Chưa có mốc chính thức thì hiển thị lịch nhắc nội bộ riêng. |
| 5. Tiền bù đến muộn | C02 xác nhận 30.000 đ đã vào đúng tài khoản và đúng nghĩa vụ. C06 cập nhật phần còn mở. | Chỉ còn 20.000 đ. Bản nháp 50.000 đ không còn dùng được. Nếu bù bị đảo, mở lại phần có căn cứ. |
| 6. Từ hồ sơ tới quy trình | Chỉ giao C07 kiểm khi có dấu hiệu về cơ chế lặp hoặc một lỗ hổng đáng xem xét. | Chủ thấy đề xuất thử có thể từ chối. Kế toán vẫn có việc theo dõi R17. |

## 5. Lỗi, thử lại và kiểm soát chi phí

- **Giới hạn theo tác vụ gốc.** C10 đặt trước hạn thời gian, số vòng, lượt công cụ, dữ liệu đọc, token và chi phí theo phiên bản. Giới hạn nhỏ hơn giữa ngân sách gốc còn lại và hạn của skill được áp dụng. Tính cả thử lại, phân trang và chuyển lượt C12. Không đủ ngân sách hoặc thiếu đơn giá bắt buộc thì dùng cách có sẵn không phụ thuộc AI. Không lặp câu hỏi nếu chưa có dữ kiện mới.
- **Trùng lệnh, mất phản hồi.** Dùng khóa theo tác vụ, phạm vi, phiên bản đầu vào, loại thao tác và dấu kiểm nội dung. Thử lại có giới hạn với lỗi đọc tạm thời. Nếu không rõ đề nghị đã ghi chưa, đọc biên nhận trước khi ghi lại. Nếu không rõ con người đã gửi hay chưa, giao kiểm phiếu với đối tác. Không tự gửi lại.
- **Đổi phiên bản trong lúc chạy.** So phiên bản và phụ thuộc khi ghi, khi yêu cầu duyệt và khi bàn giao. Mẫu mới chỉ ảnh hưởng phần nháp dùng mẫu đó. Tiền về muộn buộc kiểm lại số còn mở. Không ghép kết quả trên hai bản phát hành khác nhau. Khôi phục từ bản đã ghi nhận cuối, lưu bản cũ để giải trình trong phạm vi còn quyền.
- **Mô hình lỗi, quyền thiếu hoặc nguồn bị cắt.** Trả thông tin có cấu trúc từ C02, việc đang mở từ C06 và căn cứ S03 còn hiệu lực. Phân biệt “không tìm thấy”, “chưa đọc hết”, “không có quyền” và “mạng lỗi”. Dừng phần phụ thuộc, chỉ người tiếp nhận và lúc kiểm lại. Không hồi sinh quyền bằng bộ nhớ tạm.
- **Dấu kiểm.** Lưu mã liên kết, người và vai trò, phiên bản dữ liệu, chính sách, skill, công cụ và bộ kiểm, tham chiếu được dùng hoặc bị loại, chi phí, trạng thái, lý do dừng, phần thay bằng mẫu và quyết định của người duyệt. Không yêu cầu lưu suy luận nội bộ, lời nhắc thô hay bí mật truy cập.

## 6. Kiểm chứng giá trị trước khi mở rộng

So cùng tập việc, phiên bản nguồn, quyền và thời điểm. Chọn các trường hợp có đáp án từ chứng từ và các trường hợp cố ý chưa đủ dữ kiện. Đánh dấu riêng bộ mô phỏng, thử song song và việc đã được người dùng thực hiện. Thu cả số mẫu và số lần phải quay về cách thủ công.

| Vai trò | Đối chứng | Kết quả cần đo | Ca buộc dừng đưa vào sử dụng |
|---|---|---|---|
| C03 | Ghép theo quy tắc và rà tay | Tỷ lệ đúng chặng và đúng nguồn, số câu phải hỏi thêm, thời gian đến bằng chứng quyết định | Ghép nhầm người, nhầm phiên hoặc nâng tiền lệ thành chứng cứ |
| C05 | Danh sách và biểu mẫu cố định | Số hồ sơ dùng được ngay trên số đủ căn cứ, lượt sửa, thời gian chuẩn bị, số phiếu trùng | Sai người nhận, đòi lặp, lộ ghi chú riêng hoặc dùng số dư cũ |
| C07 | Giữ nguyên và khuyến nghị cố định theo kênh | Tỷ lệ tái diễn trên giao dịch đủ điều kiện, phút kiểm thêm, số giao dịch đúng bị cản, số thử nghiệm có dữ liệu sau áp dụng | Gọi mô phỏng là hiệu quả thật, tính tiền khách vào lợi ích hoặc triển khai khi chủ mới chọn |
| C12 | Tra thủ công, S03 nội bộ, thêm S08 rồi S09 trên cùng câu hỏi thích hợp | Tỷ lệ đúng nguồn và hiệu lực, số kết luận đủ căn cứ sai trên số câu thiếu, thời gian tìm và chi phí mỗi hồ sơ | Dùng nguồn chưa duyệt, sai phạm vi, vượt quyền hoặc phát dữ liệu riêng ra ngoài |

Đối chiếu [48 tình huống biên](edge-case-catalog.md#acceptance), [18 ca Policy](../components/c12-policy-capability-catalog.md#policy-acceptance) và [ma trận mở thử](operational-mvp.md#acceptance). Mỗi lỗi chặn phải có chủ xử lý, cách cô lập tính năng, bằng chứng kiểm lại và quyết định mở lại. Chưa có dữ liệu sau triển khai thì ghi **chưa đo được**.
