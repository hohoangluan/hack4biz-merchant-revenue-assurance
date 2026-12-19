# P1a — Business Knowledge (C14)

Đọc: `00-overview.md`, Result note của `p0-foundation.md`, `docs/components/c14-business-knowledge.md` (toàn bộ), redirection design §7.2 và §10, C12 §4 (tham số cảnh báo S07). Code: `backend/contracts`, `backend/shared_state/zones.py`, `backend/policy_catalog/*`, `backend/financial_intelligence/{context.py,engine.py,analytics.py}`, `backend/data_integration/{models.py,snapshot.py}`.

Phạm vi file: `src/backend/knowledge/**`, `src/backend/api/routes/knowledge.py`, `tests/backend/knowledge/**`, được phép thêm **file mới** `src/backend/data_integration/time_slice.py` nếu C02 chưa lọc bản ghi theo `as_of` (lọc snapshot: chỉ giữ bản ghi có thời điểm sự kiện ≤ mốc; ghi rõ trường thời gian dùng cho từng bảng). Không sửa file khác; cần thì ghi vào Result note.

## Việc (theo C14 S01–S06)

1. **S01 Business profile** (`profile.py`): kênh, đối tác, hợp đồng hiệu lực, loại merchant (household/company), tài khoản ngân hàng, từ snapshot + policy. Không chứa PII người mua.
2. **S02 Harvest** (`harvest.py`):
   - `policy` tier: từ C12 (hợp đồng, SLA/cut-off, playbook, hồ sơ đối tác) — `evidence_basis=policy_source`, `source_refs` trỏ hợp đồng/điều khoản.
   - `observed` tier, **lịch sử quan sát được**: chạy engine tại mốc H (`parameters` C12, mặc định 2026-10-31) trên snapshot cắt thời gian, so từng finding ngoại lệ tại H với release cuối kỳ → kết cục: `self_arrived_after_days`, `partner_adjusted`, `still_open`. Gom theo cơ chế (mã, đối tác, kênh, bước lệch) thành KnowledgeItem có cỡ mẫu (“quan sát được 3/4 case tự về sau trung vị 4 ngày làm việc”). Không bịa hành động xử lý.
   - Không bao giờ tạo `verified` từ code/AI.
3. **S03 Confirmation & lifecycle** (`lifecycle.py`): `submit_candidate(store, merchant_id, candidate, author)` (hypothesis từ AI hoặc ghi chú/disposition của người → `pending`), `confirm(store, principal, item_id, version)` → `verified` + `confirmed_by` + audit (chỉ người, qua governance permission `confirm_knowledge`), `reject`, `add_business_note` (người viết → `verified` `human_confirmed`), sửa = bản mới + bản cũ `superseded`, `expire_on_policy_change(policy_version)` và hết `valid_to` → `expired`. Mâu thuẫn (kế toán sửa nguyên nhân trái tri thức gợi ý) → cờ `needs_review` + đếm negative transfer.
4. **S04 Pattern alerts** (`alerts.py`): ba loại, tham số từ C12 `parameters`:
   - `recurring`: cùng cơ chế (mã + bên chịu trách nhiệm + bước lệch) ≥2 case trong 30 ngày.
   - `channel_concentration`: n ≥ 10 đơn của kênh và cận dưới Wilson 95% của tỷ lệ ngoại lệ kênh > tỷ lệ chung merchant.
   - `major_incident`: một case hoặc nhóm ≥ 1.000.000đ, hoặc tiền khách.
   Cảnh báo do code tạo; AI không tạo. `escalate(store, principal, alert_id)` (kế toán “Báo chủ shop”) ghi `escalated_to_owner_by`.
5. **S05 Retrieval** (`retrieval.py`), thay stub `knowledge.api`: `search_knowledge(..., as_of)` chỉ trả item `valid_from ≤ as_of`, status active/verified, đúng merchant; observed chỉ tính bằng dữ liệu ≤ as_of. `find_similar_cases(..., k)`: điểm có trọng số trên đặc trưng có cấu trúc (mã, đối tác, kênh, nhóm số tiền, bước lệch, ngày trong chu kỳ payout), top-k kèm `matched_features`, chỉ trong một merchant, không vector DB. `list_alerts`.
6. **S06 Quality** (`quality.py`): hàm tính Precision@K cho bộ nhãn, đếm negative transfer, coverage — để P5 dùng.
7. **Build** `build_knowledge(store, ctx, release, as_of)` idempotent (retry không tạo bản trùng) — P2 gọi sau mỗi release; ghi Z11 qua ZoneStore author `knowledge`; emit `KnowledgeUpdated`.
8. **Routes** (`api/routes/knowledge.py`), kiểm quyền qua governance:
   `GET /api/merchants/{mid}/knowledge?status=&tier=`, `POST .../knowledge/{item_id}/confirm|reject`, `POST .../knowledge/notes`, `GET .../alerts`, `POST .../alerts/{id}/escalate`, `GET .../cases/{case_key}/similar`, `GET .../business-profile`.

## Test bắt buộc (C14 §10 + freeze record fixture bổ sung)
AI/code không tạo được `verified`; truy xuất chéo merchant bị chặn; case trước mốc H không thấy tri thức sau H; đổi hợp đồng làm tri thức liên quan `expired`; knowledge lỗi thì luồng chính vẫn chạy (hàm build bắt lỗi, trả trạng thái degraded); build hai lần không nhân đôi; ba loại cảnh báo trên dataset thật (in ra số lượng mỗi loại cho MCH-018, MCH-011 trong Result note; tìm một vấn đề lặp lại thật hoặc rủi ro tập trung đạt ngưỡng để làm tình huống demo thứ 4 — ghi order/merchant đề xuất).

## Result note

### Bàn giao

- S01–S06 tại `backend.knowledge`: hồ sơ merchant và tài khoản đã che, hợp đồng/SLA/playbook/hồ sơ quy trình đối tác từ C12, cohort C02 tại H, vòng đời item có CAS và audit C11, ba cảnh báo, tìm case tương tự, Precision@K/coverage/negative transfer. Tất cả artifact thuộc Z11, author `knowledge`. Build lỗi trả `degraded`; không rollback C02. Retry giữ bản đã ghi và chỉ phát `KnowledgeUpdated` nếu build key chưa có trong outbox.
- `backend.api.routes.knowledge` đăng ký đủ route §8. Các GET nhận `as_of` tùy chọn; GET tri thức trả `items`, similar trả `similar_cases`, alerts trả `alerts`, hồ sơ trả `profile`. Confirm/reject yêu cầu `version`; confirm nhận `edits`. Kế toán xem mọi cảnh báo, chủ chỉ thấy cảnh báo đã báo chủ hoặc sự cố lớn có tiền khách. Auth trước truy xuất; version cũ → 409 qua registry P0.

### Thu gọn L2 và quyết định L3

- Dùng kho chung, không thêm bảng hay vector DB. Z11 `item` lưu tier/trạng thái/phiên bản; `release_view/current` lưu profile, case index và cảnh báo của lần build; `alert_escalation` và `negative_transfer` lưu riêng. CAS theo artifact; outbox/audit tách transaction. P2 chạy tuần tự theo merchant; không giả định atomic commit xuyên nhiều artifact. Ở thời điểm đọc cũ, chọn phiên bản có hiệu lực lúc đó; không backdate cohort/tri thức đã xác nhận. Sửa mục đã xác nhận dùng phiên bản mới, `item_history` chiếu bản nội dung cũ thành `superseded`.
- Replay tại H = **31/10/2026** theo C12. Mốc thời gian: `merchants.onboarded_date`, `sales_orders.order_time` (che trạng thái OMS cuối kỳ, chỉ khôi phục giao/hủy/invoice có thời điểm phù hợp), `order_lines` theo đơn cha; `payments.initiated_at` và `completed_at` nếu có; `refunds.requested_at` và `completed_at` nếu có; `cod_shipments.picked_at` (che giao/nộp về sau); `settlements.settlement_date` (che trạng thái trả tiền chưa xảy ra), `settlement_lines` theo batch cha; `bank_statement.booking_date`, `bank_accounts.opening_date`, `gl_journal.posted_at`, `ar_subledger.updated_at`, `cash_drawer_daily.business_date`, `ops_tickets.opened_at` và `updated_at` nếu có. Hợp đồng theo `effective_from`; reference không có thời điểm dùng policy pin của build. Cắt cửa sổ coverage và bỏ evidence/decision cuối kỳ khỏi replay. Đây là replay theo thời gian sự kiện, không phải lịch sử ingest hay lịch sử sửa từng field của export BTC.
- Mẫu là case × đơn × mã đã được `case_refs` liên kết, gom theo mã/đối tác/kênh/bước lệch. Ca payout chỉ ghi `self_arrived_after_days` khi ngoại lệ cũ không còn, C02 ghi nhận tiền về và có credit sau H; `partner_adjusted` cần dòng adjustment dương từ đúng đối tác trong batch có bank credit và không còn mã ngoại lệ. Nếu thiếu chứng cứ, `still_open` nghĩa là chưa chứng minh kết quả, không kết luận đã xử lý hay lỗi còn chắc chắn tồn tại. Độ trễ là ngày làm việc sau hạn có grace (fallback H nếu không có hạn); dưới 3 mẫu không dùng để gợi ý chờ. Không suy ra Finora đã can thiệp. Chưa harvest trực tiếp Z6/Z7/Z9 hay chạy ablation.
- C12 cấp ngưỡng và provenance. Lặp lại đếm case độc lập theo mã/bên chịu trách nhiệm/bước lệch trong 30 ngày tính cả ngày `as_of`, dùng ngày đơn làm proxy; concentration đếm đơn ngoại lệ duy nhất trên toàn cửa sổ release, Wilson 95%; major dùng số tiền C02, không dùng ngưỡng duyệt C11. Khi một case đã có major riêng, không tạo major nhóm có cùng case. Similarity exact match mã/đối tác/kênh/bước lệch/nhóm số tiền/ngày trong chu kỳ với trọng số `35/20/15/15/10/5`, k mặc định C12; không tính giá trị thiếu là khớp, không lấy case cùng ngày hoặc mới hơn.
- Thay điều khoản được so bằng fingerprint C12 theo đối tác/phương thức/rail, expire mục chạm scope, không làm mất lịch sử. Không đặt `valid_to` ngầm; hợp đồng theo ngày hiệu lực C12, note có thể có ngày/mốc hết hiệu lực. Theo yêu cầu phase, **ghi chú của người có quyền** đi thẳng vào `verified/human_confirmed`; giả thuyết và disposition lưu tri thức đi qua `pending`. Chủ xác nhận mục bối cảnh (`business_context`, `goal`, `constraint`, `channel_decision`); kế toán xác nhận nghiệp vụ. `confirmed_by` dùng account ID có tên trong C11; AI không giữ principal. Ghi chú tự do phải là kiến thức vận hành không chứa PII; áp dụng bộ che P0, không đính bản ghi khách vào note.

### API và tích hợp P2/P5

`AsOf = str | date | datetime`; timestamp phải có offset. Các hàm domain nội bộ nhận merchant đã xác thực; không đưa trực tiếp vào AI tool mà không scope/allowlist.

```text
build_knowledge(store, ctx, release, as_of, *, dataset=None) -> dict
search_knowledge(store, merchant_id, subject, as_of, limit) -> list[dict]
find_similar_cases(store, merchant_id, case_ref: CaseRef | str, as_of, k=None) -> list[SimilarCase]
list_alerts(store, merchant_id, as_of) -> list[PatternAlert]
profile(store, merchant_id, as_of=None) -> dict | None
submit_candidate(store, merchant_id, candidate: Mapping | KnowledgeItem, author) -> KnowledgeItem
confirm(store, principal, item_id, version, *, merchant_id=None, edits=None) -> KnowledgeItem
reject(store, principal, item_id, version, reason='', *, merchant_id=None) -> KnowledgeItem
add_business_note(store, principal, merchant_id, note: Mapping) -> KnowledgeItem
escalate(store, principal, alert_id, *, merchant_id=None) -> PatternAlert
lifecycle.revise(store, principal, item_id, version, edits, *, merchant_id=None) -> KnowledgeItem
lifecycle.item_history(store, merchant_id, item_id) -> list[dict]
lifecycle.expire_on_policy_change(store, merchant_id, policy_version, *, changed_subjects, as_of=None, build_key=None) -> int
lifecycle.expire_due(store, merchant_id, as_of) -> int
lifecycle.record_disposition(store, principal, merchant_id, disposition, knowledge_used) -> list[str]
quality.precision_at_k(ranked, relevant, k) -> float
quality.coverage(results) -> float
quality.count_negative_transfer(store, merchant_id, item_id=None) -> int
```

- P2 gọi build **sau** commit C02 với đúng `EvaluationContext`/release; truyền `dataset=api.dataset` nếu khác mặc định. Đọc `status` (`ok/degraded/stale`), tiếp tục luồng khi C14 degraded. Drain `KnowledgeUpdated` để refresh view, không tự sinh proposal mới. Build tự so fingerprint policy với lần trước.
- Route `InvestigationCompleted`/artifact tương ứng → `submit_candidate` với `{subject, statement, source_refs}` hoặc `{code, statement, refs}` từ report đã che. `HumanDispositionRecorded` → `record_disposition` để đếm mâu thuẫn, ưu tiên pin `knowledge_used` theo `item_id@version`; `save_as_knowledge` → `submit_candidate`. Tri thức là ngữ cảnh, không đưa `source_refs` của item vào `allowed_records` thay cho chứng từ. Với `CaseOutcomeRecorded`, refresh build khi có release C02 mới; kết quả Z6 có quy kết can thiệp và `MerchantContext` (profile `context_ref` hiện `None`) còn cần adapter committed refs tại P2. Màn chủ chỉ chiếu alert đã escalate hoặc major tiền khách.

### Kiểm và demo

| Merchant, tại cutoff BTC 02/12/2026 | Recurring | Channel concentration | Major incident |
|---|---:|---:|---:|
| MCH-018 | 0 | 0 | 0 |
| MCH-011 | 0 | 0 | 3 |
| MCH-025 | 0 | 1 | 2 |

- **Demo 4 ưu tiên:** replay **14/10/2026**, MCH-018, `ORD-00394` + `ORD-01107`: `SHIPPING_OMITTED`, ONEPAY, bước settlement; 2 case trong 30 ngày. Không còn cảnh báo lặp lại tại cutoff cuối kỳ. Nếu demo cần cùng cutoff với ba case chính, dùng MCH-025 kênh WEB: 8/25 đơn ngoại lệ, cận dưới Wilson 17,20% > 16,39% merchant; ví dụ `ORD-00175`. P2 cần cấp scope cửa hàng demo nếu dùng MCH-025, hoặc replay MCH-018 ở mốc trên; không đổi dataset.
- Cohort tại H của MCH-018 có 6 mẫu và MCH-011 có 7 mẫu: toàn bộ chưa có căn cứ đóng theo tiêu chí trên. Test fixture riêng kiểm đủ ba kết cục, không ghi kết cục mô phỏng vào dữ liệu BTC.
- `python -m pytest -q tests/backend/knowledge`: **12 passed**. Full `FINORA_AI_MODE=off`, `python -m pytest -q`: **191 passed, 1 skipped, 1 failed**. Lỗi ngoài scope P1a: `test_no_dataset_ids_hard_coded_in_engine` bắt literal merchant seed tại `src/backend/api/account.py:15` (P0); không sửa file P0. Skip là fixture live AI cần opt-in.
