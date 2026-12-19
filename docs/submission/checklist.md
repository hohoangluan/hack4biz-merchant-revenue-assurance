# Chốt hồ sơ Hack4Biz · 22–23/12/2026

[Chỉ mục 11 mục theo form](../../README.md) · [Kịch bản 04:00](video/script.md)

## Cây phát hành

Dựng vùng xuất riêng từ danh sách cho phép. So cả lịch sử Git dự định chia sẻ, không dùng `git add .`. Mỗi mục có một bản chính. Tên dưới đây tính từ gốc repo.

- C1 · `feat: assemble runnable three-service MVP`. Chọn `src/` gồm prompt, font và giấy phép (loại `src/backend/README.md` liên kết tới phân tích nội bộ), `scripts/run_services.py`, `pyproject.toml`, `.env.example` khóa trống, `.gitattributes` và `.gitignore`. Hai tệp cấu hình Git cần kiểm tại kho phát hành vì bản sao tài liệu chưa có. Lấy danh sách thực từ bản gộp, bao gồm bảng đề xuất, tiến độ nền, phiên người dùng và các test đi kèm. Giữ đúng byte CSV khi được phân phối.
- C2 · `test: package repeatable acceptance evidence`. Chọn `tests/`, `scripts/evaluate.py`, `scripts/merchant_scenarios/`, `scripts/simulate_post_cutoff.py`, mẫu `docs/examples/`, đầu vào và nhãn độc lập của `datasets/merchant-scenarios/`, `docs/finora-system-overview.md` và `docs/components/c09-shared-state.md` mà test kiến trúc đọc. Bỏ README nội bộ của bộ tình huống vì nó trỏ vào báo cáo phát triển và gói sinh lại. Hướng dẫn chạy nằm ở README gốc. Sinh lại package. Rà quyền đối với từng fixture.
- C3 · `docs: align judge guide and versioned contracts`. Chọn README, `docs/brd/brd.md`, `docs/architecture/{judges.md,runtime.*,production.*}`, các đích trong chỉ mục (kể cả bản Office, HTML và kịch bản), toàn bộ `docs/submission/diagrams/`, `docs/submission/ui/README.md`, `docs/submission/ui/wireframes/`, `docs/submission/evaluation/confirmation.csv`, `docs/submission/evaluation.md` và bằng chứng đã che được phép. Chạy kiểm liên kết trên chính vùng xuất. Thay tất cả dấu chờ cập nhật bằng dữ kiện đã kiểm, riêng SHA trong README và kịch bản tại H dùng tag bất biến và lệnh đọc Git.
- Đính kèm đúng bản Office và sơ đồ ở C3 qua form hoặc Release. Nộp riêng bộ ảnh UI đã duyệt, MP4 và SRT cuối. Ghi SHA-256 từng tệp và SHA ứng dụng. Chỉ đưa ảnh chụp tại H vào bộ ảnh cuối. Nếu chỉ mục ảnh tại H cần bổ sung thì dùng phụ lục ngoài H.
- Loại `.env`, mọi bản có khóa, thư mục agent, DB/SQLite/WAL/SHM, cache, log, nội dung yêu cầu gửi mô hình, dữ liệu cá nhân, khung phim, phim và phụ đề cũ, bản dựng trung gian, phân tích nội bộ, archive, review, plans, công cụ quay cũ, thư mục deck/shots và slides-preview, đường dẫn máy và metadata Office. Không phát hành thư mục scratch.
- Chưa thấy phép phân phối lại gói BTC. Mặc định dùng gói được cấp riêng ngoài Git. Kiểm clarifications chính thức và phạm vi được phép trước khi chia sẻ cả dữ liệu phái sinh, nhất là `tests/frontend/fixtures/finora-data.json` và `src/frontend/public/js/data/mock-api/`. Nếu thiếu quyền, thay bằng fixture độc lập hoặc sinh tại máy và chạy lại test. Không quay bằng mock. Chỉ cấp quyền phù hợp hướng dẫn BTC.

Một commit không tự chứa SHA cuối của chính mình trong README. Tại H ghi tên tag bất biến, lệnh in SHA và link Release. Trên trang giới thiệu mặc định nếu cần hash ghi thẳng, tạo commit tài liệu riêng sau H chỉ thêm SHA đầy đủ và link `tree/H`, ghi rõ “Bản chạy và quay = H”. H vẫn là commit nộp, không dùng SHA của commit chỉ mục. Không trộn tệp video quá cỡ vào lịch sử ứng dụng.

### Ngày 22/12/2026 · Khóa bản và quay

- [ ] **Sáng, người phụ trách release.** Đọc clarifications mới nhất, chốt quyền truy cập và cách cấp gói BTC. Gộp các sửa đổi của nhóm, làm mới manifest từ bản tích hợp, so từng file mới và file xóa. Rà dữ liệu phái sinh, khóa, đường dẫn cá nhân, metadata, Git history dự định chia sẻ. Chỉ định người soát thứ hai. Không tải log thô.
- [ ] **Trước trưa, kỹ thuật.** Kiểm README và cây staged, Python Windows có tzdata, Node trên PATH, Bash có venv. Chạy mới trên hai hệ, 40 snapshot, đủ 4 ca, 2 màn chủ, 5 khuyến nghị, test Python/Node, kiểm API và prompt. Nếu có lỗi 500, 503 hoặc 0 merchant thì dừng chốt và tìm nguyên nhân.
- [ ] **Đầu chiều, người giữ phiên bản.** Kiểm 11 mục và tất cả liên kết tương đối. Tạo H và tag, xác minh quyền xem từ tài khoản độc lập, tải lại chính H và xác nhận cây sạch. Không chép DB phiên trước. Ghi khóa đối chiếu gồm H, thời điểm dữ liệu, nguồn mô hình, quyết định, số tiền, người duyệt và tình trạng ký.
- [ ] **Chiều, người quay.** Dùng DB tách biệt của H, chạy AI thật khi cấu hình cho phép. Ghi rõ thời gian chờ, nguồn và lần giữ ký. Quay các cảnh theo script, chụp lại UI, che thông tin, đối thoại và phụ đề theo kết quả thật. Nếu chậm dùng nhánh công khai dự phòng trong kịch bản, không hạ kiểm soát.
- [ ] **Tối, chủ tài liệu.** Đối chiếu bản PPTX và DOCX đã khóa. Không dùng tùy chọn xuất PowerPoint bằng ảnh của build.py. Kiểm số tài chính từ mô hình hiện hành, bốn bước và hai lớp nền, bốn dòng Testing và hai màn chủ. Render, xem phim ở 720p cả có và không tiếng, ghi lại mọi khác biệt. Không trộn hình của hai commit.

### Ngày 23/12/2026 · Nộp trước hạn

- [ ] **09:00.** Người chưa tham gia dựng phim mở bản tải về bằng quyền như giám khảo, đi từ form đến đủ 11 mục. Đối chiếu SHA đủ và tag, chạy lại bài smoke. Kiểm bản tải PPTX chỉnh được, font, SVG, bookmark BRD, video phát và phụ đề đồng bộ.
- [ ] **13:00.** Khóa chỉnh nội dung. Nếu thay đổi mã, lặp lại chuỗi khóa H, tái kiểm và quay lại trên cùng H. Nếu chỉ sửa tệp ngoài repo, cập nhật checksum của tệp đó. Kiểm phê duyệt công bố, quyền repo, quyền tải và tổ chức bản dự phòng.
- [ ] **Trước 18:00, mốc nội bộ đề xuất.** Điền form chính thức đủ 11 mục, chỉ rõ mục 4 nằm trong BRD, liên kết mục 9–10 cùng commit, video đúng bản. Người đại diện nộp và lưu biên nhận, thời gian và danh sách tệp.
- [ ] **20:00.** Mở lại từng liên kết đã nộp bằng phiên trình duyệt khác, không phụ thuộc cookie tác giả. Đối chiếu checksum, không thay link hoặc quyền sau xác minh. Hạn theo §9 là **23:59 ngày 23/12/2026**. Kiểm múi giờ hiển thị của form, tránh sát giờ.
