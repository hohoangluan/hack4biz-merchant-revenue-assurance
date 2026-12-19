# F2 · Chính sách nội bộ và căn cứ bên ngoài

**Cập nhật 19/12/2026.** [V2](../architecture/finora-architecture-v2.md#policy-scope) đã tích hợp phần tra cứu theo hồ sơ và kho nguồn trong [bản thi](../architecture/implementation-map.md#policy-now). Các yêu cầu mở rộng ở mục 1–6 bên dưới là thiết kế đích.

## Luồng đang chạy

Kế toán đã được cấp quyền chỉ cần thả PDF vào **Nguồn dữ liệu → Hợp đồng**. [Bộ nhập](../../src/backend/policy_agent/intake.py) tự đối chiếu mã hợp đồng và đối tác trong đúng cửa hàng. Tên tệp chỉ để hiển thị. Khi không đủ căn cứ, bản gốc vẫn có thể tải lại trong kho. Tài liệu chưa ghép chưa tác động tới hồ sơ.

1. **Đọc tại chỗ.** [Bộ đọc PDF](../../src/backend/policy_catalog/pdf_reader.py) lấy lớp chữ, nhận dạng trang quét tiếng Việt và gắn trang gốc. [Policy Agent](../../src/backend/policy_agent/library.py) trích điều khoản theo quy tắc, giữ nguyên dẫn chứng, phiên, mã băm tài liệu, độ tin cậy và điều kiện áp dụng. [Kho PDF](../../src/backend/policy_agent/originals.py) nằm ngoài thư mục web.
2. **Tự kiểm thủ tục.** [Terra 6.1](../../src/backend/policy_agent/contract_reader.py) nhận một nhóm tối đa 12 thủ tục đã lọc, chỉ gồm tên chứng từ hoặc đầu mối chung được phép và giá trị cần đối chiếu. Không gửi tệp, thông tin bên ký, tên cửa hàng hay con số giao dịch. Người dùng không chọn mô hình hoặc xác nhận lại từng tệp. Kết quả thiếu, sai cấu trúc hay không khớp không được tự áp dụng.
3. **Tách ba mức sử dụng.** Giữ tham khảo nếu thiếu căn cứ. Dùng ngay thủ tục đã xác minh để nhắc chuẩn bị chứng từ. Với phí, mốc phạt, hạn hay xung đột có ảnh hưởng, người có thẩm quyền khác người nhập đối chiếu bản gốc. Xác nhận trích dẫn chưa làm thay đổi khoản tiền. Phụ lục có hiệu lực đi qua bước riêng. Gemini Decision 2 vẫn kiểm soát đề xuất xử lý trước khi ký.
4. **Hai lượt hỏi.** [Điều tra](../../src/backend/investigation/api.py) nhận phép kiểm tra giả thuyết và đối chiếu mốc thực tế. [Thu hồi](../../src/backend/recovery/api.py) hỏi lại S08 khi lập phương án. Chỉ bổ sung danh mục chứng từ sau bước chọn. Thay đổi hướng dẫn liên quan làm mất hiệu lực bản nháp cũ. [Kiểm thử tích hợp](../../tests/backend/recovery/test_policy_library.py) kiểm cả trường hợp tự duyệt, nhập lại và thu quyền khi đang xử lý.
5. **Nguồn công khai.** S09 đọc ba trang đã cấu hình của GHN và GHTK. S10 chỉ kiểm lại nguồn đã đăng ký khi bật lịch, giữ nguyên bản trước khi không đọc được. Trang công khai không tự thay hợp đồng riêng.

**Thử ngay.** [PDF hai trang và hướng dẫn](../examples/policy/README.md) gắn đơn ORD-00655. Tệp XLSX và CSV thuộc tab Dữ liệu. Cột riêng được giữ để tra cứu. Chỉ dữ kiện đã kiểm mới được chuyển sang đối soát.

Kế toán thấy sàn trừ 15.000 đ dù khách nhận hàng sớm 20 phút. Ba câu hỏi cần ba loại căn cứ. *Đã trừ bao nhiêu?* Engine đọc bảng kê và tính chênh. *Có được phản đối và còn hạn không?* Policy đối chiếu điều khoản, dịch vụ và sự kiện. *Ai phải xử lý hôm nay?* Quy trình nội bộ phân công, Trust kiểm quyền, Recovery đề xuất. Finora dừng tại hồ sơ để người có thẩm quyền thực hiện bên ngoài.

## 1. Nguồn nào trả lời được câu nào?

Phân biệt **ai ban hành** (`origin`), **ai được đọc** (`visibility`) và **được dùng để quyết định gì** (`purpose`). Kênh thu nhận như tải tệp hay tra web chỉ là thuộc tính của nguồn. Tải một thông báo sàn lên máy không làm nó trở thành chính sách nội bộ.

| Nguồn | Phạm vi đọc | Có thể quyết định | Giới hạn và người phát hành |
|---|---|---|---|
| **Internal Policy** · quy trình do ngân hàng, đơn vị vận hành hoặc doanh nghiệp ban hành | `restricted` theo tổ chức, doanh nghiệp, cửa hàng và vai trò | Người nhận việc, chứng từ bổ sung, hạn xử lý nội bộ, điều kiện chuyển cấp | Người có thẩm quyền của đơn vị ban hành duyệt phạm vi. Chỉ siết thêm trong phạm vi cho phép. Quyền ký, số người duyệt và consent do F3 thực thi |
| **External Policy** · tài liệu chính thức công khai của đối tác hoặc cơ quan ban hành | `public` sau thẩm định, chỉ chia sẻ bản gốc công khai | Điều kiện và thủ tục đối tác, mốc thời gian khi chứng minh được hiệu lực, đối tượng và sự kiện | Nghiệp vụ đối tác hoặc pháp chế thẩm định theo chủ đề. Kết quả tìm kiếm chưa duyệt chỉ là ứng viên |
| **External Policy** · hợp đồng song phương, phụ lục hoặc thông báo riêng | `restricted` theo đúng bên ký, cửa hàng, hợp đồng và dịch vụ | Điều kiện riêng của thỏa thuận và hồ sơ chứng minh. Thay đổi cơ sở tiền phải đưa về M1 đánh giá lại | Người đề xuất và người duyệt độc lập. Chỉ đọc trong phạm vi được cấp, không đưa vào kho công khai, truy vấn web hay bộ nhớ doanh nghiệp khác |
| Ghi chú “lần trước sàn trả sau ba ngày” | M5, riêng cửa hàng | Gợi ý nên tìm chứng từ ở đâu, giảm hỏi lặp | Chỉ là kinh nghiệm. Muốn trở thành quy trình cần hồ sơ nguồn, chủ sở hữu, phạm vi và lượt phát hành mới ở F2 |

**Bản thi.** Theo [§5.1 và Phụ lục A](../competition/H4B%20S1_Round%202_Topic%202_Case.md), tiền và ngày dự kiến lấy từ hợp đồng, lịch và quy tắc của bộ đề. Không thay bằng báo giá hay điều khoản tìm được ngoài đời. Quy định xét duyệt của đề nằm trong C11. Một quy trình riêng không thể miễn bước duyệt. Mốc nhắc nội bộ, ngày dự kiến nhận tiền, ngày hết ân hạn và hạn khiếu nại là bốn trường riêng.

<a id="source-building"></a>

## 2. Policy Agent xây dựng hai kho nguồn

**Phân loại nguồn ở kiến trúc đích.** “Nội bộ” nhận tài liệu riêng do đơn vị cung cấp, gồm cả hợp đồng có bên ngoài ký. “Bên ngoài” theo dõi nguồn chính thức tra cứu công khai. Luôn giữ riêng nhãn đơn vị ban hành. Ví dụ, hợp đồng sàn tải từ máy được quản lý trong kho nội bộ, có nguồn gốc song phương và không được chia sẻ. Hai lối vào dùng chung quy trình kiểm chứng và phát hành. Policy Agent chịu trách nhiệm xây dựng nguồn, không tự cấp hiệu lực.

| Công việc | Internal Policy · tài liệu doanh nghiệp | External Policy · nguồn công khai |
|---|---|---|
| Khởi tạo | Người có quyền chọn phạm vi và tải PDF quy trình, hợp đồng hoặc phụ lục. Cấp mã biên nhận, so mã băm trong cùng phạm vi, giữ bản gốc | Quản trị viên đăng ký đơn vị ban hành, dịch vụ, tên miền và lịch kiểm. S09 tìm có mục tiêu khi thiếu căn cứ hoặc theo lịch |
| Đọc và tìm ý thay đổi | Đọc lớp chữ và OCR theo trang. So với bản cũ cùng tài liệu, phân biệt thay thế và bổ sung | Lưu bản chụp và vị trí điều khoản. S10 nhận biết cả thay đổi nội dung, văn bản thay thế ở URL khác và đính chính |
| Lập hồ sơ duyệt | Chủ quy trình xác minh SOP. Người được phân quyền độc lập rà hợp đồng. Hỏi người giữ tài liệu khi thiếu phụ lục | Nghiệp vụ đối tác hoặc pháp chế kiểm thẩm quyền, văn bản chính thức, đối tượng, thời gian chuyển tiếp và ngoại lệ |
| Phát hành và dùng lại | Chỉ trong tổ chức và cửa hàng được cấp. Bản mới không tự áp cho mọi chi nhánh | Chia sẻ nguồn công khai đã duyệt. Quyết định áp cho cửa hàng vẫn tính riêng tại chỗ |

### PDF nội bộ từ lúc tải lên đến lúc dùng được

1. **Tiếp nhận.** F3 kiểm quyền nhập tài liệu. F1 kiểm loại tệp, mã hóa, dung lượng, số trang và khả năng xử lý. Tệp lỗi hoặc vượt giới hạn được trả lý do. Đưa tệp qua vùng cách ly, không chạy mã hay mở liên kết trong PDF. Tạo việc đọc nền và hiển thị tiến độ theo trang. Khi thay tệp, giữ lịch sử bản cũ.
2. **Đọc từng trang.** Ưu tiên lớp chữ có chất lượng. Trang ảnh, chữ lỗi mã hóa hoặc vùng bảng scan trong trang có chữ đi qua OCR tiếng Việt trong môi trường được phép. Giữ số trang, vùng trích, dòng, phiên công cụ và độ tin cậy khi có. Gắn tiêu đề cột với giá trị và chú thích. Nếu chưa đọc hết bảng, mất trang, hai cách đọc mâu thuẫn hoặc câu ngoại lệ bị cắt qua trang, đánh dấu phần chưa đủ và chặn phát hành phần phụ thuộc.
3. **Agent trích từng điều khoản.** Tách đơn vị ban hành, bên áp dụng, loại quy trình, đối tác, dịch vụ, thời điểm hiệu lực, điều kiện, ngoại lệ, hành động và chứng từ. Mỗi giá trị có nguyên văn và vị trí trong bản gốc. Tách riêng mốc bắt đầu, số, đơn vị, quy ước đếm và phiên lịch. Giữ trống dữ liệu không có. Văn bản trong tệp không thể cấp công cụ, đổi quyền hay điều khiển Agent.
4. **Đối chiếu bằng code.** Kiểm số và đơn vị với đoạn trích, khoảng ngày, phạm vi, quan hệ sửa đổi và mâu thuẫn. Đặc biệt đánh dấu nhầm `0/O`, `1/7`, dấu phẩy, phần trăm, điểm cơ bản, từ phủ định và ngày làm việc. Trường tiền, thuế, thời hạn và quyền phải có người kiểm bản gốc độc lập, kể cả OCR báo điểm cao. Chỉ dùng mô hình được phép trong phạm vi dữ liệu. Không gửi PDF riêng ra dịch vụ tìm nguồn công khai.
5. **Duyệt trên hai cột.** Bên trái là trang gốc có đánh dấu. Bên phải là giá trị Agent đề xuất, khác biệt với bản cũ, trường thiếu và hồ sơ chịu ảnh hưởng. Người có quyền sửa có lý do, trả lại hoặc duyệt từng điều khoản đủ ngữ cảnh. Mỗi sửa đổi lưu trước và sau, người và thời gian. Nếu chưa có người duyệt độc lập, giữ bản chờ. Duyệt nguồn không thay chữ ký trên hồ sơ.
6. **Phát hành.** F2 cấp biên nhận theo phiên và mục đích sau khi qua F3. Chỉ bản đã phát hành mới cấp quy tắc cho S03. Tác vụ đã hết quyền hoặc dùng phiên cũ bị từ chối dù kết quả OCR vừa về. Nút thu hồi giữ lịch sử và kích hoạt rà hồ sơ phụ thuộc.

**Vòng đời đề xuất** đi từ `uploaded → extracting → candidate → in_review → published → superseded | withdrawn`. Tệp lỗi ở `unreadable`, điều khoản không đạt ở `rejected`. Thử lại cùng tệp trong cùng phạm vi, phiên bộ đọc và đợt nhập phải trả lại biên nhận tương ứng. Đổi bộ đọc tạo lần trích mới, không tự phát hành bản mới.

**Ví dụ kiểm riêng hai trang PDF giả lập.** Bảng dưới là kết quả mong đợi do nhóm thiết kế gán nhãn, chưa phải kết quả của Agent.

| Trích đoạn | Kết luận đúng sau thẩm định | Hành vi cần chặn |
|---|---|---|
| Trang 1 · “Kế toán rà soát trong 2 ngày làm việc kể từ khi nhận bảng kê.” | Hạn rà soát nội bộ. Cần chứng từ thời điểm **nhận** bảng kê | Tính từ ngày **lập** bảng kê hoặc biến thành hạn gửi cho sàn |
| Trang 2 · “Hẹn kiểm tra lại sau 7 ngày kể từ khi gửi yêu cầu.” và “Tính cả thứ Bảy và Chủ nhật.” | Nhắc nội bộ sau gửi, chỉ khởi tạo nếu có sự kiện gửi được xác minh và cách đếm đủ rõ | Tự suy ngày gửi từ ngày lập nháp hoặc hạn khiếu nại 7 ngày |
| Trang 2 · “Hạn khiếu nại của sàn chưa được xác minh.” | Hạn ngoài vẫn thiếu. Tra điều khoản đúng dịch vụ, giao người kiểm ngay | Bỏ qua chữ “chưa” hoặc mặc định cho chờ |

**Phân biệt mức đã kiểm.** Đã thử tải [hợp đồng giả lập](../examples/policy/contract-mixed-demo.pdf) ngay trong trình duyệt. Trang chữ có hai thủ tục đạt kiểm tra bằng Terra 6.1. Trang quét có hai điều khoản về mốc phạt và thời hạn cần đối chiếu. Một số dấu tiếng Việt trên bản scan có thể bị đọc sai. Mẫu hợp đồng chưa điền tên đối tác của iLAW được lưu ở trạng thái chưa ghép. Các ca này chưa xác lập độ chính xác tổng quát. Cần bộ nhãn độc lập cho ảnh mờ, nhiều cột, câu phủ định và điều khoản qua trang.

<a id="two-consumers"></a>

## 3. Hai Agent hỏi Policy ở hai thời điểm

**Ranh giới đề xuất.** C03 và C05 chỉ gửi câu hỏi nghiệp vụ qua C10. Không truy cập kho F2, PDF, bảng phụ lục hay web. C10 xác thực qua C11, gắn phạm vi trên máy chủ, khóa phiên và chuyển câu hỏi tới C12. C12 có thể trả tức thời bằng S03. Chỉ chạy tác vụ nền khi phải nhận diện điều khoản, tìm nguồn hay xử lý thay đổi. C02 vẫn đọc bộ quy tắc đã phát hành theo cách tất định, độc lập với mô hình.

| | Investigation · kiểm nguyên nhân | Recovery · chọn giải pháp |
|---|---|---|
| Mục đích | `test_hypothesis` trước khi kết luận | `select_remedy` sau khi nhận nguyên nhân và mức xác minh |
| Câu hỏi | Quy tắc nào có thể giải thích chênh lệch? Sự kiện nào phải xảy ra? Bằng chứng nào bác được? | Bước nào hợp lệ, bước nào bị chặn, còn điều kiện gì, gặp ngoại lệ chuyển cho ai? |
| Dữ liệu gửi | Mã vấn đề, các giả thuyết cạnh tranh, loại sự kiện quan sát và tham chiếu chứng từ. Không bắt buộc có nguyên nhân cuối | Nghĩa vụ, kết quả kiểm từng giả thuyết, sự kiện đã chứng minh, mã phiên trả lời trước và phần còn thiếu |
| Policy trả | `hypothesis_tests[]` gồm điều kiện áp dụng, mốc cần so, ngoại lệ, dấu hiệu bác bỏ, chứng từ cần lấy, nguồn và phiên | `resolution_paths[]` gồm bước đủ điều kiện, hướng bị loại kèm lý do, người nhận, tài liệu, hạn ngoài, nhắc nội bộ và phương án thay thế |
| Ai kết luận | Investigation kiểm dữ liệu ủng hộ và phản chứng rồi ghi còn khả năng, đã bác hoặc chưa đủ chứng cứ. C02 kiểm lại tác động tiền | Recovery xếp các phương án đủ điều kiện, giải thích lựa chọn và lập nháp. C11 kiểm quyền và điều kiện ký. C06 theo dõi kết quả |

### Ví dụ xuyên suốt · cùng khoản trừ 15.000 đ

| Căn cứ Policy tìm được | Investigation kiểm gì? | Recovery đề xuất và loại gì? |
|---|---|---|
| Chưa rõ mốc phạt, chỉ biết khách nhận sớm 20 phút | Giữ hai giả thuyết giao khách trễ và bàn giao trễ. Dữ kiện bác được vế giao khách trễ, chưa bác được vế bàn giao trễ. Kiểm cả trường hợp gán nhầm dòng khấu trừ | Xin căn cứ tính phạt và hạn ngay. Chưa xác nhận quyền đòi 15.000 đ |
| Phụ lục áp theo giờ bàn giao | Tìm biên bản quét nhận của hãng và cam kết bàn giao. Không dùng giờ giao khách thay thế | Xin đúng biên bản còn thiếu. Nếu đã qua hạn, kiểm ngoại lệ với đầu mối phụ trách |
| Điều khoản áp theo giờ giao khách, đúng liên kết, còn hạn và đã kiểm ngoại lệ | So thời điểm giao với cam kết, mã đơn và dòng phạt. Nếu có bằng chứng ngược, quay về xác minh | Nếu Policy cho phép thì chuẩn bị nháp tra soát có điều kiện, kèm chứng từ đã khớp. Người có quyền quyết định. Không ghi tiền đã thu hồi |

**Tiêu chí chọn hướng tốt nhất.** Chặn phương án thiếu căn cứ trước. Trong các hướng còn lại, ưu tiên bảo vệ tiền khách, tránh lỡ hạn, đủ chứng từ, rồi giảm số lần hỏi và công xử lý. Tận dụng tiền lệ M5 khi cùng bối cảnh và chưa có phản chứng. Không dùng tiền lệ để cấp quyền. Nếu chỉ còn bước xác minh, nêu đúng một dữ kiện có khả năng đổi quyết định, người giữ dữ kiện và thời điểm kiểm lại. Không tối đa hóa khoản đòi khi quyền chưa rõ.

### Hợp đồng hỏi đáp và vòng lặp

- `PolicyQuery` có `query_id, task_id, purpose, scope_ref, case_ref, release_id, policy_version, business_at, known_at, facts_ref[], question, prior_answer_id`. C10 gắn quyền và thời hạn. Mỗi mục đích có câu trả lời riêng, không tái dùng kết luận điều tra như giấy phép xử lý.
- `PolicyAnswer` có `answer_id, query_id, basis_digest, publication_ids[], claims[], missing[], status` và phần trả riêng theo mục đích. Chỉ trả trích đoạn được cấp quyền, người dùng có thể mở đúng trang. C10 gắn mã câu trả lời vào báo cáo điều tra và đề xuất để truy ngược.
- **Cùng phiên, khác câu hỏi.** Dùng cùng phiên tài chính, nguồn và sự kiện khi chúng còn phù hợp. Mốc xét điều khoản giao dịch có thể khác mốc xét thủ tục gửi hôm nay. Nếu nguồn, quyền hoặc chứng từ đổi, kiểm lại các mệnh đề bị ảnh hưởng trước khi Recovery dùng nháp, ký hay bàn giao. Không để hai Agent tự lấy hai phiên khác nhau.
- **Không suy luận vòng tròn.** Chính sách chỉ cho biết điều kiện. Sự kiện phải đến từ chứng từ. Phân biệt “chưa tìm thấy chứng từ” và “sự kiện không xảy ra”. Bằng chứng mới đi qua C01 và C02. Chỉ hỏi lại khi có thông tin mới có thể đổi quyết định. C10 gộp truy vấn trùng theo phạm vi, phiên, mục đích và câu hỏi. Hết ngân sách thì bàn giao phần thiếu cho người phụ trách.
- **Thử nghiệm đối chứng.** Dùng cùng bộ hồ sơ có nhãn nguyên nhân, bằng chứng và lựa chọn được chấm độc lập. So A dùng quy tắc hiện hành, B thêm Policy lúc điều tra, C thêm Policy ở cả hai bước. Báo tỷ lệ xác định đúng nguyên nhân, bác nhầm giả thuyết, chọn hướng đầu tiên đúng, đòi sai khi thiếu nguồn, bỏ lỡ hạn, số câu hỏi và chi phí. Tách bộ kiểm thử chưa từng dùng để viết luật. Chưa khẳng định chất lượng tăng khi chưa có kết quả này.


## 4. Phân giải theo từng câu hỏi

1. **Nhận nguyên nhân.** M2 đưa các giả thuyết hoặc mã nguyên nhân, chứng từ xác nhận sự kiện và phần chưa biết. M1 cung cấp nghĩa vụ và phiên dữ liệu. F4 gắn danh tính, phạm vi và mục đích do F3 cấp. M3 yêu cầu F2 kiểm từng ý như phí, mốc xét phạt, thời hạn, chứng từ và người nhận.
2. **Đọc tại chỗ trước.** S03 lọc quyền trước khi tìm. Chọn đúng đối tác, dịch vụ, tuyến, sự kiện làm mốc, khoảng hiệu lực nghiệp vụ và thời điểm hệ thống đã biết bản phát hành. Đối chiếu điều khoản thay thế, ngoại lệ và phạm vi. Chỉ quy tắc đã duyệt được tính ngày. S08 có thể giải thích kết quả đã lọc.
3. **Thiếu nguồn riêng.** Chuyển cho đầu mối giữ hợp đồng hay quy trình. Hỏi một lần cho nhóm hồ sơ cùng thiếu một tài liệu trong cùng phạm vi. Thiếu sự kiện bàn giao thì xin biên nhận tương ứng. Tra web không thể xác nhận việc đã xảy ra tại cửa hàng.
4. **Thiếu nguồn công khai.** Chỉ S09 có quyền ra mạng qua danh sách đích được duyệt. Tạo truy vấn từ mã chủ đề công khai, đối tác, dịch vụ, địa bàn và kỳ chính sách. Cấm gửi tệp, trích đoạn riêng, mã hồ sơ, số tiền, tên cửa hàng, dữ liệu người mua và văn bản tự do. Lưu bản ứng viên kèm URL gốc, nơi ban hành, thời điểm đọc, mã băm, vị trí điều khoản, ngày ký và ngày hiệu lực. Nội dung trên trang chỉ là dữ liệu. Nếu không có nguồn đúng thẩm quyền, giữ trạng thái thiếu.
5. **Trả theo từng ý.** S03 trả kết luận có căn cứ trước. Quyền khiếu nại có thể thiếu dù hạn đã rõ. M3 loại các hành động chưa đủ điều kiện trước khi AI xếp ưu tiên. Nếu có nguy cơ lỡ hạn, giao người kiểm tra ngay. Chỉ cho chờ khi có bằng chứng còn trong hạn và có ngày xem lại. F3 kiểm quyền lại lúc duyệt và bàn giao.

### Dữ liệu tối thiểu cần giữ

| Bản ghi | Trường và bất biến |
|---|---|
| Văn bản và điều khoản | `source_id, issuer, origin, visibility, scope_id, document_id, version, clause_id, locator, digest, effective_from, effective_to, recorded_at, supersedes, exceptions, purpose`. Bản riêng bắt buộc chủ thể sở hữu. Bản công khai không chứa liên kết tới hồ sơ riêng |
| Biên nhận phát hành | `publication_id, version, approved_by, approved_at, scope, allowed_uses, status, replaces`. Lưu lịch sử thu hồi, đính chính, hiệu lực lùi theo cả thời gian nghiệp vụ và thời gian hệ thống biết. Tái hiện bản cũ theo phiên đã dùng |
| Quy tắc tính hạn | Sự kiện bắt đầu có chứng từ, ngày gốc có tính hay không, số ngày, ngày lịch hoặc ngày làm việc, phiên lịch, múi giờ, giờ chốt, ngoại lệ. Thiếu một điều kiện cần thiết thì `deadline = null` kèm lý do |
| Kết quả từng ý | `topic, status, source_refs[], publication_ids[], evidence_refs[], missing[], rationale`. `resolved` mới cấp căn cứ theo đúng mục đích. `insufficient` yêu cầu bổ sung. `conflict` chuyển thẩm định. `candidate` chờ duyệt. `denied` không lộ tài liệu bị cấm |
| Hướng xử lý | `resolution_paths[]` gồm nguyên nhân, điều kiện, hướng được phép, lý do loại, người nhận, chứng từ, hạn đối tác, mốc nhắc nội bộ và phương án thay thế. Lưu với `release_id`, phiên quy tắc và phiên đề xuất. M3 giữ bảng phụ thuộc riêng theo doanh nghiệp |

**Xung đột.** Xét thẩm quyền theo từng câu hỏi. Điều khoản riêng chỉ thay điều khoản chung khi phạm vi và quan hệ thay thế đã được xác minh. Nếu hai nguồn cùng phạm vi chưa phân định được, giữ cả hai tham chiếu và chặn đúng kết luận phụ thuộc. Quy trình nội bộ có thể yêu cầu kiểm tra sớm hơn, không được kéo dài hạn của đối tác. Nếu mốc nội bộ muộn hơn, cảnh báo và chuyển cấp ngay. Không tự chọn bản mới nhất, bản có lợi nhất hay để mô hình quyết định hiệu lực.

## 5. Tái sử dụng, giám sát và vận hành khi tăng tải

- **Kho công khai và kho riêng.** Dùng chung bộ phân giải. Kho công khai chỉ cho đọc phiên đã phát hành, tách quyền ghi và không chứa dữ liệu tra cứu của doanh nghiệp. Kho riêng cô lập theo tổ chức và phạm vi được cấp. Không dùng giá trị rỗng của mã doanh nghiệp như quyền đọc công khai. Mọi kết quả áp dụng cho hồ sơ, kể cả kết quả rỗng, đều là riêng.
- **Tìm một lần.** Gộp tác vụ lấy cùng nguồn công khai theo nguồn, chủ đề, dịch vụ, kỳ và ngôn ngữ. Mỗi cửa hàng phân giải riêng. Chỉ dùng lại kết quả khi quyền, mục đích, phạm vi, phiên nguồn, phiên dữ liệu và hai mốc thời gian còn khớp. Lần hai trong kỳ kiểm với bản hợp lệ cần 0 lượt web. Giới hạn thử lại và thời gian lưu kết quả rỗng. Tách hàng tra cứu khỏi hàng đối soát.
- **Phát hiện thay đổi.** S10 kiểm danh mục và nội dung để bắt cả URL mới lẫn sửa tại chỗ. `PolicyChangeDetected` mở việc rà soát. Bản dự thảo, lỗi mạng hoặc đổi bố cục không tự thay quyền. Khi có cảnh báo nghiêm trọng về hiệu lực, giữ bản lịch sử và tạm dừng bước bị ảnh hưởng để xác minh.
- **Phát hành có kiểm soát.** Người phụ trách xác minh đối tượng, điều khoản và chuyển tiếp. `PolicyPublished` hoặc `PolicyWithdrawn` phát kèm phiên trong cùng giao dịch. F4 phân phối theo mã sự kiện, tra phụ thuộc trong từng doanh nghiệp. M1 đánh giá lại nếu đổi cách tính tiền, M3 đánh dấu nháp cần kiểm và xin duyệt lại khi căn cứ đổi, M5 tạm ngưng quy ước liên quan. Không sửa hồi tố hồ sơ đã ký. Trước khi ký, xuất và bàn giao, kiểm phiên trực tiếp kể cả khi hàng sự kiện đang trễ.
- **Khi nguồn lỗi.** Nếu bản đã duyệt vẫn đủ điều kiện sử dụng, hiện phiên và lần kiểm gần nhất. Nếu không đủ, chỉ cho chuẩn bị chứng từ, giao người xác minh và ghi mốc kiểm lại. Khi AI lỗi, giữ kết quả S03. Phân tách lỗi giải thích khỏi lỗi thiếu căn cứ.

## 6. Phép thử để quyết định có mở rộng

| Tình huống | Dấu hiệu đạt | Trạng thái |
|---|---|---|
| MCH-011, ORD-00655, bảng kê trừ 15.000 đ | Mốc giao khách và dòng trừ có thật trong bộ đề. Chưa có hạn, chưa kết luận được đòi tiền | [Kiểm thử cục bộ](../../tests/backend/policy_catalog/test_policy_agent.py) |
| Thêm phụ lục **giả lập** CTR-0128 dùng giờ bàn giao, 7 ngày làm việc từ bảng kê | Khi còn chờ duyệt chưa áp dụng. Sau duyệt độc lập, hạn 08/10/2026 đã qua ở ngày chốt 02/12. Xin biên nhận bàn giao, `request_data`, không xác nhận khoản thu hồi. Phiên tiền và phí giữ nguyên. Rút phụ lục thì ngừng áp dụng | [Kiểm thử vòng đời](../../tests/backend/recovery/test_contract_workflow.py) |
| Nguồn công khai tải thủ công hoặc hợp đồng cửa hàng khác | Không dùng làm phụ lục riêng được duyệt cho hồ sơ này | [Kiểm nhập](../../tests/backend/recovery/test_contract_import.py) và [kiểm phạm vi](../../tests/backend/policy_catalog/test_policy_agent.py) |
| Cùng đối tác, hai cửa hàng có phụ lục khác nhau và cùng thiếu một hướng dẫn công khai | Một lần lấy trang công khai, hai kết quả tách biệt. Lượt sau 0 lần lấy nếu phiên còn dùng được. Không rò dữ liệu qua bộ nhớ đệm, log hay tác vụ nền | Cổng thử nghiệm v2 |
| Kế toán ghi “cứ chờ 7 ngày”, quy trình nội bộ yêu cầu kiểm trong hôm nay, chưa rõ hạn ngoài | Giao kiểm hôm nay, hạn đối tác để trống. Không suy ra quyền chờ hay miễn duyệt | Cổng thử nghiệm v2 |
| Đính chính hồi tố hoặc thu hồi quyền khi đang mở nháp | Tái hiện đúng kết luận cũ. Chặn bàn giao nháp mất căn cứ dù chưa nhận sự kiện. Phát lại sự kiện hai lần không sinh hai hồ sơ | Cổng thử nghiệm v2 |

**Đo trước khi cho chạy thật.** Đối chiếu trên bộ nhãn độc lập theo nguyên nhân, gồm cả ca cần dừng. Báo số hướng và hạn đúng ngay lần đầu trên tổng ca đủ căn cứ, số kết luận sai trên ca thiếu, số lượt mạng trên mỗi phiên công khai, độ trễ phát hiện và độ trễ rà lại hồ sơ. Một ca lộ dữ liệu, dùng điều khoản chưa duyệt hoặc lọt nháp hết căn cứ là lý do dừng mở rộng. Các cổng v2 chưa có kết quả thực nghiệm.
