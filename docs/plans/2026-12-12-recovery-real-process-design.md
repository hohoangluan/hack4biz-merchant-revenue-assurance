# Recovery theo quy trình thực tế — thiết kế

Ngày: 12/12/2026 · Trạng thái: bản nháp chờ duyệt · Phạm vi: C05 Recovery Agent, kéo theo C06, C11, C12, C13.

## 1. Vì sao làm

Chủ shop hôm nay tự làm từng bước: tải báo cáo đối tác, dò Excel với sao kê, gọi hotline, soạn email, nhớ hạn, nhắc lại, gạch nợ. Bản L2 hiện tại của C05 đúng về an toàn (không đòi tiền trong hạn, COD theo net, hoàn khách theo gross, tiền khách trước), nhưng chỉ dừng ở "đề xuất rồi bàn giao ra ngoài". Người dùng vẫn phải tự làm phần lớn công việc.

Yêu cầu của chủ dự án (12/12/2026):

- Finora làm thay các bước người ta đang làm tay, **đúng quy trình nghiệp vụ thực tế**.
- Người dùng chỉ bấm **Duyệt** hoặc **Gửi** ở mỗi bước. Finora theo dõi đơn và hỗ trợ tiếp đến khi xong.
- Gửi có thể mô phỏng, nhưng quy trình phải đúng. **Mỗi đối tác có yêu cầu khác nhau**, nên nghiệp vụ theo từng đối tác phải làm kỹ.
- Chỗ nào nghiệp vụ cần con người phán đoán thì vẫn để con người quyết. Finora chỉ gom thông tin cho họ; quyết định cuối cùng là của họ.
- **Ưu tiên dùng dataset BTC cho policy và nghiệp vụ trước.** Nghiệp vụ chuẩn ngoài thực tế được chỉnh, bổ sung sau (§6.3, §12).

## 2. Mục tiêu, không làm, phản mục tiêu

**Mục tiêu**

1. Mỗi ngoại lệ có một **kịch bản nhiều bước** theo đúng thứ tự thực tế: kiểm trước khi đòi → gửi → chờ phản hồi → nhắc/leo thang → nhận tiền → khớp sổ → đóng.
2. Mỗi bước nói rõ: ai bấm, gửi cho ai, qua kênh nào, kèm chứng từ gì, hạn đến khi nào và **hạn lấy từ đâu**.
3. Quy trình phụ thuộc **đối tác** (MoMo khác GHTK khác Shopee khác thẻ). Hồ sơ đối tác là dữ liệu có phiên bản, không viết cứng trong code. Bản đầu dựng từ policy trong dataset BTC (§6.1); lớp quy trình thực tế bổ sung sau.
4. Finora tự chuyển trạng thái từ dữ liệu mới (sao kê, báo cáo đối tác, phản hồi). Người dùng chỉ thấy nút khi tới lượt mình.
5. Mỗi quy tắc gắn nhãn nguồn để giám khảo và người dùng kiểm được.

**Không làm**

- Không kết nối thật với MoMo, GHN, Shopee, ngân hàng. Gửi và phản hồi đều mô phỏng, có nhãn "mô phỏng".
- Không tự hoàn tiền, ghi sổ, xóa nợ, phản hồi chargeback (Case §6.4).
- Không tư vấn pháp lý. Bậc khởi kiện chỉ được nêu là bước ngoài Finora.

**Phản mục tiêu** (đạt kỹ thuật vẫn coi là hỏng)

- Kịch bản chung chung kiểu "gửi tra soát" giống nhau cho mọi đối tác.
- Đòi tiền khi chưa loại trừ khả năng tiền đã về nhưng chưa gắn đơn, đang bị tạm giữ, hoặc đã bị cấn trừ do hoàn/chargeback.
- Tự bịa hạn, số điện thoại, đường dẫn cổng hay điều khoản không có nguồn.
- Chặn việc gấp chỉ vì chưa biết hạn.
- Đóng việc khi chưa có bằng chứng tiền về.
- Finora tự chọn thay người ở điểm cần phán đoán nghiệp vụ (§5.3), hoặc trình bày đề xuất như quyết định đã có.
- Dùng thông tin ngoài dataset để ghi đè policy BTC trong sandbox (ví dụ đổi tài khoản kế toán, đổi đội phụ trách, đổi SLA).

## 3. Ràng buộc

| Ràng buộc | Nguồn | Hệ quả |
|---|---|---|
| Agent đề xuất, không bao giờ thực thi hoàn tiền, phản hồi chargeback, bút toán, xóa nợ, claim | Case §6.4 | Agent không tự gửi. Người có tên bấm Gửi; việc tiền/sổ người dùng làm ở hệ thống gốc |
| Một người duyệt có tên cho mọi hành động; người thứ hai khi trên 1.000.000 ₫ hoặc đổi sổ | Case §6.4, C11 §4 S03 | Giữ nguyên gate C11 cho từng bước gửi và từng gói tiền/sổ |
| Tích hợp đối tác có thể mô phỏng | Case §6.1 | Hộp thư đi/đến mô phỏng |
| Số tiền, hạn hợp đồng do code xác lập (C02) | Overview, CLAUDE.md | Hồ sơ đối tác chỉ chứa **quy trình**. Số tiền và SLA payout lấy từ hợp đồng/dataset |
| L2 đã chốt 12/12/2026 | `_freeze-record.md` | Đổi hợp đồng L2 phải ghi changelog §12 và kiểm file consume (§11) |
| Che PII người mua | Case §6.4 | Tin nhắn cho khách và hồ sơ gửi đối tác dùng mã che `KH-••••` |
| Policy BTC đi trước | Chủ dự án 12/12/2026; `reconciliation-rules.md` ("chính sách của bộ dữ liệu") | Khi xung đột, dataset BTC thắng. Nghiệp vụ ngoài chỉ lấp chỗ BTC để trống, có nhãn |

## 4. Các cách đã cân nhắc

### 4.1 Ranh giới "gửi"

| Cách | Mô tả | Đánh giá |
|---|---|---|
| **A. Chia theo loại bước (chọn)** | Giấy tờ (tra soát, nhắc, xin/nộp chứng từ, thư leo thang): người có tên bấm "Duyệt & gửi", Finora gửi qua kênh mô phỏng. Tiền/sổ (hoàn khách, bút toán, phản hồi chargeback, xóa nợ): Finora làm gói sẵn, người dùng thực hiện ở hệ thống gốc rồi bấm "Đã làm xong"; Finora kiểm lại bằng dữ liệu | Giữ đúng §6.4, người dùng vẫn chỉ bấm |
| B. Mọi bước qua nút Gửi | Kể cả hoàn tiền, bút toán | Vi phạm §6.4 trực tiếp |
| C. Giữ như L2 | Bàn giao, người dùng tự làm, Finora nhắc | Đúng thứ chủ dự án muốn bỏ |

Chủ dự án chấp nhận gửi mô phỏng (12/12/2026). Chia theo loại bước là quyết định của Claude.

### 4.2 Nguồn của kiến thức nghiệp vụ

| Cách | Đánh giá |
|---|---|
| **Playbook + hồ sơ đối tác là dữ liệu có phiên bản, nạp từ dataset BTC trước (chọn)** | Kiểm được, test được, gắn nguồn từng quy tắc; khớp với descriptor C12 đã chốt. AI chỉ viết lời và so phương án trong tập hợp lệ |
| AI tự suy luận từ tài liệu research | Không kiểm chứng được; trái nguyên tắc "code xác lập sự thật" |
| If-else theo mã lỗi trong code | Không xử lý được nhiều đơn, hoàn một phần, leo thang, khác biệt giữa đối tác |

## 5. Quy trình hiện tại và quy trình với Finora

### 5.1 Hôm nay người ta làm gì

Theo Case App. C (giai đoạn 3–7) và research §12:

| Giai đoạn | Người làm | Việc | Hay hỏng ở đâu |
|---|---|---|---|
| Đối chiếu | Kế toán / chủ hộ | Tải báo cáo từng kênh, dò Excel với sao kê, hằng tuần/tháng | Payout gộp không có chi tiết đơn; mã tham chiếu khác nhau; biểu phí đổi |
| Phát hiện | Kế toán | Thấy chênh giữa bán và tiền về | Muộn; lẫn "đang về" với "mất" |
| Tìm nguyên nhân | Kế toán / chủ | Gọi, nhắn ngân hàng, ví, sàn, hãng | Chậm, phụ thuộc trí nhớ |
| Xử lý | Chủ / nhân viên | Email, ticket, nhóm Zalo; claim, hoàn tiền, sửa hóa đơn | Không rõ ai làm; gom chứng từ tay cho từng claim |
| Theo dõi, đóng | Chủ | Nhớ mà hỏi lại | Bỏ dở; đóng trước khi tiền về |

### 5.2 Vòng đời một việc với Finora

```
Phát hiện → Đã kiểm trước khi đòi → Chờ bạn duyệt → Đã gửi (mã yêu cầu)
→ Chờ phản hồi đến ngày X → [Nhắc | Leo thang | Nộp bổ sung] → Tiền đã về
→ Sổ đã khớp → Xong
            ↘ Đối tác từ chối → đề xuất bước tiếp hoặc chấp nhận thất thoát (cần duyệt)
```

Năm loại bước:

| Loại bước | Ai làm | Nút người dùng thấy | Finora làm gì sau đó |
|---|---|---|---|
| `decide` — điểm cần phán đoán nghiệp vụ | Người có thẩm quyền chọn | Các phương án cạnh nhau, không chọn sẵn; nút "Chọn phương án này" | Chỉ gom thông tin: dữ kiện, chứng từ, hạn, hệ quả từng phương án, phương án được đề xuất kèm lý do. Sau khi người dùng chọn mới sinh các bước tiếp theo |
| `send` — giấy tờ gửi ra ngoài | Người có tên bấm | "Duyệt & gửi" (1 hoặc 2 người theo C11) | Gửi qua hộp thư mô phỏng, ghi mã yêu cầu, đặt mốc chờ |
| `do_elsewhere` — động vào tiền/sổ | Người dùng thực hiện ở hệ thống gốc | "Mở gói" → "Đã làm xong" | Chờ dữ liệu xác nhận (bản ghi hoàn, bút toán trong sổ). Không có dữ liệu thì giữ trạng thái "chờ xác nhận" |
| `provide` — cần người dùng cung cấp | Người dùng tải lên/điền | "Tải chứng từ" | Kiểm chứng từ qua C01 rồi mới cho bước sau chạy |
| `auto` — Finora tự làm | Hệ thống | Không có nút | Kiểm trước khi đòi, so sao kê, phát hiện tiền về, soạn sẵn bước tiếp theo |

Người dùng có một **hộp "Chờ bạn"** gom mọi nút đang tới lượt, sắp theo: tiền của khách → hạn gần nhất → số tiền.

### 5.3 Điểm quyết định thuộc về con người

Các điểm dưới đây là bước `decide`. Finora không tự chọn, không chọn sẵn và không tự chuyển sang bước sau. Mỗi điểm hiển thị cùng một khối: **dữ kiện** (số tiền, mốc, trạng thái có nguồn) → **chứng từ** đang có và còn thiếu → **các phương án** kèm hệ quả và hạn → **đề xuất của Finora và lý do** (ghi rõ là đề xuất) → **người được quyền quyết** theo C11.

| Điểm quyết định | Ví dụ phương án | Vì sao phải là người |
|---|---|---|
| Chọn hướng xử lý khi có nhiều phương án hợp lệ | Tra soát ngay / chờ thêm đến mốc / gộp với kỳ sau | Đánh đổi quan hệ đối tác, công sức, rủi ro |
| Leo thang lên thư chính thức, biên bản công nợ hoặc tranh chấp | Leo thang / tiếp tục chờ / dừng | Ảnh hưởng quan hệ làm ăn |
| Chấp nhận thất thoát hoặc xóa nợ | Chấp nhận / đòi tiếp / gộp kỳ sau | Ghi nhận mất tiền; Case §6.4 cấm agent quyết |
| Chargeback: nộp hồ sơ phản hồi hay chấp nhận | Nộp / chấp nhận | Phụ thuộc đánh giá độ mạnh của bằng chứng |
| Cách hoàn khách | Hoàn qua cổng gốc / chuyển khoản trực tiếp / thương lượng với khách | Quan hệ khách hàng, phí không hoàn |
| Xác nhận một khoản báo có chưa gắn đơn thuộc đơn nào | Gắn đơn A / gắn đơn B / chưa đủ căn cứ | Nhiều ứng viên khớp; nhầm là sai sổ |
| Khách trả thiếu | Đòi nốt / chấp nhận giảm giá và điều chỉnh hóa đơn | Quyết định thương mại |
| Đối tác trả lời "cần bổ sung" hoặc "từ chối" | Bổ sung / phản bác / dừng | Phải đọc lý do của đối tác |
| Ghi đè hồ sơ đối tác theo hợp đồng thật | Cập nhật hạn, kênh, đầu mối | Chỉ merchant biết hợp đồng của mình |
| Thiếu quỹ tiền mặt: quy trách nhiệm | Thu ngân bồi hoàn / ghi thiếu quỹ | Liên quan đến nhân viên |

Các bước `send` và `do_elsewhere` sau một điểm quyết định vẫn cần nút duyệt riêng theo C11. Chọn phương án không tự động là duyệt gửi.

## 6. Policy và hồ sơ quy trình đối tác

Hai lớp, nạp theo thứ tự ưu tiên:

1. **Lớp BTC** (§6.1) — đọc thẳng từ dataset, có hiệu lực trong sandbox, thắng khi xung đột. Đủ để chạy bản đầu.
2. **Lớp quy trình thực tế** (§6.3) — chỉ lấp chỗ BTC để trống (kênh, hạn khiếu nại, phản hồi, leo thang chi tiết), gắn nhãn nguồn, merchant ghi đè được. Bổ sung sau.

### 6.1 Lớp BTC: policy rút từ dataset

| Nguồn | Policy | Dùng vào |
|---|---|---|
| `reference/root_causes.csv` | 22 mã × `is_exception`, `loss_stage`, `default_owner` (6 đội: `merchant_finance`, `payment_ops`, `marketplace_ops`, `carrier_ops`, `bank_recon`, `store_ops`), `default_action_vi` | Nhóm hành động, đối tác nhận, bước song song, điều kiện xong và lệnh cấm của từng playbook (§7). Ví dụ: "Không khiếu nại MoMo" (STALE_FEE_SCHEDULE), "Không thu khách lần hai" (TRANSFER_UNMATCHED), "theo dõi đến khi tiền về hoặc có biên bản nợ" (SETTLEMENT_LATE), "khiếu nại trong hạn, đồng thời dự phòng" (CHARGEBACK), "đừng để sổ sách đã đóng" (FALSE_PAYMENT_SUCCESS) |
| `docs/reconciliation-rules.md` §"Việc agent không được tự làm" | Hoàn tiền, void, khiếu nại sang cổng, ghi sổ, xóa công nợ chỉ là đề xuất; **người thuộc `default_owner` phải xác nhận trước khi thực hiện** | Người duyệt thứ nhất thuộc đội `default_owner`; người thứ hai theo Case §6.4 (trên 1.000.000 ₫ hoặc đổi sổ) |
| `reference/sla_policies.csv`, `merchant_provider_contracts.csv` | SLA ngày làm việc, giờ chốt, 1 ngày ân hạn; COD 7 ngày; phí MoMo đổi từ 15/10/2026 | Thời điểm sớm nhất được phép đòi (qua C02); số tiền đòi |
| `reference/chart_of_accounts.csv` + mẫu trong `data/gl_journal.csv` | 11 tài khoản. Mẫu merchant đang dùng: "Cấn trừ phí dịch vụ thanh toán" Nợ 642 / Có 131; "Cấn trừ hoa hồng sàn" Nợ 6422 / Có 131; "Cấn trừ khấu trừ trên payout" Nợ 811 / Có 131; "Cấn trừ phí vận chuyển nhà bán chịu" Nợ 641 / Có 131; "Tiền về" Nợ 112 / Có 131; "Tiền về chưa ghi nhận đủ doanh thu" qua 3387 | Gói bút toán gợi ý dùng **đúng hệ tài khoản và mẫu memo này** (§7.3) |
| `data/payments.csv` | `status`: `held` (15, lý do `RISK_REVIEW`), `collected_by_carrier`, `partial`, `pending`, `failed` | PROVIDER_HOLD: lý do giữ là rủi ro → chứng từ cần nộp |
| `data/cod_shipments.csv` | Hãng GHN / JNT / GHTK, `tracking_no`, `expected_remit_date`, `remittance_status`, `carrier_fee_vnd` | Đơn vị gộp và phụ lục mã vận đơn cho đòi COD |
| `data/settlement_lines.csv`, `settlements.csv` | `penalty` "Phạt giao trễ" (15 dòng); `adjustment` "Cấn trừ phí quảng cáo theo hợp đồng QC, không gắn đơn" (24); `settlement_id`, `bank_reference` | PAYOUT_NETTING có bằng chứng; adjustment là chi phí kỳ, **không khiếu nại theo đơn**; mã kỳ payout cho hồ sơ gộp |
| `data/merchants.csv` | `business_type` (company / household), `vat_registered`, `contact_email` | Có bút toán VAT hay không; withholding chỉ với hộ kinh doanh trên sàn |
| `data/ops_tickets.csv` | 226 ticket `merchant_finance`; BTC: "sổ tay kiểm tra thủ công, không phải đáp án" | Chỉ dùng chống gửi trùng (đã có yêu cầu mở), không là bằng chứng |
| `FOR_TEAMS.md` | Không tự hoàn tiền, không tự ghi nhận thất thoát; số tiền lớn chỉ đề xuất kèm đội phụ trách; không đưa dữ liệu ra ngoài phạm vi cửa hàng | Ràng buộc cứng |
| Case App. C (banking notes) | Theo dõi hạn chargeback; COD quá hạn cần cảnh báo sớm; hủy chưa hoàn và trừ trùng xử lý trước; thẻ thì ngân hàng là acquirer tự xử lý tranh chấp, ví/sàn/hãng thì ngân hàng giúp chuẩn bị hồ sơ; tiền chủ nạp/không rõ nguồn là tín hiệu AML, ghi nhận và phân loại | Thứ tự ưu tiên, cảnh báo sớm, vai trò ngân hàng |
| `samples/worked_examples.md` | 21 ví dụ có số tiền theo mã | Fixture kiểm số trên bản gửi |

Hồ sơ đối tác bản đầu lấy từ lớp BTC:

| Trường | Bản đầu (BTC) |
|---|---|
| `partner_type` | Từ `method_code`/`rail_code` của hợp đồng: EWALLET, QR_GATEWAY, CARD, VIETQR, TRANSFER, COD, ESCROW (sàn/app đồ ăn), CASH |
| `required_ids` | Từ cột dữ liệu: `provider_txn_id`, `provider_order_ref` (ví/cổng/thẻ); `tracking_no` (COD); `channel_order_ref` (sàn); `settlement_id`, `bank_reference` (kỳ payout) |
| `claim_unit` | Ví/cổng/sàn: theo `settlement` kỳ vọng (đối tác × ngày payout); COD: theo hãng × `expected_remit_date`; phí: theo đối tác × tháng |
| `owner_team` | `default_owner` của mã lỗi |
| `done_evidence` | Dòng `bank_statement` khớp `bank_reference`; dòng `settlement_lines` điều chỉnh; `cod_shipments.remitted_at`; `refunds.completed_at` |
| `channels`, `claim_window`, `response_expectation` | BTC không có → kênh mô phỏng chung theo `partner_type`, hạn `unknown` ("làm sớm"), chờ phản hồi giả định; tất cả nhãn `[ASSUMPTION]` cho đến khi lớp §6.3 bổ sung |
| `escalation_ladder` | Lấy từ `default_action_vi` khi có (ví dụ "đến khi tiền về hoặc có biên bản nợ"); phần còn lại là thang chung `[ASSUMPTION]` |

### 6.2 Trường dữ liệu của hồ sơ

| Trường | Ý nghĩa |
|---|---|
| `partner`, `partner_type` | Ví, cổng QR, cổng thẻ (acquirer), chuyển khoản ngân hàng, hãng vận chuyển, sàn TMĐT, app giao đồ ăn, tiền mặt |
| `channels[]` | Kênh khiếu nại theo thứ tự ưu tiên: cổng (tên mục), app, hotline, email, bưu cục, người phụ trách tài khoản. Mỗi kênh có định dạng nội dung riêng |
| `required_ids[]` | Mã bắt buộc khi khiếu nại: mã giao dịch ví, mã vận đơn, mã đơn sàn, mã phiên đối soát, mã chuẩn chi thẻ |
| `required_docs[]` | Chứng từ tối thiểu theo loại vấn đề |
| `claim_unit` | Đơn vị gộp hồ sơ: từng giao dịch, kỳ payout, phiên đối soát COD, tháng |
| `claim_window` | Hạn gửi khiếu nại + nguồn. Chưa rõ thì `unknown`, kèm giá trị sàn nếu có (ví dụ ≥ 60 ngày theo TT15/2024) |
| `response_expectation` | Thời gian phản hồi kỳ vọng + nguồn; chưa rõ thì giả định có nhãn |
| `escalation_ladder[]` | Các bậc leo thang và điều kiện chuyển bậc |
| `done_evidence` | Bằng chứng kết thúc: báo có khớp trên sao kê, dòng điều chỉnh trên báo cáo đối tác, biên bản xác nhận nợ |
| `source_labels` | Mỗi trường gắn `[LAW]`, `[CONTRACT]`, `[PARTNER_DOC]`, `[PRACTICE]`, `[ASSUMPTION]` và đường dẫn nguồn |
| `merchant_overrides` | Merchant hoặc người phụ trách sửa theo hợp đồng thật của mình (ví dụ hạn khiếu nại ghi trong phụ lục); qua duyệt |

Nguyên tắc: **số tiền và SLA payout lấy từ hợp đồng trong dataset** (C12). Hồ sơ đối tác chỉ mô tả **quy trình**. Khi research thực tế khác dataset (ví dụ Grab công bố "trong 3 ngày làm việc", dataset ghi 7), số dùng để tính vẫn theo dataset, còn khác biệt được ghi chú.

### 6.3 Lớp quy trình thực tế — bổ sung sau

Kết quả research 12/12/2026, **chưa dùng trong bản đầu**. Khi bổ sung, chỉ lấp các trường BTC để trống, không đổi policy ở §6.1. "Cần xác nhận" là việc ở §12.

| Đối tác | Loại | Kênh khiếu nại đã biết | Mã bắt buộc | Hạn / phản hồi | Ghi chú nghiệp vụ |
|---|---|---|---|---|---|
| MoMo | Ví | business.momo.vn → Trung tâm báo cáo → Quản lý giao dịch (mục "Giao dịch chờ xác nhận"); mini app Đối tác MoMo, tab Doanh thu `[PARTNER_DOC]` | Mã giao dịch MoMo | Hạn ≥ 60 ngày `[LAW TT15/2024, nguồn thứ cấp]`; phản hồi chưa rõ → 5 ngày làm việc `[ASSUMPTION]` | MoMo có thể tạm giữ doanh thu giao dịch nghi vấn `[PARTNER_DOC]` |
| ZaloPay | Ví | App ZaloPay Merchant (lịch sử, báo cáo) | Mã giao dịch | ≥ 60 ngày `[LAW]`. Có văn bản chính thức "Quy định quy trình tiếp nhận và giải quyết tra soát khiếu nại" — **cần đọc** | |
| VNPAY | Cổng QR | Cổng đối tác quanlydoitac.vnpay.vn (báo cáo) | Mã giao dịch VNPAY | ≥ 60 ngày `[LAW]` | Hợp đồng mẫu có điều khoản đòi bồi hoàn với đơn vị chấp nhận thanh toán `[CONTRACT, bản 2016]` |
| OnePay | Thẻ | Qua acquirer | Mã chuẩn chi, ARN | Chargeback: hạn **của acquirer** (thường ngắn hơn hạn của tổ chức thẻ: Visa 20–30 ngày, Mastercard 45 ngày) `[PRACTICE]` | Với thẻ, ngân hàng là acquirer và tự xử lý tranh chấp (Case App. C) |
| VietQR / chuyển khoản | Ngân hàng | Tra soát tại ngân hàng | Mã giao dịch, nội dung chuyển khoản | ≥ 60 ngày `[LAW]` | Phòng ngừa TRANSFER_UNMATCHED: VietQR động hoặc tài khoản định danh theo đơn (VPBank có) → gợi ý cho C07 |
| GHN | Hãng VC | khachhang.ghn.vn → "COD & Đối soát"; email báo mỗi phiên chuyển tiền `[PARTNER_DOC]` | Mã vận đơn, mã phiên | Chưa rõ `[ASSUMPTION]` | Phí ship có thể trừ thẳng vào COD |
| GHTK | Hãng VC | App → Trung tâm trợ giúp → "Vấn đề đối soát COD"; hotline 1900 6092 `[PARTNER_DOC]` | Mã vận đơn, mã đối soát | Chưa rõ | Lịch đối soát theo ngày shop chọn (ví dụ T2/T4/T6); tiền chuyển trong 24 giờ sau email đối soát |
| J&T | Hãng VC | App J&T Express VN Pro (số dư COD); tổng đài, bưu cục `[PRACTICE]` | Mã vận đơn | Chưa rõ | Chỉ đơn giao thành công **và đã đối soát** mới vào số dư |
| Shopee | Sàn | Kênh Người Bán → Số dư TK Shopee, Báo cáo thu nhập; yêu cầu hỗ trợ có bằng chứng `[PRACTICE]` | Mã đơn Shopee | Khiếu nại điểm phạt: 14 ngày `[PRACTICE]`; khiếu nại phí chưa rõ | Doanh thu ghi khi người mua xác nhận, hoặc ngày thứ 4 sau giao nếu không có yêu cầu trả hàng `[PRACTICE]` |
| TikTok Shop | Sàn | Seller Center → Đối soát nền tảng (Chờ quyết toán / Đã quyết toán), xuất file `[PRACTICE]` | Mã đơn | Sự cố vận chuyển: mốc 7 ngày `[PRACTICE]` | |
| Lazada | Sàn | Chưa research | | | |
| GrabFood | App đồ ăn | App GrabMerchant (Trung tâm trợ giúp), báo cáo email `[PARTNER_DOC]` | Mã đơn Grab | Bồi hoàn đơn hủy tiền mặt: gửi trong 24 giờ `[PRACTICE]`. Tranh chấp: thương lượng → trọng tài thương mại `[CONTRACT: điều khoản thương nhân]` | Trung gian thanh toán là Moca. Trang đăng ký ghi tiền về trong 3 ngày làm việc; dataset ghi 7 |
| ShopeeFood | App đồ ăn | Chưa research | | | |
| Tiền mặt | Nội bộ | Biên bản kiểm quỹ, ca thu ngân | Mã ca | | Không có đối tác bên ngoài |

Bậc leo thang chung cho đối tác thanh toán và vận chuyển `[PRACTICE]`, mỗi hồ sơ được ghi đè:

1. Yêu cầu tra soát/đối soát qua kênh chính.
2. Nhắc lần hai, kèm mã yêu cầu cũ.
3. Thư chính thức cho người phụ trách tài khoản hoặc bộ phận đối tác.
4. Đề nghị **biên bản đối chiếu / xác nhận công nợ**. Đây là bằng chứng quan trọng nếu tranh chấp.
5. Ngoài Finora: thương lượng theo hợp đồng → trọng tài/tòa án. Thời hiệu 3 năm (BLDS 2015 Đ429), 2 năm cho mua bán hàng hóa theo Luật Thương mại `[LAW, nguồn thứ cấp]`.

## 7. Playbook theo mã lỗi

Mỗi playbook gồm: **kiểm trước khi đòi** (tất cả `auto`, chặn nếu fail) → **các bước** (loại bước ở §5.2) → **kết thúc**. Kênh, mã, chứng từ và hạn lấy từ hồ sơ đối tác. Tám mã có tiền thật cần đòi hoặc hoàn được làm sâu; mười hai mã còn lại làm bản ngắn.

Mỗi playbook **bắt đầu từ dòng của mã trong `root_causes.csv`**: `default_action_vi` là xương sống của các bước, `default_owner` là đội làm và đội duyệt thứ nhất. Bước nào chi tiết hơn câu của BTC (thứ tự nhắc, leo thang) thì ghi nhãn `[DESIGN]` hoặc `[ASSUMPTION]`.

| Mã | `default_owner` | `default_action_vi` (BTC) |
|---|---|---|
| SETTLEMENT_LATE | payment_ops | Mở tra soát với nhà cung cấp, theo dõi đến khi tiền về hoặc có biên bản nợ |
| PROVIDER_HOLD | payment_ops | Bổ sung chứng từ theo lý do hold, theo dõi ngày nhả tiền |
| COD_NOT_REMITTED | carrier_ops | Đối soát vận đơn với hãng, yêu cầu bảng kê nộp tiền |
| CHARGEBACK | payment_ops | Lập hồ sơ giao hàng và hóa đơn, khiếu nại trong hạn, đồng thời dự phòng số tiền đã bị trừ |
| PAYOUT_NETTING | marketplace_ops | Khiếu nại kèm mốc thời gian giao hàng, yêu cầu hoàn phạt |
| DUPLICATE_CAPTURE | payment_ops | Hoàn hoặc void một giao dịch, hạch toán phải trả cho đến khi tiền bị trừ lại |
| CANCEL_NOT_REFUNDED | merchant_finance | Khởi tạo hoàn tiền cho khách. Phí cổng có thể không được trả lại |
| FEE_OVERCHARGE | payment_ops | Tách phần phí đúng hợp đồng và phần vượt; khiếu nại phần vượt |

### 7.1 Tám mã làm sâu

**SETTLEMENT_LATE — đối tác chưa trả tiền đúng hạn** (ví, QR, thẻ, sàn, app đồ ăn)

- Kiểm trước khi đòi: C02 xác nhận đã quá hạn kèm ân hạn; không bị tạm giữ; không bị cấn trừ hoàn/chargeback; sao kê ±3 ngày làm việc không có báo có gộp nào khớp số tiền kỳ payout; chưa có yêu cầu đang mở cho cùng phạm vi.
- Bước 1 `send`: yêu cầu tra soát gộp theo **đối tác × ngày payout kỳ vọng**, phụ lục từng mã giao dịch và số net, qua kênh đầu tiên của hồ sơ.
- Bước 2 `auto`: chờ đến mốc phản hồi; tiền về một phần thì lập lại cho phần còn mở.
- Bước 3 `send`: nhắc kèm mã yêu cầu cũ → thư cho người phụ trách tài khoản.
- Bước 4 `decide` → `send`: có leo thang lên đề nghị biên bản xác nhận công nợ hay không.
- Kết thúc: báo có khớp trên sao kê → C02 xác nhận → người dùng bấm "Xác nhận xong".

**PROVIDER_HOLD — đối tác đang giữ tiền**

- Kiểm: lý do tạm giữ (thông báo của đối tác); đã quá ân hạn.
- Bước 1 `provide`: người dùng tải chứng từ theo lý do tạm giữ (hóa đơn, bằng chứng giao hàng, giấy tờ định danh). Finora điền sẵn phần đã có.
- Bước 2 `send`: nộp bổ sung chứng từ, xin ngày nhả tiền.
- Bước 3 `auto`: theo dõi đến ngày nhả; quá ngày thì leo thang theo §6.2.
- Giọng văn: "đáp ứng yêu cầu của đối tác", không gọi là đòi nợ.

**COD_NOT_REMITTED — hãng vận chuyển chưa nộp tiền thu hộ**

- Kiểm: vận đơn giao thành công (không hoàn, không giao thất bại); hãng đã thu; đã quá hạn nộp. Nếu đơn đã nằm trong một phiên đối soát chốt nhưng chưa chuyển tiền thì khiếu nại **theo phiên**, không theo đơn.
- Bước 1 `send`: yêu cầu đối soát qua kênh của hãng (GHTK: "Vấn đề đối soát COD"; GHN: "COD & Đối soát"; J&T: tổng đài/bưu cục), kèm danh sách mã vận đơn, COD, phí hãng, số net.
- Bước 2 `send`: nhắc và yêu cầu bảng kê nộp tiền.
- Bước 3 `send`: đề nghị biên bản đối chiếu công nợ.
- Cảnh báo sớm (`auto`, không đòi): tổng COD tồn ở một hãng vượt ngưỡng thì báo người dùng và gợi ý cho C07 (đổi lịch đối soát, rút COD nhanh). Hãng vận chuyển không phải trung gian thanh toán được cấp phép, nên rủi ro đối tác cao hơn (Case App. C).

**CHARGEBACK — bị ghi nợ tranh chấp thẻ**

- Kiểm: thông báo ghi nợ từ acquirer, mã lý do, **hạn phản hồi của acquirer**. Chưa rõ hạn thì dùng 5 ngày làm việc `[ASSUMPTION]` và hiện đếm ngược lớn.
- Hai nhánh song song:
  - A `do_elsewhere`: gói hồ sơ phản hồi (hóa đơn, bằng chứng giao hàng, log giao dịch, chính sách đổi trả, trao đổi với khách đã che PII); người dùng nộp trên kênh của acquirer rồi bấm "Đã nộp".
  - B `do_elsewhere`: bút toán ghi nhận khoản bị trừ và phí (hai người duyệt vì đổi sổ).
- Bước đầu `decide`: nộp phản hồi hay chấp nhận. Finora gom mã lý do, chứng từ đang có, hạn còn lại và đề xuất (ví dụ "bằng chứng giao hàng thiếu chữ ký, khả năng thắng thấp"); người dùng chọn.
- Kết thúc: acquirer thông báo kết quả → hoàn nhập hoặc giữ nguyên.

**PAYOUT_NETTING — sàn trừ phạt giao trễ dù giao đúng hạn**

- Kiểm: mốc giao thực tế ≤ mốc cam kết; còn trong cửa sổ khiếu nại của sàn (thường ngắn; chưa rõ thì coi là gấp).
- Bước 1 `send`: khiếu nại trên kênh người bán kèm mốc giao, mã vận đơn, ảnh tracking.
- Bước 2 `send`: nhắc.
- Bị từ chối có lý do: bước `decide` (phản bác / chấp nhận thất thoát).

**DUPLICATE_CAPTURE — khách bị trừ tiền hai lần** (tiền của khách, làm trước)

- Kiểm: hai giao dịch thành công cùng đơn; chưa có bản ghi hoàn.
- Bước 0 `decide`: cách hoàn (qua cổng gốc / chuyển khoản trực tiếp khi quá hạn hoàn qua cổng).
- Bước 1 `do_elsewhere`: gói lệnh hoàn/void giao dịch trùng (mã giao dịch, **số khách bị trừ**) theo cách đã chọn.
- Bước 1b `send` (tùy chọn): tin nhắn báo khách, đã che PII.
- Bước 2 `do_elsewhere`: bút toán phải trả khách cho đến khi hoàn xong (hai người duyệt).
- Kết thúc: bản ghi hoàn xuất hiện trong dữ liệu.

**CANCEL_NOT_REFUNDED — đơn hủy chưa hoàn khách** (tiền của khách)

- Giống DUPLICATE_CAPTURE: hoàn qua cổng gốc, quá hạn thì chuyển khoản trực tiếp. Phí cổng có thể không được trả lại → bút toán ghi phí.

**FEE_OVERCHARGE — phí cao hơn hợp đồng**

- Kiểm: biểu phí hiệu lực tại ngày giao dịch (C12); dòng phí trên settlement.
- Ngưỡng trọng yếu: khoản nhỏ được gộp theo **tháng × đối tác**; dưới ngưỡng cả tháng thì bước `decide` (khiếu nại / chấp nhận), Finora chỉ nêu tổng tiền và công sức dự kiến.
- Bước 1 `send`: khiếu nại gộp kèm bảng "phí đúng hợp đồng / phí thực trừ / phần vượt" từng giao dịch.
- Bước 2 `send`: nhắc; đề nghị hoàn hoặc cấn trừ vào kỳ sau.

### 7.2 Mười hai mã bản ngắn

| Mã | Bước chính | Lưu ý bắt buộc |
|---|---|---|
| FEE_NOT_ACCRUED, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, PLATFORM_SUBSIDY_MISSING, REFUND_NOT_SYNCED | `do_elsewhere`: gói bút toán theo §7.3, hai người duyệt (đổi sổ) | **Không khiếu nại đối tác** (BTC). Withholding trong dataset là giả lập, không phải thuế suất pháp định (BTC) |
| STALE_FEE_SCHEDULE | `do_elsewhere`: cập nhật biểu phí nội bộ từ 15/10/2026 + bút toán phần chênh | Không khiếu nại MoMo |
| TRANSFER_UNMATCHED | `auto` gợi ý ứng viên khớp theo số tiền, thời điểm, tên người chuyển → `decide` gắn vào đơn nào → `do_elsewhere` bút toán cấn công nợ | **Không thu khách lần hai.** Phòng ngừa: VietQR động → C07 |
| PARTIAL_PAYMENT | `decide` đòi nốt hay chấp nhận giảm giá → `send` tin nhắn nhắc khách (che PII) hoặc `do_elsewhere` hóa đơn điều chỉnh | |
| SHIPPING_OMITTED | `send`: yêu cầu đối tác trả bổ sung phí ship đã thu | Như SETTLEMENT_LATE, theo hồ sơ đối tác |
| ORDER_MAPPING_ERROR | `do_elsewhere`: sửa liên kết trong phần mềm bán hàng theo mã tham chiếu cổng; mở lại công nợ đúng đơn | Tổng có thể đủ nhưng sai đơn |
| FALSE_PAYMENT_SUCCESS | `provide`: log máy POS → `auto` đối chiếu cổng → `decide` thu lại khách hay ghi thất thoát → bước tương ứng | Không để sổ đã đóng |
| CASH_DRAWER_SHORT | `provide`: biên bản kiểm quỹ → `decide` thu ngân bồi hoàn hay ghi thiếu quỹ → `do_elsewhere` | Ngoài phạm vi đối tác |

### 7.3 Gói bút toán theo hệ tài khoản BTC

Dùng `chart_of_accounts.csv` và mẫu memo trong `gl_journal.csv`. Mọi gói ghi "kế toán xác nhận trước khi nhập" và cần hai người duyệt (đổi sổ). VAT chỉ khi `vat_registered = 1`.

| Mã | Bút toán gợi ý | Nhãn |
|---|---|---|
| FEE_NOT_ACCRUED, STALE_FEE_SCHEDULE (phần chênh) | Nợ 642 / Có 131 "Cấn trừ Phí dịch vụ thanh toán" | `[DATA]` mẫu GL |
| COMMISSION_NOT_ACCRUED | Nợ 6422 / Có 131 "Cấn trừ Hoa hồng sàn" | `[DATA]` |
| WITHHOLDING_NOT_ACCRUED | Nợ 811 / Có 131 "Cấn trừ Khấu trừ trên payout" | `[DATA]` |
| Phí ship nhà bán chịu chưa ghi | Nợ 641 / Có 131 | `[DATA]` |
| PLATFORM_SUBSIDY_MISSING | Ghi nhận doanh thu trợ giá, kết chuyển khoản thừa đang treo 3387 sang 511 | `[DATA]` định nghĩa mã; cặp tài khoản `[DESIGN]` |
| REFUND_NOT_SYNCED | Giảm doanh thu (Nợ 511), giảm VAT (Nợ 3331) / Có 131; phần phí không được hoàn ghi 642 | `[DATA]` định nghĩa mã; cặp tài khoản `[DESIGN]` |
| TRANSFER_UNMATCHED | Sau khi người dùng chọn đơn: cấn công nợ Nợ 3387 (hoặc 112 nếu chưa ghi) / Có 131 | `[DESIGN]` |
| DUPLICATE_CAPTURE | Ghi khoản phải trả khách tại 3387 đến khi hoàn xong | `[DESIGN]`, CoA BTC không có tài khoản phải trả riêng |
| CHARGEBACK | Khoản bị trừ khi đang khiếu nại: 138; khi chấp nhận: 811 | `[DESIGN]`, CoA BTC không có tài khoản dự phòng |
| CASH_DRAWER_SHORT | Thu ngân bồi hoàn: Nợ 138 / Có 111; ghi thiếu quỹ: Nợ 811 / Có 111 | `[DESIGN]` |

Cặp tài khoản `[DESIGN]` cần người làm kế toán của đội kiểm trước khi chốt. Chuẩn mực ngoài (TT133, TT88/2021) chỉ đối chiếu ở lớp bổ sung sau.

## 8. Trình bày cho người dùng

### 8.1 Thẻ giải pháp

```
MoMo chưa trả 3 đơn ngày 25/11 · thiếu 1.284.000 ₫ · quá hạn 4 ngày làm việc      [Đang thiếu]
① Vì sao chắc      Hạn về 26/11 (T+1, chốt 17h, +1 ngày ân hạn) · sao kê 26/11–02/12 không có khoản khớp
② Đã kiểm          ✓ không bị tạm giữ   ✓ không có hoàn/chargeback   ✓ không có báo có chưa gắn đơn
③ Tiến độ          ● Phát hiện ● Đã kiểm ◉ Chờ bạn duyệt ○ Đã gửi ○ Chờ phản hồi ○ Tiền về ○ Sổ khớp
④ Bước bây giờ     Gửi yêu cầu tra soát cho MoMo (kênh mô phỏng) · kỳ payout 26/11, 3 mã giao dịch
                   Người duyệt: đội payment_ops (default_owner) · 1 người vì ≤ 1.000.000 ₫/việc theo C11
                   [Xem bản sẽ gửi]   [Duyệt & gửi]
⑤ Sau đó           Chưa có phản hồi sau 5 ngày làm việc (giả định) → Finora soạn sẵn thư nhắc
                   Theo dõi đến khi tiền về hoặc có biên bản nợ (BTC) → bạn quyết có đề nghị biên bản không
⑥ Hạn              Hạn gửi tra soát: chưa rõ — làm sớm (dataset BTC không quy định)
⑦ Xong khi         Sao kê có báo có MoMo khớp 1.284.000 ₫, hoặc có biên bản xác nhận nợ
```

Quy tắc:

- Mỗi thẻ chỉ có **một nút chính**: bước tới lượt người dùng. Các bước sau chỉ hiển thị.
- Khi bước tới lượt là `decide`, khối ④ thay bằng các phương án đặt cạnh nhau, không có phương án nào chọn sẵn; đề xuất của Finora có nhãn "Finora đề xuất" và lý do.
- "Xem bản sẽ gửi" mở đúng định dạng kênh: nội dung dán cổng, email, kịch bản gọi hotline, hoặc phiếu cho bưu cục.
- Hạn luôn đi kèm nguồn. Hạn `unknown` hiện chữ "chưa rõ — làm sớm", không bị ẩn.
- Câu chữ theo design-system §6: AI nói "đề xuất", "bản nháp". Chỉ sau khi người dùng bấm gửi mới hiện "Đã gửi (mô phỏng) lúc …, mã yêu cầu …".

### 8.2 Hộp "Chờ bạn"

Danh sách mọi nút đang tới lượt người đăng nhập, sắp theo tiền khách → hạn → số tiền. Mỗi dòng: việc, số tiền, hạn, nút. Bấm từ đây không cần mở chi tiết nếu người dùng đã xem bản gửi.

### 8.3 Dòng thời gian việc

Mỗi việc có nhật ký: Finora phát hiện, Finora kiểm, ai duyệt, đã gửi gì cho ai, đối tác trả lời gì (mô phỏng), tiền về khi nào, ai xác nhận đóng. Đây cũng là audit trail theo Case §6.4.

## 9. Theo dõi đến khi xong

| Tín hiệu | Nguồn | Finora làm |
|---|---|---|
| Đến mốc chờ phản hồi | Lịch C06/C10 | Soạn sẵn bước nhắc/leo thang, đưa vào "Chờ bạn" |
| Sao kê mới có báo có | C01 → C02 | Khớp với việc đang mở; đủ thì chuyển "Tiền đã về"; thiếu thì lập lại cho phần còn mở |
| Báo cáo đối tác có điều chỉnh | C01 → C02 | Như trên |
| Phản hồi đối tác (mô phỏng) | Hộp thư đến mô phỏng | Phân loại: đã nhận / cần bổ sung / từ chối / đã thanh toán. "Cần bổ sung" hoặc "từ chối" → bước `decide` kèm nguyên văn lý do của đối tác |
| Người dùng chưa bấm sau N ngày | C06 | Nhắc người phụ trách; hạn gần thì nhắc người duyệt thay thế nếu có |
| Bằng chứng có thể đổi số tiền | C01 | Dừng các bước bị ảnh hưởng, quay về Understand (giữ như L2) |

"Đã gửi" hay "đối tác báo đã xử lý" **không** làm việc thành xong. Chỉ dữ liệu tiền về đã được C02 xác nhận mới chuyển sang "Tiền đã về" (giữ như L2).

## 10. Gửi mô phỏng

- Hộp thư đi: mỗi lần gửi lưu kênh, người nhận, nội dung đã render, phụ lục, người duyệt, thời điểm, mã yêu cầu sinh ra. Nhãn "mô phỏng" trên mọi màn hình.
- Phản hồi mô phỏng cho demo là kịch bản có nhãn, gắn theo đối tác. Ví dụ MoMo: "đã nhận" sau 1 ngày; GHTK: "cần bổ sung bảng kê" rồi "đã chuyển tiền". Không dùng phản hồi mô phỏng làm bằng chứng tiền về: tiền về phải đến từ dữ liệu sao kê.
- Không có kết nối mạng ra ngoài. Đổi sang kết nối thật sau này chỉ thay bộ gửi, không đổi quy trình.

## 11. Bộ công cụ của agent (C05)

Mọi công cụ chỉ đọc hoặc chỉ soạn; không công cụ nào gửi, hoàn tiền hay ghi sổ. Gửi chỉ xảy ra khi người dùng bấm (C06 thực hiện qua hộp thư đi).

| Nhóm | Công cụ | Việc |
|---|---|---|
| Kiểm trước khi đòi | `find_candidate_bank_credits` | Tìm báo có chưa gắn đơn trong cửa sổ quanh ngày payout kỳ vọng (đọc kết quả C02) |
| | `get_hold_and_dispute_status` | Trạng thái tạm giữ, hoàn, chargeback của các giao dịch liên quan |
| | `get_cod_session_status` | Phiên đối soát COD của hãng: đã chốt chưa, đã chuyển chưa |
| | `list_open_requests` | Yêu cầu đang mở với cùng đối tác/phạm vi, tránh gửi trùng |
| Quy trình | `get_root_cause_policy` | Dòng `root_causes.csv` của mã: đội phụ trách, hành động mặc định, lệnh cấm |
| | `get_partner_profile` | Hồ sơ quy trình đối tác (lớp BTC, cộng lớp thực tế khi có), đã áp dụng override của merchant |
| | `get_playbook` | Playbook theo mã lỗi × loại đối tác |
| | `next_step_from_history` | Bậc tiếp theo trên thang leo thang theo lịch sử việc (tất định) |
| | `resolve_deadline` | Hạn + nguồn; `unknown` kèm giá trị sàn nếu có |
| Soạn | `group_claims` | Gộp theo đơn vị của hồ sơ đối tác (kỳ payout, phiên COD, tháng) |
| | `render_for_channel` | Render theo kênh: nội dung cổng, email, kịch bản gọi, phiếu bưu cục, tin nhắn khách |
| | `build_annex` | Phụ lục từng giao dịch/vận đơn (CSV + bảng trong thư) |
| | `draft_journal_package` | Gói bút toán theo hệ tài khoản và mẫu memo BTC (§7.3), nhãn "kế toán xác nhận" |
| Kiểm và theo dõi | `verify_numbers_against_sources` | Mọi số trong bản gửi khớp nguồn C02 |
| | `mask_pii` | Che dữ liệu người mua |
| | `propose_followup` | Mốc, điều kiện và bước dự kiến cho C06 |
| | `materiality_check` | Gộp hoặc đề xuất chấp nhận khoản nhỏ theo ngưỡng cấu hình |

AI dùng các công cụ này để chọn trong tập bước hợp lệ và viết lời. Code quyết thứ tự bước, số tiền, hạn và người duyệt.

## 12. Nghiên cứu nghiệp vụ chuẩn — bổ sung sau

Không chặn bản đầu (bản đầu chạy bằng lớp BTC). Làm khi chỉnh lớp quy trình thực tế ở §6.3. Mỗi kết quả ghi nguồn và ngày đọc.

1. Đọc nguyên văn TT15/2024/TT-NHNN Điều 6 (bản hợp nhất mới nhất): hạn gửi tra soát, hạn xử lý, hạn phản hồi.
2. Đọc văn bản tra soát khiếu nại chính thức của ZaloPay; tìm văn bản tương đương của MoMo, VNPAY.
3. Điều khoản thương nhân của Shopee, TikTok Shop, Lazada, GrabFood, ShopeeFood: hạn khiếu nại phí/phạt/thiếu tiền, kênh.
4. Điều khoản COD của GHN, GHTK, J&T: hạn khiếu nại đối soát, bồi thường khi nộp chậm.
5. Quy trình chargeback tại acquirer Việt Nam (hạn merchant phải phản hồi).
6. Bút toán chuẩn cho hộ kinh doanh theo TT88/2021 cho từng mã ở §7.2.
7. Luật BVQLNTD 2023 và văn bản hướng dẫn: nghĩa vụ hoàn tiền khi trừ trùng hoặc hủy đơn.

Thứ gì không xác minh được thì giữ `[ASSUMPTION]` có nhãn và cho merchant ghi đè theo hợp đồng của họ.

## 13. Ảnh hưởng tới tài liệu đã chốt

| Tài liệu | Thay đổi | Loại |
|---|---|---|
| Overview | Ranh giới thực thi: giấy tờ gửi trong Finora (mô phỏng) sau khi người có tên duyệt; tiền/sổ vẫn ngoài Finora | Đổi quyết định L1, cần chủ dự án duyệt |
| C05 | Plan nhiều bước có loại bước (gồm `decide`); playbook và hồ sơ đối tác là input; bộ công cụ §11; gói thông tin cho điểm quyết định §5.3 | Đổi hợp đồng L2 → changelog §12 |
| C06 | Trạng thái `sent`, `awaiting_response`, `escalated`, `awaiting_confirmation`; hộp thư đi/đến mô phỏng; tự soạn bước tiếp theo khi đến mốc; bỏ dòng "auto-send vượt MVP" | Đổi hợp đồng L2 |
| C11 | Gate cho từng bước `send` và từng gói `do_elsewhere`; xác nhận "Đã làm xong" do người có tên bấm và ghi audit | Mở rộng, không đổi ngưỡng |
| C12 | Descriptor mới: Partner Process Profile, Playbook; override của merchant qua duyệt | Mở rộng S04 |
| C13 | Thẻ giải pháp, hộp "Chờ bạn", dòng thời gian việc | Mở rộng UI |

## 14. Để lại cho người làm

- Schema chi tiết của profile và playbook, định dạng lưu (JSON/YAML), vị trí trong `policy_catalog`.
- Ngưỡng trọng yếu mặc định, cửa sổ tìm báo có, số ngày chờ phản hồi giả định (đều cấu hình được, có nhãn).
- Nội dung kịch bản phản hồi mô phỏng cho demo.
- Thứ tự triển khai: (1) nạp lớp BTC §6.1 vào `policy_catalog`; (2) playbook cho bốn tình huống demo (ORD-00047 COD, ORD-00373 hoàn khách, ORD-02186 không làm gì, ca đội chọn); (3) mở rộng đủ tám mã sâu và mười hai mã ngắn; (4) sau cùng mới bổ sung lớp quy trình thực tế §6.3.

## Nguồn

- MoMo: [quản lý giao dịch chưa ghi nhận](https://www.momo.vn/tin-tuc/thong-bao/tinh-nang-moi-quan-ly-giao-dich-chua-ghi-nhan-vao-5577), [tạm giữ giao dịch nghi vấn](https://www.momo.vn/tin-tuc/thong-bao/momo-dong-hanh-cung-quy-cua-hang-tang-cuong-bao-8332)
- ZaloPay: [quy định quy trình tiếp nhận và giải quyết tra soát khiếu nại](https://static.zalopay.com.vn/webresources/ver170109/data/QUY-DINH-QUY-TRINH-TIEP-NHAN-VA-GIAI-QUYET-TRA-SOAT-KHIEU-NAI.pdf)
- VNPAY: [hợp đồng mẫu 2016](https://congty.vnpay.vn/documents/Hợp%20đồng%20VnPayment%2014_12_2016.pdf), [hướng dẫn cổng đối tác](https://quanlydoitac.vnpay.vn/hdsd/en/bao-cao-thong-ke/bao-cao.html)
- TT15/2024: [luatvietnam](https://luatvietnam.vn/tai-chinh/thong-tu-15-2024-tt-nhnn-cua-ngan-hang-nha-nuoc-viet-nam-quy-dinh-ve-cung-ung-dich-vu-thanh-toan-khong-dung-tien-mat-358544-d1.html), [lawnet](https://lawnet.vn/thong-tin-phap-luat/en/chinh-sach-moi/procedures-for-handling-and-correcting-errors-tracking-requests-and-complaints-in-payment-transactions-and-payment-intermediary-in-vietnam-from-july-1-2024-140048.html)
- GHN: [đối soát COD linh hoạt](https://ghn.vn/blogs/tin-tuc-ghn/huong-dan-su-dung-tinh-doi-soat-cod-linh-hoat-moi). GHTK: [rút tiền COD](https://ghtk.vn/huong-dan-rut-tien-cod-ghtk-moi-nhat-2025-nhanh-chinh-xac-tu-dong/), [khiếu nại và bồi hoàn](https://ghtk.vn/quy-trinh-xu-ly-khieu-nai-va-boi-hoan/). J&T: [Sapo đối soát COD](https://www.sapo.vn/blog/doi-soat-cod)
- Shopee: [BigSeller khiếu nại điểm phạt](https://www.bigseller.com/blog/articleDetails/3551.htm), [BigSeller Shopee trả tiền khi nào](https://www.bigseller.com/blog/articleDetails/shopee-tra-tien-cho-nguoi-ban-khi-nao.4996.htm). TikTok Shop: [BigSeller chu kỳ quyết toán](https://www.bigseller.com/blog/articleDetails/931/chu-ky-quyet-toan-tiktok-shop-va-cach-doi-soat-tiktok-chuan-xac.htm)
- Grab: [điều khoản thương nhân GrabFood](https://www.grab.com/vn/terms-policies/merchant-terms-and-conditions/), [trang đối tác](https://www.grab.com/vn/merchant/food/), [Sapo bồi hoàn GrabFood](https://www.sapo.vn/blog/boi-hoan-grabfood)
- Chargeback: [Chargebacks911](https://chargebacks911.com/chargeback-rules/chargeback-time-limits/visa-chargeback-time-limit/), [ClearSale](https://www.clear.sale/blog/understanding-visa-chargeback-time-limits)
- Thuế, kế toán, thời hiệu: [EY về NĐ 117/2025](https://www.ey.com/vi_vn/technical/tax/tax-and-law-updates/tin-nhanh-tu-van-thue-nhan-su-thang-6-nam-2025-nghi-dinh-117-ve-quan-ly-thue-doi-voi-hoat-dong-kinh-doanh-tren-nen-tang-thuong-mai-dien-tu-nen-tang-so), [MISA hàng bán bị trả lại TT133](https://amis.misa.vn/?p=24890), [LSVN Điều 429 BLDS](https://lsvn.vn/thoi-hieu-khoi-kien-ap-dung-doi-voi-loai-hop-dong-co-dieu-kien-theo-quy-dinh-tai-dieu-429-blds-2015-a70026.html)
- VietQR/tài khoản định danh: [VietinBank thu hộ định danh](https://developer.vietinbank.vn/vtb/openbanking/system/files/2026-03/VIETINBANK_Thu%20h%E1%BB%99%20%C4%91%E1%BB%8Bnh%20danh%20g%E1%BA%AFn%20m%C3%A3%20VietQR.pdf)
