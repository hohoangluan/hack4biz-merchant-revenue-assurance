# Rà soát kiến trúc Finora từ phía ngân hàng

[Phiếu chấm](README.md) · [Tình huống nghiệp vụ](merchant-journeys.md) · [Bằng chứng tái hiện](evidence.md)

**Phạm vi đề xuất.** Giữ [L0–L1](../../finora-system-overview.md), hai giao diện, ba tiến trình HTTP và 14 thành phần logic. C02 xác lập số tiền, C05 lựa chọn hành động, C06 theo dõi, C11 kiểm soát, C13 trình bày và C14 hỗ trợ tìm kinh nghiệm. Các thay đổi bên dưới chưa sửa mã, chưa thay hợp đồng đã chốt. Nối tiếp [review ngày 14/12](../../architecture/final-recommendations.md), ưu tiên phần thiếu được thấy đồng thời ở dữ liệu, API và trải nghiệm người nhận.

## 1. E1 · Kỹ sư đối soát chịu trách nhiệm khi số tiền sai

### P0 · Kiểm tra nghĩa vụ hoàn trước khi lập phương án

[DX-DUP-01](../../../src/backend/financial_intelligence/diagnosis.py#L217) đang xem các lần thu thành công khác mã so với lần đầu là phần thu thêm. Nhánh đơn hủy kiểm có hay chưa có khoản hoàn thành công. Hai điều kiện này giải được ORD-00373 nhưng không giải tổng quát được trả góp nhiều phần, hoàn từng phần và thông báo lặp.

| Ca kiểm | Hiện thấy khi AI tắt | Kết quả bắt buộc của bản sửa |
|---|---|---|
| BTC · ORD-00373 | 2 lần thu 931.000 đ, chưa thấy hoàn, đề xuất hoàn 931.000 đ | Giữ đúng tiền khách, tách 922.807 đ ròng. Cần xác minh lần thu và tình trạng hoàn gần nhất, hai người duyệt vì liên quan sổ |
| P01 · thu nhiều phần | Đủ 600.000 đ nhưng đề xuất hoàn 360.000 đ | 240.000 + 360.000 bằng giá phải trả. Không hoàn |
| R02, R03 · hoàn một phần, hoàn đủ | Cả hai đều đề xuất 931.000 đ | R02 còn 631.000 đ. R03 còn 0 đ, vô hiệu bản nháp cũ |
| R05, R10 · đang hoàn | Vẫn có phương án hoàn 931.000 đ hoặc 923.000 đ ở C05 | Giữ nghĩa vụ còn mở nhưng khóa đề nghị cùng phần tiền, tạo việc đối chiếu trạng thái |
| R08 · hủy đã hoàn một phần | Không còn cảnh báo hoàn | 923.000 − 300.000 = 623.000 đ còn phải kiểm và hoàn cho khách |

Các ca P/R thuộc [bộ thử bổ sung](../../../datasets/merchant-scenarios/README.md). Đây là lỗi đề xuất. UI có chặn một số lựa chọn khi nhìn thấy chứng từ hoàn, và hệ thống không thực hiện hoàn thật. Cần chốt đúng tại C02 và C05 để mọi người đọc cùng một nghĩa vụ.

**Thiết kế đề xuất.** C01 giữ mã sự kiện, mã thu, mã hoàn, mã gốc, thời gian nghiệp vụ, thời gian hệ thống nhận và bản sửa của nhà cung cấp. C02 khử lặp theo phạm vi merchant, nhà cung cấp và định danh ổn định. So tổng thu hợp lệ với nghĩa vụ khách phải thanh toán theo trạng thái đơn. Phân bổ khoản hoàn thành công, khoản đảo và khoản chờ vào đúng giao dịch, không trừ cùng sự kiện hai lần. Thiếu liên kết hoặc chưa biết số phải trả thì chuyển xác minh. Dùng quy tắc cho từng hình thức thanh toán trước khi cộng.

C02 công bố riêng số còn nợ khách và phần đang xử lý. C05 chỉ lập đề nghị với phần đủ căn cứ và chưa bị giữ. C06/C11 kiểm lại khi lập, ký và bàn giao. Nếu bản ghi hoàn về giữa hai lượt ký, đánh dấu bản cũ hết hiệu lực, chỉ rõ thay đổi và yêu cầu duyệt lại. Thử lặp thông báo, đảo thứ tự hai lần thu và đổi toàn bộ mã đơn. Không được chọn giao dịch cần hoàn chỉ vì nó đứng sau trong danh sách.

### P0 · Không đồng nhất thiếu quy trình với đã xong

[Ảnh ORD-00085 sau khi lập đề xuất](screens/case85.png) hiện đồng thời **“Đang thiếu”, “Còn thiếu 263.000đ”, “Hồ sơ đã kết thúc”**. Máy bán hàng và sổ báo đã thu, PAY-000082 trên cổng không thành công, chưa có tiền đối ứng. Chưa đủ bằng chứng kết luận khách nợ hay cổng giữ tiền. Nút lập đề xuất đã thay đổi cách tổ chức theo dõi dù không có thêm một chứng từ nào.

[Danh mục hành động](../../../src/backend/policy_catalog/actions.py#L48) giới hạn bước kiểm tra hiện có ở POS. [C05](../../../src/backend/recovery/policy.py#L168) trả `no_action` khi hết phương án hợp lệ. [Màn kế toán](../../../src/frontend/public/js/views/accountant.js#L22) gom vào nhóm đã kết thúc, [nhắc việc](../../../src/frontend/public/js/views/followup.js#L72) loại ra. Với cùng mã FALSE_PAYMENT_SUCCESS, 10/10 ca POS có bước kiểm tra, cả 5 ca WEB không có. Tổng cộng 17/550 hồ sơ cần rà, kể cả nhóm sổ và phí.

| Điều đã biết | Phản ứng nghiệp vụ đề xuất | Điều kiện rời hàng đợi |
|---|---|---|
| Có căn cứ không còn nghĩa vụ | Không cần can thiệp, lưu lý do, nguồn, người và mốc kiểm | Có chứng cứ kết thúc hoặc kết luận hợp lệ. Dữ liệu mới có thể mở lại |
| Trong hạn | Theo dõi, hiện ngày kiểm lại, không khiếu nại | Tiền về đủ hoặc chuyển sang bước xác minh khi đến mốc |
| Chưa có đủ chứng từ | Yêu cầu nguồn cụ thể, giao người và mốc kiểm | C02 nhận chứng cứ mới và tính lại |
| Chưa có phương án hợp lệ dù vẫn còn lệch | Chuyển xử lý thủ công, nêu lý do, không cho gửi lệnh tiền | Hết nghĩa vụ hoặc người có quyền ghi nhận cách xử lý hợp lệ |

Tận dụng `needs_information`, `manual_review`, `watch` đã đề xuất tại [C05](../../components/c05-recovery-agent.md#L288). Với ORD-00085, đưa kế toán về đúng mã VNPAY, kiểm trạng thái cuối, chứng từ thu thay thế, sao kê và bút toán. Chặn thu lại khách khi thiếu căn cứ. Nghiệm thu bằng đối chiếu hai vai sau khi lập đề xuất. Nếu chủ còn thấy thiếu, kế toán phải tìm được người đang xử lý hoặc lý do kiểm chứng được cho việc kết thúc. Không buộc 17 ca thành 17 yêu cầu thu tiền.

### P0 · Ghép đúng mã lô vẫn có thể sai số

[Đường ghép lô](../../../src/backend/financial_intelligence/matching.py#L166) nhận một dòng khớp tham chiếu và gắn cờ mơ hồ khi có nhiều dòng. Cần tách xác định **lô liên quan** khỏi xác nhận **đã nhận đủ**.

- Giữ hai số có dấu cho mỗi lô. Chênh 1 bằng tổng chi tiết trừ tổng tiêu đề. Chênh 2 bằng tổng tiêu đề trừ tổng sao kê có dấu đã xác minh. Không phân bổ cơ học phần chưa rõ cho một đơn.
- B04 nhận hai đợt tổng 780.000 đ phải đối chiếu đủ trước khi đòi. B06 chi tiết và tiêu đề 600.000 đ, ngân hàng 573.000 đ, mở việc 27.000 đ cấp lô. B10 có hai chênh +10.000 và −10.000 đ, giữ cả hai dù tổng bằng 0.
- Một khoản có thể liên quan nhiều lô và một lô có nhiều ghi Có. Lưu dấu vết phân bổ, cấm dùng một phần tiền hai lần. Kết quả từng đơn ghi rõ độ chắc chắn. F03 có hai nghĩa vụ 20.000 đ và 2.000 đ. Sau khi xử lý khoản đầu, khoản thứ hai phải còn người nhận.

## 2. E2 · Kiến trúc sư chịu trách nhiệm về người ký và quyền dữ liệu

### Chữ ký gắn với điều người ký thực sự xem

[Quy tắc C11](../../../src/backend/governance/approval.py#L19) kiểm phiên bản, hai danh tính khác nhau và ngưỡng tiền. A01 đúng 1.000.000 đ cần một người nếu không đổi sổ. A02 thêm 1 đ cần hai. Giữ điều này. Khoảng trống là [API bước hai của chủ](../../../src/backend/api/routes/owner.py#L38) yêu cầu vai chủ trong khi [test API chung](../../../tests/backend/e2e/test_demo_workflow.py#L90) chấp nhận Khoa, kế toán thứ hai. Tối thiểu hai người có tên theo đề vẫn được đáp ứng. Câu “chờ chủ” chưa mô tả đầy đủ ai được ký.

C11 nên trả về một quyết định duyệt dùng chung cho mọi đường vào, bao gồm vai hoặc người được phân công, phiên bản phân công, lý do, người còn thiếu và hành động được phép. Nếu cấu hình doanh nghiệp chỉ cho chủ ký bước hai, mọi đường đều phải áp cùng điều kiện. Nếu cho ủy quyền thì hiển thị người được ủy quyền. Khi thay người đánh giá, kiểm lại quyền hiện hành, giữ bản ghi cũ cho truy vết.

Tạo bản tóm tắt bất biến để ký gồm merchant, nghĩa vụ và phần tiền, mã thu, mã hoàn, trạng thái xác minh, chứng từ, phiên bản chính sách, nội dung gửi và tác động sổ. Khi trả hồ sơ, chuyển cả lý do và yêu cầu bổ sung về người nhận. Bản mới nêu phần đổi so với bản cũ. Dùng lại [thiết kế vị trí ký của C11](../../components/c11-trust-governance.md#L191). Không nhét bằng chứng quyết định vào một trường ghi chú chỉ một phía đọc được.

### Quyết định, nhật ký và sự kiện phải đi cùng nhau

**Đã thử trong bộ nhớ.** Cấp quyền dùng cho tài trợ, sau đó mô phỏng lỗi ghi nhật ký lúc thu hồi. [Lệnh ghi consent](../../../src/backend/governance/consent.py#L51) đã cập nhật Z9 lên bản 2 có thời điểm thu hồi, trong khi [bản hiển thị phụ Z10](../../../src/backend/orchestrator/service.py#L208) vẫn là bản 1. Chỉ có nhật ký cấp. Không có sự kiện thu hồi trong outbox. Thử lại lệnh cũ bị xung đột phiên bản. Chưa có kết nối dùng doanh thu thật, phép thử này không chứng minh đã lộ dữ liệu.

**Trước pilot có dữ liệu thật.** C09 nhận một lệnh có mã duy nhất trong merchant, phiên bản kỳ vọng và dấu kiểm nội dung. Ghi quyết định, bản ghi kiểm toán, sự kiện chờ phát và biên nhận trong cùng giao dịch tại dịch vụ sở hữu DB. Gửi lại cùng mã và nội dung thì trả biên nhận cũ. Cùng mã khác nội dung phải bị từ chối. C10 phát lại và cập nhật bản sao theo thứ tự phiên bản. Nếu không đọc được trạng thái quyền có thẩm quyền, tạm dừng sử dụng thứ cấp. Không dựa vào Z10 để cho phép dùng dữ liệu.

[ConsentRecord](../../../src/backend/contracts/models.py#L210) hiện có merchant, mục đích, người cấp, thời điểm cấp và thu hồi. Bổ sung người nhận, nhóm trường, thời hạn và bản thông báo trước luồng dùng thật theo [C11 A04](../../components/c11-trust-governance.md#L207). Kiểm tại thời điểm dùng kể cả công việc đang chờ. Thử thu hồi khi phiếu đang xếp hàng, khi kết quả được lấy lại từ bộ nhớ đệm và khi hai mục đích độc lập cùng tồn tại.

## 3. E3 · Kỹ sư phải vận hành được khi dữ liệu về muộn và AI không sẵn sàng

### Luồng đề xuất cho lần cập nhật thứ hai

```mermaid
flowchart TD
  I["C01 · Tệp mới hoặc chứng từ bổ sung"] --> G{"Đúng đơn vị, đủ nguồn và mốc dữ liệu?"}
  G -->|Thiếu| Q["C04 và C06 · Giao việc tìm chứng từ, giữ ngày hẹn"]
  Q -->|Nhận thêm chứng từ| I
  G -->|Đủ| F["C02 và C12 · Tính lại nghĩa vụ trên bản dữ liệu mới"]
  F --> D{"Số, chứng từ hay thẩm quyền thay đổi?"}
  D -->|Có| S["C06 · Dừng bản cũ, nêu phần thay đổi"]
  S --> P["C05 · Đề xuất trong tập hợp lệ"]
  D -->|Không| P
  P -->|Còn lệch nhưng thiếu hướng xử lý| Q
  P -->|Có hành động| A["C11 · Người hợp lệ duyệt đúng bản"]
  P -->|Trong hạn| W["C06 · Theo dõi đến mốc kiểm lại"]
  W -->|Chứng từ kỳ sau| I
  A --> H["Người thực hiện bên ngoài Finora"]
  H -->|Phản hồi hoặc sao kê| I
  F -->|Chứng cứ đã tất toán| O["C06 · Đóng phần có căn cứ, giữ phần còn mở"]
  O --> K["C14 · Lưu kinh nghiệm có nguồn và phạm vi"]
```

Đây là luồng mục tiêu. Hiện [implementation-map](../../architecture/implementation-map.md#L22) đã ghi giới hạn của vòng quay lại C02, giao dịch và tác vụ định kỳ. Không tự coi ghi chú của người dùng là sao kê. Gắn trạng thái “đã nhập đến ngày nào” cho từng nguồn. Nếu file sao kê chỉ đến hôm qua, thông báo chưa đủ dữ liệu cho hôm nay. Xử lý khi tải lại cùng file, bản sửa đến muộn, thiếu cột và tệp không có giao dịch. Giữ cả thời điểm nghiệp vụ lẫn thời điểm ghi nhận để tái tạo điều hệ thống biết khi đã ký.

**Hai ưu tiên tích hợp.** Trước tiên kết nối một nguồn đơn hoặc tệp của merchant, một bảng kê chi tiết và luồng ghi Có chỉ đọc. Đối soát số dòng và tổng tiền trước khi phát hành bản chốt. Sau đó mới thêm tiếp nhận mã phiếu và kết quả xử lý. Nếu VPBank là bên thanh toán thẻ, định tuyến hồ sơ cho bộ phận phù hợp. Với COD và sàn, merchant làm việc với hãng hoặc sàn. Ngân hàng chỉ xác minh phần thuộc mình. Không cần tạo Bank Console hay thêm cụm dịch vụ cho MVP.

**Bảo đảm AI không làm gián đoạn công việc.** Hiện khi tắt AI, API vẫn trả `process_change` cho WEB MCH-018, [giao diện](screens/comparison.png) hiện “Chưa có đề xuất AI”. Hiển thị lựa chọn hợp lệ theo luật kèm nhãn nguồn. Cho phép đọc số và chứng từ ngay, yêu cầu diễn giải khi cần. Kết quả muộn phải trùng merchant, phiên bản dữ liệu, quyền và đề xuất trước khi hiển thị. So thời gian đến quyết định, chi phí mỗi hồ sơ và số lần phải sửa giữa các phiên bản. C14 chỉ đưa kinh nghiệm đúng phạm vi và còn hiệu lực, ghi rõ ca chưa có kết quả. Không có tiền lệ đủ tốt thì trả trống.

**Khuyến nghị kênh.** Giữ tỷ lệ đúng hạn trên đơn đã nhận đủ, nhưng đặt cạnh số đơn hết ân hạn chưa đủ và giá trị còn mở. Tái dùng cách xét đơn trưởng thành ở [màn COD kế toán](../../../src/frontend/public/js/views/improvements.js#L225). Với tỷ lệ đúng hạn toàn nhóm, định nghĩa trước tập đủ dữ liệu đã đi hết thời gian quan sát, đếm những đơn nhận đủ đúng ngày hợp đồng trong tập đó. Tách đúng ngày, tới muộn trong ân hạn, quá hạn, chưa đáo hạn và thiếu chứng từ. Không cộng 50 đơn chậm vào mẫu 1.726 một cách cơ học. Bên cạnh mỗi phương án VPBank giữ nguyên kênh, phương thức, đối tác, kỳ, số mẫu, chi phí và tính khả thi. Khi [cách chọn đối chiếu hiện tại](../../../src/backend/prevention/api.py#L77) lấy sản phẩm từ nhóm khác, trả riêng nhóm đó thay vì bỏ tên đối tác ở [API giao diện](../../../src/backend/presentation/owner.py#L223).

## 4. Nên sửa tài liệu nào và ở thời điểm nào?

| Ưu tiên | Tài liệu đang có | Nội dung nên bổ sung, bằng chứng nghiệm thu |
|---|---|---|
| Trước khi chốt bài | [BRD](../../brd/brd.md) §§4, 9, 13–17 và bản DOCX | Thêm nhu cầu tiếp nhận sau nghỉ việc, việc tồn xuyên kỳ, bị trả trình lại. Nối một yêu cầu với vai, ca, kiểm thử, màn và chỉ số. Nêu ca kiểm thất bại thay vì đánh dấu hoàn thành toàn bộ |
| Trước khi chốt bài | [Overview](../../finora-system-overview.md) §§6–9 và [bản đồ triển khai](../../architecture/implementation-map.md) | Thêm sơ đồ lúc có bằng chứng mới. Mỗi cam kết ghi rõ đang chạy, mô phỏng hay mục tiêu, kèm đường tới phép thử trên cùng phiên bản |
| Khi đổi hợp đồng | [C02](../../components/c02-financial-intelligence.md), [C05](../../components/c05-recovery-agent.md), [C06](../../components/c06-resolution-lifecycle.md), [C11](../../components/c11-trust-governance.md), [C13](../../components/c13-merchant-experience.md), [C14](../../components/c14-business-knowledge.md) | Bảng số dư theo nghĩa vụ, trạng thái thiếu bước, người nhận việc, thẩm quyền ký, lịch sử kết quả. Giữ một nơi định nghĩa ngưỡng tại C11. Ghi thay đổi §12 và kiểm lại các nơi dùng theo CLAUDE.md |
| Trước khi chốt bài | [API](../../submission/api-spec.md), [mẫu OpenAPI](../../architecture/case-workspace.openapi.yaml), [Prompt Engineering](../../submission/prompt-engineering.md) | Đối chiếu route thật và mẫu dữ liệu hai chiều. Danh mục prompt theo phiên bản chạy, tham số, tên model được phép công bố, ví dụ bị chặn và chế độ dự phòng. Tách kết quả đo cũ với bản hiện hành |
| Trước thử dữ liệu thật | [C09](../../components/c09-shared-state.md), [C10](../../components/c10-workflow-orchestrator.md), C11 | Chủ hệ thống, phạm vi dữ liệu, nhận dạng do máy chủ xác thực, quyền theo đơn vị, thay người, lưu giữ, phục hồi, cảnh báo, đóng kết nối demo. Chạy diễn tập gián đoạn trước và sau ghi, kiểm không nhân đôi và không phục hồi quyền đã rút |

**Điều kiện đề xuất để đi tiếp.** Bản dự thi cần chứng minh được hành trình, số và giới hạn. Với pilot thật, bắt đầu bằng thử song song chỉ đọc sau khi kiểm quyền, cô lập dữ liệu, kiểm định trường gửi AI và xử lý lỗi ghi. Dừng nếu có dùng sai mục đích, trùng yêu cầu hoàn, thu trước hạn hoặc bỏ việc tiền khách. Chỉ xem xét mở rộng khi nhóm độc lập kiểm lại kết quả, chi phí thực thay vào mô hình và NPV vẫn dương. Đây là đề xuất kỹ thuật cho Finora, chưa phải phê duyệt pháp lý hay quy trình chính thức của VPBank.
