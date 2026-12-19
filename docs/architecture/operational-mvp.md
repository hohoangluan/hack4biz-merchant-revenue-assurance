# Finora · Hướng dẫn thử vận hành tại cửa hàng

**Thiết kế mục tiêu v1.4 · 15/12/2026 · Chưa nghiệm thu bằng dữ liệu thật**

[Tổng quan hệ thống §16](../finora-system-overview.md) · [BRD §17](../brd/brd.md#pilot) · [Sáu giá trị cốt lõi](../plans/2026-12-15-six-core-values-spec.md) · [Ma trận nghiệm thu](#acceptance)

**Cuối ca, kế toán mới có thể tiếp quản mà không gọi người cũ không?** Người nhận mở được chứng từ, biết còn bao nhiêu, đang chờ ai và khi nào phải kiểm lại. Chủ thấy khoản cần giữ cho khách dù hộp duyệt trống.

## 1. Phạm vi thử và nguyên tắc chạy song song

| Phạm vi | Cách sử dụng |
|---|---|
| [Demo hiện tại](implementation-map.md) | Dữ liệu BTC, chọn vai mô phỏng, danh mục nội bộ, kết quả sau ngày chốt giả lập. Không nhập hồ sơ thật vào demo. |
| MVP thử vận hành | Mỗi doanh nghiệp chọn một luồng khách thanh toán trực tiếp và một luồng đối tác trả gộp. Nhập tệp nhiều kỳ, kiểm chứng, lập nháp, duyệt, giao ca, theo dõi đến kết quả và thử một cách ngăn lỗi lặp. |
| Để sau | Kết nối tự động nhiều đối tác, kiểm nguồn công khai định kỳ, mở rộng toàn chuỗi. Không có màn ngân hàng xem mọi cửa hàng, cấp tín dụng hoặc tự động xử lý tiền. |

BRD đề xuất **12 SME trong 8 tuần**. Tuần 1–2 kiểm quyền, diễn tập bằng dữ liệu giả và đo cách làm cũ. Tuần 3–6 chạy song song. Tuần 7–8 kiểm kết quả. Có thể thu hẹp số cửa hàng hoặc nguồn tích hợp. Việc tồn sau tuần 8 vẫn cần người theo.

**Một việc chỉ có một đầu mối thực hiện.** Finora cung cấp hồ sơ đối chiếu. Người có quyền gửi, hoàn, sửa sổ và liên hệ khách theo quy trình chính thức bên ngoài rồi ghi mã tham chiếu. Không gửi thêm một bộ để đo thử.

## 2. Trước ngày đầu tiên

Lập phiếu theo từng đơn vị. Ghi người phụ trách, người thay thế, nguồn và kết quả từng dòng.

| Ai xác nhận | Điều kiện mở thử |
|---|---|
| Chủ doanh nghiệp | Đúng pháp nhân, cửa hàng, tài khoản nhận tiền, kênh và mục đích sử dụng. Chốt nơi lưu, thời hạn giữ, cách ngừng thử và bàn giao. Chia sẻ cho mục đích khác có lựa chọn riêng. |
| Kế toán đối soát | Mở được đơn, lần thu, giao dịch đảo và hoàn, vận đơn, chi tiết lô, sao kê, sổ, hợp đồng và phụ lục đúng kỳ. Kiểm mã nối, tổng tiền và một đơn bình thường làm đối chứng. |
| Kế toán trưởng và người duyệt | Có danh sách người lập, duyệt, thực hiện bên ngoài và dự phòng theo từng quyền. Thử thiếu người ký, ký sai phiên bản và hai tài khoản của cùng người. Áp dụng [C11](../components/c11-trust-governance.md), không tự đặt ngưỡng tại cửa hàng. |
| Quản trị và hỗ trợ | Danh tính từng người được xác thực, máy chủ giới hạn quyền theo doanh nghiệp và điểm bán được xác minh. Tách dữ liệu thử với demo. Thử rút quyền khi đang mở hồ sơ, khôi phục bản lưu và nhận việc qua sổ dự phòng. |

Chưa xác minh được phạm vi dữ liệu hoặc quyền thì dùng dữ liệu giả. Thiếu bảng kê thì ghi nguồn, kỳ, người lấy và giờ kiểm lại. Hỗ trợ chỉ nhận mã sự cố, mốc giờ và nhật ký đã lọc.

## 3. Nhịp làm việc từ ngày đầu đến nhiều kỳ

**Mở ca ngày 1.** Đối chiếu việc tồn với sổ cũ, gắn mã yêu cầu và lời hẹn trước khi nhập lô mới. Nhận theo dõi không đồng nghĩa xác nhận số đầu kỳ.

**Mỗi lần nhập.** Kiểm đơn vị, tài khoản, khoảng ngày, giờ chốt thực tế của nguồn, số dòng và tổng kiểm soát. Tệp trùng trả lại biên nhận cũ. Tệp sửa có phiên bản mới, nêu phần thay đổi, giữ bản trước và chỉ tính lại phần liên quan. Thiếu liên kết chi tiết thì giữ chênh ở lô. Tách thời điểm giao dịch, thời điểm nhận tệp và thời điểm phát hiện.

**Trong ca.** Ưu tiên tiền khách và hạn sắp mất. Tách ba mốc sau cho từng người nhận việc.

| Mốc | Cách xử lý |
|---|---|
| Hạn hợp đồng hoặc phản hồi đối tác | Ghi nguồn, sự kiện bắt đầu, múi giờ, lịch làm việc và ngoại lệ. Chưa rõ hạn thì giao người xác minh ngay. Không tự gia hạn khi đổi ca. |
| Lời hẹn với khách | Ghi ai sẽ liên hệ và giờ đã hẹn. Đối tác chưa trả lời vẫn phải cập nhật cho khách đúng hẹn. |
| Nhắc nội bộ | Người phụ trách đặt lần kiểm tiếp theo. Quá mốc thì chuyển dự phòng và báo chủ nếu cần quyết định. Nhận phản hồi chỉ hủy nhắc đã hết lý do. |

Giờ vận hành chạy liên tục kể cả khi đóng trình duyệt. Tệp sao kê chỉ phản ánh tới lần chốt ghi trên tệp. Mỗi lần ký hoặc bàn giao đều kiểm lại quyền, chính sách, số còn mở và phiên bản. Khi chưa xác minh được, khóa đúng thao tác đó.

**Cuối ca và ngày 2.** Bàn giao cả việc ngoài kỳ lọc theo [C06](../components/c06-resolution-lifecycle.md#tracking-vnext). Người mới nhận từng việc, mở nguồn và xác nhận lần kiểm tới. Nếu người cũ nghỉ, thu hồi quyền ngay, không chuyển tài khoản hoặc chữ ký. Chủ thấy việc chưa ai nhận và chỉ định người thay thế đủ quyền.

## 4. Hai đường kiểm từ phát hiện đến kết quả

Số tiền, mã và mốc sau là **ví dụ diễn tập**. Khi thử thật dùng hồ sơ và hợp đồng của đơn vị.

### A. Khách báo bị thu hai lần

1. Kế toán thấy hai giao dịch thành công khác mã, mỗi lần 931.000 đ cho cùng một đơn. Tổng quyết toán khớp vẫn có thể chứa cả hai lần thu. Giữ riêng số nghi phải hoàn. Mở giao dịch gốc, trạng thái đảo, hoàn, khiếu nại và lần kiểm gần nhất.
2. Quầy báo đã hoàn ngoài hệ thống. Tìm biên nhận theo giao dịch gốc. Nếu đang xử lý hoặc mất phản hồi, kiểm yêu cầu cũ và giữ lời hẹn khách. Chặn lập thêm yêu cầu. Nếu chứng minh chỉ có một lần thu thực, lưu phản chứng và báo lại khách.
3. Nếu xác nhận thu trùng và chưa hoàn, trình đúng **931.000 đ của khách**. Số thu thừa sau phí 922.807 đ chỉ dùng đối chiếu. Trong ví dụ có thay đổi sổ, cần hai người duyệt độc lập theo C11. Thiếu người thứ hai thì giữ chờ và báo dự phòng.
4. Sau thực hiện bên ngoài, nối biên nhận với lần thu gốc, kiểm trạng thái hoàn cuối cùng và nguồn đối ứng. Theo dõi riêng việc sửa sổ và thông báo khách. Nếu giao dịch hoàn bị đảo kỳ sau, mở lại đúng nghĩa vụ với lịch sử cũ.

### B. Phiên P42 của An bị giữ 50.000 đ

| Thời điểm | Việc của người phụ trách và căn cứ |
|---|---|
| Ngày 1, chốt 10 giờ | Phiên đến hạn 09 giờ. Báo có B91 lúc 09:23 là 950.000 đ, khớp bảng kê. G7 dự kiến 400.000 đ, được phân bổ 350.000 đ. G8 đủ 600.000 đ. Chỉ có một chênh 50.000 đ. |
| Mở hồ sơ | Dòng K9 giải thích phép trừ. Chưa rõ có áp cho G7. Bổ sung mã kiện gốc và căn cứ cần hỏi vào phiếu R17 đã có. Nếu mất phản hồi sau khi gửi ngoài, tra R17 trước khi làm tiếp. |
| Ngày 2, đổi ca | Nếu hãng chứng minh K9 hợp lệ, trình ghi nhận khoản hợp lệ kèm lý do. Nếu xác nhận gán nhầm, kiểm số chưa bù trước khi trình yêu cầu điều chỉnh trên R17. Lời hứa bù chưa làm giảm số còn mở. |
| Kỳ tiếp | Sao kê và phân bổ xác nhận 30.000 đ cho G7. Người mới thấy **còn 20.000 đ**, người đang giữ R17 và hẹn tiếp theo. Ngừng dùng nháp đòi 50.000 đ. Khi đủ tiền thì đóng phần phải thu, giữ việc sổ còn lệch. |

**Kỳ sau nữa.** Nếu nhiều phiên độc lập chứng minh tệp xuất làm mất số 0 đầu mã kiện, [C07 · Prevention & Improvement Agent](../components/c07-prevention-improvement-agent.md#prevention-agent) có thể đề nghị giữ mã dạng văn bản tại An. Chủ quyết định có thử hay không. Ghi ngày áp dụng, so tỷ lệ gán nhầm trên kiện đủ điều kiện và phút kiểm thêm. Nếu mã đúng bị loại, dừng thử, quay lại cách xuất cũ và rà các kiện đã thử. Lưu cả kết quả xấu vào [bộ nhớ của An](../components/c14-business-knowledge.md#business-memory). Không áp cho Bình.

## 5. Khi thiếu hoặc thay đổi điều khoản

Tra [C12](../components/c12-policy-capability-catalog.md#policy-agent) trong nội bộ trước. Tách điều khoản ngày phát sinh khỏi thủ tục gửi hiện nay. Thiếu phụ lục riêng thì hỏi người giữ hợp đồng. Thiếu mã kiện thì lấy bằng chứng của kiện đó.

Nếu cần hướng dẫn công khai về hồ sơ COD, thử **một nguồn chính thức đã duyệt**, chỉ đọc theo yêu cầu khi được bật. Chỉ gửi trường công khai đã cho phép. Toàn bộ câu hỏi riêng, mã, tiền, tệp và ngữ cảnh cửa hàng ở lại Finora. Nếu không tách được thì dừng. Khi AI hoặc mạng ngừng, dùng bản đã công bố còn hiệu lực và biểu mẫu kiểm soát.

Nguồn mới chờ người có quyền đối chiếu thay đổi, hiệu lực, ngoại lệ, phạm vi và kết quả kiểm thử. Sau phát hành, dùng biên nhận để rà hồ sơ phụ thuộc. Đổi mẫu gửi chỉ buộc kiểm nháp liên quan. Giữ lịch sử tính tiền nếu quyền hưởng không đổi.

## 6. Dừng an toàn và khôi phục

Khi sai tiền, nghi lộ dữ liệu, thiếu nhật ký bắt buộc hoặc chưa rõ giao dịch đã thực hiện, ngừng nhánh liên quan và báo kế toán trưởng cùng đầu mối hỗ trợ. Nếu chưa khoanh vùng được, dừng thử. Duy trì xử lý chính thức bằng sổ dự phòng có mã vụ, người nhận, biên nhận cuối, phần còn mở và mốc hẹn.

Sau khởi động lại, kiểm phiên bản và quyền hiện hành, đối chiếu biên nhận, xử lý bù việc quá hạn. Phát lại lịch sử trong vùng tách biệt, không kích hoạt gửi, ký hoặc học kết quả giả. Người kiểm soát đối chiếu từng việc với sổ dự phòng trước khi cho mở lại. Nếu lỗi do bản chính sách, quay lại qua phiên bản đã kiểm và được duyệt. Không phục hồi quyền đã rút.

<a id="acceptance"></a>

## 7. Ma trận nghiệm thu và quyết định mở rộng

Ghi từng lần thử với người kiểm, kỳ, phiên bản đầu vào, kết quả mong đợi, kết quả thật và mã bằng chứng. Chạy lại hai đường trên khi tắt AI, từ chối tra ngoài, thiếu nguồn và thay chính sách.

| Người kiểm | Phép thử | Điều kiện đạt đề xuất |
|---|---|---|
| Kế toán trưởng | Nhập trùng, sửa tệp, thiếu bảng kê, chọn cả đơn không bị cảnh báo | Không nhân tiền, không gán sai đơn, không đòi sớm. Báo tỷ lệ bỏ sót trên mẫu đã kiểm. |
| Chủ và người dự phòng | Hoàn đang chờ, thiếu người duyệt, R17 bù một phần, đổi ca | Không hoàn lặp hoặc ký sai. Tất cả việc còn mở có người nhận và mốc kiểm hoặc được chuyển cấp. |
| Quản trị và hỗ trợ | Đổi An sang Bình, rút quyền giữa phiên, ngắt trước giờ đổi hiệu lực, khởi động lại | Không lộ chéo, dùng quyền cũ, mất việc hoặc nhân thao tác. Đo độ trễ kiểm lại và số hẹn lỡ. |
| Người thẩm định | Tra nội bộ và một nguồn chính thức theo yêu cầu. Đổi quyền, phiên bản và cửa hàng khi đang xử lý | Đạt [POL-01–09 và POL-11–18](../components/c12-policy-capability-catalog.md#policy-acceptance). Không để lộ dữ liệu riêng, dùng nguồn chưa duyệt hay bịa hạn. POL-10 dành cho giai đoạn giám sát định kỳ. |
| Chủ doanh nghiệp | Mở “Cải tiến vận hành”, xem biện pháp đã thử và quyết định kênh | Có kết quả so cùng điều kiện hoặc lý do chưa đo được. So VPBank đúng phương thức khi đề yêu cầu, để trống giá chưa biết. |
| Chủ và nhóm pilot | So quy trình cũ, Finora theo luật và Finora có AI trên lô tương đồng | Báo số lô, trung vị phút thao tác, thời gian chờ, công phát sinh, lỗi mới và giờ thực sự tái sử dụng. |

**Dừng** nếu có lỗi an toàn hoặc kết thúc thiếu chứng cứ. **Tiếp tục có giới hạn** nếu còn thiếu kỳ đo hay chưa chứng minh lợi ích. **Chỉ mở rộng** khi các chốt an toàn đều đạt, lợi ích thực đo bù công và chi phí tăng thêm, mô hình tài chính cập nhật vẫn có NPV dương theo BRD. Tách tiền tự về, khoản thu hồi, hoàn khách và sửa sổ. Không quy tiền gốc nhận sớm thành lợi ích ngân hàng.
