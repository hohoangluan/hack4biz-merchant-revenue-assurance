# Giao việc 08 · Nền Trust + Experience · F3 Trust, E1 Experience

**Đầu ra:** `docs/components-v2/f3-trust.md`, `docs/components-v2/e1-experience.md` · Effort gợi ý `xhigh` · Đọc trước [hướng dẫn chung](00-subagent-guide.md).

## Mục tiêu

**F3:** đúng người, đúng quyền, đúng phiên bản, có nhật ký, để chủ doanh nghiệp dám giao việc tiền bạc cho hệ thống và kiểm toán được. **E1:** hai giao diện cho kế toán và chủ cùng nhìn một sự thật, mở nhanh, dễ hiểu, không tự tính lại số.

## Tình huống thật cần phục vụ

- Doanh nghiệp có kế toán, kế toán trưởng, chủ, người duyệt thứ hai, kế toán dịch vụ thuê ngoài quản lý nhiều doanh nghiệp.
- Một người có hai tài khoản. Người duyệt nghỉ phép. Kế toán nghỉ việc giữa lúc đang mở hồ sơ.
- Hoàn tiền khách có thay đổi sổ cần hai người duyệt. Nháp đổi sau khi đã ký một bước.
- Chủ đồng ý dùng doanh thu đã xác minh cho mục đích khác (consent) rồi rút lại.
- Kế toán mở ca lúc 8 giờ với 50 việc. Chủ xem trên điện thoại, chỉ cần biết việc cần quyết.
- Agent cần quyền đọc công cụ và bộ nhớ theo từng lượt.

## Bất biến không thương lượng

F3 là nguồn duy nhất cho quy tắc và số người duyệt. AI không có quyền ký. Kiểm lại quyền khi ký và khi bàn giao. Danh tính do server xác định. E1 không giữ trạng thái nghiệp vụ, không tính lại số, không gọi AI đồng bộ. Lệnh sửa bối cảnh, ghi chú, tùy chọn đi vào M5.

## Câu hỏi khó bản thiết kế phải trả lời

**F3**
- Mô hình danh tính (OIDC), thành viên theo tenant, merchant, điểm bán đã xác thực, vai trò và quyền.
- Quy tắc duyệt: ngưỡng, nhóm hành động không tách được, hai người độc lập, ủy quyền, vắng mặt.
- ToolGrant, MemoryGrant, kiểm đầu ra AI, thu hồi giữa lượt.
- Consent theo mục đích, nhật ký kiểm toán không sửa được, nghĩa vụ bảo vệ dữ liệu cá nhân hiện hành (có nguồn).

**E1**
- Thông tin trên từng màn chính của hai vai, thứ tự ưu tiên, trạng thái trống, lỗi, dữ liệu cũ, đang phân tích.
- BFF: gom read model, lệnh, lỗi, phiên bản, phân trang. Hợp đồng HTTP mô tả bằng OpenAPI.
- Hiệu năng mục tiêu và cách đo trên thiết bị thật.

## Hiện trạng cần biết

Mã: `src/backend/governance/` (authz, approval, consent, audit, identity, validation), `src/backend/presentation/`, `src/backend/api/routes/`, `src/frontend/public/`. Danh tính demo qua header `X-Finora-Principal`. Giữ phong cách giao diện hiện tại (kem, cam, thanh điều hướng dạng viên), xem `docs/design/design-system.md`. API spec: `docs/submission/api-spec.md`, mẫu OpenAPI: `docs/architecture/case-workspace.openapi.yaml`. L2 cũ: `c11-trust-governance.md`, `c13-merchant-experience.md`.

## Xong khi

Một kiểm toán viên truy được mọi quyết định tiền từ phát hiện tới người duyệt và kết quả. Không có đường vượt quyền, ký trùng người hoặc lộ chéo tenant. Kế toán và chủ đọc mô tả màn hình và thấy đúng việc mình cần làm.
