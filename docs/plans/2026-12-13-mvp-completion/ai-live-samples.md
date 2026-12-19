# Finora — mẫu AI live đã che PII

Chạy trong tiến trình với cấu hình model thật và `FINORA_AI_MODE=live`; mỗi ca Recovery và mỗi lượt Prevention & Improvement theo cửa hàng dùng kho bộ nhớ mới. Dữ liệu chốt `2026-12-02T23:59:59+07:00`. Không gửi bản nháp, phê duyệt hay triển khai thay đổi. Mẫu chỉ lưu đầu ra đã qua kiểm tra, không lưu prompt thô, thông tin xác thực hay đoạn bị loại.

**Kết quả:** 4/4 lựa chọn Recovery và 5/5 lựa chọn Prevention & Improvement qua kiểm tra. Có hai đoạn Prevention & Improvement được thay bằng văn bản quy tắc. Mục không áp dụng không tính là lỗi AI.

`ai` = văn bản AI được giữ; `fallback` = văn bản quy tắc hoặc không có phần áp dụng. Mã trong ngoặc là lý do từ trace.

## Recovery · MCH-018 / ORD-00047

`claim_cod` · `ai/completed` · 418,460 VND (net) · 1 người duyệt.

- **Lý do** · `ai`: Hãng đã thu hộ, nhưng vận đơn vẫn ghi chờ chuyển và chưa có thời điểm chuyển tiền; dấu vết cũng chưa có bản ghi ngân hàng liên kết. Khoản đã quá hạn theo điều kiện xử lý, nên đề nghị JNT xác nhận và chuyển số ròng là phù hợp với quy trình. Một hồ sơ quan sát chưa có chứng cứ tiền tự về; mẫu quá nhỏ để làm căn cứ chờ thêm.
- **Phương án khác** · `fallback` (no_other_eligible_option): Không áp dụng.
- **Chứng từ bổ sung 1** · `ai`: Đề nghị JNT cung cấp bằng chứng giao hàng và xác nhận trạng thái thu hộ của vận đơn JNT00000002.
- **Chứng từ bổ sung 2** · `ai`: Đề nghị JNT xác nhận ngày dự kiến chuyển tiền, thời điểm chuyển và mã lô chuyển tiền nếu có để đối chiếu sao kê.
- **Nội dung bản nháp** · `ai`: Kính gửi JNT, Nhờ quý hãng kiểm tra đơn ORD-00047, vận đơn JNT00000002. Hồ sơ ghi nhận hãng đã thu hộ nhưng trạng thái chuyển tiền vẫn đang chờ. Đề nghị quý hãng xác nhận tình trạng và thời điểm chuyển khoản COD ròng 418.460 đồng, cùng mã lô chuyển tiền nếu có để đối chiếu sao kê; đồng thời cung cấp bằng chứng giao hàng, xác nhận thu hộ và ngày dự kiến chuyển tiền. Trân trọng.

## Recovery · MCH-018 / ORD-02186

`wait_and_recheck` · `ai/completed` · 0 VND (none) · 0 người duyệt.

Kiểm tra lại: `2026-12-04`.
- **Lý do** · `ai`: SHP-000136 ghi nhận hãng đã thu hộ, trạng thái chuyển tiền đang chờ và chưa có thời điểm chuyển. Theo hướng dẫn IN_TRANSIT, chờ qua thời hạn và thời gian gia hạn rồi kiểm tra lại; đối chiếu ngày chuyển dự kiến và thông tin nhận tiền vào ngày 04/12/2026 thay vì yêu cầu thu hồi lúc này.
- **Không chọn `no_action`** · `ai`: Không hành động sẽ bỏ qua việc theo dõi và đối chiếu khoản chuyển đang chờ tại mốc kiểm tra lại.
- **Chứng từ bổ sung** · `fallback` (not_applicable): Không áp dụng.
- **Nội dung bản nháp** · `fallback` (not_applicable): Không áp dụng.

## Recovery · MCH-011 / ORD-00373

`refund_customer` · `ai/completed` · 931,000 VND (gross) · 2 người duyệt.

- **Lý do** · `ai`: Hai khoản thu thành công, mỗi khoản bằng số tiền phải trả của cùng đơn hàng. Hồ sơ đã xem chưa có chứng cứ hoàn tiền; cần xác nhận trạng thái hoàn với nhà cung cấp trước khi hoàn theo kênh thanh toán gốc, tránh hoàn trùng. Ưu tiên quyền lợi khách hàng trước khi xử lý phần tiền và đối chiếu chênh lệch trên sổ cửa hàng.
- **Phương án khác** · `fallback` (no_other_eligible_option): Không áp dụng.
- **Chứng từ bổ sung 1** · `ai`: Đề nghị đối chiếu provider_txn_id và payment_status của TXN-000362 và TXN-000363 với nhà cung cấp thanh toán.
- **Chứng từ bổ sung 2** · `ai`: Đề nghị xác nhận refund_status và chứng từ hoàn, nếu có, cho hai giao dịch trước khi xử lý hoàn.
- **Nội dung bản nháp** · `ai`: Kính gửi quý khách, qua rà soát đơn ORD-00373, chúng tôi ghi nhận hai giao dịch thanh toán thành công. Chúng tôi đang kiểm tra giao dịch TXN-000362 và TXN-000363 cùng trạng thái hoàn với nhà cung cấp thanh toán. Sau khi xác nhận chưa có khoản hoàn trước đó, chúng tôi sẽ xử lý yêu cầu hoàn 931.000 đồng trên cơ sở tổng tiền gốc (gross) qua kênh thanh toán ban đầu. Kính mong quý khách thông cảm trong thời gian kiểm tra. Xin cảm ơn.

## Recovery · MCH-011 / ORD-00655

`dispute_penalty` · `ai/completed` · 15,000 VND (net) · 1 người duyệt.

Hạn: chưa xác minh; ưu tiên xử lý sớm và hỏi sàn xác nhận hạn. Không ấn định ngày.
- **Lý do** · `ai`: Đối soát xác định đơn bị phạt payout dù giao đúng hạn; khoản lệch tại đối soát sàn là 15.000 VND. Nên chuẩn bị khiếu nại khoản phạt theo quy trình, đồng thời xác nhận đây không phải điều chỉnh theo kỳ, chưa có khiếu nại mở và còn trong hạn. Hạn khiếu nại chưa xác minh nên cần hỏi sàn sớm; mẫu quan sát duy nhất chưa cho thấy khoản tiền tự về, không đủ cơ sở để chờ.
- **Phương án khác** · `fallback` (no_other_eligible_option): Không áp dụng.
- **Chứng từ bổ sung 1** · `ai`: Đề nghị Shopee cung cấp dòng phạt trong bảng đối soát STL-00513 và xác nhận đó không phải điều chỉnh theo kỳ.
- **Chứng từ bổ sung 2** · `ai`: Đề nghị Shopee đối chiếu thời điểm giao thực tế với thời điểm giao cam kết cho ORD-00655.
- **Chứng từ bổ sung 3** · `ai`: Đề nghị Shopee xác nhận thời hạn khiếu nại áp dụng và kiểm tra đơn đã có khiếu nại nào đang mở hay chưa.
- **Nội dung bản nháp** · `ai`: Kính gửi Shopee, Nhờ quý sàn kiểm tra khoản phạt liên quan đến đơn ORD-00655 trong bảng đối soát STL-00513. Theo kết quả đối soát hiện có, đơn được giao đúng hạn nhưng vẫn bị phạt payout; khoản đề nghị xem xét là 15.000 VND theo cơ sở net. Nhờ quý sàn cung cấp dòng phạt, đối chiếu thời điểm giao thực tế với thời điểm giao cam kết và xác nhận khoản này không phải điều chỉnh theo kỳ. Đồng thời, vui lòng xác nhận thời hạn khiếu nại áp dụng và tình trạng khiếu nại đang mở, nếu có, để chúng tôi hoàn thiện hồ sơ. Xin cảm ơn.

## Prevention & Improvement · MCH-018 / POS

`keep` · `ai/completed` · Đối chiếu VPBank: MerchantQR.

- **Lý do** · `ai`: Giữ cách thu hiện tại vì chưa biết mục tiêu của chủ cửa hàng và chưa có đủ bằng chứng để chọn phương án thay thế. Phân khúc tiền mặt có 9 đơn, không ghi nhận ngoại lệ; dữ liệu không có phí hay thời gian quyết toán để so sánh. Nên theo dõi các khoản chưa khớp ở các phương thức khác trước khi cân nhắc thay đổi.
- **Điều phải đánh đổi 1** · `ai`: Giữ cách thu quen thuộc tránh công chuyển đổi, nhưng vẫn cần theo dõi phí và các giao dịch chưa khớp.
- **Điều phải đánh đổi 2** · `ai`: Kịch bản cho tiền mặt chưa có cơ sở tính tiết kiệm phí hoặc lợi ích vốn; không nên coi doanh số giả định là lợi ích đã đạt.
- **Câu hỏi cho chủ cửa hàng 1** · `ai`: Chủ cửa hàng ưu tiên giảm phí, tiền về nhanh hay giảm công đối chiếu?
- **Câu hỏi cho chủ cửa hàng 2** · `ai`: Có thể cung cấp bảng kê mẫu kèm mã đơn và trạng thái các giao dịch chưa khớp để kiểm tra không?
- **Câu hỏi cho chủ cửa hàng 3** · `ai`: Khách có sẵn sàng dùng QR thay tiền mặt hoặc ví khi thanh toán tại cửa hàng không?
- **Ghi chú VPBank** · `ai`: So sánh gần nhất hiện có là MerchantQR với MoMo, không phải với tiền mặt; chưa chứng minh hai cách thu tương đương. Phí VPBank chưa được xác minh. VPBank chỉ đáng cân nhắc hơn nếu khách chấp nhận, bảng kê có mã đối chiếu ổn định và tổng phí, thời gian tiền về cùng công tích hợp đáp ứng mục tiêu cửa hàng.

## Prevention & Improvement · MCH-018 / WEB

`process_change` · `ai/completed` · Đối chiếu VPBank: EcomPay.

- **Lý do** · `ai`: Nên kiểm tra và đối chiếu định kỳ trước khi cân nhắc đổi nhà cung cấp: ONEPAY khớp 6/8 đơn thẻ, có 2 đơn nhận tiền một phần và 70.000 đồng chênh thiếu chưa rõ tuổi. Mẫu còn nhỏ, mục tiêu của chủ cửa hàng chưa rõ và EcomPay chưa đủ thông tin để so sánh, nên chưa có cơ sở chọn chuyển đổi.
- **Điều phải đánh đổi 1** · `ai`: Đối chiếu mã đơn với giao dịch và bảng quyết toán có thể làm rõ chênh lệch, nhưng cần nhân viên rà các dòng thiếu mã.
- **Điều phải đánh đổi 2** · `ai`: Ưu tiên kiểm tra giao dịch thu trùng hoặc cần hoàn cho khách; khoản chênh thiếu chưa được xác minh không đồng nghĩa tiền đã mất.
- **Điều phải đánh đổi 3** · `ai`: Kịch bản cơ sở giả định tiền về nhanh hơn và phí giảm, nhưng chưa tính chi phí chuyển đổi; đây không phải khoản tiết kiệm đã đạt hay báo giá nhà cung cấp.
- **Câu hỏi cho chủ cửa hàng 1** · `ai`: Ưu tiên của cửa hàng là giảm phí, tiền về nhanh hơn hay giảm công đối chiếu?
- **Câu hỏi cho chủ cửa hàng 2** · `ai`: Bảng kê ONEPAY và dữ liệu đơn hàng có cùng mã tham chiếu ổn định để đối chiếu không?
- **Câu hỏi cho chủ cửa hàng 3** · `ai`: Có giao dịch thu trùng hoặc khoản nào cần hoàn cho khách đang chờ xử lý không?
- **Câu hỏi cho chủ cửa hàng 4** · `ai`: Cửa hàng có thể lấy bảng kê mẫu và báo giá đầy đủ của VPBank để so sánh không?
- **Ghi chú VPBank** · `ai`: EcomPay là phương án gần nhất để so với thu thẻ qua ONEPAY, nhưng chưa đủ dữ liệu về điều kiện, thời gian tiền về và mã đối chiếu để xếp hạng. Phí VPBank chưa được xác minh. VPBank chỉ đáng ưu tiên nếu báo giá và bảng kê mẫu được xác thực, khách thanh toán thuận tiện và tổng lợi ích sau công tích hợp phù hợp mục tiêu cửa hàng hơn.

## Prevention & Improvement · MCH-011 / SHOPEE

`process_change` · `ai/completed` · Đối chiếu VPBank: EcomPay.

- **Lý do** · `ai`: Nên kiểm tra khả năng đối chiếu định kỳ theo mã đơn trước khi cân nhắc đổi kênh. Trong mẫu Shopee, 8/11 đơn đã khớp và còn khoản thiếu 15.000 đồng chưa rõ tuổi; chưa đủ cơ sở coi tiền đang chờ về là mất. EcomPay phục vụ thanh toán trên web riêng, không thay cơ chế giữ tiền của sàn. Mục tiêu của chủ cửa hàng chưa được xác nhận.
- **Điều phải đánh đổi 1** · `ai`: Đối chiếu mã đơn, giao dịch thu và dòng quyết toán cần nhân viên duy trì danh sách kiểm tra và xử lý dòng thiếu mã.
- **Điều phải đánh đổi 2** · `ai`: Ưu tiên kiểm tra các đơn có thể cần hoàn tiền cho khách trước khi xử lý khoản lệch hoặc cân nhắc tiết kiệm phí.
- **Điều phải đánh đổi 3** · `ai`: Nếu thử quy trình, cần kiểm tra bảng kê mẫu có mã đơn ổn định; chưa thể coi giả định giảm phí hay tiền về nhanh hơn là kết quả đã đạt.
- **Câu hỏi cho chủ cửa hàng 1** · `ai`: Ưu tiên chính của cửa hàng là giảm lệch đối chiếu, giảm phí hay nhận tiền sớm hơn?
- **Câu hỏi cho chủ cửa hàng 2** · `ai`: Cửa hàng có thể xuất bảng kê Shopee và giao dịch thu có cùng mã đơn ổn định để kiểm tra thử không?
- **Câu hỏi cho chủ cửa hàng 3** · `ai`: Có đơn nào đang chờ hoàn tiền cho khách hoặc cần ưu tiên rà soát không?
- **Ghi chú VPBank** · `ai`: EcomPay là so sánh gần nhất nhưng dành cho thanh toán trên web riêng, không thay cơ chế giữ tiền và bảo vệ đơn của Shopee. Phí VPBank chưa được xác minh. VPBank chỉ đáng cân nhắc cho giao dịch riêng nếu khách chấp nhận, có mã đối chiếu phù hợp và điều kiện, tổng chi phí, thời gian tiền về cùng công tích hợp đáp ứng mục tiêu cửa hàng.

## Prevention & Improvement · MCH-011 / TIKTOK

`process_change` · `ai/completed` · Đối chiếu VPBank: EcomPay.

- **Lý do** · `fallback` (labels_in_transit_as_loss): Đối chiếu định kỳ mã đơn, giao dịch thu và dòng quyết toán. Nhân viên cần duy trì danh sách kiểm tra và rà soát các dòng chưa khớp.
- **Điều phải đánh đổi 1** · `ai`: Đối chiếu định kỳ cần nhân viên duy trì danh sách và xử lý dòng thiếu mã; trước hết cần kiểm tra bản xuất có mã đơn ổn định hay không.
- **Điều phải đánh đổi 2** · `ai`: Khoản thu dư 797.240 đồng có tuổi chưa xác định cần được kiểm tra nguồn gốc; ưu tiên xác định nghĩa vụ hoàn khách trước khi sử dụng tiền.
- **Điều phải đánh đổi 3** · `ai`: Kịch bản cơ sở giả định tiền về nhanh hơn một ngày và phí giảm, nhưng không phải báo giá hay khoản tiết kiệm đã đạt; chưa tính phí cố định và chi phí chuyển đổi.
- **Câu hỏi cho chủ cửa hàng 1** · `ai`: Chủ cửa hàng ưu tiên giảm phí, nhận tiền sớm hay giảm công đối chiếu?
- **Câu hỏi cho chủ cửa hàng 2** · `ai`: Có thể lấy bản xuất mẫu từ TikTok và tài khoản nhận tiền để kiểm tra mã đơn xuyên suốt không?
- **Câu hỏi cho chủ cửa hàng 3** · `ai`: Khoản thu dư và đơn nhận một phần có liên quan đến hoàn khách hoặc thu trùng không?
- **Ghi chú VPBank** · `ai`: EcomPay phù hợp thanh toán trên web riêng, không thay trực tiếp cơ chế giữ tiền và bảo vệ đơn của TikTok. Phí VPBank chưa được xác minh. VPBank chỉ đáng cân nhắc hơn cho giao dịch riêng nếu khách chấp nhận, mã đối chiếu dùng được và tổng phí, thời gian tiền về cùng công tích hợp đáp ứng mục tiêu cửa hàng.

## Prevention & Improvement · MCH-011 / WEB

`process_change` · `ai/completed` · Đối chiếu VPBank: EcomPay.

- **Lý do** · `ai`: Nên kiểm tra đối chiếu định kỳ trước khi tính chuyện đổi kênh. MoMo đã khớp 7/7 đơn nhưng có 2/7 đơn ngoại lệ; mẫu còn nhỏ. Ưu tiên rà khoản thu dư VNPAY có thể cần hoàn khách, rồi truy khoản J&T chưa khớp. Chưa có mục tiêu chủ cửa hàng hay điều kiện VPBank được xác minh để kết luận nên chuyển.
- **Điều phải đánh đổi 1** · `ai`: Đối chiếu mã đơn, giao dịch và quyết toán cần người rà các dòng thiếu mã; trước hết cần kiểm tra dữ liệu hiện tại có đủ mã ổn định không.
- **Điều phải đánh đổi 2** · `ai`: VNPAY ghi nhận thu dư 922.807 đồng, chưa rõ tuổi khoản lệch; cần xác minh có thu trùng và nghĩa vụ hoàn khách trước khi xử lý số tiền.
- **Điều phải đánh đổi 3** · `fallback` (ungrounded_number): Nhân viên cần duy trì danh sách kiểm tra và rà soát các dòng chưa khớp.
- **Điều phải đánh đổi 4** · `ai`: Kịch bản MoMo giả định tiền về nhanh hơn một ngày và phí giảm, chưa tính phí cố định hay chuyển đổi; đó không phải tiết kiệm đã đạt hoặc báo giá.
- **Câu hỏi cho chủ cửa hàng 1** · `ai`: Ưu tiên chính của cửa hàng là giảm phí, tiền về nhanh hơn hay giảm công đối chiếu?
- **Câu hỏi cho chủ cửa hàng 2** · `ai`: Có thể cung cấp mẫu bảng kê và mã đơn liên kết giao dịch với quyết toán của MoMo, VNPAY và J&T không?
- **Câu hỏi cho chủ cửa hàng 3** · `ai`: Khoản VNPAY thu dư đã được kiểm tra thu trùng và nhu cầu hoàn khách chưa?
- **Câu hỏi cho chủ cửa hàng 4** · `ai`: Ai có thể phụ trách rà soát định kỳ và xử lý các dòng chưa khớp?
- **Ghi chú VPBank** · `ai`: EcomPay là phương án gần nhất để so sánh với MoMo trên web, nhưng chưa đủ bằng chứng về kỳ chuyển tiền, điều kiện đăng ký và bảng kê để xếp hạng. Phí VPBank chưa được xác minh. VPBank chỉ đáng ưu tiên nếu khách chấp nhận, mã đơn đối chiếu được trên bảng kê mẫu và tổng chi phí, tốc độ cùng công tích hợp đáp ứng mục tiêu cửa hàng tốt hơn.

## Chẩn đoán đối chiếu

- Recovery v2: runner hoàn thành nhưng trả `gap:cod_shipments:SHP-000003:remitted_at` và `gap:cod_shipments:SHP-000055:remitted_at` khi tập gap rỗng, làm validator trả `recovery_validation_failed`. v3 không dùng khóa gap do model tự tạo để quyết định tính hợp lệ của lựa chọn. `ORD-00784` chỉ là ca chẩn đoán cũ; `ORD-00655` là tình huống demo thứ tư.
- Lượt kiểm tra trước sửa: `8/11 đơn` của Shopee khớp đúng 8 dòng trên 11 đơn nhưng bị nhầm là ngày; hiện so cặp tử/mẫu với metric. Khẳng định tuổi quá 20 ngày của khoản thiếu WEB không có dữ kiện tuổi tương ứng đã cấp, nên không đưa vào tập dữ kiện.
