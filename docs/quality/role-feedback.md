# Finora · Đối chiếu thay đổi theo 31 vai

**Cập nhật 20/12 sau lượt rà khoảng trống.** [Kết quả theo vai và các giới hạn còn lại](role-gap-closure.md) thay cho trạng thái cũ ở những mục đã kiểm lại. [Hai phiếu đo quyết định](reader-trial/README.md) hiện có mười hồ sơ mỗi phiếu.

**20/12/2026 · Bản làm việc từ `37da0e8`.** Tổng hợp hai tài liệu người dùng cung cấp, gồm 31 góc nhìn và phần dữ liệu, kiểm thử, demo. Mỗi dòng ghi tình huống của người dùng, hành vi cần kiểm và giới hạn bằng chứng. Đây là phản biện theo vai. Chưa có phỏng vấn mới, số đo thời gian người dùng hay kết quả triển khai tại ngân hàng.

**Đọc một ca xuyên suốt.** Mai mở `ORD-00373`. Khách đã trả đủ ở PAY-000368. Lần thu cần kiểm trước khi hoàn là **PAY-000369 / TXN-000363**. Dù lô 1.845.614 đ đã khớp ngân hàng, khách vẫn được tính theo 931.000 đ trước phí. Mai xác minh giao dịch, Hà duyệt cùng bản. Nếu có biên nhận mới, cả hai xem số còn nợ và mức được đề nghị thêm trước khi ký tiếp.

**Phạm vi sau khi gộp C08.** [Đề bài §6.2–6.3](../competition/H4B%20S1_Round%202_Topic%202_Case.md) yêu cầu khuyến nghị kênh và đối chiếu dịch vụ VPBank phù hợp. [C07 · Cải tiến vận hành](../finora-system-overview.md#components) chịu trách nhiệm từ số quan sát đến so phương án. Bỏ khối Strategy & Simulation riêng, hai máy tính giả định phí và tăng doanh thu cùng các lối mở tương ứng. Liên kết cũ dẫn về phương án của kênh. Giữ hàm tính nội bộ, trường API tương thích và phụ lục công thức để đọc lịch sử. Phần phân tích chi phí đầu tư ở §8.2 và nhãn bàn giao mô phỏng phục vụ hai yêu cầu riêng.

## Giám khảo

| Vai | Khi nào người này cần Finora | Hành vi và cách kiểm | Giới hạn |
|---|---|---|---|
| J02 · Phân tích nghiệp vụ | Người tiếp quản chưa biết đối tác đã trả tới đâu | [Giao việc, theo dõi COD](../../tests/backend/api/test_receipt_recovery.py) giữ người phụ trách, hạn, mã nhận, tiền còn mở. [Cảnh báo lặp](../../tests/backend/knowledge/test_domain.py) gộp các hồ sơ cùng lô và loại sự cố trong cửa sổ 30 ngày. Đọc ba lần một lô không tăng số vụ. | Cần kế toán nhận ca xác nhận dữ liệu đủ để tiếp tục. |
| J03 · AI ngân hàng | Một câu có thể chứa đủ số nhưng đảo tiền thu và tiền ròng | [Kiểm ngữ nghĩa](../../tests/backend/recovery/test_case_language.py) phân biệt 436.000 đ, phí 17.540 đ và 418.460 đ, chặn mã ngoại lai và đòi trước hạn. Với ORD-00895, bản dự phòng dẫn CTR-0005 và STL-00662-002. | Hai đề ẩn nhãn đã sẵn sàng. Chưa đo tác động tới quyết định của người thật. |
| J04 · Dữ liệu và BI | Chủ đổi kỳ và thấy tổng tiền vào khác doanh số | [Sao kê](../../src/backend/knowledge/bank_credits.py) tách ngày ghi Có, ngày bán và việc cũ. MCH-018 trong bảy ngày có 240.175 đ từ bán hàng và 80.000 đ lãi. Khoản còn hạn của đơn trong kỳ là 1.390.879 đ. Chi tiết kênh ghi cả ngày, mẫu số, trung vị, P90 và thiếu mẫu. | Không lấy phải thu của đơn mới trừ tiền về của mọi kỳ. |
| J05 · Hồ sơ và video | Người chấm mở đúng bản và muốn lặp lại thao tác | [Kịch bản](../submission/video/script.md) chỉ rõ trường hợp bị giữ ký, đúng lần thu, cách kiểm nguồn và điều kiện dừng. [README](../../README.md) nêu tình trạng phim cũ. | Chưa chốt mã commit, quay phim hay đối chiếu biểu mẫu nộp. |

## VPBank và đối tác nghiệp vụ

| Vai | Câu hỏi khi ra quyết định | Hành vi và cách kiểm | Giới hạn |
|---|---|---|---|
| B01 · Sản phẩm SME | Có đáng thử với cửa hàng đã dùng Excel? | [BRD §§15–18](../brd/brd.md) đặt thử nghiệm 12 SME trong tám tuần, hai tuần đo nền, sáu tuần ghép lô theo độ khó, gồm lô sạch. Đo phút làm và làm lại trên 100 đơn. Cần giảm trung vị ít nhất 20%, dùng lại ít nhất 50% giờ giải phóng, giữ độ đúng và kiểm soát quyền. | Thiếu mẫu thì chưa kết luận. Chưa tuyển SME hay thực hiện pilot. |
| B02 · Tư vấn kênh | Hai đơn OnePay thiếu 70.000 đ có đáng đổi dịch vụ? | [So phương thức](../../src/frontend/public/js/views/owner-comparison.js) giữ 6/8 đơn khớp, phí 44.717 trên 2.152.000 đ. Đổi mục tiêu tiền thiếu hay lỗi lặp sẽ xếp lại việc. So EcomPay trên nhóm thẻ web đủ điều kiện, giữ COD và ký quỹ sàn riêng. | Giá thử chỉ tính trong trình duyệt. Cần báo giá có ngày, cơ cấu thẻ, thời gian, công tích hợp và khả năng tra mã đơn. |
| B03 · Vận hành thanh toán | Truy hoàn ở đâu khi ngân hàng đã ghi Có? | [Hành trình tiền](../../tests/backend/presentation/test_order_journey.py) phân biệt VNPAY xử lý hoàn với ngân hàng nhận lô. J&T nhận tra soát theo vận đơn. Phản hồi đã trả vẫn để mở đến khi có ghi Có khớp. | Gửi và nhận phản hồi trong demo đều mô phỏng. |
| B04 · Rủi ro và dữ liệu | Người ký đầu đã mất quyền khi người sau mở lại | [Kiểm cả hai đường ký](../../tests/backend/api/test_approval_membership.py) từ chối phiên cũ, giữ lịch sử và cho trả lại. Hai chữ ký khi có thay đổi sổ hoặc trên 1.000.000 đ. Đúng 1.000.000 đ chỉ cần một chữ ký nếu không đổi sổ. Kiểm quyền theo cửa hàng và phạm vi đồng ý riêng. | Tài khoản demo chưa chứng minh danh tính người thật ở ngân hàng. |

## Người dùng trực tiếp

| Vai | Thời điểm dễ quyết định sai | Hành vi và cách kiểm | Giới hạn |
|---|---|---|---|
| U01 · Kế toán đa kênh | Hai lần thu cùng giá trị, một lần đang được hoàn | [Hồ sơ](../../src/frontend/public/js/views/accountant-case.js) hiển thị mã, giờ, tiền gộp, phí, ròng và dòng lô từng lần thu. Tách nghĩa vụ còn nợ khỏi trần yêu cầu mới. Kiểm lại mã phiếu trước ký. | Không tự xác nhận giao dịch ngoài hệ thống. |
| U02 · Chủ chuỗi | Hà trả lại nhưng Mai thấy hồ sơ biến khỏi hàng chờ | [Hộp duyệt](../../src/frontend/public/js/views/owner-approvals.js) gắn người ký, phiên, lý do trả lại và nguyên nhân cần lập lại sau khi chứng từ đổi. [Kiểm hai vai](../../tests/frontend/approval-feedback-browser.py) gồm tải lại sau khi đóng. | Cần đăng nhập đúng vai để thấy phần việc tương ứng. |
| U03 · Kế toán mới | Không biết người trước đã gửi hay mới lập nháp | [Nhật ký ca](../../src/frontend/public/js/views/daily-work.js) giữ người giao, mã tiếp nhận, hạn và ghi chú. Thiếu mã thì kiểm trạng thái gửi. [Ghi nhớ GHN](../../tests/backend/knowledge/test_cod_repeat.py) chỉ dùng đầu mối đã xác nhận, còn hiệu lực, đúng cửa hàng. | Chưa đo số câu hỏi lặp trong giao ca thực. |
| U04 · Chủ tự quản lý | Khoản tự nộp bị hiểu nhầm là doanh thu | [Kiểm ghi Có](../../tests/backend/api/test_owner_bank_credits.py) cho chủ đánh dấu và hoàn tác khoản chưa rõ. Ghi nhận tồn tại qua khởi động lại, hết hiệu lực khi dòng nguồn đổi. Đổi 28 → 7 → 1 → 28 ngày khôi phục danh sách và giữ việc cũ riêng. | Một người chưa thể thay người ký độc lập thứ hai. |
| U05 · Bên nhận đối soát | Nhận tệp cần biết phải trả tiền hay bổ sung chứng từ | [ZIP đối tác](../../tests/backend/api/test_dossier_export.py) có xác minh phạt 0 đ, tra soát COD và [phí vượt M02](policy-review.md). Với M02, hai lượt mở ZIP theo vai đối tác đều tìm ra TXN-800067 và yêu cầu đối chiếu 4.000 đ. | Hai bên nhận mô phỏng bằng subagent. Chưa gửi đối tác thật. |

## Kỹ thuật

| Vai | Rủi ro phải kiểm | Thay đổi và bằng chứng | Giới hạn |
|---|---|---|---|
| T01 · Kiến trúc | Bản chốt thành công nhưng thiếu sự kiện đóng | [C06 khôi phục](../../src/backend/resolution/receipts.py) theo phiên đã công bố. Đối chiếu mã biên nhận gốc, người xác nhận trong nhật ký và sự kiện `CaseOutcomeRecorded`. Chỉ bỏ dấu chờ sau khi đủ. [Kiểm phân quyền ghi](../../tests/backend/architecture/test_boundaries.py) theo từng vùng. | Các điểm gián đoạn thử ở mức dịch vụ và DB cục bộ. |
| T02 · Đối soát | Phí đổi giữa hai lần thu hoặc lô có nhiều đơn | [Thử phí từng giao dịch](../../tests/backend/financial_intelligence/test_refund_matrix.py) theo ngày thu, đảo thứ tự bản ghi và đổi mã. [B06](../../tests/backend/api/test_receipt_recovery.py) giữ việc ở lô, không chia thiếu tùy ý cho đơn. | Khi thiếu loại thẻ, ghi giả định nội địa và yêu cầu bổ sung trước khi đòi. |
| T03 · Kiểm định Agent | Nguồn tổng là AI nhưng thư do quy tắc dựng | [Nguồn từng đoạn](../../src/frontend/public/js/components/recommendation-board.js) và [ca kiểm ngày 20/12](policy-review.md) bao gồm đảo thu hộ và số ròng, đòi trước hạn, dừng ký trên danh sách và chi tiết khi quá thời gian chờ. | Đã thử ngắt bằng lỗi mô phỏng. |
| T04 · Điều khoản, bộ nhớ | Điều khoản mới mâu thuẫn với lời dặn cũ | [Thử hợp đồng](../../tests/backend/recovery/test_contract_workflow.py) và [mở căn cứ lịch sử](../../tests/backend/recovery/test_policy_review.py) sau khi đổi lời dặn và thu hồi phụ lục. Hồ sơ nhiều nguyên nhân chọn đúng nhánh khi thêm phụ lục. | Bản cũ thiếu mã phiên bản sẽ có cảnh báo. |
| T05 · QA | Phát lại trạng thái cũ sau khi đã đóng | [Chèn lỗi](../../tests/backend/api/test_receipt_recovery.py) sau công bố, trước nhật ký, trước và sau phát sự kiện. Khởi động lại và xác nhận trùng giữ một kết quả, hai kết thúc P06 dùng DB riêng. | Chưa mô phỏng mất điện vật lý hay sự cố phân tán. |
| T06 · Vận hành | Trang đã mở nhưng dữ liệu cửa hàng chưa sẵn sàng | [Tiến độ từng cửa hàng](../../src/backend/api/routes/workspace.py) hiển thị chờ bản chốt, số giây chờ, dùng quy tắc, số qua kiểm, số giữ ký và số chờ đồng bộ. [Đo khởi động](../../scripts/measure_readiness.py) với DB tạm. | Trạng thái rảnh không cấp quyền ký. Số đo một máy không phải cam kết tốc độ. |

## Sản phẩm, thiết kế và đầu tư

| Vai | Điều cần tránh | Thay đổi và bằng chứng | Giới hạn |
|---|---|---|---|
| P01 · Phạm vi MVP | Thêm màn hình nhưng kế toán vẫn tự soạn yêu cầu | ORD-00655 đưa phép đối chiếu 146.100 − 131.100 = 15.000 đ, câu hỏi mốc tính phạt, giờ hẹn và biên bản lên cùng luồng. Bỏ mục giả lập độc lập. | Cần sàn cung cấp thời điểm bàn giao thực. |
| P02 · Thiết kế tài chính | Người dùng cuộn đến cuối màn hình và ký nhầm số | [Nút xác nhận](../../src/frontend/public/js/views/accountant-case.js) nhắc lại xác minh 15.000 đ, yêu cầu trả 0 đ và ký xin chứng từ. Đã xem ở 320, 390 và 1.366 px. **Để theo dõi** lưu người phụ trách, ngày hẹn và việc cần làm. Bản nháp giữ nguyên, chưa ký hay bàn giao. | Kiểm thao tác bằng trình duyệt. Chưa đo mức hiểu đúng với người dùng. |
| P03 · Hiệu quả đầu tư | Phân tích độ nhạy so sai hàng | [Workbook](../submission/financial-model.xlsx) sửa I5 đến I14 của trang Sensitivity thành trị tuyệt đối H trừ F cùng hàng. Excel tính lại I14 từ 48.844.843 thành 412.773.324 đ. [Kiểm hồi quy](../../tests/backend/acceptance/test_financial_model.py) giữ ROI và NPV. | Cần chủ mô hình duyệt. Kịch bản cao tăng chi phí cố định 10% còn +0,655 tỷ, bỏ CASA chưa chứng minh còn −5,401 tỷ, phải dừng mở rộng. |
| P04 · Thay đổi giữa kỳ | Tính lại theo giá sai ngày hoặc ký trên số cũ | Phí từng lần thu lần lượt 8.193 và 9.310 đ. Hoàn 300.000 còn 631.000 đ. Khi toàn bộ phần đó đang chờ, trần mới bằng 0. [Thử bàn giao trước biên nhận và ngược lại](../../tests/backend/api/test_refund_receipts.py). | Đã kiểm các thứ tự ở tầng nghiệp vụ và HTTP. Chưa đồng thời đổi biểu phí và bấm ký trên hai thiết bị thật. |

## Hồ sơ nộp

| Vai | Điểm đối chiếu | Bằng chứng và phần còn mở |
|---|---|---|
| DOC01 · Thuyết trình | Không hiểu nhầm câu sai cài vào là lỗi đã xảy ra ở khách hàng | [PowerPoint](../submission/finora-project-overview.pptx) và [HTML](../submission/finora-deck.html) sửa trang 6 và 10, phân biệt tiếp tục thử với đầu tư mở rộng. Đã mở cả 10 trang bằng PowerPoint. Trình nhập tự động toàn tệp gặp mã trục âm của biểu đồ gốc trang 2. Chưa thử từ cuối phòng. |
| DOC02 · BRD | Tiêu chí pilot cần đủ mẫu trước khi ra quyết định | [Word](../submission/finora-brd.docx) và [Markdown](../brd/brd.md) đồng bộ, tách lợi ích SME và VPBank, dùng biến thiên hai tuần đầu để chốt cỡ mẫu. Đã kiểm 24 trang Word. |
| DOC03 · Nghiệm thu | Từng yêu cầu nối đúng chứng từ, thao tác và số tiền | UC-B kiểm giao dịch thừa và hoàn theo số gộp. UC-D tách mức phạt khỏi số được đòi. §15 tách phép tính, API, giao diện và điều kiện dừng. |
| DOC04 · Sơ đồ | Phải ký cả đề xuất xin chứng từ khi số đòi bằng 0 | [Quy trình](../submission/diagrams/business-flow-to-be.svg), [trình tự](../submission/diagrams/sequence-recovery.svg) và [wireframe](../submission/ui/wireframes/approval.html) tách chờ, xin chứng từ, duyệt và bàn giao. Có mã nguồn sơ đồ, SVG và PNG tương ứng. |
| DOC05 · API | Thử lại sau khi mất phản hồi | [Đặc tả](../submission/api-spec.md) nêu phiên, chữ ký, kết quả xác nhận trùng, tiến độ đồng bộ và trường trả về. [Đối chiếu tự động](../../tests/backend/acceptance/test_api_inventory.py) 96 thao tác demo và 92 ngoài demo, gồm bốn thao tác phiên. Chưa có kiểm độc lập mọi tổ hợp trường và lỗi cho toàn bộ API. |
| DOC06 · Prompt | Chỉ ra phần nào do AI viết và khi nào bị thay | [Tài liệu](../submission/prompt-engineering.md) ghi phiên Investigation v5, giới hạn lượt, công cụ và [đánh giá theo từng trường](../submission/evaluation.md). Giữ riêng số lịch sử, kết quả kiểm lỗi và thử người đọc. |
| DOC07 · Bàn giao mã | Người nhận mở đúng bản và hiểu vì sao bị giữ ký | [README](../../README.md) ghi môi trường và cách đọc chế độ dự phòng. Đã chạy trong DB tạm trên máy phát triển. Chưa có máy sạch độc lập. |
| DOC08 · Nhất quán | Phim cũ cho thấy đòi phạt và thao tác ký khác phiên hiện tại | Giữ phim cũ làm lịch sử. Bản mới chỉ xác minh 15.000 đ, mức đòi 0 đ khi thiếu căn cứ. Với hoàn, cần xác minh lần thu và hai chữ ký do ảnh hưởng sổ. Đếm đầu ra có nguồn AI, bắt lỗi cài trước và quyết định đúng theo chứng từ là ba phép đo riêng. Chưa xác nhận phiên trên form cuối. |

## Tám bài thử bổ sung

Mã P06, B06, C01–C08 và M02 trong bảng dưới thuộc [bộ tình huống độc lập](../../datasets/merchant-scenarios/README.md). Ví dụ C08 trong bộ này là đơn COD của GHN. Nó không liên quan đến mã thành phần kiến trúc trước đây.

| Bài | Dữ liệu, thứ tự và kết quả | Mức bằng chứng |
|---|---|---|
| 1 · Tin cũ sau khi đóng | P06, hóa đơn 800.000 đ, ba lần thu 300.000 + 500.000 + 500.000 đ. Chỉ lần thứ ba TXN-800014 thừa. Dùng [bốn biên nhận](../../datasets/merchant-scenarios/receipts/) theo 01 → 02 → 03 hoặc 01 → 02 → 04 ở DB riêng. Từ nợ 500.000 xuống 300.000. Khi 300.000 đang chờ thì không xin thêm. Nhánh A đóng với hai biên nhận, phát lại 02 và 03 không mở lại. Nhánh B thất bại chỉ trình lại 300.000 đ. | Hai phiên trình duyệt có AI và kiểm độc lập. API thử phát lại, mất phản hồi, khởi động lại. Chữ ký cũ trả 409. |
| 2 · Đổi điều khoản phạt | ORD-00655 cần biết mốc tính phạt, dấu giờ và điều khoản. Khi quá hạn cần hỏi ngoại lệ. M02 dùng SIM-904-CTR-0114. Phí thực 11.200 − 7.200 = 4.000 đ. Phạt 15.000 đ kiểm riêng. Loại hợp đồng cửa hàng khác. | [Kiểm điều khoản](../../tests/backend/recovery/test_contract_workflow.py) và một lượt AI M02. Lượt này có chín phản hồi mô hình, hai kiểm tra đạt. Lý do và thư dùng mẫu do số trong câu sinh ra thiếu căn cứ. |
| 3 · Đổi kế toán giữa ca COD | ORD-00047 ghi phiếu và người tiếp quản. Chưa có phiếu thì xác minh đã gửi chưa. Ghi Có 300.000 rồi 118.460 đ giảm dư từ 418.460 xuống 118.460 rồi 0 đ. | [API, DB và tệp đối tác](../../tests/backend/api/test_receipt_recovery.py). |
| 4 · Hai đơn chung lô | B06 giữ thiếu 27.000 đ khi mới có thông báo. Nhận 20.000 đ, phát lại không trừ hai lần, nhận tiếp 7.000 đ thì đóng. Không tự quy tiền bù cho AI. | [API và DB](../../tests/backend/api/test_receipt_recovery.py). |
| 5 · Nhớ đúng đầu mối | C01–C03 có ghi Có muộn, C04–C05 còn mở. Dùng năm trạng thái ghi nhớ, thêm đầu mối mâu thuẫn ở cửa hàng khác. C06 tra soát 530.750 đ, C07 chờ đến 03/12, C08 tra soát 550.450 đ. | [Ngữ cảnh thực của Recovery trong đối chứng](../../tests/backend/knowledge/test_cod_repeat.py). Chưa có số đo câu hỏi lặp. |
| 6 · Ngoài doanh thu | So BNK-000902 với khoản chưa rõ nguồn. Bài API thêm 60.000 đ, chủ xác nhận tự nộp, sửa nguồn lên 61.000 đ thì nhãn cũ mất hiệu lực. | [API](../../tests/backend/api/test_owner_bank_credits.py) và [trình duyệt](../../tests/frontend/owner-feedback-browser.py). |
| 7 · Đáng đổi kênh không | MCH-018 so cùng nhóm thẻ OnePay với báo giá minh họa. Chưa đủ cơ cấu thẻ, thời gian hoặc phí tích hợp thì hiện phần còn thiếu. Không dùng 70.000 đ chênh làm khoản tiết kiệm chắc chắn. | [Kiểm so sánh trên màn chủ](../../tests/frontend/owner-feedback.test.mjs). Chưa xác minh báo giá thật. |
| 8 · AI có giúp người đọc | Hai đề đổi thứ tự có ba ca dùng mô hình, ba ca dùng quy tắc, hai ca đối chứng sạch và hai ca phạt mỗi đề. Một người chỉ làm một đề. Kết quả chỉ lưu cục bộ khi người làm tải xuống. | [Đã kiểm 20 lượt, xuất tệp và chấm](reader-trial/README.md). **Chưa có người tham gia thực tế.** |

## Đọc kết quả kiểm thử

- Bộ 52 ca được chấm bằng đáp án độc lập trên dữ liệu giả lập. **52/52** khớp. Không dùng tỷ lệ này để suy ra hiệu quả của AI.
- Đợt chuẩn bị hai đề ẩn nhãn gọi Terra 6.1 và Gemini Decision 2 trên sáu ca có việc. Bộ ghi nhận đếm 50 phản hồi. Hai bước kiểm đều đạt cả sáu ca. Bốn diễn giải điều tra được ghi nguồn AI, năm lý do xử lý giữ câu AI. Lý do ở C08 dùng mẫu do mốc thời gian thiếu căn cứ. Hai ca sạch dùng cùng lời dẫn ở hai đề. Không gộp số này với G07 lịch sử.
- Kiểm tra bốn ca demo và năm khuyến nghị kênh bằng `scripts/evaluate.py --arms C --sample-size 0 --dry-run` ghi nhận câu do mô hình soạn ở 3/4 lượt điều tra, 3/4 lượt xử lý và 5/5 lượt khuyến nghị theo chỉ báo của tập lệnh. Chỉ báo tổng không đại diện mọi trường. Xem nguồn và lý do thay câu trong từng hồ sơ.
- Trên DB tạm, tắt cả hai nhà cung cấp để đo khởi động. Lần đầu DB/API/web trả lời sau 0,68 / 5,56 / 6,19 giây. MCH-018 và MCH-011 lần đầu được quan sát đã chốt sau 6,30 và 6,34 giây, hết việc nền sau 13,53 và 12,60 giây. Khi khởi động lại, web trả lời sau 3,68 giây. Đợt đối chứng khác tắt AI và giữ kiểm độc lập ghi nhận tám đề xuất giữ ký. Không dùng mã HTTP 200 để quyết định hồ sơ đã được phép ký.

### Chạy lại ở thư mục gốc

Cài các phụ thuộc theo [README](../../README.md). Các lệnh dưới đây dùng PowerShell. Thử kết nối cần cấu hình mô hình của dự án. Giữ dữ liệu BTC tại máy và chỉ dùng hồ sơ giả lập đã lọc cho lượt có AI.

```powershell
$env:PYTHONPATH = 'src'
python -B -m pytest -q
node tests/frontend/run.mjs
python -B scripts/measure_readiness.py
python -B tests/frontend/approval-feedback-browser.py
python -B tests/frontend/owner-feedback-browser.py
python -B -m scripts.merchant_scenarios.reader_trial --prepare-live
```

Để kiểm 52 ca mà không ghi đè báo cáo cũ, chạy riêng phép đối chứng trong một tiến trình tạm.

```powershell
python -B -c "import os; os.environ.update(FINORA_AI_MODE='off', FINORA_DECISION2_MODE='off'); from collections import Counter; from scripts.merchant_scenarios.evaluate import evaluate; print(Counter(r['status'] for r in evaluate()))"
```

### Thử với kế toán

Trong [bộ đề hiện hành](reader-trial/README.md), phát riêng `form-A.html` hoặc `form-B.html` theo phân bổ cân bằng ở mỗi nhóm kinh nghiệm. Giữ `facilitator.json` cho người chấm. Không phát lại cùng hồ sơ cho một người. Người quan sát ghi số câu hỏi lặp và số lần phải sửa. Chỉ thu tệp người tham gia chủ động tải xuống. Dùng cùng phiên bộ đề để chấm.

```powershell
python -B -m scripts.merchant_scenarios.reader_trial --output docs/quality/reader-trial --score .\response-A.json .\response-B.json
```

Kết quả nhóm theo kinh nghiệm và điều kiện, tách trường hợp giữ ký. `responses` đếm phiếu trong nhóm kinh nghiệm, `n` đếm lượt hồ sơ. `action_ok` cần đúng hành động và số tiền. `exact` cần thêm chứng từ đúng. `serious` đếm lần đề nghị hoàn hoặc đòi sai, kể cả sai chứng từ. `median_find` tính giây đến lần mở đầu tiên của chứng từ đúng ở các lượt tìm được. Đọc cùng `found` để thấy lượt bỏ lỡ. `median_total` tính đến lần nhập quyết định cuối, loại thời gian chạy mô hình. Đề này đo khả năng đọc hồ sơ. Pilot toàn quy trình cần tính cả thời gian chờ, sửa và xử lý lại.
