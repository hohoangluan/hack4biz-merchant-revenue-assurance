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
- [DATA] Kết quả tại thời điểm kiểm trên working tree đang phát triển: pytest **241 đạt, 5 lỗi, 1 bỏ qua** (E2E ORD-00655; hai test Optimization, hai test Recovery); frontend **19 đạt, 1 lỗi** (channel context / stale selection). Kiểm riêng AI sửa tiền và che PII đạt. Chưa xác nhận toàn bộ suite xanh; không sửa code/test ngoài phạm vi D3a.
