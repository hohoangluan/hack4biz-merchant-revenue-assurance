# Finora · Đặc tả HTTP của MVP

[THIẾT KẾ] **Frontend → Backend** `:8000/api` (proxy cùng origin từ `:8080`). **Backend → Database** `:8100` (HTTP nội bộ). Không gọi trực tiếp SQLite từ frontend/backend. [Bản đồ triển khai](../architecture/implementation-map.md) · [Các ca kiểm thử](../../README.md#testing).

[DATA] Đối chiếu ngày **13/12/2026**: sinh danh sách bằng Python `backend.api.routes.load_routes(api)` với `demo=True` (registry tự gọi `routes(api)` của từng module); so tập `(method, regex)` với các request trên instance riêng `:58000`, AI `off`. Có **42 mẫu route**, một mẫu nhận cả `confirm` và `reject`. Bên dưới mỗi hợp đồng là tên trường cấp một và **một trích đoạn HTTP 200 thật**: bỏ bớt trường/phần tử; `{}` có thể là object đã lược; không in PII hay nội dung ghi chú tự do. Số tiền là VND nguyên, không phải số thực.

### Cách đọc và phân quyền

[THIẾT KẾ] `M=/api/merchants/{merchant_id}`, `K=M/cases/{case_key}`, `P=M/proposals/{proposal_id}`. Mọi biến trong path là **string**; `merchant_id` trên route legacy phải khớp `MCH-[A-Za-z0-9_-]+`. `item_id`, `alert_id`, `proposal_id` lấy từ kết quả đọc, không thay bằng mã đơn. `{decision}` trong path tri thức là `confirm` hoặc `reject`. `?` chỉ query, mọi enum viết ở dạng chuỗi. Thời điểm ISO là ngày hoặc timestamp có múi giờ. `—` = không cần query/body; `{}` = JSON object rỗng. `POST` có thể không truyền body khi không có tham số.

| Ký hiệu | Quyền thực sự của handler [THIẾT KẾ] |
|---|---|
| H / D | H: health không cần danh tính. D: principal demo hợp lệ, không yêu cầu một merchant cụ thể. |
| R / F / A | Trong merchant: R = owner, manager hoặc accountant; F = owner hoặc accountant; A = chỉ accountant. |
| O / OM | O = owner (dashboard/inbox chỉ cửa hàng sở hữu); OM = owner hoặc manager. |
| T | Theo subject: nếu `category` hoặc `topic` là business_context, goal, constraint, channel_decision thì owner; còn lại accountant. |
| ! | Bắt buộc truyền `X-Finora-Principal`. Nếu không có header, các route không đánh dấu dùng mặc định `ACC-LEHA`. Header sai không được hạ xuống mặc định. |

[THIẾT KẾ] `ACC-MAI`, `ACC-KHOA`: hai kế toán; `ACC-LEHA`: chủ. Header là danh tính **tự khai trong demo**, không phải mật khẩu, JWT hay SSO. Chỉ bind loopback. Quyền theo membership trong DB. Không dùng danh bạ demo công khai để triển khai multi-tenant sản xuất.

### Quy ước lỗi và ghi an toàn

[THIẾT KẾ] Backend trả JSON `{"error":"…"}`: **400** `invalid_input` (sai JSON/kiểu/tham số), **403** `forbidden` (danh tính, quyền, scope/chữ ký), **404** (không có route/tài nguyên), **405** (route có nhưng sai method), **409** `stale_version` (cả sai version lẫn chuyển trạng thái không hợp lệ), **413** (body >64 KiB), **415** (body ghi không phải `application/json`), **503** `unavailable` (DB/dataset không sẵn sàng), **500** `internal_error` (lỗi không xử lý). Lỗi chung áp dụng dù không nhắc lại dưới từng dòng; endpoint có `binding()` cũng có thể trả 404 nếu không có release hoặc 409 nếu digest/version không khớp. Không tự retry lệnh ghi khi gặp 409: đọc lại binding và xin duyệt bản mới.

[BTC][THIẾT KẾ] C11 đòi hai người khác nhau khi `recoverable_vnd > 1000000` **hoặc** đổi sổ. Trong luồng hai chữ ký, bước đầu phải là kế toán; endpoint bước hai của UI chỉ cho chủ DN. Route `P/approve` của lifecycle có thể nhận chữ ký hai từ người F độc lập; không suy rằng chỉ owner có khả năng ký qua mọi API. Phương án chờ không có hành động để duyệt. Handoff **MÔ PHỎNG** kiểm lại đủ người/bản và tái dùng cùng handoff; không gọi hệ thống sàn, hãng vận chuyển hay ngân hàng. Tiến độ không là bằng chứng thanh toán. Replay đã resolved trả lại outcome cũ, không cộng tiền. Retry chữ ký không cấp chữ ký thứ hai: cùng signer khi đang chờ người thứ hai → 403; bản đã hoàn tất có thể trả lại bản ghi cũ cho cùng quyết định/note. Không có `Idempotency-Key` chung. Note tri thức trùng khóa được tái dùng; grant/revoke sai version hay trạng thái bị chặn, không phải lệnh ghi đè.


## C01 · Data Integration

[THIẾT KẾ] C01 đọc dataset và tạo snapshot trong pipeline khởi động hoặc `POST /api/refresh`. Không có API upload công khai.

## C02 · Financial Intelligence Engine

### `GET M/orders`

[THIẾT KẾ] **R** · Dự báo net và ngày nhận cho từng đơn.  
**Đầu vào:** ?q:str (id, mô tả, method, code), state:str (case hoặc moneyState), page:int=1, size:int=20. Size ép vào 1–200; page ép vào số trang.  
**Trả về:** `merchant_id, total, page, pages, size, rows`. **Lỗi nghiệp vụ:** 400 page/size không nguyên, 404 merchant.  
[DATA] `{"rows":[{"id":"ORD-00047","expected_payout_date":"2026-09-14"}],"merchant_id":"MCH-018"}`

### `GET M/channels`

[THIẾT KẾ] **R** · Phí, doanh số, độ bao phủ theo kênh.  
**Đầu vào:** ?view:str=owner để lấy {merchant_id,start,end,channels[]}; mặc định baseline release.  
**Trả về:** `merchant_id, release_id, as_of, coverage, daily, window, non_sales_credits, segments`. **Lỗi nghiệp vụ:** 409 chưa có baseline.  
[DATA] `{"daily":[{"channel":"POS","sales_vnd":77000}],"release_id":"REL-373bf71eb754ad0403c229c6"}`


## C03 · AI Verification

### `GET K/investigation`

[THIẾT KẾ] **R** · Báo cáo và disposition (null nếu chưa có).  
**Đầu vào:** —  
**Trả về:** `report, disposition`. **Lỗi nghiệp vụ:** 404 không có report thuộc release hiện hành.  
[DATA] `{"report":{"case_key":"ORD-00047","merchant_id":"MCH-018","release_id":"REL-373bf71eb754ad0403c229c6"},"disposition":null}`

### `POST K/investigation/run`

[THIẾT KẾ] **F** · Điều tra trong scope; chế độ fallback cưỡng bức có khóa artifact riêng.  
**Đầu vào:** ?mode:str=fallback tùy chọn; body {}.  
**Trả về:** `report`. **Lỗi nghiệp vụ:** 400 mode khác, 404 case.  
[DATA] `{"report":{"case_key":"ORD-00047","merchant_id":"MCH-018","release_id":"REL-373bf71eb754ad0403c229c6"}}`


## C04 · Human Verification

### `GET K/questions`

[THIẾT KẾ] **R** · Câu hỏi còn mở, có thể là mảng rỗng.  
**Đầu vào:** —  
**Trả về:** `questions`. **Lỗi nghiệp vụ:** 404 case.  
[DATA] `{"questions":[]}`

### `POST K/disposition`

[THIẾT KẾ] **F** · Lưu xác nhận của người thật, không sửa cause_status của release.  
**Đầu vào:** {disposition:confirmed/corrected/rejected, corrected_code?:str, note?:str ≤2000, save_as_knowledge?:bool=false}. Chỉ corrected mới nhận mã hợp lệ.  
**Trả về:** `disposition, cause_status`. **Lỗi nghiệp vụ:** 400 input, 404 case.  
[DATA] `{"disposition":{"case_key":"ORD-00047","disposition":"confirmed","actor":"ACC-MAI"},"cause_status":"verified"}`

### `GET K/trace`

[THIẾT KẾ] **R** · Các bước đối soát và source_refs trong scope, đã che PII.  
**Đầu vào:** —  
**Trả về:** `case_key, release_id, trace`. **Lỗi nghiệp vụ:** 404 case.  
[DATA] `{"release_id":"REL-373bf71eb754ad0403c229c6","case_key":"ORD-00047"}`


## C05 · Recovery Agent

### `POST K/propose`

[THIẾT KẾ] **F** · Lập đề xuất từ release, phát sự kiện để bind case.  
**Đầu vào:** `{}`; từ chối mọi trường trong body, kể cả số tiền.  
**Trả về:** `proposal`. **Lỗi nghiệp vụ:** 400 body khác rỗng, 404 case, 409 release/trạng thái thay đổi.  
[DATA] `{"proposal":{"proposal_id":"RPL-eba784aaa17bc1822684d09d","case_key":"ORD-00047","version":2}}`


## C06 · Resolution Lifecycle

### `GET M/queue`

[THIẾT KẾ] **R** · Đánh giá lại outcome, đồng bộ case rồi trả hàng đợi.  
**Đầu vào:** —  
**Trả về:** `queue`. **Lỗi nghiệp vụ:** 409 snapshot/release cũ.  
[DATA] `{"queue":[{"proposal_version":1,"release_id":"REL-373bf71eb754ad0403c229c6","status":"awaiting_approval"}]}`

### `GET K`

[THIẾT KẾ] **R** · Đọc lifecycle sau đồng bộ: đề xuất, lịch sử, outcome.  
**Đầu vào:** —  
**Trả về:** `case`. **Lỗi nghiệp vụ:** 404 case.  
[DATA] `{"case":{"proposal_version":1,"release_id":"REL-373bf71eb754ad0403c229c6","status":"awaiting_approval"}}`

### `POST P/approve`

[THIẾT KẾ] **F!** · Ghi chữ ký; quy tắc bước 1/2 bên dưới.  
**Đầu vào:** {version:int ≥1, note?:str}. Duyệt đúng bản đang active.  
**Trả về:** `approval`. **Lỗi nghiệp vụ:** 400 body, 404 proposal, 409 version/trạng thái, 403 người ký.  
[DATA] `{"approval":{"proposal_id":"RPL-3971f6fb22527b2f42deccb0","proposal_version":1,"actor":"ACC-MAI"}}`

### `POST P/reject`

[THIẾT KẾ] **F!** · Từ chối đúng bản, không bàn giao.  
**Đầu vào:** {version:int ≥1, note?:str}.  
**Trả về:** `approval`. **Lỗi nghiệp vụ:** 400 body, 404 proposal, 409 version/trạng thái, 403 người ký.  
[DATA] `{"approval":{"proposal_id":"RPL-eba784aaa17bc1822684d09d","proposal_version":2,"actor":"ACC-MAI"}}`

### `POST K/handoff`

[THIẾT KẾ] **F** · Tái kiểm đủ chữ ký và release hiện hành; ghi gói MÔ PHỎNG.  
**Đầu vào:** {}  
**Trả về:** `handoff`. **Lỗi nghiệp vụ:** 400 body, 404 case, 409 chưa duyệt/đã lỗi thời.  
[DATA] `{"handoff":{"merchant_id":"MCH-011","case_key":"ORD-00373","proposal_id":"RPL-3971f6fb22527b2f42deccb0"}}`

### `POST K/progress`

[THIẾT KẾ] **A** · Ghi sự kiện tiến độ sau bàn giao; không xác lập kết quả.  
**Đầu vào:** {status:str, note?:str}; status ∈ submitted, partner_acknowledged, partner_requested_evidence, partner_declined, partner_reported_paid, no_response.  
**Trả về:** `progress`. **Lỗi nghiệp vụ:** 400 status/body, 404 case, 409 chưa bàn giao.  
[DATA] `{"progress":{"status":"partner_reported_paid","actor":"ACC-MAI","simulated":true}}`

### `GET K/audit`

[THIẾT KẾ] **R** · Lịch sử thao tác theo case, actor và subject.  
**Đầu vào:** —  
**Trả về:** `audit`. **Lỗi nghiệp vụ:** 404 case.  
[DATA] `{"audit":[{"merchant_id":"MCH-018","actor":"resolution","action":"case_opened"}]}`


## C07 · Optimization Agent

### `GET M/recommendations`

[THIẾT KẾ] **R** · Đọc phương án, độ mới và so sánh C08; chọn từ options hiện hành.  
**Đầu vào:** ?view:str=owner cho {version:int,items:array}; mặc định đọc bản ghi C07.  
**Trả về:** `merchant_id, release_id, recommendations`. **Lỗi nghiệp vụ:** 409 binding không còn khớp.  
[DATA] `{"recommendations":[{"channel":"POS","decision":"keep","merchant_id":"MCH-018"}],"release_id":"REL-373bf71eb754ad0403c229c6"}`

### `POST M/recommendations/run`

[THIẾT KẾ] **F** · Chạy C07/C08 cho merchant, ghi audit. Không đặt phí/tiền qua body.  
**Đầu vào:** {} và không query.  
**Trả về:** `merchant_id, release_id, recommendations`. **Lỗi nghiệp vụ:** 400 query/body không rỗng.  
[DATA] `{"recommendations":[{"channel":"POS","decision":"keep","merchant_id":"MCH-018"}],"release_id":"REL-373bf71eb754ad0403c229c6"}`


## C08 · Strategy & Simulation

[THIẾT KẾ] Không có endpoint độc lập: C07 gọi C08 tính kịch bản từ baseline C02. Đọc kết quả ở `GET M/recommendations` (projection `?view=owner` có `benefit`, `drawback`, `condition`, `vpbank`).

## C09 · Shared Financial & Merchant State

[THIẾT KẾ] Hợp đồng HTTP nội bộ ở cuối tài liệu; frontend không gọi C09.

## C10 · Workflow Orchestrator

### `POST /api/refresh`

[THIẾT KẾ] **O!** · Chỉ ACC-LEHA có vai trò owner. Chạy pipeline chung, không phải refresh một merchant.  
**Đầu vào:** {}  
**Trả về:** `mode, merchants, new_snapshots, integrity_failures`. **Lỗi nghiệp vụ:** 503 dataset/DB không sẵn sàng.  
[DATA] `{"mode":"computed","merchants":40}`

### `POST M/context`

[THIẾT KẾ] **O** · Lưu bối cảnh và tính lại phương án.  
**Đầu vào:** {expected_version:int, answers:object} theo channel; schema chi tiết bên dưới.  
**Trả về:** `status, version`. **Lỗi nghiệp vụ:** 400 field/channel, 409 phiên bản.  
[DATA] `{"status":"updated","version":3}`

### `POST M/strategy/select`

[THIẾT KẾ] **O** · Lưu lựa chọn, không rollout.  
**Đầu vào:** {expected_version:int,channel:str,decision:str từ options}.  
**Trả về:** `channel, selected, version`. **Lỗi nghiệp vụ:** 400 kiểu, 409 phiên bản/option hết hiệu lực.  
[DATA] `{"version":4,"channel":"POS"}`

### `POST /api/demo/post-cutoff`

[THIẾT KẾ] **F!** · Chỉ case cấu hình, trạng thái chờ hoặc đã bàn giao. Replay sau cutoff trên release không activate.  
**Đầu vào:** {merchant_id:str,case_key:str} đúng hai trường.  
**Trả về:** `simulated, outcome`. **Lỗi nghiệp vụ:** 400 body, 404 ngoài demo/route tắt, 409 case chưa sẵn sàng.  
[DATA] `{"simulated":true,"outcome":{"case_key":"ORD-00373","simulated":true,"recovered_vnd":0,"attribution":null}}`


## C11 · Trust & Governance

### `GET /api/principals`

[THIẾT KẾ] **D** · Danh mục danh tính demo, không phải thư mục đăng nhập thật.  
**Đầu vào:** —  
**Trả về:** `principals`. **Lỗi nghiệp vụ:** 403 header không hợp lệ.  
[DATA] `{"principals":[{"account_id":"ACC-LEHA","role":"owner"}]}`

### `GET M/consent`

[THIẾT KẾ] **O!** · Theo mục đích: version, record (có thể null), lịch sử grant/revoke.  
**Đầu vào:** —  
**Trả về:** `merchant_id, purposes, history`. **Lỗi nghiệp vụ:** 403 thiếu header tường minh.  
[DATA] `{"merchant_id":"MCH-018","purposes":[{"purpose":"financing_share","version":1}]}`

### `POST M/consent`

[THIẾT KẾ] **O!** · Ghi consent riêng theo merchant × purpose; đọc version mới trước lần sửa tiếp.  
**Đầu vào:** {purpose:financing_share/bank_service_offer,action:grant/revoke,expected_version:int ≥0}.  
**Trả về:** `version, record`. **Lỗi nghiệp vụ:** 400 body, 409 version hoặc trạng thái grant/revoke không hợp lệ.  
[DATA] `{"record":{"merchant_id":"MCH-018","purpose":"financing_share"},"version":1}`

### `POST K/approvals/step-2`

[THIẾT KẾ] **O!** · Chủ DN ký sau một chữ ký approve của người khác.  
**Đầu vào:** {proposal_id:str,proposal_version:int,decision:approve/reject,note?:str}; reject cần lý do không rỗng.  
**Trả về:** `status, approval`. **Lỗi nghiệp vụ:** 400 body, 404 case, 409 sai id/version/trạng thái, 403 sai vai.  
[DATA] `{"approval":{"proposal_id":"RPL-3971f6fb22527b2f42deccb0","proposal_version":1,"actor":"ACC-LEHA"},"status":"approved"}`


## C12 · Policy & Capability Catalog

[THIẾT KẾ] Không có endpoint riêng. C02/C05/C06 dùng snapshot chính sách: hợp đồng, lịch chi trả và playbook theo phiên bản.

## C13 · Merchant Experience

### `GET /api/health`

[THIẾT KẾ] **H** · Trạng thái backend, DB, engine và lần chạy gần nhất. DB mất có thể vẫn HTTP 200, status=degraded.  
**Đầu vào:** —  
**Trả về:** `status, service, database, engine_version, merchants, last_run`. **Lỗi nghiệp vụ:** 403 nếu chủ động gửi principal sai.  
[DATA] `{"status":"ok","service":"backend"}`

### `GET /api/account`

[THIẾT KẾ] **D** · Tài khoản hiện tại và stores theo membership.  
**Đầu vào:** —  
**Trả về:** `account, stores, role, principal`. **Lỗi nghiệp vụ:** 403 principal không hợp lệ.  
[DATA] `{"role":"accountant","account":{"id":"ACC-MAI"}}`

### `GET /api/merchants`

[THIẾT KẾ] **D** · Danh bạ demo toàn dataset, KHÔNG lọc membership. Không dùng làm biên phân quyền.  
**Đầu vào:** —  
**Trả về:** `merchants`. **Lỗi nghiệp vụ:** 403 principal không hợp lệ.  
[DATA] `{"merchants":[{"id":"MCH-018"}]}`

### `GET M/view`

[THIẾT KẾ] **R** · Trả gói dữ liệu cho UI cũ, không kèm danh sách đơn; danh bạ có thể chứa mã cửa hàng ngoài quyền truy cập.  
**Đầu vào:** —  
**Trả về:** `schema, as_of, engine_version, source, merchants, directory, releases, stores, cases, flows, bills`. **Lỗi nghiệp vụ:** 404 merchant/view.  
[DATA] `{"schema":"finora-ui/2","as_of":"2026-12-02"}`

### `GET M/profile`

[THIẾT KẾ] **R** · Hồ sơ merchant và thông tin liên hệ đã cập nhật.  
**Đầu vào:** —  
**Trả về:** `merchant_id, access, profile, contactUpdatedAt`. **Lỗi nghiệp vụ:** 404 merchant/view.  
[DATA] `{"access":"accountant","merchant_id":"MCH-018"}`

### `PUT M/contact`

[THIẾT KẾ] **OM** · Sửa liên hệ doanh nghiệp, không sửa giao dịch.  
**Đầu vào:** {contactEmail:str,address:str}; đúng hai trường, email hợp lệ, địa chỉ một dòng.  
**Trả về:** `merchant_id, access, profile, contactUpdatedAt`. **Lỗi nghiệp vụ:** 400 email/địa chỉ, 404 merchant.  
[DATA] `{"access":"owner","merchant_id":"MCH-018"}`

### `GET /api/owner/dashboard`

[THIẾT KẾ] **O** · Tổng hợp theo cửa hàng, kỳ, tuần và kênh.  
**Đầu vào:** ?merchant_id:str (bỏ trống = tất cả cửa hàng sở hữu), period:str=28d hoặc 7d.  
**Trả về:** `stores, totals, channels, weekly, period, as_of, start, end, directory, issues, approvals_count, recovered`. **Lỗi nghiệp vụ:** 400 period, 403 ngoài scope.  
[DATA] `{"totals":{"sales_vnd":3326000},"stores":[{"id":"MCH-018","sales_vnd":3326000}]}`

### `GET /api/owner/approvals`

[THIẾT KẾ] **O** · Chỉ hồ sơ chờ chữ ký chủ; cần đúng một chữ ký bước đầu.  
**Đầu vào:** ?merchant_id:str (mặc định mọi cửa hàng sở hữu).  
**Trả về:** `items`. **Lỗi nghiệp vụ:** 403 ngoài scope.  
[DATA] `{"items":[]}`

### `GET M/workspace`

[THIẾT KẾ] **F** · Danh sách hồ sơ kế toán, cảnh báo, trạng thái degraded.  
**Đầu vào:** —  
**Trả về:** `merchant_id, release_id, as_of, queue, alerts, degraded`. **Lỗi nghiệp vụ:** 409 release không khớp.  
[DATA] `{"queue":[{"amount_at_stake_vnd":743510,"case_key":"ORD-00710","cause_status":"verified"}],"release_id":"REL-373bf71eb754ad0403c229c6"}`

### `GET K/workspace`

[THIẾT KẾ] **F** · Hồ sơ đối soát gồm trace, report, evidence, proposal, approvals và outcome.  
**Đầu vào:** —  
**Trả về:** `case, trace, report, human_disposition, knowledge, similar_cases, proposal, approvals, status, handoff, progress, outcome, evidence, degraded`. **Lỗi nghiệp vụ:** 404 case.  
[DATA] `{"report":{"case_key":"ORD-00047","merchant_id":"MCH-018","release_id":"REL-373bf71eb754ad0403c229c6"},"proposal":{"proposal_id":"RPL-eba784aaa17bc1822684d09d","case_key":"ORD-00047","version":1}}`


## C14 · Business Knowledge

### `GET M/knowledge`

[THIẾT KẾ] **F** · Lọc tri thức ở thời điểm chỉ định (mặc định thời điểm gọi).  
**Đầu vào:** ?as_of:ISO, status:active/pending/rejected/superseded/expired, tier:policy/observed/verified/hypothesis.  
**Trả về:** `items`. **Lỗi nghiệp vụ:** 400 bộ lọc/thời điểm.  
[DATA] `{"items":[{"item_id":"KNW-05b9703aaa112a63d88f160d","merchant_id":"MCH-018","status":"active"}]}`

### `POST M/knowledge/{item_id}/{decision}`

[THIẾT KẾ] **T** · Chỉ pending; chuyển active/verified hoặc rejected.  
**Đầu vào:** {version:int ≥1, edits?:object} khi confirm; {version:int ≥1,reason?:str} khi reject. edits: subject, statement, source_refs như notes.  
**Trả về:** `item`. **Lỗi nghiệp vụ:** 400 body, 404 item, 409 không còn pending/version cũ.  
[DATA] `{"item":{"item_id":"KNW-a8ed0ebc2629a73ffb012c7f","merchant_id":"MCH-018","tier":"verified"}}`

### `POST M/knowledge/notes`

[THIẾT KẾ] **T** · Lưu ghi chú có người xác nhận, không phải chứng cứ giao dịch.  
**Đầu vào:** {subject:object,statement:str 1–4000,source_refs?:str[] ≤100,valid_to?:ISO tương lai}.  
**Trả về:** `item`. **Lỗi nghiệp vụ:** 400 input/hạn, 403 sai thẩm quyền subject.  
[DATA] `{"item":{"item_id":"KNW-4789a9f1c37de1c22a957c36","merchant_id":"MCH-018","tier":"verified"}}`

### `GET M/alerts`

[THIẾT KẾ] **R** · Kế toán thấy cảnh báo; chủ chỉ thấy cảnh báo đã chuyển lên hoặc `major_incident` liên quan đến tiền khách. Manager nhận danh sách rỗng.  
**Đầu vào:** `?as_of:ISO` (tùy chọn).  
**Trả về:** `alerts`. **Lỗi nghiệp vụ:** 400 as_of.  
[DATA] `{"alerts":[]}`

### `POST M/alerts/{alert_id}/escalate`

[THIẾT KẾ] **A** · Chuyển cảnh báo đang hoạt động cho chủ.  
**Đầu vào:** {}  
**Trả về:** `alert`. **Lỗi nghiệp vụ:** 404 alert không hoạt động, 403 sai vai.  
[DATA] `{"alert":{"merchant_id":"MCH-011","type":"major_incident"}}`

### `GET K/similar`

[THIẾT KẾ] **R** · Gợi ý hồ sơ tương tự trong cùng merchant; không thay chứng cứ.  
**Đầu vào:** ?as_of:ISO, k:int 1–50 (mặc định theo C12).  
**Trả về:** `similar_cases`. **Lỗi nghiệp vụ:** 400 k/as_of.  
[DATA] `{"similar_cases":[]}`

### `GET M/business-profile`

[THIẾT KẾ] **R** · Hồ sơ tri thức tại thời điểm đọc.  
**Đầu vào:** ?as_of:ISO  
**Trả về:** `profile`. **Lỗi nghiệp vụ:** 400 as_of.  
[DATA] `{"profile":{"as_of":"2026-12-02T23:59:59+07:00","merchant_id":"MCH-018","version":1}}`

### Chi tiết object nhận từ người dùng

[THIẾT KẾ] `answers` ánh xạ mã kênh → patch: `allow_process_changes`, `allow_provider_change`, `allow_new_channel`, `allow_drop`, `replacement_confirmed` là boolean; `goal` là null hoặc continuity/reconciliation/lower_fees/faster_receipts/broader_acceptance/simplify; `rejected_decisions` là mảng decision. Tập decision: keep, change_provider, add, drop, process_change; khi chọn chỉ gửi giá trị còn trong `options` của **kênh đó**. Lấy `expected_version` chiến lược từ `GET M/recommendations?view=owner`; consent có version độc lập theo purpose (ban đầu 0).

[THIẾT KẾ] `subject` tri thức phải có ít nhất một giá trị có nghĩa: các khóa `channel`, `partner`, `code`, `fee_type`, `account`, `step`, `method`, `rail`, `topic`, `category` nhận chuỗi tham chiếu có cấu trúc hoặc null. Tri thức xác nhận chỉ là ngữ cảnh, không thay chứng từ C02.

## C09 · Database service nội bộ

[THIẾT KẾ] Nguồn: `src/backend/api/db_client.py`, `src/database/server.py`, `src/database/store.py`. Tất cả route cần `Authorization: Bearer <token nội bộ>` kể cả health; `PUT /artifacts/...` còn cần `X-Finora-Merchant` khớp path và author hợp lệ. Token do launcher cấp cho các tiến trình, không đưa vào JavaScript. Các biến path/query là chuỗi, riêng `version` là số nguyên; payload/detail/attributes là object. GET thiếu bản ghi trả 404 (client dịch thành `None`); 400 dữ liệu sai, 401 token sai, 403 scope/quyền ghi, 409 CAS/xung đột bản bất biến, 413 quá cỡ, 405 sai method.

| Method · path | Tham số ngoài path | Kết quả / mục đích |
|---|---|---|
| GET `/health` | — | `status,service` |
| PUT / GET `/snapshots/{mid}` | PUT `snapshot_digest,semantic_digest,payload`; GET `?payload=1` để có nội dung | Biên nhận tạo/tái dùng; đọc snapshot đã commit |
| PUT / GET `/releases/{release_id}` | PUT `merchant_id,run_mode,may_activate:bool,as_of,snapshot_digest,payload` | Biên nhận; đọc release theo ID |
| PUT / GET `/views/{mid}`; GET `/views` | PUT `release_id,snapshot_digest,engine_version,payload` | Biên nhận; một view có payload; danh sách `{views:[…]}` |
| PUT / GET `/accounts/{account_id}` | PUT `name,email,merchants:[{merchant_id,access}]` | Tài khoản và membership |
| PUT / GET `/contacts/{mid}` | PUT `contact_email,address` | Liên hệ doanh nghiệp |
| PUT / GET `/artifacts/{mid}/{zone}/{kind}/{key}` | PUT `author,payload,expected_version?:int,active_guard?:object`; GET `?version=int` | Biên nhận version; đọc bản active hoặc đúng version |
| GET `/artifacts` | `merchant_id,zone,kind` bắt buộc; `prefix?` hoặc `key?` | `{artifacts:[…]}`; có key thì trả lịch sử |
| POST `/audit`; GET `/audit/{mid}` | POST `merchant_id,actor,action,subject_ref,detail`; GET `?subject_ref` | Append biên nhận; đọc `{audit:[…]}` |
| POST / GET `/outbox` | POST `merchant_id,event,subject_refs:str[],attributes`; GET `merchant_id,event?` | Append biên nhận; đọc `{events:[…]}` |

