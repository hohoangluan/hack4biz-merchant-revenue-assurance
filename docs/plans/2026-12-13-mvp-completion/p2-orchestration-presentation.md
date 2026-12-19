# P2 — Orchestrator (C10) + Presentation API cho hai UI (C13 backend) + E2E

Đọc: `00-overview.md`, Result note của P0, P1a–P1d, `docs/components/c10-workflow-orchestrator.md`, `docs/components/c13-merchant-experience.md` (toàn bộ), overview §10 (bảng event), §15–§16, đề bài §6.4, §7. Code: toàn bộ `src/backend/`.

Phạm vi file: `src/backend/orchestrator/**`, `src/backend/presentation/**`, `src/backend/api/**` (pipeline, server, routes mới), `scripts/run_services.py`, `tests/backend/{orchestrator,presentation,e2e}/**`. Sửa module P1 chỉ khi tích hợp bắt buộc; ghi vào Result note.

## Việc

1. **Orchestrator** (`orchestrator/`): pipeline tuần tự sau mỗi release: C02 release → `knowledge.build_knowledge` → (case demo + case ưu tiên cao) `investigation.precompute` → `recovery.propose` → `resolution` tạo/cập nhật case → `prevention.recommend` → presentation. Bảng route event (overview §10): `InvestigationCompleted` → knowledge.submit_candidate (hypotheses), `HumanDispositionRecorded{save_as_knowledge}` → knowledge candidate, `CaseOutcomeRecorded` → knowledge observed, `GoalsOrConstraintsChanged` (owner trả lời câu hỏi Prevention & Improvement, ghi Z8) → prevention re-run, `StrategySelected` (Z7c, owner chọn) , `ConsentGranted/Revoked`. Drain outbox idempotent (retry không nhân đôi). Lỗi một khối (knowledge/AI) → luồng chính vẫn chạy, trạng thái `degraded` hiện trên UI.
2. **Kết thúc case khi demo** (overview §16, redirection §12.3): `scripts/simulate_post_cutoff.py` + endpoint `POST /api/demo/post-cutoff` (chỉ khi `FINORA_DEMO=1`): nạp chứng từ sau cut-off **có nhãn mô phỏng** qua C01 (evidence intake) cho case demo, chạy release mới, `resolution.evaluate_outcomes` → case resolved với quy kết đúng. Phản hồi đối tác mô phỏng không bao giờ là tiền về.
3. **Presentation — Không gian kế toán** (`presentation/accountant.py`): hàng đợi (cảnh báo trên đầu; case sắp xếp tiền khách → hạn → rủi ro → số tiền), chi tiết case 6 bước: (1) Chênh lệch (2) Truy vết (`case_trace`) (3) Điều tra (InvestigationReport, claims ủng hộ/mâu thuẫn, dữ liệu thiếu, `cause_status` engine + `human_disposition` song song) (4) Tri thức & case tương tự (5) Đề xuất & duyệt (proposal, approvals, yêu cầu duyệt) (6) Kết quả & cập nhật tri thức (outcome, quy kết, ghi tri thức). Trang tri thức (đã xác minh / chờ xác nhận / hết hiệu lực). Endpoint gộp: `GET /api/merchants/{mid}/workspace` (queue + alerts), `GET /api/merchants/{mid}/cases/{case_key}/workspace` (6 bước một lần).
4. **Presentation — Màn chủ doanh nghiệp đa cửa hàng** (`presentation/owner.py`): `GET /api/owner/dashboard?period=` cho principal owner: tổng mọi cửa hàng của account + từng cửa hàng: Phải nhận / Đã nhận / Đang trong hạn / Quá hạn – cần kiểm tra; "Phải hoàn khách" tách riêng, chỉ khi > 0; **doanh thu theo cửa hàng và theo kênh** (doanh thu bán hàng tách credit không phải bán hàng; doanh thu ≠ tiền thực nhận); xu hướng tuần (doanh thu, tiền về); phí hiệu dụng; vấn đề cần quan tâm (cảnh báo đã báo chủ, hồ sơ chờ chủ duyệt bước 2); thu hồi có bằng chứng trong kỳ (tách "tự về"/"về sau xử lý"; mô phỏng có nhãn). Không chi tiết từng đơn trên màn chính. `GET /api/owner/approvals` (hồ sơ chờ duyệt bước 2, có bằng chứng tóm tắt). `GET/POST /api/merchants/{mid}/consent` (C11 S04: điểm ghi consent trước khi dùng doanh thu đã xác minh cho tài chính/dịch vụ). `GET /api/merchants/{mid}/channels` (từ P1d) làm trang chi tiết "Kênh thu tiền". `POST /api/merchants/{mid}/context` (owner trả lời câu hỏi "Điều Finora không biết"), `POST .../strategy/select`.
5. **Giữ tương thích**: các endpoint cũ (`/view`, `/orders`, `/account`, `/profile`) vẫn chạy cho UI hiện tại tới khi P3 thay.
6. **PII**: mọi payload UI che dữ liệu người mua (tên → viết tắt, phone → `***1234`), log không có PII.
7. **E2E** (`tests/backend/e2e/`): in-process API với ScriptedLLM, 4 tình huống: ORD-00047 (MCH-018), ORD-00373 (MCH-011), ORD-02186 (MCH-018), tình huống 4 do P1a đề xuất. Mỗi tình huống: problem → records used → method → finding → proposed action → duyệt (1 hoặc 2 người theo quy tắc) → handoff mô phỏng → (post-cutoff mô phỏng) outcome. Thêm: merchant view + channel recommendation MCH-018/MCH-011 có VPBank alternative; truy cập chéo merchant 403; duyệt version cũ 409; replay không nhân đôi.
8. `scripts/run_services.py` khởi động đủ, seed account demo, precompute AI (mode `cached`; không key → fallback, UI hiển thị nguồn).

## Result note
Hoàn tất tích hợp P2 và kiểm tra trực tiếp ngày **13/12/2026** trên `8100/8000/8080`. Hai UI chỉ đọc API live trừ khi yêu cầu `?mock=1`. Bản đồ ranh giới, quyền author và các phần L2 chưa triển khai: [implementation map](../../architecture/implementation-map.md).

### Endpoint cuối cùng

`M = /api/merchants/{mid}`, `K = M/cases/{case_key}`. Ví dụ rút gọn; request dùng `X-Finora-Principal`. Chi tiết field xem [kế toán](ui-api-contract-accountant.md) và [chủ doanh nghiệp](ui-api-contract-owner.md).

| Endpoint | Ví dụ hoặc kết quả |
|---|---|
| `GET /api/health`, `/api/account`, `/api/principals`, `/api/merchants` | Health `{"status":"ok","merchants":40}`; account trả `stores` kèm `access`. |
| `GET M/view`, `M/orders`, `M/profile`; `PUT M/contact`; `POST /api/refresh` | Giữ hợp đồng cũ: bundle release, tìm đơn phân trang, profile, liên hệ và refresh. |
| `GET M/workspace`, `GET K/workspace` | Hàng đợi `{queue, alerts, degraded}`; dossier `{case, trace, report, human_disposition, knowledge, similar_cases, proposal, approvals, status, handoff, outcome, evidence}`. |
| `GET K/investigation`, `K/questions`, `K/trace`; `POST K/investigation/run`, `K/disposition` | `{report, disposition}`, `{questions}`, `{trace}`; disposition ví dụ `{"disposition":"confirmed","save_as_knowledge":true}`. |
| `GET M/knowledge`, `M/alerts`, `M/business-profile`, `K/similar` | Trả `{items}`, `{alerts}`, `{profile}`, `{similar_cases}`. |
| `POST M/knowledge/{id}/confirm`, `M/knowledge/{id}/reject`, `M/knowledge/notes`, `M/alerts/{id}/escalate` | Xác nhận/bác dùng `version`; lưu ghi chú và báo chủ theo quyền. |
| `GET M/queue`, `K`, `K/audit`; `POST K/propose` | `{queue}`, `{case}`, `{audit}`; `propose` body `{}`, trả `{proposal}` gắn version release. |
| `POST M/proposals/{id}/approve`, `M/proposals/{id}/reject` | `{"version":1,"note":""}` → `{approval:{step:1}}`; bác cần lý do. ACC-KHOA có thể duyệt độc lập qua endpoint chung khi đủ quyền. |
| `POST K/handoff`, `K/progress` | Bàn giao body `{}` → `{handoff:{simulated:true}}`; tiến độ dùng `status`, `note`, không kết toán. |
| `GET /api/owner/dashboard?period=28d`, `GET /api/owner/approvals` | Dashboard `totals, stores, weekly, channels, issues, recovered, approvals_count`; inbox `{items}`. Lọc bằng `merchant_id` tùy chọn. |
| `POST K/approvals/step-2` | `{"proposal_id":"RPL-…","proposal_version":1,"decision":"approve"}` → `{status:"approved",approval:{step:2}}`. |
| `GET M/channels`, `M/recommendations`; `POST M/recommendations/run` | `?view=owner` → `{channels}` và `{version,items}`; run body `{}` → `{recommendations}`. |
| `POST M/context`, `M/strategy/select` | `{"expected_version":1,"answers":{"POS":{"allow_process_changes":true}}}` hoặc `{expected_version,channel,decision}` → version mới. |
| `GET/POST M/consent` | POST `{"purpose":"financing_share","action":"grant","expected_version":0}` → `{version:1,record}`; GET `{purposes,history}`. |
| `POST /api/demo/post-cutoff` | `{"merchant_id":"MCH-011","case_key":"ORD-00373"}` → `{simulated:true,outcome:{simulated:true,recovered_vnd:0,attribution:null}}`; replay không nhân đôi. |

### Demo live và ảnh

Precompute `FINORA_AI_MODE=cached` với credential cấu hình sẵn; báo cáo điều tra v3. Nguồn đề xuất phản ánh bản đã commit, không suy từ nhãn điều tra.

| Merchant / case | Điều tra | Đề xuất | Màn hình |
|---|---|---|---|
| MCH-018 / ORD-00047 | `ai`, 6 claim | `fallback`, đòi COD | [Case](../../design/screens/live-ord-00047.png) · [Điều tra](../../design/screens/live-ord-00047-investigation.png) |
| MCH-011 / ORD-00373 | `ai`, 8 claim | `ai`, hoàn khách | [Case](../../design/screens/live-ord-00373.png) · [Điều tra](../../design/screens/live-ord-00373-investigation.png) |
| MCH-018 / ORD-02186 | `ai`, 6 claim | `ai`, không can thiệp khi còn trong hạn | [Case](../../design/screens/live-ord-02186.png) · [Điều tra](../../design/screens/live-ord-02186-investigation.png) |
| MCH-025 / ORD-00784 | `ai`, 7 claim | `fallback`, đòi COD | [Case](../../design/screens/live-demo-4.png) · [Điều tra](../../design/screens/live-demo-4-investigation.png) |

**Demo 4:** ORD-00784 (Nhà Thuốc Bình Minh) có COD quá hạn 131.825 đ, đối tác GHN. Chọn case này để minh họa cùng loại chênh lệch trên merchant khác mà không chuyển kết luận/tri thức của MCH-018 sang; hàng đợi MCH-025 đồng thời có cảnh báo tập trung kênh WEB, không suy cảnh báo đó là nguyên nhân của case.

- Cải tiến vận hành MCH-018: POS `ai` / MerchantQR, WEB `ai` / EcomPay. MCH-011: SHOPEE `ai` / EcomPay, TIKTOK `ai` / EcomPay, WEB `ai` / MerchantQR. Đây là phương án so sánh, chưa có báo giá. Ảnh [MCH-018](../../design/screens/live-channels-018.png) · [MCH-011](../../design/screens/live-channels-011.png).
- Headless Edge 1440×900: [Tri thức](../../design/screens/live-knowledge.png), [Dashboard](../../design/screens/live-owner-dashboard.png), [Hộp duyệt có hồ sơ](../../design/screens/live-owner-approvals.png), [Consent](../../design/screens/live-consent.png), [Kết quả mô phỏng](../../design/screens/live-simulated-outcome.png). `?shop=…&principal=ACC-MAI&case=…&step=3#workspace` mở trực tiếp bước Điều tra.
- ORD-00373: bấm duyệt bước 1 với ACC-MAI, kiểm ACC-KHOA đọc được hồ sơ nhưng không vào hộp duyệt chủ, bấm duyệt bước 2 với ACC-LEHA, bàn giao mô phỏng bằng ACC-MAI. API post-cutoff đưa cả bốn demo về `resolved` nhưng `recovered_vnd=0`; grant/revoke consent tăng đúng version. Không kích hoạt release mô phỏng hoặc ghi tiền thật.
- Ranh giới: C05 chỉ commit Z5/phát event; C10 có receipt và chuyển C06 bind exact version trong Z6. Tiền/phí tổng hợp ở C02; route owner gọi C10, không ghi zone. Test tích hợp dùng LLM giả, không phụ thuộc LLM live. `python -m pytest -q`: 245 pass, 1 skip (opt-in live). `node tests/frontend/run.mjs`: 20 pass, bao gồm suite owner.
