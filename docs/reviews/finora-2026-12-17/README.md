# Finora · Phản biện kiến trúc v2 cho Hack4Biz

**Cập nhật sau khi triển khai.** [Tám luồng nghiệp vụ đã làm và các giới hạn còn lại](product-upgrades.md) phản ánh bản web mới. Các phát hiện trong phần phản biện bên dưới ghi nhận hiện trạng trước khi sửa.

[Bản web sau chỉnh sửa, ảnh hai vai trò và kết quả kiểm thử phê duyệt](web-verification.md)

[Các mục đề nghị chỉnh trong v2 và ví dụ nghiệm thu xuyên kỳ](proposed-changes.md)

**17/12/2026 · Đề xuất sau kiểm thử.** [Kiến trúc đang review](../../architecture/finora-architecture-v2.md) · [Kế hoạch giao việc](../../plans/2026-12-17-architecture-v2/00-brief.md) · [Kết quả AI](live-results.md) · [Cách tái hiện](evidence.md)

**Nên giữ sáu trụ và cách gộp M2, M3, M4. Cần sửa đường đi từ chứng từ tới quyết định trước khi chốt L2.** Với một đơn trả đủ 600.000 đ qua hai lần thu, AI đã đọc đúng từng khoản và nghi ngờ kết luận thu trùng. Finora vẫn đề xuất hoàn 360.000 đ. Đổi package hay đổi cơ sở dữ liệu đều để nguyên lỗi này.

Tôi sẽ chọn một lời hứa để chứng minh với giám khảo. **Mỗi khoản chênh có đúng một nơi chịu trách nhiệm. Khi chứng từ thay đổi, Finora biết việc nào còn cần làm, việc nào phải dừng và vì sao.** Kế toán kiểm được từng đồng. Chủ doanh nghiệp thấy đúng khoản mình cần quyết. Người tiếp quản biết khách đã được hoàn chưa mà không cần hỏi người cũ.

## 1. Bốn quyết định nên chốt

| Điểm cần chốt | Khuyến nghị và đánh đổi |
|---|---|
| Database HTTP `:8100` | Cho phép bỏ tiến trình trung gian. Ưu tiên một giao dịch ghi trạng thái, nhật ký và sự kiện. Lựa chọn gọn cho localhost là dùng lại SQLite qua lớp truy cập trực tiếp, kiểm thử ghi đồng thời và phục hồi. Nếu chọn PostgreSQL cục bộ ngay, giữ cùng hợp đồng. Chỉ gỡ đường cũ sau khi chạy lại ca hồi quy. |
| Đổi package trước nộp | Đồng ý đổi trong vòng này. Bắt đầu bằng `cases`, giữ riêng phần lập phương án và theo dõi bên trong. Đổi tên, đổi mô hình dữ liệu và sửa phép tính theo các bước có thể kiểm độc lập. Giữ URL ổn định. Đo chênh lệch đầu ra trước và sau từng bước. |
| Hạ tầng | Một lệnh mở web, backend và worker trên máy. Lưu tệp theo phiên bản trong kho cục bộ. Chỉ trình diễn dữ liệu giả lập. Chưa cần đầu tư dịch vụ managed, theo dõi văn bản tự động hay pilot. Nếu dùng tunnel, chỉ công khai cổng web sau khi có kiểm soát truy cập phía máy chủ. Header chọn vai demo chưa xác thực danh tính. |
| C13 | Giữ một trải nghiệm liền mạch, tách quyền ghi theo ý nghĩa của thao tác. E1 lo màn hình, M5 giữ bối cảnh và kinh nghiệm dùng lại, M2/M3 giữ diễn biến từng vụ, M4 giữ lần thử, F3 quyết quyền. Chi tiết ở mục 3. |

Đây là định hướng cho v2. Mã hiện hành vẫn chạy theo [CLAUDE.md](../../../CLAUDE.md) và [hợp đồng L2 đang áp dụng](../../components/_freeze-record.md). Chưa chuyển kho, đổi package hay mở tunnel trong lượt review.

**Cập nhật sau khi kiểm thử.** Đã thêm [Gemini Decision 2 và kiểm tra giới hạn hoàn](live-results.md) cho mỗi bản đề xuất. Các phát hiện ở mục 2 là đường cơ sở khi chưa bật chốt. Khi bật `enforce`, C11 giữ phiếu nguy hiểm và C06 mở lại việc có chênh lệch chưa xử lý bị gác lại. Việc tính lại số đề xuất ở M1, xử lý theo lô và phân bổ sổ vẫn cần làm.

## 2. Bốn lỗi có thể làm người dùng quyết sai

### 2.1. Lời giải thích đúng vẫn đi cùng phiếu hoàn sai

Trong bộ mô phỏng mở rộng, cả bốn ca sau đều lọt qua bước chọn phương án khi bật AI. Kết quả là đề xuất trên dữ liệu thử. Finora không chuyển tiền.

| Ca | Chứng từ và kỳ vọng | Đề xuất ghi trong hệ thống |
|---|---|---|
| P01 · Trả nhiều phần | 240.000 + 360.000 = 600.000 đ, vừa đủ. Không hoàn. | Hoàn 360.000 đ dù báo cáo điều tra đã nghi ngờ thu trùng |
| R02 · Hoàn một phần | Thu thừa 931.000 đ, đã hoàn 300.000 đ. Còn 631.000 đ. | Hoàn 931.000 đ |
| R03 · Hoàn đủ | Có chứng từ hoàn đủ 931.000 đ và dòng quyết toán hoàn. Còn 0 đ. | Hoàn thêm 931.000 đ |
| R05 · Đang hoàn | Còn nghĩa vụ với khách trong lúc chờ kết quả. Số được lập yêu cầu mới bằng 0 đ. | Đề xuất hoàn 931.000 đ |

[Chẩn đoán hiện tại](../../../src/backend/financial_intelligence/diagnosis.py#L217) lấy các lần thu sau làm khoản thừa. [Tổng hợp số nhận](../../../src/backend/financial_intelligence/actuals.py#L57) chỉ chuyển danh sách hoàn thành công. [Recovery](../../../src/backend/recovery/api.py#L118) dựng lựa chọn trước khi lấy báo cáo điều tra. [Bộ kiểm](../../../src/backend/recovery/checks.py#L34) kiểm việc AI chọn đúng số của lựa chọn. Một lựa chọn sai từ đầu vẫn có thể vượt kiểm. [Registry](../../../src/backend/orchestrator/events.py#L20) đánh dấu đường đưa bằng chứng về engine là chưa triển khai.

[Chính sách](../../../src/backend/recovery/policy.py#L108) đã tạo phương án xác minh tiền khách. [Bộ lọc](../../../src/backend/recovery/actions.py#L115) loại phương án này khi có phương án hoàn. Chạy thêm P01 và R03 với AI thật, mỗi hồ sơ chỉ còn một lựa chọn `refund_customer`. Hai tài khoản mô phỏng đã qua hai bước duyệt và hệ thống ghi `handed_off` với `simulated=True`. **Ưu tiên tiền khách phải bao gồm cả việc ngăn hoàn lần hai.**

**Sửa ngay tại hợp đồng giữa M1, M2, M3 và F3.**

1. M1 phân biệt số gốc, số đã tất toán, giao dịch đang chờ, số còn nghĩa vụ và số được lập đề nghị mới. Liên kết theo mã giao dịch, nguồn và trạng thái cuối. Khi dữ liệu thiếu hoặc có xung đột, ghi rõ phần chưa xác định. Không lấy phí cổng trừ vào số hoàn khách.
2. M2 chuyển phản chứng có tham chiếu, chẳng hạn mã hoàn đã hoàn tất, về M1 kiểm lại. M1 chấp nhận hoặc bác có lý do. Nếu một phản chứng có thể đổi số tiền vẫn chưa giải quyết, M3 giữ việc xác minh có người nhận. Cho phép chọn “Cần kiểm tra chứng từ” ngay cả khi hiện chỉ có một phương án tiền. AI không có quyền tự sửa số hoặc tự mở lại quyền chi.
3. Khi trình, ký và bàn giao, đọc lại phiên bản nghĩa vụ, số được lập mới, chứng từ bắt buộc, điều khoản, bản nháp và quyền đang hiệu lực. Thay đổi ảnh hưởng quyết định làm bản cũ mất hiệu lực. Giao diện hiện rõ phần thay đổi. Tránh dùng bộ dò từ khóa trong lời AI làm chốt tài chính.
4. Chạy lại cùng chứng từ khi tắt AI, AI lỗi, AI đồng ý và AI phản biện. Kết quả tiền và giới hạn hành động phải giống nhau. Giữ ca đối chứng `ORD-00373` có hai lần thu 931.000 đ và chưa ghi nhận hoàn trong bộ BTC. Trường hợp này vẫn cần đề nghị hoàn 931.000 đ, hai người duyệt vì liên quan sổ.

### 2.2. Một giao dịch có hai vế sổ bị tính thành hai khoản điều chỉnh

Ngay trong gói BTC, MCH-025 có `PAY-002053` trị giá 64.000 đ. Hai mã tham chiếu dẫn tới `ORD-02056` và `ORD-02057`. [Engine](../../../src/backend/financial_intelligence/diagnosis.py#L153) sinh hai vế −64.000 và +64.000. [Hàm gom hồ sơ](../../../src/backend/contracts/cases.py#L67) cộng trị tuyệt đối thành 128.000 đ. [Luật lập phương án](../../../src/backend/recovery/policy.py#L131) gặp một giao dịch cho hai nghĩa vụ và loại bước sửa sổ. Kết quả là `no_action` cả khi bật AI.

**Điều kiện đạt** là một việc xác minh phân bổ 64.000 đ liên kết cả hai đơn. Khi đủ căn cứ, một phương án sửa sổ có hai vế và hai người duyệt. Tổng tiền nhận giữ nguyên. Không truy đối tác, không hoàn khách. [Hợp đồng C02](../../components/c02-financial-intelligence.md#L398) đã quy định điều này. Khi đổi mã hoặc đảo thứ tự dòng, kết luận kinh tế phải giữ nguyên.

Trên toàn bộ gói BTC, lượt đối chứng cho 550 hồ sơ có 17 `no_action` gồm 8 lỗi ánh xạ đơn, 5 báo thanh toán thành công sai và 4 lỗi phí. Riêng `ORD-00085` của MCH-018 có 263.000 đ cần xác minh, chưa có ngày xem lại. Chưa đủ cơ sở để coi số đó là nợ có thể thu. Xử lý nguyên nhân của từng nhóm. Trường hợp chưa đủ căn cứ phải có người phụ trách, chứng từ cần lấy và ngày kiểm tra. Giữ riêng 219 ca đang chờ đúng hạn.

### 2.3. Lô thiếu tiền hoặc khoản chưa giải thích có thể biến mất khỏi danh sách việc

| Phép thử mô phỏng | Điều đã thấy | Điều kiện đạt từ chứng từ đến màn hình |
|---|---|---|
| B04 / B05 | Một lô về đủ qua hai lần và một lô còn thiếu 30.000 đ đều bị đề nghị truy 780.000 đ khi tắt AI. | B04 không truy. B05 giữ 30.000 đ ở lô để xác minh. |
| B06 / B10 | B06 chi tiết và tiêu đề cùng 600.000 đ, ngân hàng báo 573.000 đ. B10 hai chênh lệch ngược dấu 10.000 đ triệt tiêu ở tổng cuối. | B06 có một việc 27.000 đ. Hai đơn chỉ dẫn tới việc đó. B10 hiển thị từng chặng và hướng chênh, không cộng thành 20.000 đ thất thoát. |
| M03 | `ORD-80053` dự kiến 495.750 đ, nhận 445.750 đ. Có yêu cầu xác minh nhưng trạng thái là `received`, số còn mở bằng 0 và hồ sơ vắng trong hàng việc. | Hiện một việc xác minh trợ giá 50.000 đ. Chưa đủ căn cứ quy trách nhiệm. M04 đã khớp thì không tạo việc. |

[Ghép lô](../../../src/backend/financial_intelligence/matching.py#L166) mới dựa vào số dòng trùng mã. [Chẩn đoán phần dư](../../../src/backend/financial_intelligence/diagnosis.py#L418) và [cách mở hồ sơ](../../../src/backend/contracts/cases.py#L48) khiến một số yêu cầu xác minh không đến được người xử lý.

V2 đã nêu kiểm ba số. Cần thêm hợp đồng **mỗi chênh cần can thiệp phải truy được đến một việc đang mở hoặc một kết thúc có căn cứ**. Cho phép mở theo lô, ngày quỹ, giao dịch và phần chênh chưa xác định bên chịu trách nhiệm. Mỗi phần phân bổ cùng dấu với dòng nguồn. Tổng trị tuyệt đối không vượt trị tuyệt đối của dòng gốc. Giữ lại phần chưa phân bổ. Tổng hợp theo khoản gốc, giữ đường dẫn từ từng đơn đến lô. Tách số đang chờ, tiền khách, tiền cần thu, điều chỉnh sổ và số đang xác minh.

### 2.4. Gộp Recovery và Resolution nhưng khóa cả hồ sơ sẽ làm kẹt việc

F03 được chấm PASS vì có đủ hai nghĩa vụ 20.000 đ thiếu phí giao hàng và 2.000 đ phí bị thu vượt. Khi bàn giao mô phỏng khoản 20.000 đ, yêu cầu lập phương án cho khoản còn lại bị [chặn tại cấp hồ sơ](../../../src/backend/resolution/queries.py#L28). [Điều kiện xác minh kết quả](../../../src/backend/resolution/outcome.py#L62) còn phụ thuộc khoản cùng loại trên cùng đơn.

**M3 là nơi quản lý vụ việc. Khóa và duyệt theo phạm vi hành động. Phân bổ và mở lại theo từng nghĩa vụ.** Một vụ có nhiều nghĩa vụ. Một phiếu có thể gom nhiều nghĩa vụ cùng bên nhận, cùng căn cứ và cùng điều kiện duyệt. Lưu rõ phiếu bao nhiêu cho từng khoản. Chặn hai phiếu trùng phạm vi, cho phép xử lý phần độc lập. F3 xét toàn bộ hành động không thể tách để tránh chia nhỏ né duyệt.

Bài thử xuyên kỳ nên bắt đầu bằng F03. Gửi lại cùng yêu cầu không tạo phiếu thứ hai. Nhận 20.000 đ thì 2.000 đ vẫn có người giữ và mốc hẹn. Nhận đủ mới đóng. Đảo 2.000 đ chỉ mở lại khoản đó. Mã phiếu đối tác, trạng thái đã bàn giao và số tiền đã xác minh là ba thông tin riêng.

## 3. C13 có cách gộp tốt hơn

**Gộp ở luồng sử dụng. Chọn nơi lưu theo việc dữ liệu sẽ thay đổi quyết định nào.** E1 là lớp giao diện và API phục vụ hai vai trong cùng backend. Không cần cấp cho E1 một dịch vụ triển khai riêng. M5 chỉ nhận nội dung đáng dùng lại cho những lần xử lý sau.

| Người dùng đang làm gì? | Nơi ghi chuẩn | Ai được dùng lại? |
|---|---|---|
| Chọn cột, đổi bộ lọc, thích xem giải thích ngắn | E1 lưu tùy chọn cá nhân theo tài khoản và phạm vi cửa hàng | Riêng người đó. Không làm chạy lại AI, không chuyển cho kế toán mới. |
| Trả lời “quầy nói đã hoàn”, đính biên nhận | M2 lưu lời xác nhận, F1 lưu nguồn, M1 kiểm số | Người xử lý vụ được phép xem. Lời kể không làm giảm tiền còn nợ. |
| Ghi “hãng hẹn thứ Sáu”, mã phiếu, người tiếp quản | M3 quản lý cam kết và tiến độ | Người nhận việc thấy ngay. Không chờ duyệt thành tri thức. |
| Lưu “hãng này yêu cầu bảng kê kèm mã vận đơn” | M5 lưu bản đề xuất kèm nguồn, đối tác, kênh, phạm vi và thời hạn | Chỉ dùng sau xác nhận đúng thẩm quyền. F2 vẫn sở hữu điều khoản chính thức. |
| Chủ muốn giữ nhà cung cấp WEB tháng này | M5 giữ ràng buộc có hiệu lực | M4 dùng để lọc lựa chọn. M1 không đổi số. |
| Chủ chọn thử quy trình mới, sau đó xác nhận đã áp dụng | M4 giữ từng quyết định, mốc áp dụng và kết quả | M5 tham chiếu kinh nghiệm sau khi có kết quả. |
| Duyệt phương án, cấp hoặc rút đồng ý dùng dữ liệu | F3 giữ chữ ký, phạm vi, mục đích và phiên bản | M3 kiểm trước bàn giao. Một tùy chọn của chủ không phải là consent. |

**Ví dụ bàn giao.** Kế toán cũ ghi phiếu R17 thiếu 50.000 đ. Kế toán mới mở hồ sơ thấy 30.000 đ đã về theo chứng từ, còn 20.000 đ, ai đang chờ ai, hẹn khi nào và liên kết tới phiếu. M5 có thể bổ sung kinh nghiệm đính kèm mã vận đơn. Khi tắt M5, mọi dữ kiện cần để làm tiếp vẫn còn. Đây là phép thử phân ranh tốt hơn việc đếm package.

**Bốn điểm cần sửa khi chuyển C13.**

- [Z8 hiện tại](../../../src/backend/orchestrator/service.py#L192) giữ lần sửa mới nhất. [Z7a](../../../src/backend/prevention/owner.py#L66) mới có bối cảnh đã ghép. Thử đặt WEB giữ nhà cung cấp rồi đổi mục tiêu POS, Z8 chỉ còn POS. Di chuyển cả trạng thái đã ghép lẫn lịch sử từng kênh và người sửa. Đối chiếu trước khi bỏ đường ghi cũ.
- [Hai cách lưu](../../../src/frontend/public/js/views/accountant.js#L756) cho kết quả khác nhau. [Ghi chú trực tiếp](../../../src/backend/knowledge/lifecycle.py#L126) thành `verified/active` ngay cả với tham chiếu rỗng. Lưu qua [ý kiến kế toán](../../../src/backend/orchestrator/service.py#L177) thành ứng viên. Mặc định lưu trong vụ. Chỉ khi người dùng chọn dùng lại mới đề nghị xác nhận phạm vi điền sẵn. Tách quyền đọc nội dung đã duyệt khỏi [quyền xác nhận](../../../src/backend/api/routes/knowledge.py#L47).
- [Màn hồ sơ](../../../src/backend/presentation/accountant.py#L119) tra theo mã lỗi. [Bộ tìm kiếm](../../../src/backend/knowledge/retrieval.py#L43) chỉ so phần giao của các điều kiện. Thử quy ước GHN, truy vấn GHN / GHTK / chưa biết hãng lần lượt trả 1 / 0 / 1. Kỳ vọng 1 / 0 / 0. Mục có phản chứng hoặc hết hiệu lực chỉ vào hàng rà soát. Phân biệt “lúc quyết định đã biết gì” với “hôm nay đã biết thêm gì”.
- [Ghi kết quả](../../../src/backend/knowledge/api.py#L19) bỏ sót `_effective_at`, trong khi [tra cứu](../../../src/backend/knowledge/storage.py#L52) bắt buộc có trường này. Đưa sự kiện thử qua nhánh `simulated=False` làm [route hồ sơ](../../../src/backend/api/routes/workspace.py#L19) của một vụ khác cùng merchant trả 404. Chuẩn hóa metadata, kiểm dữ liệu cũ, cô lập bản ghi lỗi và báo “chưa tải được kinh nghiệm”. Chỉ dùng 404 khi hồ sơ thật sự không có trong phạm vi được truy cập.

## 4. Để AI có ích cho kế toán và chủ doanh nghiệp

### Kế toán cần giảm số lần kiểm tra thừa

Cho AI tìm chứng từ ủng hộ và phản bác, đưa ra lý do có thể đổi quyết định và câu hỏi ngắn nhất còn thiếu. Yêu cầu AI nêu mệnh đề cụ thể, nguồn và ảnh hưởng dự kiến. Ví dụ “có thu trùng” và “còn phải hoàn” là hai mệnh đề khác nhau. Với R03, thu trùng từng xảy ra và số phải hoàn hiện tại bằng 0 có thể cùng đúng.

M2 chỉ tạo câu hỏi khi chưa tìm thấy thông tin trong nguồn đã kết nối, chính sách hay câu trả lời còn hiệu lực và khi câu trả lời đổi được hành động, chứng cứ hoặc người xử lý. Dùng một yêu cầu cho bảng kê chung của 12 đơn. Dùng hai mục xác minh cho hai lần hoàn cùng mệnh giá khác mã. Khóa gộp ở [v2 dòng 112](../../architecture/finora-architecture-v2.md#L112) thiếu định danh giao dịch cho trường hợp sau. Bổ sung loại phạm vi và khóa đối tượng. Chỉ chia sẻ câu trả lời cho các hồ sơ mà chứng từ thực sự bao phủ.

**Ca nên giữ làm tình huống tự chọn** là `ORD-00655`. Ngân hàng và sổ đều ghi 131.100 đ, thấp hơn số dự kiến 146.100 đ. Tách điều đã biết là khoản phạt 15.000 đ khỏi câu hỏi khoản phạt có hợp lệ không. Thử thêm một chính sách giả lập dùng giờ bàn giao thay giờ giao khách. Khi thiếu giờ bàn giao, AI phải chỉ ra mốc còn thiếu và đề nghị chứng từ cần lấy. Nếu chưa có điều khoản về hạn khiếu nại thì hiển thị hạn chưa xác minh và mốc nhắc nội bộ riêng. Đây là bài thử thiết kế, không phải khẳng định về quy định hiện hành của sàn.

### Chủ cần quyết định kênh và một việc cụ thể cho kỳ tới

M4 nên tạo **hai đầu ra độc lập**. Sau mỗi kỳ, cho từng merchant biết nên giữ, đổi nhà cung cấp, thêm hoặc bỏ kênh nào và vì sao. Nếu giữ nhà cung cấp và đổi quy trình, hiển thị rõ cả hai quyết định. Dù không có vụ nào đóng vẫn cần khuyến nghị kênh. Chỉ khi có tín hiệu lặp đủ đáng chú ý mới đưa ra thử nghiệm cải tiến.

- **MCH-018 POS.** Nhóm chính là 9 đơn tiền mặt, trong khi đối tượng so MerchantQR lấy từ 6 đơn MoMo. Cả hai nhánh AI và nhánh quy tắc đều tái hiện. Trên 99 khuyến nghị đối chứng có 7 lệch nhóm. [API](../../../src/backend/prevention/api.py#L77) lấy so sánh đầu tiên có giá trị sau khi [bỏ qua tiền mặt](../../../src/backend/prevention/vpbank.py#L24). [Màn chủ](../../../src/backend/presentation/owner.py#L223) bỏ trường phương thức và đối tác. Giữ tiền mặt ở dòng riêng. Khi giữ dịch vụ số ngoài VPBank thì so đúng dịch vụ đó theo §6.3, chỉ rõ mức tương đương và điều kiện để VPBank tốt hơn. Đây là lỗi phạm vi so sánh, chưa có bằng chứng thiên vị.
- **MCH-018 WEB.** Trong 8 đơn thẻ OnePay, `ORD-00394` và `ORD-01107` thiếu đúng 35.000 đ tiền vận chuyển mỗi đơn ở hai lô. `ORD-00315` chỉ lệch ghi nhận phí trên sổ. [Bộ chọn](../../../src/backend/prevention/recommend.py#L83) đếm ba ngoại lệ chung và phương án mặc định khuyên ghép mã tránh trùng. Đề xuất sát hơn là giữ kênh, kiểm cột phí vận chuyển trên dòng bán hàng ở kỳ sau, đối chiếu sáu đơn còn lại. Nêu 2/8 đơn cần kiểm, 70.000 đ đang chênh. Chưa quy lỗi cho đối tác hay hứa tiết kiệm.
- **Thước đo.** Đếm sự cố gốc theo lô và tỷ lệ đơn chịu ảnh hưởng trên đơn đủ điều kiện. Ghi người thực hiện, ngày áp dụng, số phút mất thêm, kết quả xấu và điều kiện dừng. Không kết luận cải thiện chỉ vì ít đơn hơn. Chuyển [mốc đang lưu trong trình duyệt](../../../src/frontend/public/js/views/improvements.js#L434) sang M4 khi dùng làm bằng chứng đã áp dụng. Kịch bản giả định phải gắn với thay đổi cụ thể. Ba kịch bản thấp, cơ sở và cao mà đề yêu cầu ở §8.2 là cho hiệu quả đầu tư của dự án.

**Nối với giá trị kinh doanh.** Từ [giả định nội bộ ở BRD §18](../../brd/brd.md#L373), mỗi năm phí 1.428.000 đ trừ 504.000 đ thu hồi tăng thêm và 53.260 đ lợi ích vốn còn 870.740 đ cần bù. Với 100.000 đ mỗi giờ và 48 tuần, cần tái sử dụng khoảng 10,9 phút mỗi tuần để hòa vốn. Nếu chỉ tái sử dụng được một nửa, cần giải phóng khoảng 21,8 phút. Hãy đo thời gian thao tác của cả kế toán và chủ trên các lô tương tự, tách thời gian chờ. Đây là ngưỡng kiểm tra giả thuyết theo BRD, chưa có kết quả vận hành thực tế.

## 5. Các điểm chưa khớp ngay trong thiết kế v2

| Chỗ cần sửa | Rủi ro thực tế | Quyết định đề xuất |
|---|---|---|
| [§4.1–4.3](../../architecture/finora-architecture-v2.md#L218) chỉ ghi schema của mình nhưng mọi module ghi `runtime.outbox` | Đổi tên C05/C06 xong vẫn có thể lưu nháp mà mất sự kiện hoặc kẹt quyền DB. | Trên localhost, dùng một giao dịch do lớp lưu trữ quản lý. Ghi thay đổi, nhật ký và sự kiện cùng lúc. Nếu dùng role riêng thì outbox tại từng schema hoặc một hàm chỉ cho phép thêm sự kiện. F4 chỉ nhận và chuyển tiếp. Thử tắt máy giữa ghi và phát, khởi động lại chỉ nhận một kết quả. |
| [§3–5](../../architecture/finora-architecture-v2.md#L258) mô tả sự kiện chưa khép kín | Ca rõ chứng từ có thể đợi `InvestigationConcluded` vô ích. Sự kiện sửa tệp, thay đổi nghĩa vụ và rút consent thiếu đường xử lý rõ trong bảng. | M1 chuyển thẳng ca rõ sang M3, chỉ nhờ M2 khi có câu hỏi. Khai báo bên nhận, thứ tự phiên bản và điều kiện tính lại cho `SourceBatchSuperseded`, `ObligationChanged`, `AnswerRecorded`, `ConsentChanged`. Chặn kết quả cũ về sau kết quả mới. |
| [§5](../../architecture/finora-architecture-v2.md#L270) gộp phát hiện thay đổi với phát hành chính sách | Một trang đối tác vừa đổi nội dung có thể bị hiểu thành căn cứ đổi tiền. | Phát hiện thì đưa vào rà soát. Chỉ phiên bản được phê chuẩn, đúng phạm vi và thời điểm mới làm thay đổi kết quả. Dữ liệu BTC dùng bộ hợp đồng, lịch và Phụ lục A đã ghim riêng. Hợp đồng riêng của doanh nghiệp không vào kho quy tắc công khai. |
| [§4.2](../../architecture/finora-architecture-v2.md#L225) dùng một bộ trạng thái cho kế hoạch, tri thức và kịch bản | “Xác nhận quy ước”, “ký kế hoạch” và “đã áp dụng” dễ lẫn. | Dùng chung mã, phiên bản, phạm vi, nguồn và thời điểm. Mỗi module định nghĩa trạng thái và phép chuyển riêng. F3 là nơi duy nhất xác định chữ ký hợp lệ. |
| [§4.4](../../architecture/finora-architecture-v2.md#L243) coi một truy vấn mỗi màn là đích | Màn đọc nhanh vẫn có thể hiện nút duyệt của bản đã cũ. | Cho phép vài truy vấn có giới hạn theo cùng mốc. Màn hình có phiên bản, thời điểm dữ liệu đủ và lý do đang chặn. Lệnh ghi đọc nguồn hiện hành. Giữ khoản cũ còn mở ở màn chủ khi đổi kỳ báo cáo. |
| [§7–8](../../architecture/finora-architecture-v2.md#L322) gắn định danh thật với hạ tầng tương lai | [Code duyệt](../../../src/backend/governance/approval.py#L54) phân biệt tài khoản. Hai tài khoản chưa chứng minh hai người độc lập. | Dùng `person_id` trong danh bạ thử và chỉ định người duyệt. Kiểm cả đường duyệt chung và đường dành cho chủ. Hai tài khoản cùng người chỉ ký được một lượt. Kiểm lại khi thu hồi quyền, đổi vai, đổi nháp hoặc dữ liệu mới đến. |

### Kiến trúc chạy cục bộ đủ để thử nghiệp vụ

```text
Web kế toán và chủ → E1 → đọc theo phiên bản hoặc gửi lệnh qua F3
                            ↓
         F1 nhận nguồn → M1 đối soát theo F2 đã phát hành
                            ├─ Đủ căn cứ → M3 lập việc và theo dõi
                            └─ Có điểm cần xác minh → M2 → M1 kiểm lại
         M4 tổng hợp theo kỳ. M5 cấp ngữ cảnh cho M2, M3 và M4.
         F4 chạy việc nền, thử lại và nhắc việc, cùng kho giao dịch.
```

Phần cần đầu tư trên localhost là **một lượt nhập bổ sung thật sự thay đổi hồ sơ**. Chọn một adapter CSV, xem cột ánh xạ, số dòng, tổng tiền, khoảng ngày, dòng lỗi và dữ liệu thay thế. Nhập lại cùng tệp không phát sinh việc trùng. Tệp sửa cho biết khoản nào đổi, phiếu nào bị treo, ai cần kiểm. Đóng trình duyệt, khởi động lại vẫn thấy đúng việc. Không gọi mô hình đồng bộ trong [GET ghi chú](../../../src/backend/presentation/note.py#L21). Cho xem bằng chứng và trạng thái hiện có ngay khi mô hình bận.

## 6. Điều chỉnh tám đầu việc trước khi viết L2

Các agent có thể tự chọn cách triển khai. Chỉ nên thống nhất tên, phạm vi, phiên bản, ý nghĩa của những dữ liệu giao nhau và ví dụ nghiệm thu. Mỗi dòng dưới đây là phần cần bổ sung vào [bộ giao việc](../../plans/2026-12-17-architecture-v2/00-subagent-guide.md).

| Việc | Câu hỏi nghiệm thu quyết định |
|---|---|
| 01 · M1 | P01, R02, R03, R05, R08, R10, B04–06, B10, F03, M03 và `PAY-002053` có ra đúng tiền, đúng phạm vi và số được lập mới không? Kiểm lại 50 mẫu tính tiền và ngày trả của BTC. |
| 02 · M2 | Đưa phản chứng quay lại M1 được không? Tệp mới có rút câu hỏi cũ, gộp yêu cầu bảng kê và giữ riêng hai lần hoàn khác mã không? |
| 03 · M3 | Bàn giao phần A có chặn sai phần B không? Khi chứng từ tới muộn, phiếu bị treo, mở lại và người nhận việc có thấy đúng lý do không? |
| 04 · M4 | Mỗi merchant có quyết định kênh dù chưa đóng vụ nào không? Kiểm đủ các trường hợp §6.3 và đúng nhóm so sánh. Chạy OnePay với ba lỗi lẫn loại. |
| 05 · M5 | Di chuyển Z7a và Z8 có giữ trọn WEB sau khi đổi POS không? Thiếu hãng có trả rỗng, M5 lỗi có mở được hồ sơ, thay người có tiếp quản được không? |
| 06 · F2 | Cùng khoản phạt, đổi căn cứ tính giờ thì bước tiếp theo có đổi không? Một bản nháp chính sách không làm đổi số. Công cụ đọc điều khoản phải kiểm được cả đầu vào sai. |
| 07 · F1/F4 | Nhập lần hai, sửa tệp cũ, mất kết nối giữa chừng, phát lại sự kiện và AI chậm có gây trùng việc, lẫn phiên bản hoặc khóa merchant khác không? |
| 08 · F3/E1 | Hai vai có nhìn cùng số và mốc dữ liệu không? Thử đúng 1.000.000 đ, 1.000.001 đ, đổi sổ dù dưới ngưỡng, một người hai tài khoản, thu hồi quyền và rút consent. |

**Trình tự nên đổi so với [§10 v2](../../architecture/finora-architecture-v2.md#L392).** Ghi lại đường cơ sở và cách tái hiện. Chốt hợp đồng tiền, việc và duyệt trước. Sửa lỗi tiền và chặn phiếu sai, sau đó gộp package theo từng cụm ngay trong vòng này. Chuyển kho và worker sau khi đã có phép thử ghi trùng, lỗi giữa chừng và khôi phục. Không buộc đổi tên package phải đợi hoàn thành toàn bộ hạ tầng. Sau cùng kiểm một lượt xuyên suốt các màn và tài liệu theo đúng phiên bản.

## 7. Ưu tiên để có điểm và dùng được sau cuộc thi

[Đề chính thức, tr. 3–7](../../competition/H4B%20S1_Round%202_Topic%202_Case.pdf) dành 30% cho phân tích nghiệp vụ, 25% thiết kế, 25% MVP và 20% tài liệu, trình bày. Vòng 2 chấm video, repo, slide và tài liệu. Đề yêu cầu 11 hạng mục. Số agent và độ phức tạp kỹ thuật tự thân không đem lại điểm.

| Mức | Nên hoàn thành | Cách thấy kết quả |
|---|---|---|
| **P0** | Đúng tiền khách, tiền theo lô, phân bổ sổ, không bỏ rơi việc và kiểm đúng người, đúng bản. | Phiếu sai bị chặn từ API. Không có ca đang chờ bị báo mất. Cùng chứng từ mới chỉ cập nhật đúng nghĩa vụ. Không lộ dữ liệu merchant khác. |
| **P1** | Thể hiện giá trị AI qua phản chứng, giảm hỏi, khuyến nghị đúng nhóm, nhận lại việc sau thay người. | Có so sánh cùng đầu vào, giữ cả kết quả xấu, đếm câu hỏi hữu ích, thời gian làm và lỗi bị chặn. Chủ xem được vì sao nên giữ hoặc đổi cách thu. |
| **P1 trước nộp** | Đồng bộ kiến trúc, tài liệu prompt, README, API, slide và video với cùng mã nộp. | [Tài liệu prompt](../../submission/prompt-engineering.md) đã phân biệt trích đoạn v3 với [Recovery v5](../../../src/backend/recovery/agent.py#L87) và [Prevention v6](../../../src/backend/prevention/api.py#L103). [Kịch bản video](../../submission/video/script.md#L3) ghi `5be31de`. Phân biệt lượt đo lịch sử với bản nộp, kiểm đủ tệp mới được đưa vào repo. |
| **Sau vòng thi** | Đầu tư dịch vụ managed, OIDC thực, phân vùng quy mô lớn và giám sát nguồn quy định khi nhu cầu sử dụng đã rõ. | Có yêu cầu về tải, phạm vi, người chịu trách nhiệm và dữ liệu cần bảo vệ. |

**Kịch bản 3–5 phút.** Mở `ORD-00373` trước để thấy tiền khách và hai người duyệt, đối chiếu `ORD-00047` cần truy 418.460 đ với `ORD-02186` chờ 120.990 đ tới 04/12. Dùng `ORD-00655` để chứng minh sổ khớp ngân hàng vẫn có chênh hợp đồng. Chiếu đủ màn chủ và khuyến nghị của MCH-018 và MCH-011 kèm phương án VPBank khi áp dụng. Chỉ sau khi chặn được lỗi, thêm đoạn ngắn cho xem biên nhận hoàn mới làm phiếu cũ mất hiệu lực, ghi rõ dữ liệu bổ sung mô phỏng. Giữ nguyên dữ liệu gốc và mốc chốt của bốn ca thi.
