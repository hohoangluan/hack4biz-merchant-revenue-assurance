# Chốt hồ sơ · 23/12/2026

Hạn nộp: **23:59 ngày 23/12/2026**. Mốc nội bộ: xong trước 18:00.

## 1. Khóa bản

- [ ] Mã nguồn không còn sửa. Từ đây nếu `src/` đổi thì phải quay lại phim.
- [ ] `python -B -m pytest -q` và `node tests/frontend/run.mjs` không có lỗi.
- [ ] `python -B scripts/check_submission.py` và `python -B scripts/sync_brd.py --check` đạt.
- [ ] Bốn ca demo chạy với AI thật: `FINORA_AI_MODE=live python -B scripts/evaluate.py --arms C --sample-size 0 --dry-run`.
- [ ] `git status` sạch. `.env`, khóa, tệp SQLite và gói dữ liệu BTC không nằm trong commit.

## 2. Phim

- [ ] Quay bằng `python -B scripts/record_demo.py`. Phim dài từ 3 đến 5 phút.
- [ ] Mã `src/` ở cảnh đầu trùng mười ký tự đầu của `git rev-parse HEAD:src` của commit nộp.
- [ ] Xem hết phim một lượt, có tiếng và có phụ đề. Phim có đủ bốn tình huống, phần ca khó cho thấy giá trị AI và hai cửa hàng.

## 3. Đóng gói và nộp

- [ ] `python -B scripts/package_submission.py --commit <sha> --video docs/submission/video/finora-demo.mp4 --subtitles docs/submission/video/finora-demo.srt`
- [ ] Giải nén gói ở máy khác, mở `index.html`, bấm đủ 11 mục.
- [ ] Mở PPTX bằng PowerPoint: đủ 10 trang, chữ không tràn. Máy trình chiếu nên cài phông Be Vietnam Pro.
- [ ] Repo cho giám khảo xem được. Thử bằng tài khoản khác.
- [ ] Điền form đủ 11 mục. Mục 4 nằm trong BRD chương 6. Lưu biên nhận.
- [ ] Mở lại từng liên kết đã nộp bằng cửa sổ ẩn danh.
