# Finora | Đặc tả API của MVP

Finora có một API HTTP trả JSON. Kế toán và chủ doanh nghiệp dùng chung API này qua web. Hệ thống tính số tiền theo quy tắc đối soát. AI chỉ điều tra và soạn nháp. Mọi đề nghị phải có người ký trước khi bàn giao, riêng đề nghị tiền và sửa sổ cần thêm kế toán xác nhận nguyên nhân. Bàn giao cho đối tác là mô phỏng: API không chuyển tiền, không gửi khiếu nại và không ghi sổ bên ngoài.

| Đề yêu cầu | Mục trả lời |
|---|---|
| Interfaces used in the MVP | [Mười bốn thao tác](#tóm-tắt-một-trang), [danh mục 95 thao tác](#danh-mục-định-tuyến) |
| Inputs, outputs | [Bảng tóm tắt](#tóm-tắt-một-trang), [ví dụ JSON](#ví-dụ-json-của-hành-trình-chính), [từng nhóm](#tham-chiếu-theo-nhóm) |
| Errors | [Bảng lỗi](#lỗi) |

Muốn mở bằng Swagger Editor hoặc Postman, dùng [openapi.yaml](openapi.yaml) theo chuẩn OpenAPI 3.1. Tệp này mô tả mười bốn thao tác chính. Bài kiểm thử tự động so phương thức HTTP và đường dẫn của chúng với mã.

Đọc [tóm tắt một trang](#tóm-tắt-một-trang) là đủ nắm luồng chính. Ba phần sau dùng để tra cứu: [ví dụ JSON](#ví-dụ-json-của-hành-trình-chính), [danh mục định tuyến](#danh-mục-định-tuyến) và [tham chiếu theo nhóm](#tham-chiếu-theo-nhóm). Luồng gọi có trong [sơ đồ tuần tự](diagrams/index.html#sequence-recovery).

## Tóm tắt một trang

### Quy ước

| Chủ đề | Quy tắc |
|---|---|
| Địa chỉ | Trình duyệt gọi `/api/*` trên cổng web 8080. [Máy chủ web](../../src/frontend/server.mjs) chuyển tiếp đến [API Python](../../src/backend/api/server.py) ở cổng 8000 |
| Định dạng | Thân yêu cầu là một object JSON với `Content-Type: application/json` |
| Tiền, thời gian | Tiền là số nguyên VND. Thời điểm theo ISO 8601 |
| Viết tắt | `M` là `/api/merchants/{merchant_id}`, `K` là `M/cases/{case_key}`, `P` là `M/proposals/{proposal_id}` |
| Chống ghi đè | `release_id` là mã bản chốt dữ liệu, `version` là phiên bản đề xuất hoặc bản ghi. Lấy từ phản hồi mới nhất. Giá trị cũ bị từ chối bằng 409 |
| Gọi lặp | Bàn giao lại cùng đề xuất trả mã cũ. Ghi lại cùng chứng từ trả `duplicate`, không cộng tiền hai lần |
| Giới hạn | 1.200 yêu cầu mỗi phiên và 60 lần đăng nhập mỗi địa chỉ trong một phút, quá thì trả 429. Thân tối đa 64 KiB, 3 MiB cho tài liệu chính sách, 8 MiB cho tệp dữ liệu nguồn |

### Phiên

`POST /api/session` nhận mã tài khoản demo và đặt cookie `finora_session` (HttpOnly, SameSite=Strict, tối đa 8 giờ). Đặt `FINORA_COOKIE_SECURE=1` khi chạy sau HTTPS để cookie có thêm cờ `Secure`. Bản demo không có mật khẩu và chỉ dùng trên máy cục bộ. Các lớp bảo vệ khác ở [an toàn thông tin](../quality/security.md). Mỗi lần gọi, API đọc lại vai trò của tài khoản trên đúng cửa hàng.

### Mười bốn thao tác của hành trình chính

KT là kế toán, CDN là chủ doanh nghiệp.

| # | Thao tác | Ai gọi | Đầu vào | Đầu ra | Lỗi riêng |
|---|---|---|---|---|---|
| 1 | `POST /api/session` | Mọi người | `account_id` | `principal` và cookie | 403 tài khoản lạ |
| 2 | `GET M/workspace` | KT, CDN | Không | `queue[]`, `closed[]`, `alerts[]`, `release_id` | 403 |
| 3 | `GET K/workspace` | KT, CDN | Không | `case`, `trace`, `evidence`, `report`, `confirmation`, `proposal`, `status` | 404 |
| 4 | `GET K/policy` | KT, CDN | Không | `claims[].lookup`, `contracts`, `resolution_paths` | 404 |
| 5 | `POST K/investigation/run` | KT, CDN | `{}` | `report` với `source` là `ai` hoặc `fallback` | 400, 404 |
| 6 | `POST K/disposition` | KT xác nhận | `disposition`, `release_id`, `note` | `disposition`, `cause_status` | 400 `reason_required`, 403, 409 |
| 7 | `POST K/propose` | KT, CDN | `{}` | `proposal` gồm hành động, số tiền, `decision_review` | 400, 404, 409 |
| 8 | `POST P/approve` | KT, CDN. Cần hai chữ ký thì KT ký trước | `version`, `note`. Người ký bước 1 của đề xuất hoàn tiền gửi thêm `refund_verification` | `approval` | 400, 404, 409 `confirmation_required`, `review_blocked`; 403 `duplicate_signer` |
| 9 | `GET /api/owner/approvals` | CDN | `merchant_id` tùy chọn | `items[]`, `amendments[]` | 403 |
| 10 | `POST K/approvals/step-2` | CDN | `proposal_id`, `proposal_version`, `decision`, `note` | `status`, `approval` | 400, 403, 409 |
| 11 | `POST K/handoff` | KT, CDN | `proposal_id`, `version` | `handoff` với `simulated: true` | 409 `approval_required` |
| 12 | `POST K/progress` | KT | `status`, `partner_reference` | `progress` | 403, 409 khi chưa bàn giao |
| 13 | `POST M/receipts/preview` | KT, CDN | `release_id`, `csv` | `changes[]`, `can_apply`, `preview_id` | 400, 409, 413 |
| 14 | `POST M/receipts/apply` | KT, CDN | Như bước 13, thêm `preview_id`, `confirm` | `applied`, `release_id` mới | 400, 409, 413 |

### Lỗi

Mọi phản hồi lỗi có trường `error`. Client nên dựa vào mã HTTP và giá trị `error` dưới đây.

| HTTP | `error` | Nghĩa và cách xử lý |
|---|---|---|
| 400 | `invalid_input` | Sai trường, kiểu hoặc JSON. Sửa yêu cầu. |
| 400 | `reason_required` | Sửa hoặc bác nguyên nhân mà chưa ghi lý do. |
| 401 | `unauthenticated` | Thiếu phiên hoặc phiên hết hạn. Đăng nhập lại. |
| 403 | `forbidden` | Không có quyền trên cửa hàng hoặc thao tác. |
| 403 | `duplicate_signer` | Một người không ký hai bước. |
| 403 | `consent_required` | Chủ chưa đồng ý hoặc đã rút quyền cho mục đích này. |
| 404, 405 | Chuỗi mô tả | Không có tài nguyên, hoặc sai phương thức. |
| 409 | `confirmation_required` | Kế toán chưa xác nhận nguyên nhân (R13). Kèm `message`. |
| 409 | `review_blocked` | Bước kiểm tra độc lập (Decision 2) đã chặn đề xuất. Xem lý do tại `proposal.decision_review.reasons`. |
| 409 | `approval_required` | Chưa đủ chữ ký. Kèm `signed`, `required`, `next_role`. |
| 409 | `stale_version` | Phiên bản cũ, hoặc trạng thái hồ sơ không cho phép thao tác. Đọc lại hồ sơ. |
| 413, 415 | Chuỗi mô tả | Thân quá lớn, hoặc không phải JSON. |
| 429 | `too_many_requests` | Gọi quá nhanh. Đợi số giây trong `Retry-After`. |
| 500, 503 | `internal_error`, `unavailable` | Lỗi máy chủ hoặc phần phụ thuộc chưa sẵn sàng. |

## Ví dụ JSON của hành trình chính

Các ví dụ được trích từ một lần chạy cục bộ ngày 22/12/2026 với hồ sơ ORD-00373 của MCH-011: khách bị trừ tiền hai lần, 931.000 đ cần hoàn. Lần chạy này tắt AI và đặt Decision 2 ở chế độ ghi nhận (`audit`) để đi hết luồng. Khi chạy sản phẩm, Decision 2 ở chế độ `enforce`. Dấu `…` là phần đã lược. Phản hồi không chứa tên hay số điện thoại người mua.

### `GET K/workspace`

Đọc một hồ sơ.

```json
{
  "case": {
    "case_key": "ORD-00373", "primary_code": "DUPLICATE_CAPTURE", "title": "Bị trừ tiền hai lần",
    "money_state": "excess", "amount_at_stake_vnd": 931000, "cause_status": "verified", "partner_name": "VNPAY"
  },
  "status": "awaiting_confirmation",
  "confirmation": {"state": "missing", "required": true},
  "approvers_required": 2,
  "proposal": {
    "proposal_id": "RPL-3971f6fb22527b2f42deccb0", "version": 1, "action_code": "refund_customer",
    "action_kind": "refund", "recoverable_vnd": 931000, "amount_basis": "gross"
  }
}
```

Phản hồi còn có `trace`, `evidence`, `report`, `cause_options`, `approvals`, `handoff`, `progress`, `outcome`, `proposal_history`, `similar_cases` và `ai_progress`. Phương án có thể được soạn nháp trước khi xác nhận nguyên nhân, nhưng chưa ký hay bàn giao được.

### `POST K/investigation/run`

Chạy điều tra. Gửi `{}`. Thêm `?mode=fallback` để chỉ dùng luật.

```json
{
  "report": {
    "report_id": "INV-983d2c2a0d184afa9897f3ea99ec0ec8", "case_key": "ORD-00373",
    "cause_codes": ["DUPLICATE_CAPTURE"], "cause_status": "verified", "ai_assessment": "insufficient",
    "explanation": {"accountant": "Khoản cần hoàn ban đầu là 931.000 đ…", "owner": "…"},
    "claims": [], "missing_data": [], "amount_at_stake_vnd": 931000,
    "source": "fallback", "model": null, "prompt_version": "v7",
    "trace": {"rounds": 0, "stop_reason": "disabled"}
  }
}
```

`source` cho biết nội dung đến từ đâu. Khi AI chạy và qua kiểm tra, giá trị là `ai`, `model` có tên mô hình và `claims[]` chứa các nhận định kèm mã chứng từ. Khi mô hình lỗi hoặc bị chặn, API vẫn trả 200 với báo cáo theo luật.

### `POST K/disposition`

Kế toán xác nhận nguyên nhân.

```json
{"disposition": "confirmed", "release_id": "REL-84e110266ae73a48a4c672cb", "note": "Đã đối chiếu hai mã giao dịch với cổng."}
```

```json
{
  "disposition": {
    "case_key": "ORD-00373", "disposition": "confirmed", "corrected_code": null,
    "note": "Đã đối chiếu hai mã giao dịch với cổng.", "actor": "ACC-MAI",
    "at": "2026-12-22T02:44:14.557896+00:00", "save_as_knowledge": false
  },
  "cause_status": "verified"
}
```

`disposition` nhận `confirmed`, `corrected` (kèm `corrected_code`) hoặc `rejected`. Hai giá trị sau cần `note`. Xác nhận thiếu `release_id` trả 400, bản chốt cũ trả 409, chủ doanh nghiệp xác nhận thay kế toán trả 403.

### `POST P/approve`

Ký bước 1, hoặc bước 2 của kế toán khác. Chỉ người ký bước 1 của đề xuất hoàn tiền gửi `refund_verification`: mã phiếu tra soát và giao dịch gốc mà người ký đã đối chiếu. Người ký bước 2 không gửi lại trường này, máy chủ kiểm lại chứng từ của chữ ký đầu. Thiếu hoặc gửi sai bước trả 400 `invalid_input`. Không tìm thấy đề xuất trả 404.

```json
{
  "version": 1, "note": "",
  "refund_verification": {
    "release_id": "REL-84e110266ae73a48a4c672cb", "reference": "TS-363",
    "transactions": [{"payment_id": "PAY-000369", "provider_txn_id": "TXN-000363", "amount_vnd": 931000}]
  }
}
```

```json
{"approval": {"proposal_id": "RPL-3971f6fb22527b2f42deccb0", "proposal_version": 1, "actor": "ACC-MAI", "role": "accountant", "decision": "approve", "step": 1, "…": "…"}}
```

Khi kế toán chưa xác nhận nguyên nhân, cùng yêu cầu trả 409:

```json
{"error": "confirmation_required", "message": "Kế toán cần xác nhận nguyên nhân trước khi ký hoặc bàn giao đề nghị này."}
```

Số chữ ký do [Trust & Governance](../components/c11-trust-governance.md) tính. Tổng các phương án liên quan trên 1.000.000 đ, hoặc có đổi sổ, cần hai người khác nhau. Đúng 1.000.000 đ và không đổi sổ cần một người. Hồ sơ chờ không cần ký.

### `POST K/approvals/step-2`

Chủ doanh nghiệp ký bước 2. Kế toán khác có quyền thì ký bước 2 bằng `POST P/approve`.

```json
{"proposal_id": "RPL-3971f6fb22527b2f42deccb0", "proposal_version": 1, "decision": "approve", "note": ""}
```

```json
{"status": "approved", "approval": {"actor": "ACC-LEHA", "role": "owner", "decision": "approve", "step": 2, "refund_verification": null, "…": "…"}}
```

`decision` là `approve` hoặc `reject`. Trả lại cần `note`.

### `POST K/handoff`

Bàn giao mô phỏng.

```json
{"proposal_id": "RPL-3971f6fb22527b2f42deccb0", "version": 1}
```

```json
{"handoff": {"handoff_id": "HOF-813cb207429c17b3aca99830", "actor": "ACC-MAI", "mode": "handed_off", "label": "MÔ PHỎNG — Finora không gửi thật", "simulated": true, "package": {"…": "…"}}}
```

Gọi lại với cùng đề xuất trả đúng `handoff_id` cũ. Khi mới có một chữ ký, API trả 409:

```json
{"error": "approval_required", "signed": 1, "required": 2, "next_role": "owner_or_accountant"}
```

### `POST M/receipts/preview` và `POST M/receipts/apply`

Ghi chứng từ hoàn tiền mới rồi đối soát lại. `csv` tối đa 48 KiB, gồm bảy cột: Mã cửa hàng, Mã đơn, Mã thanh toán, Mã hoàn, Số tiền, Trạng thái, Thời điểm. Bước xem trước không ghi gì.

```json
{
  "preview_id": "…", "can_apply": true, "applied": false, "duplicate": false,
  "rows": [{"action": "add", "order_id": "ORD-00373", "payment_id": "PAY-000369", "refund_id": "RF-DEMO-01", "amount_vnd": 931000, "status": "completed", "…": "…"}],
  "changes": [{"order_id": "ORD-00373", "before": {"remaining_vnd": 931000, "…": "…"}, "after": {"settled_vnd": 931000, "remaining_vnd": 0, "…": "…"}}]
}
```

Gửi lại cùng `csv`, `release_id`, thêm `preview_id` và `"confirm": true`:

```json
{"applied": true, "duplicate": false, "release_id": "REL-bb9a44a74e866356f1144c03", "projection_pending": false, "…": "…"}
```

Bản chốt mới đưa hồ sơ sang `resolved`. Gửi lại lần nữa trả `applied: false, duplicate: true` và không cộng tiền hai lần. Khi xem trước, dòng không ghép được trả HTTP 200 với `can_apply: false`, `rows[].unlinked: true` và `rows[].verify_charges[]`. Nếu vẫn ghi lô không hợp lệ với mã xem trước khớp, API trả 400 `invalid_input`. Mã xem trước không khớp trả 409 `stale_version`.

## Danh mục định tuyến

Ở chế độ demo có **89 mẫu đường dẫn và 95 thao tác HTTP**. Tắt demo còn **91 thao tác HTTP**: bỏ hai thao tác `/api/account/store-access`, `GET K/capture-replay` và `POST /api/demo/post-cutoff`. Hai thao tác `K/book-adjustment` vẫn được đăng ký nhưng trả 403 ngoài demo. [Registry](../../src/backend/api/routes/__init__.py) nạp các nhóm bên dưới, riêng nhóm `session` do [máy chủ](../../src/backend/api/server.py) xử lý. Cột Nhóm là tên tệp trong [thư mục routes](../../src/backend/api/routes/).

| Method | Path | Nhóm |
|---|---|---|
| GET | `K/book-adjustment` | book_adjustment |
| POST | `K/book-adjustment` | book_adjustment |
| POST | `/api/demo/post-cutoff` | demo |
| GET | `K/capture-replay` | demo |
| GET | `K/export` | exports |
| GET | `K/investigation` | investigation |
| POST | `K/investigation/run` | investigation |
| GET | `K/questions` | investigation |
| POST | `K/lesson` | investigation |
| POST | `K/disposition` | investigation |
| GET | `K/trace` | investigation |
| GET | `M/knowledge` | knowledge |
| POST | `M/knowledge/{id}/confirm` | knowledge |
| POST | `M/knowledge/{id}/reject` | knowledge |
| POST | `M/knowledge/{id}/revise` | knowledge |
| POST | `M/knowledge/{id}/withdraw` | knowledge |
| POST | `M/knowledge/notes` | knowledge |
| GET | `M/alerts` | knowledge |
| POST | `M/alerts/{id}/escalate` | knowledge |
| GET | `K/similar` | knowledge |
| GET | `M/business-profile` | knowledge |
| GET | `/api/health` | legacy |
| GET | `/api/account` | legacy |
| GET | `/api/account/store-access` | store_access |
| POST | `/api/account/store-access` | store_access |
| GET | `/api/principals` | legacy |
| GET | `/api/merchants` | legacy |
| GET | `M/view` | legacy |
| GET | `M/profile` | legacy |
| PUT | `M/contact` | legacy |
| GET | `M/orders` | legacy |
| POST | `/api/refresh` | legacy |
| POST | `M/bank-credits/{statement_id}/source` | owner |
| GET | `/api/owner/dashboard` | owner |
| GET | `/api/owner/approvals` | owner |
| GET | `M/owner-history` | owner |
| POST | `K/approvals/step-2` | owner |
| POST | `M/context` | owner |
| POST | `M/strategy/select` | owner |
| POST | `M/consent/preview` | owner |
| GET | `M/consent` | owner |
| POST | `M/consent` | owner |
| GET | `K/policy` | policy |
| POST | `K/policy/amendments` | policy |
| GET | `M/policy/amendments` | policy |
| POST | `M/policy/amendments/{id}/decision` | policy |
| POST | `K/policy/extract` | policy |
| GET | `M/policy/sources` | policy_sources |
| POST | `M/policy/sources` | policy_sources |
| GET | `M/policy/sources/{id}/original` | policy_sources |
| POST | `M/recommendations/assign` | channel_review |
| POST | `M/recommendations/suggest` | channel_review |
| GET | `M/policy/sources/{id}/transcript` | policy_sources |
| GET | `M/policy/sources/{id}/versions/{id}` | policy_sources |
| POST | `M/policy/sources/{id}/draft` | policy_sources |
| GET | `M/policy/sources/{id}/pages/{id}` | policy_sources |
| POST | `M/policy/sources/{id}/compare` | policy_sources |
| POST | `M/policy/sources/{id}/corrections` | policy_sources |
| POST | `M/policy/sources/{id}/review` | policy_sources |
| GET | `M/work-preferences` | preferences |
| POST | `M/work-preferences` | preferences |
| GET | `M/channels` | channel_review |
| GET | `M/recommendations` | channel_review |
| POST | `M/receipts/preview` | receipts |
| POST | `M/receipts/apply` | receipts |
| POST | `K/propose` | recovery |
| GET | `M/queue` | resolution |
| GET | `K` | resolution |
| POST | `P/approve` | resolution |
| POST | `P/reject` | resolution |
| POST | `K/handoff` | resolution |
| POST | `K/progress` | resolution |
| GET | `K/audit` | resolution |
| GET | `M/source-import/files` | source_files |
| POST | `M/source-import/files` | source_files |
| GET | `M/source-import/files/{id}` | source_files |
| GET | `M/source-import/catalog` | source_import |
| POST | `M/source-import/inspect` | source_import |
| POST | `M/source-import/preview` | source_import |
| POST | `M/source-import/apply` | source_import |
| GET | `M/strategy/trials` | strategy_tracking |
| POST | `M/strategy/trials/compare` | strategy_tracking |
| POST | `M/strategy/trials/time` | strategy_tracking |
| POST | `M/strategy/trials` | strategy_tracking |
| GET | `M/ai-progress` | workspace |
| GET | `K/note` | workspace |
| POST | `K/revise` | workspace |
| POST | `M/assignments` | workspace |
| GET | `M/assignments/{id}` | workspace |
| GET | `M/workspace` | workspace |
| GET | `K/workspace` | workspace |
| GET | `/api/session/accounts` | session |
| POST | `/api/session` | session |
| DELETE | `/api/session` | session |
| GET | `/api/session` | session |

## Tham chiếu theo nhóm

Mục này chỉ ghi phần chưa có ở trên. Đường dẫn có `{id}` lấy giá trị từ phản hồi tương ứng. Ký hiệu quyền: **ĐỌC** gồm chủ, quản lý và kế toán của cửa hàng. **LÀM** gồm chủ và kế toán. **KT** chỉ kế toán. **CDN** chỉ chủ doanh nghiệp. Bảng quyền đầy đủ nằm ở [authz.py](../../src/backend/governance/authz.py). Thiếu quyền trả 403, thiếu bản ghi trả 404, bản cũ trả 409 cho mọi nhóm.

### Phiên, tài khoản và dịch vụ

Mã: [server.py](../../src/backend/api/server.py), [legacy.py](../../src/backend/api/routes/legacy.py), [store_access.py](../../src/backend/api/routes/store_access.py).

| Thao tác | Đầu vào, đầu ra và lỗi |
|---|---|
| `GET /api/session/accounts` | Không cần phiên. Trả `accounts[]` gồm `account_id`, `name`, `role`, `role_label` của ba tài khoản demo. |
| `GET /api/session`, `DELETE /api/session` | GET trả `principal` hoặc 401. DELETE xóa cookie và trả 204 không có thân. |
| `GET /api/health` | Trả `status`, `service`, `database`, `engine_version`, `monitoring`. |
| `GET /api/account`, `GET /api/principals`, `GET /api/merchants` | Tài khoản đang đăng nhập, danh sách tài khoản demo và các cửa hàng được giao. |
| `GET M/view`, `GET M/profile` | **ĐỌC.** Dữ liệu màn hình của một cửa hàng và hồ sơ liên hệ. `view` có `stores[mid].orderFacts[case].refund_balance` để lấy giao dịch cần hoàn. |
| `PUT M/contact` | Chủ hoặc quản lý. Gửi đúng `contactEmail`, `address`. Sai định dạng trả 400. |
| `POST /api/refresh` | Chủ của bản demo. Tính lại màn hình từ dữ liệu đã nạp. Trả `mode`, `merchants`, `new_snapshots`, `integrity_failures`. |
| `GET /api/account/store-access` | CDN, chỉ có trong demo. Trả `version`, `stores[]`, `accountants[]`. |
| `POST /api/account/store-access` | Gửi `account_id`, `store_id`, `granted`, `expected_version` để giao hoặc thu một cửa hàng. Quyền đổi ngay ở lần gọi tiếp theo. |

### Hồ sơ, điều tra và xác nhận

Mã: [workspace.py](../../src/backend/api/routes/workspace.py), [investigation.py](../../src/backend/api/routes/investigation.py), [resolution.py](../../src/backend/api/routes/resolution.py), [recovery.py](../../src/backend/api/routes/recovery.py).

| Thao tác | Đầu vào, đầu ra và lỗi |
|---|---|
| `GET M/workspace` | **LÀM.** Thêm `?work=1` để nhận `work` gồm phân công, việc cải tiến và người nhận. |
| `GET M/queue`, `GET K` | **ĐỌC.** Hàng chờ và trạng thái vòng đời: `status`, `deadline`, `proposal`, `approvals`, `handoff`, `progress`, `outcome`. |
| `GET M/ai-progress` | **LÀM.** Trả `pending`, `failed`, `ai`, `rules`, `review.passed`, `review.held` và `monitoring`. Theo dõi định kỳ chỉ đối soát lại, không gọi mô hình. |
| `GET K/investigation` | **ĐỌC.** Báo cáo và xác nhận hiện có. Mỗi đề xuất ghép tiền có `checks.recheck` (kết quả đối soát lại, số cách khác đã thử) và `checks.clock` khi có giờ giao dịch. Chưa có báo cáo của bản chốt này thì trả 404. |
| `GET K/questions`, `GET K/trace` | **ĐỌC.** Câu hỏi cho kế toán, và chuỗi đơn, thu tiền, lô, ngân hàng, sổ kèm mã chứng từ. |
| `POST K/disposition` | Trường tùy chọn: `corrected_code`, `note` tối đa 2.000 ký tự, `save_as_knowledge`, `evidence_status` (`reported_remittance`, `reviewed_original`), `reviewed_version`. |
| `POST K/lesson` | **LÀM.** Kế toán có tên dạy một ca trợ lý chưa giải được. Gửi `release_id`, `note` nêu dấu hiệu nhận ra, `links[]` là khoản tiền và giao dịch đã ghép, `reach` là phạm vi áp dụng. Trả `status`: `ready` (kèm `item` đang chờ xác nhận), `needs_sign` (kèm `ask`), `duplicate`, `conflict`, `not_helpful` (giải lại vẫn không ra đáp án của kế toán), `not_tested` (AI không trả lời nên chưa kiểm được, chưa lưu) hoặc `already_solved`. `missed` là điều trợ lý bỏ sót. Bài học chỉ dùng sau khi gọi `POST M/knowledge/{id}/confirm`. 400 `invalid_lesson`, 409 khi bản chốt đã đổi. |
| `GET K/note` | **LÀM.** Ghi chú ngắn: `pending`, `confirmed`, `review`, `degraded`, `note`, `source`. |
| `POST K/propose` | **LÀM.** Thân phải rỗng vì số tiền lấy từ bản chốt. `proposal` gồm `action_code`, `action_kind`, `recoverable_vnd`, `amount_basis`, `rationale`, `evidence_checklist`, `draft_package`, `valid_actions`, `approval_requirement`, `decision_review`. |
| `POST K/revise` | **LÀM.** Gửi `version`, `message` để sửa thư nháp. Tạo phiên bản mới cần kiểm và ký lại. |
| `POST P/reject` | **LÀM.** Gửi `version`, `note`. Trả `approval` với `decision: "reject"`. |
| `POST K/progress` | `status` nhận `submitted`, `partner_acknowledged`, `partner_requested_evidence`, `partner_declined`, `partner_reported_paid`, `no_response`. Có thể thêm `handoff_id` và `release_id`, kèm `credit_ref` để chỉ một dòng ghi Có. Tin báo của đối tác không đóng hồ sơ. |
| `GET K/audit` | **ĐỌC.** `?version=1` để lọc theo phiên bản đề xuất. Mỗi dòng có `actor`, `action`, `subject_ref`, `detail`, `at`. |
| `GET K/similar` | **ĐỌC.** `?k=` từ 1 đến 50. Trả `similar_cases[]` làm ngữ cảnh, không phải bằng chứng. |
| `POST M/assignments`, `GET M/assignments/{id}` | KT giao một hồ sơ hoặc ca làm việc cho kế toán cùng cửa hàng. Gửi `release_id`, `version`, `recipient`, `note` tối đa 350 ký tự, `case_key`. Hồ sơ thêm `case_version`, `due`. Ca (`case_key` là `shift`) thêm `start`, `end`, `basis`, `group`. GET trả `history`. |

Ba loại kết quả khi lập phương án, đều lấy từ lần chạy trên:

| Hồ sơ | `status` | Hành động | Tiền đòi hoặc hoàn | Chữ ký |
|---|---|---|---|---|
| ORD-02186 | `watching` | `wait_and_recheck`, hẹn 04/12/2026 | 0 đ | 0 |
| ORD-00655 | `awaiting_approval` | `request_evidence`, hẹn 03/12/2026 | 0 đ | 1 |
| ORD-00047 | `awaiting_confirmation` | `claim_cod` | 418.460 đ | 1 |

### `GET K/export`

**LÀM.** Xuất bản sao nội bộ, không gửi đi. Mã: [exports.py](../../src/backend/api/routes/exports.py). Cần đủ năm tham số: `format`, `release_id`, `version`, `status`, `signatures`. `version` là phiên bản đề xuất (0 khi chưa có), `signatures` là số chữ ký đang thấy.

| `format` | Phản hồi |
|---|---|
| `print` | `html` để in |
| `xlsx`, `zip` | `filename` và `content` Base64 |
| `partner` | Gói cho đối tác, đã bỏ chữ ký, sổ và ghi chú nội bộ. Chỉ xuất khi đã đủ chữ ký. |

Thiếu tham số trả 400. Trạng thái hoặc chữ ký đã đổi trả 409.

### Nhập dữ liệu nguồn

**LÀM.** Mã: [source_files.py](../../src/backend/api/routes/source_files.py), [source_import.py](../../src/backend/api/routes/source_import.py). Nhận `.xlsx` hoặc CSV UTF-8, tối đa 2 MiB sau giải mã. Lỗi trong tệp trả **HTTP 200** kèm `errors[]`, nên client phải đọc `errors` và `can_apply`.

| Thao tác | Đầu vào, đầu ra và lỗi |
|---|---|
| `POST M/source-import/files` | `filename` và `file.data` (Base64). Lưu bảng để tra cứu, chưa đổi số đối soát. Trả `file`, `duplicate`. |
| `GET M/source-import/files`, `…/files/{id}` | Danh sách bảng, và một bảng theo trang 20 dòng với `q`, `column`, `sort`, `dir`, `page`. |
| `GET M/source-import/catalog` | Các loại nguồn và trường bắt buộc. |
| `POST M/source-import/inspect` | Tự động: `{"auto": true, "file": {"data": "…"}}`. Trả `source`, `mapping`, `count`, `cutoff`, `release_id`. Thủ công: `file` có `source`, `data`, có thể thêm `sheet`. |
| `POST M/source-import/preview` | Tự động: thêm `release_id`. Thủ công: `release_id`, `cutoff`, `files[]` kèm `mapping`. Trả `summary`, `changes`, `errors`, `can_apply`, `preview_id`. |
| `POST M/source-import/apply` | Như xem trước, thêm `preview_id`. Nhập thủ công thêm `confirm: true`. Trả `applied`, `release_id` mới, `projection_pending`. |

Chế độ tự động chỉ thêm dòng mới, không ghi đè. Ghép cột chạy bằng luật. Nhập thủ công có thể gửi `suggest: true` để mô hình gợi ý cột chưa ghép. Mô hình chỉ nhận tên cột trong danh mục, không nhận dữ liệu dòng. Chứng từ hoàn tiền dùng `M/receipts/*` ở phần ví dụ.

### Đơn hàng, kênh thu và cải tiến

Mã: [channel_review.py](../../src/backend/api/routes/channel_review.py), [strategy_tracking.py](../../src/backend/api/routes/strategy_tracking.py), [owner.py](../../src/backend/api/routes/owner.py). Xem lại kênh thu chạy hoàn toàn bằng luật (`source: "rules"`, `rule_version: "channel-review.v2"`).

| Thao tác | Đầu vào, đầu ra và lỗi |
|---|---|
| `GET M/orders` | **ĐỌC.** Lọc `q`, `state`, `channel`, `cause`; phân trang `page`, `size` tối đa 200; `view=ledger`; `sort` là `expected`, `received` hoặc `books`. Trả `total`, `pages`, `rows[]`. |
| `GET M/channels` | **ĐỌC.** Số liệu theo kênh, độ phủ dữ liệu và khoản ghi Có không phải bán hàng. `?view=owner` trả bản rút gọn. |
| `GET M/recommendations` | **ĐỌC.** `recommendations[]` và `suggestions[]`. `?view=owner` trả `items[]` với `decision`, `rationale`, `metrics`, `scenarios`, `options`, `questions`, cùng `version`. |
| `POST M/recommendations/suggest` | KT gửi (`action: "send"`, `id`, `release_id`, `note` tối đa 500 ký tự). Chủ đánh dấu đã xem (`action: "seen"`, `id`, `release_id`). |
| `POST M/recommendations/assign` | CDN giao việc: `task_id`, `expected_version`, `release_id`, `recipient`, `due`, `version`. |
| `POST M/context` | CDN lưu mục tiêu và điều kiện của cửa hàng: `expected_version`, `answers`. Trả `status`, `version`. |
| `POST M/strategy/select` | CDN chọn một quyết định còn trong `options` của kênh: `expected_version`, `channel`, `decision`. Chỉ ghi nhận, không đổi kênh thật. |
| `GET M/strategy/trials`, `POST …/trials/compare` | **LÀM.** Đọc thử nghiệm, hoặc so hai kỳ với `release_id`, `channel`, `method`, `days`, `start`. Trả `metrics.before`, `metrics.after`, `metrics.complete`. |
| `POST M/strategy/trials` | CDN bắt đầu, tạm dừng, tiếp tục hoặc dừng: `release_id`, `version`, `action`, `channel`, `confirmed: true`. Khi bắt đầu thêm `method`, `start`, `days`, `selection_version`. |
| `POST M/strategy/trials/time` | CDN gửi `release_id`, `version`, `channel`, `confirmed: true` và `minutes` gồm `before`, `after` hoặc cả hai, tính bằng phút nguyên. Trả `options[]`, `trials[]`, `release_id`, `as_of`. |

### Màn chủ doanh nghiệp và sự đồng ý

Mã: [owner.py](../../src/backend/api/routes/owner.py). Tất cả là **CDN**.

| Thao tác | Đầu vào, đầu ra và lỗi |
|---|---|
| `GET /api/owner/dashboard` | `merchant_id` tùy chọn. `period` nhận `28d` (mặc định), `90d`, `7d`, `3d`, `1d`. Trả `totals`, `channels`, `position`, `discrepancies`, `issues`, `recovered`, `bank_credits`. `position` tính đến ngày chốt, không phụ thuộc kỳ. |
| `GET /api/owner/approvals` | Đề xuất đang chờ chữ ký thứ hai và phụ lục chờ duyệt. Mỗi mục có `amount_vnd`, `confirmation`, `first` (người ký bước 1), `evidence_refs`, `decision_review`. |
| `GET M/owner-history` | Các quyết định gần đây, gồm `title`, `actor`, `at`. |
| `POST M/bank-credits/{statement_id}/source` | Phân loại một dòng ghi Có: `release_id`, `expected_version`, `source` là `owner_funding` hoặc `unidentified_credit`. |
| `GET M/consent` | `purposes[]` với phiên bản và bản ghi hiện tại, cùng `history[]`. |
| `POST M/consent` | `purpose` là `financing_share` hoặc `bank_service_offer`, `action` là `grant` hoặc `revoke`, `expected_version`. Trả `version` mới và `record`. Sai phiên bản trả 409. |
| `POST M/consent/preview` | `purpose`, `expected_version`, `release_id`. Chưa cấp hoặc đã rút quyền trả 403 `consent_required`. |

Xem trước chia sẻ chỉ liệt kê tên trường, không gửi dữ liệu ra ngoài:

```json
{"purpose": "financing_share", "version": 1, "fields": ["merchant_id", "as_of", "verified_revenue_vnd"], "shared": false, "simulated": true, "…": "…"}
```

### Chính sách và phụ lục theo hồ sơ

**LÀM.** Mã: [policy.py](../../src/backend/api/routes/policy.py). Tra cứu do [Policy Engine](../components/c12-policy-engine.md) thực hiện bằng luật.

| Thao tác | Đầu vào, đầu ra và lỗi |
|---|---|
| `GET K/policy` | Mỗi mục `claims[]` có `title`, `answer`, `sources`, `missing`, `status`, `lookup`. `lookup` là `resolved`, `not_found`, `expired`, `not_effective`, `conflict` hoặc `unknown`. Còn có `policy_citations`, `amendments`, `references`. |
| `POST K/policy/extract` | `release_id`, `source_kind`, `format`, `content`. Trả `candidates[]`, `skipped`, `warnings`. Không lưu nguồn. |
| `POST K/policy/amendments` | Trình phụ lục: `release_id`, `contract_id`, `document`, `reference`, `excerpt`, `effective_from` và ít nhất một điều kiện. Trả `amendment` chờ duyệt. Thêm `reference_only: true` để chỉ lưu trích dẫn tham khảo. |
| `GET M/policy/amendments` | Danh sách phụ lục và phạm vi ảnh hưởng. |
| `POST M/policy/amendments/{id}/decision` | `version`, `decision` là `approve`, `reject` hoặc `retire`, `note`. Người lập tự duyệt bản của mình trả 403. |

### Nguồn chính sách của một cửa hàng

**LÀM**, riêng duyệt là **CDN**. Mã: [policy_sources.py](../../src/backend/api/routes/policy_sources.py). Cần phiên của người có tên và không nhận tham số truy vấn. Tài liệu đã duyệt được dùng để trích dẫn. Thay đổi điều kiện, quyền hoặc số tiền vẫn phải qua phụ lục riêng.

| Thao tác | Đầu vào, đầu ra và lỗi |
|---|---|
| `GET M/policy/sources` | `contracts`, `sources`, `external_sources`, `can_review`, `without_reviewer` và ba cờ khả dụng: `remote_available`, `vision_available`, `cloudflare_ocr`. |
| `POST M/policy/sources` | Một trong ba dạng bên dưới. Trả `source`, `duplicate`. |
| `GET …/sources/{id}/original` | `filename`, `sha256`, `content` Base64. Bản lưu không khớp mã băm trả 409 `original_mismatch`. |
| `GET …/{id}/transcript`, `GET …/{id}/versions/{id}` | Chữ theo trang và vùng, kèm tọa độ. Bản hiện tại có thêm lịch sử, và nháp cho người sửa. |
| `GET …/{id}/pages/{id}` | Ảnh một trang, số trang tính từ 1. |
| `POST …/{id}/draft` | Lưu bản sửa chưa áp dụng. Gửi `sha256`, `version`, `release_id`, `draft_version` (0 khi tạo mới) và `regions` theo từng trang. Có thể thêm `contract_id`, `reason` tối đa 300 ký tự. Trả `draft_version`, `actor`, `at`. |
| `POST …/{id}/compare` | Đọc lại một điều khoản (`clause_id`) hoặc một vùng quét (`region`, `sha256`) để đối chiếu, kèm `release_id`, `version`. Trả `second_read`. Không tự sửa. |
| `POST …/{id}/corrections` | Áp dụng bản sửa: `version`, `sha256`, `release_id`, `regions` hoặc `texts`, `contract_id`, `compared: true`. Tăng phiên bản và chờ duyệt lại. |
| `POST …/{id}/review` | Duyệt toàn văn: `release_id`, `version`, `sha256`, `decision` là `approve_document` hoặc `return_document`, `compared`, `checked`, `note`. Duyệt một đoạn: `clause_id` với `approve` hoặc `reject`. Người duyệt phải khác người tải và người sửa. |

Ba dạng của `POST M/policy/sources`:

1. PDF nội bộ: `release_id`, `filename`, `content` Base64. API tự ghép với hợp đồng. Không ghép được thì `contract_id` là `null` và tài liệu chưa dùng làm căn cứ.
2. Trang công khai đã đăng ký: `release_id`, `contract_id`, `external_id`. Không nhận URL tùy ý.
3. Nhập thủ công: `release_id`, `contract_id`, `title`, `source_kind` (`private_contract`, `public_policy`), `format` (`text`, `pdf`, `xlsx`), `content`, `allow_remote`.

**Giới hạn.** Tệp tối đa 2.000.000 byte, 50 trang, trong đó 10 trang cần OCR, 200.000 ký tự và 40 đoạn. Mô hình kiểm tối đa 12 đoạn thủ tục đã lọc và không nhận nguyên tệp. Đặt `FINORA_POLICY_PROCEDURE_CHECKS=0` để tắt. Đọc lại một vùng bằng dịch vụ ngoài mô tả ở [cloudflare-ocr.md](../quality/cloudflare-ocr.md).

**Lỗi riêng.** 400 `no_readable_text` hoặc `no_clauses` khi nhập thủ công. 502 `source_unavailable` khi không đọc được trang công khai. 503 `unavailable` khi bộ đọc bận hoặc chưa cấu hình.

### Ghi nhớ kinh doanh, cảnh báo và tùy chọn

Mã: [knowledge.py](../../src/backend/api/routes/knowledge.py), [preferences.py](../../src/backend/api/routes/preferences.py). Ghi nhớ là ngữ cảnh, không thay chứng từ.

| Thao tác | Đầu vào, đầu ra và lỗi |
|---|---|
| `GET M/knowledge`, `GET M/business-profile` | **ĐỌC.** Lọc `status`, `tier`, `as_of`. Trả `items`, `degraded`, hoặc `profile`. |
| `POST M/knowledge/notes` | **LÀM.** `statement`, `valid_to` tùy chọn, kèm `case_key` hoặc `subject`. Trả `item`. |
| `POST M/knowledge/{id}/…` | **LÀM.** `confirm`, `revise` (cần `edits`), `reject` (`reason`) hoặc `withdraw`, đều kèm `version`. |
| `GET M/alerts` | **ĐỌC.** Kế toán thấy tất cả. Chủ chỉ thấy cảnh báo được báo lên hoặc sự cố lớn liên quan tiền của khách. |
| `POST M/alerts/{id}/escalate` | KT báo cảnh báo cho chủ. |
| `GET` và `POST M/work-preferences` | Tùy chọn của chính tài khoản. Kế toán gửi `reading` (`standard`, `guided`, `proof`), chủ gửi `alert_vnd`, kèm `version`. |

### Thao tác chỉ dành cho demo

| Thao tác | Đầu vào, đầu ra và lỗi |
|---|---|
| `GET K/capture-replay` | **LÀM.** Phát lại các lần thu của một đơn. Với ORD-00373: TXN-000362 khớp đơn, TXN-000363 thừa 931.000 đ. |
| `POST /api/demo/post-cutoff` | **LÀM.** `merchant_id`, `case_key`. Trả `simulated: true` và `outcome` giả định sau ngày chốt. |
| `GET K/book-adjustment` | **LÀM.** Xem trước điều chỉnh sổ trong Finora: `available`, `can_apply`, `reason`, `rows[]`. |
| `POST K/book-adjustment` | KT đã ký bước 1, khi đủ hai chữ ký. Gửi `version`, `release_id`. Tạo bản chốt demo mới, không ghi vào phần mềm kế toán bên ngoài. |

## Phạm vi đã kiểm

- Bảng định tuyến được [bài kiểm thử danh mục](../../tests/backend/acceptance/test_api_inventory.py) so với registry đang chạy.
- Ví dụ JSON lấy từ lần chạy cục bộ nêu trên. Bản AI thật được đánh giá riêng ở [evaluation.md](evaluation.md).
- Đọc PDF, OCR, nhập tệp thành công và `POST K/book-adjustment` được mô tả theo mã nguồn, chưa chạy lại trong lần này.
