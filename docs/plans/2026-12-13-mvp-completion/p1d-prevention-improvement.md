# P1d — Prevention & Improvement (C07) + Strategy Simulation (C08) + metrics kênh + VPBank

Đọc: `00-overview.md`, Result note `p0-foundation.md`, `docs/components/c07-prevention-improvement-agent.md`, `docs/components/c08-strategy-simulation.md` (toàn bộ), C02 phần analytics/baseline (C02 chỉ phát hành baseline quan sát; mọi giả định/kịch bản thuộc C08), đề bài §6.2 Analyze + Recommend, §6.3 VPBank, §7 merchant view MCH-018/MCH-011, App. B; dataset `docs/vpbank-merchant-services-snapshot.md`; redirection design §7.5. Code: `backend/financial_intelligence/analytics.py`, `backend/policy_catalog/{vpbank,parameters}.py`, `backend/agents`, `backend/contracts`.

Phạm vi file: `src/backend/prevention/**`, được sửa `src/backend/financial_intelligence/analytics.py` (chỉ thêm baseline **quan sát**, không giả định), `src/backend/agents/prompts/prevention.v1.md`, `src/backend/api/routes/prevention.py`, `tests/backend/prevention/**`.

## Việc

1. **Baseline quan sát theo merchant × kênh × đối tác** (C02 analytics): match rate, khấu trừ và **phí hiệu dụng**, tốc độ quyết toán (ngày làm việc thực tế vs SLA), chênh lệch chưa giải quyết, open exposure + ageing buckets, tách **doanh thu bán hàng / credit không phải bán hàng** (owner top-up, lãi, chuyển khoản không rõ nguồn — ghi nhận và phân loại, không loại bỏ), tiền về bình quân mỗi ngày `D`, xu hướng theo tuần. Mỗi tỷ lệ kèm **mẫu số và cỡ mẫu**. Doanh thu ≠ tiền thực nhận ≠ lợi nhuận (không có giá vốn).
2. **Scenario (C08)** (`simulation.py`): what-if có đơn vị thống nhất: vốn lưu động giải phóng một lần `D × Δt`; lợi ích chi phí vốn/năm `D × Δt × r` (r mặc định 12% App. B); chênh phí/năm = doanh thu năm kênh × chênh phí hiệu dụng. Mỗi số có nhãn `observed` | `assumed`. Không có giá thật → kịch bản low/base/high có điều kiện, không khẳng định lợi ích.
3. **Recommendation (C07)** (`recommend.py` + `agent.py`): mọi merchant, mỗi kênh: `keep | change_provider | add | drop | process_change` (vd VietQR/tài khoản định danh theo đơn để tự đối soát — BTC App. C), lợi/hại, điều kiện để đúng, **"Điều Finora không biết"** (câu hỏi cho chủ shop). Code quyết tập lựa chọn hợp lệ + số; AI viết lý do/so sánh và chọn trong tập; fallback tất định. Prompt `prevention.v1.md`.
4. **VPBank alternative (§6.3)** (`vpbank.py`): khi đề xuất nêu/giữ dịch vụ thu tiền không phải VPBank → sản phẩm VPBank gần nhất trong snapshot (MerchantQR, POS/SmartPOS, SoftPOS, EcomPay), so với lựa chọn đứng đầu, điều kiện để VPBank thành lựa chọn tốt hơn. Phí/tốc độ VPBank không có trong package → ghi "giả định" hoặc nguồn có ngày; **không dùng phí hợp đồng sandbox cho VPBank**. Xếp hạng trung thực: VPBank đứng đầu cần cùng chuẩn bằng chứng. Không cần cho hành động cấp đơn.
5. **Thích ứng**: `apply_owner_context(store, merchant_id, answers)` — câu trả lời chủ shop (qua orchestrator command `GoalsOrConstraintsChanged` ở P2) thay đổi đề xuất; đề xuất đã bị bác không quay lại khi bối cảnh không đổi.
6. Lưu Z7a (`StrategyRecommendation`) / Z7b (`ScenarioResult`, `VPBankComparison`), author `prevention`. `prevention.api`: `channel_metrics(ctx, release)`, `recommend(store, ctx, release, llm)`, `get_recommendations(store, merchant_id)`.
7. **Routes**: `GET /api/merchants/{mid}/channels` (metrics + trend), `GET .../recommendations`, `POST .../recommendations/run`.

## Test bắt buộc
MCH-018 và MCH-011 có đề xuất mọi kênh; nơi §6.3 áp dụng có VPBank alternative với nguồn snapshot + nhãn giả định phí; không có phí sandbox nào gán cho VPBank; mọi số trong scenario có nhãn; tỷ lệ có mẫu số; credit không phải bán hàng được tách; AI chọn ngoài tập → fallback; recommendation idempotent.

## Result note

### Đã làm

- C02 phát hành `release.metrics.channel_baseline` theo merchant × kênh bán × đối tác × phương thức. Giữ schema `by_provider_method` cũ. Baseline mới có match rate theo đơn và giá trị, khấu trừ, phí hiệu dụng, thời gian thực tế/SLA, số đơn ngoại lệ, exposure có dấu và bucket tuổi nợ tách thiếu/thừa, tiền về/ngày và xu hướng tuần. Owner funding, lãi và credit chưa xác định giữ nguyên số tiền nhưng không tính vào doanh thu.
- C08 tính ba kịch bản có điều kiện (`low/base/high`), theo ngày lịch cho `D × Δt`, tách vốn giải phóng một lần, chi phí vốn/năm và chênh phí/năm. C12 cấp mặc định 12%/năm. Không có báo giá VPBank: phí và SLA là `null` gắn nhãn `assumed`; snapshot 07/12/2026 chỉ chứng minh phạm vi dịch vụ, không chứng minh VPBank tốt hơn.
- C07 tạo tập lựa chọn theo code và câu trả lời chủ shop; AI chỉ chọn và sắp xếp câu lợi/hại đã kiểm, không sinh số liệu hay text tự do. Có fallback tất định, câu hỏi chưa biết, và loại quyết định bị bác. Z7a chứa `StrategyRecommendation`, `PreventionRun`, `PreventionContext`; Z7b chứa `ScenarioResult`, `VPBankComparison`. Mọi artifact ghi bằng author `prevention`, pin release và refs chính xác; chạy lại cùng input trả bản đã commit.
- HTTP có `GET /api/merchants/{mid}/channels`, `GET /api/merchants/{mid}/recommendations`, `POST /api/merchants/{mid}/recommendations/run`. Kiểm `read`/`propose` qua C11 trước khi đọc release, audit người bấm run. Đây chỉ là tư vấn trong Finora: không chọn kế hoạch, duyệt, triển khai hoặc chia sẻ dữ liệu với ngân hàng.

### Quyết định L3 và thu gọn L2

- Cohort là tuyến thanh toán chính mà C02 gắn cho từng đơn; không phân bổ lại các đơn nhiều capture sang các cohort khác. Match nghĩa là có bằng chứng khoản thu dương nối về đơn, không phải khớp tiền tuyệt đối; CASH không có payout denominator. `sales_revenue_vnd` là proxy doanh thu từ seller basis được giới hạn theo khoản thu thành công đầu tiên, loại đơn huỷ; không phải doanh thu ghi sổ, tiền về hay lợi nhuận. `receipts_vnd` là tiền ròng C02 gắn theo ngày hạch toán ngân hàng; phần tự giữ tại quầy không được giả định. Exposure lấy từ order state/finding, số chưa định lượng được có cỡ mẫu riêng; không coi in-transit là loss.
- Cùng cửa sổ lịch từ ngày đơn/tiền về đầu tới cuối đã quan sát, không vượt `as_of`. Phí lấy theo capture có đồng thời dòng sale và payment fee đã về ngân hàng; SLA so ngày hạch toán thực tế với ngày hợp đồng C02, không cộng grace vào điểm SLA. Ageing dùng `due_with_grace`. Kịch bản chỉ tính trên một segment đại diện/đang được đề xuất, không ngoại suy cả merchant; `D` cho mô phỏng loại đơn huỷ, trùng capture hoặc còn tiền phải trả khách. Biên minh họa −1/+1/+2 ngày và −25/+25/+50 bps, cắt tại 0 cho phí/thời gian đích. Annualization giả định volume ổn định; thiếu dữ liệu trả `null`.
- Mặc định giữ, trừ segment có ít nhất 3 ngoại lệ và tỷ lệ từ 10% thì ưu tiên phiên rà quy trình; đây là tín hiệu xếp hạng C07, không phải cảnh báo C14 hay ngưỡng duyệt. Chuyển/thêm/bỏ luôn có điều kiện; bỏ yêu cầu chủ shop xác nhận có tuyến thay thế và không có exposure mở/chưa rõ. Bối cảnh mới không tự xoá từ chối cũ; muốn cân nhắc lại phải bỏ chặn rõ ràng.
- Snapshot cho fit định tính; COD chỉ so MerchantQR cho nhóm trả trước, EcomPay không thay escrow sàn. Không xếp VPBank đứng đầu bằng giả định. Thu gọn L2: gọi đồng bộ, một lượt AI tối đa 10 giây/kênh, không tool loop nghiệp vụ hay budget ledger liên component. Chưa có thuật toán phân bổ lại tỷ trọng/fixed-tier fee, mục tiêu rollout, post-rollout monitoring hoặc consume C14 alerts; không tuyên bố ROI thực.

### Public API và bàn giao P2

```python
channel_metrics(ctx: EvaluationContext, release: FinancialStateRelease) -> dict
recommend(store: ZoneStore, ctx: EvaluationContext, release: FinancialStateRelease,
          llm: LLM | None, *, dataset: str | Path | None = None) -> list[dict]
get_recommendations(store: ZoneStore, merchant_id: str) -> list[dict]
apply_owner_context(store: ZoneStore, merchant_id: str, answers: dict[str, dict]) -> dict
simulate(metrics: dict[str, dict], window_days: int | None, *, capital_rate: Decimal = DEFAULT_CAPITAL_RATE) -> list[dict]
```

- `GoalsOrConstraintsChanged` ở P2 xác thực `set_context`, ghi nguồn xác nhận/actor và context gốc trong Z8, rồi gọi `apply_owner_context`. `answers` là patch theo channel: `goal` (`continuity|reconciliation|lower_fees|faster_receipts|broader_acceptance|simplify` hoặc `None`), các boolean `allow_process_changes`, `allow_provider_change`, `allow_new_channel`, `allow_drop`, `replacement_confirmed`, và danh sách `rejected_decisions` (thay toàn danh sách nếu gửi). P2 gọi `recommend` với release active mới; không dùng bản `needs_recheck` để chọn. Chọn/rollout tiếp tục thuộc C10/Z7c.
- P2 cần quản freshness xuyên concurrent refresh, bổ sung selection/monitoring nếu có cohort và mốc rollout. Để migrate DB đã tồn tại: bump version C02 và phát hành release mới trước khi dùng `/channels` hoặc run khuyến nghị; không overwrite release bất biến mang schema cũ. `context.py`/pipeline ngoài phạm vi P1d.

### Fixture BTC (fallback, 02/12/2026)

| Merchant | Kênh | Số đơn | Đề xuất | VPBank alternative theo phương thức |
|---|---|---:|---|---|
| MCH-018 | POS | 27 | `keep` | POS/SmartPOS cho CARD; MerchantQR cho QR/chuyển khoản; không thay CASH. |
| MCH-018 | WEB | 32 | `process_change` | Chuẩn hoá tham chiếu của tuyến CARD; EcomPay cho web thẻ/ví, MerchantQR cho QR/chuyển khoản và trả trước tự nguyện thay COD một phần. |
| MCH-011 | SHOPEE | 11 | `keep` | EcomPay chỉ cho checkout độc lập; không thay thế escrow. |
| MCH-011 | TIKTOK | 20 | `keep` | EcomPay chỉ cho checkout độc lập; không thay thế escrow. |
| MCH-011 | WEB | 28 | `keep` | MerchantQR cho QR/chuyển khoản; EcomPay cho web thẻ/ví; QR trả trước không thay COD trực tiếp. |
