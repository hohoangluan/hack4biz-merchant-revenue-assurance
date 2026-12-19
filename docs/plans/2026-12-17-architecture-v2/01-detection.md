# Giao việc 01 · Trụ Detection · M1 Reconciliation

**Đầu ra:** `docs/components-v2/m1-reconciliation.md` · Effort gợi ý `xhigh` · Đọc trước [hướng dẫn chung](00-subagent-guide.md).

## Mục tiêu

Thiết kế lõi đối soát để kế toán **tin được con số** mà không phải tự cộng lại: tiền chênh ở đâu, khi nào, bao nhiêu, của ai. M1 là nguồn sự thật tài chính duy nhất. Nếu M1 sai, mọi Agent và mọi phê duyệt phía sau đều sai.

## Tình huống thật cần phục vụ

- Shop bán đa kênh: web tự vận hành (VietQR, cổng thanh toán, COD qua GHN/GHTK), sàn (Shopee, TikTok Shop, Lazada), POS tại quầy. Tiền về qua nhiều lô gộp, nhiều tài khoản.
- Sàn ghi tiền vào số dư rồi mới chuyển về ngân hàng. Hãng vận chuyển giữ COD theo phiên, trừ phí và phạt. Cổng thanh toán quyết toán T+n, có hoàn, có đảo.
- Sao kê đến muộn, tệp bị sửa và gửi lại, một khoản báo có gộp nhiều lô, một lô tách nhiều báo có, phí điều chỉnh cả kỳ.
- Khách trả nhiều lần, thu trùng, thu vượt, hoàn một phần, hoàn bị đảo kỳ sau.

## Bất biến không thương lượng

Tất định, không AI, không mạng ngoài. Bảo toàn tiền. Thiếu dữ liệu không bằng 0. Không bù trừ giữa hai bên hưởng khác nhau. Mọi số truy được tới dòng nguồn. Quy tắc chỉ lấy từ chính sách đã phát hành (F2 S03).

## Câu hỏi khó bản thiết kế phải trả lời

- Mô hình dữ liệu cho đường tiền nhiều chặng và cho **Obligation**: một vụ nhiều nghĩa vụ, nghĩa vụ tách và gộp, phân bổ một lần.
- So **ba số cấp lô** (tổng chi tiết, tiêu đề lô, báo có có dấu) và cách giữ chênh ở lô khi chưa đủ căn cứ phân bổ cho đơn.
- Tính lại gia tăng khi có tệp mới hoặc tệp sửa: phạm vi ảnh hưởng, phiên bản release, so khác biệt với mốc cũ.
- Hạn và thời gian: lịch làm việc, giờ chốt, múi giờ, ngày nghỉ lễ Việt Nam, mốc biết thông tin.
- Hiệu năng: đối soát một kỳ cho chuỗi nhiều cửa hàng, nhiều triệu dòng, trong worker.
- Hợp đồng đầu ra cho M2, M3, M4 và read model.

## Hiện trạng cần biết

Mã: `src/backend/financial_intelligence/` (engine, matching, actuals, integrity, diagnosis). Lỗi đã tái hiện: báo có giảm 1.000 đ vẫn ra `exposure 0` ([review 14/12 §2](../../architecture/architecture-review-2026-12-14.md)). Ca mô phỏng phải đúng: P01, R02 còn 631.000 đ, R03 còn 0, R08 còn 623.000 đ, B06 thiếu 27.000 đ ở lô, B10 hai chênh ngược dấu, F03 hai khoản 20.000 đ và 2.000 đ ([merchant-scenarios](../../../datasets/merchant-scenarios/README.md)). L2 cũ: `docs/components/c02-financial-intelligence.md`.

## Xong khi

Một kỹ sư triển khai được mà không phải đoán. Một kế toán trưởng đọc ví dụ và đồng ý đó là cách đối soát đúng. Mỗi quy tắc có phép thử đạt/trượt, gồm phép thử metamorphic. Ghi rõ phần nào cần chuyên gia kế toán xác minh.
