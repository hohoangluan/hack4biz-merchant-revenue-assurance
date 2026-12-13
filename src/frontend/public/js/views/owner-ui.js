export const esc = (value) =>
  String(value ?? '').replace(
    /[&<>"']/g,
    (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char],
  );
const number = new Intl.NumberFormat('vi-VN');
export const money = (value) =>
  Number.isFinite(value) ? `${number.format(value)}đ` : 'Chưa đủ dữ liệu';
export const rate = (value) =>
  Number.isFinite(value) ? `${number.format(value / 100)}%` : 'Chưa đủ dữ liệu';
export const date = (value) =>
  value
    ? new Intl.DateTimeFormat('vi-VN', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        timeZone: 'Asia/Ho_Chi_Minh',
      }).format(new Date(value))
    : '—';
const paths = {
  home: 'M3 10l9-7 9 7v10H3z M9 20v-7h6v7',
  inbox: 'M4 4h16v16H4z M4 14h5l1 2h4l1-2h5',
  channels: 'M3 6h18 M3 12h12 M3 18h7',
  shield: 'M12 3l8 3v6c0 4-3 7-8 9-5-2-8-5-8-9V6z M8.5 12l2.5 2.5 4.5-5',
  shop: 'M4 10v10h16V10 M3 10l2-6h14l2 6 M3 10q2 4 5 0 4 4 8 0 3 4 5 0 M9 20v-6h6v6',
  clock: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M12 7v5l3 2',
  check: 'M5 12l4 4 10-10',
  arrow: 'M4 12h15 M14 6l6 6-6 6',
  doc: 'M5 3h10l4 4v14H5z M9 11h6 M9 15h6',
  warn: 'M12 3l10 18H2z M12 9v5 M12 17v1',
  coins: 'M3 7q9-8 18 0-9 8-18 0z M3 7v5q9 8 18 0V7 M3 12v5q9 8 18 0v-5',
  calendar: 'M3 6h18v15H3z M7 3v6 M17 3v6 M3 11h18',
  lock: 'M5 10h14v11H5z M8 10V7a4 4 0 0 1 8 0v3 M12 14v3',
  tick: 'M18 8l-8 9-4-4',
  chevron: 'M8 5l7 7-7 7',
  brief: 'M3 7h18v13H3z M8 7V4h8v3 M3 12q9 5 18 0',
  list: 'M4 6h2 M9 6h11 M4 12h2 M9 12h11 M4 18h2 M9 18h11',
};
export const icon = (name) =>
  `<svg class="i" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[name] || paths.doc}"/></svg>`;
export const badge = (text, tone = '') => `<span class="ow-badge ${tone}">${esc(text)}</span>`;
export const source = (value) =>
  badge(
    value === 'ai'
      ? 'Giải thích bởi AI'
      : value === 'fallback'
        ? 'Nguồn: quy tắc dự phòng'
        : 'Chưa xác định nguồn',
  );
export const decisions = {
  keep: 'Giữ cách thu hiện tại',
  process_change: 'Điều chỉnh quy trình',
  change_provider: 'Đổi nhà cung cấp',
  add: 'Bổ sung kênh',
  drop: 'Ngừng một kênh',
};
export const purposeNames = {
  financing_share: 'Xem xét nhu cầu tài chính',
  bank_service_offer: 'Gợi ý dịch vụ ngân hàng',
};
export const purposeCopy = {
  financing_share:
    'Cho phép sử dụng doanh thu đã xác minh của cửa hàng để xem xét nhu cầu tài chính. Đây không phải đơn vay.',
  bank_service_offer:
    'Cho phép sử dụng doanh thu đã xác minh để gợi ý dịch vụ ngân hàng phù hợp. Không tự đăng ký sản phẩm.',
};
export const empty = (text) => `<p class="ow-empty">${esc(text)}</p>`;
export const head = (title, desc, controls = '') =>
  `<header class="ow-head"><div><h1>${esc(title)}</h1><p>${esc(desc)}</p></div>${controls}</header>`;
export const button = (label, action, tone = '') =>
  `<button type="button" class="ow-btn ${tone}" data-ow="${action}">${esc(label)}</button>`;
export const row = (label, value) =>
  `<div class="ow-line"><span>${esc(label)}</span><strong>${esc(value)}</strong></div>`;
export const card = (title, body, more = '') =>
  `<section class="ow-card"><header class="ow-section"><h2>${esc(title)}</h2>${more}</header>${body}</section>`;
export function spark(values) {
  if (!values?.length || values.some((value) => !Number.isFinite(value))) return '—';
  const low = Math.min(...values),
    span = Math.max(...values) - low || 1;
  const points = values
    .map((v, i) => `${2 + (56 * i) / Math.max(1, values.length - 1)},${20 - (16 * (v - low)) / span}`)
    .join(' ');
  return `<svg class="ow-spark" viewBox="0 0 60 24" role="img" aria-label="Doanh thu theo tuần: ${values.map(money).join(', ')}"><polyline points="${points}" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
}
export const art = (kind) =>
  `<svg class="ow-art" aria-hidden="true" viewBox="0 0 120 100" fill="none" stroke="currentColor" stroke-width="2"><g transform="rotate(10 72 52)"><path fill="#fff1e4" d="M39 10h53v79l-6-4-6 4-7-4-7 4-7-4-7 4-6-4-7 4z"/><path d="M49 26h31M49 34h20M49 45h28"/><circle cx="76" cy="68" r="16" fill="#ffb17b"/><path d="${kind === 'lock' ? 'M69 66h14v10H69z M72 66v-3a4 4 0 0 1 8 0v3' : 'M68 68l5 5 10-12'}"/></g></svg>`;
