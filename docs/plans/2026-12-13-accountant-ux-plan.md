# Đối soát: khung đơn, gom cụm, duyệt & thực hiện — 13/12/2026

## Mục đích

Kế toán đọc một lần là trả lời được bốn câu hỏi của đề: mỗi đơn phải nhận bao nhiêu và khi nào; lệch kiểu gì;
vì sao, ai xử lý, bao nhiêu tiền; làm gì, ai duyệt, chứng từ nào, khi nào không cần làm.

## Quyết định (đã chốt với người dùng)

- Giữ giao diện cam/kem hiện tại.
- Bỏ tab Tri thức. Tri thức chỉ là ghi chú 1–2 câu trong khung đơn, LLM viết, có câu mẫu dự phòng.
- Rê chuột vào dòng thì khung phải đổi. Đang sửa biểu mẫu thì không đổi.
- Gom cụm = cùng đối tác + cùng nguyên nhân: dùng chung một biểu mẫu, chỉ khác mã đơn và số tiền.
- Khung đơn: tóm tắt → đơn hàng (bán gì, phương thức, mã giao dịch) → hành trình có đánh dấu chỗ kẹt →
  cách xử lý dạng bước → ghi chú → chứng từ (gập). Không nhãn "AI".
- Bỏ "Yêu cầu chỉnh sửa". Kế toán sửa thẳng biểu mẫu; bản sửa là phiên bản đề xuất mới, phải duyệt lại.
- Luật duyệt giữ nguyên (C05/C06). Đơn một người: "Duyệt & thực hiện". Đơn hai người (trên 1 triệu hoặc đụng
  sổ): "Gửi chủ duyệt" (chữ ký bước 1), chủ xem đủ hồ sơ rồi "Duyệt & thực hiện". Thực hiện = bàn giao mô phỏng.
- Màn chủ dùng cùng hộp chọn cửa hàng có ô tìm.

## Phương án đã cân nhắc

- Gom cụm ở server bằng endpoint batch — bỏ: client gọi lần lượt từng đơn là đủ, mỗi đơn vẫn có phiên bản,
  chữ ký và nhật ký riêng, lỗi đơn nào báo đơn đó.
- Sửa thẳng `draft_package` của phiên bản cũ — bỏ: phiên bản đề xuất bất biến, chữ ký gắn với phiên bản.

## Các phần

1. **Backend**
   - `presentation/journey.py`: thông tin đơn, hành trình, biểu mẫu chung (từ release + snapshot, không đọc PII).
   - `workspace`: thêm `partner_name`, `group`, `approvers_required` cho mỗi dòng.
   - `POST /api/merchants/{mid}/cases/{key}/revise` `{version, message}`.
   - `GET /api/merchants/{mid}/cases/{key}/note`: ghi chú ngắn.
2. **Kế toán**: `views/accountant.js`, `views/accountant-case.js`, bỏ màn tri thức.
3. **Chủ**: hộp chọn cửa hàng; Hộp duyệt hiện giải pháp đề xuất và nút "Duyệt & thực hiện". Khung đơn chỉ có ở
   giao diện kế toán.
4. **Tài liệu**: changelog C05/C06/C13.

## Kiểm tra

`python -m pytest -q` · `node --test tests/frontend` · chạy ba server và xem trên trình duyệt ở MCH-018, MCH-011.
