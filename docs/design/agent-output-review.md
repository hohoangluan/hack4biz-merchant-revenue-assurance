# Đánh giá đề xuất AI của Finora

Ngày thử 15/12/2026. Dữ liệu demo chốt đến 02/12/2026. Đã gọi mô hình qua 9Router trên máy chạy Finora. Kết quả mô tả mẫu thử này, chưa đo hiệu quả thu hồi tiền hoặc tiết kiệm thực tế.

## Xem giao diện với phản hồi từ AI

| Người xem | Màn hình | Nội dung |
|---|---|---|
| Chủ cửa hàng | [Cải tiến vận hành](screens/store-analysis/prevention.png) | Xem kênh ưu tiên, căn cứ và các phương án khác. Giao diện xếp thứ tự theo số liệu, tách phần tính thử khỏi đề xuất. |
| Chủ cửa hàng | [Tư vấn theo mục tiêu](screens/store-analysis/advice.png) | Chọn phương án bên trái để đọc kế hoạch, cách đánh giá và điều kiện báo chủ. |
| Chủ cửa hàng | [Chi tiết phương án](screens/store-analysis/strategy.png) | Điều chỉnh ưu tiên, xem số liệu của nhóm giao dịch liên quan và lưu lựa chọn. |
| Kế toán | [Đề xuất theo kênh](screens/store-analysis/channels.png) | Đối chiếu số tiền, tỷ lệ đơn có vấn đề và việc từng người cần làm. |
| Kế toán | [Hồ sơ thu trùng](screens/store-analysis/proposal.png) | Kiểm tra hai giao dịch và mở chứng từ gắn với hướng xử lý của agent. |

## Đề xuất phòng ngừa và cải tiến theo kênh

Đọc phản hồi của 13 kênh thuộc 5 cửa hàng qua API. So sánh cùng danh sách cửa hàng và dữ liệu. Kiểm tra tiêu đề, căn cứ, người thực hiện và cách đánh giá.

| Tiêu chí | v4 | v5 | v6 đang dùng |
|---|---:|---:|---:|
| Tiêu đề lặp cụm “rà soát” | 13/13 | 0/13 | 0/13 |
| Đủ bốn trường trong kế hoạch | 13/13 | 13/13 | 13/13 |
| Lý do qua kiểm tra với nguồn AI | 13/13 | 13/13 | 13/13 |

- **v4** đã đủ trường nhưng “Rà soát đối soát COD với JNT” chưa cho kế toán biết bắt đầu từ đâu. Tiêu đề cũng lặp cùng động từ cho những vấn đề khác nhau.
- **v5** chuyển sang hành động cụ thể như “Ghép vận đơn J&T với bảng kê chuyển tiền”. Khi đọc kỹ có trường hợp yêu cầu liên hệ VietQR hoặc tìm bảng kê VietQR. Với Shopee, một câu giải thích còn lẫn số thiếu đã ghi nhận với số tiền cuối cùng có thể thu hồi.
- **v6** yêu cầu chọn chứng từ đúng phương thức. Với VietQR, agent đã nêu cách ghép mã chuyển khoản và đơn hàng với ghi có ngân hàng. Với Shopee, agent đã phân biệt khoản thiếu ghi nhận với khoản bị khấu trừ hoặc chờ chuyển. Xem [đề xuất](screens/store-analysis/prevention.png) và [kế hoạch theo vai trò](screens/store-analysis/strategy.png).

**Điểm còn hạn chế.** Một số câu vẫn dài hoặc dùng từ chuyên môn như “thừa ròng”. Lời giải thích có thể chứa giả thuyết về nguyên nhân. Các bước kiểm tra tự động không chứng minh mọi suy luận đúng. Chủ và kế toán cần dựa vào chứng từ trước khi quyết định. Không dùng tỷ lệ đầy đủ trường làm thước đo độ chính xác tài chính.

## Cách đưa vào giao diện

| Nguồn | Phần trình bày | Kiểm soát |
|---|---|---|
| [Cải tiến vận hành theo kênh](../../src/backend/agents/prompts/prevention.v6.md) | `plan_vi.title`, `rationale`, `plan_vi.owner`, `plan_vi.accountant`, `plan_vi.measure` | Đối chiếu nguồn từng trường trong `trace.narrative`. Không mang kế hoạch cũ sang lựa chọn khác. |
| [Tư vấn toàn cửa hàng](../../src/backend/agents/prompts/owner_advice.v2.md) | `plans[].title`, `summary`, `body`, `actions` gồm chủ, kế toán, cách đánh giá và khi nào dừng | Bỏ phần không qua kiểm tra. Mục tiêu do người dùng nhập chỉ làm ngữ cảnh. |
| [Xử lý hồ sơ](../../src/backend/agents/prompts/recovery.v5.md) | `rationale` và `advisory_sections[]` gồm `title`, `body`, `refs` | Chỉ mở chứng từ của hồ sơ đó. Thẩm quyền và điều kiện duyệt vẫn do quy trình quyết định. |

Với câu hỏi “Cửa hàng nên ưu tiên làm gì để tiền về đúng hạn?”, agent trả hai phương án cho Organic Góc Bếp. Phương án đầu ghép vận đơn GHN và J&T với bảng kê và sao kê. Phương án sau kiểm tra ZaloPay. Cả hai có đủ bốn bước. Một phần văn bản bị bộ kiểm tra loại và giao diện có thông báo. Bộ lọc riêng tư có thể nhầm một số từ thông dụng trong tiếng Việt với tên người.

Sáu hồ sơ demo chưa ký được lập lại bản nháp. Cả sáu có lý do nguồn AI, mỗi hồ sơ có hai hoặc ba mục kiểm tra kèm chứng từ. Ví dụ với ORD-00373, agent yêu cầu xác minh giao dịch đảo và khoản đã hoàn trước khi đề nghị hoàn tiếp. Không hồ sơ nào trong sáu hồ sơ được ký hoặc bàn giao trong lần thử.

## Đối chiếu hai biểu đồ

Tại Denim Dust Studio, doanh thu từ 05/11 đến 02/12 là 21.090.000 ₫. Còn thiếu tại ngày chốt là 1.838.585 ₫, gồm 1.723.585 ₫ qua J&T, 100.000 ₫ qua VietQR do khách trả thiếu và 15.000 ₫ qua Shopee. Đây là phân bổ theo giao dịch, chưa xác định bên phải chịu thiệt hại cuối cùng.

Cả hai tổng đều được kiểm tra riêng cho ba cửa hàng, lần lượt ở kỳ 28, 7, 3 và 1 ngày. Khi đổi kỳ, doanh thu thay đổi theo ngày đặt đơn. Tồn đọng vẫn gồm các khoản từ kỳ trước còn thiếu tại cùng ngày chốt. Tiền đang về và tiền phải hoàn khách không đi vào biểu đồ tiền thiếu.

## Kiểm tra lại

Các kiểm thử trong `tests/backend/presentation/test_owner_position.py`, `tests/backend/prevention/`, `tests/backend/recovery/`, `tests/frontend/owner.test.mjs` và `tests/frontend/owner-browser.py` kiểm tra cách cộng, lọc, gắn nguồn và trình bày. Để xem nội dung đã phát hành, đọc `GET /api/merchants/{mid}/recommendations` với tài khoản được cấp quyền. Kiểm tra `prompt_version`, `source`, `plan_vi` và `trace.narrative`. Nội dung sinh lại có thể khác giữa các lần chạy.
