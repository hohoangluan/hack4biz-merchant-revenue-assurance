(function (Finora) {
'use strict';

const stages = {
  detected: ['Mới phát hiện', 'warn'], needs: ['Cần xác minh', 'warn'], unresolved: ['Chưa xác định', 'neutral'],
  proposed: ['Có phương án', 'info'], awaiting: ['Chờ duyệt', 'warn'], rejected: ['Cần chỉnh sửa', 'danger'],
  approved: ['Đủ duyệt', 'good'], handed: ['Đã bàn giao', 'info'], monitoring: ['Đang theo dõi', 'info'],
  watch: ['Còn trong hạn', 'good'], reopened: ['Mở lại', 'warn'], resolved: ['Kết quả đã kiểm chứng', 'good'],
};
const evidenceNames = { record: ['Có chứng từ đối chiếu', 'good'], human: ['Theo xác nhận của bạn', 'info'], none: ['Thiếu chứng từ', 'warn'] };
const types = { received: ['Đã nhận', 'good'], transit: ['Đang về', 'info'], short: ['Đang thiếu', 'warn'], refund: ['Phải hoàn khách', 'danger'], loss: ['Đã mất', 'danger'], books: ['Lệch sổ', 'neutral'], unknown: ['Chưa xác định', 'neutral'] };
const nav = { overview: ['Tổng quan', 'overview'], recovery: ['Xử lý', 'recovery'], optimize: ['Tối ưu', 'optimize'] };
const people = { owner: ['Lê Hà', 'Chủ cửa hàng', 'LH'], accountant: ['Nguyễn Thu Mai', 'Kế toán', 'TM'], accountant2: ['Phạm Minh Khoa', 'Kế toán', 'MK'] };

const filters = { all: ['Tất cả', Object.keys(stages)], verify: ['Cần xác minh', ['detected', 'needs', 'unresolved']], approvals: ['Chờ duyệt', ['awaiting', 'approved']], follow: ['Theo dõi', ['handed', 'monitoring', 'watch']], done: ['Hoàn tất', ['resolved']] };

const stepIcon = { ok: 'check', bad: 'close', wait: 'clock' };

Finora.config = { stages, evidenceNames, types, nav, people, filters, stepIcon };
})(window.Finora);
