# P3 — UI: Không gian kế toán (P3a) và Màn chủ doanh nghiệp (P3b)

Đọc: `00-overview.md`, Result note `p2-orchestration-presentation.md` (hợp đồng API), `docs/design/design-system.md`, `docs/components/c13-merchant-experience.md` §1.4 và S07, overview §15, redirection design §7.7, đề bài §6.2, §6.4, §7, Part C (Good UX). Code: `src/frontend/` (vanilla JS, không build step; `server.mjs` phục vụ `public/` và proxy `/api/*`). Test frontend: `node tests/frontend/run.mjs`.

## Skill thiết kế (bắt buộc đọc và áp dụng)
- `C:/Users/Ho Hoang Luan/.claude/skills/ui-ux-pro-max/SKILL.md` (có script tìm kiếm style/palette/font/UX guideline/chart — chạy theo hướng dẫn trong SKILL.md, ví dụ tra fintech dashboard, data-dense, accessibility).
- `C:/Users/Ho Hoang Luan/.claude/plugins/marketplaces/claude-plugins-official/plugins/frontend-design/skills/frontend-design/SKILL.md`.
- Được tự tìm thêm skill trong `C:/Users/Ho Hoang Luan/.claude/skills/` (vd `design-system`, `ui-styling`) và `C:/Users/Ho Hoang Luan/.claude/plugins/` (vd dataviz) nếu hữu ích. Ghi skill đã dùng vào Result note.

## Nguyên tắc chung
- Tiếng Việt, tiền VND dạng `1.234.567đ`, ngày `dd/mm/yyyy`. Trạng thái tiền dùng ngôn ngữ đúng: "đang trong hạn" ≠ "quá hạn" ≠ "thất thoát". Không bao giờ hiển thị tiền đang về như mất.
- Mọi đầu ra AI có nhãn nguồn (AI / dự phòng), claim có trích ref bấm được; số tiền luôn từ engine. Gửi = "MÔ PHỎNG". Dữ liệu người mua đã che.
- Bộ chọn vai trò demo (Lê Hà – chủ; Nguyễn Thu Mai – kế toán; Phạm Minh Khoa – kế toán 2) gửi header `X-Finora-Principal`; lỗi 403/409 hiển thị thân thiện.
- Accessible (WCAG AA tương phản, focus, keyboard), responsive ≥ 1280 ưu tiên, dùng được 1024.
- Không phụ thuộc CDN bên ngoài lúc chạy (video quay offline được); font/icon/chart tự host hoặc SVG tự vẽ.

## P3a — Không gian kế toán (chủ sở hữu shell: `index.html`, router, chrome, tokens)
- Hàng đợi bên trái: cảnh báo (3 loại, nút "Báo chủ shop"), case sắp tiền khách → hạn → rủi ro → số tiền, lọc/tìm.
- Case bên phải: **6 bước liền mạch** (không tab theo agent): Chênh lệch · Truy vết (chuỗi checkpoint, bước lệch đầu tiên = vị trí, không phải nguyên nhân) · Điều tra (engine `cause_status` cạnh `human_disposition`; claims ủng hộ/mâu thuẫn; dữ liệu thiếu + ai giữ; câu hỏi cho kế toán; ghi disposition + "lưu thành tri thức") · Tri thức & case tương tự (tier, evidence_basis hiển thị khác nhau) · Đề xuất & duyệt (tập hành động hợp lệ, lý do, checklist chứng từ, hồ sơ nháp, yêu cầu duyệt, duyệt bước 1, bàn giao mô phỏng) · Kết quả (outcome, quy kết thu hồi, cập nhật tri thức).
- Trang Tri thức doanh nghiệp: đã xác minh / chờ xác nhận / hết hiệu lực; xác nhận/bác/ghi chú.
- Trang Đơn hàng hiện có giữ lại (tra cứu mọi đơn, Q1 Forecast: contractual net + ngày dự kiến).

## P3b — Màn chủ doanh nghiệp (file mới riêng: `js/views/owner*.js`, `css/views/owner*.css`; sửa shell chỉ bằng patch nhỏ thêm route/nav, đọc lại file ngay trước khi patch vì P3a đang sửa song song)
- Dashboard ra quyết định, không phải báo cáo: chọn kỳ; **tổng các cửa hàng + từng cửa hàng** (thẻ cửa hàng: doanh thu, tiền đã nhận, đang trong hạn, quá hạn/cần kiểm tra, phải hoàn khách khi > 0); biểu đồ doanh thu theo cửa hàng và theo kênh; xu hướng tuần doanh thu vs tiền về; phí hiệu dụng. Không chi tiết từng đơn.
- Vấn đề cần quan tâm (cảnh báo kế toán đã báo, câu ngắn + số tiền + ai đang xử lý); hồ sơ chờ chủ duyệt bước 2 → màn xem & duyệt (tóm tắt bằng chứng, giải thích bản cho chủ shop).
- Trang "Kênh thu tiền": đề xuất từng kênh, lợi/hại có nhãn quan sát/giả định, VPBank alternative, "Điều Finora không biết" (trả lời → cập nhật đề xuất), chọn chiến lược.
- Consent: điểm ghi đồng ý trước khi dùng doanh thu đã xác minh cho mục đích tài chính, thu hồi được, hiển thị lịch sử.
- Thu hồi có bằng chứng trong kỳ, tách "tự về" / "về sau xử lý" / mô phỏng.

## Kiểm
`node tests/frontend/run.mjs` xanh (thêm test cho view mới), `python -m pytest -q` xanh. Chạy `python -B scripts/run_services.py`, mở http://127.0.0.1:8080, chụp ảnh màn hình chính bằng trình duyệt headless nếu có (playwright/chrome `--headless --screenshot`) lưu `docs/design/screens/` để review.

## Result note

### P3a — Bàn đối soát kế toán

- Mở `/?mock=1#workspace` (Nguyễn Thu Mai), `/?mock=1#knowledge` hoặc `/?mock=1&shop=MCH-011#workspace` cho hồ sơ tiền khách. Nút kính lúp giữ tra cứu mọi đơn; net hợp đồng và ngày dự kiến có trạng thái chưa biết. Bản thật cần P2 trả projection như `ui-api-contract-accountant.md`, có ví dụ JSON cho 15 endpoint. Không giả lập khi API trả 403/409/5xx.
- Hàng đợi có cảnh báo báo chủ shop, tìm kiếm và lọc. Hồ sơ sáu bước có rail cố định, vùng đọc cuộn riêng, tham chiếu chứng từ bấm được, nguồn AI/dự phòng, nhận định độc lập của kế toán, tri thức và hồ sơ tương tự, hồ sơ nháp và duyệt theo version. Bàn giao, ghi tiến độ có nhãn **MÔ PHỎNG**; đối tác báo trả tiền không đóng hồ sơ hay cộng thu hồi. Trang Tri thức có xác nhận, bác và ghi chú.
- Skill: `ui-ux-pro-max` (truy vấn design system fintech + keyboard/focus/UX) và `frontend-design` (phân cấp chữ, nhịp đọc, review bằng ảnh). Giữ nền kem `#fff4ec`, mực `#1f1a17`, trắng `#fff`, cam `#ff6a2b`, xanh nhận `#0b6b4f`, xanh đang về `#2a55b8`. Giữ nav pill và Be Vietnam Pro tự host. Không dùng dark sidebar hay serif. Vòng review 1: tăng trọng lượng số tiền, làm nổi dòng checkpoint lệch và tách cột giải thích cơ sở tri thức. Vòng 2: nới rail cho tên bước, phân biệt khoản hoàn khách với khoản thu hồi, thêm dấu trạng thái ngoài màu sắc.
- Ảnh Edge **1440×900**: `docs/design/screens/ui-p3a-workspace.png`, `ui-p3a-investigation.png`, `ui-p3a-knowledge.png`, `ui-p3a-approval.png`, `ui-p3a-outcome.png` (cùng thư mục). Đã đi qua hai danh tính duyệt, bàn giao, phản hồi chưa có chứng từ và tra đơn; kiểm tra 1024px/390px không tràn ngang, không có request ngoài origin khi demo. Test mới: `tests/frontend/accountant.test.mjs`, chạy cùng `node tests/frontend/run.mjs`. Đây là kiểm thử của P3a trên fixture, không phải E2E với P2.


### P3b — Không gian chủ doanh nghiệp

- Mở `/?mock=1#owner`; các route đồng cấp: `#owner-approvals`, `#owner-prevention`, `#owner-consent`. Ngoài mock, gọi API cùng origin với `X-Finora-Principal`. Mock độc lập với dataset, không cần database/LLM. `ui-api-contract-owner.md` đặc tả P2, ví dụ request/response đầy đủ, nguồn dữ liệu và lỗi. Bridge P1d đọc được segments/recommendations hiện có, không cho ghi khi chưa có revision. Tích hợp lệnh end-to-end với P2 vẫn là bước sau.
- Dashboard so được bốn cửa hàng trong màn đầu 1440×900; kỳ và phạm vi lọc cả biểu đồ, vấn đề, hộp duyệt và thu hồi. Doanh thu bán hàng tách tiền về/ghi có khác; tiền hoàn khách tách quá hạn. Thu hồi phân biệt tự về, về sau xử lý và mô phỏng. Hộp duyệt mở được chứng từ đã che, yêu cầu xác nhận phiên bản; duyệt không gửi hồ sơ. Kênh có quan sát, đánh đổi có điều kiện, alternative VPBank không báo giá, câu hỏi cập nhật đề xuất và lựa chọn không triển khai. Consent cấp/thu hồi theo cửa hàng và mục đích, có xác nhận và audit.
- Đã áp dụng **UI UX Pro Max** (search design system và chart; giữ palette hiện tại thay vì preset dark) + **frontend-design** (phân cấp số tiền, nút hành động và chứng từ). Giữ nền kem, font local, pill nav và card trắng; chỉ dùng bảng, sparkline SVG, so sánh cột và phiếu duyệt cam để làm rõ quyết định. Đã mở 4 route UI gốc ở 18080. Review ảnh lần 1 → đưa câu hỏi và chiến lược sang bên cạnh phân tích kênh, thêm tổng doanh thu/hoàn khách; lần 2 → điều chỉnh thứ tự đọc trên mobile và thu gọn header tablet để bỏ tràn ngang.
- Ảnh Edge 1440×900 tại `docs/design/screens/ui-p3b-{dashboard,trends,approvals,channels,strategy,consent}.png`. Chạy `node tests/frontend/run.mjs`, `node --test tests/frontend/owner.test.mjs`; tái tạo ảnh + kiểm thử tương tác với `python -B tests/frontend/owner-browser.py http://127.0.0.1:8080` sau khi mở frontend. Đã kiểm kích thước 1440/1024/390, xác nhận/hủy, trả lại, đổi danh tính/403, version cũ/409, không gọi API hoặc CDN ở mock.

(Mỗi agent điền phần của mình: màn đã làm, skill đã dùng, quyết định thiết kế, ảnh chụp.)

## Hướng thị giác — QUYẾT ĐỊNH CỦA CHỦ DỰ ÁN (13/12)
**Giữ và nâng cấp UI hiện tại**, không đổi phong cách. Chủ dự án đánh giá UI hiện tại đẹp và clean. Ảnh hiện trạng: `docs/design/screens/current-{overview,recovery,prevention,profile}.png`; nguồn: `src/frontend/public/css/**` + `docs/design/design-system.md`.
- Giữ: nền kem-cam ấm, nav pill trên cùng, store picker + user menu dạng pill, card trắng bo tròn lớn, số tiền lớn đậm, chip trạng thái màu (xanh đã nhận / xanh dương đang về / cam đang thiếu), CTA cam, font và token hiện có. Mở rộng token khi cần (vd tiền khách, lệch sổ, mô phỏng) theo cùng hệ màu.
- `docs/design/ui-direction.md` và `docs/design/wireframes/*` ("Sổ giao ca", serif, sidebar tối) **chỉ dùng làm tham khảo bố cục, nội dung, copy và luồng** (6 bước, màn chủ, kênh, consent, duyệt). **Không** dùng phong cách thị giác của chúng.
- Mọi màn mới (6 bước case, tri thức, màn chủ đa cửa hàng, kênh, consent, duyệt) phải trông như cùng một sản phẩm với ảnh hiện trạng. Nâng cấp tinh tế: nhịp khoảng cách, phân cấp chữ, biểu đồ đẹp hơn, trạng thái rỗng/lỗi/đang tải, micro-interaction nhẹ.

## Yêu cầu bố cục sau review
1. **Màn chủ:** **so sánh từng cửa hàng** ở màn đầu (1440×900): bảng/thanh theo cửa hàng gồm doanh thu bán hàng, tiền đã về, đang trong hạn, quá hạn, phí hiệu dụng, sparkline xu hướng; bấm cửa hàng → lọc toàn dashboard theo cửa hàng. Tổng tiền giữ kiểu thẻ lớn hiện tại. Hỗ trợ 1 → nhiều cửa hàng (account demo có 4). Không chi tiết từng đơn.
2. **Không gian kế toán:** dày dữ liệu hơn màn chủ: hàng đợi rộng, case 6 bước có step rail cố định + nội dung cuộn.
3. Số liệu UI thật lấy từ API, không dùng số minh họa của wireframe.
