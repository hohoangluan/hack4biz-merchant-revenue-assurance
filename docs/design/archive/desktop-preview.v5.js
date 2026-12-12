'use strict';

const $ = (selector, root = document) => root.querySelector(selector);
const paths = {
  overview: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  recovery: '<path d="M9 5H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-3"/><rect x="9" y="3" width="6" height="5" rx="1"/><path d="m8 14 2.5 2.5L16 11"/>',
  optimize: '<path d="M3 18 9 12l4 4 7-9M15 7h5v5"/>',
  data: '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>',
  audit: '<path d="M4 12a8 8 0 1 1 2.2 5.5M4 12V7m0 5h5m3-4v5l3 2"/>',
  chev: '<path d="m9 6 6 6-6 6"/>', down: '<path d="m6 9 6 6 6-6"/>',
  bank: '<path d="m3 9 9-5 9 5v2H3zm2 10h14M7 11v6m5-6v6m5-6v6M3 21h18"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  warning: '<path d="m10.3 4.5-7.8 14A1.7 1.7 0 0 0 4 21h16a1.7 1.7 0 0 0 1.5-2.5l-7.8-14a2 2 0 0 0-3.4 0ZM12 10v4m0 3h.01"/>',
  refund: '<path d="M9 9H4V4m0 5a8 8 0 1 1 .8 8m6-4h6m-3-3v6"/>',
  spark: '<path d="M12 3 14 9l6 3-6 2-2 7-3-7-6-2 6-3zM20 2v4m-2-2h4"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18"/>',
  truck: '<path d="M2 5h13v12H2zM15 10h4l3 4v3h-7M7 20a2 2 0 1 0 0-4 2 2 0 0 0 0 4Zm11 0a2 2 0 1 0 0-4 2 2 0 0 0 0 4Z"/>',
  wallet: '<path d="M19 8V6a2 2 0 0 0-2-2H6a3 3 0 0 0 0 6h13m-16-3v11a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-8h-5a3 3 0 0 0 0 6h5m-5-3h.01"/>',
  card: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18m-14 5h4"/>',
  book: '<path d="M6 3h13v18H6a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3Zm-3 15a3 3 0 0 1 3-3h13M8 7h7m-7 4h6"/>',
  arrow: '<path d="M4 12h15m-6-6 6 6-6 6"/>',
  check: '<path d="m5 12 4 4L19 6"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-8h.01"/>',
  close: '<path d="m6 6 12 12M18 6 6 18"/>',
  search: '<circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5 5"/>',
  shield: '<path d="m12 3 8 3v6c0 5-4 8-8 10-4-2-8-5-8-10V6zm-4 9 3 3 5-6"/>',
  orders: '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2zm3 5h6m-6 4h6"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
  reset: '<path d="M5 9a8 8 0 1 1 1 9M5 4v5h5"/>',
  person: '<circle cx="12" cy="7" r="3"/><path d="M5 20a7 7 0 0 1 14 0"/>',
};
const ic = name => `<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[name]}</svg>`;
const money = value => `${new Intl.NumberFormat('vi-VN').format(value)} ₫`;
const fraction = (value, decimals = 1) => new Intl.NumberFormat('vi-VN', { maximumFractionDigits: decimals }).format(value);
const pill = (label, tone = 'neutral') => `<span class="pill ${tone}">${label}</span>`;
const iconBox = (name, tone) => `<span class="tone-icon ${tone}">${ic(name)}</span>`;
const btn = (label, action, icon = '', variant = '', attrs = '') => `<button type="button" class="btn ${variant}" data-action="${action}" ${attrs}>${icon ? ic(icon) : ''}${label}</button>`;
const linkBtn = (label, action) => `<button type="button" class="text-btn" data-action="${action}">${label}${ic('arrow')}</button>`;

const stores = {
  'MCH-018': {
    name: 'Organic Góc Bếp', initials: 'GB', location: 'Tạp hóa · Đà Nẵng', received: 12756949, transit: 352990, short: 691460, refund: 0,
    receivedShare: '92,4%', provider: 'VPBank MerchantQR', expensive: 'COD',
    waits: [['ORD-02186', 'GHTK thu hộ', 120990, '03'], ['VD-03', 'VNPAY quyết toán', 232000, '03']],
    channels: [['Thu hộ COD', 2374000, 145610, 7], ['Thẻ', 2741000, 57242, 3], ['Ví điện tử', 2967000, 37752, 2], ['QR cổng', 1740000, 12997, 1], ['Chuyển khoản', 2768000, 0, null], ['Tiền mặt', 1442000, 0, null]],
  },
  'MCH-011': {
    name: 'Denim Dust Studio', initials: 'DD', location: 'Thời trang · TP.HCM', received: 47676550, transit: 3418200, short: 1163400, refund: 931000,
    receivedShare: '91,2%', provider: 'VPBank EcomPay', expensive: 'TikTok Shop',
    waits: [['VD-13', 'Quyết toán nhóm đơn sàn', 3418200, '09']],
    channels: [['TikTok Shop', 20726000, 2686120, 7], ['Shopee', 10353000, 1144000, 7], ['Chuyển khoản', 8163000, 0, null], ['Ví điện tử', 6394000, 93945, 2], ['Thu hộ COD', 5963000, 144445, 7], ['QR cổng', 2911000, 25617, 1], ['Thẻ', 2738000, 64723, 3]],
  },
};

const cases = {
  'ORD-00047': { shop: 'MCH-018', title: 'J&T chưa nộp tiền thu hộ', party: 'J&T', type: 'short', icon: 'truck', amount: 418460, stage: 'detected', approval: 1, evidence: 'record', description: 'J&T đã thu 436.000 ₫. Sau phí vận chuyển, cửa hàng còn phải nhận 418.460 ₫.', trail: [['03/09', 'Đã giao và thu tiền', 'SHP-000003 · 436.000 ₫'], ['15/09', 'Hết hạn nộp tiền', 'Điều khoản COD và thời gian ân hạn'], ['02/12', 'Chưa thấy báo có phù hợp', 'Ảnh chốt dữ liệu demo']], choices: ['Tra soát với J&T', 'Theo dõi thêm và đặt lịch nhắc'] },
  'VD-02': { shop: 'MCH-018', title: 'MoMo chưa trả tiền đơn ví', party: 'MoMo', type: 'short', icon: 'wallet', amount: 245000, stage: 'proposed', approval: 1, evidence: 'record', description: 'Khoản thanh toán ví đã đến hạn. Đề xuất gửi đối tác mã giao dịch để đối chiếu.', choices: ['Soạn hồ sơ tra soát MoMo', 'Đề nghị đối tác bổ sung bảng kê'] },
  'VD-01': { shop: 'MCH-018', title: 'OnePay trừ phí cao hơn hợp đồng', party: 'OnePay', type: 'short', icon: 'card', amount: 28000, stage: 'proposed', approval: 1, evidence: 'record', description: 'Phí thực tế cao hơn mức theo hợp đồng trong tình huống demo.', choices: ['Đề nghị OnePay kiểm tra chênh lệch phí', 'Bổ sung bảng kê phí chi tiết'] },
  'VD-04': { shop: 'MCH-018', title: 'Phí cổng chưa phản ánh trong sổ', party: 'Sổ kế toán', type: 'books', icon: 'book', amount: null, stage: 'awaiting', approval: 2, evidence: 'record', description: 'Có 6 đơn cần kiểm tra ghi nhận phí. Phương án liên quan đến sổ cần hai người duyệt độc lập.', choices: ['Lập hồ sơ để kế toán rà soát sổ'] },
  'DEMO-01': { shop: 'MCH-018', title: 'Khoản chuyển chưa gắn được với đơn', party: 'Sao kê ngân hàng', type: 'unknown', icon: 'search', amount: null, stage: 'detected', approval: 1, evidence: 'none', description: 'Nội dung chuyển tiền trùng với nhiều đơn. Cần thêm chứng từ để xác định khoản chuyển.', choices: ['Chuẩn bị yêu cầu bổ sung chứng từ'] },
  'ORD-02186': { shop: 'MCH-018', title: 'Tiền GHTK còn trong hạn', party: 'GHTK', type: 'transit', icon: 'truck', amount: 120990, stage: 'watch', approval: 0, evidence: 'record', description: 'Tiền thu hộ vẫn trong hạn đến 03/12. Lịch theo dõi lại là 04/12.', trail: [['22/11', 'Đã giao và thu tiền', 'Số tiền thu hộ 134.000 ₫'], ['03/12', 'Hết hạn dự kiến', 'Khoản còn trong hạn tại mốc dữ liệu 02/12']] },
  'VD-03': { shop: 'MCH-018', title: 'VNPAY sắp quyết toán', party: 'VNPAY', type: 'transit', icon: 'card', amount: 232000, stage: 'watch', approval: 0, evidence: 'record', description: 'VNPAY dự kiến quyết toán vào ngày 03/12.' },
  'ORD-00373': { shop: 'MCH-011', title: 'Khách bị trừ tiền hai lần', party: 'VNPAY', type: 'refund', icon: 'refund', amount: 931000, stage: 'detected', approval: 2, evidence: 'record', description: 'Khách bị thu thêm 931.000 ₫. Cửa hàng giữ thực tế 922.807 ₫ sau phí. Hồ sơ hoàn tiền kèm rà soát sổ cần hai người duyệt.', trail: [['14/09', 'Lần thu thứ nhất', 'TXN-000362 · 931.000 ₫'], ['14/09', 'Lần thu thứ hai', 'TXN-000363 · 931.000 ₫'], ['15/09', 'Cả hai giao dịch đã về', 'STL-00203 · 1.845.614 ₫'], ['02/12', 'Chưa có chứng từ hoàn tiền', 'JNL-00373 · Đối chiếu sổ']], choices: ['Lập hồ sơ hoàn tiền và rà soát sổ'] },
  'VD-12': { shop: 'MCH-011', title: 'Shopee chưa trả tiền một đơn', party: 'Shopee', type: 'short', icon: 'wallet', amount: 753400, stage: 'proposed', approval: 1, evidence: 'record', description: 'Khoản tiền sàn đã quá hạn trong tình huống demo.', choices: ['Soạn hồ sơ tra soát Shopee', 'Yêu cầu bảng kê quyết toán'] },
  'VD-11': { shop: 'MCH-011', title: 'TikTok Shop phạt dù giao đúng hạn', party: 'TikTok Shop', type: 'short', icon: 'warning', amount: 410000, stage: 'monitoring', approval: 1, evidence: 'record', description: 'Hồ sơ đã bàn giao trong kịch bản demo. Theo dõi phản hồi và chứng từ kết quả.', choices: ['Tập hợp vận đơn và đề nghị rà soát khoản phạt'] },
  'VD-14': { shop: 'MCH-011', title: 'Hoa hồng sàn chưa ghi nhận trong sổ', party: 'Sổ kế toán', type: 'books', icon: 'book', amount: null, stage: 'proposed', approval: 2, evidence: 'record', description: 'Có 9 đơn cần rà soát, tách biệt với trạng thái thu tiền.', choices: ['Soạn hồ sơ rà soát sổ'] },
  'VD-13': { shop: 'MCH-011', title: 'Các khoản quyết toán sàn còn trong hạn', party: 'Sàn thương mại điện tử', type: 'transit', icon: 'clock', amount: 3418200, stage: 'watch', approval: 0, evidence: 'record', description: 'Bốn đơn đang trong thời gian quyết toán của dữ liệu minh họa.' },
};

// Đường đi của đơn/khoản tiền cho bảng tóm tắt: [trạng thái đơn, [bước, tình trạng, ghi chú], chỗ kẹt]. Tình trạng: ok | bad | wait.
const flows = {
  'ORD-00047': ['Đã giao, J&T thu hộ 436.000 ₫', [['Giao hàng và thu tiền', 'ok', '03/09 · J&T thu 436.000 ₫'], ['J&T nộp lại tiền', 'bad', 'Hết hạn 15/09, chưa nộp'], ['Tiền về tài khoản', 'bad', 'Chưa thấy báo có đến 02/12']], 'Kẹt ở bước J&T nộp lại tiền thu hộ, đã quá hạn từ 15/09.'],
  'VD-02': ['Khách đã trả bằng ví MoMo', [['Khách thanh toán', 'ok', 'Đã ghi nhận trong đơn'], ['MoMo quyết toán', 'bad', 'Đã đến hạn, chưa trả'], ['Tiền về tài khoản', 'wait', 'Chờ MoMo quyết toán']], 'Kẹt ở bước MoMo quyết toán cho cửa hàng, đã đến hạn.'],
  'VD-01': ['Khách đã trả bằng thẻ, đã quyết toán', [['Khách thanh toán', 'ok', 'Đã ghi nhận trong đơn'], ['OnePay trừ phí', 'bad', 'Cao hơn mức trong hợp đồng'], ['Tiền về tài khoản', 'ok', 'Về thiếu đúng phần phí chênh']], 'Kẹt ở bước OnePay trừ phí: thu cao hơn hợp đồng 28.000 ₫.'],
  'VD-04': ['Đã thu tiền, chưa ghi đủ phí vào sổ', [['Thu tiền', 'ok', 'Đã về tài khoản'], ['Ghi phí cổng vào sổ', 'bad', '6 đơn chưa ghi nhận phí'], ['Kế toán đối chiếu sổ', 'wait', 'Cần 2 người duyệt']], 'Tiền không thiếu. Lệch nằm ở sổ: 6 đơn chưa ghi phí cổng.'],
  'DEMO-01': ['Tiền đã vào tài khoản, chưa gắn với đơn', [['Tiền vào tài khoản', 'ok', 'Có trên sao kê ngân hàng'], ['Gắn với đơn hàng', 'bad', 'Nội dung trùng nhiều đơn'], ['Ghi sổ', 'wait', 'Chờ xác định đơn']], 'Kẹt ở bước gắn khoản chuyển với đơn: nội dung chuyển trùng nhiều đơn.'],
  'ORD-02186': ['Đã giao, chờ GHTK nộp tiền thu hộ', [['Giao hàng và thu tiền', 'ok', '22/11 · GHTK thu 134.000 ₫'], ['GHTK nộp lại tiền', 'wait', 'Hạn dự kiến 03/12'], ['Tiền về tài khoản', 'wait', 'Chờ GHTK nộp']], 'Chưa có vấn đề. Còn trong hạn đến 03/12, Finora kiểm lại ngày 04/12.'],
  'VD-03': ['Khách đã trả, chờ VNPAY quyết toán', [['Khách thanh toán', 'ok', 'Đã ghi nhận trong đơn'], ['VNPAY quyết toán', 'wait', 'Dự kiến 03/12'], ['Tiền về tài khoản', 'wait', 'Chờ quyết toán']], 'Chưa có vấn đề. VNPAY dự kiến quyết toán ngày 03/12.'],
  'ORD-00373': ['Đã giao, khách bị thu hai lần', [['Khách trả lần 1', 'ok', '14/09 · TXN-000362 · 931.000 ₫'], ['Khách bị thu lần 2', 'bad', '14/09 · TXN-000363 · cùng số tiền'], ['Tiền về cửa hàng', 'ok', '15/09 · STL-00203 · 1.845.614 ₫'], ['Hoàn tiền cho khách', 'bad', 'Chưa có chứng từ hoàn']], 'Tiền của khách đang nằm ở cửa hàng, chưa có chứng từ hoàn lại 931.000 ₫.'],
  'VD-12': ['Sàn đã bán đơn, chưa trả tiền', [['Giao hàng', 'ok', 'Đơn đã hoàn tất'], ['Shopee quyết toán', 'bad', 'Quá hạn, chưa trả'], ['Tiền về tài khoản', 'wait', 'Chờ Shopee quyết toán']], 'Kẹt ở bước Shopee quyết toán cho cửa hàng, đã quá hạn.'],
  'VD-11': ['Đã giao đúng hạn, bị sàn phạt', [['Giao hàng đúng hạn', 'ok', 'Có vận đơn chứng minh'], ['TikTok Shop phạt', 'bad', 'Phạt dù giao đúng hạn'], ['Rà soát khoản phạt', 'wait', 'Đã bàn giao, chờ phản hồi']], 'Kẹt ở bước sàn tính phạt: giao đúng hạn nhưng vẫn bị phạt.'],
  'VD-14': ['Đã thu tiền, chưa ghi hoa hồng vào sổ', [['Thu tiền', 'ok', 'Đã về tài khoản'], ['Ghi hoa hồng sàn vào sổ', 'bad', '9 đơn chưa ghi nhận'], ['Kế toán đối chiếu sổ', 'wait', 'Cần 2 người duyệt']], 'Tiền không thiếu. Lệch nằm ở sổ: 9 đơn chưa ghi hoa hồng sàn.'],
  'VD-13': ['Đã giao, chờ sàn quyết toán', [['Giao hàng', 'ok', 'Đơn đã hoàn tất'], ['Sàn quyết toán', 'wait', 'Bốn đơn còn trong hạn'], ['Tiền về tài khoản', 'wait', 'Chờ quyết toán']], 'Chưa có vấn đề. Bốn đơn đang trong thời gian quyết toán.'],
};

const stages = {
  detected: ['Mới phát hiện', 'warn'], needs: ['Cần xác minh', 'warn'], unresolved: ['Chưa xác định', 'neutral'],
  proposed: ['Có phương án', 'info'], awaiting: ['Chờ duyệt', 'warn'], rejected: ['Cần chỉnh sửa', 'danger'],
  approved: ['Đủ duyệt', 'good'], handed: ['Đã bàn giao', 'info'], monitoring: ['Đang theo dõi', 'info'],
  watch: ['Còn trong hạn', 'good'], reopened: ['Mở lại', 'warn'], resolved: ['Kết quả đã kiểm chứng', 'good'],
};
const evidenceNames = { record: ['Có chứng từ đối chiếu', 'good'], human: ['Theo xác nhận của bạn', 'info'], none: ['Thiếu chứng từ', 'warn'] };
const types = { received: ['Đã nhận', 'good'], transit: ['Đang về', 'info'], short: ['Đang thiếu', 'warn'], refund: ['Phải hoàn khách', 'danger'], loss: ['Đã mất', 'danger'], books: ['Lệch sổ', 'neutral'], unknown: ['Chưa xác định', 'neutral'] };
const nav = { overview: ['Tổng quan', 'overview'], recovery: ['Xử lý', 'recovery'], optimize: ['Tối ưu', 'optimize'] };
const people = { owner: ['Lê Hà', 'Chủ cửa hàng', 'LH'], accountant: ['Phạm Quân', 'Kế toán demo', 'PQ'] };
const outcomeSamples = { 'MCH-018': { fees: 4100, days: 2 }, 'MCH-011': { fees: 40200, days: 2 } };
const filters = { all: ['Tất cả', Object.keys(stages)], verify: ['Cần xác minh', ['detected', 'needs', 'unresolved']], plans: ['Có phương án', ['proposed', 'rejected', 'reopened']], approvals: ['Chờ duyệt', ['awaiting', 'approved']], follow: ['Theo dõi', ['handed', 'monitoring', 'watch']], done: ['Hoàn tất', ['resolved']] };
const readStore = () => {
  try { return JSON.parse(localStorage.getItem('finora-desktop-preview-v1')) || {}; }
  catch { return {}; }
};
const saved = readStore();
const requestedStore = new URLSearchParams(location.search).get('shop');
const state = {
  paymentStatus: 'transit',
  store: Object.hasOwn(stores, requestedStore) ? requestedStore : 'MCH-018', role: 'owner', view: 'overview', filter: 'all', query: '',
  cases: saved.cases || {}, goals: saved.goals || {}, consent: saved.consent || {}, audit: saved.audit || [],
  dialog: null, scenario: { goal: 'fees', share: 20 }, progress: null, degraded: false,
};
const shop = () => stores[state.store];
const getCase = id => ({ id, ...cases[id], actors: [], draft: 0, version: 1, ...state.cases[id] });
const shopCases = () => Object.keys(cases).filter(id => cases[id].shop === state.store).map(getCase);
const caseAmount = c => c.amount === null ? (c.type === 'books' ? '—' : 'Chưa rõ') : money(c.amount);
const stagePill = c => pill(...stages[c.stage]);
const storeName = () => `${shop().name} · ${state.store}`;
const priority = c => !['watch', 'handed', 'monitoring', 'resolved'].includes(c.stage);
const countPriority = () => shopCases().filter(priority).length;
const totalDue = s => s.received + s.transit + s.short;
const save = () => {
  try { localStorage.setItem('finora-desktop-preview-v1', JSON.stringify({ cases: state.cases, goals: state.goals, consent: state.consent, audit: state.audit })); }
  catch { /* The prototype also works with in-memory state. */ }
};
const stamp = () => new Intl.DateTimeFormat('vi-VN', { dateStyle: 'short', timeStyle: 'short', timeZone: 'Asia/Ho_Chi_Minh' }).format(new Date());
function log(message, reference = '', actor = people[state.role][0]) {
  state.audit.unshift({ message, reference, actor, at: stamp(), shop: state.store });
  save();
}
let toastTimer;
function toast(message) {
  const el = $('#toast');
  el.textContent = message;
  el.classList.add('on');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('on'), 2800);
}
function updateCase(id, changes, message, actor) {
  state.cases[id] = { ...state.cases[id], ...changes };
  log(message, id, actor);
  render();
  openPanel('case', id, true);
}

function renderChrome() {
  const [name, role, initials] = people[state.role];
  $('#nav').innerHTML = Object.entries(nav).map(([id, [label, icon]]) => `<a class="nav-link tool" href="#${id}" data-action="go:${id}" aria-label="${label}" title="${label}" ${id === state.view ? 'aria-current="page"' : ''}>${ic(icon)}<span>${label}</span></a>`).join('');
  const tool = (label, action, icon) => `<button type="button" class="tool" data-action="${action}" aria-label="${label}" title="${label}">${ic(icon)}</button>`;
  $('#top-actions').innerHTML = `<div class="top-tools">${tool('Tra cứu đơn', 'panel:orders', 'search')}${tool('Nhật ký kiểm soát', 'panel:audit', 'audit')}</div><button class="account" type="button" data-action="panel:role" aria-label="Vai trò hiện tại: ${role}. Đổi danh tính demo"><span class="avatar">${initials}</span><span class="account-copy"><strong>${name}</strong><small>${role}</small></span>${ic('down')}</button>`;
}

function head(title, description, actions = '') {
  return `<div class="page-head"><div><h1>${title}</h1><p>${description}</p></div>${actions ? `<div class="head-tools">${actions}</div>` : ''}</div>`;
}

const branchCopy = {
  received: 'Tiền đã về theo dữ liệu đã đối chiếu.', transit: 'Tiền còn trong hạn. Finora đưa vào lịch theo dõi.',
  short: 'Khoản quá hạn hoặc đã có bằng chứng nhận thiếu.',
};
const flowDefault = 'Chọn một nhánh để xem các khoản và chứng từ liên quan.';
function flow(s) {
  return `<section class="card flow-card" aria-labelledby="flow-title"><div class="panel-head"><div><h2 id="flow-title">Dòng tiền đối soát</h2><small>Từ số tiền phải nhận đến số đã về tài khoản</small></div><span class="as-of">Chốt 02/12/2026</span></div>
    <div class="flow-layout"><div class="flow-origin">${iconBox('bank', 'info')}<small>Phải nhận sau phí</small><strong class="num">${money(totalDue(s))}</strong></div>
      <svg class="flow-lines" viewBox="0 0 160 170" preserveAspectRatio="none" aria-hidden="true"><path class="received" d="M0 85 C74 85 80 31 160 31"/><path class="transit" d="M0 85 H160"/><path class="short" d="M0 85 C74 85 80 139 160 139"/></svg>
      <div class="flow-targets">${['received', 'transit', 'short'].map(id => `<button type="button" class="flow-target ${id}" data-branch="${id}" data-action="metric:${id}"><small>${types[id][0]}${id === 'received' ? ` · ${s.receivedShare}` : ''}</small><strong class="num">${money(s[id])}</strong></button>`).join('')}</div>
    </div><div class="flow-key">${ic('info')}<span>${flowDefault}</span></div>
  </section>`;
}

function compactCase(c, badge = false) {
  const [, tone] = types[c.type];
  return `<button class="row" type="button" data-action="case:${c.id}">${iconBox(c.icon, tone)}<span class="row-copy"><strong>${c.title}</strong><small>${c.party} · ${c.id}</small></span><span class="row-meta"><span class="row-amount num">${caseAmount(c)}</span>${badge ? stagePill(c) : ''}</span>${ic('chev')}</button>`;
}

const channelColors = ['#E8531A', '#FF8A4C', '#FFB98A', '#3A2F29', '#7A6C62', '#B3A59A', '#DDD2C8'];

const cashNotes = {
  received: 'Đã vào tài khoản theo dữ liệu chốt',
  transit: 'Còn trong hạn, chưa cần làm gì',
  short: 'Quá hạn hoặc đã có bằng chứng nhận thiếu',
};
// Danh sách đơn nằm trong từng nhóm tiền (hiện khi rê chuột vào thẻ). Mỗi đơn: ngày giờ thanh toán, tóm tắt hóa đơn,
// phương thức, số tiền. Đang về / đang thiếu lấy từ dữ liệu đã có; "Đã nhận" chưa có danh sách đơn trong bản mẫu nên
// sinh cố định theo cửa hàng, tổng khớp đúng số đã nhận.
// bills: [ngày, giờ, tóm tắt hóa đơn, phương thức, ghi chú]
const bills = {
  'ORD-00047': ['03/09', '10:42', 'Gạo ST25 5kg, nước mắm, 3 món khác', 'COD · J&T'],
  'VD-02': ['27/11', '19:05', 'Combo hạt dinh dưỡng, mật ong rừng', 'Ví MoMo'],
  'VD-01': ['25/11', '14:20', 'Trà thảo mộc, bánh yến mạch', 'Thẻ · OnePay', 'Thiếu phần phí chênh'],
  'ORD-02186': ['22/11', '16:08', 'Rau củ hữu cơ, trứng gà ta', 'COD · GHTK'],
  'VD-03': ['30/11', '09:15', 'Bộ quà tặng organic', 'Thẻ · VNPAY'],
  'VD-12': ['18/11', '20:31', 'Áo khoác denim, quần jeans ống rộng', 'Shopee'],
  'VD-11': ['21/11', '11:47', 'Váy denim, thắt lưng da', 'TikTok Shop', 'Bị phạt dù giao đúng hạn'],
  'VD-13': ['28/11 – 01/12', '', '4 đơn sàn đang chờ quyết toán', 'Sàn thương mại điện tử'],
};
const productPools = {
  'MCH-018': ['Gạo ST25 5kg', 'Nước mắm cá cơm', 'Rau củ hữu cơ', 'Trứng gà ta', 'Mật ong rừng', 'Dầu ô liu', 'Hạt điều rang', 'Trà thảo mộc', 'Bánh yến mạch', 'Nấm rơm', 'Sữa hạt óc chó', 'Cà phê nguyên chất'],
  'MCH-011': ['Áo khoác denim', 'Quần jeans ống rộng', 'Váy denim', 'Áo sơ mi denim', 'Thắt lưng da', 'Túi tote canvas', 'Quần short jeans', 'Áo thun basic', 'Mũ bucket', 'Chân váy jeans'],
};
const sortKey = (date, time = '') => {
  const [d, m] = date.split('–')[0].trim().split('/').map(Number);
  const [h = 0, mi = 0] = time.split(':').map(Number);
  return (m * 100 + d) * 10000 + h * 100 + mi;
};
const billRow = (id, bill, amount) => ({ id, date: bill[0], time: bill[1], summary: bill[2], method: bill[3], note: bill[4] || '', amount, key: sortKey(bill[0], bill[1]) });
const receivedCache = {};
function receivedOrders(storeId, s) {
  if (receivedCache[storeId]) return receivedCache[storeId];
  let seed = [...storeId].reduce((h, ch) => (h * 31 + ch.charCodeAt(0)) >>> 0, 7);
  const rand = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
  const pick = list => list[Math.floor(rand() * list.length)];
  const pool = productPools[storeId] || ['Đơn hàng'];
  const count = Math.max(12, Math.round(s.received / 280000));
  const weights = Array.from({ length: count }, () => .35 + rand() * 1.7);
  const weightSum = weights.reduce((a, b) => a + b, 0);
  const amounts = weights.map(w => Math.max(1000, Math.round(s.received * w / weightSum / 1000) * 1000));
  amounts[0] += s.received - amounts.reduce((a, b) => a + b, 0);
  const taken = new Set(Object.keys(cases));
  const channelNames = s.channels.map(c => c[0]);
  const rows = amounts.map(amount => {
    let id;
    do id = `ORD-${String(1 + Math.floor(rand() * 2400)).padStart(5, '0')}`; while (taken.has(id));
    taken.add(id);
    const day = new Date(Date.UTC(2026, 8, 1 + Math.floor(rand() * 91)));
    const date = `${String(day.getUTCDate()).padStart(2, '0')}/${String(day.getUTCMonth() + 1).padStart(2, '0')}`;
    const time = `${String(8 + Math.floor(rand() * 14)).padStart(2, '0')}:${String(Math.floor(rand() * 60)).padStart(2, '0')}`;
    const first = pick(pool);
    let second = pick(pool);
    if (second === first) second = pool[(pool.indexOf(first) + 1) % pool.length];
    const extra = Math.floor(rand() * 3);
    const summary = rand() < .35 ? first : `${first}, ${second}${extra ? ` +${extra} món` : ''}`;
    return billRow(id, [date, time, summary, pick(channelNames)], amount);
  });
  return (receivedCache[storeId] = rows.sort((a, b) => b.key - a.key));
}
function cashOrders(id, s) {
  if (id === 'received') return receivedOrders(state.store, s);
  const rows = id === 'transit'
    ? s.waits.map(([orderId, label, amount]) => billRow(orderId, bills[orderId] || ['', '', label, ''], amount))
    : shopCases().filter(c => c.type === 'short').map(c => billRow(c.id, bills[c.id] || ['', '', c.title, c.party], c.amount));
  return rows.sort((a, b) => b.key - a.key);
}
function cashPanel(id, s) {
  const orders = cashOrders(id, s);
  const list = orders.map(o => `<li><span class="cash-pop-main"><b>${o.summary}</b><small>${[[o.date, o.time].filter(Boolean).join(' · '), o.method, o.id, o.note].filter(Boolean).map(part => `<span>${part}</span>`).join(' · ')}</small></span><span class="cash-pop-amount num">${money(o.amount)}</span></li>`).join('');
  return `<div class="cash-pop-head"><span>${types[id][0]}</span><span>${orders.length} đơn</span></div>
    <ul class="cash-pop-list" tabindex="0" aria-label="Các đơn ${types[id][0].toLowerCase()}">${list || '<li class="cash-pop-empty">Không có đơn nào.</li>'}</ul>`;
}
function cashSummary(s) {
  const total = totalDue(s);
  const ids = ['received', 'transit', 'short'];
  const summary = ids.map(id => `${types[id][0]} ${fraction(s[id] / total * 100)}%`).join(', ');
  const items = ids.map(id => `<button type="button" class="cash-item ${id}" data-action="metric:${id}" data-cash="${id}"><span class="cash-name"><i aria-hidden="true"></i>${types[id][0]}${ic('chev')}</span><strong class="num">${money(s[id])}</strong><small>${fraction(s[id] / total * 100)}% · ${cashNotes[id]}</small></button>`).join('');
  const refund = s.refund ? `<button type="button" class="refund-alert" data-action="metric:refund">${ic('refund')}<span><strong>Phải hoàn khách ${money(s.refund)}</strong><small>Tiền của khách, nên xử lý trước các khoản khác</small></span>${ic('chev')}</button>` : '';
  return `<section class="card hero-cash" aria-labelledby="balance-label">
    <div class="panel-head"><div><h2 id="balance-label">Tổng tiền phải nhận sau phí</h2><small>Gồm tiền đã về, đang về và đang thiếu</small></div><span class="as-of">Chốt 02/12/2026</span></div>
    <strong class="hero-amount num">${money(total)}</strong>
    <span class="cash-track" role="img" aria-label="${summary}">${ids.map(id => `<span class="${id}" style="--ratio:${s[id] / total}"></span>`).join('')}</span>
    <div class="cash-items">${items}</div>
    ${refund}
    <button type="button" class="text-btn flow-link" data-action="panel:flow">Xem dòng tiền đối soát${ic('arrow')}</button>
  </section>`;
}

function aiSummary() {
  const pending = shopCases().filter(c => c.type === 'short' && priority(c));
  const amount = pending.reduce((total, item) => total + item.amount, 0);
  const top = [...pending].sort((a, b) => b.amount - a.amount)[0];
  return `<section class="card action-card ${pending.length ? '' : 'calm'}" aria-labelledby="action-title"><h2 id="action-title">${pending.length ? 'Cần xử lý ngay' : 'Không có khoản thiếu cần xử lý'}</h2>
    <strong class="action-amount num">${money(amount)}</strong>
    <p>${pending.length ? `${pending.length} khoản tiền đang thiếu cần kiểm tra.` : 'Kỳ này không còn khoản tiền thiếu nào.'}</p>
    ${top ? `<button type="button" class="action-top" data-action="case:${top.id}"><span><small>Lớn nhất</small><strong>${top.title}</strong></span><b class="num">${money(top.amount)}</b>${ic('chev')}</button>` : ''}
    <div class="action-foot"><button type="button" class="btn dark" data-action="go:recovery">${ic('spark')}Xem đề xuất xử lý</button><small>Finora chỉ đề xuất. Bạn duyệt trước khi thực hiện.</small></div>
  </section>`;
}

function channelChart(s) {
  const total = s.channels.reduce((sum, row) => sum + row[1], 0);
  let offset = 0;
  const channels = s.channels.map(([name, sales], index) => ({ name, sales, index })).sort((a, b) => b.sales - a.sales).map((channel, rank) => {
    const percent = channel.sales / total * 100;
    const position = offset;
    offset += percent;
    return { ...channel, percent, position, color: channelColors[rank] };
  });
  const slices = channels.map(({ index, percent, position, color }) => `<circle class="donut-slice" cx="110" cy="110" r="86" pathLength="100" stroke="${color}" stroke-dasharray="${Math.max(0, percent - .65)} 100" stroke-dashoffset="${-position}" data-chart-index="${index}" data-action="channel:${index}"></circle>`).join('');
  const maxShare = Math.max(...channels.map(c => c.percent));
  const legend = channels.map(({ name, sales, index, percent, color }) => `<button type="button" class="channel-legend-row" style="--channel-color:${color}" data-chart-index="${index}" data-action="channel:${index}"><span class="legend-name"><i aria-hidden="true"></i>${name}</span><span class="legend-bar" aria-hidden="true"><b style="width:${percent / maxShare * 100}%"></b></span><strong class="num">${money(sales)}</strong><span class="legend-share num">${fraction(percent)}%</span></button>`).join('');
  return `<section class="card channel-card" aria-labelledby="channel-label"><div class="panel-head"><div><h2 id="channel-label">Giao dịch theo kênh</h2><small>Mỗi kênh chiếm bao nhiêu trong tổng giao dịch của kỳ</small></div>${linkBtn('Xem phí theo kênh', 'go:optimize')}</div>
    <div class="channel-breakdown" data-total="${total}"><div class="donut"><svg viewBox="0 0 220 220" aria-hidden="true"><circle class="donut-track" cx="110" cy="110" r="86"></circle>${slices}</svg><div class="donut-label"><span>Tổng giao dịch</span><strong class="num">${money(total)}</strong></div></div><div class="channel-legend" aria-label="Giá trị và tỷ trọng theo kênh">${legend}</div></div>
  </section>`;
}

function activityList() {
  const entries = shopCases().filter(priority).slice(0, 4);
  return `<section class="card activity-card"><div class="panel-head"><div class="inline"><h2>Việc cần xử lý</h2><span class="count">${countPriority()}</span></div>${linkBtn('Xem tất cả', 'go:recovery')}</div>
    <div class="priority-list">${entries.map(c => compactCase(c, true)).join('') || '<p class="empty">Không có hoạt động cần xử lý.</p>'}</div>
  </section>`;
}

const paymentCopy = { transit: 'Còn trong hạn', short: 'Quá hạn, đang thiếu tiền' };
function paymentStatus(s) {
  const transit = state.paymentStatus === 'transit';
  const shortCases = shopCases().filter(c => c.type === 'short');
  const rows = transit ? s.waits.map(([id, label, amount, day]) => `<button type="button" class="row payment-row" data-action="case:${id}">${iconBox('calendar', 'good')}<span class="row-copy"><strong>${label}</strong><small>Dự kiến <time datetime="2026-12-${day}">${day}/12/2026</time></small></span><span class="row-amount num">${money(amount)}</span>${ic('chev')}</button>`).join('') : shortCases.map(c => compactCase(c, true)).join('');
  return `<div class="payment-rows">${rows || '<p class="empty">Không có khoản nào trong kỳ.</p>'}</div>`;
}

function incomingPayments(s) {
  const toggles = [['transit', 'Đang về', 'clock'], ['short', 'Đang thiếu', 'warning']].map(([id, label, icon]) => `<button type="button" class="payment-tab ${id}" data-action="payment-status:${id}" aria-pressed="${id === state.paymentStatus}" aria-controls="payment-status" aria-label="${label}" data-label="${label}">${ic(icon)}</button>`).join('');
  return `<section class="card panel-pad incoming-card"><div class="panel-head"><div><h2>Theo dõi dòng tiền</h2><small id="payment-sub">${paymentCopy[state.paymentStatus]}</small></div><div class="payment-tabs" role="group" aria-label="Trạng thái dòng tiền">${toggles}</div></div>
    <div id="payment-status" aria-live="polite">${paymentStatus(s)}</div>
  </section>`;
}

function overview() {
  const s = shop();
  const [name] = people[state.role];
  return `<div class="overview-head"><div><h1>Xin chào, ${name}</h1><p>${shop().name} · Dữ liệu chốt ngày 02/12/2026</p></div>${btn('Chạy đối soát', 'panel:run', 'spark', 'run-reconcile')}</div>
    <div class="bento">
      ${cashSummary(s)}
      ${aiSummary()}
      ${activityList()}
      ${incomingPayments(s)}
      ${channelChart(s)}
    </div>`;
}

function recoveryRows() {
  const query = state.query.trim().toLocaleLowerCase('vi');
  const relevant = shopCases().filter(c => filters[state.filter][1].includes(c.stage) && `${c.title} ${c.id} ${c.party}`.toLocaleLowerCase('vi').includes(query));
  return relevant.map(c => `<button class="row case-row" type="button" data-action="case:${c.id}"><span class="row-copy">${iconBox(c.icon, types[c.type][1])}<div><strong>${c.title}</strong><small>${c.id} · ${c.party}</small></div></span><span class="row-amount num">${caseAmount(c)}</span><span>${pill(...evidenceNames[c.evidence])}</span><span>${stagePill(c)}</span>${ic('chev')}</button>`).join('') || '<p class="empty">Không có ca phù hợp với bộ lọc.</p>';
}

function recovery() {
  const items = shopCases();
  const tabButtons = Object.entries(filters).map(([id, [label, includes]]) => `<button class="filter" type="button" data-action="filter:${id}" aria-pressed="${id === state.filter}">${label}<span class="count">${items.filter(c => includes.includes(c.stage)).length}</span></button>`).join('');
  return head('Xử lý chênh lệch', 'Kiểm tra chứng từ, duyệt phương án và theo dõi từng khoản.', btn('Nhật ký xử lý', 'panel:audit', 'audit')) + `
    <section class="card"><div class="filterbar"><div class="filters" role="group" aria-label="Lọc trạng thái">${tabButtons}</div><label class="searchbox">${ic('search')}<input type="search" id="case-query" placeholder="Tìm ca hoặc mã đơn" aria-label="Tìm ca hoặc mã đơn"></label></div>
      <div class="table"><div class="table-head"><span>Vấn đề</span><span>Số tiền</span><span>Căn cứ</span><span>Trạng thái</span><span></span></div><div id="case-rows">${recoveryRows()}</div></div>
    </section><div class="case-grid"><section class="card panel-pad"><div class="panel-head"><div><h2>Việc cần làm tiếp</h2><small>${storeName()}</small></div></div>${items.filter(priority).slice(0, 2).map(c => compactCase(c, true)).join('') || '<p class="empty">Không có việc ưu tiên.</p>'}</section>
    <section class="card panel-pad"><div class="panel-head"><div><h2>Quy trình xử lý</h2><small>Trạng thái đổi theo từng bước bạn thực hiện</small></div>${iconBox('shield', 'info')}</div><ol class="timeline">
      ${[['search', 'Xác minh', 'Tìm chứng từ hoặc hỏi chủ cửa hàng'], ['shield', 'Duyệt phương án', 'Người được giao duyệt theo danh tính'], ['check', 'Kiểm chứng kết quả', 'Đối chiếu với dữ liệu nhận sau bàn giao']].map(([icon, label, detail]) => `<li><span class="step">${ic(icon)}</span><div><b>${label}</b><small>${detail}</small></div></li>`).join('')}</ol></section></div>`;
}

function scenarioResult() {
  const s = shop();
  const [, sales, fees, days] = s.channels[0];
  const [, , qrFees, qrDays] = s.channels.find(row => row[0] === 'QR cổng');
  const qrSales = s.channels.find(row => row[0] === 'QR cổng')[1];
  const destination = state.scenario.goal === 'speed' ? { label: 'QR ưu tiên nhận sớm', rate: qrFees / qrSales + .0015, time: Math.max(.5, qrDays / 2) } : { label: 'QR theo phí hiện tại', rate: qrFees / qrSales, time: qrDays };
  const moved = Math.round(sales * state.scenario.share / 100);
  const currentFee = Math.round(moved * fees / sales);
  const projected = Math.round(moved * destination.rate);
  return { destination, moved, currentFee, projected, saving: currentFee - projected, days };
}

function comparison() {
  const r = scenarioResult();
  return `<table class="comparison"><thead><tr><th scope="col">Trên phần giao dịch chuyển kênh</th><th scope="col">Hiện tại</th><th scope="col">Mô phỏng</th></tr></thead><tbody>
    <tr><td>Giá trị giao dịch</td><td class="num">${money(r.moved)}</td><td class="num">${money(r.moved)}</td></tr>
    <tr><td>Phí ước tính</td><td class="num">${money(r.currentFee)}</td><td class="num">${money(r.projected)}</td></tr>
    <tr><td>Tiền về</td><td>${r.days} ngày</td><td>${fraction(r.destination.time)} ngày</td></tr>
    </tbody></table><div class="benefit"><strong class="num">${money(r.saving)}</strong>Chi phí có thể giảm trên giao dịch được chuyển</div><p class="result-text">${r.destination.label} · Thời gian tiền về và phí mô phỏng phụ thuộc giả định.</p>`;
}

function optimization() {
  const s = shop();
  const plan = state.goals[state.store];
  return head('Tối ưu kênh thu tiền', 'So sánh cách thu tiền theo chi phí và thời gian nhận.', btn('Quản lý đồng ý', 'panel:consent', 'shield')) + `
    <div class="opt-grid"><section class="card panel-pad"><div class="panel-head"><div><h2>So sánh kịch bản</h2><small>Giữ nguyên quy mô giao dịch và thử chuyển một phần sang QR.</small></div>${pill('Mô phỏng', 'info')}</div>
      <div id="scenario-comparison">${comparison()}</div><div class="plan-actions">${btn('Lưu kế hoạch', 'save-plan', 'check', 'primary')}${btn('Xem giả định', 'panel:assumptions', 'info')}</div></section>
    <section class="card panel-pad scenario-controls"><div class="panel-head"><div><h2>Điều chỉnh kịch bản</h2><small>Kênh hiện tại · ${s.expensive}</small></div>${iconBox('target', 'info')}</div>
      <div><div class="filters" role="group" aria-label="Mục tiêu mô phỏng">${[['fees', 'Giảm phí'], ['speed', 'Nhận tiền sớm']].map(([id, label]) => `<button type="button" class="filter" data-action="goal:${id}" aria-pressed="${id === state.scenario.goal}">${label}</button>`).join('')}</div></div>
      <div><div class="range-head"><label for="share">Tỷ trọng chuyển sang QR</label><output id="share-value" for="share">${state.scenario.share}%</output></div><input type="range" id="share" min="0" max="60" step="5" value="${state.scenario.share}"><div class="range-end"><span>0%</span><span>60%</span></div></div>
      <div class="callout">Giữ lại tối thiểu 40% giao dịch trên ${s.expensive} trong kịch bản này.</div>
    </section></div>
    <div class="opt-grid"><section class="card panel-pad"><div class="panel-head"><div><h2>Chi phí hiện tại theo kênh</h2><small>Số liệu minh họa tại mốc 02/12/2026</small></div></div><div class="channel-table"><table class="comparison"><thead><tr><th scope="col">Kênh</th><th scope="col">Giá trị giao dịch</th><th scope="col">Phí hiệu dụng</th></tr></thead><tbody>${s.channels.map(([name, sales, fees]) => `<tr><td>${name}</td><td class="num">${money(sales)}</td><td class="num">${fraction(fees / sales * 100, 2)}%</td></tr>`).join('')}</tbody></table></div></section>
    <section class="card panel-pad"><div class="panel-head"><div><h2>Phương án và theo dõi</h2><small>Xem điều kiện thay đổi trước khi chọn kênh.</small></div></div>
      <div class="drawer-box"><div class="inline">${iconBox('bank', 'info')}<div><h3>${s.provider}</h3><p class="muted small">Phương án so sánh · Cần báo giá và SLA</p></div></div>${linkBtn('Điều kiện áp dụng', 'panel:vpbank')}</div>
      <div class="drawer-box" style="margin-top:10px"><div class="inline">${iconBox('target', 'good')}<div><h3>Kế hoạch đã lưu</h3><p class="muted small">${plan ? `${plan.goal === 'fees' ? 'Giảm phí' : 'Nhận tiền sớm'} · Chuyển ${plan.share}% · ${planStatus(plan)}` : 'Chưa có kế hoạch cho cửa hàng này.'}</p></div></div>${plan ? linkBtn('Xem kế hoạch', 'panel:plan') : ''}</div>
    </section></div>`;
}

const views = { overview, recovery, optimize: optimization };
function render() {
  $('#content').innerHTML = `<div class="page">${views[state.view]()}</div>`;
  renderChrome();
  const search = $('#case-query');
  if (search) search.value = state.query;
}

function drawerFrame(title, subtitle, body, actions = '', label = '') {
  return `<header class="drawer-head"><div>${label}<h2 id="drawer-title">${title}</h2><p class="muted small">${subtitle}</p></div><button type="button" class="icon-btn" data-action="close" aria-label="Đóng">${ic('close')}</button></header><div class="drawer-body">${body}</div>${actions ? `<footer class="drawer-actions">${actions}</footer>` : ''}`;
}

function timeline(entries) {
  return `<ol class="timeline">${entries.map(([time, label, note, icon = 'check']) => `<li><span class="step">${ic(icon)}</span><div><b>${label}</b><small>${note}</small></div><span class="stamp">${time}</span></li>`).join('')}</ol>`;
}

function caseApprovers(c) {
  const required = c.approval === 2 ? ['accountant', 'owner'] : ['owner'];
  return required.map((role, index) => {
    const [name, title] = people[role];
    const approved = c.actors.includes(role);
    return `<div class="metric-line"><span>${index + 1}. ${name} · ${title}</span>${pill(approved ? 'Đã duyệt' : 'Chưa duyệt', approved ? 'good' : 'neutral')}</div>`;
  }).join('');
}

function approvalRole(c) {
  return c.approval === 2 && !c.actors.length ? 'accountant' : 'owner';
}

function caseControls(c) {
  const id = c.id;
  const action = (label, key, icon = '', style = '') => btn(label, `${key}:${id}`, icon, style);
  switch (c.stage) {
    case 'detected': return action('Xác minh ca', 'verify', 'spark', 'primary');
    case 'needs': return action('Thêm chứng từ demo', 'record', 'orders', 'primary') + action('Xác nhận theo thông tin của tôi', 'attest') + action('Không biết', 'unknown');
    case 'unresolved': return action('Thử xác minh lại', 'verify', 'search', 'primary') + action('Thêm chứng từ demo', 'record', 'orders');
    case 'rejected': case 'reopened': return action('Soạn lại phương án', 'redraft', 'reset', 'primary');
    case 'proposed': return action('Gửi phương án đi duyệt', 'submit', 'shield', 'primary');
    case 'awaiting': {
      const role = approvalRole(c);
      if (role !== state.role) return btn(`Mở vai ${people[role][1].toLowerCase()}`, 'panel:role', 'person');
      return action('Duyệt phương án', 'approve', 'shield', 'primary') + action('Yêu cầu chỉnh sửa', 'reject');
    }
    case 'approved': return state.role === 'owner' ? action('Bàn giao hồ sơ demo', 'handoff', 'arrow', 'primary') : '';
    case 'handed': return action('Ghi nhận đã xử lý bên ngoài', 'monitor', 'audit', 'primary');
    case 'monitoring': return action('Nạp chứng từ kết quả demo', 'outcome', 'check', 'primary') + action('Chứng từ chưa khớp', 'reopen', 'reset');
    default: return '';
  }
}

function casePanel(id) {
  const c = getCase(id);
  const planStages = ['proposed', 'rejected', 'awaiting', 'approved', 'handed', 'monitoring', 'reopened', 'resolved'];
  const showPlan = planStages.includes(c.stage);
  const trail = c.trail || [['02/12', 'Bản ghi trong ảnh chốt demo', `${c.party} · ${c.id}`, 'orders']];
  const draftOptions = c.evidence === 'human' ? ['Yêu cầu đối tác cung cấp chứng từ'] : c.choices || [];
  const track = state.audit.filter(entry => entry.shop === state.store && entry.reference === id);
  const current = c.stage === 'watch' ? 'Lịch quyết toán còn hiệu lực tại ảnh chốt.' : c.stage === 'resolved' ? 'Đã đối chiếu chứng từ kết quả mô phỏng.' : 'Số liệu tại mốc chốt. Các thao tác bên dưới là dữ liệu demo.';
  const verification = c.stage === 'needs' || c.stage === 'unresolved' ? `<section class="drawer-box"><h3>Cần thêm chứng từ</h3><p class="result-text">Bạn có bảng kê hoặc mã tham chiếu xác định khoản chuyển này thuộc đơn nào?</p><p class="callout">Xác nhận của bạn sẽ được ghi nhận riêng. Hồ sơ truy thu hoặc hoàn tiền cần chứng từ phù hợp.</p></section>` : '';
  const plan = showPlan ? `<section class="drawer-box"><div class="inline"><h3>Phương án · Bản ${c.version}</h3>${pill('Bản nháp / demo', 'info')}</div>
    ${draftOptions.length && c.stage === 'proposed' ? `<label for="draft-choice">Phương án xử lý</label><select id="draft-choice" data-case="${id}">${draftOptions.map((label, index) => `<option value="${index}" ${index === c.draft ? 'selected' : ''}>${label}</option>`).join('')}</select>` : `<p class="result-text">${draftOptions[c.draft] || 'Xử lý theo chứng từ đã kiểm tra.'}</p>`}
    ${c.approval ? caseApprovers(c) : ''}
    ${c.stage === 'awaiting' ? `<p class="small muted">Lượt tiếp theo: ${people[approvalRole(c)][0]} · ${people[approvalRole(c)][1]}.</p>` : ''}
    ${c.stage === 'approved' ? '<p class="callout">Hồ sơ đã đủ duyệt và sẵn sàng bàn giao cho người phụ trách.</p>' : ''}
    ${c.stage === 'monitoring' ? '<p class="callout">Đang chờ chứng từ kết quả. Khoản này chưa được ghi là đã xử lý xong.</p>' : ''}
    ${c.stage === 'resolved' ? '<p class="callout">Kết quả đã kiểm chứng trong tình huống mô phỏng sau ảnh chốt.</p>' : ''}
  </section>` : '';
  return drawerFrame(c.title, `${c.id} · ${c.party}`, `<section class="drawer-box"><div class="metric-line"><span>${types[c.type][0]}</span><strong class="num">${caseAmount(c)}</strong></div><p class="result-text">${c.description}</p><p class="small muted">${current}</p></section>
    ${verification}<section class="drawer-box"><div class="inline"><h3>Đường đi chứng từ</h3>${pill(...evidenceNames[c.evidence])}</div>${timeline(trail)}${c.evidence === 'human' ? '<p class="small muted">Căn cứ do chủ cửa hàng cung cấp qua bản mẫu.</p>' : ''}</section>${plan}
    ${track.length ? `<section class="drawer-box"><h3>Lịch sử ca</h3>${timeline(track.map(entry => [entry.at, entry.message, entry.actor, 'audit']))}</section>` : ''}`, caseControls(c), stagePill(c));
}

function basicPanel(title, subtitle, body, actions = '') {
  return drawerFrame(title, subtitle, body, actions);
}

function planStatus(plan) {
  return { saved: 'Chờ triển khai', tracking: 'Đang theo dõi', evaluated: 'Đã đối chiếu mẫu' }[plan.status];
}

function eligibleExample(plan) {
  return plan.goal === 'fees' && plan.share === 20;
}

function renderPanel(type, key) {
  const s = shop();
  switch (type) {
    case 'case': return casePanel(key);
    case 'flow': return basicPanel('Dòng tiền theo trạng thái', storeName(), flow(s));
    case 'channel': {
      const [name, sales, fees] = s.channels[key];
      return basicPanel(name, 'Ảnh dữ liệu chốt 02/12/2026', `<div class="drawer-box"><div class="metric-line"><span>Giá trị giao dịch</span><b class="num">${money(sales)}</b></div><div class="metric-line"><span>Phí ghi nhận</span><b class="num">${money(fees)}</b></div><div class="metric-line"><span>Phí hiệu dụng</span><b class="num">${fraction(fees / sales * 100, 2)}%</b></div></div>`, linkBtn('Xem phí theo kênh', 'go:optimize'));
    }
    case 'metric': {
      const [label, tone] = types[key];
      const entries = shopCases().filter(c => c.type === key);
      const descriptions = { loss: 'Các khoản đã xác nhận mất được hiển thị riêng với khoản đang thiếu.', unknown: 'Các khoản thiếu dữ liệu được giữ riêng cho đến khi có đủ căn cứ.', books: 'Sai lệch ghi sổ được theo dõi riêng với trạng thái tiền.', refund: 'Khoản thuộc về khách được hiển thị riêng với số tiền phải nhận của cửa hàng.' };
      const total = typeof s[key] === 'number' ? money(s[key]) : key === 'unknown' && entries.length ? 'Chưa rõ số tiền' : entries.length ? `${entries.length} ca` : 'Chưa có ca trong mẫu';
      return basicPanel(label, storeName(), `<div class="drawer-box"><div class="inline">${pill(label, tone)}<strong class="num">${total}</strong></div><p class="result-text">${branchCopy[key] || descriptions[key]}</p></div>
        ${entries.length ? `<section class="drawer-box"><h3>Các ca liên quan</h3>${entries.map(c => compactCase(c, true)).join('')}</section>` : `<p class="callout">${key === 'received' ? 'Tổng thực nhận theo bộ số liệu minh họa của cửa hàng.' : 'Ảnh chốt demo không có ca thuộc nhóm này.'}</p>`}`, linkBtn('Tra cứu đơn', 'panel:orders'));
    }
    case 'orders': return basicPanel('Tra cứu đơn', storeName(), `<div class="drawer-box"><label for="order-query">Mã đơn, kênh hoặc nội dung</label><label class="searchbox" aria-label="Tìm trong mẫu đơn">${ic('search')}<input type="search" id="order-query" placeholder="Ví dụ ORD-02186"></label><p class="result-text">Các đơn và ca minh họa có luồng chi tiết trong bản mẫu.</p></div><div class="drawer-box" id="order-rows">${orderRows()}</div>`);
    case 'data': return basicPanel('Nguồn dữ liệu', storeName(), `<div class="drawer-box"><h3>Kỳ dữ liệu minh họa</h3><div class="metric-line"><span>Kỳ giao dịch</span><b>01/09 – 02/12/2026</b></div><div class="metric-line"><span>Chốt đối soát</span><b>02/12/2026</b></div></div><section class="drawer-box"><h3>Các nguồn dùng trong demo</h3>${['Đơn hàng', 'Giao dịch thanh toán', 'Bảng kê quyết toán', 'Sao kê ngân hàng', 'Sổ kế toán'].map(value => `<div class="metric-line"><span>${value}</span>${pill('Ảnh dữ liệu mẫu', 'info')}</div>`).join('')}</section><p class="callout">Các ca chưa đủ dữ liệu hiện trạng thái Chưa xác định. Ca theo dõi sau ảnh chốt sử dụng chứng từ kết quả demo.</p>`, btn('Chạy đối soát demo', 'panel:run', 'spark', 'primary') + btn('Mô phỏng AI gián đoạn', 'degraded', 'warning'));
    case 'audit': {
      const entries = state.audit.filter(entry => entry.shop === state.store);
      return basicPanel('Nhật ký kiểm soát', storeName(), entries.length ? `<section class="drawer-box">${timeline(entries.map(entry => [entry.at, entry.message, `${entry.actor}${entry.reference ? ` · ${entry.reference}` : ''}`, 'audit']))}</section>` : '<p class="empty">Thao tác xác minh, duyệt và theo dõi sẽ xuất hiện ở đây.</p>');
    }
    case 'role': return basicPanel('Danh tính demo', storeName(), `<div class="drawer-box"><h3>Chọn người đang thao tác</h3>${Object.entries(people).map(([id, [name, role, initials]]) => `<button type="button" class="row" data-action="role:${id}"><span class="avatar">${initials}</span><span class="row-copy"><strong>${name}</strong><small>${role}</small></span>${id === state.role ? pill('Đang dùng', 'info') : ic('chev')}</button>`).join('')}</div><div class="callout">Mỗi lượt duyệt trong bản mẫu được ghi theo danh tính được giao. Kế toán duyệt hồ sơ liên quan đến sổ trước, chủ cửa hàng duyệt tiếp.</div>`, state.dialog?.returnCase ? linkBackToCase() : '');
    case 'run': return runPanel();
    case 'assumptions': return basicPanel('Giả định mô phỏng', storeName(), `<section class="drawer-box"><h3>Phạm vi mô phỏng</h3><p class="small muted">Chuyển một phần giao dịch đủ điều kiện từ ${s.expensive} sang QR. Doanh số giữ nguyên. Phí lấy theo tỷ lệ trên mẫu hiện tại. Thời gian tiền về, phụ phí trong phương án nhận sớm và trần tỷ trọng là giả định demo.</p></section><div class="callout">Kết quả mô phỏng sẽ được so lại với dữ liệu triển khai khi có ảnh chốt mới.</div>`);
    case 'vpbank': {
      const [current, sales, fees, days] = s.channels[0];
      return basicPanel(s.provider, 'Phương án đối chiếu dịch vụ', `<section class="drawer-box"><h3>So với kênh hiện tại</h3><table class="comparison"><thead><tr><th>Tiêu chí</th><th>${current}</th><th>VPBank</th></tr></thead><tbody><tr><td>Phí hiệu dụng</td><td>${fraction(fees / sales * 100, 2)}%</td><td>Chưa có báo giá</td></tr><tr><td>Tiền về</td><td>${days} ngày (demo)</td><td>Chưa có SLA</td></tr></tbody></table></section><p class="callout">Kiểm tra liệu báo giá thấp hơn phí hiện tại, thời gian tiền về phù hợp và dịch vụ hỗ trợ gắn thanh toán theo mã đơn.</p>`);
    }
    case 'plan': {
      const plan = state.goals[state.store];
      if (!plan) return basicPanel('Kế hoạch cải thiện', storeName(), '<p class="empty">Chưa có kế hoạch đã lưu.</p>');
      const evaluated = plan.status === 'evaluated';
      const sample = outcomeSamples[state.store];
      const next = plan.status === 'saved' ? btn('Đánh dấu đã triển khai demo', 'start-tracking', 'check', 'primary') : !evaluated && eligibleExample(plan) ? btn('Nạp ảnh kết quả demo', 'evaluate-plan', 'data', 'primary') : '';
      const observation = evaluated ? `<section class="drawer-box"><h3>Ảnh kết quả mô phỏng</h3><div class="metric-line"><span>Phí theo mốc đã lưu</span><b class="num">${money(plan.baselineFee)}</b></div><div class="metric-line"><span>Phí trong ảnh kết quả</span><b class="num">${money(sample.fees)}</b></div><div class="metric-line"><span>Thời gian nhận trong ảnh kết quả</span><b>${sample.days} ngày</b></div></section>` : `<p class="callout">${eligibleExample(plan) ? 'Có ảnh kết quả demo cho kịch bản giảm phí và chuyển 20%.' : 'Khi có dữ liệu phù hợp sau triển khai, Finora sẽ so với mốc đã lưu.'}</p>`;
      return basicPanel('Kế hoạch cải thiện', storeName(), `<section class="drawer-box"><div class="metric-line"><span>Mục tiêu</span><b>${plan.goal === 'fees' ? 'Giảm phí' : 'Nhận tiền sớm'}</b></div><div class="metric-line"><span>Tỷ trọng chuyển</span><b>${plan.share}%</b></div><div class="metric-line"><span>Chi phí có thể giảm</span><b class="num">${money(plan.saving)}</b></div><div class="metric-line"><span>Trạng thái</span>${pill(planStatus(plan), 'info')}</div><div class="metric-line"><span>Hiệu quả quan sát</span>${pill(evaluated ? 'Có ảnh kết quả demo' : 'Chưa đo được', evaluated ? 'good' : 'neutral')}</div></section>${observation}`, next);
    }
    case 'consent': {
      const active = state.consent[state.store];
      return basicPanel('Quản lý đồng ý', storeName(), `<section class="drawer-box"><h3>Mục đích sử dụng</h3><p class="result-text">Ghi nhận lựa chọn dùng doanh thu đã xác minh để xem phương án dịch vụ tài chính phù hợp.</p><div class="metric-line"><span>Trạng thái</span>${pill(active ? 'Đã đồng ý trong demo' : 'Chưa đồng ý', active ? 'good' : 'neutral')}</div></section><p class="callout">Bản mẫu ghi nhận và cho phép thu hồi lựa chọn theo mục đích. Thao tác lưu vào nhật ký demo.</p>`, btn(active ? 'Thu hồi đồng ý' : 'Đồng ý cho mục đích này', 'toggle-consent', 'shield', active ? '' : 'primary'));
    }
  }
}

const runSteps = ['Nạp ảnh dữ liệu demo', 'Đối chiếu tiền theo chứng từ', 'Kiểm tra khoản còn mơ hồ', 'Tổng hợp việc cần xem'];
function orderRows(query = '') {
  const needle = query.trim().toLocaleLowerCase('vi');
  return shopCases().filter(c => `${c.id} ${c.title} ${c.party}`.toLocaleLowerCase('vi').includes(needle)).map(c => compactCase(c, true)).join('') || '<p class="empty">Không có đơn phù hợp với tìm kiếm.</p>';
}

function runPanel() {
  const step = state.progress;
  const complete = step === runSteps.length;
  const body = `<div class="drawer-box"><h3>${complete ? 'Đã đối soát ảnh dữ liệu demo' : 'Tiến trình đối soát'}</h3><div class="progress" role="progressbar" aria-label="Tiến độ đối soát" aria-valuenow="${step || 0}" aria-valuemax="${runSteps.length}"><i style="width:${(step || 0) / runSteps.length * 100}%"></i></div>
    ${runSteps.map((label, index) => `<div class="metric-line"><span>${label}</span>${index === 2 && state.degraded && step > index ? pill('Chờ xác minh thủ công', 'warn') : pill(index < step ? 'Hoàn tất' : index === step ? 'Đang chạy' : 'Đang chờ', index < step ? 'good' : 'neutral')}</div>`).join('')}</div>${complete ? `<p class="callout">${state.degraded ? 'AI tạm gián đoạn trong demo. Kết quả đã có chứng từ vẫn hiển thị. Khoản mơ hồ chờ người dùng xác minh.' : `${countPriority()} việc cần xem. Bạn có thể mở từng ca từ màn Xử lý.`}</p>` : ''}`;
  return basicPanel('Chạy đối soát', storeName(), body, complete ? btn('Xem việc cần xử lý', 'go:recovery', 'arrow', 'primary') : btn('Hủy đối soát', 'close'));
}

let initiator = null;
let runTimer;
function linkBackToCase() {
  return btn('Về chi tiết ca', `case:${state.dialog.returnCase}`, 'recovery');
}

function openPanel(type, key = '', refresh = false) {
  const drawer = $('#drawer');
  const wasOpen = drawer.open;
  const previous = state.dialog;
  if (!wasOpen) initiator = document.activeElement;
  const returnCase = type === 'role' ? (previous?.type === 'case' ? previous.key : previous?.returnCase) : null;
  state.dialog = { type, key, returnCase };
  const selectedControl = drawer.contains(document.activeElement) ? document.activeElement.dataset.action : '';
  drawer.innerHTML = renderPanel(type, key);
  if (!wasOpen) drawer.showModal();
  const matchingControl = refresh && type === 'run' && selectedControl ? [...drawer.querySelectorAll('[data-action]')].find(control => control.dataset.action === selectedControl) : null;
  (matchingControl || $('[data-action="close"]', drawer)).focus();
}

function closePanel() {
  const drawer = $('#drawer');
  if (drawer.open) drawer.close();
}

function beginRun(degraded = false) {
  if (state.progress !== null) clearInterval(runTimer);
  state.progress = 0;
  state.degraded = degraded;
  openPanel('run');
  const delay = matchMedia('(prefers-reduced-motion: reduce)').matches ? 130 : 420;
  runTimer = setInterval(() => {
    state.progress++;
    if (state.progress === runSteps.length) {
      clearInterval(runTimer);
      log(degraded ? 'Đã đối soát với xác minh thủ công (demo)' : 'Đã đối soát ảnh dữ liệu demo', '', 'Finora');
    }
    openPanel('run', '', true);
  }, delay);
}

const caseTransitions = {
  verify(c) {
    if (!['detected', 'unresolved'].includes(c.stage)) return;
    if (c.evidence === 'record') updateCase(c.id, { stage: 'proposed' }, 'Đối chiếu chứng từ và chuẩn bị phương án', 'Finora');
    else updateCase(c.id, { stage: 'needs' }, 'Đặt câu hỏi xác minh cho chủ cửa hàng', 'Finora');
  },
  record(c) {
    if (!['needs', 'unresolved'].includes(c.stage)) return;
    const trail = [['Demo', 'Nạp chứng từ bổ sung', 'Xác nhận thông tin trên bảng kê mô phỏng', 'orders']];
    updateCase(c.id, { stage: 'proposed', evidence: 'record', trail }, 'Bổ sung và đối chiếu chứng từ demo');
  },
  attest(c) {
    if (c.stage === 'needs') updateCase(c.id, { stage: 'proposed', evidence: 'human', draft: 0 }, 'Ghi nhận xác nhận của chủ cửa hàng');
  },
  unknown(c) {
    if (c.stage === 'needs') updateCase(c.id, { stage: 'unresolved' }, 'Giữ trạng thái chưa xác định');
  },
  redraft(c) {
    if (['rejected', 'reopened'].includes(c.stage)) updateCase(c.id, { stage: 'proposed', actors: [], version: c.version + 1 }, `Tạo phương án bản ${c.version + 1}`);
  },
  submit(c) {
    if (c.stage === 'proposed') updateCase(c.id, { stage: 'awaiting', actors: [] }, `Gửi phương án bản ${c.version} đi duyệt`);
  },
  approve(c) {
    if (c.stage !== 'awaiting' || approvalRole(c) !== state.role || c.actors.includes(state.role)) return;
    const actors = [...c.actors, state.role];
    const stage = actors.length === c.approval ? 'approved' : 'awaiting';
    updateCase(c.id, { stage, actors }, `Đã duyệt phương án bản ${c.version} (${actors.length}/${c.approval})`);
  },
  reject(c) {
    if (c.stage === 'awaiting' && approvalRole(c) === state.role) updateCase(c.id, { stage: 'rejected', actors: [] }, `Yêu cầu chỉnh sửa phương án bản ${c.version}`);
  },
  handoff(c) {
    if (c.stage === 'approved' && state.role === 'owner') updateCase(c.id, { stage: 'handed' }, 'Bàn giao hồ sơ demo cho người phụ trách');
  },
  monitor(c) {
    if (c.stage === 'handed') updateCase(c.id, { stage: 'monitoring' }, 'Ghi nhận đã xử lý bên ngoài trong tình huống demo');
  },
  outcome(c) {
    if (c.stage === 'monitoring') updateCase(c.id, { stage: 'resolved' }, 'Đối chiếu chứng từ kết quả demo', 'Finora');
  },
  reopen(c) {
    if (c.stage === 'monitoring') updateCase(c.id, { stage: 'reopened' }, 'Mở lại ca vì chứng từ kết quả chưa khớp', 'Finora');
  },
};

function setView(view) {
  if (!Object.hasOwn(nav, view)) return;
  closePanel();
  if (location.hash !== `#${view}`) {
    location.hash = view;
    return;
  }
  state.view = view;
  render();
  window.scrollTo(0, 0);
  $('#content').focus({ preventScroll: true });
}

const actions = {
  'payment-status'(status) {
    if (!['transit', 'short'].includes(status) || state.paymentStatus === status) return;
    state.paymentStatus = status;
    for (const tab of document.querySelectorAll('.payment-tab')) tab.setAttribute('aria-pressed', String(tab.classList.contains(status)));
    $('#payment-status').innerHTML = paymentStatus(shop());
    $('#payment-sub').textContent = paymentCopy[status];
  },
  go: setView,
  close: closePanel,
  panel(type) { type === 'run' ? beginRun() : openPanel(type); },
  degraded() { beginRun(true); },
  case(id) { if (cases[id]?.shop === state.store) openPanel('case', id); },
  metric(id) { openPanel('metric', id); },
  channel(index) { if (shop().channels[index]) openPanel('channel', index); },
  role(id) {
    if (!people[id]) return;
    state.role = id;
    const target = state.dialog?.returnCase;
    log(`Chuyển danh tính demo sang ${people[id][0]}`);
    renderChrome();
    if (target) openPanel('case', target);
    else closePanel();
  },
  filter(id) {
    if (!filters[id]) return;
    state.filter = id;
    render();
    $(`[data-action="filter:${id}"]`).focus();
  },
  goal(id) {
    state.scenario.goal = id;
    render();
    $(`[data-action="goal:${id}"]`).focus();
  },
  'save-plan'() {
    if (!state.scenario.share) {
      toast('Chọn tỷ trọng lớn hơn 0% để lưu kế hoạch chuyển kênh.');
      return;
    }
    const { saving, currentFee } = scenarioResult();
    state.goals[state.store] = { ...state.scenario, saving, baselineFee: currentFee, status: 'saved' };
    log('Lưu kế hoạch tối ưu minh họa');
    render();
    $('[data-action="save-plan"]').focus();
    toast('Đã lưu kế hoạch và các giả định mô phỏng.');
  },
  'start-tracking'() {
    state.goals[state.store].status = 'tracking';
    log('Bắt đầu theo dõi sau triển khai demo');
    render();
    openPanel('plan');
  },
  'evaluate-plan'() {
    const plan = state.goals[state.store];
    if (plan?.status !== 'tracking' || !eligibleExample(plan)) return;
    plan.status = 'evaluated';
    log('Đối chiếu ảnh kết quả sau triển khai demo', '', 'Finora');
    render();
    openPanel('plan');
  },
  'toggle-consent'() {
    state.consent[state.store] = !state.consent[state.store];
    log(state.consent[state.store] ? 'Ghi nhận đồng ý theo mục đích (demo)' : 'Thu hồi đồng ý theo mục đích (demo)');
    openPanel('consent');
  },
};

document.addEventListener('click', event => {
  const control = event.target.closest('[data-action]');
  if (!control) return;
  if (control instanceof HTMLAnchorElement) event.preventDefault();
  const [action, key] = control.dataset.action.split(':');
  if (Object.hasOwn(actions, action)) actions[action](key);
  else if (Object.hasOwn(caseTransitions, action) && cases[key]?.shop === state.store) caseTransitions[action](getCase(key));
});

document.addEventListener('input', event => {
  if (event.target.id === 'case-query') {
    state.query = event.target.value;
    $('#case-rows').innerHTML = recoveryRows();
  }
  if (event.target.id === 'order-query') $('#order-rows').innerHTML = orderRows(event.target.value);
  if (event.target.id === 'share') {
    state.scenario.share = event.target.valueAsNumber;
    $('#share-value').value = `${state.scenario.share}%`;
    $('#scenario-comparison').innerHTML = comparison();
  }
});

document.addEventListener('change', event => {
  if (event.target.id !== 'draft-choice') return;
  const id = event.target.dataset.case;
  const c = getCase(id);
  if (c.shop !== state.store || c.stage !== 'proposed') return;
  state.cases[id] = { ...state.cases[id], draft: Number(event.target.value) };
  save();
});

function highlightBranch(target, related, active) {
  const button = target.closest('.flow-target');
  if (!button || button.contains(related)) return;
  const card = button.closest('.flow-card');
  const selected = active ? button : $('.flow-target:focus-visible', card) || $('.flow-target:hover', card);
  const branch = selected?.dataset.branch;
  if (branch) card.dataset.branch = branch;
  else delete card.dataset.branch;
  $('.flow-key span', card).textContent = branch ? branchCopy[branch] : flowDefault;
}

function highlightChannel(target, related, active) {
  const item = target.closest('[data-chart-index]');
  if (!item || item.contains(related)) return;
  const chart = item.closest('.channel-breakdown');
  const selected = active ? item : $('.channel-legend-row:focus-visible', chart) || $('[data-chart-index]:hover', chart);
  const [name, sales] = selected ? shop().channels[selected.dataset.chartIndex] : ['Tổng giao dịch', Number(chart.dataset.total)];
  chart.classList.toggle('has-highlight', Boolean(selected));
  for (const mark of chart.querySelectorAll('[data-chart-index]')) mark.classList.toggle('is-highlighted', mark.dataset.chartIndex === selected?.dataset.chartIndex);
  $('.donut-label span', chart).textContent = name;
  $('.donut-label strong', chart).textContent = money(sales);
}

for (const [eventName, active] of [['pointerover', true], ['pointerout', false], ['focusin', true], ['focusout', false]]) {
  document.addEventListener(eventName, event => {
    highlightBranch(event.target, event.relatedTarget, active);
    highlightChannel(event.target, event.relatedTarget, active);
  });
}


/* Bảng tóm tắt khi rê chuột vào một vấn đề: chỉ tóm tắt và chỉ ra đơn kẹt ở bước nào. Xử lý sâu (AI) nằm trong panel chi tiết. */
const peekEl = document.createElement('div');
peekEl.id = 'peek';
peekEl.className = 'peek';
peekEl.setAttribute('aria-hidden', 'true');
const veilEl = document.createElement('div');
veilEl.id = 'peek-veil';
veilEl.setAttribute('aria-hidden', 'true');
document.body.append(veilEl, peekEl);
const canHover = window.matchMedia('(hover: hover) and (min-width: 900px)');
const stepIcon = { ok: 'check', bad: 'close', wait: 'clock' };
let peekRow = null, peekShowTimer, peekHideTimer;

function peekHtml(c) {
  const [typeName, tone] = types[c.type];
  const flow = flows[c.id];
  const calm = c.stage === 'watch';
  const trail = flow ? `<section class="peek-sec"><h4>Trạng thái đơn</h4><p class="peek-order">${flow[0]}</p>
    <ol class="peek-trail">${flow[1].map(([label, status, note]) => `<li class="${status}"><span class="step-dot">${ic(stepIcon[status])}</span><span><b>${label}</b><small>${note}</small></span></li>`).join('')}</ol>
    <p class="peek-stuck ${calm ? 'calm' : ''}">${ic(calm ? 'check' : 'warning')}<span>${flow[2]}</span></p></section>` : '';
  return `<div class="peek-head">${iconBox(c.icon, tone)}<div><strong>${c.title}</strong><small>${c.party} · ${c.id}</small></div></div>
    <div class="peek-amount"><span>${typeName}</span><strong class="num">${caseAmount(c)}</strong></div>
    <section class="peek-sec"><h4>Tóm tắt</h4><p class="peek-text">${c.description}</p></section>
    ${trail}
    <button type="button" class="btn dark" tabindex="-1" data-action="case:${c.id}">${priority(c) ? 'Xem chi tiết và để AI đề xuất' : 'Xem chi tiết'}${ic('arrow')}</button>`;
}

function roundedRect({ left: x, top: y, width: w, height: h }, r = 22) {
  return `M${x + r} ${y}H${x + w - r}A${r} ${r} 0 0 1 ${x + w} ${y + r}V${y + h - r}A${r} ${r} 0 0 1 ${x + w - r} ${y + h}H${x + r}A${r} ${r} 0 0 1 ${x} ${y + h - r}V${y + r}A${r} ${r} 0 0 1 ${x + r} ${y}Z`;
}

function placePeek(row, card) {
  const rect = row.getBoundingClientRect();
  const width = peekEl.offsetWidth, height = peekEl.offsetHeight, gap = 16, edge = 12;
  let left = card.right + gap;
  if (left + width > innerWidth - edge) left = card.left - gap - width;
  if (left < edge) left = Math.min(Math.max(edge, rect.left + 24), innerWidth - width - edge);
  const top = Math.min(Math.max(edge + 72, rect.top + rect.height / 2 - height / 2), innerHeight - height - edge);
  peekEl.style.left = `${left}px`;
  peekEl.style.top = `${Math.max(edge, top)}px`;
}

function showPeek(row) {
  const id = row.dataset.action.split(':')[1];
  if (cases[id]?.shop !== state.store || $('#drawer').open) return;
  peekRow?.classList.remove('peek-active');
  for (const card of document.querySelectorAll('.card.peek-focus')) card.classList.remove('peek-focus');
  peekRow = row;
  const cardEl = row.closest('.card');
  const card = (cardEl || row).getBoundingClientRect();
  peekEl.innerHTML = peekHtml(getCase(id));
  peekEl.classList.add('on');
  placePeek(row, card);
  row.classList.add('peek-active');
  cardEl?.classList.add('peek-focus');
  // Một lớp phủ duy nhất có khoét lỗ quanh thẻ đang xem: chỉ làm mờ nền một lần, không đụng tới từng thẻ.
  veilEl.style.clipPath = `path(evenodd, 'M0 0H${innerWidth}V${innerHeight}H0Z ${roundedRect(card)}')`;
  veilEl.classList.add('on');
  document.body.classList.add('peek-on');
}

function hidePeek() {
  clearTimeout(peekShowTimer);
  peekEl.classList.remove('on');
  veilEl.classList.remove('on');
  document.body.classList.remove('peek-on');
  peekRow?.classList.remove('peek-active');
  for (const card of document.querySelectorAll('.card.peek-focus')) card.classList.remove('peek-focus');
  peekRow = null;
}

const peekTarget = target => target?.closest?.('.content [data-action^="case:"]');
document.addEventListener('pointerover', event => {
  if (!canHover.matches) return;
  if (peekEl.contains(event.target)) { clearTimeout(peekHideTimer); return; }
  const row = peekTarget(event.target);
  if (!row || row === peekRow) { if (row) clearTimeout(peekHideTimer); return; }
  clearTimeout(peekHideTimer);
  clearTimeout(peekShowTimer);
  peekShowTimer = setTimeout(() => requestAnimationFrame(() => showPeek(row)), peekRow ? 0 : 140);
});
document.addEventListener('pointerout', event => {
  if (!canHover.matches) return;
  const leaving = peekTarget(event.target) || (peekEl.contains(event.target) ? peekEl : null);
  if (!leaving || leaving.contains(event.relatedTarget) || peekEl.contains(event.relatedTarget) || peekTarget(event.relatedTarget) === leaving) return;
  clearTimeout(peekShowTimer);
  clearTimeout(peekHideTimer);
  peekHideTimer = setTimeout(hidePeek, 120);
});
document.addEventListener('keydown', event => { if (event.key === 'Escape') hidePeek(); });
document.addEventListener('click', event => { if (event.target.closest('[data-action]')) hidePeek(); }, true);
window.addEventListener('scroll', hidePeek, { passive: true });
window.addEventListener('hashchange', hidePeek);

// Bảng danh sách đơn của thẻ tiền: bật ngay cạnh thẻ đang rê chuột, dùng chung lớp mờ khoét lỗ với bảng xem nhanh.
const cashPopEl = document.createElement('div');
cashPopEl.id = 'cash-pop';
cashPopEl.className = 'cash-pop';
cashPopEl.setAttribute('role', 'region');
cashPopEl.setAttribute('aria-label', 'Danh sách đơn trong nhóm');
document.body.append(cashPopEl);
let cashTimer, cashActive = null;
function placeCash(rect) {
  const width = cashPopEl.offsetWidth, height = cashPopEl.offsetHeight, gap = 16, edge = 12;
  let left = rect.right + gap;
  let top = Math.min(Math.max(edge + 72, rect.top + rect.height / 2 - height / 2), innerHeight - height - edge);
  if (left + width > innerWidth - edge) left = rect.left - gap - width;
  if (left < edge) {
    left = Math.min(Math.max(edge, rect.left), innerWidth - width - edge);
    top = Math.min(rect.bottom + gap, innerHeight - height - edge);
  }
  cashPopEl.style.left = `${left}px`;
  cashPopEl.style.top = `${Math.max(edge, top)}px`;
}
function openCash(item) {
  clearTimeout(cashTimer);
  if (cashActive === item) return;
  hidePeek();
  cashActive?.classList.remove('is-open');
  cashActive = item;
  const id = item.dataset.cash;
  cashPopEl.className = `cash-pop ${id}`;
  cashPopEl.innerHTML = cashPanel(id, shop());
  const rect = item.getBoundingClientRect();
  placeCash(rect);
  cashPopEl.classList.add('on');
  item.classList.add('is-open');
  veilEl.style.clipPath = `path(evenodd, 'M0 0H${innerWidth}V${innerHeight}H0Z ${roundedRect(rect, 16)}')`;
  veilEl.classList.add('on');
}
function closeCash(delay = 220) {
  clearTimeout(cashTimer);
  cashTimer = setTimeout(() => {
    if (!cashActive) return;
    cashPopEl.classList.remove('on');
    veilEl.classList.remove('on');
    cashActive.classList.remove('is-open');
    cashActive = null;
  }, delay);
}
const inCash = node => node?.closest?.('.cash-item[data-cash], #cash-pop');
document.addEventListener('pointerover', event => {
  if (!canHover.matches) return;
  const item = event.target.closest?.('.cash-item[data-cash]');
  if (item) openCash(item);
  else if (inCash(event.target)) clearTimeout(cashTimer);
});
document.addEventListener('pointerout', event => {
  if (!canHover.matches || !inCash(event.target) || inCash(event.relatedTarget)) return;
  closeCash();
});
document.addEventListener('focusin', event => {
  const item = event.target.closest?.('.cash-item[data-cash]');
  if (item && canHover.matches) openCash(item);
  else if (inCash(event.target)) clearTimeout(cashTimer);
});
document.addEventListener('focusout', event => { if (inCash(event.target) && !inCash(event.relatedTarget)) closeCash(0); });
document.addEventListener('keydown', event => { if (event.key === 'Escape') closeCash(0); });
document.addEventListener('click', event => { if (event.target.closest('.cash-item[data-cash]')) closeCash(0); }, true);
window.addEventListener('scroll', () => closeCash(0), { passive: true });
window.addEventListener('hashchange', () => closeCash(0));

$('#drawer').addEventListener('close', () => {
  if ($('#drawer').open) return;
  if (state.dialog?.type === 'run') clearInterval(runTimer);
  state.progress = null;
  state.dialog = null;
  if (!initiator) return;
  const key = initiator.dataset.action;
  const fallback = key ? [...document.querySelectorAll('.shell [data-action]')].find(button => button.dataset.action === key) : null;
  const target = initiator.isConnected ? initiator : fallback || $('#content');
  target.focus({ preventScroll: true });
  initiator = null;
});

function route() {
  const view = location.hash.slice(1);
  if (view === 'content') return;
  setView(Object.hasOwn(nav, view) ? view : 'overview');
}

const plan = state.goals[state.store];
if (plan) state.scenario = { goal: plan.goal, share: plan.share };
window.addEventListener('hashchange', route);
route();
