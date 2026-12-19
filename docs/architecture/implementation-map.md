# Finora MVP — Bản đồ triển khai L2

**Đọc theo mục đích.** [Bản thi](judges.md) trình bày bốn bước và hai lớp nền. Bảng dưới dùng mã C01–C14 để tìm nơi xử lý trong mã nguồn. [V2](finora-architecture-v2.md) đã có phần chạy trong bản thi. Cập nhật 19/12 tập trung vào Policy và phiên demo.

Đối chiếu [L2 C01–C14](../components/) và [overview §10](../finora-system-overview.md). Package trong bảng nằm dưới `src/backend/` trừ khi ghi khác. `M = /api/merchants/{mid}`, `K = M/cases/{case_key}`. Cột zone ghi quyền author; đọc qua API/payload đã chốt không đồng nghĩa có quyền ghi. `→` là phát; `←` là nhận.

| L2 | Package / file chính | Zone | Event / luồng thực tế | API nội bộ → HTTP |
|---|---|---|---|---|
| C01 Data Integration | `data_integration/service.py`, `evidence.py` | Z1: snapshot trong bảng `snapshots` | `DataSnapshotReady` là kết quả đồng bộ, không phát outbox; intake chứng từ demo tích hợp trực tiếp | `ingest_package`, `prepare_evidence` → qua `POST /api/refresh` và `POST /api/demo/post-cutoff` |
| C02 Financial Intelligence | `financial_intelligence/{engine,outcomes,owner_metrics,receipt_evidence,publication}.py` | Z3: `releases`, `views`, C10 commit | → intents `FindingsPublished`, `VerificationRequired`, `FindingChanged`, `OutcomeVerified` trong release | `evaluate`, `channel_summary`, `dashboard_amounts` → `M/view`, `M/orders`, `M/channels`, `/api/owner/dashboard` |
| C03 AI Verification | `investigation/{api,agent,validate,tools}.py`, `agents/` | Z4a | ← release qua C10, → `InvestigationCompleted` | `get_report`, `run_investigation` → `GET K/investigation`, `POST K/investigation/run` |
| C04 Human Verification | `investigation/human.py`, `contracts/{cases,trace}.py` | Z4b | ← case/report; → `HumanDispositionRecorded` | `get_disposition`, `record_disposition` → `GET K/questions`, `POST K/disposition`, `GET K/trace` |
| C05 Recovery | `recovery/{api,context,policy,checks}.py` | Z5; đọc Z6 qua `resolution/queries.py` | → `ResolutionPlanProposed` sau commit đề xuất | `propose`, `get_proposal` → `POST K/propose` |
| C06 Resolution | `resolution/{api,binding,lifecycle,outcome,queries}.py` | Z6, gồm `plan_bindings[]` | ← `ResolutionPlanProposed`, `ApprovalRecorded`, release; → `HandoffRecorded`, `CaseOutcomeRecorded`, `CaseReopened` | `consume_plan_proposed`, `sync_cases`, `approve`, `handoff`, `evaluate_outcomes` → `M/queue`, `K`, `K/handoff`, `K/progress`, `K/audit`, `M/proposals/{id}/{approve/reject}` |
| C07 Prevention & Improvement Agent | `prevention/{api,recommend,owner}.py` | Z7a | ← release, context đã xác nhận qua C10; đọc lựa chọn khi chiếu UI | `recommend`, `get_recommendations`, `recommendation_options` → `M/recommendations`, `POST M/recommendations/run` |
| C08 Simulation | `prevention/{simulation,vpbank,artifacts}.py` | Z7b | ← baseline và phương án từ C07 trong cùng lượt | `simulate`, so sánh VPBank → trong `M/recommendations`, không có endpoint độc lập |
| C09 Shared State | `shared_state/{zones,errors,locking}.py`; `api/db_client.py`; `src/database/{server,store}.py` | Quản lý snapshot/release/artifact, CAS, outbox và audit; không author nghiệp vụ | Lưu outbox và lịch sử; C10 ghi receipt | `ZoneStore`, `DatabaseClient` → HTTP nội bộ `:8100`, không mở cho frontend |
| C10 Workflow | `orchestrator/{service,events,strategy,simulation}.py`, `api/{pipeline,server}.py` | Z7c, Z10; commit Z8 theo lệnh C13 | ← outbox đăng ký trong `events.py`; → `GoalsOrConstraintsChanged`, `StrategySelected` | `publish`, `drain`, `propose`, `change_context`, `select_strategy`, `replay_outcome` → `POST /api/refresh`, `POST M/context`, `POST M/strategy/select`, `POST /api/demo/post-cutoff` |
| C11 Governance | `governance/{authz,approval,consent,audit,identity}.py` | Z9 | → `ApprovalRecorded`, `ConsentGranted`, `ConsentRevoked`; xác minh quyền trước command | `require`, `record_approval`, `grant_consent`, `revoke_consent` → duyệt, `GET/POST M/consent` |
| C12 Policy Catalog | `policy_catalog/{resolver,paths,amendments,documents}.py`, `policy_agent/service.py` | Z2 ghim phiên chính sách trong release. C11 lưu xét duyệt phụ lục ở Z9 | Phân giải tại chỗ theo từng ý, so phiên, trả hướng xử lý và phần còn thiếu | `resolve_policy`, `explain_policy` → [các thao tác Policy](#policy-now) |
| C13 Merchant Experience | `presentation/{accountant,owner,view_model}.py`, `api/routes/`, `src/frontend/public/` | Author logic Z8; delegate commit C10 | Lệnh từ hai UI; đọc projection, không tự xác lập số tiền | `workspace`, `dossier`, `dashboard`, `inbox` → `M/workspace`, `K/workspace`, `/api/owner/dashboard`, `/api/owner/approvals`, `POST K/approvals/step-2` |
| C14 Business Knowledge | `knowledge/{api,build,retrieval,lifecycle,alerts}.py` | Z11 | ← release, `InvestigationCompleted`, `HumanDispositionRecorded`, `CaseOutcomeRecorded`; → `KnowledgeUpdated` | `build_knowledge`, `submit_candidate`, `record_case_outcome`, `find_similar_cases` → `M/knowledge`, `M/alerts`, `M/business-profile`, `K/similar` |

<a id="policy-now"></a>

## Policy đang chạy đến đâu?

**Đã tích hợp trong repo chính ngày 19/12.** Bản thi giữ Web, API và dịch vụ dữ liệu qua HTTP. [F2](../components-v2/f2-policy-grounding.md) sở hữu tra cứu và giải thích. [M2](../../src/backend/investigation/api.py) gọi `test_hypothesis` để thử phản chứng. [M3](../../src/backend/recovery/api.py) gọi `query_recovery_policy` trước khi chọn hành động. Hai thành phần nhận kết quả theo hồ sơ qua [S08](../../src/backend/policy_agent/service.py), không nhập trực tiếp `policy_catalog`.

- **F1 và E1** nhận PDF, CSV, XLSX. [C01](../../src/backend/data_integration/table_archive.py) giữ giá trị cột riêng trong Z1. [Bộ nhập](../../src/backend/api/source_import.py) chỉ xuất bản tự động phần bổ sung hợp lệ. [Bảng đơn](../../src/frontend/public/js/views/order-ledger.js) đọc theo quyền và phiên, mở từng chứng từ khi cần.
- **F2 và F3** tách kho hợp đồng có giới hạn người đọc khỏi nguồn công khai. [Bộ đọc](../../src/backend/policy_agent/contract_reader.py) đối chiếu nhóm thủ tục bằng Terra 6.1. [C11](../../src/backend/governance/policy_sources.py) chặn tự duyệt, đổi phạm vi, xung đột và sử dụng bản đã lỗi thời. Xem [ca kiểm thử](../../tests/backend/recovery/test_policy_library.py).
- **M3 và F3** hỗ trợ [điều chỉnh sổ trong DB demo](../../src/backend/api/book_adjustment.py) cho một số chênh lệch phí và hoa hồng. Chỉ kế toán đã ký bước một được áp dụng sau hai chữ ký và kiểm tra độc lập đúng phiên. Ghi bản chốt mới, giữ chứng từ gốc, đối soát lại mà không chuyển tiền.
- **S09 và S10** đọc các URL đã đăng ký tại [GHN và GHTK](../../src/backend/policy_agent/external.py). [Lịch kiểm tra](../../src/backend/api/policy_monitor.py) chạy trong tiến trình API, tắt mặc định. Mỗi bản cập nhật là tài liệu tham khảo.

**Chưa chuyển hạ tầng production.** Vẫn dùng SQLite, phiên demo và kho PDF cục bộ. PostgreSQL, cách ly tenant ở DB, OIDC, object storage mã hóa, worker và lịch phân tán thuộc lộ trình v2. Theo dõi giao dịch hiện là phát lại chứng từ đã chốt.


| Trong [API Policy](../../src/backend/api/routes/policy.py) | Hành vi và nơi kiểm |
|---|---|
| `GET K/policy` và `POST K/policy/explain` | [S03](../../src/backend/policy_catalog/resolver.py) ghép hợp đồng, lịch, điều khoản được duyệt và chứng từ. [S08](../../src/backend/policy_agent/service.py) giải thích từ dữ kiện rút gọn, có kiểm đầu ra và đường dự phòng. AI không tự tính tiền, hạn hay cấp quyền |
| `GET/POST M/policy/sources` | [Kho tài liệu](../../src/backend/api/routes/policy_sources.py) tự tìm mã hoặc đối tác, giữ tài liệu chưa ghép và trích dẫn từng trang. [Thử một tệp](../examples/policy/README.md). |
| `GET M/policy/sources/{id}/original`, `POST M/policy/sources/{id}/review` | Tải bản gốc sau khi kiểm quyền và mã băm. Chủ khác người đưa tệp lên rà đúng điều khoản cần xác minh. |
| `POST K/policy/extract` | [Đọc tệp](../../src/backend/policy_catalog/documents.py) và [kiểm nguồn](../../src/backend/governance/agreements.py). Tệp `public_policy` do người dùng đưa vào chỉ để xem xét. Tra cứu và theo dõi URL đã đăng ký đi qua kho nguồn riêng |
| `POST K/policy/amendments`, `GET M/policy/amendments`, `POST M/policy/amendments/{id}/decision` | [Phụ lục riêng](../../src/backend/policy_catalog/amendments.py) ràng buộc cửa hàng, hợp đồng, nguyên nhân, phiên và hiệu lực. Người khác có quyền duyệt. Thay đổi thủ tục không sửa bản chốt số tiền |

**Theo dõi một ca.** [Kiểm thử ORD-00655](../../tests/backend/recovery/test_contract_workflow.py) chỉ ra cách một phụ lục giả lập đổi bước tiếp theo thành xin biên nhận bàn giao. [Recovery](../../src/backend/recovery/policy.py) kiểm điều kiện khi lập phương án. Việc phân giải nằm trong backend. Các API này dùng chung ba dịch vụ demo.

<a id="pilot-gaps"></a>

## Từ mã hiện có đến thử vận hành 1.4

Đọc bảng trên như kiểm kê mã. [Kiến trúc đích](../finora-system-overview.md), [quyền từng Agent](agent-architecture.md) và [nghiệm thu tại cửa hàng](operational-mvp.md#acceptance) mô tả điều kiện còn phải xây dựng và thử. Đổi tên C07 sang **Cải tiến vận hành** trên giao diện không làm phát sinh khả năng theo dõi triển khai thực tế.

| Điểm kiểm tra | Có thể kiểm trong mã | Phần còn thiếu trước khi cho phép dùng thật |
|---|---|---|
| Nguồn và bằng chứng | [C01](../../src/backend/data_integration/service.py), [C02](../../src/backend/financial_intelligence/engine.py) và [sổ đăng ký sự kiện](../../src/backend/orchestrator/events.py) | Kiểm đủ kỳ và mức phủ dữ liệu cửa hàng. Hoàn thiện vòng đề nghị chứng cứ và xác nhận qua C02, xử lý phản chứng đến muộn. Tên sự kiện dành trước chưa chứng minh đường xử lý đã chạy. |
| Điều khoản và Agent | [C12](../../src/backend/policy_agent/), [C03](../../src/backend/investigation/api.py), [C05](../../src/backend/recovery/api.py) | Mở rộng danh mục chính thức sau khi thẩm định. Bổ sung lịch bền vững giữa các tiến trình và biên nhận phát hành. Đánh giá trên tài liệu có nhãn độc lập. |
| Người phê duyệt và bàn giao | [C11](../../src/backend/governance/approval.py), [C06](../../src/backend/resolution/lifecycle.py), [C10](../../src/backend/orchestrator/service.py) | Xác thực danh tính người thật qua nhiều tài khoản, chống hai chữ ký của cùng người, kiểm lại phiên bản trước bàn giao và phục hồi khi mất biên nhận. Chứng minh bàn giao phần tiền còn mở và phần sổ độc lập. |
| Cải tiến vận hành | [C07](../../src/backend/prevention/api.py), [C08](../../src/backend/prevention/simulation.py) và [lựa chọn của chủ](../../src/backend/orchestrator/strategy.py) | Gắn sự cố gốc, mẫu số, phương án giữ nguyên, người chịu trách nhiệm và lý do dừng. Tách chọn khỏi xác nhận áp dụng ngoài hệ thống. Đo lại bằng dữ liệu sau áp dụng phù hợp, thử cả khi kết quả xấu. |
| Trí nhớ và chuyển người | [C14](../../src/backend/knowledge/lifecycle.py) và [C13](../../src/backend/presentation/owner.py) | Chứng minh cách ly điểm bán có liên kết xác thực, giới hạn theo mục đích, mốc biết, thu hồi trong khi chạy, làm mất hiệu lực đầu ra phụ thuộc và cung cấp lại ngữ cảnh khi đổi kế toán. |

**Chuyển tên C07.** Mô-đun, tên lời nhắc và định danh Agent dùng `prevention`. Các URL nghiệp vụ `/channels`, `/recommendations`, `/recommendations/run` và `/strategy/select` giữ hợp đồng cũ. [Router](../../src/frontend/public/js/core/config.js) chuẩn hóa liên kết đã lưu về `#prevention` hoặc `#owner-prevention`. Kết quả đánh giá gốc giữ định danh tại thời điểm đo. Khi nâng cấp, khởi động lại backend và dịch vụ lưu trữ cùng phiên bản vì hai tiến trình dùng chung bộ kiểm người ghi Z7a/Z7b. Chỉ ghi bằng định danh mới. Đọc lại kết quả và bối cảnh cũ khi chưa có bản mới, giữ thứ tự phiên bản lựa chọn của chủ và không cần ghi lại hồ sơ cũ.

**Phạm vi hình ảnh minh họa.** [Ví dụ giữ số 0 đầu mã đơn](../design/screens/owner-prevention-example.png) là phản hồi mẫu của giao diện. Luồng [tư vấn theo mục tiêu của chủ](../../src/backend/agents/prompts/owner_advice.v2.md) trong bản hiện tại vẫn có phạm vi rộng. Khi chuyển sang bản đích, cần giới hạn đề xuất của C07 theo nguyên nhân đã kiểm và dữ liệu cho phép đánh giá lại.

## Thu gọn chủ động và phần còn thiếu
- Ba tiến trình HTTP + SQLite, không broker/scheduler hay gửi tiền/chứng từ thật. C10 xử lý tuần tự theo merchant; tiến trình đơn và CAS theo phiên bản giữ scope. Registry phân biệt intent trong release, lệnh đồng bộ, projection đọc và outbox có receipt. Lỗi tri thức có thể retry; fallback AI không thay đổi release.
- C11 §4 S02: `governance/validation.py` dùng chung cho C03, C05 và C07 để kiểm tra diễn giải AI với dữ kiện đã chốt; không cấp quyền thực hiện.
- C06 bind một đề xuất đang active cho mỗi case, giữ lịch sử Z6 và `proposal_version` tương thích. Commit Z5 và outbox hiện là hai ghi, retry sửa publication thiếu; chưa có transaction đa zone hoặc `ValidationDecision` pin digest/use riêng như L2. C11 duyệt lại exact version trước handoff.
- C03/C04 và C07/C08 dùng chung package nhưng tách zone. Disposition không biến thành evidence hay tự chạy lại engine; demo chọn case cấu hình và ưu tiên, chưa có hàng đợi verification theo từng task. Chưa có vòng `EvidenceProposed`/`HumanDecisionRecorded` → C02 và monitor sau rollout (`NewMonitoringData`). Strategy không tự rollout.
- Các màn legacy vẫn giữ phép cộng/biểu đồ và máy tính giả định phía client để tương thích demo cũ. Hai UI chính lấy số tiền, tỷ lệ phí và kịch bản từ backend.
- Replay demo có snapshot/evidence riêng, release không activate, outcome chỉ mô phỏng, không quy kết và không tạo tri thức quan sát. Web dùng cookie phiên ký sau khi chọn tài khoản demo. Header `X-Finora-Principal` chỉ dành cho công cụ thử khi bật `FINORA_ALLOW_PRINCIPAL_HEADER=1`. Việc chọn tài khoản demo chưa xác minh danh tính người thật. Bảng `AI` là cache kỹ thuật ngoài C09 §3.3.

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
  C10 --> C07["C07 · Prevention & Improvement"]
  C07 --> C08["C08 · Scenario / VPBank"]
  C10 --> C14["C14 · Knowledge"]
  C14 -.->|ngữ cảnh| C03 & C05 & C07
  C10 <-->|zones / outbox| C09["C09 · HTTP DB / SQLite"]
  C09 -.->|projection| UI
```
