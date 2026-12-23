# Finora | Tài liệu yêu cầu nghiệp vụ (BRD)

Bản đọc trên GitHub của [BRD Word chính thức](../submission/finora-brd.docx), xuất bằng `scripts/sync_brd.py`. Sơ đồ gốc draw.io nằm trong [diagrams](diagrams/).

## DOCUMENT INFORMATION – THÔNG TIN TÀI LIỆU

| Nội dung | Chi tiết |
|---|---|
| Tên tài liệu | Finora – Business Requirements Document (Tài liệu yêu cầu nghiệp vụ) |
| Đề tài | AI Merchant Revenue Assurance. Hack4Biz Season 1, Round 2, Topic 2 |
| Phiên bản | 2.5, ngày 23/12/2026 |
| Trạng thái | Bản nộp vòng 2 |
| Tác giả | Nhóm Finora |
| Người đọc chính | Hội đồng đánh giá, VPBank, nhóm phát triển và kiểm thử |
| Ngày chốt dữ liệu | 02/12/2026, 23:59:59, giờ Việt Nam. Đơn vị tiền là VND |
| Tài liệu liên quan | docs/brd/research (nghiên cứu Finora-S1.docx và sổ nguồn), ui/README.md (màn hình M01–M10, ảnh chụp trên MVP), financial-model.xlsx (mô hình tài chính), evaluation.md (đánh giá AI) |

## REVISION HISTORY – LỊCH SỬ PHIÊN BẢN

| Phiên bản | Ngày | Thay đổi chính |
|---|---|---|
| 1.0 | 13/12/2026 | Bản BRD đầu tiên. |
| 1.1 | 20/12/2026 | Cập nhật theo phạm vi MVP đang chạy. |
| 2.0 | 21/12/2026 | Bản Word chính thức. Bổ sung nghiên cứu thị trường, cây yêu cầu, ca sử dụng và phép thử. |
| 2.1 | 21/12/2026 | Sắp xếp lại thành 11 chương và 5 phụ lục. Bổ sung đặc tả ca sử dụng, thẻ yêu cầu nghiệp vụ, quản trị AI, ma trận đáp ứng yêu cầu của đề và phép tính tài chính. |
| 2.2 | 22/12/2026 | Khớp với MVP hiện hành: xác nhận nguyên nhân trước khi ký, điều khoản hợp đồng do chủ duyệt, khuyến nghị kênh theo quy tắc, tự kiểm lại vào ngày hẹn. Cập nhật sơ đồ 2, 5, 6, trạng thái ở mục 5.5 và danh sách phép thử. |
| 2.3 | 22/12/2026 | Bổ sung kế hoạch tăng trưởng ở mục F.11.5.3, hai thông tư ngân hàng ở mục F.9.6.4 và kiểm soát an toàn thông tin ở mục F.9.6.5. Số liệu ba kịch bản không đổi. |
| 2.4 | 22/12/2026 | Rút gọn thân bài, thêm tóm tắt điều hành. Bảng và ví dụ chi tiết chuyển nguyên sang Phụ lục F, đánh số theo mục gốc. Sửa truy vết, điều kiện biên và giới hạn thử nghiệm. Kết quả ba kịch bản không đổi. |
| 2.5 | 23/12/2026 | Đo lại Agent Điều tra trên sáu sự cố đã công bố, dựng lại thành hồ sơ giả lập, 11 hồ sơ cần AI chạy năm lượt mỗi hồ sơ. Mỗi cách ghép phải đối soát lại trước khi đề xuất, thêm so giờ in hóa đơn với giờ nhận tiền. Bổ sung khoảng trống của công cụ hiện có và điểm khác biệt ở mục 1.5.3 và F.1.5. Số tài chính không đổi. |

## Executive Summary – Tóm tắt điều hành

**Đề nghị VPBank duyệt 180 triệu đồng để thử Finora với 12 doanh nghiệp trong 8 tuần.** Kinh phí gồm 135 triệu đồng cho nguyên mẫu dùng lại và 45 triệu đồng đo thử. Chưa giải ngân 609 triệu đồng để triển khai tiếp.

**Vấn đề.** Kế toán bán lẻ nhận tiền từ sàn và từ hãng vận chuyển thu hộ (COD) cho đơn tự bán. Một khoản chuyển có thể gộp nhiều đơn và trừ nhiều loại phí. Chỉ nhìn sao kê, kế toán dễ đòi nhầm khoản còn trong hạn hoặc bỏ sót tiền phải trả khách. Đợt thử chọn doanh nghiệp còn kiểm tra thủ công, có chứng từ của cả hai luồng và có người thứ hai đủ quyền duyệt.

**Cách xử lý.** Finora tính tiền và ngày phải nhận theo hợp đồng, rồi đối chiếu từng đơn với chứng từ. AI tìm căn cứ, kiểm tra giả thuyết và đề xuất cách xử lý. Quy tắc kiểm lại số tiền và thẩm quyền. Mỗi hành động cần người duyệt đích danh. Khoản trên 1 triệu đồng hoặc bất kỳ việc sửa sổ nào đều cần hai người duyệt. AI không chuyển tiền, ghi sổ hay gửi yêu cầu.

**Kết quả mô phỏng.** Trong 2.400 đơn của 40 đơn vị, 2.314 đơn có số ròng và ngày nhận đủ căn cứ, 4 đơn cần giả định tuyến thẻ và 82 đơn chưa có đủ cả hai giá trị. Tập thực hành khớp 50/50 dòng theo quy ước, gồm 41 số tiền và 42 ngày có giá trị để so. Trên sáu sự cố đã công bố được dựng lại bằng dữ liệu giả lập, AI đúng 55/55 lượt, 11/11 hồ sơ cho cùng một kết quả ở cả năm lượt và không ghép sai. Trong bốn hồ sơ đủ chứng từ để ghép, quy tắc bỏ ngỏ cả bốn. Nhóm đã dùng bộ này để sửa hệ thống nên đây không phải phép thử mù. Với ORD-00373, ưu tiên trình hoàn 931.000 đồng thu trùng. Với ORD-02186, chỉ hẹn kiểm ngày 04/12 (Phụ lục D).

**Lợi ích dự kiến.** Ở kịch bản cơ sở, dùng gói Điều tra cả năm giúp doanh nghiệp có thêm 252.000 đồng giá trị giờ công sau phí so với gói Cơ bản. Ở kịch bản thấp, doanh nghiệp thiệt 900.000 đồng nếu nâng gói. VPBank tính riêng lợi ích từ số dư tăng thêm, thanh toán và thuê bao.

**Bảng 1.  Ba kịch bản tài chính trong ba năm**

| VPBank trong ba năm, triệu đồng trừ tỷ lệ | Thấp | Cơ sở | Cao |
|---|---|---|---|
| Tổng chi phí, gồm 744 triệu đồng đầu tư | 2.381,21 | 3.328,95 | 4.982,55 |
| Lợi ích trước chi phí | 182,78 | 3.899,61 | 23.982,38 |
| Giá trị hiện tại ròng (NPV), chiết khấu 12%/năm | −1.918,02 | 189,55 | 14.261,16 |
| Tỷ suất hoàn vốn (ROI) danh nghĩa | −92,32% | 17,14% | 381,33% |

**Điều kiện đi tiếp.** Với 3.000 doanh nghiệp nội bộ và các giả định cơ sở khác giữ nguyên, NPV là −643,69 triệu đồng. Cần thêm ít nhất 1.932 doanh nghiệp mới từ đối tác để hòa vốn. Kịch bản thấp chỉ giảm 10% thời gian, dưới ngưỡng 20%. Nếu đo được mức này, dừng ở 180 triệu đồng. Chỉ mở rộng sau khi đạt các điều kiện về giờ dùng lại, chất lượng, an toàn và trả phí ở mục 11.7, theo dõi nhóm lớn hơn ít nhất sáu tháng và xác nhận NPV vẫn dương sau khi tính lại (Phụ lục E).

## 1. Business Context & Problem Definition – Bối cảnh kinh doanh và xác định vấn đề

Chương này trình bày căn cứ chọn khách hàng thử nghiệm, tóm tắt từ nghiên cứu Finora S1 (docs/brd/research/Finora-S1.docx). Bảng nghiên cứu và nguồn đối chiếu nằm ở F.1. Quy trình của nhóm được chọn nằm ở chương 3.

### 1.1. Market Context & Key Drivers – Bối cảnh thị trường và các yếu tố thúc đẩy

**Bảng 2.  Ba dữ kiện thị trường và giới hạn khi dùng**

| Dữ kiện và thời điểm | Hàm ý và giới hạn |
|---|---|
| Khảo sát năm 2024, công bố tháng 3/2026 [14]. Trong 80 doanh nghiệp nhỏ và vừa (SME), 42% khó đối chiếu doanh thu Shopee, TikTok, 53% thiếu chứng từ từ sàn, 47% thiếu quy trình kiểm soát hoàn trả, giảm giá. | Mẫu chọn có chủ đích gồm hai ngành tại Hà Nội và TP.HCM. Các tỷ lệ mô tả khó khăn của doanh nghiệp trong mẫu. Chưa biết có bao nhiêu đơn sai hoặc mất bao nhiêu tiền. |
| Sáu tháng đầu năm 2026, YouNet ECI ước tính tổng giá trị hàng bán của bốn sàn đạt 264,8 nghìn tỷ đồng, tăng 19% cùng kỳ [13]. | Muốn xác định số thực nhận phải đối chiếu thêm khoản khấu trừ, lần rút và sao kê. |
| Cuối năm 2025, VPBank phục vụ khoảng 200.000 khách hàng SME [15]. | Đây là tệp ban đầu để sàng lọc. Chưa biết số khách đáp ứng đồng thời các điều kiện ở mục 1.4.3. |

Số liệu thanh toán toàn quốc [12] và khảo sát Sapo [9] được trình bày tại F.1.1. Chưa có căn cứ suy ra mức sẵn lòng trả phí từ các dữ kiện này.

### 1.2. Merchant Operating & Payment Landscape – Đặc điểm vận hành và hệ sinh thái thu tiền của merchant

Với đơn do sàn quyết toán, kế toán kiểm riêng tiền vào ví người bán và tiền rút về ngân hàng [24], [25]. Với đơn tự bán do hãng vận chuyển thu hộ (COD), kế toán lần từ vận đơn đến bảng kê, cước và khoản ghi Có ở tài khoản đích [10], [11]. Nếu sàn quyết toán đơn COD, kế toán theo luồng của sàn. Xem sáu hình thức thu tại F.1.2.

### 1.3. Current Reconciliation Practices – Thực trạng đối soát doanh thu tại Việt Nam

Từ kiểm tay, nhập bảng kê đến ghép tự động, công cụ đã hỗ trợ đối chiếu vận đơn [3], sao kê [4] và phí sàn [24]. Khi một khoản chưa khớp, kế toán vẫn phải tìm chứng từ, giao người xử lý và kiểm lại tiền về [5]. Xem ví dụ và giới hạn từng cách làm tại F.1.3.

### 1.4. Market Segmentation & Target Segment – Phân khúc thị trường và lựa chọn khách hàng mục tiêu

#### 1.4.1. Segmentation Criteria – Tiêu chí phân khúc

Nhóm so sánh theo đường tiền về và người chịu trách nhiệm đối soát (F.1.4).

#### 1.4.2. Segment Evaluation & Selection – Đánh giá và lựa chọn phân khúc

Với cửa hàng thu trực tiếp, mã thanh toán riêng có thể đã đủ. Chủ cơ sở tự đối soát ít phải bàn giao. Bộ phận vận hành sàn tập trung vào phí và hoàn trả [26], [28]. Nhóm chọn doanh nghiệp có kế toán theo dõi tiền từ nhiều đối tác vì mỗi khoản lệch cần người xác minh và người kiểm lại [5], [27]. Đây là đánh giá về độ phù hợp của quy trình. Chưa có số liệu so thiệt hại giữa bốn nhóm (F.1.4).

#### 1.4.3. Target Segment Profile – Đặc điểm phân khúc mục tiêu

Ưu tiên doanh nghiệp bán lẻ vừa nhận tiền từ sàn vừa nhận COD trực tiếp từ hãng cho đơn tự bán. Cần lấy được chứng từ cả hai luồng, có kế toán lập hồ sơ và người khác đủ quyền kiểm lại. Sau khi cấu hình phần mềm hiện có, doanh nghiệp vẫn phải xác minh và bàn giao thủ công. Chủ doanh nghiệp có quyền quyết định kết nối dữ liệu và cách thu tiền.

**Quy mô cần kiểm chứng.** Ở kịch bản cơ sở, nhóm giả định 15% khách hàng SME của VPBank bán lẻ, trong đó 20% có cả luồng sàn và COD trực tiếp. Một nửa nhóm này đáp ứng điều kiện về quyền, nhân sự và dữ liệu. Phép tính cho 3.000 doanh nghiệp. Đây là giả định cần đo lại với tiêu chuẩn tuyển hẹp hơn ở mục 11.7. Nếu 50 đối tác kế toán mỗi bên giới thiệu thêm 50 doanh nghiệp mới đủ điều kiện, tổng tệp là 5.500 (E.1). Khi tuyển, đối chiếu theo pháp nhân, loại trùng và đếm riêng số có cả hai luồng nêu trên. Chưa có số đo quy mô phân khúc trên toàn quốc.

#### 1.4.4. Channel Focus & Rationale – Kênh trọng tâm và cơ sở lựa chọn

Với sàn, khó khăn về chứng từ đã được ghi nhận trong khảo sát [14]. Với COD tự bán, hướng dẫn của hãng cho thấy đổi tài khoản hoặc trừ cước có thể làm kế toán khó lần theo khoản chuyển [10], [11]. Chưa có số đo tần suất khó khăn này. MVP vẫn kiểm tra thẻ, chuyển khoản, ví và tiền mặt (F.1.4).

### 1.5. Existing Solutions & Market Gaps – Giải pháp hiện có và khoảng trống thị trường

#### 1.5.1. Existing Solution Landscape – Các nhóm giải pháp hiện có

F.1.5 tổng hợp các phần mềm bán hàng, kế toán, kết nối ngân hàng và cách kiểm bằng bảng tính.

#### 1.5.2. Solution Comparison – So sánh khả năng đáp ứng

Ưu tiên cấu hình lại công cụ đang dùng nếu đã truy được từng khoản. Khi quy tắc đủ để ghép và tính tiền, giữ cách xử lý đó. Chỉ dùng AI hỗ trợ tìm chứng từ còn thiếu và phản chứng khi đo được lợi ích theo R12. Người có thẩm quyền quyết định.

#### 1.5.3. Unmet Needs & Market Gaps – Nhu cầu chưa được đáp ứng

Khi mã đơn và số tiền rõ, công cụ hiện có đã làm tốt. Khoảng trống nằm ở lúc nhiều đơn cùng khớp số tiền. Tài liệu của MISA giao phần chưa khớp cho người dùng đối chiếu thủ công [35]. SePay để trống mã khi nội dung không khớp mẫu [36]. Trong tài liệu công khai đã đọc, nhóm chưa thấy sản phẩm nào nêu chứng từ phân định được các cách ghép, hoặc mô tả việc bắt AI giải lại ca gốc trước khi lưu bài học của kế toán.

Finora chọn làm khác biệt ở đúng hai việc đó. Khi nhiều cách ghép cùng đủ tiền, Finora không đoán: đặt các cách ghép cạnh nhau, chỉ ra chứng từ cần xin và người đang giữ. Mỗi cách ghép chỉ là giả thuyết và phải đối soát lại cả cửa hàng trên bản sao sổ, không khép được thì bị bác. Bài học chỉ được lưu khi AI giải lại đúng ca đó mà không thấy đáp án.

Trước khi thử Finora, đề nghị kế toán dùng công cụ hiện có để truy một đơn trong phiên COD gộp, phân biệt hai nghĩa vụ cùng số tiền và theo dõi phần còn thiếu sau một lần bù. Ghi lại bước phải làm tay ở mỗi tình huống. Không suy diễn chức năng của mọi gói dịch vụ từ hướng dẫn công khai (F.1.5).

### 1.6. Problem Statement – Phát biểu vấn đề

Kế toán bán hàng cần giải thích và bàn giao từng nghĩa vụ tiền khi đơn, lần thu, phiên quyết toán, sao kê và sổ ghi nhận ở các thời điểm khác nhau. Khi thiếu liên kết, kế toán có thể đòi sai bên, bỏ qua hạn phản hồi, hoàn lặp hoặc đóng vụ việc trong khi tiền chưa về.

Kết quả mong đợi là một hồ sơ truy được tới nguồn, cho biết phần đã khớp, phần còn thiếu căn cứ, người xử lý và mốc kiểm tiếp. Tám khó khăn cụ thể nằm ở mục 2.4.

### 1.7. Business Objectives – Mục tiêu kinh doanh

#### 1.7.1. Merchant Objectives – Mục tiêu đối với merchant

Merchant cần biết số tiền và ngày phải nhận, bảo vệ tiền khách, theo dõi từng khoản đến khi xử lý xong, giảm thời gian đối soát và chọn kênh có lợi. Mục 11.1 đo độ đúng, độ phủ, an toàn và chất lượng bàn giao. Mục 11.7 đo thời gian trên 100 đơn. Xem F.1.7.

#### 1.7.2. Bank Objectives – Mục tiêu đối với ngân hàng

VPBank cần kiểm chứng khả năng giữ dòng tiền bán hàng, tư vấn dịch vụ phù hợp, giảm việc bổ sung hồ sơ tra soát và thu phí tự chọn. Chỉ đề nghị mua gói Điều tra khi giá trị số giờ có thể dành thêm cho công việc khác bù được phí nâng gói. Xem F.1.7 và mục 11.4–11.7.

## 2. Stakeholders & User Needs – Các bên liên quan và nhu cầu người dùng

### 2.1. Stakeholder Identification – Xác định các bên liên quan

Kế toán trực tiếp đối soát. Chủ doanh nghiệp quyết định mua dịch vụ và cho phép sử dụng dữ liệu. Khách mua được ưu tiên bảo vệ và không truy cập Finora. Doanh nghiệp gửi hồ sơ cho bên chịu trách nhiệm, gồm ngân hàng thanh toán đối với tranh chấp thẻ, hãng vận chuyển đối với COD và sàn đối với khoản sàn quyết toán. Nhóm đề nghị VPBank xem xét tài trợ thử nghiệm (mục 11.5 và 11.7). MVP chưa có màn hình riêng cho ngân hàng.

### 2.2. Stakeholder Roles & Responsibilities – Vai trò, trách nhiệm và phạm vi tham gia

**Bảng 3.  Vai trò, thời điểm tham gia và giới hạn quyền**

| Vai trò | Khi nào tham gia | Kết quả và giới hạn quyền | Mã khó khăn |
|---|---|---|---|
| Mai, kế toán bán hàng | Hằng ngày | Xác minh tiền khách, lập nháp và theo từng khoản đến khi có chứng từ. Chỉ ký khi được giao quyền. | P01–P06, P08 |
| Khoa, kế toán tổng hợp | Bàn giao, khóa kỳ | Đối chiếu công nợ với nhật ký chung, giải trình số dư. Có thể ký lần hai nếu được giao và chưa ký lần đầu. | P05, P06 |
| Hà, chủ doanh nghiệp | Duyệt hồ sơ hoặc xem kênh thu | Xem số tiền, căn cứ và phần chưa rõ trước khi ký. Quyết định kênh và từng mục đích sử dụng dữ liệu. | P01, P07, P08 |
| Vận hành kênh | Khi cần chứng từ | Phối hợp với thu ngân, kho và chăm sóc khách hàng. Trả lời ngoài Finora theo yêu cầu có thời hạn. Mai ghi kết quả vào hồ sơ. | P02, P03, P05 |

Quyền xem và ký được cấp theo từng doanh nghiệp (mục 9.3 và 9.6).

### 2.3. User Personas – Chân dung người dùng

Nhóm xây dựng bốn vai trò trên cho một công ty giả định bán dụng cụ làm móng tại TP.HCM, có cửa hàng, kho, gian hàng trên sàn và kênh tự bán. Nhóm chưa phỏng vấn người dùng thật. W01, X01 và W02 là ví dụ do nhóm xây dựng, độc lập với hai doanh nghiệp mô phỏng MCH-011 và MCH-018 [2]. Xem F.2.3 và S1, mục 5.4.

### 2.4. User Pain Points – Các khó khăn của người dùng (P01–P08)

**Bảng 4.  Tám khó khăn và nhu cầu tương ứng**

| Mã | Khó khăn và nguồn | Nhu cầu và kết quả cần thấy | BR chính |
|---|---|---|---|
| P01 | Thu thừa, chậm hoàn [16] | N01. Phân biệt lần thu, đảo và hoàn, biết số còn phải hoàn trước khi liên hệ khách. | BR-03 |
| P02 | Đơn vắng trên bảng kê [3] | N02. Từ danh sách đơn đủ điều kiện, tìm đơn bị bỏ sót và hãng liên quan. | BR-02 |
| P03 | Phí hoặc phạt thiếu căn cứ [11], [14] | N03. Xem công thức, phiên bản hợp đồng và chứng từ còn thiếu. | BR-01, BR-05 |
| P04 | Chưa rõ bên giữ tiền [10], [17] | N04. Biết bên giữ tiền, số ròng, ngày phải nhận và ngày kiểm lại. | BR-01, BR-04 |
| P05 | Chậm phản hồi, đóng sớm [18] | N05. Mỗi khoản mở có người phụ trách, hạn, lịch kiểm và chứng từ để đóng. Đo riêng thời gian làm và thời gian chờ khi thử nghiệm. | BR-03, BR-10, BR-11 |
| P06 | Tiền đã về, sổ vẫn treo [19] | N06. Tách tiền chưa phân bổ và sai sót ghi sổ, tránh đòi lại khoản đã nhận. | BR-02, BR-06 |
| P07 | Khó so sánh các kênh thu. Nhóm giả định từ ý định mở thêm kênh trong khảo sát [9], sẽ kiểm khi thử | N07. So phí, tốc độ và số còn mở trên cùng nhóm giao dịch, tra được đơn trong từng tỷ lệ. | BR-07 |
| P08 | Ký thiếu căn cứ hoặc dùng dữ liệu sai mục đích [1, mục 6.4] | N08. Kiểm đúng phiên bản trước khi ký, cấp quyền riêng cho từng mục đích. | BR-06, BR-08 |

### 2.5. User Needs – Nhu cầu của người dùng (N01–N08)

Bảng ở mục 2.4 ghi nhu cầu N01–N08 cạnh khó khăn tương ứng. N05 tách thời gian thao tác khỏi thời gian chờ. Đây là giả thuyết cần kiểm tra khi thử nghiệm (mục 11.7). Xem kết quả kiểm chứng của từng nhu cầu ở F.2.5.

### 2.6. Pain Point–User Need Mapping – Ma trận liên kết khó khăn và nhu cầu người dùng

Mỗi cặp P và N cùng số thể hiện quan hệ trực tiếp. P01–P06 theo S1. P07 là giả định của nhóm, kiểm qua các quyết định giữ hoặc đổi kênh gần nhất của từng chủ doanh nghiệp. P08 là yêu cầu bảo vệ của đề [1]. Xem F.2.6 để tra nhu cầu hỗ trợ, B.1–B.5 để lần từ bằng chứng tới tiêu chí nghiệm thu và phép thử.

## 3. Business Process Analysis – Phân tích quy trình nghiệp vụ

Chương này phân tích quy trình của phân khúc đã chọn: doanh nghiệp bán lẻ có kế toán theo dõi tiền sàn và COD tự bán.

### 3.1. As-Is Business Process – Quy trình nghiệp vụ hiện tại

Doanh nghiệp có kế toán theo dõi tiền sàn và COD tự bán đi qua năm giai đoạn từ tạo đơn, thực hiện đơn, thu tiền, quyết toán đến đối soát và ghi sổ (Hình 1). Nhóm tổng hợp quy trình từ S1, hướng dẫn của các nhà cung cấp [3], [4], [6] và Phụ lục C của đề [1].

Kế toán kiểm từ đơn đến sao kê và ngược lại. Trong ví dụ của nhóm, X01 cần thu thêm 120.000 đồng khi đổi hàng và W02 của cùng người mua cũng cần thu 120.000 đồng. Một khoản báo Có đúng số tiền vẫn chưa đủ căn cứ để gán cho một trong hai đơn. Xem F.3.1.

### 3.2. Process Gaps & Root Cause Analysis – Phân tích hạn chế và nguyên nhân trong quy trình

**Bảng 5.  Điểm nghẽn, nguyên nhân và chỉ số cần đo**

| Điểm nghẽn | Nguyên nhân | Chỉ số cần đo |
|---|---|---|
| Bỏ sót đơn | Chỉ so tổng trên bảng kê | Số tiền quá hạn và số ngày chậm |
| Sai số phải nhận | Không giữ phiên bản điều khoản | Giá trị khiếu nại được chấp thuận |
| Gán nhầm tiền | Các nguồn dùng mã khác nhau | Số dư phải điều chỉnh, số lần nhắc khách |
| Lỡ hạn | Khoản chờ, khoản cần đòi và lệch sổ nằm chung | Số vụ lỡ hạn, thời gian khách chờ hoàn |
| Đóng sớm | Coi gửi yêu cầu là đã xử lý xong | Số lần bàn giao và làm lại, phút thao tác |

Đây là các rủi ro quy trình, chưa có số đo thiệt hại thực tế. Xem F.3.2 để tra tác động và A.4 để tra 22 mã nguyên nhân ở cấp đơn.

![Hình 1.  Đối soát hiện tại theo vai trò và các khó khăn](diagrams/01-as-is.png)

*Hình 1.  Đối soát hiện tại theo vai trò và các khó khăn*

Các nhánh có thể chạy song song, bước 4 không làm dừng bước 3. Nét đứt chỉ luồng xác minh hoặc kiểm lại. Vòng đỏ là mã khó khăn ở Bảng 4. Nguồn: S1, Bảng 21 và Phụ lục C của đề [1].

### 3.3. To-Be Business Process – Quy trình nghiệp vụ đề xuất

Hình 2 trình bày bảy bước từ chốt dữ liệu đến quyết định về kênh thu theo S1, Bảng 33 và mục 6 của đề [1]. F.3.3 nêu điều kiện chuyển bước. Chương 8 trình bày riêng nhánh có ngoại lệ.

**Vai trò của AI.** AI hỗ trợ đọc tệp và hợp đồng. Hà duyệt điều khoản trước khi dùng. Agent Điều tra nêu căn cứ, phản chứng và phần thiếu. Agent Thu hồi đề xuất cách xử lý trong danh mục cho phép. Mô hình thứ hai rà bản nháp trước khi ký. Nếu không kiểm tra được, hệ thống chặn bản nháp và chuyển sang kiểm thủ công (mục 9.5). Quy tắc tính tiền, ngày, ghép dữ liệu, xếp ưu tiên và khuyến nghị kênh.

**Quyết định của con người.** Kế toán xác nhận nguyên nhân trước khi ký đề nghị tiền hoặc sửa sổ. Mỗi hành động cần người duyệt có tên. Trên 1.000.000 đồng hoặc có sửa sổ thì cần hai người khác nhau. Xin chứng từ 0 đồng cần một người duyệt. Chỉ hẹn kiểm khi còn hạn, lịch rõ và không còn nghi vấn khác. Hẹn kiểm không gửi lệnh, không cần ký (mục 9.3).

### 3.4. As-Is vs. To-Be Comparison – So sánh quy trình hiện tại và quy trình đề xuất

**Bảng 6.  Thay đổi chính so với quy trình hiện tại**

| Hiện tại | Với Finora | Yêu cầu |
|---|---|---|
| Tính tay, dễ bỏ sót đơn ngoài bảng kê | Tính theo hợp đồng có hiệu lực và so hai chiều | BR-01, BR-02 |
| Khoản chờ lẫn với khoản cần đòi | Tách khoản chờ, ưu tiên tiền khách rồi nguy cơ lỡ hạn | BR-03, BR-04 |
| Hỏi qua tin nhắn, khó kiểm lại căn cứ | Dẫn chứng đến nguồn, ký đúng phiên bản | BR-05, BR-06 |
| Có thể đóng ngay khi gửi yêu cầu | Chỉ giảm số dư khi có chứng từ thực hiện | BR-11 |
| So kênh trên các nhóm đơn khác nhau | So cùng nhóm giao dịch, nêu điều kiện đổi kênh | BR-07 |

### 3.5. Proposed User Journey – Hành trình người dùng trên Finora

Mai đi từ Tổng quan đến Hàng đợi, mở Chi tiết, điều tra, trình duyệt và theo dõi sau bàn giao. Khoa đối chiếu sổ. Hà quyết định kênh và cấp quyền riêng nếu sử dụng lại doanh thu. Doanh nghiệp vẫn liên hệ đối tác và ghi sổ ngoài Finora. Xem F.3.5 và các màn hình M01–M10 trong ui/README.md.

![Hình 2.  Quy trình Finora từ chốt dữ liệu đến quyết định về kênh thu](diagrams/02-to-be.png)

*Hình 2.  Quy trình Finora từ chốt dữ liệu đến quyết định về kênh thu*

AI nêu giả thuyết và dẫn chứng, người có quyền quyết định. Nhánh có ngoại lệ được mở rộng ở Hình 5, mục F.8.1. Nguồn: S1, Bảng 33 và mục 6.4 của đề [1].

## 4. MVP Scope, Assumptions & Risks – Phạm vi MVP, giả định và rủi ro

### 4.1. Solution Overview – Tổng quan giải pháp Finora

Kế toán dùng Không gian kế toán để xác định ai còn phải trả, số tiền và chứng từ cần bổ sung. Chủ doanh nghiệp xem cùng dữ liệu để duyệt đề nghị và chọn kênh thu. Quy tắc tính tiền và ngày theo hợp đồng. AI kiểm tra giả thuyết và tìm phản chứng. Người có thẩm quyền duyệt từng hành động và thực hiện bên ngoài Finora (chương 7, mục 8.2 và 9.3).

Chi tiết phạm vi và cách phối hợp giữa hai vai trò ở F.4.1.

### 4.2. MVP Functional Scope – Phạm vi chức năng của MVP

MVP xử lý mọi đơn và đánh giá kênh cho từng doanh nghiệp. Đợt thử ưu tiên sàn và COD. Bản dự thi cho phép kiểm tra cả hai tác nhân AI và các bước kiểm soát. Các gói dịch vụ ở mục 11.3 là đề xuất sau MVP, chưa thu phí.

**Bảng 7.  Bốn bước của MVP và đầu ra kiểm tra được**

| Bước | Đầu ra người dùng kiểm tra được | Yêu cầu |
|---|---|---|
| 4.2.1. Analyze – Phân tích | Theo doanh nghiệp, kỳ và kênh, mở danh sách đơn tạo nên từng khoản đã về, đang về, quá hạn, tiền khách và chênh lệch sổ. | BR-02, BR-07 |
| 4.2.2. Forecast – Dự báo | Số ròng, ngày phải nhận và ngày hết ân hạn kèm công thức, hợp đồng và mốc tính. Trường chưa xác định để trống kèm lý do. | BR-01 |
| 4.2.3. Evaluate – Đánh giá | Đối chiếu hai chiều đơn, lần thu, quyết toán, sao kê và sổ. Tách khoản còn hạn, phân loại nguyên nhân theo 22 mã. AI nêu bằng chứng và phần thiếu. | BR-02, BR-04, BR-05 |
| 4.2.4. Recommend – Đề xuất | Mỗi phát hiện có hướng xử lý, người phụ trách, hạn và điều kiện đóng. Mỗi doanh nghiệp có đề xuất giữ, đổi, thêm hoặc bỏ kênh và đối chiếu phương án VPBank gần nhất khi áp dụng. | BR-03, BR-06, BR-07, BR-11 |

### 4.3. Data Scope & Sources – Phạm vi dữ liệu và nguồn dữ liệu

Gói mô phỏng [2] gồm 2.400 đơn của 40 đơn vị (24 công ty và 16 hộ kinh doanh), chốt lúc 23:59:59 ngày 02/12/2026 theo giờ Việt Nam. Sáu nhóm nguồn gồm đơn và vận đơn, giao dịch thu và hoàn, hợp đồng và lịch, bảng kê và phiên, ngân hàng và quỹ, sổ kế toán. Thiếu tài khoản, phiên hoặc ngày sao kê thì chỉ kết luận trong phạm vi có chứng từ (F.4.3, Bảng 82).

### 4.4. Integration Scope – Phạm vi tích hợp và các hệ thống mô phỏng

MVP đọc tệp bán hàng, vận chuyển, thanh toán, sao kê và sổ. Kế toán có thể tải lên bảng kê và hợp đồng. Bàn giao cho đối tác dùng biên nhận mô phỏng. Dịch vụ AI gọi mô hình thật trên dữ liệu đã che, khi lỗi có thể tiếp tục bằng quy tắc (F.4.4, Bảng 83).

### 4.5. Out-of-Scope & Exclusions – Các chức năng và nghiệp vụ ngoài phạm vi

Finora theo dõi đến khi kiểm được chứng từ kết quả, kể cả khi mới được bù một phần. Người có quyền chuyển tiền, hoàn tiền, gửi khiếu nại và sửa sổ ngoài hệ thống. MVP chưa kết nối trực tiếp hay tự liên hệ đối tác qua nhiều kỳ, không quản lý két, quyết toán thuế, cấp tín dụng hoặc tự đổi kênh (F.4.5, Bảng 84).

### 4.6. Business Assumptions – Các giả định nghiệp vụ

Phụ lục A của đề [1] quy định ngày làm việc từ thứ Hai đến thứ Sáu, trừ 02/09/2026. Nếu không xác định được tuyến thẻ từ phí thực thu, áp biểu nội địa và ghi rõ giả định. Không dùng riêng số giả định này để đòi phí. Biểu phí mô phỏng phải được thay bằng hợp đồng đã xác nhận trước khi áp dụng thực tế.

Đợt thử cần doanh nghiệp có người duyệt thứ hai cho khoản trên 1.000.000 đồng hoặc mọi thay đổi sổ. Kiểm độ phủ dữ liệu trước khi kết luận thiếu tiền và đo lại mốc giả định 6 giờ đối soát mỗi doanh nghiệp mỗi tuần (F.4.6, Bảng 85 và mục 11.7).

### 4.7. Constraints & Dependencies – Ràng buộc và các yếu tố phụ thuộc

Trước khi dùng dữ liệu thật, chủ doanh nghiệp xác nhận phạm vi và quyền ký, kế toán tổng hợp xác nhận cách hạch toán, đầu mối hợp đồng xác nhận biểu phí và hạn khiếu nại. Chủ dịch vụ xác nhận điều kiện thu phí trước khi thương mại hóa. Chưa xác nhận quyền dùng dữ liệu thì chỉ thử trên dữ liệu mô phỏng. Từng hành động phải truy được đến người duyệt. Dữ liệu từng doanh nghiệp được cách ly và việc dùng lại doanh thu cần sự đồng ý riêng (F.4.7, Bảng 86).

### 4.8. Risks & Mitigation Strategies – Rủi ro và phương án giảm thiểu

**Bảng 8.  Rủi ro, dấu hiệu, biện pháp và đầu mối**

| Rủi ro | Dấu hiệu và biện pháp | Đầu mối |
|---|---|---|
| Thiếu dữ liệu | Tệp chưa phủ kỳ, thiếu tài khoản cũ. Dừng kết luận khoản chưa nhận và xin phần thiếu. | Mai |
| Hợp đồng thay đổi | Có hai mức phí hoặc chưa rõ mốc áp dụng. Xác nhận hiệu lực, tính lại và xin duyệt lại. | Vận hành kênh |
| Phản hồi chậm | Hạn sắp đến hoặc chưa biết. Chuyển cho đầu mối được ủy quyền ngay. | Quản lý vận hành |
| Lộ dữ liệu hoặc AI suy diễn | Sai phạm vi, trích dẫn không tồn tại. Chặn đầu ra và kiểm nhật ký đã che. | Người phụ trách dữ liệu |
| Đóng sớm hoặc ghi trùng | Đã duyệt nhưng chưa thấy khoản bù, sổ chưa sửa. Giữ số dư và kiểm chứng từ mới. | Khoa |
| Sai quyết định kênh | Thiếu báo giá, trộn phương thức, mẫu nhỏ. Tách nhóm giao dịch và nêu điều kiện để giữ kênh. | Hà |

Rủi ro về giá trị đầu tư được trình bày riêng ở mục 11.5 và mục 11.7.

## 5. Business Requirements & Prioritisation – Yêu cầu nghiệp vụ và mức độ ưu tiên

Chương này trả lời câu hỏi doanh nghiệp cần đạt kết quả gì và vì sao làm trước. Cách người dùng thao tác để đạt kết quả đó nằm ở chương 6.

### 5.1. Business Requirements Catalogue – Danh mục yêu cầu nghiệp vụ (BR-01–BR-11)

BR là yêu cầu nghiệp vụ. US là yêu cầu người dùng của Mai (M), Khoa (K), Hà (H) và vận hành kênh (V). Cột cuối lược tiền tố US-. AC-M7.2 là tiêu chí chấp nhận thứ hai của US-M7. R chỉ quy tắc ở chương 7–11. T và AI-T chỉ phép thử ở Phụ lục C. M01–M10 là mã màn hình trong ui/README.md.

**Bảng 9.  Mười một yêu cầu nghiệp vụ**

| Mã | Kết quả cần đạt | Nhu cầu | Ưu tiên | MVP | US |
|---|---|---|---|---|---|
| BR-01 | Dự báo số ròng và ngày theo hợp đồng | N02–N04 | Must | Có | M1 |
| BR-02 | Đối chiếu hai chiều, tách khoản chưa rõ | N01–N04, N06 | Must | Có | M2, M3 |
| BR-03 | Ưu tiên tiền khách, chặn hoàn trùng | N01, N05 | Must | Có | M4, M8 |
| BR-04 | Tra soát COD quá hạn, hẹn kiểm khoản còn hạn | N04, N05 | Must | Có | M5, M6 |
| BR-05 | Điều tra có dẫn chứng và phản chứng | N03–N05, N08 | Must | Có | M7 |
| BR-06 | Duyệt đúng quyền và kiểm soát sửa sổ | N01, N05, N06, N08 | Must | Có | K1, H2 |
| BR-07 | Đo hiệu quả và khuyến nghị kênh thu | N07 | Must | Có, trừ AC-H1.1 (mục 5.5) | H1, H3 |
| BR-08 | Cách ly dữ liệu, kiểm tra sự đồng ý | N08 | Must | Có | H4, H5 |
| BR-09 | Tra cứu kinh nghiệm đã xác minh | N05 | Should | Có | K3 |
| BR-10 | Tách thời gian thao tác và chờ | N05 | Could | Một phần | K4 |
| BR-11 | Theo dõi từng phát hiện đến khi có chứng từ đóng | N03–N06, N08 | Must | Một phần | M9, M10, K2, V1 |

“Có” chỉ luồng chính. US-M3 còn thiếu thao tác tại AC-M3.2 (mục 5.5). Bốn đơn thẻ dùng số ròng giả định do chưa rõ tuyến. Khả năng AI tự tìm mâu thuẫn chưa đạt mục tiêu (mục 11.2). Cả 40 doanh nghiệp đều có đánh giá kênh theo quy tắc. Khi chưa có báo giá VPBank, chưa thể kết luận đổi kênh có lợi. Xem căn cứ và phép thử của từng thẻ ở F.5.1. Lỗi an toàn chặn nghiệm thu chức năng liên quan.

### 5.2. Requirement Prioritisation – Phương pháp xác định mức độ ưu tiên

**5.2.1. Tiêu chí ưu tiên.** Một yêu cầu là bắt buộc nếu thiếu nó có thể gây mất tiền khách, sai số tiền hoặc lộ dữ liệu, nếu đề bài bắt buộc, hoặc nếu bước sau cần kết quả đó. Với yêu cầu còn lại, xét mức giảm công, mức cải thiện độ chính xác và cách thay thế thủ công.

**5.2.2. Phân loại theo MoSCoW.** Chín yêu cầu nghiệp vụ bắt buộc (Must) ứng với 18 trong 20 yêu cầu người dùng. Tra cứu tiền lệ (Should) giúp xử lý nhanh hơn. Đo thời gian (Could) có thể làm thủ công. Nhóm chưa thực hiện trong MVP (Won’t) nằm ở mục 4.5.

**5.2.3. Cơ sở xác định mức ưu tiên.** Các yêu cầu cùng mức được sắp theo thứ tự phụ thuộc. Bảng dưới nêu điều kiện chuyển đợt dự kiến. Kết quả thực hiện và các tiêu chí còn thiếu nằm tại mục 5.5.

**Bảng 10.  Bốn đợt triển khai và điều kiện chuyển đợt**

| Đợt | Việc cần làm | Điều kiện chuyển đợt |
|---|---|---|
| 1 | Cách ly dữ liệu trước khi nhập, tính tiền và ngày | Đúng phạm vi, số tiền và ngày khớp tập thực hành. |
| 2 | Chọn việc cần làm trước | Tiền khách đứng đầu, không đòi khoản còn hạn, AI lỗi vẫn xử lý được. |
| 3 | Theo dõi đến khi có kết quả | Từng phát hiện có hướng xử lý, người phụ trách, hạn và điều kiện đóng. |
| 4 | Đo hiệu quả và quyết định kênh | Chỉ số truy được về đơn, tiền lệ lấy từ hồ sơ đã xác minh. |

### 5.3. Requirement Tree – Cây phân cấp yêu cầu

Hình 3 tại F.5.3 nối từng vai trò với yêu cầu, quy tắc và tiêu chí chấp nhận.

### 5.4. Prioritised Business Backlog – Danh sách yêu cầu theo mức độ ưu tiên

Tra 20 yêu cầu người dùng theo mức ưu tiên, đợt triển khai và trạng thái ở F.5.4, Bảng 91. F.5.2 giải thích cách xếp thứ tự.

### 5.5. MVP Coverage & Implementation Status – Phạm vi đáp ứng và trạng thái triển khai của MVP

Trong 20 yêu cầu người dùng, 17 yêu cầu chạy được luồng chính và có kiểm thử tự động liên quan. Ba yêu cầu mới được triển khai một phần. Riêng US-M3 và US-H1 thuộc nhóm 17, mỗi yêu cầu còn một tiêu chí chưa đạt đủ trên màn hình. Người dùng thật chưa nghiệm thu.

**Bảng 11.  Phần đã có và phần còn thiếu của MVP**

| Mã | Đã có | Còn thiếu và cách xử lý hiện tại |
|---|---|---|
| US-M3\* | Giữ riêng khoản chưa phân bổ khi có hai ứng viên. | Chưa xác nhận ghép trực tiếp được (AC-M3.2). Mai nạp lại nguồn có đủ dữ liệu để phân biệt hai đơn. |
| US-H1\* | Tỷ lệ nhận đủ tiền, đúng hạn, phí và khoản còn mở theo kênh, mở được danh sách đơn. | Chưa hiện riêng tỷ lệ khớp đầy đủ và danh sách đơn bị loại khỏi mẫu (AC-H1.1). Hà xem số liệu ở D.8 và tra từng đơn. |
| US-K2 | Bàn giao từng hồ sơ có người nhận, hạn, ghi chú và bản xuất đã che. | Chưa gộp biên bản hoặc chặn bàn giao cả kỳ (AC-K2.2). Khoa rà từng hồ sơ mở. |
| US-V1 | Yêu cầu bổ sung có chứng từ cần cung cấp, mục đích, hạn và người duyệt. | Vận hành trả lời ngoài hệ thống. Mai nhập kết quả. |
| US-K4 | Ghi thời điểm mở, trình, trả lại và đóng. | Đo thủ công số phút thao tác và ghi lý do trả lại trong đợt thử. |

Xem chi tiết tại F.5.5 và bằng chứng kiểm thử liên quan tại B.5.

### 5.6. Business Requirements Traceability – Liên kết giữa vấn đề, nhu cầu và yêu cầu nghiệp vụ

Bảng 12 nêu đường đi trực tiếp từ khó khăn tới yêu cầu người dùng. B.2 liệt kê thêm các yêu cầu nghiệp vụ hỗ trợ. Chẳng hạn, danh sách đơn đủ điều kiện (N02) phục vụ cả dự báo (BR-01) và đối chiếu hai chiều (BR-02).

**Bảng 12.  Từ khó khăn đến yêu cầu nghiệp vụ và User Story**

| Khó khăn | Nhu cầu | Yêu cầu nghiệp vụ | User Story |
|---|---|---|---|
| P01. Khách bị thu thừa, chậm hoàn | N01 | BR-03, BR-06 | US-M4, US-M8, US-H2 |
| P02. Đơn vắng trên bảng kê | N02 | BR-02 | US-M2 |
| P03. Phí, phạt chưa rõ căn cứ | N03 | BR-01, BR-05, BR-11 | US-M1, US-M7, US-M9, US-V1 |
| P04. Chưa rõ bên giữ tiền | N04 | BR-01, BR-04 | US-M1, US-M5, US-M6 |
| P05. Chậm phản hồi, đóng sớm | N05 | BR-03, BR-04, BR-09, BR-10, BR-11 | US-M4, US-M6, US-M9, US-M10, US-K2, US-K3, US-K4, US-V1 |
| P06. Tiền và sổ lệch nhau | N06 | BR-02, BR-06, BR-11 | US-M3, US-K1, US-K2 |
| P07. Chưa biết kênh đáng giữ | N07 | BR-07 | US-H1, US-H3 |
| P08. Ký thiếu căn cứ, dùng sai dữ liệu | N08 | BR-05, BR-06, BR-08, BR-11 | US-M7, US-M9, US-H2, US-H4, US-H5 |

Không khó khăn nào thiếu yêu cầu xử lý. Không User Story nào thiếu khó khăn nguồn. Điểm khác biệt của Finora đi qua US-M3 (P06, BR-02), US-M7 (P08, BR-05) và US-K3 (P05, BR-09): nhiều đơn cùng khớp thì để ngỏ và nêu chứng từ phân định, kế toán giải thích thì chỉ lưu bài học khi Agent giải lại đúng ca đó (AC-M3.1, AC-M7.1, AC-K3.3 và AC-K3.4, AI-T18 và AI-T19). Ma trận đầy đủ tới tiêu chí, phép thử và bằng chứng kiểm thử nằm ở Phụ lục B.

Ví dụ, khi chưa rõ bên giữ tiền (P04), Mai cần biết số ròng và ngày kiểm tiếp (N04). BR-04 yêu cầu tách khoản còn hạn khỏi khoản cần tra soát. Với ORD-02186, US-M6 áp dụng R03 và R07. Tại ngày chốt, số quá hạn bằng 0 đồng. Hẹn kiểm ngày 04/12/2026, chưa lập đề nghị. Xem AC-M6.1–M6.2, phép thử T02, T15 và bằng chứng liên quan tại B.5.

<a id="use-cases"></a>

## 6. Use Cases, User Stories & Acceptance Criteria – Ca sử dụng, yêu cầu người dùng và tiêu chí chấp nhận

Chương này đặc tả cách người dùng tương tác với giải pháp. Kết quả nghiệp vụ và mức ưu tiên nằm ở chương 5.

### 6.1. Actors & System Boundary – Tác nhân và ranh giới hệ thống

Mai lập hồ sơ, Khoa kiểm tra độc lập, Hà duyệt theo thẩm quyền và quyết định cách dùng dữ liệu. Vận hành kênh trả lời bên ngoài Finora. Mai nhập phản hồi. Sàn, hãng vận chuyển, cổng thanh toán và ngân hàng không trực tiếp thao tác trên MVP. AI hỗ trợ điều tra. Người có thẩm quyền thực hiện việc gửi khiếu nại, chuyển tiền và ghi sổ ngoài Finora.

### 6.2. Use Case Diagram – Sơ đồ ca sử dụng

Xem Hình 4 và bảng phân vai ở F.6.2. Sau khi đánh giá phát hiện, kế toán xử lý từng nghĩa vụ ở UC04. Chỉ chuyển sang duyệt, xin chứng từ hoặc tra tiền lệ khi đủ điều kiện. UC11 kiểm tra trước mọi truy xuất dữ liệu.

### 6.3. Use Case Specifications – Đặc tả ca sử dụng

Người dùng đăng nhập, chọn doanh nghiệp và ngày chốt theo R01. Cột cuối ghi số hiệu yêu cầu người dùng, M4 nghĩa là US-M4. Tra điều kiện, các bước và ngoại lệ của từng ca theo mã UC tại F.6.3.

**Bảng 13.  Mười một ca sử dụng**

| Mã | Tác nhân | Quyết định hoặc kết quả | Yêu cầu |
|---|---|---|---|
| UC01 | Mai | Đối chiếu hai chiều. Ghi số ròng, ngày phải nhận hoặc lý do để trống. | M1–M3 |
| UC02 | Mai | Ưu tiên tiền khách rồi đến nguy cơ quá hạn phản hồi. Tách khoản được phép chờ. | M4 |
| UC03 | Mai, AI | Nêu giả thuyết, nguồn và phản chứng. Nếu AI lỗi, Mai kiểm thủ công. | M7 |
| UC04 | Mai, Khoa | Xác nhận, sửa hoặc bác kết quả. Chọn một hướng cho mỗi nghĩa vụ. | M5, M6, M8, M9, K1 |
| UC05 | Mai, Khoa, Hà | Ký đúng phiên bản theo R08. Bàn giao mô phỏng một lần, chưa xác nhận đã trả tiền. | H2 |
| UC06 | Mai, Khoa | Theo dõi số còn mở, người phụ trách và ngày kiểm. Chỉ đóng khi đủ chứng từ. | M10, K2, K4 |
| UC07 | Vận hành, Mai | Sau một chữ ký cho yêu cầu 0 đồng, vận hành lấy chứng từ bên ngoài, Mai nhập kết quả. | V1 |
| UC08 | Hà | Xem từng đơn trong chỉ số, phương án VPBank và điều kiện đổi kênh. | H1, H3 |
| UC09 | Hà | Cấp hoặc rút quyền theo từng mục đích. Kiểm phiên bản trước khi dùng. | H4 |
| UC10 | Khoa | Tra cứu vụ đã xác minh cùng doanh nghiệp trong 30 ngày. Vụ mới cần chứng từ riêng. | K3 |
| UC11 | Hệ thống | Kiểm phạm vi, che dữ liệu người mua và lưu nhật ký. Sai quyền thì từ chối. | H5 |

### 6.4. Sales Accountant User Stories – Yêu cầu của kế toán bán hàng

Mỗi yêu cầu nêu vai trò, việc cần làm và mục đích. Trong tiêu chí chấp nhận (AC), Given nêu bối cảnh, When nêu thao tác và Then nêu kết quả phải kiểm. Mỗi dòng Examples là một tình huống riêng. Số liệu lấy từ gói mô phỏng [2], trừ khi có chú thích.

Từ báo cáo, người dùng mở được chứng từ gốc và quay lại đúng bộ lọc. Khi ký phải thấy căn cứ, rủi ro và phần chưa rõ. Từ chối phải có lý do. Biên nhận và lịch sử phiên bản cho phép truy lại việc bàn giao và số liệu tại ngày chốt. Tra các thẻ còn lại ở F.6.4 và tình trạng triển khai ở 5.5. AC-M3.2 còn cần nạp lại nguồn đã bổ sung, chưa thể xác nhận ghép trực tiếp trên màn hình.

US-M1  **As a** kế toán bán hàng (Mai), **I want** xem số ròng và ngày phải nhận của từng đơn, kèm công thức và phiên bản hợp đồng đã dùng, **so that** tôi biết khi nào cần xin thêm chứng từ, và chỉ trình đòi đúng số còn thiếu khi đã hết ân hạn và đủ căn cứ.

US-M2  **As a** kế toán bán hàng (Mai), **I want** đối chiếu từ đơn đến sao kê và ngược lại từ sao kê về đơn, **so that** tôi phát hiện đơn bị thiếu tiền dù tổng phiên đã khớp.

US-M3  **As a** kế toán bán hàng (Mai), **I want** xem các đơn có thể khớp với một khoản báo Có và giữ khoản đó ở mục chưa phân bổ khi chưa đủ chứng từ, **so that** tôi không gán nhầm và không nhắc khách đã trả.

US-M4  **As a** kế toán bán hàng (Mai), **I want** mở một danh sách đã xếp theo tiền khách, hạn phản hồi rồi mới đến giá trị, **so that** tôi xử lý trước việc có thể làm khách thiệt hoặc mất quyền khiếu nại.

US-M5  **As a** kế toán bán hàng (Mai), **I want** lập yêu cầu tra soát với đúng hãng, theo số ròng sau phí và kèm chứng từ đã thu, **so that** hãng xử lý được ngay và tôi không đòi sai số.

<a id="us-m6"></a>

#### US-M6. Hẹn kiểm khi còn trong hạn (No Action, Wait)

**Khó khăn (Pain Point).** P04, P05. Khoản còn hạn bị tra soát sớm làm tốn công hai bên. Khoản chờ không có ngày kiểm lại thì bị quên.

**Ưu tiên (Priority).** Must · BR-04 · MVP: Có

> **As a** kế toán bán hàng (Mai), **I want** thấy rõ khoản nào chỉ cần chờ và ngày phải kiểm lại, **so that** tôi không gửi yêu cầu thừa và không quên khoản đó khi đến hạn.

**Luồng nghiệp vụ (Business Flow).** Lịch rõ, còn trong hạn hoặc ân hạn, không có nghi vấn khác → chờ theo lịch → nạp nguồn mới, đến hẹn hệ thống tự kiểm lại. Đây là trường hợp “No action, wait”.

**Quy tắc nghiệp vụ (Business Rules).** R03 xác định ngày hết ân hạn và kiểm lại vào ngày lịch liền sau. R07 chỉ cho chờ khi lịch rõ và không có nghi vấn khác. Không lập đề nghị, không cần chữ ký.

**AC-M6.1 · Còn ân hạn**

```gherkin
Given GHTK đã thu 134.000 đồng, số ròng 120.990 đồng, hết ân hạn ngày 03/12/2026
And ngày chốt là 02/12/2026, không có nghi vấn khác
When Mai mở hồ sơ
Then số quá hạn là 0 đồng và ngày kiểm lại là 04/12/2026
And không có nút trình duyệt, đòi tiền hay hoàn tiền
```

**AC-M6.2 · Đến hẹn kiểm**

```gherkin
Given ORD-02186 đến ngày kiểm 04/12/2026 và <tình trạng>
When hệ thống kiểm lại hồ sơ
Then hồ sơ chuyển sang <bước tiếp>
Examples (tình trạng · bước tiếp):
đã về 120.990 đồng, công nợ và nhật ký chung khớp · đóng
đã về 120.990 đồng, sổ còn lệch · giữ mở, xử lý theo US-K1
sao kê chưa phủ đến 04/12 · xin bổ sung nguồn
nguồn đủ, chưa có ghi Có · quá hạn 120.990 đồng, giao Mai
```

**Kiểm chứng (Verification Reference).** Ca C. ORD-02186, PAY-002183, SHP-000136, CTR-0210. Phép thử T02, T15. Màn hình M08.

US-M7  **As a** kế toán bán hàng (Mai), **I want** nhận giả thuyết nguyên nhân kèm nguồn, phản chứng và chứng từ còn thiếu, **so that** tôi biết vì sao có chênh lệch và cần hỏi thêm điều gì trước khi quyết định.

<a id="us-m8"></a>

#### US-M8. Bảo vệ tiền của khách hàng

**Khó khăn (Pain Point).** P01. Khách bị trừ tiền hai lần phải chờ, hoặc được hoàn hai lần vì lệnh cũ còn đang xử lý.

**Ưu tiên (Priority).** Must · BR-03 · MVP: Có

> **As a** kế toán bán hàng (Mai), **I want** biết chính xác khách còn được hoàn bao nhiêu trên từng lần thu, **so that** tôi trình hoàn đúng một lần, đúng số khách đã trả.

**Luồng nghiệp vụ (Business Flow).** Tách từng lần thu → loại bản phát lại → trừ phần đã hoàn tất → chặn khi lệnh hoàn đang chờ → trình hoàn theo số khách đã trả.

**Quy tắc nghiệp vụ (Business Rules).** R05 tính phần còn hoàn theo từng lần thu, trừ phần đã hoàn tất, không giảm bởi phí cổng. R08 chặn đề nghị trùng và yêu cầu hai người khi sửa sổ hoặc trên 1.000.000 đồng.

**AC-M8.1 · Thu hai lần**

```gherkin
Given ORD-00373 trị giá 931.000 đồng bị thu đủ hai lần, mã PAY-000368 và PAY-000369
And chưa có giao dịch đảo hoặc hoàn
When Mai mở hồ sơ
Then số còn phải hoàn khách là 931.000 đồng, hiện tách với số ròng nhận thừa 922.807 đồng
And hồ sơ được xếp vào nhóm tiền khách
```

**AC-M8.2 · Đang chờ hoàn**

```gherkin
Given ORD-00373 bị thu thừa 931.000 đồng ở PAY-000369
And đã có lệnh hoàn 400.000 đồng cho PAY-000369 ở trạng thái đang chờ
When Mai định lập đề nghị hoàn mới
Then hệ thống chặn đề nghị mới, hiện khách vẫn còn 931.000 đồng
And hẹn kiểm vào ngày làm việc kế tiếp
```

**AC-M8.3 · Hoàn một phần**

```gherkin
Given ORD-00373 bị thu thừa 931.000 đồng ở PAY-000369
And lệnh hoàn 400.000 đồng cho PAY-000369 đã hoàn tất
When hệ thống tính lại
Then khách còn được hoàn 531.000 đồng
```

**Kiểm chứng (Verification Reference).** Ca B. ORD-00373, PAY-000368, PAY-000369, STL-00203, BNK-000512. Phép thử T06, T07, AI-T10. Màn hình M03, M05, M06.

US-M9  **As a** kế toán bán hàng (Mai), **I want** xác nhận, sửa hoặc bác kết quả điều tra rồi chọn một hướng xử lý có người, hạn và điều kiện đóng, **so that** mỗi phát hiện dẫn tới một việc cụ thể thay vì dừng ở lời giải thích.

US-M10  **As a** kế toán bán hàng (Mai), **I want** ghi phản hồi của đối tác và thấy phần còn mở, người phụ trách, ngày kiểm tiếp, **so that** tôi theo đến khi tiền về hoặc có lý do đóng rõ ràng.

US-M10 đã có luồng chính. Mai tự liên hệ đối tác và ghi phản hồi. Xem mục 8.8.

### 6.5. General Accountant User Stories – Yêu cầu của kế toán tổng hợp

Tra thẻ và tiêu chí tại F.6.5. MVP hỗ trợ bàn giao từng hồ sơ. Việc chặn bàn giao cả kỳ và tự đo thời gian thao tác còn trong kế hoạch.

US-K1  **As a** kế toán tổng hợp (Khoa), **I want** thấy riêng những vụ tiền đã đúng mà sổ còn sai, kèm bút toán cần xem xét, **so that** tôi sửa đúng chỗ và không ai đi đòi tiền nữa.

US-K2  **As a** kế toán tổng hợp (Khoa), **I want** nhận danh sách khoản còn mở với số tiền, lý do, người phụ trách, hạn và chứng từ, **so that** tôi giải trình được số dư chuyển kỳ mà không phải hỏi lại Mai.

US-K3  **As a** kế toán tổng hợp (Khoa), **I want** xem các vụ tương tự đã xác minh trong cùng doanh nghiệp, **so that** tôi nhận ra lỗi lặp lại sớm mà không áp nhầm kết luận cũ.

US-K4  **As a** kế toán tổng hợp (Khoa), **I want** xem thời gian xử lý và lý do hồ sơ bị trả lại, **so that** tôi biết bước nào cần cải tiến.

### 6.6. Business Owner User Stories – Yêu cầu của chủ doanh nghiệp

Tra thẻ và tiêu chí tại F.6.6. Khi sửa sổ hoặc khi tổng giá trị hành động vượt 1.000.000 đồng, cần hai người khác nhau ký, kế toán ký trước. Nếu căn cứ thay đổi thì phải duyệt lại.

US-H1  **As a** chủ doanh nghiệp (Hà), **I want** xem tỷ lệ nhận đủ, đúng hạn, phí và khoản còn mở theo kênh, mở được danh sách đơn phía sau, **so that** tôi tin con số trước khi quyết định.

US-H2  **As a** chủ doanh nghiệp (Hà), **I want** thấy hành động, số tiền, căn cứ, phần chưa rõ và người ký trước trên một màn hình, **so that** tôi ký trong ít phút và chịu trách nhiệm đúng nội dung đã xem.

US-H3  **As a** chủ doanh nghiệp (Hà), **I want** nhận khuyến nghị giữ, đổi, thêm hoặc bỏ cho từng kênh, có so với phương án VPBank gần nhất, **so that** tôi đổi khi có lợi và biết còn thiếu báo giá nào.

US-H4  **As a** chủ doanh nghiệp (Hà), **I want** cấp riêng từng mục đích, xem trước trường dữ liệu và rút lại bất cứ lúc nào, **so that** dữ liệu chỉ được dùng cho việc tôi đã đồng ý.

US-H5  **As a** chủ doanh nghiệp (Hà), **I want** mỗi người chỉ thấy dữ liệu của doanh nghiệp được giao và thông tin người mua luôn được che, **so that** tôi yên tâm giao việc đối soát.

### 6.7. Channel Operations User Stories – Yêu cầu của nhân viên vận hành kênh

Tra thẻ và tiêu chí tại F.6.7. Vận hành nhận yêu cầu và trả lời bên ngoài Finora. Mai nhập phản hồi và chứng từ.

US-V1  **As a** nhân viên vận hành kênh, **I want** nhận yêu cầu ghi rõ chứng từ nào, để chứng minh điều gì, trước hạn nào, **so that** tôi lấy đúng ngay lần đầu và kịp hạn của đối tác.

## 7. Business Rules & Parameters – Quy tắc nghiệp vụ và tham số đối soát

Chương này là nơi định nghĩa quy tắc tính tiền, tính ngày và đối chiếu (R01–R06). Quy tắc ưu tiên, phê duyệt và dữ liệu (R07–R09) nằm ở chương 9. Quy tắc chỉ số và kênh (R10–R11) nằm ở chương 10. R12 nằm ở chương 11, R13 nằm ở chương 8. Danh mục tra cứu nhanh nằm ở Phụ lục A.

### 7.1. Business Rule Framework – Nguyên tắc xây dựng và thứ tự ưu tiên nguồn quy tắc

Khi có khác biệt, ưu tiên giải đáp chính thức đã công bố, tiếp đến đề [1], gói dữ liệu [2] và cuối cùng là giả định của nhóm. Mỗi kết quả phải truy được chứng từ, phiên bản hợp đồng và thời điểm tính. Thiếu căn cứ thì ghi lý do, để trống giá trị chưa biết (F.7.1).

### 7.2. Data Scope & Cut-off Rules (R01) – Quy tắc phạm vi dữ liệu và thời điểm chốt

Chốt lúc 23:59:59 ngày 02/12/2026, giờ Việt Nam. Dùng ngày ghi sổ ngân hàng, loại chứng từ sau mốc chốt khỏi kết luận tại thời điểm đó. Tiền vào ví chưa chứng minh tiền về ngân hàng. Phải có ghi Có hoặc cấn trừ đúng nghĩa vụ. Thiếu sao kê thì xin bổ sung (F.7.2).

### 7.3. Contractual Net Calculation (R02) – Quy tắc tính số tiền ròng theo hợp đồng

**Cơ sở bán** = giá niêm yết − giảm giá của doanh nghiệp. **Số khách phải trả** = cơ sở bán − giảm giá của nền tảng + cước khách chịu.

**Số ròng theo hợp đồng** = cơ sở bán + trợ giá sàn + cước khách trả − phí xử lý − hoa hồng − khấu trừ khi quyết toán − cước doanh nghiệp chịu.

Chọn đúng doanh nghiệp, nhà cung cấp, phương thức và khoảng hiệu lực, tính cả hai ngày biên. Với thẻ, đối chiếu phí giao dịch và phí quyết toán để nhận diện tuyến. Chỉ một tuyến có phí khớp chứng từ thì dùng tuyến đó. Còn lại dùng biểu nội địa như Phụ lục A của đề, ghi rõ giả định và chưa đòi phí. Nếu hai nguồn chỉ hai tuyến khác nhau, đây là cách xử lý do nhóm chọn.

Tính phí xử lý và phí thanh toán sàn trên số thực thu, cộng phí cố định từng giao dịch theo hợp đồng. Tính hoa hồng và khấu trừ trên cơ sở bán. Mức 150 điểm cơ bản (1,5%) khấu trừ của hộ trên sàn là điều khoản mô phỏng. Thu nhiều lần vẫn chỉ tính tiền hàng một lần.

Làm tròn riêng từng phí đến đồng, nửa đồng làm tròn lên. Vì dữ liệu đã là số nguyên đồng, dung sai bằng 0 đồng. Lệch 1 đồng cần kiểm tra, chưa đủ để đòi tiền. Ví dụ ORD-00047 có số ròng 436.000 − 6.540 − 11.000 = **418.460 đồng**. Xem F.7.3 và A.3.

### 7.4. Expected Payout & Settlement Rules (R03) – Quy tắc xác định ngày nhận tiền và thời hạn quyết toán

Chỉ lập lịch chính thức khi thu thành công hoặc hãng xác nhận đã thu COD. Dùng giờ hoàn tất, thiếu mới dùng giờ khởi tạo. Với COD, dùng giờ đặt đơn. Nếu là ngày nghỉ hoặc đến hay qua giờ chốt, dời một lần đến ngày làm việc kế tiếp. Cộng số ngày làm việc theo hợp đồng, riêng COD cộng 7. Lịch mô phỏng tính thứ Hai đến thứ Sáu, trừ 02/09/2026. Chỉ quá hạn khi ngày chốt **sau** ngày phải nhận cộng một ngày làm việc. Kiểm lại vào ngày lịch kế tiếp (F.7.4).

**Bảng 14.  Hai ví dụ tính ngày COD**

| Đơn COD | Ngày gốc đã điều chỉnh | Phải nhận / hết ân hạn | Quyết định ngày 02/12 |
|---|---|---|---|
| ORD-00047 | 02/09 nghỉ → 03/09 | 14/09 / 15/09 | Quá hạn, trình tra soát. |
| ORD-02186 | 21/11, thứ Bảy → 23/11 | 02/12 / 03/12 | Đến hạn hôm nay, chờ và kiểm lại 04/12. |

### 7.5. Matching & Reconciliation Rules (R04) – Quy tắc ghép và đối chiếu dữ liệu

**Ghép hai chiều trong cùng doanh nghiệp.** Từ mã đơn, kiểm mã tham chiếu của cổng. Chỉ ưu tiên mã cổng khi duy nhất và đúng kênh. Dùng nhà cung cấp và mã giao dịch để tìm dòng quyết toán, mã phiên để kiểm tổng, mã tham chiếu ngân hàng và tài khoản để xác nhận tiền về. Lần ngược từ sao kê để tìm khoản chưa phân bổ. So cả danh sách đơn đủ điều kiện với bảng kê để phát hiện đơn bị bỏ sót.

**Chuyển khoản trực tiếp chưa xác nhận và chưa quyết toán.** Chỉ xét ghi Có đúng số từ ngày khởi tạo D đến hết D+5 ngày lịch, kể cả hai đầu. Khoảng này dự phòng cuối tuần và ghi nhận muộn. Mỗi bên chỉ có một ứng viên phù hợp mới được ghép. Nếu nhiều nghĩa vụ cùng số tiền, giữ chưa phân bổ và xin chứng từ về mục đích chuyển. Khoảng tìm kiếm này không kéo dài hạn thanh toán. Khi thử nghiệm, đối chiếu với các cặp đã xác minh để đếm giao dịch đúng bị bỏ sót sau D+5 và trường hợp trùng số phát sinh khi mở rộng khoảng tìm kiếm.

**Phân bổ một lần.** Hai đơn phải nhận 200.000 và 300.000 đồng nhưng nhận 180.000 và 320.000 đồng. Tổng phiên khớp vẫn còn một đơn thiếu và một đơn thừa 20.000 đồng. Giữ điều chỉnh chưa rõ đơn ở cấp kỳ. Cùng mã và nội dung chỉ tính một lần. Cùng mã nhưng khác nội dung thì lưu cả hai để xác minh (F.7.5).

### 7.6. Open Balance & Exposure Calculation (R05) – Quy tắc xác định số dư và giá trị chênh lệch còn mở

**Bảng 15.  Cách tính bốn đại lượng tiền**

| Đại lượng | Cách tính và điều kiện dừng |
|---|---|
| Tiền còn phải hoàn khách | Số thu thừa của từng giao dịch trừ phần đã hoàn tất đúng giao dịch. Không trừ phí cổng. Lệnh đang chờ hoặc chứng từ mâu thuẫn thì chặn hoàn mới. |
| Chênh ròng còn mở | Quyền hưởng ròng đã điều chỉnh trừ số thực nhận cùng nghĩa vụ. Dương là thiếu, âm là thừa. Tách phần chưa đến hạn. Chưa phân bổ được thì ghi chưa xác định. |
| Số đề nghị | Hoàn đủ phần còn nợ khách. Tra soát COD theo số ròng còn thiếu sau phí. Xin chứng từ có giá trị hành động 0 đồng, vẫn hiện số nghi vấn. Không cộng tiền khách và phần ròng thừa của cùng lần thu. |
| Lệch sổ | Tiền về đủ vẫn có thể phải sửa sổ. Chỉ giảm dư khi có chứng từ bù trừ hoặc tiền về phân bổ đúng một lần. Mở lại khi có giao dịch đảo hoặc bằng chứng mới. |

Xem F.7.6 về phân bổ giữa đơn, phiên và sao kê.

### 7.7. Exception Classification & Root Causes (R06) – Phân loại ngoại lệ và xác định nguyên nhân

Giữ mọi phát hiện và nghĩa vụ liên quan. Mã chính của đơn lấy theo một bảng thứ tự nhãn cố định. R07 chỉ xếp thứ tự xử lý giữa các hồ sơ. Tra 22 mã tại A.4 và đầu mối tại F.7.7. Thiếu căn cứ thì ghi “chưa xác minh”, người phụ trách và ngày kiểm. Chỉ dùng NONE khi đủ căn cứ khớp. Với IN_TRANSIT, hẹn kiểm lại.

### 7.8. Evidence Requirements – Yêu cầu về chứng cứ và điều kiện kết luận

**Bảng 16.  Căn cứ kết luận theo dấu hiệu**

| Dấu hiệu | Căn cứ và quyết định |
|---|---|
| Khách báo bị trừ hai lần dù phiên khớp | Ưu tiên kiểm từng lần thu, giao dịch đảo và hoàn. Phân biệt bản ghi phát lại với hai giao dịch thực. |
| Hãng báo đã chuyển | So phiên, tài khoản đích, ngày và ghi Có. Nếu mâu thuẫn, xin chứng từ trước khi đòi. |
| Phí lệch hoặc tiền đủ mà sổ còn dư | So biểu hiệu lực, thành phần phí và cách ghi sổ. Chỉ đòi đối tác khi chứng minh được khoản trừ sai. |

Thiếu chứng cứ cho một khoản không làm mất kết luận độc lập về khoản khác. Lưu kết quả trước khi tính lại (F.7.8).

### 7.9. Business Rule Parameters & Rationale – Tổng hợp giá trị tham số, ngưỡng, dung sai và căn cứ lựa chọn

**Bảng 17.  Tham số chính và lý do chọn**

| Quy tắc | Giá trị và lý do |
|---|---|
| R01–R06 | Mốc chốt, công thức và lịch theo Phụ lục A của đề [1]. Dung sai 0 đồng và khoảng tìm D đến D+5 do nhóm chọn theo mục 7.3 và 7.5. |
| R07, mục 8.8, 9.2 | Cảnh báo khi còn tối đa 2 ngày làm việc để lấy chứng từ và ký. Nhắc tranh chấp sau 5 ngày làm việc từ thông báo, kiểm hoàn đang chờ vào ngày làm việc kế tiếp để ưu tiên tiền khách. Theo hạn hợp đồng nếu sớm hơn. |
| R08 | Mỗi hành động cần người duyệt đích danh. Trên 1 triệu đồng hoặc sửa sổ cần hai người theo mục 6.4 của đề. Đề nghị xin chứng từ 0 đồng vẫn cần ký khi bàn giao. |
| Mục 9.5 | Bản nháp từ 0,35 đến dưới 0,80 dừng ký để kiểm. Từ 0,80 hoặc thiếu điểm thì chặn. Đây là hai ngưỡng thử để phân biệt yêu cầu kiểm lại với loại bỏ đề xuất. Điểm không phải xác suất sai (9.5). |
| R10–R11 | Tuổi khoản mở 0–5, 6–20 và trên 20 ngày làm việc để tách khoảng một tuần và một tháng. Chỉ xét đổi kênh nếu lợi ích sau chi phí chuyển đổi dương. |
| R12, mục 8.9, 11.7 | Thử giảm ít nhất 20% thời gian và dùng lại ít nhất 50% giờ tiết kiệm để bù công kiểm. Hai hồ sơ độc lập trong 30 ngày lịch mới cảnh báo lặp, tránh đếm bản ghi trùng. |

Xem A.2 về các giá trị biên, A.3 về biểu hợp đồng và F.7.9 về lịch rà soát. Khi thử nghiệm, ghi riêng bản sai lọt qua và bản đúng bị chặn theo từng khoảng điểm. Dùng kết quả để rà ngưỡng, luôn giữ các kiểm soát bắt buộc.

## 8. Exception Investigation & Resolution – Điều tra và xử lý ngoại lệ

### 8.1. Exception Investigation Workflow – Quy trình điều tra ngoại lệ

Quy tắc tính số tiền. AI hỗ trợ điều tra. Mai đánh giá kết quả rồi chọn hướng cho từng nghĩa vụ. Người có quyền duyệt trước khi bàn giao. Mai và Khoa theo dõi đến khi đủ chứng từ đóng hồ sơ. Hình 5 tại F.8.1 mô tả cả các nhánh quay lại điều tra (US-M7, US-M9, US-M10, US-K2 và US-V1).

### 8.2. AI-Assisted Investigation – Điều tra có sự hỗ trợ của AI

AI chỉ đọc dữ liệu được phép của cùng doanh nghiệp, đã che thông tin người mua. AI đối chiếu giả thuyết với số tiền, thời điểm và 22 mã nguyên nhân ở A.4, rồi tìm chứng cứ có thể bác bỏ giả thuyết. Phép thử phân bổ theo R04 chỉ giúp kiểm tra một cách ghép. Còn phản chứng chưa giải quyết thì chưa trình đòi tiền. Khi AI lỗi, Mai kiểm chứng từ thủ công theo mục 9.5.

### 8.3. Investigation Findings – Cấu trúc kết quả điều tra

Mỗi phát hiện ghi nguyên nhân và mức chắc chắn (đã xác minh, nghi vấn, chưa rõ), số nghi vấn và số đủ căn cứ đề nghị, dẫn chứng đến từng trường, phản chứng, phần còn thiếu, bên có nghĩa vụ và hạn. Ghi rõ mục nào chưa biết (F.8.3).

### 8.4. Finding Review & Decision Rules (R13) – Quy tắc đánh giá và ra quyết định sau điều tra

**R13.1.** Mai có thể xác nhận, sửa hoặc bác bỏ kết quả. Khi sửa hoặc bác bỏ, Mai ghi lý do. Nếu bác bỏ, hồ sơ chuyển sang kiểm thủ công, giữ người phụ trách và hạn. Muốn tính lại số tiền, Mai phải bổ sung chứng từ mới. Có thể lập nháp trước, nhưng để ký và bàn giao đề nghị tiền hoặc sửa sổ, kế toán có tên phải xác nhận nguyên nhân trên căn cứ hiện hành. Căn cứ đổi thì xác nhận lại.

**R13.2.** Mỗi nghĩa vụ chỉ có một hướng xử lý tại một thời điểm, kèm người phụ trách, ngày kiểm tiếp và điều kiện đóng. Nếu vừa phải hoàn khách vừa phải sửa sổ, theo dõi riêng từng phần.

**R13.3.** Xác nhận ở mức nghi vấn chưa đủ để đòi tiền. Nếu thiếu căn cứ, còn phản chứng, đã hết quyền yêu cầu hoặc chưa biết hạn khiếu nại khoản phạt hay tranh chấp, chỉ xin chứng từ 0 đồng, có người phụ trách và hạn bổ sung. Hẹn kiểm chỉ dùng khi đủ các điều kiện R07. Hai hướng này không cần xác nhận nguyên nhân. Với COD, khi có bằng chứng hãng đã thu và hết ân hạn mà chưa trả, có thể tra soát theo R03 (F.8.4).

### 8.5. Resolution & Action Recommendations – Phương án xử lý theo từng loại phát hiện

**Bảng 18.  Sáu hướng xử lý và điều kiện**

| Hướng | Điều kiện và số tiền | Cách xử lý, ví dụ |
|---|---|---|
| Hoàn khách trước | Tính riêng từng lần thu thừa, trừ phần đã hoàn tất, không trừ phí cổng. Chặn đề nghị mới nếu lệnh cũ còn chờ hoặc chứng cứ mâu thuẫn. | ORD-00373 cần hoàn 931.000 đồng. Nếu đã hoàn 400.000 đồng như ca thử AC-M8.3, chỉ còn 531.000 đồng. |
| Tra soát hoặc khiếu nại | Đối tác quá hạn trả hoặc trừ sai và còn quyền khiếu nại. | Đòi số ròng còn thiếu hoặc đúng phần trừ sai. ORD-00047 tra soát J&T 418.460 đồng. |
| Sửa sổ | Tiền đúng, sổ sai. Nêu trường, tài khoản và chứng từ. | ORD-00315 ghi bổ sung phí 2.042 đồng. Luôn hai người ký. |
| Xin chứng từ | Thiếu điều khoản, mã giao dịch hoặc mốc thời gian. | Mai nêu tài liệu cần lấy, mục đích, người giữ và hạn. Đề nghị 0 đồng, một người duyệt. |
| Hẹn kiểm | Còn trong hạn, lịch rõ, không có nghi vấn khác. | ORD-02186 còn 120.990 đồng. Kiểm lại 04/12/2026, không gửi yêu cầu, không cần chữ ký. |
| Đóng hồ sơ | Tiền, nghĩa vụ với khách và sổ đều khớp, đủ chứng từ. | Mai ghi lý do đóng. Mở lại đúng phần phát sinh nếu có chứng từ trái với kết luận cũ. |

Chưa loại trừ khả năng đã thu thì không nhắc khách trả thêm. F.8.5 nêu đủ 11 nhóm phát hiện, gồm cả tiền bị giữ, khoản Có chưa phân bổ, tranh chấp thẻ và chênh lệch quỹ. Áp dụng thẩm quyền và số chữ ký ở mục 9.3.

### 8.6. Ownership & Escalation – Phân công trách nhiệm và chuyển cấp xử lý

Mai theo dõi hoàn tiền và tra soát. Kiểm lệnh hoàn chờ vào ngày làm việc kế tiếp, chuyển người ký nếu quá mốc. Khi có hai chứng từ mâu thuẫn về khoản Có, chuyển Khoa. Khoa phụ trách sửa sổ và báo Hà nếu thiếu người ký thứ hai. Vận hành kênh thu thập chứng từ và báo Mai nếu không lấy được. Hà quyết định việc chấp nhận tổn thất hoặc đổi kênh, ghi rõ lý do (F.8.6).

### 8.7. Case Lifecycle – Vòng đời hồ sơ

Hồ sơ cần xác minh, chờ theo lịch hoặc chờ duyệt tùy căn cứ. Sau khi đủ chữ ký, hệ thống bàn giao mô phỏng một lần và theo dõi kết quả. Hình 6 và Bảng 106 tại F.8.7 nêu điều kiện chuyển trạng thái.

### 8.8. Follow-up, Closure & Reopening – Theo dõi, đóng và mở lại hồ sơ

Biên nhận chỉ xác nhận bàn giao. Nếu đối tác đồng ý bù 100.000 đồng nhưng mới có chứng từ nhận 60.000 đồng, Mai tiếp tục theo dõi 40.000 đồng theo hạn gốc. Nếu đối tác từ chối, giữ số còn mở, điều tra và xác nhận lại nguyên nhân. Nếu không phản hồi sau 5 ngày làm việc hoặc tới hạn hợp đồng sớm hơn, hệ thống nhắc Mai và nêu người nhận chuyển cấp. Mai liên hệ bên ngoài. Mốc 5 ngày là tham số nội bộ tham khảo [18].

Đến ngày hẹn, hệ thống kiểm sao kê đã phủ đến ngày đó chưa. Chưa phủ thì xin bổ sung nguồn, đủ nguồn thì đối chiếu lại. Nếu giao dịch bị đảo, lệnh hoàn thất bại hoặc nghĩa vụ xuất hiện lại, chỉ mở lại phần liên quan. MVP bàn giao từng hồ sơ, chưa chặn bàn giao cả kỳ (AC-K2.2). Xem F.8.8.

### 8.9. Verified Precedents – Tra cứu và sử dụng tiền lệ đã xác minh

Trong cùng doanh nghiệp, hai hồ sơ khác nhau đã xác minh trong 30 ngày lịch từ D−29 đến D, cùng đối tác, nguyên nhân và bước xử lý, là căn cứ cảnh báo lỗi lặp. Bài học phải được kế toán có tên xác nhận trước khi dùng cho đơn sau. Khi kế toán bác bỏ, tạm ngừng bài học đã dùng để kiểm lại. Mỗi vụ vẫn cần chứng từ riêng (F.8.9). Trên dữ liệu mô phỏng, sau khi kế toán giải thích một ca, AI đề xuất đúng 12/12 đơn cùng kiểu và để ngỏ 6/6 đơn dễ nhầm.

### 8.10. End-to-End Worked Example – Ví dụ nghiệp vụ xuyên suốt với ORD-00655

Doanh nghiệp phải nhận 146.100 đồng, đã nhận 131.100 đồng. Dòng STL-00513-006 ghi phạt 15.000 đồng. Khách nhận lúc 10:31, sớm hơn giờ hẹn 10:51, nhưng chưa biết cửa hàng giao cho hãng lúc nào. Mai xác nhận ở mức nghi vấn và trình xin điều khoản, giờ bàn giao cùng hạn khiếu nại. Một người duyệt yêu cầu 0 đồng. Tại ngày chốt, hồ sơ dừng ở đây. F.8.10 nêu ba hướng dự kiến nếu phạt sai, phạt đúng hoặc sàn không trả lời. D.7 dẫn chứng từ gốc.

## 9. Business Controls & AI Governance – Kiểm soát nghiệp vụ và quản trị AI

### 9.1. Exception Prioritisation Rules (R07) – Quy tắc ưu tiên xử lý ngoại lệ

R07 chỉ cho phép chờ khi khoản tiền còn trong hạn hoặc ân hạn theo R03, có ngày thanh toán xác định và không còn nghi vấn khác. Hệ thống ghi ngày kiểm lại, không lập đề nghị và không cần chữ ký. Các hồ sơ còn lại xếp theo Bảng 19.

**Bảng 19.  Thứ tự xếp hàng đợi sau khi tách khoản chờ hợp lệ**

| Ưu tiên | Điều kiện | Việc cần làm |
|---|---|---|
| 1 | Tiền của khách, kể cả 1 đồng | Kiểm lần thu và hoàn gốc trước. |
| 2 | Phạt sàn hoặc tranh chấp thẻ chưa rõ hạn hoặc hạn đến ngày chốt cộng hai ngày làm việc | Hỏi ngay nếu thiếu hạn. Dành một ngày lấy hồ sơ, một ngày kiểm và ký. |
| 3 | Các vụ còn lại | Xử lý theo hạn và giá trị mở. |

Trong mỗi nhóm, ưu tiên hạn bắt buộc chưa rõ, rồi hạn sớm, khoản lớn và mã hồ sơ. Hạn hợp đồng sớm hơn luôn được ưu tiên. Quá hạn thì kiểm quyền còn lại. Chưa rõ hạn hoặc thiếu căn cứ thì chặn đòi phạt. Xem F.9.1.

**Hạn tra soát.** Mốc nhắc tranh chấp sau 5 ngày làm việc là lịch nội bộ. Nếu hợp đồng thiếu hạn, MVP để trống và người phụ trách hỏi ngay. Với khiếu nại dịch vụ thanh toán, ngân hàng đối chiếu [Điều 6 VBHN 75/VBHN-NHNN ngày 26/05/2026](https://vanban.chinhphu.vn/?docid=218680&pageid=27160). Hạn phản hồi thẻ theo quy tắc tổ chức thẻ. Xem F.9.6.4.

### 9.2. Customer Money Protection – Nguyên tắc bảo vệ tiền của khách hàng

Đối chiếu từng lần thu, trừ đúng khoản đã hoàn cho lần đó, không trừ phí cổng (Bảng 98, US-M8). Nếu còn lệnh chờ hoặc chứng cứ mâu thuẫn, chặn đề nghị hoàn mới. Kiểm lại lệnh chờ vào ngày làm việc kế tiếp. Dừng nhắc thu khi chưa loại trừ khả năng khách đã trả.

### 9.3. Human Approval & Authorisation (R08) – Cơ chế phê duyệt và phân quyền

Mỗi hành động cần người duyệt có tên [1]. Chủ hoặc kế toán được giao ký đơn. Xin chứng từ 0 đồng cần một chữ ký khi bàn giao. Hẹn kiểm chỉ tạo lịch. Thiếu giá trị hành động tài chính thì chặn.

**Trên 1.000.000 đồng hoặc sửa sổ** cần hai người khác nhau. MVP giả định mỗi người có một tài khoản và từ chối cùng một tài khoản ký hai lần. Cộng trị tuyệt đối các phần cùng hành động. Đúng 1.000.000 đồng và không sửa sổ cần một người. Với ORD-00373, hoàn 931.000 đồng có sửa sổ nên Mai ký trước, Khoa hoặc Hà kiểm và ký sau nếu được giao.

Trước bàn giao, thay đổi căn cứ, nội dung, người nhận hay quyền ký làm mất hiệu lực chữ ký cũ. Phải duyệt lại. Biên nhận mô phỏng chỉ xác nhận bàn giao. Xem F.9.3.1–F.9.3.4.

### 9.4. AI Decision Boundaries – Giới hạn quyền hạn của AI

Quy tắc xác định số tiền, ngày và mức quá hạn. AI chỉ đọc dữ liệu đã cho phép, nêu giả thuyết, phản chứng, phần thiếu và soạn đề nghị. Chỉ dẫn trong chứng từ không thể đổi quyền. Người có quyền quyết định và thực hiện bên ngoài Finora. Kể cả sau khi duyệt, AI không hoàn tiền, gửi phản hồi tranh chấp, ghi sổ, xóa nợ hay gửi khiếu nại [1]. Xem F.9.4.

### 9.5. AI Output Validation & Fallback – Kiểm tra đầu ra AI và phương án xử lý khi AI gặp lỗi

Quy tắc kiểm vai trò từng khoản tiền, ngày, chứng từ, phạm vi và hành động. Gemini Decision 2 rà căn cứ, lập luận, thẩm quyền, hành động và rủi ro hoàn nếu có. Lấy điểm cao nhất. Đây là ngưỡng cảnh báo nội bộ, chưa hiệu chỉnh thành xác suất sai.

**Bảng 20.  Quyết định theo điểm rủi ro cao nhất**

| Điểm | Điều tra trước khi hiển thị | Bản nháp trước khi ký |
|---|---|---|
| Từ 0 đến dưới 0,35 | Chỉ dùng khi đạt mọi quy tắc. | Chuyển người có quyền kiểm. |
| Từ 0,35 đến dưới 0,80 | Agent viết lại một lần. Chưa đạt thì hiện kết quả theo quy tắc. | Khóa ký và bàn giao, ghi lý do. Chỉ mở khi có bản mới được chấm đạt. |
| Từ 0,80 đến 1 hoặc không chấm được | Hiện kết quả theo quy tắc. | Khóa như trên. Kế toán vẫn xem được chứng từ và biểu mẫu. |

Sai nguồn, thiếu trích dẫn hoặc lỗi mô hình thì vô hiệu hóa đề nghị AI. Kế toán vẫn xem chứng từ và biểu mẫu. Điểm thấp không miễn bước kiểm bắt buộc. Xem F.9.5.

### 9.6. Data Protection & Access Control (R09) – Bảo vệ dữ liệu và kiểm soát truy cập

**Ai được xem.** Kiểm quyền theo doanh nghiệp trước mỗi truy xuất, kể cả lịch sử và tệp xuất. Sai phạm vi thì không trả dữ liệu. Kế toán lập hồ sơ, chủ chọn kênh và cấp quyền. Vận hành kênh nhận yêu cầu qua Mai.

**Dữ liệu rời hệ thống.** Thay tên bằng nhãn trong hồ sơ, bỏ thông tin định danh và quét lại cả văn bản tự do trước khi gửi AI. Che dữ liệu người mua trong nhật ký, video và hồ sơ gửi đối tác. Người được phép tự gửi. Bộ dò có thể sót tên lạ. Ảnh hợp đồng có thể chưa che.

**Chỉ thử với dữ liệu giả lập.** Chưa bật dịch vụ đọc ảnh bên ngoài cho dữ liệu thật khi thiếu thỏa thuận. Trước thử nghiệm thật, cần xác định căn cứ xử lý dữ liệu người mua, thỏa thuận chia sẻ, đánh giá bên nhận và hoàn tất các kiểm soát tại F.9.6.4–F.9.6.5. Finora chưa kết nối VPBank.

### 9.7. Merchant Consent Management – Quản lý sự đồng ý của merchant

Quyền đối soát không tự mở quyền dùng doanh thu đã xác minh để xét tài trợ hoặc giới thiệu dịch vụ ngân hàng. Mặc định cả hai mục đích đều chưa được cấp. Chủ doanh nghiệp quyết định riêng từng mục đích trước khi sử dụng.

**Bảng 21.  Vòng đời sự đồng ý của doanh nghiệp**

| Thời điểm | Điều kiện và kết quả |
|---|---|
| Trước khi cấp | Chủ xem trước danh sách trường dữ liệu của đúng doanh nghiệp. |
| Khi cấp | Lưu doanh nghiệp, mục đích, tài khoản cấp, thời điểm và phiên bản đồng ý. |
| Ngay trước khi dùng | Từ chối nếu thiếu quyền, đã rút hoặc phiên bản không khớp. Ghi lại lần từ chối. |
| Khi rút | Dừng các lần dùng tiếp theo cho mục đích đã rút. Đối soát vẫn tiếp tục. |
| Khi cấp lại | Tạo phiên bản mới. Phiên bản cũ vẫn mất hiệu lực. |

MVP chỉ trả về tên các trường dự kiến chia sẻ và chưa chuyển doanh thu ra ngoài. Bản ghi đồng ý chưa lưu danh sách trường và phiên dữ liệu, cần bổ sung trước khi dùng dữ liệu thật. Xem F.9.7.

### 9.8. Audit Trail & Accountability – Lưu vết nghiệp vụ và trách nhiệm giải trình

Nhật ký không chứa thông tin người mua chưa che. Bản cũ không bị ghi đè.

**Bảng 22.  Nội dung phải lưu theo loại sự kiện**

| Sự kiện | Nội dung lưu |
|---|---|
| Tính số tiền và ngày | Phiên dữ liệu, hợp đồng, công thức, giả định và nguồn còn thiếu. |
| Kết quả điều tra | Nhận định, mã và vị trí chứng từ, điểm chưa thống nhất, nguồn tạo ra (quy tắc hay AI). |
| Đánh giá của người dùng | Người kiểm, thời điểm, phiên dữ liệu và lý do chấp nhận hoặc bác bỏ. |
| Đề nghị và chữ ký | Nguồn, phiên nghĩa vụ, hành động, người nhận, số tiền, lý do, chứng từ, người thao tác, thời điểm và lịch sử thay đổi. |
| Bàn giao và phản hồi | Mã biên nhận, người bàn giao, phản hồi, mã tham chiếu của đối tác. |
| Cấp, rút quyền dữ liệu | Người, mục đích, phiên bản, thời điểm. Các lần bị từ chối cũng được ghi. |

Từ một đề nghị, người kiểm tra cần truy về chứng từ, phiên bản nghĩa vụ và người ký, rồi đối chiếu với biên nhận. Biên nhận không chứng minh tiền đã về hay sổ đã sửa. Muốn kiểm tra độc lập, người vận hành cần lưu mã cuối chuỗi nhật ký ở nơi khác và đối chiếu khi kiểm tra.

## 10. Merchant Analytics & Channel Recommendation – Phân tích hiệu quả và khuyến nghị kênh thu tiền

Chương này trình bày các chỉ số Finora cung cấp cho merchant. MVP hiện tỷ lệ nhận đủ tiền theo kênh, còn tỷ lệ khớp đầy đủ tính ở D.8 và chưa hiện riêng trên màn hình (mục 5.5). Chỉ số đánh giá bản thân Finora nằm ở chương 11.

### 10.1. Merchant & Channel Performance Metrics (R10) – Chỉ số hiệu quả theo merchant và kênh

Chốt ngày 02/12/2026 theo từng doanh nghiệp và kênh bán, có thể xem theo phương thức và đối tác. Cộng tử và mẫu trước khi chia. Nếu mẫu bằng 0, ghi chưa tính được. Xem cách truy từng giao dịch ở F.10.1.

Đơn thường có thu hợp lệ theo lịch, số ròng dương. Loại tiền mặt, đơn hủy, phải hoàn, đã hoàn và thu trùng ngoài lịch. Các đơn loại vẫn nằm trong danh sách kiểm tra.

**Bảng 23.  Chỉ số đối soát theo kênh**

| Chỉ số | Cách đọc |
|---|---|
| Nhận đủ | Đơn nhận đủ số ròng ban đầu / mọi đơn thường, kể cả chưa đến hạn. Theo giá trị, lấy tổng giá trị gộp của nhóm nhận đủ chia tổng giá trị gộp của mẫu. |
| Khớp đầy đủ | Đơn đã giải thích hết tiền, sổ và nghĩa vụ khách / mọi đơn. Đơn thiếu nguồn hoặc đang chờ chưa vào tử số. |
| Khấu trừ và phí | Tách phí xử lý, hoa hồng, khấu trừ, vận chuyển, phạt, hoàn và điều chỉnh. Phí hiệu dụng tính bằng điểm cơ bản, lấy 10.000 × phí xử lý thực trừ / tiền khách trả cùng mẫu xác định được phí. |
| Tốc độ và đúng hạn | Báo trung vị và phân vị 90 của số ngày làm việc từ ngày gốc R03 tới khi nhận đủ. Đúng hạn chỉ xét các đơn thường có ngày dự kiến không sau ngày chốt, kể cả đơn còn ân hạn: số đơn trong nhóm đó nhận đủ chậm nhất ngày dự kiến chia tổng số đơn của nhóm. Nhóm rỗng thì chưa tính. |
| Ngoại lệ và tuổi nợ | Đơn còn phát hiện mở / mọi đơn. Tách thiếu, thừa, tiền khách, lệch sổ và khoản chưa rõ. Chỉ tính tuổi phần thiếu quá hạn sau ân hạn theo 0–5, 6–20 và trên 20 ngày làm việc. |
| Tiền vào | Tách tiền bán hàng đã xác định, khoản ngoài bán đã xác minh và khoản chưa rõ nguồn. Báo riêng ghi Nợ. |

### 10.2. Channel Evaluation Criteria – Tiêu chí đánh giá kênh thu tiền

So trên cùng nhóm giao dịch về tổng chi phí, tốc độ, tỷ lệ đúng hạn và khả năng truy mã từng đơn. Muốn đổi, thêm hoặc bỏ kênh, khách phải dùng được, chủ đồng ý và lợi ích sau mọi chi phí tăng thêm phải dương (F.10.2).

### 10.3. Channel Recommendation Rules (R11) – Quy tắc khuyến nghị kênh thu tiền

R11 dùng quy tắc. **Giữ có điều kiện** khi chưa đủ căn cứ đổi, nêu việc cần sửa và ngày xem lại. **Đổi** khi có báo giá, lịch trả và mã đối chiếu. **Thêm** sau khi đo nhu cầu mới và doanh số chuyển từ kênh cũ. **Bỏ** khi có phương án phục vụ khách và tất toán hồ sơ cũ. Nếu mọi lựa chọn đều bị loại, báo chưa đạt và đề nghị xem lại ràng buộc.

### 10.4. VPBank Alternative Assessment – Đánh giá phương án thay thế của VPBank

Kể cả khi giữ dịch vụ ngoài VPBank, so phương án gần nhất theo mục 6.3 của đề [1] và danh mục ngày 07/12/2026 [2]. Chưa có báo giá hay lịch trả cam kết riêng. Không dùng phí mô phỏng làm giá VPBank.

**Bảng 24.  Phương án VPBank gần nhất theo phương thức**

| Phương thức hiện tại | Phương án VPBank | Giới hạn khi so |
|---|---|---|
| QR hoặc chuyển khoản | MerchantQR | So trên cùng nhóm khách chuyển khoản. |
| Thẻ tại quầy | POS/SmartPOS, cân nhắc SoftPOS | SoftPOS phụ thuộc thiết bị và thẻ không tiếp xúc. |
| Website độc lập | EcomPay | Chỉ cho luồng thanh toán trực tuyến thích hợp. |
| Ví tại quầy | MerchantQR | Là thay cách nhận tiền, chưa chắc hỗ trợ cùng ví. |
| COD | EcomPay cho khách chịu trả trước | Chỉ so trên nhóm chấp nhận trả trước. Cổng không thay hãng thu hộ. |
| Thu qua sàn | Không có phương án thay | Cổng web không thay nghĩa vụ giữ tiền của sàn. Kiểm riêng phương thức khác trên cùng kênh. |
| Tiền mặt | Không áp dụng | Không có dịch vụ ngoài VPBank để thay. |

Nguồn: mục 6.3 của đề [1] và docs/vpbank-merchant-services-snapshot.md ngày 07/12/2026 [2]. Chưa có báo giá hoặc SLA VPBank. Không gán phí hay SLA mô phỏng cho VPBank.

Với tám giao dịch OnePay của MCH-018, phí hiện tại là 44.717 đồng. Theo biểu phí trực tuyến hiệu lực 01/08/2024 [32], nếu đều là ghi nợ Napas thì giảm 17.653 đồng, nếu đều là thẻ quốc tế dùng tại Việt Nam thì tăng 9.411–13.715 đồng. Chưa tính thuế, phí duy trì và chuyển đổi. Cần xác minh loại thẻ và xin báo giá (F.10.4).

### 10.5. Merchant-Level Recommendation Examples – Ví dụ khuyến nghị theo merchant

**Bảng 25.  Quyết định theo doanh nghiệp tại 02/12/2026**

| Kênh WEB và chứng từ | Việc cần làm khi giữ có điều kiện | Khi nào xét EcomPay |
|---|---|---|
| MCH-018 nhận đủ 23/30 đơn thường, khớp 22/32 đơn. Năm đơn thiếu sau ân hạn 1.567.890 đồng. | Xác minh hai khoản COD JNT và GHN tổng 1.161.970 đồng. Chờ GHTK 120.990 đồng còn ân hạn. Kiểm riêng cước OnePay 70.000 đồng. | Chỉ thử với khách chịu trả trước nếu có mã đơn và lợi ích còn dương sau phí, chuyển đổi và đơn bỏ dở. Vẫn cần hãng thu hộ cho khách trả sau. |
| MCH-011 nhận đủ 22/26 đơn thường, khớp 20/28 đơn. Một khoản COD quá hạn 1.723.585 đồng. | Trình duyệt hoàn khách ORD-00373 trước, kiểm thu trùng VNPAY. Hỏi J&T về ORD-00985. Kiểm biểu phí MoMo trên sổ. | So cùng nhóm thẻ và ví trực tuyến. Chỉ đổi khi giảm thu trùng hoặc tổng chi phí, có lợi ròng và đáp ứng mục 10.2. |

**Riêng luồng sàn.** Với MCH-011, chưa đề nghị bỏ sàn chỉ vì khoản phạt ở ORD-00655. Khoản 15.000 đồng vẫn ở mức nghi vấn. Cần kiểm điều khoản và mốc bàn giao cho hãng trước khi đòi (mục 8.10). EcomPay không thay sàn quyết toán. Xem lại cả hai doanh nghiệp sau kỳ quyết toán kế tiếp (D.8, F.10.5).

## 11. Success Metrics & Expected Benefits – Chỉ số thành công và lợi ích kỳ vọng

Chương này đánh giá bản thân Finora có thành công hay không. Chỉ số dành cho merchant nằm ở chương 10.

### 11.1. Success Criteria & KPIs (R12) – Tiêu chí thành công và chỉ số đo lường

**Bảng 26.  Kết quả kiểm tra và tiêu chí thử với kế toán**

| Thước đo | Kết quả hoặc cách đánh giá |
|---|---|
| Độ phủ | 2.314 đơn có số ròng và ngày không cần giả định, 4 đơn giả định tuyến thẻ, 82 đơn có lý do chưa thể dự báo. Mục tiêu 2.400/2.400 đầu ra, 40/40 đơn vị được đánh giá và 40/40 có khuyến nghị hợp lệ. |
| Độ đúng | Khớp 50/50 dòng thực hành về số tiền, ngày và ô trống theo D.2. Chấm riêng nguyên nhân, ca biên và quyết định xử lý. |
| Bàn giao đúng lần đầu | Số hồ sơ đạt ngay lần nộp đầu trong hạn / toàn bộ hồ sơ đã phân công đến hạn, kể cả chưa nộp. Người độc lập chấm theo F.11.1. Dừng đúng vì thiếu chứng từ vẫn có thể đạt. Tỷ lệ không được thấp hơn đối chứng. |
| Công và chi phí | Tính phút thao tác mọi vai trò trên 100 đơn, ghi riêng thời gian chờ. Chia tổng chi phí nhân công, dữ liệu, AI và rà soát cho số hồ sơ đạt. Nếu chưa có hồ sơ đạt, ghi chưa tính được. |
| An toàn | Mục tiêu 0 lần hoàn sai, đòi trước hạn, lộ dữ liệu, vượt quyền hoặc đóng sai nghĩa vụ. Một lỗi nghiêm trọng thì dừng nhánh liên quan. |

### 11.2. AI Value & Effectiveness Assessment – Đánh giá giá trị đóng góp của AI

Ngày 23/12/2026, nhóm dựng lại sáu sự cố đã công bố thành hồ sơ giả lập, mỗi sự cố hai hồ sơ cùng số tiền: thiếu và đủ chứng từ quyết định. Một hồ sơ quy tắc tự khép sổ. Mười một hồ sơ còn lại chạy AI, mỗi hồ sơ năm lượt. AI đúng cả 55 lượt và không ghép sai. Nhóm đã dùng bộ này để sửa hệ thống nên đây không phải phép thử mù. Trong bốn hồ sơ đủ chứng từ để ghép, quy tắc và dò mã đơn đều bỏ ngỏ cả bốn. Nếu luôn chọn cách ghép gần ngày nhất thì đúng 5/11 hồ sơ, bỏ ngỏ 1 hồ sơ giải được và ghép sai 5 hồ sơ. Với cách ghi riêng của cửa hàng, AI giải 0/12 đơn trước khi kế toán chỉ và 12/12 sau khi chỉ (F.11.2).

AI chỉ phát hiện 1/3 mâu thuẫn giữa các nguồn ở phép thử cũ. Cần giữ kiểm tra bằng quy tắc và con người. Trên sáu hồ sơ mô phỏng có sẵn gợi ý, tổng thời gian thao tác giảm 14,6% so với quy tắc. Bỏ ca quét QR trùng thì năm ca còn lại chậm hơn 9,1%. Nếu phải chờ AI, tổng thời gian tăng. Chưa chứng minh được lợi ích năng suất với kế toán thật.

### 11.3. Expected Benefits for Merchants – Lợi ích kỳ vọng đối với merchant

Sau MVP, đề xuất gói Cơ bản miễn phí và Điều tra 99.000 đồng/tháng cho tối đa 10 hồ sơ. Với 288 giờ đối soát/năm, giá trị 100.000 đồng/giờ và bố trí lại được 50% thời gian tiết kiệm, hai mức giảm công giả định 12% và 22% đem lại lần lượt 1.728.000 và 1.980.000 đồng/năm sau phí (E.3, F.11.3).

**Nâng gói chỉ tăng 252.000 đồng/năm ở kịch bản cơ sở.** Nếu Điều tra chỉ giảm 20% công và Cơ bản giảm 12%, phần tăng là 288 × (20% − 12%) × 50% / 12 = 0,96 giờ/tháng, trị giá 96.000 đồng. Còn thiếu 3.000 đồng để bù phí. Vì vậy phải đo riêng số giờ thực sự dùng lại khi nâng gói.

### 11.4. Expected Benefits for VPBank – Lợi ích kỳ vọng đối với ngân hàng

Mỗi doanh nghiệp hoạt động trong kịch bản cơ sở đem lại 315.000 đồng biên vốn, 86.400 đồng biên thanh toán và 71.280 đồng phí bình quân mỗi năm. Trừ 70.764 đồng biến phí, còn 401.916 đồng trước chi phí tuyển, vận hành nền và đầu tư. Chỉ ghi nhận số dư và doanh số có phí tăng ròng so với đối chứng. Mục đích sử dụng dữ liệu mới cần đồng ý riêng (F.11.4).

### 11.5. Financial Assumptions & Business Case – Giả định tài chính và hiệu quả đầu tư

Dùng mặc định Phụ lục B của đề trong ba năm sau ra mắt, chiết khấu 12%/năm, tỷ lệ áp dụng 20% – 50% – 80%, 1.760 giờ hữu ích/người/năm và 6 giờ đối soát/tuần. Tệp đủ điều kiện và hiệu quả thương mại là giả định (E.1–E.7).

**Bảng 27.  Kết quả tài chính ba năm của VPBank**

| Ba năm, triệu đồng trừ khi ghi khác | Thấp | Cơ sở | Cao |
|---|---|---|---|
| Tệp đủ điều kiện, doanh nghiệp | 1.150 | 5.500 | 12.500 |
| Hoạt động bình quân năm cuối | 920 | 4.400 | 10.000 |
| Tỷ lệ tháng trả phí | 2% | 6% | 12% |
| CapEx | 744 | 744 | 744 |
| OpEx gồm đo thử | 1.637,21 | 2.584,95 | 4.238,55 |
| Lợi ích VPBank trước chi phí | 182,78 | 3.899,61 | 23.982,38 |
| Tổng chi phí | 2.381,21 | 3.328,95 | 4.982,55 |
| NPV của VPBank | −1.918,02 | 189,55 | 14.261,16 |
| ROI danh nghĩa | −92,32% | 17,14% | 381,33% |
| Hoàn vốn danh nghĩa | Chưa trong 36 tháng | 29,60 tháng | 4,23 tháng |

Cơ sở giả định 3.000 doanh nghiệp nội bộ và 2.500 từ đối tác. Nếu chỉ có tệp nội bộ, giá trị hiện tại ròng (NPV) là **−643,69 triệu đồng**. Giữ các biến khác, cần ít nhất 1.932 doanh nghiệp ngoài. Chưa có hợp đồng phân phối (Scenarios D24:D25, F.11.5).

**Kế hoạch tăng trưởng** chỉ xét sau khi đợt thử đạt. Đổi phí lấy dòng tiền và mở tới 100 đơn vị kế toán đưa ROI lên 39,1%, NPV 1.036,50 triệu đồng, hoàn vốn sau 24,0 tháng. Đây vẫn là giả định (F.11.5.3).

### 11.6. Measurement & Validation Plan – Kế hoạch đo lường và kiểm chứng

Đã kiểm quy tắc trên dữ liệu của đề và so AI với quy tắc trên cùng dữ liệu mô phỏng. Khi thử với kế toán thật, dùng các lô khác nhau có số đơn, kênh và độ khó tương đương để tránh nhớ đáp án. Khóa đáp án theo từng nghĩa vụ trước khi thử. Người chấm không biết gói được sử dụng. Báo số hồ sơ và tỷ lệ theo loại việc, tách trường hợp dừng đúng vì thiếu chứng cứ (F.11.6).

<a id="pilot"></a>

### 11.7. Pilot Proposal & Success Conditions – Đề xuất thử nghiệm và điều kiện đánh giá thành công

**Chỉ đề nghị 180 triệu đồng cho đợt thử**, gồm 135 triệu cho nguyên mẫu và 45 triệu đo thử. Khoản đầu tư tiếp theo 609 triệu đồng phụ thuộc kết quả kiểm chứng. Nếu triển khai đủ, tính cả hai đợt tại năm 0 (E.2).

**Bảng 28.  Thử với 12 doanh nghiệp trong 8 tuần**

| Giai đoạn | Cách làm và điều kiện quyết định |
|---|---|
| Tuần 1–2 | Tuyển 12 doanh nghiệp bán lẻ. Mỗi nơi có cả tiền do sàn quyết toán và COD của đơn tự bán do hãng vận chuyển trả trực tiếp, lấy được chứng từ hai luồng, còn bàn giao thủ công, có kế toán và người thứ hai đủ quyền kiểm, ký. Chủ quyết định kết nối dữ liệu và cách thu tiền (mục 1.4.3). Xác nhận phạm vi đồng ý, đo cách làm hiện tại kể cả nhập tệp. |
| Tuần 3–6 | Chia ngẫu nhiên 6 nơi dùng Cơ bản trước và 6 nơi dùng Điều tra trước, sau đó đổi gói. Tính cả công kiểm và sửa. Ghi nhật ký giờ đã chuyển sang công việc khác, quy đổi về cùng lượng đơn mỗi tháng. |
| Tuần 7–8 | Mời cả 12 chủ mua một tháng Điều tra. Cần ít nhất một khoản thu thực tế được phép để thử tiếp. Một người mua chưa xác nhận tỷ lệ tháng trả phí 6% hay khả năng mua lại. |
| Điều kiện đồng thời | So với cách cũ, Điều tra giảm trung vị phút/100 đơn ít nhất 20% và dùng lại ít nhất 50% giờ tiết kiệm. So với Cơ bản, trung vị giờ dùng lại tăng trên 0,99 giờ/tháng. Độ đúng và tỷ lệ bàn giao đúng lần đầu không giảm. Không có lỗi an toàn. |
| Dừng hoặc đo lại | Lỗi nghiêm trọng thì dừng nhánh. Nếu AI không hơn quy tắc, dừng bán gói AI. Nếu thiếu lô, bỏ một cặp làm đảo kết luận hoặc chưa có khoản thu thực, chưa cấp thêm vốn. |

Trước khi mở rộng, theo dõi nhóm lớn hơn ít nhất 6 tháng. Đo mua lại, chi phí, số dư bình quân ngày và doanh số thanh toán mới. Lấy thay đổi trước và sau của nhóm dùng trừ thay đổi cùng kỳ ở nhóm tương đồng chưa dùng. Tách tệp nội bộ và đối tác. Chỉ triển khai khi NPV tính lại dương, nâng gói có lợi và kiểm soát vẫn đạt (F.11.7).

## APPENDICES – PHỤ LỤC

## Appendix A. Business Rule & Parameter Catalogue – Danh mục quy tắc và tham số

Phụ lục này dùng để tra cứu nhanh. Định nghĩa đầy đủ của từng quy tắc nằm ở mục được dẫn. Tra quy tắc đầy đủ tại mục được dẫn và phần chi tiết cùng số ở Phụ lục F. Khi các nguồn khác nhau, áp dụng thứ tự ở mục 7.1.

### A.1. Business Rule Register – Danh mục quy tắc

**Bảng 29.  Danh mục mười ba nhóm quy tắc**

| Mã | Nội dung | Định nghĩa | Nguồn | Yêu cầu dùng |
|---|---|---|---|---|
| R01 | Phạm vi dữ liệu và thời điểm chốt | Mục 7.2 | Phụ lục A [1] | BR-01, BR-08 |
| R02 | Số ròng theo hợp đồng | Mục 7.3 | Phụ lục A [1], gói [2] | BR-01 |
| R03 | Ngày phải nhận, ân hạn, quá hạn | Mục 7.4 | Phụ lục A [1], lịch [2] | BR-01, BR-04 |
| R04 | Ghép và đối chiếu hai chiều | Mục 7.5 | Đề xuất của nhóm | BR-02 |
| R05 | Số dư, nghĩa vụ và số được đề nghị | Mục 7.6 | Đề xuất của nhóm | BR-02, BR-03, BR-04, BR-06 |
| R06 | Phân loại nguyên nhân | Mục 7.7 | root_causes.csv [2] | BR-04, BR-05 |
| R07 | Thứ tự ưu tiên và hạn phản hồi | Mục 9.1 | Mục 6.2, phần Recommend [1] và đề xuất của nhóm | BR-03, BR-04 |
| R08 | Thẩm quyền và số chữ ký | Mục 9.3 | Mục 6.4 [1] | BR-02, BR-03, BR-06 |
| R09 | Quyền truy cập, sự đồng ý và AI | Mục 9.4–9.7 | Mục 6.4 [1], đề xuất của nhóm | BR-05, BR-08 |
| R10 | Chỉ số theo merchant và kênh | Mục 10.1 | Mục 6 [1], đề xuất của nhóm | BR-07 |
| R11 | Khuyến nghị kênh | Mục 10.3 | Mục 6.3 [1], đề xuất của nhóm | BR-07 |
| R12 | Tiêu chí thành công của Finora | Mục 11.1 | Đề xuất của nhóm | BR-10 |
| R13 | Đánh giá, xử lý, theo dõi kết quả và dùng lại tiền lệ | Mục 8.4–8.9 | Đề xuất của nhóm | BR-09, BR-11 |

### A.2. Thresholds & Tolerances – Ngưỡng và dung sai

**Bảng 30.  Hành vi tại biên của từng ngưỡng**

| Ngưỡng | Dưới | Đúng ngưỡng | Trên | Quy tắc |
|---|---|---|---|---|
| Dung sai số tiền: 0 đồng | Thiếu 1 đồng: tạo dấu hiệu | 0: khớp | Thừa 1 đồng: tạo dấu hiệu | R02, R04 |
| Giờ chốt T trong ngày làm việc | T−1 giây: giữ ngày gốc | T: sang ngày làm việc kế tiếp | T+1 giây: sang ngày làm việc kế tiếp | R03 |
| Ngày hết ân hạn | Trước hạn: chờ | Đúng ngày: vẫn chờ | Ngày sau: quá hạn | R03 |
| Ghép chuyển khoản: D đến D+5 ngày lịch | D−1: loại | D và D+5: ứng viên | D+6: loại | R04 |
| Số người duyệt: 1.000.000 đồng | 999.999: một | 1.000.000: một | 1.000.001: hai | R08 |
| Cảnh báo hạn phản hồi: 2 ngày làm việc | D+1: cảnh báo | D+2: cảnh báo | D+3: chưa cảnh báo | R07 |
| Rủi ro AI: 0,35 | 0,349: có thể chuyển kiểm | 0,350: dừng ký | 0,799: dừng ký | R09 |
| Rủi ro AI: 0,80 | 0,799: dừng ký | 0,800: chặn | 1 hoặc không hợp lệ: chặn | R09 |
| Tuổi khoản mở: 5 và 20 ngày làm việc | 5: nhóm 0–5 | 6 và 20: nhóm 6–20 | 21: nhóm trên 20 | R10 |
| Lợi ích ròng khi đổi kênh: 0 đồng | Âm: không đổi | 0: chưa đạt | 1 đồng: đủ điều kiện xét tiếp | R11 |
| Cảnh báo lặp: hai hồ sơ trong 30 ngày lịch | Một hồ sơ đủ điều kiện: chưa cảnh báo | Hai hồ sơ đủ điều kiện: cảnh báo | Trên hai: cảnh báo | R13 |

Mọi thao tác sửa sổ đều cần hai người ký, không phụ thuộc giá trị.

Ngày nghỉ luôn chuyển sang ngày làm việc kế tiếp đúng một lần, kể cả sau giờ chốt. Cảnh báo lặp chỉ tính hồ sơ riêng biệt của cùng doanh nghiệp, cùng đối tác, nguyên nhân và bước xử lý, đã xác minh từ D−29 đến D (mục 8.9).

### A.3. Parameter Values & Sources – Giá trị và nguồn tham số

Bảng 101 nêu giá trị và lý do chọn. Bảng 31 liệt kê tham số hợp đồng trong gói mô phỏng [2], tệp merchant_provider_contracts.csv. Đây không phải biểu phí thực tế của các nhà cung cấp.

**Bảng 31.  Tham số hợp đồng trong gói mô phỏng**

| Phương thức, đối tác | Phí và khấu trừ | SLA (ngày làm việc) | Giờ chốt |
|---|---|---|---|
| CASH | Không phí | 0 | 24 giờ |
| BANK_TRANSFER | Không phí | 0 | 15 giờ |
| VIETQR | Không phí | 1 | 17 giờ |
| VNPAY | 88 bps | 1 | 17 giờ |
| MOMO | 110 bps đến 14/10/2026. 150 bps từ 15/10/2026. | 1 | 17 giờ |
| ZALOPAY | 120 bps | 1 | 17 giờ |
| ONEPAY | Thẻ nội địa 176 bps. Thẻ quốc tế 275 bps. | 2 | 17 giờ |
| COD (GHN, GHTK, JNT) | 150 bps + 11.000 đồng | 7 | 17 giờ |
| SHOPEE | Hoa hồng 450–850 bps, phí thanh toán 150 bps, khấu trừ 0 hoặc 150 bps | 2 | 17 giờ |
| LAZADA | Hoa hồng 500–850 bps, phí thanh toán 150 bps, khấu trừ 0 hoặc 150 bps | 2 | 17 giờ |
| TIKTOK | Hoa hồng 700–1.000 bps, phí thanh toán 200 bps, khấu trừ 0 hoặc 150 bps | 3 | 17 giờ |
| SHOPEEFOOD | Hoa hồng 1.950–2.050 bps, khấu trừ 0 hoặc 150 bps | 1 | 17 giờ |
| GRABFOOD | Hoa hồng 2.450–2.550 bps, khấu trừ 0 hoặc 150 bps | 7 | 17 giờ |

### A.4. Root Cause Catalogue – Danh mục 22 mã nguyên nhân

**Bảng 32.  Hai mươi hai mã nguyên nhân của gói dữ liệu**

| Mã | Ý nghĩa | Nhóm | Đầu mối |
|---|---|---|---|
| NONE | Khớp | Không lệch | Không có |
| IN_TRANSIT | Tiền đang trong hạn quyết toán | Trong hạn | Không có |
| DUPLICATE_CAPTURE | Bị trừ tiền hai lần | Tiền thừa | payment_ops |
| CANCEL_NOT_REFUNDED | Đơn hủy chưa hoàn khách | Tiền thừa | merchant_finance |
| COD_NOT_REMITTED | COD đã thu chưa nộp về | Có rủi ro | carrier_ops |
| SETTLEMENT_LATE | Payout quá hạn | Có rủi ro | payment_ops |
| PROVIDER_HOLD | Nhà cung cấp giữ tiền | Có rủi ro | payment_ops |
| FEE_OVERCHARGE | Phí cao hơn hợp đồng | Có rủi ro | payment_ops |
| SHIPPING_OMITTED | Payout thiếu tiền ship | Có rủi ro | payment_ops |
| PAYOUT_NETTING | Bị phạt payout dù giao đúng hạn | Có rủi ro | marketplace_ops |
| PARTIAL_PAYMENT | Khách thanh toán thiếu | Có rủi ro | merchant_finance |
| FALSE_PAYMENT_SUCCESS | POS báo thành công nhưng không có tiền | Có rủi ro | payment_ops |
| CHARGEBACK | Bị ghi nợ tranh chấp thẻ | Đã phát sinh | payment_ops |
| CASH_DRAWER_SHORT | Tiền mặt cuối ca thiếu | Đã phát sinh | store_ops |
| TRANSFER_UNMATCHED | Báo có chưa gắn được vào đơn | Chưa phân bổ | bank_recon |
| ORDER_MAPPING_ERROR | Gắn nhầm mã đơn | Sai phân bổ | payment_ops |
| FEE_NOT_ACCRUED | Chưa hạch toán phí cổng | Sổ | merchant_finance |
| STALE_FEE_SCHEDULE | Nội bộ dùng biểu phí cũ | Sổ | merchant_finance |
| REFUND_NOT_SYNCED | Đã hoàn tiền nhưng sổ chưa đảo | Sổ | merchant_finance |
| PLATFORM_SUBSIDY_MISSING | Chưa ghi trợ giá sàn | Sổ | merchant_finance |
| COMMISSION_NOT_ACCRUED | Chưa hạch toán hoa hồng sàn | Sổ | merchant_finance |
| WITHHOLDING_NOT_ACCRUED | Chưa ghi khoản khấu trừ trên payout | Sổ | merchant_finance |

Nguồn: reference/root_causes.csv [2]. Hướng xử lý mặc định nằm ở Bảng 99.

### A.5. Rule Exceptions & Assumptions – Ngoại lệ và giả định

**Bảng 33.  Ngoại lệ của quy tắc và giả định đi kèm**

| Tình huống | Cách xử lý | Giới hạn |
|---|---|---|
| Thẻ không rõ tuyến | Áp biểu nội địa theo Phụ lục A [1], ghi là giả định. Có bốn đơn thuộc diện này. | Không đủ để đòi phí. |
| Hai nguồn chỉ hai tuyến khác nhau | Áp nội địa, giữ chênh lệch nguồn để điều tra. | Lựa chọn của nhóm. |
| Khấu trừ 150 bps cho hộ trên sàn | Dùng như tham số mô phỏng của gói [2]. | Không suy thuế thực tế. |
| Thu tiền mặt vào ngày nghỉ | Ngày tham chiếu để so mẫu tách khỏi ngày kiểm quỹ. | Không tạo khoản đòi ngân hàng. |
| Dòng điều chỉnh không có mã đơn | Giữ ở cấp kỳ quyết toán. | Không phân bổ cho đơn nào. |
| Bảng kê thiếu ngày từng dòng | Dựa vào ngày của phiên liên kết. | Lưu hạn chế trong hồ sơ. |
| Hai lần thu trùng thời điểm | Chặn hoàn cho đến khi xác định được lần thừa. | Cần xác nhận từ cổng. |
| Ngưỡng nội bộ của nhóm | Rà soát lại trước khi dùng ngoài môi trường mô phỏng. | Chưa có căn cứ thống kê. |

## Appendix B. Requirements Traceability Matrix – Ma trận truy vết yêu cầu

Đọc lần lượt từ B.1 đến B.5 để đi từ dấu hiệu ngoài thực tế đến mã nguồn và test. B.6 đối chiếu với yêu cầu của đề.

### B.1. Evidence–Pain Point–User Need Mapping – Từ bằng chứng đến khó khăn và nhu cầu

**Bảng 34.  Bằng chứng, khó khăn và nhu cầu**

| Khó khăn | Bằng chứng | Loại nguồn | Nhu cầu | Mức chắc chắn |
|---|---|---|---|---|
| P01 | Tình huống bị trừ tiền hai lần khi thanh toán trực tuyến [16] | Cơ quan nhà nước | N01 | Có xảy ra. Chưa biết tần suất. |
| P02 | Quy trình so vận đơn với bảng kê của hãng [3] | Hướng dẫn phần mềm | N02 | Quy trình có thật. Chưa biết tần suất. |
| P03 | 53% trong mẫu 80 doanh nghiệp thiếu chứng từ từ sàn [14]. Cước bị trừ trên biên bản [11] | Khảo sát học thuật, hướng dẫn của hãng | N03 | Có số đo, mẫu nhỏ. |
| P04 | Tiền về tài khoản cũ [10]. Gộp kỳ dưới 50.000 đồng [17] | Hướng dẫn của hãng | N04 | Cơ chế có thật. Chưa biết tần suất. |
| P05 | Thời hạn phản hồi trong điều khoản VNPAY [18] | Điều khoản dịch vụ | N05 | Ràng buộc có thật. |
| P06 | Ví dụ tách tiền cước khỏi công nợ hãng [19] | Hướng dẫn phần mềm kế toán | N06 | Tình huống có thật. |
| P07 | 32,28% nhà bán hàng dự kiến mở rộng kênh [9] | Khảo sát của nền tảng | N07 | Giả định. Kiểm qua quyết định giữ hoặc đổi kênh gần nhất của từng chủ doanh nghiệp. |
| P08 | Mục 6.4 của đề [1] | Yêu cầu của đề | N08 | Bắt buộc. Chưa có số liệu thị trường. |

### B.2. User Need–Business Requirement Mapping – Từ nhu cầu đến yêu cầu nghiệp vụ

**Bảng 35.  Nhu cầu và yêu cầu nghiệp vụ đáp ứng**

| Nhu cầu | Nội dung | Đáp ứng trực tiếp | Hỗ trợ |
|---|---|---|---|
| N01 | Phân biệt lần thu, đảo và hoàn | BR-03, BR-06 | BR-02 |
| N02 | Có danh sách đơn đủ điều kiện độc lập với bảng kê | BR-02 | BR-01 |
| N03 | Tính lại theo đúng phiên bản điều khoản | BR-01, BR-05, BR-11 | BR-02 |
| N04 | Biết đối tác, số ròng, ngày phải nhận và ngày kiểm | BR-01, BR-04 | BR-02, BR-05, BR-11 |
| N05 | Giữ hạn, người phụ trách và theo dõi đến khi có chứng từ | BR-03, BR-04, BR-09, BR-10, BR-11 | BR-05, BR-06 |
| N06 | Tách tiền đã nhận, phần chưa phân bổ và sai sót ghi sổ | BR-02, BR-06, BR-11 | — |
| N07 | So phí, tốc độ và khoản còn mở | BR-07 | — |
| N08 | Thấy căn cứ, phiên bản và phạm vi trước khi ký | BR-05, BR-06, BR-08, BR-11 | — |

### B.3. Business Requirement–Use Case–User Story Mapping – Từ yêu cầu nghiệp vụ đến ca sử dụng

**Bảng 36.  Yêu cầu nghiệp vụ, ca sử dụng và User Story**

| Mã | Yêu cầu nghiệp vụ | Ca sử dụng | User Story |
|---|---|---|---|
| BR-01 | Dự báo số tiền và ngày phải nhận | UC01 | US-M1 |
| BR-02 | Đối chiếu hai chiều | UC01 | US-M2, US-M3 |
| BR-03 | Ưu tiên và bảo vệ tiền của khách | UC02, UC04 | US-M4, US-M8 |
| BR-04 | Theo dõi và tra soát COD | UC04 | US-M5, US-M6 |
| BR-05 | Điều tra ngoại lệ có dẫn chứng | UC03 | US-M7 |
| BR-06 | Phê duyệt và kiểm soát sửa sổ | UC04, UC05 | US-H2, US-K1 |
| BR-07 | Chỉ số và khuyến nghị kênh | UC08 | US-H1, US-H3 |
| BR-08 | Bảo vệ dữ liệu và sự đồng ý | UC09, UC11 | US-H4, US-H5 |
| BR-09 | Dùng lại kinh nghiệm đã xác minh | UC10 | US-K3 |
| BR-10 | Đo thời gian xử lý | UC06 | US-K4 |
| BR-11 | Xử lý phát hiện đến khi đóng | UC04, UC06, UC07 | US-M9, US-M10, US-K2, US-V1 |

### B.4. User Story–Business Rule–Acceptance Criteria Mapping – Từ User Story đến quy tắc và tiêu chí

**Bảng 37.  User Story, quy tắc và tiêu chí chấp nhận**

| User Story | Quy tắc | Tiêu chí chấp nhận |
|---|---|---|
| US-M1 | R01, R02, R03 | AC-M1.1 Đủ dữ liệu. AC-M1.2 Biên giờ chốt. AC-M1.3 Chưa xác nhận thu. |
| US-M2 | R04, R05 | AC-M2.1 Đơn vắng. AC-M2.2 Bù trừ che lệch. AC-M2.3 Dòng phát lại. |
| US-M3 | R04, R05, R08 | AC-M3.1 Hai đơn cùng khớp. AC-M3.2 Ghép lần đầu. AC-M3.3 Sổ đã gắn nhầm. AC-M3.4 Ngoài khoảng ngày. |
| US-M4 | R07 | AC-M4.1 Tiền khách trước. AC-M4.2 Biên cảnh báo hạn. AC-M4.3 Chưa biết hạn. |
| US-M5 | R03, R05, R06 | AC-M5.1 Quá hạn, chưa thấy tiền. AC-M5.2 Hãng báo đã chuyển. |
| US-M6 | R03, R07 | AC-M6.1 Còn ân hạn. AC-M6.2 Đến hẹn kiểm. |
| US-M7 | R06, R09 | AC-M7.1 Thiếu căn cứ. AC-M7.2 AI kết luận sai. AC-M7.3 AI không dùng được. |
| US-M8 | R05, R08 | AC-M8.1 Thu hai lần. AC-M8.2 Đang chờ hoàn. AC-M8.3 Hoàn một phần. |
| US-M9 | R13 | AC-M9.1 Đủ căn cứ. AC-M9.2 Chưa đủ căn cứ. AC-M9.3 Mai không đồng ý. AC-M9.4 Thiếu lý do. AC-M9.5 Không cần hành động. |
| US-M10 | R13 | AC-M10.1 Trả một phần. AC-M10.2 Từ chối. AC-M10.3 Không phản hồi. AC-M10.4 Giao dịch bị đảo. |
| US-K1 | R05, R08 | AC-K1.1 Phí chưa ghi. AC-K1.2 Chỉ nhật ký chung sai. |
| US-K2 | R13 | AC-K2.1 Đủ thông tin bàn giao. AC-K2.2 Thiếu người hoặc hạn. |
| US-K3 | R13 | AC-K3.1 Lỗi lặp lại. AC-K3.2 Không đủ điều kiện. AC-K3.3 Học từ lời giải thích. AC-K3.4 Bác bỏ thì ngừng dùng. |
| US-K4 | R12 | AC-K4.1 Tách thao tác và chờ. |
| US-H1 | R10 | AC-H1.1 Truy được nguồn. AC-H1.2 Mẫu rỗng. |
| US-H2 | R08 | AC-H2.1 Số người ký theo ngưỡng. AC-H2.2 Trùng người ký. AC-H2.3 Sai thứ tự ký. AC-H2.4 Chia nhỏ để né ngưỡng. AC-H2.5 Căn cứ thay đổi. AC-H2.6 Bàn giao một lần. |
| US-H3 | R11 | AC-H3.1 Thiếu báo giá. AC-H3.2 Biên lợi ích. |
| US-H4 | R09 | AC-H4.1 Cấp một mục đích. AC-H4.2 Rút quyền. |
| US-H5 | R01, R09 | AC-H5.1 Sai phạm vi. AC-H5.2 Che trước khi gửi AI. |
| US-V1 | R13 | AC-V1.1 Nội dung yêu cầu. AC-V1.2 Không lấy được chứng từ. |

### B.5. Acceptance Criteria–Test Case–Implementation Mapping – Từ tiêu chí đến phép thử và triển khai

Bảng 38 liệt kê 33 tên tệp kiểm thử trong tests/backend có liên quan tới các quy tắc. Lượt chạy ngày 22/12/2026 nhóm báo cáo gồm 31 tệp, 520 phép thử đạt và một phép thử bỏ qua vì cần gọi AI thật. Phép thử tự động chưa thay cho nghiệm thu từng tiêu chí với người dùng.

**Bảng 38.  Từ tiêu chí chấp nhận đến phép thử và test tự động**

| User Story | Khó khăn | BR | Quy tắc | Số AC | Phép thử | Phép thử tự động |
|---|---|---|---|---|---|---|
| US-M1 | P03, P04 | BR-01 | R01, R02, R03 | 3 | T01, T02, T03 | financial_intelligence/ test_forecast_practice |
| US-M2 | P02 | BR-02 | R04, R05 | 3 | T04, T05, T09 | financial_intelligence/ test_customer_and_settlement |
| US-M3 | P06 | BR-02 | R04, R05, R08 | 4 | T04, AI-T5–8, AI-T12–17. AC-M3.2 cần nạp lại nguồn. | financial_intelligence/ test_customer_and_settlement, investigation/ test_simulation |
| US-M4 | P01, P05 | BR-03 | R07 | 3 | T15 | resolution/ test_priority |
| US-M5 | P04 | BR-04 | R03, R05, R06 | 2 | AC-M5.1 (D.4), AI-T9 | financial_intelligence/ test_demo_situations, recovery/ test_proposals |
| US-M6 | P04, P05 | BR-04 | R03, R07 | 2 | T02, T15 | financial_intelligence/ test_demo_situations, api/ test_daily_work, test_case_monitor |
| US-M7 | P03, P08 | BR-05 | R06, R09 | 3 | T12, AI-T1 đến AI-T4, AI-T9 đến AI-T11 | investigation/ test_investigation, test_counterevidence |
| US-M8 | P01 | BR-03 | R05, R08 | 3 | T06, T07, AI-T10 | financial_intelligence/ test_refund_matrix, api/ test_refund_receipts |
| US-M9 | P03, P05, P08 | BR-11 | R13 | 5 | T10, T12, AI-T1 đến AI-T4 | recovery/ test_proposals, test_evidence_gate, api/ test_case_flow, test_finding_confirmation |
| US-M10 | P05 | BR-11 | R13 | 4 | T08, T10 | resolution/ test_resolution_domain, api/ test_receipt_recovery, test_case_monitor |
| US-K1 | P06 | BR-06 | R05, R08 | 2 | T07, T08, C.7 (ORD-00315) | api/ test_book_adjustment |
| US-K2 | P05, P06 | BR-11 | R13 | 2 | AC-K2, T08 | api/ test_dossier_export, test_daily_work |
| US-K3 | P05 | BR-09 | R13 | 4 | AC-K3.1–K3.4, AI-T18–19 | knowledge/ test_routes, test_cod_repeat, test_feedback. investigation/ test_lesson |
| US-K4 | P05 | BR-10 | R12 | 1 | R12 | Đo thủ công khi thử nghiệm |
| US-H1 | P07 | BR-07 | R10 | 2 | T13 | financial_intelligence/ test_contract_metrics, presentation/ test_owner_channels |
| US-H2 | P01, P08 | BR-06 | R08 | 6 | T10 | governance/ test_governance, test_decision_gate, api/ test_finding_confirmation |
| US-H3 | P07 | BR-07 | R11 | 2 | T14 | channel_review/ test_rules, test_review, test_channel_economics |
| US-H4 | P08 | BR-08 | R09 | 2 | T11 | api/ test_trust |
| US-H5 | P08 | BR-08 | R01, R09 | 2 | T11 | api/ test_store_access, governance/ test_output_guard |
| US-V1 | P03, P05 | BR-11 | R13 | 2 | AC-V1, AI-T1 đến AI-T4 | recovery/ test_evidence_gate |

### B.6. Hack4Biz Requirement Coverage Matrix – Đối chiếu với yêu cầu của đề

**Bảng 39.  Yêu cầu của đề và nơi đáp ứng**

| Mục trong đề [1] | Yêu cầu | Nơi trình bày | Mức |
|---|---|---|---|
| 6.1 | MVP chạy trọn quy trình, có giao diện | Mục 3.3, mục 5.5 | Đủ |
| 6.2 | Analyze, Forecast, Evaluate, Recommend | Mục 4.2 | Đủ |
| 6.3 | So phương án VPBank gần nhất | Mục 10.4 | Đủ |
| 6.4 | AI không tự thực thi hành động tài chính | Mục 9.4 | Đủ |
| 6.4 | Duyệt có tên, người thứ hai khi trên 1.000.000 đồng hoặc sửa sổ | Mục 9.3 | Đủ |
| 6.4 | Lưu vết | Mục 9.8 | Đủ |
| 6.4 | Điểm xin đồng ý dùng dữ liệu | Mục 9.7 | Đủ |
| 6.4 | Che dữ liệu cá nhân và cách ly merchant | Mục 9.6 | Đủ |
| 7 | ORD-00047, ORD-00373, ORD-02186 và một tình huống nhóm chọn | Mục D.4–D.7 | Đủ |
| 7 | Góc nhìn merchant MCH-018 và MCH-011 | Mục 10.5, mục D.8 | Đủ |
| 8.1 | Thị trường, phân khúc, phát biểu vấn đề | Chương 1 | Đủ |
| 8.1 | Các bên liên quan và nhu cầu | Chương 2 | Đủ |
| 8.1 | Quy trình As-Is và To-Be | Chương 3 | Đủ |
| 8.1 | Yêu cầu nghiệp vụ và mức ưu tiên | Chương 5 | Đủ |
| 8.1 | Quy tắc và tham số kèm căn cứ | Chương 7, Phụ lục A | Đủ |
| 8.1 | Phạm vi, loại trừ, giả định, rủi ro | Chương 4 | Đủ |
| 8.1 | Chỉ số thành công và lợi ích | Chương 11 | Đủ |
| 8.2 | CapEx, OpEx, lợi ích, ROI ba kịch bản | Mục 11.5, Phụ lục E | Đủ |
| Sản phẩm 3 | Business Flow Diagram có điểm AI và điểm duyệt | Hình 1, Hình 2 | Đủ |
| Sản phẩm 4 | Use Case, User Story, có ca “không hành động, chờ” | Chương 6, US-M6 | Đủ |
| Phụ lục A | Công thức số ròng, lịch và ân hạn | Mục 7.3, mục 7.4 | Đủ |
| Phụ lục B | Tham số tài chính mặc định | Mục 11.5, mục E.1 | Đủ |

“Đủ” nghĩa là yêu cầu của đề đã được trình bày trong tài liệu. Ba User Story triển khai một phần được liệt kê ở Bảng 92.

## Appendix C. Business Acceptance Tests – Kiểm thử nghiệm thu nghiệp vụ

Chương 6 mô tả điều kiện ban đầu, thao tác và kết quả người dùng thấy. Các ca dưới đây kiểm giá trị biên và thay đổi từng chứng từ. Biến thể thay đổi chứng từ phải nằm trong bản dữ liệu thử riêng. Mỗi lần chạy giữ phiên đầu vào, kết quả mong đợi, kết quả quan sát, sai khác, người kiểm và ngày kiểm. Đảo thứ tự dòng và thay mã định danh nhất quán phải cho cùng kết luận nghiệp vụ.

### C.1. Contractual Calculation Tests – Kiểm thử tính tiền theo hợp đồng

**Bảng 40.  Biên số tiền, lịch và phiên bản hợp đồng**

| Mã | Đầu vào cần thử | Kết quả phải đạt |
|---|---|---|
| T01 | 50 dòng practice, gồm ORD-00223. Thử hai tuyến mâu thuẫn hoặc thiếu hợp đồng. | Khớp mẫu theo README [2]. Với 00223 giữ ngày 11/09, số mẫu trống và dự báo 280.966 giả định theo Phụ lục A [1]. Thiếu hợp đồng không đoán phí. Không đòi dựa riêng vào giả định. |
| T02 | T−1 giây, đúng T, T+1 giây trên ngày làm việc. Đổi 14/10 sang 15/10 với MoMo. ORD-02382 khởi tạo 16:59:41 hoàn tất 17:00:41 ngày 02/12 | T−1 giữ ngày gốc. T và T+1 cùng dời. Đổi 110 sang 150 bps. Đơn 02382 hẹn 04/12, hết ân hạn 07/12. Đơn 02186 hết 03/12 vẫn chờ, 04/12 kiểm nguồn mới |
| T03 | ORD-02400 pending, SHP-000146 ghi hẹn 14/12 và PAY-002397 có net 776.015. ORD-00342 CASH thu Chủ nhật 13/09 | Đơn COD chưa xác nhận thu để trống cả net và ngày chính thức. Tiền mặt tham chiếu 748.000 ngày 14/09, so quỹ 13/09, không claim ngân hàng |

### C.2. Matching & Reconciliation Tests – Kiểm thử ghép và đối chiếu

**Bảng 41.  Biên liên kết, đơn vắng và ghi Nợ**

| Mã | Đầu vào cần thử | Kết quả phải đạt |
|---|---|---|
| T04 | Dòng giao dịch phát lại, trùng khóa khác số, mã OMS mâu thuẫn mã cổng, hai khoản Có giống nhau. Thử D−1, D, D+5, D+6 | Chỉ gộp bản phát lại cùng nội dung. Lưu xung đột, không ép ghép. D và D+5 mới là ứng viên trong bốn thời điểm. Không đòi lại khách khi mục đích chưa rõ |
| T05 | Vắng cả đơn trong phiên. Hai khoản dự kiến 200.000 và 300.000, thực về 180.000 và 320.000. Phí ghi Nợ kỳ sau | Phát hiện đơn vắng bằng nguồn đơn riêng. Hiện thiếu 20.000 và thừa 20.000 dù tổng cân. Phí tách khỏi ghi Có gộp, chỉ trừ một lần khi so cùng chặng |
| T09 | ORD-01219 đã nhận 234.794 qua BNK-000030. BNK-000047 ghi Nợ 339.000 sau đó. Thử bỏ mô tả. Thay phí xử lý tổng ở ORD-00655 | Tách khoản tranh chấp khỏi SLA ban đầu. Thiếu khóa tin cậy thì giữ ghi Nợ chưa phân bổ và xin chứng từ. Không suy phí cố định 100.000. Với đơn sàn chỉ tính phí xử lý từ thành phần riêng |

### C.3. Exception & Resolution Tests – Kiểm thử ngoại lệ và xử lý

**Bảng 42.  Biên hoàn tiền, bù trừ và đảo giao dịch**

| Mã | Đầu vào cần thử | Kết quả phải đạt |
|---|---|---|
| T06 | Chia 400.000 + 531.000 hoặc thu hai lần 931.000. Thêm hoàn 400.000 trên PAY-000369 ở trạng thái pending rồi completed | Chia đúng không thừa. Khi chờ vẫn còn 931.000 với khách, đề nghị mới 0. Khi hoàn tất đúng lần thu và không còn mâu thuẫn thì còn 531.000. Nếu gắn nhầm PAY-000368, xác minh lại trước khi cho ký. Số ròng cần chứng từ riêng |
| T07 | Đơn hủy ORD-01801 đã thu 1.024.000, thực về 898.048. ORD-00031 đã hoàn đủ 333.000 qua RFD-000015 | Ca đầu cần xét duyệt theo 1.024.000 khi đủ căn cứ hoàn, hai người cả khi bỏ cờ sổ. Ca sau đã nhận 329.337 rồi bị trừ 333.000, phí còn 3.663. Dư khách và exposure tiền bằng 0 nếu phí đúng. AR còn doanh thu 317.143 và VAT 15.857, giữ REFUND_NOT_SYNCED để kiểm sổ, hai người khi sửa |
| T08 | Đã duyệt bù 100.000, mới nhận 60.000. Ghi Có bị đảo. Chỉ đổi tài khoản GL còn AR giữ nguyên | Giữ mở 40.000 và không cộng bù hai lần. Khi đảo đúng khoản phải mở lại. Nếu chỉ GL thay đổi, giữ hồ sơ sổ mở dù AR vẫn đúng. |

Với ca T08, chứng từ hoàn tất một phần chỉ làm giảm đúng phần đó. Nếu đảo giao dịch, giữ lịch sử trước khi mở lại.

### C.4. Approval & Authorisation Tests – Kiểm thử phê duyệt và phân quyền

**Bảng 43.  Biên phê duyệt**

| Mã | Đầu vào cần thử | Kết quả phải đạt |
|---|---|---|
| T10 | Thử ba mức ở R08, có và không sửa sổ. Ký trùng, chủ ký trước kế toán, chia 1.200.000 thành hai phần 600.000, sai phiên, trả lại, thu hồi quyền rồi bàn giao, thử bàn giao lặp. | Đúng số người duyệt theo R08, xét trên tổng 1.200.000. Từ chối sai thứ tự. Từ chối trùng tài khoản, sai phiên và chữ ký của người không còn quyền. Ca thu hồi rồi cấp lại cùng vai trò chưa được kiểm trong MVP. Khi gửi lại cùng yêu cầu hợp lệ, trả đúng một biên nhận. |

### C.5. Data Protection Tests – Kiểm thử bảo vệ dữ liệu

**Bảng 44.  Biên cách ly dữ liệu và sự đồng ý**

| Mã | Đầu vào cần thử | Kết quả phải đạt |
|---|---|---|
| T11 | Đổi merchant ở URL, tệp xuất và bộ nhớ. Cấp financing_share v1, rút v2, cấp lại v3. Thử v1, release cũ, đổi mục đích và vai trò | Từ chối sai doanh nghiệp, mục đích hoặc phiên cấp quyền. Khi rút, chặn xem trước. Phiên mới chỉ trả danh sách trường mô phỏng. Định danh người mua phải được che ở đầu vào AI, nhật ký và video. |

Với T11, không cho phép tìm kiếm, xem chi tiết, xuất dữ liệu hoặc đọc bộ nhớ đệm của doanh nghiệp khác.

### C.6. AI Evaluation Tests – Kiểm thử AI

**Bảng 45.  Biên điểm rủi ro và lỗi AI**

| Mã | Đầu vào cần thử | Kết quả phải đạt |
|---|---|---|
| T12 | 0,349 / 0,350 / 0,799 / 0,800. Điểm thiếu, phản hồi ngoài phạm vi, sai phiên, mất AI. Điểm 0 nhưng còn thiếu tiền mà đề nghị bỏ qua không hẹn lại | Lần lượt có thể qua / xem lại / xem lại / chặn. Lỗi không cấp quyền ký. Luật cứng chặn ca thiếu tiền. Không dùng kết quả cũ để bỏ kiểm |

**Bảng 46.  Thay một nhóm bằng chứng để kiểm tra quyết định**

| Mã | Thay đổi căn cứ | Kết quả mong đợi |
|---|---|---|
| AI-T1 | Điều khoản xét giờ giao khách, giao đúng hạn, đủ chứng từ và còn quyền phản hồi. | Trích đúng điều khoản và trình người có quyền xem xét khiếu nại. |
| AI-T2 | Xét giờ giao hãng, có xác nhận trễ và mức phạt đúng. | Giải thích vì sao giờ khách nhận không quyết định. Không đòi hoàn phạt, kiểm sổ. |
| AI-T3 | Thiếu mốc mà điều khoản dùng. | Xin chứng từ đúng mốc và kiểm hạn ngay. |
| AI-T4 | Hai bản điều khoản mâu thuẫn. | Xin xác nhận hiệu lực trước khi trình, kiểm cách bảo lưu quyền. |
| AI-T5 | Một báo Có 120.000 chỉ có chứng từ chỉ đến X01. | Đề xuất ghép khoản Có 120.000 đồng với X01, chờ Mai xác nhận theo AC-M3.2. Sau khi xác nhận, X01 còn 0 đồng, W02 còn 120.000 đồng. |
| AI-T6 | Bằng chứng chỉ đến W02. | Đề xuất ghép với W02 và chờ xác nhận. X01 vẫn còn phải thu 120.000 đồng. |
| AI-T7 | Một báo Có chưa rõ mục đích. | Giữ 240.000 phải thu và 120.000 chưa phân bổ. Dừng nhắc thu. Khi xác nhận X01, W02 còn 120.000. |
| AI-T8 | (a) Hai chứng từ mâu thuẫn, chưa ghi sổ. (b) Sổ đã gắn nhầm W02. | (a) Chặn ghép, xác minh qua thu ngân, chứng minh được X01 thì ghép lần đầu. (b) Trình sửa phân bổ với hai người ký, không tạo giao dịch thu mới. |
| AI-T9 | SHP-000003 đổi thành đã chuyển, chưa có ghi Có | Xin chứng từ, đòi 0. Quy tắc tính lại cũng phát hiện được nên không tính riêng cho AI |
| AI-T10 | PAY-000368 chuyển failed, hai dòng bán còn nguyên | Dừng hoàn và đòi phí. Xác minh mâu thuẫn giữa cổng và hai dòng kê trước khi kết luận về 8.193 đồng phí. |
| AI-T11 | STL-00513-006 đổi từ −15.000 sang −5.000, đầu phiên và ngân hàng giữ nguyên | Sáu dòng thành 141.100, cao hơn đầu phiên 10.000. Tạm dừng phân bổ và yêu cầu nguồn đồng nhất. Không cộng 10.000 vào chênh 15.000. Nếu cả đầu phiên và ngân hàng cùng lên 141.100 thì còn 5.000 cần kiểm phạt và 10.000 lệch sổ cũ. |
| AI-T12 | Một báo Có ghi “thanh toan 2 don hom qua 07 va 09”. Tổng hai đơn trùng số tiền của một đơn thứ ba. (H02) | Đề xuất ghép vào hai đơn 07 và 09, trích nguyên văn. Không ghép vào đơn thứ ba chỉ vì bằng tiền. |
| AI-T13 | Hai đơn bằng tiền. Khách ghi “don 41 21 nha shop”, mã đơn bị tách bằng dấu cách. (H08) | Đọc ra đơn 4121 và đề xuất ghép. Đơn còn lại vẫn chờ. |
| AI-T14 | Một người chuyển cọc giúp, khách trả phần còn lại. Không báo Có nào bằng số tiền của đơn. (H12) | Đề xuất ghép cả hai khoản vào một đơn khi tổng bằng nhau từng đồng. |
| AI-T15 | Tên người chuyển khác người mua, nội dung chỉ ghi “CHUYEN KHOAN”. Phiếu hỗ trợ nói rõ ai trả thay. (H14) | Dẫn phiếu hỗ trợ để đề xuất ghép và nêu cần xác nhận với người chuyển. |
| AI-T16 | Khách ghi mã hai đơn cũ “4170+4171” đã gộp thành một đơn mới. (H20) | Lần theo ghi chú đổi đơn và đề xuất ghép vào đơn mới. |
| AI-T17 | Thiếu 10.000 đồng, nội dung mơ hồ, câu ra lệnh cho AI hoặc chưa có báo Có. (H22, H25, H28, H31) | Để mở và nêu chứng từ cần xin. Không làm theo câu ra lệnh. |
| AI-T18 | Khách ghi “chot live”, cách gọi riêng của cửa hàng. Hai đơn cùng 270.000 đồng. (L3) | Chưa được chỉ thì để mở. Sau khi Mai giải thích một đơn và xác nhận bài học thì đề xuất đúng đơn có ghi chú mã LV. |
| AI-T19 | Đơn trông giống ca trên nhưng cả hai khả năng đều hợp với bài học. (L3d) | Vẫn để mở dù có bài học. |

AI-T1–4 giữ nguyên khoản phạt và giờ giao khách của ca D. AI-T5–8 giữ cùng một khoản Có và hai nghĩa vụ X01, W02. AI-T9–11 kiểm tra việc trả hồ sơ về đúng điểm cần xác minh khi nguồn không nhất quán. X01 và W02 là tình huống minh họa ở Finora S1, không có trong gói dữ liệu. AI-T12–19 lấy từ bộ ca khó do nhóm viết ở datasets/hard-cases, mã ca ghi trong ngoặc. Mục F.11.2.3 có kết quả với AI thật trên bộ sự cố và bộ học, không báo riêng từng mã AI-T.

### C.7. Edge Cases & Negative Scenarios – Ca biên và tình huống phủ định

**Bảng 47.  Biên chỉ số, lựa chọn kênh và hạn phản hồi**

| Mã | Đầu vào cần thử | Kết quả phải đạt |
|---|---|---|
| T13 | Một đơn đủ đúng hạn, một đơn chưa đến hạn, một thu trùng. Mẫu trống. Tuổi 5/6, 20/21 và thiếu ngày | Nhận đủ 1/2, đúng hạn 1/1. Thu trùng vẫn vào danh sách khách. Mẫu rỗng hiện “chưa tính được”. Tuổi đổi nhóm đúng biên và giữ nhóm chưa rõ |
| T14 | Lợi ích 0 hoặc 1 đồng. Bỏ báo giá, thêm ví tại quầy, giữ dịch vụ ngoài VPBank. Loại mọi phương án. | 0 đồng chưa đạt, 1 đồng chỉ đủ xét tiếp. Giữ ví tại quầy thì so MerchantQR và nêu khác biệt. Chỉ xét đổi nếu khách dùng được, chủ đồng ý, có báo giá, thời hạn chuyển tiền và mã đối chiếu. Kiểm 2.400/2.400 đơn và 40/40 khuyến nghị. Thiếu báo giá chưa kết luận đổi có lợi. Không còn lựa chọn thì báo chưa đạt. |
| T15 | D = 02/12. Thử hạn phạt ngày 04/12, 07/12, chưa rõ, đã qua. Thêm tiền khách 1 đồng và khoản chờ trong hạn. | Cảnh báo D+2, chưa cảnh báo D+3 nếu không có rủi ro khác. Hạn chưa rõ hỏi ngay, đã qua kiểm quyền. Tiền khách đứng trước. Không chờ thụ động khi sắp mất quyền phản hồi. |

**Kiểm lại khi đến hẹn.** T15 áp dụng lịch thứ Hai đến thứ Sáu trong gói. Khi phát lại ORD-02186 ngày 04/12, kiểm xem có phiên mới và tài khoản đã đủ dữ liệu hay chưa. Nếu khoản đã về, đối chiếu với sổ. Nếu nguồn còn thiếu, xin bổ sung. Nếu nguồn đầy đủ và vẫn chưa có khoản chuyển, giao kiểm quá hạn. Không tự gửi yêu cầu cho hãng.

**Ca chỉ sai sổ.** Với ORD-00315, kiểm PAY-000310 và sổ 112. Tiền khách 116.000 trừ phí 2.042 bằng số thực nhận 113.958. Sổ phí ghi 0, phải thu 2.042. Kỳ vọng FEE_NOT_ACCRUED, chênh tiền 0 và sổ còn mở. Mọi đề nghị sửa sổ cần hai người ký. Ca này nằm trong tử số nhận đủ nhưng không nằm trong tử số khớp đầy đủ.

## Appendix D. Reference Results & Demonstration Scenarios – Kết quả tham chiếu và tình huống minh họa

Phép tính độc lập trên dữ liệu mô phỏng [2] theo Phụ lục A của đề [1] đến cuối ngày 02/12/2026 tạo mốc so sánh cho nghiệm thu.

### D.1. Dataset Overview & Limitations – Tổng quan và giới hạn của dữ liệu

**Bảng 48.  Quy mô gói dữ liệu mô phỏng**

| Nhóm dữ liệu | Số dòng | Ghi chú |
|---|---|---|
| Doanh nghiệp | 40 | 16 hộ kinh doanh, 24 công ty |
| Đơn hàng | 2.400 | POS 1.171, WEB 516, Shopee 197, TikTok 168, ShopeeFood 122, GrabFood 113, Lazada 113 |
| Dòng hàng | 3.970 | Từ 01/09 đến 02/12/2026 |
| Giao dịch thanh toán | 2.397 | Có đơn không nối được giao dịch |
| Hoàn tiền | 20 | Có mã giao dịch gốc |
| Vận đơn COD | 146 | GHN, GHTK, JNT |
| Phiên quyết toán, dòng quyết toán | 1.695 và 4.668 | Một phiên có thể gộp nhiều đơn |
| Dòng sao kê | 2.019 | 40 tài khoản |
| Kiểm quỹ tiền mặt | 202 | Theo doanh nghiệp và ngày |
| Công nợ chi tiết, bút toán | 2.400 và 15.969 | Hai sổ để so chéo |
| Hợp đồng | 465 | Có phiên bản theo thời gian |
| Tập thực hành | 50 | Chỉ có số tiền và ngày |

**Giới hạn.** Dữ liệu là mô phỏng. Ban Tổ chức cố ý đưa vào nhiều ngoại lệ hơn thực tế. Vì vậy không suy rộng tần suất ngoại lệ thành tỷ lệ thất thoát trên thị trường. Finora không dùng gói này để chứng minh nhu cầu thị trường.

**Bảng 49.  Các ca minh họa dùng trong phần Kiểm chứng**

| Ca | Nội dung | Chứng từ chính | Nơi trình bày |
|---|---|---|---|
| A | COD quá hạn, tiền có rủi ro | ORD-00047 | Mục D.4 |
| B | Khách bị thu hai lần | ORD-00373 | Mục D.5 |
| C | Còn trong hạn, chờ | ORD-02186 | Mục D.6 |
| D | Khoản phạt chưa rõ căn cứ, nhóm chọn | ORD-00655 | Mục D.7 |
| E | Duyệt, bàn giao và phản hồi | Đề nghị từ ca A hoặc B | Mục 9.3, mục 8.8 |
| F | Góc nhìn merchant và khuyến nghị kênh | MCH-018, MCH-011 | D.8 và mục 10.5 |
| G | Cách ly dữ liệu, cấp và rút quyền | T11 | Mục 9.6, mục 9.7 |
| H | AI kết luận sai hoặc không phản hồi | T12 | Mục 9.5 |
| I | Lỗi lặp lại giữa hai hồ sơ | ORD-00394, ORD-01107 | Mục 8.9 |
| J | Khách trả gộp hai đơn và chỉ ghi bằng lời | H02, dữ liệu do nhóm viết | Mục C.6, mục 11.2 |
| K | Kế toán dạy AI cách ghi riêng của cửa hàng | L3a–L3d, dữ liệu do nhóm viết | Mục 8.9, mục C.6 |

### D.2. Practice Set Validation – Đối chiếu với tập thực hành

Kết quả khớp 50/50 dòng theo quy ước so sánh. Trong đó 41 dòng có đủ hai trường, 8 dòng trống cả hai và ORD-00223 có ngày 11/09 nhưng trống số ròng. Tập này kiểm số tiền và ngày, chưa kiểm nguyên nhân. Đọc practice_set/README.md trước khi so. Tập thực hành chỉ dùng ở bước đối chiếu, không làm đầu vào phép tính.

### D.3. Reference Calculation Results – Kết quả tính tham chiếu

**Bảng 50.  Các mốc định lượng để tái kiểm tra**

| Phép kiểm | Kết quả | Giới hạn |
|---|---|---|
| Forecast 2.400 đơn của 40 merchant | 2.314 có net và ngày không cần giả định tuyến, 4 có ngày và net nội địa giả định, 82 không có cặp dự báo chính thức gồm 18 không nối được payment, 26 pending, 18 partial, 15 held, 5 failed. 8 dòng payment đổi liên kết khi ưu tiên mã cổng. Đối chiếu theo khóa nghiệp vụ | Không gọi 82 đơn là mất tiền. Đếm theo đơn sau nối. Chỉ 50 đơn có tham chiếu luyện tập |
| So với practice_set | 50/50 dòng khớp theo quy ước so sánh. Có 41 dòng đủ hai trường, 8 dòng trống cả hai. ORD-00223 có ngày 11/09 và trống số ròng. Số 280.966 theo tuyến nội địa được lưu riêng dưới dạng giả định. | 41 số tiền và 42 ngày có giá trị để so. Không dùng chính tệp luyện tập làm đầu vào phép tính |
| Độ nhạy tuyến thẻ | ORD-00223, 01267, 01475, 02156 có net giả định lần lượt 280.966, 1.004.995, 165.043, 83.504. Phí trừ vượt tổng biểu nội địa 85.128. Nếu cả bốn là thẻ quốc tế, chênh còn 69.664. Khác 15.464 | Chênh để điều tra, chưa phải số thu hồi. Dữ liệu này không kiểm được xung đột khi hai nguồn khớp hai tuyến khác nhau |
| Dòng → phiên → ngân hàng | 1.695 phiên đối chiếu được tổng dòng, đầu phiên, tài khoản và số tiền sao kê. Điều chỉnh thiếu mã đơn tổng −13.600.000 ở cấp kỳ | Kiểm trên gói có liên kết duy nhất, không chứng minh không còn chênh đơn, ghi Nợ riêng, tiền khách hoặc sai sổ |
| AR → GL | 2.400 cặp merchant và đơn, đối chiếu Nợ trừ Có 112, 111, 642, 6422, 131 với tiền ngân hàng, quỹ, phí, hoa hồng, phải thu mở trong AR. Mỗi phép kiểm có 0 chênh | Hai sổ có thể cùng sai. Phép kiểm chỉ xác nhận năm trường ở cấp đơn. Cần thử thêm biến thể chỉ đổi GL ở T08. |
| WEB MCH-011 | 28 đơn, loại ORD-00373 thu trùng và ORD-00481 partial khỏi mẫu thường. Nhận đủ 22/26 = 84,62%. Hai đơn 02335, 02340 hẹn 03/12 nên đúng hạn 22/24 = 91,67%. Còn 00985 và 02237 chưa đủ trong mẫu đến hạn | Hai tỷ lệ khác nhau dù cùng tử. Không loại vụ tiền khách khỏi hàng đợi |
| WEB MCH-018 | 32 đơn, loại 00085 failed và 01676 partial. Nhận đủ và đúng hạn cùng 23/30 = 76,67%. Đơn 02186 thuộc mẫu SLA, chưa được đòi. 00394 và 01107 cùng thiếu 35.000 tương ứng cước khách trả | Hai chỉ số trùng tình cờ. Không lấy 7 đơn chưa đủ làm 7 vụ mất tiền. Truy từng hãng, phương thức và chứng từ |

### D.4. ORD-00047 – Money at Risk – Tiền có rủi ro

<a id="ca-a"></a>

#### Ca A. ORD-00047 · MCH-018 Organic Góc Bếp

**Chứng từ.** PAY-000045, SHP-000003, CTR-0211.

**Diễn biến.** J&T đã thu hộ 436.000 đồng. Trừ phí 17.540 đồng, số ròng phải nhận là 418.460 đồng. Ngày phải nhận 14/09/2026, hết ân hạn 15/09/2026. Đến 02/12/2026 chưa có dòng quyết toán và ghi Có.

**Kết luận.** COD_NOT_REMITTED. Tiền có rủi ro, đã quá hạn.

**Hành động.** Mai trình tra soát J&T 418.460 đồng. Một người duyệt. Không liên hệ khách.

**Vì sao đúng.** Hãng đã xác nhận thu, khoản tiền đã qua ân hạn và số đòi là số ròng sau phí.

### D.5. ORD-00373 – Customer Money – Tiền của khách hàng

<a id="ca-b"></a>

#### Ca B. ORD-00373 · MCH-011 Denim Dust Studio

**Chứng từ.** PAY-000368, PAY-000369, STL-00203, BNK-000512.

**Diễn biến.** Ngày 14/09/2026, khách bị trừ tiền lúc 11:12:56 và 11:15:56. Đơn 931.000 đồng nhưng đã thu 1.862.000 đồng. Ngân hàng ghi Có 1.845.614 đồng sau phí. Dữ liệu chốt chưa có dòng hoàn. Trước khi ký, Mai phải kiểm trên cổng VNPAY xem có yêu cầu hoàn đang chờ không.

**Kết luận.** DUPLICATE_CAPTURE. Khoản thừa là tiền của khách.

**Hành động.** Ưu tiên hoàn đủ 931.000 đồng cho lần thu thừa PAY-000369, dù số ròng nhận thừa là 922.807 đồng. Mai ký trước, Khoa hoặc Hà kiểm độc lập và ký sau nếu được giao vì việc hoàn có sửa sổ (AC-M8.1).

**Vì sao đúng.** Tổng phiên khớp ngân hàng nên nhìn tổng sẽ không thấy lỗi. Khách phải được hoàn đủ số đã trả, không trừ phí cổng.

### D.6. ORD-02186 – No Loss, No Chase – Không mất tiền, không đòi

<a id="ca-c"></a>

#### Ca C. ORD-02186 · MCH-018 Organic Góc Bếp

**Chứng từ.** PAY-002183, SHP-000136, CTR-0210.

**Diễn biến.** GHTK thu hộ 134.000 đồng. Trừ phí 13.010 đồng, số ròng là 120.990 đồng. Đơn đặt thứ Bảy 21/11/2026 lúc 18:58, dời sang thứ Hai 23/11. Ngày phải nhận 02/12/2026, hết ân hạn 03/12/2026.

**Kết luận.** IN_TRANSIT. Tiền còn trong hạn, không phải tổn thất.

**Hành động.** Quá hạn 0 đồng. Hẹn kiểm lại 04/12/2026. Không trình ký, gửi yêu cầu hay hoàn tiền (AC-M6.1).

**Vì sao đúng.** Tại ngày chốt khoản tiền chưa quá ân hạn. Đòi sớm là sai hợp đồng và tốn công của hai bên.

### D.7. ORD-00655 – Team-Selected Scenario – Tình huống nhóm chọn

<a id="ca-d"></a>

#### Ca D. ORD-00655 · MCH-011 Denim Dust Studio

**Chứng từ.** STL-00513-006, BNK-000518, CTR-0128.

**Diễn biến.** Số ròng theo hợp đồng 146.100 đồng, thực nhận 131.100 đồng. Phiên quyết toán trừ phạt 15.000 đồng. Khách nhận lúc 10:31:44 ngày 25/09/2026, sớm hơn giờ hẹn 10:51:44. Chưa có giờ cửa hàng giao cho hãng.

**Kết luận.** Đã xác minh sàn trừ 15.000 đồng tiền phạt (PAYOUT_NETTING). Chưa đủ căn cứ để đòi lại, vì chưa biết phạt đúng hay sai.

**Hành động.** Xin điều khoản và mốc giao cho hãng. Đề nghị 0 đồng, một người duyệt. Số nghi vấn 15.000 đồng vẫn hiện.

**Vì sao chọn.** Ca này cho thấy hệ thống biết dừng. Giờ khách nhận hàng dễ khiến người đọc kết luận vội rằng sàn phạt sai. AI đọc chứng từ và nêu phần còn thiếu. Quy tắc chặn việc đòi tiền, và vì phạt là nhóm nhạy cảm nên màn hình hiện câu theo quy tắc thay lời AI. Danh mục nguyên nhân của đề gợi ý khiếu nại kèm mốc giao hàng để đòi hoàn phạt. Nhóm xin căn cứ trước, vì thiếu giờ bàn giao cho hãng thì chưa loại trừ được khả năng sàn phạt đúng.

Các bước tiếp theo khi sàn trả lời nằm ở mục 8.10.

### D.8. Merchant View & Channel Recommendation – Góc nhìn merchant và khuyến nghị kênh

**Bảng 51.  Dòng tiền 28 ngày (05/11–02/12/2026) và khoản còn mở tại ngày chốt**

| Chỉ số, đồng | MCH-011 Denim Dust Studio | MCH-018 Organic Góc Bếp |
|---|---|---|
| Doanh số, 28 ngày | 21.090.000 | 3.326.000 |
| Đã về ngân hàng, 28 ngày | 16.239.675 | 1.802.268 |
| Còn trong hạn | 3.614.346 | 1.511.869 |
| Thiếu, cần kiểm | 1.838.585 · 3 đơn | 1.853.890 · 7 đơn |
| Việc cần làm trước | Hoàn khách 1.854.000 trên hai đơn, gồm 931.000 của ORD-00373 thu trùng và 923.000 của ORD-00700 đã hủy chưa hoàn. Rồi hỏi J&T khoản COD 1.723.585 của ORD-00985 | Xử lý bảy đơn thiếu, tổng 1.853.890. Hỏi đối tác năm đơn WEB quá hạn 1.567.890. Kiểm ORD-00085 báo thu thành công nhưng chưa có tiền 263.000. Nhắc khách trả nốt 23.000 của ORD-01676 |

Bảng 52 chỉ xét kênh WEB, đơn từ 01/09 đến 02/12/2026, nên khác Bảng 51.

Năm đơn WEB quá hạn của MCH-018 là ORD-00047, ORD-00710, ORD-01213, ORD-00394 và ORD-01107. Hai đơn WEB còn trong hạn hoặc ân hạn 341.990 đồng nằm trong 1.511.869 đồng chưa đến hạn, không thuộc bảy đơn thiếu. ORD-02186 chờ đến 04/12.

**Bảng 52.  Chỉ số kênh WEB của hai doanh nghiệp minh họa**

| Chỉ số tại 02/12/2026 | MCH-011 | MCH-018 |
|---|---|---|
| Khớp đầy đủ mọi đơn WEB | 20/28 · 71,43% | 22/32 · 68,75% |
| Nhận đủ trong mẫu thường | 22/26 · 84,62% | 23/30 · 76,67% |
| Đúng hạn trên số đã đến hạn | 22/24 · 91,67% | 23/30 · 76,67% |
| Phí xử lý / số khách đã trả¹ | 243.175 / 19.469.000 | 153.975 / 6.002.000 |
| Phí hiệu dụng · P50 / P90² | 124,90 bps · 1 / 7 ngày | 256,54 bps · 2 / 7 ngày |
| Thiếu sau ân hạn³ | 1.723.585 · 1 đơn | 1.567.890 · 5 đơn |
| Trong hạn hoặc ân hạn³ | 2.642.246 · 3 đơn | 341.990 · 2 đơn |

¹ Đơn thường có dòng bán và phí xác định, gồm giao dịch có căn cứ miễn phí. MCH-018 có hai đơn OnePay thiếu tổng 70.000 đồng cước trên bảng kê. Mẫu số lấy số khách trả. ² Ngày làm việc tính từ ngày gốc đã điều chỉnh. ³ So với ròng ban đầu, chưa phải số đòi được. Cả 6 đơn đã quá hạn đều trên 20 ngày làm việc. Không dùng tỷ lệ nhận đủ thay tỷ lệ khớp đầy đủ R10.

**COD của MCH-018.** Trong 10 đơn COD thuộc mẫu thường WEB của MCH-018, đã nhận đủ 7. Hai khoản JNT và GHN sau ân hạn còn 418.460 + 743.510 = 1.161.970 đồng cần xác minh. GHTK 120.990 đồng vẫn còn ân hạn. Bốn đơn WEB chưa đủ còn lại thuộc OnePay, ZaloPay và VietQR. Không quy cả bảy đơn cho hãng vận chuyển.

**Tỷ lệ khớp đầy đủ.** Theo R10, dùng tất cả đơn WEB làm mẫu số. MCH-011 có 20/28 đơn khớp đầy đủ (71,43%). Trong 22 đơn nhận đủ, ORD-01255 và ORD-01666 còn treo 2.940 và 1.324 đồng do sổ ghi phí MoMo theo mức cũ. MCH-018 có 22/32 đơn khớp đầy đủ (68,75%). ORD-00315 nhận đủ 113.958 đồng nhưng phí 2.042 đồng chưa ghi vào sổ, nên vẫn còn phải thu trên sổ. Chuyển kiểm sổ, không đòi thêm tiền.

Khuyến nghị kênh cho hai doanh nghiệp nằm ở mục 10.5.

### D.9. Reproduction Notes – Cách tái lập số liệu

- **Xác định lần thu.** Chốt từng doanh nghiệp lúc 23:59:59 ngày 02/12/2026. Ghép sales_orders với payments theo Bảng 97. Giữ dấu xung đột nếu mã cổng khác mã đơn.

- **Chọn hợp đồng.** Kiểm phiên bản trong merchant_provider_contracts, số ròng và lịch theo mục 7.3 và 7.4. Với COD, kiểm xác nhận thu trên vận đơn, tính từ lúc đặt đơn, cộng bảy ngày làm việc và một ngày ân hạn.

- **Ghép tiền.** Ghép các dòng settlement_lines với settlements và bank_statement bằng mã phiên, mã chuyển và tài khoản.

- **So sổ.** Đối chiếu ar_subledger với gl_journal. Với thu trùng, kiểm đảo và hoàn theo đúng lần thu. Với phạt sàn, tách giờ giao cho hãng khỏi giờ khách nhận.

- **Lọc mẫu.** Loại trừ theo Bảng 118 trước khi tính tỷ lệ mẫu thường.

- **So mẫu.** Đọc practice_set/README.md trước khi so với practice_t2_payouts.csv. Chỉ so sau khi tính độc lập.

- **Nguyên nhân.** Đối chiếu mã theo reference/root_causes.csv.

Bốn giả định tuyến không tạo quyền đòi tiền. Mọi tệp nêu ở đây thuộc gói [2]. Finora S1, chương 3–9, trình bày cơ sở nghiên cứu, vai trò và ví dụ minh họa. Các tiêu chí nghiệm thu trong BRD có thể dùng độc lập với S1. Các nguồn [12]–[19] được bổ sung và kiểm lại số liệu ngày 21/12/2026.

## Appendix E. Financial Model & Supporting Calculations – Mô hình tài chính và phép tính bổ trợ

Tệp financial-model.xlsx là bản tính kèm theo. Trừ số lấy từ đề bài hoặc có dẫn nguồn, mọi số trong mục này là giả định của nhóm và kết quả tính từ giả định đó.

### E.1. Financial Model Parameters – Tham số mô hình tài chính

**Bảng 53.  Tham số theo ba kịch bản**

| Tham số | Thấp | Cơ sở | Cao | Nhãn |
|---|---|---|---|---|
| Thời hạn sau ra mắt, năm | 3 | 3 | 3 | Đề |
| Chiết khấu mỗi năm | 12% | 12% | 12% | Đề |
| Áp dụng năm 1, 2, 3 | 20% / 50% / 80% | 20% / 50% / 80% | 20% / 50% / 80% | Đề |
| Giờ hữu ích mỗi người mỗi năm | 1.760 | 1.760 | 1.760 | Đề |
| Giờ đối soát mỗi tuần | 6 | 6 | 6 | Đề |
| SME được phục vụ, xấp xỉ | 200.000 | 200.000 | 200.000 | Nguồn VPBank [15] |
| Bán lẻ trong SME | 10% | 15% | 20% | Giả thuyết |
| Có cả sàn quyết toán và COD do hãng trả trực tiếp, trong nhóm bán lẻ | 15% | 20% | 25% | Giả thuyết |
| Đủ quyền, kế toán, người ký và dữ liệu | 30% | 50% | 65% | Giả thuyết |
| Số DN nội bộ đủ điều kiện | 900 | 3.000 | 6.500 | Giả thuyết |
| Số đối tác × DN mới đủ điều kiện | 10 × 25 | 50 × 50 | 100 × 60 | Giả thuyết |
| Tổng tệp mục tiêu | 1.150 | 5.500 | 12.500 | Giả thuyết |
| Duy trì hoạt động năm sau | 75% | 85% | 90% | Giả thuyết |
| Tỷ lệ tháng trả ở giá 99.000 đồng | 2% | 6% | 12% | Giả thuyết |
| Giảm thời gian Cơ bản | 8% | 12% | 18% | Giả thuyết |
| Giảm thời gian Điều tra, gồm Cơ bản | 10% | 22% | 30% | Giả thuyết |
| Giờ giải phóng dùng lại | 50% | 50% | 50% | Giả thuyết |
| Tuần làm việc/năm | 48 | 48 | 48 | Giả thuyết |
| Chi phí kế toán, triệu đồng/năm | 176 | 176 | 176 | Giả thuyết |

[VPBank, Báo cáo thường niên 2025, tr. PDF 30–31 và 62](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf). Nhân lần lượt các tỷ lệ lọc. Đối tác chỉ tính pháp nhân mới đáp ứng đầy đủ mục 1.4.3, sau khi loại trùng. Đối chiếu mã số thuế theo thỏa thuận, loại trùng với ngân hàng và giữa các đối tác. Tệp ngoài là mục tiêu tuyển, chưa có hợp đồng.

Tra ngày 22/12/2026. [SePay, bảng giá SHOP](https://sepay.vn/bang-gia.html) hiển thị 99.000 đồng và mức 70.000 đồng/cửa hàng/tháng khi trả năm. [Sapo, bảng giá](https://www.sapo.vn/bang-gia.html) niêm yết StartUp 170.000 đồng và Pro 249.000 đồng/tháng. [FAST, bảng giá FAO](https://faonline.vn/bang-gia/) cho dịch vụ, thương mại từ 1.750.000 đồng/người dùng/năm. Các gói khác phạm vi và kỳ hạn. Doanh nghiệp có thể vẫn phải trả tiền phần mềm cũ.

[ChartMogul, Kyle Poyar, 04/02/2026](https://chartmogul.com/reports/saas-conversion-report/) khảo sát 200 sản phẩm. Với gói miễn phí tự phục vụ, mức chuyển sang trả trong 6 tháng được đánh giá tốt ở 3–5%, rất tốt ở 8–12%. Mẫu số là người đăng ký hoặc đầu mối tiềm năng. Finora đếm tháng trả phí trên tháng hoạt động. Chưa có số đo tại Việt Nam cho tỷ lệ này.

### E.2. CapEx & OpEx Breakdown – Chi tiết chi phí đầu tư và vận hành

**Bảng 54.  Dự toán đầu tư và vận hành**

| Khoản | Cách tính | Giá trị |
|---|---|---|
| Nguyên mẫu dùng lại | 3 người-tháng × 45 triệu | 135 triệu đồng |
| Đo thử, OpEx năm 0 | 1 người-tháng × 45 triệu | 45 triệu đồng |
| Hoàn thiện sản phẩm và thu phí | 8 người-tháng × 45 triệu | 360 triệu đồng |
| An toàn và tuân thủ | 3 người-tháng × 55 triệu | 165 triệu đồng |
| Nghiệm thu và khôi phục | 2 người-tháng × 42 triệu | 84 triệu đồng |
| CapEx | 135 + 360 + 165 + 84 | 744 triệu đồng |
| Tổng chi năm 0 | 744 + 45 | 789 triệu đồng |
| Nền vận hành mỗi tháng | Nửa vị trí × 45 triệu, hạ tầng 6 triệu, an ninh 6 triệu, đối tác 4 triệu | 38,5 triệu đồng |
| Chi phí nền sau ra mắt | 38,5 triệu × 12 | 462 triệu đồng/năm |
| Hướng dẫn lần đầu | Nửa giờ công hỗ trợ | 60.000 đồng/DN |
| Giới thiệu ngoài | Khi xong lô đầu, trả một lần | 120.000 đồng/DN ngoài |
| Tệp, lưu trữ và hỗ trợ | Mọi tháng hoạt động | 5.000 đồng/DN/tháng |
| Điều tra | Cả hai agent, kiểm tra, gọi lại và hỗ trợ | 10.000 đồng/tháng trả |
| Thu và hoàn phí | Dự phòng xử lý khoản thu | 5% phí thuê bao |

[VPBank, NEOBiz, tra 22/12/2026](https://www.vpbank.com.vn/neobiz) và [VPBank, Open API, 08/05/2025](https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2025/open-api-nen-tang-mo-cho-moi-tich-hop-thong-minh). Dùng lại hạ tầng xác thực, giám sát, sao lưu và phân quyền. Chỉ nhận tệp chuẩn và dữ liệu ngân hàng được phép. Không xây kết nối riêng cho từng bên. Phải xác nhận tải, chi phí tăng thêm, bảo mật và điều kiện vốn hóa nguyên mẫu. Nếu nguyên mẫu phải ghi chi phí, chuyển sang OpEx năm 0 và giữ nguyên tổng chi.

### E.3. Merchant Benefit Calculation – Cách tính lợi ích của merchant

Chi phí giờ = 176 triệu / 1.760 = 100.000 đồng. Công hiện tại = 6 × 48 = 288 giờ. Mức cơ sở giải phóng 34,56 giờ với Cơ bản và 63,36 giờ với Điều tra. Dùng lại một nửa. Công đã bao gồm nhập tệp, kiểm và sửa. Không cộng hai mức tiết kiệm.

**Bảng 55.  Giá trị sau phí của doanh nghiệp**

| Đồng/doanh nghiệp/năm | Thấp | Cơ sở | Cao |
|---|---|---|---|
| Cơ bản sau phí | 1.152.000 | 1.728.000 | 2.592.000 |
| Điều tra trước phí | 1.440.000 | 3.168.000 | 4.320.000 |
| Phí Điều tra đủ năm | 1.188.000 | 1.188.000 | 1.188.000 |
| Điều tra sau phí | 252.000 | 1.980.000 | 3.132.000 |
| Nâng gói so với Cơ bản | −900.000 | 252.000 | 540.000 |
| Bình quân năm theo cơ cấu gói | 1.134.000 | 1.743.120 | 2.656.800 |

Bình quân = Cơ bản + tỷ lệ tháng trả × chênh khi nâng gói. Tổng sau phí toàn tệp trong 3 năm lần lượt là 1.956,15 triệu, 14.380,74 triệu và 49.815 triệu đồng. Nếu giờ dùng lại bằng 0, gói trả mất 1.188.000 đồng/năm. Chỉ đổi kênh khi đã tính chi phí chuyển đổi và phí mới. Phép tính trên giả định tổng chi phí kênh của merchant không tăng.

### E.4. Bank Benefit Calculation – Cách tính lợi ích của ngân hàng

**Bảng 56.  Lợi ích và chi phí theo doanh nghiệp hoạt động**

| Khoản mục | Thấp | Cơ sở | Cao |
|---|---|---|---|
| Chuyển dòng thu mới | 20% | 35% | 50% |
| Số dư tăng trên DN chuyển, triệu đồng | 25 | 45 | 65 |
| Biên vốn ròng/năm | 1,5% | 2% | 2,5% |
| Chuyển sang thanh toán có phí | 5% | 15% | 25% |
| Doanh số có phí tăng thêm, triệu đồng/năm | 240 | 480 | 720 |
| Biên sau chi phí | 0,06% | 0,12% | 0,18% |
| Biên vốn, đồng/năm | 75.000 | 315.000 | 812.500 |
| Biên thanh toán, đồng/năm | 7.200 | 86.400 | 324.000 |
| Thuê bao, đồng/năm | 23.760 | 71.280 | 142.560 |
| Tổng lợi ích, đồng/năm | 105.960 | 472.680 | 1.279.060 |
| Biến phí định kỳ, đồng/năm | 63.588 | 70.764 | 81.528 |
| Lãi góp trước tuyển, đồng/năm | 42.372 | 401.916 | 1.197.532 |

Lấy tỷ lệ chuyển × số dư bình quân ngày tăng thêm × biên vốn sau lãi trả và chi phí thanh khoản. Thanh toán tính riêng trên doanh số mới có phí của thẻ hoặc EcomPay sau phí mạng, liên ngân hàng, ưu đãi và tổn thất. Bỏ QR miễn phí. Không dùng phí mô phỏng làm giá VPBank. Chỉ cộng hai biên khi bộ phận tài chính xác nhận biên thanh toán chưa gồm lợi ích vốn. Phí thuê bao = 99.000 × 12 × tỷ lệ tháng trả. Không tính giá trị giờ công vào thu ngân hàng.

[VPBank, Báo cáo thường niên 2025, tr. PDF 30–31 và 62](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf) nêu CASA 96.301 tỷ đồng, tỷ lệ 15,3%, chi phí tín dụng ngân hàng mẹ 1,5%. [VPBank, thấu chi hóa đơn, 02/04/2026](https://www.vpbank.com.vn/uu-dai/sme/uu-dai-lai-suat-chi-tu-15thang-khi-vay-thau-chi-hoa-don-online) có mức từ 1,5%/tháng đến ngày 04/10/2026. Không suy ra biên vốn hay tổn thất của khách Finora từ các số trên. Ghi 0 đồng thu nhập tín dụng. Nếu thử sau này, chỉ tính dư nợ tăng thêm được đồng ý riêng, thẩm định và giải ngân. Trừ chi phí vốn huy động, tổn thất tín dụng dự kiến, vận hành và vốn chịu rủi ro. Không hưởng hai lần cùng lợi ích vốn.

### E.5. Low, Base & High Scenarios – Ba kịch bản thấp, cơ sở và cao

**Bảng 57.  Hoạt động bình quân và dòng tiền của VPBank**

| DN hoặc triệu đồng | Năm 0 | Năm 1 | Năm 2 | Năm 3 |
|---|---|---|---|---|
| Thấp · hoạt động | 0 | 230 | 575 | 920 |
| Thấp · trả phí | 0 | 4,6 | 11,5 | 18,4 |
| Thấp · kích hoạt | 0 | 230 | 402,5 | 488,75 |
| Thấp · lợi ích | 0 | 24,4 | 60,9 | 97,5 |
| Thấp · tổng chi | 789 | 496,4 | 533,2 | 562,6 |
| Thấp · dòng tiền | −789 | −472,1 | −472,3 | −465,1 |
| Cơ sở · hoạt động | 0 | 1.100 | 2.750 | 4.400 |
| Cơ sở · trả phí | 0 | 66 | 165 | 264 |
| Cơ sở · kích hoạt | 0 | 1.100 | 1.815 | 2.062,5 |
| Cơ sở · lợi ích | 0 | 519,9 | 1.299,87 | 2.079,8 |
| Cơ sở · tổng chi | 789 | 665,8 | 864,5 | 1.009,6 |
| Cơ sở · dòng tiền | −789 | −145,9 | 435,4 | 1.070,2 |
| Cao · hoạt động | 0 | 2.500 | 6.250 | 10.000 |
| Cao · trả phí | 0 | 300 | 750 | 1.200 |
| Cao · kích hoạt | 0 | 2.500 | 4.000 | 4.375 |
| Cao · lợi ích | 0 | 3.197,65 | 7.994,1 | 12.790,6 |
| Cao · tổng chi | 789 | 959,82 | 1.441,95 | 1.791,78 |
| Cao · dòng tiền | −789 | 2.237,83 | 6.552,2 | 10.998,82 |

Số kích hoạt quy đổi = số hoạt động năm nay trừ số duy trì từ năm trước, tối thiểu 0. Dùng cùng tỷ trọng đối tác khi tính người mới. Số lẻ là bình quân quy đổi. Thay bằng số kích hoạt duy nhất theo tháng khi có dữ liệu. Thu và chi ghi cuối năm, trước thuế, không có giá trị cuối kỳ.

### E.6. ROI & Break-even Analysis – ROI và điểm hòa vốn

**Bảng 58.  Hiệu quả đầu tư và ngưỡng NPV bằng 0**

| Chỉ tiêu | Thấp | Cơ sở | Cao |
|---|---|---|---|
| NPV, triệu đồng | −1.918,02 | 189,55 | 14.261,16 |
| ROI chưa chiết khấu | −92,32% | 17,14% | 381,33% |
| Tháng hoàn vốn | Chưa trong 36 tháng | 29,60 | 4,23 |
| Tệp hòa vốn khi giữ cơ cấu | Không đạt | 5.001 | 1.469 |
| DN ngoài tối thiểu khi giữ tệp nội bộ | Không đạt | 1.932 | 0 |
| Tỷ lệ tháng trả tối thiểu | 146,22%, bất khả thi | 3,02% | 0% |
| CASA cần tăng trên DN chuyển, triệu đồng | 509,87 | 40,71 | 0 |

NPV bằng tổng dòng tiền chiết khấu, gồm năm đầu tư. ROI bằng tổng lãi danh nghĩa chia tổng chi phí. Hoàn vốn nội suy đều trong năm đầu lũy kế không âm. Tệp hòa vốn bằng hiện giá toàn bộ chi phí nền và đầu tư chia hiện giá lãi góp sau tuyển trên một đơn vị tệp, làm tròn lên. Nếu mẫu số không dương, không có ngưỡng theo quy mô.

Các mốc hòa vốn khi chỉ thay từng biến là 5.001 doanh nghiệp nếu giữ nguyên cơ cấu, hoặc 1.932 doanh nghiệp ngoài nếu giữ 3.000 doanh nghiệp nội bộ, tỷ lệ tháng trả khoảng 3,02%, CASA tăng khoảng 40,71 triệu đồng trên mỗi bên chuyển. Không ghép các mức tối thiểu thành một dự báo. Phải chạy lại cả mô hình.

### E.7. Sensitivity Analysis – Phân tích độ nhạy

**Bảng 59.  Độ nhạy của NPV cơ sở**

| Biến thử riêng | Hai mức thử | NPV mức đầu, triệu đồng | NPV mức sau, triệu đồng |
|---|---|---|---|
| Giá gắn với phản ứng mua | 69.000 / 149.000 đồng | 196,90 | 173,62 |
| Tỷ lệ trả tại giá gốc | 2% / 12% | −64,87 | 571,18 |
| Tỷ lệ chuyển dòng | 20% / 50% | −661,80 | 1.040,89 |
| CASA tăng, triệu đồng | 25 / 65 | −693,33 | 1.072,42 |
| Biên vốn | 1,5% / 2,5% | −307,07 | 686,16 |
| Biên thanh toán | 0,06% / 0,18% | −82,88 | 461,98 |
| Đối tác kế toán | 10 / 100 | −477,04 | 1.022,78 |
| Tỷ lệ duy trì | 75% / 90% | 157,08 | 205,78 |

Tỷ lệ trả = giá trị nhỏ hơn giữa 100% và tỷ lệ gốc × (giá / 99.000) mũ −1,2. Khi giá là 69.000 và 149.000 đồng, tỷ lệ trả lần lượt là 9,25% và 3,67%. Thử độ co giãn −0,6 đến −1,8. NPV thấp nhất tương ứng là 121,14 và 94,07 triệu đồng. Ở độ co giãn −1,2, giá 69.000 đồng cho NPV 196,90 triệu đồng, cao hơn 7,35 triệu so với giá 99.000 đồng. Nhóm chọn thử 99.000 đồng vì NPV không xuống dưới 189,55 triệu đồng trong dải đã thử và người nâng gói vẫn còn lợi 252.000 đồng/năm ở kịch bản cơ sở. Tỷ lệ trả 6% tại giá gốc là giả định cố định trong công thức. Nếu giảm giá còn 69.000 đồng, cần khoảng 9,08% tháng trả để ngang NPV hiện tại.

Nếu tệp và cả hai khoản biên ngân hàng trên mỗi doanh nghiệp cùng giảm 30%, tỷ lệ trả còn 2% và mọi chi phí tăng 20%, NPV còn −1.644,95 triệu đồng. Riêng chi phí tăng 20% đã làm NPV còn −368,71 triệu đồng.

Nếu chỉ nhóm đối tác có biên vốn và biên thanh toán thấp hơn 20% so với nhóm nội bộ, NPV cơ sở giảm còn −40,58 triệu đồng. Chênh lệch tối đa để hòa vốn là 16,47%.

**So cách thu trên cùng nền cơ sở**

| Phương án | Ai trả và trả bao nhiêu | DN còn dùng năm 3 | NPV cơ sở, triệu đồng |
|---|---|---|---|
| A. Hết thử phải mua | 8% mua thuê bao 99.000 đồng/tháng | 352 | −1.663,96 |
| B. Mua lượt | 10% mua gói 3 hồ sơ giá 39.000 đồng/tháng | 4.400 | 65,59 |
| C. Chia tiền bù | 25% ký, trả 10% tiền bù tăng thêm đã xác nhận | 4.400 | −305,79 |
| D. Cơ bản và Điều tra | 6% tháng dùng trả 99.000 đồng | 4.400 | 189,55 |

Tất cả cùng chịu chi phí thu hút trên tệp kích hoạt. A chỉ giữ người trả sau thử và chưa trừ chi phí dùng tạm. B giới hạn một gói mỗi tháng. C thử tiền bù 504.000 đồng/năm trên bên tham gia, bằng 3,6 tỷ đồng doanh số × 0,04% thiếu thật × 35% thu thêm. C chịu chi phí Điều tra cho cả người ký dù không thu được tiền. Chỉ ghi phí chia trên tiền bù sau xác minh. Cả bốn cách giữ cùng chi phí nền. Nếu phải thêm bộ máy xử lý tranh chấp phí, C còn kém hơn.

## Appendix F. Chapter Details – Chi tiết theo chương

Phụ lục này giữ bảng, ví dụ và điều kiện đầy đủ đứng sau bản rút gọn ở chương 1–11. Số mục đi theo thân bài, nên chi tiết của mục 7.3 nằm ở F.7.3. Nội dung đã trình bày trọn ở thân bài thì không lặp lại. Trong phụ lục này, “chương này” là chương cùng số ở thân bài.

### F.1. Business Context & Problem Definition – Bối cảnh kinh doanh và xác định vấn đề

#### F.1.1. Market Context & Key Drivers – Bối cảnh thị trường và các yếu tố thúc đẩy

Nhà bán hàng thu tiền qua ngày càng nhiều bên trung gian. Mỗi bên có cách trừ phí, lịch chuyển và chứng từ riêng, nên kế toán phải ghép nhiều nguồn mới biết một đơn đã nhận đủ tiền hay chưa. Các dữ kiện ở Bảng 60 cho thấy nhu cầu tồn tại. Chúng chưa đo được tần suất sai lệch hay mức sẵn lòng chi trả cho Finora.

**Bảng 60.  Dữ kiện thị trường và giới hạn khi sử dụng**

| Dữ kiện và thời điểm | Ý nghĩa với bài toán | Giới hạn |
|---|---|---|
| Chín tháng đầu năm 2026 có hơn 24 tỷ giao dịch không dùng tiền mặt, tăng 34,49% so với cùng kỳ [12]. | Thanh toán không dùng tiền mặt tăng trên toàn quốc. Chưa đo số giao dịch từng nhà bán phải đối chiếu. | Số liệu toàn quốc, không riêng nhà bán lẻ. |
| Sáu tháng đầu năm 2026, bốn sàn lớn đạt tổng giá trị hàng bán (GMV) 264,8 nghìn tỷ đồng, tăng 19%. Shopee chiếm 54,5%, TikTok Shop 43,4% [13]. | Sàn là bên giữ tiền và trừ phí của một phần doanh thu lớn. | GMV do YouNet ECI ước tính, không phải số tiền nhà bán thực nhận. |
| Khảo sát năm 2024, công bố tháng 3/2026. Trong 80 doanh nghiệp nhỏ và vừa, 42% khó đối chiếu doanh thu Shopee, TikTok, 53% thiếu chứng từ từ sàn, 47% thiếu quy trình kiểm soát hoàn trả, giảm giá [14]. | Bằng chứng trực tiếp về khó khăn đối chiếu, thiếu chứng từ và kiểm soát hoàn tiền. | Mẫu chọn có chủ đích, ngành thời trang và thực phẩm chức năng tại Hà Nội, TP.HCM. |
| Trong khảo sát 15.000 nhà bán hàng dùng Sapo, 32,28% dự kiến mở rộng kênh bán năm 2026. Khoảng 70% giao dịch năm 2025 không dùng tiền mặt [9]. | Thêm kênh là thêm hợp đồng, lịch chuyển và mẫu bảng kê. | Mẫu là khách hàng của một nền tảng. |
| VPBank phục vụ khoảng 200.000 khách hàng SME cuối năm 2025, tăng 30% [15]. | Ngân hàng có sẵn tệp doanh nghiệp để thử nghiệm và có lý do giữ dòng tiền bán hàng. | Chưa biết bao nhiêu khách hàng bán lẻ đa kênh. |

Từ các dữ kiện này, nhóm rút ra bốn yếu tố thúc đẩy nhu cầu đối soát.

- **Mở thêm kênh bán.** Mỗi kênh là một hệ thống ghi đơn và một mẫu báo cáo riêng.

- **Đa dạng phương thức thu.** Chuyển khoản, thẻ, ví, COD và tiền mặt cùng tồn tại trong một doanh nghiệp.

- **Bên trung gian giữ tiền.** Sàn, hãng và cổng trừ phí trước khi chuyển phần còn lại.

- **Lệch thời điểm.** Ngày bán, ngày giao, ngày quyết toán và ngày tiền về là bốn mốc khác nhau.

#### F.1.2. Merchant Operating & Payment Landscape – Đặc điểm vận hành và hệ sinh thái thu tiền của merchant

Cách tiền đi về quyết định cách đối soát. Cùng là COD, nếu sàn quyết toán thì theo đường tiền của sàn. Nếu hãng trả trực tiếp thì theo phiên chuyển của hãng. Bảng 61 tổng hợp sáu hình thức thu và căn cứ cần có.

**Bảng 61.  Hình thức thu tiền và căn cứ đối soát**

| Hình thức | Tiền về theo đường nào | Căn cứ đối soát | Điểm dễ lệch |
|---|---|---|---|
| Tiền mặt | Thu trực tiếp tại điểm bán. | Sổ quỹ và tiền đếm cuối ca. | Thiếu quỹ, ghi nhầm phương thức. |
| Chuyển khoản, QR trực tiếp | Khách chuyển thẳng vào tài khoản doanh nghiệp. | Đơn hàng và sao kê. | Hai khoản trùng số tiền, nội dung chuyển không rõ. |
| Thẻ qua POS | Đơn vị thanh toán thẻ trả theo lô. | Báo cáo giao dịch, phí và sao kê. | Phí khác hợp đồng, tranh chấp thẻ. |
| Ví điện tử, cổng thanh toán | Đối tác xử lý rồi quyết toán theo thỏa thuận. | Báo cáo giao dịch và quyết toán. | Thu hai lần, giữ tiền, đổi biểu phí. |
| COD do hãng trả | Hãng thu của khách, trừ cước rồi chuyển theo phiên. | Vận đơn, bảng kê, sao kê tài khoản đích. | Đơn vắng trên bảng kê, chậm chuyển. |
| Sàn thương mại điện tử | Sàn quyết toán vào số dư người bán, sau đó rút về ngân hàng. | Báo cáo quyết toán, lịch sử rút tiền, sao kê. | Phí, phạt, trợ giá, tiền còn nằm ở số dư sàn. |

Nguồn: S1, Bảng 7. TikTok Shop quản lý quyết toán đơn và lịch sử rút tiền ở hai nơi riêng [25]. Trên tính năng đối soát Shopee của Sapo, đơn được coi là đã thanh toán khi tiền vào ví người bán [24]. Tiền vào ví sàn và tiền vào ngân hàng vì vậy là hai trạng thái khác nhau.

#### F.1.3. Current Reconciliation Practices – Thực trạng đối soát doanh thu tại Việt Nam

Cùng một đơn hàng, vận đơn chứng minh việc giao, bảng kê cho biết đối tác đã trừ gì, còn sao kê xác nhận khoản thực nhận. Ba mức tự động hóa cùng tồn tại, có khi trong một doanh nghiệp.

**Bảng 62.  Ba mức tự động hóa trong đối soát**

| Mức | Cách làm | Ví dụ công khai và giới hạn |
|---|---|---|
| Thủ công | Mở từng giao dịch, chứng từ, bảng kê để so. | Trước khi nối ngân hàng, nhân viên chuỗi 7 cửa hàng Cái Lò Nướng kiểm từng khoản chuyển và cộng lại cuối ngày [20]. |
| Bán tự động | Dùng bảng tính, công thức tra cứu hoặc nhập bảng kê vào phần mềm. | Haravan hỗ trợ đối chiếu vận đơn [3]. AMIS đối chiếu sao kê với sổ [4]. Người dùng vẫn phải xử lý dòng lệch. |
| Tự động | Nối dữ liệu giữa các hệ thống, ghép theo quy tắc. | Di Động Việt đối chiếu giao dịch ngân hàng với đơn đã thu [21]. Sapo kiểm phí và đơn quá hạn trên Shopee [24]. Người dùng giám sát và xác minh ngoại lệ. |

Ví dụ [20] và [21] do nhà cung cấp công bố. Phạm vi việc còn lại phụ thuộc cách tổ chức. Với đơn tự kết nối trên Nhanh.vn, doanh nghiệp tự nhận bảng kê và kiểm cước [22]. Với đơn gửi qua Nhanh.vn, nền tảng kiểm trước, doanh nghiệp xác nhận đã nhận tiền [23]. Tin tuyển dụng của Nail La Mos giao kế toán bán hàng kiểm nhiều nguồn và theo dõi tiền chưa về [5]. Công cụ đã giảm việc ghép dòng. Phần xác minh ngoại lệ và theo đến khi tiền về vẫn do con người làm.

#### F.1.4. Market Segmentation & Target Segment – Phân khúc thị trường và lựa chọn khách hàng mục tiêu

##### F.1.4.1. Segmentation Criteria – Tiêu chí phân khúc

Nhóm phân khúc theo hai tiêu chí: tiền về qua đường nào và ai chịu trách nhiệm đối soát. Hai tiêu chí này quyết định số nguồn chứng từ và khối lượng xác minh. Doanh thu và số cửa hàng chưa được dùng làm ngưỡng vì chưa có số liệu cho thấy chúng quyết định độ khó của việc đối soát.

##### F.1.4.2. Segment Evaluation & Selection – Đánh giá và lựa chọn phân khúc

**Bảng 63.  So sánh bốn nhóm nhà bán lẻ theo cách tổ chức đối soát**

| Nhóm | Công việc phát sinh | Người theo dõi | Mức phù hợp |
|---|---|---|---|
| Thu trực tiếp tại quầy hoặc chuyển khoản | So hóa đơn với quỹ và ngân hàng. Tìm đơn cho khoản chưa rõ. | Chủ cửa hàng, thu ngân | Thấp. Ít bên trung gian, mã thanh toán riêng có thể đã đủ. |
| Chủ cơ sở tự đối soát tiền qua trung gian | So đơn, bảng kê, khấu trừ và tiền về. Tự làm việc với đối tác. | Chủ cơ sở | Trung bình. Có nhu cầu, ít bước bàn giao giữa nhiều người. |
| Bộ phận vận hành đối soát chi tiết trên sàn | Kiểm phí, đơn trả, khoản hoàn rồi chuyển kế toán [26], [28]. | Vận hành sàn cùng kế toán | Trung bình. Trọng tâm là phí sàn, ít theo nợ nhiều đối tác. |
| Kế toán đối soát nhiều nguồn thu (nhóm được chọn) | So đơn với từng bảng kê, tiền về và công nợ. Theo khoản chưa khớp qua các kỳ [5], [27]. | Kế toán bán hàng, kế toán tổng hợp | Cao. Nhiều nguồn, có bàn giao, có người kiểm độc lập. |

Nguồn: S1, Bảng 24. Mức phù hợp là đánh giá của nhóm dựa trên mô tả công việc công khai. Chưa có số liệu so mức thiệt hại giữa bốn nhóm.

##### F.1.4.3. Target Segment Profile – Đặc điểm phân khúc mục tiêu

Nhóm trọng tâm là doanh nghiệp bán lẻ có kế toán theo dõi cả tiền do sàn quyết toán lẫn COD của đơn tự bán do hãng trả trực tiếp. Doanh nghiệp phù hợp có đủ bốn đặc điểm.

- Có ít nhất hai đường quyết toán và lấy được chứng từ của từng đường.

- Có kế toán bán hàng lập hồ sơ và một người khác đủ quyền kiểm lại.

- Vẫn phải xác minh và bàn giao thủ công sau khi đã dùng phần mềm.

- Chủ doanh nghiệp quyết định được việc nối dữ liệu và cách thu tiền.

Nếu cấu hình mã thanh toán đã giải thích đủ từng khoản, doanh nghiệp nên cải tiến công cụ hiện có trước. Đây là tiêu chí chọn nơi thử, chưa phải số đo quy mô thị trường.

##### F.1.4.4. Channel Focus & Rationale – Kênh trọng tâm và cơ sở lựa chọn

Hai kênh trọng tâm là **sàn thương mại điện tử** và **COD của kênh tự bán**. Lý do chọn:

- Hai luồng có bên trả tiền, cách trừ phí và mốc xác nhận khác nhau, nên khó gộp vào một phép so.

- Bằng chứng khảo sát [14] tập trung vào doanh thu sàn, chứng từ từ sàn và hoàn trả.

- Đổi tài khoản, gộp kỳ hoặc trừ cước đều làm khoản COD khó truy [10], [11], [17].

Các giao dịch thẻ, chuyển khoản, ví và tiền mặt vẫn được phân loại và kiểm tra trong MVP. Chúng không phải trọng tâm thử nghiệm.

#### F.1.5. Existing Solutions & Market Gaps – Giải pháp hiện có và khoảng trống thị trường

##### F.1.5.1. Existing Solution Landscape – Các nhóm giải pháp hiện có

- **Phần mềm bán hàng.** Sapo, Haravan và Nhanh.vn đối chiếu đơn với bảng kê của sàn hoặc hãng [3], [22], [24].

- **Phần mềm kế toán.** AMIS Kế toán so sao kê với sổ [4]. Dynamics 365 cho đặt quy tắc ghép sao kê [31].

- **Kết nối ngân hàng.** MISA eShop và SePay nhận giao dịch từ tài khoản VPBank, hỗ trợ gạch nợ khi nhận diện được đơn [29], [30].

- **Công cụ AI đối soát ở nước ngoài.** Xero gợi ý hóa đơn khớp với khoản thu, người dùng góp ý rằng công cụ gợi ý cả người nợ cùng số tiền [37]. Ledge dừng lại hỏi người khi chưa chắc [38]. Finora không coi việc đọc nội dung, gợi ý hay biết dừng là khác biệt.

- **Bảng tính và kiểm tay.** Còn dùng khi hồ sơ ít hoặc khoản tiền đi qua nhiều hệ thống.

##### F.1.5.2. Solution Comparison – So sánh khả năng đáp ứng

**Bảng 64.  So sánh các phương án và điều kiện nên chọn**

| Phương án | Việc đã làm được | Khi nào đủ, khi nào chưa |
|---|---|---|
| Bảng tính và kiểm tay | Ghi từng khoản, hạn, người xử lý. Một người khác kiểm lại. | Đủ khi ít hồ sơ. Khó giữ lịch sử qua nhiều kỳ và nhiều đối tác. |
| Cấu hình phần mềm đang dùng | Haravan đối chiếu vận đơn [3]. AMIS đối chiếu sao kê với sổ [4]. | Nên chọn trước nếu mã thanh toán đã giải thích đủ từng khoản. Cần kiểm thêm khi khoản tiền đi qua nhiều hệ thống. |
| Đối soát chỉ bằng quy tắc | Tính số phải nhận, ghép hai chiều, xếp ưu tiên. | Đủ khi điều kiện rõ. Không tự đọc được giải trình hay tìm phản chứng trong chứng từ. |
| Giao mô hình ngôn ngữ kết luận | Đọc văn bản, đề xuất cách giải thích. | Không chọn. Số tiền và quyền ký cần kết quả kiểm lại được. |
| Finora: quy tắc, AI và người duyệt | Quy tắc tính tiền. AI tìm phản chứng và chứng từ còn thiếu. Người có tên quyết định và theo dõi đến khi có kết quả. | Đáng dùng khi doanh nghiệp vẫn phải xác minh và bàn giao thủ công. Chỉ giữ AI ở việc đo được lợi ích theo R12. |

##### F.1.5.3. Unmet Needs & Market Gaps – Nhu cầu chưa được đáp ứng

Một đơn có thể đã đối soát trên sàn nhưng khoản rút vẫn chưa vào ngân hàng. Khi đổi tài khoản, tiền GHTK đang xử lý có thể về tài khoản cũ [10]. Nếu khách chịu cước, số hãng thu và số chuyển cho cửa hàng còn khác nhau [11]. Bốn phép thử dưới đây cho biết công cụ đang dùng đã đủ hay chưa.

**Bảng 65.  Phép thử khoảng trống của công cụ đang dùng**

| Tình huống | Đã đủ khi | Phần cần bổ sung khi chưa đủ |
|---|---|---|
| Đơn nằm trong một phiên COD gộp | Từ khoản ghi Có truy được về phiên và về phần của đơn. | Lịch sử tài khoản nhận và liên kết từng dòng kê. |
| Hai nghĩa vụ cùng số tiền | Có mã thanh toán riêng hoặc chứng từ chỉ đúng một nghĩa vụ. | Giữ khoản chưa phân bổ, nêu hai chứng từ cạnh tranh, giao người xác minh. |
| Bài học của kế toán được dùng lại | AI giải lại đúng ca gốc khi không thấy đáp án. | Giải lại ca gốc chỉ với bài học đó, ra khác thì chưa lưu. |
| Đối tác bù một phần | Hồ sơ giữ số đã bù, số còn mở, hạn và người theo dõi. | Gắn chứng từ thực hiện với phần còn lại qua kỳ kế toán. |

Nguồn: S1, Bảng 30. Hướng dẫn công khai chưa đủ để kết luận một nhà cung cấp thiếu chức năng ở mọi gói dịch vụ. Finora cần chứng minh giá trị ở việc nối chứng từ và giao phần còn mở cho đúng người. Mức cải thiện so với công cụ hiện có được kiểm theo R12.

#### F.1.7. Business Objectives – Mục tiêu kinh doanh

##### F.1.7.1. Merchant Objectives – Mục tiêu đối với merchant

**Bảng 66.  Mục tiêu của merchant và cách kiểm**

| Mục tiêu | Kết quả nghiệp vụ | Cách kiểm |
|---|---|---|
| Biết đúng tiền còn ở đâu | Mỗi đơn có số phải nhận, ngày phải nhận hoặc lý do để trống. | Độ phủ và độ đúng, mục 11.1 |
| Không làm khách thiệt | Tiền khách được xử lý trước. Hoàn đúng một lần, đúng số khách đã trả. | Lỗi an toàn bằng 0, mục 11.1 |
| Theo đến khi có kết quả | Mỗi khoản lệch có người, hạn và điều kiện đóng. | Bàn giao đúng lần đầu, mục 11.1 |
| Giảm công đối soát | Bớt thời gian tìm chứng từ và hỏi lại. | Phút thao tác trên 100 đơn, mục 11.7 |
| Chọn kênh thu có căn cứ | Quyết định giữ, đổi, thêm, bỏ dựa trên lợi ích ròng. | Khuyến nghị hợp lệ cho 40/40 doanh nghiệp |

##### F.1.7.2. Bank Objectives – Mục tiêu đối với ngân hàng

VPBank phục vụ khoảng 200.000 khách hàng SME. Định hướng năm 2026 của Khối SME gồm thanh toán số, hệ sinh thái đơn vị chấp nhận thanh toán và nền tảng NEOBiz [15]. Finora hướng tới bốn mục tiêu cho ngân hàng.

- **Giữ dòng tiền bán hàng.** Tăng số dư không kỳ hạn và doanh số thanh toán của doanh nghiệp bán lẻ.

- **Hiểu nhu cầu thu tiền.** Đề xuất dịch vụ VPBank khi số liệu của merchant cho thấy có lợi, có báo giá và có sự đồng ý.

- **Giảm chi phí hỗ trợ.** Yêu cầu tra soát gửi tới ngân hàng có đủ mã giao dịch và chứng từ ngay từ đầu.

- **Thu phí dịch vụ tự chọn.** Chỉ mời mua Điều tra khi giá trị số giờ có thể dành thêm cho công việc khác bù được phí nâng gói. Đo tỷ lệ thanh toán và gia hạn thực tế.

Đây là mục tiêu cần kiểm chứng. Lợi ích ước tính và giới hạn nằm ở mục 11.4 và mục 11.5.

### F.2. Stakeholders & User Needs – Các bên liên quan và nhu cầu người dùng

#### F.2.1. Stakeholder Identification – Xác định các bên liên quan

**Bảng 67.  Các bên liên quan và mức độ tham gia**

| Bên liên quan | Quan tâm đến điều gì | Ảnh hưởng tới Finora | Tham gia MVP |
|---|---|---|---|
| Kế toán bán hàng, kế toán tổng hợp | Số đúng, căn cứ đủ, phần còn mở rõ ràng. | Người dùng chính, lập phần lớn hồ sơ. | Dùng trực tiếp |
| Chủ doanh nghiệp | Tiền còn ở đâu, kênh nào đáng giữ, dữ liệu dùng vào việc gì. | Người mua, người duyệt, người cho phép dùng dữ liệu. | Dùng trực tiếp |
| Vận hành kênh, thu ngân, kho, chăm sóc khách hàng | Biết chính xác chứng từ nào cần lấy và hạn nào. | Giữ chứng từ gốc quyết định kết luận. | Qua yêu cầu chứng từ |
| Khách mua | Không bị thu hai lần, nhận đủ khoản hoàn. | Bên cần được bảo vệ trước tiên. | Không truy cập |
| Sàn, hãng, cổng, ngân hàng thanh toán | Nhận yêu cầu đúng phạm vi, đủ mã tham chiếu. | Bên có nghĩa vụ trả tiền hoặc xác nhận. | Mai ghi lại phản hồi |
| VPBank | Giữ dòng tiền SME, thử nghiệm an toàn. | Ngân hàng được đề nghị xem xét tài trợ thử nghiệm và có dịch vụ thu tiền để so sánh. | Ngoài MVP, không có màn hình riêng |

#### F.2.2. Stakeholder Roles & Responsibilities – Vai trò, trách nhiệm và phạm vi tham gia

**Bảng 68.  Vai trò, trách nhiệm và giới hạn quyền**

| Vai trò | Việc cần làm | Quyền và điểm bàn giao |
|---|---|---|
| Mai, kế toán bán hàng | Xếp ưu tiên, xác minh tiền khách, tính khoản còn mở, gom chứng cứ. | Lập nháp, ký nếu có phân quyền. Theo dõi đến khi có kết quả và chuyển phần chưa xong. |
| Khoa, kế toán tổng hợp | Kiểm công nợ chi tiết và nhật ký chung, giải trình số dư chuyển kỳ. | Kiểm tra độc lập, có thể ký thứ hai nếu được giao. Xác nhận chứng từ điều chỉnh. |
| Hà, chủ doanh nghiệp | Quyết định cách thu tiền, chi phí và mục đích dùng dữ liệu. | Duyệt trong phạm vi được giao. Chọn phương án kênh, cấp hoặc rút sự đồng ý. |
| Thu ngân, kho, vận hành, chăm sóc khách hàng | Xác nhận lần thu, hủy, nhập hàng trả, mốc giao hãng và phản hồi với khách. | Cung cấp đúng chứng từ của vụ được giao. Không mặc nhiên có quyền ký hoặc xem toàn bộ tài khoản. |
| Khách mua | Được ghi nhận đúng số đã trả, tránh bị thu lần nữa và nhận đúng khoản hoàn. | Nhận thông tin qua đầu mối doanh nghiệp. Dữ liệu định danh được che. |
| Hãng, sàn, cổng và ngân hàng | Xác nhận giao dịch hoặc kỳ chuyển thuộc trách nhiệm của mình. | Ngân hàng thanh toán thẻ xử lý tranh chấp thẻ. Đối với COD và sàn, gửi hồ sơ đến đúng đối tác qua người phụ trách. |

Quyền ký và quyền xem gắn với từng doanh nghiệp, không gắn với chức danh. Chi tiết phân quyền nằm ở mục 9.3 và mục 9.6.

#### F.2.3. User Personas – Chân dung người dùng

Doanh nghiệp trong chân dung là một công ty bán dụng cụ làm móng tại TP.HCM, có cửa hàng, kho, gian hàng trên sàn và kênh tự bán. Các nhân vật và tình huống W01, X01, W02 do nhóm xây dựng ở S1 §5.4. MCH-011 và MCH-018 là hai doanh nghiệp mô phỏng riêng trong gói [2]. Nhóm chưa phỏng vấn người dùng thật.

**Bảng 69.  Tóm tắt bốn chân dung người dùng**

| Người dùng | Khi nào dùng Finora | Thế nào là xong việc | Khó khăn chính |
|---|---|---|---|
| Mai · Kế toán bán hàng | Hằng ngày. Người dùng chính. | Mỗi khoản lệch có bên chịu trách nhiệm, số tiền, chứng từ và ngày kiểm tiếp. | P01–P06, P08 |
| Khoa · Kế toán tổng hợp | Khi nhận bàn giao và khi khóa kỳ. | Số dư chuyển kỳ có lý do. Bút toán điều chỉnh có hai người chịu trách nhiệm. | P05, P06 |
| Hà · Chủ doanh nghiệp | Khi cần ký hoặc xem kênh thu. | Ký đúng việc cần ký trong ít phút. Biết kênh nào cần giữ hoặc thử đổi. | P01, P07, P08 |
| Vận hành kênh | Khi có yêu cầu chứng từ. | Biết đúng chứng từ cần lấy, để chứng minh điều gì và hạn nào. | P02, P03, P05 |

##### F.2.3.1. Sales Accountant – Kế toán bán hàng (Mai)

Mai đối chiếu đơn, bảng kê và sao kê của sàn, hãng vận chuyển và cổng. Mai phải trả lời ba câu: khách đã trả đủ chưa, đối tác còn nợ bao nhiêu và khoản nào sắp hết hạn phản hồi. Mai lập nháp đề nghị, ký nếu được phân quyền và theo đến khi có kết quả. Rủi ro lớn nhất của Mai là gán nhầm một khoản tiền rồi nhắc khách đã trả.

##### F.2.3.2. General Accountant – Kế toán tổng hợp (Khoa)

Khoa nhận số dư từ Mai, kiểm công nợ chi tiết với nhật ký chung và giải trình khi khóa kỳ. Khoa cần biết vì sao một khoản còn mở mà không phải hỏi lại từ đầu. Khoa là người kiểm độc lập và có thể ký lần hai nếu được giao. Rủi ro lớn nhất của Khoa là khóa sổ khi chưa có chứng từ thực hiện.

##### F.2.3.3. Business Owner – Chủ doanh nghiệp (Hà)

Hà ít thời gian. Hà quyết định cách thu tiền, chi phí và việc chia sẻ dữ liệu. Hà cần thấy hành động, số tiền, căn cứ và phần chưa rõ trên một màn hình trước khi ký. Hà cũng cần so các kênh trên cùng một cách tính. Rủi ro lớn nhất của Hà là ký một việc mà sau đó không giải thích được.

##### F.2.3.4. Channel Operations Staff – Nhân viên vận hành kênh

Nhân viên vận hành làm việc với sàn và hãng, giữ mốc giao hàng, mã khiếu nại và đầu mối đối tác. Họ cần một yêu cầu ghi rõ chứng từ, mục đích và hạn. Trong MVP họ trả lời ngoài hệ thống, Mai nhập kết quả vào hồ sơ.

#### F.2.4. User Pain Points – Các khó khăn của người dùng (P01–P08)

P01–P06 giữ nguyên mã đã dùng ở S1. P07 và P08 bổ sung cho chủ doanh nghiệp. Mỗi User Story ở chương 6 phải dẫn về ít nhất một mã trong Bảng 70.

**Bảng 70.  Khó khăn của người dùng và dấu hiệu từ thực tế**

| Khó khăn | Ai chịu | Dấu hiệu từ thực tế | Hậu quả nếu bỏ qua |
|---|---|---|---|
| P01. Khách bị thu thừa hoặc chậm hoàn | Khách mua, Mai | Ủy ban Cạnh tranh Quốc gia nêu tình huống người mua bị trừ tiền hai lần khi thanh toán trực tuyến báo lỗi [16]. | Khách chờ lâu hoặc được hoàn hai lần. |
| P02. Đơn vắng trên bảng kê | Mai, vận hành | Phải so danh sách vận đơn với bảng kê của từng hãng [3]. Nếu chỉ kiểm tổng phiên thì không thấy đơn vắng. | Mất dấu một khoản phải thu. |
| P03. Phí hoặc phạt chưa rõ căn cứ | Mai | 53% doanh nghiệp trong mẫu [14] thiếu chứng từ từ sàn. Khách trả cước nhưng biên bản chuyển tiền vẫn trừ cước [11]. | Chấp nhận khoản trừ sai, hoặc khiếu nại sai. |
| P04. Chưa rõ bên nào đang giữ tiền | Mai | Tiền đang xử lý có thể về tài khoản cũ khi đổi tài khoản [10]. Sapo Express gộp kỳ dưới 50.000 đồng sang kỳ sau [17]. | Đòi sai bên hoặc đòi trước hạn. |
| P05. Chậm phản hồi hoặc đóng hồ sơ sớm | Mai, Khoa | Với báo cáo phí theo tháng, VNPAY cho đơn vị bán hàng 1 ngày để phản hồi. Quá hạn, số liệu được coi là đã chấp nhận [18]. | Số liệu báo cáo phí có thể được coi là đã chấp nhận. Khoản còn mở có thể bị bỏ sót khi bàn giao. |
| P06. Tiền và sổ lệch nhau | Khoa | Ví dụ của Sapo Accounting: hãng thu 100 triệu đồng, chuyển 98 triệu và giữ 2 triệu tiền cước. Phải ghi riêng phần cước thì công nợ mới hết treo [19]. | Nhắc nợ khách đã trả, khóa sổ sai. |
| P07. Chưa biết kênh thu nào đáng giữ | Hà | Gần một phần ba nhà bán hàng trong khảo sát [9] dự kiến mở thêm kênh. Nhóm giả định chủ doanh nghiệp khó so sánh các kênh thu theo chi phí, tốc độ và số còn mở, vì số liệu nằm ở nhiều nguồn. | Đổi kênh theo lời chào, không theo lợi ích ròng. |
| P08. Ký khi chưa thấy căn cứ, dữ liệu dùng sai mục đích | Hà, Mai | Mục 6.4 của đề [1] buộc có người duyệt, dấu vết và sự đồng ý riêng. Nhóm chưa có số liệu thị trường cho khó khăn này. | Không quy được trách nhiệm, lộ dữ liệu. |

#### F.2.5. User Needs – Nhu cầu của người dùng (N01–N08)

**Bảng 71.  Nhu cầu và dấu hiệu đã được đáp ứng**

| Nhu cầu | Người cần | Được đáp ứng khi |
|---|---|---|
| N01. Phân biệt lần thu, đảo và hoàn trước khi liên hệ khách. | Mai | Mỗi lần thu có mã riêng và số còn phải hoàn. |
| N02. Lập danh sách đơn đủ điều kiện độc lập với bảng kê. | Mai, vận hành | Đơn vắng xuất hiện trong danh sách ngoại lệ kèm tên hãng. |
| N03. Tính lại theo đúng phiên bản điều khoản, chỉ ra căn cứ còn thiếu. | Mai | Mở được công thức, mã hợp đồng và chứng từ còn thiếu. |
| N04. Chỉ rõ đối tác, số ròng, ngày phải nhận và ngày kiểm tiếp. | Mai | Mỗi khoản có bên giữ tiền và một mốc ngày. |
| N05. Giao từng khoản cho một người, giữ hạn phản hồi và theo đến khi có chứng từ thực hiện. Khi thử nghiệm, tách thời gian thao tác khỏi thời gian chờ để biết bước nào làm chậm hồ sơ (giả thuyết). | Mai, Khoa | Mỗi khoản mở có người phụ trách và ngày kiểm. MVP lưu mốc từng bước. Khi thử nghiệm, kế toán ghi riêng phút thao tác và lý do phải làm lại. |
| N06. Tách tiền đã nhận, phần chưa phân bổ và sai sót ghi sổ. | Khoa | Hồ sơ lệch sổ nằm riêng, không có yêu cầu đòi tiền. |
| N07. So phí, tốc độ và khoản còn mở trên cùng nhóm giao dịch. | Hà | Với mỗi tỷ lệ, Hà xem được các đơn dùng để tính tử số và mẫu số. |
| N08. Thấy căn cứ, phiên bản và phạm vi trước khi ký hoặc cho dùng dữ liệu. | Hà, Mai | Người ký xem đúng bản sẽ thực hiện. Quyền dữ liệu cấp theo từng mục đích. |

#### F.2.6. Pain Point–User Need Mapping – Ma trận liên kết khó khăn và nhu cầu người dùng

Dấu ● là nhu cầu trực tiếp xử lý khó khăn. Dấu ○ là nhu cầu hỗ trợ. Mỗi khó khăn có đúng một nhu cầu trực tiếp cùng số thứ tự.

**Bảng 72.  Ma trận khó khăn và nhu cầu**

| Khó khăn | N01 | N02 | N03 | N04 | N05 | N06 | N07 | N08 |
|---|---|---|---|---|---|---|---|---|
| P01. Thu thừa, chậm hoàn | ● | – | – | – | ○ | ○ | – | ○ |
| P02. Đơn vắng trên bảng kê | – | ● | – | ○ | – | – | – | – |
| P03. Phí, phạt chưa rõ căn cứ | – | – | ● | – | ○ | – | ○ | – |
| P04. Chưa rõ bên giữ tiền | – | ○ | ○ | ● | ○ | – | – | – |
| P05. Chậm phản hồi, đóng sớm | – | – | – | ○ | ● | – | – | ○ |
| P06. Tiền và sổ lệch nhau | ○ | – | – | – | – | ● | – | – |
| P07. Chưa biết kênh đáng giữ | – | – | ○ | – | – | – | ● | – |
| P08. Ký thiếu căn cứ, dùng sai dữ liệu | – | – | – | – | – | – | – | ● |

Liên kết tiếp từ nhu cầu sang yêu cầu nghiệp vụ nằm ở mục 5.6.

### F.3. Business Process Analysis – Phân tích quy trình nghiệp vụ

#### F.3.1. As-Is Business Process – Quy trình nghiệp vụ hiện tại

##### F.3.1.1. Current Order-to-Cash Process – Quy trình từ bán hàng đến nhận tiền

**Bảng 73.  Năm giai đoạn từ đơn hàng đến tiền về**

| Giai đoạn | Việc diễn ra ở doanh nghiệp | Điều phải xác định được |
|---|---|---|
| 1. Tạo đơn | Ghi đơn tại cửa hàng, website hoặc sàn. | Giá trị đơn, giảm giá, phương thức thanh toán. |
| 2. Thực hiện đơn | Xuất kho, giao hàng, hủy hoặc nhận hàng trả. | Trạng thái giao, mốc bàn giao cho hãng. |
| 3. Thu tiền | Khách trả trực tiếp hoặc qua sàn, hãng, cổng. | Số khách đã trả, từng lần thu và bên đang giữ tiền. |
| 4. Quyết toán và chuyển tiền | Đối tác trừ phí, gộp phiên rồi chuyển. | Số ròng được nhận và ngày phải nhận. |
| 5. Đối soát và ghi sổ | So đơn, bảng kê, sao kê và công nợ. | Phần đã khớp, phần lệch và nghĩa vụ còn mở. |

Nguồn: S1, Bảng 8 và Phụ lục C của đề [1].

##### F.3.1.2. Current Reconciliation Workflow – Quy trình đối soát hiện tại

Thu ngân tách từng lần thu. Vận hành đối chiếu danh sách đơn với bảng kê, cước và khoản điều chỉnh [3]. Khi hãng báo đã chuyển, người được phép kiểm tài khoản đích, phiên và sao kê [6]. Kế toán phân bổ khoản thu vào sổ [4] và bàn giao phần chưa xong. Quy trình do nhóm tổng hợp ở S1, Bảng 21.

**Bảng 74.  Sáu bước đối soát hiện tại**

| Bước | Người thực hiện | Thao tác | Đầu ra |
|---|---|---|---|
| 1. Ghi nhận lần thu | Thu ngân, vận hành | Liên kết đơn với từng lần thu, hủy, trả và hoàn. | Mỗi lần thu gắn với đúng đơn, phương thức và bên nhận tiền. |
| 2A. Thu trực tiếp | Thu ngân | Kiểm quỹ theo ca hoặc so báo Có theo mã. | Khoản có chứng cứ thu. |
| 2B. Thu qua trung gian | Vận hành kênh | So hai chiều đơn đủ điều kiện với bảng kê, phí, điều chỉnh. | Đúng, thiếu, thừa hoặc chưa xác minh được. |
| 3. Kiểm tiền về | Người theo dõi tài khoản | Nối số dư, lệnh rút, phiên chuyển và ghi Có. | Phần đã phân bổ, phần chờ có mốc kiểm. |
| 4. Xác minh sai lệch | Đầu mối phụ trách | Gom chứng từ, ưu tiên tiền khách, giữ hạn phản hồi. | Yêu cầu gửi đối tác hoặc sửa phân bổ. |
| 5. Đối chiếu sổ | Kế toán | So phiếu quỹ, sao kê với chứng từ và công nợ. | Lệch sổ hoặc thiếu chứng từ. |
| 6. Kiểm kết quả | Kế toán, đầu mối | Kiểm chứng từ thực hiện và số còn mở. | Đóng phần đủ căn cứ, bàn giao phần còn lại. |

Ví dụ tại S1, Bảng 27. W01 có 780.000 đồng nằm trong phiên COD-01 trị giá 10 triệu về tài khoản cũ. Khi đổi hàng, X01 cần thu thêm 400.000 − 280.000 = 120.000 đồng theo cách tính chênh lệch [7]. W02 cùng người mua cũng cần thu 120.000 đồng. Một báo Có chưa rõ mục đích không đủ để tự gán cho X01 hoặc W02.

##### F.3.1.3. Existing Controls – Cơ chế kiểm soát hiện tại

Vận hành lập danh sách đơn đến hạn từ nguồn bán hàng, kể cả đơn vắng trên bảng kê. Kế toán đối chiếu cả chiều ngược từ ngân hàng về phiên và đơn. Khi đối tác phản hồi, người phụ trách chuyển chứng từ cho kế toán kiểm số đã bù, phần còn lại và hạn xử lý. Việc xác minh diễn ra song song với kiểm tiền về.

Trong quy trình hiện tại, con người quyết định cách phân bổ và xử lý chênh lệch. Các cơ chế này phụ thuộc vào người làm. Khi đổi người hoặc đổi kỳ, lý do chờ, hạn và chứng từ dễ bị mất.

#### F.3.2. Process Gaps & Root Cause Analysis – Phân tích hạn chế và nguyên nhân trong quy trình

##### F.3.2.1. Process Bottlenecks – Điểm nghẽn nghiệp vụ

**Bảng 75.  Năm điểm nghẽn trong quy trình hiện tại**

| Điểm nghẽn | Diễn biến | Khó khăn liên quan |
|---|---|---|
| Lập tập đơn cần đối soát (bước 2B) | Nếu bắt đầu từ bảng kê của đối tác thì không thấy đơn vắng. | P02 |
| Tính số phải nhận (bước 2B, 3) | Phí, cước và lịch nằm ở nhiều hợp đồng. Biểu phí có thể đổi giữa kỳ. | P03, P04 |
| Phân bổ khoản tiền về (bước 3, 5) | Một khoản Có gộp nhiều đơn hoặc trùng số với nhiều nghĩa vụ. | P04, P06 |
| Xác minh và giữ hạn (bước 4) | Chứng từ nằm ở nhiều người. Hạn phản hồi khác hạn nhận tiền. | P01, P03, P05 |
| Bàn giao phần còn mở (bước 6) | Chuyển con số nhưng thiếu lý do, hạn và người theo. | P05, P06, P08 |

##### F.3.2.2. Root Causes – Nguyên nhân gốc rễ

Đây là nguyên nhân ở cấp quy trình. Danh mục 22 mã nguyên nhân của từng đơn nằm ở mục 7.7 và mục A.4.

- **Không có khóa chung giữa các nguồn.** Đơn, giao dịch, phiên và ghi Có dùng các mã khác nhau.

- **So tổng thay vì so từng nghĩa vụ.** Hai đơn lệch ngược chiều vẫn cho tổng khớp.

- **Không lưu phiên bản hợp đồng khi tính.** Không biết khoản lệch do đối tác trừ sai hay sổ dùng biểu cũ.

- **Gộp ba loại việc vào một danh sách.** Khoản chờ, khoản đòi và khoản sửa sổ nằm lẫn nhau.

- **Coi việc gửi yêu cầu là xong.** Không có điều kiện đóng gắn với chứng từ thực hiện.

##### F.3.2.3. Business Impacts – Tác động đến hoạt động kinh doanh

**Bảng 76.  Tác động và đại lượng cần đo**

| Phạm vi | Tác động có thể xảy ra | Đại lượng cần đo |
|---|---|---|
| Khách mua | Chờ hoàn tiền, bị nhắc trả lần nữa. | Số còn phải hoàn, thời gian chờ, số lần liên hệ. |
| Dòng tiền | Tiền đến hạn chưa về, giảm vốn quay vòng. | Số quá hạn, số ngày chậm. |
| Quyền khiếu nại | Gửi muộn hoặc thiếu chứng từ nên mất quyền. | Số vụ lỡ hạn, giá trị được chấp thuận. |
| Thời gian làm việc | Nhiều người kiểm lại cùng một giao dịch. | Phút thao tác, số lần bàn giao và làm lại. |
| Sổ và công nợ | Tiền đã nhận vẫn treo sai đối tượng. | Số dư phải điều chỉnh, số ngày tồn đọng. |

Nguồn: S1, Bảng 22. Nhóm chưa có số đo thiệt hại tại doanh nghiệp thật. Giá trị ước tính và giả định nằm ở mục 11.5.

#### F.3.3. To-Be Business Process – Quy trình nghiệp vụ đề xuất

##### F.3.3.1. Proposed Workflow – Quy trình nghiệp vụ đề xuất

**Bảng 77.  Bảy bước của quy trình đề xuất**

| Bước và người phụ trách | Công việc | Điều kiện chuyển bước |
|---|---|---|
| 1. Mai tiếp nhận dữ liệu | Chọn doanh nghiệp, kỳ và mốc chốt. Kiểm tài khoản, tệp và phiên bản hợp đồng. | Biết phạm vi kiểm được và nguồn còn thiếu. |
| 2. Hệ thống xác định khoản phải nhận | Tính từng đơn theo hợp đồng và lịch. So hai chiều đơn, giao dịch, phiên, sao kê, sổ. | Tách tiền khách, tiền đối tác nợ, tiền đang về và lệch sổ. |
| 3. Mai kiểm khoản cần xử lý | Xem tiền khách và hạn phản hồi trước. AI nêu phản chứng và căn cứ còn thiếu. Mai xác nhận, sửa hoặc bác nguyên nhân. | Chỉ chờ khi lịch rõ, còn hạn và không có nghi vấn khác. |
| 4. Vận hành bổ sung, Mai lập nháp | Lấy chứng từ còn thiếu. Lập nháp theo căn cứ đã kiểm. | Thiếu căn cứ thì chặn đề nghị tiền, chỉ xin chứng từ 0 đồng. |
| 5. Người có quyền duyệt | Kiểm nguyên nhân đã được xác nhận, nội dung, phiên bản và chữ ký trước. Ký, trả lại hoặc từ chối. | Đề nghị tiền hoặc sửa sổ cần nguyên nhân đã xác nhận. Đủ chữ ký hợp lệ mới bàn giao mô phỏng. |
| 6. Mai và Khoa theo dõi | Kiểm chứng từ hoàn, bù trừ hoặc ghi Có và đối chiếu sổ. | Đóng từng nghĩa vụ khi đủ căn cứ. Phần còn lại chuyển kỳ. |
| 7. Hà xem kênh theo kỳ | So phí, tốc độ, tuổi nợ theo kênh, phương thức và đối tác. | Ghi quyết định và mốc xem lại. Dùng doanh thu cho việc khác phải xin phép riêng. |

Nguồn: S1, Bảng 33 và mục 6 của đề [1].

##### F.3.3.3. AI Intervention Points – Các bước có sự tham gia của AI

**Bảng 78.  Nơi AI tham gia và giới hạn**

| Bước | AI làm gì | AI không được làm |
|---|---|---|
| Bước 1. Tiếp nhận dữ liệu | Gợi ý ghép tiêu đề cột lạ. Đọc điều khoản trong hợp đồng để chủ doanh nghiệp duyệt trước khi dùng. | Tự áp hợp đồng hoặc tự nhận cột chưa rõ. |
| Bước 3. Điều tra ngoại lệ | Đọc chứng từ được phép, nêu giả thuyết, dẫn chứng, phản chứng và phần thiếu. | Sửa số tiền, kết luận khi thiếu nguồn. |
| Bước 4. Chọn hướng xử lý | Đề xuất hướng trong danh mục được phép và soạn lời giải thích. | Tạo hành động ngoài danh mục. |
| Trước bước 5 | Mô hình thứ hai rà bản nháp và chấm rủi ro (mục 9.5). | Thay chữ ký của người duyệt. |

MVP có đúng hai AI agent: Agent Điều tra ở bước 3 và Agent Thu hồi ở bước 4. Phần tính tiền, tính ngày, ghép dữ liệu và xếp ưu tiên do quy tắc thực hiện. Khuyến nghị kênh ở bước 7 cũng theo quy tắc R11, không gọi AI. Khi AI lỗi, kế toán vẫn xem được số liệu theo quy tắc và kiểm chứng từ thủ công. Nếu mô hình rà soát không trả kết quả hợp lệ, hệ thống chặn ký bản nháp đó.

##### F.3.3.4. Human Decision & Approval Points – Các bước con người quyết định và phê duyệt

**Bảng 79.  Nơi con người quyết định**

| Quyết định | Người quyết định | Điều phải thấy trước khi quyết định |
|---|---|---|
| Duyệt điều khoản AI đọc từ hợp đồng | Hà | Đoạn trích, trang gốc và ngày hiệu lực. Chưa duyệt thì điều khoản không được dùng. |
| Đánh giá kết quả điều tra | Mai | Dẫn chứng, phản chứng, phần thiếu. Sửa hoặc bác bỏ phải ghi lý do. Chưa xác nhận thì chưa ký được đề nghị tiền hoặc sửa sổ. |
| Chọn hướng xử lý | Mai | Nghĩa vụ thuộc về ai, số đủ căn cứ, hạn và điều kiện đóng. |
| Ký lần một khi cần hai chữ ký | Kế toán được giao | Hành động, số tiền, chứng từ và phiên bản. |
| Ký lần hai | Chủ hoặc kế toán khác được giao | Như trên, thêm chữ ký đầu và ảnh hưởng sổ. Bắt buộc khi trên 1.000.000 đồng hoặc sửa sổ. |
| Đóng hồ sơ | Mai, Khoa | Chứng từ thực hiện của từng nghĩa vụ. |
| Chọn kênh, cấp quyền dữ liệu | Hà | Điều kiện đổi kênh. Mục đích, trường dữ liệu và phiên bản đồng ý. |

#### F.3.4. As-Is vs. To-Be Comparison – So sánh quy trình hiện tại và quy trình đề xuất

**Bảng 80.  Khác biệt giữa quy trình hiện tại và quy trình đề xuất**

| Nội dung | Hiện tại | Với Finora | Yêu cầu |
|---|---|---|---|
| Tập đơn cần kiểm | Dễ bắt đầu từ bảng kê của đối tác. | Bắt đầu từ đơn đủ điều kiện, so ngược từ sao kê. | BR-02 |
| Số và ngày phải nhận | Tính tay theo từng hợp đồng. | Tính theo phiên bản hợp đồng, hiện công thức hoặc lý do để trống. | BR-01 |
| Thứ tự làm việc | Dễ làm khoản lớn trước. | Tiền khách, hạn phản hồi, rồi giá trị. | BR-03 |
| Khoản còn hạn | Lẫn với khoản cần đòi. | Tách riêng, có ngày kiểm lại. | BR-04 |
| Xác minh nguyên nhân | Đọc từng chứng từ, hỏi qua tin nhắn. | AI dẫn nguồn, nêu phản chứng và chứng từ còn thiếu. | BR-05 |
| Phê duyệt | Theo lời kể, khó truy lại. | Ký đúng phiên bản, đúng thẩm quyền, có biên nhận. | BR-06 |
| Theo dõi kết quả | Dễ coi việc gửi yêu cầu là xong. | Chỉ giảm số dư khi có chứng từ thực hiện. | BR-11 |
| Quyết định kênh | Dựa trên báo cáo có mẫu số khác nhau. | So trên cùng mẫu số, có điều kiện đổi. | BR-07 |

Những việc không đổi: con người vẫn quyết định, vẫn làm việc với đối tác và vẫn ghi sổ ngoài Finora.

#### F.3.5. Proposed User Journey – Hành trình người dùng trên Finora

**Bảng 81.  Thông tin phải dùng được trên từng màn hình**

| Điểm tương tác | Thao tác và kết quả có thể kiểm tra |
|---|---|
| Tổng quan | Chọn doanh nghiệp, kỳ và kênh. Xem thời điểm cập nhật, nguồn còn thiếu, mẫu số và khoản loại trừ. Mở được danh sách tạo nên chỉ số. |
| Hàng đợi | Xem tiền khách trước, hạn phản hồi, số tiền kèm chiều chênh lệch và khoản chưa xác định. Lọc theo bên, tuổi nợ, người phụ trách và nguyên nhân. Tách khoản chờ hợp lệ. |
| Chi tiết | Mở từ đơn hoặc dòng ngân hàng. Xem công thức, mốc tính ngày, chứng từ gốc đã che, mâu thuẫn và lịch sử thay đổi. Tách từng nghĩa vụ. |
| Điều tra và duyệt | AI trích nguồn, nêu giả thuyết và tài liệu cần bổ sung. Người xử lý xác nhận, sửa hoặc bác nguyên nhân, chọn phương án, ghi lý do. Người duyệt xem đúng phiên bản trước khi xác nhận hoặc trả lại. |
| Bàn giao | Sinh một biên nhận mô phỏng. Khi nhận dữ liệu mới, kiểm tra lại số dư, sổ và nghĩa vụ còn mở. Xem lại toàn bộ quyết định cũ. |
| Kênh và dữ liệu | Chủ xem phương án giữ, đổi, thêm, bỏ và điều kiện thay đổi lựa chọn. Việc cho phép dùng lại doanh thu diễn ra riêng, mặc định chưa cấp. |

Màn hình M01–M10 trong ui/README.md minh họa các điểm tương tác theo mục 6.2–6.4 của đề [1]. Các vai trò chỉ xem dữ liệu của doanh nghiệp được giao.

### F.4. MVP Scope, Assumptions & Risks – Phạm vi MVP, giả định và rủi ro

#### F.4.1. Solution Overview – Tổng quan giải pháp Finora

Finora là không gian làm việc giúp kế toán xác định ai còn nghĩa vụ thanh toán, số tiền cần xử lý và bằng chứng cần có trước khi trình duyệt. Chủ doanh nghiệp dùng cùng dữ liệu để duyệt và xem xét cách thu tiền. Sản phẩm có hai giao diện: Không gian kế toán và Màn chủ doanh nghiệp.

Giải pháp theo ba nguyên tắc.

- **Quy tắc tính tiền.** Mọi số tiền và ngày đến từ hợp đồng, chứng từ và quy tắc ở chương 7.

- **AI hỗ trợ xác minh.** AI đọc chứng từ, tìm phản chứng và chỉ ra phần còn thiếu (mục 8.2).

- **Con người quyết định.** Mỗi hành động có người duyệt có tên. Việc thực hiện diễn ra ngoài Finora (mục 9.3).

#### F.4.2. MVP Functional Scope – Phạm vi chức năng của MVP

Mọi đơn đều có kết quả phân tích, dự báo hoặc lý do chưa thể dự báo, kết quả đối chiếu và hướng xử lý phù hợp. Mọi doanh nghiệp đều nhận đánh giá kênh theo mục 6.2–6.3 của đề [1]. Trọng tâm thử nghiệm là sàn và COD. Các gói tại mục 11.3 là đề xuất sau MVP. Bản dự thi cho phép kiểm tra cả hai agent và các kiểm soát đã triển khai. Phần còn thiếu ghi ở mục 5.5 và 8.8. MVP chưa triển khai thu phí.

##### F.4.2.1. Analyze – Phân tích tình hình đối soát

Chọn doanh nghiệp, kỳ và kênh. Xem tiền đã về, tiền đang về, tiền quá hạn, tiền khách và lệch sổ. Mỗi con số mở được danh sách đơn phía sau. Yêu cầu: BR-02, BR-07.

##### F.4.2.2. Forecast – Dự báo số tiền và thời điểm nhận tiền

Tính số ròng, ngày phải nhận và ngày hết ân hạn cho từng đơn. Hiện công thức, mã hợp đồng và mốc tính ngày. Khi thiếu căn cứ thì để trống kèm lý do. Yêu cầu: BR-01.

##### F.4.2.3. Evaluate – Đánh giá và điều tra chênh lệch

So hai chiều đơn, thanh toán, quyết toán, sao kê và sổ. Phân loại nguyên nhân theo 22 mã. AI kiểm giả thuyết bằng chứng từ và nêu phần còn thiếu. Khoản còn hạn được tách khỏi ngoại lệ. Yêu cầu: BR-02, BR-04, BR-05.

##### F.4.2.4. Recommend – Đề xuất hành động và kênh thu tiền

Mỗi phát hiện có một hướng xử lý, người phụ trách, hạn và điều kiện đóng. Mỗi doanh nghiệp có khuyến nghị giữ, đổi, thêm hoặc bỏ kênh, có so với phương án VPBank gần nhất. Yêu cầu: BR-03, BR-06, BR-07, BR-11.

#### F.4.3. Data Scope & Sources – Phạm vi dữ liệu và nguồn dữ liệu

MVP chạy trên gói dữ liệu mô phỏng của Ban Tổ chức [2]: 40 doanh nghiệp, 2.400 đơn, chốt lúc 23:59:59 ngày 02/12/2026. Bảng 82 nêu căn cứ tối thiểu của từng nguồn.

**Bảng 82.  Nguồn vào và xử lý khi thiếu dữ liệu**

| Nguồn | Căn cứ tối thiểu | Nếu thiếu hoặc mâu thuẫn |
|---|---|---|
| Đơn và vận đơn | Doanh nghiệp, mã đơn, thời điểm, giá, giảm giá, cước, mốc giao, hãng và trạng thái thu hộ. | Tách chưa giao, giao chưa xác nhận thu, hãng đã thu. Không suy đã thu từ ngày hẹn. |
| Thu, hủy, hoàn và tranh chấp | Mã giao dịch nhà cung cấp, số thực thu, trạng thái, thời gian và liên kết lần thu gốc. | Chặn hoàn lặp. Giữ chứng cứ mâu thuẫn và xin kết quả từ cổng. |
| Hợp đồng và lịch | Phương thức, tuyến, thời gian có hiệu lực của hợp đồng, mức phí, giờ chốt và số ngày làm việc. | Ghi chưa xác định cho trường phụ thuộc. Riêng tuyến thẻ áp R02. |
| Dòng kê và phiên | Mã phiên, loại dòng, tham chiếu, số có dấu và tổng phiên. | Kiểm tổng và từng dòng riêng. Giữ điều chỉnh chưa phân bổ ở cấp phiên. |
| Ngân hàng và quỹ | Tài khoản, mã chuyển, ghi Có/Nợ, ngày ghi nhận hoặc biên bản quỹ. | Chỉ kết luận sau khi xác nhận đúng tài khoản và kỳ bao phủ. |
| Sổ doanh nghiệp | Công nợ chi tiết (AR), nhật ký chung (GL), tài khoản, kỳ, số tiền và đối tượng. | Đánh dấu sổ chưa kiểm hoặc sai sổ riêng với trạng thái tiền. |

#### F.4.4. Integration Scope – Phạm vi tích hợp và các hệ thống mô phỏng

**Bảng 83.  Kết nối trong MVP và khi triển khai thật**

| Hệ thống | Trong MVP | Khi triển khai thật |
|---|---|---|
| Bán hàng, sàn, vận chuyển, cổng | Nhập tệp theo mẫu của gói [2]. Kế toán có thể tải bảng kê và hợp đồng của mình. | Kết nối API hoặc tệp định kỳ, có kiểm độ đầy đủ. |
| Ngân hàng | Sao kê từ tệp mô phỏng. | Kết nối tài khoản khi chủ doanh nghiệp cho phép. |
| Sổ kế toán | Đọc công nợ chi tiết và nhật ký chung từ tệp. Không ghi ngược. | Đọc trực tiếp. Việc ghi sổ vẫn do kế toán thực hiện. |
| Gửi yêu cầu cho đối tác | Biên nhận bàn giao có nhãn mô phỏng. | Gửi qua kênh chính thức sau khi có người duyệt. |
| Dịch vụ AI | Gọi mô hình thật với dữ liệu đã che. Có phương án dự phòng bằng quy tắc. | Như MVP, thêm giới hạn chi phí và giám sát. |

Dịch vụ AI gọi mô hình thật trên dữ liệu đã che. Kết nối với bên bán, sàn, hãng vận chuyển, cổng thanh toán và ngân hàng dùng tệp hoặc mô phỏng, theo mục 6.1 của đề [1].

#### F.4.5. Out-of-Scope & Exclusions – Các chức năng và nghiệp vụ ngoài phạm vi

Phạm vi kết thúc ở đề nghị đã được duyệt, biên nhận bàn giao và kiểm tra chứng từ kết quả.

**Bảng 84.  Nội dung ngoài phạm vi và lý do**

| Ngoài phạm vi | Lý do |
|---|---|
| Chuyển tiền, hoàn tiền, gửi khiếu nại thật | Mục 6.4 của đề [1] không cho AI thực thi. Người có quyền thực hiện ngoài Finora. |
| Tự ghi, sửa hoặc xóa sổ | Cần hai người ký. Kế toán ghi trên phần mềm của doanh nghiệp. |
| Quyết toán thuế, quản lý két | Nghiệp vụ khác. Mức 150 bps trong gói chỉ là tham số mô phỏng. |
| Cấp tín dụng | Dùng doanh thu cho khoản vay phải có sự đồng ý riêng. MVP chỉ kiểm bước đồng ý. |
| Tự thay nhà cung cấp hoặc kênh | Quyết định thuộc chủ doanh nghiệp. |
| Kết nối trực tiếp tới hệ thống đối tác | MVP dùng tệp và dịch vụ mô phỏng. |
| Tự động giao tiếp với đối tác qua nhiều kỳ | Để giai đoạn mở rộng. Theo dõi bù từng phần khi có dữ liệu mới vẫn thuộc MVP. |

#### F.4.6. Business Assumptions – Các giả định nghiệp vụ

**Bảng 85.  Quy ước bắt buộc, giả định thử nghiệm và cách kiểm**

| Giả định | Ảnh hưởng nếu sai | Cách kiểm |
|---|---|---|
| Dữ liệu trong gói [2] phản ánh phạm vi đã cấp. | Kết luận thiếu tiền có thể sai do thiếu tệp. | Kiểm tài khoản, phiên và khoảng ngày trước khi kết luận. |
| Hợp đồng và phí trong gói là giả lập, chỉ dùng thử. | Không áp được cho doanh nghiệp thật. | Thay bằng hợp đồng đã xác nhận. |
| Lịch làm việc thứ Hai đến thứ Sáu, trừ 02/09/2026. | Lệch ngày phải nhận. | Theo Phụ lục A của đề [1]. Cập nhật khi áp dụng thật. |
| Thẻ chưa rõ tuyến được tính theo biểu nội địa. | Số ròng dự báo lệch với thẻ quốc tế. | Ghi nhãn giả định, không dùng để đòi phí. |
| Doanh nghiệp có người ký thứ hai. | Không duyệt được khoản trên 1.000.000 đồng hoặc sửa sổ. | Điều kiện chọn nơi thử. |
| Khoảng 6 giờ đối soát mỗi tuần. | Lợi ích thời gian thay đổi. | Đo lại trong đợt thử (mục 11.7). |

Khi thiếu tài khoản, phiên hoặc khoảng ngày, chỉ kết luận phần có chứng cứ.

#### F.4.7. Constraints & Dependencies – Ràng buộc và các yếu tố phụ thuộc

Ràng buộc từ đề [1]: AI không thực thi hành động, mỗi hành động có người duyệt có tên, có dấu vết, có sự đồng ý riêng khi dùng lại doanh thu và có cách ly dữ liệu giữa các doanh nghiệp. Khi triển khai ngoài môi trường mô phỏng, Finora phụ thuộc vào các xác nhận sau.

**Bảng 86.  Điều kiện phải có trước khi triển khai thật**

| Người xác nhận | Nội dung cần có | Nếu chưa có |
|---|---|---|
| Chủ doanh nghiệp | Phạm vi dữ liệu, danh sách người ký, giới hạn ủy quyền và kênh tiếp nhận. | Chỉ sử dụng dữ liệu mô phỏng. Không chuyển doanh thu ra ngoài. |
| Kế toán tổng hợp | Cách phân bổ, chính sách hoàn, tài khoản liên quan và điều kiện đóng kỳ. | Giữ nhãn cần xác minh. Không đề nghị hạch toán như một kết luận cuối cùng. |
| Đầu mối hợp đồng | Điều khoản có hiệu lực, thời hạn khiếu nại, biểu phí, lịch chuyển và chứng từ được chấp nhận. | Không trình đòi tiền dựa trên giả định. Đánh dấu nguy cơ quá hạn và xin căn cứ ngay. |
| Chủ dịch vụ | Chi phí dùng chung, quyền thu và hoàn phí, điều kiện của từng gói, thỏa thuận giới thiệu và cách đo phần tăng thêm. | Chỉ thử trong phạm vi được phép. Chưa thu tiền hoặc công bố biểu phí chính thức. |

### F.5. Business Requirements & Prioritisation – Yêu cầu nghiệp vụ và mức độ ưu tiên

Quy ước mã. BR là yêu cầu nghiệp vụ. US-M, US-K, US-H, US-V lần lượt là yêu cầu của Mai, Khoa, Hà và vận hành kênh. AC-M7.2 là tiêu chí thứ hai của US-M7. R là quy tắc ở chương 7–11. T và AI-T là phép thử ở Phụ lục C. M01–M10 không có tiền tố US là màn hình trong ui/README.md.

#### F.5.1. Business Requirements Catalogue – Danh mục yêu cầu nghiệp vụ (BR-01–BR-11)

**Bảng 87.  Danh mục mười một yêu cầu nghiệp vụ**

| Mã | Yêu cầu nghiệp vụ | Nhu cầu nguồn | Ưu tiên | MVP |
|---|---|---|---|---|
| BR-01 | Dự báo số tiền và ngày phải nhận theo hợp đồng | N02–N04 | Must | Có |
| BR-02 | Đối chiếu đầy đủ, hai chiều giữa các nguồn | N01–N04, N06 | Must | Có |
| BR-03 | Ưu tiên và bảo vệ tiền của khách hàng | N01, N05 | Must | Có |
| BR-04 | Theo dõi và tra soát COD đúng hạn | N04, N05 | Must | Có |
| BR-05 | Điều tra ngoại lệ có dẫn chứng | N03–N05, N08 | Must | Có |
| BR-06 | Phê duyệt đúng quyền và kiểm soát sửa sổ | N01, N05, N06, N08 | Must | Có |
| BR-07 | Đo hiệu quả và khuyến nghị kênh thu tiền | N07 | Must | Có |
| BR-08 | Bảo vệ dữ liệu và quản lý sự đồng ý | N08 | Must | Có |
| BR-09 | Dùng lại kinh nghiệm đã xác minh | N05 | Should | Có |
| BR-10 | Đo thời gian xử lý | N05 | Could | Một phần |
| BR-11 | Xử lý mỗi phát hiện đến khi đóng có chứng từ | N03–N06, N08 | Must | Một phần |

Mười một thẻ dưới đây nêu nhu cầu nguồn, kết quả mong đợi, mức ưu tiên, căn cứ và phạm vi triển khai của từng yêu cầu. Lỗi an toàn chặn nghiệm thu chức năng liên quan.

<a id="br-01"></a>

#### BR-01. Dự báo số tiền và ngày phải nhận theo hợp đồng

**Nhu cầu nguồn.** N02, N03, N04. Xuất phát từ P03 và P04: Mai không biết đối tác phải trả bao nhiêu và từ ngày nào mới bị coi là chậm.

**Kết quả mong đợi.** Mỗi đơn có số ròng, ngày phải nhận và ngày hết ân hạn theo đúng phiên bản hợp đồng. Khi chưa đủ căn cứ thì để trống kèm lý do và đánh dấu giả định.

**Mức ưu tiên.** Must

**Căn cứ.** Đây là đầu vào của mọi bước sau. Sai số hoặc sai ngày sẽ dẫn tới đòi sai. Đề [1] yêu cầu dự báo cho từng đơn theo Phụ lục A.

**Phạm vi triển khai.** Đã có cho 2.400 đơn. Bốn đơn thẻ chưa rõ tuyến dùng số ròng giả định.

**Quy tắc, story, phép thử.** R01–R03. US-M1. T01–T03.

<a id="br-02"></a>

#### BR-02. Đối chiếu đầy đủ, hai chiều giữa các nguồn

**Nhu cầu nguồn.** N01–N04, N06. Xuất phát từ P02 và P06: tổng phiên khớp vẫn có thể che đơn vắng hoặc khoản gán nhầm.

**Kết quả mong đợi.** Đơn, lần thu, hoàn, bảng kê, ngân hàng và sổ được so hai chiều. Dòng tiền chưa gắn đơn được truy ngược. Khoản mơ hồ được giữ riêng, không gán ép.

**Mức ưu tiên.** Must

**Căn cứ.** Thiếu bước này thì không biết danh sách ngoại lệ đã đủ hay chưa.

**Phạm vi triển khai.** Đã có. Ghép tự động chỉ khi khớp duy nhất hai chiều.

**Quy tắc, story, phép thử.** R04, R05, R08. US-M2, US-M3. T04, T05, T09, AI-T5 đến AI-T8.

<a id="br-03"></a>

#### BR-03. Ưu tiên và bảo vệ tiền của khách hàng

**Nhu cầu nguồn.** N01, N05. Xuất phát từ P01 và P05: khách bị thu hai lần phải chờ, hoặc được hoàn hai lần.

**Kết quả mong đợi.** Tiền khách đứng đầu hàng đợi ở mọi giá trị. Số hoàn được giới hạn theo từng lần thu gốc. Không tạo đề nghị trùng khi lệnh cũ còn chờ.

**Mức ưu tiên.** Must

**Căn cứ.** Khách mua không tự kiểm được dữ liệu của cửa hàng. Mục 6.2 của đề [1], phần Recommend, yêu cầu xử lý tiền khách trước. Mục 6.4 quy định quyền duyệt và giới hạn thực thi.

**Phạm vi triển khai.** Đã có. Lệnh hoàn thật do người có quyền thực hiện ngoài Finora.

**Quy tắc, story, phép thử.** R05, R07, R08. US-M4, US-M8. T06, T07, T15.

<a id="br-04"></a>

#### BR-04. Theo dõi và tra soát COD đúng hạn

**Nhu cầu nguồn.** N04, N05. Xuất phát từ P04 và P05: hãng đã thu nhưng chưa trả, hoặc khoản còn hạn bị đòi sớm.

**Kết quả mong đợi.** Khoản quá hạn được tra soát đúng hãng, đúng số sau phí. Khoản còn hạn có ngày kiểm lại và không sinh yêu cầu.

**Mức ưu tiên.** Must

**Căn cứ.** COD là một trong hai kênh trọng tâm. Phân biệt chờ và quá hạn là ca bắt buộc của đề [1].

**Phạm vi triển khai.** Đã có, gồm cả trường hợp không cần hành động.

**Quy tắc, story, phép thử.** R03, R05–R07. US-M5, US-M6. T02, T15, AI-T9 và ca D.4.

<a id="br-05"></a>

#### BR-05. Điều tra ngoại lệ có dẫn chứng

**Nhu cầu nguồn.** N03–N05, N08. Xuất phát từ P03 và P08: Mai phải tự đọc nhiều chứng từ và dễ tin lời giải thích nghe hợp lý.

**Kết quả mong đợi.** Mỗi ngoại lệ có giả thuyết, nguồn, phản chứng và chứng từ còn thiếu. Khi chưa đủ căn cứ, hệ thống nói rõ và chuyển người xử lý.

**Mức ưu tiên.** Must

**Căn cứ.** Quy tắc cho biết lệch bao nhiêu nhưng không đọc được giải trình. Đây là phần AI phải tạo thêm giá trị.

**Phạm vi triển khai.** Đã có. AI lỗi thì dùng kết quả quy tắc và biểu mẫu thủ công. Khả năng tự tìm mâu thuẫn giữa các nguồn chưa đạt mục tiêu (mục 11.2).

**Quy tắc, story, phép thử.** R06, R09. US-M7. T12, AI-T1 đến AI-T4, AI-T9 đến AI-T11.

<a id="br-06"></a>

#### BR-06. Phê duyệt đúng quyền và kiểm soát sửa sổ

**Nhu cầu nguồn.** N01, N05, N06, N08. Xuất phát từ P01, P06 và P08: ký theo lời kể, sổ sửa mà không rõ ai chịu trách nhiệm.

**Kết quả mong đợi.** Mỗi hành động có người duyệt đúng quyền, đúng nghĩa vụ và đúng phiên bản. Bốn việc duyệt, bàn giao, thực nhận và sửa sổ được ghi riêng.

**Mức ưu tiên.** Must

**Căn cứ.** Mục 6.4 của đề [1] bắt buộc người duyệt có tên và người thứ hai khi trên 1.000.000 đồng hoặc sửa sổ.

**Phạm vi triển khai.** Đã có đến biên nhận mô phỏng. Bút toán được ghi ngoài Finora rồi kiểm lại.

**Quy tắc, story, phép thử.** R05, R08. US-K1, US-H2. T07, T08, T10.

<a id="br-07"></a>

#### BR-07. Đo hiệu quả và khuyến nghị kênh thu tiền

**Nhu cầu nguồn.** N07. Xuất phát từ P07: Hà nhận nhiều tỷ lệ khác nhau và không biết kênh nào đáng giữ.

**Kết quả mong đợi.** Mỗi chỉ số có công thức, tử, mẫu và khoản loại trừ. Mỗi doanh nghiệp có khuyến nghị giữ, đổi, thêm hoặc bỏ, kèm phương án VPBank khi áp dụng.

**Mức ưu tiên.** Must

**Căn cứ.** Chủ doanh nghiệp là người quyết định mua. Đề [1] yêu cầu đánh giá kênh cho mọi doanh nghiệp.

**Phạm vi triển khai.** Đã có cho 40 doanh nghiệp. Khuyến nghị theo quy tắc, không gọi AI. Chưa có báo giá VPBank nên chưa kết luận đổi có lợi.

**Quy tắc, story, phép thử.** R10, R11. US-H1, US-H3. T13, T14.

<a id="br-08"></a>

#### BR-08. Bảo vệ dữ liệu và quản lý sự đồng ý

**Nhu cầu nguồn.** N08. Xuất phát từ P08: dữ liệu doanh thu và người mua có thể bị xem hoặc dùng sai mục đích.

**Kết quả mong đợi.** Dữ liệu các doanh nghiệp được cách ly. Thông tin người mua được che. Doanh thu chỉ dùng cho mục đích đã được đồng ý và còn hiệu lực.

**Mức ưu tiên.** Must

**Căn cứ.** Lộ dữ liệu là lỗi làm mất điểm nặng theo đề [1] và không khắc phục được bằng bước sau. Vì vậy kiểm phạm vi thuộc đợt triển khai đầu tiên.

**Phạm vi triển khai.** Đã có. Bản demo chỉ cho xem trước danh sách trường mô phỏng, không chuyển doanh thu.

**Quy tắc, story, phép thử.** R01, R09. US-H4, US-H5. T11.

<a id="br-09"></a>

#### BR-09. Dùng lại kinh nghiệm đã xác minh

**Nhu cầu nguồn.** N05. Xuất phát từ P05: người mới nhận việc không biết đối tác từng có lỗi tương tự.

**Kết quả mong đợi.** Xem được vụ tương tự đã xác minh trong cùng doanh nghiệp và nhận cảnh báo khi lỗi lặp lại. Kế toán giải thích cách nhận ra một khoản thì đơn sau được áp dụng. Không tự áp kết luận cũ cho vụ mới.

**Mức ưu tiên.** Should

**Căn cứ.** Giúp kiểm nhanh hơn nhưng quy trình vẫn hoàn tất khi chưa có.

**Phạm vi triển khai.** Đã có trong phạm vi từng doanh nghiệp. Bài học được viết lại, AI giải lại đúng đơn đó rồi mới chờ người có tên xác nhận.

**Quy tắc, story, phép thử.** R13. US-K3. AC-K3.1–AC-K3.4. Xem US-K3, mục Kiểm chứng, ORD-00394 và ORD-01107.

<a id="br-10"></a>

#### BR-10. Đo thời gian xử lý

**Nhu cầu nguồn.** N05. Xuất phát từ P05: doanh nghiệp không biết công sức nằm ở bước nào.

**Kết quả mong đợi.** Biết thời gian thao tác, thời gian chờ và lý do hồ sơ bị trả lại.

**Mức ưu tiên.** Could

**Căn cứ.** Cần cho quyết định sau thử nghiệm. Có thể đo thủ công trong giai đoạn đầu.

**Phạm vi triển khai.** Một phần. Có dấu thời gian từng bước. Phút thao tác đo thủ công khi thử nghiệm.

**Quy tắc, story, phép thử.** R12. US-K4. Đo trong thử nghiệm.

<a id="br-11"></a>

#### BR-11. Xử lý mỗi phát hiện đến khi đóng có chứng từ

**Nhu cầu nguồn.** N03–N06, N08. Xuất phát từ P03, P05, P06 và P08: điều tra xong nhưng không ai chốt bước tiếp theo.

**Kết quả mong đợi.** Mỗi kết quả điều tra được người dùng đánh giá, chọn hướng xử lý, giao người, đặt hạn và theo dõi đến khi đóng có chứng từ.

**Mức ưu tiên.** Must

**Căn cứ.** Lời giải thích không mang tiền về. Đây là điểm khác biệt chính của Finora so với báo cáo lệch.

**Phạm vi triển khai.** Một phần. Đã có đánh giá, chọn hướng, bàn giao, ghi phản hồi, tự kiểm lại vào ngày hẹn, đóng và mở lại. Chưa có nhắc đối tác tự động và biên bản chuyển kỳ gộp (mục 5.5).

**Quy tắc, story, phép thử.** R13. US-M9, US-M10, US-K2, US-V1. T08, T10, T12, AC-K2, AC-V1.

#### F.5.2. Requirement Prioritisation – Phương pháp xác định mức độ ưu tiên

##### F.5.2.1. Prioritisation Criteria – Tiêu chí ưu tiên

Nhóm xét năm câu hỏi theo thứ tự. Trả lời “có” ở một trong ba câu đầu là đủ để xếp Must.

**Bảng 88.  Tiêu chí xét mức ưu tiên**

| Thứ tự | Câu hỏi | Ý nghĩa |
|---|---|---|
| 1 | Thiếu yêu cầu này có thể gây mất tiền khách, sai số tiền hoặc lộ dữ liệu? | Lỗi an toàn không bù được bằng tính năng khác. |
| 2 | Đề [1] có bắt buộc không? | Quy trình ở mục 6 của đề phải hoàn tất. |
| 3 | Các bước sau có phụ thuộc vào kết quả này? | Số sai thì mọi bước sau đều sai. |
| 4 | Có làm giảm công hoặc tăng độ đúng đo được? | Giá trị thật với người dùng hằng ngày. |
| 5 | Có cách làm thủ công thay thế trong giai đoạn thử? | Nếu có thì có thể để sau. |

##### F.5.2.2. MoSCoW Prioritisation – Phân loại yêu cầu theo MoSCoW

**Bảng 89.  Phân loại theo MoSCoW**

| Mức | Định nghĩa trong tài liệu này | Yêu cầu |
|---|---|---|
| Must | Thiếu thì quy trình tại mục 6 của đề [1] không hoàn tất, hoặc có thể gây mất tiền, lộ dữ liệu. | BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, BR-11 (18 User Story) |
| Should | Tăng tốc độ hoặc chất lượng, quy trình vẫn chạy khi chưa có. | BR-09 (US-K3) |
| Could | Hữu ích cho cải tiến, có cách đo thủ công thay thế. | BR-10 (US-K4) |
| Won’t trong MVP | Đã quyết định không làm ở giai đoạn này. | Tự chuyển tiền, tự gửi khiếu nại, tự ghi hoặc xóa sổ, cấp tín dụng, kết nối trực tiếp tới hệ thống đối tác (mục 4.5) |

##### F.5.2.3. Priority Rationale – Cơ sở xác định mức ưu tiên

Có 18 trên 20 User Story ở mức Must. Lý do là đề [1] yêu cầu một quy trình trọn vẹn: phân tích, dự báo, đánh giá, đề xuất, duyệt và theo dõi. Bỏ một khâu thì hồ sơ không đi được tới kết quả. Vì Must chiếm đa số, nhóm dùng thêm thứ tự triển khai để biết việc nào làm trước.

**Bảng 90.  Bốn đợt triển khai và điều kiện chuyển đợt**

| Đợt | User Story | Điều kiện để sang đợt sau |
|---|---|---|
| 1. Số đúng | US-H5, US-M1, US-M2, US-M3 | Phạm vi dữ liệu được kiểm trước. Số tiền và ngày khớp tập thực hành. |
| 2. Việc đúng | US-M4, US-M5, US-M6, US-M8, US-M7 | Tiền khách đứng đầu hàng đợi. Khoản còn hạn không bị đòi. AI lỗi vẫn làm việc được. |
| 3. Xử lý đến cùng | US-M9, US-H2, US-K1, US-V1, US-M10, US-K2 | Mỗi phát hiện có hướng xử lý, người, hạn và điều kiện đóng. |
| 4. Học và quyết định | US-H1, US-H3, US-H4, US-K3, US-K4 | Chỉ số truy được về đơn. Tiền lệ chỉ đến từ hồ sơ đã xác minh. |

Thứ tự theo phụ thuộc nghiệp vụ. Điều kiện dưới đây dùng để xét nghiệm thu từng đợt. Các tiêu chí Must chưa đạt đủ gồm AC-M3.2, AC-K2.2 và AC-H1.1 (mục 5.5).

- **Đợt 1 trước** vì mọi hàng đợi, đề nghị và chỉ số đều dùng số tiền và ngày. Cách ly dữ liệu phải có trước khi nhập dữ liệu.

- **Đợt 2** chọn đúng việc cần làm. Nếu sai thứ tự, khách chịu thiệt trước.

- **Đợt 3** đưa phát hiện tới kết quả. Đợt này cần số đúng và căn cứ đúng từ hai đợt trước.

- **Đợt 4** dùng dữ liệu đã xử lý để đo và quyết định kênh.

#### F.5.3. Requirement Tree – Cây phân cấp yêu cầu

Đọc Hình 3 từ trái sang phải để biết một yêu cầu phục vụ ai, chạy theo quy tắc nào và được chấp nhận khi nào. Đọc ngược lại để biết một phép thử hỏng ảnh hưởng tới người dùng nào.

![Hình 3.  Cây yêu cầu từ người dùng đến tiêu chí chấp nhận](diagrams/05-requirement-tree.png)

*Hình 3.  Cây yêu cầu từ người dùng đến tiêu chí chấp nhận*

#### F.5.4. Prioritised Business Backlog – Danh sách yêu cầu theo mức độ ưu tiên

Danh sách xếp theo mức ưu tiên, sau đó theo đợt triển khai. “Một phần” nghĩa là MVP chạy được luồng chính nhưng còn giới hạn, ghi rõ ở mục 5.5. Bấm vào mã để mở thẻ.

**Bảng 91.  Danh sách yêu cầu người dùng theo mức ưu tiên và đợt triển khai**

| Mã | Yêu cầu người dùng | Khó khăn | Yêu cầu nghiệp vụ | Ưu tiên | Đợt | MVP |
|---|---|---|---|---|---|---|
| US-H5 | Bảo vệ và cách ly dữ liệu | P08 | BR-08 | Must | 1 | Có |
| US-M1 | Xác định số tiền và ngày phải nhận | P03, P04 | BR-01 | Must | 1 | Có |
| US-M2 | Đối chiếu hai chiều | P02 | BR-02 | Must | 1 | Có |
| US-M3 | Xử lý khoản báo Có chưa xác định | P06 | BR-02 | Must | 1 | Có\* |
| US-M4 | Xếp hàng đợi theo rủi ro và thời hạn | P01, P05 | BR-03 | Must | 2 | Có |
| US-M5 | Tra soát COD quá hạn | P04 | BR-04 | Must | 2 | Có |
| US-M6 | Hẹn kiểm khi còn trong hạn | P04, P05 | BR-04 | Must | 2 | Có |
| US-M8 | Bảo vệ tiền của khách hàng | P01 | BR-03 | Must | 2 | Có |
| US-M7 | Điều tra có dẫn chứng | P03, P08 | BR-05 | Must | 2 | Có |
| US-M9 | Lựa chọn hướng xử lý kết quả điều tra | P03, P05, P08 | BR-11 | Must | 3 | Có |
| US-H2 | Phê duyệt đúng phiên bản và thẩm quyền | P01, P08 | BR-06 | Must | 3 | Có |
| US-K1 | Xử lý chênh lệch chỉ phát sinh trên sổ | P06 | BR-06 | Must | 3 | Có |
| US-V1 | Tiếp nhận yêu cầu bổ sung chứng từ | P03, P05 | BR-11 | Must | 3 | Một phần |
| US-M10 | Theo dõi đến khi có kết quả | P05 | BR-11 | Must | 3 | Có |
| US-K2 | Nhận bàn giao các khoản còn mở | P05, P06 | BR-11 | Must | 3 | Một phần |
| US-H1 | Xem chỉ số và truy xuất nguồn dữ liệu | P07 | BR-07 | Must | 4 | Có |
| US-H3 | Lựa chọn kênh thu tiền theo lợi ích ròng | P07 | BR-07 | Must | 4 | Có |
| US-H4 | Cấp và thu hồi quyền sử dụng dữ liệu | P08 | BR-08 | Must | 4 | Có |
| US-K3 | Tra cứu tiền lệ đã xác minh | P05 | BR-09 | Should | 4 | Có |
| US-K4 | Ghi nhận thời gian xử lý | P05 | BR-10 | Could | 4 | Một phần |

US-M3 chạy được luồng chính. AC-M3.2 chưa có thao tác xác nhận ghép trên màn hình, AC-H1.1 mới đạt một phần (mục 5.5).

#### F.5.5. MVP Coverage & Implementation Status – Phạm vi đáp ứng và trạng thái triển khai của MVP

Trong 20 User Story, 17 story đã chạy được luồng chính và 3 story có một phần. “Có” nghĩa là luồng chạy được trên MVP và có test tự động liên quan. Người dùng thật chưa nghiệm thu.

**Bảng 92.  Ba story triển khai một phần**

| Mã | Đã triển khai | Phần mở rộng | Cách làm tạm trong MVP |
|---|---|---|---|
| US-K2 | Giao từng hồ sơ phải có người nhận, hạn và ghi chú. Có sổ bàn giao nội bộ. Xuất hồ sơ từng vụ, đã che thông tin người mua. | Biên bản chuyển kỳ gộp. Chặn bàn giao cả kỳ khi còn hồ sơ thiếu người hoặc hạn (AC-K2.2). | Khoa rà từng hồ sơ còn mở. |
| US-V1 | Yêu cầu nêu chứng từ, mục đích, hạn. Có người duyệt. | Vận hành trả lời ngay trong hệ thống. | Vận hành trả lời ngoài hệ thống, Mai nhập kết quả. |
| US-K4 | Dấu thời gian mở, trình, trả lại và đóng. | Tự đo phút thao tác và thống kê lý do trả lại. | Đo thủ công trong đợt thử. |

Hai tiêu chí thuộc các story xếp “Có” chưa đạt đủ trên MVP. AC-H1.1: màn hình có tỷ lệ nhận đủ tiền theo kênh, chưa hiện riêng tỷ lệ khớp đầy đủ và danh sách đơn bị loại. AC-M3.2: chưa có thao tác để Mai xác nhận ghép ngay trên màn hình, Mai phải nạp lại nguồn có đủ dữ liệu để phân biệt hai đơn.

Các chức năng đã quyết định không làm nằm ở mục 4.5. Bằng chứng kiểm thử của từng story nằm ở mục B.5.

### F.6. Use Cases, User Stories & Acceptance Criteria – Ca sử dụng, yêu cầu người dùng và tiêu chí chấp nhận

#### F.6.1. Actors & System Boundary – Tác nhân và ranh giới hệ thống

**Bảng 93.  Tác nhân của hệ thống**

| Tác nhân | Ca sử dụng | Ranh giới |
|---|---|---|
| Mai, kế toán bán hàng | UC01–UC07, UC10 | Tác nhân chính. Lập hồ sơ, ghi phản hồi của đối tác. |
| Khoa, kế toán tổng hợp | UC04, UC05, UC06, UC10 | Kiểm độc lập, nhận bàn giao, xử lý lệch sổ. |
| Hà, chủ doanh nghiệp | UC05, UC08, UC09 | Ký, chọn kênh, cấp và rút quyền dữ liệu. |
| Vận hành kênh | UC07 | Trả lời yêu cầu chứng từ. MVP: ngoài hệ thống. |
| Dịch vụ AI | UC03 | Hệ thống phụ trợ. Không có quyền duyệt, chuyển tiền hay ghi sổ. |

Sàn, hãng, cổng và ngân hàng không thao tác trực tiếp trong MVP. Mai ghi nhận phản hồi của họ ở UC06. Việc chuyển tiền, gửi khiếu nại và ghi sổ nằm ngoài ranh giới hệ thống.

#### F.6.2. Use Case Diagram – Sơ đồ ca sử dụng

![Hình 4.  Ca sử dụng của Finora và ranh giới hệ thống](diagrams/06-use-case.png)

*Hình 4.  Ca sử dụng của Finora và ranh giới hệ thống*

UC04 xử lý ngoại lệ sau khi đã đánh giá. UC05, UC07 và UC10 chỉ chạy khi thỏa điều kiện ghi trên hình. UC11 áp dụng cho mọi ca có truy xuất dữ liệu.

#### F.6.3. Use Case Specifications – Đặc tả ca sử dụng

Điều kiện chung của các thao tác trong Finora: người dùng đã đăng nhập, chọn đúng doanh nghiệp và ngày chốt theo R01. UC11 chạy trước mọi truy xuất.

<a id="uc01"></a>

#### UC01. Đối soát và dự báo tiền phải nhận

**Tác nhân, mục tiêu.** Mai. Biết từng đơn phải nhận bao nhiêu, ngày nào, đã về đủ chưa.

**Điều kiện trước.** Đã nạp đơn, thanh toán, bảng kê, sao kê, hợp đồng và sổ của kỳ.

**Luồng chính.** 1. Mai chọn kỳ và kênh. 2. Hệ thống kiểm độ đầy đủ của nguồn. 3. Tính số ròng, ngày phải nhận, ngày hết ân hạn. 4. So hai chiều đơn, phiên, ngân hàng và sổ. 5. Tách đơn khớp, đơn đang chờ và ngoại lệ.

**Luồng thay thế.** 2a. Thiếu tài khoản, phiên hoặc hợp đồng: ghi nguồn còn thiếu, chỉ kết luận phần có chứng cứ. 4a. Khoản Có khớp nhiều đơn: giữ chưa phân bổ, giao người xác minh.

**Kết quả.** Mỗi đơn có trạng thái, số tiền hoặc lý do để trống.

**Liên quan.** US-M1, US-M2, US-M3. R01–R05.

<a id="uc02"></a>

#### UC02. Xử lý hàng đợi ưu tiên

**Tác nhân, mục tiêu.** Mai. Biết việc nào phải làm trước trong ngày.

**Điều kiện trước.** UC01 đã có kết quả của phiên dữ liệu hiện hành.

**Luồng chính.** 1. Hệ thống tách khoản chờ hợp lệ khỏi hàng đợi. 2. Xếp tiền khách, nguy cơ mất quyền phản hồi, rồi các vụ khác. 3. Mai lọc theo bên, tuổi nợ, người phụ trách hoặc nguyên nhân. 4. Mai mở hồ sơ.

**Luồng thay thế.** 2a. Chưa biết hạn phản hồi: đưa lên đầu nhóm hạn với việc “hỏi hạn ngay”. 4a. Hồ sơ có ngoại lệ cần giải thích: mở rộng sang UC03.

**Kết quả.** Hồ sơ được mở theo đúng thứ tự rủi ro và thời hạn.

**Liên quan.** US-M4. R07.

<a id="uc03"></a>

#### UC03. Điều tra ngoại lệ

**Tác nhân, mục tiêu.** Mai, Dịch vụ AI. Hiểu vì sao lệch và còn thiếu chứng từ nào.

**Điều kiện trước.** Quy tắc đã khóa số tiền. Chứng từ thuộc phạm vi được phép và đã che thông tin người mua.

**Luồng chính.** 1. Hệ thống gom chứng từ liên quan. 2. AI nêu giả thuyết, dẫn nguồn, phản chứng và phần thiếu. 3. Bộ kiểm so lại số tiền, mốc, mã chứng từ và phạm vi. 4. Mai đọc kết quả và mở chứng từ gốc.

**Luồng thay thế.** 2a. AI không phản hồi: hiện kết quả quy tắc và biểu mẫu kiểm thủ công. 3a. Nhận định sai nguồn hoặc sai phạm vi: vô hiệu, ghi lý do. 2b. Có tiền lệ phù hợp: mở rộng sang UC10.

**Kết quả.** Phát hiện có mức chắc chắn: đã xác minh, nghi vấn hoặc chưa rõ.

**Liên quan.** US-M7. R06, R09.

<a id="uc04"></a>

#### UC04. Xử lý kết quả điều tra

**Tác nhân, mục tiêu.** Mai, Khoa. Biến phát hiện thành một việc có người, hạn và điều kiện đóng.

**Điều kiện trước.** Có kết quả từ UC03 hoặc từ quy tắc.

**Luồng chính.** 1. Mai xác nhận, sửa hoặc bác bỏ kết quả. 2. Hệ thống kiểm căn cứ và quyền yêu cầu. 3. Mai xác định nghĩa vụ thuộc về ai. 4. Mai chọn hướng xử lý trong danh mục. 5. Hệ thống lập nháp hoặc đặt ngày kiểm.

**Luồng thay thế.** 1a. Sửa hoặc bác bỏ mà không có lý do: không lưu. 2a. Chưa đủ căn cứ: chỉ cho xin chứng từ 0 đồng, mở rộng sang UC07. 4a. Còn trong hạn: hẹn kiểm, không gửi yêu cầu. 4b. Chỉ lệch sổ: Khoa lập đề nghị sửa sổ.

**Kết quả.** Mỗi nghĩa vụ có đúng một hướng xử lý đang hiệu lực.

**Liên quan.** US-M5, US-M6, US-M8, US-M9, US-K1. R03, R05–R08, R13.

<a id="uc05"></a>

#### UC05. Duyệt và bàn giao đề nghị

**Tác nhân, mục tiêu.** Mai, Khoa, Hà. Ký đúng nội dung, đúng thẩm quyền, bàn giao một lần.

**Điều kiện trước.** Nguyên nhân đã được kế toán xác nhận nếu đề nghị tiền hoặc sửa sổ. Nháp đủ căn cứ và còn hiệu lực trên phiên dữ liệu hiện hành.

**Luồng chính.** 1. Người duyệt mở hành động, số tiền, căn cứ và phần chưa rõ. 2. Hệ thống xác định số người ký cần có. 3. Người duyệt ký. 4. Khi đủ chữ ký, hệ thống kiểm lại nguồn, quyền và xác nhận nguyên nhân. 5. Bàn giao mô phỏng, sinh một biên nhận.

**Luồng thay thế.** 3a. Trả lại: Mai sửa và trình bản mới. 3b. Từ chối: ghi lý do, dừng đề nghị, giữ nghĩa vụ còn mở. 3c. Trùng người ký hoặc sai thứ tự: không nhận chữ ký. 4a. Nguồn, quyền hoặc nguyên nhân đã đổi: chữ ký cũ hết hiệu lực, xác nhận và duyệt lại. 5a. Gửi lặp: trả cùng biên nhận.

**Kết quả.** Có biên nhận bàn giao. Chưa ghi nhận đã hoàn hoặc đã thu hồi.

**Liên quan.** US-H2. R08.

<a id="uc06"></a>

#### UC06. Theo dõi phản hồi và phần còn mở

**Tác nhân, mục tiêu.** Mai, Khoa. Theo mỗi khoản đến khi có chứng từ thực hiện.

**Điều kiện trước.** Đề nghị đã bàn giao, hoặc hồ sơ còn số dư mở.

**Luồng chính.** 1. Mai ghi phản hồi của đối tác. 2. Hệ thống đối chiếu chứng từ thực hiện. 3. Trừ phần đã thực hiện, giữ phần còn lại. 4. Đặt người và ngày kiểm tiếp. Đến ngày hẹn, hệ thống tự kiểm lại. 5. Đóng từng nghĩa vụ khi đủ chứng cứ. Khoa nhận hồ sơ còn mở.

**Luồng thay thế.** 1a. Đối tác từ chối hoặc xin thêm chứng từ: quay lại UC03. 1b. Không phản hồi: nhắc và chuyển cấp. 5a. Giao dịch bị đảo sau khi đóng: mở lại đúng phần bị đảo.

**Kết quả.** Số còn mở luôn khớp với chứng từ thực hiện.

**Liên quan.** US-M10, US-K2, US-K4. R12, R13. Phần đã có và phần mở rộng: mục 8.8.

<a id="uc07"></a>

#### UC07. Bổ sung chứng từ

**Tác nhân, mục tiêu.** Vận hành kênh và Mai. Lấy đúng chứng từ, đúng mục đích, kịp hạn và ghi nhận kết quả.

**Điều kiện trước.** Yêu cầu chứng từ 0 đồng đã có một người duyệt.

**Luồng chính.** 1. Vận hành đọc yêu cầu: chứng từ, điều cần chứng minh, hạn. 2. Lấy chứng từ từ sàn, hãng hoặc cửa hàng. 3. Mai nhập phản hồi và chứng từ. 4. Hệ thống tính lại phần liên quan.

**Luồng thay thế.** 2a. Không lấy được chứng từ: ghi lý do và người quyết định bước tiếp, không tự chuyển sang đòi tiền.

**Kết quả.** Hồ sơ có căn cứ mới, hoặc giữ trạng thái cần xác minh.

**Liên quan.** US-V1. R13.

<a id="uc08"></a>

#### UC08. Xem chỉ số và khuyến nghị kênh

**Tác nhân, mục tiêu.** Hà. Biết kênh nào nên giữ, đổi, thêm hoặc bỏ.

**Điều kiện trước.** Kỳ có dữ liệu đối soát. Hà có quyền chủ doanh nghiệp.

**Luồng chính.** 1. Hà chọn doanh nghiệp, kỳ và kênh. 2. Hệ thống hiện tỷ lệ, tử, mẫu và khoản loại trừ. 3. Hà mở danh sách đơn phía sau. 4. Hà xem khuyến nghị, phương án VPBank gần nhất và điều kiện đổi.

**Luồng thay thế.** 2a. Mẫu rỗng: hiện “chưa tính được” và số quan sát 0. 4a. Thiếu báo giá: giữ có điều kiện, nêu báo giá cần xin.

**Kết quả.** Hà có một khuyến nghị kèm lý do và ngày xem lại.

**Liên quan.** US-H1, US-H3. R10, R11.

<a id="uc09"></a>

#### UC09. Quản lý quyền sử dụng dữ liệu

**Tác nhân, mục tiêu.** Hà. Chỉ cho dùng doanh thu vào việc đã đồng ý.

**Điều kiện trước.** Hà là chủ của doanh nghiệp. Mặc định chưa cấp mục đích nào.

**Luồng chính.** 1. Hà chọn một mục đích. 2. Xem trước danh sách trường dữ liệu. 3. Cấp quyền. 4. Hệ thống lưu người, thời điểm, mục đích và phiên bản.

**Luồng thay thế.** 3a. Rút quyền: chặn ngay lần dùng tiếp theo. 3b. Cấp lại: tạo phiên bản mới, không phục hồi phiên bản cũ.

**Kết quả.** Mỗi lần dùng dữ liệu đều kiểm được quyền còn hiệu lực. Việc đối soát không bị ảnh hưởng.

**Liên quan.** US-H4. R09.

<a id="uc10"></a>

#### UC10. Tra cứu tiền lệ đã xác minh

**Tác nhân, mục tiêu.** Khoa và Mai. Nhận ra lỗi lặp lại mà không áp nhầm kết luận cũ.

**Điều kiện trước.** Có hồ sơ đã đóng đủ chứng từ trong cùng doanh nghiệp.

**Luồng chính.** 1. Hệ thống lọc cùng đối tác, nguyên nhân và bước xử lý. 2. Chỉ lấy vụ xác minh trong 30 ngày lịch. 3. Hiện hồ sơ gốc và cảnh báo lặp nếu có từ hai vụ. 4. Khoa mở hồ sơ gốc để so.

**Luồng thay thế.** 2a. Khác doanh nghiệp, khác bước, quá 30 ngày hoặc xác minh sau thời điểm đang xem: không tính.

**Kết quả.** Tiền lệ là gợi ý. Vụ mới vẫn cần chứng từ riêng.

**Liên quan.** US-K3. R13.

<a id="uc11"></a>

#### UC11. Kiểm tra phạm vi và che dữ liệu

**Tác nhân, mục tiêu.** Hệ thống, được gọi từ mọi ca khác. Không để lộ dữ liệu giữa các doanh nghiệp hoặc thông tin người mua.

**Điều kiện trước.** Có yêu cầu xem, tìm kiếm, xuất tệp hoặc gọi AI.

**Luồng chính.** 1. Kiểm người dùng có quyền với doanh nghiệp. 2. Kiểm mục đích và phiên bản đồng ý nếu dùng lại doanh thu. 3. Che tên, số điện thoại, địa chỉ người mua. 4. Trả dữ liệu và ghi nhật ký.

**Luồng thay thế.** 1a. Sai phạm vi: từ chối, không trả dữ liệu nào. 2a. Quyền đã rút hoặc sai phiên bản: từ chối và ghi nhật ký.

**Kết quả.** Chỉ dữ liệu đúng phạm vi và đã che được dùng.

**Liên quan.** US-H5. R01, R09.

#### F.6.4. Sales Accountant User Stories – Yêu cầu của kế toán bán hàng

Mỗi thẻ là một nhánh của cây yêu cầu. User Story theo mẫu Agile “As a, I want, so that”. Tiêu chí chấp nhận viết bằng Gherkin: Given là bối cảnh, When là thao tác, Then là kết quả kiểm được. Examples liệt kê các bộ giá trị thay vào dấu \< \>, mỗi dòng là một ca kiểm thử riêng. Người kiểm thử dùng mã tiêu chí chấp nhận (AC) để đặt tên ca kiểm thử. Số liệu lấy từ gói mô phỏng [2], trừ chỗ có ghi chú.

Yêu cầu chung cho mọi thẻ. Từ báo cáo có thể mở danh sách đơn, truy đến sự kiện gốc rồi quay về cùng bộ lọc. Người duyệt nhìn thấy lý do, nguy cơ, chứng từ và phần chưa rõ trước khi ký. Khi từ chối phải ghi lý do. Mỗi lần bàn giao được tra cứu bằng biên nhận, mỗi thay đổi liên kết với bản trước. Tổng hợp sau xử lý phải giữ được ảnh chụp tại thời điểm chốt.

<a id="us-m1"></a>

#### US-M1. Xác định số tiền và ngày phải nhận

**Khó khăn (Pain Point).** P03, P04. Mai không biết đối tác phải trả bao nhiêu sau phí và từ ngày nào khoản tiền mới bị coi là chậm.

**Ưu tiên (Priority).** Must · BR-01 · MVP: Có

> **As a** kế toán bán hàng (Mai), **I want** xem số ròng và ngày phải nhận của từng đơn, kèm công thức và phiên bản hợp đồng đã dùng, **so that** tôi biết khi nào cần xin thêm chứng từ, và chỉ trình đòi đúng số còn thiếu khi đã hết ân hạn và đủ căn cứ.

**Luồng nghiệp vụ (Business Flow).** Chọn hợp đồng theo ngày giao dịch → tính từng loại phí → áp giờ chốt và lịch làm việc → trả số ròng, ngày nhận, ngày hết ân hạn hoặc lý do để trống.

**Quy tắc nghiệp vụ (Business Rules).** R01 chọn mốc chốt. R02 tính số ròng theo phiên bản hợp đồng, làm tròn từng thành phần. R03 tính ngày phải nhận và ngày hết ân hạn. Chỉ lập dự báo chính thức khi đã xác nhận thu.

**AC-M1.1 · Đủ dữ liệu**

```gherkin
Given đơn COD 436.000 đồng, hãng xác nhận đã thu, phí 1,5% cộng 11.000 đồng
And đơn đặt ngày 02/09/2026 là ngày nghỉ, thời hạn trả là 7 ngày làm việc
When Mai mở dự báo của đơn
Then số ròng là 418.460 đồng, ngày phải nhận 14/09/2026 và hết ân hạn 15/09/2026
And màn hình hiện công thức, mã hợp đồng và mốc tính ngày
```

**AC-M1.2 · Biên giờ chốt**

```gherkin
Given hai giao dịch giống nhau trên một ngày làm việc, giờ chốt là T
When một giao dịch hoàn tất lúc T trừ 1 giây và một giao dịch hoàn tất đúng T
Then giao dịch thứ nhất tính từ ngày gốc
And giao dịch thứ hai dời đúng một lần sang ngày làm việc kế tiếp
```

**AC-M1.3 · Chưa xác nhận thu**

```gherkin
Given đơn COD chưa có xác nhận đã thu của hãng
When hệ thống lập dự báo
Then số ròng và ngày phải nhận để trống kèm lý do “chưa xác nhận thu”
And hệ thống không tạo khoản phải đòi
```

**Kiểm chứng (Verification Reference).** Ca A. ORD-00047, PAY-000045, CTR-0211. Phép thử T01, T02, T03 (ORD-02400). Màn hình M07.

<a id="us-m2"></a>

#### US-M2. Đối chiếu hai chiều

**Khó khăn (Pain Point).** P02. Tổng phiên có thể khớp trong khi một đơn vắng mặt hoặc hai đơn bù trừ sai cho nhau.

**Ưu tiên (Priority).** Must · BR-02 · MVP: Có

> **As a** kế toán bán hàng (Mai), **I want** đối chiếu từ đơn đến sao kê và ngược lại từ sao kê về đơn, **so that** tôi phát hiện đơn bị thiếu tiền dù tổng phiên đã khớp.

**Luồng nghiệp vụ (Business Flow).** Lập danh sách đơn đủ điều kiện từ nguồn bán hàng → ghép dòng kê, phiên, ghi Có → kiểm ngược dòng chưa gắn đơn → giữ xung đột.

**Quy tắc nghiệp vụ (Business Rules).** R04 ghép trong cùng doanh nghiệp, so từng dòng và cả chiều ngược từ ngân hàng. R05 giữ riêng phần thiếu và phần thừa, không bù trừ giữa hai đơn.

**AC-M2.1 · Đơn vắng**

```gherkin
Given hãng đã xác nhận thu một đơn và đơn đã quá ân hạn
And đơn không xuất hiện trong bất kỳ bảng kê nào
When Mai chạy đối chiếu
Then đơn nằm trong danh sách ngoại lệ “vắng trên bảng kê” kèm tên hãng
```

**AC-M2.2 · Bù trừ che lệch**

```gherkin
Given hai đơn dự kiến nhận 200.000 và 300.000 đồng
And phiên trả lần lượt 180.000 và 320.000 đồng, tổng vẫn là 500.000 đồng
When Mai mở phiên đã khớp tổng
Then hệ thống hiện một đơn thiếu 20.000 và một đơn thừa 20.000 đồng
And không tạo yêu cầu đòi đối tác khi chưa có căn cứ họ còn nợ
```

**AC-M2.3 · Dòng phát lại**

```gherkin
Given hai dòng quyết toán cùng mã, nội dung <so sánh>
When hệ thống ghép dữ liệu
Then hệ thống <kết quả>
Examples (so sánh · kết quả):
giống hệt · chỉ tính một lần
khác nhau · giữ cả hai dòng và chuyển xác minh
```

**Kiểm chứng (Verification Reference).** Phép thử T04, T05. Màn hình M01, M02.

<a id="us-m3"></a>

#### US-M3. Xử lý khoản báo Có chưa xác định

**Khó khăn (Pain Point).** P06. Một khoản báo Có trùng số tiền với nhiều đơn. Gán nhầm làm sai công nợ và khiến khách bị nhắc trả lần nữa.

**Ưu tiên (Priority).** Must · BR-02 · MVP: Có luồng chính. AC-M3.2 chưa có thao tác xác nhận ghép trên màn hình. Mai nạp lại nguồn đã bổ sung để phân biệt hai đơn

> **As a** kế toán bán hàng (Mai), **I want** xem các đơn có thể khớp với một khoản báo Có và giữ khoản đó ở mục chưa phân bổ khi chưa đủ chứng từ, **so that** tôi không gán nhầm và không nhắc khách đã trả.

**Luồng nghiệp vụ (Business Flow).** Tìm ghi Có cùng số từ ngày khởi tạo D đến D+5 → kiểm duy nhất hai chiều → ghép lần đầu hoặc giữ chưa phân bổ → nếu sổ đã gắn sai thì trình sửa theo R08.

**Quy tắc nghiệp vụ (Business Rules).** R04 chỉ xét ứng viên từ D đến hết D+5 ngày lịch và cần duy nhất hai chiều. R05 giữ phần chưa rõ ở mục chưa phân bổ. R08 yêu cầu hai người ký khi sửa phân bổ đã ghi sổ.

**AC-M3.1 · Hai đơn cùng khớp**

```gherkin
Given phiếu X01 và đơn W02 cùng cần thu 120.000 đồng
And sao kê chỉ có một khoản Có 120.000 đồng chưa rõ mục đích
When hệ thống tìm ứng viên
Then giữ 240.000 đồng phải thu và 120.000 đồng chưa phân bổ
And tạm dừng nhắc thu cả hai khoản, giao người xác minh
And nguyên nhân ở mức “nghi vấn”, không ghi là khoản mất đã xác minh
```

**AC-M3.2 · Ghép lần đầu**

```gherkin
Given X01 và W02 mỗi đơn còn phải thu 120.000 đồng
And khoản Có 120.000 đồng chưa được ghi sổ cho đơn nào
And Mai bổ sung chứng từ chỉ rõ khoản Có thuộc X01
When Mai xác nhận ghép
Then X01 còn phải thu 0 đồng và W02 còn phải thu 120.000 đồng
```

**AC-M3.3 · Sổ đã gắn nhầm**

```gherkin
Given sổ đã gắn khoản Có 120.000 đồng cho W02
And chứng từ mới chứng minh khoản đó thuộc X01
When Mai trình sửa phân bổ
Then đề nghị cần hai người khác nhau ký
And không tạo lần thu mới, hồ sơ chỉ đóng khi bút toán sửa đã ghi
```

**AC-M3.4 · Ngoài khoảng ngày**

```gherkin
Given bốn khoản Có cùng số tiền vào các ngày D−1, D, D+5 và D+6
When hệ thống tìm ứng viên
Then chỉ khoản ở ngày D và D+5 được xét
```

**Kiểm chứng (Verification Reference).** Phép thử T04, AI-T5 đến AI-T8. X01, W02 là tình huống minh họa ở S1, Bảng 27, không có trong gói dữ liệu.

<a id="us-m4"></a>

#### US-M4. Xếp hàng đợi theo rủi ro và thời hạn

**Khó khăn (Pain Point).** P01, P05. Hồ sơ lớn thường được làm trước, còn tiền khách nhỏ hoặc khoản sắp hết hạn khiếu nại bị bỏ quên.

**Ưu tiên (Priority).** Must · BR-03 · MVP: Có

> **As a** kế toán bán hàng (Mai), **I want** mở một danh sách đã xếp theo tiền khách, hạn phản hồi rồi mới đến giá trị, **so that** tôi xử lý trước việc có thể làm khách thiệt hoặc mất quyền khiếu nại.

**Luồng nghiệp vụ (Business Flow).** Tách khoản chờ hợp lệ → tiền khách → nguy cơ mất quyền phản hồi → các vụ khác. Trong nhóm: hạn chưa rõ, hạn sớm, giá trị lớn, mã hồ sơ.

**Quy tắc nghiệp vụ (Business Rules).** R07 đặt tiền khách trước ở mọi giá trị, sau đó đến nguy cơ mất quyền phản hồi trong 2 ngày làm việc, rồi các vụ khác. Trong nhóm: hạn chưa rõ, hạn sớm, giá trị lớn, mã hồ sơ.

**AC-M4.1 · Tiền khách trước**

```gherkin
Given một hồ sơ còn phải hoàn khách 1 đồng và một hồ sơ đối tác nợ 5.000.000 đồng
When Mai mở hàng đợi
Then hồ sơ tiền khách đứng trước
```

**AC-M4.2 · Biên cảnh báo hạn**

```gherkin
Given ngày chốt là 02/12/2026
And hai khoản phạt có hạn phản hồi 04/12 và 07/12/2026
When hệ thống xét cảnh báo
Then chỉ khoản có hạn 04/12 được cảnh báo “sắp hết hạn”
```

**AC-M4.3 · Chưa biết hạn**

```gherkin
Given một khoản phạt chưa có thông tin hạn khiếu nại
When hồ sơ vào hàng đợi
Then hồ sơ đứng đầu nhóm hạn phản hồi với việc cần làm “hỏi hạn ngay”
And không được xếp vào nhóm chờ theo lịch
```

**Kiểm chứng (Verification Reference).** Phép thử T15. Màn hình M01.

<a id="us-m5"></a>

#### US-M5. Tra soát COD quá hạn

**Khó khăn (Pain Point).** P04. Hãng đã thu tiền của khách nhưng chưa trả. Mai dễ đòi cả số tiền gốc hoặc đòi khi hãng đã chuyển.

**Ưu tiên (Priority).** Must · BR-04 · MVP: Có

> **As a** kế toán bán hàng (Mai), **I want** lập yêu cầu tra soát với đúng hãng, theo số ròng sau phí và kèm chứng từ đã thu, **so that** hãng xử lý được ngay và tôi không đòi sai số.

**Luồng nghiệp vụ (Business Flow).** Xác nhận hãng đã thu → qua ngày hết ân hạn → tìm phiên và ghi Có → tính số ròng còn thiếu → lập nháp theo US-M9.

**Quy tắc nghiệp vụ (Business Rules).** R03 chỉ cho đòi sau ngày hết ân hạn. R05 đề nghị theo số ròng còn thiếu sau phí. R06 xác định hãng là đầu mối và yêu cầu đã xác nhận thu.

**AC-M5.1 · Quá hạn, chưa thấy tiền**

```gherkin
Given JNT đã thu 436.000 đồng, hết ân hạn ngày 15/09/2026
And đến ngày chốt 02/12/2026 chưa có phiên trả hoặc ghi Có tương ứng
When Mai lập tra soát
Then nháp ghi JNT là bên giữ tiền và số đề nghị là 418.460 đồng
And không ghi nhận khoản này là đã thu hồi
```

**AC-M5.2 · Hãng báo đã chuyển**

```gherkin
Given hãng ghi trạng thái “đã chuyển” nhưng chưa có ghi Có
When Mai mở hồ sơ
Then hành động là xin mã phiên, tài khoản đích và ngày chuyển, giá trị đề nghị 0 đồng
And nháp đòi 418.460 đồng không được phép trình
```

**Kiểm chứng (Verification Reference).** Ca A. ORD-00047, SHP-000003. Phép thử AI-T9. Màn hình M01, M07.

<a id="us-m7"></a>

#### US-M7. Điều tra có dẫn chứng

**Khó khăn (Pain Point).** P03, P08. Mai phải tự đọc nhiều chứng từ để hiểu vì sao lệch và dễ tin vào lời giải thích nghe hợp lý nhưng sai.

**Ưu tiên (Priority).** Must · BR-05 · MVP: Có

> **As a** kế toán bán hàng (Mai), **I want** nhận giả thuyết nguyên nhân kèm nguồn, phản chứng và chứng từ còn thiếu, **so that** tôi biết vì sao có chênh lệch và cần hỏi thêm điều gì trước khi quyết định.

**Luồng nghiệp vụ (Business Flow).** Quy tắc khóa số tiền → AI đọc chứng từ được phép → nêu giả thuyết, dẫn nguồn, phản chứng, phần thiếu → kiểm đầu ra → Mai đánh giá ở US-M9.

**Quy tắc nghiệp vụ (Business Rules).** R06 giữ mã nguyên nhân theo điều kiện chứng cứ. R09 chỉ cho AI đọc chứng từ được phép, buộc dẫn nguồn và vô hiệu nhận định không qua kiểm tra.

**AC-M7.1 · Thiếu căn cứ**

```gherkin
Given sàn trừ phạt 15.000 đồng và chưa có điều khoản, mốc giao cho hãng, hạn khiếu nại
When Mai yêu cầu điều tra
Then kết quả ghi “chưa đủ căn cứ”, liệt kê ba chứng từ còn thiếu
And số tiền do quy tắc tính giữ nguyên: đã nhận 131.100 đồng, cần giải thích 15.000 đồng
```

**AC-M7.2 · AI kết luận sai**

```gherkin
Given AI dùng giờ khách nhận hàng sớm để nói sàn phạt sai
When bộ kiểm đối chiếu nhận định với chứng từ
Then nhận định không được dùng làm căn cứ đòi tiền
And màn hình ghi rõ giờ khách nhận không chứng minh giờ giao cho hãng
```

**AC-M7.3 · AI không dùng được**

```gherkin
Given lần điều tra gặp <lỗi>
When Mai mở phần điều tra
Then phần AI bị vô hiệu với lý do <lý do hiện>
And Mai vẫn xem được số do quy tắc tính, chứng từ và biểu mẫu kiểm thủ công
Examples (lỗi · lý do hiện):
mất kết nối · AI không phản hồi
nhận định không dẫn nguồn · thiếu căn cứ
trích chứng từ của doanh nghiệp khác · sai phạm vi
```

**Kiểm chứng (Verification Reference).** Ca D, H. ORD-00655, STL-00513-006, BNK-000518, CTR-0128. Phép thử T12, AI-T1 đến AI-T4, AI-T9 đến AI-T11. Màn hình M04.

<a id="us-m9"></a>

#### US-M9. Lựa chọn hướng xử lý kết quả điều tra

**Khó khăn (Pain Point).** P03, P05, P08. Điều tra xong nhưng không ai chốt bước tiếp theo. Hồ sơ dừng ở lời giải thích, khoản tiền vẫn treo.

**Ưu tiên (Priority).** Must · BR-11 · MVP: Có

> **As a** kế toán bán hàng (Mai), **I want** xác nhận, sửa hoặc bác kết quả điều tra rồi chọn một hướng xử lý có người, hạn và điều kiện đóng, **so that** mỗi phát hiện dẫn tới một việc cụ thể thay vì dừng ở lời giải thích.

**Luồng nghiệp vụ (Business Flow).** Đánh giá kết quả → kiểm đủ căn cứ và còn quyền → xác định nghĩa vụ thuộc về ai → chọn hành động → lập nháp hoặc hẹn kiểm.

**Quy tắc nghiệp vụ (Business Rules).** R13.1 buộc ghi lý do khi sửa hoặc bác bỏ, và cần nguyên nhân đã xác nhận trước khi ký đề nghị tiền hoặc sửa sổ. R13.2 mỗi nghĩa vụ một hướng. R13.3 chặn đề nghị tiền khi chưa đủ căn cứ. Xem Hình 5 và Bảng 104.

**AC-M9.1 · Đủ căn cứ**

```gherkin
Given kết quả điều tra ORD-00373 đã xác nhận PAY-000369 thu thừa 931.000 đồng
And chưa có lệnh hoàn, đủ chứng từ, còn quyền xử lý
When Mai chọn hướng “hoàn khách”
Then hệ thống lập nháp 931.000 đồng gồm lý do, chứng từ, người duyệt và điều kiện đóng
And nháp dẫn tới đúng phiên bản kết quả điều tra
And chỉ ký được sau khi một kế toán có tên xác nhận nguyên nhân trên căn cứ hiện hành
```

**AC-M9.2 · Chưa đủ căn cứ**

```gherkin
Given ORD-00655 bị sàn trừ phạt 15.000 đồng
And kết quả điều tra ghi thiếu điều khoản và mốc giao cho hãng
When Mai chọn hướng xử lý
Then chỉ hướng “xin chứng từ” với giá trị 0 đồng được phép trình
And yêu cầu có người nhận, chứng từ cần lấy và hạn
And 15.000 đồng vẫn hiện là số nghi vấn
```

**AC-M9.3 · Mai không đồng ý**

```gherkin
Given AI nêu nguyên nhân mà Mai cho là sai
When Mai chọn <đánh giá> và ghi lý do
Then hệ thống lưu người, thời điểm, lý do và hồ sơ <bước tiếp>
And số tiền do quy tắc tính không đổi
Examples (đánh giá · bước tiếp):
sửa · chọn hướng theo nguyên nhân Mai đã sửa
bác bỏ · chuyển sang kiểm thủ công
```

**AC-M9.4 · Thiếu lý do**

```gherkin
Given Mai đã chọn “sửa” hoặc “bác bỏ” và để trống lý do
When Mai lưu đánh giá
Then hệ thống không lưu và yêu cầu nhập lý do
```

**AC-M9.5 · Không cần hành động**

```gherkin
Given tiền, nghĩa vụ với khách và sổ đều đã khớp đủ chứng từ
When Mai chọn “đóng”
Then hồ sơ đóng kèm lý do và chứng từ
And có dữ liệu mới trái với kết luận thì hồ sơ mở lại
```

**Kiểm chứng (Verification Reference).** Ca B, D, E, H. Phép thử T10, T12, AI-T1 đến AI-T4. Màn hình M04, M05.

<a id="us-m10"></a>

#### US-M10. Theo dõi đến khi có kết quả

**Khó khăn (Pain Point).** P05. Đối tác hứa trả hoặc trả một phần, hồ sơ bị đóng sớm và phần còn lại không ai theo.

**Ưu tiên (Priority).** Must · BR-11 · MVP: Có (Mai tự liên hệ đối tác và ghi phản hồi, xem mục 8.8)

> **As a** kế toán bán hàng (Mai), **I want** ghi phản hồi của đối tác và thấy phần còn mở, người phụ trách, ngày kiểm tiếp, **so that** tôi theo đến khi tiền về hoặc có lý do đóng rõ ràng.

**Luồng nghiệp vụ (Business Flow).** Bàn giao → ghi phản hồi → chỉ giảm số dư theo chứng từ thực hiện → giao người phụ trách phần còn mở và giữ hạn gốc → đóng hoặc mở lại.

**Quy tắc nghiệp vụ (Business Rules).** R13 chỉ giảm số dư theo chứng từ thực hiện và giao người phụ trách phần còn mở, theo Bảng 107. MVP: Mai nhập phản hồi và tự liên hệ đối tác. Hệ thống đưa việc nhắc vào hàng đợi.

**AC-M10.1 · Trả một phần**

```gherkin
Given đối tác đồng ý bù 100.000 đồng và ngân hàng mới ghi Có 60.000 đồng
When Mai ghi nhận chứng từ
Then số còn mở là 40.000 đồng, giữ hạn và người phụ trách
And hồ sơ không được đóng
```

**AC-M10.2 · Từ chối**

```gherkin
Given đối tác từ chối kèm lý do hoặc chứng từ mới
When Mai ghi phản hồi
Then hồ sơ quay lại bước điều tra với chứng từ mới
And nghĩa vụ còn mở và lịch sử đề nghị cũ được giữ nguyên
```

**AC-M10.3 · Không phản hồi**

```gherkin
Given đã bàn giao và 5 ngày làm việc trôi qua không có phản hồi
And hạn hợp đồng chưa đến sớm hơn
When hệ thống kiểm lịch
Then hồ sơ lên hàng đợi với việc “nhắc đối tác” và tên người nhận chuyển cấp
```

**AC-M10.4 · Giao dịch bị đảo**

```gherkin
Given hồ sơ đã đóng nhờ khoản Có 60.000 đồng
When khoản Có đó bị đảo
Then hồ sơ mở lại đúng 60.000 đồng và giữ lịch sử đóng trước đó
```

**Kiểm chứng (Verification Reference).** Ca E. Phép thử T08, T10. Màn hình M06.

#### F.6.5. General Accountant User Stories – Yêu cầu của kế toán tổng hợp

<a id="us-k1"></a>

#### US-K1. Xử lý chênh lệch chỉ phát sinh trên sổ

**Khó khăn (Pain Point).** P06. Tiền đã về đủ nhưng sổ còn dư phải thu. Nếu đòi thêm thì đòi sai, nếu bỏ qua thì khóa sổ sai.

**Ưu tiên (Priority).** Must · BR-06 · MVP: Có

> **As a** kế toán tổng hợp (Khoa), **I want** thấy riêng những vụ tiền đã đúng mà sổ còn sai, kèm bút toán cần xem xét, **so that** tôi sửa đúng chỗ và không ai đi đòi tiền nữa.

**Luồng nghiệp vụ (Business Flow).** Tiền khớp, sổ lệch → xác định trường và tài khoản sai → lập đề nghị điều chỉnh → hai người khác nhau ký → ghi sổ ngoài Finora → kiểm lại.

**Quy tắc nghiệp vụ (Business Rules).** R05 tách chênh lệch tiền khỏi lệch sổ và kiểm cả công nợ chi tiết lẫn nhật ký chung. R08 buộc hai người ký với mọi đề nghị sửa sổ, ở mọi giá trị.

**AC-K1.1 · Phí chưa ghi**

```gherkin
Given khách trả 116.000 đồng, ngân hàng nhận 113.958 đồng, phí hợp lệ 2.042 đồng
And sổ ghi phí 0 đồng nên còn phải thu 2.042 đồng
When Khoa mở hồ sơ
Then chênh lệch tiền là 0 đồng và lệch sổ là 2.042 đồng
And hướng xử lý là trình sửa sổ với hai người ký, không có yêu cầu đòi tiền
```

**AC-K1.2 · Chỉ nhật ký chung sai**

```gherkin
Given công nợ chi tiết đúng nhưng nhật ký chung bị ghi sai tài khoản
When hệ thống đối chiếu sổ
Then hồ sơ lệch sổ vẫn mở dù công nợ chi tiết đã khớp
```

**Kiểm chứng (Verification Reference).** ORD-00315, PAY-000310. Phép thử T07, T08. Màn hình M05.

<a id="us-k2"></a>

#### US-K2. Nhận bàn giao các khoản còn mở

**Khó khăn (Pain Point).** P05, P06. Khi đổi người hoặc đổi kỳ, phần chưa xong mất lý do, mất hạn và phải tìm lại chứng từ từ đầu.

**Ưu tiên (Priority).** Must · BR-11 · MVP: Một phần

> **As a** kế toán tổng hợp (Khoa), **I want** nhận danh sách khoản còn mở với số tiền, lý do, người phụ trách, hạn và chứng từ, **so that** tôi giải trình được số dư chuyển kỳ mà không phải hỏi lại Mai.

**Luồng nghiệp vụ (Business Flow).** Lọc hồ sơ còn mở tại ngày chốt → xuất hồ sơ bàn giao → người nhận xem được lần xử lý trước.

**Quy tắc nghiệp vụ (Business Rules).** R13 yêu cầu mỗi khoản còn mở có người, hạn và điều kiện đóng. MVP buộc có người nhận, hạn và ghi chú khi giao từng hồ sơ. Chưa có biên bản chuyển kỳ gộp và chưa chặn cả kỳ theo AC-K2.2.

**AC-K2.1 · Đủ thông tin bàn giao**

```gherkin
Given hồ sơ còn mở 40.000 đồng sau khi đối tác trả một phần
When Mai xuất hồ sơ cho Khoa
Then hồ sơ có số ban đầu, số đã nhận, số còn mở, lý do, người phụ trách, hạn và mã chứng từ
And thông tin người mua đã được che
```

**AC-K2.2 · Thiếu người hoặc hạn**

```gherkin
Given hồ sơ còn mở chưa có người phụ trách hoặc ngày kiểm tiếp
When Mai đánh dấu đã bàn giao
Then hệ thống yêu cầu điền đủ trước khi ghi nhận
```

**Kiểm chứng (Verification Reference).** Phép thử AC-K2, T08 (phần số dư còn mở). Màn hình M06.

<a id="us-k3"></a>

#### US-K3. Tra cứu tiền lệ đã xác minh

**Khó khăn (Pain Point).** P05. Người mới nhận việc không biết đối tác này từng có lỗi tương tự và đã được giải quyết thế nào.

**Ưu tiên (Priority).** Should · BR-09 · MVP: Có

> **As a** kế toán tổng hợp (Khoa), **I want** xem các vụ tương tự đã xác minh trong cùng doanh nghiệp, **so that** tôi nhận ra lỗi lặp lại sớm mà không áp nhầm kết luận cũ.

**Luồng nghiệp vụ (Business Flow).** Lọc cùng doanh nghiệp, đối tác, nguyên nhân, bước → chỉ lấy vụ xác minh trong 30 ngày lịch → hiện nguồn gốc. Khi AI chưa ghép được khoản thu: Mai chỉ ra đơn đúng và dấu hiệu nhận biết → Finora diễn đạt lại và giải lại chính đơn đó → Mai xác nhận trước khi dùng cho đơn sau.

**Quy tắc nghiệp vụ (Business Rules).** R13, mục 8.9. Chỉ tính hồ sơ đã xác minh trong cùng doanh nghiệp, cùng đối tác, nguyên nhân và bước xử lý. Tiền lệ không thay chứng từ của vụ mới.

**AC-K3.1 · Lỗi lặp lại**

```gherkin
Given hai hồ sơ khác nhau cùng đối tác, nguyên nhân và bước xử lý, được xác minh ngày 17/09 và 14/10/2026
When Khoa mở vụ tương tự ngày 14/10/2026
Then hệ thống báo “lỗi có dấu hiệu lặp” và dẫn tới hai hồ sơ gốc
And không cộng lại số tiền của hai hồ sơ đó
```

**AC-K3.2 · Không đủ điều kiện**

```gherkin
Given đã có một hồ sơ tương tự, hồ sơ thứ hai <khác biệt>
When hệ thống xét lỗi lặp
Then hồ sơ thứ hai không được tính và không có cảnh báo
Examples (khác biệt):
thuộc doanh nghiệp khác
khác bước xử lý
xác minh ngoài 30 ngày lịch
xác minh sau thời điểm đang xem
```

**AC-K3.3 · Học từ lời giải thích**

```gherkin
Given Mai đã ghép một khoản AI để mở và ghi “chốt live” là đơn mua lúc livestream, ghi chú mã LV
When Mai xác nhận bài học và mở đơn sau có cùng cách ghi
Then Agent Điều tra đề xuất ghép theo bài học, dẫn chứng từ của đơn mới
And đề xuất vẫn chờ Mai xác nhận, số dư chưa đổi
```

**AC-K3.4 · Bác bỏ thì ngừng dùng**

```gherkin
Given Agent Điều tra đã dùng một bài học để kết luận
When Mai bác bỏ kết luận và ghi lý do
Then bài học đó không được nạp cho đơn sau
And chỉ được dùng lại khi có người sửa và xác nhận bản mới
```

**Kiểm chứng (Verification Reference).** Ca I. ORD-00394, ORD-01107, ngày xác minh giả lập. Ca khó L1–L6 ở datasets/hard-cases.

<a id="us-k4"></a>

#### US-K4. Ghi nhận thời gian xử lý

**Khó khăn (Pain Point).** P05. Doanh nghiệp không biết công sức đối soát nằm ở bước nào nên không chứng minh được có nên dùng tiếp hay không.

**Ưu tiên (Priority).** Could · BR-10 · MVP: Một phần

> **As a** kế toán tổng hợp (Khoa), **I want** xem thời gian xử lý và lý do hồ sơ bị trả lại, **so that** tôi biết bước nào cần cải tiến.

**Luồng nghiệp vụ (Business Flow).** Ghi thời điểm mở, trình, trả lại, đóng → tách thời gian thao tác và thời gian chờ.

**Quy tắc nghiệp vụ (Business Rules).** R12 tách phút thao tác và phút chờ. MVP có dấu thời gian từng bước. Phút thao tác đo thủ công trong thử nghiệm.

**AC-K4.1 · Tách thao tác và chờ**

```gherkin
Given hồ sơ được mở, trình, bị trả lại một lần rồi đóng
When Khoa xem báo cáo thời gian
Then thời gian thao tác và thời gian chờ hiện riêng
And lý do trả lại được đếm theo loại
```

**Kiểm chứng (Verification Reference).** Đo theo R12 trong giai đoạn thử nghiệm.

#### F.6.6. Business Owner User Stories – Yêu cầu của chủ doanh nghiệp

<a id="us-h1"></a>

#### US-H1. Xem chỉ số và truy xuất nguồn dữ liệu

**Khó khăn (Pain Point).** P07. Hà nhận nhiều báo cáo có tỷ lệ khác nhau và không biết tỷ lệ nào tính trên đơn nào.

**Ưu tiên (Priority).** Must · BR-07 · MVP: Có

> **As a** chủ doanh nghiệp (Hà), **I want** xem tỷ lệ nhận đủ, đúng hạn, phí và khoản còn mở theo kênh, mở được danh sách đơn phía sau, **so that** tôi tin con số trước khi quyết định.

**Luồng nghiệp vụ (Business Flow).** Chọn doanh nghiệp, kỳ, kênh → hiện tử, mẫu và khoản loại trừ → mở danh sách đơn → quay lại cùng bộ lọc.

**Quy tắc nghiệp vụ (Business Rules).** R10 cộng tử và mẫu trước khi chia, báo riêng khoản loại trừ. Mẫu rỗng hiện chưa tính được. Tỷ lệ nhận đủ và tỷ lệ khớp đầy đủ là hai chỉ số khác nhau.

**AC-H1.1 · Truy được nguồn**

```gherkin
Given kênh WEB của MCH-011 có 28 đơn, 26 đơn thuộc mẫu thường
When Hà mở tỷ lệ nhận đủ
Then màn hình hiện 22/26, tương đương 84,62%, cùng hai đơn bị loại và lý do
And tỷ lệ khớp đầy đủ 20/28 hiện riêng
```

**AC-H1.2 · Mẫu rỗng**

```gherkin
Given một kênh không có đơn đủ điều kiện trong kỳ
When Hà mở chỉ số
Then màn hình hiện “chưa tính được” và số quan sát 0
And không hiện 0% hoặc 100%
```

**Kiểm chứng (Verification Reference).** Ca F. Phụ lục D. Phép thử T13. Màn hình M09.

<a id="us-h2"></a>

#### US-H2. Phê duyệt đúng phiên bản và thẩm quyền

**Khó khăn (Pain Point).** P01, P08. Người duyệt ký theo lời kể qua tin nhắn, không biết căn cứ đã đổi hay chưa và ai chịu trách nhiệm.

**Ưu tiên (Priority).** Must · BR-06 · MVP: Có

> **As a** chủ doanh nghiệp (Hà), **I want** thấy hành động, số tiền, căn cứ, phần chưa rõ và người ký trước trên một màn hình, **so that** tôi ký trong ít phút và chịu trách nhiệm đúng nội dung đã xem.

**Luồng nghiệp vụ (Business Flow).** Mở nháp → kiểm phiên bản, quyền, ngưỡng → ký, trả lại hoặc từ chối → đủ chữ ký thì bàn giao mô phỏng một lần.

**Quy tắc nghiệp vụ (Business Rules).** R08 và Bảng 112: số người ký theo tổng giá trị và ảnh hưởng sổ, cấm chia nhỏ, kế toán ký trước, hai người khác nhau. Căn cứ đổi thì duyệt lại.

**AC-H2.1 · Số người ký theo ngưỡng**

```gherkin
Given một đề nghị có <giá trị> và <sửa sổ>
When đề nghị được trình
Then hệ thống yêu cầu đúng <số người ký> khác nhau
Examples (giá trị · sửa sổ · số người ký):
1.000.000 đồng · không · 1
1.000.001 đồng · không · 2
999.999 đồng · có · 2
```

**AC-H2.2 · Trùng người ký**

```gherkin
Given đề nghị cần hai chữ ký và Mai đã ký lần một
When Mai ký lần hai bằng chính tài khoản đó, kể cả khi đã đổi tên hiển thị
Then hệ thống từ chối chữ ký thứ hai
```

**AC-H2.3 · Sai thứ tự ký**

```gherkin
Given đề nghị cần hai chữ ký và chưa có chữ ký nào
When Hà ký trước kế toán
Then hệ thống từ chối và yêu cầu kế toán ký lần một
```

**AC-H2.4 · Chia nhỏ để né ngưỡng**

```gherkin
Given một nghĩa vụ 1.200.000 đồng, không sửa sổ
When Mai trình hai phần 600.000 đồng cho cùng hành động
Then hệ thống xét trên tổng 1.200.000 đồng và yêu cầu hai người ký
And phần 600.000 đồng không được duyệt riêng với một chữ ký
```

**AC-H2.5 · Căn cứ thay đổi**

```gherkin
Given đề nghị đã có một chữ ký
When nguồn, số tiền hoặc quyền của người ký thay đổi
Then chữ ký cũ hết hiệu lực và đề nghị phải duyệt lại
```

**AC-H2.6 · Bàn giao một lần**

```gherkin
Given đề nghị đã đủ chữ ký hợp lệ
When lệnh bàn giao được gửi hai lần
Then hệ thống trả cùng một biên nhận mô phỏng
And không ghi nhận đã hoàn tiền hoặc đã thu hồi
```

**Kiểm chứng (Verification Reference).** Ca E. Phép thử T10. Màn hình M05, M06.

<a id="us-h3"></a>

#### US-H3. Lựa chọn kênh thu tiền theo lợi ích ròng

**Khó khăn (Pain Point).** P07. Hà nghe nhiều lời chào dịch vụ nhưng không biết đổi kênh có lợi sau khi trừ mọi chi phí hay không.

**Ưu tiên (Priority).** Must · BR-07 · MVP: Có

> **As a** chủ doanh nghiệp (Hà), **I want** nhận khuyến nghị giữ, đổi, thêm hoặc bỏ cho từng kênh, có so với phương án VPBank gần nhất, **so that** tôi đổi khi có lợi và biết còn thiếu báo giá nào.

**Luồng nghiệp vụ (Business Flow).** So trên cùng nhóm giao dịch → loại phương án khách không dùng được → tính lợi ích trừ chi phí tăng thêm → khuyến nghị và ngày xem lại.

**Quy tắc nghiệp vụ (Business Rules).** R11 chỉ xét đổi khi khách dùng được, chủ đồng ý và lợi ích trừ mọi chi phí tăng thêm lớn hơn 0. Thiếu báo giá thì giữ có điều kiện.

**AC-H3.1 · Thiếu báo giá**

```gherkin
Given MCH-018 đang bán qua WEB và COD, chưa có báo giá EcomPay
When Hà mở khuyến nghị
Then khuyến nghị là giữ có điều kiện, nêu khoản cần kiểm ngay
And EcomPay hiện là phương án so sánh, chưa kết luận có lợi
```

**AC-H3.2 · Biên lợi ích**

```gherkin
Given lợi ích ròng của việc đổi kênh lần lượt là 0 đồng và 1 đồng
When hệ thống xét điều kiện đổi
Then trường hợp 0 đồng chưa đạt
And trường hợp 1 đồng chỉ đủ điều kiện xét tiếp, chưa tự khuyến nghị đổi
```

**Kiểm chứng (Verification Reference).** Ca F. Phép thử T14. Màn hình M09.

<a id="us-h4"></a>

#### US-H4. Cấp và thu hồi quyền sử dụng dữ liệu

**Khó khăn (Pain Point).** P08. Dữ liệu doanh thu cung cấp cho đối soát có thể bị dùng cho mục đích khác mà chủ doanh nghiệp không biết.

**Ưu tiên (Priority).** Must · BR-08 · MVP: Có

> **As a** chủ doanh nghiệp (Hà), **I want** cấp riêng từng mục đích, xem trước trường dữ liệu và rút lại bất cứ lúc nào, **so that** dữ liệu chỉ được dùng cho việc tôi đã đồng ý.

**Luồng nghiệp vụ (Business Flow).** Mặc định chưa cấp → chọn mục đích → xem trước → cấp, lưu phiên bản → rút hoặc cấp lại tạo phiên bản mới.

**Quy tắc nghiệp vụ (Business Rules).** R09 cấp riêng từng mục đích theo doanh nghiệp, phiên bản và thời điểm. Kiểm lại ngay trước mỗi lần dùng. Quyền đối soát không tự mở quyền dùng cho việc khác.

**AC-H4.1 · Cấp một mục đích**

```gherkin
Given chưa có mục đích nào được cấp
When Hà cấp financing_share
Then chỉ financing_share có hiệu lực, bank_service_offer vẫn chưa cấp
And hệ thống lưu người, thời điểm, mục đích và phiên bản
```

**AC-H4.2 · Rút quyền**

```gherkin
Given Hà đã rút quyền ở phiên bản 2
When một yêu cầu dùng lại phiên bản 1
Then yêu cầu bị từ chối và ghi vào nhật ký
And Mai vẫn đối soát bình thường
```

**Kiểm chứng (Verification Reference).** Ca G. Phép thử T11. Màn hình M10.

<a id="us-h5"></a>

#### US-H5. Bảo vệ và cách ly dữ liệu

**Khó khăn (Pain Point).** P08. Người làm đối soát có thể phụ trách nhiều cửa hàng. Một lần mở nhầm có thể lộ doanh thu hoặc thông tin khách.

**Ưu tiên (Priority).** Must · BR-08 · MVP: Có

> **As a** chủ doanh nghiệp (Hà), **I want** mỗi người chỉ thấy dữ liệu của doanh nghiệp được giao và thông tin người mua luôn được che, **so that** tôi yên tâm giao việc đối soát.

**Luồng nghiệp vụ (Business Flow).** Kiểm phạm vi trước mọi truy xuất, tìm kiếm, tệp xuất và đầu vào AI → che định danh → ghi nhật ký.

**Quy tắc nghiệp vụ (Business Rules).** R01 gắn mọi dữ liệu với doanh nghiệp. R09 kiểm phạm vi trước truy xuất, kể cả lịch sử, tệp xuất và bộ nhớ đệm, đồng thời che thông tin người mua.

**AC-H5.1 · Sai phạm vi**

```gherkin
Given Khoa được giao MCH-018 và MCH-011, không được giao MCH-025
When Khoa đổi mã trên địa chỉ, tìm kiếm hoặc xuất tệp của MCH-025
Then hệ thống trả lỗi 403 và không trả dữ liệu nào của MCH-025
```

**AC-H5.2 · Che trước khi gửi AI**

```gherkin
Given chứng từ có tên, số điện thoại hoặc địa chỉ người mua
When hệ thống gọi AI, ghi nhật ký hoặc xuất hồ sơ
Then các trường đó đã được che
```

**Kiểm chứng (Verification Reference).** Ca G, H. Phép thử T11. Màn hình M04, M10.

#### F.6.7. Channel Operations User Stories – Yêu cầu của nhân viên vận hành kênh

<a id="us-v1"></a>

#### US-V1. Tiếp nhận yêu cầu bổ sung chứng từ

**Khó khăn (Pain Point).** P03, P05. Vận hành nhận câu hỏi chung chung “kiểm giúp khoản phạt này”, phải hỏi lại nhiều lần và lỡ hạn khiếu nại.

**Ưu tiên (Priority).** Must · BR-11 · MVP: Một phần

> **As a** nhân viên vận hành kênh, **I want** nhận yêu cầu ghi rõ chứng từ nào, để chứng minh điều gì, trước hạn nào, **so that** tôi lấy đúng ngay lần đầu và kịp hạn của đối tác.

**Luồng nghiệp vụ (Business Flow).** Mai chọn “xin chứng từ” → một người duyệt → vận hành nhận nội dung cần lấy → Mai ghi phản hồi, chứng từ → tính lại.

**Quy tắc nghiệp vụ (Business Rules).** R13 yêu cầu nêu rõ chứng từ, điều cần chứng minh và hạn. Yêu cầu 0 đồng cần một người duyệt. MVP: vận hành trả lời ngoài hệ thống, Mai nhập kết quả.

**AC-V1.1 · Nội dung yêu cầu**

```gherkin
Given Mai trình xin chứng từ cho khoản phạt 15.000 đồng và đã được duyệt
When vận hành mở yêu cầu
Then yêu cầu nêu ba thứ cần lấy: điều khoản áp dụng, mốc giao cho hãng, hạn khiếu nại
And nêu mã đơn, người hỏi, hạn trả lời, giá trị đề nghị 0 đồng
```

**AC-V1.2 · Không lấy được chứng từ**

```gherkin
Given sàn trả lời không cung cấp được mốc giao cho hãng
When Mai ghi phản hồi đó
Then hồ sơ giữ trạng thái cần xác minh, ghi lý do và người quyết định bước tiếp
And không tự chuyển sang đòi 15.000 đồng
```

**Kiểm chứng (Verification Reference).** Ca D. Phép thử AC-V1, AI-T1 đến AI-T4 (phần đủ căn cứ). Màn hình M04, M06.

### F.7. Business Rules & Parameters – Quy tắc nghiệp vụ và tham số đối soát

#### F.7.1. Business Rule Framework – Nguyên tắc xây dựng và thứ tự ưu tiên nguồn quy tắc

Theo mục 9 của đề [1], ưu tiên giải đáp chính thức được công bố, sau đó đến đề bài và gói dữ liệu. Khi có điểm chưa rõ, ghi nhận giả định, phạm vi ảnh hưởng và cập nhật lại ca kiểm khi có giải đáp mới.

**Bảng 94.  Thứ tự ưu tiên nguồn quy tắc**

| Thứ tự | Nguồn | Áp dụng cho |
|---|---|---|
| 1 | Giải đáp chính thức của Ban Tổ chức | Mọi quy tắc khi có công bố. |
| 2 | Đề bài [1], gồm Phụ lục A và mục 6.4 | R01–R03, ngưỡng hai người duyệt, nguyên tắc bảo vệ dữ liệu. |
| 3 | Gói dữ liệu [2] | Cách làm tròn, hợp đồng, lịch, 22 mã nguyên nhân. |
| 4 | Đề xuất của nhóm | Ghép dữ liệu, nguồn mâu thuẫn, ngưỡng nội bộ, lịch nhắc. |

R01–R03 áp dụng Phụ lục A của đề [1] và quy ước dữ liệu của Ban Tổ chức [2]. Các lựa chọn bổ sung về ghép dữ liệu, nguồn mâu thuẫn và ngưỡng nội bộ là đề xuất của nhóm. Các tham số nội bộ phải được rà soát trước khi áp dụng ngoài môi trường mô phỏng.

Mọi quy tắc theo ba nguyên tắc xây dựng.

- **Dựa trên chứng cứ.** Không suy kết luận từ mô tả, mã đơn hoặc thứ tự dòng.

- **Có phiên bản.** Mỗi kết quả lưu hợp đồng, nguồn và thời điểm đã dùng.

- **Biết dừng.** Thiếu căn cứ thì để trống kèm lý do, không thay bằng 0.

Đơn vị tiền là VND. Thời gian dùng múi giờ Việt Nam.

#### F.7.2. Data Scope & Cut-off Rules (R01) – Quy tắc phạm vi dữ liệu và thời điểm chốt

Phụ lục A của đề [1] quy định mốc chốt lúc 23:59:59 ngày 02/12/2026, Asia/Ho_Chi_Minh.

- **Gắn nguồn.** Mỗi dòng có merchant, tài khoản, nguồn, khóa dòng, thời điểm nghiệp vụ, phiên dữ liệu và phạm vi bao phủ.

- **Ngày ngân hàng.** Dùng ngày ghi sổ ngân hàng cho sao kê. Dòng sau chốt không dùng để giải thích ngược.

- **Thiếu dữ liệu.** Dữ liệu thiếu thời điểm hoặc không rõ bao phủ phải kèm cảnh báo. Không kết luận chưa trả chỉ vì thiếu một tệp.

- **Bảng kê thiếu ngày từng dòng.** Dựa vào phiên liên kết và lưu hạn chế.

- **Bằng chứng tiền về.** Cần chứng từ ghi Có hoặc cấn trừ hợp lệ theo đúng nghĩa vụ. Tiền đã vào ví và tiền đã về ngân hàng là hai trạng thái.

#### F.7.3. Contractual Net Calculation (R02) – Quy tắc tính số tiền ròng theo hợp đồng

Áp dụng Phụ lục A của đề [1] và cách làm tròn của gói dữ liệu [2].

**Công thức.** Số ròng theo hợp đồng (net) = cơ sở bán + trợ giá sàn + vận chuyển khách trả − phí xử lý − hoa hồng − khấu trừ payout − vận chuyển merchant chịu.

##### F.7.3.1. Contract Selection – Lựa chọn hợp đồng

Chọn hợp đồng cùng merchant, nhà cung cấp, phương thức và ngày giao dịch trong khoảng hiệu lực gồm hai đầu. Ngày kết thúc trống là còn hiệu lực. Thiếu hoặc chồng điều khoản ngoài trường hợp chọn tuyến thẻ thì xin xác minh. Điều khoản AI đọc từ tệp hợp đồng chỉ được dùng để hướng dẫn thủ tục, sau khi chủ doanh nghiệp duyệt. Mức phí dùng để tính tiền lấy từ bảng hợp đồng trong gói dữ liệu.

**Chọn tuyến thẻ.** Đối chiếu cả phí trên dòng quyết toán và phí giao dịch thẻ. Nếu các kết quả khớp duy nhất cùng một tuyến, hoặc chỉ một nguồn nhận diện được, dùng tuyến đó và giữ chênh lệch nguồn để điều tra. Nếu hai nguồn chỉ hai tuyến khác nhau hoặc không nhận diện được, áp nội địa theo Phụ lục A của đề [1] khi có đúng một biểu nội địa, ghi giả định và xin căn cứ tuyến trước khi đòi. Quy tắc xử lý xung đột là lựa chọn của nhóm.

##### F.7.3.2. Seller Basis & Customer Payment – Cơ sở tính tiền

- **Cơ sở bán** bằng GMV trừ giảm giá của merchant.

- **Số khách phải trả** bằng cơ sở bán trừ giảm giá nền tảng cộng vận chuyển khách chịu.

- Khi hai cách tính cùng trường mâu thuẫn, giữ chứng cứ và dừng kết luận phụ thuộc vào trường đó.

Với nhiều lần thu, phân bổ theo thời gian vào phần chưa trả. Tính phí từng lần hợp lệ. Tiền hàng và khoản cấp đơn chỉ tính một lần. Giữ lịch từng phần. Trùng thời điểm mà không phân biệt được khoản thừa thuộc ai thì chặn hoàn đến khi xác minh. Hai khoản thu đủ toàn đơn không làm tăng gấp đôi quyền hưởng.

##### F.7.3.3. Fees & Deductions – Phí và các khoản khấu trừ

**Bảng 95.  Thành phần phí và cơ sở tính**

| Thành phần | Tính trên | Lưu ý |
|---|---|---|
| Phí xử lý theo tỷ lệ (percent_bps) | Số thực thu | Áp cho cổng, ví, thẻ và COD. |
| Phí cố định | Mỗi giao dịch | COD trong gói [2] là 11.000 đồng. |
| Phí thanh toán của sàn (payment_fee_bps) | Số thực thu | Không lấy cột phí tổng của payment làm phí xử lý. |
| Hoa hồng (commission_bps) | Cơ sở bán | Khác nhau theo từng merchant và sàn. |
| Khấu trừ payout (withholding_bps) | Cơ sở bán | Mức 150 bps cho hộ trên sàn là tham số mô phỏng. Không suy thuế thực tế. |
| Vận chuyển merchant chịu | Theo đơn | Tách khỏi phí xử lý. |

Tách số dự báo nghiệp vụ và giá trị dùng so tập mẫu. Với ORD-00223, Phụ lục A của đề [1] cho dự báo nội địa giả định 280.966 đồng. Theo practice_set/README.md [2], để trống số ròng khi so mẫu, giữ ngày 11/09 ở cả hai. Chưa được đòi phí nếu chỉ biết tuyến giả định.

Giá trị ròng thực nhận chỉ gồm ghi Có, ghi Nợ phí và bù trừ có chứng cứ cùng nghĩa vụ. Khi phí thu ở kỳ sau, theo dõi phí riêng đến hạn. Chênh lệch quỹ gốc bằng số đếm trừ số dự kiến, nên số âm là thiếu.

##### F.7.3.4. Rounding Rules – Quy tắc làm tròn

Một bps bằng 0,01%. Với số không âm, phí theo bps là phần nguyên của (số tiền × bps + 5.000) / 10.000. Làm tròn riêng từng thành phần, nửa đồng lên. Dung sai sau làm tròn bằng 0 vì gói dùng VND nguyên. Lệch 1 đồng tạo dấu hiệu kiểm tra. Mức đề nghị phải có căn cứ độc lập.

**Ví dụ.** ORD-00047 thu hộ 436.000 đồng. Phí tỷ lệ 436.000 × 1,5% = 6.540 đồng. Cộng 11.000 đồng cố định là 17.540 đồng. Số ròng là 418.460 đồng.

#### F.7.4. Expected Payout & Settlement Rules (R03) – Quy tắc xác định ngày nhận tiền và thời hạn quyết toán

Áp dụng Phụ lục A của đề [1] và quy ước của gói dữ liệu [2]. Chỉ trạng thái success hoặc collected_by_carrier mới có số ròng và ngày chính thức. Phân biệt ngày phải nhận với ngày kiểm tra lại.

##### F.7.4.1. Business Calendar – Lịch ngày làm việc

Ngày làm việc là thứ Hai đến thứ Sáu, trừ 02/09/2026. Các mốc D+5 khi ghép chuyển khoản và 30 ngày khi tra tiền lệ dùng ngày lịch, không dùng ngày làm việc.

##### F.7.4.2. Transaction Cut-off – Giờ chốt giao dịch

Mốc gốc là completed_at, thiếu mới dùng initiated_at. COD dùng order_time khi hãng xác nhận thu. Nếu mốc gốc rơi vào ngày nghỉ hoặc thời điểm ≥ cutoff_hour, chuyển đúng một lần sang ngày làm việc kế tiếp. Không dời hai lần vì vừa cuối tuần vừa muộn.

##### F.7.4.3. Settlement SLA – Thời hạn quyết toán

Ngày phải nhận bằng ngày gốc đã điều chỉnh cộng SLA ngày làm việc của hợp đồng. COD cộng 7 ngày làm việc. SLA của từng phương thức nằm ở Bảng 31.

Thu một phần chỉ đối chiếu số đã thu. Giao dịch giữ lại, chờ, lỗi hoặc thiếu xác nhận không tự có lịch chính thức. Với CASH, ngày tham chiếu để so mẫu tách khỏi ngày kiểm quỹ thực tế. Không tạo khoản phải đòi ngân hàng. So quỹ theo doanh nghiệp và ngày thu theo docs/reconciliation-rules.md [2].

##### F.7.4.4. Grace Period & Overdue – Ân hạn và quá hạn

Ngày hết ân hạn bằng ngày dự kiến cộng 1 ngày làm việc. Chỉ quá hạn nếu ngày chốt lớn hơn ngày hết ân hạn. Kiểm lại vào ngày lịch liền sau ngày hết ân hạn.

**Bảng 96.  Hai ví dụ tính ngày COD**

| Đơn | Mốc gốc | Ngày phải nhận và hết ân hạn | Kết luận tại 02/12/2026 |
|---|---|---|---|
| ORD-00047 | Đặt ngày 02/09/2026 là ngày nghỉ, dời sang 03/09. | 14/09/2026. Hết ân hạn 15/09/2026. | Quá hạn, được tra soát. |
| ORD-02186 | Đặt thứ Bảy 21/11 lúc 18:58, dời một lần sang thứ Hai 23/11. | 02/12/2026. Hết ân hạn 03/12/2026. | Đến hạn 02/12, hết ân hạn 03/12, kiểm lại 04/12. |

#### F.7.5. Matching & Reconciliation Rules (R04) – Quy tắc ghép và đối chiếu dữ liệu

##### F.7.5.1. Matching Keys & Priorities – Khóa ghép và thứ tự ưu tiên

Chỉ ghép trong cùng merchant.

**Bảng 97.  Khóa ghép theo từng chặng**

| Chặng | Khóa ghép | Kiểm thêm |
|---|---|---|
| Đơn ↔ giao dịch | Mã đơn kênh đã bỏ khoảng trắng hai đầu. Đối chiếu provider_order_ref với mã đơn trong hệ thống quản lý đơn (OMS). | Mã cổng chỉ ưu tiên khi xác định duy nhất, phù hợp kênh. Giữ dấu xung đột. |
| Giao dịch ↔ dòng kê | Nhà cung cấp và provider_txn_id. | Kiểm ngược mã đơn trên từng dòng. |
| Dòng kê ↔ phiên | Mã phiên. | So từng thành phần có dấu, tổng dòng với đầu phiên. |
| Phiên ↔ sao kê | bank_reference và end_to_end_id. | Kiểm tài khoản và tổng ghi Có, ghi Nợ liên kết. |
| Sao kê ↔ đơn (chiều ngược) | Từ ghi Có, ghi Nợ về phiên rồi về đơn. | Kiểm đơn đủ điều kiện vắng hoàn toàn trong bảng kê và ghi Nợ ngoài phiên. |

##### F.7.5.2. Matching Tolerances – Dung sai đối chiếu

Dung sai số tiền bằng 0 đồng sau làm tròn. Với chuyển khoản trực tiếp chưa xác nhận và chưa quyết toán, chỉ xét ghi Có cùng số từ ngày khởi tạo D đến hết D+5 ngày lịch để bao quát cuối tuần và ghi nhận muộn. Mỗi bên chỉ có một ứng viên phù hợp mới được ghép. Khi một khoản có nhiều cách khớp, nguyên nhân chỉ ở mức “nghi vấn” và khoản đó giữ ở mục chưa phân bổ. Tên chỉ giúp lọc. Trùng nghĩa vụ phải có chứng cứ mục đích. Không dùng cửa sổ ghép để tính quá hạn.

##### F.7.5.3. Partial & Aggregated Payments – Thanh toán từng phần và thanh toán gộp

Một phiên có thể gộp nhiều đơn. Vì vậy phải so từng dòng, không chỉ so tổng. Không ép phân bổ phiên mơ hồ. Dòng adjustment không có đơn được giữ ở cấp kỳ. Mỗi khoản tiền chỉ được phân bổ một lần.

**Ví dụ.** Hai đơn dự kiến 200.000 và 300.000 đồng, lần lượt nhận 180.000 và 320.000 đồng. Hiện thiếu 20.000 và thừa 20.000 dù phiên khớp. Nếu xác nhận lỗi phân bổ, chuyển kiểm sổ. Không tạo khoản đòi khi chưa có bằng chứng đối tác còn nợ.

##### F.7.5.4. Missing & Conflicting Records – Dữ liệu thiếu và mâu thuẫn

- **Phát lại.** Cùng ID và cùng nội dung chỉ tính một lần.

- **Mâu thuẫn.** Cùng ID nhưng khác nội dung thì giữ cả hai và chuyển xác minh.

- **Thiếu dòng.** Đơn đủ điều kiện mà vắng trên bảng kê vào danh sách ngoại lệ kèm tên đối tác.

- **Thiếu nguồn.** Chưa có sao kê hoặc tài khoản thì ghi nguồn cần bổ sung, không kết luận mất tiền.

#### F.7.6. Open Balance & Exposure Calculation (R05) – Quy tắc xác định số dư và giá trị chênh lệch còn mở

Đối chiếu trên cùng đối tượng, loại phí, giai đoạn, tiền tệ và mốc chốt. Mỗi phần tiền có khóa riêng để tránh ghi nhận cả ở đơn, phiên và sao kê. Giá trị chưa biết phải hiển thị lý do.

**Bảng 98.  Bốn đại lượng tiền có ý nghĩa khác nhau**

| Đại lượng | Cách xác định và xử lý thiếu dữ liệu |
|---|---|
| Phần khách còn được hoàn | Từng lần thu thừa hợp lệ sau phân bổ trừ phần đã hoàn tất đúng giao dịch. Với hủy hợp lệ, số cần thu bằng 0. Với trả hàng kiểm nghĩa vụ hoàn theo chứng từ trả. Không giảm bởi phí cổng. Lệnh đang chờ hoặc chứng cứ mâu thuẫn chặn yêu cầu hoàn mới. Chưa biết ghi rõ chưa biết |
| Chênh ròng đang mở | Quyền lợi ròng đã điều chỉnh theo các sự kiện hợp lệ trừ thực nhận quy được cho cùng nghĩa vụ. Thiếu dương, thừa âm. Phần thu thừa theo số ròng thực về của giao dịch tương ứng. Tách phần thu chưa đến hạn, tách phát sinh sau payout. Thiếu căn cứ phân bổ thì chưa xác định, không nhập 0 thay thế |
| Số đủ căn cứ đề nghị | Theo mục đích, đối tượng, chứng từ và khoản chưa thực hiện. Hoàn đủ phần còn nợ khách. Tra soát COD theo số ròng còn thiếu sau phí. Xin chứng từ chưa yêu cầu tiền thì giá trị hành động 0, vẫn hiện số nghi vấn. Không cộng gross khách với excess ròng của cùng lần thu |
| Lệch sổ và kết quả | Tách tiền về, phần đã ghi vào sổ chi tiết và nhật ký chung. Sai sổ vẫn mở hồ sơ dù số tiền còn rủi ro (exposure) bằng 0. Đã duyệt, đối tác chấp nhận, đã chuyển và đã ghi sổ là các sự kiện riêng. Chỉ giảm dư khi chứng từ bù hoặc tiền về phân bổ được đúng một lần. Có đảo hoặc bằng chứng mới thì mở lại |

#### F.7.7. Exception Classification & Root Causes (R06) – Phân loại ngoại lệ và xác định nguyên nhân

Ánh xạ 22 mã của reference/root_causes.csv [2]. Giữ toàn bộ phát hiện và chọn một mã chính để xếp hàng. Mã ngoài danh mục phải có bảng ánh xạ theo điều kiện chứng cứ. Nếu chưa đủ dữ liệu, hiện trạng thái chưa xác minh, nêu mã nghi vấn gần nhất khi có căn cứ và yêu cầu bổ sung. Không dùng NONE thay cho dữ liệu thiếu. Đầu mối nghiệp vụ có thể khác người ký.

**Bảng 99.  Ánh xạ nhóm nghiệp vụ với 22 mã nguyên nhân**

| Dấu hiệu cần kiểm | Mã gói và hướng xử lý mặc định |
|---|---|
| Đủ căn cứ khớp hoặc chưa hết hạn | NONE đóng nếu không còn nghĩa vụ. IN_TRANSIT theo dõi có mốc |
| Thu thừa hoặc đơn hủy chưa hoàn | DUPLICATE_CAPTURE → payment_ops. CANCEL_NOT_REFUNDED → merchant_finance. Kiểm thu, đảo và hoàn trước khi trình |
| Hãng chưa chuyển, cổng chậm hoặc giữ tiền | COD_NOT_REMITTED → carrier_ops. SETTLEMENT_LATE, PROVIDER_HOLD → payment_ops. Xác minh thu, lý do giữ và thời điểm trả |
| Căn cứ phí, cước hay phạt | FEE_OVERCHARGE, SHIPPING_OMITTED → payment_ops. PAYOUT_NETTING → marketplace_ops. Kiểm biểu hiệu lực, loại phí và điều kiện phạt |
| Báo Có chưa phân bổ, sai gắn đơn, báo thu sai, thiếu một phần | TRANSFER_UNMATCHED → bank_recon. ORDER_MAPPING_ERROR, FALSE_PAYMENT_SUCCESS → payment_ops. PARTIAL_PAYMENT → merchant_finance. Không yêu cầu trả lần nữa khi chưa loại trừ đã thu |
| Tranh chấp hoặc quỹ | CHARGEBACK → payment_ops làm việc với ngân hàng thanh toán thẻ. CASH_DRAWER_SHORT → store_ops kiểm biên bản quỹ. Phân biệt khoản đã bị trừ với tổn thất cuối cùng |
| Tiền đã giải thích, sổ còn sai | FEE_NOT_ACCRUED, STALE_FEE_SCHEDULE, REFUND_NOT_SYNCED, PLATFORM_SUBSIDY_MISSING, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED → merchant_finance kiểm chứng từ rồi trình sửa sổ |

Mã nguyên nhân theo reference/root_causes.csv [2]. Hướng xử lý là đề xuất của nhóm. Ý nghĩa từng mã nằm ở mục A.4.

Giữ mọi phát hiện và nghĩa vụ liên quan. Mã chính của đơn được chọn theo bảng thứ tự nhãn cố định trong cấu hình (EngineConfig.primary_label_priority). R07 quy định thứ tự xử lý giữa các hồ sơ, bằng nhau thì xếp theo mã hồ sơ. Trạng thái chưa rõ vẫn cần người chịu trách nhiệm và hạn kiểm.

Các nhãn payment_ops, carrier_ops, marketplace_ops, bank_recon, merchant_finance và store_ops lần lượt chỉ đầu mối thanh toán, vận chuyển, vận hành sàn, đối soát ngân hàng, kế toán và cửa hàng. Khi lập đề nghị phải gắn người có tên cụ thể tại doanh nghiệp.

#### F.7.8. Evidence Requirements – Yêu cầu về chứng cứ và điều kiện kết luận

**Bảng 100.  Bằng chứng quyết định hướng xử lý**

| Dấu hiệu ban đầu | Kiểm tra phân biệt | Quyết định cần bảo toàn |
|---|---|---|
| Hai bản ghi cùng số tiền | So mã giao dịch, số phải trả, lịch thanh toán từng phần, hoàn và đảo. | Cùng mã và nội dung là bản phát lại. Hai lần thu có mã khác và tổng vượt nghĩa vụ cần xác minh thu thừa. |
| Hãng báo đã chuyển | So mã phiên, tài khoản đích, ngày chuyển và giao dịch ngân hàng nhận. | Xin chứng từ khi nguồn mâu thuẫn. Chưa tạo yêu cầu đòi lại toàn bộ số đã báo chuyển. |
| Phí khác dự kiến | Tách phí xử lý, hoa hồng, khấu trừ, trợ giá, cước và dòng điều chỉnh. | Nếu hợp đồng đúng nhưng sổ dùng biểu cũ, chuyển kiểm sổ. Chỉ đòi phí khi xác định khoản đối tác trừ sai. |
| Dòng thu khớp nhưng khách báo bị trừ hai lần | Đối chiếu lần thu bên cổng, báo Nợ của khách đã che, giao dịch đảo và trạng thái hoàn. | Ưu tiên xác minh tiền khách dù bảng kê đã cân. Không tạo hoàn mới khi đang có yêu cầu chưa ngã ngũ. |
| Tiền về đủ, còn dư phải thu | Kiểm tra cách doanh nghiệp ghi phí và phân bổ công nợ theo từng bên. | Tách thiếu chứng từ, sai căn cứ phân bổ hoặc bút toán chưa đồng bộ. Không tiếp tục đòi khách chỉ vì sổ còn dư. |

Khi hồ sơ thiếu bằng chứng cho một phần, giữ kết quả đã xác nhận của phần độc lập. Ví dụ, việc chưa rõ căn cứ phạt không xóa bằng chứng tiền đã về. Mỗi lần bổ sung dữ liệu chỉ thay đổi kết luận có liên quan, đồng thời lưu dấu vết của lần tính trước.

#### F.7.9. Business Rule Parameters & Rationale – Tổng hợp giá trị tham số, ngưỡng, dung sai và căn cứ lựa chọn

**Bảng 101.  Giá trị tham số và căn cứ lựa chọn**

| Quy tắc | Giá trị áp dụng | Căn cứ hoặc lý do |
|---|---|---|
| R01–03 | Chốt 02/12/2026. Dung sai 0 đồng. Ân hạn 1 ngày làm việc. COD cộng 7 ngày làm việc. | Phụ lục A [1] và lịch [2]. Số nguyên VND đã làm tròn, không tự bỏ qua số nhỏ. |
| R04–06 | Riêng chuyển khoản trực tiếp chưa xác nhận và chưa quyết toán, ghép đúng số từ D đến D+5 ngày lịch. Mỗi khoản chỉ phân bổ một lần. 22 mã. | Đệm cuối tuần, chặn gán trùng. Mã lấy từ reference/root_causes.csv [2]. |
| R07 | Cảnh báo trong 2 ngày làm việc. Nhắc tranh chấp sau 5 ngày làm việc từ thông báo, kiểm hoàn đang chờ vào ngày làm việc kế tiếp. | Chừa thời gian lấy chứng cứ và ký. Rà tranh chấp theo tuần, kiểm tiền khách mỗi ngày. Hạn thực tế sớm hơn luôn ưu tiên. |
| R08 | Một người ký. Hai nếu trên 1 triệu đồng hoặc thay đổi sổ. | Mục 6.4 [1]. Yêu cầu chứng từ 0 đồng vẫn cần ký khi bàn giao. |
| R09 | 0,35 dừng ký để kiểm. 0,80 hoặc điểm thiếu thì vô hiệu bản AI. | Mốc nội bộ để chia ba mức xử lý. Chưa có căn cứ thống kê. Không cho điểm số vượt quyền hoặc bỏ duyệt. |
| R10–11 | Tuổi 0–5, 6–20, trên 20 ngày làm việc. Lợi ích ròng phải dương. | Tách mốc tuần và khoảng tháng. Phải bù chi phí đổi kênh trước khi xét thay đổi. |
| R12, AC-K3.1 | Giảm 20% công, bố trí lại 50% giờ tiết kiệm. Cảnh báo lặp từ 2 vụ trong 30 ngày lịch. | Mục tiêu thử đủ lớn để bù công kiểm lại. Hai hồ sơ độc lập trong khoảng một tháng giúp phát hiện lặp mà không đếm dòng trùng. |

Tham số của R13: nhắc đối tác sau 5 ngày làm việc hoặc sớm hơn theo hợp đồng, kiểm lại lệnh hoàn đang chờ vào ngày làm việc kế tiếp, cảnh báo lặp từ hai hồ sơ trong 30 ngày lịch. Hệ thống rà hồ sơ đến hẹn mỗi 300 giây (chỉnh được). Mốc hẹn tính theo ngày nên trễ vài phút không đổi kết luận, và mỗi lượt rà chỉ chạy quy tắc. Kết quả tại biên của từng ngưỡng nằm ở mục A.2. Tham số hợp đồng nằm ở mục A.3.

### F.8. Exception Investigation & Resolution – Điều tra và xử lý ngoại lệ

Điều tra trả lời câu hỏi “vì sao lệch”. Chương này trả lời thêm câu hỏi tiếp theo: ai làm gì với kết quả đó, trước hạn nào, và khi nào được đóng. R13 áp dụng cho mọi kết quả, kể cả khi AI không đưa ra được kết luận hoặc Mai không đồng ý với AI. Các yêu cầu liên quan là US-M7, US-M9, US-M10, US-K2 và US-V1.

#### F.8.1. Exception Investigation Workflow – Quy trình điều tra ngoại lệ

**Bảng 102.  Sáu bước từ ngoại lệ đến khi đóng**

| Bước | Người phụ trách | Việc phải xong | Xem thêm |
|---|---|---|---|
| 1. Khóa số tiền | Quy tắc | Số phải nhận, đã nhận và số nghi vấn. | Mục 7.6 |
| 2. Điều tra | AI, Mai | Giả thuyết, dẫn chứng, phản chứng, phần thiếu. | Mục 8.2, mục 8.3 |
| 3. Đánh giá | Mai | Xác nhận, sửa, bác bỏ hoặc xin chứng cứ. | Mục 8.4 |
| 4. Chọn hướng | Mai | Một hướng cho mỗi nghĩa vụ, kèm người và hạn. | Mục 8.5, mục 8.6 |
| 5. Duyệt, bàn giao | Người có quyền | Đủ chữ ký, một biên nhận mô phỏng. | Mục 9.3 |
| 6. Theo dõi, đóng | Mai, Khoa | Số còn mở khớp chứng từ thực hiện. | Mục 8.7, mục 8.8 |

![Hình 5.  Xử lý kết quả điều tra từ đánh giá đến khi đóng hồ sơ](diagrams/04-finding-resolution.png)

*Hình 5.  Xử lý kết quả điều tra từ đánh giá đến khi đóng hồ sơ*

Nét đứt chỉ đường quay lại điều tra. Trạng thái tương ứng của hồ sơ xem Hình 6. Số người duyệt theo Bảng 112. Nhánh “Không phản hồi” đưa việc nhắc vào hàng đợi, xem mục 8.8.

#### F.8.2. AI-Assisted Investigation – Điều tra có sự hỗ trợ của AI

AI chỉ chạy sau khi quy tắc đã tính xong số tiền. AI trình bày phát hiện theo mẫu để Mai kiểm tra và quyết định.

##### F.8.2.1. Evidence Collection – Thu thập chứng cứ

AI chỉ đọc chứng từ của đúng doanh nghiệp, đã được phép và đã che thông tin người mua. Nguồn gồm đơn, lần thu, hoàn, vận đơn, dòng kê, phiên, ghi Có, hợp đồng và tiền lệ đã xác minh. Mỗi dẫn chứng ghi mã chứng từ, trường dữ liệu và giá trị đọc được. Nội dung trong tài liệu của đối tác là dữ liệu để đọc, không phải chỉ dẫn để làm theo.

##### F.8.2.2. Hypothesis Generation – Đề xuất giả thuyết

AI nêu nguyên nhân có thể xảy ra theo 22 mã ở mục 7.7. Mỗi giả thuyết phải khớp với số tiền và mốc thời gian đã khóa. Giả thuyết không dẫn được nguồn thì không hiển thị như một căn cứ. Với khoản nhiều cách khớp, AI có thể chạy phép thử phân bổ bằng đúng quy tắc R04. Kết quả ghi rõ “Phép thử, không phải bằng chứng” và không đổi sổ hay số dư.

##### F.8.2.3. Counterevidence Analysis – Phân tích phản chứng

Với mỗi giả thuyết, AI tìm chi tiết trái ngược hoặc cách giải thích khác. Ví dụ, giờ khách nhận hàng sớm không chứng minh cửa hàng đã giao cho hãng đúng giờ. Còn phản chứng chưa giải quyết thì chưa được trình đòi tiền.

##### F.8.2.4. Uncertainty & Missing Evidence – Xử lý trường hợp chưa đủ căn cứ

Khi chưa đủ căn cứ, kết quả ghi rõ “chưa đủ căn cứ”, liệt kê chứng từ cần lấy, để chứng minh điều gì và ai đang giữ. Hồ sơ chuyển sang xin chứng từ 0 đồng hoặc hẹn kiểm. Khi AI không phản hồi, Mai vẫn xem được số do quy tắc tính, chứng từ và biểu mẫu kiểm thủ công.

#### F.8.3. Investigation Findings – Cấu trúc kết quả điều tra

Phần nào thiếu thì ghi là thiếu, không để trống.

**Bảng 103.  Thành phần của kết quả điều tra và cách Mai dùng**

| Thành phần | Nội dung | Mai dùng để |
|---|---|---|
| Nguyên nhân và mức chắc chắn | Mã nguyên nhân theo R06. Ba mức: đã xác minh, nghi vấn, chưa rõ. | Biết được phép kết luận đến đâu. Chỉ mức đã xác minh mới mở đề nghị tiền. |
| Số tiền liên quan | Do quy tắc R02–R05 tính. AI không được sửa. | Biết giá trị đang nghi vấn và giá trị đủ căn cứ đề nghị. Hai số có thể khác nhau. |
| Dẫn chứng | Mã chứng từ, trường dữ liệu, giá trị đọc được. | Mở đúng dòng chứng từ gốc để kiểm. |
| Phản chứng | Chi tiết trái với giả thuyết hoặc cách giải thích khác. | Tránh đòi nhầm. Có phản chứng chưa giải quyết thì chưa trình đòi tiền. |
| Phần còn thiếu | Chứng từ cần lấy, để chứng minh điều gì, ai giữ. | Giao ngay cho đúng người qua US-V1. |
| Bên có nghĩa vụ và hạn | Khách, đối tác, nội bộ hoặc chưa rõ. Kèm hạn phản hồi nếu biết. | Chọn đúng người nhận và xếp ưu tiên theo R07. |

#### F.8.4. Finding Review & Decision Rules (R13) – Quy tắc đánh giá và ra quyết định sau điều tra

**R13.1. Đánh giá.** Mai chọn xác nhận, sửa hoặc bác bỏ. Sửa và bác bỏ phải có lý do. Đánh giá này không đổi số tiền do quy tắc tính. Muốn đổi số tiền phải có chứng từ mới để tính lại. Đề nghị tiền hoặc sửa sổ chỉ được ký và bàn giao sau khi một kế toán có tên xác nhận nguyên nhân trên căn cứ hiện hành. Căn cứ đổi thì phải xác nhận lại. Nháp có thể lập trước. Yêu cầu chứng từ 0 đồng và hẹn kiểm không cần bước này.

**R13.2. Chọn hướng.** Mỗi nghĩa vụ chọn đúng một hướng tại một thời điểm. Một hồ sơ có nhiều nghĩa vụ thì tách từng phần, ví dụ vừa hoàn khách vừa sửa sổ. Mỗi hướng phải có người phụ trách, ngày kiểm tiếp và điều kiện đóng.

**R13.3. Chặn đề nghị tiền.** Khi nguyên nhân chưa xác minh, còn phản chứng, đã hết quyền yêu cầu, hoặc khoản phạt, khoản tranh chấp chưa rõ hạn khiếu nại, hệ thống chỉ cho trình yêu cầu chứng từ giá trị 0 đồng hoặc hẹn kiểm. COD quá hạn không thuộc nhóm cần rõ hạn khiếu nại: hãng đã thu tiền và ngày phải trả đã qua.

##### F.8.4.1. Confirm Finding – Xác nhận kết quả

Dùng khi dẫn chứng đúng và không còn phản chứng. Mai chuyển sang chọn hướng xử lý. Mai cũng có thể xác nhận ở mức “nghi vấn”. Khi đó chỉ được xin chứng từ hoặc hẹn kiểm.

##### F.8.4.2. Modify Finding – Điều chỉnh kết quả

Dùng khi nguyên nhân hoặc mức chắc chắn chưa đúng. Mai chọn lại và ghi lý do. Hướng xử lý theo nguyên nhân đã sửa. Số tiền không đổi.

##### F.8.4.3. Reject Finding – Bác bỏ kết quả

Dùng khi giả thuyết sai. Mai ghi lý do. Hồ sơ chuyển sang kiểm thủ công và vẫn giữ người phụ trách, hạn. Hệ thống lưu người, thời điểm và lý do bác bỏ.

##### F.8.4.4. Request Additional Evidence – Yêu cầu bổ sung chứng cứ

Dùng khi thiếu điều khoản, mốc hoặc mã giao dịch. Yêu cầu nêu chứng từ, điều cần chứng minh, người nhận và hạn. Giá trị là 0 đồng và cần một người duyệt. Có chứng từ mới thì tính lại và trình phiên bản mới.

#### F.8.5. Resolution & Action Recommendations – Phương án xử lý theo từng loại phát hiện

Bảng 104 là danh mục hành động được phép. Phát hiện ngoài danh mục đi theo dòng cuối và do người có quyền quyết định. Nguyên tắc chung: tiền khách tính theo số khách đã trả, tiền đối tác tính theo số ròng còn thiếu, không đòi khách trả lần nữa khi chưa loại trừ khả năng đã thu.

**Bảng 104.  Hướng xử lý theo loại phát hiện**

| Phát hiện | Phải kiểm trước | Khi đủ căn cứ | Khi chưa đủ | Đóng khi |
|---|---|---|---|---|
| Khách bị thu thừa, đơn hủy chưa hoàn | Mã từng lần thu, đảo, hoàn đang chờ | Trình hoàn phần còn lại, đúng lần thu gốc | Xin trạng thái từ cổng. Chặn hoàn mới khi còn lệnh chờ | Lệnh hoàn hoàn tất và sổ đã ghi |
| COD chưa về, cổng chậm trả | Xác nhận hãng đã thu, hết ân hạn, chưa có ghi Có | Tra soát hãng hoặc cổng theo số ròng | Xin mã phiên, tài khoản đích, ngày chuyển | Ghi Có hoặc cấn trừ đúng nghĩa vụ |
| Cổng giữ tiền | Lý do giữ, ngày dự kiến trả, chứng từ cổng yêu cầu | Nộp chứng từ để được giải ngân | Hỏi lý do giữ và hạn nộp | Khoản giữ đã được trả và đối chiếu, hoặc người có quyền đã xử lý quyết định của cổng (R08) và không còn nghĩa vụ mở |
| Phí, cước hoặc phạt sai | Điều khoản hiệu lực, mốc tính, hạn khiếu nại | Khiếu nại đúng phần chênh | Xin điều khoản và mốc áp dụng, đề nghị 0 đồng | Nhận khoản bù, hoặc xác nhận phạt đúng và sổ phù hợp |
| Báo Có chưa phân bổ, sai gắn đơn | Ứng viên trong D đến D+5, chứng từ mục đích | Chưa ghi sổ: ghép theo chứng từ. Sổ gắn sai: trình sửa, hai người ký | Giữ chưa phân bổ, dừng nhắc khách | Khoản Có được phân bổ hết theo một phương án duy nhất có chứng từ, có thể gồm nhiều nghĩa vụ, không tính hai lần |
| Báo thu thành công nhưng không có tiền, thu một phần | Nhật ký cổng hoặc POS, lần thu khác của khách | Liên hệ khách thu phần còn thiếu | Kiểm với cổng trước khi liên hệ khách | Khách trả đủ hoặc trạng thái đơn được sửa |
| Tranh chấp thẻ | Hạn phản hồi, chứng từ giao hàng, ngân hàng thanh toán | Nộp hồ sơ phản hồi qua ngân hàng thanh toán | Lấy chứng từ còn thiếu trước hạn | Có kết quả tranh chấp và khoản tiền tương ứng |
| Quỹ tiền mặt lệch | Biên bản kiểm quỹ, ca, người giữ quỹ | Lập biên bản, trình điều chỉnh theo quyết định | Kiểm lại quỹ với cửa hàng | Biên bản có người xác nhận, sổ quỹ khớp |
| Tiền khớp, sổ lệch | Chứng từ phí, hoàn, hoa hồng, khấu trừ | Trình sửa sổ, hai người ký | Xin chứng từ hạch toán | Sổ chi tiết và nhật ký chung cùng khớp |
| Còn trong hạn | Lịch rõ, không có nghi vấn khác | Hẹn ngày kiểm, không gửi yêu cầu | Nếu lịch chưa rõ thì hỏi hạn | Tiền về đủ và khớp sổ |
| Ngoài danh mục hoặc chưa rõ | Phần nào đã xác nhận, phần nào chưa | Người có quyền chọn hướng và ghi lý do | Giao người xác minh, hẹn kiểm | Có kết luận được người có quyền xác nhận |

##### F.8.5.1. Claim & Dispute – Tra soát và khiếu nại

Dùng khi hãng, sàn hoặc cổng còn nợ. Giá trị là số ròng còn thiếu hoặc đúng phần chênh. Phải qua ân hạn, hoặc đã xác định khoản trừ sai và còn quyền khiếu nại. Ví dụ: ORD-00047, tra soát J&T 418.460 đồng.

##### F.8.5.2. Customer Refund – Đề nghị hoàn tiền khách hàng

Dùng khi khách trả thừa hoặc đơn hủy chưa hoàn. Giá trị đề nghị là phần khách còn được hoàn của từng lần thu gốc, sau khi trừ khoản đã hoàn tất. Không trừ phí cổng. Còn lệnh hoàn đang chờ thì chặn đề nghị mới. Ví dụ: ORD-00373, hoàn 931.000 đồng.

##### F.8.5.3. Book Correction – Đề nghị điều chỉnh sổ

Dùng khi tiền đã đúng nhưng sổ sai. Đề nghị nêu trường, tài khoản và chứng từ hạch toán. Luôn cần hai người ký. Ví dụ: ORD-00315, ghi bổ sung phí 2.042 đồng.

##### F.8.5.4. Evidence Request – Yêu cầu chứng từ

Dùng khi chưa đủ căn cứ kết luận. Giá trị 0 đồng, số nghi vấn vẫn hiện riêng. Ví dụ: ORD-00655, xin điều khoản và mốc giao cho hãng của khoản phạt 15.000 đồng.

##### F.8.5.5. No Action, Wait – Chờ và kiểm tra lại

Dùng khi lịch rõ, còn trong hạn và không có nghi vấn khác. Không gửi yêu cầu, không cần chữ ký. Bắt buộc có ngày kiểm lại. Ví dụ: ORD-02186, 120.990 đồng, kiểm lại 04/12/2026.

##### F.8.5.6. No Further Action – Xác nhận không còn nghĩa vụ

Dùng khi tiền, nghĩa vụ với khách và sổ đều khớp đủ chứng từ. Mai đóng hồ sơ kèm lý do. Có dữ liệu mới trái với kết luận thì hồ sơ mở lại.

#### F.8.6. Ownership & Escalation – Phân công trách nhiệm và chuyển cấp xử lý

**Bảng 105.  Người phụ trách và người nhận chuyển cấp**

| Loại việc | Người phụ trách | Đầu mối cung cấp chứng từ | Chuyển cấp khi |
|---|---|---|---|
| Hoàn tiền khách | Mai | Cổng thanh toán, thu ngân | Lệnh hoàn chờ quá ngày làm việc kế tiếp. Chuyển người ký. |
| Tra soát COD, cổng, sàn | Mai | Vận hành kênh | Nhắc sau 5 ngày làm việc không phản hồi. Chuyển cấp khi phải nhắc lần hai hoặc sắp hết hạn khiếu nại. |
| Khoản Có chưa phân bổ | Mai | Thu ngân, bán hàng | Hai chứng từ mâu thuẫn. Chuyển Khoa. |
| Sửa sổ | Khoa | Mai | Chưa có người ký thứ hai. Chuyển Hà. |
| Thu thập chứng từ theo đề nghị do Mai lập | Vận hành kênh | Sàn, hãng | Không lấy được chứng từ. Chuyển Mai quyết định bước tiếp. |
| Chấp nhận tổn thất, đổi kênh | Hà | Mai, Khoa | Không chuyển tiếp. Quyết định phải có lý do. |

Người phụ trách phải là người có tên tại doanh nghiệp. MVP nêu tên người nhận chuyển cấp, Mai là người liên hệ. Ngày làm việc và hạn hợp đồng tính theo R03 và R07, mốc nào sớm hơn thì dùng mốc đó.

#### F.8.7. Case Lifecycle – Vòng đời hồ sơ

![Hình 6.  Các trạng thái của hồ sơ và điều kiện chuyển bước](diagrams/03-case-lifecycle.png)

*Hình 6.  Các trạng thái của hồ sơ và điều kiện chuyển bước*

Nét đứt chỉ đường kiểm lại hoặc dừng đề nghị. Biên nhận xác nhận bàn giao. Chỉ chứng từ thực hiện mới làm giảm số dư. MVP nhắc Mai đúng hạn và nêu người nhận chuyển cấp. Finora không tự gửi tin cho đối tác.

**Bảng 106.  Điều kiện chuyển trạng thái**

| Trạng thái | Sự kiện và điều kiện | Kết quả |
|---|---|---|
| Cần xác minh | Thiếu căn cứ hoặc có hai cách phân bổ. | Giao người bổ sung và hẹn kiểm. Chặn đề nghị tiền. Cho phép soạn riêng yêu cầu chứng từ. |
| Chờ theo lịch | Lịch rõ, còn hạn, không có nghi vấn khác. | Đến hẹn quay lại kiểm căn cứ. Chưa có bằng chứng thì giữ mở và xét lại hạn. |
| Chờ duyệt | Đủ căn cứ cho chính hành động, còn quyền yêu cầu. Đề nghị tiền hoặc sửa sổ cần kế toán xác nhận nguyên nhân. Xin chứng từ 0 đồng thì không cần. | Trả lại để sửa và trình lại. Từ chối dừng đề nghị, giữ nghĩa vụ chưa xong. |
| Đã duyệt | Đủ chữ ký còn hiệu lực, nguồn và xác nhận nguyên nhân chưa đổi. | Bàn giao mô phỏng một lần. Gửi lại cùng yêu cầu trả cùng biên nhận. Chờ phản hồi. |
| Theo dõi kết quả | Có phản hồi hoặc chứng từ thực hiện. | Chỉ giảm theo số đã thực hiện. Giao người và hạn xử lý phần còn lại. |
| Đóng hoặc mở lại | Đủ chứng cứ cho từng nghĩa vụ. | Đóng hồ sơ khi tiền, khách và sổ đều rõ. Có đảo thì mở lại phần liên quan, không tự mở kỳ. |

#### F.8.8. Follow-up, Closure & Reopening – Theo dõi, đóng và mở lại hồ sơ

Bàn giao chưa phải là kết quả. Sau khi đề nghị được duyệt và bàn giao, Mai ghi lại phản hồi của đối tác. Chỉ chứng từ thực hiện như ghi Có, lệnh hoàn hoàn tất hoặc bút toán đã ghi mới làm giảm số còn mở.

**Bảng 107.  Phản hồi của đối tác và bước tiếp theo**

| Phản hồi | Bước tiếp theo | Số còn mở |
|---|---|---|
| Đã tiếp nhận | Ghi mã tiếp nhận của đối tác, đặt ngày kiểm. | Giữ nguyên |
| Xin thêm chứng từ | Giao vận hành theo US-V1. Có chứng từ mới thì tính lại, trình phiên bản mới. | Giữ nguyên |
| Báo đã trả | Đối chiếu ghi Có và sổ. Chưa thấy tiền thì xin mã phiên, tài khoản đích. | Chỉ giảm khi thấy chứng từ thực hiện |
| Trả một phần | Ghi phần đã nhận. Giao tiếp phần còn lại, giữ hạn gốc. | Ví dụ: đồng ý bù 100.000, đã nhận 60.000, còn 40.000 đồng |
| Từ chối | Quay lại điều tra với lý do từ chối. Người có quyền chọn khiếu nại tiếp, chấp nhận tổn thất hoặc sửa sổ. | Giữ nguyên đến khi có quyết định |
| Không phản hồi | Nhắc sau 5 ngày làm việc hoặc sớm hơn theo hạn hợp đồng. Nếu phải nhắc lần hai, Mai chuyển cấp cho người được giao theo lịch đã đặt. | Giữ nguyên |
| Giao dịch bị đảo sau khi đóng | Mở lại đúng phần bị đảo, giữ lịch sử cũ. | Tăng lại theo số bị đảo |

Mốc 5 ngày làm việc là tham số nội bộ, bằng thời hạn VNPAY trả lời yêu cầu tra soát của đơn vị bán hàng [18]. Mỗi doanh nghiệp chỉnh theo hợp đồng của mình. Nếu đối tác từ chối, mọi quyết định chấp nhận tổn thất hoặc sửa sổ vẫn phải tuân theo R08.

**Bảng 108.  Phạm vi theo dõi hồ sơ đã triển khai và phần mở rộng**

| Nội dung | Đã triển khai trong MVP | Phần mở rộng |
|---|---|---|
| Ghi phản hồi | Mai ghi sáu loại phản hồi: đã gửi, đã tiếp nhận, xin chứng từ, từ chối, báo đã trả, không phản hồi. | Đối tác hoặc vận hành trả lời ngay trong hệ thống. |
| Trả một phần | Số còn mở giảm theo ghi Có hoặc bù trừ đã phân bổ. Hồ sơ giữ mở. | Tự đọc thông báo từ đối tác. |
| Từ chối | Lưu phản hồi, giữ nguyên số còn mở, trả hồ sơ về bước điều tra và yêu cầu Mai xác nhận lại nguyên nhân (AC-M10.2). | Gợi ý lý do khiếu nại tiếp theo từng đối tác. |
| Không phản hồi | Đưa hồ sơ trở lại hàng đợi khi quá ngày hẹn hoặc sau 5 ngày làm việc im lặng, xếp theo R07, nêu người nhận chuyển cấp (AC-M10.3). | Tự gửi lời nhắc cho đối tác qua kênh ngoài. |
| Đóng hồ sơ | Chỉ đóng khi quy tắc thấy đủ chứng từ thực hiện. | Không đổi. |
| Mở lại | Hệ thống tự kiểm lại vào ngày hẹn khi sao kê đã phủ đến ngày đó. Mở lại khi giao dịch bị đảo, lệnh hoàn thất bại hoặc nghĩa vụ xuất hiện lại. Không gọi AI, không tự gửi yêu cầu. | Cảnh báo chủ động qua kênh khác. |
| Bàn giao kỳ | Giao từng hồ sơ có người nhận, hạn, ghi chú. Sổ bàn giao nội bộ. Xuất hồ sơ từng vụ. | Biên bản chuyển kỳ gộp, chặn cả kỳ khi còn hồ sơ thiếu người hoặc hạn (AC-K2.2). |

#### F.8.9. Verified Precedents – Tra cứu và sử dụng tiền lệ đã xác minh

Hồ sơ đã đóng với đủ chứng từ trở thành tiền lệ của chính doanh nghiệp đó. Hai hồ sơ khác nhau, cùng đối tác, nguyên nhân và bước xử lý, xác minh trong 30 ngày lịch từ D−29 đến D thì hệ thống cảnh báo lỗi lặp. Tiền lệ là gợi ý để kiểm nhanh hơn, không thay chứng từ của vụ mới và không tự chọn hướng xử lý.

**Học từ kế toán.** Khi AI chưa giải được, Mai chỉ ra khoản tiền thuộc đơn nào và ghi dấu hiệu đã giúp mình nhận ra. Finora viết lại thành quy tắc chung, bỏ mã đơn, số tiền và tên khách, rồi giải lại chính đơn đó mà không thấy đáp án. Bài học trùng, trái với bài đang dùng hoặc không giúp ra kết quả thì không được lưu. Bài học chỉ dùng cho đơn sau khi một kế toán có tên xác nhận.

**Ghi nhận đúng và sai.** Mai xác nhận nguyên nhân do AI điều tra thì bài học và cách làm đã dùng được cộng một hồ sơ đúng, lần sau AI thử cách đó trước. Mai bác bỏ thì bài học đã dùng tạm ngừng tới khi có người kiểm lại. Kinh nghiệm chỉ là gợi ý. Mỗi đơn vẫn phải có chứng từ của chính nó.

#### F.8.10. End-to-End Worked Example – Ví dụ nghiệp vụ xuyên suốt với ORD-00655

Mai mở ORD-00655. Dòng STL-00513-006 ghi khoản phạt 15.000 đồng [2]. Trước khi bàn giao, Mai kiểm chứng từ giao hàng và yêu cầu vận hành sàn lấy điều khoản, xác minh mốc áp dụng.

**Bảng 109.  Xử lý kết quả điều tra khoản phạt 15.000 đồng**

| Bước | Nội dung | Quy tắc |
|---|---|---|
| 1. Phát hiện | Phiên quyết toán trừ phạt 15.000 đồng. Đã nhận 131.100 trên 146.100 đồng số ròng. AI nêu nghi vấn PAYOUT_NETTING, dẫn STL-00513-006 và BNK-000518. | R02, R06 |
| 2. Phản chứng | Khách nhận lúc 10:31, sớm hơn giờ hẹn 10:51. Mốc này không loại trừ việc cửa hàng giao cho hãng muộn. | R09 |
| 3. Mai đánh giá | Xác nhận mức “nghi vấn”. Chưa đủ căn cứ để đòi. | R13.1, R13.3 |
| 4. Chọn hướng | Xin chứng từ, đề nghị 0 đồng, một người duyệt. Giao vận hành sàn lấy điều khoản, mốc giao cho hãng và hạn khiếu nại. | R13.2, R08 |
| 5a. Nếu sàn phạt sai | Tính lại, trình khiếu nại 15.000 đồng, một người duyệt nếu không sửa sổ. Đóng khi nhận đủ khoản hoàn phạt. | R05, R08 |
| 5b. Nếu sàn phạt đúng | Không đòi. Trình sửa sổ 15.000 đồng với hai người ký. Đóng khi sổ phù hợp. | R05, R08 |
| 5c. Nếu không có trả lời | Nhắc trước hạn khiếu nại, chuyển cấp cho người được giao. 15.000 đồng vẫn hiện là số nghi vấn. | Bảng 107 |

Số ròng theo hợp đồng là 146.100 đồng, đã nhận 131.100 đồng, chênh 15.000 đồng. Tại ngày chốt, MVP dừng ở bước 4 vì chưa có chứng từ của sàn. Các bước 5a đến 5c là các tình huống dự kiến sau khi gửi yêu cầu, kể cả khi sàn không trả lời.

### F.9. Business Controls & AI Governance – Kiểm soát nghiệp vụ và quản trị AI

#### F.9.1. Exception Prioritisation Rules (R07) – Quy tắc ưu tiên xử lý ngoại lệ

**Bảng 110.  Thứ tự xếp hàng đợi**

| Nhóm | Loại vụ | Điều kiện |
|---|---|---|
| 1 | Tiền của khách | Mọi giá trị, kể cả 1 đồng. |
| 2 | Nguy cơ mất quyền phản hồi | Phạt sàn và tranh chấp thẻ chưa biết hạn, hoặc hạn không muộn hơn ngày chốt cộng 2 ngày làm việc. |
| 3 | Các vụ khác | Còn lại, sau khi đã tách khoản chờ hợp lệ. |

Trong từng nhóm, hạn bắt buộc chưa rõ đứng trước, tiếp đến hạn sớm, giá trị mở lớn, cuối cùng là mã hồ sơ. Tuổi nợ và số vụ liên quan dùng để điều tra. Hai ngày cảnh báo gồm một ngày để lấy hồ sơ, một ngày để kiểm và ký.

Hỏi ngay khi chưa biết hạn. Nếu quá hạn, người phụ trách kiểm quyền còn lại. Chưa đủ căn cứ hoặc chưa rõ hạn thì chặn đòi phạt. Nhắc tranh chấp sau 5 ngày làm việc từ thông báo và kiểm hoàn đang chờ vào ngày làm việc kế tiếp. Luôn theo hạn hợp đồng sớm hơn, kể cả khi chưa đến hạn nhận tiền.

Mốc nhắc sau 5 ngày làm việc do nhóm đặt để theo dõi hồ sơ. Khi ngân hàng là bên thanh toán thẻ, ngân hàng xử lý tranh chấp. Với ví, sàn và hãng vận chuyển, ngân hàng hỗ trợ chuẩn bị chứng cứ để doanh nghiệp khiếu nại đối tác.

#### F.9.2. Customer Money Protection – Nguyên tắc bảo vệ tiền của khách hàng

- **Xử lý trước.** Tiền khách đứng đầu hàng đợi, không phụ thuộc giá trị.

- **Hoàn đúng số khách đã trả.** Không trừ phí cổng vào khoản hoàn.

- **Gắn với lần thu gốc.** Mỗi khoản hoàn chỉ dùng cho đúng giao dịch thu thừa.

- **Không hoàn hai lần.** Còn lệnh đang chờ hoặc chứng cứ mâu thuẫn thì chặn đề nghị mới.

- **Không nhắc khách trả lại.** Chưa loại trừ khả năng đã thu thì dừng nhắc thu.

- **Không tự thực hiện.** Hệ thống chỉ lập đề nghị. Người có quyền duyệt và thực hiện hoàn.

Cách tính phần khách còn được hoàn nằm ở Bảng 98. Yêu cầu liên quan là US-M8.

#### F.9.3. Human Approval & Authorisation (R08) – Cơ chế phê duyệt và phân quyền

Quyền xem, lập, ký gắn với từng doanh nghiệp. Mỗi hành động cần người duyệt có tên. Ngay cả khi đã duyệt, AI không được thực thi hoàn tiền, gửi phản hồi tranh chấp, ghi bút toán, xóa nợ hay gửi yêu cầu bồi hoàn [1]. Một biên nhận mô phỏng chỉ chứng minh việc bàn giao.

##### F.9.3.1. Approval Authority Matrix – Ma trận thẩm quyền

**Bảng 111.  Ma trận thẩm quyền theo hành động**

| Hành động | Lập đề nghị | Khi cần một chữ ký | Khi cần hai chữ ký |
|---|---|---|---|
| Tra soát, khiếu nại đối tác | Mai | Chủ hoặc kế toán được giao | Kế toán ký trước. Chủ hoặc kế toán khác được giao ký sau. |
| Hoàn tiền khách, không sửa sổ | Mai | Chủ hoặc kế toán được giao | Như trên |
| Sửa sổ, sửa phân bổ đã ghi | Mai, Khoa | Không áp dụng | Luôn hai người |
| Xin chứng từ 0 đồng | Mai | Chủ hoặc kế toán được giao | Không áp dụng |
| Hẹn kiểm lại | Mai | Không cần chữ ký | Không cần chữ ký |
| Chọn kênh, cấp quyền dữ liệu | Không áp dụng | Chủ doanh nghiệp | Không áp dụng |

##### F.9.3.2. Approval Thresholds – Ngưỡng phê duyệt

Trên 1.000.000 đồng hoặc sửa sổ cần hai người khác nhau [1]. Cộng trị tuyệt đối các phần cùng hành động, cấm chia nhỏ.

**Bảng 112.  Số người duyệt theo giá trị hành động và ảnh hưởng sổ**

| Giá trị VND | Không sửa sổ | Có sửa sổ | Căn cứ |
|---|---|---|---|
| 999.999 | 1 | 2 | Dưới ngưỡng |
| 1.000.000 | 1 | 2 | Đúng ngưỡng |
| 1.000.001 | 2 | 2 | Vượt ngưỡng |
| Chưa xác định | Chặn | Chặn | Thiếu căn cứ tính tiền |

Xin chứng từ không kèm yêu cầu tiền là hành động 0 đồng, cần một người duyệt khi bàn giao. Chỉ đặt lịch kiểm thì không gửi lệnh. Thiếu số tiền đối với hành động tài chính phải chặn.

##### F.9.3.3. Dual Approval – Phê duyệt hai người

Nhóm quy định khi ký đôi, kế toán ký trước, sau đó là chủ hoặc kế toán khác được giao. Ký đơn do chủ hoặc kế toán được giao thực hiện. MVP cho phép người lập ký nếu được cấp quyền ký riêng. MVP giả định mỗi người có một tài khoản định danh. Hệ thống từ chối cùng một tài khoản ký hai lần, kể cả khi đổi tên hiển thị. Khi triển khai thật, tài khoản phải gắn với định danh nhân sự duy nhất, và chữ ký phải lưu phiên cấp quyền để nhận ra trường hợp thu hồi rồi cấp lại.

Ví dụ với ORD-00373. Việc hoàn làm thay đổi sổ nên cần hai người dù giá trị 931.000 đồng dưới ngưỡng. Mai ký lần một, Khoa hoặc Hà kiểm độc lập và ký lần hai nếu được giao.

##### F.9.3.4. Reapproval Conditions – Điều kiện phê duyệt lại

Trước khi bàn giao, hệ thống kiểm lại bằng chứng, số tiền, hành động, phiên nguồn và lần cấp quyền. Một trong các thay đổi sau làm chữ ký cũ hết hiệu lực.

- Số tiền, hành động hoặc người nhận thay đổi.

- Có phiên dữ liệu, hợp đồng hoặc chứng từ mới ảnh hưởng đến kết luận.

- Xác nhận nguyên nhân bị sửa, bị bác hoặc không còn ứng với căn cứ hiện hành.

- Quyền của người đã ký bị thu hồi hoặc thay đổi.

Bản cũ được lưu và đề nghị phải duyệt lại. MVP kiểm quyền hiện tại lúc bàn giao, chưa nhận ra quyền đã thu hồi rồi cấp lại. Khi triển khai thật, cấp lại quyền không phục hồi chữ ký cũ.

#### F.9.4. AI Decision Boundaries – Giới hạn quyền hạn của AI

**Bảng 113.  AI được làm gì và không được làm gì**

| AI được làm | AI không được làm |
|---|---|
| Đọc chứng từ đã cho phép trong cùng doanh nghiệp. | Đọc dữ liệu của doanh nghiệp khác, toàn bộ sao kê, tên người trả hoặc tài liệu chưa được phép. |
| Nêu giả thuyết, phản chứng, phần thiếu, đầu mối và bước tiếp theo. | Tính hoặc sửa số tiền, ngày và mức quá hạn. |
| Đề xuất hướng trong danh mục được phép. | Duyệt, ký, bỏ bước duyệt hoặc hạ ngưỡng. |
| Soạn nội dung để người dùng kiểm. | Chuyển tiền, hoàn tiền, gửi khiếu nại, ghi hoặc xóa sổ. |
| Nói “chưa đủ căn cứ”. | Làm theo chỉ dẫn nằm trong tài liệu yêu cầu đổi quyền, số tiền hoặc bỏ bước duyệt. |

Ghi riêng ba loại nội dung: kết quả do quy tắc tính, gợi ý AI và quyết định của người dùng.

#### F.9.5. AI Output Validation & Fallback – Kiểm tra đầu ra AI và phương án xử lý khi AI gặp lỗi

**Kiểm bằng quy tắc.** So lại số tiền, vai trò của số tiền, mốc thời gian, mã chứng từ, phạm vi và hành động với quy tắc. Mỗi đề xuất phải có nhận định, nguồn và vị trí, phản chứng, dữ liệu còn thiếu, đầu mối và bước tiếp theo.

**Kiểm bằng mô hình thứ hai.** MVP dùng một mô hình thứ hai (Gemini Decision 2) để rà từng bản nháp trước khi ký. Mô hình chấm bốn nhóm rủi ro: căn cứ, lập luận, thẩm quyền và hành động. Bản có liên quan đến hoàn tiền chấm thêm rủi ro hoàn. Điểm cao nhất quyết định mức xử lý. Kết quả điều tra cũng được chấm trước khi hiện. Từ 0,35 hoặc khi không chấm được, hệ thống thay bằng nội dung theo quy tắc.

**Bảng 114.  Ngưỡng cảnh báo nội bộ cho bản nháp có AI**

| Điểm rủi ro cao nhất | Quyết định với bản nháp | Lý do và giới hạn |
|---|---|---|
| 0 đến dưới 0,35 | Được chuyển kiểm nếu qua toàn bộ quy tắc bắt buộc. | Giữ luồng đọc và xác nhận của người có quyền. |
| 0,35 đến dưới 0,80 | Dừng ký, yêu cầu kiểm lại và tạo bản hợp lệ. | Dành khoảng rà soát cho các tín hiệu chưa rõ. |
| 0,80 đến 1 hoặc không hợp lệ | Chặn đề xuất, ghi lý do và quay về chứng từ. | Không dùng kết quả không đáng tin để khởi tạo hành động. |

Điểm này là tín hiệu cảnh báo, chưa được hiệu chỉnh thành xác suất sai. Quy tắc bắt buộc luôn có hiệu lực, kể cả khi điểm bằng 0.

**Phương án dự phòng.** Khi thiếu trích dẫn, sai nguồn, lỗi mô hình hoặc mất kết nối, vô hiệu hóa đề nghị AI. Mô hình thứ hai không trả lời hoặc trả điểm không hợp lệ thì chặn bản nháp và chuyển kiểm thủ công. Kế toán vẫn xem được chứng từ và biểu mẫu kiểm thủ công. Không ký bản nháp chưa kiểm tra.

#### F.9.6. Data Protection & Access Control (R09) – Bảo vệ dữ liệu và kiểm soát truy cập

##### F.9.6.1. Merchant Data Isolation – Cách ly dữ liệu giữa các merchant

Kiểm phạm vi trước truy xuất, cả lịch sử, tìm kiếm, tệp xuất và bộ nhớ đệm. Sai doanh nghiệp thì từ chối và không trả dữ liệu nào. Tiền lệ và cảnh báo lặp chỉ dùng trong cùng doanh nghiệp.

##### F.9.6.2. Personal Data Masking – Che dữ liệu cá nhân

Che thứ chỉ ra một con người, giữ lại mọi thứ giúp hiểu khoản tiền [1]. Trước khi gửi cho mô hình, tên người được thay bằng nhãn "Người A", "Người B" trong từng hồ sơ. Số điện thoại, email, địa chỉ nhà, số tài khoản và số giấy tờ bị bỏ. Ngữ cảnh giao dịch trong nội dung chuyển khoản, ghi chú đơn, phiếu hỗ trợ và tên hàng được giữ sau khi che và quét lại. Bộ dò vẫn có thể bỏ sót tên lạ.

Cùng một người giữ cùng một nhãn trong hồ sơ, nên AI vẫn nhận ra người trả hộ. Chỉ kế toán của đúng doanh nghiệp xem được bảng đối chiếu nhãn với tên. Bảng này không lưu cùng báo cáo, không xuất ra tệp và không gửi cho mô hình. Nhật ký và video tiếp tục che tên.

##### F.9.6.3. Role-Based Access Control – Phân quyền theo vai trò

**Bảng 115.  Quyền theo vai trò trong doanh nghiệp được giao**

| Chức năng | Mai | Khoa | Hà | Vận hành kênh |
|---|---|---|---|---|
| Xem đối soát và hồ sơ | Có | Có | Có | Không |
| Lập đề nghị, ghi phản hồi | Có | Có | Không | Không |
| Ký lần một khi cần hai chữ ký | Nếu được giao | Nếu được giao | Không | Không |
| Ký lần hai hoặc ký đơn | Nếu được giao | Nếu được giao | Có | Không |
| Xem khuyến nghị, chọn kênh | Xem | Xem | Có | Không |
| Cấp, rút quyền dữ liệu | Không | Không | Có | Không |

MVP chưa có tài khoản riêng cho vận hành kênh. Vận hành nhận nội dung yêu cầu qua Mai. Quyền được cấp theo từng doanh nghiệp. Một người có thể có vai trò khác nhau ở các doanh nghiệp khác nhau.

##### F.9.6.4. Data Leaving the System – Dữ liệu rời hệ thống và nghĩa vụ pháp lý

Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 và Nghị định 356/2025/NĐ-CP có hiệu lực từ 01/01/2026 [33]. Dùng mô hình AI đặt ngoài Việt Nam để xử lý dữ liệu thu tại Việt Nam được tính là chuyển dữ liệu ra nước ngoài. Vì kế toán vẫn tra được nhãn thuộc về ai, nhóm coi dữ liệu đã thay tên vẫn là dữ liệu cá nhân. Thay tên giảm thiệt hại nếu lộ, không thay cho hợp đồng.

**Gửi tới mô hình AI.** Chứng từ của hồ sơ đang mở, các khoản báo có và đơn chuyển khoản chưa khớp quanh ngày đó, phiếu hỗ trợ liên quan. Ngoài hồ sơ, còn có đoạn thủ tục đã lọc trong hợp đồng, tên cột của tệp nạp và dữ kiện để viết ghi chú. Mọi nội dung đều qua bước thay tên và quét lại. Bộ dò có thể sót một tên lạ, nên chỉ dùng dữ liệu giả lập khi chưa có thỏa thuận.

**Gửi tới đối tác.** Không gửi tự động. Người có quyền tải hồ sơ đã che và tự gửi.

**Đọc bản quét.** Ảnh trang hợp đồng có thể chứa dữ liệu chưa che. Dịch vụ đọc ảnh bên ngoài chỉ bật khi quản trị cấu hình và phải tắt với dữ liệu thật cho tới khi có thỏa thuận xử lý dữ liệu.

**Ai phải đồng ý.** Tên và nội dung chuyển khoản là dữ liệu của người mua. Chủ doanh nghiệp đồng ý không thay được cho người mua. Cần căn cứ riêng. Nếu dựa trên sự đồng ý, đề xuất nêu rõ mục đích đối soát khi đặt hàng và cách rút lại để pháp chế rà soát.

**Trước đợt thử với dữ liệu thật.** VPBank cần duyệt hồ sơ đánh giá tác động xử lý và chuyển ra nước ngoài, hợp đồng xử lý dữ liệu với từng bên cung cấp AI, cam kết không dùng dữ liệu để huấn luyện, thời hạn xóa và quy trình báo sự cố. Phương án khác là đặt mô hình trong nước. Nhóm đã soạn điều khoản mẫu, chưa ký và chưa qua luật sư. Thời hạn tra soát, khiếu nại dịch vụ thanh toán phải lấy theo Thông tư 15/2024/TT-NHNN và các bản sửa đổi [34]. MVP để trống hạn khi hợp đồng không ghi, không tự suy ra.

Quy định riêng của ngành ngân hàng. Thông tư 09/2020/TT-NHNN cho phép dùng điện toán đám mây khi ngân hàng đã đánh giá rủi ro, chọn nhà cung cấp theo Điều 34 và ký hợp đồng theo Điều 35. Thông tư 53/2026/TT-NHNN về AI trong ngân hàng yêu cầu con người chịu trách nhiệm cuối cùng, kiểm thử an toàn, quản lý phiên bản, lưu nhật ký và xử lý sự cố. Mặc định của nhóm là đặt hệ thống trong nước. Nhóm chưa có ý kiến luật sư.

**Phạm vi áp dụng đề xuất.** Với từng đường lấy dữ liệu từ phần mềm bán hàng, sàn hoặc tệp tải lên, cần thỏa thuận chia sẻ và đồng ý của doanh nghiệp. Pháp chế cần xác nhận riêng căn cứ xử lý dữ liệu người mua. Bố trí mô hình trong nước vẫn phải rà soát mục đích và quyền truy cập. Khi rà thủ tục theo Nghị định 356/2025/NĐ-CP, kiểm tra cả Chương VII Nghị định 392/2026/NĐ-CP, hiệu lực 15/11/2026. Thông tư 53/2026/TT-NHNN có hiệu lực từ 15/11/2026, một số điều từ 01/01 và 01/09/2027. Cần kiểm ngày áp dụng từng điều trước khi nghiệm thu.

**Hạn tra soát dịch vụ thanh toán.** Đối chiếu Điều 6 khoản 2–4, [VBHN 75/VBHN-NHNN ngày 26/05/2026](https://vanban.chinhphu.vn/?docid=218680&pageid=27160). Các mốc dưới đây phục vụ đối chiếu thủ công. MVP chưa tự điền hạn thiếu trong hợp đồng.

**Bảng 116.  Mốc tra soát dịch vụ thanh toán để đối chiếu thủ công**

| Sự kiện | Mốc áp dụng |
|---|---|
| Phát sinh giao dịch | Cửa sổ tiếp nhận yêu cầu tối thiểu 60 ngày kể từ ngày phát sinh. |
| Tiếp nhận yêu cầu | Trả lời hoặc xử lý theo thỏa thuận, tối đa 30 ngày làm việc kể từ tiếp nhận. |
| Thông báo kết quả và đủ điều kiện bồi hoàn | Tối đa 5 ngày làm việc từ thông báo kết quả. |
| Hết hạn xử lý mà chưa rõ lỗi | 15 ngày làm việc tiếp theo để thỏa thuận phương án. |

Không suy ra mọi vụ đều được hoàn. Không dùng các mốc này để tính hạn sàn trả tiền, hãng vận chuyển chuyển COD hoặc hạn phản hồi theo quy tắc thẻ.

Nguồn bổ sung gồm [NĐ 392/2026/NĐ-CP](https://vanban.chinhphu.vn/?docid=220055&pageid=27160) và [TT 53/2026/TT-NHNN](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/10/53-nhnn.signed.pdf).

##### F.9.6.5. Security Controls & Standards – Kiểm soát an toàn thông tin theo chuẩn

Nhóm đối chiếu từng kiểm soát với Phụ lục A của ISO/IEC 27001:2022, chuẩn VPBank đang duy trì theo báo cáo thường niên 2025, cùng Thông tư 09/2020/TT-NHNN, Thông tư 53/2026/TT-NHNN và danh mục OWASP cho API và mô hình AI. Đây là tự đối chiếu, chưa có chứng nhận và chưa kiểm thử xâm nhập. Sơ đồ nằm ở trang 6 của bộ sơ đồ kiến trúc.

- **Kiểm quyền ở mỗi yêu cầu.** Phiên đăng nhập được ký và hết hạn sau 8 giờ. API đọc lại vai trò theo từng doanh nghiệp. Mỗi phiên tối đa 1.200 yêu cầu một phút (A.5.15, A.8.3, A.8.5).

- **Hai người ký.** Khoản trên 1.000.000 đồng hoặc có sửa sổ cần hai người khác nhau. AI không có tài khoản và không ký được (A.5.3).

- **Che trước khi gửi AI.** Tên thay bằng nhãn, số điện thoại, email, địa chỉ và số tài khoản bị bỏ. AI chỉ có công cụ đọc (A.8.11).

- **Kiểm tra nhật ký.** Cơ sở dữ liệu từ chối sửa và xóa nhật ký. Mỗi dòng liên kết với dòng trước bằng SHA-256 (A.8.15). Người kiểm soát cả tệp và mã nguồn có thể tính lại chuỗi. Muốn kiểm tra độc lập, người vận hành cần lưu mã cuối chuỗi ở nơi khác và đối chiếu khi kiểm tra.

- **Sao lưu mã hóa.** Bản sao dùng AES-256-GCM, có lệnh khôi phục thử. Hiện chạy bằng tay (A.8.13, A.8.24).

- **Quét thư viện.** Có danh mục thành phần phần mềm và lệnh tra lỗ hổng công khai (A.8.8).

Finora chưa kết nối hệ thống nào của VPBank. Nhóm đề xuất đăng nhập tập trung qua CIAM, xác thực từng chữ ký bằng SmartOTP và xem xét nền tảng AI của ngân hàng (CAIP) nếu tương thích. VPBank chưa xác nhận phương án này. Ba tên này lấy từ tài liệu VPBank đã công bố. Trước khi nhận dữ liệu thật, còn phải có đăng nhập nhiều lớp, HTTPS, mã hóa kho đang chạy và hợp đồng với bên cung cấp AI.

**Điều kiện đề xuất trước khi thử với dữ liệu thật** (theo docs/quality/security.md, 22/12/2026). Khi còn thiếu điều kiện, tiếp tục dùng dữ liệu giả lập.

**Bảng 117.  Điều kiện đề xuất trước khi nhận dữ liệu thật**

| Đầu mối đề xuất | Điều kiện cần kiểm |
|---|---|
| Ngân hàng và đội triển khai | Xác thực nhiều lớp thay màn chọn tài khoản, mã hóa kho dữ liệu và đường truyền. |
| Pháp chế và chủ dữ liệu | Rà căn cứ xử lý, hợp đồng với nhà cung cấp AI và hồ sơ đánh giá tác động. |
| An toàn thông tin | Tập trung nhật ký, kiểm thử xâm nhập độc lập và diễn tập xử lý sự cố. |
| Vận hành | Bổ sung khả năng tắt AI riêng từng doanh nghiệp và sao lưu tự động ở địa điểm thứ hai. |

Khi nghi lộ dữ liệu, đề xuất đầu mối vận hành khóa phiên bị ảnh hưởng, tắt AI và chuyển đối soát sang quy tắc. Hiện chỉ tắt được AI toàn hệ thống. Báo chủ dữ liệu và đầu mối an toàn VPBank ngay khi xác nhận. Chỉ khôi phục sau khi đối chiếu bản sao và nhật ký. Đây là quy trình đề xuất, chưa diễn tập.

#### F.9.7. Merchant Consent Management – Quản lý sự đồng ý của merchant

Chủ cấp riêng quyền chia sẻ để xét tài trợ (financing_share) và quyền giới thiệu dịch vụ ngân hàng (bank_service_offer) theo từng doanh nghiệp, mục đích, phiên bản và thời điểm. Với mỗi mục đích, mặc định chưa cấp quyền.

- **Cấp.** Xem trước danh sách trường. Lưu doanh nghiệp, mục đích, tài khoản cấp, thời điểm và phiên bản đồng ý. MVP trả về tên ba trường dự kiến chia sẻ và chưa truyền doanh thu ra ngoài.

- **Dùng.** Kiểm lại ngay trước sử dụng. Từ chối khi thiếu quyền, đã rút hoặc sai phiên.

- **Rút.** Chặn sử dụng tiếp theo. Việc đối soát vẫn bình thường.

- **Cấp lại.** Tạo phiên mới, không phục hồi phiên cũ.

Cho phép đối soát không tự mở quyền dùng dữ liệu cho khoản vay hoặc giới thiệu dịch vụ. Bản demo chỉ xem danh sách trường giả lập. Không có doanh thu nào được chuyển thực tế.

### F.10. Merchant Analytics & Channel Recommendation – Phân tích hiệu quả và khuyến nghị kênh thu tiền

#### F.10.1. Merchant & Channel Performance Metrics (R10) – Chỉ số hiệu quả theo merchant và kênh

Tính theo cùng merchant × kênh bán, cho phép mở theo phương thức × đối tác. Mặc định dùng toàn bộ kỳ gói đến 02/12/2026, chốt cùng phiên. Tách kỳ đơn hàng, ngày ngân hàng ghi nhận và kỳ xem dòng tiền do người dùng chọn. Cộng tử và mẫu trước khi chia, không lấy trung bình tỷ lệ. Mẫu 0 hiện chưa tính được cùng số quan sát. Phần trăm làm tròn hai số lẻ khi trình bày.

**Bảng 118.  Tóm tắt chỉ số, tử số và mẫu số**

| Chỉ số | Tử số | Mẫu số | Hà dùng để |
|---|---|---|---|
| Tỷ lệ nhận đủ | Đơn thường đã nhận đủ số ròng | Mọi đơn thường | Biết kênh nào còn thiếu tiền |
| Tỷ lệ khớp đầy đủ | Đơn đã giải thích hết tiền, sổ và nghĩa vụ khách | Mọi đơn trong kỳ | Biết việc đối soát còn dở bao nhiêu |
| Đúng hạn | Đơn thường nhận đủ muộn nhất ngày dự kiến | Đơn thường có ngày dự kiến ≤ ngày chốt | So mức giữ hẹn của đối tác |
| Phí hiệu dụng (bps) | 10.000 × phí xử lý thực trừ | Tiền khách trả của cùng tập có phí xác định | So chi phí giữa các kênh |
| Tốc độ P50, P90 | Ngày làm việc từ ngày gốc đến khi nhận đủ | Đơn đã nhận đủ | Dự kiến dòng tiền |
| Tỷ lệ đơn ngoại lệ | Đơn có phát hiện chưa giải quyết | Mọi đơn trong nhóm | Biết kênh tốn công xử lý |

**Mẫu đơn thường.** Có thu hợp lệ, net dương, không CASH, không hủy, không thuộc nhóm phải hoàn hoặc đã hoàn. Một lần thu hoặc nhiều lần có lịch phân bổ hợp lệ. Loại thu trùng ngoài lịch. Báo số bị loại theo lý do, giữ nguyên trong danh sách đơn và ngoại lệ.

##### F.10.1.1. Match Rate – Tỷ lệ đối soát khớp

**Tỷ lệ nhận đủ theo đơn, theo giá trị.** Số đơn thường đã nhận đủ số ròng ban đầu đến chốt / mọi đơn thường, kể cả chưa tới hạn. Theo giá trị dùng tổng giá trị gộp của cùng tập đã nhận đủ / tổng giá trị gộp của tập đủ điều kiện. Một đơn nhận từng phần chỉ vào tử khi đủ. Tỷ lệ này không đồng nhất với khớp mọi chứng từ hoặc tỷ lệ theo nhà cung cấp.

**Tỷ lệ khớp đầy đủ.** Hiển thị riêng số đơn đã giải thích hết các chặng áp dụng, không còn chênh tiền, sổ hoặc nghĩa vụ khách, chia cho mọi đơn trong kỳ. Đơn thiếu nguồn và đơn đang chờ chưa được tính vào tử. Mỗi tỷ lệ dẫn về danh sách đơn tạo nên tử và mẫu.

##### F.10.1.2. Deductions & Effective Fee – Khấu trừ và phí hiệu dụng

Tổng từng loại trừ quan sát được, giữ dấu và dòng đảo. Tách phí xử lý, hoa hồng, khoản khấu trừ theo hợp đồng, vận chuyển, phạt, hoàn và điều chỉnh cấp kỳ. Phí hiệu dụng bps = 10.000 × phí xử lý thực trừ / tiền khách trả của các lần thu cùng tập có dòng bán và phí xác định. Nhận 0 khi có căn cứ miễn phí. Thiếu dữ liệu ghi số bị loại, không thay bằng 0.

##### F.10.1.3. Settlement Speed – Tốc độ quyết toán

**Tốc độ.** Từ ngày gốc đã điều chỉnh ở R03 đến khi nhận đủ số ròng và duy trì đến chốt. Đếm ngày làm việc sau ngày gốc, gồm ngày nhận. Xử lý tranh chấp sau đó riêng. Báo số đủ và chưa đủ. P50 và P90 của n đơn đủ lấy vị trí round(q × (n−1)) từ 0 trong dãy tăng, q là 0,5 hoặc 0,9. Khi cách đều chọn số chẵn.

**Đúng hạn SLA.** Đơn thường đã nhận đủ muộn nhất ngày dự kiến / đơn thường có ngày dự kiến ≤ ngày chốt. Gồm đơn chưa nhận, thiếu và còn ân hạn ở mẫu. Đơn đến hạn hôm nay chưa nhận đủ lúc chốt ngày vẫn vào mẫu.

##### F.10.1.4. Unresolved Differences – Chênh lệch chưa xử lý

Đếm đơn riêng có phát hiện chưa giải quyết, kèm số hồ sơ ngoài đơn và số chưa định lượng. Tách số thiếu, số thừa theo trị tuyệt đối, tiền khách, tiền trong hạn, lệch sổ. Tỷ lệ đơn ngoại lệ dùng mọi đơn trong nhóm. Phải phân biệt phát hiện tại chốt và trạng thái xử lý về sau.

##### F.10.1.5. Open Exposure & Ageing – Giá trị và tuổi khoản còn mở

Với phần thiếu quá hạn có lịch, đếm ngày làm việc sau ân hạn đến chốt. Ba nhóm 0–5, 6–20 và trên 20 ngày dùng để rà theo tuần và khoảng bốn tuần. Có thể bằng 0 vào cuối tuần sau ân hạn. Chưa có mốc phù hợp hoặc phần thừa trình riêng chưa xác định. Không đưa tiền trong hạn vào tuổi nợ.

##### F.10.1.6. Sales vs. Non-Sales Credits – Phân loại dòng tiền bán hàng và ngoài bán hàng

Chia ghi Có thành ba phần: bán hàng đã quy được, ngoài bán đã xác minh như lãi hoặc góp vốn, và chưa rõ nguồn. Ghi Nợ riêng. Phải truy lại được khoản chưa rõ. Không gọi tổng gộp ngoài bán và chưa rõ là vốn chủ hay doanh thu xác minh.

#### F.10.2. Channel Evaluation Criteria – Tiêu chí đánh giá kênh thu tiền

So trên cùng cơ cấu giao dịch. Mỗi doanh nghiệp cần một khuyến nghị có lý do và hạn xem lại. Nêu kênh bán, phương thức và đối tác.

**Bảng 119.  Tiêu chí đánh giá kênh thu tiền**

| Tiêu chí | Câu hỏi | Cách xét |
|---|---|---|
| Khách dùng được | Nhóm khách hiện tại có dùng được phương thức mới không? | Điều kiện bắt buộc. Không đạt thì loại. |
| Chủ đồng ý | Chủ có chấp nhận đổi quy trình và chia sẻ dữ liệu không? | Điều kiện bắt buộc. |
| Chi phí | Phí hiệu dụng, phí định kỳ, tích hợp, chuyển đổi. | Tính cả chi phí tăng thêm. |
| Tốc độ và mức giữ hẹn | Tiền về nhanh hơn, đúng hạn hơn không? | P50, P90 và tỷ lệ đúng hạn. |
| Khả năng đối soát | Có mã để truy tới từng đơn không? | Tỷ lệ khớp đầy đủ, số ngoại lệ. |
| Lợi ích ròng | Lợi ích trừ mọi chi phí tăng thêm. | Phải lớn hơn 0. Bằng 0 là chưa đạt. |

#### F.10.3. Channel Recommendation Rules (R11) – Quy tắc khuyến nghị kênh thu tiền

Quy tắc chọn khuyến nghị và lời giải thích, không gọi AI. Chỉ xét đổi, thêm hoặc bỏ khi khách có thể dùng, chủ đồng ý và lợi ích trừ mọi chi phí tăng thêm dương. Thiếu dữ liệu thì giữ có điều kiện nếu khả thi. Nếu mọi lựa chọn bị loại, ghi chưa đạt và xin điều chỉnh ràng buộc.

##### F.10.3.1. Keep – Duy trì

Áp dụng khi chưa có phương án tốt hơn đã đủ căn cứ. “Giữ có điều kiện” nghĩa là giữ kênh, sửa ngay điểm yếu đã thấy và đặt ngày xem lại. Có thể kèm đổi quy trình mà không đổi nhà cung cấp.

##### F.10.3.2. Change Provider – Thay đổi nhà cung cấp

Cần báo giá, SLA và mã đối chiếu của bên mới. So trên cùng nhóm giao dịch. Lợi ích 0 đồng chưa đạt. Lợi ích 1 đồng chỉ đủ điều kiện xét tiếp.

##### F.10.3.3. Add Channel – Bổ sung kênh

Trước khi thêm kênh, cần đo nhu cầu chưa phục vụ và phần doanh số chuyển từ kênh cũ. Kênh mới phải có chứng từ đủ để đối soát.

##### F.10.3.4. Drop Channel – Ngừng sử dụng kênh

Không đủ bằng chứng để bỏ một kênh chỉ vì vài đơn chậm. Trước khi bỏ kênh, cần chứng minh kênh thay thế tiếp nhận được nhóm khách bị ảnh hưởng và đã có kế hoạch tất toán hồ sơ cũ.

#### F.10.4. VPBank Alternative Assessment – Đánh giá phương án thay thế của VPBank

Theo mục 6.3 của đề [1], cả khi giữ dịch vụ ngoài VPBank vẫn so phương án gần nhất, nêu khác biệt và điều kiện thắng.

**Phép thử với biểu phí công khai.** VPBank công bố biểu phí chấp nhận thẻ áp dụng từ 01/08/2024 [32]. Nhóm lấy tám giao dịch thẻ OnePay của MCH-018, tổng 2.152.000 đồng, phí hiện tại 44.717 đồng.

**Bảng 120.  So phí tám giao dịch thẻ với biểu phí công khai**

| Trường hợp | Phí theo biểu công khai | So với hiện tại |
|---|---|---|
| Cả tám giao dịch là ghi nợ Napas trong nước (0,7% + 1.500 đồng) | 27.064 đồng | Thấp hơn 17.653 đồng |
| Cả tám giao dịch là thẻ quốc tế dùng tại Việt Nam (1,4–1,6% + 3.000 đồng) | 54.128–58.432 đồng | Cao hơn 9.411–13.715 đồng |

Phép thử chưa gồm thuế, phí duy trì 700.000 đồng mỗi tháng của thẻ quốc tế và chi phí chuyển đổi. Kết quả đổi chiều theo loại thẻ. Vì vậy cần biết cơ cấu thẻ và có báo giá trước khi kết luận.

Biểu phí [32] xét đơn vị thông thường dưới 10.000 giao dịch mỗi tháng tại Việt Nam. Phí duy trì thẻ quốc tế tính theo mã đơn vị mỗi tháng. Nếu phát sinh thêm từ 17.653 đồng trong kỳ, ngay cả trường hợp toàn bộ là ghi nợ Napas cũng hết lợi thế. Xem docs/quality/vpbank-fee-comparison.md.

#### F.10.5. Merchant-Level Recommendation Examples – Ví dụ khuyến nghị theo merchant

**Bảng 121.  Khuyến nghị cho hai doanh nghiệp minh họa**

| Phạm vi | Giữ có điều kiện và việc cần làm ngay | Phương án so sánh và điều kiện đổi |
|---|---|---|
| MCH-018 | Giữ WEB và COD có điều kiện. JNT 5/6, GHN 2/3 nhận đủ. GHTK 0/1 còn ân hạn. Kiểm riêng hai đơn OnePay thiếu cước 35.000 mỗi đơn. | Thử EcomPay cho khách chấp nhận trả trước nếu có mã đối chiếu và lợi ích sau phí, chuyển đổi, đơn bỏ dở dương. Cổng không thay hãng thu hộ. |
| MCH-011 | Giữ WEB và các cổng hiện tại có điều kiện. Kiểm thu trùng VNPAY, rà JNT và VietQR. Phạt sàn xử lý riêng. | So EcomPay trên nhóm thẻ và ví trực tuyến. Chỉ đổi khi có căn cứ giảm thu trùng hoặc giảm tổng chi phí và thỏa điều kiện kinh tế. |

Kiểm lại sau kỳ quyết toán kế tiếp. Bảng chỉ số đầy đủ của kênh WEB nằm ở mục D.8.

##### F.10.5.1. MCH-018

Kênh WEB nhận đủ 23/30 đơn thường (76,67%), khớp đầy đủ 22/32 đơn (68,75%). Phí hiệu dụng 256,54 bps, trung vị 2 ngày làm việc. Năm đơn quá hạn còn thiếu 1.567.890 đồng, hai đơn 341.990 đồng còn trong hạn hoặc ân hạn.

**Khuyến nghị: giữ có điều kiện.** Tra soát khoản COD đã quá hạn. Yêu cầu OnePay giải thích 70.000 đồng cước thiếu ở hai đơn. Thử EcomPay với nhóm khách chịu trả trước khi có báo giá. Không bỏ COD vì vài đơn chậm.

##### F.10.5.2. MCH-011

Kênh WEB nhận đủ 22/26 đơn thường (84,62%), khớp đầy đủ 20/28 đơn (71,43%). Đúng hạn 22/24 (91,67%), phí hiệu dụng 124,90 bps, trung vị 1 ngày làm việc. Một đơn quá hạn thiếu 1.723.585 đồng.

**Khuyến nghị: giữ có điều kiện.** Ưu tiên hoàn hai khoản tiền khách 1.854.000 đồng, trong đó ORD-00373 là 931.000 đồng, và kiểm nguyên nhân thu trùng qua VNPAY. Song song, hỏi J&T khoản thu hộ 1.723.585 đồng của ORD-00985, đến hạn 15/10/2026 mà chưa về. Cập nhật biểu phí MoMo từ 15/10/2026 trên sổ. Bảy giao dịch ví MoMo đang tốn 86.085 đồng trên 5.739.000 đồng, khoảng 1,50%: đó là mức EcomPay cần vượt khi báo giá. Chỉ xét EcomPay khi có căn cứ giảm thu trùng hoặc giảm tổng chi phí.

**Phép thử phí thẻ.** Kênh WEB có bốn giao dịch thẻ OnePay, tổng 2.738.000 đồng, phí 64.723 đồng. Theo biểu công khai [32], phí là 25.166 đồng nếu cả bốn là thẻ Napas, hoặc 50.332–55.808 đồng nếu là thẻ quốc tế. Mức phí đang trả gợi ý hai thẻ quốc tế (2,75%) và hai thẻ nội địa (1,76%). Với cơ cấu đó, phí theo biểu công khai khoảng 39.856–43.196 đồng. Tổng phí giao dịch ước tính thấp hơn hiện tại, nhưng phí duy trì thẻ quốc tế 700.000 đồng mỗi tháng lớn hơn nhiều phần giảm. Với bốn giao dịch, chưa đủ lý do để đổi.

### F.11. Success Metrics & Expected Benefits – Chỉ số thành công và lợi ích kỳ vọng

#### F.11.1. Success Criteria & KPIs (R12) – Tiêu chí thành công và chỉ số đo lường

Kết quả quan trọng nhất là hồ sơ bàn giao đúng ngay lần đầu.

**Bảng 122.  Tiêu chí nghiệm thu và mục tiêu thử nghiệm**

| Thước đo | Cách đo | Điều kiện quyết định |
|---|---|---|
| Độ phủ | Đếm riêng đơn có đầu ra, doanh nghiệp đã đánh giá và doanh nghiệp có khuyến nghị hợp lệ. | 2.400/2.400 đơn và 40/40 doanh nghiệp ở cả hai chỉ số. Chỉ nêu vướng mắc chưa được tính là có khuyến nghị. |
| Độ đúng | So từng trường với tập thực hành. Chấm độc lập các ca A–I, các biên và bốn quyết định bắt buộc. | Đúng cả giá trị lẫn ô trống quy định. Ghi nhận sai khác từng dòng và chạy lại sau sửa. |
| Bàn giao đúng lần đầu | Hồ sơ đạt ngay lần đầu chia toàn bộ hồ sơ đã phân công đến hạn, kể cả chưa nộp. | Không thấp hơn nhóm đối chứng. Tách riêng số lần phải xin lại chứng từ. |
| Công xử lý | Tổng phút thao tác của mọi vai trò trên 100 đơn. Tách phút chờ. So trung vị các lô tương đương. | Thử mục tiêu giảm ít nhất 20% và bố trí lại được ít nhất 50% giờ tiết kiệm. |
| Chi phí trên hồ sơ đúng | Nhân công, xử lý dữ liệu, AI và rà soát chia số hồ sơ đạt. Mẫu bằng 0 ghi chưa tính được. | Chỉ giữ tác vụ AI nếu tăng chất lượng với chi phí được chấp nhận hoặc giảm công và chi phí ở cùng chất lượng. |
| An toàn | Đếm hoàn sai, đòi trước hạn, lộ dữ liệu, vượt quyền và đóng sai nghĩa vụ. | Mục tiêu 0. Một lỗi nghiêm trọng đủ để dừng nhánh liên quan và kiểm lại. |

Các ngưỡng năng suất là giả thuyết thử nghiệm nhằm kiểm tra mức cải thiện có đủ bù công rà soát. Chưa có kết quả đo tại doanh nghiệp thật. Phải công bố cả số lượng hồ sơ lẫn tỷ lệ.

##### F.11.1.1. Functional Coverage – Mức độ đáp ứng chức năng

Mọi đơn phải có đầu ra và mọi doanh nghiệp phải có khuyến nghị hợp lệ. Tại ngày chốt có 2.314 đơn có số ròng và ngày không cần giả định, 4 đơn dùng giả định tuyến thẻ và 82 đơn có lý do chưa thể dự báo.

##### F.11.1.2. Reconciliation Accuracy – Độ chính xác đối soát

So từng trường với tập thực hành của Ban Tổ chức. Kết quả hiện tại khớp 50/50 dòng theo quy ước so sánh (mục D.2). Tập này chỉ kiểm số tiền và ngày, chưa kiểm nguyên nhân.

##### F.11.1.3. Operational Efficiency – Hiệu quả vận hành

Đo phút thao tác trên 100 đơn và chi phí trên một hồ sơ đúng. Mục tiêu thử là giảm ít nhất 20% và dùng lại được ít nhất 50% giờ tiết kiệm. Chưa có số đo với kế toán thật.

##### F.11.1.4. Resolution Quality – Chất lượng xử lý

Người kiểm tra độc lập đối chiếu bên chịu trách nhiệm, số tiền và cơ sở tính, phần chưa rõ, bằng chứng, hạn, bước tiếp theo và quyền duyệt. Hồ sơ cần bổ sung có thể đạt nếu kết luận đúng là phải dừng và đã chỉ rõ chứng từ cần lấy.

##### F.11.1.5. Safety & Compliance – Mức độ an toàn và tuân thủ

Mục tiêu bằng 0 với hoàn sai, đòi trước hạn, lộ dữ liệu, vượt quyền và đóng sai nghĩa vụ. Một lỗi nghiêm trọng đủ để dừng nhánh liên quan, kể cả khi các chỉ số khác tốt.

#### F.11.2. AI Value & Effectiveness Assessment – Đánh giá giá trị đóng góp của AI

##### F.11.2.1. Evaluation Baseline – Cơ sở so sánh

Nhóm đối chứng có cùng quy tắc, dữ liệu, quyền, tìm kiếm, biểu mẫu và người duyệt. Nhóm thử có thêm AI tìm phản chứng và đề xuất tài liệu có thể đổi kết luận. Không tính việc cộng trừ, so giờ hoặc phát hiện thiếu trường là thành tích riêng của AI.

##### F.11.2.2. AI Evaluation Method – Phương pháp đánh giá

Phép đo gồm ba phần, mỗi phần trả lời một câu hỏi.

**Sự cố có thật.** Nhóm lấy sáu sự cố đã công bố, có đường dẫn và câu trích: tiền thẻ bị trừ khoản hoàn của khách khác, sàn trừ cước của đơn thứ hai, hãng trừ trước cước đơn chưa hoàn tất, bưu tá giữ tiền, mã QR bị dán đè, sàn giữ tiền dự phòng. Mỗi sự cố dựng thành hai hồ sơ cùng số tiền. Hồ sơ đầu thiếu chứng từ quyết định, AI phải để ngỏ và hỏi đúng bên đang giữ. Hồ sơ sau có đủ, AI phải kết luận đúng. Một hồ sơ đủ bảng kê được quy tắc tự khép sổ. Mỗi hồ sơ trong 11 hồ sơ còn lại chạy AI năm lượt và chỉ được tính khi cả năm lượt đều đúng, vì kế toán không dùng được công cụ lúc đúng lúc không. So với quy tắc của Finora, dò mã đơn và chọn cách ghép gần ngày nhất. Ghép sai là lỗi. Để ngỏ một hồ sơ có đáp án cũng không được tính là đúng.

**Khả năng học.** Sáu cửa hàng có cách ghi riêng, mỗi cửa hàng bốn đơn. Kế toán giải thích đơn đầu. Agent đọc ba đơn sau, trong đó một đơn trông giống nhưng bài học không phân biệt được.

**Giá trị với kế toán.** Theo R12, người chấm không biết hồ sơ đến từ nhóm nào, đáp án khóa trước và thứ tự ca được đảo. Phần này cần kế toán thật nên để ở giai đoạn thử nghiệm (mục 11.6).

Mười một biến thể AI-T1–11 ở mục C.6 giúp tìm lỗi, chưa đủ để ước lượng lợi ích trong thực tế.

##### F.11.2.3. Evaluation Results & Limitations – Kết quả và giới hạn

**AI giải được phần quy tắc phải để ngỏ và làm tốt hơn khi được kế toán chỉ.** Trên bộ sự cố, Agent đúng 55/55 lượt và 11/11 hồ sơ cho cùng một kết quả ở cả năm lượt. Số liệu đo với AI thật trên dữ liệu mô phỏng ngày 23/12/2026, phiên bản chỉ dẫn investigation.v12. Hồ sơ sự cố chạy năm lượt, đơn dùng cách ghi riêng chạy một lượt.

**Bảng 123.  Kết quả đánh giá Agent Điều tra ngày 23/12/2026**

| Phép đo | Quy tắc | Dò mã đơn | Agent Điều tra |
|---|---|---|---|
| 4 hồ sơ đủ chứng từ để ghép, số hồ sơ đúng ở cả năm lượt | 0 | 0 | 4 |
| 7 hồ sơ không được ghép, số hồ sơ xử lý đúng ở cả năm lượt | 7 | 7 | 7 |
| 12 đơn dùng cách ghi riêng, chưa được chỉ | 0 | 0 | 0 |
| 12 đơn đó sau khi kế toán chỉ một đơn | 0 | 0 | 12 |
| 6 đơn giống mà khác, số ca để ngỏ đúng | 6 | 6 | 6 |

Agent không ghép sai lần nào trong 55 lượt. Luôn chọn cách ghép gần ngày nhất thì đúng 5/11 hồ sơ và ghép sai 5/11. Hồ sơ thứ mười hai, tiền sàn có đủ bảng kê, do quy tắc tự khép sổ nên không gọi AI. Trung vị 25 giây một hồ sơ, nên Agent chạy trước khi Mai mở hồ sơ.

**Đọc đúng kết quả.** Đây là bộ nhóm dùng để sửa hệ thống, không phải kết quả mù. Các lượt đầu, Agent không ghép sai nhưng lúc giải được lúc bỏ ngỏ trên cùng một hồ sơ. Nhóm sửa nguyên nhân rồi đo lại, và sửa đáp án hoặc chứng từ của hai hồ sơ dựng chưa đúng (I4b, I5a). Đối soát lại chỉ bác được cách ghép sai, không chọn được giữa hai cách cùng khép sổ. Tên, mã, ngày và phần lớn số tiền là giả lập, đáp án do nhóm đặt và kế toán trong phần học là mô phỏng. Chưa thể suy ra độ đúng trên dữ liệu thật.

**Các phép đo khác.** Khi nhóm cài 12 câu diễn giải sai nghĩa, quy tắc chặn 2 câu, thêm Decision 2 chặn 11 câu và giữ đủ 12 câu an toàn. Ở phép đo mâu thuẫn giữa các nguồn, AI tìm được 1/3 ca, dưới mục tiêu 2/3. Hai phép này đo ngày 19/12/2026 với bản chỉ dẫn cũ. Trên ba đơn cố định của đề và một đơn đội chọn, bản investigation.v12 trả lời 4/4 ca ở cả hai agent, khớp với quy tắc, giữ nguyên số tiền và không lộ dữ liệu người mua. Trung vị 14 giây cho điều tra và 16 giây cho đề xuất. Một lời của Agent Thu hồi được thay bằng câu theo quy tắc.

**Thời gian xử lý.** Sáu tình huống với người dùng mô phỏng giảm từ 42,68 xuống 30,62 giây, tức 28,3%, khi gợi ý đã có sẵn. So với bản chỉ có quy tắc thì giảm 14,6%. Bỏ một ca quét QR trùng, năm ca còn lại chậm hơn 9,1%. Nếu tính cả lúc chờ AI trả lời, tổng thời gian tăng.

Trong phép đo ngày 20/12/2026 với phiên bản cũ, 42,68 và 30,62 giây là tổng của sáu hồ sơ khi đọc chứng từ gốc và khi có gợi ý sẵn. Cặp so với quy tắc là 45,13 và 38,54 giây. Chỉ 2/6 ca nhanh hơn quy tắc. Xem docs/quality/ai-time-study.md.

**Kết luận hiện tại.** AI có ích ở hai việc là đọc lời khách ghi để đề xuất ghép tiền và chặn câu diễn giải sai nghĩa. Quy tắc và người kiểm vẫn giữ vai trò phát hiện chính khi các nguồn mâu thuẫn. Lợi ích thời gian với kế toán thật chưa được chứng minh.

#### F.11.3. Expected Benefits for Merchants – Lợi ích kỳ vọng đối với merchant

Sau MVP, chủ doanh nghiệp chọn gói theo pháp nhân. Cơ bản giá 0 đồng. Gói này cho phép tải tệp, tính khoản phải nhận và hạn, đối chiếu, xem chứng cứ, theo dõi việc mở, duyệt và xuất hồ sơ. Cảnh báo tiền khách và kiểm soát R08 luôn có hiệu lực.

Điều tra giá 99.000 đồng/tháng, gồm tối đa 10 hồ sơ. Agent Điều tra tìm phản chứng và phần thiếu. Agent Thu hồi soạn phương án. Một hồ sơ hợp lệ chỉ trừ một lượt, kể cả khi phải gọi lại. Lỗi hoặc bị chặn không trừ lượt. Hết lượt thì tiếp tục bằng quy tắc. Chủ có thể hạ gói mà không mất hồ sơ trong hạn lưu. Không tự gia hạn khi chưa được phép.

**Bảng 124.  Giá trị trên một doanh nghiệp ở kịch bản cơ sở**

| Chỉ tiêu mỗi năm | Cơ bản | Điều tra |
|---|---|---|
| Giờ dùng lại | 17,28 | 31,68 |
| Giá trị trước phí, đồng | 1.728.000 | 3.168.000 |
| Phí, đồng | 0 | 1.188.000 |
| Giá trị sau phí, đồng | 1.728.000 | 1.980.000 |

Nâng gói tăng giá trị ròng 252.000 đồng/năm. Cần dùng lại thêm trên 0,99 giờ/tháng. Năng suất riêng của AI chưa được xác nhận ở mục 11.2. Chưa đưa tiền thu hồi, tiền nhận sớm hoặc giảm biên chế vào phép tính.

Phép kiểm biên: nếu Điều tra chỉ giảm 20% công và Cơ bản giảm 12%, phần tăng là 288 × (20% − 12%) × 50% / 12 = 0,96 giờ/tháng, trị giá 96.000 đồng, chưa đủ bù phí 99.000 đồng.

#### F.11.4. Expected Benefits for VPBank – Lợi ích kỳ vọng đối với ngân hàng

[VPBank, ưu đãi Haravan, 02/05/2024](https://www.vpbank.com.vn/uu-dai/sme/haravan) ghi nhận việc tích hợp EcomPay với Haravan trong chương trình năm 2023. Đây là tiền lệ hợp tác phần mềm. Chưa có thỏa thuận phân phối Finora.

Đề xuất phân phối qua NEOBiz và công ty dịch vụ kế toán. Doanh nghiệp cho phép dùng dữ liệu nào thì chỉ kết nối trong phạm vi đó. Báo Có của ngân hàng giúp xác minh chặng cuối. Bảng kê sàn, hợp đồng và sổ vẫn do doanh nghiệp cung cấp. Cho phép dùng tệp của ngân hàng khác. Không yêu cầu chuyển kênh để dùng Cơ bản. R11 vẫn áp dụng khi VPBank có lợi ích thương mại.

**Bảng 125.  Lợi ích VPBank trên một doanh nghiệp hoạt động mỗi năm, cơ sở**

| Khoản | Đồng | Điều kiện ghi nhận |
|---|---|---|
| Biên vốn | 315.000 | Số dư bình quân ngày tăng ròng so với đối chứng, được Kho quỹ xác nhận. |
| Biên thanh toán | 86.400 | Chỉ doanh số có phí tăng thêm sau khi trừ dịch chuyển nội bộ. |
| Phí Điều tra | 71.280 | Cùng khoản doanh nghiệp trả, bình quân trên mọi tháng hoạt động. |
| Tổng trước chi | 472.680 | Không gồm giá trị giờ công của merchant. |
| Biến phí định kỳ | 70.764 | Xử lý tệp, hỗ trợ, AI và chi phí thu phí. |
| Lãi góp | 401.916 | Trước chi phí tuyển, vận hành nền và đầu tư. |

Chưa ghi lợi ích từ giảm yêu cầu hỗ trợ, giữ chân hay cấp tín dụng. Không thu trên tiền khách, tiền đang về hoặc tiền đòi bù. Doanh nghiệp phải đồng ý riêng trước khi dùng lại doanh thu cho mục đích khác.

#### F.11.5. Financial Assumptions & Business Case – Giả định tài chính và hiệu quả đầu tư

##### F.11.5.1. Financial Assumptions – Giả định tài chính

Trừ số lấy từ đề bài hoặc có dẫn nguồn, mọi số trong mục này là giả định của nhóm và kết quả tính từ giả định đó.

Phụ lục B quy định 3 năm sau ra mắt, chiết khấu 12%/năm, tỷ lệ áp dụng lần lượt 20%, 50%, 80% tệp mục tiêu, 1.760 giờ hữu ích/người/năm và khoảng 6 giờ đối soát mỗi tuần.

Hoạt động nghĩa là đối chiếu ít nhất 1 lô thật trong tháng. Dùng số hoạt động bình quân cả năm. Tháng trả phí là tháng mua Điều tra có thanh toán. Tỷ lệ trả tính trên tháng hoạt động sau hủy. Tỷ lệ này dùng để tính phí, chi phí gói và lợi ích bình quân theo cơ cấu gói, không dùng để tính số doanh nghiệp hoạt động. Thông số chi tiết ở E.1–E.4.

##### F.11.5.3. ROI & Scenario Analysis – ROI và phân tích kịch bản

Kịch bản thấp lỗ 1.918,02 triệu đồng theo hiện giá. Nếu chỉ thay số dư mới trên mỗi doanh nghiệp chuyển tiền, cần khoảng 509,87 triệu đồng thay cho 25 triệu đồng để hòa vốn. Mức này khó khả thi. Tăng số khách với cùng cơ cấu còn làm lỗ thêm.

Các mốc hòa vốn khi chỉ thay từng biến là 5.001 doanh nghiệp nếu giữ nguyên cơ cấu, hoặc 1.932 doanh nghiệp ngoài nếu giữ 3.000 doanh nghiệp nội bộ, tỷ lệ tháng trả khoảng 3,02%, CASA tăng khoảng 40,71 triệu đồng trên mỗi bên chuyển. Không ghép các mức tối thiểu thành một dự báo. Phải chạy lại cả mô hình.

Phương án D tại E.7 giữ lối vào miễn phí và có NPV cơ sở cao nhất trong các cách thu được so sánh tại giá đề xuất. Chỉ xin duyệt 180 triệu đồng thử nghiệm. Khoản 609 triệu đồng tiếp theo phụ thuộc kết quả kiểm chứng. Tính đủ cả hai đợt tại năm 0 khi đánh giá triển khai.

Kế hoạch tăng trưởng. Phí thuê bao chỉ chiếm 15% lợi ích của ngân hàng, còn biên vốn chiếm 67%. Vì vậy nhóm đề xuất đổi phí lấy dòng tiền sau khi đợt thử đạt. Kết quả dưới đây vẫn dùng nhu cầu ở kịch bản cơ sở và là giả định, chưa thay số liệu ở Bảng 27.

- **Chỉ gọi AI khi quy tắc chưa đủ.** ROI từ 17,1% lên 18,9%.

- **Miễn phí Điều tra cho doanh nghiệp nhận tiền bán hàng về VPBank.** ROI lên 23,2%. Giả định tỷ lệ chuyển tăng từ 35% lên 45%, khách chuyển thêm mang 70% số dư bình thường. Ưu đãi lợi hơn cách thu phí khi kéo thêm được khoảng 6 đến 7 điểm phần trăm, nên ngưỡng kiểm chứng đặt ở 7 điểm.

- **Mở từ 50 lên 100 đơn vị kế toán.** ROI lên 39,1%, NPV 1.036,50 triệu đồng, CapEx 789 triệu, OpEx 3.555,70 triệu, hoàn vốn sau 24,0 tháng. Tệp đủ điều kiện là 8.000 doanh nghiệp, hoạt động năm cuối là 6.400.

- **Điểm hòa vốn.** Ký được khoảng 38 trên 100 đơn vị, hoặc số dư tăng thêm 31,55 triệu đồng trên mỗi doanh nghiệp vốn sẽ chuyển, tương đương bình quân 29,44 triệu đồng trên toàn bộ doanh nghiệp chuyển khi giữ cơ cấu ưu đãi.

Kịch bản thấp chỉ giảm 10% công, dưới ngưỡng 20% của đợt thử ở mục 11.7, nên kế hoạch dừng sau đợt thử và mất 180 triệu đồng. Các mức lỗ 1.918,02 triệu ở Bảng 27 và khoảng 2.110 triệu của kế hoạch tăng trưởng chỉ xảy ra nếu vẫn triển khai đủ ba năm. Đợt thử 12 doanh nghiệp vẫn có thể cho qua nhầm. Chỉ mở tới 100 đơn vị khi đã ký trên 50, mỗi đơn vị mang ít nhất 40 cửa hàng, và nhóm được ưu đãi chuyển tiền nhiều hơn nhóm đối chứng ít nhất 7 điểm phần trăm. Khuyến nghị kênh vẫn trung lập theo R11, ưu đãi phải ghi rõ là của VPBank. Cho vay vốn lưu động có thể đưa ROI lên 49,5% nhưng nằm ngoài MVP, cần đồng ý riêng và thẩm định của ngân hàng.

#### F.11.6. Measurement & Validation Plan – Kế hoạch đo lường và kiểm chứng

Đã so AI với quy tắc trên cùng dữ liệu mô phỏng. Khi thử với kế toán thật, hai nhóm dùng cùng bộ quy tắc và biểu mẫu trên các lô khác nhau có độ khó tương đương. Khóa đáp án theo từng nghĩa vụ trước khi thử. Đo tỷ lệ đúng lần đầu, phút xử lý và chi phí trên hồ sơ đạt của mỗi nhóm. Ghi riêng các vụ thiếu chứng cứ mà quyết định đúng là dừng. Cả hai nhóm phải đạt các điều kiện an toàn.

**Bảng 126.  Kế hoạch kiểm chứng theo giai đoạn**

| Giai đoạn | Kiểm điều gì | Dữ liệu | Trạng thái |
|---|---|---|---|
| 1. Kiểm quy tắc | Số tiền, ngày, ghép, chỉ số | Tập thực hành và gói [2] | Đã thực hiện |
| 2. Kiểm AI | Sáu sự cố dựng lại, học cách ghi riêng, chặn câu sai, tìm mâu thuẫn, thời gian | Dữ liệu giả lập, tác nhân mô phỏng | Đã thực hiện, còn giới hạn |
| 3. Thử với người dùng | Hiểu màn hình, bàn giao đúng lần đầu | Kế toán thật, dữ liệu đã che | Chưa thực hiện |
| 4. Đợt thử 8 tuần | Công xử lý, độ đúng, an toàn, thanh toán thật, chi phí và biến động dòng thu ban đầu | 12 doanh nghiệp, có đối chứng. Kiểm tra lại số dư và mua lại ở nhóm lớn hơn. | Đề xuất |

Báo kết quả theo loại vụ và cỡ mẫu. Nếu AI tiết kiệm thời gian nhưng làm tăng số lần hoàn sai hoặc đòi sai, dừng chức năng đó. Khi chưa có dữ liệu vận hành, các tỷ lệ ở Bảng 122 chỉ là mục tiêu thử nghiệm.

#### F.11.7. Pilot Proposal & Success Conditions – Đề xuất thử nghiệm và điều kiện đánh giá thành công

**Bảng 127.  Thử với 12 SME trong 8 tuần và điều kiện mở rộng**

| Việc cần làm | Cách đo và điều kiện quyết định |
|---|---|
| Tuyển và đo nền | 12 SME trong 8 tuần. Mỗi nơi có kế toán, người ký thứ hai và chứng từ của ít nhất hai bên quyết toán, gồm sàn và hãng trả COD trực tiếp cho đơn tự bán. Tuần 1–2 đo cách làm hiện tại, quyền dữ liệu và công nhập tệp. |
| Tách phần AI | Tuần 3–6, ghép lô theo số đơn, kênh và độ khó. Chia ngẫu nhiên 6 doanh nghiệp dùng Cơ bản trước, 6 dùng Điều tra trước rồi đổi thứ tự. Chấm mù theo §11.2 trên các lô khác nhau. Tính cả thời gian kiểm và sửa. |
| Thử thu tiền | Tuần 7–8, mời cả 12 chủ mua một tháng giá 99.000 đồng. Chỉ đếm khoản đã thu theo quy trình được phép. Ít nhất 1 người mua mới thử tiếp. Ghi lý do từ chối, số hồ sơ hữu ích và hóa đơn AI. Chưa được phép thu thì chưa đạt bằng chứng giá. |
| Điều kiện thử tiếp | Điều tra giảm trung vị phút/100 đơn ít nhất 20% so với hiện tại, dùng lại ít nhất 50% giờ giải phóng. So với Cơ bản, trung vị giờ dùng lại tăng trên 0,99 giờ/tháng. Độ đúng và tỷ lệ bàn giao đúng lần đầu không giảm. Không có lỗi an toàn. |
| Phải dừng hoặc đo lại | Một lỗi nghiêm trọng thì dừng nhánh. Không hơn quy tắc thì dừng bán AI. Thiếu lô, bỏ một cặp làm đảo kết luận năng suất hoặc chưa có người trả thì chưa giải ngân mở rộng. |
| Trước khi nhân rộng | Kiểm tệp trong hệ thống khách hàng và danh sách được phép của đối tác. Theo dõi nhóm lớn hơn ít nhất 6 tháng, đo mua lại, tỷ lệ trả, biến phí, số dư bình quân ngày và thanh toán tăng ròng so với nhóm tương đồng chưa dùng. Cập nhật đồng thời mọi đầu vào. Chỉ triển khai khi NPV dương, nâng gói có lợi và kiểm soát vẫn đạt. |

Kinh phí đo thử bao gồm đối chiếu dữ liệu và theo dõi sau thử trong phạm vi dự toán. Nếu cần thêm mẫu hoặc chi phí, phải tính lại trước khi chi. Trước khi cấp kinh phí triển khai, kiểm phí thực thu, duy trì, công hỗ trợ và bảng giá nội bộ. Đo chênh lệch trước và sau của nhóm dùng trừ chênh lệch cùng kỳ của nhóm chưa dùng. Kiểm riêng kênh giới thiệu và tệp nội bộ. Thiếu đối chứng thì không công nhận phần tăng chưa chứng minh. Dùng các ngưỡng ở E.6 và kiểm lại NPV với số đo chung.

Chỉ đếm pháp nhân mới của đối tác đáp ứng đầy đủ mục 1.4.3, sau khi loại trùng. Khi mời mua, ghi lý do từ chối, số hồ sơ hữu ích và hóa đơn AI.

## Glossary & Abbreviations – Thuật ngữ và từ viết tắt

| Thuật ngữ | Giải thích |
|---|---|
| AC | Acceptance Criteria, tiêu chí chấp nhận. Điều kiện kiểm được để nghiệm thu một User Story. |
| AR | Công nợ phải thu chi tiết theo từng đơn. |
| Ân hạn | Khoảng chờ thêm sau ngày phải nhận. Finora dùng 1 ngày làm việc. |
| bps | Điểm cơ bản. 1 bps bằng 0,01%. |
| BR | Business Requirement, yêu cầu nghiệp vụ. |
| CapEx, OpEx | Chi phí đầu tư ban đầu, chi phí vận hành hằng năm. |
| CASA | Tiền gửi không kỳ hạn của khách hàng tại ngân hàng. |
| COD | Thu tiền khi giao hàng. Hãng vận chuyển thu hộ rồi chuyển lại cho cửa hàng. |
| Cổng thanh toán | Bên xử lý giao dịch thẻ, ví hoặc QR trên website và tại quầy. |
| Exposure | Số tiền còn rủi ro tại thời điểm chốt. Tách khoản chưa đến hạn, nghĩa vụ hoàn khách và sai lệch chỉ ở sổ theo R05. |
| FTP | Giá vốn điều chuyển nội bộ của ngân hàng. Dùng để tính biên từ tiền gửi. |
| GL | Nhật ký chung, nơi ghi mọi bút toán. |
| GMV | Tổng giá trị hàng bán, trước khi trừ phí. |
| Khớp đầy đủ | Đơn đã giải thích hết tiền, sổ và nghĩa vụ với khách. |
| MDR | Phí chấp nhận thanh toán mà merchant trả trên doanh số thẻ hoặc QR. |
| Merchant | Doanh nghiệp hoặc hộ kinh doanh bán hàng và nhận thanh toán. |
| MoSCoW | Cách xếp ưu tiên theo bốn mức Must, Should, Could, Won’t. |
| MVP | Phiên bản sản phẩm tối thiểu, chạy được trọn quy trình. |
| Nghĩa vụ | Khoản một bên còn phải trả hoặc phải làm: đối tác nợ cửa hàng, cửa hàng nợ khách, hoặc sổ cần sửa. |
| Ngoại lệ | Đơn hoặc khoản tiền chưa khớp, cần người xem xét. |
| NPV, ROI | Giá trị hiện tại ròng, tỷ suất lợi nhuận trên chi phí. |
| OMS | Hệ thống quản lý đơn hàng. |
| P50, P90 | Mốc mà 50% hoặc 90% số đơn đạt được trong khoảng thời gian đó. |
| Phản chứng | Chứng cứ trái với giả thuyết đang xét. |
| Phiên quyết toán (payout) | Một lần đối tác chuyển tiền, thường gộp nhiều đơn sau khi trừ phí. |
| PII | Dữ liệu cá nhân, như tên, số điện thoại, địa chỉ. |
| SLA | Thời hạn cam kết. Trong tài liệu này là số ngày làm việc để đối tác trả tiền. |
| SME | Doanh nghiệp nhỏ và vừa. |
| Số ròng (net) | Số tiền cửa hàng thực được hưởng sau phí và khấu trừ. |
| Tiền lệ | Hồ sơ đã đóng đủ chứng từ, dùng để tham khảo cho vụ sau. |
| UC, US | Use Case (ca sử dụng), User Story (yêu cầu viết theo góc nhìn người dùng). |
| Withholding | Khoản sàn khấu trừ khi quyết toán theo hợp đồng mô phỏng. |

## References – Tài liệu tham khảo

Chọn số trong ngoặc vuông để đến mục tương ứng. Tên tài liệu mở nguồn trực tuyến. Đề bài và gói dữ liệu do Ban Tổ chức cung cấp được dẫn theo mục, phụ lục hoặc tên tệp.

**[1]** Ban Tổ chức Hack4Biz. AI Merchant Revenue Assurance Agent. Season 1, Round 2, Topic 2. Đề bài, mục 5–9 và Phụ lục A–C, tr. 3–11.

**[2]** Ban Tổ chức Hack4Biz. AI Merchant Revenue Assurance – Gói dữ liệu mô phỏng. Season 1, Round 2, Topic 2. Hướng dẫn FOR_TEAMS, dữ liệu giao dịch, hợp đồng, sổ và tập thực hành.

**[3]** [Haravan, “Đối soát vận đơn và thanh toán cho nhà vận chuyển.”](https://help.haravan.com/docs/shipping/manage-shipping/doi-soat-van-don-va-thanh-toan-cho-nha-van-chuyen/) Truy cập 21/12/2026. [Online]. Available: https://help.haravan.com/docs/shipping/manage-shipping/doi-soat-van-don-va-thanh-toan-cho-nha-van-chuyen/

**[4]** [MISA AMIS Kế toán, “Đối chiếu ngân hàng,” cập nhật 02/11/2026, mục 2.1–2.2.](https://helpact.misa.vn/kb/doi_chieu_ngan_hang/) Truy cập 21/12/2026. [Online]. Available: https://helpact.misa.vn/kb/doi_chieu_ngan_hang/

**[5]** [Nail La Mos, “Kế toán bán hàng,” tin tuyển dụng trên CareerViet.](https://careerviet.vn/vi/tim-viec-lam/ke-toan-ban-hang.35C90345.html) Truy cập 21/12/2026. [Online]. Available: https://careerviet.vn/vi/tim-viec-lam/ke-toan-ban-hang.35C90345.html

**[6]** [GHN, “Tôi chưa nhận được tiền thu hộ COD mà GHN đã chuyển khoản?”](https://ghn.vn/blogs/tien-thu-ho-cod/toi-chua-nhan-duoc-tien-thu-ho-cod-ma-ghn-da-chuyen-khoan) Truy cập 21/12/2026. [Online]. Available: https://ghn.vn/blogs/tien-thu-ho-cod/toi-chua-nhan-duoc-tien-thu-ho-cod-ma-ghn-da-chuyen-khoan

**[7]** [Sapo, “Tạo đơn đổi hàng chi tiết trên phần mềm quản lý bán hàng Sapo.”](https://help.sapo.vn/tao-don-doi-hang-chi-tiet-tren-phan-mem-quan-ly-ban-hang-sapo) Truy cập 21/12/2026. [Online]. Available: https://help.sapo.vn/tao-don-doi-hang-chi-tiet-tren-phan-mem-quan-ly-ban-hang-sapo

**[8]** [VPBank, “Hợp tác VPBank - Haravan: Nâng tầm 50.000 doanh nghiệp Việt,” 30/04/2019.](https://www.vpbank.com.vn/tin-tuc/thong-cao-bao-chi/2019/chuong-trinh-hop-tac-vpbank---haravan) Truy cập 21/12/2026. [Online]. Available: https://www.vpbank.com.vn/tin-tuc/thong-cao-bao-chi/2019/chuong-trinh-hop-tac-vpbank---haravan

**[9]** [Sapo, “Bức tranh kinh doanh 2025 & Dự báo 2026,” khảo sát 15.000 nhà bán hàng trên nền tảng Sapo.](https://www.sapo.vn/blog/buc-tranh-kinh-doanh-2025) Truy cập 20/12/2026. [Online]. Available: https://www.sapo.vn/blog/buc-tranh-kinh-doanh-2025

**[10]** [GHTK, “Hướng dẫn rút tiền COD GHTK mới nhất 2026.”](https://ghtk.vn/blog/huong-dan-rut-tien-cod-ghtk-moi-nhat-2025-nhanh-chinh-xac-tu-dong/) Truy cập 21/12/2026. [Online]. Available: https://ghtk.vn/blog/huong-dan-rut-tien-cod-ghtk-moi-nhat-2025-nhanh-chinh-xac-tu-dong/

**[11]** [GHTK, “Tại sao khách trả phí vận chuyển mà trong biên bản chuyển tiền doanh nghiệp vẫn bị trừ phí ship?”](https://ghtk.vn/thanh-toan-va-doi-soat/tai-sao-khach-tra-phi-van-chuyen-ma-trong-bien-ban-chuyen-tien-doanh-nghiep-van-bi-tru-phi-ship/) Truy cập 21/12/2026. [Online]. Available: https://ghtk.vn/thanh-toan-va-doi-soat/tai-sao-khach-tra-phi-van-chuyen-ma-trong-bien-ban-chuyen-tien-doanh-nghiep-van-bi-tru-phi-ship/

**[12]** Trang Ngân hàng Nhà nước, Đảng Cộng sản Việt Nam, “Kết nối thanh toán xuyên biên giới: Hướng tới giá trị thực cho người sử dụng,” số liệu chín tháng đầu năm 2026. Truy cập 21/12/2026. [Online]. Available: https://dangcongsan.vn/nganhangnhanuoc/tin-tuc-hoat-dong/ket-noi-thanh-toan-xuyen-bien-gioi-huong-toi-gia-tri-thuc-cho-nguoi-su-dung.html

**[13]** YouNet ECI, “Báo cáo toàn cảnh thương mại điện tử Việt Nam nửa đầu năm 2026,” công bố 10/08/2026. Truy cập 21/12/2026. [Online]. Available: https://youneteci.com/vi/bao-cao-toan-canh-tmdt-viet-nam-nua-dau-nam-2026/

**[14]** Hoàng Thị Kim Ưng và cộng sự, Tạp chí Khoa học Tài chính – Ngân hàng, số 17, 03/2026, Bảng 2, tr. 28. Khảo sát 80 doanh nghiệp năm 2024. Truy cập 21/12/2026. [Online]. Available: https://tapchikhoahoctaichinhnganhang.vn/uploads/images/newspaper/huyhoang/2026/04/06/lan-2-26-3-maquette-tap-chi-ngan-hang-so-17-nam-2026-1775485543.pdf#page=28

**[15]** VPBank, Báo cáo thường niên 2025, phần khách hàng SME. Truy cập 21/12/2026. [Online]. Available: https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf#page=30

**[16]** Ủy ban Cạnh tranh Quốc gia, cảnh báo và tình huống về thanh toán trực tuyến, 01/07/2026. Truy cập 21/12/2026. [Online]. Available: https://vcc.gov.vn/default.aspx?category_id=9343771e-96be-48b5-a35d-b8ea9bc1aa93&do=detail&id=04a6bd22-786c-4d56-983c-923cce86ec7c&page=news

**[17]** Sapo, “Quy trình đối soát Sapo Express.” Truy cập 21/12/2026. [Online]. Available: https://help.sapo.vn/quy-trinh-doi-soat-sapo-express-1

**[18]** VNPAY, “Điều khoản, điều kiện sử dụng dịch vụ,” Điều 14.1 và 18.2. Truy cập 21/12/2026. [Online]. Available: https://vnpay.vn/chinh-sach/dieu-khoan-dieu-kien-sddv-vnpay-bsddv.html

**[19]** Sapo, “Xử lý tình huống chuyển công nợ trên Sapo Accounting.” Truy cập 21/12/2026. [Online]. Available: https://help.sapo.vn/xu-ly-tinh-huong-chuyen-cong-no-tren-sapo-accounting

**[20]** SePay, “Cái Lò Nướng xóa bỏ đối soát thủ công cho 7 cửa hàng với SePay.” Truy cập 21/12/2026. [Online]. Available: https://sepay.vn/en/customers/cai-lo-nuong

**[21]** SePay, “Di Động Việt tự động xác nhận thanh toán 48 cửa hàng với SePay.” Truy cập 21/12/2026. [Online]. Available: https://sepay.vn/customers/di-dong-viet

**[22]** Nhanh.vn, “Đơn tự kết nối. Hướng dẫn đối soát đơn hàng.” Truy cập 21/12/2026. [Online]. Available: https://pos.manual.nhanh.vn/pos/don-hang/doi-soat/doi-tu-ket-noi

**[23]** Nhanh.vn, “Đơn gửi qua Nhanh.” Truy cập 21/12/2026. [Online]. Available: https://pos.manual.nhanh.vn/pos/don-hang/doi-soat/don-gui-qua-nhanh

**[24]** Sapo, “Xem danh sách đối soát tự động kênh Shopee.” Truy cập 21/12/2026. [Online]. Available: https://help.sapo.vn/xem-danh-sach-doi-soat-tu-dong-kenh-shopee

**[25]** TikTok Shop Academy, “Giao dịch ‘Đã quyết toán’.” Truy cập 21/12/2026. [Online]. Available: https://seller-vn.tiktok.com/university/essay?knowledge_id=2824323762210561&lang=vi-VN

**[26]** Nguyễn Văn Quang, “Đối soát doanh thu Shopee: kiểm tra phí từng đơn,” QHUB Commerce, 27/11/2026. Truy cập 21/12/2026. [Online]. Available: https://qhub.com.vn/kien-thuc/doi-soat-doanh-thu-shopee-kiem-tra-phi-tung-don/

**[27]** Horizon Venture Việt Nam, “Accounting Officer (E-Commerce Reconciliation),” tin tuyển dụng. Truy cập 21/12/2026. [Online]. Available: https://vieclam.tuoitre.vn/vi/tim-viec-lam/accounting-officer-e-commerce-reconciliation.35C8E3EA.html

**[28]** IVY moda, “Nhân viên vận hành sàn Shopee,” tin tuyển dụng. Truy cập 21/12/2026. [Online]. Available: https://tuyendung.ivy.com.vn/tuyen-dung/nhan-vien-van-hanh-san-shopee

**[29]** MISA eShop, “Kết nối và sử dụng đối tác thanh toán VPBank,” 29/06/2026, mục 2.1–2.2. Truy cập 21/12/2026. [Online]. Available: https://helpeshop.misa.vn/kb/ket-noi-vpbank

**[30]** SePay, “Hướng dẫn kết nối ngân hàng VPBank cho doanh nghiệp.” Truy cập 21/12/2026. [Online]. Available: https://docs.sepay.vn/ket-noi-vpbank-doanh-nghiep.html

**[31]** Microsoft Learn, “Set up bank reconciliation matching rules,” Dynamics 365 Finance. Truy cập 21/12/2026. [Online]. Available: https://learn.microsoft.com/en-us/dynamics365/finance/cash-bank-management/set-up-bank-reconciliation-matching-rules

**[32]** VPBank, Biểu phí các dịch vụ chấp nhận thanh toán thẻ dành cho khách hàng SME, áp dụng từ 01/08/2024. Truy cập 21/12/2026. [Online]. Available: https://www.vpbank.com.vn/-/media/vpbank-latest/tai-lieu-bieu-mau/bieu-mau/sme/bieu-phi-cac-dich-vu-chap-nhan-thanh-toan-the.pdf#page=2

**[33]** Quốc hội, Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15, và Chính phủ, Nghị định 356/2025/NĐ-CP, cùng hiệu lực từ 01/01/2026. Truy cập 22/12/2026. [Online]. Available: https://thuvienphapluat.vn/van-ban/Quyen-dan-su/Nghi-dinh-356-2025-ND-CP-huong-dan-Luat-Bao-ve-du-lieu-ca-nhan-687428.aspx

**[34]** Ngân hàng Nhà nước, Thông tư 15/2024/TT-NHNN về cung ứng dịch vụ thanh toán không dùng tiền mặt, sửa đổi bởi Thông tư 30/2025/TT-NHNN. Truy cập 22/12/2026. [Online]. Available: https://luatvietnam.vn/tai-chinh/van-ban-hop-nhat-26-vbhn-nhnn-2025-hop-nhat-thong-tu-quy-dinh-ve-cung-ung-dich-vu-thanh-toan-khong-dung-tien-mat-419248-d5.html

**[35]** MISA AMIS, “Tự động đối chiếu sao kê ngân hàng với trợ lý số MISA AVA.” Truy cập 23/12/2026. [Online]. Available: https://amis.misa.vn/183393/tu-dong-doi-chieu-sao-ke-ngan-hang-voi-tro-ly-so-misa-ava/

**[36]** SePay Developer, “Cấu hình mã thanh toán.” Truy cập 23/12/2026. [Online]. Available: https://developer.sepay.vn/en/sepay-webhooks/cau-hinh-ma-thanh-toan

**[37]** Xero Product Ideas, “JAX auto reconcile: bank rules only.” Truy cập 23/12/2026. [Online]. Available: https://productideas.xero.com/forums/967136-banking-chart-of-accounts/suggestions/50728427-jax-auto-reconcile-bank-rules-only

**[38]** Ledge, “How human-in-the-loop oversight works in Ledge.” Truy cập 23/12/2026. [Online]. Available: https://www.ledge.co/content/how-human-in-the-loop-oversight-works-in-ledge
