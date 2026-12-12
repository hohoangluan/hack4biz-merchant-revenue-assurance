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
  sliders: '<path d="M4 7h9M19 7h1M4 17h1M11 17h9"/><circle cx="16" cy="7" r="2.4"/><circle cx="8" cy="17" r="2.4"/>',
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
  'VD-04': { shop: 'MCH-018', title: 'Phí cổng chưa phản ánh trong sổ', party: 'Sổ kế toán', type: 'books', icon: 'book', amount: null, orders: [['ORD-00017', 'Dầu ăn 1 lít', 'Ví MoMo', 89000], ['ORD-00148', 'Mì gói thùng mini', 'Ví MoMo', 91000], ['ORD-00215', 'Snack hỗn hợp, Trứng gà ta hộp 10', 'Thẻ OnePay', 371000], ['ORD-00249', 'Cá phi lê đông lạnh', 'COD J&T', 74000], ['ORD-00276', 'Mì gói thùng mini', 'COD GHN', 67000], ['ORD-00307', 'Rau củ combo ngày, Snack hỗn hợp', 'Ví ZaloPay', 114000]], stage: 'awaiting', approval: 2, evidence: 'record', description: 'Có 6 đơn cần kiểm tra ghi nhận phí. Phương án liên quan đến sổ cần hai người duyệt độc lập.', choices: ['Lập hồ sơ để kế toán rà soát sổ'] },
  'DEMO-01': { shop: 'MCH-018', title: 'Khoản chuyển chưa gắn được với đơn', party: 'Sao kê ngân hàng', type: 'unknown', icon: 'search', amount: null, orders: [], stage: 'detected', approval: 1, evidence: 'none', description: 'Nội dung chuyển tiền trùng với nhiều đơn. Cần thêm chứng từ để xác định khoản chuyển.', gap: 'Nội dung chuyển tiền trùng với nhiều đơn nên chưa gắn được vào đơn nào.', need: 'bảng kê hoặc mã tham chiếu cho biết khoản chuyển thuộc đơn nào', choices: ['Chuẩn bị yêu cầu bổ sung chứng từ'] },
  'ORD-02186': { shop: 'MCH-018', title: 'Tiền GHTK còn trong hạn', party: 'GHTK', type: 'transit', icon: 'truck', amount: 120990, stage: 'watch', approval: 0, evidence: 'record', description: 'Tiền thu hộ vẫn trong hạn đến 03/12. Lịch theo dõi lại là 04/12.', trail: [['22/11', 'Đã giao và thu tiền', 'Số tiền thu hộ 134.000 ₫'], ['03/12', 'Hết hạn dự kiến', 'Khoản còn trong hạn tại mốc dữ liệu 02/12']] },
  'VD-03': { shop: 'MCH-018', title: 'VNPAY sắp quyết toán', party: 'VNPAY', type: 'transit', icon: 'card', amount: 232000, stage: 'watch', approval: 0, evidence: 'record', description: 'VNPAY dự kiến quyết toán vào ngày 03/12.' },
  'ORD-00373': { shop: 'MCH-011', title: 'Khách bị trừ tiền hai lần', party: 'VNPAY', type: 'refund', icon: 'refund', amount: 931000, stage: 'detected', approval: 2, evidence: 'record', description: 'Khách bị thu thêm 931.000 ₫. Cửa hàng giữ thực tế 922.807 ₫ sau phí. Hồ sơ hoàn tiền kèm rà soát sổ cần hai người duyệt.', trail: [['14/09', 'Lần thu thứ nhất', 'TXN-000362 · 931.000 ₫'], ['14/09', 'Lần thu thứ hai', 'TXN-000363 · 931.000 ₫'], ['15/09', 'Cả hai giao dịch đã về', 'STL-00203 · 1.845.614 ₫'], ['02/12', 'Chưa có chứng từ hoàn tiền', 'JNL-00373 · Đối chiếu sổ']], choices: ['Lập hồ sơ hoàn tiền và rà soát sổ'] },
  'VD-12': { shop: 'MCH-011', title: 'Shopee chưa trả tiền một đơn', party: 'Shopee', type: 'short', icon: 'wallet', amount: 753400, stage: 'proposed', approval: 1, evidence: 'record', description: 'Khoản tiền sàn đã quá hạn trong tình huống demo.', choices: ['Soạn hồ sơ tra soát Shopee', 'Yêu cầu bảng kê quyết toán'] },
  'VD-11': { shop: 'MCH-011', title: 'TikTok Shop phạt dù giao đúng hạn', party: 'TikTok Shop', type: 'short', icon: 'warning', amount: 410000, stage: 'monitoring', approval: 1, evidence: 'record', description: 'Hồ sơ đã bàn giao trong kịch bản demo. Theo dõi phản hồi và chứng từ kết quả.', choices: ['Tập hợp vận đơn và đề nghị rà soát khoản phạt'] },
  'VD-14': { shop: 'MCH-011', title: 'Hoa hồng sàn chưa ghi nhận trong sổ', party: 'Sổ kế toán', type: 'books', icon: 'book', amount: null, orders: [['ORD-00032', 'Áo khoác cardigan', 'TikTok Shop', 695000], ['ORD-00093', 'Áo linen tay ngắn, Áo khoác cardigan', 'TikTok Shop', 1217000], ['ORD-00325', 'Quần short kaki', 'TikTok Shop', 640000], ['ORD-00430', 'Áo linen tay ngắn, Quần short kaki', 'COD GHN', 1267000], ['ORD-00452', 'Túi vải canvas +2 món', 'COD GHN', 1662000], ['ORD-00480', 'Quần denim thẳng x2', 'Shopee', 1175000], ['ORD-00490', 'Túi vải canvas, Áo thun form rộng', 'Shopee', 874000], ['ORD-00493', 'Áo linen tay ngắn', 'Shopee', 751000], ['ORD-00650', 'Sơ mi oxford +2 món', 'TikTok Shop', 1817000]], stage: 'proposed', approval: 2, evidence: 'record', description: 'Có 9 đơn cần rà soát, tách biệt với trạng thái thu tiền.', choices: ['Soạn hồ sơ rà soát sổ'] },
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
const filters = { all: ['Tất cả', Object.keys(stages)], verify: ['Cần xác minh', ['detected', 'needs', 'unresolved']], approvals: ['Chờ duyệt', ['awaiting', 'approved']], follow: ['Theo dõi', ['handed', 'monitoring', 'watch']], done: ['Hoàn tất', ['resolved']] };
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
  focus: null, dialog: null, scenario: { goal: 'fees', share: 20, from: 0, target: null }, progress: null, degraded: false,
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
function commitCase(id, changes, message, actor) {
  state.cases[id] = { ...state.cases[id], ...changes };
  log(message, id, actor);
}
function updateCase(id, changes, message, actor) {
  commitCase(id, changes, message, actor);
  render();
  toast(message);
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
const cashRowsById = {};
function cashPanel(id, s) {
  const orders = cashOrders(id, s);
  orders.forEach(o => { cashRowsById[o.id] = o; });
  const list = orders.map(o => `<li data-order="${o.id}"${cases[o.id]?.shop === state.store ? ` class="has-case" data-action="case:${o.id}"` : ''}><span class="cash-pop-main"><b>${o.summary}</b><small>${[[o.date, o.time].filter(Boolean).join(' · '), o.method, o.id, o.note].filter(Boolean).map(part => `<span>${part}</span>`).join(' · ')}</small></span><span class="cash-pop-amount num">${money(o.amount)}</span></li>`).join('');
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

/* ===== Màn Xử lý: hai cột. Trái = vấn đề theo nhóm. Phải = cách xử lý và người duyệt của vấn đề hoặc nhóm đang rê tới. ===== */
const groupDefs = {
  partner: { cluster: true, title: 'Đối tác chưa trả đủ tiền', icon: 'wallet', tone: 'warn', plan: 'Soạn hồ sơ tra soát gửi từng đối tác. Finora đề xuất, bạn duyệt, rồi người phụ trách gửi đi.' },
  refund: { cluster: true, title: 'Tiền cần hoàn cho khách', icon: 'refund', tone: 'danger', plan: 'Lập hồ sơ hoàn tiền kèm rà soát sổ. Đây là tiền của khách nên làm trước các khoản khác.' },
  books: { cluster: true, title: 'Lệch sổ kế toán', icon: 'book', tone: 'neutral', plan: 'Tiền không thiếu. Lệch nằm ở sổ, nên cần kế toán rà soát ghi nhận và hai người duyệt độc lập.' },
  other: { cluster: true, title: 'Khoản cần đối chiếu', icon: 'search', tone: 'neutral', plan: 'Đối chiếu với chứng từ rồi mới chọn cách xử lý.' },
  follow: { cluster: false, title: 'Đang theo dõi', icon: 'clock', tone: 'info', plan: 'Chưa cần làm gì. Finora kiểm lại khi đến hạn hoặc khi có chứng từ kết quả.' },
};
const groupOrder = ['partner', 'refund', 'books', 'other', 'follow'];
const followStages = ['watch', 'handed', 'monitoring', 'resolved'];
const isUnresolved = c => c.evidence === 'none' || ['needs', 'unresolved'].includes(c.stage);
const groupOf = c => followStages.includes(c.stage) ? 'follow' : ({ short: 'partner', refund: 'refund', books: 'books' })[c.type] || 'other';
const groupCases = key => shopCases().filter(c => groupOf(c) === key);
const sumAmount = list => list.reduce((total, c) => total + (c.amount || 0), 0);
const focusKey = () => state.focus ? `${state.focus.kind}:${state.focus.id}` : '';
const focusClass = key => focusKey() === key ? ' is-focus' : '';
const phaseOf = c => ({ detected: 0, needs: 0, unresolved: 0, proposed: 1, rejected: 1, reopened: 1, awaiting: 1, approved: 2, handed: 2, monitoring: 3, resolved: 4 })[c.stage];
const phaseNames = ['Xác minh', 'Duyệt', 'Bàn giao', 'Kiểm chứng'];
const waitingForMe = c => c.stage === 'awaiting' && approvalRole(c) === state.role && !c.actors.includes(state.role);

const rvSub = c => c.orders ? `${c.party} · ${c.orders.length ? `${c.orders.length} đơn bị ảnh hưởng` : 'Chưa gắn với đơn nào'}` : `${c.party} · ${c.id}`;
const rvStage = c => isUnresolved(c) ? pill('Cần xác minh', 'warn') : c.stage === 'proposed' ? '' : stagePill(c);
function rvRow(c) {
  const key = `case:${c.id}`;
  return `<button type="button" class="rv-row${focusClass(key)}" data-focus="${key}" aria-pressed="${focusKey() === key}">${iconBox(c.icon, types[c.type][1])}<span class="rv-row-copy"><strong>${c.title}</strong><small>${rvSub(c)}</small></span>${rvStage(c)}${c.amount === null ? '' : `<span class="row-amount num">${caseAmount(c)}</span>`}${ic('chev')}</button>`;
}

function clusterRow(key, members) {
  const def = groupDefs[key], total = sumAmount(members), gKey = `group:${key}`;
  const waiting = members.some(waitingForMe);
  return `<button type="button" class="rv-row${focusClass(gKey)}" data-focus="${gKey}" aria-pressed="${focusKey() === gKey}">${iconBox(def.icon, def.tone)}<span class="rv-row-copy"><strong>${def.title}</strong><small>${members.length} đơn cùng vấn đề, xử lý chung</small></span>${waiting ? pill('Chờ bạn duyệt', 'warn') : ''}${total ? `<span class="row-amount num">${money(total)}</span>` : ''}${ic('chev')}</button>`;
}

function groupsHtml() {
  const query = state.query.trim().toLocaleLowerCase('vi');
  const visible = shopCases().filter(c => filters[state.filter][1].includes(c.stage) && `${c.title} ${c.id} ${c.party}`.toLocaleLowerCase('vi').includes(query));
  // Từ hai đơn trở lên cùng một vấn đề thì gom thành một dòng, các đơn hiện ở cột phải. Đơn lẻ hiện thẳng như một dòng.
  const rows = [];
  for (const key of groupOrder) {
    const members = visible.filter(c => groupOf(c) === key);
    if (!members.length) continue;
    if (groupDefs[key].cluster && groupCases(key).length >= 2) rows.push(clusterRow(key, members));
    else rows.push(...members.map(rvRow));
  }
  return rows.length ? `<section class="rv-card rv-group">${rows.join('')}</section>` : '<p class="rv-card empty">Không có vấn đề phù hợp với bộ lọc.</p>';
}

function kpiHtml() {
  const all = shopCases();
  const owed = all.filter(c => c.type === 'short' && priority(c) && !isUnresolved(c));
  const awaiting = all.filter(c => c.stage === 'awaiting');
  const mine = awaiting.filter(waitingForMe);
  const follow = all.filter(c => groupOf(c) === 'follow');
  const stuck = all.filter(isUnresolved);
  const tile = (label, value, sub, icon, tone, attrs = '') => `<${attrs ? 'button type="button"' : 'div'} class="rv-card rv-kpi ${tone}" ${attrs}><span class="rv-kpi-top"><small>${label}</small>${iconBox(icon, tone)}</span><strong class="num">${value}</strong><span class="sub">${sub}</span></${attrs ? 'button' : 'div'}>`;
  return tile('Tiền đang thiếu', money(sumAmount(owed)), `${owed.length} khoản đối tác chưa trả`, 'wallet', 'warn')
    + tile('Chờ duyệt', awaiting.length, mine.length ? `${mine.length} đến lượt bạn` : 'Chưa đến lượt bạn', 'shield', 'info')
    + tile('Đang theo dõi', follow.length, follow.length ? `${money(sumAmount(follow))} còn trong hạn` : 'Không có khoản nào', 'clock', 'good')
    + tile('Cần xác minh', stuck.length, stuck.length ? 'Cần bạn bổ sung chứng từ' : 'Mọi khoản đã có căn cứ', 'info', stuck.length ? 'warn' : 'neutral', stuck.length ? `data-focus="case:${stuck[0].id}"` : '');
}

function flowBlock(c) {
  const flow = flows[c.id];
  if (!flow) return '';
  const calm = c.stage === 'watch';
  return `<p class="peek-order">${flow[0]}</p><ol class="peek-trail">${flow[1].map(([label, status, note]) => `<li class="${status}"><span class="step-dot">${ic(stepIcon[status])}</span><span><b>${label}</b><small>${note}</small></span></li>`).join('')}</ol>
    <p class="peek-stuck ${calm ? 'calm' : ''}">${ic(calm ? 'check' : 'warning')}<span>${flow[2]}</span></p>`;
}

function planBlock(c) {
  const options = c.evidence === 'human' ? ['Yêu cầu đối tác cung cấp chứng từ'] : c.choices || [];
  if (!options.length) return `<section class="rv-sec"><h4>Cách xử lý</h4><p class="rv-note">${c.stage === 'watch' ? 'Chưa cần làm gì. Finora kiểm lại khi đến hạn.' : 'Chưa có phương án cho khoản này.'}</p></section>`;
  const verifying = ['detected', 'needs', 'unresolved'].includes(c.stage);
  if (c.stage === 'proposed') return `<section class="rv-sec"><h4>Chọn cách xử lý · Bản ${c.version}</h4><div class="rv-choices">${options.map((label, i) => `<label class="rv-choice${i === c.draft ? ' on' : ''}"><input type="radio" name="draft-${c.id}" data-draft="${c.id}" value="${i}" ${i === c.draft ? 'checked' : ''}><span>${label}</span></label>`).join('')}</div></section>`;
  if (verifying) return `<section class="rv-sec"><h4>Phương án dự kiến sau khi xác minh</h4><div class="rv-choices">${options.map(label => `<div class="rv-choice static"><span>${label}</span></div>`).join('')}</div></section>`;
  return `<section class="rv-sec"><h4>Phương án đã chọn · Bản ${c.version}</h4><div class="rv-choices"><div class="rv-choice static on"><span>${options[c.draft] || options[0]}</span></div></div></section>`;
}

function caseSide(c) {
  const [typeName, tone] = types[c.type];
  const phase = phaseOf(c);
  const stepper = phase === undefined ? '' : `<ol class="rv-steps" aria-label="Tiến độ xử lý">${phaseNames.map((name, i) => `<li class="${i < phase ? 'done' : i === phase ? 'now' : ''}">${name}</li>`).join('')}</ol>`;
  const approvers = c.approval
    ? `<section class="rv-sec"><h4>Người duyệt</h4>${caseApprovers(c)}${c.stage === 'awaiting' ? `<p class="small muted">Lượt tiếp theo: ${people[approvalRole(c)][0]} · ${people[approvalRole(c)][1]}.</p>` : ''}</section>`
    : '<section class="rv-sec"><h4>Người duyệt</h4><p class="rv-note">Không cần duyệt vì chưa có việc phải làm.</p></section>';
  const affected = !c.orders ? '' : c.orders.length
    ? `<section class="rv-sec"><h4>Đơn bị ảnh hưởng · ${c.orders.length}</h4><ul class="rv-orders">${c.orders.map(([id, title, method, value]) => `<li class="rv-order static">${iconBox('orders', 'neutral')}<span class="rv-row-copy"><strong>${title}</strong><small>${method} · ${id}</small></span><span class="row-amount num">${money(value)}</span></li>`).join('')}</ul></section>`
    : '<section class="rv-sec"><h4>Đơn bị ảnh hưởng</h4><p class="callout">Chưa gắn với đơn nào, nên chưa có đơn để xử lý. Cần xác minh khoản này thuộc đơn nào trước.</p></section>';
  const gap = isUnresolved(c) ? `<p class="callout rv-need"><b>Cần:</b> ${c.need || 'thêm chứng từ hoặc xác nhận của bạn'}</p>` : '';
  const stuck = flows[c.id] ? `<details class="rv-sec rv-trail"><summary>Đơn đang kẹt ở đâu</summary>${flowBlock(c)}</details>` : '';
  return `<div class="rv-side-body"><header class="rv-side-head">${iconBox(c.icon, tone)}<div><h2>${c.title}</h2><small>${c.party} · ${c.id}</small></div><button type="button" class="text-btn" data-action="focus-clear">Tổng quan</button></header>
    <div class="rv-amount ${tone}"><span>${typeName}</span><strong class="num">${caseAmount(c)}</strong></div>
    <div class="rv-meta">${rvStage(c)}${pill(...evidenceNames[c.evidence])}</div>
    <p class="rv-text">${c.description}</p>${gap}${affected}${stepper}${planBlock(c)}${approvers}${stuck}</div>
    <footer class="rv-side-foot">${caseControls(c)}</footer>`;
}

function groupSide(key) {
  const def = groupDefs[key];
  if (!def) return idleSide();
  const members = groupCases(key);
  const total = sumAmount(members);
  const submittable = members.filter(c => c.stage === 'proposed');
  const approvable = members.filter(waitingForMe);
  const bulk = (submittable.length ? btn(`Gửi ${submittable.length} phương án đi duyệt`, `group-submit:${key}`, 'shield', 'primary') : '') + (approvable.length ? btn(`Duyệt ${approvable.length} phương án`, `group-approve:${key}`, 'check', 'primary') : '');
  return `<div class="rv-side-body"><header class="rv-side-head">${iconBox(def.icon, def.tone)}<div><h2>${def.title}</h2><small>${members.length} vấn đề${total ? ` · ${money(total)}` : ''}</small></div><button type="button" class="text-btn" data-action="focus-clear">Tổng quan</button></header>
    <section class="rv-sec"><h4>Cách xử lý chung</h4><p class="rv-text">${def.plan}</p></section>
    <section class="rv-sec"><h4>Đơn trong cụm · ${members.length}</h4><div class="rv-orderlist">${members.map(c => `<button type="button" class="rv-order" data-action="case:${c.id}">${iconBox(c.icon, types[c.type][1])}<span class="rv-row-copy"><strong>${c.title}</strong><small>${c.party} · ${c.id}</small></span>${rvStage(c)}<span class="row-amount num">${caseAmount(c)}</span></button>`).join('')}</div></section>
    <section class="rv-sec"><h4>Tình trạng</h4>${[['Chưa gửi duyệt', members.filter(c => ['proposed', 'rejected', 'reopened'].includes(c.stage)).length], ['Chờ duyệt', members.filter(c => c.stage === 'awaiting').length], ['Cần xác minh', members.filter(c => ['detected', 'needs', 'unresolved'].includes(c.stage)).length], ['Đã bàn giao, đang theo dõi', members.filter(c => ['handed', 'monitoring'].includes(c.stage)).length]].filter(([, n]) => n).map(([label, n]) => `<div class="metric-line"><span>${label}</span><span class="count">${n}</span></div>`).join('') || '<p class="rv-note">Chưa có việc nào đang chạy.</p>'}</section></div>
    <footer class="rv-side-foot">${bulk || '<p class="rv-note">Chưa có phương án nào để gửi hoặc duyệt cùng lúc. Chọn từng vấn đề để xem việc cần làm.</p>'}</footer>`;
}

function idleSide() {
  const all = shopCases();
  const mine = all.filter(waitingForMe);
  const lines = [['Cần xác minh', all.filter(c => isUnresolved(c) || ['detected', 'needs', 'unresolved'].includes(c.stage)).length], ['Chưa gửi duyệt', all.filter(c => ['proposed', 'rejected', 'reopened'].includes(c.stage)).length], ['Đã gửi, chờ duyệt', all.filter(c => c.stage === 'awaiting').length], ['Đã bàn giao, đang theo dõi', all.filter(c => ['handed', 'monitoring'].includes(c.stage)).length]];
  return `<div class="rv-side-body"><div class="rv-idle">${iconBox('spark', 'info')}<h2>Cách xử lý đề xuất</h2><p>Rê chuột vào một vấn đề hoặc một nhóm để xem Finora đề xuất xử lý thế nào và ai cần duyệt.</p></div>
    <section class="rv-sec"><h4>Đến lượt ${people[state.role][0]} duyệt</h4>${mine.length ? mine.map(c => `<button type="button" class="rv-mini" data-focus="case:${c.id}"><span><strong>${c.title}</strong><small>${c.party} · ${c.id}</small></span><span class="rv-mini-meta"><b class="num">${caseAmount(c)}</b></span></button>`).join('') : '<p class="rv-note">Chưa có phương án nào chờ bạn duyệt.</p>'}</section>
    <section class="rv-sec"><h4>Tiến độ các vấn đề</h4>${lines.map(([label, n]) => `<div class="metric-line"><span>${label}</span><span class="count">${n}</span></div>`).join('')}</section></div>
    <footer class="rv-side-foot"><p class="rv-note">Finora chỉ đề xuất. Bạn duyệt trước khi thực hiện. Việc gửi hồ sơ và thu tiền diễn ra ngoài Finora.</p></footer>`;
}

function sideHtml() {
  const f = state.focus;
  if (f?.kind === 'case' && cases[f.id]?.shop === state.store) return caseSide(getCase(f.id));
  if (f?.kind === 'group') return groupSide(f.id);
  return idleSide();
}

function recovery() {
  const items = shopCases();
  const options = Object.entries(filters).map(([id, [label, includes]]) => `<button class="rv-opt" type="button" role="menuitemradio" aria-checked="${id === state.filter}" data-action="filter:${id}"><span>${label}</span><span class="rv-opt-n num">${items.filter(c => includes.includes(c.stage)).length}</span></button>`).join('');
  return head('Xử lý chênh lệch', 'Rê chuột vào một vấn đề để xem cách xử lý và người duyệt.', btn('Nhật ký xử lý', 'panel:audit', 'audit')) + `<div class="rv">
    <div class="rv-kpis">${kpiHtml()}</div>
    <div class="rv-layout">
      <div class="rv-main">
        <div class="rv-toolbar"><label class="rv-search">${ic('search')}<input type="search" id="case-query" placeholder="Tìm vấn đề hoặc mã đơn" aria-label="Tìm vấn đề hoặc mã đơn"></label>
          <div class="rv-filter"><button type="button" class="rv-filter-btn${state.filter === 'all' ? '' : ' active'}" data-action="filter-menu" aria-haspopup="menu" aria-expanded="false" aria-label="Lọc theo trạng thái: ${filters[state.filter][0]}">${ic('sliders')}<b>${filters[state.filter][0]}</b>${ic('down')}</button><div class="rv-menu" role="menu" aria-label="Lọc theo trạng thái">${options}</div></div></div>
        <div class="rv-groups" id="rv-groups">${groupsHtml()}</div>
      </div>
      <aside class="card rv-card rv-side" id="rv-side" aria-label="Cách xử lý đề xuất" aria-live="polite">${sideHtml()}</aside>
    </div></div>`;
}


/* ===== Màn Tối ưu: kịch bản (trái, rộng) + khung chat chỉnh kịch bản (phải, hẹp) ===== */
const SHARE_CAP = 60;
const esc = text => String(text).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const feeColors = ['#E8531A', '#3A2F29', '#FFB98A', '#7A6C62', '#FF8A4C', '#DDD2C8'];
const goalNames = { fees: 'Giảm phí', speed: 'Nhận tiền sớm' };
const channelAliases = { 'Thu hộ COD': ['thu hộ cod', 'cod'], 'TikTok Shop': ['tiktok'], 'Shopee': ['shopee'], 'Thẻ': ['thẻ'], 'Ví điện tử': ['ví điện tử', 'momo', 'zalopay'], 'QR cổng': ['qr'], 'Chuyển khoản': ['chuyển khoản'], 'Tiền mặt': ['tiền mặt'] };
const qrRow = () => shop().channels.find(row => row[0] === 'QR cổng');
const sourceIndexes = () => shop().channels.flatMap((row, i) => row[2] > 0 && row[0] !== 'QR cổng' ? [i] : []);
const feeRows = () => shop().channels.flatMap((row, i) => row[2] > 0 ? [{ row, i }] : []);

function scenarioModel({ goal, share, from = 0 }) {
  const [srcName, sales, fees, days] = shop().channels[from];
  const [, qrSales, qrFees, qrDays] = qrRow();
  const qrRate = qrFees / qrSales;
  const destination = goal === 'speed' ? { label: 'QR ưu tiên nhận sớm', rate: qrRate + .0015, time: Math.max(.5, qrDays / 2) } : { label: 'QR theo phí hiện tại', rate: qrRate, time: qrDays };
  const moved = Math.round(sales * share / 100);
  const currentFee = Math.round(moved * fees / sales);
  const projected = Math.round(moved * destination.rate);
  return { srcName, destination, moved, currentFee, projected, saving: currentFee - projected, days, time: share ? destination.time : days };
}
const scenarioResult = () => scenarioModel(state.scenario);
const savingAt = share => scenarioModel({ ...state.scenario, share }).saving;
const shareFor = target => { for (let n = 0; n <= SHARE_CAP; n += 5) if (savingAt(n) >= target) return n; return null; };
const shortMoney = v => v >= 1e6 ? `${fraction(Math.round(v / 1e5) / 10)} triệu` : `${Math.max(10, Math.round(v / 1e4) * 10)} nghìn`;

/* ---- Hình minh họa: tiền chuyển từ kênh cũ sang QR ---- */
function qrArt(x, y, size) {
  const n = 9, c = size / n;
  let seed = 11, out = '';
  const eye = (i, j) => (i < 3 && j < 3) || (i < 3 && j > 5) || (i > 5 && j < 3);
  const hole = (i, j) => (i === 1 && j === 1) || (i === 1 && j === 7) || (i === 7 && j === 1);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    seed = (seed * 48271) % 2147483647;
    const on = eye(i, j) ? !hole(i, j) : seed % 3 !== 0;
    if (on) out += `<rect x="${(x + j * c).toFixed(1)}" y="${(y + i * c).toFixed(1)}" width="${(c - 1.4).toFixed(1)}" height="${(c - 1.4).toFixed(1)}" rx="1.6"/>`;
  }
  return `<g fill="#1f1a17">${out}</g>`;
}
function heroArt() {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const route = 'M128 96 Q180 6 232 96';
  const coin = (begin, still) => `<g${still ? ` transform="translate(${still})"` : ''}><circle r="10" fill="#fff" stroke="#1f1a17" stroke-width="2.2"/><circle r="4" fill="#ff6a2b"/>${calm ? '' : `<animateMotion dur="3.6s" begin="${begin}s" repeatCount="indefinite" path="${route}" keyTimes="0;1" calcMode="linear"/>`}</g>`;
  return `<svg class="hero-svg" viewBox="0 38 360 174" aria-hidden="true" focusable="false">
    <g transform="translate(16 66)"><rect width="108" height="108" rx="24" fill="#fff" opacity=".94"/>
      <path d="M20 38h40v32H20zM60 48h16l12 12v10H60z" fill="#1f1a17"/><circle cx="34" cy="74" r="7" fill="#fff" stroke="#1f1a17" stroke-width="3.5"/><circle cx="74" cy="74" r="7" fill="#fff" stroke="#1f1a17" stroke-width="3.5"/>
</g><text x="70" y="198" text-anchor="middle" font-size="13" font-weight="700" fill="#1f1a17">Kênh hiện tại</text><text x="290" y="198" text-anchor="middle" font-size="13" font-weight="700" fill="#1f1a17">QR cổng</text>
    <g transform="translate(236 66)"><rect width="108" height="108" rx="24" fill="#1f1a17"/><rect x="12" y="12" width="84" height="84" rx="12" fill="#fff"/>${qrArt(19, 19, 70)}</g>
    <path d="${route}" fill="none" stroke="#1f1a17" stroke-width="2.6" stroke-dasharray="2 8" stroke-linecap="round"/>
    <path d="M222 84 L235 98 L218 102" fill="none" stroke="#1f1a17" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
    ${coin(0, calm && '150 48')}${coin(-1.2, calm && '180 41')}${coin(-2.4, calm && '212 60')}</svg>`;
}

/* ---- Thẻ biểu đồ ---- */
function feeCard(s) {
  const rows = feeRows();
  const track = key => rows.map(({ i }, k) => `<i class="seg" style="--c:${feeColors[k % feeColors.length]}" data-seg="${key}-${i}" title="${s.channels[i][0]}"></i>`).join('');
  const legend = rows.map(({ row, i }, k) => `<li style="--c:${feeColors[k % feeColors.length]}"><i aria-hidden="true"></i><span class="lg-name">${row[0]}</span><em class="lg-tag" data-tag="${i}" hidden></em><b class="num" data-bind="leg-${i}"></b></li>`).join('');
  return `<section class="card rv-card os-card" aria-labelledby="fee-title"><div class="panel-head"><div><h2 id="fee-title">Phí thu theo kênh</h2><small>Mỗi vạch là phí đã thu ở một kênh. Dải kẻ chéo là phần phí giảm được.</small></div>${pill('Mô phỏng', 'info')}</div>
    <div class="fee-bars"><div class="fee-row"><span class="fee-lab">Hiện tại</span><div class="fee-track" role="img" aria-label="Phí hiện tại theo kênh">${track('before')}</div><b class="num fee-sum" data-bind="feeBefore"></b></div>
      <div class="fee-row"><span class="fee-lab">Mô phỏng</span><div class="fee-track" role="img" aria-label="Phí theo kịch bản mô phỏng">${track('after')}<i class="seg ghost" data-seg="ghost" title="Phí giảm được"></i></div><b class="num fee-sum good-text" data-bind="feeAfter"></b></div></div>
    <ul class="fee-legend" aria-label="Phí trước và sau theo kênh">${legend}</ul>
    <details class="fee-table"><summary>Xem dạng bảng</summary><div class="channel-table"><table class="comparison"><thead><tr><th scope="col">Kênh</th><th scope="col">Giá trị giao dịch</th><th scope="col">Phí hiện tại</th><th scope="col">Phí mô phỏng</th></tr></thead><tbody id="fee-table-body"></tbody></table></div></details></section>`;
}
function columnsCard() {
  const cols = Array.from({ length: SHARE_CAP / 5 + 1 }, (_, k) => k * 5).map(n => `<button type="button" class="col" data-action="share:${n}" data-share="${n}" aria-pressed="false"><span class="plot"><span class="tip"></span><i class="bar"></i></span><span class="lbl" aria-hidden="true">${n % 10 === 0 ? `${n}%` : ''}</span></button>`).join('');
  return `<section class="card rv-card os-card" aria-labelledby="cols-title"><div class="panel-head"><div><h2 id="cols-title">Giảm được bao nhiêu nếu chuyển thêm?</h2><small>Bấm một cột để thử tỷ trọng đó. Trần ${SHARE_CAP}% để giữ lại kênh cũ.</small></div></div>
    <div class="cols-wrap"><div class="cols" role="group" aria-label="Phí giảm được theo tỷ trọng chuyển">${cols}<span class="target-line" hidden><b>Mục tiêu</b></span></div></div></section>`;
}
function gaugeCard() {
  return `<section class="card rv-card os-card" aria-labelledby="gauge-title"><div class="panel-head"><div><h2 id="gauge-title">Tiến tới mục tiêu</h2><small data-bind="gaugeNote"></small></div></div>
    <div class="gauge"><svg viewBox="0 0 200 106" aria-hidden="true"><path class="gauge-track" d="M18 98 A82 82 0 0 1 182 98" pathLength="100"/><path class="gauge-arc" d="M18 98 A82 82 0 0 1 182 98" pathLength="100"/></svg>
      <div class="gauge-read"><strong class="num" data-bind="gaugePct"></strong><span>đã đạt</span></div></div>
    <div class="gauge-legend"><span><i class="sw on"></i>Giảm được <b class="num" data-bind="gaugeAchieved"></b></span><span><i class="sw"></i>Mục tiêu <b class="num" data-bind="gaugeTarget"></b></span></div></section>`;
}
function timingCard() {
  return `<section class="card rv-card os-card" aria-labelledby="time-title"><div class="panel-head"><div><h2 id="time-title">Tiền về sau bao nhiêu ngày?</h2><small>Tính cho phần giao dịch được chuyển. Số ngày là giả định demo.</small></div><span class="delta-pill" data-bind="timeDelta"></span></div>
    <div class="lanes"><div class="lane"><span class="lane-lab">Hiện tại</span><div class="lane-track"><i class="lane-bar" data-lane="now"><b class="lane-dot"></b></i></div><span class="lane-end num" data-bind="laneNow"></span></div>
      <div class="lane"><span class="lane-lab">Mô phỏng</span><div class="lane-track"><i class="lane-bar new" data-lane="new"><b class="lane-dot"></b></i></div><span class="lane-end num" data-bind="laneNew"></span></div>
      <div class="lane-axis" id="time-axis" aria-hidden="true"></div></div>
    <p class="lane-note">Giá trị đang chờ: <b class="num" data-bind="moved"></b></p></section>`;
}
function planCard(s, plan) {
  const at = !plan ? 0 : { saved: 2, tracking: 3, evaluated: 4 }[plan.status];
  const steps = ['Mô phỏng', 'Lưu kế hoạch', 'Bạn triển khai', 'Đối chiếu'].map((label, k) => `<li class="${k < at ? 'done' : k === at ? 'now' : ''}">${label}</li>`).join('');
  return `<section class="card rv-card os-card" aria-labelledby="plan-title"><div class="panel-head"><div><h2 id="plan-title">Kế hoạch và theo dõi</h2><small>${plan ? `${goalNames[plan.goal]} · Chuyển ${plan.share}% · ${planStatus(plan)}` : 'Chưa có kế hoạch cho cửa hàng này.'}</small></div>${plan ? linkBtn('Xem kế hoạch', 'panel:plan') : ''}</div>
    <ol class="rv-steps" aria-label="Các bước của kế hoạch">${steps}</ol>
    <div class="drawer-box vp"><div class="inline">${iconBox('bank', 'info')}<div><h3>${s.provider}</h3><p class="muted small">Phương án so sánh · Cần báo giá và SLA</p></div></div>${linkBtn('Điều kiện áp dụng', 'panel:vpbank')}</div></section>`;
}

/* ---- Màn chính ---- */
function optimization() {
  const s = shop(), sc = state.scenario, plan = state.goals[state.store];
  if (!sourceIndexes().includes(sc.from)) sc.from = sourceIndexes()[0];
  const sourceChips = sourceIndexes().map(i => `<button type="button" class="opt-chip" data-action="from:${i}" aria-pressed="${i === sc.from}">${s.channels[i][0]}</button>`).join('');
  const goalChips = Object.entries(goalNames).map(([id, label]) => `<button type="button" class="opt-chip" data-action="goal:${id}" aria-pressed="${id === sc.goal}">${label}</button>`).join('');
  return `<div class="opt-split"><div class="opt-main" id="opt-sim">
    ${head('Tối ưu kênh thu tiền', 'Thử chuyển một phần giao dịch sang QR và xem phí, thời gian tiền về thay đổi ra sao.', btn('Quản lý đồng ý', 'panel:consent', 'shield'))}
    <section class="card opt-hero" aria-labelledby="hero-title"><div class="hero-copy">
        <div class="hero-top">${pill('Mô phỏng', 'info')}<span class="hero-goal" data-bind="goalLabel"></span></div>
        <h2 id="hero-title" data-bind="headline"></h2>
        <div class="hero-big"><small>Phí có thể giảm</small><strong class="num" data-bind="saving"></strong><span data-bind="savingNote"></span></div>
        <div class="hero-stats"><div><small>Giá trị chuyển</small><b class="num" data-bind="moved"></b></div><div><small>Tiền về</small><b data-bind="timeText"></b></div><div><small>Phí kênh chuyển đi</small><b class="num" data-bind="srcFee"></b></div></div>
      </div><div class="hero-art">${heroArt()}</div>
      <div class="hero-controls"><div class="ctl"><span class="ctl-lab" id="goal-lab">Mục tiêu</span><div class="chips" role="group" aria-labelledby="goal-lab">${goalChips}</div></div>
        <div class="ctl"><span class="ctl-lab" id="from-lab">Chuyển từ</span><div class="chips" role="group" aria-labelledby="from-lab">${sourceChips}</div></div>
        <div class="ctl ctl-range"><div class="range-head"><label for="share">Tỷ trọng chuyển sang QR cổng</label><output id="share-value" for="share">${sc.share}%</output></div><input type="range" id="share" min="0" max="${SHARE_CAP}" step="5" value="${sc.share}"><div class="range-end"><span>0%</span><span>${SHARE_CAP}%</span></div></div></div>
      <div class="hero-actions">${btn('Lưu kế hoạch', 'save-plan', 'check', 'primary')}${btn('Xem giả định', 'panel:assumptions', 'info')}</div></section>
    ${feeCard(s)}
    <div class="os-row a">${columnsCard()}${gaugeCard()}</div>
    <div class="os-row b">${timingCard()}${planCard(s, plan)}</div>
  </div>${chatPanel()}</div>`;
}

function paintSim() {
  const root = $('#opt-sim');
  if (!root) return;
  const sc = state.scenario, s = shop(), r = scenarioResult();
  const rows = feeRows();
  const total = rows.reduce((n, { row }) => n + row[2], 0);
  const afterFee = i => i === sc.from ? s.channels[i][2] - r.currentFee : s.channels[i][0] === 'QR cổng' ? s.channels[i][2] + r.projected : s.channels[i][2];
  const maxSaving = scenarioModel({ ...sc, share: SHARE_CAP }).saving;
  const targetValue = sc.target || maxSaving;
  const pct = targetValue > 0 ? Math.min(1, Math.max(0, r.saving / targetValue)) : 0;
  const srcFee = s.channels[sc.from][2];
  const gained = r.days - r.time;
  const text = {
    headline: sc.share ? `Chuyển ${sc.share}% giao dịch ${r.srcName} sang QR cổng` : `Chưa chuyển giao dịch nào khỏi ${r.srcName}`,
    goalLabel: goalNames[sc.goal], saving: money(r.saving),
    savingNote: sc.share ? `${fraction(r.saving / srcFee * 100, 1)}% phí đang trả ở ${r.srcName}` : 'Kéo thanh trượt hoặc nhờ trợ lý để thử kịch bản',
    moved: money(r.moved), timeText: sc.share ? `${r.days} → ${fraction(r.time)} ngày` : `${r.days} ngày`, srcFee: money(srcFee),
    feeBefore: money(total), feeAfter: money(total - r.saving),
    gaugePct: `${Math.round(pct * 100)}%`, gaugeAchieved: money(r.saving), gaugeTarget: money(targetValue),
    gaugeNote: sc.target ? 'Mục tiêu do bạn đặt qua trợ lý' : `Lấy mức giảm tối đa khi chuyển ${SHARE_CAP}% làm mốc`,
    timeDelta: !sc.share ? 'Chưa chuyển' : gained > 0 ? `Về sớm hơn ${fraction(gained)} ngày` : 'Không đổi',
    laneNow: `Ngày ${r.days}`, laneNew: `Ngày ${fraction(r.time)}`,
  };
  for (const [i] of rows.map(({ i }) => [i])) text[`leg-${i}`] = afterFee(i) === s.channels[i][2] ? money(s.channels[i][2]) : `${money(s.channels[i][2])} → ${money(afterFee(i))}`;
  for (const [key, value] of Object.entries(text)) for (const el of root.querySelectorAll(`[data-bind="${key}"]`)) el.textContent = value;
  for (const { i } of rows) {
    $(`[data-seg="before-${i}"]`, root).style.setProperty('--w', s.channels[i][2] / total * 100);
    $(`[data-seg="after-${i}"]`, root).style.setProperty('--w', afterFee(i) / total * 100);
    const tag = $(`[data-tag="${i}"]`, root), label = i === sc.from && sc.share ? 'chuyển đi' : s.channels[i][0] === 'QR cổng' && sc.share ? 'nhận' : '';
    tag.textContent = label; tag.hidden = !label;
  }
  $('[data-seg="ghost"]', root).style.setProperty('--w', r.saving / total * 100);
  for (const chip of root.querySelectorAll('.opt-chip')) {
    const [kind, key] = chip.dataset.action.split(':');
    chip.setAttribute('aria-pressed', String(kind === 'goal' ? key === sc.goal : Number(key) === sc.from));
  }
  const slider = $('#share', root);
  if (slider.valueAsNumber !== sc.share) slider.value = sc.share;
  $('#share-value', root).value = `${sc.share}%`;
  const cols = [...root.querySelectorAll('.col')], vals = cols.map(c => savingAt(Number(c.dataset.share))), top = Math.max(...vals, 1);
  cols.forEach((c, k) => {
    const n = Number(c.dataset.share);
    c.style.setProperty('--h', Math.max(3, vals[k] / top * 100));
    c.classList.toggle('on', n === sc.share);
    c.setAttribute('aria-pressed', String(n === sc.share));
    c.setAttribute('aria-label', `Chuyển ${n}%: giảm phí ${money(vals[k])}`);
    $('.tip', c).textContent = `${n}% · ${money(vals[k])}`;
  });
  const line = $('.target-line', root);
  line.hidden = !sc.target;
  if (sc.target) line.style.setProperty('--t', Math.min(100, sc.target / top * 100));
  $('.gauge-arc', root).style.strokeDasharray = `${pct * 100} 100`;
  const axisMax = Math.max(2, Math.ceil(r.days));
  $('[data-lane="now"]', root).style.setProperty('--w', r.days / axisMax * 100);
  $('[data-lane="new"]', root).style.setProperty('--w', r.time / axisMax * 100);
  $('#time-axis', root).innerHTML = Array.from({ length: axisMax + 1 }, (_, d) => `<span style="left:${d / axisMax * 100}%">${d}</span>`).join('');
  $('#fee-table-body', root).innerHTML = rows.map(({ row, i }) => `<tr><td>${row[0]}</td><td class="num">${money(row[1])}</td><td class="num">${money(row[2])}</td><td class="num">${money(afterFee(i))}</td></tr>`).join('');
  paintSuggestions();
}

/* ---- Khung chat chỉnh kịch bản ---- */
const chat = { log: [], busy: false, sugg: [] };
function chatPanel() {
  return `<aside class="card rv-card chat" aria-label="Chỉnh kịch bản cùng trợ lý"><header class="chat-head"><span class="chat-ava">${ic('spark')}</span><div><h2>Trợ lý kịch bản</h2><small>Bạn nói giả định, Finora tính lại số</small></div></header>
    <div class="chat-log" id="chat-log" role="log" aria-live="polite" aria-label="Cuộc trò chuyện"></div>
    <div class="chat-foot"><div class="chat-sugg" id="chat-sugg"></div><form class="chat-form" id="chat-form" autocomplete="off"><input id="chat-input" type="text" maxlength="200" placeholder="Ví dụ: chuyển 30%, nhận tiền sớm" aria-label="Nhập yêu cầu chỉnh kịch bản"><button type="submit" class="chat-send" aria-label="Gửi">${ic('arrow')}</button></form>
      <p class="chat-note">AI chỉ đổi giả định. Số do Finora tính. Không tự lưu hay gửi gì.</p></div></aside>`;
}
function chatIntro() {
  const r = scenarioResult();
  return { role: 'ai', html: `Mình đang mô phỏng chuyển <b>${state.scenario.share}%</b> giao dịch ${esc(r.srcName)} sang QR cổng, giảm được khoảng <b class="num">${money(r.saving)}</b> phí. Bạn muốn chỉnh gì?` };
}
function msgHtml(m, index, lastUndo) {
  if (m.role === 'user') return `<div class="msg user"><p>${esc(m.text)}</p></div>`;
  const rows = (m.rows || []).map(([label, from, to, result]) => `<div class="${result ? 'res' : ''}"><dt>${label}</dt><dd>${from === null ? '' : `<s>${from}</s> `}<b>${to}</b></dd></div>`).join('');
  const undo = m.undo && !m.undone && index === lastUndo ? `<button type="button" class="text-btn" data-action="chat-undo:${index}">${ic('reset')}Hoàn tác</button>` : m.undone ? '<small class="msg-undone">Đã hoàn tác</small>' : '';
  return `<div class="msg ai"><span class="msg-ava" aria-hidden="true">${ic('spark')}</span><div class="msg-body"><p>${m.html}</p>${rows ? `<dl class="chg">${rows}</dl>` : ''}${undo}</div></div>`;
}
function renderLog() {
  const log = $('#chat-log');
  if (!log) return;
  if (!chat.log.length) chat.log.push(chatIntro());
  const lastUndo = chat.log.map((m, i) => m.undo && !m.undone ? i : -1).filter(i => i >= 0).pop();
  log.innerHTML = chat.log.map((m, i) => msgHtml(m, i, lastUndo)).join('') + (chat.busy ? '<div class="msg ai typing" aria-label="Trợ lý đang trả lời"><span class="msg-ava" aria-hidden="true">' + ic('spark') + '</span><div class="msg-body"><span class="dots"><i></i><i></i><i></i></span></div></div>' : '');
  log.scrollTop = log.scrollHeight;
}
function paintSuggestions() {
  const box = $('#chat-sugg');
  if (!box) return;
  const sc = state.scenario, s = shop();
  const other = sourceIndexes().find(i => i !== sc.from);
  const maxSaving = scenarioModel({ ...sc, share: SHARE_CAP }).saving;
  const list = [];
  if (sc.share < SHARE_CAP) list.push(`Chuyển ${Math.min(SHARE_CAP, sc.share + 10)}%`);
  list.push(sc.goal === 'fees' ? 'Ưu tiên nhận tiền sớm' : 'Ưu tiên giảm phí');
  if (other !== undefined) list.push(`Lấy từ ${s.channels[other][0]}`);
  list.push(sc.target ? 'Bỏ mục tiêu' : `Tôi muốn giảm ${shortMoney(maxSaving * .6)} phí`);
  list.push('Vì sao giảm được phí?', 'Rủi ro là gì?');
  chat.sugg = list.slice(0, 5);
  box.innerHTML = chat.sugg.map((label, i) => `<button type="button" class="sugg" data-action="say:${i}">${esc(label)}</button>`).join('');
}

const num = text => parseFloat(String(text).replace(',', '.'));
function explainHtml() {
  const s = shop(), r = scenarioResult(), [, sales, fees] = s.channels[state.scenario.from], qrRate = qrRow()[2] / qrRow()[1];
  return `Phí ${esc(r.srcName)} đang là <b>${fraction(fees / sales * 100, 2)}%</b>, QR cổng là <b>${fraction(qrRate * 100, 2)}%</b>. Chuyển ${money(r.moved)} sang QR thì phí đổi từ ${money(r.currentFee)} xuống ${money(r.projected)}, chênh <b>${money(r.saving)}</b>. Tiền về từ ${r.days} xuống ${fraction(r.time)} ngày. Thời gian về và trần ${SHARE_CAP}% là giả định demo.`;
}
function riskHtml() {
  return `Ba giả định cần kiểm: khách chịu trả bằng QR nên doanh số giữ nguyên; tỷ lệ phí QR giữ như mẫu hiện tại; số ngày tiền về là giả định demo. Kịch bản luôn giữ lại ít nhất ${100 - SHARE_CAP}% giao dịch ở kênh cũ.`;
}

function answer(raw) {
  const t = raw.toLocaleLowerCase('vi'), sc = state.scenario, s = shop();
  const reply = (html, extra = {}) => ({ role: 'ai', html, ...extra });
  if (/hoàn tác|quay lại bản|undo/.test(t)) {
    const last = [...chat.log].reverse().find(m => m.undo && !m.undone);
    if (!last) return reply('Chưa có thay đổi nào để hoàn tác.');
    state.scenario = { ...last.undo };
    last.undone = true;
    paintSim();
    return reply(`Đã quay về kịch bản trước: chuyển <b>${state.scenario.share}%</b>, ${goalNames[state.scenario.goal].toLowerCase()}.`);
  }
  if (/vì sao|tại sao|giải thích|cách tính|sao lại/.test(t)) return reply(explainHtml());
  if (/rủi ro|giả định|an toàn|nguy cơ/.test(t)) return reply(riskHtml());
  if (/lưu kế hoạch|lưu lại|triển khai luôn|duyệt luôn|thực hiện luôn|gửi duyệt/.test(t)) return reply('Mình không tự lưu hay triển khai. Khi ưng kịch bản, bấm <b>Lưu kế hoạch</b> ở bên trái. Việc đổi kênh thu tiền bạn làm ngoài Finora.');

  const next = { ...sc }, notes = [];
  let matched = false;
  if (/đặt lại|mặc định|làm lại/.test(t)) { Object.assign(next, { goal: 'fees', share: 20, from: sourceIndexes()[0], target: null }); matched = true; }
  if (/bỏ mục tiêu|xóa mục tiêu/.test(t)) { next.target = null; matched = true; }
  const g = [...t.matchAll(/(sớm|nhanh|nhận tiền|tốc độ)|(giảm phí|rẻ hơn|chi phí|tiết kiệm|phí thấp)/g)].pop();
  if (g) { next.goal = g[1] ? 'speed' : 'fees'; matched = true; }

  const dest = t.match(/sang\s+([^,.]+)/);
  if (dest && !dest[1].includes('qr')) notes.push('Mô phỏng hiện chỉ dùng QR cổng làm kênh nhận, vì chỉ kênh này có đủ số liệu phí và thời gian.');
  const srcText = t.replace(/sang\s+[^,.]+/, '');
  s.channels.forEach((row, i) => {
    if (row[0] === 'QR cổng' || !(channelAliases[row[0]] || [row[0].toLowerCase()]).some(a => srcText.includes(a))) return;
    matched = true;
    if (row[2] > 0) next.from = i; else notes.push(`${row[0]} không mất phí, chuyển từ kênh này không giảm được chi phí.`);
  });

  const up = t.match(/(?:tăng|thêm|nhiều hơn)\s*(\d+(?:[.,]\d+)?)\s*(?:%|phần trăm)/);
  const down = t.match(/(?:bớt|ít hơn|hạ|giảm)\s*(\d+(?:[.,]\d+)?)\s*(?:%|phần trăm)/);
  const abs = t.match(/(\d+(?:[.,]\d+)?)\s*(?:%|phần trăm)/) || t.match(/(?:chuyển|đổi|dời)\s*(\d{1,2})(?![\d.,]*\s*(?:k|nghìn|ngàn|triệu|tr))/u);
  let share = up ? sc.share + num(up[1]) : down ? sc.share - num(down[1]) : abs ? num(abs[1]) : null;
  const unit = t.match(/(\d+(?:[.,]\d+)?)\s*(k|nghìn|ngàn|triệu|tr)(?!\p{L})/u), dotted = t.match(/(\d{1,3}(?:\.\d{3})+)(?!\d)/);
  const money$ = unit ? num(unit[1]) * (/^(k|nghìn|ngàn)$/.test(unit[2]) ? 1e3 : 1e6) : dotted ? Number(dotted[1].replaceAll('.', '')) : null;
  if (share !== null) {
    matched = true;
    const rounded = Math.min(SHARE_CAP, Math.max(0, Math.round(share / 5) * 5));
    if (share > SHARE_CAP) notes.push(`Trần là ${SHARE_CAP}% để giữ lại kênh cũ, nên mình đặt ${SHARE_CAP}%.`);
    else if (rounded !== share) notes.push('Mình làm tròn về bội số của 5% theo thanh trượt.');
    next.share = rounded;
  }
  if (money$ !== null) {
    matched = true;
    next.target = money$; next.goal = g && g[1] ? 'speed' : 'fees';
    const need = scenarioModel({ ...next, share: SHARE_CAP }).saving;
    if (share === null) {
      let hit = null;
      for (let n = 0; n <= SHARE_CAP; n += 5) if (scenarioModel({ ...next, share: n }).saving >= money$) { hit = n; break; }
      next.share = hit ?? SHARE_CAP;
      if (hit === null) notes.push(`Chuyển tối đa ${SHARE_CAP}% cũng chỉ giảm ${money(need)}, thiếu ${money(money$ - need)} so với mục tiêu.`);
      else notes.push(`Chuyển ${hit}% là mức nhỏ nhất đạt mục tiêu ${money(money$)}.`);
    }
  }
  if (next.goal === 'speed' && sc.goal !== 'speed') notes.push('Nhận sớm có thêm phụ phí 0,15 điểm % trên phần chuyển (giả định demo).');

  if (!matched) return reply('Mình chưa hiểu ý này. Bạn thử nói như: <i>“chuyển 30%”</i>, <i>“lấy từ Thẻ”</i>, <i>“ưu tiên nhận tiền sớm”</i> hoặc <i>“tôi muốn giảm 100 nghìn phí”</i>.');
  const keys = ['share', 'goal', 'from', 'target'];
  if (keys.every(k => next[k] === sc[k])) return reply(`Kịch bản đã đúng như vậy.${notes.length ? ` ${notes.map(esc).join(' ')}` : ''}`);

  const before = scenarioModel(sc), after = scenarioModel(next);
  const rows = [];
  if (next.share !== sc.share) rows.push(['Tỷ trọng chuyển', `${sc.share}%`, `${next.share}%`]);
  if (next.goal !== sc.goal) rows.push(['Mục tiêu', goalNames[sc.goal], goalNames[next.goal]]);
  if (next.from !== sc.from) rows.push(['Chuyển từ', s.channels[sc.from][0], s.channels[next.from][0]]);
  if (next.target !== sc.target) rows.push(['Mục tiêu giảm', sc.target ? money(sc.target) : 'Chưa đặt', next.target ? money(next.target) : 'Bỏ']);
  rows.push(['Phí có thể giảm', money(before.saving), money(after.saving), true], ['Tiền về', `${fraction(before.time)} ngày`, `${fraction(after.time)} ngày`, true]);
  state.scenario = next;
  paintSim();
  return reply(`Đã chỉnh kịch bản và tính lại.${notes.length ? ` ${notes.map(esc).join(' ')}` : ''}`, { rows, undo: { ...sc } });
}

function say(text) {
  const value = text.trim();
  if (!value || chat.busy) return;
  chat.log.push({ role: 'user', text: value });
  chat.busy = true;
  renderLog();
  setTimeout(() => {
    chat.busy = false;
    chat.log.push(answer(value));
    renderLog();
    $('#chat-input')?.focus({ preventScroll: true });
  }, 520);
}

function initOptimize() {
  paintSim();
  renderLog();
}

const views = { overview, recovery, optimize: optimization };
function render() {
  $('#content').innerHTML = `<div class="page">${views[state.view]()}</div>`;
  renderChrome();
  if (state.view === 'optimize') initOptimize();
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
    case 'role': return basicPanel('Danh tính demo', storeName(), `<div class="drawer-box"><h3>Chọn người đang thao tác</h3>${Object.entries(people).map(([id, [name, role, initials]]) => `<button type="button" class="row" data-action="role:${id}"><span class="avatar">${initials}</span><span class="row-copy"><strong>${name}</strong><small>${role}</small></span>${id === state.role ? pill('Đang dùng', 'info') : ic('chev')}</button>`).join('')}</div><div class="callout">Mỗi lượt duyệt trong bản mẫu được ghi theo danh tính được giao. Kế toán duyệt hồ sơ liên quan đến sổ trước, chủ cửa hàng duyệt tiếp.</div>`);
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
function openPanel(type, key = '', refresh = false) {
  const drawer = $('#drawer');
  const wasOpen = drawer.open;
  if (!wasOpen) initiator = document.activeElement;
  state.dialog = { type, key };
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
  case(id) {
    if (cases[id]?.shop !== state.store) return;
    state.focus = { kind: 'case', id };
    if (state.view === 'recovery') { closePanel(); render(); } else setView('recovery');
  },
  metric(id) { openPanel('metric', id); },
  channel(index) { if (shop().channels[index]) openPanel('channel', index); },
  role(id) {
    if (!people[id]) return;
    state.role = id;
    log(`Chuyển danh tính demo sang ${people[id][0]}`);
    renderChrome();
    closePanel();
    render();
  },
  filter(id) {
    if (!filters[id]) return;
    state.filter = id;
    render();
    $('.rv-filter-btn')?.focus();
  },
  goal(id) {
    if (!goalNames[id]) return;
    state.scenario.goal = id;
    paintSim();
  },
  from(index) {
    const i = Number(index);
    if (!sourceIndexes().includes(i)) return;
    state.scenario.from = i;
    paintSim();
  },
  share(value) {
    state.scenario.share = Math.min(SHARE_CAP, Math.max(0, Number(value) || 0));
    paintSim();
  },
  say(index) { if (chat.sugg[index]) say(chat.sugg[index]); },
  'chat-undo'(index) {
    const m = chat.log[index];
    if (!m?.undo || m.undone) return;
    state.scenario = { ...m.undo };
    m.undone = true;
    chat.log.push({ role: 'ai', html: `Đã quay về kịch bản trước: chuyển <b>${state.scenario.share}%</b>, ${goalNames[state.scenario.goal].toLowerCase()}.` });
    paintSim();
    renderLog();
  },
  'save-plan'() {
    if (!state.scenario.share) {
      toast('Chọn tỷ trọng lớn hơn 0% để lưu kế hoạch chuyển kênh.');
      return;
    }
    const { saving, currentFee } = scenarioResult();
    state.goals[state.store] = { ...state.scenario, saving, baselineFee: currentFee, status: 'saved' };
    log('Lưu kế hoạch tối ưu minh họa');
    chat.log.push({ role: 'ai', html: `Đã lưu kế hoạch: chuyển <b>${state.scenario.share}%</b>, ${goalNames[state.scenario.goal].toLowerCase()}. Đây là bản mô phỏng. Việc đổi kênh thu tiền bạn làm ngoài Finora.` });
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
  'focus-clear'() { setFocus(null); },
  'filter-menu'() {
    const box = $('.rv-filter');
    const open = !box.classList.contains('open');
    box.classList.toggle('open', open);
    $('.rv-filter-btn', box).setAttribute('aria-expanded', String(open));
  },
  'group-submit'(key) {
    const list = groupCases(key).filter(c => c.stage === 'proposed');
    for (const c of list) commitCase(c.id, { stage: 'awaiting', actors: [] }, `Gửi phương án bản ${c.version} đi duyệt`);
    render();
    toast(`Đã gửi ${list.length} phương án đi duyệt.`);
  },
  'group-approve'(key) {
    const list = groupCases(key).filter(waitingForMe);
    for (const c of list) {
      const actors = [...c.actors, state.role];
      commitCase(c.id, { stage: actors.length === c.approval ? 'approved' : 'awaiting', actors }, `Đã duyệt phương án bản ${c.version} (${actors.length}/${c.approval})`);
    }
    render();
    toast(`Đã duyệt ${list.length} phương án.`);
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
    $('#rv-groups').innerHTML = groupsHtml();
  }
  if (event.target.id === 'order-query') $('#order-rows').innerHTML = orderRows(event.target.value);
  if (event.target.id === 'share') {
    state.scenario.share = event.target.valueAsNumber;
    paintSim();
  }
});

document.addEventListener('submit', event => {
  if (event.target.id !== 'chat-form') return;
  event.preventDefault();
  const input = $('#chat-input');
  const value = input.value;
  input.value = '';
  say(value);
});

document.addEventListener('change', event => {
  const radio = event.target.dataset?.draft;
  if (radio) {
    const c = getCase(radio);
    if (c.shop !== state.store || c.stage !== 'proposed') return;
    state.cases[radio] = { ...state.cases[radio], draft: Number(event.target.value) };
    save();
    for (const label of event.target.closest('.rv-choices').children) label.classList.toggle('on', label.contains(event.target));
    return;
  }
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
  const trail = flows[c.id] ? `<section class="peek-sec"><h4>Trạng thái đơn</h4>${flowBlock(c)}</section>` : '';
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
  if (!cashActive) veilEl.classList.remove('on');
  document.body.classList.remove('peek-on');
  peekRow?.classList.remove('peek-active');
  for (const card of document.querySelectorAll('.card.peek-focus')) card.classList.remove('peek-focus');
  peekRow = null;
}

const peekTarget = target => { const el = target?.closest?.('.content [data-action^="case:"]'); return el && !el.closest('.rv-main, .rv-side-foot') ? el : null; };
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
const closeFilter = () => { const box = $('.rv-filter.open'); if (box) { box.classList.remove('open'); $('.rv-filter-btn', box).setAttribute('aria-expanded', 'false'); } };
document.addEventListener('click', event => { if (!event.target.closest('.rv-filter')) closeFilter(); });
document.addEventListener('keydown', event => { if (event.key === 'Escape') { hidePeek(); closeFilter(); } });
document.addEventListener('click', event => { if (event.target.closest('[data-action]')) hidePeek(); }, true);
window.addEventListener('scroll', hidePeek, { passive: true });
window.addEventListener('hashchange', hidePeek);

/* Màn Xử lý: rê chuột (hoặc focus, hoặc bấm) vào vấn đề / nhóm thì cột phải đổi theo. Rời chuột không đổi lại, để bấm được nút duyệt. */
function setFocus(kind, id) {
  state.focus = kind ? { kind, id } : null;
  const side = $('#rv-side');
  if (!side) return;
  side.innerHTML = sideHtml();
  const key = focusKey();
  for (const el of document.querySelectorAll('.rv-main [data-focus]')) {
    const on = el.dataset.focus === key;
    el.classList.toggle('is-focus', on);
    el.setAttribute('aria-pressed', String(on));
  }
}
const focusFrom = el => {
  const [kind, id] = el.dataset.focus.split(':');
  if (focusKey() !== el.dataset.focus) setFocus(kind, id);
};
let focusTimer;
document.addEventListener('pointerover', event => {
  const el = canHover.matches && event.target.closest?.('.rv-main [data-focus]');
  if (!el) return;
  clearTimeout(focusTimer);
  focusTimer = setTimeout(() => focusFrom(el), 90);
});
document.addEventListener('pointerout', event => { if (event.target.closest?.('.rv-main [data-focus]')) clearTimeout(focusTimer); });
document.addEventListener('focusin', event => { const el = event.target.closest?.('.rv-main [data-focus]'); if (el) focusFrom(el); });
document.addEventListener('click', event => {
  const el = event.target.closest?.('[data-focus]');
  if (!el) return;
  focusFrom(el);
  if (!matchMedia('(min-width: 1101px)').matches) $('#rv-side')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
});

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
    hideCashPeek();
    cashPopEl.classList.remove('on');
    veilEl.classList.remove('on');
    cashActive.classList.remove('is-open');
    cashActive = null;
  }, delay);
}
const inCash = node => node?.closest?.('.cash-item[data-cash], #cash-pop, #peek.on');

// Rê chuột vào một đơn có vấn đề trong bảng: bật bảng trạng thái đơn (cùng bảng xem nhanh) ngay cạnh bảng danh sách.
// Đơn bình thường không có gì để xem thêm nên không bật.
let cashPeekTimer;
function hideCashPeek() {
  clearTimeout(cashPeekTimer);
  if (!peekRow || !cashPopEl.contains(peekRow)) return;
  peekEl.classList.remove('on');
  peekRow.classList.remove('peek-active');
  peekRow = null;
}
// Bảng trạng thái cho đơn bình thường (không có vấn đề): các bước đều xong, không có nút xử lý.
const methodIcons = { 'Thu hộ COD': 'truck', 'Thẻ': 'card', 'QR cổng': 'card', 'Ví điện tử': 'wallet', 'Tiền mặt': 'wallet', 'Chuyển khoản': 'bank' };
const normalSteps = {
  'Thu hộ COD': ['Giao hàng và thu tiền', 'Đơn vị vận chuyển nộp lại tiền', 'Tiền về tài khoản'],
  'Tiền mặt': ['Thu tiền tại quầy', 'Kiểm đếm cuối ngày', 'Ghi vào sổ'],
  'Chuyển khoản': ['Khách chuyển khoản', 'Khớp nội dung với đơn', 'Tiền về tài khoản'],
};
function normalPeekHtml(o) {
  const steps = normalSteps[o.method] || ['Khách thanh toán', 'Cổng, sàn quyết toán cho cửa hàng', 'Tiền về tài khoản'];
  const notes = [`${o.date} · ${o.time} · ${o.method}`, 'Đã đối soát đủ, không chênh lệch', 'Đã khớp dữ liệu chốt 02/12'];
  const trail = steps.map((label, i) => `<li class="ok"><span class="step-dot">${ic(stepIcon.ok)}</span><span><b>${label}</b><small>${notes[i]}</small></span></li>`).join('');
  return `<div class="peek-head">${iconBox(methodIcons[o.method] || 'orders', 'good')}<div><strong>${o.summary}</strong><small>${o.method} · ${o.id}</small></div></div>
    <div class="peek-amount"><span>Đã nhận</span><strong class="num">${money(o.amount)}</strong></div>
    <section class="peek-sec"><h4>Tóm tắt</h4><p class="peek-text">Khách thanh toán ngày ${o.date} lúc ${o.time} qua ${o.method.toLowerCase()}. Tiền đã về tài khoản theo dữ liệu chốt.</p></section>
    <section class="peek-sec"><h4>Trạng thái đơn</h4><p class="peek-order">Đã thanh toán, tiền đã về đủ</p><ol class="peek-trail">${trail}</ol>
    <p class="peek-stuck calm">${ic('check')}<span>Không có vấn đề. Tiền đã về đủ.</span></p></section>`;
}
function showCashPeek(li) {
  const id = li.dataset.order;
  const isCase = cases[id]?.shop === state.store;
  if ((!isCase && !cashRowsById[id]) || $('#drawer').open) return;
  peekRow?.classList.remove('peek-active');
  peekRow = li;
  peekEl.innerHTML = isCase ? peekHtml(getCase(id)) : normalPeekHtml(cashRowsById[id]);
  peekEl.classList.add('on');
  li.classList.add('peek-active');
  const pop = cashPopEl.getBoundingClientRect(), row = li.getBoundingClientRect();
  const width = peekEl.offsetWidth, height = peekEl.offsetHeight, gap = 12, edge = 12;
  let left = pop.right + gap;
  if (left + width > innerWidth - edge) left = pop.left - gap - width;
  left = Math.max(edge, left);
  const top = Math.min(Math.max(edge + 72, row.top + row.height / 2 - height / 2), innerHeight - height - edge);
  peekEl.style.left = `${left}px`;
  peekEl.style.top = `${Math.max(edge, top)}px`;
}
const caseRow = node => node?.closest?.('#cash-pop li[data-order]');

document.addEventListener('pointerover', event => {
  if (!canHover.matches) return;
  const item = event.target.closest?.('.cash-item[data-cash]');
  if (item) { hideCashPeek(); openCash(item); return; }
  if (!inCash(event.target)) return;
  clearTimeout(cashTimer);
  const row = caseRow(event.target);
  if (row && row !== peekRow) { clearTimeout(cashPeekTimer); cashPeekTimer = setTimeout(() => showCashPeek(row), peekRow ? 0 : 120); }
  else if (!row && !event.target.closest('#peek')) { clearTimeout(cashPeekTimer); cashPeekTimer = setTimeout(hideCashPeek, 120); }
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
document.addEventListener('click', event => { if (event.target.closest('.cash-item[data-cash], #cash-pop [data-action], #peek [data-action]')) closeCash(0); }, true);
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
if (plan) state.scenario = { goal: plan.goal, share: plan.share, from: plan.from ?? 0, target: plan.target ?? null };
window.addEventListener('hashchange', route);
route();
