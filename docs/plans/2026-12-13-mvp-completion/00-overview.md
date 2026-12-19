# MVP Completion — tổng quan và hợp đồng chung

Ngày: 13/12/2026 · Branch: `feat/mvp-completion` · Hạn nộp BTC: 23:59 23/12/2026

Mục tiêu: code toàn bộ component còn lại (C03–C14 trừ phần C01/C02 đã chạy), hoàn thiện kiến trúc, hai UI (Không gian kế toán, Màn chủ doanh nghiệp đa cửa hàng), rồi các deliverable cuộc thi.

## 1. Nguồn sự thật (đọc theo thứ tự)

1. Đề bài: `docs/competition/H4B S1_Round 2_Topic 2_Case.md` (Part B = bắt buộc, Part C = chấm điểm).
2. L0–L1: `docs/finora-system-overview.md` v1.2.
3. L2: `docs/components/cNN-*.md` (đã chốt; chỉ đọc mục phase mình cần).
4. Định hướng sản phẩm (dùng làm hướng dẫn scope MVP, ưu tiên, schema báo cáo): `docs/plans/2026-12-13-product-redirection-design.md` §7, §10.
5. Recovery quy trình thật: `docs/plans/2026-12-12-recovery-real-process-design.md`.
6. Dataset BTC (chỉ đọc): `H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/` — `reference/root_causes.csv`, `reference/merchant_provider_contracts.csv`, `docs/vpbank-merchant-services-snapshot.md`, `docs/reconciliation-rules.md`, `samples/worked_examples.md`.

## 2. Quy tắc trung thành L2 cho MVP

- **Giữ nguyên:** owner của từng zone, ai được quyết gì (decision authority), safety guards, quy tắc duyệt (C11 là nơi duy nhất định nghĩa ngưỡng tiền), consent, che PII, cách ly merchant, "AI đề xuất – code kiểm – người duyệt", engine C02 là nguồn duy nhất của số tiền/hạn/trạng thái tài chính.
- **Được thu gọn:** nghi thức vận chuyển (CAS nhiều tầng, continuation intents, cursor) → gọi in-process tuần tự + kho zone chung trên database service. Mỗi thu gọn ghi một dòng trong "Result note" của phase.
- **Cấm:** quy tắc dựa vào mã đơn/mã merchant/câu chữ mô tả/thứ tự dòng (BTC: no credit). Demo merchant chỉ là dữ liệu cấu hình, không phải nhánh code.
- **Phản mục tiêu** (redirection §3): coi tiền đang về là thất thoát; AI đổi tiền/hạn/trạng thái; AI tự nâng giả thuyết thành tri thức; tính tiền tự về là "đã thu hồi"; bịa phản hồi đối tác/giá VPBank không nhãn.

## 3. Bố cục code

| Package (`src/backend/`) | Component | Owner zone |
|---|---|---|
| `data_integration` | C01 (có sẵn) | Z1 |
| `financial_intelligence` | C02 (có sẵn) | Z3 |
| `policy_catalog` | C12 (mở rộng: playbook, action catalog, ngưỡng, VPBank snapshot, hồ sơ đối tác) | Z2 |
| `shared_state` | C09 (mở rộng: `zones.py` kho zone chung) | — |
| `contracts` | **Mới**: dataclass/TypedDict dùng chung giữa module (mục 5). Chỉ phase P0 tạo; đổi sau đó phải ghi vào `contracts/CHANGELOG.md` | — |
| `agents` | **Mới**: runtime AI chung (LLM client, PII mask, prompt có version, tool loop giới hạn, trace, fake client cho test) | — |
| `governance` | C11 | Z9 |
| `knowledge` | C14 | Z11 |
| `investigation` | C03 + C04 | Z4a, Z4b |
| `recovery` | C05 | Z5 |
| `resolution` | C06 | Z6 |
| `prevention` | C07 + C08 | Z7a, Z7b (Z7c ghi qua orchestrator) |
| `orchestrator` | C10 | Z7c, Z8 commit thay mặt người dùng, Z10 |
| `presentation` | C13 phía backend (view model 2 UI) | — |
| `api` | HTTP; mỗi module thêm file `api/routes/<module>.py` | — |

Database service (`src/database/`) chỉ thêm bảng/endpoint **chung** ở P0; các phase sau không sửa schema, chỉ dùng kho zone.

Test: `tests/backend/<module>/`. Chạy toàn bộ: `python -m pytest -q` từ root. Không test nào được gọi LLM thật (dùng `agents.fake`).

## 4. Kho zone chung (P0 dựng, mọi module dùng)

Bảng SQLite (database service):

- `artifacts(merchant_id, zone, kind, artifact_key, version INTEGER, digest, author, payload_json, created_at, supersedes)` PK `(merchant_id, zone, kind, artifact_key, version)`. Append-only; bản mới = version+1.
- `active_pointers(merchant_id, zone, kind, artifact_key, version, revision)` — CAS theo `expected_revision`.
- `audit_log(audit_id, merchant_id, actor, action, subject_ref, detail_json, at)` append-only.
- `outbox` (có sẵn) dùng cho event nghiệp vụ.

Client `backend.shared_state.zones.ZoneStore`:
```
put(zone, kind, merchant_id, key, payload, author, expected_version=None) -> {"version", "revision"}
get(zone, kind, merchant_id, key, version=None) -> payload|None   # None version = active
list(zone, kind, merchant_id, prefix="") -> list[dict]            # active versions
history(zone, kind, merchant_id, key) -> list[dict]
audit(merchant_id, actor, action, subject_ref, detail) ; audit_trail(merchant_id, subject_ref=None)
emit(event, merchant_id, subject_refs, attributes)                 # outbox
```
`ZoneStore` kiểm **write authority**: `author` phải là module owner của zone (bảng mục 3), sai → `PermissionError`. Có `InMemoryZoneStore` cùng interface cho test.

## 5. Hợp đồng dùng chung (`backend/contracts/`)

Mọi số tiền là `int` VND, lấy từ release C02 (`Finding.exposure_vnd`, `ImpactItem`, `Obligation.amount_vnd`). Ngày ISO.

- **CaseRef**: `case_key` = order id với case theo đơn; `BOOKS-<code>` cho nhóm lệch sổ; `merchant_id`; `release_id`; `finding_keys[]`; `obligation_ids[]`; `primary_code`; `cause_status ∈ {verified, suspected, unknown}` (engine đặt; P0 thêm hàm suy `cause_status` từ finding: `verification_status`/`assumptions`/ứng viên cạnh tranh theo redirection §7.1.2); `money_state`; `amount_at_stake_vnd`; `customer_money: bool`; `involves_books: bool`; `first_divergence_step`.
  Hàm `backend.contracts.cases.case_refs(release) -> list[CaseRef]` (P0) là nguồn **duy nhất** liệt kê case; presentation, investigation, recovery, resolution, knowledge đều dùng.
- **TraceStep**: `step, expected_vnd, actual_vnd, deduction_vnd, source_refs[], status ∈ {ok, diverged, pending, missing}`; `case_trace(ctx, release, case_key)` (P0, dựng từ matching/links/allocations có sẵn).
- **KnowledgeItem** (C14 §5.1, redirection §7.2): `item_id, merchant_id, tier ∈ {policy, observed, verified, hypothesis}, subject{channel, partner, code, fee_type, account, step}, statement, evidence_basis ∈ {policy_source, record_backed, human_confirmed}, source_refs[], created_by, confirmed_by, status ∈ {active, pending, rejected, superseded, expired}, version, valid_from, valid_to, invalidated_by`.
- **PatternAlert**: `alert_id, merchant_id, type ∈ {recurring, channel_concentration, major_incident}, subject, case_keys[], metric{...}, threshold{...}, created_at, escalated_to_owner_by|None`.
- **SimilarCase**: `case_key, score, matched_features[], outcome{kind, days_to_resolve|None, observed_by_as_of}`.
- **Claim**: `statement, ref, field, relation ∈ {eq, gt, lt, before, after, missing, present}, value, stance ∈ {supporting, contradicting}`.
- **InvestigationReport** (redirection §7.3): `report_id, case_key, merchant_id, release_id, cause_codes[], cause_status (copy engine), ai_assessment ∈ {agrees, alternative_suspected, insufficient}, explanation{accountant, owner}, claims[], rejected_claims[], missing_data[{what, holder}], amount_at_stake_vnd (copy engine), responsible_party, knowledge_used[], similar_cases[], questions_for_accountant[], proposed_hypotheses[], source ∈ {ai, fallback}, model, prompt_version, cache_key, trace{tools[], rounds, stop_reason}`.
- **HumanDisposition** (C04): `case_key, disposition ∈ {confirmed, corrected, rejected}, corrected_code|None, note, actor, at, save_as_knowledge: bool`.
- **ResolutionProposal** (C05, redirection §7.4): `proposal_id, case_key, version, action_code, action_kind ∈ {claim, refund, book_correction, wait_and_recheck, request_data, chargeback_response, no_action}, recheck_on|None, rationale, knowledge_cited[], responsible_party, evidence_checklist[], recoverable_vnd, amount_basis ∈ {net, gross, none}, priority_rank, preconditions[], approval_requirement{approvers_required, reason}, draft_package{to, subject, body_masked}, source ∈ {ai, fallback}, valid_actions[]`.
- **ApprovalRecord** (C11): `proposal_id, proposal_version, actor, role, decision ∈ {approve, reject}, note, at, step (1|2)`.
- **CaseLifecycle** (C06): `status ∈ {open, proposed, awaiting_approval, approved, sent_simulated, handed_off, awaiting_response, resolved, reopened, rejected, watching, no_action}`; `outcome_attribution ∈ {self_arrived, after_intervention, attributed_recovery}|None`.
- **ChannelRecommendation** (C07/C08): `merchant_id, channel, decision ∈ {keep, change_provider, add, drop, process_change}, rationale, metrics{...each value labelled observed|assumed}, conditions[], unknowns_for_owner[], vpbank_alternative{product, comparison, when_better, sources[]}|None, scenarios[{name: low|base|high, ...}]`.
- **ConsentRecord**: `merchant_id, purpose, granted_by, granted_at, revoked_at|None`.

## 6. Danh tính và quyền (P0, C11)

- Header `X-Finora-Principal: <account_id>`. Không có header → account mặc định của cấu hình demo.
- Account demo (seed DB, tên hư cấu): `ACC-LEHA` Lê Hà — **chủ doanh nghiệp** (role `owner` trên các cửa hàng của mình); `ACC-MAI` Nguyễn Thu Mai — **kế toán** (role `accountant` cùng các cửa hàng); `ACC-KHOA` Phạm Minh Khoa — kế toán thứ hai (để demo duyệt hai người khi chủ vắng). `account_merchants.access ∈ {owner, manager, accountant}`.
- Backend kiểm mọi request: merchant trong scope principal; duyệt đúng role; người duyệt lần 2 khác người lần 1; duyệt đúng `proposal_version` đang active (bản cũ → 409); chỉ owner được cấp/thu hồi consent.
- Quy tắc duyệt chỉ ở `governance/approval.py`: mỗi hành động cần ≥1 người duyệt có tên; `recoverable_vnd > 1_000_000` hoặc `involves_books` hoặc `action_kind == book_correction` → 2 người khác nhau. Không hành động nào được "thực thi": gửi chỉ là **mô phỏng có nhãn**.

## 7. Runtime AI (`backend/agents`, P0)

- Env: `AGENT_API_URL`, `AGENT_API_KEY`, `AGENT_MODEL` (đọc `.env`, không in giá trị). OpenAI-compatible Chat Completions (`POST {url}/v1/chat/completions`), `response_format=json_object`, temperature 0.2, timeout 60s, 1 retry.
- `FINORA_AI_MODE ∈ {live, cached, off}` (mặc định `cached`: dùng cache DB, miss → gọi live nếu có key, lỗi → fallback). `off` → luôn fallback template (tất định).
- PII: `agents/pii.py` che tên/điện thoại/địa chỉ/email người mua trước mọi prompt và log (BTC §6.4). Test bắt buộc.
- Prompt: `src/backend/agents/prompts/<agent>.v<N>.md` (system prompt + schema + ví dụ). `prompt_version` vào cache key và vào báo cáo. Đây là nguồn cho Prompt Engineering Document (deliverable #8) — phải khớp code.
- Tool loop: tối đa 6 vòng, tool chỉ đọc, scope merchant; trace lưu tool, ref, lý do dừng, `source ∈ {ai, fallback}`.
- `agents/fake.py`: `ScriptedLLM` trả JSON định sẵn theo agent, dùng trong test.

## 8. Pha và giao việc

| Pha | Nội dung | Ai | Phụ thuộc |
|---|---|---|---|
| P0 | Nền: zones, contracts + `case_refs`/`case_trace`/`cause_status`, agents runtime, governance (C11), identity/roles, routes registry, C12 mở rộng | codex sol (xhigh) | — |
| P1a | Knowledge (C14) | codex sol | P0 |
| P1b | Investigation (C03 + C04) | codex sol | P0 |
| P1c | Recovery (C05) + Resolution (C06) | codex sol | P0 |
| P1d | Prevention & Improvement (C07 + C08) + metrics kênh + VPBank | codex sol | P0 |
| P2 | Orchestrator (C10) + presentation API cho 2 UI + owner dashboard đa cửa hàng + E2E 4 tình huống | codex sol | P1* |
| P3a | UI Không gian kế toán (hàng đợi, case 6 bước, trang tri thức) | codex astra + skill UI | P2 API |
| P3b | UI Màn chủ doanh nghiệp (tiền theo cửa hàng, vấn đề, duyệt lần 2, kênh/VPBank, consent) | codex astra + skill UI | P2 API |
| P4 | Review độc lập (code + đề bài) → một agent sửa | codex sol review / sol fix | P3 |
| P5 | Đánh giá ablation, README Testing, API spec, Prompt doc, BRD, slides, sơ đồ | codex astra + Claude | P4 |

P1a–P1d chạy song song: mỗi agent chỉ sửa package của mình, `api/routes/<module>.py`, `tests/backend/<module>/`, prompt của mình. Cần đổi `contracts`/P0 → ghi yêu cầu vào Result note, không tự sửa.

## 9. Cổng chất lượng chung

- `python -m pytest -q` xanh toàn repo sau mỗi pha (119 test cũ giữ nguyên).
- Không test gọi mạng ngoài; LLM qua `ScriptedLLM`.
- Mỗi phase ghi "Result note" cuối phase doc: đã làm, thu gọn so với L2, lệch hợp đồng, việc còn lại.
- Agent **không commit** (nhiều agent chạy song song). Claude review rồi commit theo chức năng trên `feat/mvp-completion`. Không commit dataset, `.env`, `var/`.
