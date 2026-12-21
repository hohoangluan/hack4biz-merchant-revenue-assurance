# Improve and Prevent

## Quyết định của chủ cửa hàng

Một bảng giải thích một vấn đề lặp lại, tác động hiện tại và thay đổi sẽ áp dụng cho nhóm giao dịch tiếp theo. Nếu việc duy nhất sau khi áp dụng là có người theo dõi các đơn cũ kỹ hơn, giải pháp thuộc Recovery. Khi bằng chứng chưa đủ để chọn đối tác lâu dài, agent có thể đề xuất thử có giới hạn, so với nhóm đối chứng và đưa ra điều kiện dừng.

1. Financial Intelligence đối chiếu các giao dịch cùng kênh, phương thức, đối tác và nguyên nhân. Một sự cố liên quan nhiều đơn vẫn chỉ được tính một lần. Doanh thu, khoản chưa nhận, sai lệch sổ sách và tiền chưa phân bổ được tách riêng.
2. [Orchestrator](../../src/backend/orchestrator/prevention_evidence.py) tổng hợp các kết luận Investigation đã qua kiểm tra, bằng chứng ngược và phạm vi điều khoản Policy. Số hồ sơ có thể khác số đơn. Không chuyển mã đơn, mã lô hoặc văn bản hợp đồng vào đề xuất.
3. [Agent v14](../../src/backend/agents/prompts/prevention.v14.md) dùng `submit_improvement` để viết quyết định vận hành cho chủ và bước kiểm soát cho kế toán. Mục tiêu xuất phát từ tác hại mà chủ cửa hàng muốn khắc phục. Agent chỉ chọn mã so sánh đã có khi giá liên quan đến quyết định. Backend tính phí cho chính các đơn đó theo hợp đồng có hiệu lực tại ngày giao dịch. Chênh lệch phí xử lý chưa trừ chi phí chuyển đổi.
4. **Improve and Prevent Quality Gate** kiểm tra bằng chứng và toàn bộ bản nháp. Chỉ hiện nội dung đã duyệt đúng phiên bản dữ liệu, đối tác, phương thức, nguyên nhân và quyết định. Mỗi bảng được duyệt riêng. Bản bị bác không được dùng làm nội dung thay thế.
5. Hai vai dùng [cùng bằng chứng đã kiểm tra](../../src/frontend/public/js/components/verified-plan.js). Chủ xem tác động kinh doanh, quyết định cần cân nhắc, rủi ro và cách đo. Kế toán xem chi tiết nghiệp vụ và có thể mở đơn gốc. Hệ thống không thực hiện thay đổi đối tác, ký hợp đồng hoặc chuyển tiền.

## Kế toán gửi chủ xem xét

Các nhu cầu dưới đây được rút ra từ bài tập nhập vai với dữ liệu mẫu. Chưa phỏng vấn người dùng thực tế.

| Vai | Câu hỏi trong ca phí MoMo của MCH-011 | Giao diện đáp ứng |
| --- | --- | --- |
| Chủ trực tiếp vận hành | Tôi có thể dùng số lãi này để đánh giá kênh Website chưa? | Cho thấy mức lệch trên báo cáo, tách khỏi số tiền thực thiếu. Chủ có thể mở căn cứ và xem lợi ích dự kiến. |
| Chủ có đội kế toán | Ai muốn đổi quy trình, vì sao và sau kỳ tới tôi xem gì? | Đề xuất có tên người gửi, lời nhắn, quy tắc cho nhóm, rủi ro và cách đo. |
| Kế toán chính | Phí nào cần kiểm trước khi chốt lô, việc nào cần xin ý kiến chủ? | Xem các đơn và lô liên quan, xem trước nội dung gửi chủ, theo dõi trạng thái đã xem. |
| Kế toán mới | Ghép chứng từ theo mã nào và tách dòng chưa rõ thế nào? | Xem bước kiểm tra cụ thể ở kỳ tới và mở từng đơn để đọc chứng từ. |

Ca MoMo có hai đơn lệch phí trong bảy đơn qua hai lô. Tổng sai lệch sổ là 4.264 ₫. Kế toán mở ORD-01255 và ORD-01666, đối chiếu phí theo hợp đồng có hiệu lực tại ngày giao dịch. Chủ cân nhắc yêu cầu báo cáo lãi tách phần phí chưa xác nhận. Kỳ sau so tỷ lệ đơn lệch phí hoặc tổng chênh lệch trên nhóm tương tự. Khoản lệch này chưa chứng minh cửa hàng mất tiền.

Từ **Cải tiến vận hành**, kế toán chọn **Gửi chủ cửa hàng xem**, thêm lời nhắn nếu cần rồi bấm **Gửi đề xuất**. Cùng thẻ đó xuất hiện trong **Kế toán gửi bạn xem** khi chủ mở lại trang của cửa hàng. **Đánh dấu đã xem** cập nhật trạng thái phía kế toán. Không có thao tác ký hoặc chọn chiến lược. Khi dữ liệu, nội dung đã duyệt hoặc quyền áp dụng thay đổi, thẻ cũ không tự chuyển sang đề xuất mới.

[Kiểm thử API](../../tests/backend/api/test_improvement_suggestions.py) bao gồm gửi đồng thời, sai vai, giả tên, đổi kỳ và hai nguyên nhân cùng đối tác. [Kiểm thử trình duyệt](../../tests/frontend/improvement-suggestions-browser.py) dùng phiên đăng nhập riêng cho từng vai. [Kiểm thử AI thật](../../tests/frontend/prevention-live-browser.py) với MCH-011 kiểm tra nội dung Terra, kết quả Gemini và luồng gửi, xem, tải lại trên kho thử riêng.

## Hỏi Policy Agent

Trước khi viết phương án, C07 [lập kế hoạch hỏi](../../src/backend/agents/prompts/prevention_policy.v2.md) theo vấn đề thực tế. Công cụ `ask_policy` nhận danh sách câu hỏi chính và các câu hỏi dự phòng kèm điều kiện kích hoạt. C10 chuyển truy vấn có cấu trúc sang [Policy Agent](../../src/backend/policy_agent/improvement.py) trong đúng kỳ và đúng cửa hàng. C12 tra điều khoản và tính trên các giao dịch gốc. Không để mô hình tự tính phí hoặc tự điền điều khoản còn thiếu.

- Hỏi cùng lúc về phí xử lý, lịch chuyển tiền, phạm vi dịch vụ, chi phí chuyển đổi, điều kiện hợp đồng và năng lực VPBank khi phù hợp.
- Nếu kế hoạch thiếu cặp chủ đề và đối tác bắt buộc, agent có một lần sửa trước khi gửi. Trường `plan_attempts` đếm lượt lập kế hoạch. Trường `rounds` chỉ đếm số lô đã gửi tới Policy Agent. Lỗi lập kế hoạch và lỗi tra cứu được ghi riêng.
- Mỗi cặp chủ đề và đối tác chỉ được tra một lần. Nếu kết quả chưa đủ và có câu hỏi dự phòng phù hợp, C07 gửi thêm tối đa một lô. Bản sửa dùng lại cùng bằng chứng.
- Mỗi kết quả kèm trạng thái `verified`, `partial` hoặc `unknown`. Khi chưa biết cước giao hàng hoặc chi phí chuyển đổi, không được gán bằng không. `policy_fit` kiểm tra phát biểu trong bản nháp theo đúng nguồn và đối tác.

## Đọc hai cột

Tiêu đề hiện trạng giải thích điều đang sai. Số tiền và tỷ lệ đơn nằm ngay bên dưới. Tiêu đề đề xuất nêu hành động cụ thể và vấn đề có thể ngăn được. Cả hai đều được kiểm tra riêng. Agent có thể chọn tối đa bốn đoạn ngắn để nhấn mạnh. Trình duyệt chỉ định dạng chuỗi đã khớp và được duyệt.

- **Vận hành** · Giải pháp thay đổi bước gây lỗi. Lợi ích cho biết công việc nào sẽ khác đi và tác hại nào sẽ giảm. Cách đo theo dõi chính tác hại đó trên hai nhóm tương đương.
- **Sổ sách** · Nếu các hồ sơ đã được xác minh đủ và khớp phạm vi, có thể dùng số tiền trên nhóm đơn cũ để diễn tả sai lệch tránh được nếu áp dụng đúng. Ghi đúng doanh thu hay chi phí không tạo thêm tiền mặt.
- **Doanh thu hoặc chi phí** · Dùng số tiền có căn cứ. Khi chủ cửa hàng đã xác nhận đầy đủ điều kiện kinh tế, lợi ích dùng số ròng dự kiến sau chi phí. Không lấy doanh thu nhóm hoặc số tiền chờ về làm số tiền sẽ tiết kiệm.
- **Rủi ro** · Điều gì có thể xảy ra do chính cách làm mới và cửa hàng có thể chịu thiệt gì.

## Chấm điểm và sửa

Mỗi câu hỏi gửi đến Gemini Decision 2 mang hướng dẫn riêng của gate. Mô hình trả xác suất câu trả lời là có. Câu hỏi chính mô tả một lỗi. Từ 0,35 cần xem lại, từ 0,80 bị chặn. Chỉ cần một tiêu chí chưa đạt là bảng chưa được đăng. Không lấy trung bình các tiêu chí để quyết định duyệt.

Khi một tiêu chí chưa đạt, một lượt chẩn đoán dùng lại đúng bản nháp và bằng chứng để kiểm tra ba mốc tích lũy của riêng tiêu chí đó. Ví dụ với cách đo, lần lượt kiểm tra chỉ số có liên quan, nhóm và nguồn dữ liệu có rõ ràng, phép so trước và sau có tương đương hay không. [Bảng tiêu chí](../../src/backend/governance/quality_scale.py) cũng tạo hướng dẫn cải thiện cho agent.

| Mức | Phản hồi cho agent |
|---|---|
| 0 | Xem lại vấn đề và viết lại phần sai trọng tâm. |
| 0,25 | Đã liên quan, cần làm rõ cơ chế giải quyết. |
| 0,5 | Đúng hướng, cần hoàn thiện căn cứ hoặc cách triển khai. |
| 0,75 | Kiểm tra điểm giới hạn còn lại của tiêu chí. |
| 1 | Đạt kiểm tra chính của tiêu chí này. |

Với tiêu chí chưa đạt, cộng ba xác suất vượt mốc, nhân 0,25 rồi làm tròn về mức gần nhất. Nếu cách đều, chọn mức thấp hơn. Mốc sau không thể có xác suất cao hơn mốc trước. Nếu một mốc sau đạt trong khi điều kiện trước chưa đạt hoặc dịch vụ chẩn đoán không trả lời, chỉ dùng hướng dẫn của tiêu chí, bỏ điểm chẩn đoán. Mức chẩn đoán không có quyền thay đổi quyết định chính.

Agent nhận lại bản nháp, trường cần sửa, lý do và hướng dẫn. Có tối đa ba lần sửa trong ngân sách thời gian. Nếu lặp lại nguyên văn, chỉ sửa dấu câu hoặc không động tới trường bị bác, hệ thống dừng. Lỗi kết nối khi duyệt chính không tạo đề xuất. Lần thử lại cần được yêu cầu riêng.

## Vai trò kiểm tra

| Quality Gate | Đối tượng kiểm tra |
|---|---|
| Source Mapping | Ý nghĩa cột khi nhập dữ liệu |
| Investigation | Quan hệ giữa chứng từ, tình trạng tiền và độ chắc chắn của nguyên nhân |
| Policy | Phạm vi điều khoản, căn cứ quyền lợi và hạn áp dụng |
| Contract Procedure | Độ trung thực của thủ tục trích từ hợp đồng |
| Recovery | Việc xử lý hồ sơ cụ thể, số tiền, quyền hạn và điều kiện trước khi ký |
| Knowledge | Phạm vi ghi chú và kinh nghiệm đã xác nhận |
| Owner Advice | Tư vấn cho chủ cửa hàng dựa trên số liệu và ràng buộc |
| Improve and Prevent | Cơ chế thay đổi đối với các giao dịch tương lai và khả năng đo kết quả |

## Kiểm chứng

[Kiểm thử trình duyệt](../../tests/frontend/prevention-live-browser.py) dùng dịch vụ và cơ sở dữ liệu tạm, kiểm tra đầu vào, kết quả agent, dữ liệu chuyển tới gate, API của hai vai và nội dung sau khi tải lại. Đặt `PYTHONPATH=src`, `FINORA_LIVE_AI=1`, `FINORA_LIVE_DECISION2=1` khi chạy. Hai biến `FINORA_TEST_RECOVERY_ONLY=1` và `FINORA_TEST_BAD_MEASURE=1` chỉ thay bản nháp đầu tiên bên trong bài kiểm thử. Lượt duyệt, sửa và duyệt lại dùng dịch vụ thật.


### Trường hợp GHTK ở phiên bản trước

Trong thử nghiệm có chủ đích trên dữ liệu giả lập, hai hồ sơ điều tra đều có kết quả kiểm tra. C07 hỏi 12 câu trong một lô. Bản thử chỉ đề xuất theo dõi vận đơn bị chặn ở `structural_fit` và `cause_fit`. Mức chẩn đoán thay đổi cơ chế là 0. Bản sửa đầu tiên được duyệt và nội dung khớp từ công cụ tới API, hai giao diện và sau khi tải lại.

GHTK có 2/3 đơn COD chưa ghi nhận tiền về, tổng 1.259.485 đ. GHN có hai đơn quan sát nhận đúng hạn. Mẫu nhỏ chỉ hỗ trợ thử phân bổ đơn mới, chưa đủ để kết luận GHN tốt hơn. Áp phí thu hộ theo hợp đồng cho cùng ba đơn cho kết quả GHTK và GHN đều 63.210 đ. Chưa biết cước giao hàng và chi phí đổi hãng.

Xem [kết quả sau lần sửa](screens/improve-cod-desktop.png). Trong lần chạy độc lập cho bản xem thử, agent cũng đề xuất chia một phần đơn cho GHN. Xem [bản máy tính](screens/improve-cod-preview.png) và [bản điện thoại](screens/improve-cod-preview-mobile.png).

### Trường hợp OnePay ở phiên bản trước

Khi thử thay cách đo bằng số lượt thích quảng cáo, tiêu chí `measure_fit` bị chặn và nhận mức chẩn đoán 0. Agent sửa một lần, dùng lại 5 câu trả lời Policy từ hai lô. Hai giao diện hiển thị đúng bản đã duyệt. [Ảnh OnePay](screens/improve-onepay-desktop.png) ghi lại lần chạy độc lập trên dữ liệu mẫu, trong đó 2/8 đơn có tổng chênh lệch 70.000 đ.

### Hai vấn đề ở cùng quầy trong bản v13

[Ảnh máy tính](screens/improve-multiple-issues.png) · [Ảnh điện thoại](screens/improve-multiple-issues-mobile.png)

Đã đối chiếu bốn bảng trên ba cửa hàng mẫu MCH-037, MCH-018 và MCH-033. Hai giao diện đều khớp nội dung đã duyệt ở chiều rộng 1.366, 390 và 320 px. Hai bảng dưới đây thuộc MCH-037.

| Nguyên nhân | Ảnh hưởng | Thay đổi trong bản được duyệt | Rủi ro cần theo dõi |
|---|---|---|---|
| Tiền hoàn VietQR chưa trừ vào doanh thu | Doanh thu trên sổ cao hơn thực tế 278.000 đ ở 2/9 đơn | Khi có xác nhận hoàn tiền, ghi giảm theo đúng đơn trước khi chốt lô. Kế toán đỡ phải tìm lại chứng từ sau khi chốt. | Gắn nhầm khoản hoàn sẽ tốn công sửa các đơn liên quan. |
| Phí ZaloPay đã bị trừ nhưng chưa vào sổ | Báo lãi cao hơn thực tế 3.684 đ ở 2/5 đơn | Ghi phí theo dòng đối soát trước khi chốt. Chỉ để riêng lô còn thiếu dữ liệu. | Dòng phí về muộn có thể làm chậm việc chốt lô. |

Ở phiên bản trước, bảng giá so sánh hai ví trên cùng năm đơn đã khiến agent đề xuất thử MoMo. Không có căn cứ cho thấy đổi ví giúp ghi đủ phí. C07 đã tách so sánh giá khỏi quyết định sửa lỗi sổ sách. C12 kiểm lại nguyên nhân và phạm vi trước khi cung cấp [thông tin MerchantQR của VPBank](https://www.vpbank.com.vn/uu-dai/sme/mot-ma-qr-quan-ly-da-phuong-thuc-thanh-toan). Chỉ xem xét phương án này cho đơn mới nếu khách muốn dùng QR. Cần xem bảng kê mẫu và xác nhận khả năng tách mã đơn, phí và nối với sổ trước khi thử.

Để thử lại lỗi cũ, đặt `FINORA_TEST_UNRELATED_SWITCH=1` cùng hai cờ chạy thật ở trên rồi chạy `python -B tests/frontend/prevention-live-browser.py MCH-037`. Bài thử giữ nguyên số tiền hợp lệ và thay riêng lập luận bằng phương án chuyển sang MoMo. Improve and Prevent Quality Gate đã đánh dấu cả `title_fit` và `cause_fit`. Sau một lần sửa, nội dung qua kiểm duyệt khớp từ công cụ đến hai API và hai giao diện sau khi tải lại. Các ảnh trên là lần chạy tự nhiên, không chèn lỗi.

### Giới hạn khi chạy đồng thời

Trong lượt đánh giá ngày 20/12/2026 trên hai cửa hàng mẫu, 4/4 hồ sơ Investigation và 4/4 hồ sơ Recovery giữ đúng các giá trị do hệ thống đối soát xác định. Một hồ sơ Investigation chưa đủ căn cứ để AI kết luận. Hai trong năm kênh C07 ghi nhận `decision_review_unavailable` và không công bố đề xuất. Lần chạy này chưa tách mã lỗi chi tiết. Các lượt sau có thêm `gate_errors` và `policy_stops` trong kết quả đánh giá.

Khi chạy riêng MCH-011, agent hỏi Policy 4 câu trong một lô. Bản đầu gọi sai tình trạng tiền đang về, bị bộ kiểm tra cục bộ chặn. Bản sửa qua Quality Gate và khớp với cả hai giao diện sau khi tải lại. Các lần chạy riêng xác nhận luồng xử lý, chưa chứng minh dịch vụ luôn sẵn sàng khi chạy đồng thời.
