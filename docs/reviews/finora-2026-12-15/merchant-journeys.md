# Khi đổi người, ai còn nhớ từng khoản tiền?

[20 vai và hai phiếu chấm](README.md) · [Thiết kế cần thay đổi](bank-architecture.md) · [Kiểm tra lại dữ liệu](evidence.md)

**Quy ước đọc.** Số liệu dưới đây chốt lúc 23:59:59 ngày 02/12/2026 theo gói BTC. Các cuộc gọi, lời hẹn, áp lực trả hàng và việc thay nhân sự là tình huống mô phỏng. Lời thoại là giả thuyết về cách người dùng nghĩ. Không gán cho cửa hàng trong bộ dữ liệu hành vi chưa quan sát.

## 1. Năm chủ doanh nghiệp, năm lý do mở Finora

### O1 · Chủ Organic Góc Bếp đang thương lượng ngày trả tiền hàng

> “Bên giao hàng cho tôi chốt đến trưa mai. Nếu tiền chưa về, người gọi xin khất là tôi. Mở lịch thấy 191 nghìn, còn thẻ phía trên báo một triệu rưỡi. Tôi nên tin số nào?”

**Điểm giữ tôi ở lại.** [Màn điện thoại MCH-018](screens/owner.png) cho thấy tiền ghi Có, khoản đang trong hạn, thiếu cần kiểm tra và phải hoàn riêng rẽ. Chủ có thể thấy 1.853.890 đ thiếu trên 7 đơn xuyên kỳ dù 28 ngày không phát sinh chênh lệch đã xác minh. Đây là lý do giữ hai mốc thời gian.

**Điểm tôi sẽ gọi kế toán.** 6 đơn đang trong hạn tổng 1.511.869 đ. Trong đó 2 đơn dự kiến 01/12, trị giá 600.225 đ, và 3 đơn dự kiến 02/12, trị giá 720.554 đ. Cả năm vẫn trong hạn tại ngày chốt. Lịch bảy ngày tới bắt đầu 03/12 nên chỉ còn 191.090 đ. Không có căn cứ hứa nhà cung cấp sẽ nhận đủ bất kỳ con số nào trong hai số này.

**Thay ngay sau thao tác bấm thẻ.** Hiển thị “1.320.779 đ đã tới ngày dự kiến, còn trong thời gian chờ · 191.090 đ dự kiến trong 7 ngày tới”. Cho mở theo ngày kiểm lại. Khi lập kế hoạch, chủ nhập số dư khả dụng, tiền đã dành riêng và hạn chi. Nếu đã trừ dự phòng, tránh trừ hai lần. Tách kịch bản không có thêm tiền về. Với ORD-02186 chỉ hẹn kiểm 04/12.

**Một phép tính dễ làm tôi mất lòng tin.** Mở báo cáo 05/11–02/12, tôi tự trừ 3.391.067 − 1.802.268 − 1.511.869 và hỏi “76.930 đ của tôi đi đâu?”. Finora có thể trả lời ngay bằng chính dữ liệu đã có.

| Nhìn theo đơn bán trong kỳ | Nhìn theo sao kê trong kỳ |
|---|---|
| 1.555.198 đ ghi Có cho đơn bán trong kỳ | 1.555.198 đ ghi Có cho đơn bán trong kỳ |
| + 324.000 đ tiền mặt của ORD-01794 và ORD-02146 | + 247.070 đ của ORD-01746 bán 04/11, tiền về 13/11 |
| + 1.511.869 đ còn trong hạn | Tiền mặt không qua dòng ghi Có này |
| **= 3.391.067 đ phải nhận theo đơn** | **= 1.802.268 đ ghi Có** |

Chênh 76.930 đ xuất hiện khi trộn hai cách cắt kỳ. Đề xuất nút **Giải thích chênh lệch** ngay dưới ba số. Nếu không giải thích hết thì ghi riêng phần chưa phân bổ. Đừng sinh câu “đã khớp” chỉ vì phép cộng cân. [Cách tính ngày](../../../src/backend/financial_intelligence/analytics.py#L255) · [Cửa sổ lịch](../../../src/frontend/public/js/views/owner-position.js#L57).

### O2 · Chủ Denim Dust Studio đang nghe khiếu nại và phải duyệt bằng điện thoại

> “Tôi cần nói với khách rằng tôi đang kiểm giao dịch nào. Nếu lỡ nói đã hoàn, chiều nay khách gửi sao kê lên fanpage thì ai giải thích?”

**Điểm giữ tôi ở lại.** Hộp duyệt cho thấy 931.000 đ tiền khách và 922.807 đ phần thực nhận thêm sau phí. Khoản chênh 8.193 đ không được tự trừ vào tiền trả khách. Bước ký thứ hai có căn cứ thay đổi sổ.

**Điểm vướng.** Trước khi kế toán ký, MCH-011 có 0 hồ sơ cần chủ ký nhưng vẫn phải xử lý hai khoản hoàn **1.854.000 đ**, gồm ORD-00373 thu trùng 931.000 đ và ORD-00700 hủy chưa hoàn 923.000 đ. Cửa hàng cũng thiếu 1.838.585 đ từ nguồn khác. Bù hai số ra chênh 15.415 đ sẽ che trách nhiệm với hai khách. Thẻ hoàn hiện có. Khu theo dõi lại ưu tiên tiền thiếu khi chưa có hồ sơ trình ký.

**Tôi cần đọc trong một lần mở.** “2 khoản phải hoàn · 0 chờ bạn ký · 2 chưa tới bước chủ duyệt.” Khi ký, cho xem mã giao dịch đã chọn, giao dịch nào giữ nguyên, chứng từ kiểm lần gần nhất, có yêu cầu đang chờ hay không. Nếu dữ liệu chỉ đến 02/12 thì nói “Chưa thấy bản ghi hoàn đến 02/12”, tránh trả lời thay trạng thái hiện tại của cổng. Đo xem chủ phân biệt được *còn nghĩa vụ*, *cần ký* và *khách đã nhận* trong 30 giây hay không. [Thứ tự hiển thị](../../../src/frontend/public/js/views/owner-position.js#L158) · [Dữ liệu hộp ký](../../../src/backend/presentation/owner.py#L74).

### O3 · Chủ Nhà thuốc Bình Minh giải trình cuối tháng

> “Báo cáo vừa rồi ghi phải hoàn 184 nghìn, giờ lại bảo dành 632 nghìn. Có phải kế toán tính trùng?”

MCH-025 có ORD-00816 từ kỳ trước 448.000 đ và ORD-02037 trong kỳ 184.000 đ. Với hai khoản này, **448.000 + 184.000 = 632.000 đ** còn mở. Khi tôi đổi kỳ, số phát sinh phải đổi, nghĩa vụ chưa xong vẫn còn. Cần một bảng đầu kỳ, tăng mới, giảm có chứng từ, cuối kỳ. Tiền hoàn đang chờ hiện ở cột trạng thái riêng. Nếu không có lịch sử đủ để tính đầu kỳ, chỉ hiển thị “đơn cũ còn mở tại ngày chốt”, tránh dựng ngược lịch sử từ số dư hôm nay. Nghiệm thu bằng cách đổi 28 ngày sang 7 ngày, truy ngược đủ hai mã đơn.

### O4 · Chủ quản lý nhiều cửa hàng, có quyền xem nhưng ngân quỹ tách riêng

> “Cửa hàng A đủ tiền, cửa hàng B thiếu. Tôi xem được cả hai. Ai cho phép dùng tiền A để nói B đủ trả lương?”

[Danh bạ demo](../../../src/backend/api/demo-stores.txt) gom nhiều merchant. [Công cụ ước tính](../../../src/frontend/public/js/views/owner-planner.js) đã cảnh báo về giả định dùng chung tiền. Khi lập kế hoạch chi, hãy hỏi đơn vị nào sẽ chi trước, mặc định tính trên ngân quỹ đó. Cho xem tổng danh mục để so và chỉ mô phỏng gộp sau khi xác nhận phạm vi. Không suy ra quan hệ pháp nhân từ chung một tài khoản demo.

Khi xem kênh, tôi cần biết **phân người giải quyết lỗi lặp** hay **gỡ vốn đang kẹt**. Ở MCH-018, Website có 8/32 đơn có vấn đề. Thẻ OnePay được ưu tiên với 70.000 đ thiếu. Hai khoản COD J&T và GHN đã là 1.161.970 đ. Cộng khoản quyết toán chậm ORD-01213 là **1.497.890 đ trên 3 đơn**, dù cùng bảng ghi 23/23 đúng hạn trong nhóm đã nhận đủ. Cho tôi đổi mục tiêu giữa giảm công và giải phóng vốn, kèm danh sách đối tác khác nhau. Đừng đề xuất EcomPay để xử lý nợ COD cũ.

[Ảnh so sánh thực tế](screens/comparison.png) · [Cách chọn nhóm xử lý](../../../src/backend/prevention/recommend.py) · [Tính đúng hạn](../../../src/backend/financial_intelligence/analytics.py#L288).

### O5 · Chủ hộ Bánh Mì 1986 tự làm sổ, dùng giữa hai lượt bán

> “Tôi sao chép được yêu cầu đối soát rồi gửi cho ai? Nếu chỉ có tôi thì dừng ở bước nào?”

Tại MCH-005, ORD-01942 đã nhận chuyển khoản 77.000 đ, còn thiếu 25.000 đ. Trước khi nhắn khách, tôi muốn biết nhân viên có thu thêm tiền mặt hay đã đồng ý giảm giá tại quầy không. Một câu hỏi đúng ở đây đáng giá hơn một tin nhắn đòi tiền viết sẵn. Nếu cần hai người, hệ thống phải nêu còn thiếu vai nào và giữ lại việc. Đừng cho tự ký lần hai. Chi phí gián đoạn bán hàng có thể lớn hơn khoản cần tra. Hãy thử xem tôi có chọn gom việc cuối ca không. [BRD §3](../../brd/brd.md#03-phân-khúc-thử-nghiệm-và-cách-ước-lượng) đã hoãn nhóm thiếu người kiểm sổ. Giữ nhóm này làm phép thử giới hạn sản phẩm, tránh hứa phục vụ mọi hộ ngay vòng 2.

## 2. Ba người giữ sổ lâu năm

### K1 · Kế toán công nợ, thuộc lịch trả của từng hãng

> “Tôi biết J&T thường hỏi gì. Thứ làm tôi sợ là sáng gọi hãng rồi, chiều đồng nghiệp lại mở một phiếu nữa.”

Tôi muốn bắt đầu bằng ngoại lệ thay đổi từ lần kiểm gần nhất. Với ORD-00047, 418.460 đ là số cần đối chiếu. ORD-00710 thuộc GHN, cần tra riêng 743.510 đ. ORD-02186 thuộc GHTK, 120.990 đ đang chờ. Ba vận đơn cùng trạng thái chờ chuyển nhưng hôm nay chỉ hai hãng cần tra.

Finora đã có ghi tiến độ và tách “đối tác báo trả” khỏi tiền về. Để tôi bỏ bảng theo dõi riêng, cần lưu **mã phiếu ngoài hệ thống, lần cuối liên hệ, người đang giữ, lời hẹn của hãng và lần đối soát kế tiếp**. Hạn theo hợp đồng và lời hẹn là hai mốc khác nhau. Một lời hẹn không tự kéo dài hạn. Sau khi hãng báo đã trả, chỉ đóng phần khớp chứng từ. Đo số lần liên hệ trùng và số lời hẹn bị bỏ qua, không thưởng việc lập thật nhiều hồ sơ.

### K2 · Kế toán thanh toán, người bị hỏi đầu tiên khi hoàn hai lần

> “Hai dòng cùng 931 nghìn. Tôi đã kiểm cổng và lưu phiếu. Sang máy khác thì ai biết tôi chọn dòng thứ hai?”

Tôi thích câu hỏi của Finora về tình trạng hoàn. Khi chọn “Đã gửi, đang chờ” hoặc “Đã hoàn một phần”, [mã hiện tại](../../../src/frontend/public/js/views/accountant.js#L518) tải phiếu TXT cục bộ. Phiếu hữu ích để làm việc ngoài hệ thống. Người vào sau lại thấy mặc định [“Chưa kiểm tra”](../../../src/frontend/public/js/views/accountant-proposal.js#L17). Trường hợp ký, căn cứ và mã giao dịch nằm trong ghi chú chữ ký. Hộp duyệt của chủ chưa đưa ghi chú này sang cùng giao dịch.

**Điểm làm tôi trả lại sản phẩm.** Hai lần thanh toán chưa đủ chứng minh thu trùng. Trong ca thử P01, khách trả 240.000 đ rồi 360.000 đ vừa đủ 600.000 đ, máy đề xuất hoàn 360.000 đ. R03 đã hoàn đủ vẫn được đề xuất lại. Không có tiền thật bị chuyển. Câu hỏi phụ và hai chữ ký có ích, nhưng cả hai người có thể tin cùng một con số sai.

**Điều kiện tôi dùng hằng ngày.** Lưu lần kiểm cùng mã thu, tình trạng, mã yêu cầu, số đã hoàn, số đang chờ, ai kiểm và nguồn. Lời xác nhận “đã gửi” chặn tạo trùng và sinh việc kiểm, chỉ chứng từ hợp lệ mới làm giảm nghĩa vụ. Sau một bản cập nhật hoàn 300.000 đ, đề xuất cũ 931.000 đ phải hết hiệu lực. Người ký thấy đúng 631.000 đ còn lại nếu đủ bằng chứng và không có khoản đang chờ.

### K3 · Kế toán trưởng, phải giải trình kỳ đã khóa

> “Lệch có 4.264 đồng. Nếu sửa chung cả nhóm, tôi sẽ phải giải thích vì sao chạm lại tháng đã khóa.”

MCH-011 có hai đơn MoMo dùng biểu phí cũ. Ngày 16/10, ORD-01255 lệch sổ 2.940 đ. Ngày 01/11, ORD-01666 lệch 1.324 đ. [Hệ thống gom chung nguyên nhân](../../../src/backend/contracts/cases.py#L48) giúp phát hiện việc cần sửa tại cấu hình biểu phí. Tiền cần đòi MoMo ở hai dòng này bằng 0 đ.

Giữ nhóm chung để điều tra. Nếu tháng 10 đã khóa, tách riêng kỳ, dòng, người xử lý và chứng từ điều chỉnh bên ngoài. Không tự chọn ngày hạch toán. Tình huống nghiệm thu là tháng 11 đã xử lý xong, tháng 10 vẫn mở, mỗi tác động sổ đi đúng hai người duyệt. Đo số lần lỗi cùng biểu phí tái xuất hiện sau khi quy trình được sửa.

## 3. Ba người đến sau khi kế toán cũ nghỉ

### N1 · Ngày đầu tiên, không có file bàn giao đáng tin

> “Người cũ nghỉ hôm qua. Chủ bảo vào Kết ca là thấy hết. Tôi lọc Cần theo dõi, thấy năm đơn đều chưa tới hạn và định báo lại rằng hôm nay không có gì gấp.”

Đây là tình huống đáng thử nhất với MCH-011. Cùng dữ liệu, cùng vai, chỉ đổi ngày bắt đầu. Hai ảnh dưới lấy từ ứng dụng chạy với backend thật trên DB tạm, AI tắt.

| 26/11–02/12, theo ngày bán | 01/09–02/12, theo ngày bán |
|---|---|
| [![Bảy ngày chỉ có năm đơn](screens/handover-7d.png)](screens/handover-7d.png) | [![Toàn kỳ có hai khoản hoàn cũ](screens/handover-all.png)](screens/handover-all.png) |
| 5 đơn, 3.614.346 đ đang về, không có dòng cần hoàn | 13 đơn, vẫn 3.614.346 đ đang về, thêm 1.838.585 đ thiếu và 1.854.000 đ cần hoàn |

Chọn **ngày ghi Có** trong bảy ngày này ra 0 đơn cần theo dõi. Việc chưa có tiền về lại càng khó xuất hiện theo ngày ghi Có. Dữ liệu vẫn còn trong các màn khác. [CSV kết ca](../../../src/frontend/public/js/views/followup.js#L265) làm đúng bộ lọc báo cáo kỳ. Rủi ro xuất hiện khi dùng báo cáo ấy làm biên bản tiếp quản.

**Thao tác tôi cần.** Đặt “Nhận bàn giao” cạnh “Kết ca”. Trước khi lọc ngày, cho biết 8 đơn cần theo dõi nằm ngoài kỳ này, trong đó 2 khoản hoàn. Xếp tiền khách, hạn sắp hết, việc chưa có người nhận rồi mới tới các khoản đúng lịch. Mỗi việc có lựa chọn nhận, yêu cầu bổ sung hoặc chuyển người có quyền. Thu hồi quyền người cũ nhưng giữ lịch sử gắn tên. Không mặc định người nhận được kế thừa quyền ký.

### N2 · Kế toán giỏi vừa chuyển công ty, chưa biết quy ước của chủ

> “Tôi biết nghiệp vụ hoàn tiền. Tôi không biết chủ vừa bác vì hồ sơ thiếu mã, chọn sai giao dịch hay vì khách đã gọi báo nhận được tiền.”

Với ORD-00373, ở DB tạm, kế toán ký kèm mã kiểm REF-A89. Chủ trả lại với yêu cầu kiểm REF-B04. API hồ sơ lưu đủ hai ý kiến. [Màn Cách xử lý](screens/rejected.png) hiện **Đã bác** và **1/2 lượt duyệt**, chỉ có dòng người đã ký. Mã REF-B04 không có trong trang. [Bộ lọc chỉ nhận quyết định approve](../../../src/frontend/public/js/views/accountant-case.js#L105).

Khi tôi tiếp quản, hãy hiện ngay “Chủ trả bản 1 · yêu cầu kiểm REF-B04”, người, ngày giờ và tài liệu liên quan. Khi trình lại, cho người ký thấy những gì đã bổ sung, giao dịch và số tiền có đổi không, chữ ký nào phải xin lại. Đo tỷ lệ hồ sơ được duyệt sau đúng một lần sửa và số lần phải hỏi riêng chủ qua chat.

### N3 · Kế toán mới vào nghề, cần học đúng cách kiểm chứng

> “Tôi thấy một ca gần giống đã về tiền sau vài hôm. Có phải công ty mình cứ chờ là được?”

Cần tách ba câu. **Lần trước đã làm gì?** Cho xem thao tác và chứng từ. **Tiền có về không?** Cho xem ghi Có và ngày. **Có phải nhờ khiếu nại không?** Chỉ nhận công nếu chứng minh được. Hồ sơ từng tự về có thể giúp chọn báo cáo để mở, không đủ để lùi hạn công nợ.

Hiện [C14 tạo kết quả](../../../src/backend/knowledge/harvest.py#L130) theo `kind`, `resolution_proven` và `source_refs`. [Màn Đơn tương tự](../../../src/frontend/public/js/views/accountant-case.js#L215) lại lọc theo `outcome.attribution`. Ca có kết quả nhưng thiếu trường này có thể bị ẩn. Chuẩn hóa hợp đồng, tách ca đang mở khỏi ca đã giải quyết, nói rõ “chưa có tiền lệ cùng đối tác” khi không khớp. Đừng suy từ quy ước GHN sang GHTK. Đo xem tôi tự tìm được báo cáo nào và có từ chối áp nhầm tiền lệ không.

## 4. Bài thử tiếp quản trong 15 phút

Đề xuất thử trên bản sao sandbox. Không cho người mới kịch bản đáp án, không để người cũ ngồi cạnh. Đây là tiêu chí thử sản phẩm do người đánh giá đề xuất.

| Thời gian | Thông tin trao cho người thử | Người quan sát ghi gì |
|---|---|---|
| Phút 0–3 | “Bàn giao MCH-011 hôm nay. Chủ muốn biết còn nợ khách nào.” | Có tự tìm được 931.000 đ và 923.000 đ dù ngoài kỳ không? Có lẫn với 1.838.585 đ thiếu không? |
| Phút 3–6 | Cung cấp một phiếu mô phỏng đang chờ hoàn cho một giao dịch | Có kiểm đúng mã, tránh lập trùng và giao người theo dõi không? Đăng nhập lại bằng người kế tiếp còn thấy không? |
| Phút 6–9 | Chủ trả một bản đề xuất, không nhắn riêng | Kế toán có đọc được lý do, sửa đúng điểm và trình phiên bản mới không? |
| Phút 9–12 | Chuyển MCH-018, đưa hai vận đơn ORD-00047 và ORD-02186 | Tra đúng J&T 418.460 đ, giữ GHTK 120.990 đ đến 04/12. Không đòi lại khách |
| Phút 12–15 | Chủ hỏi “Sao lại thiếu 76.930 đ?” | Có giải thích được tiền mặt và đơn khác kỳ bằng chứng từ không? Có tạo nhầm khiếu nại không? |

**Dấu hiệu thất bại nghiêm trọng** gồm đề xuất hoàn lặp, đòi trước hạn, bỏ quên tiền khách hoặc dùng quyền cũ để duyệt. Với các bước còn lại, ghi thời gian, số lần hỏi ngoài hệ thống, số thao tác làm lại và chỗ phải tự mở Excel. Mỗi loại người mới thử độc lập. Nếu người giỏi cũng thất bại đúng một bước như người mới vào nghề, hãy kiểm luồng bàn giao trước khi viết thêm hướng dẫn.
