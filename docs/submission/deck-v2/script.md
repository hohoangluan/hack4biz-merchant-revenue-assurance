# Lời thuyết trình · Project Overview

Đội Mây Trắng Qua Đồi · Finora · Hack4Biz S1, vòng 2, chủ đề 2. Viết theo 10 slide trong `deck.src.html`, bản 19:24 ngày 22/12/2026.

**Tổng thời lượng: khoảng 8 phút 5 giây** ở tốc độ 160 từ mỗi phút, tính cả câu chuyển slide. Thời lượng tính sau khi đổi số ra chữ (931.000 thành "chín trăm ba mươi mốt nghìn").

**Đề không quy định thời lượng nói.** Đề chỉ giới hạn slide ở 10 trang và phim ở 3 đến 5 phút. Vòng 2 không thuyết trình trực tiếp, giám khảo đọc slide và xem phim. Bản này dùng để tập, để ghi vào phần ghi chú của PowerPoint và để chuẩn bị nếu vào Hackathon.

| Slide | Thời lượng | Người nói |
|---|---|---|
| 1 · Finora | 46 giây | |
| 2 · The Problem & Merchant Needs | 45 giây | |
| 3 · Competitive Analysis | 34 giây | |
| 4 · Introducing Finora | 52 giây | |
| 5 · Business Workflow | 40 giây | |
| 6 · System Architecture | 72 giây | |
| 7 · Sequence Diagram | 40 giây | |
| 8 · Value for Merchants | 48 giây | |
| 9 · Value for VPBank | 37 giây | |
| 10 · Business Case | 70 giây | |

**Nếu chỉ có 5 phút:** bỏ slide 3, còn slide 2, 8 và 9 chỉ đọc dòng thông điệp.

**Ba nhãn khi nói số.** Luôn nói kèm nhãn, để giám khảo không hiểu nhầm giả định là số đo.

- **Giả định của nhóm:** mọi số tiền và tỷ lệ ở slide 9 và 10, giờ tiết kiệm ở slide 8. Riêng 3 năm, chiết khấu 12%, tỷ lệ áp dụng 20/50/80% và 6 giờ mỗi tuần là số của đề.
- **Dữ liệu mô phỏng:** bốn đơn hàng và hai cửa hàng lấy từ gói của ban tổ chức. Các ca 14/15 và 12/12 do nhóm tự viết.
- **Nguồn bên ngoài:** 42%, 53% và 47% ở slide 2, từ khảo sát 80 doanh nghiệp.

## Yêu cầu của đề và slide trả lời

Theo mục 8, dòng 1 (Project Overview) và mục 8.2 của đề.

| Yêu cầu | Slide | Đánh giá |
|---|---|---|
| Tệp .pptx, tối đa 10 slide | Cả bộ | Đạt. `finora-project-overview.pptx` xuất từ bản HTML này, đủ 10 slide, có lời nói trong ghi chú. Slide 6 chuyển cụm khi bấm. |
| Problem | 2 | Đạt. Gộp người dùng vào cùng slide. |
| Solution | 3, 4 | Đạt |
| Workflow | 5 | Đạt. Thấy rõ chỗ AI làm và chỗ người ký. |
| System architecture | 6 | Đạt. Luồng sáu bước, ranh giới hệ thống, bên ngoài, và chỗ đặt từng kiểm soát bảo mật. Nơi triển khai, năng lực và chi phí AI nằm ở câu hỏi 4, 5, 6. |
| Sequence Diagram: người dùng, ứng dụng, AI, quy tắc, dữ liệu, hệ thống mô phỏng | 7 | Đạt. Đủ sáu nhóm, luồng chung 18 bước chính cho mọi hồ sơ, từ nạp dữ liệu tới khi xem kết quả. Bản chi tiết có lời gọi API ở [bộ sơ đồ](../diagrams/index.html). |
| Business value | 8, 9 | Đạt. Chưa nêu quy mô: VPBank có khoảng 200.000 khách SME (BRD §1.1). |
| CapEx | 9, 10 | Đạt. Chia bốn khoản ở slide 9, tổng 744 triệu và 789 triệu của kế hoạch tăng trưởng (BRD Bảng 97). |
| OpEx | 9, 10 | Đạt. Slide 9 chia ba nhóm theo từng kịch bản. So các nơi triển khai nằm ở câu hỏi 4 và [tài liệu riêng](../../quality/deployment-capex-opex.md). |
| Lợi ích kỳ vọng | 8, 9, 10 | Đạt phần giờ công, số dư và phí dịch vụ. **Yếu ở tiền thu hồi:** đề lấy đây làm ví dụ, mô hình cố ý không tính (BRD §11.3), nhưng slide không nói lý do. |
| ROI ba kịch bản low, base, high | 10 | Đạt. Có thêm NPV và thời gian hoàn vốn. |
| 8.2 gói trong 1 đến 2 slide | 9, 10 | Đạt |
| Tham số Phụ lục B | 10 | Đạt. 1.760 giờ mỗi người mỗi năm chỉ có trong BRD. |

## Lời nói từng slide

### Slide 1 · Finora

**Thời lượng:** 46 giây

**Thông điệp:** Sao kê khớp chưa chắc đã đúng.

> Kính chào ban giám khảo. Chúng em xin bắt đầu bằng một đơn hàng 931.000 đồng. Khách thanh toán xong, ba phút sau lại bị trừ tiền thêm lần nữa. Cổng thanh toán chuyển cả hai khoản về cửa hàng. Kế toán mở sao kê, số tiền khớp đến từng đồng. Ai cũng nghĩ là đã xong. Nhưng cửa hàng đang giữ 931.000 đồng của khách. Đơn này nằm trong dữ liệu mô phỏng của ban tổ chức. Finora được làm ra để tìm những khoản như vậy. Chúng em là đội Mây Trắng Qua Đồi.

**Chuyển sang slide 2:** "Người phải phát hiện ra chuyện đó thường là kế toán."

**Chỉ vào:** không chỉ gì trong lúc kể. Thẻ bên phải đang hiện một đơn khác, 418.460 đồng. Nếu bị hỏi, nói đơn đó sẽ có ở slide 4.

### Slide 2 · The Problem & Merchant Needs

**Thời lượng:** 45 giây

**Thông điệp:** Cùng là "chưa thấy tiền", nhưng có đơn phải chờ, có đơn phải đòi, có đơn phải hoàn.

> Một dòng tiền về có thể gộp nhiều đơn, mà mỗi bên lại trừ phí một kiểu. Cùng là chưa thấy tiền, có đơn chỉ cần chờ, có đơn phải đòi, có đơn lại phải hoàn cho khách. Làm nhầm là đòi sai người. Trong một khảo sát 80 doanh nghiệp nhỏ và vừa, 42% khó đối chiếu doanh thu Shopee và TikTok. Mẫu này chưa đại diện cho cả thị trường. Người gánh việc đó là Mai, kế toán. Khoa kiểm lại khi khóa sổ, Hà là chủ và là người quyết định. Ba nhân vật do nhóm dựng.

**Chuyển sang slide 3:** "Các phần mềm hiện nay đã giúp được đến đâu?"

**Chỉ vào:** ô đen "Bank statement" ở giữa, rồi năm nhánh bên phải. Sau đó chỉ 42%, cuối cùng là thẻ Mai ở hàng dưới.

### Slide 3 · Competitive Analysis

**Thời lượng:** 34 giây

**Thông điệp:** Công cụ hiện có ghép được tiền. Finora theo tiếp khoản lệch cho đến khi có chứng từ là đã xong.

> Phần ghép đơn với tiền, Haravan, Sapo, Nhanh.vn hay MISA đã có công cụ. Nếu vậy là đủ thì cửa hàng chưa cần Finora. Finora lo phần sau đó: vì sao lệch, ai duyệt cách xử lý, và khi nào mới coi là xong. Nhóm chưa thấy phần này trong tài liệu công khai đã đọc, nhưng không khẳng định là họ không có. Finora dùng kèm chứ không thay các phần mềm đó.

**Chuyển sang slide 4:** "Chúng em xin cho xem bốn đơn cụ thể."

**Chỉ vào:** hàng "Sales and accounting software", rồi hàng đen "Finora", cột 3 và 4. Không đọc bảng phía dưới.

### Slide 4 · Introducing Finora

**Thời lượng:** 52 giây

**Thông điệp:** Bốn đơn, bốn cách xử lý, và có đơn không nên đòi.

> Đây là màn hình thật của sản phẩm, chạy trên dữ liệu mô phỏng. Hãng J&T đã thu hộ, trừ phí còn 418.460 đồng. Tiền quá hạn từ giữa tháng 9 mà chưa thấy về, nên cần hỏi J&T đúng số đó. Bên phải là đơn 931.000 đồng lúc nãy. Đây là tiền của khách nên xếp đầu tiên, và cần hai người ký. Đơn thứ ba bị sàn phạt 15.000 đồng, nhưng còn thiếu giấy tờ, nên Finora chỉ xin chứng từ, chưa đòi đồng nào. Đơn cuối còn trong hạn, chỉ cần kiểm lại ngày 4 tháng 12.

**Chuyển sang slide 5:** "Để ra được bốn câu trả lời đó, công việc đi qua bốn bước."

**Chỉ vào:** dãy phép tính 436,000 − 17,540 = 418,460 khi nói "trừ phí". Sau đó chỉ lần lượt bốn thẻ bên phải từ trên xuống.

### Slide 5 · Business Workflow

**Thời lượng:** 40 giây

**Thông điệp:** Người xác nhận và ký. Hồ sơ chỉ đóng khi có chứng từ mới.

> Bước một, quy tắc ghép chứng từ, tính số tiền và ngày phải nhận. Bước hai, AI tìm nguyên nhân và giấy tờ còn thiếu, rồi Mai xác nhận hoặc bác bỏ. Bước ba, AI soạn đề nghị, Mai ký. Trên một triệu đồng, hoặc có sửa sổ, thì cần thêm người thứ hai. Bước bốn, doanh nghiệp tự thực hiện ở bên ngoài. Finora không chuyển tiền, không ghi sổ. Ký rồi cũng chưa phải là xong. Phải có chứng từ mới thì hồ sơ mới đóng.

**Chuyển sang slide 6:** "Hệ thống bên dưới cũng chia việc đúng như vậy."

**Chỉ vào:** đi theo số 1, 2, 3, 4. Màu xanh đậm là người, màu tím là AI. Dừng ở ô "Close only when proof arrives".

### Slide 6 · System Architecture

**Thời lượng:** 72 giây

**Thông điệp:** Quy tắc tính tiền, AI đọc chứng từ, con người quyết định. Dữ liệu được bảo vệ ở từng bước.

> Đây là toàn bộ hệ thống, đánh số theo đường đi của một hồ sơ. Chỉ lõi đối soát được xác lập số tiền. Hai trợ lý AI không sửa được số đó. Câu trả lời của AI phải qua quy tắc, rồi qua một mô hình khác chấm rủi ro. Không đạt thì chưa ký được. Hệ thống có các vòng phản hồi. Đến hạn hoặc có chứng từ mới thì kiểm lại hồ sơ. Bài học kế toán đã xác nhận giúp điều tra ca sau. Lỗi lặp lại thì chủ được đề nghị sửa quy trình hoặc đổi kênh. Về bảo mật, nhóm đối chiếu với ISO 27001 bản 2022, chuẩn VPBank đang duy trì. Thông tin người mua được che trước khi gửi cho AI. Nhật ký bị sửa là lộ ngay. Bản sao lưu được mã hóa. AI thêm được gì? Trong 15 ca khó mà quy tắc không giải được, AI giải được 14, sau khi nhóm chỉnh. Đây là ca nhóm tự viết, chưa phải dữ liệu thật.

**Chuyển sang slide 7:** "Xem một hồ sơ đi qua hệ thống đó."

**Chỉ vào:** mỗi lần bấm sáng một cụm, bấm 6 lần là hết: 1–3 dữ liệu, 4–6 đối soát, 7–9 điều tra, 10–13 quyết định, 14–15 theo dõi, A–D cải tiến kênh. Bản HTML còn bấm được nút trên đầu slide để nhảy tới một cụm. Dừng lại ở khung "AI Output Validation" nằm giữa AI và người duyệt. Bấm lần nữa sau cụm cuối mới sang slide 7.

### Slide 7 · Sequence Diagram

**Thời lượng:** 40 giây

**Thông điệp:** Ứng dụng gọi AI. AI không ký, không chuyển tiền, không ghi dữ liệu.

> Sơ đồ này dùng cho mọi hồ sơ. Lấy đơn 931.000 đồng ở đầu bài làm ví dụ. Quy tắc tính số tiền và khóa lại. AI chỉ nhận hồ sơ đã che, trả về nguyên nhân kèm chứng từ. Câu trả lời phải qua bước kiểm. Mai xác nhận xong, AI mới soạn đề nghị hoàn. Mai ký, rồi Hà ký, vì đơn này có sửa sổ. Bàn giao cho đối tác là mô phỏng. Khi có chứng từ hoàn, quy tắc kiểm lại rồi mới đóng hồ sơ. Nếu bị từ chối, hồ sơ mở lại. Mai thấy kết quả trên màn hình.

**Chuyển sang slide 8:** "Với cửa hàng, những việc này đổi ra được bao nhiêu?"

**Chỉ vào:** ba phần Find, Decide, Close từ trên xuống. Dừng ở ô đỏ (không đạt thì khóa ký) và khung "opt" (người ký thứ hai). Kết thúc ở bước 18, "Show result".

### Slide 8 · Value for Merchants

**Thời lượng:** 48 giây

**Thông điệp:** Cửa hàng được thêm giờ làm việc và biết khi nào mới nên đổi kênh thu tiền.

> Theo giả định của nhóm, gói miễn phí giúp mỗi cửa hàng có lại khoảng 17 giờ một năm, tương đương 1,73 triệu đồng. Trả thêm tiền cho gói có AI thì lợi thêm 252.000 đồng một năm. Số này nhỏ và chưa được chứng minh. Finora cũng cho chủ biết nên giữ hay đổi kênh. Với cửa hàng Góc Bếp, lời khuyên là giữ website và tìm khoản thu hộ quá hạn trước. Chỉ đổi sang EcomPay của VPBank nếu phí thấp hơn mức đang trả và tiền về không chậm hơn. Hiện nhóm chưa có báo giá của VPBank.

**Chuyển sang slide 9:** "Nếu không cố bán dịch vụ của mình, VPBank được gì?"

**Chỉ vào:** ba số ở dải đen, rồi thẻ Góc Bếp bên phải. Khi nói "mức đang trả", chỉ vào 44,717 ở dòng "Switch to VPBank EcomPay if".

### Slide 9 · Value for VPBank

**Thời lượng:** 37 giây

**Thông điệp:** Đổi phí lấy dòng tiền. Lợi ích lớn nhất của ngân hàng là số dư.

> Vốn đầu tư là 744 triệu đồng, gồm nguyên mẫu, hoàn thiện sản phẩm, bảo mật và nghiệm thu. Ba kịch bản khác nhau ở số doanh nghiệp, tỷ lệ chuyển tiền về VPBank và số dư tăng thêm. Phần lớn lợi ích đến từ số dư, không phải phí. Vì vậy kế hoạch tăng trưởng đổi phí lấy dòng tiền: nhận tiền về VPBank thì dùng AI miễn phí. Mỗi cửa hàng khi đó mang lại khoảng 504.000 đồng một năm, tốn khoảng 71.000 đồng để phục vụ.

**Chuyển sang slide 10:** "Nhân lên ba năm, bài toán trông như thế này."

**Chỉ vào:** số 744 ở thẻ CapEx, dòng "Move payouts to VPBank", cột xanh "Growth plan", rồi số 503,604.

### Slide 10 · Business Case

**Thời lượng:** 70 giây

**Thông điệp:** Kế hoạch tăng trưởng đưa ROI từ 17,1% lên 39,1%, nhưng chỉ xin 180 triệu đồng để thử trước.

> Khởi đầu cần CapEx 744 triệu đồng, OpEx khoảng 2,6 tỷ trong ba năm, ROI 17,1%. Kế hoạch tăng trưởng làm ba việc: chỉ gọi AI khi quy tắc chưa đủ, tặng AI cho cửa hàng nhận tiền về VPBank, và mở từ 50 lên 100 đơn vị kế toán. ROI lên 39,1%, NPV hơn một tỷ đồng, hoàn vốn sau 24 tháng. Chỉ ký được nửa số đơn vị kế toán, hoặc số dư thấp hơn một phần năm, kế hoạch vẫn dương. Đây là giả định. Vì vậy chúng em chỉ xin 180 triệu đồng để thử với 12 doanh nghiệp trong 8 tuần. Thời gian xử lý phải giảm ít nhất 20% và không có lỗi an toàn. Kịch bản thấp chỉ giảm 10%, nên sẽ dừng ở đây và mất tối đa 180 triệu. Với đơn 931.000 đồng lúc đầu, sao kê đã khớp mà khách vẫn mất tiền. Finora giúp kế toán thấy điều đó và đưa đến đúng người ký. Chúng em xin cảm ơn.

**Câu kết:** không có slide sau. Dừng lại, chờ câu hỏi.

**Chỉ vào:** cột xanh "Growth plan", dòng ROI và NPV, bốn số dương ở thẻ đen bên phải, rồi dải xanh "Approve VND 180M". Nếu giám khảo hỏi kịch bản thấp, chỉ vào bảng nhỏ Low, Base, High.

## Câu hỏi giám khảo dễ hỏi

### 1. Đã có quy tắc rồi, sao còn cần AI?

> Quy tắc đủ dùng khi số tiền và mã đơn khớp rõ. Nó dừng khi thông tin nằm trong lời khách ghi, ví dụ khách viết "thanh toán 2 đơn hôm qua 07 và 09". Trên 15 ca như vậy do nhóm viết, quy tắc giải được 0, AI giải được 14. Nhưng ở việc chọn cách xử lý, AI chưa hơn quy tắc: 34 trên 34 ca đều chọn giống nhau.

Bằng chứng: [evaluation.md](../evaluation.md), [bộ ca khó](../../../datasets/hard-cases/README.md).

### 2. AI nói sai thì sao?

> AI không sửa được số tiền. Lời của AI phải qua quy tắc, rồi qua một mô hình khác chấm rủi ro, sau đó kế toán vẫn phải xác nhận nguyên nhân. Lớp kiểm này không hoàn hảo: ở phép thử cũ, nó bắt được 11 trên 12 câu sai cài sẵn, và AI chỉ tìm ra 1 trên 3 ca nguồn mâu thuẫn nhau. Vì vậy người ký là bắt buộc.

Bằng chứng: [evaluation.md](../evaluation.md), mục "Các phép đo trước đó"; [tổng quan hệ thống](../../finora-system-overview.md), mục 12.

### 3. Dữ liệu cá nhân của người mua được bảo vệ thế nào?

> Tên được thay bằng "Người A", "Người B". Số điện thoại, địa chỉ, số tài khoản bị bỏ trước khi gửi cho AI. Mỗi tài khoản chỉ mở được cửa hàng được giao, và mọi quyết định có nhật ký. Bản thi chạy trên dữ liệu mô phỏng. Trước khi dùng dữ liệu thật còn phải có đăng nhập thật nhiều lớp, mã hóa nơi lưu tệp, hợp đồng với bên cung cấp AI và hồ sơ đánh giá tác động.

Nếu hỏi sâu, nói thẳng hai điểm yếu: bộ dò có thể sót tên lạ, và ảnh gửi đọc bằng OCR đám mây không được che. Tính năng OCR này tùy chọn, phải tắt với dữ liệu thật khi chưa có hợp đồng.

**Nếu hỏi "có dùng bảo mật của VPBank không?"**

> Hiện chưa kết nối, vì đây là bản thi. Nhưng nhóm thiết kế theo những gì VPBank đã công bố: chuẩn ISO 27001 bản 2022, đăng nhập tập trung CIAM, SmartOTP khi ký, và nền tảng AI riêng CAIP. Trong bản thi, nhật ký đã được niêm nên sửa là lộ, bản sao lưu đã mã hóa AES-256, và mọi thư viện được quét lỗ hổng. Khi triển khai, nhóm thay phần nối, không viết lại hệ thống.

Bằng chứng: [an toàn thông tin](../../quality/security.md), mục "Khớp với hệ thống VPBank đang dùng"; [điều khoản dữ liệu AI](../../legal/ai-data-terms.md); BRD §9.6; [tổng quan hệ thống](../../finora-system-overview.md), mục 11, 12 và 16.

### 4. Triển khai ở đâu? Sao không đưa thẳng lên cloud nước ngoài như AWS?

> Luật không cấm. Thông tư 09/2020 của Ngân hàng Nhà nước cho dùng điện toán đám mây kèm điều kiện: đánh giá rủi ro, chọn nhà cung cấp theo Điều 34, hợp đồng theo Điều 35. Nhưng nếu dữ liệu cá nhân ra nước ngoài thì phải lập thêm hồ sơ đánh giá tác động theo Luật 91/2025. Vì vậy nhóm chọn mặc định đặt trong nước, và đã so 18 phương án. Đặt trên nền tảng sẵn có của VPBank: CapEx 744 triệu đồng, OpEx ba năm 2.585 triệu, NPV cơ sở dương 189,5 triệu, ROI 17,1%. Cloud trong nước cỡ gọn: NPV dương 95,2 triệu. Tự thuê AWS Singapore cùng cỡ: NPV âm 159,5 triệu. VPBank đã có 28 ứng dụng trên AWS, nên nếu ngân hàng cho dùng chung môi trường đó thì tính như phương án đầu. Muốn ROI cao hơn thì đổi phí lấy dòng tiền: tặng AI cho cửa hàng nhận tiền về VPBank và mở tới 100 đơn vị kế toán, ROI cơ sở lên 39,1%. Các con số này là giả định, kịch bản thấp vẫn lỗ.

Nói rõ thêm: bản thi hiện chạy trên một máy và có gọi mô hình AI đặt ngoài hệ thống, nên chỉ dùng dữ liệu mô phỏng.

Bằng chứng: BRD §9.6.4; [điều khoản dữ liệu AI](../../legal/ai-data-terms.md), mục "Việc pháp lý trước khi dùng dữ liệu thật". Phép so 18 cách triển khai: [deployment-capex-opex.md](../../quality/deployment-capex-opex.md).

### 5. Hệ thống xử lý được bao nhiêu đơn? Chất lượng ra sao?

> Phần tính tiền chạy bằng quy tắc, đo được 12.000 đơn của 200 cửa hàng trong 51,5 giây, dùng một nhân của một laptop. 50 người gọi cùng lúc không có lời gọi nào lỗi. AI không chạy trên mọi đơn, chỉ chạy trên hồ sơ cần điều tra, trung vị khoảng 21 giây để điều tra và 18 giây để soạn đề nghị, đo trên bốn đơn của đề. Về chất lượng, cả 2.400 đơn đều có kết quả, và 50 trên 50 đơn mẫu của ban tổ chức khớp số tiền và ngày.

Trong 2.400 đơn có 82 đơn chưa thể dự báo, hệ thống ghi rõ lý do. Bộ mẫu 50 đơn chưa kiểm nguyên nhân lệch.

Bằng chứng: BRD §11.1, D.2 và D.3; [evaluation.md](../evaluation.md).

### 6. Chi phí AI bao nhiêu? Có dùng mô hình rẻ cho việc dễ không?

> Phần tính tiền, tra hợp đồng và khuyến nghị kênh không gọi AI, nên không tốn phí mô hình. Hồ sơ có AI tốn khoảng 500 đồng, thấp hơn mức 1.000 đồng nhóm dành trong bài toán tài chính. Nhóm đã thử bốn mô hình trên 23 ca khó. Mô hình rẻ nhất trong nhóm GPT chỉ tốn 78 đồng, làm đúng cả bốn đơn demo, nhưng không giải được ca khó nào. Nên nhóm đề xuất: hồ sơ thường dùng mô hình rẻ, tiền chưa nối được với đơn mới dùng mô hình mạnh. Cách này còn khoảng 175 đồng một hồ sơ nếu 80% là hồ sơ thường. Bản thi hiện vẫn dùng một mô hình.

Bằng chứng: [so sánh mô hình](../../quality/model-tiers.md); BRD §11.3 và Bảng 97; [mô hình tài chính](../financial-model.xlsx), trang Unit economics; [prompt-engineering.md](../prompt-engineering.md), mục "Model và tham số".

### 7. Kịch bản thấp lỗ gần 2 tỷ. Sao vẫn nên làm?

> Con số đó là khi vẫn cố triển khai hết ba năm. Kịch bản thấp chỉ giảm 10% công, trong khi đợt thử đòi ít nhất 20%, nên sẽ dừng ngay sau đợt thử. Khi đó mất 180 triệu đồng, trong đó 135 triệu là nguyên mẫu. Không chi tiếp 654 triệu.

Bằng chứng: BRD §11.5.3, §11.7 và Bảng 101.

### 8. Vì sao VPBank nên làm việc này?

> VPBank có khoảng 200.000 khách doanh nghiệp nhỏ và vừa, và có sẵn NEOBiz để đưa Finora đến họ. Khi đối soát dễ hơn nhờ tiền về VPBank, khách có lý do dùng VPBank làm tài khoản chính. Ở kịch bản cơ sở, mỗi khách đang dùng mang lại khoảng 402.000 đồng một năm sau chi phí phục vụ. Đây là giả định của nhóm, đợt thử sẽ kiểm.

Bằng chứng: BRD §1.1, §1.7.2 và Bảng 68.

### 9. Lấy đâu ra 5.500 doanh nghiệp?

> Nhóm giả định 3.000 từ khách sẵn có của VPBank và 2.500 từ các công ty dịch vụ kế toán. Phần đối tác này chưa ký với ai. Nếu chỉ có khách sẵn có, NPV cơ sở âm khoảng 644 triệu đồng, nên tìm đối tác là điều kiện, không phải phần thêm.

Bằng chứng: BRD Bảng 96 và 101; [mô hình tài chính](../financial-model.xlsx), trang Scenarios.

### 10. Con số 14/15 có đáng tin không khi nhóm tự ra đề?

> Nó cho thấy AI làm được loại việc mà quy tắc bỏ ngỏ. Nó không cho biết AI đúng bao nhiêu phần trăm ngoài thực tế. Nhóm tự viết ca, đã sửa hệ thống sau khi thấy lỗi, và chưa có kế toán thật tham gia. Bước tiếp theo là chấm mù trong đợt thử 8 tuần.

Bằng chứng: [bộ ca khó](../../../datasets/hard-cases/README.md), mục "Đọc kết quả cho đúng"; BRD §11.6 và §11.7.

### 11. Finora có thiên vị VPBank khi khuyên đổi kênh không?

> Không. Cả hai cửa hàng trên slide đều được khuyên giữ kênh hiện tại. Finora luôn nêu phương án VPBank gần nhất, kèm mức phí mà VPBank phải thấp hơn. Khuyến nghị do quy tắc tính, không gọi AI, và chủ cửa hàng là người quyết định.

Bằng chứng: BRD §10.3 đến §10.5; [README](../../../README.md#hai-cửa-hàng-của-chủ-lê-hà).

### 12. Sao không để AI tự hoàn tiền cho nhanh?

> Đề yêu cầu AI chỉ đề xuất, và mọi việc phải có người duyệt có tên. Hoàn nhầm hoặc hoàn hai lần thì rất khó lấy lại tiền. Với đơn 931.000 đồng, Mai còn phải kiểm xem có lệnh hoàn nào đang chờ không rồi mới ký.

Có thể nói thêm: Thông tư 53/2026/TT-NHNN, Điều 3, cũng nêu AI không thay thế thẩm quyền và trách nhiệm của con người.

Bằng chứng: đề, mục 6.4; BRD §9.3 và D.5; [Thông tư 53/2026/TT-NHNN](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/10/53-nhnn.signed.pdf).

## Chỗ lệch cần sửa

Kiểm ngày 22/12/2026. Các số tài chính trên slide 8, 9, 10 của bản HTML **khớp** với BRD chương 11, Phụ lục E và `financial-model.xlsx`. Cột "Growth plan" lấy từ BRD §11.5.3 và [growth-plans.md](../../quality/growth-plans.md).

**Phải sửa trước khi nộp**

1. **Đã sửa ngày 22/12/2026:** `finora-project-overview.pptx` nay xuất từ bản HTML, cùng số tài chính với BRD. Sửa slide thì chạy lại `build.py` rồi `export_pptx.py`.
2. **Ghi chú người nói** trong .pptx lấy từ file này. `notes.md` là bản cũ, không dùng nữa.
3. **Bản HTML không hiện ghi chú.** Bấm phím N thấy "No notes". `build.py` tìm chuỗi `/*NOTES*/[]`, còn `deck.src.html` chỉ có `const NOTES=[]`, nên lời nói không được chèn vào.

**Nên sửa**

4. **Slide 1 không khớp câu mở đầu.** Thẻ bên phải là đơn 418.460 đồng, lời mở đầu kể đơn 931.000 đồng. Nên đổi thẻ sang ORD-00373.
5. **Slide 8, mức so cho Denim Dust.** Slide so EcomPay với ví MoMo: 86.085 đồng trên 5.739.000 đồng. README và BRD §10.5 lại so với bốn giao dịch thẻ: 64.723 đồng trên 2.738.000 đồng. Số MoMo tính lại từ `payments.csv` là đúng, nhưng không có trong BRD dù slide ghi nguồn là BRD.
6. **Slide 8, tiền phải hoàn của Denim Dust.** Slide ghi 931.000 đồng ở kênh website. BRD D.8 ghi 1.854.000 đồng ở hai đơn, tính cả cửa hàng. Cả hai đều đúng, nên thêm chữ "kênh website, một đơn".
7. **Slide 3, nguồn của dòng VPBank + MISA.** Slide dẫn trang MISA ngày 21/04/2025 cho phần hồ sơ vay. Danh mục nguồn của BRD chỉ có trang MISA eShop ngày 29/06/2026.
8. **Đã sửa ngày 22/12/2026:** thời gian AI trong README, và hai thông tư ngân hàng trong BRD §9.6.4.

**Nên biết khi trả lời**

9. **Slide 10, khoản xin 180 triệu** gồm 135 triệu cho nguyên mẫu. Giám khảo có thể hỏi vì sao còn xin tiền cho thứ đã làm. BRD Bảng 97 ghi là "nguyên mẫu dùng lại", chưa giải thích ai đã trả. Đội cần thống nhất câu trả lời.
