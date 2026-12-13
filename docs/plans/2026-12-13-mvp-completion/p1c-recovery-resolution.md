# P1c — Recovery (C05) + Resolution Lifecycle (C06)

Đọc: `00-overview.md`, Result note `p0-foundation.md`, `docs/components/c05-recovery-agent.md`, `docs/components/c06-resolution-lifecycle.md` (toàn bộ), C11 §4 S02–S03, `docs/plans/2026-12-12-recovery-real-process-design.md` (toàn bộ — nguồn quy trình thật), redirection design §7.4. Code: `backend/contracts`, `backend/agents`, `backend/governance`, `backend/policy_catalog/{actions,playbooks,partners,parameters}.py`, `backend/investigation/api.py` và `backend/knowledge/api.py` (stub — P1a/P1b làm song song; chỉ dùng chữ ký, xử lý được khi trả rỗng/None).

Phạm vi file: `src/backend/recovery/**`, `src/backend/resolution/**`, `src/backend/agents/prompts/recovery.v1.md`, `src/backend/api/routes/{recovery,resolution}.py`, `tests/backend/{recovery,resolution}/**`.

## Recovery (C05)

1. **Tập hành động hợp lệ** (`actions.py`, code): từ case_ref + obligation + playbook C12: lọc theo mã, kênh, bên chịu trách nhiệm, trạng thái tiền. Tiền **đang trong hạn** → chỉ `wait_and_recheck` (recheck_on = hạn + 1 ngày làm việc ân hạn, lịch sandbox) hoặc `no_action`; **không bao giờ** đòi. Tiền khách (hoàn tiền chưa trả, trừ trùng) → `refund` theo **gross**, ưu tiên cao nhất. COD → đòi theo **net sau phí hãng**. Lệch sổ → `book_correction` (luôn 2 người duyệt). Chargeback → theo dõi deadline phản hồi.
2. **Agent** (`agent.py`): đọc case_ref, trace, InvestigationReport (nếu có), tri thức + case tương tự (nếu có: "3 case trước với hãng này tự về sau 4 ngày làm việc → đề xuất chờ đến ngày X"); **chỉ chọn trong tập hợp lệ**, so sánh phương án, viết lý do (trích tri thức), checklist chứng từ, hồ sơ nháp gửi đối tác (PII che). Prompt `recovery.v1.md` (JSON schema, ví dụ, guardrails, edge cases).
3. **Kiểm V01–V06** (`checks.py`, theo C05 §8 / C11 S02): action ∈ tập hợp lệ; `recoverable_vnd` = số từ obligation (không phải từ AI); basis đúng (net/gross); không đòi tiền đang trong hạn; không trùng hành động đang mở cùng `family` (guard V4-02); approval_requirement do `governance.approval` tính. Sai → loại đề xuất AI, dùng **đề xuất dự phòng tất định** (`fallback.py`, playbook).
4. **Ưu tiên** (`priority.py`): tiền khách → nguy cơ lỡ hạn (deadline chargeback, hạn khiếu nại) → số tiền.
5. Lưu Z5 kind `ResolutionProposal` (version tăng khi đề xuất lại; bản cũ superseded), emit `ResolutionPlanProposed` sau validation pass. `recovery.api.propose(store, ctx, release, case_key, llm, as_of)`, `get_proposal`.

## Resolution (C06)

1. **State machine** (`lifecycle.py`): `open → proposed → awaiting_approval → approved → sent_simulated | handed_off → awaiting_response → resolved | reopened`, nhánh `rejected`, `watching` (no_action/wait, có ngày kiểm lại), `no_action`. Chuyển trạng thái sai → lỗi rõ. Mỗi chuyển ghi audit.
2. **Duyệt** qua `governance.approval.record_approval` (version-bound; đề xuất mới làm approval cũ không còn hiệu lực; bước 2 khác người bước 1). Gate lấy lại ngay trước handoff.
3. **Bàn giao / gửi mô phỏng** (`handoff.py`): chỉ sau đủ duyệt; tạo `HandoffRecord` bất biến, nội dung đã che PII, nhãn **"MÔ PHỎNG — Finora không gửi thật"**; emit `HandoffRecorded`. `report_progress` (kế toán ghi phản hồi đối tác — phản hồi mô phỏng không bao giờ tính là tiền về).
4. **Kết cục & quy kết thu hồi** (`outcome.py`): khi có release mới, đánh giá obligation: đã đủ tiền? phân loại `self_arrived` (về trước handoff hoặc không có hành động) / `after_intervention` (về sau handoff, không tham chiếu hồ sơ) / `attributed_recovery` (dòng tiền/điều chỉnh tham chiếu mã yêu cầu hoặc đúng phạm vi hồ sơ). Tiền tự về **không** tính là thu hồi. Watching quá ngày kiểm lại mà chưa về → reopen với đề xuất mới. Emit `CaseOutcomeRecorded` (P2 route sang knowledge `observed`).
5. Lưu Z6 (author `resolution`). `resolution.api`: `queue(store, merchant_id)` (sắp: tiền khách, hạn, rủi ro, số tiền), `get_case`, `approve`, `reject`, `handoff`, `report_progress`, `evaluate_outcomes(store, release)`.

## Routes
`GET /api/merchants/{mid}/queue`, `GET .../cases/{case_key}` (lifecycle + proposal + approvals), `POST .../cases/{case_key}/propose`, `POST .../proposals/{pid}/approve` body `{version, note}`, `POST .../proposals/{pid}/reject`, `POST .../cases/{case_key}/handoff`, `POST .../cases/{case_key}/progress`, `GET .../cases/{case_key}/audit`.

## Test bắt buộc
ORD-00047: COD quá hạn → đòi hãng theo net, số = obligation, cần duyệt theo ngưỡng thật; ORD-00373: tiền khách → refund gross, ưu tiên đầu queue; ORD-02186: wait_and_recheck/no_action, không đòi, có ngày kiểm lại; AI chọn hành động ngoài tập → fallback; AI đổi số tiền → bị loại; > 1.000.000đ hoặc sổ → 2 người khác nhau; cùng người duyệt 2 lần → 403; duyệt version cũ → 409; handoff trước khi đủ duyệt → lỗi; tiền về trước handoff → `self_arrived`, không tính thu hồi; idempotent (đề xuất lại không nhân đôi hành động đang mở).

## Result note

### Đã làm

- C05 lọc C12 action theo case, obligation, rail/kênh, đối tác, chứng cứ và hạn do C02 xác lập. COD dùng net; hoàn khách dùng gross và đứng đầu; tiền trong hạn chỉ có wait/no-action và ngày kiểm lại theo C02 hoặc ngày làm việc kế tiếp sau hạn đã gồm ân hạn. Chargeback thiếu hạn được gắn cờ; mốc review giả định chỉ tính từ ngày thông báo có chứng cứ, không thay hạn đối tác.
- Agent dùng P0 runtime/cache/PII, đọc trace, Investigation và Knowledge khi có; kiểm action, amount, basis, rationale slot và knowledge IDs. Fallback tất định dùng cùng tập hợp lệ. Draft dùng chứng từ trong scope và metadata nguồn playbook/đối tác. Ghi Z5 kind proposal (payload ResolutionProposal) và Z6 CaseLifecycle/HandoffRecord/ProgressRecord. Event sau commit; audit mỗi transition.
- C06 bind bản active, duyệt qua C11, chặn bản cũ/cùng người/merchant khác, kiểm lại chữ ký và quyền trước bàn giao. Handoff bất biến, retry cùng receipt; chỉ mô phỏng hoặc bàn giao để làm bên ngoài. Release mới có chứng cứ dương mới đóng; watch đến mốc mở lại. Tách tiền tự về, về sau can thiệp và có quy kết; chỉ ghi số thu hồi từ loại cuối cho tiền về merchant, giữ nhãn mô phỏng.

### Thu gọn L2 và quyết định L3

- Một action được chọn mỗi bản. Playbook expose checklist/steps; không thực thi nhiều bước, escalation hoặc cadence C10, chưa gộp hồ sơ xuyên case, merge/split alias hay partial slice. Chặn trùng theo merchant × family × obligation ID (case key cho việc phi tiền); không tự lặp hành động đã bàn giao. Action cùng mã có scope mơ hồ hoặc mapping có hai vế trùng nguồn thì yêu cầu review thay vì tự chọn/cộng hai lần.
- Thay orchestration intents và transaction liên zone bằng lệnh in-process tuần tự, khóa merchant cục bộ và CAS từng artifact/active proposal. C11 sở hữu rule và chữ ký; C06 chiếu trạng thái từ approval records. Chưa có repair cho lỗi giữa commit Z5/Z6/Z9/audit/outbox.
- Rationale/draft dùng slot đã kiểm, không tiếp nhận văn bản tự do lách kiểm số tiền/trạng thái/PII. Knowledge và case tương tự là ngữ cảnh; không tự tạo hạn chờ mới. Không coi phản hồi ghi tay hay ticket là bằng chứng, không bịa đích/hạn đối tác.
- C02 chưa phát hành OutcomeVerified native cho các nhánh. Với payout một order, dùng trạng thái received và số phân bổ C02, đối chiếu ref ngân hàng khi có context. Sau handoff, nếu thiếu giờ/tương quan thì giữ attribution chưa rõ, không suy từ ngày ingest. Refund/sổ cần evaluation rõ; không kết luận chỉ vì finding biến mất.

### API và tích hợp P2

- recovery.api.propose(store, ctx, release, case_key, llm, as_of, *, principal=None, ensure_current=None, dataset=None) -> ResolutionProposal; get_proposal(store, merchant_id, case_key, version=None) -> ResolutionProposal | None. Lệnh in-process tin cậy có thể bỏ principal; HTTP luôn kiểm principal trước đọc.
- resolution.api.sync_cases(store, release) -> list[dict]; queue(store, merchant_id) -> list[dict]; get_case(store, merchant_id, case_key, principal=None) -> dict | None. Detail trả proposal, approvals khi có principal, handoff và progress. Audit qua store.audit_trail(mid, case_key) sau kiểm quyền.
- approve/reject(store, merchant_id, principal, case_key, version, note='') -> ApprovalRecord; handoff(store, merchant_id, principal, case_key, release, *, at=None, resolve_approver=None) -> HandoffRecord; report_progress(store, merchant_id, principal, case_key, status, note='') -> dict; evaluate_outcomes(store, release, *, ctx=None) -> list[dict]. HTTP approve/reject tra proposal_id rồi bind version; 403 quyền, 409 stale/transition; handoff resolve quyền hiện hành.
- P2: cấp scoped EvaluationContext và release đã commit; adapter tạm dựng lại từ dataset rồi đối chiếu release ID. Gọi evaluate rồi sync khi có release mới; re-propose khi nhận CaseReopened do recheck nếu case còn tồn tại. Route CaseOutcomeRecorded sang C14 observed, giữ evidence_refs, attribution, simulated; không cộng dòng tự về/chưa biết.
- Cần C02/C01 phát OutcomeVerified theo merchant_id/release_id/case_key, exact obligation_ids, remaining_vnd=0, amount_vnd, effective_at có timezone, evidence_refs, optional request_ref/scope_key và simulated; xác nhận correlation/lineage từ chứng cứ đã commit, không lấy từ progress.

### Kiểm thử

- P1c: 16 test pass, gồm ba case BTC, hai chữ ký độc lập, stale version, book correction, handoff idempotent, watch reopen, tiền tự về và handlers in-process. Không gọi LLM thật.
- Full suite: 191 pass, 1 skip, 1 fail. Test no_dataset_ids_hard_coded_in_engine quét toàn backend và bắt demo merchant IDs ở cấu hình P0 src/backend/api/account.py:15; không sửa ngoài phạm vi pha.
