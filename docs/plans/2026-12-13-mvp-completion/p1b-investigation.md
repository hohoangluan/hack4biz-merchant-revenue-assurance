# P1b — Investigation (C03 AI Verification + C04 Human Verification)

Đọc: `00-overview.md`, Result note `p0-foundation.md`, `docs/components/c03-ai-verification.md`, `docs/components/c04-human-verification.md` (toàn bộ), C11 §4 S02 (AI output validation), redirection design §7.3 và §10. Code: `backend/contracts`, `backend/agents`, `backend/governance`, `backend/knowledge/api.py` (stub, P1a đang làm song song — chỉ gọi qua chữ ký trong stub), `backend/financial_intelligence/*`.

Phạm vi file: `src/backend/investigation/**`, `src/backend/agents/prompts/investigation.v1.md` (+ `human_questions.v1.md` nếu cần), `src/backend/api/routes/investigation.py`, `tests/backend/investigation/**`.

## Việc

1. **Tools** (`tools.py`, chỉ đọc, scope merchant, có allowlist trường, PII đã che): `read_trace(case_key)`, `read_records(ref_list, fields)`, `search_link_candidates(case_key)` (ứng viên liên kết/ID xung đột từ matching C02), `read_policy(contract_id|code)`, `search_knowledge(subject)`, `find_similar_cases(case_key)`, `list_alerts()`. Mỗi lần gọi ghi vào trace và vào tập `allowed_records` (dữ liệu đã đưa agent) để validation.
2. **Agent** (`agent.py`): tool loop qua `agents.runner` (≤6 vòng), prompt `investigation.v1.md` (system prompt tiếng Việt cho đầu ra, rõ vai trò: không đổi số tiền/hạn/trạng thái, tìm bằng chứng ủng hộ **và mâu thuẫn**, dữ liệu còn thiếu + ai giữ, phân biệt vị trí lệch với nguyên nhân, nhận ra khi tri thức/case tương tự gợi ý nguyên nhân khác, viết hai bản giải thích kế toán/chủ shop, câu hỏi đúng chỗ, giả thuyết cho kho tri thức; JSON schema; 2 ví dụ ngắn; edge cases). Đầu ra `InvestigationReport` (contracts).
3. **Validation** (`validate.py`, dùng `governance.validation`): kiểm từng claim ở **mức quan hệ** (ref tồn tại, trong scope, thuộc `allowed_records`; field có trong bản ghi; giá trị/quan hệ đúng). Claim sai → `rejected_claims` kèm lý do. `amount_at_stake_vnd` và `cause_status` luôn chép từ engine; AI cố nâng status hoặc đổi tiền → bỏ. Không còn claim hợp lệ → **báo cáo dự phòng từ template** (`fallback.py`, tất định, dựa trên finding/trace/playbook), `source=fallback`. Ở case rõ ràng AI không thêm được gì → báo cáo ghi rõ "AI không có thêm phát hiện".
4. **Cache & lưu**: cache key theo 00-overview §7; lưu Z4a kind `InvestigationReport` (author `investigation`), emit `InvestigationCompleted{case_key, report_id, proposed_hypotheses}` (P2 route sang knowledge). `investigation.api.get_report`, `run_investigation(store, ctx, release, case_key, llm, as_of)`, `precompute(store, ctx, release, case_keys)`.
5. **C04 Human verification** (`human.py`): câu hỏi cho kế toán = `VerificationTask` của release C02 (nếu có) + `questions_for_accountant` đã lọc (không hỏi điều dữ liệu đã trả lời; release mới giải quyết gap → retire câu hỏi, không hỏi lại). `record_disposition(store, principal, case_key, disposition, corrected_code, note, save_as_knowledge)` → Z4b, quyền `dispose`, audit, emit `HumanDispositionRecorded`. Disposition hiển thị **song song** với kết quả engine, không ghi đè `cause_status`; lời xác nhận không thành `record_backed`.
6. **Routes**: `GET /api/merchants/{mid}/cases/{case_key}/investigation` (đọc cache/Z4a), `POST .../investigation/run` (chạy lại; `?mode=fallback` cho ablation), `GET .../questions`, `POST .../disposition`, `GET .../trace`.

## Test bắt buộc
- ScriptedLLM: claim đúng giữ; claim ref ngoài scope / field không có / giá trị sai → bị loại; AI đổi số tiền → bỏ; AI nâng `cause_status` → bỏ; mọi claim sai → fallback; vượt vòng → fallback.
- PII không có trong messages gửi LLM (kiểm tên/điện thoại người mua thật của ORD-00047, ORD-00373).
- Ba tình huống BTC (ORD-00047 MCH-018, ORD-00373 MCH-011, ORD-02186 MCH-018) chạy cả AI (scripted) và fallback, báo cáo hợp lệ; ORD-02186 không bị coi là thất thoát.
- Disposition: kế toán ghi được; chủ shop không có quyền `dispose` thì 403 (theo C11 matrix P0); disposition không đổi `cause_status`.
- Một smoke test thật với LLM **chỉ chạy khi** `FINORA_LIVE_AI=1` (mặc định skip).

## Result note

### Đã làm và quyết định L3

- C03 chạy prompt tiếng Việt `investigation.v1.md` qua runtime P0, tối đa 6 vòng, 6 tool reads và timeout 15 giây. Evidence gateway bind merchant, case, release, snapshot và policy; chỉ cung cấp trường allowlist, không đưa mô tả nguồn/PII vào prompt. Candidate link và conflict giữ nhãn C02. Ref `trace:<n>`/`link:<n>` chỉ có nghĩa trong report đã pin; nội dung C14 chỉ là ngữ cảnh, không vào `allowed_records`.
- C11 kiểm ref, field và quan hệ theo đúng projection đã gửi. Statement được dựng lại từ quan hệ, không lấy lời AI làm fact; diễn giải AI có nhãn cần kiểm tra, không dùng cho handoff. Claim sai bị loại; sai số tiền/mã/nâng trạng thái không được áp và không dùng phần diễn giải phụ thuộc. Không còn claim hợp lệ thì fallback bằng finding, bước lệch và checklist playbook; tiền đang về luôn giữ nhãn không thất thoát.
- Z4a `InvestigationReport` author `investigation`: case key là active pointer, lịch sử append-only/CAS; cache chỉ tái dùng report đã kiểm, không cache raw LLM candidate. Khóa gồm case/release/finding versions, `as_of`, Z11 (`item`, `release_view`, `negative_transfer`), policy/playbook, prompt và model. `cached` tái dùng, `live` bỏ qua, `off` fallback. `?mode=fallback` lưu riêng dưới `<case_key>/fallback`, không thay báo cáo chuẩn hoặc emit event cho C14.
- C04 dùng task hiện hành của C02 và hint theo cặp ref/field thực sự còn null. Hints bản cũ hết hiệu lực khi release đổi, không yêu cầu trả lời tiếp; `unknown` là lựa chọn hợp lệ. Ghi disposition là lời xác nhận `human_confirmed` vào Z4b, không sửa C02 và không thay cho approval. Quyền đúng matrix P0: accountant/owner có assignment được `dispose`; owner không có assignment và manager chỉ có quyền đọc bị 403.

### Thu gọn so với L2

- Một lượt đồng bộ + một báo cáo; chưa có `EvidenceProposal`/feedback loop để C02 tái đánh giá, dispatch/continuation ledger, đo token/chi phí, hay commit atomic xuyên artifact/audit/outbox. AI hints là projection theo release, không có queue nhắc hạn, revision đáp án, nhập file hay workflow xử lý lời khai mâu thuẫn. Disposition giữ lịch sử và gắn release trong payload, chỉ để đọc song song.
- HTTP dùng view DB để xác định release hiện hành, dựng lại evidence từ pipeline merchant và từ chối (409) nếu không tái tạo đúng release; không tự chạy publish. GET report không chạy model, trả 404 nếu chưa có report cho release hiện hành. P2 nên cung cấp binding snapshot/release đã commit, tránh dựng lại từ file khi nguồn đã đổi.

### Public API và bàn giao P2

```python
# backend.investigation.api
get_report(store, merchant_id: str, case_key: str) -> InvestigationReport | None
run_investigation(store, ctx, release, case_key: str, llm: LLM | None, as_of: str | date | datetime,
                  *, mode=None, force: bool = False) -> InvestigationReport
precompute(store, ctx, release, case_keys: Iterable[str]) -> list[InvestigationReport]

# backend.investigation.human
get_questions(scope: CaseScope, report: InvestigationReport | None = None) -> list[dict]
get_disposition(store, merchant_id: str, case_key: str) -> HumanDisposition | None
record_disposition(store, principal, case_key: str, disposition, corrected_code: str | None,
                   note: str, save_as_knowledge: bool, *, case: CaseRef | None = None,
                   allowed_codes=None, known_pii=()) -> HumanDisposition
```

- Mount qua registry P0 dưới `/api/merchants/{mid}/cases/{case_key}`: GET `/investigation` → `{report, disposition}`, POST `/investigation/run` → `{report}`, GET `/questions` → `{questions}`, POST `/disposition` → `{disposition, cause_status}`, GET `/trace` → `{case_key, release_id, trace}`. Route authorize trước đọc; gọi in-process chỉ với scope service tin cậy. Truyền `case` hiện hành cho `record_disposition` nếu chưa có report; signature tối thiểu chỉ resolve khi có đúng một report trong assignments.
- Sau commit, `InvestigationCompleted` mang `case_key`, `report_id`, `release_id`, `proposed_hypotheses` (`code`, `statement`, `refs`). P2 đối chiếu release và gửi C14 như pending candidate, không ghi fact; nếu cần, dịch ref nội bộ về source refs. `knowledge_used` giữ `item_id@version` để C14 có thể đo negative transfer. `HumanDispositionRecorded` có `case_key`, `release_id`, `version`, `actor`, `role`, `at`, `disposition`, `corrected_code`, `save_as_knowledge`, `evidence_basis`. P2 đọc đúng Z4b version nếu cần note; không chuyển lời khai thành `record_backed`, không tạo knowledge từ note khi chưa opt in. Consumer nên dedup theo report ID hoặc disposition version.

### Kiểm thử

- Investigation: 9 pass, 1 skip. Cả ba case BTC chạy scripted AI và fallback; kiểm quan hệ sai, PII, scope, vòng, cache, retirement, disposition HTTP 403 và nhãn tiền đang về.
- Full `FINORA_AI_MODE=off` / `python -m pytest -q`: 192 pass, 1 skip. Không chạy smoke/report live vì chưa opt in `FINORA_LIVE_AI=1`; không có mẫu live để báo cáo.
