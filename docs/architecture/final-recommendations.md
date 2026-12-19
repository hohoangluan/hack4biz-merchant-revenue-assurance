# Finora · Bản góp ý cuối về kiến trúc, cá nhân hóa và Policy Agent

**14/12/2026 · Bổ sung thiết kế Policy Agent ngày 16/12/2026** · Đối chiếu mã nguồn tại `58c132b` cùng thay đổi trong thư mục làm việc. Các mục **Đã kiểm** mô tả hành vi quan sát được. Các mục **Đề xuất** là thiết kế mục tiêu, chưa thay hợp đồng L2 hoặc hành vi của ứng dụng.

**Cập nhật 19/12.** [Phạm vi đã chạy](implementation-map.md#policy-now) gồm kho hợp đồng, tra cứu đối tác và luồng Điều tra, Thu hồi hỏi Policy riêng. [Tệp thực hành](../examples/policy/README.md) minh họa quyền của kế toán và chủ. Các nhận xét ngày 14–16/12 bên dưới giữ nguyên thời điểm đánh giá.

> **Kế toán mở một đơn thiếu 35.000 đ phí giao hàng.** Finora đã biết đơn thuộc cửa hàng nào, khách trả qua đâu và lô nào liên quan. Màn hình nên mở sẵn hai dòng cần so, chỉ ra lần trước cùng cửa hàng gặp gì và phần nào vẫn chưa được chứng minh. Nếu đủ dữ liệu, kế toán bắt đầu kiểm tra ngay với **0 câu hỏi**.

**Quyết định quan trọng nhất** là để Finora học trong lúc người dùng làm việc. Lần đầu kết nối, trả kết quả đối soát trước. Trong quá trình xử lý, ghi nhận nguồn nào có ích, cách kế toán giải quyết và kết quả thực tế. Khi gặp lại tình huống, dùng hiểu biết đó để chọn chứng từ, bước tiếp theo và cách giải thích phù hợp với cửa hàng. Số tiền, quyền thao tác và điều kiện duyệt vẫn do các thành phần nghiệp vụ kiểm soát.

**Từ nguyên nhân đến phương án xử lý.** Investigation xác minh nguyên nhân dựa trên chứng từ. [Policy Agent](#policy-agent) cung cấp hướng giải quyết, điều kiện và căn cứ cho từng hướng. Recovery chọn phương án phù hợp với nghĩa vụ đã được C02 xác nhận và hoàn cảnh cửa hàng. C12 lưu quy định theo phiên bản, C14 lưu kinh nghiệm riêng của cửa hàng.

[Thứ tự chỉnh sửa](#priorities) · [Minh chứng](#evidence) · [Tri thức cần giữ](#memory) · [Khi nào hỏi](#questions) · [Kinh nghiệm kế toán](#experience) · [Thiết kế L3](#design) · [Policy Agent](#policy-agent) · [Tự tìm và cập nhật](#updates) · [Nghiệm thu](#acceptance)

<a id="priorities"></a>

## 1. Nên sửa gì trước?

| Ưu tiên đề xuất | Thay đổi | Khi nào xem là đạt |
|---|---|---|
| P0 · Tiền khách | C02 phân biệt trả nhiều phần, thu vượt, thông báo lặp, trạng thái hoàn từng lần thu. C05 kiểm lại nghĩa vụ trước khi lập hoặc dùng lại bản nháp. | P01 trả đủ, R02 còn 631.000 đ, R03 còn 0 đ, R08 còn 623.000 đ. R05 và R10 đang chờ hoàn nên chặn lệnh mới. |
| P0 · Tiền cửa hàng | So tổng chi tiết, tiêu đề lô và tổng sao kê có dấu. Giữ khoản chung kỳ ở cấp lô. C05/C06 theo dõi từng nghĩa vụ đến khi có chứng cứ kết thúc. | B06 thiếu 27.000 đ ở lô, B10 giữ cả hai chênh lệch ngược dấu. F03 còn hai khoản 20.000 đ và 2.000 đ. Thiếu căn cứ thì còn việc xác minh, người phụ trách và ngày xem lại. |
| P0 · Giới hạn tri thức | C14 và các nơi sử dụng kiểm tra phạm vi, hiệu lực và bằng chứng. Ngăn một gợi ý cũ khiến Agent bỏ qua nghĩa vụ mới, đổi hạn hợp đồng hay trì hoãn tiền khách. | Quy ước GHN không xuất hiện cho GHTK. Đơn COD ORD-80038 còn hạn được chờ, ORD-80039 quá hạn được truy. Ca đang mở chỉ có giá trị tham khảo khi điều tra. |
| P1 · [Policy Agent](#policy-agent) | C12 tra căn cứ cho từng nguyên nhân, lưu theo phiên bản và phát hiện thay đổi. C05 kiểm điều kiện trước khi chọn phương án. | [Cùng một khoản phạt](#penalty), đổi mốc tính phạt thì Recovery đổi hướng xử lý. Thiếu căn cứ thì nêu việc xác minh ngay. Bản đã duyệt còn phù hợp được dùng lại mà không cần tra web. |
| P1 · Bớt hỏi | Tự dựng hồ sơ và hiện trạng, nối bối cảnh chủ đã xác nhận, gom yêu cầu cùng nguồn, lưu quy ước từ thao tác xử lý. | Kế toán mới nhận bàn giao tìm được chứng từ và lý do của lần trước. Câu hỏi đã trả lời còn hiệu lực không xuất hiện lại. |
| P1 · API và tài liệu | Giữ ba tiến trình frontend → backend → database qua HTTP/JSON. Dùng chung lớp gọi HTTP phía frontend, gom các lượt đọc DB và mô tả route thực bằng OpenAPI. | Kiểm đủ route, quyền, phiên bản và lỗi. Đo lại hàng đợi MCH-018 trên cùng điều kiện. Lượt kiểm trước ghi nhận 21 lượt gọi DB cho một yêu cầu. |
| P2 · Hiệu quả cá nhân hóa | So cùng hồ sơ khi bật và tắt từng nguồn tri thức. Mở rộng theo bằng chứng về thời gian tiết kiệm và lỗi tránh được. | Báo cả ca tốt lên, ca xấu đi và ca nên trả kết quả trống. |

**Điểm xuất phát.** [52 tình huống mô phỏng](../../datasets/merchant-scenarios/README.md) cho 25 ca đạt tiêu chí, 20 ca cần xem lại và 7 ca thiếu kết quả cấp lô trong [lần đo đã lưu](../../datasets/merchant-scenarios/results.csv). Đây là bộ thử có chủ đích. Giữ riêng số liệu nghiệm thu của BTC.

**Đường đọc tài liệu.** [BRD](../brd/brd.md) giữ nhu cầu và tiêu chí kinh doanh. [Overview](../finora-system-overview.md) giữ ranh giới toàn hệ thống. [C14](../components/c14-business-knowledge.md) quy định quyền và trách nhiệm của Business Knowledge. [Bản đồ triển khai](implementation-map.md) dẫn tới mã đang chạy. [Review ban đầu](architecture-review-2026-12-14.md) lưu cách tái hiện lỗi và phạm vi L3. [Review kỹ thuật](financial-intelligence-knowledge-api-review.md) lưu số đo, tổ chức thư mục, giao thức và [mẫu OpenAPI cho hai route](case-workspace.openapi.yaml).

<a id="evidence"></a>

## 2. Đã kiểm trên Finora hiện tại

**C14 đã có mã và kiểm thử.** Dòng “chưa triển khai” ở đầu tài liệu L2 phản ánh thời điểm viết. Hiện có hồ sơ, hợp đồng hiệu lực, quan sát, cảnh báo, xác nhận, phiên bản và tìm ca tương tự. Bốn điểm dưới đây quyết định khả năng cá nhân hóa.

| Chỗ đã kiểm | Hệ quả và thay đổi đề xuất |
|---|---|
| [Hồ sơ](../../src/backend/knowledge/profile.py) tổng hợp loại hình, kênh, số đơn, tài khoản che số và hợp đồng. `context_ref` hiện là `None`. [C10](../../src/backend/orchestrator/service.py) đã ghi câu trả lời chủ ở Z8, [C07](../../src/backend/prevention/owner.py) hợp nhất chúng theo từng kênh ở Z7a. | Dùng lại bối cảnh theo kênh và phiên bản. Cần phân biệt kênh có hợp đồng với kênh phát sinh giao dịch, tiền chưa biết với 0 đ. Không suy mục tiêu của chủ từ doanh số. |
| [Giao diện kế toán](../../src/frontend/public/js/views/accountant.js) có “Lưu thành ghi chú chờ xác nhận”. [C10](../../src/backend/orchestrator/service.py) chuyển ghi chú này thành ứng viên chủ yếu theo mã lỗi, với `source_refs=[]`. [Ghi chú trực tiếp](../../src/backend/knowledge/lifecycle.py) lại có thể có hiệu lực ngay khi người có quyền lưu. | Khi người dùng muốn lưu, điền sẵn đối tác, bước lỗi, chứng từ, điều kiện và phạm vi. Phân biệt ghi cho một hồ sơ, đề nghị tái sử dụng và xác nhận thành quy ước. |
| [Tìm tri thức](../../src/backend/knowledge/retrieval.py) chỉ so các trường cả hai phía cùng có. Thử trong bộ nhớ với ghi chú WEB × GHN × COD quá hạn cho MCH-902. Tìm bằng mã lỗi và WEB trả về 1 mục, thêm GHTK trả 0, đổi sang MCH-901 trả 0. [C05](../../src/backend/recovery/agent.py) còn lọc theo phương án trước khi cho trích dẫn. | Thiếu đối tác có thể đưa ghi chú hẹp vào danh sách ứng viên. Kiểm điều kiện áp dụng ngay khi dựng ngữ cảnh chung. Chưa có bằng chứng rằng C05 đã dùng sai ghi chú trong thử nghiệm này. |
| [C04](../../src/backend/investigation/human.py) đã gộp câu hỏi trong một hồ sơ, kiểm tra trường thiếu. [C14](../../src/backend/knowledge/retrieval.py) trả cả mục có cờ `needs_review` nếu vẫn đang hoạt động. | Mở rộng gộp theo nguồn còn thiếu giữa nhiều hồ sơ. Tách mục chờ rà soát khỏi ngữ cảnh dùng để khuyến nghị. |

### Dữ liệu cho thấy cần cho phép trả về rỗng

Đo lại bằng code, AI tắt, 40 merchant BTC, mốc 02/12/2026. Trong 331 hồ sơ có mã chính khác `IN_TRANSIT`, 273 có ít nhất một kết quả khi lấy tối đa 3 ca trước. **112 hồ sơ có kết quả đầu chỉ khớp kênh, khoảng tiền hoặc ngày trong chu kỳ**. Chỉ 21 kết quả đầu trùng mã. Có 8 hồ sơ tìm được ít nhất một ca trong ba kết quả khớp đồng thời mã, đối tác, kênh và bước lệch.

Lượt review trước ghi 272 thay vì 273. Ba lượt chạy lại ở phiên làm việc này cùng cho 273. Chưa xác định nguyên nhân lệch một hồ sơ. Đây là số đếm thuộc tính, chưa có nhãn chuyên gia để tính độ chính xác. Đòi trùng cả bốn trường cho mọi tác vụ sẽ bỏ qua nhiều kinh nghiệm kiểm tra hữu ích. Đưa ca gần nhất vào mọi câu trả lời cũng dễ gây hiểu nhầm.

Trong 274 quan sát lịch sử tại mốc 31/10 đối chiếu đến 02/12 của gói BTC, không có kết quả được C14 xác nhận đã giải quyết. Giai đoạn này nên tập trung vào **rút ngắn đường tìm chứng từ và tránh hỏi lặp**. Chưa đủ căn cứ dùng số lần tiền về trễ để khuyên cửa hàng tiếp tục chờ.

<a id="memory"></a>

## 3. Đề xuất hồ sơ doanh nghiệp cập nhật theo từng kỳ

Mỗi cửa hàng cần trả lời được ba câu khi bắt đầu ca làm việc. Hôm nay có việc gì thay đổi? Với từng việc, người trước đã kiểm tra thế nào? Điều gì cần hỏi đúng người trước khi tiếp tục?

| Phần cần biết | Finora có thể tự lấy ở đâu | Cách dùng cho cửa hàng này |
|---|---|---|
| **Mô hình kinh doanh** | C01 lấy loại hình, ngành, kênh khai báo, tài khoản nhận tiền đã che. C02 cho biết kênh có giao dịch, quy mô quan sát và độ phủ. | Mở đúng kênh phát sinh vấn đề. Không hỏi chủ kê lại danh sách kênh. Chỉ hiện kênh hoạt động trong khoảng đang xem khi nói về tỷ trọng. |
| **Luồng tiền và điều khoản** | C12 cung cấp đối tác, phương thức, phí, ngày hiệu lực, lịch chi và chứng từ cần có. C02 cung cấp liên kết đã xác nhận. | Đặt đúng dòng hợp đồng cạnh lô cần kiểm. Truy lại giao dịch cũ bằng hợp đồng hiệu lực tại thời điểm giao dịch. |
| **Hiện trạng vận hành** | C01 cung cấp kỳ dữ liệu và nguồn thiếu. C02/C06 cung cấp khoản đến hạn, tiền khách, hồ sơ chờ đối tác, ai đang giữ việc. Tính lại sau mỗi lần nhập hoặc thay đổi trạng thái. | Hiện mốc cập nhật từng nguồn và việc mới phát sinh từ lần xem trước. Nếu sao kê mới tới hôm qua, ghi rõ giới hạn khi nói về hôm nay. |
| **Kinh nghiệm kế toán** | Dựa vào chứng từ kế toán đã bổ sung, bước sửa kết luận, lý do trả hồ sơ, phản hồi đối tác và cách giải quyết đã xác nhận. | Gợi ý mở đúng báo cáo, cột cần so, mã cần gửi, người nhận và ngoại lệ. Kế toán khác tiếp quản được quy trình. |
| **Kết quả và phản ví dụ** | C06 ghi việc đã làm và thời điểm. C02 xác nhận biến động có chứng từ. C14 lưu liên kết tới cả ca thành công, thất bại, tự về và còn mở. | Nêu kết quả cùng mẫu số và khoảng thời gian. Một lần bị trả hồ sơ vì thiếu mã vận đơn giúp bổ sung danh sách kiểm tra cho lần sau. |
| **Bối cảnh chủ doanh nghiệp** | Dùng câu trả lời đã xác nhận, ràng buộc từng kênh, lý do bác phương án và thời hạn xem lại. | Nếu chủ muốn thu nhanh nhưng giữ nhà cung cấp, ưu tiên cải thiện quy trình hiện tại. Không hỏi lại nếu cùng điều kiện và còn hiệu lực. |
| **Tùy chọn cá nhân** | Lựa chọn hiển thị của từng người, như mặc định xem theo hãng hay theo ngày. | Ghi nhớ cho người đó trong cửa hàng đó. Một người thường xem COD không có nghĩa cả doanh nghiệp ưu tiên COD. |

**Ranh giới cửa hàng.** Hiện mã `merchant_id` là phạm vi tin cậy trong sandbox. Một doanh nghiệp có nhiều điểm bán cần thêm liên kết điểm bán đã được xác thực trên chứng từ và quyền truy cập. Khi chưa có liên kết, chỉ cá nhân hóa tới merchant, kênh và đối tác đã xác định được. Không đoán chi nhánh từ địa chỉ, tên chủ hay số tài khoản. Một kế toán quản lý nhiều merchant vẫn có các bộ nhớ tách biệt.

**Kinh nghiệm chung của nghề kế toán** nên được biên soạn thành hướng dẫn có nguồn, người phụ trách và phiên bản ở C12, ví dụ thứ tự đối chiếu lô với sao kê. Phiên bản riêng của cửa hàng ở C14 chỉ bổ sung cách vận hành tại chỗ. Không đưa hồ sơ, ghi chú hoặc kết quả của doanh nghiệp khác vào Agent. Khi quy ước nội bộ mâu thuẫn hợp đồng, giữ nguyên hợp đồng và đưa quy ước ra rà soát.

### Cách học khi cửa hàng chưa có lịch sử xử lý

**Ngày đầu.** Từ dữ liệu đã kết nối, dựng sơ đồ kênh → phương thức → đối tác → tài khoản nhận đã che → kỳ quyết toán. Đánh dấu liên kết chưa chắc chắn. Nếu cửa hàng đã cung cấp quy trình bàn giao hoặc tệp đối soát mẫu cho mục đích này, trích trước các bước, cột tham chiếu và ngoại lệ kèm vị trí nguồn để kế toán sửa nhanh. Có thể dùng Finora dù chưa đưa thêm tài liệu.

**Sau từng kỳ.** So cùng kênh, đối tác và điều khoản với các kỳ đủ dữ liệu trước của chính cửa hàng. Theo dõi tỷ lệ hồ sơ thiếu chứng từ, thời gian chờ từng bên và dạng lỗi lặp. Nếu mới đổi hợp đồng hoặc sao kê chưa đủ, ghi rõ kỳ chưa so được. Không kết luận hoạt động tốt lên chỉ vì số đơn giảm.

**Khi có thay đổi tạm thời.** Ví dụ chủ báo trong tháng này cần ưu tiên tiền về trước ngày trả nhà cung cấp. Chỉ lưu mục tiêu và thời hạn người đó xác nhận. Đưa khoản sắp đến hạn vào phần chủ cần xem, giữ nguyên nghĩa vụ với khách. Hết kỳ thì dừng ưu tiên tạm. Đừng suy ra khó khăn dòng tiền từ một lần chủ xem báo cáo.

<a id="questions"></a>

## 4. Đề xuất cách hỏi ít mà thu được thông tin có giá trị

### Chỉ hỏi khi biết câu trả lời sẽ làm thay đổi việc gì

1. **Xác định quyết định đang chờ.** Có cần tra soát, cần chứng từ gì, ai xử lý hay phương án nào phù hợp? Nếu hai câu trả lời dẫn tới cùng một bước, bỏ câu hỏi.
2. **Tìm trước khi hỏi.** Đọc chứng từ và liên kết đã xác nhận, hợp đồng, hồ sơ hiện hành, quy ước còn hiệu lực, câu trả lời trước và yêu cầu đã gửi. Khi dữ liệu nguồn mâu thuẫn, trình hai nguồn cùng điểm mâu thuẫn.
3. **Xác định người giữ thông tin.** Sao kê do ngân hàng cung cấp, báo cáo COD do hãng giữ, quy trình nội bộ do kế toán biết, giới hạn đổi kênh do chủ quyết. Với bên ngoài, chuẩn bị yêu cầu để người có quyền kiểm tra và gửi.
4. **Hỏi ngay tại thao tác.** Hiện điều đã biết, phần thiếu, lý do cần và lựa chọn ngắn gồm “chỉ lần này”, “áp dụng cho các lần sau” nếu phù hợp, “chưa rõ”. Cho phép sửa nội dung gợi ý. Mặc định giới hạn trong hồ sơ đang xử lý.
5. **Dùng lại đúng phạm vi.** Sau câu trả lời, chỉ tính lại hồ sơ chịu ảnh hưởng. Hiển thị điều gì đã thay đổi. Nếu có chứng từ mới, C01 tiếp nhận và C02 kiểm lại trước khi cập nhật số tiền.

| Tình huống | Cách Finora nên xử lý | Khi nào hỏi lại |
|---|---|---|
| Mở lần đầu khi đã có hồ sơ và nguồn dữ liệu | Hiện ngay kênh có giao dịch, nguồn còn thiếu, khoản cần chú ý. Không có bảng hỏi bắt buộc để điền hồ sơ. | Chỉ hỏi khi thiếu thông tin làm đổi một quyết định cụ thể. |
| 12 đơn thiếu cùng một bảng kê GHN trong một kỳ, ví dụ mô phỏng | Một yêu cầu có 12 hồ sơ liên quan. “Còn thiếu bảng kê GHN kỳ này. Bạn có thể tải tệp lên hay đã yêu cầu hãng gửi?” | Tệp chỉ giải thích 10 đơn thì còn 2 đơn cần xử lý. Không hỏi lại 10 đơn đã đủ. |
| Kế toán bổ sung mã vận đơn sau khi hãng trả hồ sơ | Điền sẵn quy ước từ thao tác vừa xong. “Lần sau khi tra COD qua GHN trên WEB, thêm mã vận đơn vào danh sách kiểm tra?” | Đã xác nhận thì áp dụng đúng phạm vi. Nếu chọn một lần, không lưu lâu dài. |
| Chủ đã chọn giữ nhà cung cấp ở WEB | Loại phương án bị bác còn hiệu lực. Nếu hai phương án khả thi đổi thứ tự theo mục tiêu, hỏi “Ở WEB, tháng này anh/chị ưu tiên tiền về sớm hay giảm phí?” | Mục tiêu hết hiệu lực, chủ chủ động đổi hoặc phương án phát sinh ràng buộc mới. |
| Khoản hoàn đang chờ, người dùng chưa rõ | Dừng đề xuất hoàn mới, tạo việc kiểm tra trạng thái tại cổng, ghi người theo dõi và mốc kiểm lại. | Có trạng thái mới hoặc tới mốc kiểm. Không biến im lặng thành đồng ý. |

**Gộp câu hỏi theo sự kiện cần biết.** Khóa dùng lại gồm merchant, phạm vi áp dụng, loại thông tin, đối tượng hoặc nguồn cần lấy, kỳ, người có quyền trả lời và phiên bản điều kiện liên quan. Ví dụ cùng một bảng kê thì có thể gộp. Hai khoản hoàn cùng mệnh giá nhưng khác mã giao dịch phải xác minh riêng. Khi tệp đến, kiểm từng liên kết trước khi đóng yêu cầu. Một câu trả lời “đã yêu cầu hãng gửi” chỉ đổi trạng thái theo dõi.

**Ngân sách tương tác thử nghiệm.** Mục tiêu 0 câu bắt buộc để hoàn thiện hồ sơ khi bắt đầu, tối đa 1 gợi ý lưu kinh nghiệm trong một thao tác, và 0 câu lặp khi câu trả lời còn hiệu lực. Hiện việc khẩn trước. Gom gợi ý ít quan trọng vào cuối ca, cho phép bỏ qua hoặc tắt. Các bước cần chứng từ, xác nhận quyền và phê duyệt vẫn bắt buộc theo luồng hiện hành. Đây là mục tiêu thiết kế cần đo khi thử với người dùng.

<a id="experience"></a>

## 5. Biến kỹ năng của kế toán thành kinh nghiệm có thể bàn giao

**Ví dụ minh họa.** Một kế toán ghi “lô GHN bị trả vì thiếu mã vận đơn”. Finora nên giữ riêng ba điều. Hồ sơ này bị trả theo phản hồi nào? Cần làm gì cho các hồ sơ tương tự? Sau khi bổ sung, tiền đã về nhờ hành động nào và có chứng cứ hay chưa?

| Thành phần của một quy ước đề xuất | Ví dụ điền sẵn từ công việc |
|---|---|
| Phạm vi và điều kiện | MCH-902 · WEB · GHN · COD đã thu, quá hạn, chưa khớp chuyển khoản. Chỉ áp dụng với quy trình và phiên bản hợp đồng phù hợp. |
| Bước làm và lý do | Lấy mã vận đơn trên phiếu gửi, đối chiếu với cột tương ứng trong bảng kê hãng trước khi lập yêu cầu. Lần trước hồ sơ thiếu mã này. |
| Ngoại lệ và điều kiện dừng | Còn hạn thì theo dõi. Đã có báo có một phần thì chuyển sang kiểm tra chênh lệch lô. Nếu thiếu mã thì mở yêu cầu bổ sung. |
| Nguồn, người xác nhận, thời hạn | Liên kết phản hồi của hãng và chứng từ nếu có, ghi người xác nhận, ngày bắt đầu, phiên bản trước, mốc xem lại và thay đổi nào làm mất hiệu lực. |
| Kết quả | Đếm riêng lần áp dụng, hồ sơ được tiếp nhận, bị trả lại, tiền đã khớp và việc còn mở. Có thể được hãng tiếp nhận mà vẫn chưa nhận tiền. |

Quy ước và phản hồi ở bảng trên là **giả định minh họa**. Gói MCH-902 có dữ liệu về tiền và ticket, chưa chứng minh hãng từng trả hồ sơ vì lý do này.

### Ghi nhớ trong lúc làm việc

- **Chỉ quan sát.** Khi kế toán mở báo cáo, sửa mã lỗi, bổ sung tệp, bác đề xuất hoặc nhận phản hồi, giữ sự kiện nghiệp vụ cần thiết kèm phiên bản. Một lần bấm hay mở tệp không đủ chứng minh một cách làm đúng. Không cần thu toàn bộ lịch sử thao tác.
- **Đề nghị lưu.** Khi có dấu hiệu tái sử dụng, cho xem trước điều kiện, hành động, ngoại lệ và số hồ sơ có thể áp dụng. Có thể đề nghị ngay từ một lần xử lý có lý do rõ ràng. Kế toán chủ động lưu cũng được. Không tự kích hoạt vì gặp nhiều lần.
- **Xác nhận một lần.** Người có quyền xem và chấp nhận nội dung đã điền thì ghi phiên bản đó. Nếu chỉ đánh dấu để xem sau, lưu ở hàng chờ. Tránh bắt cùng một người xác nhận cùng nội dung hai lần. Xác nhận quy ước độc lập với ký duyệt thao tác tài chính.
- **Kiểm lại sau áp dụng.** Dẫn đến đúng hồ sơ đã sử dụng quy ước, phiên bản và kết quả. Gặp phản ví dụ, tạm dừng khuyến nghị dựa trên nội dung bị nghi ngờ. Người phụ trách có thể thu hẹp điều kiện, sửa hoặc ngừng dùng. Giữ lịch sử để giải thích quyết định trước đây.
- **Khi đổi nhân sự.** Kế toán mới nhận danh sách việc mở, quy ước đã xác nhận, ví dụ thành công và ngoại lệ còn vướng. Tùy chọn cá nhân và ghi chú riêng tuân theo quyền của người tạo. Không sao chép sang cửa hàng mới khi người đó đổi nơi làm.

### Ba cửa hàng sẽ thấy ba kết quả khác nhau

| Dữ kiện đã kiểm | Cách hiển thị đề xuất |
|---|---|
| **MCH-018 · WEB · ONEPAY**, tái hiện tại 14/10. ORD-00394 và ORD-01107 đều thiếu phí giao hàng 35.000 đ. C14 xếp ORD-00394 đầu tiên cho ORD-01107, điểm khớp 1, kết quả còn mở. | “Cửa hàng đã gặp cùng lỗi ở ORD-00394. Mở hai dòng quyết toán của đơn này để so phí giao hàng.” Đưa sẵn STL-00877-001/002 cho ORD-01107 và liên kết đối chiếu lần trước. Không hỏi hãng, không gộp tiền, không nói đã đòi thành công. |
| **MCH-011 · Shopee**, ORD-00655 tại 02/12. Phạt 15.000 đ, giao sớm 20 phút so với cam kết. Truy vấn không trả ca tương tự. | Hiện dòng phạt STL-00513-006, hai mốc giao hàng và hạn khiếu nại chưa xác minh. Xem [cách Policy và Recovery xử lý khoản phạt này](#penalty). Không kéo kinh nghiệm ONEPAY của MCH-018 sang. |
| **MCH-902 · WEB · GHN** mô phỏng tại 02/12. ORD-80034 đã nhận 501.200 đ sau khi đóng ticket. ORD-80035 cũng đóng ticket nhưng còn thiếu 511.050 đ. ORD-80038 vẫn trong hạn. | Mở sao kê cho đơn đầu, giữ việc tra soát cho đơn thứ hai, đặt lịch kiểm lại đơn thứ ba vào 03/12. Không hỏi lại ticket đã đóng chưa. Không quy tiền về cho hành động của kế toán khi thiếu bằng chứng. |

Hai ví dụ đầu dùng [UC-I và UC-D trong BRD](../brd/brd.md). Ví dụ thứ ba dùng [bộ COD mô phỏng](../../datasets/merchant-scenarios/results.csv). Các câu hiển thị là mẫu đề xuất.

<a id="design"></a>

## 6. Đề xuất L3 cho luồng đọc, học và hỏi

### 6.1 Luồng xử lý và trách nhiệm

| Bước | Ai giữ dữ liệu và thực hiện việc gì | Điều kiện dừng |
|---|---|---|
| Nhận hồ sơ | C13 gửi yêu cầu qua HTTP/JSON. C11 xác định người, vai trò và phạm vi. C10 ghim merchant, phiên bản dữ liệu, hợp đồng, thời điểm và tác vụ. | Sai quyền thì từ chối trước khi lấy tri thức. Không lấy merchant từ lời nhắc của mô hình. |
| Dựng hiện trạng | C01/C02/C06 cung cấp trạng thái đã công bố. C12 cấp điều khoản. C14 đọc qua C09, tạo bản tổng hợp trong Z11 theo nguồn bị thay đổi. | Dữ liệu thiếu hoặc cũ phải có nhãn. C14 gặp lỗi thì vẫn trả đối soát cùng giới hạn có thể xác định. |
| Nối bối cảnh chủ | C10 nhận thay đổi ở Z8, C07 hợp nhất theo kênh ở Z7a. C14 lưu tham chiếu có phiên bản tới bối cảnh phù hợp, kèm nguồn xác nhận từng trường. | Không coi bản cập nhật một trường là toàn bộ hồ sơ. Nếu phiên bản chưa đồng bộ, bỏ gợi ý phụ thuộc trường đó. |
| Chọn ngữ cảnh | C14 tạo phần đọc V10 theo tác vụ. C03/C05/C07 nhận các mục được phép, nguồn, điểm giống và khác, việc còn thiếu. | Trả rỗng nếu sai phạm vi, có xung đột, hết hạn, chưa được xác nhận hoặc không đủ liên quan. |
| Hỏi hoặc tiếp tục | C04 đối chiếu yêu cầu xác minh với tri thức, câu trả lời và nguồn đang chờ. C13 hiển thị yêu cầu đã gộp. C05 chỉ chọn trong phương án hợp lệ. | Quy ước xử lý không đóng được yêu cầu có chứng từ. Mọi hành động ảnh hưởng tiền hoặc sổ vẫn qua C11. |
| Ghi nhận và học | C10 chuyển sự kiện đã lưu tới C14. C14 ghi quan sát hoặc ứng viên. Người có quyền xác nhận, sửa hay bác qua C13. C09 lưu phiên bản, C11 lưu nhật ký. | Sự kiện gửi lại không tạo bản sao. Nếu phiên bản đã đổi, tải lại trước khi xác nhận. |

### 6.2 Lưu tối thiểu để giải thích và dùng lại

Các trường dưới đây là **đề xuất logic**, chưa phải tên cột hoặc hợp đồng API đang chạy. Ưu tiên mở rộng mô hình đã có trong [C14 §5](../components/c14-business-knowledge.md) và [C04](../components/c04-human-verification.md).

| Dữ liệu | Trường cần thiết | Vòng đời |
|---|---|---|
| Hồ sơ và hiện trạng | `merchant_id`, `release_id`, `as_of`, phạm vi nguồn, `context_ref`, phiên bản policy, các chỉ số C02 kèm trạng thái biết/chưa biết | Dựng lại từ dữ liệu công bố. Giữ cả mốc nghiệp vụ và mốc hệ thống biết thông tin. |
| Quy ước và kinh nghiệm | `item_id@version`, phạm vi, điều kiện áp dụng và loại trừ, hướng dẫn, nguồn, người xác nhận, `valid_from`, `valid_to`, phụ thuộc hợp đồng, trạng thái | Giả thuyết ở hàng chờ. Khi có xung đột hoặc đổi điều khoản liên quan, tạm ngưng dùng đúng mục đó. Bản mới thay thế bản cũ. |
| Yêu cầu thông tin | Khóa gộp, quyết định bị ảnh hưởng, hồ sơ thành viên, người giữ thông tin, trạng thái, `answer_ref`, hạn dùng, mốc xem lại | Theo dõi riêng chưa hỏi, đã yêu cầu, chưa rõ, đã trả lời, đã đủ chứng từ và hết hạn. Chỉ đóng phần đã xác minh. |
| Dấu vết quyết định | `case_key`, tác vụ, phiên bản đã dùng, lý do chọn hoặc loại, hành động thực tế, `outcome_ref`, bằng chứng kết quả | Đo ảnh hưởng của từng phiên bản. Tách sự kiện quan sát, mô phỏng, người xác nhận và bằng chứng tiền về. |

**Hai mốc thời gian.** Khi tái hiện quyết định ngày 14/10, loại cả ghi chú viết ngày 20/10 dù ghi chú nói về giao dịch tháng 9. Khi xử lý hôm nay, có thể hiện ghi chú mới với nhãn thời điểm, nhưng không sửa lại điều người xử lý đã biết ngày 14/10. Hồ sơ, chỉ số và tri thức phải tuân theo cùng mốc xem. Không dùng tệp đáp án hoặc dữ liệu mô phỏng để cải thiện hồ sơ thực.

### 6.3 Chọn đúng phần tri thức cho từng Agent

**Lọc trước khi xếp hạng.** Kiểm merchant, vai trò, thời điểm biết, thời hạn, trạng thái, phụ thuộc hợp đồng và mục đích sử dụng. Một quy ước có ghi điều kiện nào thì hồ sơ phải xác nhận được điều kiện đó. Chưa biết hãng không có nghĩa là mọi hãng đều phù hợp. Có thể dùng quy ước toàn cửa hàng nếu đã chủ động xác nhận phạm vi rộng. Khi hai quy ước mâu thuẫn, chỉ dùng phần không tranh chấp và đưa phần còn lại cho đúng người xem.

| Tác vụ | Dữ liệu đưa vào Agent | Điều kiện dùng |
|---|---|---|
| C03 · Điều tra | Điểm lệch đầu tiên, nguồn thiếu, quy trình liên quan, tối đa hai ca đối chiếu kèm điểm khác nhau | Ưu tiên cùng cơ chế và bước lệch. Có thể dùng ca chưa đóng để gợi chỗ tìm. Trùng kênh, số tiền hoặc ngày chi đơn thuần không đủ. |
| [C12 · Policy Agent](#policy-agent) | Nguyên nhân, đối tác, dịch vụ, mốc nghiệp vụ và tham chiếu hợp đồng được phép đọc | Xác định căn cứ cho từng hướng xử lý. Chỉ tra ngoài bằng thông tin công khai. Kinh nghiệm ở C14 không xác lập quyền khiếu nại. |
| C05 · Xử lý | Nghĩa vụ hiện tại, bên chịu trách nhiệm, [hướng xử lý và căn cứ từ Policy](#answer), chứng từ, hạn và kết quả đã chứng minh | Kiểm cùng chiều tiền, loại nghĩa vụ, đối tác và điều khoản liên quan. Chỉ mô tả kết quả khi có chứng cứ. Không khuyên chờ chỉ vì một lần tiền về sau. |
| C07 · Tư vấn chủ | Chỉ số theo kỳ, mức đầy đủ của dữ liệu, mục tiêu và ràng buộc còn hiệu lực, lý do từng bác, điều kiện xem xét lại | Cho thấy mục tiêu nào làm thay đổi phương án. Nếu thiếu mục tiêu, đưa phương án theo từng giả định hoặc hỏi một lựa chọn có tác động. |
| C13 · Giải thích cho người dùng | Điều Finora đã biết, nguồn, mốc cập nhật, bước tiếp theo và cách sửa | Kế toán thấy từng chứng từ. Chủ thấy tác động và quyết định cần mình. Ghi chú riêng tuân theo quyền đọc. |

Giới hạn hai ca ở C03 là giả định thử nghiệm. Chọn một ca gần nhất và một phản ví dụ nếu có ích. Giữ cách tìm theo thuộc tính có thể giải thích. Chỉ cân nhắc tìm kiếm ngữ nghĩa khi đã có tập nhãn cho thấy bỏ sót kinh nghiệm do khác cách diễn đạt. Mọi văn bản lấy từ ghi chú hay tài liệu đối tác chỉ là dữ liệu để đọc, không cấp quyền thực thi. Che thông tin người mua và chỉ chuyển trường cần thiết.

**Điểm cần sửa riêng cho gợi ý chờ.** [C14](../../src/backend/knowledge/harvest.py) hiện xét tổng cỡ mẫu và có ít nhất một độ trễ tự về đã xác minh. [C05](../../src/backend/recovery/agent.py) có thêm các điều kiện chặn, nhưng đang so số ngày làm việc với số ngày lịch. Đề xuất thống nhất lịch, công bố số ca tự về đã chứng minh trên tổng số ca đủ thời gian theo dõi, tách ca còn mở và chỉ cho chờ khi còn an toàn về hạn tra soát. Chưa xác minh hạn thì không lấy lịch sử làm lý do trì hoãn.

### 6.4 Những chỗ cần đổi cùng nhau

1. [Hồ sơ C14](../../src/backend/knowledge/profile.py), [dựng tri thức](../../src/backend/knowledge/build.py), [bối cảnh chủ](../../src/backend/prevention/owner.py) và [C10](../../src/backend/orchestrator/service.py) cần cùng hiểu phiên bản, phạm vi từng kênh và tín hiệu thiếu dữ liệu.
2. [Lọc tri thức](../../src/backend/knowledge/retrieval.py), [vòng đời](../../src/backend/knowledge/lifecycle.py), [C03](../../src/backend/investigation/api.py), [C05](../../src/backend/recovery/api.py) và [ghi chú hồ sơ](../../src/backend/presentation/note.py) cần dùng chung điều kiện truy xuất. Kiểm tra mốc tái hiện trước khi lấy thời gian hiện tại.
3. [C04](../../src/backend/investigation/human.py), [route tri thức](../../src/backend/api/routes/knowledge.py), [route của chủ](../../src/backend/api/routes/owner.py) và [giao diện kế toán](../../src/frontend/public/js/views/accountant.js) cần giữ phạm vi, nguồn, phiên bản và lựa chọn lưu. Tận dụng `GET business-profile`, `GET cases/{key}/questions`, `POST context`, `POST knowledge/notes` và `POST knowledge/{id}/confirm` dưới `/api/merchants/{mid}`. Cơ chế gộp nhiều hồ sơ và lưu có điều kiện là phần mở rộng cần đặc tả.
4. Khi đổi hợp đồng liên thành phần, ghi thay đổi vào §12 của tài liệu liên quan theo [quy trình L2](../components/_freeze-record.md), kiểm lại nơi đọc, [đặc tả API](../submission/api-spec.md), kiểm thử và trạng thái trong bản đồ triển khai. Bản góp ý này chưa mở lại hợp đồng đã chốt.

<a id="policy-agent"></a>

## 7. Policy Agent cung cấp căn cứ và hướng giải quyết cho Recovery

**Đối chiếu ngày 19/12.** [Bản đang chạy](implementation-map.md#policy-now) đã có phân giải cục bộ, giải thích bằng AI và duyệt phụ lục riêng. Phát hành quy trình nội bộ tùy doanh nghiệp, tự tra web và theo dõi nguồn công khai là đề xuất.

<a id="internal-external"></a>

### Phân biệt Internal Policy và External Policy

**Internal Policy** trả lời ai xử lý, cần bổ sung chứng từ gì, nhắc khi nào và khi nào chuyển cấp. Chỉ quy trình có chủ sở hữu, phạm vi và phiên đã ban hành mới ràng buộc. Kinh nghiệm kế toán ở C14 có thể gợi ý cách làm. C11 vẫn là nơi duy nhất quyết định quyền và ngưỡng phê duyệt.

**External Policy** gồm hai nhóm. Tài liệu chính thức công khai có thể tra qua S09 sau khi có cổng kiểm soát. Hợp đồng và phụ lục song phương chỉ tra trong phạm vi bên ký. Một văn bản bên ngoài không mặc nhiên là tài liệu công khai. Chỉ bản đã thẩm định cho đúng mục đích mới làm căn cứ.

Ví dụ, cửa hàng muốn rà soát trong ngày nhưng chưa biết hạn khiếu nại của sàn. Recovery giao kế toán kiểm ngay, để trống hạn đối tác và chỉ rõ điều khoản còn thiếu. Nếu hai nguồn chưa phân định được, chuyển đúng phần mâu thuẫn cho người phụ trách. [Thiết kế F2](../components-v2/f2-policy-grounding.md) quy định cách tìm lại, lưu phiên, thu hồi và kiểm thử từng nhánh.

**Đề xuất nghiệp vụ.** Phần này kết nối [kinh nghiệm kế toán của cửa hàng](#experience) với quy định có nguồn, giữ ranh giới của [C12](../components/c12-policy-capability-catalog.md#policy-agent) và [C05](../components/c05-recovery-agent.md). Các ví dụ bên dưới minh họa đích thiết kế, gồm cả phần chưa triển khai.

> **Giao sớm 20 phút, sao sàn vẫn trừ 15.000 đ?** Investigation tìm thấy đúng dòng phạt và hai mốc giao hàng. Policy chỉ ra khi nào được phản đối, khi nào cần yêu cầu giải trình, gửi cho ai và cần chứng cứ gì. Recovery chọn hướng phù hợp với hồ sơ, soạn nội dung và giao việc cho kế toán theo quyền.

**Policy chịu trách nhiệm về nghiệp vụ của từng hướng giải quyết.** Trong thiết kế đích, khi thiếu căn cứ công khai, Agent tự tìm, đối chiếu, lưu vào cơ sở dữ liệu và tiếp tục xử lý câu hỏi đang chờ. Một tiến trình định kỳ [phát hiện quy định mới và rà lại các hướng xử lý](#updates) ngay cả khi chưa có hồ sơ hỏi đến. Recovery quyết định áp dụng hướng nào cho từng nghĩa vụ cụ thể.

**Tiêu chí thành công** là hai hồ sơ có cùng nguyên nhân nhưng khác điều kiện sẽ nhận hai phương án phù hợp. Kế toán nhìn thấy lý do chọn, việc cần làm, hạn, người phụ trách và đường dẫn tới đúng điều khoản. Số văn bản Agent tìm được không đo được kết quả này.

[Policy trả gì](#answer) · [Khoản phạt 15.000 đ](#penalty) · [Shopee, GHN và thuế](#examples) · [Tự tìm và cập nhật](#updates) · [Cách kiểm chứng](#checks)

### 7.1 Một ca đi qua ba Agent

**Hai lần hỏi khác nhau.** [Policy Agent](agent-architecture.md#policy) xây dựng [nguồn nội bộ từ PDF và OCR, nguồn ngoài từ tra cứu có kiểm soát](../components-v2/f2-policy-grounding.md#source-building). C03 hỏi khi còn đang kiểm các giả thuyết, C05 hỏi sau khi có kết quả điều tra. Cả hai chỉ nhận câu trả lời theo nhiệm vụ qua C10. [Hợp đồng hỏi đáp](../components-v2/f2-policy-grounding.md#two-consumers) quy định cùng phiên đầu vào, mục đích riêng và cách xử lý khi nguồn thay đổi.

| Ai | Nhận gì và quyết định gì | Chuyển tiếp |
|---|---|---|
| **Investigation → Policy qua C10** | Đưa các giả thuyết cạnh tranh. Hỏi điều kiện, mốc áp dụng, ngoại lệ và chứng từ có thể bác từng giả thuyết. | C12 trả bộ phép kiểm theo điều khoản. Giao khách sớm chưa đủ bác việc bàn giao cho hãng trễ. |
| **Investigation · C03** | Đối chiếu dữ liệu để giải thích vì sao lệch. Tách sự kiện đã chứng minh khỏi giả thuyết và phần còn thiếu. C02 kiểm chứng kết luận tài chính, số tiền và nghĩa vụ. | C10 gắn báo cáo điều tra với đúng hồ sơ, phiên dữ liệu, chứng từ và phần nghĩa vụ đang xét. |
| **Recovery · C05** | Từ nguyên nhân đã xác minh, yêu cầu Policy cung cấp các hướng giải quyết. Ví dụ, với khoản phạt giao trễ này, cửa hàng có thể làm gì để lấy lại tiền hoặc làm rõ khoản trừ? | Nhờ C10 chuyển yêu cầu sang Policy. Cung cấp đối tác, kênh, dịch vụ, chủ thể, sự kiện có chứng từ, thời điểm và phiên hợp đồng trong phạm vi được cấp. |
| **Policy · C12** | Từ nguyên nhân, tự xác định các vấn đề cần tra và lập các hướng xử lý có điều kiện. Kiểm riêng quy định lúc phát sinh, thời hạn thực hiện quyền và thủ tục gửi hôm nay. | Trả các hướng xử lý qua C10 cho Recovery. Mỗi hướng liên kết với từng `PolicyAnswer`, chỉ ra điều kiện, nguồn, các bước, điểm bị chặn và cách chuyển sang hướng khác. |
| **Recovery · C05** | Lọc lựa chọn trước khi xếp ưu tiên. Xét tiền khách, rủi ro lỡ hạn, chứng cứ, việc đã mở và kinh nghiệm phù hợp của cửa hàng. | Đề xuất một bước chính, lý do, phương án thay thế nếu điều kiện đổi, bản nháp và mốc kiểm lại. C11 kiểm quyền và phê duyệt. C06 theo dõi đến khi có chứng cứ kết quả. |

**Khi nguyên nhân mới là giả thuyết**, Recovery có thể hướng dẫn bảo toàn chứng từ và yêu cầu xác minh ngay nếu có nguy cơ lỡ hạn. Dữ liệu mới trở lại C01–C03 để kiểm. Nếu điều khoản vừa xác minh làm thay đổi cơ sở tính tiền, C10 chuyển C02 đánh giá lại và Recovery dùng kết quả mới. Policy và Recovery không tự sửa số tiền.

<a id="answer"></a>

### 7.2 Recovery cần nhận được gì từ Policy?

Mỗi hướng xử lý trong hướng dẫn nghiệp vụ có điều kiện áp dụng, lý do loại trừ và bước thay thế. Các ý dưới đây cụ thể hóa [PolicyQuery và PolicyAnswer ở C12 §7.3](../components/c12-policy-capability-catalog.md), chưa thay đổi hợp đồng phần mềm.

| Recovery cần quyết định | Phần Policy phải trả có căn cứ |
|---|---|
| Khiếu nại, yêu cầu giải trình, theo dõi hay chuyển chuyên môn? | Quyền và nghĩa vụ của từng bên, điều kiện kích hoạt, ngoại lệ, điều kiện buộc dừng hoặc chuyển hướng. Tách quy định bắt buộc, điều khoản hợp đồng, thủ tục của đối tác và khuyến nghị nghiệp vụ. |
| Liên hệ đúng ai? | Bên có tư cách yêu cầu, đơn vị tiếp nhận, kênh và biểu mẫu áp dụng, cách bổ sung vào phiếu đang mở. Nếu thiếu ủy quyền, chỉ ra người cần xác nhận. |
| Còn bao lâu? | Với từng mốc, ghi loại mốc, sự kiện bắt đầu và chứng từ, đơn vị, lịch, múi giờ, cách đếm, gia hạn và ngoại lệ. Tách mốc sớm nhất, hạn nộp, hạn bổ sung, thời gian phản hồi và lịch nhắc nội bộ. Chỉ tính hạn bằng quy tắc đã kiểm và sự kiện đã xác minh. |
| Lập hồ sơ thế nào? | Danh mục chứng từ bắt buộc và khuyến nghị, điều kiện thay thế, hướng dẫn trình bày, căn cứ cho từng bước. Recovery đối chiếu với tệp đang có, chỉ yêu cầu phần thiếu làm thay đổi quyết định. |
| Có thể dựa vào câu trả lời này không? | Từng ý có trạng thái, đơn vị ban hành, điều/khoản, đường dẫn hoặc tham chiếu nội bộ, phiên bản, hiệu lực, thời điểm biết, lần kiểm gần nhất và điều kiện chưa chứng minh. |

**Gói trả lời theo từng nguyên nhân.** Đề xuất nhóm các câu trả lời cùng tác vụ thành `resolution_paths[]`. Đây là cách trình bày logic để đánh giá thiết kế. Mỗi hướng phải dẫn ngược về các ý đã kiểm và loại hành động được C12 công bố. Hướng nghiệp vụ mới chưa có khả năng thực hiện trong hệ thống sẽ được đưa ra thẩm định. Recovery chỉ lập hành động thuộc danh mục được phép.

| Thành phần của một hướng | Ví dụ minh họa khi Investigation xác minh sàn trừ sai phí vận chuyển |
|---|---|
| Mục đích và điều kiện | Đề nghị điều chỉnh phí trên sàn. Đúng dịch vụ, đúng loại phí, có chứng cứ cho chênh lệch và đủ điều kiện khiếu nại. |
| Căn cứ từng ý | Biểu phí áp dụng chứng minh cách tính. Chính sách tiếp nhận chứng minh kênh và hạn. Chứng từ số dư cho biết mốc thực tế. Mỗi ý có tham chiếu riêng. |
| Trình tự và hồ sơ | Đối chiếu dòng trừ, biểu phí và dữ liệu tính cước. Tìm phiếu trùng. Nếu chưa có phiếu, chuẩn bị bản nháp cho đúng đầu mối. Ghi người theo dõi và hạn bổ sung sau khi nộp. |
| Ngoại lệ và hướng thay thế | Đã có phiếu thì bổ sung. Thiếu ngày ghi số dư thì lấy lịch sử số dư ngay. Có căn cứ hết hạn tuyến chuẩn thì kiểm thủ tục ngoại lệ hoặc chuyển người phụ trách, không tự hứa khả năng thu hồi. |
| Điều kiện kết thúc | Phân biệt đối tác chấp nhận điều chỉnh với bút toán điều chỉnh và tiền thực nhận. C06 theo dõi từng bước, C02 xác nhận kết quả tài chính. |

Chỉ dùng `resolved` cho đúng ý đã đối chiếu với bản phát hành. `candidate` chờ thẩm định, `conflict` cần người phân xử, `insufficient` chỉ rõ phần thiếu, `denied` dừng trong phạm vi bị từ chối. Biết quy trình khiếu nại vẫn có thể chưa biết hạn của đơn cụ thể. Không suy ra được phép chờ từ một trường hạn trống.

<a id="penalty"></a>

#### Cùng khoản phạt, Recovery sẽ làm gì khác?

**Đã chạy với dữ liệu giả lập BTC.** Đơn `ORD-00655` của MCH-011 ngày 25/09/2026, hẹn 10:51:44, giao 10:31:44. Dòng `STL-00513-006` trừ 15.000 đ với mô tả phạt giao trễ. Tại mốc 02/12/2026, tắt AI, chạy điều tra rồi lập đề xuất trong bộ nhớ, kết quả là `PAYOUT_NETTING`, `dispute_penalty`, `deadline=None`, `deadline_risk=True`, `deadline_basis=review`. Đây là bản nháp trong sandbox. Không có yêu cầu nào được gửi ra ngoài.

| Policy cung cấp cho Recovery | Phương án Recovery nên chọn · các nhánh đề xuất |
|---|---|
| Chưa có điều khoản phạt, mốc tính và hạn phản đối. Đây là điểm xuất phát của ví dụ. | Soạn yêu cầu giải trình ngay. Đính kèm dòng phạt và hai mốc, yêu cầu người quản lý kênh kiểm thông báo phạt, mã lý do, kênh và hạn trong ngày. Giữ nguyên khoản đang đối soát. |
| Giả sử bản đã duyệt xác nhận mốc giao cho khách là căn cứ, chứng từ đúng đơn, đủ điều kiện và còn hạn. | Lập nháp phản đối 15.000 đ qua đúng kênh, gắn điều khoản, bằng chứng, hạn và người duyệt. Nếu đã có phiếu cùng nội dung thì bổ sung vào phiếu đó. |
| Giả sử quy định tính theo lúc bàn giao cho hãng, thiếu biên nhận lấy kiện. | Tìm biên nhận hoặc bản quét lúc bàn giao. Chuyển lại Investigation kiểm mốc mới. Việc khách nhận sớm chưa chứng minh cửa hàng bàn giao đúng giờ. |

**Mẫu Recovery trả kế toán khi còn thiếu căn cứ**

> Sàn trừ 15.000 đ vì giao trễ. Khách nhận sớm 20 phút so với giờ hẹn. Mình đã ghép dòng phạt với đơn và hai mốc giao. Việc cần làm hôm nay là lấy thông báo phạt để kiểm tra sàn tính theo giờ bàn giao hay giờ khách nhận và còn hạn phản đối hay không. Nếu đã mở phiếu, bổ sung chứng từ vào phiếu đó.

<a id="examples"></a>

### 7.3 Ba nhóm tình huống để thử với quy định thực tế

Nguồn công khai dưới đây được đối chiếu ngày 16/12/2026 để thiết kế ca thử. Chưa có bản nào được phát hành vào Finora. Giữ riêng [quy tắc sandbox](../competition/topic-2-reading-guide.md) khi chạy bộ đề. Hạn khiếu nại sai phí vận chuyển không áp sang [khoản phạt giao trễ ở mục 7.2](#penalty).

#### Tiền Shopee chưa về ngân hàng

[Điều khoản dịch vụ Shopee, bản đăng 22/09/2026, mục 10.2–10.3 và 11.2](https://help.shopee.vn/portal/4/article/77243) tách hai chặng. Với dịch vụ vận chuyển được sàn hỗ trợ, nếu người mua chưa xác nhận nhận hàng và chưa yêu cầu trả hoặc hoàn, mốc ghi vào số dư sàn **sớm nhất là ngày thứ tư** từ khi sàn cập nhật giao thành công. Xác nhận nhận hàng, kiểm tra bổ sung và trả hàng có nhánh riêng. Khi chuyển từ số dư về ngân hàng, còn có yêu cầu hoặc lịch chuyển tự động và thời gian ghi có có thể tới **4 ngày làm việc**.

| Investigation đã tìm thấy | Recovery dùng Policy như thế nào? |
|---|---|
| Đơn đã giao, chưa thấy tiền vào số dư | Kiểm trạng thái trên sàn, xác nhận của người mua, hoàn trả và thông báo giữ tiền. Mốc sớm nhất chưa đủ để đánh dấu quá hạn. |
| Tiền đã vào số dư, chưa thấy lệnh chuyển | Kiểm lịch rút tự động hoặc yêu cầu chuyển. Chưa có căn cứ đề nghị ngân hàng truy giao dịch. |
| Sàn đã chuyển, sao kê đủ kỳ vẫn thiếu sau hạn có căn cứ | Đối chiếu mã chuyển, lô và tài khoản nhận, chuẩn bị tra soát đúng chặng. Không yêu cầu sàn trả lại toàn bộ giá trị đơn. |

Gói BTC có `delivered_at` và `paid_out_at` nhưng thiếu trường riêng cho một số sự kiện trên. Khi thử với cửa hàng, ưu tiên nhập lịch sử số dư và lịch sử chuyển của sàn theo kỳ. Không tự dùng giờ giao hàng, ngày quyết toán hay ngày ngân hàng ghi có thay cho giờ sàn ghi vào số dư.

#### Thất lạc kiện và thiếu tiền do phí vận chuyển

Theo [Chính sách vận chuyển Shopee, bản đăng 15/09/2026, mục A và D](https://help.shopee.vn/portal/4/article/77250), phải kiểm tra phạm vi dịch vụ, bên thuê vận chuyển và tuyến khiếu nại. Chính sách loại trừ trường hợp người bán tự tổ chức vận chuyển một phần hoặc toàn bộ. Mục D.2.b mô tả riêng trường hợp khiếu nại trực tiếp với đơn vị vận chuyển theo pháp luật bưu chính.

| Đúng phạm vi và loại sự cố | Quy tắc cần kiểm và bước Recovery chuẩn bị |
|---|---|
| Giao không thành công, sàn báo chuyển hoàn thành công nhưng kiện hoàn thất lạc | Với tuyến khiếu nại qua Shopee, D.1.b.i nêu 7 ngày sau cập nhật chuyển hoàn thành công. Giữ lịch sử trạng thái, vận đơn, bằng chứng giao nhận, kiểm phiếu đã mở và chuẩn bị khiếu nại ngay. |
| Sai phí vận chuyển khiến tiền nhận thiếu | D.1.c cũng nêu 7 ngày, tính từ ngày tiền hàng vào số dư Shopee. Ghép dòng phí, cơ sở tính phí và ngày ghi số dư. Chờ tiền vào ngân hàng có thể lỡ hạn. |
| Đã nộp khiếu nại cho Shopee | D.3.c có mốc riêng 24 giờ từ khi gửi khiếu nại hoặc nhận yêu cầu, trừ yêu cầu khác của sàn cho vụ việc. Theo dõi giờ cụ thể và bổ sung đúng phiếu. |
| Shop tự thuê GHN, kiện mất trước khi giao | Kiểm tư cách người khiếu nại, hợp đồng, vận đơn, khai giá, bằng chứng bàn giao và chứng từ giá trị. Phân biệt yêu cầu bồi thường mất kiện với truy COD đã thu. Chưa đủ căn cứ thì không hứa mức bồi thường. Xem [quy định khiếu nại GHN §I](https://ghn.vn/pages/quy-dinh-ve-khieu-nai-cua-ghn) và [chính sách bồi thường §I.1.2, II.2.1](https://ghn.vn/pages/chinh-sach-boi-thuong-cua-ghn-moi). Cần xác minh phiên bản hiệu lực cho từng hợp đồng. |

#### Khoản khấu trừ được ghi là thuế

Recovery tách riêng chênh lệch do phí, thuế được khấu trừ và khoản chưa giải thích. Policy kiểm đúng loại chủ thể, loại giao dịch, kỳ tính, điều khoản sửa đổi và chuyển tiếp. Đối chiếu bảng kê, chứng từ khấu trừ và điều chỉnh hoàn trả. Nếu thiếu căn cứ áp dụng, Recovery chuyển người phụ trách thuế kiểm tra trước khi đề nghị truy tiền sàn. Mức khấu trừ mô phỏng của BTC chỉ dùng cho bộ đề.

Ca thử cập nhật có thật là [Nghị định 141/2026/NĐ-CP](https://vanban.chinhphu.vn/?docid=217960&pageid=27160) sửa đổi [Nghị định 68/2026/NĐ-CP](https://vanban.chinhphu.vn/?docid=217111&orggroupid=2&pageid=27160). Bản 141 ban hành 29/04/2026, có hiệu lực từ 01/01/2026. Tái hiện quyết định đã lập tháng 3 phải dùng thông tin đã biết lúc đó. Rà soát hôm nay phải kiểm lại các kỳ chịu ảnh hưởng của điều khoản sửa đổi, giữ cả hai kết quả và lý do. [Dự thảo đăng ngày 01/12/2026](https://vanban.chinhphu.vn/?pageid=30187&title=du-thao-nghi-dinh-sua-doi-bo-sung-mot-so-dieu-cua-nghi-dinh-so-320-2025-nd-cp-quy-dinh-chi-tiet-&vbid=7970) chỉ là tín hiệu theo dõi.

<a id="updates"></a>

### 7.4 Tự tìm khi thiếu và tự cập nhật khi có thay đổi

**Đủ cho quyết định nào?** C12 giữ danh sách điều kiện cần theo từng nguyên nhân, loại chủ thể, đối tác, dịch vụ và hướng xử lý. Từng điều kiện có căn cứ đã kiểm, bằng chứng còn thiếu hoặc lý do không áp dụng. Ví dụ, đủ để yêu cầu giải trình có thể chỉ cần dòng trừ và mã đơn. Để kết luận còn quyền khiếu nại cần cả quy định về hạn, sự kiện kích hoạt, tư cách người gửi và ngoại lệ. Chứng minh số tiền yêu cầu lại cần căn cứ tính riêng.

#### Khi Recovery đang cần câu trả lời

1. **Tách câu hỏi.** Policy tự lập danh sách ý cần kiểm từ hướng dẫn nghiệp vụ, gồm cả điều khoản loại trừ và văn bản được dẫn chiếu. Đọc bản phát hành trong DB theo đúng đối tác, pháp nhân, loại dịch vụ, sự kiện, phạm vi quyền và ngày. Trường điều kiện bắt buộc bị thiếu không được coi là khớp.
2. **Tìm đúng chỗ thiếu.** Nếu thiếu quy định công khai, S09 tự tra nguồn đã duyệt. Với luật, nghị định, thông tư, tra văn bản gốc, tình trạng hiệu lực, văn bản sửa đổi, thay thế, hướng dẫn và chuyển tiếp qua [Công báo điện tử](https://congbao.chinhphu.vn/) và [Cổng văn bản Chính phủ](https://vanban.chinhphu.vn/). Với đối tác, tra trang quy định chính thức đúng thị trường và dịch vụ. Bài tổng hợp chỉ giúp tìm bản gốc. C11 kiểm đích và nội dung công khai, không gửi mã đơn, tên shop, số tiền, hợp đồng hay hội thoại ra ngoài.
3. **Phân loại thiếu dữ kiện riêng.** Tự tìm trong hồ sơ được cấp quyền trước. Chứng từ đơn do Investigation xác minh, phụ lục riêng do người giữ hợp đồng cung cấp. Thiếu một ngày ghi có không phải lý do để tìm thêm luật. Gộp yêu cầu cùng nguồn, cùng kỳ và chỉ hỏi phần ảnh hưởng đến lựa chọn.
4. **Tự lưu ngay sau khi đọc.** Ghi phiên bản nguồn, trích đoạn được phép, điều khoản, điều kiện và quan hệ với từng hướng vào kho C12. Kiểm tra đối tượng, thời gian, ngoại lệ, quan hệ sửa đổi và mâu thuẫn. Không để mô hình tự quyết thứ tự giữa luật, hợp đồng và hướng dẫn của sàn. Nếu chưa có quy tắc ưu tiên đã thẩm định, giữ cả hai căn cứ và giao đúng người phân xử.
5. **Trả phần đủ, theo dõi phần thiếu.** C05 nhận các hướng đã đủ điều kiện và bước có thể làm an toàn ngay. Khi có căn cứ mới được phát hành hoặc chứng từ mới được kiểm, C10 tự mở lượt mới cho đúng hồ sơ chờ. Không giữ phiên AI mở. Không buộc kế toán hỏi lại và không chờ duyệt mới cảnh báo nguy cơ lỡ hạn.

#### Lưu gì để lần sau không cần tìm lại trên mạng?

Đề xuất lưu qua dịch vụ database hiện có. Tên dưới đây là nhóm dữ liệu logic. [C12](../components/c12-policy-capability-catalog.md#policy-skills) quản lý căn cứ và hướng dẫn dùng chung. Hợp đồng riêng tách theo doanh nghiệp. [C14](../components/c14-business-knowledge.md) giữ kinh nghiệm cửa hàng, chẳng hạn cách xuất bảng kê, người xử lý và kết quả đã xác minh.

| Dữ liệu | Nội dung tối thiểu và cách dùng lại |
|---|---|
| Danh mục nguồn và lần kiểm | Đơn vị ban hành, phạm vi được tin cậy, trang liệt kê văn bản mới, đích đọc được phép, người phụ trách, lịch kiểm, lần thành công cuối, lần thử tiếp theo và lỗi. |
| Phiên bản tài liệu | Số hiệu hoặc định danh, URL, mã băm, bản lưu trong quyền cho phép, ngày ban hành, ngày đăng, ngày thu nhận, tình trạng dự thảo hoặc chính thức. Giữ các bản cũ. |
| Điều khoản và quan hệ | Điều, khoản, điểm hoặc trang, trích dẫn tối thiểu, đối tượng, ngoại lệ, khoảng áp dụng, mốc Finora biết, văn bản sửa đổi hoặc bãi bỏ phần nào, căn cứ thẩm định và bản phát hành. |
| Hướng xử lý và phụ thuộc | Nguyên nhân, các bước, điều kiện, chứng từ, thời hạn, đầu mối, phương án dự phòng. Từng ý gắn phiên bản điều khoản. C09 liên kết bản đã dùng tới hồ sơ và nháp để C10 biết cần kiểm lại đâu. |
| Việc đang chờ | Ý còn thiếu, nguồn đã thử, lý do dừng, người nhận, lịch thử lại, đề nghị cập nhật và hồ sơ cần tiếp tục. Cách ly dữ liệu riêng kể cả khi hai shop cùng hỏi một chính sách. |

**Lần hai.** Nếu bản đã phát hành còn trong kỳ kiểm, đúng phạm vi, đủ điều kiện và chưa có cảnh báo làm mất căn cứ, S03 kiểm lại trên bản lưu nội bộ. Mục tiêu là 0 lượt web. Nhiều hồ sơ cùng thiếu một tài liệu công khai chỉ cần một lượt thu nhận chung, sau đó xét riêng từng hồ sơ. Tài liệu chờ duyệt được dùng lại trong hàng thẩm định. Kết quả tìm rỗng có hạn thử lại ngắn và bị xóa hiệu lực khi nguồn phục hồi hoặc có bản mới.

#### Khi không có hồ sơ đang hỏi

C10 lập lịch, S09 đọc và S10 so thay đổi. Đề xuất thử kiểm hằng ngày cho nguồn đã duyệt có rủi ro về hạn hoặc thuế, kiểm tại mốc chuyển tiếp và kiểm lại trước khi dùng nếu quá kỳ. Đây là lịch đề xuất, chưa có tiến trình nào được bật.

| Tình huống | Hệ thống tự làm | Tác động tới Recovery |
|---|---|---|
| Có nghị định mới ở URL khác, bản cũ còn nguyên | Đọc danh mục văn bản mới, thông báo đối tác và danh sách thay đổi theo chủ đề, cơ quan, số hiệu được dẫn chiếu. Quét chồng khoảng ngày từ lần thành công cuối, định kỳ đối chiếu toàn danh mục để bù bản đăng muộn. Phân biệt dự thảo, bản ký và đính chính. | Tìm cả hồ sơ trước đây **thiếu** căn cứ lẫn hồ sơ đang dùng điều khoản cũ. Một quy định hoàn toàn mới có thể không có phụ thuộc cũ. |
| Một trang hoặc tệp cũ đổi nội dung | So mã băm rồi so điều kiện, hạn, số liệu, ngoại lệ và biểu mẫu tại từng điều khoản. Chỉ đổi bố cục thì tự ghi lần kiểm. Thay đổi thực chất tạo đúng một bản mới và bảng so trước/sau. | Đổi mẫu thì rà nháp liên quan. Đổi căn cứ tính thì báo C02 kiểm riêng. Nguồn bị gỡ không tự chứng minh quy định đã hết hiệu lực. |
| Bản mới được phê duyệt | C11 kiểm quyền, S06 phát hành đúng bản đã duyệt. Ghim ngày hiệu lực, điều khoản chuyển tiếp, kết thúc đúng phần bị thay thế. C10 đọc `PublicationReceipt` và tự tính phạm vi cần rà. | Kiểm lại lựa chọn, hạn và hồ sơ chưa gửi. Đề xuất đổi phải nêu lý do, duyệt lại nếu nội dung trọng yếu đổi. Đã gửi thì theo dõi hoặc bổ sung trên phiếu cũ. Giữ lịch sử và dừng dùng quy ước C14 đã lỗi thời. |
| Nguồn lỗi, mâu thuẫn hoặc quá kỳ kiểm | Ghi lần thành công cuối, thử lại có giới hạn, tra nguồn gốc khác đã cho phép và báo người phụ trách. Không báo “đã cập nhật” khi chưa đọc được. | Chặn riêng kết luận cần hiệu lực chưa xác minh. Hiện việc bảo toàn chứng từ, người kiểm và mốc nhắc ngay nếu có rủi ro lỡ hạn. |

**Phân công thẩm định.** Người phụ trách nghiệp vụ đối tác kiểm dịch vụ, mẫu và điều kiện khiếu nại. Người phụ trách thuế hoặc pháp chế kiểm văn bản, đối tượng và chuyển tiếp. Máy tự thu nhận, lưu, so sánh, gộp thay đổi và chuẩn bị hồ sơ duyệt một lần theo phiên bản và phạm vi. Thay đổi thực chất chỉ được dùng làm căn cứ sau phát hành theo [C12 S06–S10](../components/c12-policy-capability-catalog.md#policy-agent). Kế toán không duyệt lại cùng một chính sách cho từng đơn. Quyền duyệt phương án cụ thể vẫn thuộc C11.

**Cách phát hiện phần tri thức còn thiếu.** Định kỳ so các nguyên nhân và dịch vụ thực sự phát sinh với danh mục hướng xử lý. Với mỗi hướng, báo những điều kiện chưa có căn cứ, dẫn chiếu chưa đọc được, nguồn quá hạn và phạm vi chưa có người phụ trách. Tự tạo việc tra cứu cho khoảng trống công khai và gộp việc trùng. Ưu tiên rủi ro lỡ hạn, tiền khách và hồ sơ đang bị chặn. Chỉ báo đủ trong phạm vi đã kiểm, kèm thời điểm kiểm. Không cam kết bao phủ mọi văn bản nếu chưa xác minh được nguồn.

<a id="checks"></a>

### 7.5 Cách kiểm chứng trước khi mở dùng

**Điểm tích hợp quan trọng nhất.** Hiện [C05 `propose`](../../src/backend/recovery/api.py) gọi [`options_for`](../../src/backend/recovery/policy.py) trước khi đọc báo cáo C03. [Hồ sơ đối tác](../../src/backend/policy_catalog/partners.py) còn để trống kênh và chưa biết hạn. Đề xuất [C10](../../src/backend/orchestrator/service.py) gắn báo cáo đúng phiên và kết quả Policy **trước khi lọc phương án**. Kiểm điều kiện bằng mã cho cả [lựa chọn AI](../../src/backend/recovery/agent.py) và [chế độ dự phòng](../../src/backend/recovery/fallback.py). Kiểm lại khi dùng nháp cũ và [trước bàn giao](../../src/backend/resolution/api.py). Không để một hướng bị loại quay lại qua lời giải thích hoặc gợi ý chờ từ lịch sử.

**Thử theo hai bước.** Trước hết dùng hồ sơ mẫu đã thẩm định và một nguồn Shopee được phép đọc theo yêu cầu. Chạy giám sát bằng bản tài liệu mẫu thay đổi có kiểm soát. Sau khi kiểm được độ phủ và độ trễ phát hiện, mở lịch cho nguồn đã duyệt theo [MVP vận hành](operational-mvp.md#acceptance). Chưa coi những website trong bản đề xuất là nguồn đã được cấp quyền truy cập tự động.

| Ca đối chứng bổ sung cho [POL-01…18](../components/c12-policy-capability-catalog.md#policy-acceptance) | Điều kiện đạt đề xuất |
|---|---|
| Giữ nguyên nguyên nhân và số tiền, chỉ đổi mốc tính phạt hoặc tư cách người gửi | Recovery đổi đúng hướng hoặc yêu cầu đúng chứng từ, nêu được điều khoản quyết định. |
| Đổi mốc ghi số dư, giữ ngày ngân hàng nhận tiền. Sau đó đổi giờ yêu cầu bổ sung qua nửa đêm | Hạn phản đối sai phí theo mốc số dư. Hạn bổ sung giữ chính xác đến giờ. Không lấy hạn của trường hợp thất lạc áp cho phạt giao trễ. |
| Hỏi lần đầu, hỏi lại sau khi phát hành, đổi shop, sau đó nguồn bị thu hồi | Lần hai không cần web khi đủ căn cứ. Bản riêng không sang shop khác. Bản bị thu hồi không được dùng để lập nháp mới. |
| Bổ sung văn bản sửa đổi ở URL mới có hiệu lực lùi, giữ nguyên trang cũ và thêm một dự thảo | Phát hiện bản ký, lọc đúng điều khoản và kỳ, không áp dự thảo. Tái hiện lịch sử giữ nguyên. Rà lại cả hồ sơ chờ và nháp có liên quan. |

Đo cùng bộ hồ sơ có đáp án do nghiệp vụ lập độc lập khi bật và tắt hỗ trợ của Policy. Ưu tiên tỷ lệ Recovery chọn đúng hướng, đúng bên, đúng hạn và đủ chứng từ ở lần đầu. Theo dõi riêng số lần kết luận khi thiếu căn cứ, số ca bị chặn nhầm, tỷ lệ dùng lại không cần web và thời gian từ khi có văn bản mới đến phát hiện, thẩm định và rà xong hồ sơ. Chưa có kết quả đo cho thiết kế này.

<a id="acceptance"></a>

## 8. Nghiệm thu bằng công việc thực tế

| Phép thử đề xuất | Kết quả mong đợi |
|---|---|
| Cùng chứng từ, thay mục tiêu chủ từ giảm phí sang tiền về nhanh | Thứ tự phương án có thể đổi nếu có đánh đổi. Số tiền, SLA, trạng thái đơn và điều kiện duyệt giữ nguyên. |
| Quy định đổi khi đã có bản nháp Recovery | [Kiểm lại các hướng xử lý](#checks) chịu ảnh hưởng, giữ phiên bản từng dùng và không lập yêu cầu trùng. |
| Cùng mã COD ở hai cửa hàng hoặc hai hãng khác nhau | Quy ước hẹp không đi sang cửa hàng hoặc hãng khác. Khi nguồn đã có hãng thì người dùng không phải chọn lại. |
| Hai hồ sơ cùng thiếu một tệp, hai hồ sơ khác nhau cùng thiếu mã hoàn | Nhóm đầu có một yêu cầu. Nhóm sau vẫn có hai đối tượng phải xác minh độc lập. |
| Chủ trả lời một phần rồi sửa một kênh, người khác gửi phiên bản cũ | Giữ câu trả lời của các kênh khác, từ chối ghi đè bản mới và không hỏi lại phần còn hiệu lực. |
| Ghi chú được sửa, bị bác hoặc hợp đồng đổi | Gợi ý chịu ảnh hưởng biến mất. Tái hiện ngày cũ vẫn giải thích được phiên bản cũ. |
| Kế toán mới tiếp quản, AI tắt hoặc C14 không khả dụng | Còn tìm được chứng từ và công việc mở từ nguồn nghiệp vụ. Không có tri thức thì nêu giới hạn và dùng quy trình chuẩn. |

**Đo phần việc giảm được.** Trên cùng tập hồ sơ, cùng thời điểm và cùng phiên bản mô hình, so ba nhánh gồm chỉ chứng từ và chính sách, thêm hồ sơ và hiện trạng, cuối cùng thêm kinh nghiệm đã xác nhận. Tách dữ liệu theo thời gian, lấy người đánh giá độc lập kiểm tra chứng từ và bước xử lý. Đo từ nhật ký thao tác của từng cửa hàng, tách hồ sơ của người mới với người quen việc.

| Chỉ số | Cách tính và cách đọc |
|---|---|
| Lượt hỏi trên 100 hồ sơ | Đếm yêu cầu thực sự hiện ra, gộp theo lần hiển thị và số hồ sơ hưởng lợi. Báo riêng câu hỏi xác minh bắt buộc, gợi ý học và yêu cầu duyệt. |
| Tỷ lệ hỏi thừa | Số câu có thể trả lời từ nguồn hợp lệ tại thời điểm hỏi chia số câu đã hỏi. Kiểm cả câu đáng lẽ phải hỏi nhưng bị bỏ qua. |
| Giá trị bàn giao | Trung vị thời gian tìm đủ chứng từ, số lần bổ sung do thiếu chứng từ và số hồ sơ bị trả lại. So trong cùng nhóm nghiệp vụ. |
| Hiệu quả và tác hại | Đếm riêng số hồ sơ được giúp, bị dẫn sai và giữ nguyên sau khi thêm tri thức. Ghi rõ mục và phiên bản liên quan. Mẫu số bằng 0 thì ghi chưa đo được. |

Chỉ coi là cải thiện nếu bớt hỏi hoặc rút ngắn thời gian **mà vẫn giữ chất lượng chứng từ và quyết định**. Bất kỳ ca lộ dữ liệu cửa hàng khác, dùng thông tin tương lai, tự đổi tiền hoặc vượt quyền duyệt đều phải chặn. Chưa có số đo người dùng thật về mức giảm câu hỏi.

### Kiểm tra hiện trạng

Chạy từ thư mục gốc với Python 3.11 trở lên và gói BTC đã giải nén. Các kiểm thử hiện có xác nhận từng phần của hệ thống. Bảng nghiệm thu đề xuất phía trên cần thêm kiểm thử khi triển khai.

```powershell
python -B -m pytest -q tests/backend/knowledge tests/backend/evaluation/test_merchant_scenarios.py
```

<details>
<summary>Đếm lại 331 hồ sơ và mức khớp ở mục 2 bằng PowerShell</summary>

Không cần máy chủ, khóa AI hoặc ghi vào cơ sở dữ liệu demo. Chạy từ thư mục gốc.

```powershell
$env:PYTHONPATH = "src"
$env:FINORA_AI_MODE = "off"
@'
from collections import Counter
from datetime import datetime
from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.contracts.cases import case_refs
from backend.knowledge.api import build_knowledge, find_similar_cases
from backend.shared_state.zones import InMemoryZoneStore

t = datetime.fromisoformat("2026-12-02T23:59:59+07:00")
run = run_pipeline(DEFAULT_DATASET, t)
assert len(run.results) == 40 and not run.failures
store, n = InMemoryZoneStore(), Counter()
for entry in run.results:
    mid, release = entry.merchant_id, entry.release
    build_knowledge(store, entry.context, release, t, dataset=DEFAULT_DATASET)
    history = store.get("Z11", "release_view", mid, "current")["historical_cases"]
    n["history"] += len(history)
    n["proven"] += sum(h["outcome"]["resolution_proven"] for h in history)
    for case in case_refs(release, entry.context):
        if case.primary_code == "IN_TRANSIT":
            continue
        n["cases"] += 1
        hits = find_similar_cases(store, mid, case, t, 3)
        if hits:
            n["with_hits"] += 1
            top = set(hits[0].matched_features)
            n["weak"] += not top.intersection({"code", "partner", "step"})
            n["code"] += "code" in top
            n["four"] += any({"code", "partner", "channel", "step"} <=
                             set(h.matched_features) for h in hits)
print(n)
'@ | python -B -
```

Kết quả lần đo này gồm `cases=331`, `with_hits=273`, `weak=112`, `code=21`, `four=8`, `history=274`, `proven=0`. Khi dữ liệu hoặc cách dựng hồ sơ thay đổi, ghi phiên bản cùng số mới.

</details>
