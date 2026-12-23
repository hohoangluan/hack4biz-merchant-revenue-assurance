# C11 · Trust & Governance

## Mục đích

Trả lời các câu hỏi: "Ai được làm việc này? Cần mấy chữ ký? AI có vượt quyền không?". C11 kiểm quyền, chữ ký, sự đồng ý, nội dung AI và nhật ký. **Đây là nơi duy nhất định nghĩa quy tắc số chữ ký.** Tài liệu khác chỉ dẫn về đây.

Mã nguồn: [`src/backend/governance/`](../../src/backend/governance/).

## Quyết định gì, không quyết định gì

| Quyết định | Không quyết định |
|---|---|
| Cho phép hay từ chối một thao tác | Số tiền và nguyên nhân (C02) |
| Số chữ ký, chữ ký còn hiệu lực hay không | Nên chọn phương án nào (C05) |
| Nội dung AI được hiện, phải kiểm hay bị giữ | Thay người ký duyệt |

## Đầu vào và đầu ra

- `require(principal, merchant_id, permission) -> Role`.
- `approval_requirement`, `requirement_for`, `record_approval -> ApprovalRecord`.
- `grant_consent`, `revoke_consent`, `require_active`.
- `review` ([`decision_review.py`](../../src/backend/governance/decision_review.py)), `review_output` ([`output_guard.py`](../../src/backend/governance/output_guard.py)).
- `record_audit`. Dữ liệu lưu ở Z9 và nhật ký của C09.

## Quy tắc số chữ ký (R08)

Yêu cầu [BR-06](../brd/brd.md#br-06), [US-H2](../brd/brd.md#us-h2). Code: [`approval.py`](../../src/backend/governance/approval.py).

| Giá trị hành động | Không sửa sổ | Có sửa sổ |
|---|---|---|
| Đến 1.000.000 đồng (gồm đúng 1.000.000) | 1 | 2 |
| Từ 1.000.001 đồng | 2 | 2 |
| Chưa xác định | Chặn | Chặn |

1. **Cộng các phần liên quan.** Cùng hành động, cùng bên nhận, trên cùng hồ sơ hoặc nghĩa vụ. Tính cả phần đã bàn giao còn hiệu lực và phần còn lại, không cộng trùng một nghĩa vụ. Bàn giao đã thất bại hoặc đã xong thì không tính. Tổng trên 1.000.000 đồng thì cần hai chữ ký (AC-H2.4).
2. **Hai chữ ký.** Kế toán ký trước. Chủ hoặc kế toán khác ký sau. Cùng một tài khoản bị từ chối `DuplicateSigner` (AC-H2.2, AC-H2.3).
3. **Xin chứng từ 0 đồng** cần một chữ ký. Hẹn kiểm lại không cần.
4. **Hoàn tiền khách.** Người ký đầu nhập mã tham chiếu đã kiểm và đúng giao dịch gốc.
5. **Ký lại.** Số tiền, hành động, người nhận, chứng từ, điều khoản, bản chốt hoặc quyền người ký đổi thì chữ ký cũ hết hiệu lực (AC-H2.5).
6. **Trước khi ký** phải có xác nhận nguyên nhân của kế toán ([C04](c04-human-verification.md)) và kết quả Decision 2 đạt. Xin chứng từ 0 đồng, hẹn kiểm lại và không làm gì thì không cần xác nhận nguyên nhân (R13).

Ví dụ ORD-00373: hoàn 931.000 đồng, dưới ngưỡng nhưng làm đổi sổ nên cần hai chữ ký.

## Quyền theo vai trò

| Quyền trong code | Chủ | Kế toán | Quản lý |
|---|---|---|---|
| Xem | Có | Có | Có |
| Điều tra, đánh giá, lập phương án, ký, bàn giao | Có | Có | Không |
| Xác nhận nguyên nhân, ghi phản hồi đối tác, ký trước khi cần hai chữ ký | Không | Có | Không |
| Chọn kênh, cấp quyền dữ liệu | Có | Không | Không |

Quyền gắn với từng cửa hàng. Nhật ký chỉ thêm, đã che thông tin cá nhân, ghi cả lần bị từ chối quan trọng.

**Sự đồng ý (R09).** Hai mục đích tách riêng: `financing_share` và `bank_service_offer`. Mặc định chưa cấp. Chủ cấp và rút theo phiên bản. `require_active` kiểm lại ngay trước khi dùng (AC-H4.1, AC-H4.2).

## Kiểm nội dung AI

`gemini-decision-2` chấm rủi ro từ 0 đến 1. Điểm cao nhất quyết định.

| Điểm | Kết quả |
|---|---|
| Dưới 0,35 | Được chuyển cho người kiểm, nếu đã qua mọi quy tắc |
| Từ 0,35 đến dưới 0,80 | Dừng ký, cần kiểm và lập bản khác |
| Từ 0,80, thiếu điểm hoặc không phản hồi | Chặn |

- **Phương án:** chấm căn cứ, lập luận, thẩm quyền, hành động. Có hoàn tiền thì thêm rủi ro hoàn.
- **Báo cáo điều tra, ghi chú, gợi ý tên cột:** chấm trước khi hiển thị. Không đạt thì dùng nội dung quy tắc.
- Quy tắc cứng vẫn chặn dù điểm bằng 0, ví dụ còn lệnh hoàn đang chờ.
- Kết quả gắn với đúng phiên bản và nội dung. Sửa nội dung thì phải chấm lại. Điểm thấp không thay chữ ký.
- `FINORA_DECISION2_MODE` mặc định là `enforce`. `audit` và `off` chỉ dùng khi đối chứng.

## Lỗi và dự phòng

- Sai quyền trả HTTP 403. Bản cũ trả 409 `stale_version`. Decision 2 chặn trả 409 `review_blocked`.
- Decision 2 bỏ qua địa chỉ máy chủ không kết nối được trong 2 giây và dùng địa chỉ kế tiếp. Khi mất kết nối giữa chừng, hoặc kết nối im lặng quá 4 giây, mở lại một lần trong cùng hạn 10 giây, sau đó chặn. Khi dịch vụ báo quá tải (429), chờ 1, 2 rồi 3 giây và thử lại trong hạn 10 giây. Kế toán vẫn xem được số tiền và chứng từ.
- Người ký đầu mất quyền: chữ ký hai bị từ chối, nhật ký giữ chữ ký cũ.

## Kiểm thử

- [`tests/backend/governance/`](../../tests/backend/governance/): `test_governance.py` (đúng 1.000.000 đồng, có và không sửa sổ), `test_decision_gate.py`, `test_output_guard.py`, `test_policy_gate.py`.
- [`test_refund_matrix.py`](../../tests/backend/financial_intelligence/test_refund_matrix.py): 999.999, 1.000.000 và 1.000.001 đồng.
- [`test_approval_membership.py`](../../tests/backend/api/test_approval_membership.py), [`test_trust.py`](../../tests/backend/api/test_trust.py), [`test_decision_review.py`](../../tests/backend/recovery/test_decision_review.py).

## Giới hạn

- Phiên demo cho chọn tài khoản có sẵn, chưa đăng nhập thật. Hệ thống phân biệt tài khoản, chưa phát hiện một người dùng hai tài khoản.
- Hai ngưỡng 0,35 và 0,80 là lựa chọn của nhóm, chưa hiệu chỉnh thành xác suất sai.

## Lịch sử thay đổi

- 23/12/2026: `agent-output.v8`, câu `match` nhận thêm dấu hiệu của từng cách ghép và nhận khoản gộp khi chỉ có một cách ghép đủ tiền và nội dung nêu một phần của cách đó. Việc khép sổ do code đối soát riêng. Kết nối im lặng quá 4 giây được mở lại một lần.
- 23/12/2026: `agent-output.v7`, câu `match` nhận giờ hóa đơn và giờ tiền về làm căn cứ, kèm kết quả đối soát lại.
- 23/12/2026: bộ câu hỏi `agent-output.v6` thêm câu `match` cho báo cáo điều tra. Thử lại khi dịch vụ báo quá tải.
- 22/12/2026: viết lại, gom quy tắc số chữ ký về một nơi.
