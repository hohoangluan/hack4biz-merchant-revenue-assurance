# Tách frontend / backend / database thành ba server

Ngày: 12/12/2026 · Branch: `feat/service-split` (từ `feat/frontend-engine-data`)

## Mục tiêu

- Ba tiến trình độc lập, gọi nhau qua HTTP JSON. Sửa hoặc thay một tầng không đụng hai tầng còn lại.
- Frontend lấy dữ liệu qua API thay cho `js/data.js` tĩnh. Thêm tra cứu **toàn bộ đơn** của dataset (có lọc, tìm kiếm và phân trang).
- Chỉ dùng stdlib Python 3.13 và Node 24, không thêm dependency.

## Kiến trúc

```
Trình duyệt ──► frontend :8080 ──/api/*──► backend :8000 ──HTTP──► database :8100 ──► var/finora.sqlite
               (static + proxy)           (C01→C02→view model)     (SQLite owner)
```

| Server | Thư mục | Chạy | Trách nhiệm |
|---|---|---|---|
| database | `src/database/` (package `database`) | `python -B -m database.server` | Sở hữu SQLite. Lưu snapshot (JSON + digest, có version), release, view model. Không import `backend`. |
| backend | `src/backend/api/` | `python -B -m backend.api.server` | Ingest gói dữ liệu (C01), đánh giá (C02), chiếu view model, ghi sang database. Phục vụ API cho frontend. |
| frontend | `src/frontend/` (`server.mjs` + `public/`) | `node src/frontend/server.mjs` | Phục vụ file tĩnh và proxy `/api/*` sang backend (cùng origin, không cần CORS). |

Cấu hình bằng biến môi trường: `FINORA_DB_PORT`, `FINORA_DB_PATH` (mặc định `var/finora.sqlite`), `FINORA_DB_URL`,
`FINORA_API_PORT`, `FINORA_DATASET`, `FINORA_AS_OF`, `FINORA_FEATURED` (cửa hàng xếp đầu, `run_services.py` đặt MCH-018,MCH-011), `FINORA_BACKEND_URL`, `FINORA_WEB_PORT`.
Chạy cả ba: `python -B scripts/run_services.py`.

## API

Database (nội bộ, chỉ backend gọi):
- `GET /health`
- `PUT /snapshots/{mid}` `{snapshot_digest, semantic_digest, payload}` tạo version mới khi digest đổi. `GET /snapshots/{mid}` trả head (metadata, `?payload=1` để lấy cả payload).
- `PUT /releases/{release_id}` `{merchant_id, run_mode, may_activate, as_of, snapshot_digest, payload}` (idempotent). `GET /releases/{release_id}`.
- `PUT /views/{mid}` `{release_id, snapshot_digest, engine_version, payload}`. `GET /views/{mid}` trả view mới nhất. `GET /views` liệt kê cửa hàng.

Backend (frontend gọi qua proxy):
- `GET /api/health` kiểm tra cả trạng thái database.
- `GET /api/merchants` trả danh sách `{id, name, location, releaseId}` theo thứ tự demo.
- `GET /api/merchants/{mid}/view` trả bundle `finora-ui/2` thu gọn cho một cửa hàng (stores/cases/flows/bills của cửa hàng đó).
- `GET /api/merchants/{mid}/orders?q=&state=&page=&size=` trả toàn bộ đơn của dataset, có lọc và phân trang.
- `POST /api/refresh` chạy lại ingest và đánh giá, ghi sang database.

## Luồng dữ liệu

1. Backend khởi động: hỏi database `GET /views`. Nếu thiếu view, hoặc view lệch `engine_version` / `snapshot_digest` hiện hành, thì ingest gói dữ liệu, chạy evaluate, chiếu view, rồi `PUT` snapshot, release và view sang database.
2. Mọi request đọc của frontend đi qua backend, backend đọc view từ database (có cache trong tiến trình theo `release_id`).
3. Snapshot trong database phục vụ lưu vết và kiểm toán. Engine vẫn chạy trên snapshot có kiểu, lấy từ ingest. Hàm đọc snapshot từ JSON ngược lại thành object chưa có, ghi lại thành hạn chế đã biết.

## Thay đổi code

- `backend/presentation/view_model.py`: chuyển logic từ `scripts/build_ui_data.py`, thêm `orders` (mọi đơn: id, ngày giờ, tóm tắt sản phẩm, phương thức, số phải trả, money_state, books_state, primary_code, nhận được, ca liên quan). Không đọc PII của người mua.
- `scripts/export_ui_fixture.py` (thay `scripts/build_ui_data.py`): xuất fixture cho test frontend (`tests/frontend/fixtures/finora-data.json`).
- Frontend:
  - Dời file tĩnh vào `public/`. Thêm `js/core/api.js` (fetch client) và `js/boot.js`: lấy view của cửa hàng xong mới nạp các module theo đúng thứ tự.
  - Panel "Tra cứu đơn" gọi API orders. Thêm bộ chọn cửa hàng (40 cửa hàng).
  - Bỏ `js/data.js`.

## Kiểm thử

- `tests/database/test_server.py`: chạy server trên cổng ngẫu nhiên với SQLite tạm, kiểm tra versioning snapshot, release idempotent, view mới nhất.
- `tests/backend/api/test_api.py`: database chạy thật trong tiến trình con (khi có dataset BTC), backend in-process. Kiểm tra `/api/merchants` đủ 40 cửa hàng, view MCH-018 khớp engine (ORD-00047 = 418.460), orders đủ số đơn của dataset và phân trang đúng. Kiểm tra backend trả 503 rõ ràng khi database tắt.
- `tests/frontend/run.mjs`: đọc fixture JSON. Thêm test smoke cho `server.mjs` (static + proxy tới backend giả).
- Toàn bộ: `python -m pytest -q`, `node tests/frontend/run.mjs`.

## Kết quả (12/12/2026)

- `python -m pytest -q`: thêm 4 test database và 7 test API, tất cả đều pass. `node tests/frontend/run.mjs`: 8/8 pass, trong đó có 2 test cho `server.mjs`.
- Chạy cả ba server: lần đầu backend tính và ghi 40 cửa hàng sang database (khoảng 9 giây). Các lần sau nạp view đã lưu, dưới 1 giây.
- Edge headless qua frontend `:8080`: Tổng quan MCH-025 và Xử lý MCH-011 render đúng số của engine. Tra cứu đơn MCH-018 hiện đủ 59/59 đơn, 3 trang; tìm "ORD-00047" ra đúng một đơn "Đang thiếu"; lọc "có ca" đúng; bấm vào đơn chuyển sang màn Xử lý.
- Hạn chế còn lại:
  - Engine chưa đọc được snapshot từ database (chưa có hàm đọc JSON ngược thành object có kiểu).
  - Đổi cửa hàng phải tải lại trang.
  - Ảnh kết quả sau triển khai vẫn là mẫu, chỉ có cho MCH-018/011.
