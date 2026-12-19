# Giao việc 07 · Nền Data + Orchestration · F1 Data Platform, F4 Runtime

**Đầu ra:** `docs/components-v2/f1-data-platform.md`, `docs/components-v2/f4-runtime.md` · Effort gợi ý `high` · Đọc trước [hướng dẫn chung](00-subagent-guide.md).

## Mục tiêu

Hạ tầng để Finora **nhận dữ liệu thật đáng tin, lưu thống nhất dễ quản lý, chạy mọi việc dài và việc AI ở nền** mà vẫn nhanh, rẻ, phục hồi được. F1 gộp tiếp nhận (C01) và trạng thái dùng chung (C09). F4 gộp điều phối (C10), bộ chạy Agent và AI gateway.

## Tình huống thật cần phục vụ

- Sao kê ngân hàng Việt Nam dạng Excel/CSV mỗi ngân hàng một kiểu, API ngân hàng khi có. Bảng kê sàn, cổng thanh toán, hãng vận chuyển. Sổ từ phần mềm kế toán phổ biến.
- Tệp gửi trùng, tệp sửa, tệp thiếu ngày, mã hóa ký tự, số tiền định dạng khác nhau.
- 12 SME pilot rồi mở rộng nhiều nghìn shop. Một shop vài chục đến vài chục nghìn đơn mỗi tháng.
- Gọi AI chậm hoặc lỗi, merchant khác không được chờ. Máy khởi động lại giữa lúc nhắc việc.
- Thêm bộ dữ liệu kiểm thử mới mà không sửa code.

## Bất biến không thương lượng

Giữ nguyên tệp gốc, địa chỉ theo sha256. Ghi trạng thái và sự kiện cùng transaction. Mỗi module chỉ ghi schema của mình. RLS theo tenant. Consumer idempotent. AI không nằm trên đường request đồng bộ. Dataset chỉ là fixture.

## Câu hỏi khó bản thiết kế phải trả lời

- Hợp đồng adapter: khai báo ngữ nghĩa nguồn, độ phủ, mapping, kiểm tổng, phiên bản. Danh mục adapter ưu tiên cho pilot.
- Schema PostgreSQL, envelope bitemporal, role, RLS, chỉ mục, phân vùng theo thời gian, lưu giữ và xóa.
- Outbox, relay, hàng job trong Postgres, thử lại, dead-letter, thứ tự theo merchant, khi nào cần broker riêng.
- Read model: cập nhật, dựng lại, độ trễ cho phép, hiển thị mốc số liệu.
- AgentTask, SkillSpec, ngân sách, AI gateway, đổi nhà cung cấp mô hình, ghi chi phí.
- Lịch (S09/S10, nhắc việc), quan sát, SLO, sao lưu, migration không dừng, đường chuyển từ SQLite + HTTP :8100 hiện tại.
- Cấu trúc `datasets/` và bộ kiểm acceptance tự phát hiện.

## Hiện trạng cần biết

Mã: `src/backend/data_integration/`, `src/backend/shared_state/`, `src/backend/api/db_client.py`, `src/database/` (server, store, schema.sql), `src/backend/orchestrator/` (service, events), `src/backend/agents/` (runner, prompts), `src/backend/api/server.py` (khóa handler chung). Số đo: queue 21 lượt gọi DB, refresh rỗng 1.932 lượt ([review API §4](../../architecture/financial-intelligence-knowledge-api-review.md)). Chạy hiện tại: `python -B scripts/run_services.py`.

## Xong khi

Một kỹ sư vận hành dựng được môi trường staging từ tài liệu. Có số liệu mục tiêu và cách đo cho độ trễ, chi phí, phục hồi. Lộ trình chuyển từ hiện trạng không làm mất dữ liệu, mỗi bước có cổng kiểm.
