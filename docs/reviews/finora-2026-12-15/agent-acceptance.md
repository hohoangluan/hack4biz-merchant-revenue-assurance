# Đề xuất AI nào đủ giá trị để thử trong công việc thật?

[Đánh giá sản phẩm](decision-review.md) · [Tình huống xử lý](resolution-playbooks.md) · [Tình huống kinh doanh](owner-decisions.md) · [Bài thử và cách tái lập](agent-tests.md)

**Quyết định của người đánh giá** là cho thử nội bộ phần chuẩn bị hồ sơ có bằng chứng sau khi chặn mâu thuẫn và kiểm tra lại quyền. Chưa nên để đề xuất cải tiến theo kênh điều hướng xử lý tiền khách, đổi dịch vụ hoặc huy động vốn. Mức phù hợp vận hành phải được đo qua người dùng thật.

## 1. Ba việc đáng giao AI trước

| Việc hiện tốn công | Phần giao AI | Kết quả có thể dùng ngay | Cách nhận ra AI chỉ tạo thêm việc |
|---|---|---|---|
| Lần theo hồ sơ qua nhiều ca | Đọc thông báo và ghi chú được cấp quyền, chỉ ra chứng cứ mới, sự kiện mâu thuẫn, câu hỏi nào đã được trả lời | Dòng thời gian có trích đoạn gốc, lời hẹn còn hiệu lực, người giữ việc, thông tin chưa kiểm được | Người sau phải gọi lại người cũ hoặc tìm lại từ đầu mới dám làm |
| Làm phiếu đối tác bị trả nhiều lần | Đọc yêu cầu của nơi nhận và so với hồ sơ, điền bản nháp theo đúng trường, nêu trường thiếu và nguồn xin | Một phiếu có thể kiểm tra, đúng mã ngoài, không lộ dữ liệu thừa, kèm bản trả lời khách tách biệt | Thư dài nhưng vẫn thiếu mã phiên, sai nơi nhận, hỏi lại chứng từ đã có |
| Phát hiện quy trình nào đáng sửa | Tìm cặp đúng và sai do hệ thống đã lọc, nêu hai cách giải thích cạnh tranh, soạn thử nghiệm hẹp | Danh sách dòng ảnh hưởng, dòng cần giữ nguyên, một phép kiểm để phân biệt nguyên nhân, điều kiện dừng | Yêu cầu đối soát lại cả kênh, kết luận từ tương quan hoặc không có ai làm được việc đề xuất |

**Ở quyết định tiền và lợi nhuận**, ưu tiên AI đọc điều kiện báo giá, nhận ra khoản phí nằm trong phụ lục, nêu thiếu dữ liệu hoặc dịch kết quả tính thành phương án thương lượng. Số khả dụng, hòa vốn, thời hạn được dùng để chặn, quyền, số tiền xử lý và trạng thái hoàn tất do chương trình và người chịu trách nhiệm xác lập. Tự theo dõi ngày hẹn, ghép mã chính xác và cộng số là chức năng sản phẩm kể cả khi tắt mô hình.

## 2. Tôi kiểm tra những đầu ra nào?

Đọc bản ghi hiện hành của kho mô phỏng cục bộ theo đúng bản phát hành của từng shop, ngày đánh giá 15/12/2026. Mốc dữ liệu đối soát của thử nghiệm là 02/12/2026. Cửa sổ quan sát trên báo cáo của từng shop có thể kết thúc sớm hơn. Bản ghi C03 có ngày tạo 13 và 15/12. Các bản ghi C05 và C07 đang xét tạo ngày 15/12. Không gọi lại dịch vụ mô hình, không suy từ một bản lưu rằng mọi lần chạy sẽ giống nhau.

| Lớp | Phát hiện trong bản lưu | Điều có thể kết luận |
|---|---|---|
| C03 điều tra v3 | 8 báo cáo, 7 có nguồn AI đều đồng ý với nhận định nền, 1 dự phòng. Cả 8 không có mục trong trường tri thức đã dùng | Giải thích cho chủ ở ORD-00816, ORD-00655 và ORD-02186 giữ được khác biệt giữa đơn hủy, bị khấu trừ và đang đúng hạn. Chưa thấy bằng chứng mô hình tự tìm ra nguyên nhân vận hành mới trong mẫu này |
| C05 phương án xử lý v5 | 6 bản nguồn AI. Cả 6 mỗi bản lưu một hành động hợp lệ và một lựa chọn theo phạm vi | Giá trị quan sát rõ nhất là chuẩn bị chứng từ và làm rõ điều kiện dừng. Mẫu này không đo được năng lực chọn giữa hai phương án hợp lệ gần nhau |
| C07 Cải tiến vận hành theo kênh v6 | 13 bản nguồn AI trên 5 shop. Mỗi bản có hai lựa chọn giữ nguyên hoặc đổi quy trình. 10 chọn đổi quy trình, 3 giữ. Tiêu đề bắt đầu bằng “Kiểm tra” 8 lần, “Ghép” 4 lần, “Làm rõ” 1 lần | Chủ yếu là hướng dẫn đối soát. Cần kiểm giá trị gia tăng sau khi phần mềm đã ghép và có hồ sơ. Tần suất động từ chỉ là dấu hiệu để đọc kỹ |
| C07 tư vấn tự do cho chủ v2 | Là nhánh [xử lý riêng](../../../src/backend/prevention/advice.py#L136), đầu vào có bối cảnh xác nhận và lời chủ nhập chưa kiểm chứng | Không gán kết quả của 13 bản theo kênh cho nhánh này. Chưa có mẫu đối chứng tương đương để chấm chất lượng tư vấn tự do |

Mẫu nhỏ được tạo trong quá trình phát triển. Các mã shop có thể lặp ở nhiều lớp. Không cộng thành số khách độc lập, không tính tỷ lệ chính xác chung. [Cách lọc bản lưu, cấu hình thử và giới hạn tái lập](agent-tests.md). Đọc cùng [đánh giá đầu ra trước đó](../../design/agent-output-review.md).

### C05 đã làm tốt gì, còn thiếu quyết định nào?

| Hồ sơ | Điểm nên giữ | Bước tăng giá trị tiếp theo |
|---|---|---|
| MCH-011 · ORD-00373 | Tra hai mã VNPAY và lịch sử đảo trước khi xem xét hoàn 931.000 đ | Kiểm thêm lần hoàn ngoài cổng hoặc yêu cầu mất phản hồi. Nối mã đang chờ, cấm tạo lần thứ hai |
| MCH-025 · ORD-00816 | Tách 448.000 đ khách trả và 440.115 đ shop nhận. Hỏi trạng thái hoàn của một lần thu | Chuyển cùng kết luận sang màn chủ và CSKH, hiển thị ai đang giữ hẹn. Không để tiêu đề kênh đổi thành thu trùng |
| MCH-011 · ORD-00655 | Đã nêu khoản phạt, khả năng áp theo kỳ và cần xác minh hạn | Tự điền câu hỏi về sự kiện tính phạt, dẫn đúng chênh 20 phút và chọn gom phiếu nếu điều kiện cho phép |
| MCH-018 · ORD-00047 | Biết cần số thuần J&T 418.460 đ và phân bổ theo mã phiên | Nếu phiên về thiếu, trình đúng phần còn mở thay vì giữ bản đòi toàn bộ |
| MCH-018 · ORD-00710 | Tách phí và yêu cầu GHN xác định phần 743.510 đ | Nếu hãng cung cấp mã chuyển, chuyển bước kiểm đích nhận. Nếu có số phiếu, cập nhật phiếu cũ |
| MCH-005 · BOOKS-TRANSFER_UNMATCHED | Hai khoản trên sao kê tổng 498.000 đ, sổ còn 0, lưu ý trạng thái thanh toán và không thu lại | Lập bảng đề nghị phân bổ từng dòng sau xác minh, giữ phần còn mơ hồ, chỉ tính tiền thực thu thêm nếu có báo có mới |

Kiểm cả bản sau khi dựng biểu mẫu. Một số thân nháp ở kho lưu có trường che dữ liệu. Giao diện có thể ghép lại từ trường khác. Cần thử bản người nhận thực sự được phép thấy trước khi kết luận họ có đủ mã tra cứu.

### C07 · Đọc lại cả 13 đề xuất từ góc nhìn người phải làm

Cột giữa đối chiếu số liệu và hồ sơ liên quan của nhóm đang được nói đến. Các dòng bên phải là cách viết lại đề xuất, chưa có trong sản phẩm.

| Shop và nhóm | Tình huống dễ bị che bởi chỉ số | Việc nên đặt lên trước |
|---|---|---|
| 003 · GrabFood | 8/10 khớp. Hai khoản còn trong hạn. Có đơn đã nhận nhưng thiếu ghi nhận trợ giá | Hẹn tự kiểm hai khoản, chuyển dòng trợ giá cho người giữ sổ. Không mở tra soát với hãng chỉ dựa trên 8/10 |
| 003 · POS VietQR | 3 đơn, tỷ lệ khớp trên mẫu đủ điều kiện là 2/2. ORD-00512 vẫn có chênh 34.000 đ | Kiểm cách thu hỗn hợp hoặc nợ khách được phép trước khi hỏi ngân hàng |
| 003 · ShopeeFood | 422.455 đ gồm 407.455 đ trễ ở ORD-00209 và 15.000 đ phạt ở ORD-00270 | Hai việc riêng, truy lô và xác minh căn cứ phạt. Không đòi cả 422.455 đ như một lần chuyển thiếu |
| 003 · WEB J&T | ORD-01366 có 418.460 đ cần truy, nhóm chỉ hai đơn | Điền phiếu vận đơn cụ thể. Mẫu nhỏ chưa đủ khuyên đổi hãng |
| 005 · POS OnePay | ORD-00350 trễ 64.838 đ | Tìm phiên, mã chuyển và mốc kiểm tiếp. “Giữ phương thức” không đóng việc truy tiền |
| 005 · ShopeeFood | 32/37 khớp. 5 chưa khớp đều trong hạn. **5 đơn khác** đã nhận nhưng lệch sổ, gồm 3 thiếu ghi hoa hồng tổng 79.950 đ và 2 lệch khấu trừ | Đưa 5 đơn đã nhận vào việc kiểm mẫu nhập. 5 khoản đúng lịch tự canh. Không báo chủ 5 khoản bị mất |
| 011 · Shopee | C07 còn hỏi có bảng kê và chênh do khấu trừ hay chờ chuyển. C03 và C05 đã định vị khoản phạt 15.000 đ | Mở thẳng căn cứ phạt và hai mốc giờ. Chỉ yêu cầu thông tin chưa có |
| 011 · TikTok | “Nhận một phần” che đơn hủy ORD-00700. Khách trả 923.000 đ, thuần 797.240 đ. ORD-00799 lệch hoa hồng | Tra hoàn cho khách riêng với kiểm sổ hoa hồng. Không coi 797.240 đ là tiền khách cần nhận |
| 011 · WEB VietQR | Trọng tâm đang là VietQR thiếu 100.000 đ ở ORD-00481. Cùng kênh còn vụ VNPAY 931.000 đ ở nhóm khác | Giữ riêng từng phương thức. Cho chủ lối sang vụ tiền khách ưu tiên cao hơn mà không đổi mẫu số VietQR |
| 018 · POS tiền mặt | 9 đơn trong nhóm, không thấy lệch trên dữ liệu quan sát. Dữ liệu két thực tế có thể thiếu | Giữ lịch giao ca đã có. Không phát sinh thêm việc kiểm từng đơn chỉ để có gợi ý |
| 018 · WEB OnePay | 70.000 đ từ hai khoản vận chuyển 35.000 đ ở ORD-00394 và ORD-01107. ORD-00315 có vấn đề ghi phí riêng | So điều khoản chịu phí và dòng vận chuyển, tìm đơn cùng điều kiện được tính đúng. Tách việc sổ |
| 025 · POS MoMo | Một khoản 78.800 đ trong hạn và lỗi gắn sai đơn không làm thiếu tiền mặt | Sửa liên kết sau xác minh, không yêu cầu chuyển lại |
| 025 · WEB OnePay | 3/5 khớp. Dư thuần 440.115 đ của ORD-00816 và thiếu vận chuyển 20.000 đ ở ORD-01624. Tiêu đề AI “Kiểm tra thu trùng qua OnePay” | Một lần thu ở đơn hủy chưa đủ bằng chứng thu trùng. Tra trạng thái hoàn và giải quyết vận chuyển độc lập, không bù trừ |

## 3. Tại sao sửa câu lệnh cho mô hình vẫn chưa đủ?

### Mất ý nghĩa khi gộp dữ liệu

Ở [phần tính ngày nhận đủ](../../../src/backend/financial_intelligence/analytics.py#L288), ngày nhận đủ có điều kiện một lần thu, không hủy và không có phần phải hoàn khách. Biến đếm nhận một phần lại có thể tăng khi có ngày nhận tiền nhưng không có ngày nhận đủ theo định nghĩa trên. Đây là một đường khiến đơn đã có báo có nhưng bị hủy đi vào nhóm dễ bị hiểu sai. Chưa có phép thử cô lập để quy toàn bộ lỗi tiêu đề cho biến này.

**Đề nghị** giữ riêng trạng thái thu khách, trạng thái hủy hoặc hoàn, tình trạng nhận tiền đối tác, phân bổ và ghi sổ. Dùng nhãn “một phần” khi có số phải nhận xác định và có số thực nhận thấp hơn trên cùng nghĩa vụ. Nếu loại khỏi phép đo, nêu lý do. Tách mẫu đủ điều kiện, đang trong hạn, quá hạn chưa nhận, đã nhận muộn và không đủ nguồn. Không để tỷ lệ đúng hạn trên khoản đã nhận che nợ quá hạn chưa nhận.

### Sai phạm vi đưa ra quyết định

[Chọn nhóm cần cải thiện](../../../src/backend/prevention/recommend.py#L35) ưu tiên số ngoại lệ. [Đối tượng của từng lựa chọn](../../../src/backend/prevention/api.py#L56) có thể đổi giữa nhóm lớn nhất và nhóm nhiều ngoại lệ. [Ngữ cảnh C07](../../../src/backend/prevention/agent.py#L43) có số tổng, cảnh báo, phương án, so sánh và giới hạn, chưa đưa đủ căn cứ từng nghĩa vụ và việc đã làm. [Kế hoạch bằng chữ](../../../src/backend/prevention/agent.py#L73) còn cố ý chặn chữ số để tránh số do mô hình tự sinh.

**Đề nghị** giữ bộ chặn số. Lựa chọn phải trỏ vào nhóm đơn, loại nghĩa vụ, bằng chứng, kết luận được phép, trường còn thiếu và người có thể tác động. Chương trình dựng số và mã từ các tham chiếu sau khi kiểm tra quyền. Thêm kiểm tra ngữ nghĩa, ví dụ nhãn thu trùng phải có chứng cứ về những lần thu vượt nghĩa vụ cùng phạm vi. Nếu chỉ biết tiền thuần dư, tuyệt đối không suy ngược ra thu trùng. Khi tiêu đề vi phạm, thay bằng mô tả có căn cứ và ghi nhận lỗi.

### Mục tiêu khác nhau nhưng kết quả dự phòng giống nhau

Đã chạy với AI tắt, hai mục tiêu giảm phí và nhận tiền nhanh, cùng cho phép so nhà cung cấp. **99/99 cặp shop × kênh** nhận lựa chọn có mã `change_provider` cho cả hai mục tiêu và cùng bộ kịch bản. 34 nhóm không có mức phí quan sát ở trường đang dùng, 8 có phương thức chính là tiền mặt, 40 là nhóm giữ hộ qua nền tảng. Các tập này có thể giao nhau. Đây là nhánh gợi ý **so sánh có điều kiện** trong API khi bật quyền xem xét thay đổi. Không phải 99 quyết định đổi nhà cung cấp của AI hay hành vi mặc định của mọi màn hình.

[Thứ tự theo mục tiêu](../../../src/backend/prevention/recommend.py#L83) và [phương án dự phòng](../../../src/backend/prevention/agent.py#L51) giải thích hiện tượng này. [Mô phỏng](../../../src/backend/prevention/simulation.py#L24) có chú thích giả định, nhưng tốc độ và tiết kiệm phí cùng thay đổi theo một hướng. Thiếu ca thường làm chủ phải suy nghĩ như nhanh hơn nhưng đắt hơn, rẻ hơn nhưng tiền về sau ngày trả lương. [Phép tính mục tiêu tăng doanh số](../../../src/frontend/public/js/views/owner-impact.js#L62) quy đổi sang số đơn theo giá trị trung bình. Phép quy đổi không dự báo một can thiệp sẽ tạo thêm đơn.

**Đề nghị** kiểm quyền thay đổi thực tế theo kênh trước, rồi mới chọn các phương án khả thi. Mục tiêu giảm phí cần số tiền chuyển được, báo giá và chi phí chuyển. Mục tiêu nhận nhanh cần giờ chốt, khoản thiếu và số thực dùng được. Với nền tảng cố định, kiểm lịch rút hoặc khâu thuộc quyền shop. Với quầy tiền mặt, kiểm ca và nộp két. So giữ nguyên, điều chỉnh quy trình và thay dịch vụ trên cùng nhóm, tách độc lập biến phí, thời gian và hành vi khách. Xem [phép tính mẫu](owner-decisions.md).

### Người ký phát hiện quá muộn rằng việc không thể bàn giao

Trong phép thử ngoại tuyến trên 15 ca tranh chấp thẻ của bộ mẫu, nhánh dự phòng chọn phản hồi trước khi có hạn. Sau bước duyệt mô phỏng, bàn giao bị chặn vì thiếu hạn. [Chính sách đã có bước xác minh hạn](../../../src/backend/recovery/policy.py#L112), [thứ tự dự phòng](../../../src/backend/recovery/fallback.py#L6) lại ưu tiên phản hồi hơn xin dữ liệu, và [kiểm tra cuối](../../../src/backend/resolution/api.py#L260) chặn đúng. Giữ kiểm tra cuối, đưa điều kiện tiên quyết lên trước cả lúc xếp hạng và trình ký. Cho phép chuẩn bị bản nháp song song nếu sắp đến hạn.

## 4. Kiến trúc đề xuất cho một việc có người nhận đến khi kết thúc

Giữ ranh giới hiện tại của Finora. Có thể bổ sung các hợp đồng dữ liệu và kiểm tra trong hệ thống đang có trước khi tách dịch vụ. Đây là thiết kế mục tiêu.

| Thành phần | Trách nhiệm phải bổ sung | Nếu thiếu hoặc lỗi |
|---|---|---|
| C01 tiếp nhận | Danh mục nguồn lẽ ra phải có, phạm vi đến giờ nào, phiên bản file, thay thế và hủy, nguồn nội bộ hay đối tác | Ghi rõ điều chưa thể biết, tạm dừng kết luận phụ thuộc nguồn đó |
| C02 tính tiền | Phân bổ từng nghĩa vụ và phần chưa xác định, số đang chờ và phần còn lại, quy tắc hiệu lực, đối chiếu đơn và lô, cặp chuyển nội bộ | Chưa phân bổ hẳn khi có hai cách ghép. Không tự lấy số thuần làm số hoàn |
| C03 điều tra, C04 xác nhận | Mỗi nhận định có bằng chứng ủng hộ và phản bác, phạm vi kết luận, người xác nhận, dữ kiện có thể đảo quyết định | Có thể xác nhận nguyên nhân số học trong khi nguyên nhân vận hành vẫn mở |
| C05 phương án, C12 chính sách | Điều kiện bắt buộc, hành động bị cấm, hồ sơ cần có, nơi nhận, người chịu trách nhiệm, hạn ngoài và lần kiểm nội bộ | Chuyển sang xin đúng dữ kiện hoặc theo dõi có ngày xem lại. Không dùng “xong” để che thiếu quy trình |
| C06 xử lý, C09 trạng thái, C10 điều phối | Khóa chống trùng theo nghĩa vụ và lần thực hiện, giữ người nhận thay thế, trạng thái mất phản hồi, biên nhận ngoài, mở lại khi có dữ liệu mới | Hết thời gian chờ thì tra trạng thái trước khi thử lại. Tách chữ ký, bàn giao, thực hiện và kết quả |
| C07 phòng ngừa, C08 kịch bản | Đọc cùng căn cứ đã xác nhận ở cấp vụ và kết quả đã giải quyết. Xếp riêng việc khẩn hôm nay với thay đổi phòng lặp, chọn đúng nhóm chủ có quyền tác động | Không đủ dữ kiện thì nêu điều kiện đổi ý, có thể không đề xuất. Không đổi kết luận điều tra chỉ từ số tổng |
| C11 kiểm soát, C13 giao diện | Kiểm đúng shop, mục đích, quyền tại lúc mở, ký, tải và bàn giao. Dựng phần chủ, kế toán và bản ra ngoài từ một phiên bản | Có thay đổi trọng yếu thì thu hồi hiệu lực duyệt, cho xem phần khác biệt. Từ chối xuất nếu sai phạm vi |
| C14 tri thức | Lưu kết quả và căn cứ theo phiên bản, chỉ dùng tiền lệ thích hợp, đếm đơn và lô độc lập, tìm cả phản ví dụ | Một tiền lệ không tạo quyền hay bằng chứng. Không dùng lịch sử của shop khác để lộ dữ liệu |

[Quan sát lịch sử](../../../src/backend/knowledge/cohort.py#L71) có thể dùng ngày đặt đơn. [Nhóm cảnh báo](../../../src/backend/knowledge/alerts.py#L67) có phép gộp theo mã vụ. Đề nghị giữ cả ngày đặt, ngày đến hạn, ngày nhập, kỳ điều khoản và ngày phát hiện. Một hồ sơ sổ gộp không cho biết có bao nhiêu lần mẫu nhập gây lỗi. Đếm mức độ lặp theo đúng thao tác cần thay đổi.

**Hợp đồng tối thiểu của một lời khuyên hiển thị** cần trả lời được sáu câu sau trước khi dựng thành chữ.

1. Đang nói về shop, nghĩa vụ, nhóm đơn, mốc dữ liệu và phiên bản quy tắc nào?
2. Điều gì đã biết, điều gì chưa biết, có căn cứ nào mâu thuẫn, số nào do chương trình tính?
3. Vì sao bước này có thể thay đổi kết quả? Hành động nào bị cấm cho tới khi nào?
4. Ai nhận, có quyền không, bước nào đã thực hiện, có mã yêu cầu trước không?
5. Đợi đến sự kiện hay giờ nào, ai nhận thay nếu không có phản hồi, cần bằng chứng gì để đóng hoặc mở lại?
6. Nếu là đề xuất phòng ngừa, ai điều khiển được thay đổi, so với giữ nguyên trên mẫu nào, mất gì, đo gì và khi nào quay lại?

Phần ngôn ngữ của mô hình chỉ nên chọn tham chiếu và diễn đạt trong giới hạn đã kiểm. Mọi khoản tiền, mã vụ, trạng thái, hạn và quyền phải kiểm lại với dữ liệu gốc. Một thư đính kèm có thể chứa yêu cầu trái thẩm quyền. Xử lý nó như dữ liệu để trích, không cho nó thay đổi quyền, chỉ dẫn hay nơi gửi.

## 5. Thứ tự thay đổi tài liệu để đội xây cùng một sản phẩm

1. [BRD](../../brd/brd.md) thêm quyết định của người dùng, đầu ra họ đem đi làm, chi phí sai, phạm vi nhóm thử và bằng chứng phủ định. Đo cả người nhận việc tiếp theo.
2. [Thiết kế định hướng sản phẩm](../../plans/2026-12-13-product-redirection-design.md) thêm kết quả riêng của tiền khách, tiền đối tác, sổ, lời hẹn và phòng lặp. Nêu rõ phần nào là giả thuyết, giới hạn dữ liệu và người có quyền quyết định.
3. [Khuyến nghị kiến trúc](../../architecture/final-recommendations.md) và [hợp đồng API](../../architecture/case-workspace.openapi.yaml) thêm phiên bản căn cứ dùng chung, khả năng thay thế chứng từ, phần chưa phân bổ, chủ việc và mốc xem lại. Thử quyền ở cả phiên cũ và lúc tải ra.
4. [Đánh giá AI](../../design/agent-output-review.md) mở rộng từ đọc câu chữ sang [bài thử đổi một chứng từ, bàn giao không lời và đo công thực tế](agent-tests.md). Đừng thay số cũ bằng kết quả mong đợi.
5. Chỉ cập nhật hồ sơ nộp, tuyên bố mức độ sẵn sàng và số hiệu quả sau khi có kết quả kiểm chứng tương ứng. [Rà soát kỹ thuật lần trước](bank-architecture.md) còn các điều kiện về lần phát dữ liệu thứ hai, phân quyền và lưu vết.
