# Finora · Từ chứng từ đến đề xuất và hợp đồng HTTP

**Đọc trước** · [Bản góp ý cuối và thứ tự chỉnh sửa](final-recommendations.md) · [Khi nào nên hỏi kế toán hoặc chủ cửa hàng](final-recommendations.md#questions) · [Thiết kế L3 cho C14](final-recommendations.md#design). Bản cuối có phép đo lại về ca tương tự ở mục 2.

**Review bổ sung ngày 14/12/2026** · HEAD `58c132b` cùng các thay đổi chưa commit, C02 `0.1.3`. Đọc cùng [review kiến trúc lần đầu](architecture-review-2026-12-14.md). Các đề xuất dưới đây chưa thay đổi quy trình chạy của Finora.

**Ưu tiên cao nhất** là ngăn đề xuất hoàn hai lần và giữ lại khoản chưa hoàn. Dù sửa giao thức hay mô tả API tốt hơn, nếu số tiền gốc sai thì cả kế toán và chủ cửa hàng vẫn sẽ duyệt dựa trên thông tin sai.

## 1. Financial Intelligence đã đủ phủ đến đâu?

**Cập nhật sau khi chạy thử.** [Bộ 52 tình huống mô phỏng](../../datasets/merchant-scenarios/README.md) có 16 dạng dữ liệu vắng mặt trong gói gốc theo [các tiêu chí đã đếm](../../datasets/merchant-scenarios/coverage.csv). [Kết quả theo ca](../../datasets/merchant-scenarios/results.csv) ghi nhận 25 ca đạt tiêu chí, 20 ca cần xem lại và 7 ca thiếu kết quả chênh lệch cấp lô. Ưu tiên P01–P03, R02–R05, R08 và B06 trước khi mở rộng luồng duyệt.

[Engine](../../src/backend/financial_intelligence/engine.py) tạo 2.400 trạng thái đơn, 367 phát hiện ngoại lệ và 586 nghĩa vụ từ gói BTC. Kiểm tra danh mục thấy có phát hiện thuộc cả 20 mã ngoại lệ của BTC. Đây là độ phủ **loại tình huống xuất hiện**. Không có nhãn độc lập cho mọi đơn để suy ra tỷ lệ chính xác.

| Khâu | Đánh giá | Điều cần chứng minh thêm |
|---|---|---|
| Quyền hưởng theo hợp đồng | Có cơ sở tốt cho sandbox | Đúng phiên bản hợp đồng khi phí đổi giữa lúc thu, trả, hoàn. Phân biệt phí không rõ với 0 đ. |
| Ghép đơn, thanh toán, quyết toán và sao kê | Có mã tham chiếu và kiểm tra theo lớp | Xác nhận tiền ở cả chi tiết, tổng lô và báo có. Hỗ trợ chuyển tách, chuyển gộp và điều chỉnh chung. Lỗi báo có giảm 1.000 đ đã tái hiện trong review đầu. |
| Thu nhiều lần và hoàn tiền | Có rủi ro trực tiếp cho người mua | Tách thanh toán nhiều phần hợp lệ khỏi thu trùng. Đối chiếu khoản đã hoàn theo đúng lần thu, trạng thái và thời điểm. |
| Sổ và quỹ | Có các nhóm sai phí, hoa hồng, khấu trừ và quỹ | [Quỹ](../../src/backend/financial_intelligence/diagnosis.py#L486) dựa vào variance của tệp. Cần đối chiếu thêm tổng thu tiền mặt, quỹ đầu ca, nộp quỹ và số đếm thực khi có nguồn. |
| Nhiều kỳ và kết quả xử lý | Có [cắt dữ liệu theo thời gian](../../src/backend/data_integration/time_slice.py) trong nhánh replay C14 và [đối chiếu kết quả](../../src/backend/financial_intelligence/outcomes.py) cho một số nghĩa vụ | Ràng buộc ngày chốt ngay khi nạp vào luồng chính, kiểm lại trường hợp hoàn một phần, hoàn sau kỳ, thanh toán bổ sung và giao dịch bị đảo. |
| Từ kết luận sang hành động | Luồng C05 có cơ chế chặn phương án không đủ căn cứ | 17 hồ sơ rơi về no_action trong review đầu. Cần giữ việc xác minh khi chưa đủ chứng từ, giao đúng người và ghi mốc kiểm lại. |

### Thử độc lập trên bản sao tạm

Tắt AI. Mỗi biến thể tạo một bản sao riêng, lập lại số dòng và checksum theo nội dung mới, chạy `run_pipeline` cho MCH-011 rồi gọi C05 với trạng thái mới trong bộ nhớ. Không đưa kết quả thử vào thống kê BTC. Các khoản sau là **tiền gross của khách**, chưa tính cách xử lý phí giữa merchant và cổng.

| Kịch bản giả lập | Kỳ vọng trong kịch bản | Quan sát ở C02/C05 |
|---|---|---|
| ORD-00373, lần thu thừa PAY-000369 đã hoàn 300.000 đ | Còn 631.000 đ để kiểm tra hoàn | Vẫn đề xuất hoàn 931.000 đ |
| Cùng giao dịch đã hoàn đủ 931.000 đ | Còn 0 đ. Lưu dấu vết thu trùng và đối chiếu phí riêng. | Vẫn đề xuất hoàn 931.000 đ |
| ORD-00700 hủy, PAY-000698 đã hoàn 300.000 trong 923.000 đ, giả định khách được hoàn toàn bộ | Còn 623.000 đ hoặc yêu cầu xác minh phần còn lại | NONE, received, số phải hoàn 0 đ |
| Cùng đơn hủy, bản ghi hoàn đủ có ngày 03/12 trong tệp đầu vào đánh giá đến 02/12 | Khoản hoàn ở tương lai chưa được giảm nghĩa vụ tại 02/12 | NONE, received, số phải hoàn 0 đ |

**Cách tái hiện hai ca đầu.** Thêm một dòng hoàn `completed` ngày 14/09 sau giờ thu cho PAY-000369, thêm dòng `refund` âm tương ứng cho TXN-000363, tăng `gross_debit_vnd` và giảm `net_vnd` của STL-00203, giảm báo có BNK-000512 cùng số tiền. Miễn thay đổi phí trong phép thử. Với ca hoàn đủ, phần net sau khi hoàn của lần thu dư là âm 8.193 đ. Đó là một vấn đề phí riêng. Đã kiểm cả biến thể chỉ thêm dòng hoàn trước khi điều chỉnh lô. Cả hai cách đều vẫn tạo đề xuất hoàn toàn bộ.

**Cách tái hiện hai ca sau.** Thêm một dòng hoàn đã hoàn tất vào ngày 29/09 hoặc 03/12 cho PAY-000698, giữ nguyên giao dịch còn lại. Trường hợp ngày 03/12 chủ động đưa vào một bản ghi vượt kỳ để kiểm ranh giới đầu vào. Gói BTC nguyên bản không chứa dòng này. Nếu nguồn chỉ cam kết cung cấp tệp đã cắt đúng kỳ, có thể từ chối bản nhập vượt kỳ và báo lý do.

**Căn nguyên.** [Nhánh thu trùng và hủy đơn](../../src/backend/financial_intelligence/diagnosis.py#L218) cộng gross các lần thu thêm mà chưa trừ tiền đã hoàn. Nhánh hủy kiểm có tồn tại khoản hoàn thành công hay chưa. [Luồng nạp chính](../../src/backend/api/pipeline.py) và [nhánh đọc hoàn tiền](../../src/backend/financial_intelligence/actuals.py) chưa bảo đảm loại bỏ dòng hoàn tương lai trong phép thử. Kiểm tra thu hồi một nghĩa vụ cũ trong `outcomes.py` không bao quát việc tính số còn phải hoàn ngay khi tạo kết quả mới.

**Quy tắc đề xuất.** Với từng nghĩa vụ trả khách, xác định cơ sở phải hoàn trước. Trừ các khoản hoàn thành công đã phân bổ đúng nghĩa vụ tại ngày chốt, mỗi giao dịch hoàn chỉ tính một lần. Không suy từ số ròng merchant. Nếu đã hoàn vượt, mở ngoại lệ riêng. Nếu đang hoàn hoặc không chắc việc ghép, chặn đề xuất hoàn mới và yêu cầu xác minh. Khi bằng chứng thay đổi, làm mất hiệu lực bản nháp cũ trước khi ký hoặc bàn giao. Chính sách chặn phải áp dụng cả khi tắt AI.

## 2. Bổ sung dữ liệu thế nào để có giá trị?

[Đề §4–5](../competition/H4B%20S1_Round%202_Topic%202_Case.pdf) cho phép thêm nguồn ngoài hoặc tình huống giả lập khi nêu nguồn và mục đích. Hợp đồng sandbox, lịch và Appendix A vẫn có hiệu lực với lượt tính BTC. Giữ thư mục BTC chỉ đọc.

| Nhóm dùng | Dữ liệu bổ sung | Cách kiểm chứng |
|---|---|---|
| Kiểm thử C02 | Các biến thể trên, thanh toán chia phần, trùng dòng nhập lại, tiền vào sau chốt, khoản điều chỉnh cả lô | Viết trước kết quả mong đợi và căn cứ. So từng dòng tiền và từng nghĩa vụ thay vì chỉ đếm nhãn. |
| Kiểm thử C14 | Chuỗi sự kiện theo thời gian cho một merchant. Cùng lỗi nhưng có ca tự về, ca phải tra soát, ca chưa xong, ca thay hợp đồng. | Dựng dữ liệu theo từng kỳ. Đến kỳ sau mới mở bằng chứng về kết quả kỳ trước. Lưu trong bộ thử cô lập. |
| Kiểm thử quyết định kênh | Điều khoản có thời điểm hiệu lực, tỷ lệ hoàn, thời gian vận hành, chi phí đổi và mục tiêu merchant | Đưa giả định vào C08. Chỉ coi là giá thật nếu có nguồn, ngày và phạm vi áp dụng. |
| Kiểm chứng người dùng | Nhật ký thao tác của kế toán, thời gian tìm chứng từ và số lần trả lại hồ sơ | Đo trên pilot được phép. Không ngoại suy từ tần suất lỗi chủ động cài trong sandbox. |

Mỗi bộ thử nên có ID kịch bản, nguồn, mục đích, ngày chốt, thay đổi so với gốc, các khoản mong đợi, hành động bị cấm và chứng từ dùng xác minh. Lưu đáp án ở phía test, không để agent đọc. Nhãn mô phỏng được giữ suốt luồng. Không đổi cờ mô phỏng để ép dữ liệu trở thành lịch sử đã kiểm chứng.

## 3. Business Knowledge nên nhớ điều gì?

| Dữ liệu | Nơi giữ bản gốc | Công dụng khi truy xuất |
|---|---|---|
| Giao dịch và chứng từ | C01 | Đối chiếu lại nguồn của đơn hiện tại |
| Số tiền, nguyên nhân và nghĩa vụ theo kỳ | C02 | Chứng minh ai nợ ai ở thời điểm đang xét |
| Ai đã làm gì, ai duyệt, hồ sơ và kết quả | C06, C11 và C09 | Kiểm toán, xác minh một ca có thật sự đóng |
| Hợp đồng và quy tắc có hiệu lực | C12 | Tính đúng tiền, hạn và điều kiện |
| Hồ sơ merchant, tri thức đã xác nhận, mẫu lặp và con trỏ tới các ca có thể so | C14 | Chọn câu hỏi, chứng từ và cách giải thích phù hợp |
| Mục tiêu và lựa chọn của chủ | C07, C08 và trạng thái quyết định do C10 điều phối | Đánh giá chiến lược và kịch bản |

### Đo trên gói BTC

Dùng `build_knowledge` độc lập cho 40 merchant, mốc lịch sử 31/10/2026, đánh giá đến 02/12. Tìm ba ca gần nhất cho từng hồ sơ có mã chính khác IN_TRANSIT và xét kết quả đứng đầu.

- 274 bản ghi quan sát lịch sử đều là `still_open`, không có kết quả xử lý được chứng minh theo tiêu chuẩn của C14. Đây là trạng thái bằng chứng, không thể kết luận ngoài thực tế không ai xử lý.
- Có 1.730 mục policy đang hoạt động và 262 nhóm quan sát. 250 nhóm có một mẫu và 12 nhóm có hai mẫu. Không nhóm nào đủ điều kiện gợi ý chờ. Hệ thống tạo được 53 cảnh báo.
- 272/331 hồ sơ có ít nhất một ca đứng gần. Chỉ 21/272 ca đứng đầu cùng mã nguyên nhân. Tỷ lệ này kiểm tra một thuộc tính, chưa phải độ chính xác truy xuất. Một ca khác mã vẫn có thể dùng chung quy trình. [Cách xếp hạng](../../src/backend/knowledge/retrieval.py) hiện cho điểm theo mã, đối tác, kênh, bước lệch, khoảng tiền và ngày payout. Chỉ cần điểm dương đã có thể xuất hiện.
- [Đánh giá A/B/C cũ](../submission/evaluation.md) ghi nhận 0/34 quyết định Recovery và 0/79 quyết định Prevention & Improvement thay đổi giữa hai nhánh có và không có C14. Báo cáo ghi rõ có sửa code sau lần đo. Đây chưa phải bằng chứng C14 vô ích hay bằng chứng nó làm quyết định chính xác hơn.

### Đề xuất thay đổi

1. Tách **hồ sơ giống để điều tra** và **tiền lệ đã có kết quả để tư vấn**. Hồ sơ đang mở giúp nhận ra lỗi lặp. Chỉ dùng kết quả có chứng cứ và cùng bối cảnh cho nhận định lần trước đã xử lý thành công.
2. Chọn ngữ cảnh theo tác vụ. C03 cần dấu hiệu tương đồng, điểm khác biệt, chứng từ thiếu. C05 cần quy trình đối tác, bằng chứng kết quả và điều kiện chặn. C07 cần chỉ số tổng hợp, mục tiêu và ràng buộc của chủ. Không chuyển toàn bộ lịch sử hay hồ sơ doanh nghiệp vào mọi prompt.
3. Kiểm đúng merchant, thời điểm biết thông tin, loại nghĩa vụ, chiều dòng tiền, điều khoản liên quan và độ tin cậy trước khi xếp hạng. Cho phép không tìm thấy ca đủ liên quan. [C03](../../src/backend/investigation/api.py), [C05](../../src/backend/recovery/agent.py) và [C07](../../src/backend/prevention/api.py) đã có cách dùng C14 khác nhau.
4. [Mẫu quan sát](../../src/backend/knowledge/harvest.py) hiện đếm tổng mẫu và kiểm có ít nhất một lần tiền tự về. Khi có dữ liệu mới, đánh giá riêng số ca tự về đã chứng minh, ca còn mở và ca phải can thiệp. [Recovery](../../src/backend/recovery/agent.py#L46) đang so trung vị ngày làm việc với độ trễ theo ngày lịch. Dùng cùng lịch để tránh lệch qua cuối tuần. Không kéo dài SLA hợp đồng bằng kinh nghiệm cũ.
5. Phân biệt ghi chú vận hành ở thời điểm hiện tại với ngữ cảnh tại ngày chốt. [case_note](../../src/backend/presentation/note.py) cho phép ghi chú mới hơn ngày chốt. Khi tái hiện quyết định cũ cần ghim mốc và phiên bản tri thức. Đo chất lượng bằng ca được chuyên gia gắn nhãn liên quan, thời gian giảm được, số hồ sơ thiếu chứng từ và số lần tri thức khiến đề xuất xấu đi.

## 4. Cấu trúc thư mục và giao tiếp dịch vụ

Giữ `src/frontend`, `src/backend`, `src/database`, `tests` và `docs` tách biệt. Với backend, tổ chức theo chức năng nghiệp vụ hiện nay giúp tìm đúng nơi thay đổi. Không cần ánh xạ mỗi component thành một service. Các đề xuất dưới đây ưu tiên điểm có nhiều người phải sửa cùng lúc.

| Hiện tại | Hướng cải thiện |
|---|---|
| [core/api.js](../../src/frontend/public/js/core/api.js) xử lý giao tiếp chung. [accountant-api.js](../../src/frontend/public/js/data/accountant-api.js) dùng lớp này còn [owner-api.js](../../src/frontend/public/js/views/owner-api.js) tự gọi fetch, xử lý lỗi và mock trong views. | Dùng chung lớp HTTP cho danh tính, timeout, lỗi, hủy request. Đặt hai client kế toán và chủ ở data. Mỗi màn chỉ lo hiển thị và điều hướng. Duy trì chế độ thử tách biệt với dữ liệu backend. |
| [presentation/note.py](../../src/backend/presentation/note.py) trực tiếp gọi mô hình, truy xuất tri thức và kiểm lời văn. | Đưa nghiệp vụ tạo ghi chú vào dịch vụ ứng dụng có đầu vào xác định. Presentation nhận kết quả đã kiểm để hiển thị. |
| [diagnosis.py](../../src/backend/financial_intelligence/diagnosis.py) trộn nhiều quy tắc về thu, hoàn, sổ và quỹ. | Tách logic tính nghĩa vụ trả khách và đối soát lô trước, có test riêng. Giữ kết quả và thứ tự ưu tiên tại một đầu mối. |
| [Các mô hình nội bộ](../../src/backend/contracts/models.py) nằm trong backend. [API spec](../submission/api-spec.md) viết tay. | Giữ model nghiệp vụ trong backend. Duy trì đặc tả HTTP công khai và nội bộ riêng, kiểm tự động route và payload thực so với schema. |
| Tài liệu đề, thiết kế mục tiêu, kế hoạch và báo cáo lịch sử cùng hiện diện | Dùng [implementation-map](implementation-map.md) làm mục lục trạng thái. Gắn nguồn luật, hàm thực hiện, test và phiên bản đã đo. Để tài liệu nộp tách khỏi review nội bộ. |

### Đo chi phí giao tiếp

Chạy backend Python và DB service qua HTTP cổng tạm, SQLite mới, demo bật, AI tắt. Đếm từng lần gọi [DatabaseClient](../../src/backend/api/db_client.py), gồm đọc tài khoản. Gọi thẳng backend, không qua [proxy Node](../../src/frontend/server.mjs). Mỗi đường đọc thử hai lượt liên tiếp. Số liệu này là phép đo cục bộ, không đại diện tải thực tế hay số request của toàn trang.

| Thao tác | Lượt backend → DB cho một request | Thời gian quan sát |
|---|---:|---:|
| Workspace kế toán MCH-018 | 6 | 85–94 ms |
| Hồ sơ ORD-00047 | 10 | 161–168 ms |
| Queue MCH-018 | 21 | 292–328 ms |
| Knowledge MCH-018 | 3 | 65–73 ms |
| Dashboard chủ MCH-018, 28 ngày | 7 | 92–133 ms |
| Hộp duyệt chủ | 17 | 77–84 ms |

Một lần `refresh()` từ DB rỗng có 1.932 lượt gọi nội bộ, gồm 1.090 GET và 549 PUT đến artifacts. Lượt này chạy C02 cho 40 merchant và khởi tạo workflow cho phạm vi demo mặc định. Giữ ba tiến trình trong vòng thi giúp tránh đổi cấu trúc và cách chạy ngay trước khi nộp. Ưu tiên ba thay đổi sau.

1. Gom các bản ghi cần cho từng màn trong lệnh đọc theo lô, cùng merchant và cùng phiên bản. Đo lại số lượt gọi, kích thước payload và độ trễ ở phân vị 95 dưới nhiều mức tải.
2. [Handler chung](../../src/backend/api/server.py#L327) giữ khóa của API trong lúc chạy handler. Một yêu cầu gọi AI lâu có thể khiến yêu cầu của merchant khác phải chờ. Tách phần tính lâu khỏi khóa, kiểm lại phiên bản trước khi ghi và thử đồng thời hai merchant. Giữ kiểm soát ghi theo merchant.
3. Chuyển nghiệp vụ tạo/cập nhật hồ sơ sang lúc phát hành phiên bản hoặc lệnh rõ ràng. [GET queue](../../src/backend/api/routes/resolution.py) có thể đánh giá kết quả và tạo/cập nhật hồ sơ. Với dữ liệu đã khởi tạo, hai lượt đo thực tế chỉ phát sinh đọc. Cần thử thêm trạng thái chưa đồng bộ. Ghi bản nháp và sự kiện liên quan trong cùng giao dịch tại DB khi khả thi hoặc có cơ chế phục hồi được kiểm thử.

## 5. REST và API Specification

Finora dùng HTTP/JSON, phối hợp tài nguyên và lệnh nghiệp vụ. REST định hướng cách tổ chức giao diện. [OpenAPI](https://spec.openapis.org/oas/v3.1.1.html) mô tả hợp đồng HTTP cho người và công cụ. Có thể đặc tả các endpoint đang chạy trước khi cân nhắc đổi tên. [RFC 9110 §9.2.1](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.1) giải thích kỳ vọng đọc an toàn của GET. Ghi log, tạo cache và chủ động thay đổi quyết định nghiệp vụ là các tác động có ý nghĩa khác nhau.

**Đối chiếu tại ngày review.** Registry demo có 45 mẫu, gồm 26 GET, 18 POST, 1 PUT. Một biểu thức nhận hai tên quyết định confirm/reject. Phần mở đầu API spec ghi 42. Có 43 tiêu đề thực sự khớp registry. Hai route thiếu là GET K/note và POST K/revise. [Mẫu OpenAPI](case-workspace.openapi.yaml) mô tả đúng hai route này theo hợp đồng hiện tại, gồm tham số, vai trò, đầu vào, kết quả và lỗi. Mẫu đã qua openapi-spec-validator và bảy lần gọi HTTP với backend, store bộ nhớ và AI tắt. Kiểm 200, 403, 404 cho note và 400, 409, 200, 409 cho revise. Hiện tại cả nội dung rỗng và sai phiên bản đều có thể trả 409 stale_version. Nên tách lỗi đầu vào khỏi xung đột phiên bản.

**Nếu chuẩn hóa ở phiên bản kế tiếp**, K là hồ sơ và P là đề xuất. Các đường dẫn cột giữa chỉ là phương án thiết kế.

| Giao diện hiện tại | Giao diện gợi ý | Điểm cần giữ |
|---|---|---|
| GET M/orders, GET K, PUT M/contact | Giữ nguyên | Quyền theo merchant, phân trang, định dạng số tiền |
| POST K/propose | POST K/proposals | Nêu rõ tạo bản mới, điều kiện phát lại cùng lệnh và phiên bản tài chính |
| POST K/revise | POST P/revisions | Lưu lịch sử. Chữ ký bản cũ không đi theo bản sửa. |
| POST P/approve, POST P/reject, POST K/approvals/step-2 | POST P/decisions | Lưu decision, proposal_version, bước và danh tính do server xác định. Không làm mất điều kiện riêng của giao diện chủ. |
| POST K/handoff | POST K/handoffs | Ghi một lần, kiểm đủ người duyệt, ghi rõ mô phỏng |
| POST M/recommendations/run | POST M/recommendation-runs | Có thể trả tiến độ nếu xử lý lâu. Giữ GET M/recommendations để đọc kết quả. |

Cần cân nhắc tương thích UI và tài liệu trước khi đổi đường dẫn. Trước mắt chỉ cần làm khớp đặc tả, kiểm lỗi và version, gom truy vấn, ngăn gửi lặp. Dịch vụ DB là giao diện tin cậy nội bộ có [quy định riêng](../../src/database/README.md). Không mở đường gọi DB trực tiếp từ trình duyệt. Danh tính chọn từ header thuộc phạm vi demo.

## 6. Tiêu chí chốt cho lượt tiếp theo

- Mọi ca đã hoàn đủ đều không sinh đề xuất hoàn mới. Hoàn một phần giữ đúng số dư. Bản ghi tương lai không làm mất nghĩa vụ hiện tại.
- Không còn báo khớp khi ba số của lô lệch chưa giải thích. Không tự chia phần thiếu cho nhiều đơn.
- Ngoại lệ chưa xác minh có chủ xử lý và bước tiếp theo. Không dùng tiền lệ chưa đóng để trì hoãn quá hạn.
- Route thực khớp đặc tả trên cùng commit. Đo lại lượng gọi DB trước và sau thay đổi bằng cùng dữ liệu và danh tính. Tải hồ sơ của merchant B vẫn đáp ứng khi merchant A đang chờ AI.
