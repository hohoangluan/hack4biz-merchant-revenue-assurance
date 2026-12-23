# C12 · Policy Engine

## Mục đích

Trả lời các câu hỏi: "Hợp đồng nào áp dụng cho đơn này vào ngày đó? Điều khoản nói gì? Còn thiếu căn cứ nào trước khi đòi?". C12 tra cứu bằng quy tắc, có nguồn và ngày hiệu lực. Tra cứu không gọi mô hình AI.

Mã nguồn: [`policy_engine/`](../../src/backend/policy_engine/) (cửa gọi), [`policy_catalog/`](../../src/backend/policy_catalog/) (quy tắc, tham số, playbook), [`policy_intake/`](../../src/backend/policy_intake/) (đọc tài liệu).

## Quyết định gì, không quyết định gì

| Quyết định | Không quyết định |
|---|---|
| Phiên bản hợp đồng và lịch quyết toán áp dụng | Số tiền phải thu, phí đã tính (C02) |
| Bước được phép, bước bị loại và lý do | Phương án cuối cùng (C05 và người ký) |
| Điều khoản đọc từ tệp đã đủ điều kiện dùng chưa | Quyền khiếu nại khi chưa có điều khoản rõ |

## Đầu vào và đầu ra

- `build_policy(snapshot) -> PolicySnapshot`: hợp đồng, SLA, nguyên nhân và lịch ngày làm việc của gói dữ liệu.
- `PolicySnapshot.resolve(merchant, provider, method, on) -> Resolution`.
- `resolve_policy(ctx, release, case_key, amendments=...)`: câu trả lời theo chủ đề phí, quyết toán, khấu trừ, quyền, hạn và thủ tục. Mỗi câu có tệp, mã dòng, phiên bản, trích dẫn và ngày hiệu lực.
- `test_hypothesis` cấp phép thử cho [C03](c03-ai-verification.md). `query_recovery_policy` cấp bước được phép cho [C05](c05-recovery-agent.md), không gửi nguyên văn điều khoản.
- Lưu ở Z9 của [C09](c09-shared-state.md).

## Quy tắc

Yêu cầu [BR-11](../brd/brd.md#br-11), [US-V1](../brd/brd.md#us-v1), [US-M9](../brd/brd.md#us-m9), quy tắc R06 và R13.3.

**Tra cứu theo ngày sự kiện.** Ngày sự kiện là ngày giao dịch hoàn tất. Thiếu thì dùng ngày khởi tạo. COD dùng ngày đặt đơn.

| Trạng thái | Nghĩa | Cách dùng |
|---|---|---|
| `resolved` | Đúng một phiên bản có hiệu lực | Được dùng, kèm trích dẫn |
| `not_found` | Không có hợp đồng phù hợp | Yêu cầu bổ sung |
| `expired`, `not_effective` | Có bản gần nhất nhưng khác thời điểm | Chỉ nêu tên bản đó, không áp dụng |
| `conflict` | Hai bản cùng hiệu lực | Người có quyền xác định bản ưu tiên |
| `unknown` | Chưa đủ thông tin | Không thay bằng phỏng đoán |

**Khoản phạt của sàn.** `penalty_decision` chỉ cho `dispute_penalty` khi đủ: mốc tính phạt là giờ giao khách, quyền khiếu nại rõ, còn hạn, dòng phạt gắn đúng đơn. Thiếu một điều kiện thì chỉ cho `request_evidence` và liệt kê chứng từ cần lấy. Hạn trong 2 ngày làm việc tới được đánh dấu gấp. Ví dụ ORD-00655 dừng ở xin chứng từ, đề nghị 0 đồng (AC-M9.2).

**Phụ lục do kế toán nhập** ([`agreements.py`](../../src/backend/governance/agreements.py)):

1. Người gửi có tên và có quyền lập phương án. Chủ duyệt. Người gửi không tự duyệt.
2. Ngày hiệu lực nằm trong kỳ hợp đồng. Ký sau ngày bắt đầu thì phải dẫn điều khoản hồi tố.
3. Trích dẫn tối đa 1.600 ký tự. Nội dung có dữ liệu cá nhân bị từ chối.
4. Phụ lục đã duyệt không sửa bản chốt tài chính. Đề nghị cũ dựa trên điều khoản cũ hết hiệu lực.

**Đọc tệp hợp đồng.** Nhận PDF, XLSX hoặc văn bản, tối đa 2 MB. PDF tối đa 50 trang, trong đó 10 trang quét. OCR chạy tại máy. Trang có độ tin cậy dưới 0,80 không được tự áp dụng, phải so với bản gốc.

| Loại đoạn | Kết quả |
|---|---|
| Thủ tục, trích dẫn khớp, đạt kiểm độc lập | `auto_verified`: mới là đề xuất |
| Thủ tục được chủ duyệt, người duyệt khác người nhập | `reviewed`: được dùng làm hướng dẫn chuẩn bị hồ sơ |
| Tiền, hạn, mức phạt | Không vào hướng dẫn tự động. Phải nhập thành phụ lục và chủ duyệt |
| Bản quét | `needs_review`: người khác người nhập so với ảnh gốc |
| Trang công khai hoặc chưa gắn hợp đồng | `reference_only`: chỉ để tham khảo |

AI dùng ở hai chỗ: `cx/gpt-6.1-terra` so nhãn thủ tục với trích dẫn, và Decision 2 chấm rủi ro ([C11](c11-trust-governance.md)). Cloudflare OCR là lựa chọn thêm khi được bật.

**Trang công khai.** Chỉ đọc sáu địa chỉ đăng ký sẵn của GHN, GHTK, J&T và Shopee trong [`external.py`](../../src/backend/policy_intake/external.py). Việc tự kiểm định kỳ mặc định tắt.

## Tham số

Khai báo tại [`parameters.py`](../../src/backend/policy_catalog/parameters.py). Đây là ngưỡng phân tích, không phải quy tắc phê duyệt.

| Tên | Giá trị | Lý do | Nguồn |
|---|---|---|---|
| `recurring_min_cases` | 2 | Cần ít nhất hai hồ sơ độc lập cùng cơ chế | BRD mục 8.9, AC-K3.1 |
| `recurring_window_days` | 30 | Giữ cảnh báo trong kỳ vận hành gần | BRD mục 8.9, AC-K3.1 |
| `concentration_min_n` | 10 | Không cảnh báo từ nhóm quá nhỏ | Giả định của nhóm |
| `concentration_wilson_z` | 1,96 | Cận dưới của khoảng Wilson 95% hai phía | Giả định của nhóm |
| `concentration_rule` | `wilson_lower_bound_gt_overall_rate` | Cận dưới phải vượt tỷ lệ chung | Giả định của nhóm |
| `major_amount_vnd` | 1.000.000 | Đánh dấu khoản lớn để xem sớm. Số chữ ký xem ở C11 | Giả định của nhóm |
| `major_includes_customer_money` | Có | Ưu tiên tiền của khách ở mọi số tiền | Giả định của nhóm |
| `history_cutoff` | 2026-10-31 | Nhóm lịch sử không dùng dữ liệu về sau | Giả định của nhóm |
| `similar_case_k` | 5 | Giới hạn số hồ sơ tương tự được hiện | Giả định của nhóm |
| `annual_cost_of_capital` | 0,12 | Lãi suất năm minh họa cho kịch bản, không phải lãi suất quan sát | Giả định của nhóm |
| `chargeback_assumed_response_business_days` | 5 | Lịch nhắc nội bộ khi thiếu hạn của ngân hàng, không phải SLA đối tác | [Playbook](#playbook), BRD mục 8.10 |
| `partner_reminder_business_days` | 5 | Nhắc đối tác chưa phản hồi sau bàn giao, không phải SLA đối tác | BRD AC-M10.3 |

## Playbook

[`playbooks.py`](../../src/backend/policy_catalog/playbooks.py) nối 22 mã trong `reference/root_causes.csv` với bước xử lý. Mỗi playbook có các bước, chứng từ cần có, điều kiện trước và điều cấm. Mã chưa có playbook trả `no_action`.

| Nguyên nhân | Kiểm trước | Bước |
|---|---|---|
| `NONE` | Đã khớp | Không mở hồ sơ |
| `IN_TRANSIT` | Còn trong hạn | Hẹn kiểm lại. Không đòi, không ghi mất |
| `SETTLEMENT_LATE` | Quá hạn, không bị giữ, đã kiểm hoàn và khoản chuyển gộp | Tra soát đối tác, hẹn kiểm |
| `COD_NOT_REMITTED` | Đã giao, hãng đã thu, quá hạn, chưa có yêu cầu mở | Đòi số ròng, không đòi số gộp |
| `PROVIDER_HOLD` | Có thông báo giữ | Bổ sung hồ sơ giải tỏa, hẹn kiểm |
| `CHARGEBACK` | Có ghi nợ và hạn phản hồi | Chuẩn bị phản hồi tranh chấp |
| `PAYOUT_NETTING` | Mốc phạt, mức phạt, hạn khiếu nại | Xin chứng từ, đủ mới khiếu nại |
| `DUPLICATE_CAPTURE`, `CANCEL_NOT_REFUNDED` | Lần thu gốc, chưa có hoàn | Người dùng hoàn khách ngoài Finora, không hoàn lặp |
| `FEE_OVERCHARGE` | Điều khoản hiệu lực, phần vượt | Chỉ đòi phần vượt đã chứng minh |
| `SHIPPING_OMITTED` | Khách đã trả phí giao | Chỉ đòi phần phí giao bị thiếu |
| `PARTIAL_PAYMENT` | Số khách còn thiếu | Nhắc thu phần thiếu hoặc điều chỉnh hóa đơn |
| `FALSE_PAYMENT_SUCCESS` | Nhật ký POS và đối tác | Đối chiếu, rồi thu lại hoặc điều chỉnh |
| `CASH_DRAWER_SHORT` | Biên bản kiểm quỹ | Xin chứng từ, rồi sửa sổ. Không đòi đối tác |
| `TRANSFER_UNMATCHED` | Đơn ứng viên | Chọn đơn, ghi nhận. Không thu lần hai |
| `FEE_NOT_ACCRUED`, `STALE_FEE_SCHEDULE`, `REFUND_NOT_SYNCED`, `PLATFORM_SUBSIDY_MISSING`, `COMMISSION_NOT_ACCRUED`, `WITHHOLDING_NOT_ACCRUED`, `ORDER_MAPPING_ERROR` | Bảng kê và bút toán | Đề nghị sửa sổ. Không đòi đối tác |
| `ENG_BOOKS_MISMATCH` (mã của engine) | Bút toán sổ cái, sổ chi tiết phải thu | Đề nghị sửa bút toán sai tài khoản hoặc sai số |

Các bước "gửi" là bàn giao mô phỏng. Tiền và sổ được xử lý ngoài Finora.

## Lỗi và dự phòng

- Mô hình không phản hồi: giữ bản gốc, đoạn chưa được dùng, có thể kiểm lại.
- Hai nguồn mâu thuẫn: loại cả hai khỏi hướng dẫn cho tới khi có người xử lý.
- Trang công khai lỗi hoặc sai nội dung: không lưu bản mới.

## Kiểm thử

- [`tests/backend/policy_catalog/`](../../tests/backend/policy_catalog/): `test_policy_engine.py`, `test_automatic_intake.py`, `test_contract_documents.py`, `test_contract_reader.py`, `test_extensions.py`, `test_pdf_layout.py`, `test_second_reader.py`, `test_vpbank_reference.py`.
- [`tests/backend/recovery/`](../../tests/backend/recovery/): `test_contract_import.py`, `test_contract_workflow.py`, `test_policy_library.py`, `test_policy_review.py`.
- [`test_policy_gate.py`](../../tests/backend/governance/test_policy_gate.py), [`test_policy_monitor.py`](../../tests/backend/api/test_policy_monitor.py), [`test_policy_originals.py`](../../tests/backend/api/test_policy_originals.py).

## Giới hạn

- Gói BTC không có văn bản hợp đồng đầy đủ. Nhiều quyền khiếu nại vì vậy ở trạng thái chưa đủ căn cứ.
- Bộ đọc nhận dạng mẫu câu thủ tục phổ biến, không diễn giải pháp lý.

## Lịch sử thay đổi

- 23/12/2026: thêm [`evidence.py`](../../src/backend/policy_catalog/evidence.py). Mỗi mục chứng từ của playbook và hồ sơ đối tác khai trường nguồn trả lời nó, hoặc để trống nếu là chứng từ phải xin. Thêm mục mới mà chưa khai, hoặc khai trường không tồn tại, thì test đỏ. C03 dùng qua `policy_engine.projections.on_file`.
- 22/12/2026: viết lại theo Policy Engine dạng quy tắc, thêm bảng tham số và playbook.
