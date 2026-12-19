# Finora · Đặc tả sản phẩm theo sáu giá trị cốt lõi

**15/12/2026 · Thiết kế mục tiêu vNext · Chủ đề 2 VPBank Hack4Biz**

Kế toán cần biết **tiền lệch ở đâu, từ lúc nào, bao nhiêu, vì sao và phải làm gì hôm nay**. Chủ doanh nghiệp cần biết **ai đang chịu trách nhiệm, việc đã xong chưa và phải thay đổi điều gì để lỗi không lặp lại**. Khi một trong hai người nghỉ việc, cửa hàng vẫn phải giữ được căn cứ, cách xử lý và những lời hẹn còn mở.

Phạm vi quyết định của bản này là yêu cầu nghiệp vụ, cách hai vai sử dụng và điều kiện nghiệm thu. Các mã dưới đây là yêu cầu đích, chưa chứng minh phần mềm đã đáp ứng. Bản này cập nhật hướng sản phẩm ngày 13/12 về phạm vi phòng ngừa của C07 và bộ nhớ C14. Giữ các nghĩa vụ của đề thi, ranh giới tài chính, hai giao diện và mã C01–C14.

[BRD](../brd/brd.md) · [Tổng quan hệ thống](../finora-system-overview.md) · [Danh mục L2](../components/_freeze-record.md) · [Bằng chứng từ đánh giá bản hiện tại](../reviews/finora-2026-12-15/agent-acceptance.md)

**Kiến trúc 1.4** · [Bản đồ tương tác](../architecture/system-map.html) · [Bốn Agent và quyền bộ nhớ](../architecture/agent-architecture.md) · [Phạm vi MVP vận hành](../architecture/operational-mvp.md) · [Ca biên](../architecture/edge-case-catalog.md)

Sáu giá trị giữ nguyên. Ba Agent nghiệp vụ là Investigation, Recovery và **Prevention & Improvement**. Policy Agent trong C12 tra cứu và diễn giải quy định khi người dùng hoặc Agent cần. C11 kiểm quyền. C02 sử dụng bộ quy tắc đã phát hành để xác lập số tiền và hạn.

<a id="values"></a>

## 1. Sáu giá trị nhìn từ công việc của cửa hàng

| Giá trị | Câu hỏi người dùng cần được giải đáp | Kết quả phải dùng được ngay |
|---|---|---|
| **[Detection](#detection)** | Tiền chênh ở đâu, khi nào, bao nhiêu và thuộc về ai? | Danh sách khoản lệch có mốc, hai vế so sánh và đường đi của tiền |
| **[Investigation](#investigation)** | Vì sao lệch? Bằng chứng ở đâu? Tôi còn thiếu gì để kết luận? | Nhận định có chứng cứ, phản chứng và bước kiểm tra phân biệt được các khả năng |
| **[Resolution](#resolution)** | Ngay bây giờ nên làm gì, với ai và bằng hồ sơ nào? | Phương án phù hợp, tài liệu điền sẵn theo bên nhận, nhánh chờ hoặc xin thêm chứng cứ |
| **[Tracking](#tracking)** | Ai đang xử lý? Đã hẹn gì? Khi nào mới thật sự xong? | Người nhận việc, thời hạn, tiến độ và số còn mở đối chiếu được |
| **[Prevention & Improvement](#prevention)** | Sau vụ này cần thay đổi gì để những kỳ sau ít gặp lỗi hơn? | Đề nghị sửa quy trình có căn cứ, người quyết định, kế hoạch thử và cách kiểm chứng |
| **[Business Memory](#business-memory)** | Cửa hàng này vận hành thế nào, đã gặp việc tương tự chưa, cách nào từng hiệu quả? | Ngữ cảnh đúng cửa hàng, đúng thời điểm, có nguồn và có thể sửa, dùng lại bởi ba Agent nghiệp vụ |

Năm giá trị đầu mô tả công việc. **Business Memory đồng hành từ lần mở hồ sơ đầu tiên đến lần đo lại kết quả.** Không bắt người dùng đi qua sáu màn hình. Một giao dịch đúng hạn có thể đi thẳng từ phát hiện sang theo dõi. Một vụ đã đóng có thể trở thành căn cứ để mở một cải tiến riêng.

```mermaid
flowchart LR
    D["Detection<br/>Tìm khoản lệch"] --> I["Investigation<br/>Xác minh nguyên nhân"]
    I --> R["Resolution<br/>Chuẩn bị xử lý"]
    R --> T["Tracking<br/>Theo đến kết quả"]
    D -->|Đúng hạn| T
    T -->|Có phản hồi hoặc chứng từ mới| I
    I -->|Phát hiện cơ chế gây lỗi| P["Prevention & Improvement<br/>Thử thay đổi và đo lại"]
    T -->|Kết quả xử lý| P
    P -->|Kỳ quan sát mới| D
    M[("Business Memory<br/>Riêng từng cửa hàng")]
    M -.->|Tiền lệ và phản ví dụ| I
    M -.->|Cách làm đã xác nhận| R
    M -.->|Thử nghiệm trước| P
    T -->|Lịch sử có nguồn| M
    P -->|Kết quả thực đo| M
```

C02 tính tiền từ chứng từ và chính sách có hiệu lực. Các đường từ bộ nhớ truyền ngữ cảnh hỗ trợ quyết định. Kết luận tài chính mới phải đi qua C02. Kế toán và chủ có thể xem nguồn đã dùng, nêu phản chứng và yêu cầu xem lại theo quyền.

<a id="case-p42"></a>

## 2. Một hồ sơ đi qua đủ sáu giá trị

**Ca kiểm thử độc lập · số liệu và chính sách giả lập.** Cửa hàng An bán qua một hãng giao hàng. Ngày 04/12, An đóng sổ đối soát lúc 10 giờ, múi giờ Việt Nam. Phiên P42 đã đến hạn lúc 09 giờ theo thỏa thuận mẫu. Sao kê của đúng tài khoản đã đủ đến 10 giờ. Đối tác đã chuyển gộp 950.000 đ lúc 09:23, mã B91. Bảng kê chi tiết cho thấy khoản giữ lại 50.000 đ trên G7.

| Vận đơn | Thu hộ | Phí theo thỏa thuận | Dự kiến về | Phân bổ theo bảng kê | Cần làm rõ |
|---|---:|---:|---:|---:|---:|
| G7 | 420.000 | 20.000 | 400.000 | 350.000 | 50.000 |
| G8 | 630.000 | 30.000 | 600.000 | 600.000 | 0 |
| **Phiên P42** | **1.050.000** | **50.000** | **1.000.000** | **950.000** | **50.000** |

**Detection.** Báo có khớp tổng bảng kê. Chênh phát sinh giữa quyền hưởng dự kiến và dòng khấu trừ G7. Không mở vụ ngân hàng chuyển thiếu, không đòi lại khách, không cộng chênh G7 và P42 thành 100.000 đ. Xem được cả ngày giao, hạn phiên, giờ báo có, lúc phát hiện và mốc dữ liệu.

**Investigation.** Mã K9 giải thích 50.000 đ bằng số học. Cần biết K9 áp cho kiện nào và theo điều khoản nào. Bộ nhớ của An có một vụ trước từng bị gán nhầm mã và một vụ K9 hợp lệ. Agent mở hai nguồn gốc được phép xem và tìm dấu hiệu phân biệt. Chưa kết luận hãng phạt sai. Nếu C14 trống, vẫn lập được bảng trên.

**Căn cứ áp dụng.** Tách ba câu hỏi cho C12. Khoản K9 căn cứ vào điều khoản nào ngày phát sinh? Phụ lục riêng của An có ngoại lệ không? Hôm nay R17 cần mẫu bổ sung nào? Tra hợp đồng nội bộ trước. Thông báo công khai tìm thấy chỉ giúp định hướng cho đến khi được thẩm định và chọn đúng. Thiếu phụ lục thì nhờ người giữ hợp đồng. Nếu thiếu mã kiện thực tế thì yêu cầu chứng từ, không tìm giao dịch riêng của An trên Internet.

**Resolution.** Kế toán nhận sẵn bảng phân bổ, danh mục căn cứ, nội dung xác minh và bản nháp khiếu nại có điều kiện ở §5. Nếu An đã có phiếu R17, thao tác chính là bổ sung R17. Chỉ trình yêu cầu hoàn trả khi đã có căn cứ và đủ điều kiện.

**Tracking.** Ví dụ hãng xác nhận phải trả lại 50.000 đ, mới có chứng từ vào tài khoản và phân bổ đúng G7 cho 30.000 đ. Giữ 20.000 đ còn mở, lưu người theo và lần hẹn tiếp. Khi nhận nốt, tất toán phần phải thu. Nếu sổ chưa ghi phần bù, vẫn còn việc cho kế toán. Người tiếp quản nhìn thấy ngay nội dung đã gửi và phần chưa làm.

**Prevention & Improvement.** Giả sử qua nhiều phiên, hồ sơ đã xác minh cùng cho thấy file đối soát do shop xuất bị mất số 0 đầu mã kiện, dẫn đến đối tác gắn nhầm khoản giữ lại. Kiểm một dòng đúng và một dòng sai trước và sau xuất. Đề nghị lưu mã dạng văn bản và kiểm tra độ dài trước khi gửi. Chủ chọn thử tại An, có phương án quay lại. Đo tỷ lệ gán nhầm trên số kiện đủ điều kiện và công sửa. Nếu đối tác xác nhận K9 hợp lệ và dữ liệu không bị mất mã, bỏ đề xuất sửa mẫu vì thiếu căn cứ.

**Business Memory.** Lưu riêng cách xuất file đã được người có quyền xác nhận, mã chứng từ liên quan, trường hợp ngoại lệ và kết quả thử. Ở vụ sau, C03 biết kiểm trường nào, C05 biết cần chuẩn bị cặp file nào, C07 biết biện pháp nào từng thất bại. Khi chuyển sang cửa hàng Bình, cùng mã K9 không cho phép dùng ghi chú, chứng từ hoặc mẫu của An. Chỉ một quy định cấp doanh nghiệp được phê duyệt rõ phạm vi mới có thể dùng chung trong cùng doanh nghiệp.

<a id="detection"></a>

## 3. Detection · Thấy đúng chênh lệch

**Người làm việc** là kế toán đối soát. Chủ xem số tổng và các ngoại lệ cần quyết định, có thể mở đến nguồn theo quyền. [C01](../components/c01-data-integration.md#source-scope) · [C02](../components/c02-financial-intelligence.md#detection-vnext)

| ID | Yêu cầu và tiêu chí chấp nhận |
|---|---|
| DET-01 | Dựng đường đi theo cửa hàng, kênh, phương thức, đối tác, đơn, lần thu, phiên quyết toán, báo có và sổ. Hiện tại mỗi chặng số kỳ vọng, thực tế, đơn vị tiền, phần chưa phân bổ và nguồn. Phân biệt ngày kinh doanh, thời điểm sự kiện, hạn, lúc phát hiện và dữ liệu đầy đủ đến đâu. Cho lọc theo ngày phát sinh hoặc hạn với nhãn rõ. |
| DET-02 | Tách tiền khách có thể phải hoàn, tiền còn phải thu đối tác, đang trong hạn, lỗi sổ, thiếu nguồn và khoản chưa rõ. Một vụ có thể có nhiều nghĩa vụ. Không bù hai bên hưởng khác nhau. Số đã thu gộp chỉ phân bổ một lần. Hiển thị riêng phần đã xác minh, đang chờ và phần chưa giải thích. |
| DET-03 | Nhóm theo nguyên nhân hoặc dấu hiệu và đối tác. Tách số vụ, số đơn duy nhất, số phiên và số tiền cùng phạm vi. Mở nhóm phải truy đến từng dòng. Một nguồn trễ tạo việc kiểm nguồn và giữ các hẹn sắp đến. Khi có bản thay thế, tính lại phần bị ảnh hưởng và cho xem thay đổi so với mốc cũ. |

**Phép thử đảo chiều.** Giữ P42 và B91, bỏ bảng kê chi tiết. Chỉ còn chênh cấp phiên chưa phân bổ. Không tiếp tục gắn 50.000 đ cho G7. Nếu tổng vẫn đúng nhưng chi tiết hai đơn lệch trái dấu, giữ hai dòng điều tra. Thiếu một ngày sao kê phải hiện “thiếu dữ liệu”, không tự điền tiền về bằng 0.

<a id="investigation"></a>

## 4. Investigation · Biết đủ để chọn bước tiếp theo

**C03 điều tra, C04 tiếp nhận xác minh, C02 xác lập lại kết quả.** [C03](../components/c03-ai-verification.md#investigation-vnext) · [C04](../components/c04-human-verification.md#verification-vnext)

| ID | Yêu cầu và tiêu chí chấp nhận |
|---|---|
| INV-01 | Mỗi nhận định nêu rõ phần đã quan sát, nguyên nhân giải thích số tiền, phần chưa giải thích và giả thuyết về quy trình. Dẫn tới đúng nguồn, dòng hoặc đoạn, thời điểm và phiên bản. Không coi điểm lệch đầu tiên là bằng chứng quy trách nhiệm. |
| INV-02 | Tìm bằng chứng phân biệt các khả năng còn hợp lý. Dùng C14 để biết nên mở nguồn nào, tiền lệ nào đã sai và quy trình nào từng thay đổi. Nếu bằng chứng đối lập chưa phân xử, giữ cả hai, nêu điều kiện bác bỏ và hành động đang bị chặn. |
| INV-03 | Tận dụng dữ liệu hợp lệ đã có trước khi hỏi. Chỉ hỏi điều có thể đổi nhánh xử lý, đúng người, kèm lý do và nơi có thể tìm. Có lựa chọn chưa biết, chuyển người khác, bổ sung nguồn, sửa hoặc rút xác nhận. Hiện phần nào đã đủ căn cứ để làm tiếp và phần nào còn chờ. |

**Mẫu kết quả cho kế toán** — “Đã khớp báo có B91 với phiên P42. Dòng K9 giải thích 50.000 đ của G7. Chưa có căn cứ cho biết K9 thuộc kiện này. Xin đối tác cung cấp mã kiện gốc và điều khoản áp dụng qua R17.” Mở đúng dòng K9, không yêu cầu tải lại một bảng kê đã có.

**Mẫu cho chủ** — “Đang xác minh khoản giữ lại 50.000 đ. Đã có người theo phiếu R17. Chưa cần quyết định chi tiền.” Chỉ hiện đã có người khi có bản ghi nhận việc. Tránh gắn nhãn mất tiền hoặc sai phạm nếu còn chờ.

<a id="resolution"></a>

## 5. Resolution · Chuẩn bị sẵn hồ sơ có thể sử dụng

**C05 chọn phương án cho nghĩa vụ hiện tại.** Kế toán xem, sửa và trình. C11 kiểm soát quyền. [C05](../components/c05-recovery-agent.md#resolution-vnext) · [C11](../components/c11-trust-governance.md#memory-authorization) · [C12](../components/c12-policy-capability-catalog.md#prevention-policy)

### RES-01 · Gói xử lý cho người nhận

Mỗi phương án chỉ sinh tài liệu phù hợp với công việc. Tự điền từ bản ghi có quyền sử dụng. Phần thiếu phải có nguồn cần xin và tác động nếu chưa có. Người dùng thấy bản nội bộ và bản ra ngoài riêng biệt.

| Tài liệu | Gói của G7 tại cửa hàng An |
|---|---|
| Danh mục bằng chứng | Đã có bảng kê P42 dòng K9, chứng từ liên quan G7, báo có B91 và điều khoản phí. Còn thiếu liên kết K9 với kiện gốc và căn cứ giữ tiền. Đánh dấu tài liệu được phép gửi, chỉ xem nội bộ hoặc cần che thêm |
| Bảng phân bổ | Điền bảng ở §2, gắn mã nguồn từng dòng, tổng kiểm soát và phần còn mở. Chỉ xuất phần cần thiết cho bên nhận, không gửi dữ liệu G8 nếu không cần |
| Nội dung xác minh | “Nhờ bổ sung vào R17 mã kiện gốc, lý do và điều khoản áp dụng cho dòng K9 trị giá 50.000 đ của phiên P42. Shop đã đối chiếu báo có B91 với tổng phiên.” |
| Bản nháp khiếu nại | Chỉ sẵn sàng trình sau khi có chứng cứ. Ví dụ nếu đối tác xác nhận gắn nhầm và chưa bù, “Theo xác nhận gắn nhầm trên R17 và bảng phân bổ P42, đề nghị điều chỉnh 50.000 đ của G7. Nhờ phản hồi mã và phiên bù.” Gắn chính xác nguồn xác nhận, kiểm lại số còn mở trước khi trình |
| Hướng xử lý theo phản hồi | Nêu người nhận, bằng chứng cần bổ sung, hành động tiếp theo, hạn đã kiểm, nhắc nội bộ và điều kiện dừng cho từng nhánh RES-03 |

**Chuyển loại vụ.** Với đơn hủy, đổi sang bảng từng lần thu, đảo, hoàn, yêu cầu đang chờ và số chưa bao phủ. Với lỗi sổ, tạo bảng trước và sau điều chỉnh, kỳ liên quan, chứng từ gốc và các dòng phải giữ nguyên. Với vụ đang đúng lịch, chỉ tạo mốc kiểm lại. Không sinh thư đòi tiền cho mọi chênh lệch.

### RES-02 · Điều kiện trước khi trình

1. Kiểm đúng cửa hàng, nghĩa vụ, bên hưởng, mã đối tác, phạm vi tài liệu, lần đã gửi, kết quả đang chờ, hạn bắt buộc và xung đột với công việc khác. Nếu thiếu hạn phản hồi bắt buộc, mở việc lấy thông báo có ngày trước khi xin ký phản hồi.
2. Lưu căn cứ, chính sách và phiên bản của phương án. Số tiền, hạn, mã và quyền do hệ thống kiểm tra. Người lập có thể sửa câu chữ. Sửa sự kiện hoặc số liệu phải đi qua xác minh và tính lại. Các trường chưa điền chặn xuất nếu bắt buộc.
3. C11 là nguồn duy nhất cho quy tắc và số người duyệt. Kiểm lại khi ký và khi bàn giao. Nếu thay đổi ảnh hưởng căn cứ, người nhận hoặc số đang xin duyệt, dừng bản cũ và hiển thị phần thay đổi. Giữ nguyên lịch sử. Hệ thống không tự gửi hồ sơ, chi tiền, sửa sổ hoặc đổi chính sách.

### RES-03 · Hành động phụ thuộc phản hồi

| Phản hồi hoặc sự kiện mới | Việc tiếp theo | Điều phải chặn |
|---|---|---|
| Chưa phản hồi hoặc mất kết nối sau khi gửi ngoài | Tra trạng thái và nhắc trên cùng mã, chuyển người dự phòng nếu sát hạn | Mở yêu cầu trùng |
| Cần bổ sung chứng từ | Đối chiếu yêu cầu với tài liệu đã gửi, chỉ chuẩn bị phần thiếu, người có quyền xem lại | Gửi lại cả sao kê hoặc xin lại chứng từ đang có |
| Bên nhận bác, cung cấp điều khoản | So điều khoản đúng kỳ và sự kiện thực tế. Nếu đúng, trình ghi nhận khoản hợp lệ. Nếu còn mâu thuẫn, chuẩn bị phản biện còn hạn | Tự đóng vụ hoặc coi bị bác là mất tiền |
| Chấp nhận bù hoặc báo đã chuyển | Lấy mã bù, theo đến nguồn nhận và phân bổ | Gắn nhãn đã thu hồi từ một lời hứa |
| Có phần tiền bù, phí hoặc đảo mới | C02 tính lại trên từng nghĩa vụ, C05 lập tiếp phần còn đủ điều kiện | Dùng tiếp số gốc hoặc chữ ký cũ |
| Người xử lý nhận thông báo mới không liên quan | Giữ tách biệt, tìm liên kết khi có căn cứ | Đưa nội dung nhầm vào hồ sơ đang xử lý |

<a id="tracking"></a>

## 6. Tracking · Theo đến khi có kết quả

[C06](../components/c06-resolution-lifecycle.md#tracking-vnext) quản lý vụ việc. [C09](../components/c09-shared-state.md#memory-scope) giữ phiên bản, [C10](../components/c10-workflow-orchestrator.md#routing-vnext) điều phối. Đây là hành trình người dùng, giữ các trạng thái kỹ thuật của C06.

| ID | Yêu cầu và tiêu chí chấp nhận |
|---|---|
| TRK-01 | Mỗi việc mở có người nhận hoặc trạng thái chưa ai nhận kèm tuyến giao lại, việc kế tiếp, thời điểm kiểm tra và nguồn hạn. Tách hạn bên ngoài, lời hẹn với khách và nhắc nội bộ. Phản hồi sớm hủy nhắc đã hết lý do. Quá hẹn phải có người xử lý tiếp. |
| TRK-02 | Phân biệt đã duyệt, đã bàn giao, đối tác tiếp nhận, hứa bù, bù một phần, đã đối chiếu, còn lệch sổ và đã thông báo khách. Chỉ kết thúc từng nghĩa vụ có căn cứ hoặc quyết định kết thúc có thẩm quyền kèm lý do và số chưa thu. Tiền tự về, tiền bù, hoàn khách và sửa sổ có cột riêng. Chứng cứ đến muộn có thể mở lại vụ và giữ lịch sử. |
| TRK-03 | Khi đổi ca hoặc nghỉ việc, người mới thấy cả việc ngoài kỳ lọc, khách đã hẹn, mã bên ngoài, bằng chứng gốc, việc đã làm, nguồn hoặc quyền còn thiếu. Nhận theo dõi khác với xác nhận số đầu kỳ. Không sao chép quyền của người cũ. Ghi ai bàn giao, ai tiếp nhận và từ thời điểm nào. |

**Kiểm lúc giao ca.** Người cũ đã lập R17, mất phản hồi và nghỉ việc. Người mới tìm R17, nhận việc, kiểm tra 30.000 đ đã bù và phần còn thiếu 20.000 đ mà không phải gọi người cũ. Nếu chưa có quyền mở thông báo, hiển thị đầu mối cấp quyền, không đưa nội dung đó vào lời tóm tắt. Nếu bù đủ tiền trước lúc gửi, ngừng nháp đòi tiền, ghi nhận đúng nguồn tiền về.

<a id="prevention"></a>

## 7. Prevention & Improvement · Sửa nguyên nhân gây lặp

**C05 giúp xử lý G7 hôm nay. C07 giúp chủ quyết định có nên đổi cách xuất file cho các kỳ tới.** [C07](../components/c07-prevention-improvement-agent.md#prevention-agent) · [C08](../components/c08-strategy-simulation.md)

| ID | Yêu cầu và tiêu chí chấp nhận |
|---|---|
| PRE-01 | Phải truy được từ đề xuất tới chênh lệch, sự cố trọng yếu hoặc điểm yếu kiểm soát đã quan sát. Nhóm theo cơ chế, cửa hàng, đối tác, thời kỳ và mẫu số có nghĩa. Đếm sự cố độc lập. Tìm dòng tương tự không lỗi. Một sự cố nghiêm trọng có thể cần phòng ngừa ngay, nhưng không gọi đó là xu hướng lặp. Chưa biết nguyên nhân thì đề nghị phép kiểm thu hẹp, chưa khuyên đổi cả quy trình. |
| PRE-02 | Cho chủ so giữ nguyên, thay đổi nhỏ thuộc quyền shop và phương án khác khi có căn cứ. Nêu việc đổi, ai làm, chi phí và rủi ro, phạm vi thử, điều kiện đổi ý, mốc đo và đường quay lại. Quyết định của chủ có thể thử, hoãn có lý do, từ chối hoặc yêu cầu thêm dữ liệu. Chọn thử chưa chứng minh đã áp dụng. |
| PRE-03 | Chỉ đo sau khi có xác nhận triển khai và dữ liệu đủ kỳ. So với đường cơ sở có cùng định nghĩa, ghi nhận thay đổi cơ cấu, lỗi mới, phí và công phát sinh. Kết luận giữ, điều chỉnh, quay lui hoặc chưa đủ căn cứ. Lưu cả biện pháp thất bại vào C14 theo phạm vi. Không mở lại mọi vụ đã đóng chỉ vì cải tiến thất bại. |

### Chủ phải nhìn thấy điều gì trước khi thử?

| Tín hiệu có căn cứ | Việc xử lý hôm nay | Thay đổi có thể thử | Cách phát hiện hiệu ứng ngược |
|---|---|---|---|
| Mã chuyển khoản không phân biệt được nhiều đơn | Xác nhận phân bổ với người trả | Chuẩn hóa mã theo đơn, thử QR có tham chiếu tại quầy đủ điều kiện | Đếm giao dịch vẫn phải ghép tay, thời gian chờ tại quầy và giao dịch bị bỏ dở |
| Tiền khách bị hoàn chồng giữa ca | Tra từng lần hoàn và yêu cầu đang chờ | Bắt buộc nối yêu cầu với lần thu gốc và kiểm tra yêu cầu cũ khi giao ca | Số lần gửi lặp, thời gian hoàn hợp lệ và lời hẹn bị trễ |
| Nhiều lô thiếu cùng loại hoa hồng trong sổ | Trình sửa đúng dòng sau xác minh | Thử kiểm tổng theo loại phí trước và sau nhập trên bản sao | Dòng lỗi trên tổng dòng đủ điều kiện, dòng đúng bị sửa sai và giờ kiểm |
| COD trễ do rơi sau giờ chốt đã xác minh | Tra phiên còn thiếu | Thử điều chỉnh giờ bàn giao hoặc thương lượng lịch kết chuyển | Tỷ lệ quá hạn trên các phiên đã đến hạn, công tăng ca và số đơn lỡ giao |

**Ví dụ đo giả lập.** Trước thay đổi có 6 kiện gắn sai trên 200 kiện đủ điều kiện, sau thay đổi có 1 trên 100. Tỷ lệ quan sát từ 3% xuống 1%, giảm 2 điểm phần trăm. Nếu sau thử chỉ lấy được dữ liệu của một trong ba chi nhánh, hoặc điều khoản đổi cùng lúc, phải hiển thị giới hạn so sánh. Không tuyên bố tránh được một số tiền bằng tổng chênh lệch cũ.

**Ranh giới Topic 2.** Vẫn có đánh giá từng merchant và kênh, các lựa chọn giữ, đổi, thêm, bỏ hoặc sửa quy trình, cùng so sánh VPBank phù hợp theo UC-F. Khi thiếu căn cứ để thay đổi, trả “giữ nguyên” hoặc điều kiện cần kiểm, không tạo việc thừa. Phí và kỳ nhận tiền chỉ dùng để đánh giá biện pháp gắn với vấn đề đã phát hiện. Tư vấn tăng doanh thu, tối ưu tồn kho, đầu tư, vay vốn hoặc quảng cáo chung nằm ngoài luồng này.

<a id="business-memory"></a>

## 8. Business Memory · Cùng một câu hỏi, đúng bối cảnh của từng cửa hàng

**C14 Business Knowledge thực hiện giá trị Business Memory.** [Đặc tả bộ nhớ và quyền đọc](../components/c14-business-knowledge.md#business-memory). Tên kỹ thuật giữ nguyên để bảo toàn các tham chiếu hiện có.

| ID | Yêu cầu và tiêu chí chấp nhận |
|---|---|
| MEM-01 | Chọn đúng doanh nghiệp, cửa hàng, người xem, mục đích, mốc biết thông tin và ngày hiệu lực trước khi truy xuất. Trong bản hiện có, dùng phạm vi merchant đã được cấp. Khi một merchant có nhiều điểm bán, phải có khóa điểm bán và quyền rõ ràng mới dùng ký ức riêng của điểm đó. Chưa xác định thì bỏ qua ngữ cảnh cục bộ. Không tìm trên toàn bộ dữ liệu rồi mới che kết quả. |
| MEM-02 | Phân biệt quan sát trích từ bản ghi đã lưu, nhận định AI, lời kể, quy trình được xác nhận, ngoại lệ một lần và kết quả thực đo. Lưu nguồn, phạm vi, phiên bản, người xác nhận nếu có, thời điểm, hiệu lực, mục thay thế và lý do rút. Khi sửa phải cho biết đề xuất nào chịu ảnh hưởng. AI không tự biến giả thuyết thành quy tắc. |
| MEM-03 | Agent phải cho thấy đã dùng tiền lệ nào, nguồn gốc, còn khác gì và vì sao ảnh hưởng đến bước tiếp theo. Lưu kết quả của lần dùng, gồm cả bị bác. Khi người mới vào, tóm tắt quy trình từ C14 và việc tồn trực tiếp từ C06. Khi đổi cửa hàng, thu hồi quyền hoặc sửa bộ nhớ, bỏ ngữ cảnh và nháp phụ thuộc đã lỗi thời. Không có ký ức phù hợp vẫn điều tra từ dữ kiện hiện tại. |

### Ba Agent nghiệp vụ dùng trí nhớ như thế nào?

| Agent | Trước khi làm | Kết quả được phép khác đi | Sau khi làm |
|---|---|---|---|
| C03 Investigation | Đọc kênh, định danh, quy ước, ca tương tự, phản ví dụ có hiệu lực | Ưu tiên tìm đúng trường hoặc chứng từ, bỏ câu hỏi đã được giải đáp hợp lệ | Ghi tham chiếu đã dùng, đề xuất giả thuyết mới hoặc đánh dấu tiền lệ không phù hợp |
| C05 Recovery | Đọc cách tiếp nhận của đối tác đã xác nhận, lý do phiếu cũ bị trả, quy trình nội bộ. Tra yêu cầu đang mở từ C06 | Chọn đúng mẫu, chuẩn bị đúng tệp, bổ sung phiếu hiện hữu, đổi đầu mối khi căn cứ hiện hành cho phép | Ghi căn cứ của đề xuất. Việc thực hiện và phản hồi lấy từ C06, không lấy từ dự định của AI |
| C07 Prevention & Improvement | Đọc sự cố đã xác minh, giới hạn cửa hàng, quyết định hoãn và kết quả thử trước | Bỏ gợi ý đã thất bại khi điều kiện không đổi, trình lý do thử lại nếu có dữ kiện mới | Lưu lựa chọn, việc triển khai và kết quả đo ở ba thời điểm riêng biệt |

**Policy Agent có bộ nhớ riêng.** C12 có thể được cấp quyền ghi nhớ nguồn công khai, phiên bản đã kiểm và lý do từng loại một nguồn. Lịch sử tra hợp đồng có phạm vi riêng. C12 không đọc thẳng V10. C10 chỉ chuyển phần ngữ cảnh tối thiểu C11 cho phép. Khi tra nguồn ngoài, khởi tạo lượt biệt lập không có hợp đồng, lịch sử hay nhận dạng cửa hàng. [Kỹ năng và công cụ C12](../components/c12-policy-capability-catalog.md#policy-skills).

**Hai cửa hàng cùng một chủ.** An được đối tác xác nhận cho phép gom phiếu theo phiên. Bình phải gửi từng mã kiện. C05 tạo một phụ lục theo phiên cho An và từng bản nháp theo kiện cho Bình khi điều kiện hiện hành còn đúng. C03 kiểm cùng một chênh lệch bằng chứng từ riêng mỗi nơi. C07 không lấy kết quả thử tại An làm hiệu quả đã đo của Bình. Người có quyền xem cả hai vẫn phải đổi ngữ cảnh khi chuyển cửa hàng. Không đưa ghi chú nội bộ vào thư cho đối tác.

**Khi cửa hàng chưa có lịch sử.** Dùng danh mục nguồn, điều khoản hiệu lực và luồng mặc định đã được phép. Chỉ hỏi về cách làm riêng nếu câu trả lời thay đổi quyết định. Sau khi xác nhận, cho người dùng chọn giữ cho vụ này hay đề nghị lưu cho các lần sau trong phạm vi được quyền. Quy trình đổi thì kết thúc hiệu lực bản cũ, giữ khả năng giải trình lịch sử.

<a id="experience"></a>

## 9. Hai giao diện dùng cùng căn cứ

| Không gian kế toán | Màn chủ doanh nghiệp |
|---|---|
| Mở ngày làm việc bằng việc sắp mất hạn, tiền khách có rủi ro, lời hẹn, hồ sơ bị trả và phần chưa có người nhận. Có bộ lọc riêng việc đang chờ đúng lịch | Mở bằng khoản cần chủ quyết định, tiền phải giữ, ảnh hưởng và ai đang theo. Chọn từng cửa hàng, thấy phạm vi dữ liệu và thời điểm cập nhật |
| Trong hồ sơ xem đường tiền, nguyên nhân, nguồn, lần xử lý cũ, gói nháp và nhánh tiếp. Ghi chú bộ nhớ nằm cạnh quyết định liên quan | Khi ký thấy đúng số, bên hưởng, hành động, phiên bản, chứng cứ và thay đổi kể từ lần trình trước. Duyệt hoặc yêu cầu xem lại có lý do |
| Khi kết ca bàn giao cả việc ngoài kỳ lọc. Nhận việc từng phần và ghi thiếu quyền, thiếu nguồn | Khu vực cải thiện cho thấy sự cố gốc, điều nên thử, ai triển khai, khi nào đo, rủi ro và kết quả trước. Có thể hoãn hoặc giữ nguyên |

[C13](../components/c13-merchant-experience.md#experience-vnext) lấy cùng một phiên bản căn cứ cho tiêu đề, số liệu, nút hành động và bản nháp. Nếu C03 thấy một lần thu cho đơn hủy, C07 không được gọi đó là thu trùng chỉ vì số tiền thuần dư. Nếu C02 đổi kết quả, mọi quyết định phụ thuộc phải được kiểm lại. Khi AI ngừng, vẫn xem được số liệu, chứng từ, việc đã nhận, lịch theo dõi và biểu mẫu có kiểm soát.

<a id="acceptance"></a>

## 10. Nghiệm thu và thứ tự đưa vào sử dụng

| Đợt | Phạm vi bắt buộc | Bài thử có thể làm thay đổi quyết định |
|---|---|---|
| 1 · Xử lý trọn vụ trên hai cửa hàng | DET, INV, RES, TRK, MEM. Một vụ tiền khách và một phiên đối tác, gồm cả nhánh chờ | Gỡ bảng kê P42, thêm phiếu cũ, nhận bù một phần, đổi người và đổi cửa hàng giữa lúc đang lập nháp. Chặn nhầm tiền, nhầm quyền, gửi lặp và mất việc |
| 2 · Khép đủ sáu giá trị | PRE cùng C14 và các phép so kênh bắt buộc. Có đúng một thay đổi được thử, một phương án bị bác và một nhóm không cần thay đổi trong ca nghiệm thu | Chỉ chọn phương án mà chưa áp dụng thì không đo sau. Thay mẫu số hoặc thiếu nguồn phải hạ kết luận. Thất bại phải xuất hiện ở lần tư vấn sau đúng cửa hàng |
| 3 · Đánh giá song song với quy trình thật khi được phép | Theo BRD §17, đối chiếu quy trình hiện hành, Finora có quy tắc và cùng Finora có AI. Đánh giá riêng kế toán lâu năm, người tiếp quản và chủ | Tắt AI, đưa thư trái với ghi chú cũ, sửa điều khoản, ngắt nguồn, thu hồi quyền khi đang mở. Tính cả thời gian đọc, sửa và công phát sinh ở người khác |

**Các thước đo cần thu** trong cùng cửa hàng và nhóm việc tương đương theo kỳ. Chưa có kết quả pilot.

| Giá trị | Người kiểm | Thước đo và mẫu số |
|---|---|---|
| Detection | Kế toán trưởng | Số vụ đúng loại, đúng số và đúng thời điểm trên toàn bộ vụ đã thẩm định, có lấy mẫu cả giao dịch không cảnh báo |
| Investigation | Kế toán đối soát | Phút đến căn cứ quyết định, tỷ lệ hỏi lại dữ kiện đã có trên tổng câu hỏi, kết luận sai khi thiếu bằng chứng |
| Resolution | Người nhận phiếu | Phiếu đủ ngay lần đầu trên phiếu đã đánh giá, số lần sửa, vụ cần gửi bị bỏ qua và phiếu gửi thừa |
| Tracking | Người giao và nhận ca | Số việc vô chủ, lời hẹn bị lỡ trên số đến hạn, vụ đóng thiếu bằng chứng và thời gian đến kết quả |
| Prevention & Improvement | Chủ và người vận hành | Tỷ lệ lỗi cùng cơ chế trên đơn vị đủ điều kiện trước và sau, chi phí và tác dụng phụ thực tế |
| Business Memory | Người tiếp quản và người kiểm soát | Số lần phải hỏi lại, thời gian dựng lại vụ, số lần dùng sai phạm vi hoặc tiền lệ hết hiệu lực trên các lần thử truy xuất |

Bất kỳ lần nào lộ dữ liệu khác cửa hàng, tạo sai nghĩa vụ, cho phép xử lý trùng, bỏ qua phê duyệt, bịa hạn hay báo đã xong thiếu chứng cứ đều chặn đưa nhánh liên quan vào sử dụng. Chỉ mở rộng khi so trên công việc tương đương cho thấy có ích sau chi phí và không làm giảm độ an toàn. [Bài thử đổi từng dữ kiện và cách đo](../reviews/finora-2026-12-15/agent-tests.md) bổ sung cho nghiệm thu của đề bài.
