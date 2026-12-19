# Giao việc 05 · Trụ Business Memory · M5 Business Knowledge

**Đầu ra:** `docs/components-v2/m5-business-knowledge.md` · Effort gợi ý `high` · Đọc trước [hướng dẫn chung](00-subagent-guide.md).

## Mục tiêu

Một nơi duy nhất giữ **mọi hiểu biết về từng doanh nghiệp**: hồ sơ, mục tiêu và ràng buộc của chủ, quy ước xử lý, tiền lệ thành công và thất bại, tài liệu bàn giao, tùy chọn của từng người. Kết quả mong muốn: kế toán mới tiếp quản không phải gọi người cũ, không ai bị hỏi lại điều đã trả lời, và Agent đưa ra gợi ý đúng cửa hàng đó. M5 gộp C14, Merchant Context (Z8), hồ sơ doanh nghiệp và tùy chọn người dùng.

## Tình huống thật cần phục vụ

- Ngày đầu kết nối, chưa có lịch sử. Vẫn phải dùng được ngay, không bảng hỏi bắt buộc.
- Kế toán bổ sung mã vận đơn sau khi hãng trả hồ sơ. Lần sau nên tự nhắc.
- Chủ muốn thu tiền nhanh trong tháng này nhưng giữ nhà cung cấp ở kênh WEB.
- Một chủ có hai cửa hàng An và Bình, cách làm với cùng đối tác khác nhau.
- Quy ước GHN không được áp cho GHTK. Hợp đồng đổi làm quy ước cũ hết đúng.
- Kế toán quản lý nhiều doanh nghiệp. Người nghỉ việc chuyển sang công ty khác.

## Bất biến không thương lượng

Tri thức là ngữ cảnh, không phải bằng chứng, không cấp quyền, không sửa số. Lọc phạm vi trước khi xếp hạng. Được phép trả rỗng. Người có tên xác nhận. AI không tự nâng giả thuyết thành quy ước. Không đưa dữ liệu doanh nghiệp này sang doanh nghiệp khác. Bitemporal: tái hiện quyết định cũ chỉ với điều đã biết lúc đó.

## Câu hỏi khó bản thiết kế phải trả lời

- Mô hình dữ liệu và vòng đời từng loại tri thức (observed → candidate → confirmed → suspended → retired), envelope dùng chung với F2.
- Học trong lúc làm: từ sự kiện nào, khi nào đề nghị lưu, điền sẵn gì, ai xác nhận, phạm vi mặc định.
- Truy xuất theo tác vụ cho từng Agent: tiêu chí liên quan, giới hạn số mục, giải thích vì sao chọn, khi nào trả rỗng. Bằng chứng hiện tại: 112/273 kết quả đầu chỉ khớp yếu.
- Mất hiệu lực tự động khi hợp đồng, chính sách hoặc phản ví dụ xuất hiện.
- Bàn giao nhân sự, quyền riêng tư của ghi chú cá nhân, xóa theo yêu cầu.
- Cách đo cá nhân hóa có ích: bật và tắt từng nguồn tri thức trên cùng hồ sơ.

## Hiện trạng cần biết

Mã: `src/backend/knowledge/` (profile, build, retrieval, lifecycle, harvest, alerts), `src/backend/prevention/owner.py` (bối cảnh chủ Z7a), ghi Z8 trong `src/backend/orchestrator/service.py`. `context_ref` là `None`. Ghi chú kế toán thành ứng viên với `source_refs=[]`. Mục `needs_review` vẫn được trả. Phân tích chi tiết: [final-recommendations §2–6](../../architecture/final-recommendations.md). L2 cũ: `c14-business-knowledge.md`.

## Xong khi

Người tiếp quản dựng lại được một vụ trong vài phút. Không có đường nào để tri thức sai phạm vi hoặc hết hiệu lực vào khuyến nghị. Có thước đo số lần hỏi lại, thời gian dựng lại vụ, lần dùng sai phạm vi.
