# Hệ thiết kế giao diện

## Chủ cửa hàng · 15/12/2026

Thanh bên chỉ có biểu tượng, rê chuột hoặc focus bàn phím mới hiện tên. **Công việc** và **Kinh doanh** nằm chung một cụm, **Thiết lập và hỗ trợ** một cụm riêng, hồ sơ tài khoản ở đáy. Trên điện thoại, năm mục chính là Dòng tiền, Hộp duyệt, Cửa hàng, Cải tiến và Quyền. Lịch tiền về và chênh lệch trong kỳ nằm ở Dòng tiền.

**Cải tiến vận hành · Bản minh họa sau đổi tên.** [Màn chủ](screens/owner-prevention.png) · [Điện thoại](screens/owner-prevention-mobile.png) · [Ví dụ ghép nhầm mã đơn](screens/owner-prevention-example.png). Màn hình gợi ý bắt đầu từ lỗi thường gặp. Mẫu tư vấn tách việc của chủ, phép kiểm của kế toán, cách đo và điều kiện dừng. Ba ảnh này dùng dữ liệu mô phỏng và phương án soạn sẵn.

| Màn hình | Cách đọc | Giao diện lấy từ backend |
|---|---|---|
| Phân tích cửa hàng | Chọn cửa hàng để xem doanh thu và những khoản còn mở. Hai biểu đồ dùng cùng tên nguồn để đối chiếu nơi phát sinh tiền bán hàng và tiền còn thiếu. | [Tổng quan](screens/store-analysis/stores.png) · [Phân bổ dòng tiền](screens/store-analysis/sources.png) · [Điện thoại](screens/store-analysis/stores-mobile.png) |
| Lịch tiền về | Chọn một ngày để xem các cửa hàng có tiền dự kiến về. Tổng bảy ngày nằm cuối lịch. | [Lịch](screens/store-analysis/calendar.png) |
| Cải tiến vận hành | Nhập mục tiêu, xem đề xuất và đối chiếu kế hoạch trước khi lưu lựa chọn. | [Tổng quan](screens/store-analysis/prevention.png) · [Tư vấn AI](screens/store-analysis/advice.png) · [Kế hoạch](screens/store-analysis/strategy.png) · [Đánh giá](agent-output-review.md) |
| Đề xuất cho kế toán | Xem tình trạng từng kênh bán, kiểm tra hướng xử lý và mở chứng từ liên quan trong hồ sơ. | [Theo kênh bán](screens/store-analysis/channels.png) · [Theo hồ sơ](screens/store-analysis/proposal.png) |

## Finora v10 · Chủ doanh nghiệp · 14/12/2026

Chủ có bốn mục trên cả máy tính và điện thoại. Màu xanh đậm nhấn số tiền đã về hoặc phương án ưu tiên. Các chỉ số luôn đi cùng kỳ quan sát, phạm vi và đơn vị. Số tiền mô phỏng, mục tiêu tự đặt và kết quả thực tế được ghi rõ trên từng màn hình.

| Màn hình | Quyết định của chủ | Bản xem trước |
|---|---|---|
| Dòng tiền | Kiểm tra tiền đã về, khoản còn thiếu, tiền phải hoàn khách và khả năng chi trong bảy ngày tới. | [Tổng quan](screens/owner-v10-dashboard.png) · [Điện thoại](screens/owner-v10-mobile.png) · [Ước tính khoản chi](screens/owner-v10-planner.png) |
| Hộp duyệt | Xác nhận đúng phiên bản, căn cứ và người duyệt đầu tiên. Chọn ký hoặc yêu cầu xem lại. | [Hồ sơ minh họa](screens/owner-v10-approval.png) |
| Cải tiến vận hành | Nêu mục tiêu riêng hoặc để agent đề xuất trên toàn cửa hàng. Chọn phương án cần xem, đối chiếu giả định và tính thử. | [Tổng quan](screens/owner-v10-prevention.png) · [Tư vấn minh họa](screens/owner-v10-advice.png) · [Chi tiết](screens/owner-v10-strategy.png) |
| Quyền dữ liệu | Cấp hoặc thu hồi theo từng cửa hàng và mục đích. | [Quản lý quyền](screens/owner-v10-consent.png) |

Trên điện thoại, nhãn điều hướng ngắn là **Cải tiến**. Tiêu đề màn hình giữ **Cải tiến vận hành**. Ảnh lưu từ lần đánh giá trước có thể mang nhãn cũ. Đường dẫn chính là `#owner`, `#owner-approvals`, `#owner-prevention` và `#owner-consent`. Liên kết cũ `#owner-channels` mở Cải tiến vận hành. Màn chi tiết có nút **Tất cả phương án**. Tỷ lệ khớp trên đề xuất chỉ tính nhóm giao dịch ghi cạnh tỷ lệ đó. Chủ xem dữ liệu cả kênh qua **So sánh số liệu**.

## Finora v9 · 14/12/2026

Giao diện hiện hành phục vụ **kế toán** và **chủ doanh nghiệp**. [Video thao tác](screens/finora-motion.mp4) và các ảnh dưới đây dùng dữ liệu minh họa.

| Vai trò | Việc cần làm đầu tiên | Màn hình |
|---|---|---|
| Chủ cửa hàng | Xem tiền đã về, khoản quá hạn, tiền cần hoàn khách và hồ sơ chờ duyệt. Chọn cửa hàng để khoanh vùng chênh lệch. | [Máy tính](screens/finora-owner.png) · [Điện thoại](screens/finora-mobile.png) |
| Kế toán | Mở hồ sơ cần xử lý, kiểm tra chứng từ và bước tiếp theo. Hồ sơ liên quan tiền khách đứng trước các khoản của cửa hàng. | [Máy tính](screens/finora-accountant.png) · [Điện thoại](screens/finora-accountant-mobile.png) · [Hồ sơ](screens/finora-dossier-mobile.png) |

| Thành phần | Quy ước hiện hành |
|---|---|
| Nền và chữ | Nền trắng `#ffffff`, chữ `#171b1b`, chữ phụ `#616b6b`, đường phân cách `#e5e9e8`. Be Vietnam Pro, chữ số thẳng cột. |
| Điểm nhấn | Xanh bạc hà cho tổng phải nhận và vùng đang chọn. Nút chính màu đen. Trạng thái có nhãn, biểu tượng và màu riêng. Tiền phải hoàn khách luôn tách riêng. |
| Điều hướng | Từ 761px, thanh bên luôn dùng biểu tượng kèm chú giải, không còn chế độ mở rộng. Ở 760px trở xuống, điều hướng nằm dưới cùng và có nhãn. `Ctrl K` hoặc `⌘ K` mở tra cứu đơn. |
| Chủ doanh nghiệp | Giữ kỳ 28, 7, 3 hoặc 1 ngày khi chuyển cửa hàng. Chênh lệch theo ngày đặt đơn, tiền đã về theo ngày ghi có. Cảnh báo của kế toán và hồ sơ chờ duyệt theo cửa hàng, độc lập với kỳ. |
| Biểu đồ và bảng | Các cột chỉ tính phần tuần nằm trong kỳ. Chọn kênh để ghim số tiền vào tâm biểu đồ. Mở **Chi tiết** để xem đủ cột so sánh, phí và ghi có ngoài bán hàng. Số tiền mô phỏng tách khỏi tiền về sau xử lý. |
| Kế toán | Tổng quan đọc số tiền chốt từ `/view`, trạng thái từ `/workspace` cùng phiên bản. Hàng đợi chờ hai chữ ký phải kiểm tra bước một trong hồ sơ. Không đọc được thì ghi **Chưa xác minh**. |
| Thao tác | Chọn số lượng hồ sơ để mở đúng bộ lọc. Chọn thẻ trong Đối soát để lọc, chọn lại để bỏ lọc. Khi đổi tab hoặc chuyển hồ sơ trong màn Đối soát, bản nháp còn trong bộ nhớ. Lưu bản sửa trước khi rời màn hoặc tải lại trang. |
| Chuyển động | Chỉ chạy hiệu ứng chuyển trang khi đổi màn. Giữ số tiền hiển thị đúng ngay từ đầu. Hỗ trợ `prefers-reduced-motion`. |

Mã nguồn nằm trong `src/frontend/public/`. Màu dùng chung nằm ở `css/tokens.css`, điều hướng ở `js/components/chrome.js`. Kiểm thử bằng `node tests/frontend/run.mjs` và `python tests/frontend/owner-browser.py` khi frontend đang chạy.

## Lịch sử thiết kế đến v8

Các mô tả bên dưới ghi lại các phương án và phiên bản cũ. Ưu tiên v10 cho chủ doanh nghiệp và v9 cho kế toán.

Ngày: 10/12/2026. Người dùng chính: chủ cửa hàng / chủ hộ kinh doanh (xem `finora-system-overview.md` §2).
Thương hiệu: **Finora — AI Revenue Assurance Agent**. Logo và bảng màu lấy từ `Canva - download.png`; logo đã tách nền ở `src/frontend/assets/finora-mark.png`.
Bản chạy: `python -B scripts/run_services.py` rồi mở http://127.0.0.1:8080/ (file tĩnh ở `src/frontend/public/`). Mockup và các bản cũ đã gỡ khỏi repo, còn trong lịch sử git.

Mã giao diện: `src/frontend/public/js/views/` (Tổng quan, Xử lý, Cải tiến vận hành) và `src/frontend/public/js/components/` (thành phần dùng chung). CSS: `src/frontend/public/css/tokens.css`, `src/frontend/public/css/base.css`, `src/frontend/public/css/layout.css`, `src/frontend/public/css/components/`, `src/frontend/public/css/views/` và `src/frontend/public/css/layout-responsive.css`. Giữ thứ tự nạp trong `src/frontend/index.html`; sơ đồ tệp và cách debug nằm trong `src/frontend/README.md`.

## 1. Hướng thiết kế

Nhìn trước, đọc sau. Phong cách tham khảo repo tripguardian của đội: thanh điều hướng trên cùng, tiêu đề chữ hẹp in hoa, hero lớn có hình, card có ảnh bìa, thanh hành động tối dính đáy.

1. **Hình thay chữ.** Mỗi loại ca có một ảnh bìa SVG (xe giao hàng, ví, thẻ bị trừ hai lần, sổ…). Dòng tiền vẽ bằng Sankey, hạn trả vẽ bằng thước ngày.
2. **Mỗi chỗ một câu.** Giải thích dài nằm trong mục gập "Vì sao kết luận vậy?" và bản nháp.
3. **"Không cần làm" cũng là một kết quả.** Tiền trong hạn có khu "Sắp về", không hiện như lỗi.
4. **Mọi con số dẫn được tới chứng từ.** Bấm vào việc → đường đi của tiền → mã bản ghi và lý do.

## 2. Màu

| Token | Hex | Dùng cho |
|---|---|---|
| `--navy` | `#334CA2` | Nút chính, menu đang chọn, chữ nhấn |
| `--blue` | `#4D82CC` | Focus ring, gradient |
| `--sky` | `#65A7D4` | Biểu đồ, tiền đang về |
| `--teal` | `#65C8BA` | Nút trên nền tối, gradient |
| `--bg` | `#F1F4FF` | Nền trang |
| `--night` | `#212F6E` | Thanh hành động, khối câu kết luận |
| `--ink` / `--ink-2` | `#17214F` / `#56618C` | Chữ chính / chữ phụ |

**Trạng thái tiền** (luôn đi kèm chữ và icon, không chỉ dựa vào màu):

| Trạng thái | Màu / chữ / nền | `loss_stage` |
|---|---|---|
| Đã về | `#1E9C88` / `#0C6556` / `#E0F5F1` | `none` |
| Đang về | `#65A7D4` / `#1D5C88` / `#E5F1FA` | `in_transit` |
| Đang thiếu | `#E8830C` / `#944A00` / `#FFF0DC` | `at_risk`, `realized`, `unapplied`, `allocation` |
| Của khách | `#D93D5B` / `#A31F3C` / `#FDE7EB` | `excess` |
| Lệch sổ | `#C99700` / `#715500` / `#FFF5CC` | `accounting` |

Cam, đỏ, vàng nằm ngoài bảng màu logo; thêm vì cảnh báo tiền phải tách khỏi màu thương hiệu.

## 3. Chữ

- Tiêu đề: **Barlow Condensed** 700, in hoa.
- Thân: **Be Vietnam Pro** 400–700.
- Số tiền và mã: **JetBrains Mono**, `tabular-nums`, `₫` đứng sau.

## 4. Bố cục

| Màn | Nội dung |
|---|---|
| Tổng quan | Hero (sơ đồ Finora + thanh trạng thái tiền) → 4 ô số → card việc cần làm → Sankey + "Sắp về" |
| Cần làm | Card có ảnh bìa, lọc theo loại |
| Đơn hàng | Hàng có ảnh nhỏ và chuỗi 4 mốc, tìm theo mã |
| Kênh thu | Donut doanh số, thanh phí, khối gợi ý AI và phương án VPBank |
| Chờ duyệt | Chuỗi người duyệt bằng avatar, nút Duyệt |
| Nhật ký | Dòng thời gian thao tác |

Chi tiết đơn mở trong panel phải. Dưới 980px menu chuyển xuống đáy, card xếp 2 cột; dưới 620px xếp 1 cột.

## 5. Thành phần chính

| Thành phần | Mô tả |
|---|---|
| `MoneyBar` | Thanh trạng thái tiền; mỗi đoạn có nhãn và số; phần tiền của khách treo dưới trục |
| `StatusChip` | Chấm màu + chữ trạng thái; không dùng màu đơn lẻ |
| `MoneyText` | Định dạng `418.460 ₫`; số âm ghi "giữ thừa 922.807 ₫" thay vì dấu trừ cho chủ cửa hàng |
| `TaskRow` | Một việc cần làm: tiêu đề bằng lời thường, số tiền, ai làm, số người duyệt cần có |
| `MoneyTrail` | Các mốc: đơn → thu tiền → hạn về → payout/sao kê → sổ; mỗi mốc ✓ / ✗ / đang chờ, kèm mã chứng từ |
| `WhyPanel` | Lý do theo luật: ngày gốc, SLA, ân hạn, so với ngày chốt; mã luật |
| `AiDraft` | Bản nháp của AI kèm huy hiệu kết quả kiểm ("4/4 số khớp sổ tiền") hoặc cờ "Cần người xem" |
| `ApprovalSteps` | Người soạn → người duyệt 1 → người duyệt 2 (khi cần), có tên và thời điểm |

## 6. Giọng văn

- Viết cho chủ cửa hàng: "J&T chưa nộp tiền thu hộ", không viết "COD_NOT_REMITTED". Mã nguyên nhân hiện nhỏ cho kế toán.
- Nút nói đúng việc xảy ra: "Gửi duyệt yêu cầu đối soát", không viết "Xác nhận". Sau khi bấm, thông báo dùng cùng động từ.
- Đơn đang về: "Chưa cần làm gì. Tiền còn trong hạn đến 03/12. Hệ thống sẽ kiểm lại ngày 04/12."
- AI không bao giờ nói "đã gửi", "đã hoàn tiền". Chỉ nói "đề xuất", "bản nháp".

## 7. Chất lượng tối thiểu

- Tương phản chữ ≥ 4,5:1; focus ring 3px `--blue` luôn hiện khi dùng bàn phím.
- Vùng bấm ≥ 40×40px; mọi nút chỉ có icon đều có `aria-label`.
- Panel trượt là `dialog`: Esc để đóng, focus quay về hàng đã mở.
- Tôn trọng `prefers-reduced-motion`: tắt hiệu ứng vào trang, đường chảy và hình nổi.
- Kiểm ở 375, 768, 1024, 1440px.
- PII luôn che trong UI chia sẻ và trong prompt: `KH-••••`.

## 8. Giao diện desktop (`src/frontend/public/index.html`) — bản v3

**Màu.** Nền đào–kem (`#fff1e6` → `#ffeee2`), thẻ trắng, chữ `#1f1a17`, chữ phụ `#6b5e55`, cam thương hiệu `#ff6a2b` (chữ ink đậm lên trên cam, không dùng chữ trắng vì chỉ đạt 3,6:1). Màu trạng thái tiền cố định xuyên suốt: Đã nhận xanh lá `#1fa67a`, Đang về xanh dương `#4c7de0`, Đang thiếu cam `#ff6a2b`, Phải hoàn khách đỏ `#a81f3b`. Kênh giao dịch dùng thang cam–nâu, không dùng cầu vồng.

**Chữ.** Be Vietnam Pro, cỡ tối thiểu 12px cho chip, 13px cho chữ phụ, 15px cho nội dung. Số tiền chính 34–52px.

**Bố cục Tổng quan** (tối đa 1360px, lưới 12 cột, mọi thẻ cùng bo 22px):

| Hàng | Trái | Phải |
|---|---|---|
| 1 | Tổng tiền phải nhận (8 cột): một số lớn, thanh 3 đoạn, 3 nhóm có nhãn, cảnh báo hoàn khách khi có | Ô cam duy nhất "Cần xử lý ngay" (4 cột): tổng tiền thiếu, khoản lớn nhất, nút xem đề xuất |
| 2 | Việc cần xử lý (7 cột, tối đa 4 dòng, có chip trạng thái) | Theo dõi dòng tiền (5 cột) |
| 3 | Giao dịch theo kênh (12 cột): donut + thanh tỷ trọng | |

Mỗi con số chỉ xuất hiện một lần. ≤1180px thẻ cam nằm ngang dưới thẻ tổng tiền; ≤760px một cột.

**Cập nhật v4.**
- Nội dung rộng tối đa 1920px. Từ 1680px, hàng 1 là tổng tiền (6 cột) + thẻ cam (3) + theo dõi dòng tiền (3); hàng 2 là việc cần xử lý (6) + kênh giao dịch (6), nên màn lớn không còn trống hai bên.
- "Đang về / Đang thiếu" là hai nút icon trong tiêu đề thẻ theo dõi; chỉ nút đang chọn hiện chữ. Bỏ ô tổng tiền lặp lại và hàng "Khác" (Đã mất / Chưa xác định / Lệch sổ).
- **Bảng tóm tắt khi rê chuột** vào một vấn đề (chỉ máy có chuột, rộng ≥900px): hiện sau 260ms, nền còn lại mờ nhẹ, thẻ đang xem và dòng được chọn giữ nét. Bảng chỉ tóm tắt sự cố (số tiền, mô tả, trạng thái, căn cứ, số người duyệt, gợi ý AI). Phần xử lý sâu và AI nằm trong panel chi tiết, mở bằng nút trong bảng hoặc bấm vào dòng. `Esc` đóng bảng; người dùng bàn phím và cảm ứng bấm thẳng vào dòng để mở panel.

**Cập nhật v5.**
- Nút Đang về / Đang thiếu chỉ còn icon; rê chuột hoặc focus mới hiện tên. Dòng phụ ngắn một dòng.
- Khung có danh sách quá dài (Theo dõi dòng tiền, Việc cần xử lý) cuộn bên trong, không nở theo nội dung. Hai cột cạnh nhau giữ nguyên chiều cao theo hàng.
- Số tiền lớn co theo bề rộng khung (container query) ở vòng donut, ba nhóm tiền và thẻ cam; thanh kênh dùng cột cố định để thẳng hàng.
- Bảng hover gồm: Tóm tắt, **Trạng thái đơn** (đơn đang ở đâu) kèm các bước ✓ / ✗ / đang chờ và câu "kẹt ở đâu". Bỏ Căn cứ và Cần duyệt. Dữ liệu bước nằm trong `flows` ở `src/frontend/public/js/data/demo-fixtures.js`, chỉ dùng thông tin có trong dữ liệu ca.
- Làm mờ nền bằng một lớp phủ duy nhất khoét lỗ quanh thẻ đang xem (chỉ animate opacity), thay cho blur từng thẻ, để hết giật khi hover.


**Cập nhật v6 — màn Cải tiến vận hành.**
- Chia đôi: kịch bản bên trái (chiếm phần lớn), khung chat hẹp bên phải (`clamp(300px, 22vw, 356px)`, dính khi cuộn). Dưới 1100px chat xuống cuối trang.
- Bên trái, từ trên xuống: thẻ cam (một số lớn "Phí có thể giảm" + hình SVG tiền chuyển sang QR + điều khiển mục tiêu / kênh chuyển đi / tỷ trọng) → thanh phí vạch dọc hiện tại và mô phỏng (dải kẻ chéo là phần giảm được, có bảng số thay thế) → cột "giảm được bao nhiêu theo tỷ trọng" (bấm cột để chọn) + đồng hồ nửa vòng tiến tới mục tiêu → hai làn "tiền về sau mấy ngày" + kế hoạch và theo dõi.
- Màu kênh trên thanh phí cố định theo kênh, không đổi khi đổi kênh nguồn (`feeColors` trong `src/frontend/public/js/components/scenario-charts.js`, đã chạy `validate_palette.js`: khoảng cách cặp kề đạt, còn cảnh báo tương phản nên có nhãn và bảng).
- Chat chỉ đổi giả định (tỷ trọng, mục tiêu, kênh chuyển đi, mục tiêu giảm bằng tiền). Số do code tính lại và hiện dạng "trước → sau". Có Hoàn tác. Chat không tự lưu hay triển khai. Kênh nhận chỉ có QR cổng vì chỉ kênh này có đủ số liệu phí và thời gian. Bộ hiểu lời là luật từ khóa trong `answer()` ở `src/frontend/public/js/components/scenario-chat.js`, chưa nối LLM.
- (v7) Khung kịch bản chỉ hiển thị: bỏ thanh trượt, chip chọn và cột bấm được. Giả định hiện dạng chữ + thanh tỷ trọng chỉ đọc; mọi thay đổi đi qua chat.
- (v8) Thẻ "Phí thu theo kênh" đổi từ thanh vạch dọc sang thanh ngang theo kênh: dòng tổng "hiện tại → mô phỏng" kèm phần trăm giảm, mỗi kênh một thanh, phần kẻ chéo cam là phí giảm, kẻ chéo đen là phí tăng, chip số tiền chênh bên phải.
