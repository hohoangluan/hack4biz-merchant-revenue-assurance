# C05 · Recovery Agent

## Mục đích

Trả lời câu hỏi của kế toán: "Bây giờ nên làm gì, với ai, bao nhiêu tiền, cần chứng từ nào?". Recovery Agent là Agent thứ hai của Finora. Code dựng danh sách phương án được phép kèm số tiền. Agent chọn một phương án, giải thích và soạn nội dung để kế toán sửa.

Mã nguồn: [`src/backend/recovery/`](../../src/backend/recovery/), lời nhắc [`recovery.v6.md`](../../src/backend/agents/prompts/recovery.v6.md), mô hình `cx/gpt-6.1-terra`.

## Quyết định gì, không quyết định gì

| Code quyết định | Agent làm | Không ai trong C05 được làm |
|---|---|---|
| Hành động nào đủ điều kiện | Chọn một phương án theo mã ngắn `OPT-n-xxxxxx` | Ký hoặc hạ số chữ ký |
| Số tiền, bên nhận, hạn, chứng từ | Viết lý do, so sánh phương án, soạn tin nhắn | Gửi yêu cầu, chuyển tiền, ghi sổ |

## Đầu vào và đầu ra

- `propose(...) -> ResolutionProposal`: đọc bản chốt của C02, báo cáo C03, đánh giá C04, chính sách C12 và kinh nghiệm C14.
- `revise(...)`: kế toán sửa nội dung, tạo phiên bản mới.
- Mỗi đề xuất lưu ở Z5 với mã `RPL-…` và số phiên bản. Trường `source` cho biết phần viết là `ai` hay `fallback`.
- API: `POST .../propose`, `POST .../revise`. Sự kiện: `ResolutionPlanProposed`.

## Quy tắc

Yêu cầu [BR-03](../brd/brd.md#br-03), [BR-04](../brd/brd.md#br-04), [BR-11](../brd/brd.md#br-11), quy tắc R13.2 và R13.3.

**Danh mục hành động** ([`actions.py`](../../src/backend/policy_catalog/actions.py)):

| Nhóm | Hành động | Số tiền |
|---|---|---|
| Đòi đối tác | `claim_cod`, `claim_payout`, `dispute_penalty`, `chargeback_response` | Số ròng còn thiếu |
| Khách hàng | `refund_customer`, `collect_customer_balance` | Số khách đã trả hoặc còn thiếu |
| Sổ sách | `correct_books`, `adjust_invoice` | Phần lệch sổ |
| Kiểm tra | `request_evidence`, `provide_hold_evidence`, `investigate_pos` | Không kèm yêu cầu tiền |
| Không gửi gì | `wait_and_recheck`, `no_action` | 0 đồng |

1. **Chỉ nguyên nhân `verified` mới mở đề nghị tiền.** Nghi vấn hoặc chưa rõ chỉ được xin chứng từ hay hẹn kiểm (AC-M9.2).
2. **Tiền khách xử lý trước.** Còn lệnh hoàn đang chờ thì chỉ cho kiểm lại vào ngày làm việc kế tiếp (AC-M8.2).
3. **Còn trong hạn thì chờ.** Hồ sơ nhận `wait_and_recheck` kèm ngày kiểm. ORD-02186 kiểm lại 04/12/2026 (AC-M6.1).
4. **Phạt sàn cần quyết định của C12.** Chưa rõ điều khoản hoặc hạn thì xin căn cứ, 0 đồng. ORD-00655 thuộc trường hợp này.
5. **Một nghĩa vụ, một hướng.** Hành động đang mở trên cùng nghĩa vụ chặn hành động trùng.
6. **Hãng báo đã chuyển hoặc kế toán phản đối phát hiện.** Chỉ còn `request_evidence` 0 đồng.
7. **Kinh nghiệm cũ chỉ là gợi ý.** Khi C14 có đủ quan sát về thời gian tiền về, code thêm phương án kiểm lại một ngày làm việc. Phương án đòi vẫn còn.
8. **Kiểm lại lựa chọn của Agent.** `verify` so mã phương án, hành động, số tiền, căn cứ và trích dẫn. Sai một điểm thì dùng phương án của quy tắc.
9. **Khối số tiền trong tin nhắn do code viết.** Kế toán sửa phần lời, tối đa 2.000 ký tự. Phiên bản mới không mang theo chữ ký cũ.

Decision 2 chấm từng phiên bản trước khi ký. Số chữ ký và ý nghĩa điểm ghi ở [C11](c11-trust-governance.md). Phương án có thể được soạn trước khi kế toán xác nhận nguyên nhân, nhưng chưa ký được ([C04](c04-human-verification.md)). Xin chứng từ 0 đồng, hẹn kiểm lại và không làm gì thì không cần bước xác nhận đó.

## Lỗi và dự phòng

- Mô hình lỗi, hết giờ, chọn sai mã hoặc trích dẫn sai: `fallback` chọn phương án theo thứ tự cố định và dùng câu mẫu. Số tiền không đổi.
- Nội dung AI bị giữ vì thiếu căn cứ: màn hình hiện câu của quy tắc và lý do giữ.
- Bản chốt đổi trong lúc soạn: trả lỗi phiên bản, không lưu đề xuất cũ.
- Bấm hai lần trên cùng hồ sơ: lần sau bị từ chối vì đang soạn.

## Kiểm thử

- [`tests/backend/recovery/`](../../tests/backend/recovery/): `test_proposals.py`, `test_evidence_gate.py`, `test_review_guards.py`, `test_decision_review.py`, `test_advisory.py`, `test_business_owner.py`, `test_case_language.py`, `test_routes.py`, `test_service_promotion.py`.
- [`test_recommendation_board.py`](../../tests/backend/test_recommendation_board.py): cấu trúc bảng so sánh phương án.
- **AI thật, 22/12/2026, bốn hồ sơ demo, `recovery.v6`:** 4/4 có `source=ai`, 4/4 giữ đúng số tiền của C02, 4 lần gọi, p50 16,3 giây, p95 20,2 giây. ORD-00655 hiện câu theo quy tắc thay lời AI vì phạt là nhóm nhạy cảm.

## Giới hạn

- Mỗi hồ sơ có một phương án đang hiệu lực tại một thời điểm. Các phần khác nằm trong danh sách phương án còn lại.
- Chưa có mẫu yêu cầu chính thức của từng đối tác. Kế toán phải kiểm nội dung trước khi gửi ngoài Finora.
- Đầu mối liên hệ và thời hạn khiếu nại của đối tác trong gói dữ liệu là "chưa biết", trừ khi có phụ lục đã duyệt.

## Lịch sử thay đổi

- 22/12/2026: viết lại theo mã đang chạy.
