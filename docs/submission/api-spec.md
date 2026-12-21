# Finora | Giao diện HTTP của MVP

Trong [Nguồn dữ liệu](../../src/frontend/public/js/views/policy-sources.js#L264), chủ cửa hàng và kế toán có hai tab. **Hợp đồng** nhận PDF nội bộ và cho tra cứu [chính sách công khai theo đối tác](#nguồn-chính-sách-của-một-cửa-hàng). **Dữ liệu** nhận Excel hoặc CSV, tổng hợp kết quả theo từng đơn và cho tra cứu lại bảng đã tải. Phát lại giao dịch và áp dụng điều chỉnh sổ Finora chỉ dùng trong demo.

Web Node chuyển tiếp JSON, Cookie và Set-Cookie đến API Python. Dùng cùng địa chỉ web khi đăng nhập và gọi API. Các ví dụ chỉ trích những trường cần kiểm. Lấy ID và phiên bản từ phản hồi hiện hành trước khi gửi lệnh. C01–C14 là ký hiệu các thành phần trong mã.

## Phiên demo

| Phương thức và đường dẫn | Đầu vào | Kết quả và lỗi |
|---|---|---|
| GET /api/session/accounts | Không cần phiên | `{"accounts":[{"account_id":"ACC-MAI","name":"Nguyễn Thu Mai","role":"accountant","role_label":"Kế toán"}]}` (trích). Còn ACC-KHOA và ACC-LEHA. Không trả tên cửa hàng. |
| POST /api/session | `{"account_id":"ACC-MAI"}` | `{"principal":{…}}` và cookie `finora_session` ký HMAC, HttpOnly, SameSite=Strict, Path=/. Tài khoản ngoài danh sách trả 403. |
| GET /api/session | Cookie đã ký còn hạn tối đa 8 giờ | `{"principal":{…}}` hoặc 401 `{"error":"unauthenticated"}`. |
| DELETE /api/session | Cookie phiên | Xóa cookie, 204, không có body. |

Khóa ký ngẫu nhiên theo tiến trình hoặc lấy từ FINORA_SESSION_SECRET. Không có danh tính mặc định. Các API nghiệp vụ cần phiên hợp lệ, thiếu hoặc sai trả 401. Trình duyệt không gửi X-Finora-Principal. Chỉ công cụ kiểm thử tách biệt có thể bật FINORA_ALLOW_PRINCIPAL_HEADER=1. Danh tính demo chỉ dùng trên loopback. Bản ngân hàng cần SSO/OIDC.

### Cách đọc và phân quyền

Dùng `M=/api/merchants/{merchant_id}`, `K=M/cases/{case_key}` và `P=M/proposals/{proposal_id}`. Các biến trong đường dẫn đều là chuỗi. Với nhóm legacy, `merchant_id` phải khớp `MCH-[A-Za-z0-9_-]+`. Đọc `item_id`, `alert_id` và `proposal_id` từ phản hồi tương ứng. Các quyết định tri thức gồm `confirm`, `reject`, `revise` và `withdraw`. Ký hiệu `?` chỉ tham số truy vấn. Ngày dùng ISO hoặc thời điểm có múi giờ. Các lệnh có thân JSON nhận một object.

| Ký hiệu | Quyền thực sự của handler [THIẾT KẾ] |
|---|---|
| H / D | H là kiểm tra dịch vụ và D là thông tin tài khoản. Cả hai đều cần phiên hợp lệ. |
| R / F / A | Trong merchant: R = owner, manager hoặc accountant; F = owner hoặc accountant; A = chỉ accountant. |
| O / OM | O = owner (dashboard/inbox chỉ cửa hàng sở hữu); OM = owner hoặc manager. |
| T | Theo subject: nếu `category` hoặc `topic` là business_context, goal, constraint, channel_decision thì owner; còn lại accountant. |
| ! | Thao tác cần người có tên và quyền phù hợp trên đúng cửa hàng. |

### Quy ước lỗi và ghi an toàn

Phản hồi lỗi chứa `error`. Đọc trường này trước khi quyết định có tải lại dữ liệu hay cần thêm người duyệt.

| HTTP | Giá trị hoặc tình huống | Cách xử lý |
|---|---|---|
| 400 | `invalid_input` | Kiểm tra trường, kiểu dữ liệu và JSON. |
| 401 | `unauthenticated` | Chọn lại tài khoản nếu thiếu phiên, cookie sai hoặc hết hạn. |
| 403 | `forbidden`, `duplicate_signer`, `consent_required` | Kiểm tra quyền cửa hàng, người ký độc lập hoặc sự đồng ý đúng mục đích. |
| 404, 405 | Không có tài nguyên hoặc sai phương thức | Kiểm tra đường dẫn và ID. |
| 409 | `stale_version` | Phiên bản hoặc trạng thái không còn phù hợp. Đọc lại hồ sơ trước khi quyết định. |
| 409 | `approval_required` | Đọc `signed`, `required` và `next_role`. Chờ người duyệt đúng vai trò. |
| 409 | `review_blocked` | Kiểm tra độc lập chưa đạt. Tạm dừng ký và bàn giao. Xem lý do trước khi lập bản mới. |
| 413, 415 | Quá giới hạn hoặc sai loại nội dung | Dùng `application/json` khi gửi dữ liệu. [Giới hạn thân yêu cầu](../../src/backend/api/server.py#L419) là 64 KiB, riêng `policy/extract` , `policy/sources` và các lệnh lưu nháp, sửa hoặc duyệt PDF là 3 MiB, `source-import` là 8 MiB. Tệp sau giải mã còn chịu giới hạn riêng. |
| 500, 503 | `internal_error`, `unavailable` | Kiểm tra dịch vụ và dữ liệu đầu vào trước khi thử lại. |

Mỗi đề xuất cần thực thi đều phải có người duyệt đích danh. C11 kiểm tổng giá trị tuyệt đối của các nghĩa vụ được chọn trên cùng phương án có giá trị tiền. Trên 1.000.000 đ hoặc đổi sổ cần hai người khác nhau. Kế toán ký trước. Chủ ký bước hai qua `POST K/approvals/step-2`. Kế toán khác có quyền dùng `POST P/approve`. Đúng 1.000.000 đ và không đổi sổ chỉ cần một chữ ký. Chờ và kiểm lại không cần ký.

Bàn giao chỉ là mô phỏng. Gửi lại cùng yêu cầu đã có biên nhận không tạo thêm lần bàn giao. Hệ thống có thể trả bản ghi cũ cho quyết định đã hoàn tất khi thông tin người ký, quyết định, ghi chú và phiếu xác minh đều khớp. Không tự gửi lại lệnh ghi khi bị từ chối. Không có `Idempotency-Key` chung.

## Danh mục định tuyến

Ở chế độ demo có **91 mẫu định tuyến và 97 thao tác HTTP**. [Registry](../../src/backend/api/routes/__init__.py#L26) nạp 87 cặp phương thức và biểu thức đường dẫn. [Máy chủ](../../src/backend/api/server.py#L446) xử lý trực tiếp 4 thao tác phiên. Bảng dưới tách các lựa chọn trong cùng một biểu thức thành từng dòng. Tắt demo sẽ bỏ hai thao tác ở `/api/account/store-access`, `GET K/capture-replay` và `POST /api/demo/post-cutoff`, còn **93 thao tác HTTP**. Hai thao tác `K/book-adjustment` vẫn có trong bảng định tuyến nhưng [bị chặn ngoài demo](../../src/backend/api/book_adjustment.py#L158) với HTTP 403 khi đã đăng nhập và gửi đúng cấu trúc. Các API nội bộ của dịch vụ dữ liệu được liệt kê riêng ở cuối.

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
| POST | `M/owner-advice` | owner |
| POST | `K/approvals/step-2` | owner |
| POST | `M/context` | owner |
| POST | `M/strategy/select` | owner |
| POST | `M/consent/preview` | owner |
| GET | `M/consent` | owner |
| POST | `M/consent` | owner |
| GET | `K/policy` | policy |
| POST | `K/policy/explain` | policy |
| POST | `K/policy/amendments` | policy |
| GET | `M/policy/amendments` | policy |
| POST | `M/policy/amendments/{id}/decision` | policy |
| POST | `K/policy/extract` | policy |
| GET | `M/policy/sources` | policy_sources |
| POST | `M/policy/sources` | policy_sources |
| GET | `M/policy/sources/{id}/original` | policy_sources |
| POST | `M/recommendations/assign` | prevention |
| POST | `M/recommendations/suggest` | prevention |
| GET | `M/policy/sources/{id}/transcript` | policy_sources |
| GET | `M/policy/sources/{id}/versions/{id}` | policy_sources |
| POST | `M/policy/sources/{id}/draft` | policy_sources |
| GET | `M/policy/sources/{id}/pages/{id}` | policy_sources |
| POST | `M/policy/sources/{id}/compare` | policy_sources |
| POST | `M/policy/sources/{id}/corrections` | policy_sources |
| POST | `M/policy/sources/{id}/review` | policy_sources |
| GET | `M/work-preferences` | preferences |
| POST | `M/work-preferences` | preferences |
| GET | `M/channels` | prevention |
| GET | `M/recommendations` | prevention |
| POST | `M/recommendations/run` | prevention |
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

## C01 · Data Integration

### Lưu và tra cứu bảng đã tải

**F!** Trong tab **Dữ liệu**, [giao diện](../../src/frontend/public/js/views/uploaded-data.js#L41) xử lý lần lượt từng tệp Excel `.xlsx` hoặc CSV UTF-8. Giới hạn giao diện là 2.000.000 byte mỗi tệp, giới hạn API sau giải mã là 2 MiB. [Kho tra cứu](../../src/backend/api/routes/source_files.py#L33) giữ tiêu đề và các dòng không trống của trang tính đã chọn, kể cả cột ngoài mẫu. Kho không giữ tệp nhị phân. Lưu bảng thành công chưa có nghĩa là đã cập nhật số liệu đối soát.

| Thao tác | Đầu vào và kết quả |
|---|---|
| `POST M/source-import/files` | Gửi `{"filename":"don-hang.xlsx","file":{"data":"<Base64>"}}`. Tên không kèm đường dẫn. Trả `merchant_id, file, duplicate`. Cùng cửa hàng và cùng nội dung không tạo bản thứ hai. Nếu `file.issue` khác rỗng, bảng đã lưu để xem nhưng giao diện dừng nhập. |
| `GET M/source-import/files` | Không gửi body. Trả `merchant_id, files[]` theo thời điểm nhận mới nhất trước. Mỗi bảng có `id, filename, sheet, headers, count, source, source_name, issue, extra, received_at`. `extra` chứa chỉ số những cột chưa ghép, tính từ 0. |
| `GET M/source-import/files/{id}` | Dùng `id` từ danh sách. Có thể lọc `q` tối đa 160 ký tự, không phân biệt hoa thường, trên mọi cột hoặc cột `column`. Sắp xếp theo `sort` và `dir=asc` hoặc `dir=desc`. Cả hai chỉ số cột tính từ 0. Kết quả gồm `merchant_id, file, rows, page, pages, count`. Mỗi dòng là mảng theo thứ tự tiêu đề. `page` bắt đầu từ 1, mỗi trang tối đa 20 dòng, `count` là số dòng sau lọc. |

Không lưu bảng có mã cửa hàng khác, nhiều cột mã cửa hàng hoặc nhiều trang dữ liệu không thể chọn duy nhất. Bảng đơn thiếu cột mã cửa hàng có thể lưu để đọc nhưng không được nhập tự động. Sai bộ lọc trả 400, sai quyền trả 403, không tìm thấy bảng trong phạm vi cửa hàng trả 404. Kiểm tra `errors[]` cả khi HTTP 200.

### Nhập bổ sung tự động

**F!** Sau khi lưu bảng, giao diện gửi lại cùng nội dung Base64 ở [ba bước](../../src/backend/api/source_import.py#L140). Mỗi yêu cầu chỉ nhận các trường dưới đây. [Bộ nhận diện](../../src/backend/api/source_import.py#L91) yêu cầu một bảng có cột mã cửa hàng, ghép được duy nhất một loại nguồn và đủ cột bắt buộc. Mỗi dòng phải hợp lệ với cửa hàng và ngày chốt hiện tại.

1. `POST M/source-import/inspect` nhận `{"auto":true,"file":{"data":"<Base64>"}}`. Kết quả gồm `merchant_id, source, name, mapping, sheet, count, cutoff, release_id`.
2. `POST M/source-import/preview` nhận cùng dữ liệu và thêm `release_id` vừa đọc. Kiểm tra `summary, changes, errors, duplicate, can_apply`. Nếu chỉ có dòng trùng thì dừng. Chỉ đi tiếp khi cùng bản chốt, có dòng mới, `can_apply=true` và có `preview_id`.
3. `POST M/source-import/apply` nhận cùng dữ liệu như bước 2 và thêm `preview_id`. Máy chủ kiểm tra lại quyền, nội dung và bản chốt. Thành công trả `applied=true`, `release_id` mới và `projection_pending`. Giao diện cho mở kỳ mới để xem kết quả theo đơn qua `GET M/orders`.

[Chế độ tự động](../../src/backend/api/source_import.py#L351) chỉ bổ sung dòng mới và bỏ qua dòng trùng khớp. Không ghi đè dòng cũ, không xác nhận đủ kỳ, không nhận `confirm`, `suggest` hoặc cấu hình ghép cột từ người gọi. Nếu có `errors[]` hoặc `can_apply=false` ở bước xem trước thì dừng. Khi nhận 409, tải lại bản chốt và kiểm tra lại tệp. Các lựa chọn nhập thủ công và nhập biên nhận được mô tả trong bảng bổ sung ở cuối.

Với bảng thanh toán, `summary[].payment_replays[]` liệt kê tối đa 40 dòng lặp cùng mã giao dịch của một đối tác, kèm số dòng, mã đơn và mã thanh toán gốc. Hai giao dịch khác mã cùng số tiền vẫn được kiểm riêng. Khi tệp đã được áp dụng trước đó, máy chủ có thể trả `duplicate=true` với `summary=[]`. Xem [các mẫu CSV](../../datasets/merchant-scenarios/accounting/).

## C02 · Financial Intelligence Engine

### `GET K/capture-replay`

**F!** Chỉ đăng ký khi `FINORA_DEMO=1`. Kế toán hoặc chủ có quyền điều tra của cửa hàng gọi [API phát lại](../../src/backend/api/routes/demo.py#L28) bằng phiên hiện hành, không gửi body. Một yêu cầu trả về toàn bộ danh sách theo thời điểm hoàn tất, không mở kết nối truyền sự kiện. Thao tác chỉ đọc, không sửa hồ sơ, gửi lệnh thu hoặc yêu cầu hoàn.

Ví dụ `GET /api/merchants/MCH-011/cases/ORD-00373/capture-replay` trả 200 với `simulated=true`, `merchant_id`, `case_key`, `release_id` của bản chốt hiện hành, `payable_vnd=931000` và `frames[]`. Mỗi phần tử cho biết số tiền của lần thu, lũy kế đã thu và lũy kế thu dư, tính bằng VND trước phí.

| at | payment_id | provider_txn_id | amount_vnd | captured_vnd | excess_vnd | status |
|---|---|---|---:|---:|---:|---|
| 2026-09-14T11:12:56+07:00 | PAY-000368 | TXN-000362 | 931000 | 931000 | 0 | matched |
| 2026-09-14T11:15:56+07:00 | PAY-000369 | TXN-000363 | 931000 | 1862000 | 931000 | excess |

Trạng thái `partial` cũng hợp lệ nếu lũy kế chưa đủ. [Engine](../../src/backend/financial_intelligence/capture_replay.py#L13) kiểm lại tổng thu, số dư và liên kết với bản chốt. API có thể trả một lần thu đủ. [Giao diện](../../src/frontend/public/js/views/capture-replay.js#L17) chỉ hiện nút cho hồ sơ thu trùng có số dư mở, chưa hoàn và chưa có yêu cầu chờ, sau khi xác nhận chuỗi có nhiều lần thu và khớp số dư cuối.

- 401 khi thiếu phiên, 403 khi thiếu quyền điều tra hoặc ngoài cửa hàng được giao.
- 404 nếu tắt demo, không có hồ sơ phù hợp, đã hủy, có chứng từ hoàn, mốc thu mơ hồ hoặc mã có dấu hiệu riêng tư.
- 409 `stale_version` nếu bản chốt thay đổi hoặc không khớp. Đọc lại hồ sơ. Xem [kiểm thử quyền, thứ tự và trạng thái sau hai lần đọc](../../tests/backend/api/test_capture_replay.py).

### `GET M/orders`

**R** Màn hình **Dữ liệu** hiển thị tất cả đơn của cửa hàng, kể cả đơn đã khớp. Chọn một đơn để mở chứng từ. Kế toán có thể chuyển sang hồ sơ đối soát nếu đơn đã có hồ sơ.

Cho phép lọc bằng `q` (mã đơn, mô tả, phương thức hoặc mã nguyên nhân), `channel`, `cause` và `state` (`case`, `books`, `credited`, `cash`, `bank`, `refund_credited` hoặc trạng thái tiền). Mặc định `page=1`, `size=20`, giới hạn 1–200 dòng.
Trả `merchant_id, release_id, total, page, pages, size, rows`. [Mỗi đơn](../../src/backend/api/server.py#L371) có mã, ngày giờ, phương thức, mô tả, `contractual_net_vnd` (dự kiến sau phí), `received` (thực nhận), `expected_payout_date`, `moneyState`, `booksState` và `caseId`. Trong bảng đơn, `sort=expected`, `sort=received` và `sort=books` sắp xếp giảm dần theo tiền dự kiến, thực nhận và độ lớn chênh lệch sổ trước khi phân trang. Dùng `view=ledger` để đọc thêm `channel, verification, net_assumption, amount_at_stake_vnd, refund_due_vnd, books_gap_vnd` để phân biệt mức độ xác minh, giả định tính tiền, giá trị cần xử lý, nghĩa vụ hoàn khách và lệch sổ.

[Bảng đối chiếu](../../src/frontend/public/js/views/order-ledger.js#L16) chỉ tính thực nhận trừ dự kiến khi đủ hai số, có chứng từ, không dùng giả định và kết quả phù hợp với trạng thái tiền. Không quy thiếu quỹ cả ngày cho một đơn, không xem tiền đang về là thất thoát và không dùng chênh lệch sau phí làm số tiền hoàn. Dấu `—` khác với 0 đ. Khi mở chi tiết, giao diện đối chiếu lại cửa hàng, mã đơn, bản chốt và số tiền với `GET M/view`. Lỗi 400 khi số trang hoặc cỡ trang sai kiểu, 403 khi ngoài phạm vi, 404 khi chưa có dữ liệu và 409 khi bản chốt thay đổi trong lúc lọc.
[DATA] `{"rows":[{"id":"ORD-00047","expected_payout_date":"2026-09-14"}],"merchant_id":"MCH-018"}`

### `GET M/channels`

[THIẾT KẾ] **R** · So sánh kênh của một cửa hàng trên toàn khoảng quan sát C02. Mặc định trả `merchant_id, release_id, as_of, coverage, daily, window, non_sales_credits, segments`. **Lỗi nghiệp vụ** 409 nếu chưa có baseline.

Với `?view=owner`, trả `merchant_id, start, end, channels[]`. Mỗi kênh có `channel, label, sales_vnd, received_vnd` và các chỉ số sau. Bộ lọc kỳ của dashboard không áp dụng ở đây.

| Trường | Cách đọc |
|---|---|
| `fee_bps, fee_vnd, fee_base_vnd, fee_samples` | Phí thanh toán trên giá trị giao dịch tính phí và số mẫu. 100 điểm cơ bản tương ứng 1%. |
| `exception_orders, order_count` | Số đơn có ít nhất một vấn đề trên tổng đơn của kênh. |
| `settlement_min_bd, settlement_max_bd, settlement_samples` | Trung vị thấp nhất và cao nhất giữa các nhóm đối tác × phương thức, tính bằng ngày làm việc, kèm tổng số đơn đo được. |
| `on_time_count, on_time_samples` và `on_time` | Số đơn nhận đủ chậm nhất vào ngày hẹn chia cho số đơn đủ điều kiện đã đến ngày hẹn, kể cả chưa nhận hoặc còn thiếu. `on_time` chứa `numerator, denominator, basis`. Không tính tỷ lệ nếu mẫu số bằng 0. |
| `ageing[]` | Các nhóm `band` là `0-5`, `6-20`, `>20`. Đơn vị `business_days_after_grace` là ngày làm việc sau ân hạn. Mỗi nhóm có `count` đơn và `amount_vnd` còn thiếu. Loại tiền đang về trong hạn. |
| `rails[].causes[]` trên bản chủ cửa hàng | Theo phương thức và đối tác, `code, dimension, amount_vnd, affected, events, event_unit` tách số đơn khỏi số lần phát sinh. Nhiều đơn trong một lô không làm tăng số lô. |
| `rails[].timing` | `due_orders, full_on_time_orders, first_on_time_orders, first_late_orders, no_receipt_orders, late_events` tách nhận đủ khỏi thời điểm có tiền lần đầu. Giữ giá trị chưa biết khi thiếu căn cứ. |

[DATA] `{"daily":[{"channel":"POS","sales_vnd":77000}],"release_id":"REL-373bf71eb754ad0403c229c6"}`

[DATA] `?view=owner` · `{"merchant_id":"MCH-018","start":"2026-09-01","end":"2026-12-01","channels":[{"channel":"WEB","exception_orders":8,"order_count":32,"on_time_count":23,"on_time_samples":30}]}`


## C03 · AI Verification

### `GET K/investigation`

[THIẾT KẾ] **R** · Báo cáo và disposition (null nếu chưa có).\
**Đầu vào:** —\
**Trả về:** `report, disposition`. **Lỗi nghiệp vụ:** 404 không có report thuộc release hiện hành.\
[DATA] `{"report":{"case_key":"ORD-00047","merchant_id":"MCH-018","release_id":"REL-373bf71eb754ad0403c229c6"},"disposition":null}`

Ở hồ sơ có khoản phạt `PAYOUT_NETTING`, `report.trace.hypothesis_tests[]` lưu giả thuyết và chứng từ thiếu. [Điều tra](../../src/backend/investigation/scope.py#L25) tách `observed` trên giao dịch khỏi `result` theo điều khoản. Với ORD-00655 chưa bổ sung phụ lục, `late_delivery` cho `on_time` theo `sales_orders:ORD-00655`. `late_handover` cho `unknown`, `comparison=null` và `source_refs=[]`. Cả hai còn `result=unresolved` vì chưa rõ mốc tính phạt.

### `POST K/investigation/run`

[THIẾT KẾ] **F** · Điều tra trong scope; chế độ fallback cưỡng bức có khóa artifact riêng.\
**Đầu vào:** ?mode:str=fallback tùy chọn; body {}.\
**Trả về:** `report`. **Lỗi nghiệp vụ:** 400 mode khác, 404 case.\
[DATA] `{"report":{"case_key":"ORD-00047","merchant_id":"MCH-018","release_id":"REL-373bf71eb754ad0403c229c6"}}`


## C04 · Human Verification

### `GET K/questions`

[THIẾT KẾ] **R** · Câu hỏi còn mở, có thể là mảng rỗng.\
**Đầu vào:** —\
**Trả về:** `questions`. **Lỗi nghiệp vụ:** 404 case.\
[DATA] `{"questions":[]}`

### `POST K/disposition`

[THIẾT KẾ] **F** · Lưu xác nhận của người thật, không sửa cause_status của release.\
**Đầu vào:** {disposition:confirmed/corrected/rejected, corrected_code?:str, note?:str ≤2000, save_as_knowledge?:bool=false}. Chỉ corrected mới nhận mã hợp lệ.\
Có thể kèm `release_id` và `evidence_status`. `reported_remittance` dùng khi bác bỏ kết luận COD chưa chuyển. `reviewed_original` yêu cầu xác nhận, ghi chú và `reviewed_version` của lần xem xét trước. Trả `disposition, cause_status`. Dữ liệu sai trả 400, thiếu hồ sơ trả 404, bản chốt thay đổi trả 409.
[DATA] `{"disposition":{"case_key":"ORD-00047","disposition":"confirmed","actor":"ACC-MAI"},"cause_status":"verified"}`

### `GET K/trace`

[THIẾT KẾ] **R** · Các bước đối soát và source_refs trong scope, đã che PII.\
**Đầu vào:** —\
**Trả về:** `case_key, release_id, trace`. **Lỗi nghiệp vụ:** 404 case.\
[DATA] `{"release_id":"REL-373bf71eb754ad0403c229c6","case_key":"ORD-00047"}`


## C05 · Recovery Agent

### `POST K/propose`

[THIẾT KẾ] **F** · Lập đề xuất từ release, phát sự kiện để bind case.\
**Đầu vào:** `{}`; từ chối mọi trường trong body, kể cả số tiền.\
**Trả về:** `proposal`. **Lỗi nghiệp vụ:** 400 body khác rỗng, 404 case, 409 release/trạng thái thay đổi.\
[DATA] `{"proposal":{"proposal_id":"RPL-eba784aaa17bc1822684d09d","case_key":"ORD-00047","version":2}}`


Trên ORD-00655 chưa có thêm căn cứ, [Recovery](../../src/backend/recovery/policy.py#L208) chỉ đề nghị xin chứng từ. 15.000 đ là giá trị cần xác minh trên hồ sơ, ngày 02/12 là mốc kiểm lại. Trích phản hồi của đề xuất theo quy tắc.

[DATA] `{"proposal":{"case_key":"ORD-00655","action_code":"request_evidence","action_kind":"request_data","valid_actions":["request_evidence"],"amount_basis":"none","recoverable_vnd":0,"recheck_on":"2026-12-02"}}`

### Kiểm tra phiên bản đề xuất

`POST K/propose` và `POST K/revise` có trường `proposal.decision_review` do server lập. Mặc định backend áp dụng `enforce`. Bản cũ chưa kiểm hoặc lượt đối chứng tắt kiểm tra có thể trả `null`. Kết quả kiểm tra gồm `mode`, `model`, `verdict` (một trong `pass`, `review`, `block`, `unavailable`), `blocking`, `reasons` và `checks` (mã, điểm rủi ro). Bản lưu kèm phiên bản, mốc dữ liệu, dấu kiểm tra nội dung và lý do kỹ thuật. Màn kế toán và hộp duyệt của chủ chỉ hiện phần phục vụ quyết định. Client không được đặt, sửa hay gửi lại kết quả kiểm tra để xin duyệt.

Trong `audit`, cảnh báo cho phép xử lý tiếp. Trong `enforce`, chỉ kết quả `pass` còn khớp phiên bản và nội dung mới qua được bước kiểm tra này. Khi bị chặn, ký lần một, ký lần hai và bàn giao mới trả HTTP 409 với `{"error":"review_blocked"}`. Người có quyền vẫn được từ chối hoặc lập lại. Bản sửa là phiên bản mới, cần kiểm tra và ký lại. Khi thử lại việc đã có biên nhận, hệ thống tiếp tục dùng biên nhận cũ.

## C06 · Resolution Lifecycle

### `GET M/queue`

[THIẾT KẾ] **R** · Đánh giá lại outcome, đồng bộ case rồi trả hàng đợi.\
**Đầu vào:** —\
**Trả về:** `queue`. **Lỗi nghiệp vụ:** 409 snapshot/release cũ.\
[DATA] `{"queue":[{"proposal_version":1,"release_id":"REL-373bf71eb754ad0403c229c6","status":"awaiting_approval"}]}`

### `GET K`

[THIẾT KẾ] **R** · Đọc lifecycle sau đồng bộ: đề xuất, lịch sử, outcome.\
**Đầu vào:** —\
**Trả về:** `case`. **Lỗi nghiệp vụ:** 404 case.\
[DATA] `{"case":{"proposal_version":1,"release_id":"REL-373bf71eb754ad0403c229c6","status":"awaiting_approval"}}`

### `POST P/approve`

[THIẾT KẾ] **F!** · Ghi chữ ký; quy tắc bước 1/2 bên dưới.\
**Đầu vào** gồm `version` là số nguyên dương và `note` tùy chọn. Khi ký bước đầu cho `action_kind=refund`, phải có thêm `refund_verification`. Lấy đúng `release_id` và toàn bộ `transactions` từ `stores[merchant_id].orderFacts[case_key].refund_balance` của `GET M/view`. Người ký cần xác nhận từng giao dịch và nhập `reference` là mã phiếu tra soát đã kiểm tra. Mã dài 3–64 ký tự, bắt đầu bằng chữ Latin, có chữ số, chỉ dùng chữ Latin không dấu, số, gạch ngang và gạch dưới. Không nhập dữ liệu cá nhân hoặc chuỗi từ chín chữ số liên tiếp, kể cả khi ngăn cách bằng gạch.

Ví dụ cho ORD-00373 trước khi có biên nhận hoàn, thay mốc dữ liệu và phiên bản theo hồ sơ đang mở.

```json
{
  "version": 1,
  "refund_verification": {
    "release_id": "<release_id>",
    "reference": "TS-363",
    "transactions": [
      {"payment_id": "PAY-000369", "provider_txn_id": "TXN-000363", "amount_vnd": 931000}
    ]
  }
}
```

Máy chủ đối chiếu từng giao dịch theo đúng thứ tự, số tiền còn phải hoàn sau biên nhận đã hoàn và tổng trước phí của đề xuất. Không chọn lần thu đúng giá trị đơn hoặc dùng khoản ròng sau phí. Khi có yêu cầu đang chờ, đã hoàn đủ hoặc còn mâu thuẫn, danh sách được phép hoàn trống. Bước hai và bàn giao mô phỏng kiểm lại phiếu đã lưu cùng chữ ký đầu. Người ký sau không nhập lại hoặc sửa phiếu. Gửi phiếu sai giao dịch, sai số tiền hoặc sai bước trả 400. Phiên dữ liệu đã đổi trả 409.
**Trả về:** `approval`. **Lỗi nghiệp vụ:** 400 body, 404 proposal, 409 version/trạng thái, 403 người ký.\
[DATA] `{"approval":{"proposal_id":"RPL-3971f6fb22527b2f42deccb0","proposal_version":1,"actor":"ACC-MAI"}}`

### `POST P/reject`

[THIẾT KẾ] **F!** · Từ chối đúng bản, không bàn giao.\
**Đầu vào:** {version:int ≥1, note?:str}.\
**Trả về:** `approval`. **Lỗi nghiệp vụ:** 400 body, 404 proposal, 409 version/trạng thái, 403 người ký.\
[DATA] `{"approval":{"proposal_id":"RPL-eba784aaa17bc1822684d09d","proposal_version":2,"actor":"ACC-MAI"}}`

### `POST K/handoff`

**F!** Gửi `{"proposal_id":"RPL-3971f6fb22527b2f42deccb0","version":1}` với phiên của người bàn giao. API kiểm tra lại bản chốt, quyền của từng người ký, nghĩa vụ, điều khoản, kết quả kiểm độc lập và chứng cứ hoàn nếu có. Trả `handoff` cho lần bàn giao mô phỏng.
Thiếu dữ liệu trả 400, sai quyền trả 403, thiếu hồ sơ trả 404. Nếu thiếu chữ ký, ví dụ sau bước một, trả 409 `{"error":"approval_required","signed":1,"required":2,"next_role":"owner_or_accountant"}`. Khi cần hai người mà chưa ai ký, `next_role` là `accountant`. Phân biệt với 409 `stale_version` và `review_blocked`.
[DATA] `{"handoff":{"merchant_id":"MCH-011","case_key":"ORD-00373","proposal_id":"RPL-3971f6fb22527b2f42deccb0"}}`

### `GET K/book-adjustment` và `POST K/book-adjustment`

Chỉ dùng trong demo. [Điều chỉnh sổ Finora](../../src/backend/api/book_adjustment.py#L28) áp dụng cho đề xuất `book_correction / correct_books` khi tiền đã nhận đủ và chỉ còn lệch sổ. Các đơn phải có chứng từ, đối chiếu được dòng công nợ với đúng dòng khấu trừ trong bảng kê. Chỉ hỗ trợ một loại phí, hoa hồng hoặc khấu trừ trong mỗi đề xuất. Chênh lệch từng dòng phải khớp công nợ còn mở và tổng phải khớp số tiền trong đề xuất.

- **GET · F!** Không gửi body. Trả `available, can_apply, reason, version, release_id, field, label, before_vnd, after_vnd, difference_vnd, source_refs, rows`. `available` cho biết có thể lập bảng điều chỉnh từ chứng từ. `can_apply` xét thêm quyền và điều kiện ký. Khi bị giữ, đọc `reason`. Mỗi dòng cho biết mã đơn, giá trị trước và sau, chênh lệch, công nợ còn mở trước và sau cùng tham chiếu chứng từ.
- **POST · A!** Không gửi query. Chỉ gửi `{"version":1,"release_id":"<release_id>"}` với hai giá trị lấy từ GET. [Máy chủ](../../src/backend/api/book_adjustment.py#L88) kiểm lại điều khoản hiện hành, Decision 2 ở chế độ `enforce`, hồ sơ đã duyệt và chưa bàn giao, hai chữ ký độc lập còn quyền trên cùng phiên bản. Chỉ kế toán ký bước một được xác nhận **Ghi điều chỉnh**. Máy chủ tự tính số tiền và [kiểm tra tác động](../../src/backend/api/book_adjustment.py#L208) trước khi tạo bản chốt demo mới. Không ghi vào phần mềm kế toán bên ngoài hay chuyển tiền.

Lần ghi thành công trả `applied=true, duplicate=false, base_release_id, release_id, receipt_id, projection_pending`. Khi cùng người gửi lại đúng yêu cầu cũ và tìm được biên nhận công bố tương ứng, API trả `applied=false, duplicate=true`. Sai cấu trúc POST trả 400, sai quyền trả 403, sai phiên bản hoặc chưa đủ điều kiện duyệt trả 409.

Khi ký bước hai, cả đường duyệt theo đề xuất và theo hồ sơ kiểm lại vai người ký đầu. Nếu quyền thay đổi, máy chủ giữ bản đã ký, ghi `approval_assignment_changed`, trả 409 và cho trả hồ sơ để lập phiên mới.

### `POST K/progress`

[THIẾT KẾ] **A** · Ghi sự kiện tiến độ sau bàn giao; không xác lập kết quả.\
**Đầu vào:** {status:str, note?:str, partner_reference?:str}; status ∈ submitted, partner_acknowledged, partner_requested_evidence, partner_declined, partner_reported_paid, no_response.\
**Trả về:** `progress` kèm `partner_reference` hoặc `null`. Mã tiếp nhận dài 3–64 ký tự, bắt đầu bằng chữ Latin, gồm chữ, số, `_` hoặc `-`, có ít nhất một chữ số và tránh chuỗi 9 chữ số. Thiếu mã thì xác minh đã gửi trước khi liên hệ lại. **Lỗi nghiệp vụ:** 400 status/body, 404 case, 409 chưa bàn giao.\
[DATA] `{"progress":{"status":"partner_reported_paid","actor":"ACC-MAI","simulated":true}}`

Giao diện gửi thêm cặp `handoff_id` và `release_id` lấy từ `handoff.handoff_id` và `progress_sources.release_id` của `GET K/workspace`. Khi đối tác nêu rõ một lần ghi Có, kế toán có thể thêm `credit_ref` từ `progress_sources.groups[].credits[].ref`. Thiếu cặp định danh khi chọn dòng hoặc chọn chứng từ không thuộc hồ sơ trả 400. Phiên cũ trả 409. Chỉ kế toán được ghi.

Mỗi phản hồi mới lưu `observed_release_id` và `at_report_refs`. Khi truy vấn hồ sơ, `progress[].link_state` phân biệt dòng kế toán chọn (`selected`), chứng từ hiện có của hồ sơ (`case`), chứng từ đã đổi (`changed`) và lần bàn giao trước (`prior_handoff`). Với hai trạng thái đầu, tra `progress[].source_refs` trong `evidence` của màn chi tiết. Ghi Có cấp lô có thể chỉ là một lần trả bù. Hồ sơ hoàn khách còn có `progress_sources.refund_refs` để đối chiếu biên nhận tại cổng.

### `GET K/audit`

**R** Đọc nhật ký của hồ sơ. Tùy chọn `?version=1` để lấy các sự kiện gắn với đúng phiên bản đề xuất, kể cả khi đã có bản mới. Phiên bản là số nguyên dương tối đa 9 chữ số và chỉ gửi một lần. Sai truy vấn trả 400, ngoài phạm vi trả 403, thiếu hồ sơ hoặc phiên bản trả 404.

Trả `audit[]`. Với sự kiện gắn đề xuất, `detail` gồm `release_id, proposal_id, proposal_version, policy_id, finding_keys, evidence_refs, signers, approver_names`. Danh sách người duyệt phản ánh các chữ ký của phiên bản đó tại thời điểm đọc. Trường `actor` chỉ người thực hiện sự kiện. Khi thiếu chứng cứ lịch sử, `evidence_unavailable=true` báo không thể khôi phục.
Ví dụ trích bản đầu của ORD-00373 sau hai chữ ký cho thấy `{"audit":[{"actor":"ACC-MAI","action":"approval_recorded","detail":{"proposal_version":1,"evidence_refs":["payments:PAY-000368","payments:PAY-000369"],"approver_names":["Nguyễn Thu Mai","Lê Hà"]}}]}`


## C07 · Prevention & Improvement Agent

### `GET M/recommendations`

[THIẾT KẾ] **R** · Đọc lần tư vấn C07 đã hoàn tất gần nhất. Mặc định trả `merchant_id, release_id, recommendations`. **Lỗi nghiệp vụ** 409 nếu binding không còn khớp.

Với `?view=owner`, trả `merchant_id, release_id, version, preview, preparing, retryable, items[], as_of`. Mỗi mục có `channel, decision, source, rationale, benefit, drawback, condition, narrative, tradeoffs_vi, questions_for_owner_vi, vpbank_note_vi, vpbank`. Trường `vpbank` có thể là `null`, hoặc chứa `product, comparison, when_better, sources`.

`verified_plan` là `null` hoặc gồm `channel, method, partner, code, title, owner, impact, measure`. Với `process_change`, chỉ trả kế hoạch đã kiểm tra theo đúng nguyên nhân đang xét, đủ cả bốn trường do AI tạo và được Gemini duyệt. Bản xem trước, dữ liệu cũ, đề xuất sai phạm vi hoặc thiếu căn cứ đều trả `null`. Giao diện kiểm tra thêm số đơn, số sự cố, số tiền và loại ảnh hưởng trước khi hiện đề xuất.

`allow_process_suggestions` phản ánh tùy chọn của chủ. Trường chỉ đọc `service_reference` có `channel, method, product, source, as_of` khi nhận định AI khớp sản phẩm và đã qua kiểm tra. `process_trial.service_check` có thể kèm `channel, method, product, as_of, question_vi` từ Recovery cho đúng nhóm cần cải tiến. Bản xem trước bỏ qua hai nguồn nhận định này. Câu hỏi chỉ áp dụng cho dịch vụ tương lai. API chủ cửa hàng không trả `order_refs` trong thử nghiệm.

Khi có nguồn sản phẩm, `vpbank.fee_reference` và `vpbank_comparisons[].fee_reference` cung cấp thông tin công khai theo phạm vi `web_card`, `pos_card` hoặc `qr_payment`. Với phản hồi mặc định và lệnh chạy, xem `recommendations[].vpbank_alternative.fee_reference`. Trường này có thể là `null`. Chỉ dùng cho ví dụ được ghi rõ phạm vi. Không đưa vào phí thực trả, báo giá hoặc cam kết thời gian chuyển tiền cho cửa hàng. [Quy tắc và ví dụ](../quality/vpbank-fee-comparison.md).

Trong chế độ AI trực tuyến, khi chủ cửa hàng mở trang và chưa có kết quả hiện hành, máy chủ bắt đầu phân tích trong nền. Các lượt mở cùng cửa hàng, bản chốt và phiên mục tiêu dùng chung lượt phân tích. Bản sơ bộ có thể khác kết quả cuối.

| Dấu hiệu hoặc yêu cầu | Cách xử lý |
| --- | --- |
| `preview=true` | Hiện **Xem trước theo quy tắc**. Bản chỉ đọc có `version=null`, `options=[]` và `selected=null`. Chưa giao việc, gửi tư vấn riêng hoặc lưu chiến lược từ bản này. |
| `preparing=true` | Đang phân tích. Có thể đi cùng bản sơ bộ hoặc bản hiện hành trong lúc thử lại. |
| `GET M/recommendations?view=owner&status=1` | Chỉ đọc `merchant_id, release_id, version, preview, preparing, retryable`. Không tạo lượt mới và không trả `items`. Khi phân tích xong, đọc lại `?view=owner` để lấy nội dung và phiên mới. |
| `retryable=true` | Có thể yêu cầu `GET M/recommendations?view=owner&retry=1`. Với cùng đầu vào, chỉ tính lại phần gặp lỗi tạm thời. Đọc trạng thái hoặc tải lại thông thường không tự thử liên tục. |

Trước khi ghi, dùng phiên nguyên của bản đầy đủ thuộc đúng cửa hàng và `release_id`. Khi nhận 409, tải lại bản hiện hành và kiểm tra các lựa chọn còn hiệu lực. Xem [độ trễ và số lần gọi mô hình](../quality/prevention-latency.md).

- `channel_decision` cho biết quyết định về kênh. Khi `decision=process_change` thì `channel_decision=keep`. `process_trial` mô tả thử nghiệm quy trình khi có. `alternatives[]` liệt kê các lựa chọn để so sánh, còn `options[]` chỉ chứa lựa chọn được phép. `vpbank_comparisons[]` so từng nhóm phương thức và đối tác. Để trống phí và thời gian chưa có báo giá.
- `questions[]` gồm `field, label, answer, choices[{value,label}]` cho năm điều kiện và mục tiêu của chủ. `options[]` là các phương án còn hợp lệ. `selected` là lựa chọn đã lưu và vẫn hợp lệ, còn lại là `null`.
- `focus_segment` xác định nhóm `method, partner` mà đề xuất đánh giá, có thể là `null`. `metrics` và `scenarios[]` thuộc nhóm này. Nếu release hoặc bối cảnh đã thay đổi, `stale=true`, `focus_segment=null`, `options=[]`, `selected=null` và không trả hai trường số liệu này.

[DATA] `{"recommendations":[{"channel":"POS","decision":"keep","merchant_id":"MCH-018"}],"release_id":"REL-373bf71eb754ad0403c229c6"}`

### `POST M/recommendations/suggest`

Kế toán gửi một cải tiến đã qua kiểm tra cho chủ cùng cửa hàng xem xét. Chủ có thể đánh dấu đã xem. Cả hai thao tác chỉ cập nhật trao đổi nội bộ. Việc chọn chiến lược, bắt đầu thử nghiệm và phê duyệt giao dịch vẫn có quy trình riêng.

- Kế toán lấy `suggestions[]` từ `GET M/recommendations`. Chủ chỉ nhận các mục đã gửi qua `GET M/recommendations?view=owner`. Mỗi mục có `id, channel, method, partner, code, decision, sent`. Mã `id` gắn với cửa hàng, kỳ dữ liệu, nhóm thanh toán, nguyên nhân và nội dung đã kiểm tra. Mỗi nguyên nhân có đề xuất riêng dù cùng kênh bán. Mục lỗi thời hoặc đang xem trước không được gửi.
- Kế toán gửi `{"action":"send","release_id":"…","id":"…","note":""}`. Ghi chú có thể để trống hoặc dài tối đa 500 ký tự sau khi bỏ khoảng trắng hai đầu. Máy chủ xác định người gửi qua tài khoản đăng nhập.
- Chủ gửi `{"action":"seen","release_id":"…","id":"…"}` cho mục đã nhận. Phản hồi của mỗi thao tác là mục tương ứng. Trường `sent` từ `null` chuyển thành `{author_name, at, note, seen_at}`, với `seen_at=null` cho tới khi chủ đánh dấu đã xem.
- Gửi lại cùng yêu cầu sẽ trả biên nhận hiện hành. Yêu cầu ghi đè người gửi hoặc ghi chú và yêu cầu dùng bản cũ trả 409. Sai vai trò trả 403. Sai cấu trúc hoặc có query trả 400.

### `POST M/recommendations/run`

[THIẾT KẾ] **F** · Chạy C07 cho cửa hàng, đợi kết quả và ghi nhật ký. Nếu cùng lượt phân tích đang chạy, yêu cầu dùng chung kết quả. Các kênh có thể chạy đồng thời. Chỉ đọc được cả lượt sau khi công bố. Không đặt phí hoặc số tiền qua nội dung yêu cầu.\
**Đầu vào:** {} và không query.\
**Trả về:** `merchant_id, release_id, recommendations`. **Lỗi nghiệp vụ:** 400 query/body không rỗng.\
[DATA] `{"recommendations":[{"channel":"POS","decision":"keep","merchant_id":"MCH-018"}],"release_id":"REL-373bf71eb754ad0403c229c6"}`


### Số quan sát và giả định đi kèm khuyến nghị C07

[THIẾT KẾ] C07 tính nội bộ từ số quan sát C02. Trường kịch bản được giữ để tương thích với các bản đã lưu. Đọc qua `GET M/recommendations?view=owner`. Các chỉ số giữ nguyên `value, unit, basis` và số mẫu, tử số, mẫu số nếu có. Giá trị `null` là chưa đủ dữ liệu.

- `metrics` gồm `match_rate, open_shortfall_vnd, open_excess_vnd, partial_receipt_orders, effective_fee_bps, settlement_calendar_days, sales_revenue_vnd, order_count, exception_rate` nếu có.
- `scenarios[]` gồm `name` (`low/base/high`), `status=conditional`, `conditions[]`, `metrics`. Chỉ trả kịch bản có nhóm xác định và ít nhất một kết quả tiền, kể cả số âm hoặc 0. Thiếu căn cứ thì trả mảng rỗng.
- Mỗi kịch bản dùng `calendar_days_observed, baseline_fee_bps` đã quan sát và `fee_delta_bps, days_faster, capital_rate` giả định. Tách vốn giải phóng một lần (`working_capital_released_vnd`) khỏi tiết kiệm phí và lợi ích chi phí vốn hằng năm (`annual_fee_savings_vnd, annual_capital_cost_benefit_vnd`). Các ước tính này chưa phải báo giá hoặc kết quả thực hiện.

## C09 · Shared Financial & Merchant State

[THIẾT KẾ] Hợp đồng HTTP nội bộ ở cuối tài liệu; frontend không gọi C09.

## C10 · Workflow Orchestrator

### `POST /api/refresh`

**O!** Chỉ tài khoản chủ demo ACC-LEHA có vai trò chủ mới được yêu cầu làm mới. Gửi `{}`. Hệ thống chạy lại quy trình chung và chỉ trả số cửa hàng, lỗi kiểm tra trong phạm vi của người gọi. `new_snapshots` được ẩn bằng `null`. Sai quyền trả 403, nguồn dữ liệu hoặc DB chưa sẵn sàng có thể trả 503.

Ví dụ với tài khoản có năm cửa hàng, phản hồi có dạng `{"mode":"computed","merchants":5,"new_snapshots":null,"integrity_failures":[]}`.

### `POST M/context`

[THIẾT KẾ] **O** · Cập nhật mục tiêu và điều kiện của các kênh được gửi, giữ nguyên các trường bỏ qua rồi tính lại đề xuất. Dùng `expected_version` từ bản đầy đủ của `GET M/recommendations?view=owner` và `answers` theo mã kênh. Mục tiêu có thể được lưu trước khi phân tích xong. Nếu phản hồi có `preparing=true`, theo dõi trạng thái rồi đọc lại đề xuất trước khi chọn chiến lược.

[THIẾT KẾ] Ví dụ gửi `{"expected_version":1,"answers":{"WEB":{"goal":"faster_receipts","allow_provider_change":true}}}` nếu phiên bản hiện tại là 1.

Trả về `status, version` và có thể có `preparing=true`. Lỗi 400 khi trường, kênh hoặc kiểu dữ liệu không hợp lệ, 409 khi phiên đã đổi.\
[DATA] `{"status":"updated","version":3}`

### `POST M/strategy/select`

[THIẾT KẾ] **O** · Lưu lựa chọn của chủ cửa hàng. Thao tác này chưa áp dụng thay đổi cho kênh thanh toán.\
Gửi `expected_version` là số nguyên từ bản đầy đủ, `channel` là mã kênh và `decision` là một lựa chọn trong `options[]` của chính kênh đó.\
Trả về `channel, selected, version`. Lỗi 400 khi sai kiểu, gồm cả `expected_version=null`, 409 khi phiên hoặc lựa chọn đã hết hiệu lực.\
[DATA] `{"version":4,"channel":"POS"}`

### `POST /api/demo/post-cutoff`

[THIẾT KẾ] **F!** · Chỉ case cấu hình, trạng thái chờ hoặc đã bàn giao. Replay sau cutoff trên release không activate.\
**Đầu vào:** {merchant_id:str,case_key:str} đúng hai trường.\
**Trả về:** `simulated, outcome`. **Lỗi nghiệp vụ:** 400 body, 404 ngoài demo/route tắt, 409 case chưa sẵn sàng.\
[DATA] `{"simulated":true,"outcome":{"case_key":"ORD-00373","simulated":true,"recovered_vnd":0,"attribution":null}}`


## C11 · Trust & Governance

### `GET M/consent`

**O!** Chủ đọc quyền theo cửa hàng. Trả `merchant_id, release_id, purposes[], history[]`. Mỗi mục đích có `purpose, version, record`. Ban đầu `version=0` và `record=null`. `release_id` có thể trống nếu chưa có bản chốt. Tài khoản không có quyền trả 403.

### `POST M/consent`

**O!** Gửi `purpose` là `financing_share` hoặc `bank_service_offer`, `action` là `grant` hoặc `revoke` và `expected_version` là số nguyên từ 0 của đúng mục đích. Trả `version, record`. Dữ liệu sai trả 400, sai quyền trả 403, phiên bản cũ hoặc cấp/rút trùng trạng thái trả 409. Đọc lại `GET M/consent` trước lần dùng tiếp theo.

### `POST M/consent/preview`

**O!** Gửi đúng ba trường `purpose, expected_version, release_id` từ kết quả đọc trên. API kiểm quyền, mục đích, phiên bản đồng ý còn hiệu lực và bản chốt của cửa hàng. Khi được phép, API ghi nhật ký và trả `merchant_id, purpose, version, release_id, as_of` cùng `{"fields":["merchant_id","as_of","verified_revenue_vnd"],"shared":false,"simulated":true}`. Đây là danh sách tên trường dự kiến. API không trả số doanh thu và không gửi dữ liệu cho ngân hàng.

- Yêu cầu sai cấu trúc trả 400, sai quyền trả 403 `forbidden`.
- Khi chưa cấp, rút quyền hoặc dùng mục đích chưa được cấp, API trả 403 `consent_required`. Nếu quyền còn hiệu lực nhưng phiên bản hoặc bản chốt đã đổi, API trả 409 `stale_version`.
- [Bài kiểm thử](../../tests/backend/api/test_trust.py) kiểm chuỗi xem trước 403 → cấp quyền → 200 → rút quyền → 403 và quyền độc lập theo từng mục đích.

### `POST K/approvals/step-2`

[THIẾT KẾ] **O!** · Chủ DN ký sau một chữ ký approve của người khác.\
**Đầu vào:** {proposal_id:str,proposal_version:int,decision:approve/reject,note?:str}; reject cần lý do không rỗng.\
**Trả về:** `status, approval`. **Lỗi nghiệp vụ:** 400 body, 404 case, 409 sai id/version/trạng thái, 403 sai vai.\
[DATA] `{"approval":{"proposal_id":"RPL-3971f6fb22527b2f42deccb0","proposal_version":1,"actor":"ACC-LEHA"},"status":"approved"}`


## C12 · Policy & Capability Catalog

### Nguồn chính sách của một cửa hàng

Chủ hoặc kế toán chọn một cửa hàng được cấp quyền rồi mở tủ hồ sơ để tải PDF nội bộ hoặc đối chiếu chính sách công khai. Tab **Hợp đồng** trong hồ sơ giao dịch dẫn tới các trích dẫn liên quan. [Các thao tác dưới đây](../../src/backend/api/routes/policy_sources.py) cần phiên đích danh có quyền trên đúng cửa hàng và bản chốt đang hoạt động, không nhận tham số truy vấn.

| Thao tác | Quyền và dữ liệu |
|---|---|
| `GET M/policy/sources` | **F!** Trả `merchant_id, release_id, contracts[], sources[], external_sources[], can_review, remote_available, vision_available, cloudflare_ocr`. Hai cờ cuối cho biết cấu hình đối chiếu theo điều khoản và theo vùng. Mỗi hợp đồng có `contract_id, provider_code, method_code, effective_from, effective_to`. Mỗi trang công khai có `id, provider_code, title, url`. |
| `POST M/policy/sources` | **F!** Gửi một trong ba dạng yêu cầu bên dưới. Trả `source` và `duplicate`. Khi nhập lại cùng nội dung trong cùng bản chốt, máy chủ thường trả bản đã lưu. Đoạn còn `retryable=true` có thể được kiểm lại khi đủ điều kiện. |
| `GET M/policy/sources/{id}/original` | **F!** Dùng `source.id` nếu `original_available=true`. Trả `filename, sha256, content`. `content` là PDF mã hóa Base64, không có tiền tố `data:`. Trả 404 khi không có bản gốc và 409 `original_mismatch` khi mã băm không khớp. [Tên tệp trả về](../../src/backend/policy_agent/originals.py#L108) do máy chủ đặt. |
| `GET M/policy/sources/{id}/transcript` | **F!** Trả SHA-256, phiên bản, `pages[].text, method, regions, suffix` và bản máy đọc trước khi sửa. Mỗi vùng chứa `before, text, box`. `box=[x0,y0,x1,y1]` chuẩn hóa từ góc trên trái ảnh gốc, hoặc `null` nếu chưa xác định được. Có thể có `original, suggestion, second, comparison, critical`. Trả thêm danh sách phiên bản, và nháp cho người sửa. |
| `GET M/policy/sources/{id}/versions/{version}` | **F!** Bản cũ của cùng PDF và cửa hàng. Không mở PDF khác mã băm. |
| `POST M/policy/sources/{id}/draft` | **F!** Lưu nháp chưa áp dụng, gồm `release_id, version, sha256, draft_version, regions, contract_id, reason`. Nháp khởi đầu từ 0, trả phiên mới. 409 nếu có người sửa trước. |
| `GET M/policy/sources/{id}/pages/{id}` | **F!** Số trang từ 1. Trả ảnh JPEG Base64, số trang và SHA-256 của PDF đã kiểm tra. |
| `POST M/policy/sources/{id}/compare` | **F!** Theo điều khoản, gửi `release_id, version, clause_id`. Trả `page, image, sha256, second_read` theo cấu hình UIT. Theo vùng quét, gửi đúng `release_id, version, sha256, region`. Trả `region, sha256, second_read` theo cấu hình Cloudflare. Cả hai chỉ đọc. |
| `POST M/policy/sources/{id}/corrections` | **F!** Gửi `release_id, version, sha256, regions, contract_id, draft_version, checked, compared=true`. `regions` là các mảng giá trị chữ theo thứ tự trang rồi vùng. `checked` ánh xạ số trang.vùng (từ 1) đến chính xác giá trị đã so. Sửa mã trên OCR phải cùng phạm vi, có mã trong bản sửa và `reason` ít nhất 10 ký tự. Máy chủ giữ tọa độ và khoảng cách, từ chối thiếu vùng. Lưu một lần, tính lại trường, tăng phiên bản và chờ chủ khác người nhập duyệt. Chỉ dùng `texts` thay `regions` khi cả bản máy đọc và bản hiện tại có đúng một vùng mỗi trang. Mỗi giá trị là một dòng và giữ tọa độ đã có. Tối đa 200.000 ký tự và 3 MiB cho JSON. Trả 409 khi phiên cũ hoặc mất bản gốc. |
| `POST M/policy/sources/{id}/review` | **O!** PDF phải duyệt toàn văn. Gửi `release_id, version, sha256, decision=approve_document, checked, compared=true, note=""`. Để trả lại dùng `return_document` và ghi lý do vào `note`. Người duyệt phải độc lập với người tải và người sửa. Nguồn nội bộ khác chỉ cho rà từng đoạn khi `clause.can_review=true`, với `release_id, clause_id, version, decision` và `decision` là `approve` hoặc `reject`. Trả `source` tăng phiên bản. |

**Đọc một vùng qua Cloudflare.** Khi `cloudflare_ocr=true`, người sửa có thể yêu cầu đọc một vùng đã định vị trên trang `method=ocr`. Gửi `version` dưới dạng số nguyên và `sha256` của bản đang mở. Ví dụ `region="2.3"` là vùng thứ ba trên trang thứ hai, tính từ 1 theo `pages[].regions`. Máy chủ cắt ảnh từ PDF gốc, từ chối yêu cầu kèm ảnh, chữ, tọa độ hoặc khóa thừa. Chỉ dùng khi được phép chuyển ảnh vùng đó tới dịch vụ. [Xem giới hạn và cách tắt](../quality/cloudflare-ocr.md).

Với HTTP 200, `second_read.status` là `match` hoặc `disagree` so với chữ máy đọc ban đầu, kèm `second_read.text`. Nếu gặp bộ lọc, hết lượt xử lý đồng thời hoặc dịch vụ lỗi, `second_read` chỉ chứa `{"status":"unavailable"}`. Kết quả không tự lưu nháp hay xác nhận vùng. Trả 400 nếu vùng không hợp lệ, 403 nếu mất quyền, 409 nếu bản chốt, phiên bản hoặc mã băm đã thay đổi và 503 khi chưa cấu hình. Máy chủ kiểm lại quyền và phiên bản trước khi gửi ảnh và trước khi trả kết quả.

**Tải PDF nội bộ từ tủ hồ sơ.** Gửi đúng `release_id, filename, content`, với `content` là PDF mã hóa Base64, tối đa 2.000.000 byte sau giải mã. Máy chủ [ghép hợp đồng](../../src/backend/policy_agent/intake.py#L34) từ nội dung các trang. `match_basis` ghi `contract_id` nếu khớp mã, `provider` nếu tên đối tác khớp duy nhất, hoặc `unmatched` kèm lý do ở `match_reason`. Tài liệu chưa ghép được có `contract_id=null`. Người dùng vẫn xem được tài liệu, hệ thống chưa dùng nó làm căn cứ cho giao dịch.

Khi mã hợp đồng khớp trên lớp chữ và máy chủ đủ điều kiện, [Terra 6.1](../../src/backend/policy_agent/contract_reader.py#L103) kiểm tối đa 12 thủ tục đã lọc trong một lượt. Giao diện tự chạy sau khi tải tệp. Đặt `FINORA_POLICY_PROCEDURE_CHECKS=0` để tắt bước mô hình. Tệp PDF nội bộ được lưu để đối chiếu, không gửi nguyên tệp tới mô hình.

**Nhập thủ công qua API.** Gửi đủ `release_id, contract_id, title, source_kind, format, content, allow_remote`. Chọn `private_contract` cho hợp đồng riêng giữa cửa hàng và đối tác, `public_policy` cho chính sách công khai. Gửi văn bản UTF-8 trực tiếp với `format=text`, dùng Base64 cho `pdf` và `xlsx`. Giới hạn `title` 160 ký tự, tệp sau giải mã 2.000.000 byte và nội dung đọc được 200.000 ký tự. Ví dụ dưới dùng ID minh họa, cần thay bằng giá trị của cửa hàng đang mở.

```json
{"release_id":"REL-EXAMPLE","contract_id":"CTR-0125","title":"Hướng dẫn tra soát","source_kind":"private_contract","format":"text","content":"CTR-0125. Hiệu lực từ 01/01/2026. Chứng từ: mã đơn, vận đơn.","allow_remote":false}
```

Trong yêu cầu thủ công, `allow_remote=true` chỉ cho phép kiểm tra phần thủ tục nội bộ sau khi lọc. `remote_available` phản ánh cấu hình kiểm tra của API thủ công. [Điều kiện kiểm tra](prompt-engineering.md#kiểm-tra-điều-khoản-nội-bộ) tách biệt với sự đồng ý chia sẻ dữ liệu ngân hàng ở C11.

**Tra cứu trang công khai.** Chỉ gửi `release_id, contract_id, external_id`. Ví dụ `{"release_id":"REL-EXAMPLE","contract_id":"CTR-0125","external_id":"ghn-terms"}` khi hợp đồng thuộc GHN. Máy chủ đối chiếu mã trang với đúng đối tác trong [danh mục GHN và GHTK](../../src/backend/policy_agent/external.py#L10), không nhận URL tùy ý. Trình đọc nhận HTML HTTPS trả 200, tối đa 2.000.000 byte, lưu đệm 5 phút. [Kiểm tra định kỳ](../../src/backend/api/policy_monitor.py#L123) mặc định tắt. Đặt `FINORA_POLICY_REFRESH_HOURS` dương để kiểm lại các trang đã đăng ký, chu kỳ tối thiểu một giờ. Nguồn công khai chỉ để tham khảo.

**Đọc kết quả.** Mỗi nguồn có `id, title, version, source_kind, contract_id, provider_code, sha256, original_available, url, added_at, pages, ocr_pages, warnings[], clauses[]`. Mỗi điều khoản có `id, code, reference, page, excerpt, method, confidence, terms, financial_terms, status, reasons[], warnings[], decision, can_review`. `method` là `native` hoặc `ocr`. `confidence` là điểm nhận dạng từ 0 đến 1 hoặc `null`. Kết quả kiểm tra thủ tục nằm trong `decision`. [Bộ đọc](../../src/backend/policy_agent/library.py#L125) xét tối đa 40 đoạn, mỗi đoạn tối đa 1.600 ký tự. Xem cảnh báo về phần bị bỏ qua và kiểm lại bản gốc.

[Đọc PDF](../../src/backend/policy_catalog/pdf_reader.py#L131) theo từng trang, tối đa 50 trang không mã hóa, tối đa 10 trang cần OCR. Tesseract tiếng Việt chạy cục bộ khi đã cài thư viện và `vie.traineddata`. Nếu thiếu OCR, trang cần nhận dạng có cảnh báo. Với PDF hợp lệ tải từ tủ hồ sơ, nếu chưa đọc được điều khoản nào thì vẫn lưu bản gốc, trả `clauses=[]` kèm cảnh báo. Trích dẫn OCR không được xác minh tự động.

Lỗi thường gặp gồm 400 `invalid_input`, `no_readable_text` hoặc `no_clauses` khi nhập thủ công, 403 `forbidden`, 404 `not_found`, 409 `stale_version`, 413 khi thân JSON vượt giới hạn, 502 `source_unavailable` khi không đọc được trang chính thức và 503 `unavailable` khi bộ đọc đang bận. Khi phiên bản cũ, tải lại nguồn và bản chốt. Với `original_mismatch`, ngừng dùng bản gốc và kiểm tra tệp lưu.

### Hợp đồng và phụ lục trong hồ sơ

Khi một hồ sơ có nhiều nguyên nhân, mỗi nhánh trong `resolution_paths[]` giữ hướng dẫn, hạn và nguồn riêng. Các mục về quyền, hạn và quy trình trong `claims[]` có thêm `path_code` để hiển thị cạnh đúng vấn đề. Nếu có nhiều nhánh nhận được phụ lục (`deadline_status` khác `not_applicable`), khi gửi phụ lục cần chọn một `path_code` hợp lệ. Bỏ trống hoặc chọn nhầm loại cho `penalty_basis` trả 400. Trích đoạn chỉ lưu để tham khảo giữ nguyên cấu trúc cũ.

**F** Kế toán hoặc chủ mở `GET K/policy` để đối chiếu hợp đồng, căn cứ và hướng xử lý. `policy_citations[]` dẫn tới đúng nguồn và điều khoản qua `source_id, clause_id, version, title, reference, code, status, source_kind, page, sha256`. `POST K/policy/explain` nhận `{}` và bổ sung diễn giải sau khi mã xác định các điều khoản cục bộ. Xác nhận đã rà nguồn chỉ ghi nhận kết quả đối chiếu. Điều kiện xử lý hoặc hạn mới vẫn cần trình và duyệt phụ lục riêng. Phí và lịch chuyển tiền trích ra chỉ để tham khảo.

**Bản nháp phụ lục.** Từ một trích dẫn nội bộ `reviewed` đúng mã vấn đề, người có quyền có thể [điền trước biểu mẫu](../../src/frontend/public/js/views/policy.js#L110). Giao diện kiểm lại quyền, phiên bản và mã băm, chép tên tài liệu, vị trí, trích đoạn và các trường nghiệp vụ được phép. Người lập vẫn phải đối chiếu bản gốc, đánh dấu xác nhận và chủ động gửi. Bản nháp này theo luồng nhập tay. Chỉ luồng trích xuất theo hồ sơ dưới đây mới cung cấp `origin` có dấu xác thực của máy chủ.

Với `PAYOUT_NETTING`, [Policy](../../src/backend/policy_catalog/paths.py#L90) trả `resolution_paths[].decision`. Trong ORD-00655, `allowed_actions` chỉ có `request_evidence`. `excluded_actions` loại `dispute_penalty` vì `verify_penalty_basis` và `verify_penalty_deadline`. Hạn khiếu nại là `null`. Trường `checklist` nêu bằng chứng cần xin. Các truy vấn nội bộ của Điều tra và Thu hồi dùng cùng logic cục bộ, không tạo thêm API HTTP.

| Thao tác | Đầu vào, kết quả và giới hạn |
|---|---|
| `POST K/policy/extract` | Gửi `release_id, source_kind, format, content` để [trích ứng viên cho hồ sơ](../../src/backend/policy_catalog/documents.py#L249). Cùng định dạng như thư viện, giới hạn 2 MiB sau giải mã. Trả `candidates[], skipped, sha256, warnings[]` cùng loại nguồn và định dạng. Bỏ qua trang OCR thiếu chữ, thiếu điểm hoặc điểm dưới 0,80. Thao tác này không lưu nguồn vào thư viện. |
| `POST K/policy/amendments` | Gửi `release_id, contract_id, document, reference, excerpt, effective_from` cùng ít nhất một điều kiện có căn cứ như `contact`, `evidence[]`, `penalty_basis` hoặc `deadline_event` kèm `deadline_days`. Khoảng hiệu lực phải bao gồm ngày giao dịch. Khi dùng trích đoạn hợp đồng riêng, gửi `origin` của đoạn và `source_verified=true`. Trả `amendment` ở trạng thái `pending`. |
| `POST K/policy/amendments` với `reference_only=true` | Gửi thêm `release_id, document, reference, excerpt, source_verified=true` và `origin` lấy từ `reference_origin` của trích đoạn hợp đồng riêng. Trả `reference`. Phí hoặc kỳ chuyển tiền trích ra chỉ để tham khảo, không tự thay phép tính. |
| `GET M/policy/amendments` | Đọc `amendments[]` gồm trạng thái, phạm vi ảnh hưởng và khả năng quyết định. |
| `POST M/policy/amendments/{id}/decision` | Chủ khác người lập gửi `version` và `decision` là `approve`, `reject` hoặc `retire`. Từ chối và ngừng áp dụng cần `note`. Trả `amendment` kèm phiên bản mới. |

Nhóm API này trả 400 khi trường hoặc điều khoản không hợp lệ, 403 khi không có quyền hoặc người lập tự duyệt, 404 khi thiếu hồ sơ và 409 khi phiên bản hay bản chốt không còn phù hợp. Xem [bộ kiểm tra phụ lục](../../src/backend/governance/agreements.py).

## C13 · Merchant Experience

### `GET /api/health`

**H** Phiên hợp lệ mới đọc được thông tin dịch vụ. Trả `status, service, database, engine_version`. Khi DB gián đoạn, API có thể trả HTTP 200 với `status=degraded`. Không có thông tin danh bạ hoặc lần nạp gần nhất. Thiếu phiên trả 401.

### `GET /api/principals`

**D** Cần phiên hợp lệ. Trả `accounts[]` với các trường giống `GET /api/session/accounts`. Không kèm danh sách cửa hàng. Thiếu phiên trả 401.

### `GET /api/account`

**D** Trả `account, stores, role, principal` cho người đang đăng nhập. `stores` chỉ chứa các cửa hàng đã nạp mà tài khoản được giao. Thiếu phiên trả 401.

### `GET /api/account/store-access` và `POST /api/account/store-access`

Chỉ chủ có phiên rõ danh tính trong bản demo. Tài khoản chủ và các cửa hàng đã đăng ký có sẵn. Chỉ liệt kê cửa hàng chủ thực sự sở hữu trong dữ liệu đã nạp và tài khoản kế toán trong danh sách demo. Người quản lý cửa hàng không được chia sẻ quyền.

- GET trả `{version, stores:[{id,name}], accountants:[{account_id,name,store_ids}]}`. Danh sách cửa hàng của từng kế toán được giới hạn theo chủ đang đăng nhập.
- POST thay đổi đúng một cặp. Ví dụ minh họa `{"account_id":"ACC-KHOA","store_id":"MCH-025","granted":true,"expected_version":12}`. Lấy số phiên thực tế từ GET gần nhất. Đặt `granted` thành false để thu hồi. Trả danh sách mới cùng cấu trúc với GET. Cập nhật liên kết, phiên và nhật ký cùng giao dịch. Không sửa chủ, không cấp vai trò khác và không hủy lịch sử đã duyệt.
- Thiếu phiên trả 401. Sai vai, tài khoản hoặc cửa hàng ngoài phạm vi trả 403. Sai kiểu hoặc thừa trường trả 400. Phiên danh sách đã thay đổi trả 409, cần đọc lại rồi xác nhận. Không tự gửi lại thay đổi.
- Kế toán mất quyền ở lần gọi tiếp theo dù cookie cũ còn hiệu lực. Khi mất cửa hàng cuối, tài khoản còn đăng nhập với `roles={}`, `role=null` và không có cửa hàng trong `GET /api/account`. Hệ thống không cấp lại quyền khi khởi động lại.

### `GET /api/merchants`

**D** Trả `merchants[]` giới hạn trong các cửa hàng đã nạp và người gọi được phép xem. Cùng phạm vi này áp dụng cho `merchants` và `directory` ở `GET M/view`. Thiếu phiên trả 401. Truy cập chi tiết cửa hàng ngoài phạm vi trả 403.

### `GET M/view`

Kiểm `stores[mid].orderFacts[key].refund_balance` để tra tiền còn nợ, tiền chờ và trần đề nghị mới. Với ORD-00373, đối chiếu lần thu thừa PAY-000369 với TXN-000363 trước khi ký.

**R** Trả dữ liệu hiển thị cho đúng cửa hàng được yêu cầu, gồm `schema, as_of, engine_version, source, merchants, directory, releases, stores, cases, flows, bills`. Chỉ liệt kê mã cửa hàng trong phạm vi được giao. Ngoài phạm vi trả 403, thiếu dữ liệu trả 404. Dùng `GET M/orders` để phân trang đơn hàng.
[DATA] `{"schema":"finora-ui/2","as_of":"2026-12-02"}`

### `GET M/profile`

[THIẾT KẾ] **R** · Hồ sơ merchant và thông tin liên hệ đã cập nhật.\
**Đầu vào:** —\
**Trả về:** `merchant_id, access, profile, contactUpdatedAt`. **Lỗi nghiệp vụ:** 404 merchant/view.\
[DATA] `{"access":"accountant","merchant_id":"MCH-018"}`

### `PUT M/contact`

[THIẾT KẾ] **OM** · Sửa liên hệ doanh nghiệp, không sửa giao dịch.\
**Đầu vào:** {contactEmail:str,address:str}; đúng hai trường, email hợp lệ, địa chỉ một dòng.\
**Trả về:** `merchant_id, access, profile, contactUpdatedAt`. **Lỗi nghiệp vụ:** 400 email/địa chỉ, 404 merchant.\
[DATA] `{"access":"owner","merchant_id":"MCH-018"}`

### `POST M/bank-credits/{statement_id}/source`

Chủ có tên xác nhận một dòng ghi Có chưa phân loại. Gửi `{release_id, expected_version, source}`. Phiên là số nguyên không âm. Nguồn nhận `owner_funding` hoặc `unidentified_credit`. Trả trực tiếp `{merchant_id, statement_id, release_id, version, source}`. Khi mất phản hồi, đọc lại đúng dòng và phiên trên dashboard. Sai dữ liệu trả 400, chưa đăng nhập 401, sai vai hoặc cửa hàng 403, dòng không tồn tại hoặc không cho sửa 404, bản cũ 409. Ghi nhớ theo cửa hàng và chứng từ. Không sửa số bán hàng hay dữ liệu nguồn.

### `GET /api/owner/dashboard`

`bank_credits.items[].batch` có thể là `null`. Khi liên kết có đủ căn cứ, trả `{batch_id, net_vnd, period_vnd, orders:[{order_id,amount_vnd}]}`. Khi chọn cả ghi Có và đơn thuộc lô, chỉ tính tổng ghi Có một lần. Đổi kỳ sẽ bỏ lựa chọn trước đó.

`bank_credits` tách `total_vnd, sales_credits_vnd, non_sales_vnd, unidentified_vnd, incomplete_stores` theo ngày vào tài khoản. Từng dòng trong `items[]` có `merchant_id, release_id, statement_id, day, amount_vnd, source, editable, version` và có thể có `confirmed_by, confirmed_at`. Chỉ hiện ô phân loại khi `editable=true`. Không trừ tổng này khỏi số phải nhận của đơn phát sinh trong cùng kỳ.

Mỗi kênh có `on_time:{numerator:int,denominator:int,basis:string}`, mẫu số gồm cả đơn đến hạn chưa về hoặc còn thiếu. `ageing:[{band,unit,amount_vnd,count}]` phân nhóm `0-5`, `6-20`, `>20` theo `business_days_after_grace`. Loại tiền đang về khỏi số còn mở.

[THIẾT KẾ] **O** · Tổng hợp theo cửa hàng, kỳ, tuần và kênh.\
**Đầu vào:** `merchant_id` tùy chọn, mặc định gồm tất cả cửa hàng sở hữu. `period` nhận `28d` (mặc định), `90d`, `7d`, `3d` hoặc `1d`, tính cả ngày chốt.

**Trả về** `stores, totals, channels, weekly, period, as_of, start, end, directory, previous, issues, approvals_count, recovered, discrepancies, position`. `directory` giữ danh sách cửa hàng sở hữu. Các số liệu chỉ bao gồm cửa hàng đang chọn. **Lỗi nghiệp vụ** 400 kỳ không hợp lệ, 403 ngoài phạm vi.

| Phạm vi | Ý nghĩa |
|---|---|
| Trong kỳ | `sales_vnd, due_vnd, within_vnd, overdue_vnd, refund_vnd` theo ngày đặt đơn. `overdue_vnd` gồm khoản thiếu cần kiểm tra, kể cả khấu trừ sai. `received_vnd` theo ngày ghi có, có thể gồm đơn cũ. Không cộng các số khác mốc ngày để suy ra tiền thiếu. |
| So kỳ trước | `previous` gồm `start, end, sales_vnd, received_vnd` của kỳ liền trước cùng độ dài, hoặc `null` nếu nguồn dữ liệu của bất kỳ cửa hàng nào chưa phủ đủ hai kỳ. |
| Chênh lệch trong kỳ | `discrepancies[]` gồm `channel, label, cause, title, partner, direction, order_count, amount_vnd`. Gộp các chênh lệch có chứng từ theo kênh, nguyên nhân, đối tác và chiều `shortfall/excess`. |
| Kết quả trong kỳ | `recovered` tách tiền tự về (`self_arrived_vnd`), tiền về sau xử lý (`after_intervention_vnd`) và giá trị mô phỏng (`simulated_vnd`), theo ngày hiệu lực hoặc mốc chốt của kết quả. |
| Đến ngày chốt | `issues[]` là cảnh báo kế toán đã báo chủ. `approvals_count` đếm hồ sơ chờ chính chủ đang xem ký. Hai trường này và `position` độc lập với `period`. |

**Khoản còn mở** · `position` chỉ tính nghĩa vụ có chứng từ đã xác minh, kể cả đơn cũ. Kết quả mô phỏng không giảm số còn mở. Để loại một nghĩa vụ qua kết quả xử lý cần có bằng chứng hoàn tất đúng release và khớp số tiền.

- Tổng và từng dòng `stores[]` theo `merchant_id` có `short_vnd, short_count, refund_vnd, refund_count, transit_vnd, transit_count`. Đếm đơn riêng theo từng loại. Tiền phải hoàn tính đủ số của khách, tách khỏi khoản thu thừa sau phí.
- `schedule[]` gồm `date, order_count, amount_vnd, stores[]` cho tiền trong hạn. Ngày dự kiến có thể đã qua trong thời gian ân hạn hoặc bằng `null` nếu chưa rõ. Mỗi dòng cửa hàng có `merchant_id, order_count, amount_vnd`.
- `groups[]` gồm `kind` (`short/refund`), `cause, title, order_count, amount_vnd, stores[]`. Dòng chi tiết có `merchant_id, partner, channel, status, deadline, assignee, proposal_id, proposal_version, payout_due, order_count, amount_vnd`. `deadline` là hạn xử lý hồ sơ. `payout_due` là hạn trả tiền gồm ân hạn cho COD chưa chuyển hoặc quyết toán trễ. Chỉ trả mã và phiên bản đề xuất khi đến lượt chủ ký.

[DATA] `{"period":"28d","stores":[{"id":"MCH-018","sales_vnd":3326000}],"totals":{"overdue_vnd":0},"position":{"short_count":7,"short_vnd":1853890,"transit_vnd":1511869}}`

### `GET /api/owner/approvals`

[THIẾT KẾ] **O** · `merchant_id` tùy chọn, mặc định mọi cửa hàng sở hữu. Chỉ lấy đề xuất cần hai người ký của release hiện tại, đã có đúng một lượt duyệt đồng ý từ người khác. **Lỗi nghiệp vụ** 403 ngoài phạm vi.

Trả `items[]` theo `priority_rank` tăng dần, sau đó đến hạn gần nhất và số tiền lớn nhất. Hạn chưa biết xếp sau hạn đã biết trong cùng mức ưu tiên.

- `merchant_id, store_name, case_key, proposal_id, proposal_version, title, priority_rank, customer_money, counterparty, deadline, deadline_review` xác định hồ sơ. `deadline_review=true` khi cần xem lại rủi ro hạn nhưng chưa có ngày cụ thể.
- `amount_vnd, amount_basis` là số tiền đề nghị duyệt và cơ sở tính. `excess_after_fees_vnd` chỉ có giá trị khi đề xuất hoàn tiền có đúng một khoản thu trùng sau phí đủ chứng cứ, còn lại là `null`.
- `reason, rationale, next_action, solution, source` giải thích đề xuất. `first` gồm `actor, name, at` của người duyệt đầu. `evidence_refs[{label,refs}]` liệt kê mã chứng từ nguồn. `evidence[{kind,ref,label,detail}]` với `kind=requirement` là danh sách yêu cầu kiểm tra.
- `first.refund_verification` chứa giao dịch gốc, số tiền, mã phiếu và phiên dữ liệu của chữ ký hoàn tiền. Nếu là hồ sơ hoàn tiền cũ thiếu phiếu hợp lệ, giá trị này là `null` và chủ cửa hàng chỉ có thể yêu cầu kế toán xem lại.

[DATA] `{"items":[]}`

### `POST M/owner-advice`

[THIẾT KẾ] **O** · Tư vấn theo bối cảnh toàn cửa hàng khi chủ yêu cầu. Gửi `expected_version` và `release_id` lấy từ `GET M/recommendations?view=owner`. Trường `brief` là văn bản tùy chọn, tối đa 4.000 ký tự. Có thể bỏ trống để agent tự xác định ưu tiên.

Trả `version, release_id, source, reason, plans[]`. Mỗi phương án có `title`, `body` dạng Markdown và có thể có `summary`. `filtered=true` cho biết đã lược bỏ nội dung khi kiểm tra. Khi không có tư vấn dùng được, trả `source=fallback`, `plans=[]` và mã lý do. Không ghi lựa chọn chiến lược. Nhật ký ghi nhận nguồn và số phương án, không ghi nội dung chủ nhập.

Lỗi 400 khi dữ liệu đầu vào không hợp lệ, 403 khi không có quyền chủ cửa hàng, 409 khi phiên bản hoặc dữ liệu đã đổi trong lúc phân tích.

### `GET M/owner-history`

[THIẾT KẾ] **O** · Tối đa 20 thay đổi gần nhất trong nhật ký kiểm soát của cửa hàng sở hữu. Mỗi mục gồm `title, actor, at`. **Lỗi nghiệp vụ:** 403 ngoài phạm vi sở hữu.

### `GET M/workspace`

[THIẾT KẾ] **F** · Danh sách hồ sơ kế toán, cảnh báo, trạng thái degraded.\
**Đầu vào:** —\
Trả `merchant_id, release_id, as_of, queue, alerts, degraded, ai_progress`. Khi bản chốt đã thay đổi, trả 409.
[DATA] `{"queue":[{"amount_at_stake_vnd":743510,"case_key":"ORD-00710","cause_status":"verified"}],"release_id":"REL-373bf71eb754ad0403c229c6"}`

### `GET K/export`

**F!** Người dùng phải có danh tính và quyền đối soát tại cửa hàng. Nút **Xuất hồ sơ** tạo bản sao nội bộ từ nội dung đã lưu, không ký, gửi hồ sơ hoặc thay đổi trạng thái.

Truyền mỗi tham số một lần. `release_id` lấy từ `GET M/workspace`. Từ `GET K/workspace`, lấy `status`, `version=proposal.version` (0 khi chưa có đề xuất) và `signatures=approvals.length`. Tham số `format` quy định nội dung trả về.

| `format` | Phản hồi JSON |
|---|---|
| `xlsx` | `filename` và `content` Base64 của bảng tính Excel |
| `print` | `html` là bản in độc lập. Chọn **In / Lưu PDF** trong giao diện |
| `partner` | ZIP Base64 trong `content` kèm `filename`. Dành cho tra soát COD, xin căn cứ phạt 0 đ hoặc phí thu vượt đã ký đủ, còn hiệu lực. Với phí, kiểm đúng nghĩa vụ, đối tác, hợp đồng và dòng phí theo đơn rồi mới trích. Các khoản phạt và dòng khác trong lô nằm ngoài yêu cầu này. Có `message.txt`, HTML, Excel và `evidence.json`. Loại chữ ký, sổ, ghi chú và lịch sử nội bộ. Không gửi ra ngoài. |
| `zip` | `filename` và `content` Base64 của gói có bảng tính, bản in HTML, biểu mẫu và các tệp JSON về chứng từ, đơn liên quan và lịch sử |

Máy chủ tự xác định các đơn liên quan. Hồ sơ có trạng thái duyệt, số tiền và phép đối chiếu theo từng bước, hạn, điều khoản, mục còn thiếu, chữ ký và lịch sử. Chỉ xuất các trường chứng từ cho phép, không đính kèm toàn bộ tệp nhập. Lỗi 400 khi tham số sai, 403 khi thiếu quyền, 404 khi không có hồ sơ và 409 khi phiên, trạng thái hoặc chữ ký đã thay đổi.

### `GET K/workspace`

`proposal.review_basis` lưu căn cứ của bản hiện tại. Với bản cũ đã có quyết định, mở `proposal_history[].review_basis` để xem điều khoản `terms[]`, ghi nhớ `knowledge[]` kèm mã và phiên bản, nguồn không truy được `missing[]` và cờ `legacy` cho bản thiếu dữ liệu lưu vết. Ghi nhớ phân biệt ngữ cảnh lúc lập, trích dẫn của đề xuất và trích dẫn điều tra. Không thế phiên bản mới vào hồ sơ lịch sử.

[THIẾT KẾ] **F** · Hồ sơ đối soát gồm trace, report, evidence, proposal, approvals và outcome.\
**Đầu vào:** —\
Trả `case, trace, report, human_disposition, knowledge, similar_cases, proposal, approvals, status, handoff, progress, outcome, evidence, degraded, ai_progress`. Thiếu hồ sơ trả 404. Bản chốt thay đổi trả 409.
[DATA] `{"report":{"case_key":"ORD-00047","merchant_id":"MCH-018","release_id":"REL-373bf71eb754ad0403c229c6"},"proposal":{"proposal_id":"RPL-eba784aaa17bc1822684d09d","case_key":"ORD-00047","version":1}}`


## C14 · Business Knowledge

### `GET M/knowledge`

[THIẾT KẾ] **F** · Lọc tri thức ở thời điểm chỉ định (mặc định thời điểm gọi).\
**Đầu vào:** ?as_of:ISO, status:active/pending/rejected/superseded/expired, tier:policy/observed/verified/hypothesis.\
**Trả về:** `items`. **Lỗi nghiệp vụ:** 400 bộ lọc/thời điểm.\
[DATA] `{"items":[{"item_id":"KNW-05b9703aaa112a63d88f160d","merchant_id":"MCH-018","status":"active"}]}`

### `POST M/knowledge/{item_id}/{decision}`

**T** · confirm/reject xét mục đang chờ. revise sửa mục, withdraw rút mục và giữ lịch sử.\
**Đầu vào** gồm `version:int ≥1`. revise cần `edits:object`. reject có thể kèm `reason:string`.\
**Đầu ra** gồm `item`. Sai body 400, sai quyền theo chủ đề 403, không có mục 404, trạng thái hoặc phiên bản cũ 409.\
[DATA] `{"item":{"item_id":"KNW-a8ed0ebc2629a73ffb012c7f","merchant_id":"MCH-018","tier":"verified"}}`

### `POST M/knowledge/notes`

[THIẾT KẾ] **T** · Lưu ghi chú có người xác nhận, không phải chứng cứ giao dịch.\
**Đầu vào:** {subject:object,statement:str 1–4000,source_refs?:str[] ≤100,valid_to?:ISO tương lai}.\
**Trả về:** `item`. **Lỗi nghiệp vụ:** 400 input/hạn, 403 sai thẩm quyền subject.\
[DATA] `{"item":{"item_id":"KNW-4789a9f1c37de1c22a957c36","merchant_id":"MCH-018","tier":"verified"}}`

### `GET M/alerts`

[THIẾT KẾ] **R** · Kế toán thấy cảnh báo; chủ chỉ thấy cảnh báo đã chuyển lên hoặc `major_incident` liên quan đến tiền khách. Manager nhận danh sách rỗng.\
**Đầu vào:** `?as_of:ISO` (tùy chọn).\
**Trả về:** `alerts`. **Lỗi nghiệp vụ:** 400 as_of.\
[DATA] `{"alerts":[]}`

### `POST M/alerts/{alert_id}/escalate`

[THIẾT KẾ] **A** · Chuyển cảnh báo đang hoạt động cho chủ.\
**Đầu vào:** {}\
**Trả về:** `alert`. **Lỗi nghiệp vụ:** 404 alert không hoạt động, 403 sai vai.\
[DATA] `{"alert":{"merchant_id":"MCH-011","type":"major_incident"}}`

### `GET K/similar`

[THIẾT KẾ] **R** · Gợi ý hồ sơ tương tự trong cùng merchant; không thay chứng cứ.\
**Đầu vào:** ?as_of:ISO, k:int 1–50 (mặc định theo C12).\
**Trả về:** `similar_cases`. **Lỗi nghiệp vụ:** 400 k/as_of.\
[DATA] `{"similar_cases":[]}`

### `GET M/business-profile`

[THIẾT KẾ] **R** · Hồ sơ tri thức tại thời điểm đọc.\
**Đầu vào:** ?as_of:ISO\
**Trả về:** `profile`. **Lỗi nghiệp vụ:** 400 as_of.\
[DATA] `{"profile":{"as_of":"2026-12-02T23:59:59+07:00","merchant_id":"MCH-018","version":1}}`

### Chi tiết object nhận từ người dùng

[THIẾT KẾ] `answers` cần ít nhất một cập nhật cho kênh hiện có. Gửi giá trị của lựa chọn, không gửi chỉ số hiển thị.

- `allow_process_changes, allow_provider_change, allow_new_channel, allow_drop, replacement_confirmed` nhận boolean.
- `goal` nhận `continuity, reconciliation, lower_fees, faster_receipts, broader_acceptance, simplify` hoặc `null` để bỏ ưu tiên riêng.
- `rejected_decisions` là mảng gồm các giá trị thuộc `keep, change_provider, add, drop, process_change`. Khi lưu chiến lược, chỉ gửi quyết định còn trong `options` của **kênh đó**. Bối cảnh và chiến lược dùng chung phiên bản. Quyền dữ liệu có phiên bản riêng theo mục đích, ban đầu là 0.

[THIẾT KẾ] `subject` tri thức phải có ít nhất một giá trị có nghĩa: các khóa `channel`, `partner`, `code`, `fee_type`, `account`, `step`, `method`, `rail`, `topic`, `category` nhận chuỗi tham chiếu có cấu trúc hoặc null. Tri thức xác nhận chỉ là ngữ cảnh, không thay chứng từ C02.

## Các luồng bổ sung trên web

Các lệnh dưới đây dùng danh tính hiện tại và phạm vi cửa hàng trong URL. Mã và ngày là chuỗi, version và số phút là số nguyên. Các cờ xác nhận là boolean. Nguồn nhập, đọc phân công, đọc và so thử nghiệm yêu cầu quyền investigate. Ghi thử nghiệm và thời gian cần quyền select_strategy. Sai quyền trả 403. Lỗi kiểm dữ liệu nhập có thể trả JSON với can_apply=false và errors ngay cả khi HTTP thành công. Quá giới hạn tải trả 413. Lấy lại dữ liệu khi nhận HTTP 409. Đề xuất và kết quả AI không thay thế xác nhận của người dùng.

| Đường dẫn | Dữ liệu, tác dụng và giới hạn |
|---|---|
| `GET M/ai-progress` | Quyền investigate, không body. Trả `published, pending, pending_seconds, projection_pending_count, review:{passed,held}` cùng thống kê tác vụ theo cửa hàng. Kiểm duyệt từng đề xuất vẫn phụ thuộc đúng phiên. 403 sai quyền, 404 thiếu bản. |
| `POST M/receipts/preview` | Quyền investigate. `{release_id:string,csv:string}` → preview_id, can_apply, duplicate, changes, rows. Dòng thiếu hoặc sai liên kết giao dịch có `unlinked=true` và `verify_charges[]` để kiểm tra. Dừng khi `can_apply=false` kể cả ở HTTP 200. 400 yêu cầu sai, 413 quá lớn. |
| `POST M/receipts/apply` | Cùng dữ liệu, thêm `preview_id:string,confirm:true` → `applied, duplicate, release_id, projection_pending`. Khi mất phản hồi, gửi lại nguyên lệnh để khôi phục hồ sơ và sự kiện. Chỉ coi là xong khi `projection_pending=false`. 409 khi bản cũ. Ghi chứng từ, không hoàn tiền. |
| `GET K/note` | Quyền investigate. Không body. Trả ghi chú theo hồ sơ và nguồn, có thể trống. 404 khi thiếu hồ sơ. |
| `POST K/revise` | Quyền propose. `{version:int,message:string}` → proposal phiên bản mới cần kiểm lại. 400 sai trường, 404 thiếu hồ sơ, 409 sai phiên bản. |
| `GET M/source-import/catalog` | Danh sách tám nguồn cùng trường bắt buộc, kiểu và tên hiển thị. |
| `POST M/source-import/inspect` | Nhập thủ công. `file` gồm `source, data` (Base64), có thể thêm `sheet`. `suggest=true` yêu cầu đề xuất thêm cột qua AI. Trả tiêu đề, cách ghép, ngày chốt đầy đủ và cảnh báo. |
| `POST M/source-import/preview` | Nhập thủ công. `release_id, cutoff, files`. Mỗi tệp có thêm `mapping` từ tên trường sang chỉ số cột bắt đầu từ 0. Các xác nhận tùy từng tệp gồm `correction, bind_shop, complete, empty_period`. Đọc `errors` và `can_apply` trước khi cho phép ghi. |
| `POST M/source-import/apply` | Nhập thủ công. Body giống lúc xem trước, thêm `confirm=true, preview_id`. Kiểm tra danh tính, phiên bản, nội dung và tác động trước khi công bố. Thử lại cùng yêu cầu không cộng tiền lần hai. |
| `GET M/workspace?work=1` và `GET M/assignments/{key}` | Đọc phân công và lịch sử cho hồ sơ hoặc ca `shift`. Khi `work=1`, kế toán nhận `work.recipients[]` chỉ gồm `account_id` và `name` của kế toán cùng cửa hàng. Kiểm lại quyền người nhận khi lưu. |
| `POST M/assignments` | Kế toán gửi `release_id, version, recipient, note, case_key`. Với hồ sơ gửi thêm `case_version, due`. Với ca gửi `start, end, basis, group`. Người nhận phải là kế toán của cùng cửa hàng. Trả `merchant_id, release_id, as_of, case_key, note, actor, author_name, recipient, recipient_name, at, version` và các trường kỳ hoặc `due, case_version`. Dùng `version` cho lần phân công tiếp, `case_version` cho trạng thái hồ sơ. |
| `GET/POST M/work-preferences` | Theo tài khoản và cửa hàng. Ghi bằng `version` cùng `reading` cho kế toán hoặc `alert_vnd` cho chủ. Giá trị `null` tắt ngưỡng. Trả trực tiếp `merchant_id, account_id, role, version` và `reading` hoặc `alert_vnd`. Ghi `reading=guided` ở phiên 1 trả phiên 2, gửi lại phiên 1 trả 409. Đọc GET trước khi thử lại. Sai kiểu trả 400. |
| `GET M/strategy/trials` và `POST M/strategy/trials/compare` | Đọc kết quả, hoặc tính thử theo `release_id, channel, method, days, start`. Hai kỳ cùng độ dài 14 hoặc 28 ngày. Khi có cập nhật tự động, `trials[].monitoring` có `source_refs, measured_on, release_id`. |
| `POST M/strategy/trials` | Chủ xác nhận `release_id, version, action, channel, confirmed`. Khi bắt đầu gửi thêm `method, start, days, selection_version`. Hỗ trợ `start, pause, continue, stop`. Trả `merchant_id, release_id, as_of, options, trials`. Tìm `version` ở đúng kênh trong `trials`, tách khỏi `options[].selection_version`. |
| `POST M/strategy/trials/time` | Chủ ghi `release_id, version, channel, confirmed, minutes`. Khai số phút cho kỳ đã qua bằng `before` hoặc `after`. Trả `merchant_id, release_id, as_of, options, trials` như khi ghi thử nghiệm. Khi mất phản hồi hoặc 409, đọc lại `GET M/strategy/trials` và kiểm phút, trạng thái, phiên đúng kênh trước khi ghi. |

## C09 · Database service nội bộ

[Máy khách](../../src/backend/api/db_client.py) gọi [dịch vụ dữ liệu](../../src/database/server.py) để đọc và ghi [kho SQLite](../../src/database/store.py). Tất cả đường dẫn kể cả `/health` cần `Authorization: Bearer <token nội bộ>`. Khi ghi `/artifacts/…` hoặc `/publications/…`, `X-Finora-Merchant` phải khớp cửa hàng trong đường dẫn. Launcher cấp token nội bộ. Trình duyệt không gọi dịch vụ này. Mã lỗi gồm 400 dữ liệu sai, 401 token sai, 403 sai phạm vi hoặc quyền ghi, 404 thiếu bản ghi, 405 sai phương thức, 409 xung đột phiên bản và 413 quá cỡ.

| Method · path | Tham số ngoài path | Kết quả / mục đích |
|---|---|---|
| GET `/health` | — | `status, service` |
| GET `/active/{mid}` | — | `merchant_id, release_id, revision, snapshot_digest, snapshot_version, has_receipts` |
| POST `/publications/{mid}` | `expected, snapshot, release, view` và `receipt` nếu có | Đối chiếu `expected` với bản hiện hành rồi ghi gói dữ liệu và màn hình cùng giao dịch. Trả `merchant_id, snapshot_version, created`. |
| PUT / GET `/snapshots/{mid}` | PUT `snapshot_digest,semantic_digest,payload`; GET `?payload=1` để có nội dung | Biên nhận tạo/tái dùng; đọc snapshot đã commit |
| PUT / GET `/releases/{release_id}` | PUT `merchant_id,run_mode,may_activate:bool,as_of,snapshot_digest,payload` | Biên nhận; đọc release theo ID |
| PUT / GET `/views/{mid}`; GET `/views` | PUT `release_id,snapshot_digest,engine_version,payload` | Biên nhận; một view có payload; danh sách `{views:[…]}` |
| GET / POST `/accounts/{owner_id}/store-access` | Tham số lặp `accountant` theo danh sách cho phép. POST kèm dữ liệu cấp hoặc thu quyền và header phạm vi trùng `store_id` | Phiên, mã cửa hàng thuộc chủ, các kế toán và phân công |
| PUT / GET `/accounts/{account_id}` | PUT `name,email,merchants:[{merchant_id,access}]` | Tài khoản và membership |
| PUT / GET `/contacts/{mid}` | PUT `contact_email,address` | Liên hệ doanh nghiệp |
| PUT / GET `/artifacts/{mid}/{zone}/{kind}/{key}` | PUT `author,payload,expected_version?:int,active_guard?:object`; GET `?version=int` | Biên nhận version; đọc bản active hoặc đúng version |
| GET `/artifacts` | `merchant_id,zone,kind` bắt buộc; `prefix?` hoặc `key?` | `{artifacts:[…]}`; có key thì trả lịch sử |
| POST `/audit`; GET `/audit/{mid}` | POST `merchant_id,actor,action,subject_ref,detail`; GET `?subject_ref` | Append biên nhận; đọc `{audit:[…]}` |
| POST / GET `/outbox` | POST `merchant_id,event,subject_refs:str[],attributes`; GET `merchant_id,event?` | Append biên nhận; đọc `{events:[…]}` |


## Giao việc trên khuyến nghị

API giao việc vẫn được hỗ trợ riêng. Màn Cải tiến vận hành đã bỏ thao tác này. Chủ gửi `POST M/recommendations/assign` với `task_id, expected_version, release_id, recipient, due, version`. Hạn dạng YYYY-MM-DD, từ ngày chốt trở đi. Dùng phiên chiến lược và phiên công việc đang xem. Bản cũ trả 409. Người nhận thấy việc trong `GET M/workspace?work=1` ở `work.improvements`. Biểu phí tham khảo `public_terms` chỉ có ở phép so phù hợp và không dùng làm báo giá của cửa hàng.
