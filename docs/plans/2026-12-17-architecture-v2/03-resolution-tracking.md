# Giao việc 03 · Trụ Resolution + Tracking · M3 Case Resolution

**Đầu ra:** `docs/components-v2/m3-case-resolution.md` · Effort gợi ý `xhigh` · Đọc trước [hướng dẫn chung](00-subagent-guide.md).

## Mục tiêu

Biến mỗi nghĩa vụ đã xác định thành **việc có người giữ, có hồ sơ dùng được ngay và được theo đến khi tiền thật sự về hoặc kết thúc có thẩm quyền**. M3 gộp Recovery Agent (C05) và vòng đời xử lý (C06) vào một aggregate `Case`.

## Tình huống thật cần phục vụ

- Khách báo bị thu hai lần 931.000 đ tại quầy, đang đứng chờ câu trả lời. Quầy nói đã hoàn ngoài hệ thống.
- Lô COD bị giữ 50.000 đ, đã có phiếu R17 với hãng. Hãng hứa bù, mới về 30.000 đ.
- Phạt 15.000 đ trên sàn, chưa biết hạn khiếu nại.
- Kế toán lập phiếu rồi nghỉ việc. Người mới tiếp quản.
- Hai người duyệt, một người có hai tài khoản. Phiên bản nháp đổi sau khi ký.
- Ca không có quy trình xử lý phù hợp (hiện 17 hồ sơ ra `no_action`).

## Bất biến không thương lượng

Không gửi, không chi, không sửa sổ. Đã duyệt khác đã thực hiện, đã gửi khác đã thu hồi. Đóng từng nghĩa vụ chỉ khi M1 xác nhận hoặc có quyết định kết thúc có thẩm quyền. Tiền khách ưu tiên. Số người duyệt chỉ do F3 quyết. Không có trạng thái "không cần làm gì" cho ca chưa có quy trình.

## Câu hỏi khó bản thiết kế phải trả lời

- Mô hình `Case` và trạng thái: nhiều nghĩa vụ trong một ca, bù một phần, mở lại, thay thế phiên bản kế hoạch.
- Recovery dùng `resolution_paths[]` của F2 thế nào: lọc theo điều kiện, xếp hạng theo tiền khách, rủi ro lỡ hạn, chứng cứ, phiếu đang mở, bối cảnh M5.
- Gói hồ sơ cho từng bên nhận thật (ngân hàng, cổng thanh toán, sàn, hãng vận chuyển): chứng từ, bảng phân bổ, nội dung, bản nội bộ và bản ra ngoài.
- Ba loại mốc: hạn đối tác, hẹn khách, nhắc nội bộ. Nhắc việc khi đóng trình duyệt và sau khởi động lại.
- Bàn giao ca, thu hồi quyền người nghỉ, chống gửi trùng khi mất phản hồi.
- Một transaction cho kế hoạch, trạng thái và sự kiện.

## Hiện trạng cần biết

Mã: `src/backend/recovery/` (api, policy, agent, fallback, checks), `src/backend/resolution/` (binding, lifecycle, outcome). `propose` gọi `options_for` trước khi đọc báo cáo điều tra. Lỗi `no_action`: [review 14/12 §2](../../architecture/architecture-review-2026-12-14.md). Ca R05, R10 đang chờ hoàn phải chặn lệnh mới. L2 cũ: `c05-recovery-agent.md`, `c06-resolution-lifecycle.md`. Hành trình chi tiết: [six-core-values §5–6](../2026-12-15-six-core-values-spec.md), [MVP vận hành §4](../../architecture/operational-mvp.md).

## Xong khi

Người nhận phiếu ở đối tác nhận được hồ sơ đủ ngay lần đầu. Người tiếp quản không phải gọi người cũ. Không có đường nào dẫn tới hoàn hai lần, đòi tiền đã về hoặc đóng ca thiếu chứng cứ. Mỗi nhánh phản hồi có phép thử.
