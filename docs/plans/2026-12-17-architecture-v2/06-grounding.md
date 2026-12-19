# Giao việc 06 · Nền Grounding · F2 Policy & Grounding

**Đầu ra:** `docs/components-v2/f2-policy-grounding.md` · Effort gợi ý `xhigh` · Bật web search · Đọc trước [hướng dẫn chung](00-subagent-guide.md).

**Bản nháp ngày 19/12** nằm tại [F2 Policy & Grounding](../../components-v2/f2-policy-grounding.md). Phân biệt nguồn ban hành nội bộ hoặc bên ngoài với phạm vi công khai hoặc hạn chế.

[Policy Agent](../../architecture/agent-architecture.md#policy) phụ trách cả hai luồng xây dựng nguồn, gồm PDF nội bộ có OCR theo trang và nguồn chính thức công khai. Investigation hỏi điều kiện kiểm giả thuyết. Recovery hỏi điều kiện hành động. Cả hai qua bộ điều phối, không tự đọc kho.

## Mục tiêu

Mọi số tiền, hạn, quyền khiếu nại và đề xuất của Finora **trỏ được về điều khoản cụ thể, đúng phạm vi, còn hiệu lực tại đúng thời điểm**. F2 giữ quy định dùng chung và hợp đồng riêng theo phiên bản, cung cấp `resolution_paths[]` cho M3, tự tìm căn cứ công khai khi thiếu, tự phát hiện khi quy định đổi.

## Tình huống thật cần phục vụ

- Tiền Shopee chưa về ngân hàng: chặng số dư sàn khác chặng rút về ngân hàng.
- Thất lạc kiện, sai phí vận chuyển, mỗi loại có hạn khiếu nại và tuyến riêng. Shop tự thuê hãng khác với vận chuyển do sàn hỗ trợ.
- Khấu trừ ghi là thuế theo văn bản có điều khoản sửa đổi, hiệu lực lùi, có dự thảo.
- Phụ lục hợp đồng riêng của một shop khác điều khoản chung của đối tác.
- Nhiều shop cùng thiếu một tài liệu công khai. Nguồn bị gỡ hoặc đổi URL.

## Bất biến không thương lượng

Chỉ bản đã phát hành mới là căn cứ ràng buộc. M1 chỉ dùng bộ phân giải tất định, không gọi Agent. Agent không tự phát hành. Không gửi mã đơn, tên shop, số tiền, hợp đồng ra ngoài. Không để mô hình tự quyết thứ tự ưu tiên giữa luật, hợp đồng và hướng dẫn sàn. Trường hạn trống không có nghĩa được phép chờ.

## Câu hỏi khó bản thiết kế phải trả lời

- Mô hình nguồn, văn bản, phiên bản, điều khoản, quan hệ sửa đổi/thay thế/bãi bỏ, hiệu lực và chuyển tiếp.
- `PolicyAnswer` từng ý và `resolution_paths[]` theo nguyên nhân: cấu trúc, điều kiện, hạn (sự kiện bắt đầu, lịch, múi giờ, cách đếm), đầu mối, chứng từ, hướng thay thế.
- Tra nguồn công khai an toàn (S09): danh mục nguồn được duyệt cho Việt Nam, cách tách dữ liệu riêng, lưu và dùng lại, 0 lượt web lần hai.
- Giám sát thay đổi (S10): phát hiện văn bản mới ở URL khác, nội dung trang cũ đổi, dự thảo vs bản ký vs đính chính, rà hồ sơ phụ thuộc.
- Quy trình thẩm định và phân công người duyệt (nghiệp vụ đối tác, thuế, pháp chế).
- Đo: tỷ lệ Recovery chọn đúng hướng, đúng hạn ở lần đầu; độ trễ phát hiện thay đổi.

## Hiện trạng cần biết

Mã: `src/backend/policy_catalog/` (parameters, playbooks, actions, case_priority, vpbank), `src/backend/recovery/policy.py`. S03 và một phần S08 đã chạy cục bộ, xem [bản đồ hiện trạng](../../architecture/implementation-map.md#policy-now). S09 và S10 còn là thiết kế. Thiết kế đã có: [final-recommendations §7](../../architecture/final-recommendations.md#policy-agent), [agent-architecture §2 C12](../../architecture/agent-architecture.md#policy). L2 cũ: `c12-policy-capability-catalog.md` gồm POL-01…18. Mọi trích dẫn văn bản pháp lý và chính sách đối tác phải kiểm lại nguồn gốc và hiệu lực tại thời điểm viết.

## Xong khi

Người phụ trách pháp chế đồng ý mô hình hiệu lực và quan hệ văn bản. Hai hồ sơ cùng nguyên nhân khác điều kiện nhận hai hướng khác nhau, có điều khoản quyết định. Có ca thử cho đổi mốc tính phạt, hiệu lực lùi, nguồn bị thu hồi, đổi shop.
