# P0 — Nền chung: zones, contracts, agents runtime, governance, identity, C12 mở rộng

Đọc trước: `00-overview.md` (toàn bộ — đây là hợp đồng). Code hiện có: `src/backend/api/server.py`, `api/account.py`, `api/pipeline.py`, `src/database/{schema.sql,store.py,server.py}`, `src/backend/shared_state/`, `src/backend/policy_catalog/__init__.py`, `src/backend/financial_intelligence/{model.py,engine.py,diagnosis.py,matching.py}`, `src/backend/presentation/view_model.py`.
Spec: C09 §3.3, §7; C11 §1, §4 (S01–S06), §7; C12 §4, §5; C10 §1 (chỉ để biết P2 sẽ cần gì); overview §9–§11.

## Việc

1. **Database service** (`src/database/`): thêm bảng `artifacts`, `active_pointers`, `audit_log` (00-overview §4) và endpoint JSON tương ứng (`PUT/GET /artifacts/...`, `GET /artifacts?...` list/history, `POST /audit`, `GET /audit/<merchant>`, `POST /outbox`, `GET /outbox?...`). CAS: `expected_version` sai → 409. Sửa CHECK `account_merchants.access` thành `owner|manager|accountant` (migration an toàn cho DB cũ: tạo lại bảng nếu cần). Test ở `tests/database/`.
2. **`backend.shared_state.zones`**: `ZoneStore` (qua `api/db_client.py`, mở rộng client) + `InMemoryZoneStore`; bảng owner zone → module (`ZONE_OWNERS`), kiểm write authority. Test.
3. **`backend.contracts`**: dataclass (frozen, `to_dict()`/`from_dict()`) cho mọi hợp đồng ở 00-overview §5; `contracts/cases.py`: `case_refs(release, ctx=None)`, `cause_status(finding, competing)`, `case_trace(ctx, release, case_key)` theo tuyến kênh (thẻ/ví/QR: Đơn → Thanh toán → Quyết toán → Ngân hàng → Sổ; COD: Đơn → Hãng thu → Phí → Hãng nộp → Ngân hàng → Sổ; sàn: Đơn → Sàn quyết toán → Ngân hàng → Sổ), đánh dấu `first_divergence_step` (vị trí, **không phải** nguyên nhân). `case_key` phải trùng `caseId` mà `presentation/view_model.py` đang dùng (order id; nhóm sổ hiện là `SO-<code>` → đổi thống nhất sang `BOOKS-<code>` ở cả view_model và frontend nếu frontend có tham chiếu). Test trên dataset thật: ORD-00047 (MCH-018), ORD-00373 (MCH-011), ORD-02186 (MCH-018) cho case_ref + trace hợp lý; ORD-02186 phải là tiền đang về / không phải ngoại lệ thất thoát.
4. **`backend.agents`**: `llm.py` (client OpenAI-compatible, đọc env, không log key), `pii.py` (mask buyer name/phone/address/email; tìm các field PII thật trong dataset qua `docs/data-dictionary.md`), `prompts.py` (load `prompts/<agent>.v<N>.md`, trả `prompt_version`), `runner.py` (tool loop ≤ 6 vòng, JSON parse + schema check, trace, timeout, fallback hook), `cache.py` (cache qua ZoneStore hoặc bảng riêng trong artifacts kind `ai_cache`, key = sha256(agent, case version, knowledge snapshot version, policy version, prompt version, model)), `fake.py` (`ScriptedLLM`). `FINORA_AI_MODE`. Test: PII không lọt vào message gửi LLM; tool ngoài scope merchant bị từ chối; vượt vòng → fallback.
5. **`backend.governance`** (C11): `identity.py` (principal từ header, roles theo `account_merchants`), `authz.py` (`require(principal, merchant_id, permission)`; permissions: `read`, `investigate`, `dispose`, `propose`, `approve_1`, `approve_2`, `handoff`, `confirm_knowledge`, `consent`, `select_strategy`, `set_context`), `approval.py` (`approval_requirement(proposal) -> {approvers_required, reason}`, `record_approval(...)` kiểm role, người khác nhau, version active, chưa quyết; mặc định kế toán bước 1, chủ bước 2; kế toán thứ hai được duyệt bước 2 nếu khác người bước 1), `consent.py` (purpose `financing_share`/`bank_service_offer`; chỉ owner; revoke), `validation.py` (`validate_claims(claims, allowed_records)` kiểm quan hệ ref/field/value; `validate_amounts` bằng số engine; `no_status_upgrade`), `audit.py`. Test đủ 4 ca an ninh: truy cập chéo merchant, duyệt sai vai trò, cùng người duyệt hai lần, duyệt bản cũ; consent bởi kế toán bị chặn.
6. **Identity seed**: `api/account.py` + `scripts/run_services.py`: ba account demo (00-overview §6) cùng các cửa hàng hiện có (MCH-018, MCH-011, MCH-003, MCH-005). Giữ tương thích endpoint `/api/account` (thêm `role`, `principal` và danh sách principals để UI có bộ chọn vai trò demo: `GET /api/principals`).
7. **Routes registry**: tách `api/server.py` thành `FinoraApi` + `api/routes/__init__.py` nạp mọi module `api/routes/*.py` (mỗi file có `def routes(api) -> list[(verb, pattern, fn(match, query, body, principal))]`). Handler đọc principal từ header, map `PermissionError`/authz lỗi → 403, CAS → 409. Nâng `MAX_BODY` lên 64 KiB. Route cũ giữ nguyên hành vi (test api cũ phải xanh).
8. **C12 mở rộng** (`policy_catalog`): `actions.py` action catalog (action_code, action_kind, rail/channel áp dụng, mã nguyên nhân áp dụng, `involves_books`, `amount_basis` net|gross|none, `family` cho guard chống trùng), `playbooks.py` playbook theo mã nguyên nhân dựng từ `reference/root_causes.csv` + recovery design §6–§7 (bước `decide|send|do_elsewhere|provide|auto`, chứng từ cần, bên chịu trách nhiệm, điều kiện kiểm trước khi đòi, deadline nếu có), `partners.py` hồ sơ đối tác lớp BTC, `vpbank.py` parse `docs/vpbank-merchant-services-snapshot.md` (sản phẩm, nguồn, ngày; không có phí thì ghi `fee: unknown`), `parameters.py` tham số có lý do (ngưỡng cảnh báo C14: recurring ≥2 case/30 ngày cùng cơ chế; concentration n≥10 & Wilson lower bound > tỷ lệ chung; major ≥1.000.000đ hoặc tiền khách; mốc H = 2026-10-31; k similar = 5; chi phí vốn 12%/năm). Mỗi tham số: value, rationale, source.
9. Stub có chữ ký thật (trả rỗng, docstring "owned by P1x") cho: `knowledge.api` (`search_knowledge(store, merchant_id, subject, as_of, limit)`, `find_similar_cases(store, merchant_id, case_ref, as_of, k)`, `list_alerts(store, merchant_id, as_of)`, `profile(store, merchant_id)`), `investigation.api` (`get_report(store, merchant_id, case_key)`), `recovery.api`, `resolution.api`, `optimization.api` — để P1 chạy song song import được.

## Không làm
Không viết logic C14/C03/C05/C06/C07/C08. Không đổi UI ngoài đổi `SO-` → `BOOKS-` nếu cần.

## Kiểm
`python -m pytest -q` xanh toàn repo. Khởi động thử `python -B scripts/run_services.py` không cần (agent có thể chạy `python -m backend.api.server` nếu có), tối thiểu test in-process của API.

## Result note

### Bàn giao P0

- Giữ kho SQLite append-only, active-pointer CAS, audit/outbox, `InMemoryZoneStore`, các contract chung, `case_refs`/`case_trace`, DB account migration và runtime AI đã có. `BOOKS-<code>` khớp `caseId`; `ORD-02186` là tiền đang về, không phải thất thoát. Trace chỉ chỉ ra bước lệch, không kết luận nguyên nhân.
- Hoàn tất registry, identity và kiểm quyền HTTP. Fresh DB seed `ACC-LEHA` (owner), `ACC-MAI`/`ACC-KHOA` (accountant) trên `MCH-018`, `MCH-011`, `MCH-003`, `MCH-005`. `FINORA_ACCOUNT_STORES` có thể chỉ định assignment khác; không ghi đè tài khoản đã seed. Header thiếu dùng `ACC-LEHA`; header sai trả 403. `GET /api/account` giữ `account`/`stores`, thêm `role` và `principal`; `GET /api/principals` trả `{'principals': [...]}`. Mỗi principal JSON có `account_id`, `name`, `roles` và `role` để hiển thị; quyền luôn dựa trên `roles[merchant_id]`.
- Sửa che PII tên người mua dạng object lồng và các bản sao của giá trị trong text khác. Kiểm tra `customer_name`, `customer_phone_masked` (field BTC), địa chỉ/email và dữ liệu trả từ tool. Giữ description của tool sau khi scrub; không dùng LLM thật trong test.
- C12 có action catalog, playbook cho 22 mã BTC, hồ sơ đối tác theo hợp đồng giả lập, parser snapshot VPBank có ngày, và tham số có provenance. Nếu không có chứng cứ nguồn: deadline/tiếp nhận theo đối tác là `unknown`/`None`, phí và SLA VPBank là `unknown`, không suy từ sandbox. Playbook mô tả lựa chọn/checklist, không tự tính tiền, hạn hoặc thực thi. Mọi kế hoạch `send` chỉ mô phỏng, sau khi P1 thực hiện gate.
- Không tạo stub: cả năm `knowledge.api`, `investigation.api`, `recovery.api`, `resolution.api`, `optimization.api` đã có trong checkout song song. Không sửa file P1.

### Thu gọn so với L2 và quyết định L3

- Command đồng bộ in-process + shared store HTTP/SQLite; không continuation intent, cursor hay proof envelope nhiều tầng. CAS ghi bindings từng artifact, có `active_guard` cùng transaction để không duyệt bản đã bị thay khi đang xử lý. Audit và outbox append riêng sau ghi state, không giả định transaction xuyên ba thao tác.
- C11 đọc đề xuất tại `Z5 / proposal / <case_key>`, approval tại `Z9 / approvals / <proposal_version>:<case_key>` với payload `{'records': [...]}`, consent tại `Z9 / consent / <purpose>`. Người duyệt là demo `account_id` duy nhất cho mỗi người, không phải thông tin xác thực production. Với hai lượt: kế toán trước, chủ hoặc kế toán khác sau; với một lượt: owner/accountant. C11 duy nhất tính threshold (`> 1_000_000` hoặc đổi sổ). Không tái dùng approval version cũ. Claim chỉ kiểm theo `allowed_records`, không để AI nâng trạng thái cause hoặc đổi amount.
- Registry nạp modules một lần lúc dựng handler, theo tên, regex khớp toàn path. Health không có header giữ khả năng báo DB degraded. Legacy directory vẫn có metadata danh mục 40 merchant; view/orders/profile/contact có merchant scope; contact yêu cầu `set_context`; refresh là recompute chung của demo owner. Merchant không tồn tại giữ 404. Demo header chỉ dùng môi trường demo, không thay cho login.
- Runtime dùng schema subset nội bộ, không vector DB, cache `AI / ai_cache` theo merchant; caller truyền `case_version` có định danh case/release (không chỉ số version chung), tool adapter chỉ đọc theo merchant được truyền vào. Runtime chặn `merchant_id`/`merchantId` trái scope và `ref` ngoài allowlist; tool adapter vẫn kiểm allowlist của bulk refs, cột và loại bản ghi nghiệp vụ.
- C12 đọc policy BTC từ thư mục package dataset; `get_playbook` và `load_vpbank_profiles` mặc định dùng `FINORA_DATASET` hoặc `DEFAULT_DATASET`. Playbook bản ngắn dùng điều kiện có tên và deadline ref, không hard-code deadline giao dịch. Ngưỡng major của C14 không phải ngưỡng duyệt C11; 12% và 5 ngày làm việc dự phòng chargeback là giả định có nhãn, không phải terms.

### Public API: Contracts

`backend.contracts` re-export từ `models`; các record là frozen dataclass. Dưới đây là tên tham số/thứ tự/default (các alias `Literal` chỉ để đọc ngắn):

```python
CauseStatus = Literal['verified', 'suspected', 'unknown']
ActionKind = Literal['claim', 'refund', 'book_correction', 'wait_and_recheck', 'request_data',
                     'chargeback_response', 'no_action']
Source = Literal['ai', 'fallback']
Decision = Literal['approve', 'reject']
Purpose = Literal['financing_share', 'bank_service_offer']
AmountBasis = Literal['net', 'gross', 'none']
TraceStatus = Literal['ok', 'diverged', 'pending', 'missing']
Tier = Literal['policy', 'observed', 'verified', 'hypothesis']
EvidenceBasis = Literal['policy_source', 'record_backed', 'human_confirmed']
KnowledgeStatus = Literal['active', 'pending', 'rejected', 'superseded', 'expired']
AlertType = Literal['recurring', 'channel_concentration', 'major_incident']
Relation = Literal['eq', 'gt', 'lt', 'before', 'after', 'missing', 'present']
Stance = Literal['supporting', 'contradicting']
Assessment = Literal['agrees', 'alternative_suspected', 'insufficient']
Disposition = Literal['confirmed', 'corrected', 'rejected']
LifecycleStatus = Literal['open', 'proposed', 'awaiting_approval', 'approved', 'sent_simulated', 'handed_off',
                          'awaiting_response', 'resolved', 'reopened', 'rejected', 'watching', 'no_action']
Attribution = Literal['self_arrived', 'after_intervention', 'attributed_recovery']
Strategy = Literal['keep', 'change_provider', 'add', 'drop', 'process_change']

JsonContract.to_dict(self) -> dict
JsonContract.from_dict(cls, data: dict) -> Self
CaseRef(case_key: str, merchant_id: str, release_id: str, finding_keys: list[str], obligation_ids: list[str],
        primary_code: str, cause_status: CauseStatus, money_state: str, amount_at_stake_vnd: int | None,
        customer_money: bool, involves_books: bool, first_divergence_step: str | None = None)
TraceStep(step: str, expected_vnd: int | None, actual_vnd: int | None, deduction_vnd: int | None,
          source_refs: list[str], status: TraceStatus)
KnowledgeItem(item_id: str, merchant_id: str, tier: Tier, subject: dict[str, str | None], statement: str,
              evidence_basis: EvidenceBasis, source_refs: list[str], created_by: str, confirmed_by: str | None,
              status: KnowledgeStatus, version: int, valid_from: str, valid_to: str | None = None,
              invalidated_by: str | None = None)
PatternAlert(alert_id: str, merchant_id: str, type: AlertType, subject: dict[str, str | None], case_keys: list[str],
             metric: dict, threshold: dict, created_at: str, escalated_to_owner_by: str | None = None)
SimilarCase(case_key: str, score: float, matched_features: list[str], outcome: dict)
Claim(statement: str, ref: str, field: str, relation: Relation, value: object, stance: Stance)
InvestigationReport(report_id: str, case_key: str, merchant_id: str, release_id: str, cause_codes: list[str],
                    cause_status: CauseStatus, ai_assessment: Assessment, explanation: dict[str, str],
                    claims: list[Claim], rejected_claims: list[dict], missing_data: list[dict],
                    amount_at_stake_vnd: int | None, responsible_party: str | None, knowledge_used: list[str],
                    similar_cases: list[SimilarCase], questions_for_accountant: list[str], proposed_hypotheses: list[dict],
                    source: Source, model: str | None, prompt_version: str, cache_key: str | None, trace: dict)
HumanDisposition(case_key: str, disposition: Disposition, corrected_code: str | None, note: str, actor: str,
                 at: str, save_as_knowledge: bool)
ResolutionProposal(proposal_id: str, case_key: str, version: int, action_code: str, action_kind: ActionKind,
                   recheck_on: str | None, rationale: str, knowledge_cited: list[str], responsible_party: str | None,
                   evidence_checklist: list[str], recoverable_vnd: int, amount_basis: AmountBasis, priority_rank: int,
                   preconditions: list[str], approval_requirement: dict, draft_package: dict[str, str] | None,
                   source: Source, valid_actions: list[str], involves_books: bool = False)
ApprovalRecord(proposal_id: str, proposal_version: int, actor: str, role: str, decision: Decision,
               note: str, at: str, step: Literal[1, 2])
CaseLifecycle(status: LifecycleStatus, outcome_attribution: Attribution | None = None)
ChannelRecommendation(merchant_id: str, channel: str, decision: Strategy, rationale: str, metrics: dict[str, dict],
                      conditions: list[str], unknowns_for_owner: list[str], vpbank_alternative: dict | None,
                      scenarios: list[dict])
ConsentRecord(merchant_id: str, purpose: Purpose, granted_by: str, granted_at: str, revoked_at: str | None = None)

cases.case_refs(release: FinancialStateRelease, ctx: EvaluationContext | None = None) -> list[CaseRef]
cases.cause_status(finding: Finding | None, competing: Collection[object] | bool) -> CauseStatus
trace.case_trace(ctx: EvaluationContext, release: FinancialStateRelease, case_key: str) -> list[TraceStep]
trace.trace_orders(ctx: EvaluationContext, release: FinancialStateRelease) -> dict[str, list[TraceStep]]
```

`cases` cũng xuất `case_trace` và `BOOKS_CODES`. Truyền `ctx` thật để có `first_divergence_step` từ trace; không tự suy nguyên nhân từ vị trí. `from_dict` nhận field contract và bỏ metadata bổ sung.

### Public API: Zones và Governance

```python
# backend.shared_state.zones
ZoneStore(db: DatabaseClient)
InMemoryZoneStore()
ActiveGuard = TypedDict('ActiveGuard', {'zone': str, 'kind': str, 'key': str, 'version': int})
ZoneStore.put(self, zone: str, kind: str, merchant_id: str, key: str, payload: dict, author: str,
              expected_version: int | None = None, *, expected_revision: int | None = None,
              active_guard: ActiveGuard | None = None) -> dict
ZoneStore.get_entry(self, zone: str, kind: str, merchant_id: str, key: str, version: int | None = None) -> dict | None
ZoneStore.get(self, zone: str, kind: str, merchant_id: str, key: str, version: int | None = None) -> dict | None
ZoneStore.list(self, zone: str, kind: str, merchant_id: str, prefix: str = '') -> list[dict]
ZoneStore.history(self, zone: str, kind: str, merchant_id: str, key: str) -> list[dict]
ZoneStore.audit(self, merchant_id: str, actor: str, action: str, subject_ref: str, detail: dict) -> dict
ZoneStore.audit_trail(self, merchant_id: str, subject_ref: str | None = None) -> list[dict]
ZoneStore.emit(self, event: str, merchant_id: str, subject_refs: list[str], attributes: dict) -> dict
ZoneStore.outbox(self, merchant_id: str, event: str | None = None) -> list[dict]

# backend.governance
Role = Literal['owner', 'manager', 'accountant']
identity.AccountReader.get_account(self, account_id: str) -> dict | None
identity.Principal(account_id: str, name: str, roles: Mapping[str, Role])
identity.Principal.to_dict(self) -> dict
identity.resolve_principal(db: AccountReader, header: str | None, default_account_id: str) -> Principal
authz.require(principal: Principal, merchant_id: str, permission: str) -> Role
approval.approval_requirement(proposal: ResolutionProposal) -> dict
approval.list_approvals(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str,
                        proposal_version: int) -> list[ApprovalRecord]
approval.record_approval(store: ZoneStore, merchant_id: str, principal: Principal, case_key: str,
                         proposal_version: int, decision: Decision, note: str = '', *,
                         at: str | None = None) -> ApprovalRecord
consent.get_consent(store: ZoneStore, merchant_id: str, principal: Principal, purpose: Purpose) -> ConsentRecord | None
consent.grant_consent(store: ZoneStore, merchant_id: str, principal: Principal, purpose: Purpose, *,
                      at: str | None = None) -> ConsentRecord
consent.revoke_consent(store: ZoneStore, merchant_id: str, principal: Principal, purpose: Purpose, *,
                       at: str | None = None) -> ConsentRecord
validation.validate_claims(claims: Iterable[Claim], allowed_records: Mapping[str, Mapping[str, object]]) -> tuple[list[Claim], list[dict]]
validation.validate_amounts(claimed: Mapping[str, int | None], engine_amounts: Mapping[str, int | None]) -> bool
validation.no_status_upgrade(engine_status: CauseStatus, proposed_status: CauseStatus) -> bool
audit.record_audit(store: ZoneStore, merchant_id: str, principal: Principal, action: str, subject_ref: str,
                   detail: dict) -> dict
audit.audit_trail(store: ZoneStore, merchant_id: str, principal: Principal, subject_ref: str | None = None) -> list[dict]
```

`ZONE_OWNERS` khớp bảng overview, thêm `AI: agents`. `get` trả payload; `get_entry`, `list` (active) và `history` trả envelope có `key`, `version`, `revision`, `digest`, `payload` cùng metadata. Bản đầu `expected_version=0`; `None` bỏ qua CAS tương ứng. Conflict dùng cùng class `backend.api.db_client.VersionConflict` (cũng import được từ `zones`); quyền sai `PermissionError`. `approval_requirement` trả `{'approvers_required': int, 'reason': str}`. Consent đọc sau revoke vẫn trả record với `revoked_at`; không còn hiệu lực. `identity.PRINCIPAL_HEADER = 'X-Finora-Principal'`.

### Public API: Agents

```python
AiMode = Literal['live', 'cached', 'off']
llm.LLM.complete(self, agent: str, messages: list[dict], tools: list[dict], *, timeout: float) -> dict
llm.OpenAICompatibleLLM(api_url: str, api_key: str, model: str)
llm.OpenAICompatibleLLM.from_env(cls, env_file: Path = ENV_PATH) -> OpenAICompatibleLLM | None
llm.OpenAICompatibleLLM.complete(self, agent: str, messages: list[dict], tools: list[dict], *, timeout: float = 60.0) -> dict
llm.ai_mode(env_file: Path = ENV_PATH) -> AiMode
fake.ScriptedLLM(scripts: dict[str, list[dict | str | Exception]], model: str = 'scripted')
fake.ScriptedLLM.complete(self, agent: str, messages: list[dict], tools: list[dict], *, timeout: float) -> dict
pii.mask_pii(value: Any, *, known_values: Iterable[str] = ()) -> Any
pii.pii_values(value: object) -> set[str]
prompts.Prompt(agent: str, prompt_version: str, system: str)
prompts.load_prompt(agent: str, version: int | None = None, *, directory: Path = PROMPTS_DIR) -> Prompt
cache.AgentCache(store: ZoneStore)
cache.AgentCache.get(self, merchant_id: str, key: str) -> dict | None
cache.AgentCache.put(self, merchant_id: str, key: str, payload: dict) -> None
cache.cache_key(agent: str, case_version: str, knowledge_snapshot_version: str, policy_version: str,
                prompt_version: str, model: str) -> str
schema.check_schema(value: object, schema: dict) -> bool
runner.ReadTool(name: str, description: str, parameters: dict, read: Callable[[str, dict], Any],
                allowed_refs: frozenset[str] = frozenset())
runner.ReadTool.definition(self) -> dict
runner.AgentResult(payload: dict, source: Source, model: str | None, prompt_version: str, cache_key: str | None, trace: dict)
runner.run_agent(prompt: Prompt, *, merchant_id: str, context: dict, schema: dict, fallback: Callable[[str], dict],
                 tools: Collection[ReadTool] = (), llm: LLM | None = None, cache: AgentCache | None = None,
                 case_version: str = '', knowledge_snapshot_version: str = '', policy_version: str = '',
                 mode: AiMode | None = None, timeout: float = 60.0, known_pii: Collection[str] = ()) -> AgentResult
```

`LLM.model` là `str`; lỗi client `llm.LLMError`. `ENV_PATH` là `.env` ở root, `PROMPTS_DIR` là `backend/agents/prompts`; prompt mặc định chọn version số cao nhất. `MAX_ROUNDS = 6`; mode `cached` ghi/đọc cache nếu có case version và cache, `live` bypass cache, `off` dùng fallback. Trace có `tools`, `rounds`, `stop_reason` (ví dụ `scope_denied`, `round_limit`). `ScriptedLLM.calls` giữ message đã che để test.

### Public API: C12 và Routes

```python
actions.ActionSpec(action_code: str, action_kind: ActionKind, cause_codes: frozenset[str], involves_books: bool,
                   amount_basis: AmountBasis, family: str, rails: frozenset[str] = frozenset(),
                   channels: frozenset[str] = frozenset())
actions.get_action(action_code: str) -> ActionSpec | None
actions.actions_for(cause_code: str, *, rail: str | None = None, channel: str | None = None) -> tuple[ActionSpec, ...]
playbooks.load_playbooks(dataset: str | Path) -> dict[str, Playbook]
playbooks.get_playbook(code: str, *, dataset: str | Path | None = None) -> Playbook | None
partners.PartnerProfile(provider_code: str, partner_type: str, rails: tuple[str, ...], required_ids: tuple[str, ...],
                        claim_unit: str, claim_window: str = 'unknown', response_expectation: str = 'unknown',
                        contact_channel: str | None = None, source: str = PARTNER_SOURCE)
partners.load_partner_profiles(dataset: str | Path) -> dict[tuple[str, str], PartnerProfile]
partners.get_partner_profile(dataset: str | Path, provider_code: str, method_code: str) -> PartnerProfile | None
vpbank.parse_vpbank_snapshot(markdown: str, *, source: str = VPBANK_SOURCE) -> dict[str, VPBankProfile]
vpbank.load_vpbank_profiles(dataset: str | Path | None = None) -> dict[str, VPBankProfile]
parameters.get_parameter(name: str) -> int | float | bool | str

RouteHandler = Callable[[tuple[str, ...], dict[str, list[str]], dict, Principal | None], dict]
Route = tuple[str, str, RouteHandler]
routes(api: FinoraApi) -> list[Route]  # in each backend.api.routes module
load_routes(api: FinoraApi) -> list[tuple[str, re.Pattern[str], RouteHandler]]
HttpError(status: int, message: str)
FinoraApi(db: DatabaseClient, dataset: str | Path = DEFAULT_DATASET, as_of: str = DEFAULT_AS_OF,
          featured: tuple[str, ...] = (), account_stores: tuple[tuple[str, str], ...] = ())
FinoraApi.seed_identities(self) -> None
FinoraApi.principal(self, header: str | None = None) -> Principal
FinoraApi.principals(self) -> dict
FinoraApi.account(self, principal: Principal | None = None) -> dict
make_handler(api: FinoraApi, quiet: bool = False)
serve(api: FinoraApi, port: int, host: str = '127.0.0.1', quiet: bool = False) -> ThreadingHTTPServer
```

- `ACTIONS` map `action_code -> ActionSpec`; `actions_for` chỉ là candidate filter, C05 phải kiểm state, obligation, deadline và conflict. `Playbook` có `code`, `is_exception`, `loss_stage`, `default_action_vi`, `responsible_party`, `action_codes`, `steps`, `evidence_checklist`, `preconditions`, `prohibitions`, `deadline`, `sources`. `PlaybookStep` có `kind` (`decide|send|do_elsewhere|provide|auto`), `action_code`, `instruction`.
- `PARTNER_SOURCE = 'reference/merchant_provider_contracts.csv'`; profile map key `(provider_code, method_code)`. `VPBANK_SOURCE = 'docs/vpbank-merchant-services-snapshot.md'`; `VPBankProfile` có `product`, `name`, `description`, `methods`, `channels`, `fee`, `settlement_sla`, `eligibility`, `reconciliation_export`, `source`, `as_of`; keys `MerchantQR`, `POS/SmartPOS`, `SoftPOS`, `EcomPay`.
- `PARAMETERS` map name -> `Parameter(value, rationale, source)` (TypedDict): `recurring_min_cases=2`, `recurring_window_days=30`, `concentration_min_n=10`, `concentration_wilson_z=1.96`, `concentration_rule='wilson_lower_bound_gt_overall_rate'`, `major_amount_vnd=1000000`, `major_includes_customer_money=True`, `history_cutoff='2026-10-31'`, `similar_case_k=5`, `annual_cost_of_capital=0.12`, `chargeback_assumed_response_business_days=5`.
- Handler nhận `fn(match, query, body, principal)` với `match` là tuple capture groups và `query` từ `parse_qs`. Method không body nhận `{}`; POST/PUT/PATCH/DELETE JSON object, giới hạn `MAX_BODY = 64 * 1024`. Route dùng `require(...)` để scope merchant; `PermissionError` -> 403, `VersionConflict` -> 409. `HttpError` import từ registry hoặc từ `backend.api.server` (cùng class). Route P1 cần parse/kiểm input và chỉ gọi domain API sau authorize.

### Kiểm thử và việc P1

- P0: 41 test pass (14 API, gồm legacy, danh tính, auto-discovery, stale approval 409 và giới hạn 64 KiB; 27 tests agents/governance/catalog/zones/contracts/database). API chạy với discovery giới hạn legacy + route thử nghiệm khi P1 đang viết, dùng SQLite tạm và HTTP loopback; không gọi mạng ngoài.
- Lần chạy full đầu gặp hai lỗi collection tạm thời trong lúc P1 đang viết: thiếu `backend.optimization.api.recommend` và trùng basename `optimization/test_domain.py` / `resolution/test_domain.py`. Lần sau đã collect được và bắt invariant cấm ID BTC trong Python backend; đưa demo memberships vào `src/backend/api/demo-stores.txt` làm cấu hình duy nhất, không sửa invariant hay P1.
- Kết quả cuối: `python -m pytest -q` với `FINORA_AI_MODE=off`: **192 passed, 1 skipped** (test live AI cần opt-in). Không còn lỗi P1 trong lần chạy này.
