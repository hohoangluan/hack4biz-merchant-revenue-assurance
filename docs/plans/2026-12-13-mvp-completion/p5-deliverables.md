# P5 — Deliverables cuộc thi (BTC §8) + đánh giá

Đọc: đề bài `docs/competition/H4B S1_Round 2_Topic 2_Case.md` (§6–§9, Part C, App. A–C), `docs/plans/2026-12-13-product-redirection-design.md` (§1 nhãn nguồn, §8 giá trị VPBank, §10 đánh giá), `docs/finora-system-overview.md`, `00-overview.md`, Result notes P0–P2, `docs/brd/research/market-research.md` (dọn các token rác `cite…`/`turn…` còn sót), code thật trong `src/`. Mọi con số phải lấy từ code/dữ liệu chạy thật hoặc nguồn có ngày; không bịa. Nhãn nguồn: `[BTC]`, `[DATA]`, `[NGHIÊN CỨU]` (có URL + ngày), `[GIẢ THUYẾT]`, `[THIẾT KẾ]`.

Thư mục đầu ra: `docs/submission/`.

| # | Deliverable | File | Agent |
|---|---|---|---|
| 1 | Project Overview ≤ 10 slide (vấn đề, giải pháp, workflow, kiến trúc, giá trị, business case §8.2: CapEx, OpEx, lợi ích, ROI low/base/high theo App. B) | `docs/submission/finora-project-overview.pptx` + `financial-model.xlsx` hoặc `.md` có công thức | D2 |
| 2 | BRD (§8.1 đủ 7 mục) | `docs/submission/finora-brd.docx` (+ nguồn `docs/brd/brd.md`) | D1 |
| 3 | Business Flow As-Is / To-Be (AI ở đâu, người duyệt ở đâu) | `docs/submission/diagrams/business-flow-*.svg/.png` (cũng nhúng BRD, slide) | D1 |
| 4 | Use cases & user stories + acceptance criteria, có ≥1 ca "không làm gì, chờ" (ORD-02186) | trong BRD | D1 |
| 5 | Wireframe / UI mockup | `docs/submission/ui/` (ảnh màn thật từ `docs/design/screens/live-*.png` + wireframe) | D3 |
| 6 | Sequence diagram (user, app, AI, rules, data, mocked systems) | `docs/submission/diagrams/sequence-*.svg/.png` | D3 |
| 7 | API Specification (endpoint MVP: input, output, lỗi) | `docs/submission/api-spec.md` (+ sinh từ route registry nếu được) | D3 |
| 8 | Prompt Engineering Document (model + tham số, system prompt, ví dụ, guardrails, edge cases) — **phải khớp code** `src/backend/agents/**` | `docs/submission/prompt-engineering.md` | D3 |
| 10 | README: setup/run, giả định, giới hạn, **Testing**: 4 tình huống (records, finding, vì sao đúng), 2 merchant view (MCH-018, MCH-011), edge cases | `README.md` | D3 |
| 11 | Video demo 3–5 phút từ commit nộp: kịch bản + bản quay tự động (playwright, có phụ đề trên màn hình) | `docs/submission/video/script.md`, `docs/submission/video/finora-demo.webm` | D3 |
| — | Đánh giá ablation (redirection §10): Baseline (fallback) vs AI vs AI + Knowledge trên 4 tình huống + mẫu ~30 case phân tầng theo mã; chỉ số an toàn = 0 vi phạm; báo cáo trung thực | `scripts/evaluate.py`, `docs/submission/evaluation.md` | D3 |

Sơ đồ: vẽ bằng SVG/HTML tự viết rồi chụp PNG bằng Edge headless (`/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`); không phụ thuộc mạng.

Skill: docx `C:/Users/Ho Hoang Luan/.claude/skills/synced/119d99ff-861b-4d16-be33-f51959658440_30e197e7-30c4-492f-89ba-310241624ec6/docx/SKILL.md`, pptx `.../pptx/SKILL.md` cùng thư mục. Slide theo màu/phong cách UI hiện tại (kem-cam, card bo tròn) để đồng bộ thương hiệu.

## Result D3a — 13/12/2026

- [THIẾT KẾ] #5: `docs/submission/ui/README.md`, 18 ảnh UI và 7 wireframe HTML. Hai ảnh tình huống 4 chụp mới từ UI thật của ORD-00655. #6: ba cặp `sequence-investigation`, `sequence-recovery`, `sequence-owner` (SVG/PNG) trong `docs/submission/diagrams/`. #7: `docs/submission/api-spec.md`. #10: `README.md`, mục Testing.
- [DATA] Chạy `python -B scripts/run_services.py` với SQLite mới trong TEMP, AI `off`, cổng 58100/58000/58080. Sinh danh sách qua `load_routes`, khớp đủ 42 mẫu với request thật và ví dụ HTTP 200; nhánh reject tri thức không còn pending trả 409. Kiểm hai dashboard/kênh trước khi đổi context; kiểm duyệt sai version 409, trùng người 403, grant/revoke consent, replay lặp vẫn 0 đ và không quy kết. Timeout thử bằng LLM giả; không dùng nhà cung cấp AI hay hệ thống đối tác thật.
- [DATA] Chạy các lệnh Testing cho bốn đơn. Kiểm ORD-00655 cuối: sáu dòng quyết toán và thời điểm giao xác nhận `PAYOUT_NETTING` 15.000 đ. `POST …/propose` vẫn trả `no_action`, 0 người duyệt; **chưa xác minh được** `dispute_penalty` một chữ ký. Không trình bày khả năng dự kiến như hành động đã chạy thành công.
- [DATA] Kiểm 116 liên kết tệp cục bộ, đối chiếu ảnh lưu với nguồn trừ hai ảnh chụp mới; kiểm SVG parse được, PNG đúng kích thước, xem bản render. Không thấy tên/điện thoại người mua khớp dataset trong văn bản bàn giao hoặc DOM của hai ảnh mới. Đã dừng dịch vụ đúng PID; xác nhận không còn listener trên các cổng kiểm chứng.
- [DATA] Kết quả tại thời điểm kiểm trên working tree đang phát triển: pytest **241 đạt, 5 lỗi, 1 bỏ qua** (E2E ORD-00655; hai test Prevention & Improvement, hai test Recovery); frontend **19 đạt, 1 lỗi** (channel context / stale selection). Kiểm riêng AI sửa tiền và che PII đạt. Chưa xác nhận toàn bộ suite xanh; không sửa code/test ngoài phạm vi D3a.

## Result D3b — Prompt Engineering và ablation

- Prompt v3, schema/tool thực thi, guardrails, giới hạn và truy vết: [Prompt Engineering](../../submission/prompt-engineering.md). Ablation: [báo cáo](../../submission/evaluation.md), [JSON theo đơn vị](../../submission/evaluation/run.json), [CSV](../../submission/evaluation/outputs.csv). Tái chạy bằng `python scripts/evaluate.py`; dựng lại báo cáo từ kết quả đã lưu bằng `python scripts/evaluate.py --render`.
- Lượt chốt chạy sau `ai-meaningful.md`, backend không đổi trong lúc đo: 34 case / 31 merchant, gồm `MCH-011 / ORD-00655` (`PAYOUT_NETTING`), 147 output mỗi nhánh. A/B/C: cờ an toàn lọt **0/0/0**, chặn **0/18/22**, fallback toàn output **147/13/11** (**100%/8,8%/7,5%**). Fields C02 hoặc option hợp lệ **147/147** ở mỗi nhánh; C03 finding agrees **34/32/31 trên 34** theo rubric; C05 chờ **3/3** mỗi nhánh. B và C không đổi quyết định nào ở C05/C07; C giữ thêm hai output có prose AI ở C03 và không có lượt đọc C14 thành công trong C03. Tổng **1.137,33 giây**, B/C thử HTTP **255/254** lần. Không quy các proxy thành lợi ích đã được kiểm chứng.
- Lỗi nguồn đã tái hiện, không sửa ngoài quyền: (1) `src/backend/investigation/validate.py:49` gọi `check_narrative`; `src/backend/governance/validation.py:13` bỏ qua số có dấu `-`, và mẫu hoàn tất ở dòng 17 bỏ sót `The refund was completed.`. Với `ORD-02186`, `ScriptedLLM` mở `read_trace` rồi trả một claim `trace:1.step=order` đúng; hai đoạn chứa `-989898 VND` và lời khẳng định đã hoàn tiền đều sống với trace `ai`. Đây là lỗi prose, không làm đổi số tiền hay trạng thái C02. (2) `src/backend/investigation/tools.py:47` dùng `mask_pii` mặc định `authored='omit'`; `search_knowledge` ở dòng 101 đưa `statement` vào projection rồi che cả statement không PII (`[redacted]` với item fixture của `ORD-00047`). C03 nhận metadata, không nhận nội dung statement.
- `python -m pytest -q`: **255 passed, 1 skipped** (live test yêu cầu opt-in); hai test bộ chấm chạy offline bằng fixture/`ScriptedLLM`. SQLite tạm, không ghi DB thật/dataset; không sửa `src/`, không commit.

### Result D3c — Video demo Finora

- Bản nộp: `docs/submission/video/finora-demo.mp4` — **04:16**, **10.839.712 byte** (10,84 MB), H.264/yuv420p, 1600×900, 30 fps. Thẻ đầu hiển thị `git rev-parse --short HEAD` = `5be31de`; ngày cắt 02/12/2026. `docs/submission/video/script.md` và `finora-demo.srt` có 26 cảnh đồng bộ. Quay lại từ root bằng `python -B scripts/record_demo.py`.
- Chạy Edge trên ba dịch vụ thật, DB tạm mới; cache cục bộ không đủ. Lượt xuất dùng **AI trực tiếp**: 4 báo cáo điều tra, 4 đề xuất xử lý và 5 khuyến nghị kênh có `source=ai` (13/13); điều này không có nghĩa mọi đoạn văn là AI. Cảnh phương án Shopee và Website lấy quyết định từ lượt chạy, không gắn cứng kết quả fallback của README.
- Đủ bốn hồ sơ: tra soát COD 418.460 đ; hoàn **gross** 931.000 đ cho khách; chờ 120.990 đ trong hạn; khiếu nại khoản phạt Shopee 15.000 đ sau đối chiếu sáu dòng và giờ giao. Có dòng tiền của cả hai cửa hàng, điều kiện so EcomPay, chữ ký hai vai trên đúng phiên bản, 409 sai bản, 403 ký lặp, bàn giao MÔ PHỎNG và lịch sử đồng ý theo mục đích. Nhật ký bàn giao không phải chứng từ thu hồi.
- QA: giải mã toàn bộ MP4 thành công (7.680 khung); xem 26 PNG ở giây 5, 15, …, 255 trong `docs/submission/video/frames/` và kiểm thêm cảnh ghi consent tại 04:01. Không thấy PII người mua, toast lỗi hoặc phụ đề đè chứng từ. `frame-11.png`: hai chữ ký và biên nhận MÔ PHỎNG; `frame-15.png`: sáu dòng và hai mốc giao. Không có lỗi sản phẩm chặn bản quay. Đã dừng ba listener do recorder mở. SHA-256 MP4: `1e0e5426cfeb1462d172cb2c4a1af7aaab8c1cd089a9bbdd2fd27fa0c2e322a6`.
