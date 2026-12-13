# Finora · Đối soát doanh thu cho merchant

[BTC] Hack4Biz S1, Vòng 2, Chủ đề 2 của VPBank: **AI Merchant Revenue Assurance**. [THIẾT KẾ] Finora giúp kế toán trả lời: tiền nào còn thiếu, ai phải trả, đã đến lúc tra soát chưa? Chủ doanh nghiệp xem dòng tiền theo cửa hàng, duyệt hồ sơ và chọn phương án thu tiền. Code xác lập số tiền; AI giải thích và đề xuất; người có tên quyết định.

**Hồ sơ kỹ thuật:** [màn hình và wireframe](docs/submission/ui/README.md) · [đặc tả API](docs/submission/api-spec.md) · sơ đồ [điều tra](docs/submission/diagrams/sequence-investigation.svg), [thu hồi](docs/submission/diagrams/sequence-recovery.svg), [quyết định kênh](docs/submission/diagrams/sequence-owner.svg) · [đề bài](docs/competition/H4B%20S1_Round%202_Topic%202_Case.md).

## Chạy demo

[THIẾT KẾ] Từ root cần Python ≥3.11 (`pyproject.toml`), Node trên `PATH` và gói BTC đã giải nén tại `H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/` (chỉ đọc; có thể đổi `FINORA_DATASET`). Runtime backend chỉ cần thư viện chuẩn. [DATA] Kiểm ngày 13/12/2026: `python -V` → 3.13.12; `node -v` → v24.15.0.

```bash
# Git Bash: chạy không cần khóa hay kết nối đến mô hình
FINORA_AI_MODE=off python -B scripts/run_services.py
```

[THIẾT KẾ] Chờ `Finora ready`, mở `http://127.0.0.1:8080/`. `Ctrl+C` dừng cả ba dịch vụ. Lệnh chung: `python -B scripts/run_services.py`; thêm `--refresh` để tính lại. Frontend Node `:8080` phục vụ hai UI và proxy `/api/*` → backend Python `:8000` chạy workflow → database service Python `:8100` sở hữu SQLite (`var/finora.sqlite`). Frontend và backend không tự mở SQLite.

[THIẾT KẾ] Khóa cấu hình AI (chỉ tên): `AGENT_API_URL`, `AGENT_API_KEY`, `AGENT_MODEL`, `FINORA_AI_MODE`, `FINORA_AI_TIMEOUT` (giây/lượt agent). `live` gọi mô hình; `cached` dùng kết quả hợp lệ cùng khóa và **có thể gọi mô hình khi trượt cache**; `off` không gọi mô hình. Launcher mặc định `cached` nếu chưa đặt biến môi trường, nên đặt mode trong shell khi chạy. Lỗi mô hình/timeout có đường lui từ dữ kiện. Không đưa nội dung `.env` vào báo cáo hay log.

[THIẾT KẾ] Chọn vai trong UI hoặc gửi header `X-Finora-Principal`: `ACC-MAI` (kế toán), `ACC-LEHA` (chủ DN), `ACC-KHOA` (kế toán thứ hai, không mở được hộp duyệt chủ). `src/backend/api/demo-stores.txt` cấu hình MCH-018, MCH-011, MCH-025, MCH-003 và MCH-005; danh bạ demo không đồng nghĩa có quyền xử lý ở mọi merchant. Mở thẳng hồ sơ qua `/?shop=MCH-018&principal=ACC-MAI&case=ORD-00047&step=3#workspace`.

## Kiến trúc

[THIẾT KẾ] [Bản đồ component → source, zone và endpoint](docs/architecture/implementation-map.md) · [Tổng quan hệ thống](docs/finora-system-overview.md). Đây là ranh giới trách nhiệm, không phải 14 tiến trình triển khai.

| Component | Trách nhiệm trong MVP |
|---|---|
| C01 Data Integration | Chuẩn hóa bản ghi nguồn, giữ tham chiếu và độ bao phủ của snapshot. |
| C02 Financial Intelligence Engine | Đối soát theo hợp đồng và lịch; phát hành nghĩa vụ, số tiền, hạn, trace và baseline kênh. |
| C03 AI Verification | Điều tra trong phạm vi case, kiểm claim hoặc trả giải thích fallback. |
| C04 Human Verification | Ghi người xác nhận, bác hoặc sửa nhận định; lời khai không phải chứng từ. |
| C05 Recovery Agent | Từ nghĩa vụ, chuẩn bị phương án xử lý và bộ chứng từ hoặc đề nghị chờ. |
| C06 Resolution Lifecycle | Gắn phiên bản đề xuất vào case, theo dõi bàn giao, tiến độ và chứng cứ kết quả. |
| C07 Optimization Agent | Đề xuất giữ/đổi kênh hoặc đổi quy trình theo mục tiêu của chủ. |
| C08 Strategy & Simulation | So sánh baseline, kịch bản và lựa chọn VPBank có điều kiện. |
| C09 Shared Financial & Merchant State | Lưu snapshot, release, artifact có version, audit và outbox qua HTTP nội bộ. |
| C10 Workflow Orchestrator | Điều phối theo merchant, xử lý sự kiện và replay riêng cho demo. |
| C11 Trust & Governance | Kiểm quyền, claim, chữ ký độc lập, phiên bản và consent theo mục đích. |
| C12 Policy & Capability Catalog | Cấp hợp đồng có hiệu lực, lịch, quy tắc và tập hành động được phép. |
| C13 Merchant Experience | Chiếu dữ liệu thành bàn đối soát kế toán và màn đa cửa hàng của chủ DN. |
| C14 Business Knowledge | Lưu tri thức có nguồn và cảnh báo; giả thuyết cần người xác nhận. |

## Testing

**Chạy test** [THIẾT KẾ]: nếu thiếu pytest, cài `python -m pip install "pytest>=8"`. Từ root chạy `python -m pytest -q` và `node tests/frontend/run.mjs`. Test LLM live là opt-in, không cần cho các ca dưới đây.

**Tái hiện số liệu** [DATA] · Lần kiểm 13/12/2026 dùng DB mới, AI `off`, cutoff `2026-12-02T23:59:59+07:00`. Trong PowerShell tại root, dùng các cổng riêng nếu đang rảnh:

```powershell
$tmp = New-Item -ItemType Directory (Join-Path $env:TEMP ("finora-" + [guid]::NewGuid()))
$env:FINORA_DB_PATH = Join-Path $tmp.FullName 'finora.sqlite'
$env:FINORA_DB_PORT='58100'; $env:FINORA_API_PORT='58000'; $env:FINORA_WEB_PORT='58080'
$env:FINORA_AI_MODE='off'; python -B scripts/run_services.py
```

Trong PowerShell thứ hai, cùng thư mục repo, dùng các lệnh đọc sau. `CaseData` chỉ chọn trường nghiệp vụ, không in payload người mua. Chạy `Kenh` trước khi đổi context hay chọn chiến lược.

```powershell
function Api($path,$actor='ACC-MAI') {
  Invoke-RestMethod ("http://127.0.0.1:58000/api/"+$path) -Headers @{'X-Finora-Principal'=$actor}
}
function CaseData($mid,$ord) {
  $d=Api "merchants/$mid/cases/$ord/workspace"; $o=Api "merchants/$mid/orders?q=$ord"
  $o.rows | Select-Object id,contractual_net_vnd,expected_payout_date,received | ConvertTo-Json
  $d.trace | Select-Object step,expected_vnd,actual_vnd,status,source_refs | ConvertTo-Json -Depth 4
  $d.case | Select-Object primary_code,money_state,amount_at_stake_vnd,partner | ConvertTo-Json
  $d.proposal | Select-Object action_code,recheck_on,approval_requirement | ConvertTo-Json -Depth 4; $d.report.source
}
function TongQuan($mid) { (Api "owner/dashboard?merchant_id=$mid&period=28d" 'ACC-LEHA').totals }
function Kenh($mid) { (Api "merchants/$mid/recommendations?view=owner" 'ACC-LEHA').items |
  Select-Object channel,decision,source,@{n='VPBank';e={$_.vpbank.product}} }
```

### Bốn tình huống nghiệm thu

[BTC] Ba đơn đầu theo §7; nhóm chọn ca thứ tư để phân biệt khoản bị sàn khấu trừ với một khoản COD chưa chuyển. [DATA] Đây là kết quả trên snapshot, không phải thanh toán sau demo. Cả bốn báo cáo trả `source=fallback` khi AI tắt. [THIẾT KẾ] Khi bật AI, C03 giải thích bằng claim dẫn nguồn; C11 kiểm lại. Mã `DX-*` nằm trong `src/backend/financial_intelligence/diagnosis.py`; C02, không phải AI, quyết định nghĩa vụ.

| Lệnh kiểm [DATA] | Chứng từ → phép đối soát → kết luận | Quyết định của con người [THIẾT KẾ] |
|---|---|---|
| `CaseData MCH-018 ORD-00047` | `PAY-000045`, `SHP-000003`: J&T đã thu 436.000 đ, phí hợp đồng 17.540 đ, net **418.460 đ**, dự kiến trả 14/09/2026. Đã qua hạn và ân hạn, không có remittance/payout; ngân hàng nhận 0 đ. `DX-COD-01` → `COD_NOT_REMITTED`. | Kế toán kiểm vận đơn rồi duyệt `claim_cod` để tra soát J&T. Cần một chữ ký; số tiền đòi không phải tiền đã thu hồi. |
| `CaseData MCH-011 ORD-00373` | Một đơn 931.000 đ, hai capture `PAY-000368`, `PAY-000369` tổng 1.862.000 đ. Hai lần net 922.807 đ = 1.845.614 đ; trace có `STL-00203-001`…`004`, `BNK-000512`. Khớp tổng payout **không** loại trừ thu trùng. `DX-DUP-01` nhận diện capture thành công khác mã giao dịch; phải hoàn **gross 931.000 đ**, không phải net. Không có dòng refund cho đơn¹. | Ưu tiên tiền khách. `refund_customer`: kế toán kiểm, chủ duyệt bước hai **vì đổi sổ**, dù tiền dưới ngưỡng. Finora không tự hoàn hay hạch toán. |
| `CaseData MCH-018 ORD-02186` | `PAY-002183`, `SHP-000136`: 134.000 − 13.010 = **120.990 đ** đang về. Ngày dự kiến 02/12/2026, còn trong SLA + grace ở cutoff. `DX-TRANSIT-01` → `IN_TRANSIT`; remittance/bank là `pending`, không phải mất tiền. | **Không làm gì, chờ** (`wait_and_recheck`): kế toán theo dõi ngày 04/12/2026; không claim, không duyệt, không tính 120.990 đ là thất thoát. |
| `CaseData MCH-011 ORD-00655` | Shopee: net theo hợp đồng **146.100 đ**, thực nhận **131.100 đ** (`BNK-000518`). Sổ cũng ghi 131.100 đ: chỉ khớp sổ với ngân hàng sẽ bỏ sót khoản phạt. Trong `STL-00513-001`…`006`, dòng `006` trừ **15.000 đ** vì giao trễ. Đơn ghi giao lúc 10:31:44, trước giờ hứa 10:51:44 cùng ngày 25/09/2026 (+07:00). `DX-NET-01` → `PAYOUT_NETTING`: khoản phạt không phù hợp với giờ giao². | `dispute_penalty` **15.000 đ**: kế toán kiểm sáu dòng quyết toán và mốc giao, một người có tên duyệt rồi bàn giao khiếu nại (mô phỏng). Dữ liệu không có hạn khiếu nại của sàn nên `deadline_basis=review`: đề xuất ghi hạn chưa xác minh, cần xác nhận với sàn và gửi sớm; hạn đã biết mà đã qua thì không đề xuất. Khác ca chờ trong SLA: ở đây chênh lệch đã có chứng cứ. |

¹ [DATA] Kiểm độc lập chỉ in số dòng: `@(Import-Csv 'H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/data/refunds.csv' | Where-Object order_id -eq ORD-00373).Count` → `0`.

² [DATA] Kiểm chứng từ gốc và lập lại đề xuất (PowerShell). Chỉ chọn trường cần đối chiếu, không xuất dữ liệu người mua:

```powershell
$data = 'H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/data'
Import-Csv "$data/sales_orders.csv" | Where-Object order_id -eq 'ORD-00655' | Select-Object order_id,promise_deliver_by,delivered_at
Import-Csv "$data/settlement_lines.csv" | Where-Object line_id -like 'STL-00513-*' | Select-Object line_id,line_type,amount_vnd
$url = 'http://127.0.0.1:58000/api/merchants/MCH-011/cases/ORD-00655/propose'
(Invoke-RestMethod $url -Method Post -ContentType 'application/json' -Body '{}' -Headers @{'X-Finora-Principal'='ACC-MAI'}).proposal | Select-Object action_code,approval_requirement | ConvertTo-Json
```

### Hai góc nhìn chủ doanh nghiệp

[DATA] Cùng kỳ 28 ngày **05/11–02/12/2026**, lọc từng merchant. Doanh số khác tiền phải về do phí và lịch chi trả; **quá hạn trong kỳ** không phải toàn bộ hồ sơ lịch sử. Vì vậy cột quá hạn có thể bằng 0 dù hồ sơ COD tháng 9 còn mở. `fee_bps` là điểm cơ bản (100 bps = 1%).

| Lệnh kiểm | Doanh số | Phải về | Đã về | Còn trong hạn | Quá hạn | Phí hiệu dụng |
|---|---:|---:|---:|---:|---:|---:|
| `TongQuan MCH-018` | 3.326.000 đ | 3.391.067 đ | 1.802.268 đ | 1.511.869 đ | 0 đ | 235 bps |
| `TongQuan MCH-011` | 21.090.000 đ | 19.854.021 đ | 16.239.675 đ | 3.614.346 đ | 0 đ | 171 bps |

| Lệnh kiểm [DATA] | Đề xuất trên baseline · đối chiếu VPBank |
|---|---|
| `Kenh MCH-018` | POS: **giữ** (`keep`), so với MerchantQR; WEB: **đổi quy trình** (`process_change`), so với EcomPay. |
| `Kenh MCH-011` | SHOPEE và TIKTOK: **giữ**, so với EcomPay chỉ cho doanh số độc lập khi merchant kiểm soát checkout; WEB: **giữ**, so với MerchantQR. |

[GIẢ THUYẾT] VPBank có thể phù hợp hơn **nếu** phục vụ được cùng nhóm khách, giữ được tham chiếu để khớp đơn, và phí toàn phần, thời gian tiền về, công tích hợp thực đo phù hợp hơn với ưu tiên của chủ. [BTC] Snapshot sản phẩm không phải báo giá hay SLA; không dùng phí sandbox thay giá VPBank. [THIẾT KẾ] Chọn phương án không mở dịch vụ; chia sẻ doanh thu là quyết định consent riêng.

### Biên an toàn

| Kiểm tra | Kết quả và cách đối chứng |
|---|---|
| Sai version, trùng người [DATA] | Trên ORD-00373, `POST …/proposals/{id}/approve` với `version+1` → **409**; `ACC-MAI` gửi đúng version → **200**; cùng người ký lại khi còn chờ chữ ký thứ hai → **403**. `ACC-KHOA` gọi `GET /api/owner/approvals` → **403**. `ACC-LEHA` gửi `POST …/cases/ORD-00373/approvals/step-2` đúng id/version → **200**. [Body và điều kiện cụ thể](docs/submission/api-spec.md). |
| Bàn giao không sinh tiền [DATA] | Sau hai chữ ký, `POST …/handoff`, rồi `POST …/progress` với `partner_reported_paid`: chỉ ghi tiến độ. Gọi `POST /api/demo/post-cutoff` hai lần với `{"merchant_id":"MCH-011","case_key":"ORD-00373"}` → cùng outcome mô phỏng: `simulated=true`, `recovered_vnd=0`, `attribution=null`. |
| Rút consent [DATA] | `POST /api/merchants/MCH-018/consent` bằng owner với `purpose=financing_share`: grant ở `expected_version=0` → version 1; revoke ở 1 → version 2. GET lại có `revoked_at`; grant bằng version 0 cũ → **409**. `bank_service_offer` độc lập. |
| AI tắt hoặc timeout [DATA] | `CaseData MCH-018 ORD-00047` khi `off` → `fallback`; kiểm riêng `run_agent` bằng LLM thử ném `TimeoutError` → `source=fallback`, `trace.stop_reason=timeout`. Không đo độ trễ nhà cung cấp thật. |
| AI sửa tiền [DATA] | `python -m pytest -q tests/backend/investigation/test_validate_narrative.py -k engine_tampering`: cố thay số tiền COD bằng 1 đ → loại diễn giải sai; số tiền của engine giữ nguyên. |
| Che PII và cách ly [DATA] | `python -m pytest -q tests/backend/agents/test_runner.py -k buyer_pii` kiểm prompt đầu và prompt sau tool; `python -m pytest -q tests/backend/e2e/test_demo_workflow.py -k merchant_channels_and_scope` kiểm từ chối workspace ngoài membership. Đây là kiểm thử theo fixture, không phải bảo đảm cho mọi văn bản tự do. |

## Giả định và giới hạn

- [BTC] Dữ liệu là **sandbox tổng hợp**. Dùng hợp đồng có hiệu lực và lịch ở App. A; không ngoại suy tỷ lệ sai lệch thành tổn thất thực của merchant hay VPBank.
- [THIẾT KẾ] Khóa dữ liệu ở cutoff. Với COD, chỉ kết luận thiếu khi đủ coverage và đã qua hạn + grace. Danh sách demo chọn hồ sơ để trình diễn, không phải luật phân loại.
- [THIẾT KẾ] Không có SSO, Bank Console, kết nối đối tác thật, hoàn tự động, giải ngân hay tự triển khai chiến lược. Header demo tự khai và danh bạ chung không đủ để đưa hệ thống ra Internet.
- [THIẾT KẾ] C10 chạy trong tiến trình; chưa có scheduler sản xuất, transaction đa zone hay vòng tự biến disposition thành evidence để C02 tái tính. Replay có release riêng không kích hoạt. Không có chứng cứ thì không quy tiền về cho Finora.
