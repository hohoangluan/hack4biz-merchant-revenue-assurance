# Finora qua 20 góc nhìn · 15/12/2026

**Đọc trước nếu đang quyết định xây gì cho người dùng thật** · [Sau khi phát hiện chênh lệch, Finora làm thay được việc gì?](decision-review.md) · [Nhu cầu từng vai](role-needs.md) · [Xử lý chênh lệch](resolution-playbooks.md) · [Tiền khả dụng và lợi nhuận](owner-decisions.md) · [Đánh giá AI](agent-acceptance.md) · [Bộ kiểm thử](agent-tests.md)

**Tình huống mở đầu.** Sáng 03/12, kế toán cũ đã nghỉ. Chủ shop gọi cho người mới. “Khách bảo bị trừ hai lần. Bên mình đã gửi yêu cầu hoàn chưa? Nếu chưa thì ai làm? Em có chắc khách chưa nhận tiền không?” Hãy giữ cuộc gọi này trong đầu khi xem bốn tình huống thi.

[Chân dung chủ và kế toán](merchant-journeys.md) · [Thiết kế hệ thống và tài liệu](bank-architecture.md) · [Số liệu và cách kiểm tra](evidence.md)

Các lời thoại dưới đây do người đánh giá đặt ra. Công việc, động cơ và phản ứng là giả thuyết để thử với người dùng. Mã đơn, số tiền và trạng thái có thể kiểm tra trên dữ liệu tổng hợp. Các vai ngân hàng là giả lập chuyên môn, không đại diện quan điểm nội bộ VPBank hay BTC.

## 1. Trước khi chấm, ai đang ngồi quanh bàn?

Một người có thể kiêm nhiều vai. Mỗi vai dưới đây có một quyết định và một điều khiến họ đổi quyết định. Ký hiệu dùng để nối các phần của bài đánh giá.

| Vai | Quyết định lúc này | Điều có thể làm tôi đổi ý |
|---|---|---|
| H1 · Giám khảo Hack4Biz phụ trách phân tích kinh doanh | Chọn đội hiểu đúng công việc và có thể bảo vệ các giả định | Cho thấy một chủ shop sẽ bỏ tiền mua sau khi dùng trên chính một lô của họ |
| H2 · Giám khảo Hack4Biz phụ trách sản phẩm và AI | Cho qua vòng khi bằng chứng đủ mạnh ngoài bốn ca quay sẵn | Đổi đầu vào gần giống, phần mềm đổi hành động đúng và giải thích được |
| V1 · Người bảo trợ sản phẩm SME của VPBank | Có cấp ngân sách cho tám tuần thử hay không | Tỷ lệ trả phí thực, chi phí phục vụ và số dư tăng thêm trên cùng nhóm |
| V2 · RM phụ trách danh mục SME | Mời shop nào, nói câu gì để họ không nghĩ đây là màn bán chéo | Một tình huống tôi có thể khuyên shop giữ dịch vụ đang dùng |
| V3 · Vận hành dịch vụ thanh toán | Nhận phiếu, trả lại hay chuyển đối tác | Có đủ dấu vết để phân tuyến đúng ngay lần đầu |
| E1 · Kỹ sư đối soát ngân hàng | Khi nào tin một khoản đã về đủ | Chi tiết đơn, tổng lô và tiền thực vào khớp sau điều chỉnh |
| E2 · Kiến trúc sư kiểm soát và dữ liệu | Khi nào cho phép sử dụng dữ liệu hoặc ký | Đúng người, mục đích, bằng chứng và phiên bản ngay lúc quyết định |
| E3 · Kỹ sư vận hành, tích hợp và AI | Có phục hồi được sau lỗi một phần | Phát lại an toàn, truy được nguyên nhân, công việc không biến mất khi AI tắt |
| O1 · Chủ cửa hàng thiếu vốn lưu động | Hẹn trả nhà cung cấp ngày mai bao nhiêu | Tách tiền đã có, tiền kỳ vọng, tiền đến hẹn chưa thấy và tiền phải dành cho khách |
| O2 · Chủ shop đang bị khách khiếu nại | Có ký hoàn ngay khi đang trên điện thoại | Thấy ai đã kiểm giao dịch nào, đã gửi yêu cầu chưa và kiểm lần cuối lúc nào |
| O3 · Chủ đang khóa tháng | Giải thích khoản tồn hôm nay với người góp vốn | Nối được số mang sang, phát sinh và đã tất toán |
| O4 · Chủ nhiều đơn vị bán hàng | Giao tiền và người cho điểm nào | Phân biệt quyền xem nhiều đơn vị với quyền điều chuyển ngân quỹ |
| O5 · Chủ hộ tự làm sổ | Có tự dùng được khi không có phòng kế toán | Có người hợp lệ nhận từng bước, biết khi nào buộc dừng |
| K1 · Kế toán công nợ lâu năm | Nên gọi ai trước giờ chốt vận đơn | Thấy mã tra soát, lời hẹn và khoản sẽ tự về |
| K2 · Kế toán thanh toán lâu năm | Có nên trình hoàn | Phân bổ được thu và hoàn theo giao dịch gốc, kể cả khoản đang chờ |
| K3 · Kế toán trưởng lâu năm | Phê duyệt điều chỉnh theo kỳ nào | Giữ được bút toán từng kỳ và căn cứ khi giải trình |
| N1 · Người mới thay thế, không có buổi bàn giao | Lập danh sách việc phải nhận trong buổi sáng đầu | Việc tồn từ tháng trước vẫn hiện, có người tiếp nhận |
| N2 · Người mới nhiều kinh nghiệm ở công ty khác | Sửa và trình lại một hồ sơ bị trả | Đọc được lý do, phiên bản, quyền hạn nội bộ và điều đã thay đổi |
| N3 · Kế toán mới vào nghề | Biết cách xử lý đối tác lạ mà không học nhầm | Phân biệt quy ước nội bộ, tiền lệ có chứng từ và lời kể |
| P1 · Nhân viên tiếp nhận khiếu nại phía đối tác | Nhận xử lý hay yêu cầu bổ sung | Một yêu cầu rõ số, đúng thẩm quyền, kiểm được độc lập. Đây là người nhận hồ sơ ngoài Finora |

## 2. Hai phiếu chấm mô phỏng

Cùng dùng trọng số [PDF Topic 2, trang 3–7](../../competition/H4B%20S1_Round%202_Topic%202_Case.pdf). Điểm lẻ từng khoản trừ là phán đoán của người đánh giá. Không có thang riêng của VPBank được công bố trong gói đề. Hai cột là hai cách đọc cùng một bài, không cộng hay lấy trung bình. Chưa xác minh được nhật ký giải đáp chính thức bên ngoài dự án.

| Hạng mục | Hack4Biz | VPBank | Vì sao giữ điểm | Vì sao mất điểm |
|---|---:|---:|---|---|
| Phân tích kinh doanh /30 | 26 | 24 | SME đa kênh có kế toán, giải thích cả nhóm hoãn, nguồn có ngày, truy vấn đề tới BR và UC, có mô hình ba kịch bản | H1 trừ 2 vì bằng chứng công việc trực tiếp còn mỏng, 2 vì chưa đo mức trả phí và dữ liệu đủ dùng. V1 trừ thêm 2 vì chưa thấy chi phí kết nối và hỗ trợ thực tế theo từng nhóm |
| Thiết kế giải pháp /25 | 20 | 18 | Hai vai có việc riêng, code tính tiền, AI có kiểm tra, duyệt đúng phiên bản, consent tách mục đích | H2 trừ 3 vì chưa chứng minh AI làm người dùng quyết định tốt hơn, 2 vì mất ngữ cảnh giữa người lập và người ký. V3 trừ thêm 2 cho trách nhiệm sau bàn giao và tính nhất quán khi xảy ra lỗi |
| Chất lượng MVP /25 | 19 | 17 | Đúng bốn ca trọng tâm, 50 dòng dự báo mẫu, có lựa chọn VPBank và nhánh chờ | H2 trừ 3 cho 17 hồ sơ thiếu bước tiếp, 2 cho đối tượng so sánh kênh và cách đọc đúng hạn, 1 cho ca biên trả nhiều phần. VPBank trừ thêm 2 vì hậu quả tiềm tàng của hoàn trùng và lệch cấp lô |
| Tài liệu và trình bày /20 | 15 | 15 | Có hiện vật cho cả 11 nhóm, deck 10 trang, video 4 phút 16 giây, README có cách tái hiện | Trừ 2 vì chưa cùng bản quay và mã nguồn, 2 vì prompt và API lệch code, 1 vì các đầu ra AI khác nhau chưa được giải thích cạnh nhau |
| **Tổng /100** | **80** | **74** | **Đáng xem kỹ trong vòng 2** | **Ủng hộ thử có kiểm soát sau khi sửa các lỗi tiền và trách nhiệm. Chưa duyệt dùng dữ liệu thật** |

Không trừ vì dùng SQLite, thiếu Bank Console hay chưa kết nối thật với đối tác. Đề cho phép mô phỏng. Các rủi ro vận hành được dùng để đánh giá tính khả thi, không nâng yêu cầu pilot thành điều kiện dự thi. Điểm không dự báo thứ hạng. BTC chọn hai đội mỗi chủ đề, chưa có bài của đối thủ để so.

### H1 và H2 sẽ hỏi gì khi chỉ có bộ hồ sơ?

**H1 — “Nếu cho kế toán một file Excel tốt, phần nào vẫn làm họ phải gọi điện?”** Đơn ORD-00655 là câu trả lời tốt nhất. Ngân hàng và sổ cùng ghi 131.100 đ. Cả hai đều có vẻ đúng. Hợp đồng cho ra 146.100 đ. Chỉ khi tách dòng phạt 15.000 đ và đặt 10:31:44 cạnh 10:51:44 mới thấy lý do phạt cần được đối chất. Còn phải xác minh hạn khiếu nại. Hãy giữ ca này. Một điểm yếu là chưa hỏi kế toán có thực sự mở một phiếu riêng cho 15.000 đ. Thử so công lập phiếu đơn lẻ với gom các đơn cùng mẫu phạt và cùng hạn, giữ chứng cứ từng đơn.

**H2 — “Nếu tôi tắt AI thì phần nào mất đi?”** Tiền và ngày vẫn đúng là điểm cộng. Bài thi còn cần một quyết định được cải thiện nhờ AI. [Đánh giá A/B/C cũ](../../submission/evaluation.md) cho thấy C03 nhánh C dùng dự phòng 11/34, P95 khoảng 36 giây, 0/34 có dấu hiệu sử dụng tri thức C14. C05 không đổi lựa chọn trên 34 cặp. [Lượt thử mới](../../design/agent-output-review.md) có tiến bộ về cách viết trên 13 kênh và 6 bản nháp, chưa đo việc người dùng tránh làm sai. Không suy ra AI vô ích hay đã chính xác 100%.

**Phép thử nên quay khi đã có kết quả.** Cho hai kế toán độc lập nhận các hồ sơ tương đương, đổi thứ tự có và không có trợ giúp AI. Cùng nhìn thấy số tiền và bộ chứng từ. Đánh giá mù xem họ tìm đúng chứng từ phản bác, xác định đúng bên nhận, biết dừng khi thiếu dữ kiện và cần bao nhiêu phút đến bản nháp được chấp nhận. Tính cả thời gian chờ, số lần sửa và hồ sơ bị trả. Dùng cặp “đã gửi yêu cầu hoàn” và “chưa gửi” cho người mới. Nếu mẫu nhỏ, đưa kết quả từng ca và cả ca AI làm chậm. Không bật AI trên màn đợi chỉ để có nhãn AI.

## 3. Nếu ngồi phía VPBank, tôi mua điều gì?

### V1 · Tôi mua một dịch vụ mà SME tiếp tục dùng sau tháng đầu

[Workbook của đội](../../submission/financial-model.xlsx) đã tách lợi ích shop và ngân hàng. Kịch bản cơ sở cho NPV VPBank khoảng **+260 triệu đồng**, ROI không chiết khấu **18,8%** trong ba năm. Các phép thử dưới đây thay từng biến độc lập, giữ các biến khác cố định. Đây là phân tích giả định, chưa có doanh thu thực.

| Câu hỏi phản biện | Kết quả tính lại | Quyết định thử |
|---|---:|---|
| Tỷ lệ trả phí giảm từ 85% xuống 80%, phí 140.000 đ/tháng | NPV còn **−28,7 triệu đ** | Ghi số khách được đề nghị, đủ điều kiện, sử dụng, thanh toán và gia hạn riêng biệt. Không dùng ý định miệng |
| Không chứng minh được số dư thanh toán tăng thêm, đặt dòng lợi ích CASA bằng 0 | NPV còn **−823,3 triệu đ** | Đo chênh số dư bình quân ngày sau điều chỉnh mùa vụ và dịch chuyển nội bộ. Nếu chưa đo được, công bố kịch bản không CASA |
| Tăng chi phí phục vụ trên mỗi merchant hoạt động hàng tháng | Chỉ thêm **khoảng 6.306 đ/tháng** là hết NPV cơ sở | Đo chi phí chuẩn hóa file, hỗ trợ và AI theo từng merchant. Thử cả một shop gửi file lỗi liên tục |
| Chủ thực trả đủ 140.000 đ/tháng, vẫn giữ hai lợi ích ngoài giờ công theo mô hình | Cần tái sử dụng **khoảng 14 phút/tuần** để hòa vốn. Nếu hai lợi ích kia bằng 0 thì cần **21 phút/tuần** | Hỏi chủ việc gì thực sự làm được trong phần thời gian đó. Giờ trống không tự tạo tiền mặt |

Điểm ít được nhắc là ở trang Sensitivity, giảm công thao tác của shop không đổi NPV ngân hàng khi tỷ lệ trả phí được giữ cố định. Sau thử nghiệm, nối hai biến bằng hành vi thật. So tỷ lệ gia hạn của nhóm tái sử dụng được giờ công với nhóm không dùng lại được. Nếu nhóm thứ hai vẫn mua, hỏi họ trả tiền để tránh khiếu nại, bảo toàn kinh nghiệm hay vì một lý do khác.

### V2 · Tôi cần một lời mở đầu không làm chủ shop phòng thủ

“Tôi có thể cùng anh chị kiểm một lô đã khớp sao kê nhưng vẫn có khoản trừ sai. Anh chị chọn lô và người giữ sổ. Nếu không cần đổi cách thu tiền, ta giữ nguyên.” Chọn SME có hai đối tác quyết toán và trích xuất được một kỳ. Ghi riêng thời gian lấy file đầu tiên, tỷ lệ thiếu hợp đồng, người quyết định mua. Với shop chỉ thiếu mã tham chiếu chuyển khoản, xem giải pháp gắn mã theo đơn trước, tránh ép mua cả bộ.

Tôi sẽ dừng giới thiệu nếu thấy Finora khuyên đổi kênh khi chưa rõ đối tượng. Trong 7/99 khuyến nghị mặc định, trọng tâm là tiền mặt nhưng phương án VPBank được lấy từ một phương thức khác cùng kênh. MCH-018 tại quầy lấy MoMo làm cơ sở so MerchantQR. Ghi tên MoMo ngay trên dòng so và nói rõ giới hạn thay thế. Với MCH-011, EcomPay chỉ có ý nghĩa cho giao dịch riêng khi shop kiểm soát thanh toán. Không gán bảng phí sandbox cho VPBank.

### V3 và P1 · Tôi tính giá trị bằng số phiếu ít phải trả lại

| Hồ sơ | Người tiếp nhận cần gì | Quyết định của bên nhận |
|---|---|---|
| ORD-00047 | Hãng vận chuyển cần vận đơn, ngày thu, 436.000 đ đã thu, 17.540 đ phí, 418.460 đ cần đối chiếu, lần liên hệ trước | J&T kiểm số và lịch chuyển. Ngân hàng chỉ có thể xác minh phần ghi Có thuộc phạm vi mình khi có tham chiếu |
| ORD-00373 | Bộ phận thanh toán cần hai mã giao dịch, giao dịch cần tra, trạng thái hoàn mới nhất, thời điểm tra và chứng cứ | Nếu đã có yêu cầu, đối chiếu yêu cầu cũ. Tránh lập yêu cầu thứ hai chỉ vì sổ chưa cập nhật |
| ORD-00655 | Sàn cần mã lô, dòng 006, thời gian giao và thời gian hứa, căn cứ điều khoản | Nếu thiếu điều kiện hoặc quá hạn, trả lý do có cấu trúc để kế toán biết bước tiếp. Chưa được cộng 15.000 đ vào đã thu hồi |

Đo tỷ lệ đúng tuyến lần đầu, số lần xin thêm chứng từ trên mỗi phiếu, phút xử lý của vận hành trên cùng số lô và tỷ lệ hồ sơ mở lại. Tách phiếu ngân hàng có thẩm quyền khỏi phiếu gửi hãng hoặc sàn. Mỗi hồ sơ gửi ngoài chỉ chứa dữ liệu cần cho bên nhận. Đề xuất này không cần thêm một ứng dụng cho ngân hàng.

## 4. Nếu chỉ kịp sửa ba việc

1. **Chặn sai ngay tại nguồn.** Xử lý thu nhiều phần, đã hoàn, đang hoàn và chênh cấp lô. Khi chưa đủ căn cứ, dừng đề xuất tiền, giữ công việc xác minh có tên người và lịch. [Ví dụ và điều kiện nghiệm thu](bank-architecture.md).
2. **Làm một đường bàn giao qua ba người.** Kế toán cũ ghi đã kiểm, chủ trả hồ sơ có lý do, người mới tiếp tục từ đúng mã giao dịch. Dùng cả ca COD cần chờ để thử việc không làm. [Các tình huống theo vai](merchant-journeys.md).
3. **Chứng minh cùng một phiên bản.** Sửa mẫu số kênh và đối tượng so VPBank, khóa danh sách prompt và route, đối chiếu README với bản quay và commit dự kiến. Khi giao diện được duyệt mới quay lại. Vòng 2 không có buổi demo trực tiếp để chữa một hiểu nhầm.

**Câu định vị nên thử với người dùng** — “Khi đổi người làm kế toán, chủ vẫn biết từng khoản tiền thuộc về ai, ai đang xử lý và dựa vào đâu để làm tiếp.” Hãy dùng câu này như tiêu chí phát triển cho đến khi người mới thật sự vượt qua bài thử bàn giao.
