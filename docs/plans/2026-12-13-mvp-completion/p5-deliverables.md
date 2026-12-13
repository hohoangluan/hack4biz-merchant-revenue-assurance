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
