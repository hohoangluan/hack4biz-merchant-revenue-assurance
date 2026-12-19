# Finora — Hack4Biz S1 Round 2 Topic 2

## Nguồn sự thật thiết kế

- **Kiến trúc chính thức (L0–L1):** `finora-system-overview.md`. Mọi thiết kế/implementation theo tài liệu này.
- **Component Design (L2):** `docs/components/` — C01–C14 (`cNN-<tên>.md`), **đã chốt 12/12/2026**, sửa đổi 13/12/2026 (thêm C14, vai trò, hai UI). Trạng thái chốt, sửa đổi cuối và fixture cần chạy: `docs/components/_freeze-record.md`; lịch sử review: `docs/components/reviews/`. Quy tắc số tiền xét duyệt chỉ định nghĩa ở C11. Đổi hợp đồng L2 → ghi changelog §12 và kiểm lại các file consume.
- Đề bài: `H4B S1_Round 2_Topic 2_Case.md` / `.pdf`. Dataset BTC: `H4B S1_Round 2_Topic 2_dataset/` (chỉ đọc).
- Ba server riêng, gọi nhau qua HTTP JSON: database `src/database/` (package `database`, sở hữu SQLite `var/finora.sqlite`, :8100) ← backend `src/backend/api/` (:8000) ← frontend `src/frontend/` (`server.mjs` phục vụ `public/` và proxy `/api/*`, :8080). Chạy cả ba: `python -B scripts/run_services.py`. Thiết kế: `docs/plans/2026-12-12-service-split-plan.md`.
- Frontend chính thức: `src/frontend/public/` (`index.html`, `css/`, `js/`, `assets/`); dữ liệu lấy từ backend API. Design system: `docs/design/design-system.md`.
- Backend: `src/backend/` chỉ chứa source, package `backend` (`data_integration` = C01, `policy_catalog`, `shared_state`, `financial_intelligence` = C02, `presentation`, `api`, `cli.py`). Test ở `tests/backend/`, `tests/database/`, `tests/frontend/`; chạy `python -m pytest -q` từ root. Database: `src/database/`. Plans: `docs/plans/`.

## Kiểm thử chất lượng Agent

- Khi đánh giá Agent Finora, mặc định chạy AI thật với `FINORA_AI_MODE=live` trên dữ liệu giả lập đã che thông tin người mua. Dùng kho trạng thái thử riêng. Bật `FINORA_LIVE_AI=1` cho bài kiểm thử kết nối trong pytest. Dùng cấu hình mô hình sẵn có của dự án, không in khóa hay nội dung thô.
- Gemini Decision 2 luôn bật mặc định trước khi ký và bàn giao. Giữ `FINORA_DECISION2_MODE=enforce` với `GEMINI_DECISION_MODEL=gemini-decision-2` khi chạy sản phẩm và đánh giá AI. Chỉ dùng `audit` hoặc `off` trong phép đối chứng tách biệt. Bật `FINORA_LIVE_DECISION2=1` cho smoke test Gemini trong pytest. Kiểm riêng nguồn C03, C05, kết quả Gemini và lý do chặn bằng quy tắc. Không ghi khóa vào mã hoặc tài liệu.
- Kiểm tra số lần gọi thực, `source`, `trace.stop_reason` và từng phần diễn giải. Báo riêng kết quả AI, phần bị chặn và phương án dự phòng. Đối chiếu số tiền, hành động, bằng chứng và người duyệt với kỳ vọng độc lập. Nếu mô hình không phản hồi, ghi rõ phần chưa kiểm chứng.
- Giữ các test tất định để kiểm quy tắc và so với AI. Khi thay prompt, công cụ, tri thức hoặc logic chọn hành động, chạy lại ca bị ảnh hưởng với AI thật. Lệnh `python -B scripts/evaluate.py --arms C --sample-size 0 --dry-run` kiểm bốn ca demo và khuyến nghị kênh, không ghi đè báo cáo nộp bài.

## Quyết định đã chốt (từ system overview)

- Kế toán merchant là người dùng chính; chủ doanh nghiệp (Merchant Owner) là người mua và người quyết định. Hai UI: Không gian kế toán và Màn chủ doanh nghiệp. Không có Bank Console trong MVP.
- Ba lớp năng lực: Understand → Resolve → Prevention & Improvement. AI Verification là component riêng trong Understand. C07 là Prevention & Improvement Agent (`prevention`). C12 bổ sung Policy Agent trong thiết kế đích 1.4, xem `docs/architecture/agent-architecture.md`.
- Code xác lập sự thật tài chính; AI đề xuất, engine kiểm chứng; con người duyệt và thực thi ngoài Finora.
- Dataset BTC là acceptance test, không phải nguồn luật hard-code.
- Business Memory (C14, package `knowledge`) rút tri thức từ state đã commit của các component và hồ sơ doanh nghiệp; AI chỉ đề xuất giả thuyết, người có tên xác nhận; tri thức là ngữ cảnh, không phải bằng chứng.
- Engine (C02) sinh **Obligation** (nghĩa vụ: ai nợ ai bao nhiêu); Recovery chọn hành động. C02 chỉ phát hành baseline quan sát; mọi giả định và kịch bản thuộc C08.
