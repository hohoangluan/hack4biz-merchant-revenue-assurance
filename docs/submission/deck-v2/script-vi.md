# Lời thuyết trình · Project Overview

Đội Mây Trắng Qua Đồi · Finora · Hack4Biz S1, vòng 2, chủ đề 2. Viết theo 10 slide trong `deck.src.html`, bản ngày 23/12/2026.

**Tổng thời lượng: khoảng 9 phút 46 giây** ở tốc độ 160 từ mỗi phút, tính cả câu chuyển slide. Thời lượng tính sau khi đổi số ra chữ (931.000 thành "chín trăm ba mươi mốt nghìn").

**Đề không quy định thời lượng nói.** Đề chỉ giới hạn slide ở 10 trang và phim ở 3 đến 5 phút. Vòng 2 không thuyết trình trực tiếp, giám khảo đọc slide và xem phim. Vì vậy slide có hai bản riêng, tiếng Anh và tiếng Việt, cùng nội dung và đọc một mình vẫn hiểu. Bản này dùng để tập, để ghi vào phần ghi chú của PowerPoint và để chuẩn bị nếu vào Hackathon.

| Slide | Thời lượng | Người nói |
|---|---|---|
| 1 · Finora | 44 giây | |
| 2 · The Problem & Merchant Needs | 50 giây | |
| 3 · Finora fills the gap. VPBank can win the payment flow. | 49 giây | |
| 4 · Business Workflow | 37 giây | |
| 5 · System Architecture | 60 giây | |
| 6 · One payment, two orders. Which one was paid? | 48 giây | |
| 7 · Best Investigation Agent for Your Shop | 85 giây | |
| 8 · Sequence Diagram | 49 giây | |
| 9 · Value for Merchants and VPBank | 65 giây | |
| 10 · Business Case | 99 giây | |

**Nếu chỉ có 5 phút:** giữ nguyên slide 6 và 7, rút các slide còn lại. Slide 1 còn khoảng 20 giây, slide 2 còn 25, slide 5 còn 20, slide 10 còn 50. Slide 3, 4, 8 và 9 chỉ đọc dòng thông điệp, mỗi slide khoảng 10 giây.

**Ba nhãn khi nói số.** Luôn nói kèm nhãn, để giám khảo không hiểu nhầm giả định là số đo.

- **Giả định của nhóm:** số tiền, tỷ lệ và giờ tiết kiệm ở slide 9 và 10, trừ số liệu của hai cửa hàng mẫu ở slide 9. Riêng 3 năm, chiết khấu 12%, tỷ lệ áp dụng 20/50/80% và 6 giờ mỗi tuần là số của đề.
- **Dữ liệu mô phỏng:** bốn đơn hàng và hai cửa hàng lấy từ gói của ban tổ chức. Slide 6 là một ca nhóm tự dựng, chạy AI thật năm lượt. 55/55 lượt nói ở slide 7 đo trên sáu chuyện đã công bố, nhóm dựng lại thành mười một hồ sơ giả lập. Nhóm cũng dùng chính bộ đó để sửa hệ thống, nên đây không phải phép thử mù và không phải kết quả trên hồ sơ thật.
- **Nguồn bên ngoài:** 42% và 53% ở slide 2, từ khảo sát 80 doanh nghiệp. Gần 60% từ trang hướng dẫn của MISA Store.

## Yêu cầu của đề và slide trả lời

Theo mục 8, dòng 1 (Project Overview) và mục 8.2 của đề.

| Yêu cầu | Slide | Đánh giá |
|---|---|---|
| Tệp .pptx, tối đa 10 slide | Cả bộ | Đủ 10 slide, có lời nói trong ghi chú. Slide 5 chuyển cụm khi bấm. |
| Problem | 2 | Gộp người dùng vào cùng slide. |
| Solution | 3, 6, 7 | Slide 3 nêu giá trị cho cửa hàng và VPBank, kèm dải so với các cặp hợp tác hiện có. Slide 6 cho thấy một ca quy tắc không chọn được đơn, còn Trợ lý điều tra chọn được, slide 7 là kiến trúc điều tra, điểm khác biệt chính. |
| Workflow | 4 | Thấy rõ chỗ AI làm và chỗ người ký. |
| System architecture | 5 | Luồng sáu bước, ranh giới hệ thống và chỗ đặt kiểm soát bảo mật. Nơi triển khai, năng lực và chi phí AI ở câu hỏi 4, 5, 6. |
| Sequence Diagram: người dùng, ứng dụng, AI, quy tắc, dữ liệu, hệ thống mô phỏng | 8 | Đủ sáu nhóm, 18 bước chính. Bản chi tiết có lời gọi API ở [bộ sơ đồ](../diagrams/index.html). |
| Business value | 9 | Có cả hai phía. Quy mô khoảng 200.000 khách SME của VPBank nằm ở BRD §1.1 và trang Inputs của mô hình tài chính. |
| CapEx, OpEx | 10 | CapEx chia bốn khoản, OpEx cơ sở chia ba nhóm, đủ ba kịch bản. So các nơi triển khai ở câu hỏi 4 và [tài liệu riêng](../../quality/deployment-capex-opex.md). |
| Lợi ích kỳ vọng | 9, 10 | Có giờ công, số dư và phí. Tiền thu hồi cố ý không tính, nêu ở BRD §11.3 và trang Scenarios của mô hình tài chính. |
| ROI ba kịch bản low, base, high | 10 | Có thêm NPV và thời gian hoàn vốn. |
| 8.2 gói trong 1 đến 2 slide | 9, 10 | Đạt |
| Tham số Phụ lục B | 10 | 1.760 giờ mỗi người mỗi năm nằm trong BRD và trang Inputs của mô hình tài chính. |

## Lời nói từng slide

### Slide 1 · Finora

**Thời lượng:** 44 giây

**Thông điệp:** Sao kê khớp chưa chắc đã đúng.

> Kính chào ban giám khảo. Chúng em xin bắt đầu bằng một đơn hàng 931.000 đồng. Khách thanh toán xong, ba phút sau lại bị trừ tiền thêm lần nữa. Cổng thanh toán chuyển cả hai khoản về cửa hàng. Kế toán mở sao kê, số tiền khớp đến từng đồng. Ai cũng nghĩ là đã xong. Nhưng cửa hàng đang giữ 931.000 đồng của khách. Đơn này nằm trong dữ liệu mô phỏng của ban tổ chức. Finora được làm ra để tìm những khoản như vậy. Chúng em là đội Mây Trắng Qua Đồi.

**Chuyển sang slide 2:** "Người phải phát hiện ra chuyện đó thường là kế toán."

**Chỉ vào:** thẻ bên phải, đúng đơn đang kể. Dừng ở 931.000 đồng.

### Slide 2 · The Problem & Merchant Needs

**Thời lượng:** 50 giây

**Thông điệp:** Cùng là một khoản lệch, nhưng có đơn phải chờ, có đơn phải đòi, có đơn phải hoàn.

> Một dòng tiền về có thể gộp nhiều đơn, mà mỗi bên lại trừ phí một kiểu. Cùng là một khoản lệch, có đơn chỉ cần chờ, có đơn phải đòi, có đơn lại phải hoàn cho khách. Làm nhầm là đòi sai người. Trong một khảo sát 80 doanh nghiệp nhỏ và vừa, 42% khó đối chiếu doanh thu Shopee và TikTok. Ngay cửa hàng của MISA cũng ghi gần 60% khoản khách chuyển chưa được tự động ghép vào đơn. Người gánh việc đó là Mai, kế toán. Khoa kiểm lại khi khóa sổ, Hà là chủ và là người quyết định.

**Chuyển sang slide 3:** "Tìm ra được những khoản đó thì VPBank được gì?"

**Chỉ vào:** ô đen "Bank statement" ở giữa, rồi năm nhánh bên phải. Sau đó chỉ thẻ đen "The situation today", cuối cùng là hàng Personas, bắt đầu từ Mai.

### Slide 3 · Finora fills the gap. VPBank can win the payment flow.

**Thời lượng:** 49 giây

**Thông điệp:** Finora lấp chỗ trống, VPBank có thể giành dòng tiền.

> Finora là trợ lý AI tìm tiền bán hàng đang kẹt, chỉ rõ đòi ai, hoàn ai, rồi theo đến khi tiền về. Cửa hàng nào cũng cần biết đơn đã trả tiền, việc này ai cũng làm được. Phần còn trống là đòi ai, hoàn ai và theo đến cùng. Finora chạy trên chính dịch vụ VPBank: NeoBiz nhận tiền sàn và COD, EcomPay và VietQR thu tiền khách. Lấp được chỗ đó thì VPBank có ba thứ. Một, kéo được cả tiền sàn, COD và cổng về. Hai, giữ số dư doanh nghiệp, vì tiền về VPBank thì AI miễn phí. Ba, yêu cầu tra soát đến ngân hàng đã đủ mã và chứng từ.

**Chỉ vào:** dải chanh trên cùng, hai hàng "Chưa thấy" của ba đối tác, rồi ba hàng VPBank được.

**Chuyển sang slide 4:** "Để làm được vậy mà tiền vẫn an toàn, công việc đi qua bốn bước."

### Slide 4 · Business Workflow

**Thời lượng:** 37 giây

**Thông điệp:** Người xác nhận và ký. Hồ sơ chỉ đóng khi có chứng từ mới.

> Bước một, quy tắc ghép chứng từ, tính số tiền và ngày phải nhận. Bước hai, AI tìm nguyên nhân và giấy tờ còn thiếu, rồi Mai xác nhận hoặc bác bỏ. Bước ba, AI soạn đề nghị, Mai ký. Trên một triệu đồng, hoặc có sửa sổ, thì cần thêm người thứ hai. Bước bốn, doanh nghiệp tự thực hiện ở bên ngoài. Finora không chuyển tiền, không ghi sổ. Ký rồi cũng chưa phải là xong. Phải có chứng từ mới thì hồ sơ mới đóng.

**Chuyển sang slide 5:** "Hệ thống bên dưới cũng chia việc đúng như vậy."

**Chỉ vào:** đi theo số 1, 2, 3, 4. Màu xanh đậm là người, màu tím là AI. Dừng ở ô "Close only on checked proof".

### Slide 5 · System Architecture

**Thời lượng:** 60 giây

**Thông điệp:** Quy tắc tính tiền, AI đọc chứng từ, con người quyết định. Dữ liệu được bảo vệ ở từng bước.

> Đây là toàn bộ hệ thống, đánh số theo đường đi của một hồ sơ. Chỉ lõi đối soát được xác lập số tiền. Hai trợ lý AI không sửa được số đó. Câu trả lời của AI phải qua quy tắc, rồi qua một mô hình khác chấm rủi ro. Không đạt thì chưa ký được. Hệ thống có các vòng phản hồi. Đến hạn hoặc có chứng từ mới thì kiểm lại hồ sơ. Bài học kế toán đã xác nhận giúp điều tra ca sau. Lỗi lặp lại thì chủ được đề nghị sửa quy trình hoặc đổi kênh. Về bảo mật, nhóm đối chiếu với ISO 27001 bản 2022, chuẩn VPBank đang duy trì. Thông tin người mua được che trước khi gửi cho AI. Nhật ký bị sửa thì kiểm lại là thấy. Bản sao lưu được mã hóa.

**Chuyển sang slide 6:** "Bước khó nhất là điều tra. Trước hết, xin nói về những chuyện làm kế toán bí."

**Chỉ vào:** mỗi lần bấm sáng một cụm, bấm 6 lần là hết: 1–3 dữ liệu, 4–6 đối soát, 7–9 điều tra, 10–13 quyết định, 14–15 theo dõi, A–D cải tiến kênh. Bản HTML còn bấm được nút trên đầu slide để nhảy tới một cụm. Dừng lại ở khung "AI Output Validation" nằm giữa AI và người duyệt. Bấm lần nữa sau cụm cuối mới sang slide 6.

### Slide 6 · One payment, two orders. Which one was paid?

**Thời lượng:** 48 giây

**Thông điệp:** Số tiền và giờ không trả lời được. Lời khách ghi thì trả lời được, và Trợ lý điều tra đọc được nó.

> Bốn trăm năm mươi nghìn vừa vào tài khoản. Nhưng cửa hàng có hai đơn cùng giá, lập cách nhau một phút. Máy bán hàng lỗi nên chưa đơn nào được ghi là đã trả. Vậy tiền này của đơn nào? Quy tắc so số tiền và giờ, thấy đơn nào cũng khớp nên không chọn được. Trợ lý điều tra đọc thêm lời khách ghi: chuyển khoản áo màu kem size M. Chỉ đơn một bán áo kem size M. Vậy đơn một đã trả, đơn hai vẫn chờ. Kế toán Mai chỉ việc xác nhận. Ca này chạy AI thật năm lần, đúng cả năm. Còn nếu khách chỉ ghi CK, trợ lý để ngỏ, không đoán bừa.

**Chuyển sang slide 7:** "Trợ lý làm được vậy bằng cách nào?"

**Chỉ vào:** số tiền ngân hàng nhận, hai chiếc áo cùng giá, rồi dải xám "Both orders fit. Cannot decide." Sau đó chỉ chữ "cream shirt size M", mũi tên sang đơn 1 và dải màu chanh. Cửa hàng và hai đơn trên slide là mô phỏng; câu trích cho thấy chuyện trùng tiền là có thật.

### Slide 7 · An Investigation Agent for Your Shop

**Thời lượng:** 85 giây

**Thông điệp:** Điểm mạnh của Finora: một trợ lý điều tra biết tự kiểm, chỉ hỏi khi thiếu, và càng làm càng hiểu cửa hàng.

> Đây là phần đáng giá nhất của Finora. Trợ lý điều tra được ba điều. Học nhanh: kế toán dạy một lần là dùng lại được. Hợp tiệm bạn: nó theo thói quen ghi chép và hợp đồng của chính cửa hàng. Biết tự kiểm: đáp án nào cũng thử trên sổ trước, thiếu gì mới hỏi. Trên mười một ca dựng lại từ sự cố có thật, cả 55 lượt chạy AI thật đều đúng. Nhóm dùng bộ này để hoàn thiện Finora nên đây chưa phải phép thử mù. Nhìn vào cụm điều tra của kiến trúc ở slide 5, phóng to. Trợ lý nhận hồ sơ kèm sẵn chứng từ và mọi cách ghép đủ tiền, cùng bộ nhớ: bài học, cách làm từng đúng, hợp đồng, danh mục chứng từ. Nó đặt giả thuyết và đưa vào mô phỏng, bộ đối soát chạy lại trên bản sao sổ, không ghi gì. Không khép hoặc hai cách cùng khép thì trợ lý mới đọc thêm, và chứng từ phải qua cổng quyền và che dữ liệu. Kết quả qua quy tắc kiểm, rồi một AI khác chấm rủi ro. Kế toán xác nhận một cách, hoặc biết đang thiếu chứng từ nào. Chứng từ đó về thì vào lại kho và hồ sơ được điều tra lại. Kế toán dạy một dấu hiệu, Finora giải lại được ca đó mới lưu.

**Chuyển sang slide 8:** "Xem một hồ sơ đi qua cả hệ thống."

**Chỉ vào:** số 7, lên Simulate, sang Ask for more và Access gate, quay về Agent, xuống số 8, sang số 9, theo vòng tím về Evidence Store, rồi lên Memory.

### Slide 8 · Sequence Diagram

**Thời lượng:** 49 giây

**Thông điệp:** Ứng dụng gọi AI. AI không ký, không chuyển tiền, không ghi sổ.

> Sơ đồ này dùng cho hồ sơ cần người ký. Lấy đơn 931.000 đồng ở đầu bài làm ví dụ. Quy tắc tính số tiền và khóa lại. AI chỉ nhận hồ sơ đã che, trả về nguyên nhân kèm chứng từ. Câu trả lời phải qua bước kiểm. Mai xác nhận nguyên nhân. Quy tắc lọc hành động được phép, AI soạn đề nghị hoàn, rồi đề nghị cũng phải qua bước kiểm. Mai ký, rồi Hà ký, vì đơn này có sửa sổ. Khi có chứng từ hoàn, quy tắc kiểm lại rồi mới đóng hồ sơ. Nếu bị từ chối, hồ sơ mở lại. Mai thấy kết quả trên màn hình.

**Chuyển sang slide 9:** "Những việc này đổi ra được gì cho cửa hàng và cho VPBank?"

**Chỉ vào:** ba phần Find, Decide, Close từ trên xuống. Dừng ở ô đỏ (không đạt thì khóa ký) và khung nét đứt "if needed" (người ký thứ hai, khi cần). Kết thúc ở bước 18, "Show result".

### Slide 9 · Value for Merchants and VPBank

**Thời lượng:** 65 giây

**Thông điệp:** Cửa hàng có thêm giờ và biết việc nào làm trước. Ngân hàng có lợi khi tiền bán hàng về VPBank.

> Theo giả định của nhóm, gói cơ bản miễn phí giúp mỗi cửa hàng có lại khoảng 17 giờ một năm, trị giá 1,73 triệu đồng. Có thêm AI thì gần 32 giờ. AI miễn phí nếu cửa hàng nhận tiền tại VPBank. Finora còn chỉ việc nào làm trước. Denim Dust cần hoàn tiền cho hai khách, rồi hỏi J&T về một đơn thu hộ quá hạn. Góc Bếp cần hỏi đối tác về năm đơn quá hạn. Có nên đổi sang EcomPay của VPBank không? Chỉ khi phí thấp hơn mức đang trả và tiền về không chậm hơn. Phía ngân hàng, một cửa hàng mang lại bình quân khoảng 433.000 đồng một năm, sau chi phí phục vụ. Ba phần tư lợi ích đến từ số dư tăng thêm. Đây là giả định, nên sau thí điểm cần thử có đối chứng ở quy mô lớn hơn.

**Chuyển sang slide 10:** "Nhân lên ba năm, bài toán trông như thế này."

**Chỉ vào:** hai số giờ bên trái, hàng "Do first", hàng "Switch to VPBank EcomPay?", rồi số 432,950 và bốn dòng cộng trừ bên phải.

### Slide 10 · Business Case

**Thời lượng:** 99 giây

**Thông điệp:** Chỉ xin 180 triệu đồng để thử trước. Đạt cả bốn điều mới chi tiếp.

> Bảng này trả lời ba câu: tốn bao nhiêu, thu về bao nhiêu, bao lâu hoàn vốn. Phương án cơ sở cần 744 triệu đồng để xây và gần 2,6 tỷ để vận hành trong ba năm, ROI 17,1%. Kịch bản thấp lỗ 92,3%, kịch bản cao lãi 381,3%. Kế hoạch tăng trưởng thêm ba việc: mở từ 50 lên 100 đơn vị kế toán, tặng AI cho cửa hàng nhận tiền về VPBank, và chỉ gọi AI khi quy tắc chưa đủ. ROI lên 39,1%, hoàn vốn sau 24 tháng. Từng rủi ro một, như chỉ ký được nửa số đơn vị kế toán, NPV vẫn dương. Nếu không đơn vị nào ký thì NPV xuống âm 697 triệu, nên phải ký được đối tác trước khi chi tiếp. Tất cả là giả định. Vì vậy chúng em chỉ xin 180 triệu đồng để thử với 12 cửa hàng trong 8 tuần. Khoản này chưa gồm phần bảo mật cho dữ liệu thật: VPBank cung cấp phần đó, hoặc cấp sớm 165 triệu. Đạt cả bốn điều mới chi tiếp: giảm ít nhất 20% thời gian, dùng lại ít nhất một nửa số giờ đó, không có lỗi an toàn, và NPV tính bằng số đo thật vẫn dương. Kịch bản thấp chỉ giảm 10%, nên sẽ dừng ở đây. Với đơn 931.000 đồng lúc đầu, sao kê đã khớp mà khách vẫn mất tiền. Finora giúp kế toán thấy điều đó và đưa đến đúng người ký. Chúng em xin cảm ơn.

**Câu kết:** không có slide sau. Dừng lại, chờ câu hỏi.

**Chỉ vào:** ba cột Low, Base, High ở dòng ROI, rồi cột xanh "Growth plan", thẻ đen bên phải, cuối cùng là dải xanh "We ask for VND 180M" và bốn điều kiện.

## Câu hỏi giám khảo dễ hỏi

### 1. Đã có quy tắc rồi, sao còn cần AI?

> Quy tắc đủ dùng khi số tiền và mã đơn khớp rõ. Nó dừng khi thông tin nằm trong lời ghi, ví dụ "trừ cước đơn 8904". Nhóm dựng lại sáu sự cố có thật. Ở bốn hồ sơ đã đủ chứng từ để ghép, quy tắc bỏ ngỏ cả bốn, AI ghép đúng cả bốn, năm lượt như một. Nếu cứ chọn cách đủ tiền gần ngày nhất thì ghép sai 5 trên 11 hồ sơ. Nhưng ở việc chọn cách xử lý, AI chưa hơn quy tắc: 34 trên 34 ca đều chọn giống nhau.

Bằng chứng: [sáu sự cố dựng lại](../../../datasets/incident-cases/README.md), [evaluation.md](../evaluation.md).

### 2. AI nói sai thì sao?

> AI không sửa được số tiền. Lời của AI phải qua quy tắc, rồi qua một mô hình khác chấm rủi ro, sau đó kế toán vẫn phải xác nhận nguyên nhân. Lớp kiểm này không hoàn hảo: ở phép thử cũ, nó bắt được 11 trên 12 câu sai cài sẵn. Với prompt hiện nay, Finora nêu ra được hai trên ba kiểu nguồn mâu thuẫn nhau và bỏ sót kiểu thứ ba ở cả năm lượt. Vì vậy người ký là bắt buộc.

Bằng chứng: [evaluation.md](../evaluation.md), mục "Các phép đo trước đó"; [tổng quan hệ thống](../../finora-system-overview.md), mục 12.

### 3. Dữ liệu cá nhân của người mua được bảo vệ thế nào?

> Tên được thay bằng "Người A", "Người B". Số điện thoại, địa chỉ, số tài khoản bị bỏ trước khi gửi cho AI. Mỗi tài khoản chỉ mở được cửa hàng được giao, và mọi quyết định có nhật ký. Bản thi chạy trên dữ liệu mô phỏng. Trước khi dùng dữ liệu thật còn phải có đăng nhập thật nhiều lớp, mã hóa nơi lưu tệp, hợp đồng với bên cung cấp AI và hồ sơ đánh giá tác động.

Nếu hỏi sâu, nói thẳng hai điểm yếu: bộ dò có thể sót tên lạ, và ảnh gửi đọc bằng OCR đám mây không được che. Tính năng OCR này tùy chọn, phải tắt với dữ liệu thật khi chưa có hợp đồng.

**Nếu hỏi "có dùng bảo mật của VPBank không?"**

> Hiện chưa kết nối, vì đây là bản thi. Nhưng nhóm thiết kế theo những gì VPBank đã công bố: chuẩn ISO 27001 bản 2022, đăng nhập tập trung CIAM, SmartOTP khi ký, và nền tảng AI riêng CAIP. Trong bản thi, nhật ký đã được niêm nên bị sửa thì phát hiện được khi kiểm, bản sao lưu đã mã hóa AES-256, và mọi thư viện được quét lỗ hổng. Khi triển khai, nhóm thay phần nối, không viết lại hệ thống.

Bằng chứng: [an toàn thông tin](../../quality/security.md), mục "Khớp với hệ thống VPBank đang dùng"; [điều khoản dữ liệu AI](../../legal/ai-data-terms.md); BRD §9.6; [tổng quan hệ thống](../../finora-system-overview.md), mục 11, 12 và 16.

### 4. Triển khai ở đâu? Sao không đưa thẳng lên cloud nước ngoài như AWS?

> Luật không cấm. Thông tư 09/2020 của Ngân hàng Nhà nước cho dùng điện toán đám mây kèm điều kiện: đánh giá rủi ro, chọn nhà cung cấp theo Điều 34, hợp đồng theo Điều 35. Nhưng nếu dữ liệu cá nhân ra nước ngoài thì phải lập thêm hồ sơ đánh giá tác động theo Luật 91/2025. Vì vậy nhóm chọn mặc định đặt trong nước, và đã so 18 phương án. Đặt trên nền tảng sẵn có của VPBank: CapEx 744 triệu đồng, OpEx ba năm 2.585 triệu, NPV cơ sở dương 189,5 triệu, ROI 17,1%. Cloud trong nước cỡ gọn: NPV dương 95,2 triệu. Tự thuê AWS Singapore cùng cỡ: NPV âm 159,5 triệu. VPBank đã có 28 ứng dụng trên AWS, nên nếu ngân hàng cho dùng chung môi trường đó thì tính như phương án đầu. Muốn ROI cao hơn thì đổi phí lấy dòng tiền: tặng AI cho cửa hàng nhận tiền về VPBank và mở tới 100 đơn vị kế toán, ROI cơ sở lên 39,1%. Các con số này là giả định, kịch bản thấp vẫn lỗ.

Nói rõ thêm: bản thi hiện chạy trên một máy và có gọi mô hình AI đặt ngoài hệ thống, nên chỉ dùng dữ liệu mô phỏng.

Bằng chứng: BRD F.9.6.4; [điều khoản dữ liệu AI](../../legal/ai-data-terms.md), mục "Việc pháp lý trước khi dùng dữ liệu thật". Phép so 18 cách triển khai: [deployment-capex-opex.md](../../quality/deployment-capex-opex.md).

### 5. Hệ thống xử lý được bao nhiêu đơn? Chất lượng ra sao?

> Phần tính tiền chạy bằng quy tắc, đo được 12.000 đơn của 200 cửa hàng trong 51,5 giây, dùng một nhân của một laptop. 50 người gọi cùng lúc không có lời gọi nào lỗi. AI không chạy trên mọi đơn, chỉ chạy trên hồ sơ cần điều tra, trung vị 14 giây để điều tra và 16 giây để soạn đề nghị trên bốn ca demo. Sáu sự cố dựng lại mất trung vị 25 giây. Về chất lượng, cả 2.400 đơn đều có kết quả, và 50 trên 50 dòng mẫu của ban tổ chức khớp, trong đó 41 dòng có số tiền và 42 dòng có ngày để so.

Trong 2.400 đơn có 82 đơn chưa thể dự báo, hệ thống ghi rõ lý do. Bộ mẫu 50 đơn chưa kiểm nguyên nhân lệch.

Bằng chứng: BRD §11.1, D.2 và D.3; [evaluation.md](../evaluation.md).

### 6. Chi phí AI bao nhiêu? Có dùng mô hình rẻ cho việc dễ không?

> Phần tính tiền, tra hợp đồng và khuyến nghị kênh không gọi AI, nên không tốn phí mô hình. Hồ sơ có AI tốn khoảng 500 đồng, thấp hơn mức 1.000 đồng nhóm dành trong bài toán tài chính. Nhóm đã thử bốn mô hình trên 23 ca khó. Mô hình rẻ nhất trong nhóm GPT chỉ tốn 78 đồng, làm đúng cả bốn đơn demo, nhưng không giải được ca khó nào. Nên nhóm đề xuất: hồ sơ thường dùng mô hình rẻ, tiền chưa nối được với đơn mới dùng mô hình mạnh. Cách này còn khoảng 175 đồng một hồ sơ nếu 80% là hồ sơ thường. Bản thi hiện vẫn dùng một mô hình cho cả hai trợ lý, và một mô hình khác chỉ để chấm rủi ro.

Bằng chứng: [so sánh mô hình](../../quality/model-tiers.md); BRD §11.3 và Bảng 54; [mô hình tài chính](../financial-model.xlsx), trang Unit economics; [prompt-engineering.md](../prompt-engineering.md), mục "Model và tham số".

### 7. Kịch bản thấp lỗ gần 2 tỷ. Sao vẫn nên làm?

> Con số đó là khi vẫn cố triển khai hết ba năm. Kịch bản thấp chỉ giảm 10% công, trong khi đợt thử đòi ít nhất 20%, nên sẽ dừng ngay sau đợt thử. Khi đó mất 180 triệu đồng, trong đó 135 triệu là nguyên mẫu. Không chi tiếp phần còn lại, 609 triệu ở phương án cơ sở hoặc 654 triệu ở kế hoạch tăng trưởng.

Bằng chứng: BRD F.11.5.3, §11.7 và Bảng 58.

### 8. Vì sao VPBank nên làm việc này?

> VPBank có khoảng 200.000 khách doanh nghiệp nhỏ và vừa, và có sẵn NEOBiz để đưa Finora đến họ. Khi đối soát dễ hơn nhờ tiền về VPBank, khách có lý do dùng VPBank làm tài khoản chính. Ở kịch bản cơ sở, mỗi khách đang dùng mang lại khoảng 402.000 đồng một năm sau chi phí phục vụ. Đây là giả định của nhóm, đợt thử sẽ kiểm.

Bằng chứng: BRD §1.1, §1.7.2 và Bảng 125.

### 9. Lấy đâu ra 5.500 doanh nghiệp?

> Nhóm giả định 3.000 từ khách sẵn có của VPBank và 2.500 từ các công ty dịch vụ kế toán. Phần đối tác này chưa ký với ai. Nếu chỉ có khách sẵn có, NPV cơ sở âm khoảng 644 triệu đồng, nên tìm đối tác là điều kiện, không phải phần thêm.

Bằng chứng: BRD Bảng 53 và 58; [mô hình tài chính](../financial-model.xlsx), trang Scenarios.

### 10. Kết quả 55/55 có đáng tin không khi nhóm tự dựng ca?

> Chuyện là thật, có dẫn trang và câu trích. Hồ sơ là giả lập: tên, mã, ngày và phần lớn số tiền do nhóm đặt. Đây là bộ nhóm dùng để sửa hệ thống, không phải bài thi mù. Những lượt đầu, trợ lý không ghép sai nhưng lúc giải được lúc không, nên nhóm sửa nguyên nhân và chỉ tính một hồ sơ khi cả năm lượt đều đúng. Con số cho thấy trợ lý giải ổn định đúng mười một hồ sơ này, chưa cho biết đúng bao nhiêu phần trăm ngoài thực tế. Bước tiếp theo là chấm mù trên hồ sơ thật trong đợt thử 8 tuần.

Bằng chứng: [sáu sự cố dựng lại](../../../datasets/incident-cases/README.md), mục "Đọc kết quả cho đúng"; BRD §11.6 và §11.7.

### 11. Finora có thiên vị VPBank khi khuyên đổi kênh không?

> Không. Cả hai cửa hàng trên slide đều được khuyên giữ kênh hiện tại. Finora luôn nêu phương án VPBank gần nhất, kèm mức phí mà VPBank phải thấp hơn. Khuyến nghị do quy tắc tính, không gọi AI, và chủ cửa hàng là người quyết định.

Bằng chứng: BRD §10.3 đến §10.5; [README](../../../README.md#hai-cửa-hàng-của-chủ-lê-hà).

### 12. Sao không để AI tự hoàn tiền cho nhanh?

> Đề yêu cầu AI chỉ đề xuất, và mọi việc phải có người duyệt có tên. Hoàn nhầm hoặc hoàn hai lần thì rất khó lấy lại tiền. Với đơn 931.000 đồng, Mai còn phải kiểm xem có lệnh hoàn nào đang chờ không rồi mới ký.

Có thể nói thêm: Thông tư 53/2026/TT-NHNN, Điều 3, cũng nêu AI không thay thế thẩm quyền và trách nhiệm của con người.

Bằng chứng: đề, mục 6.4; BRD §9.3 và D.5; [Thông tư 53/2026/TT-NHNN](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/10/53-nhnn.signed.pdf).

### 13. Trợ lý "học" nghĩa là gì? Có huấn luyện lại mô hình không?

> Không. Mô hình giữ nguyên. Thứ thay đổi là bài học: một câu ngắn kế toán đã xác nhận, chỉ dùng trong cửa hàng đó và rút lại được. Với bài học về cách ghép tiền, trước khi lưu, trợ lý phải giải lại đúng ca kế toán vừa giải, chỉ với bài học đó và không thấy đáp án. Mã chương trình so kết quả, không do AI tự chấm. Ra khác thì không lưu. Bài học sửa nguyên nhân không có cách ghép để thử thì ghi rõ là chưa kiểm, và vẫn phải có người xác nhận. Lời kiểu "lấy đơn cũ hơn" bị bỏ vì đó là đoán. Nhóm từng thêm bước tự luyện trên đơn giả lập, đo thấy không đổi kết quả nên đã bỏ.

Bằng chứng: [prompt-engineering.md](../prompt-engineering.md); [C03](../../components/c03-ai-verification.md).

### 14. Các công cụ khác cũng có AI đối soát. Finora khác gì?

> Nhiều công cụ đã đọc nội dung, gợi ý, học từ sửa đổi và biết dừng. Nhóm không coi đó là điểm khác. Hai việc nhóm chưa thấy trong tài liệu công khai đã đọc là: nêu đúng một chứng từ phân định được các cách ghép cùng đủ tiền, và bắt trợ lý giải lại ca gốc trước khi lưu bài học. Ngoài ra, mỗi cách ghép đều được đối soát lại cả cửa hàng trước khi đề xuất. Nhóm chưa chạy sản phẩm nào khác trên cùng bộ ca nên không nói là chính xác hơn họ.

Bằng chứng: [khoảng trống của sản phẩm hiện nay](../../brd/research/investigation-gap.md).

### 15. Sao cần thêm một AI kiểm lời của AI?

> Người viết khó tự thấy lỗi của mình. Trợ lý điều tra đi tìm lời giải, còn lớp kiểm chỉ hỏi một câu: chứng từ có đỡ được kết luận này không. Nó nhận cả lập luận lẫn chứng từ trợ lý đã đọc. Nhóm cố tình cài 26 đề xuất ghép sai, nó giữ lại cả 26, và cho qua 44 trong 45 báo cáo không cài lỗi. Nó chỉ được giữ lại hoặc cho qua, không sửa được số tiền và không thay người ký.

Bằng chứng: [giá trị của lớp kiểm](../../quality/output-check.md).

## Giữ số liệu khớp nhau

Các số tài chính trên slide 9 và 10 khớp với BRD chương 11, Phụ lục E và `financial-model.xlsx`. Cột "Growth plan" lấy từ BRD F.11.5.3 và [growth-plans.md](../../quality/growth-plans.md). Sửa slide thì chạy lại `build.py` rồi `export_pptx.py`. Ghi chú trong .pptx và trong bản HTML (phím N) của bản tiếng Việt lấy từ file này, của bản tiếng Anh lấy từ [script.md](script.md).
