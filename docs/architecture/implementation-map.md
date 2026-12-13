# Finora MVP — Bản đồ triển khai L2

Đối chiếu [L2 C01–C14](../components/) và [overview §10](../finora-system-overview.md). Package trong bảng nằm dưới `src/backend/` trừ khi ghi khác. `M = /api/merchants/{mid}`, `K = M/cases/{case_key}`. Cột zone ghi quyền author; đọc qua API/payload đã chốt không đồng nghĩa có quyền ghi. `→` là phát; `←` là nhận.

| L2 | Package / file chính | Zone | Event / luồng thực tế | API nội bộ → HTTP |
|---|---|---|---|---|
| C01 Data Integration | `data_integration/service.py`, `evidence.py` | Z1: snapshot trong bảng `snapshots` | `DataSnapshotReady` là kết quả đồng bộ, không phát outbox; intake chứng từ demo tích hợp trực tiếp | `ingest_package`, `prepare_evidence` → qua `POST /api/refresh` và `POST /api/demo/post-cutoff` |
| C02 Financial Intelligence | `financial_intelligence/{engine,outcomes,owner_metrics,receipt_evidence,publication}.py` | Z3: `releases`, `views`, C10 commit | → intents `FindingsPublished`, `VerificationRequired`, `FindingChanged`, `OutcomeVerified` trong release | `evaluate`, `channel_summary`, `dashboard_amounts` → `M/view`, `M/orders`, `M/channels`, `/api/owner/dashboard` |
| C03 AI Verification | `investigation/{api,agent,validate,tools}.py`, `agents/` | Z4a | ← release qua C10, → `InvestigationCompleted` | `get_report`, `run_investigation` → `GET K/investigation`, `POST K/investigation/run` |
| C04 Human Verification | `investigation/human.py`, `contracts/{cases,trace}.py` | Z4b | ← case/report; → `HumanDispositionRecorded` | `get_disposition`, `record_disposition` → `GET K/questions`, `POST K/disposition`, `GET K/trace` |
| C05 Recovery | `recovery/{api,context,policy,checks}.py` | Z5; đọc Z6 qua `resolution/queries.py` | → `ResolutionPlanProposed` sau commit đề xuất | `propose`, `get_proposal` → `POST K/propose` |
| C06 Resolution | `resolution/{api,binding,lifecycle,outcome,queries}.py` | Z6, gồm `plan_bindings[]` | ← `ResolutionPlanProposed`, `ApprovalRecorded`, release; → `HandoffRecorded`, `CaseOutcomeRecorded`, `CaseReopened` | `consume_plan_proposed`, `sync_cases`, `approve`, `handoff`, `evaluate_outcomes` → `M/queue`, `K`, `K/handoff`, `K/progress`, `K/audit`, `M/proposals/{id}/{approve/reject}` |
| C07 Optimization | `optimization/{api,recommend,owner}.py` | Z7a | ← release, context đã xác nhận qua C10; đọc lựa chọn khi chiếu UI | `recommend`, `get_recommendations`, `recommendation_options` → `M/recommendations`, `POST M/recommendations/run` |
| C08 Simulation | `optimization/{simulation,vpbank,artifacts}.py` | Z7b | ← baseline và phương án từ C07 trong cùng lượt | `simulate`, so sánh VPBank → trong `M/recommendations`, không có endpoint độc lập |
| C09 Shared State | `shared_state/{zones,errors,locking}.py`; `api/db_client.py`; `src/database/{server,store}.py` | Quản lý snapshot/release/artifact, CAS, outbox và audit; không author nghiệp vụ | Lưu outbox và lịch sử; C10 ghi receipt | `ZoneStore`, `DatabaseClient` → HTTP nội bộ `:8100`, không mở cho frontend |
| C10 Workflow | `orchestrator/{service,events,strategy,simulation}.py`, `api/{pipeline,server}.py` | Z7c, Z10; commit Z8 theo lệnh C13 | ← outbox đăng ký trong `events.py`; → `GoalsOrConstraintsChanged`, `StrategySelected` | `publish`, `drain`, `propose`, `change_context`, `select_strategy`, `replay_outcome` → `POST /api/refresh`, `POST M/context`, `POST M/strategy/select`, `POST /api/demo/post-cutoff` |
| C11 Governance | `governance/{authz,approval,consent,audit,identity}.py` | Z9 | → `ApprovalRecorded`, `ConsentGranted`, `ConsentRevoked`; xác minh quyền trước command | `require`, `record_approval`, `grant_consent`, `revoke_consent` → duyệt, `GET/POST M/consent` |
| C12 Policy Catalog | `policy_catalog/{__init__,parameters,playbooks,case_priority,vpbank}.py` | Z2 logic: policy ref pin trong release | Policy snapshot bất biến theo phiên bản; deadline và thứ tự ưu tiên dùng chung C05/C06 | `build_policy`, `response_deadline`, `priority_key` → không có HTTP độc lập |
| C13 Merchant Experience | `presentation/{accountant,owner,view_model}.py`, `api/routes/`, `src/frontend/public/` | Author logic Z8; delegate commit C10 | Lệnh từ hai UI; đọc projection, không tự xác lập số tiền | `workspace`, `dossier`, `dashboard`, `inbox` → `M/workspace`, `K/workspace`, `/api/owner/dashboard`, `/api/owner/approvals`, `POST K/approvals/step-2` |
| C14 Business Knowledge | `knowledge/{api,build,retrieval,lifecycle,alerts}.py` | Z11 | ← release, `InvestigationCompleted`, `HumanDispositionRecorded`, `CaseOutcomeRecorded`; → `KnowledgeUpdated` | `build_knowledge`, `submit_candidate`, `record_case_outcome`, `find_similar_cases` → `M/knowledge`, `M/alerts`, `M/business-profile`, `K/similar` |

## Thu gọn chủ động và phần còn thiếu
- Ba tiến trình HTTP + SQLite, không broker/scheduler hay gửi tiền/chứng từ thật. C10 xử lý tuần tự theo merchant; tiến trình đơn và CAS theo phiên bản giữ scope. Registry phân biệt intent trong release, lệnh đồng bộ, projection đọc và outbox có receipt. Lỗi tri thức có thể retry; fallback AI không thay đổi release.
- C11 §4 S02: `governance/validation.py` dùng chung cho C03, C05 và C07 để kiểm tra diễn giải AI với dữ kiện đã chốt; không cấp quyền thực hiện.
- C06 bind một đề xuất đang active cho mỗi case, giữ lịch sử Z6 và `proposal_version` tương thích. Commit Z5 và outbox hiện là hai ghi, retry sửa publication thiếu; chưa có transaction đa zone hoặc `ValidationDecision` pin digest/use riêng như L2. C11 duyệt lại exact version trước handoff.
- C03/C04 và C07/C08 dùng chung package nhưng tách zone. Disposition không biến thành evidence hay tự chạy lại engine; demo chọn case cấu hình và ưu tiên, chưa có hàng đợi verification theo từng task. Chưa có vòng `EvidenceProposed`/`HumanDecisionRecorded` → C02 và monitor sau rollout (`NewMonitoringData`). Strategy không tự rollout.
- Các màn legacy vẫn giữ phép cộng/biểu đồ và máy tính giả định phía client để tương thích demo cũ. Hai UI chính lấy số tiền, tỷ lệ phí và kịch bản từ backend.
- Replay demo có snapshot/evidence riêng, release không activate, outcome chỉ mô phỏng, không quy kết và không tạo tri thức quan sát. `X-Finora-Principal` là phân vai demo nội bộ; không phải xác thực production. Bảng `AI` là cache kỹ thuật ngoài C09 §3.3.

```mermaid
flowchart LR
  UI["C13 · Hai UI / HTTP"] --> C10["C10 · Orchestrator"]
  UI --> C11["C11 · Governance"]
  C10 --> C01["C01 · Intake"]
  C10 --> C02["C02 · Engine"]
  C01 -->|snapshot| C02
  C12["C12 · Policy"] --> C02
  C12 --> C05["C05 · Recovery"]
  C12 --> C06["C06 · Lifecycle"]
  C10 --> C03["C03 · AI Verification"]
  UI --> C04["C04 · Human Verification"]
  C03 -->|InvestigationCompleted| C10
  C04 -->|HumanDispositionRecorded| C10
  C10 --> C05
  C05 -.->|đọc Z6| C06
  C05 -->|ResolutionPlanProposed| C10
  C10 -->|bind / replay| C06
  C06 -->|CaseOutcomeRecorded| C10
  C11 -->|ApprovalRecorded / Consent| C10
  C10 --> C07["C07 · Optimization"]
  C07 --> C08["C08 · Scenario / VPBank"]
  C10 --> C14["C14 · Knowledge"]
  C14 -.->|ngữ cảnh| C03 & C05 & C07
  C10 <-->|zones / outbox| C09["C09 · HTTP DB / SQLite"]
  C09 -.->|projection| UI
```
