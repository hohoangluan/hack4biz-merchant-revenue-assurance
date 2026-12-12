# Finora — Hack4Biz S1 Round 2 Topic 2

## Nguồn sự thật thiết kế

- **Kiến trúc chính thức (L0–L1):** `finora-system-overview.md`. Mọi thiết kế/implementation theo tài liệu này.
- **Component Design (L2):** `docs/components/` — C01–C13 (`cNN-<tên>.md`), **đã chốt 12/12/2026** (C02 v2.3, còn lại v1.3). Trạng thái chốt, sửa đổi cuối và fixture cần chạy: `docs/components/_freeze-record.md`; lịch sử review: `docs/components/reviews/`. Quy tắc số tiền xét duyệt chỉ định nghĩa ở C11. Đổi hợp đồng L2 → ghi changelog §12 và kiểm lại các file consume.
- Đề bài: `H4B S1_Round 2_Topic 2_Case.md` / `.pdf`. Dataset BTC: `H4B S1_Round 2_Topic 2_dataset/` (chỉ đọc).
- Ba server riêng, gọi nhau qua HTTP JSON: database `src/database/` (package `database`, sở hữu SQLite `var/finora.sqlite`, :8100) ← backend `src/backend/api/` (:8000) ← frontend `src/frontend/` (`server.mjs` phục vụ `public/` và proxy `/api/*`, :8080). Chạy cả ba: `python -B scripts/run_services.py`. Thiết kế: `docs/plans/2026-12-12-service-split-plan.md`.
- Frontend chính thức: `src/frontend/public/` (`index.html`, `css/`, `js/`, `assets/`); dữ liệu lấy từ backend API. Design system: `docs/design/design-system.md`.
- Backend: `src/backend/` chỉ chứa source, package `backend` (`data_integration` = C01, `policy_catalog`, `shared_state`, `financial_intelligence` = C02, `presentation`, `api`, `cli.py`). Test ở `tests/backend/`, `tests/database/`, `tests/frontend/`; chạy `python -m pytest -q` từ root. Database: `src/database/`. Plans: `docs/plans/`.

## Quyết định đã chốt (từ system overview)

- Merchant Owner là người dùng trung tâm duy nhất; không có Bank Console trong MVP.
- Ba lớp năng lực: Understand → Resolve → Optimize. AI Verification là component riêng trong Understand.
- Code xác lập sự thật tài chính; AI đề xuất, engine kiểm chứng; con người duyệt và thực thi ngoài Finora.
- Dataset BTC là acceptance test, không phải nguồn luật hard-code.
- Engine (C02) sinh **Obligation** (nghĩa vụ: ai nợ ai bao nhiêu); Recovery chọn hành động. C02 chỉ phát hành baseline quan sát; mọi giả định và kịch bản thuộc C08.
