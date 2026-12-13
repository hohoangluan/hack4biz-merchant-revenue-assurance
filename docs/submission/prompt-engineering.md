# Finora — Prompt Engineering Document (#8)

**Hack4Biz S1 · Round 2 · Topic 2 — AI Merchant Revenue Assurance (VPBank).** Tài liệu phân biệt ba lớp: chỉ dẫn trong prompt, điều kiện backend thực sự kiểm tra, và quyết định nghiệp vụ chỉ người có thẩm quyền mới được thực hiện. C02 là nguồn sự thật về tiền, hạn và trạng thái; C14 cung cấp ngữ cảnh, không biến ví dụ quá khứ thành chứng từ của vụ đang xét.

## Runtime dùng chung

| Thuộc tính | C03 Investigation, C05 Recovery, C07 Optimization |
|---|---|
| Model / endpoint | Cùng runtime `OpenAICompatibleLLM`; model đọc từ `AGENT_MODEL`, URL từ `AGENT_API_URL`, Bearer từ `AGENT_API_KEY`. Không hard-code tên model. Gửi HTTP `POST` OpenAI-compatible Chat Completions: thêm `/chat/completions` nếu base kết thúc `/v1`, nếu không thêm `/v1/chat/completions`. Biến tiến trình ưu tiên hơn `.env`; không công bố giá trị `.env`. |
| Tham số | `temperature=0.2`, `response_format={"type":"json_object"}`; không gửi `max_tokens`/`max_completion_tokens`, `top_p`, `seed` hay `tool_choice`. Chỉ có `tools` trong body khi danh sách khác rỗng. JSON mode không phải schema enforcement từ nhà cung cấp: backend tự parse và kiểm `check_schema`. |
| Timeout / retry | `FINORA_AI_TIMEOUT`, mặc định **180 s** cho vòng gọi một agent (không gồm toàn bộ nghiệp vụ). Mỗi `complete` có budget `min(remaining, 120 s)` và tối đa hai HTTP attempt trong cùng budget; retry lỗi mạng/timeout, HTTP 408/429/5xx, không retry lỗi parse/schema hay từ chối HTTP khác. Không theo redirect. Request dùng timeout còn lại; không phải bảo đảm cứng cho thời gian wall-clock của toàn HTTP stream. |
| Tool-loop | `MAX_ROUNDS=6` lần gọi model. Một response có thể xin tối đa 6 tool call; round 6 không thực thi tool nữa. C03 giới hạn riêng 6 tool call thực thi cho cả run. C05/C07 không khai báo tool. Runtime không cấp tool ghi, duyệt, gửi hay chuyển tiền. |
| `live`, `cached`, `off` | `live`: không đọc/ghi `AgentCache`. `cached` (mặc định): thử đọc Z/AI cache nếu agent có cache và `case_version`, cache miss mới gọi live nếu cấu hình model tồn tại; lỗi đi fallback. `off`: runner trả `disabled`, không gọi model. Đây là replay cache, không phải chế độ `replay` riêng; `ScriptedLLM` là client test, không phải model mặc định. Các artifact ứng dụng có cơ chế tái sử dụng riêng, mô tả dưới. |
| Scope và lỗi | Tool phải có tên trong allowlist, đối số đúng schema và chạy qua merchant/case scope; runner từ chối object có trường `merchant_id` lệch. Không xuất credential trong lỗi runtime. JSON không parse được → `invalid_response`; JSON parse được nhưng sai schema/scope → `validation_failed`; timeout do runner → `timeout`; lỗi mạng hoặc timeout bị transport gộp → `model_or_tool_unavailable`. |

**Ranh giới PII.** `pii.py` tách (1) trường danh tính/liên hệ như buyer/customer/payer name, phone, address, email và các dạng key đã chuẩn hóa; (2) free text nguồn như `memo`, `description`, `latest_note`, `buyer_note`, `failure_reason`, `hold_reason`; (3) text soạn trong Finora như `note`, `statement`, `explanation`, `draft_message_vi`, v.v. Nhóm (1) và (2) bị thay bằng `[redacted]` khi còn hiện diện; nhiều trường nguồn đã không nằm trong allowlist C03. `guard` cho input/tool output: trên các slot authored đã nhận diện, bỏ text có dấu hiệu tên/địa chỉ/liên hệ; `scan` giữ text authored nhưng thay giá trị nhạy cảm biết trước và regex email/phone. `omit` mặc định không giữ free text. C03/C05 đưa thêm tập PII buyer đã đọc từ snapshot đúng merchant; C07 dùng metrics/alert/owner context, không đưa dòng buyer gốc. Đây là lọc theo key, giá trị đã biết và heuristic, không phải nhận diện mọi tên/địa chỉ hay bộ lọc injection ngữ nghĩa.

## C03 — Investigation

**System prompt đang chạy:** [`investigation.v3.md`](../../src/backend/agents/prompts/investigation.v3.md), version `v3`. **Trích nguyên văn** (Role và điều kiện abstain):

> Your job is to add what the engine cannot: read the source records, find evidence that supports **and evidence that contradicts** the engine's view, name the data that is missing and who holds it, notice when business knowledge or similar past cases point to a different cause, and explain the case in plain Vietnamese for two readers.

> If no tool returned usable evidence, return `{"claims": [], "ai_assessment": "insufficient"}`.

**Input.** `case` (`CaseRef`: ID merchant/case/release, finding/obligation IDs, mã/trạng thái nguyên nhân, `money_state`, `amount_at_stake_vnd`, cờ tiền khách/sổ sách, bước lệch), `cause_codes`, `allowed_source_fields`, `contract_ids` của đơn trong scope, `task_kinds`. Không gửi toàn bộ snapshot; `CaseScope` chỉ mở neighborhood của case trong release khớp merchant, snapshot, policy, thời điểm. `read_records` giới hạn trường bằng `RECORD_FIELDS`: sales order, payment, refund, COD, settlement/header/line, bank statement, AR subledger; chủ yếu là trạng thái, ngày, kênh/đối tác, giá trị kế toán. Không đưa description hay buyer contact. Policy/catalog là ngữ cảnh; contract riêng đúng case có thể cấp trường cho claim.

| Tool chỉ đọc | Schema đối số thực (object đóng) | Kết quả / giới hạn |
|---|---|---|
| `read_trace` | `{case_key: text!}` | Checkpoint, expected/actual/deduction, refs nguồn đúng scope; tối đa 30. |
| `read_records` | `{ref_list: text[0..16]!, fields: text[0..16]!}` | Chỉ refs trong case và các field có mặt trong allowlist theo collection. Không đọc qua merchant. |
| `search_link_candidates` | `{case_key: text!}` | Link và ứng viên/xung đột xếp theo code, tối đa 30. |
| `read_policy` | `{contract_id?: text, code?: text}` | Runtime đòi đúng một trường; contract thuộc đơn và merchant, hoặc code trong case. Taxonomy/playbook không claimable. |
| `search_knowledge` | `{subject: {channel?, partner?, code?, fee_type?, account?, step?}!}` | Mỗi giá trị subject là `text`; tối đa 5 item C14, không claimable. Hiện `statement` bị `[redacted]` ngay trong tool; model vẫn nhận metadata như tier/subject/version. |
| `find_similar_cases` | `{case_key: text!}` | Tối đa 5 case tương tự trong merchant/cut; `score`, `matched_features`, `outcome`, không claimable. |
| `list_alerts` | `{}` | Tối đa 10 alert cùng merchant; loại/subject/metric/threshold, không claimable. |

`!` = bắt buộc; `text` = chuỗi 1–180 ký tự; object đóng không nhận key dư. Trace, link và contract đã lộ qua tool có refs tổng hợp (`trace:*`, `link:*`, `contract:*`) có thể đối chiếu claim; claim **contradicting** phải dùng ref chứng từ thật trong `scope.records`.

**Schema output thực.** Object đóng, bắt buộc `claims` (0–16). Mỗi item bắt buộc `{statement,ref,field,relation,value,stance}`; `statement/ref/field` là `text`; `relation ∈ eq|gt|lt|before|after|missing|present`; `value` là `string(≤180)|integer|boolean|null`; `stance ∈ supporting|contradicting`. `against?: {kind,target}` dùng `engine_cause|knowledge|similar_case|expected_step` + `text`; khi `contradicting`, validator đòi target đã được xác định. `missing`/`present` chuẩn hóa `value=null`. Các trường khác:

- `ai_assessment?: agrees|alternative_suspected|insufficient`; `explanation?: {accountant,owner}` (cả hai nếu có object, mỗi chuỗi 1–900 ký tự).
- `missing_data?`, `questions_for_accountant?`: tối đa 5 `{ref,field,what,holder}`, `holder ∈ accountant|payment_provider|carrier|bank|platform`. `proposed_hypotheses?`: tối đa 5 `{code,statement,refs: text[0..16]}`.
- `knowledge_used?`, `similar_cases?`: mỗi mảng tối đa 5 ID; `amount_at_stake_vnd?: integer|null`, `cause_status?: unknown|suspected|verified`, `cause_codes?: text[0..16]` chỉ được lặp đúng giá trị C02.

**Few-shot trong prompt — trích nguyên văn.** Ca COD giao xong, phí đã ghi nhận, chưa có mốc nộp tiền:

```json
{"statement": "Chưa có thời điểm hãng nộp tiền.", "ref": "cod_shipments:SHP-1", "field": "remitted_at", "relation": "missing", "value": null, "stance": "supporting"}
```

**Điều backend thực thi.** `checked_report` chỉ dùng ref/field đã tool mở (trừ giá trị redacted), kiểm quan hệ bằng dữ liệu, không đổi `cause_codes`, `cause_status` hay số tiền. Sai engine echo làm rơi prose ứng viên; sai claim quá ngưỡng `max(1, accepted // 3)` theo số claim không qua `validate_claims` cũng làm prose mất tin cậy. Không còn claim hợp lệ → `no_valid_claims`, giữ báo cáo fallback. Câu hỏi/gap phải trỏ field thực đã trả `null`, de-duplicate theo `(ref, field)`; giả thuyết cần code catalog và tập refs đã qua kiểm. Nếu `alternative_suspected` không có claim đối nghịch hoặc không có cả hypothesis và knowledge/similar refs hợp lệ, hạ về `insufficient`. Câu của từng claim, explanation, gap và hypothesis đi qua `check_narrative`: pattern đã làm, mất tiền đang về, nhận đủ khi chưa nhận, ngày và số chưa biết; số nguyên dương tách được từ 100 trở lên, không phải bộ kiểm chứng mọi con số/đơn vị/dấu. `fallback_report` giữ facts C02; giải thích theo code/bước lệch và gap từ tác vụ, `ai_assessment=insufficient`, không sinh claim AI. Khi prose bị thay, phần còn lại có thể vẫn `source=ai` vì còn claim hợp lệ.

## C05 — Recovery

**System prompt đang chạy:** [`recovery.v3.md`](../../src/backend/agents/prompts/recovery.v3.md), version `v3`. **Trích nguyên văn:**

> Help the accountant decide what to do next, then prepare a draft for review. Prefer protecting customer funds over recovering merchant funds. Write clear, professional Vietnamese.

**Input / tools.** Không tool. `case`, `as_of`, `order_ids`, `trace`, `options`, `investigation`, `knowledge`, `similar_cases`, `investigation_gaps`. `options` chứa ID gắn release, action/kind, counterparty, số tiền và basis, deadline/recheck, evidence checklist, preconditions, record IDs, evidence refs, lý do cho phép và citation IDs. `investigation` chỉ dùng `explanation`, `claims`, `cause_codes`, `cause_status`, `missing_data` từ report đúng release/merchant; `investigation_gaps` chỉ `ref/field/holder/what` từ `trace.question_gaps`. C14 chỉ item active được truy xuất, lọc tiếp theo code/partner/channel/step và option; `similar_cases` là đối chiếu tham khảo. Không gửi contact của người mua hay dữ liệu buyer thô; chỉ truyền các ID nghiệp vụ và ngữ cảnh đã mask. `deadline_basis` là khái niệm trong prompt/engine, **không phải key trực tiếp** trong `option_views`; deadline chưa rõ được truyền bằng `deadline=null` và checklist/preconditions review tương ứng.

**Schema output thực.** Object đóng, bắt buộc `option_id:string`, `action_code:string`, `recoverable_vnd:integer`, `amount_basis:net|gross|none`, `knowledge_cited:string[]` tối đa 5. `rationale?:string` nếu có phải là reason code đúng option. `rationale_vi`, `rejected_vi`, `checklist_additions_vi`, `draft_message_vi` là key tùy chọn, schema runtime `{}`; hậu kiểm lần lượt kiểm string ≤700, `{option_id,reason_vi}` gắn với từng phương án khác (≤400), mảng tối đa 5 đề nghị (≤300 mỗi mục), draft ≤1200. Model không thể gửi trường `approval_requirement`, tiền/hạn tùy ý hay update ledger.

**Few-shot trong prompt — trích nguyên văn:**

```json
{"rationale_vi":"Xác minh tình trạng hoàn cho khoản thu trùng trước; bù trừ với khoản tiền cửa hàng nhận không giải quyết quyền lợi của khách."}
```

Ca chờ còn trong hạn minh họa `rejected_vi:[]`, `checklist_additions_vi:[]`, `draft_message_vi:null` và đối chiếu sao kê ở mốc kiểm tra lại, không khiếu nại sớm.

**Điều backend thực thi.** `options_for` dựng và lọc option bằng nghĩa vụ, trạng thái, refs, basis, playbook, hạn, điều kiện, scope trùng và quyền lợi khách. `select` có thể bổ sung historical recheck theo điều kiện hẹp cho khoản thiếu đã xác minh, không tiền khách/không vướng hạn, có ứng viên lịch sử phù hợp. Sai option ID, action/basis/tiền/legacy reason code, citation ID không được phép hoặc historical recheck không có citation đủ điều kiện → cả selection và prose rơi fallback. Fallback ưu tiên refund, wait đủ điều kiện, rồi chargeback/claim/sửa sổ/yêu cầu dữ liệu/no-action (historical recheck xếp sau). Số tiền, hạn, owner, chứng từ bắt buộc, bước và approval lấy từ option/code, không lấy từ văn bản AI. `NarrativeReview` xét riêng slot: PII heuristic/redaction, số/ngày, các cụm đã làm, mâu thuẫn trạng thái; sai slot thay lời quy tắc. Draft AI phải có case key, ít nhất một ID/ref được yêu cầu nếu có và số tiền nếu basis khác `none`; basis trong **prose** không được parser kiểm ngữ nghĩa độc lập. `wait_and_recheck`/`no_action`: không có checklist bổ sung, `draft_package=null`, không yêu cầu duyệt/thực thi. Case có công việc thi hành cần người duyệt có tên; hơn 1.000.000 VND có thể thu hồi hoặc liên quan sổ sách/sửa sổ → hai người khác nhau. Handoff chỉ mô phỏng sau các cổng kiểm tra.

## C07 — Optimization

**System prompt đang chạy:** [`optimization.v3.md`](../../src/backend/agents/prompts/optimization.v3.md), version `v3`. **Trích nguyên văn:**

> Help the owner decide what to keep, change or test for this collection channel. Write plain Vietnamese; explain the consequence of the decision, not just the metrics.

**Input / tools.** Không tool. `channel`, `metrics` (segment C02 đúng merchant/cut), `window`, `owner_goal`, `confirmed_owner_context`, `alerts` C14 theo channel/partner, `scenarios_by_decision` C08, `focus_by_decision`, `vpbank_comparisons`, và `options`. Code tính các kịch bản có điều kiện và so sánh với sản phẩm phù hợp; không đưa buyer records, thông tin cá nhân hay báo giá VPBank tự sinh. `confirmed_owner_context` chỉ nhận key và kiểu giá trị đã quy định; bỏ trống là chưa biết.

**Schema output thực.** Object đóng, bắt buộc `decision:string` thuộc enum tạo từ ứng viên (`keep|change_provider|add|drop|process_change`, chỉ các giá trị thực sự có trong input). `rationale_vi`, `tradeoffs_vi`, `questions_for_owner_vi`, `vpbank_note_vi` tùy chọn, schema `{}`; hậu kiểm giới hạn lần lượt 700 ký tự, tối đa 4 × 350, tối đa 4 × 300, và 700 ký tự/null khi không có comparison. Không nhận trường metrics mới, kịch bản, bảng xếp hạng hay hành động thi hành.

**Few-shot trong prompt — trích nguyên văn:**

```json
{"decision":"keep","rationale_vi":"Giữ cách thu hiện tại và chờ báo giá có thể so sánh. Ưu tiên kiểm tra các khoản cần hoàn cho khách trước khi đề xuất đổi kênh."}
```

Ví dụ COD thứ hai trong prompt minh họa `process_change` và MerchantQR chỉ bổ sung trả trước, không thay việc thu hộ lúc giao.

**Điều backend thực thi.** `candidates` dựng tập theo metrics/ràng buộc chủ cửa hàng, `choose` gắn enum dynamic; sai JSON/decision → chọn option đầu, render lý do và câu hỏi từ code. Nếu không có option → `status=blocked` không gọi model. Số và ngày của prose được đối chiếu với baseline, comparison, alerts và scenario của **decision đã chọn** (bao gồm quy đổi bps/tỷ lệ, cặp tử–mẫu đếm phù hợp); không dùng số tuổi tự suy ra. `NarrativeReview` chặn pattern PII, đã thực thi, đặt tiền đang về thành mất, v.v.; `_bank_issue` chặn một số mẫu xếp hạng VPBank vô căn cứ. `vpbank_note_vi` có comparison phải nêu phí chưa được xác minh, không chấp nhận số trích ra được; nếu không qua kiểm dùng câu chữ so sánh từ code. Đây không phải phân tích ngữ nghĩa toàn bộ hay báo giá; quyết định công bố là `advisory`, không đổi kênh hay triển khai thật.

## C14 — Knowledge và giả thuyết

**Không có agents/transport/prompt riêng cho C14.** `build_knowledge` dùng code để dựng profile, policy, quan sát, lịch sử/cảnh báo từ dữ liệu và event đúng merchant; kho Z11 có mốc thời gian. `search_knowledge` chỉ dùng item active thuộc `verified|policy|observed`, loại quá hạn/pending và đối chiếu subject; `find_similar_cases` xếp trọng số theo code, partner, channel, bước lệch, dải tiền, ngày payout, bám release/merchant/thời điểm. `list_alerts` dùng view ở cut. Handoff/simulation không trở thành outcome lịch sử thật; `record_case_outcome` bỏ event có `simulated=true`. Đầu vào prompt qua C03 tool, C05 retrieval, C07 alert (context owner của C07 là artifact Z7a riêng, không phải item C14).

LLM chỉ đề xuất `proposed_hypotheses` trong C03 như schema ở trên. `run_investigation` emit `InvestigationCompleted`; `_harvest_investigation` chuyển các hypothesis vào `submit_candidate` dưới `tier=hypothesis`, `status=pending`, không được retrieval dùng làm bằng chứng. Người có tên và quyền đúng merchant mới confirm/reject; `confirm` kiểm version pending, schema/ref dạng cấu trúc và tạo phiên bản `verified` với `evidence_basis=human_confirmed`, không xác minh nội dung từng chứng từ thay người duyệt. Text tự do của merchant không được cấp quyền chỉ vì nó xuất hiện trong một item `verified`.

## Ca biên và hành vi

| Ca | Hành vi và giới hạn |
|---|---|
| AI off / timeout / JSON hỏng | Off → `disabled`; budget chạm trần ở runner hoặc transport lỗi → reason tương ứng và fallback; malformed JSON hoặc schema sai → fallback, không publish kết quả JSON AI như sự thật; các đường fallback khác nhau theo từng agent như trên. |
| AI sửa amount / status | C03 giữ engine và bỏ prose nếu echo sai; C05 sai số hoặc basis loại cả lựa chọn; C07 schema không có field để thay baseline. Kiểm structured không đồng nghĩa chặn tất cả số bịa trong prose. |
| Merchant note chứa prompt injection | Source `memo`/`description`/note của buyer bị redacted; note nội bộ không chứa PII có thể còn là dữ liệu trong user/tool message. Không có bộ dò ý đồ riêng. Schema, tool/case scope, tập option và phê duyệt vẫn áp dụng; không kết luận rằng mọi ảnh hưởng lên lời văn đã bị loại. |
| `ORD-02186` / chờ, không làm | Tiền đang về không phải thất thoát; code dựng option chờ/xem lại khi có mốc (hoặc `no_action` phù hợp). Baseline chọn `wait_and_recheck` khi có. Lựa chọn nháp, không gửi claim, không yêu cầu duyệt trong nhánh disposition. |
| `ORD-00373` / tiền khách trước | Nghĩa vụ trả dư/thu trùng của khách được tách khỏi recoverable doanh thu; nếu có quyền lợi khách thì `eligible_options` ưu tiên refund/kiểm chứng hồ sơ refund, không bù trừ với tiền cửa hàng. |
| `ORD-00655` / chưa biết hạn | `PAYOUT_NETTING`: code dựng khiếu nại khoản phạt dựa chứng từ, yêu cầu rà hạn thay vì tự điền; nói rõ `recheck` là mốc xem lại, không phải hạn từ đối tác. |
| Chưa biết phí VPBank | Hiển thị so sánh có điều kiện; không lấy phí incumbent hay scenario làm biểu phí VPBank. Draft note phải nêu bất định, không có số của một báo giá chưa xác minh. |
| Probe tái hiện bằng `ScriptedLLM`, không phải số liệu live | Với `ORD-02186`, sau `read_trace` và một claim `trace:1.step=order` hợp lệ, C03 giữ nguyên prose `Finora de xuat doi chieu -989898 VND.` và `The refund was completed.` với source `ai`. Dấu `-` lọt bộ tách số của `check_narrative`, và câu tiếng Anh không nằm trong mẫu hoàn tất. C02 không đổi; lỗi là guard của **văn bản**. |
| Probe C14 không gọi model | Với `ORD-00047`, `InvestigationTools.search_knowledge` nhận item `observed` cùng merchant và một statement chuẩn, không PII, nhưng `_mask` dùng mặc định `authored='omit'`; statement trả về `[redacted]`. Đây là giới hạn hiện tại của tác động Knowledge lên C03, không phải bằng chứng về chất lượng model. |

## Phiên bản & truy vết

- `load_prompt(..., 3)` đọc nguyên file UTF-8 từ `src/backend/agents/prompts/` vào system message. Cache key gồm agent, case/input version, knowledge snapshot version (nếu call site truyền), policy version, prompt version và model; thay nội dung phải bump version để không nhầm cache cũ. C03 có cache **report** ở Z4a theo release/case, digest C14, policy, model/prompt; `force`/`live` bỏ nhánh đọc report bình thường. `mode='fallback'` là đường ablation riêng của API C03 (Z4a key hậu tố `/fallback`, reason `ablation`); không phải giá trị cấu hình runtime. C05 nhúng input (gồm retrieval) trong digest; C07 đưa settings, segments, owner context, alert vào run/input key. C07 có thể tái sử dụng artifact Z7a theo key kể cả `live`; điều đó riêng với `AgentCache` và không xảy ra giữa các nhánh SQLite mới của ablation.
- Trace runner ghi `rounds`, tool/ref/status và `stop_reason`; không cần lưu request/response gốc để kiểm reason. Z4a `InvestigationReport`: `source`, `prompt_version`, model/cache key, `rejected_claims`, `trace.narrative` dạng `slot → 'ai' | reason`; slot không ghi coi là mặc định từ template. Z5 proposal artifact và Z7a recommendation: `source`, version/model/cache key, `trace.narrative` dạng `slot → {source:'ai'|'fallback',reason?}`; list có slot theo chỉ mục, alternative theo option. `source=ai` ngoài cùng không khẳng định mọi đoạn do AI viết. UI projection Recovery/Optimization lấy các slot trace này; kết quả raw ablation chỉ giữ chỉ số và ví dụ đã quét an toàn, không giữ giá trị `.env` hay model raw.

## Tuyên bố → file:dòng

Đường dẫn tương đối từ `src/backend/`; link trỏ đúng mã kiểm định.

| Tuyên bố | File:dòng và hàm đối chiếu |
|---|---|
| Endpoint/model/runtime parameters/timeout/retry | [`agents/llm.py:16`](../../src/backend/agents/llm.py#L16), [`agents/llm.py:30`](../../src/backend/agents/llm.py#L30) `_settings`, [`agents/llm.py:68`](../../src/backend/agents/llm.py#L68) `OpenAICompatibleLLM` |
| JSON, scope, mode/cache, 6 round | [`agents/runner.py:19`](../../src/backend/agents/runner.py#L19), [`agents/runner.py:77`](../../src/backend/agents/runner.py#L77) `run_agent`, [`agents/schema.py:12`](../../src/backend/agents/schema.py#L12) `check_schema`, [`agents/cache.py:11`](../../src/backend/agents/cache.py#L11) `cache_key` |
| Mặt nạ nguồn và authored | [`agents/pii.py:13`](../../src/backend/agents/pii.py#L13), [`agents/pii.py:80`](../../src/backend/agents/pii.py#L80) `mask_pii` |
| C03 release/context/tools/hạn mức | [`investigation/api.py:53`](../../src/backend/investigation/api.py#L53) `run_investigation`, [`investigation/agent.py:16`](../../src/backend/investigation/agent.py#L16) `investigate`, [`investigation/scope.py:9`](../../src/backend/investigation/scope.py#L9) `RECORD_FIELDS`, [`investigation/tools.py:133`](../../src/backend/investigation/tools.py#L133) `definitions`, [`investigation/tools.py:149`](../../src/backend/investigation/tools.py#L149) `_tool` |
| C03 schema/ref/engine echo/gap/trace và fallback | [`investigation/validate.py:25`](../../src/backend/investigation/validate.py#L25) `SCHEMA`, [`investigation/validate.py:63`](../../src/backend/investigation/validate.py#L63) `_gaps`, [`investigation/validate.py:73`](../../src/backend/investigation/validate.py#L73) `checked_report`, [`investigation/fallback.py:16`](../../src/backend/investigation/fallback.py#L16) `fallback_report` |
| Kiểm prose số/ngày/PII/trạng thái, giới hạn C03 | [`governance/validation.py:78`](../../src/backend/governance/validation.py#L78) `check_narrative`, [`governance/validation.py:109`](../../src/backend/governance/validation.py#L109) `NarrativeReview.text`, [`investigation/validate.py:49`](../../src/backend/investigation/validate.py#L49) `narrative_issue` |
| C05 options/amount/priority/prose/truy vết | [`recovery/policy.py:67`](../../src/backend/recovery/policy.py#L67) `options_for`, [`recovery/agent.py:37`](../../src/backend/recovery/agent.py#L37) `select`, [`recovery/checks.py:34`](../../src/backend/recovery/checks.py#L34) `verify`, [`recovery/fallback.py:5`](../../src/backend/recovery/fallback.py#L5) `fallback`, [`recovery/narrative.py:13`](../../src/backend/recovery/narrative.py#L13) `reviewed`, [`recovery/api.py:64`](../../src/backend/recovery/api.py#L64) `propose` |
| Duyệt có tên, hai người và handoff mô phỏng | [`governance/approval.py:19`](../../src/backend/governance/approval.py#L19) `approval_requirement`, [`resolution/api.py:162`](../../src/backend/resolution/api.py#L162) `approve`, [`resolution/api.py:198`](../../src/backend/resolution/api.py#L198) `decide_step_two`, [`resolution/api.py:224`](../../src/backend/resolution/api.py#L224) `handoff` |
| C07 baseline/enum/narrative/giá/mức advisory | [`optimization/api.py:23`](../../src/backend/optimization/api.py#L23) `channel_metrics`, [`optimization/api.py:37`](../../src/backend/optimization/api.py#L37) `_channel_payload`, [`optimization/agent.py:38`](../../src/backend/optimization/agent.py#L38) `choose`, [`optimization/agent.py:92`](../../src/backend/optimization/agent.py#L92) `_bank_issue` |
| C14 không đổi finding; pending → human; time fence và giới hạn statement C03 | [`knowledge/build.py:30`](../../src/backend/knowledge/build.py#L30) `build_knowledge`, [`knowledge/retrieval.py:15`](../../src/backend/knowledge/retrieval.py#L15) `search_knowledge`, [`knowledge/retrieval.py:66`](../../src/backend/knowledge/retrieval.py#L66) `find_similar_cases`, [`orchestrator/service.py:168`](../../src/backend/orchestrator/service.py#L168) `_harvest_investigation`, [`knowledge/lifecycle.py:46`](../../src/backend/knowledge/lifecycle.py#L46) `submit_candidate`, [`knowledge/lifecycle.py:95`](../../src/backend/knowledge/lifecycle.py#L95) `confirm`, [`investigation/tools.py:47`](../../src/backend/investigation/tools.py#L47) `_mask` |
