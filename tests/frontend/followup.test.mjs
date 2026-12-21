import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';

const day = '2026-12-02';
const base = { id: 'ORD-01', ordered_at: day, method_code: 'CARD', partner_name: 'Ví tiền', money_state: 'received',
  books_state: 'consistent', received_vnd: 85000, expected_net_vnd: 85000, refund_due_vnd: 0, bank_date: day };

async function screen(orders, workspace = {}, patch = {}) {
  const shop = {
    name: 'Cửa hàng', releaseId: 'rel', orderCount: orders.length,
    orderFacts: Object.fromEntries(orders.map(row => [row.id, row])), ...patch,
  };
  const state = { store: 'MCH-01' }, listeners = {}, results = {}, link = { click() { this.clicked = true; } };
  const exportButton = {}, hint = {}, bar = {
    querySelector: selector => selector === '.fu-hint' ? hint : exportButton, querySelectorAll: () => [],
    addEventListener(name, listener) { listeners[name] = listener; },
  };
  const page = {
    isConnected: true, querySelector: selector => selector === '.fu-controls' ? bar : results,
    querySelectorAll: () => [], addEventListener(name, listener) { listeners[name] = listener; },
  };
  const app = {
    lib: {}, views: {}, components: {}, config: {}, state: { store: { state, shop: () => shop } },
    accountantApi: { request: async path => {
      assert.equal(path, '/api/merchants/MCH-01/workspace?work=1');
      return { merchant_id: 'MCH-01', release_id: 'rel', as_of: day, queue: [], ...workspace };
    } },
  };
  const context = vm.createContext({
    window: { Finora: app, matchMedia: () => ({}) }, document: { createElement: () => link },
    URL: { createObjectURL(blob) { link.blob = blob; return 'blob:test'; }, revokeObjectURL() {} },
    Blob, setTimeout: fn => fn(),
  });
  for (const file of ['lib/format', 'lib/stores', 'components/ui', 'views/followup']) {
    const script = readFileSync(new URL('../../src/frontend/public/js/' + file + '.js', import.meta.url), 'utf8');
    vm.runInContext(script, context);
  }
  const view = app.views.followup;
  assert.match(view.render(), /<h1>Theo dõi<\/h1>/);
  await view.mount({ querySelector: () => page });
  const click = dataset => listeners.click({ target: { closest: () => ({ dataset }) } });
  return {
    state, page, results, link, exportButton, hint,
    tab: fuTab => click({ fuTab }), period: fuPeriod => click({ fuPeriod }),
    overdue: () => click({ fuOverdue: '' }), refunds: () => click({ fuRefunds: '' }),
    input: (fuField, value) => listeners.input({ target: { dataset: { fuField }, value } }),
    download: () => click({ fuExport: '' }),
  };
}

test('shows the assigned improvement and warns on a stale snapshot without extended tools', async () => {
  const task = { channel: 'WEB', method: 'CARD', partner: '<Pay>', batch_ids: ['STL-00421'],
    amount_vnd: 35000, action: 'Đối chiếu <phí>' };
  const { page } = await screen([base], { work: { improvements: [
    { task, author_name: 'Hà', due: '2026-12-01', stale: true },
  ] } });
  assert.match(page.innerHTML, /Hà · WEB · CARD · &lt;Pay&gt; · STL-00421/);
  assert.match(page.innerHTML, /Quá hạn 01\/12/);
  assert.match(page.innerHTML, /Đối chiếu &lt;phí&gt; 35\.000 ₫/);
  assert.match(page.innerHTML, /Xác nhận lại với chủ/);
  assert.doesNotMatch((await screen([base])).page.innerHTML, /data-dw-improvements/);
});

test('refuses mixed releases, dates, merchants, incomplete order lists and nested cross-merchant cases', async () => {
  for (const workspace of [
    { release_id: 'other' }, { merchant_id: 'MCH-02' }, { as_of: '2026-02-29' },
    { queue: [{ case_key: 'A', merchant_id: 'other' }] }, { closed: [{ case_key: 'B', release_id: 'past' }] },
  ]) {
    const { page, results } = await screen([base], workspace);
    assert.match(page.innerHTML, /chưa cùng kỳ chốt/);
    assert.equal(results.innerHTML, undefined);
  }
  const { page } = await screen([base], {}, { orderCount: 2 });
  assert.match(page.innerHTML, /Thiếu dữ liệu/);
});

test('payment windows use the release day, grace and rescan dates independently of case deadlines', async () => {
  const transit = { ...base, money_state: 'in_transit', transit_vnd: 74000, due_date: '2026-12-01', due_with_grace: day,
    recheck_on: '2026-12-03', case_key: 'A', received_vnd: null };
  const late = { ...base, id: 'ORD-02', money_state: 'short', primary_code: 'COD_NOT_REMITTED',
    amount_at_stake_vnd: 80000, due_with_grace: '2026-11-01', case_key: 'B' };
  const fee = { ...late, id: 'ORD-03', primary_code: 'FEE_OVERCHARGE', case_key: 'C' };
  const far = { ...transit, id: 'ORD-04', case_key: null, due_date: '2026-12-10', due_with_grace: null, recheck_on: null };
  const view = await screen([transit, late, fee, far], { queue: [
    { case_key: 'A', money_state: 'in_transit', status: 'watching' },
    { case_key: 'B', status: 'open', deadline: '2026-12-01', title: 'Nhắc việc B' },
    { case_key: 'C', status: 'awaiting_approval', deadline: day, title: 'Kiểm tra <phí>' },
  ] });
  const { results } = view;
  assert.match(results.innerHTML, /Trong ân hạn/);
  assert.match(results.innerHTML, /80\.000 ₫/);
  assert.match(results.innerHTML, /Kiểm tra &lt;phí&gt;/);
  view.period('today');
  assert.match(results.innerHTML, /74\.000 ₫/);
  assert.match(results.innerHTML, /order-info:ORD-01/);
  assert.match(results.innerHTML, /case:C/);
  assert.doesNotMatch(results.innerHTML, /ORD-02|ORD-04/);
  view.period('week');
  assert.equal(view.hint.textContent, 'Từ 03/12/2026 đến 09/12/2026');
  assert.match(results.innerHTML, /Kiểm tra lại 03\/12/);
  assert.doesNotMatch(results.innerHTML, /case:C|ORD-04/);
  view.period('late');
  assert.match(results.innerHTML, /case:B/);
  assert.doesNotMatch(results.innerHTML, /ORD-01|ORD-03|ORD-04/);
});

test('late payouts and case deadlines remain reachable outside a date filter without inflating selected totals', async () => {
  const view = await screen([
    { ...base, ordered_at: '2026-10-10', money_state: 'short', primary_code: 'COD_NOT_REMITTED', case_key: 'A',
      due_with_grace: '2026-10-16', amount_at_stake_vnd: 150000 },
    { ...base, id: 'ORD-02', money_state: 'in_transit', transit_vnd: 34000, due_date: '2026-12-03' },
  ], { queue: [{ case_key: 'A', deadline: '2026-11-10', status: 'open', primary_code: 'COD_NOT_REMITTED' }] });
  view.period('week');
  const { results } = view;
  assert.match(results.innerHTML, /1 khoản quá hạn chuyển tiền \(150\.000 ₫\) và 1 hồ sơ quá hạn đối chiếu/);
  assert.match(results.innerHTML, /34\.000 ₫/);
  assert.doesNotMatch(results.innerHTML, /ORD-01|184\.000 ₫/);
  view.overdue();
  assert.match(results.innerHTML, /case:A/);
  assert.match(results.innerHTML, /16\/10\/2026/);
  assert.doesNotMatch(results.innerHTML, /data-fu-overdue|ORD-02/);
  view.tab('shift');
  assert.match(results.innerHTML, /data-fu-overdue/);
  view.download();
  assert.doesNotMatch(await view.link.blob.text(), /ORD-01/);
});

test('pending balance is part of remaining customer money, independent of visible receipt details', async () => {
  const balance = { status: 'pending', pending_vnd: 40000, settled_vnd: 30000, remaining_vnd: 70000, max_new_request_vnd: 0 };
  const view = await screen([
    { ...base, case_key: 'A', refund_due_vnd: 70000, refunds: [] },
    { ...base, id: 'ORD-02', ordered_at: '2026-10-11', refund_due_vnd: 20000, refunds: [] },
  ], { queue: [{ case_key: 'A', customer_money: true, refund_balance: balance, status: 'open' }] });
  view.tab('refund');
  view.input('group', 'pending');
  const { results } = view;
  assert.match(results.innerHTML, /Còn phải hoàn khách<\/small><strong>70\.000 ₫/);
  assert.match(results.innerHTML, /Trong đó đang chờ 40\.000 ₫/);
  assert.match(results.innerHTML, /Đã hoàn theo chứng từ<\/small><strong>30\.000 ₫/);
  assert.match(results.innerHTML, /Không tạo thêm lệnh hoàn/);
  assert.doesNotMatch(results.innerHTML, /ORD-02/);
  view.input('group', 'due');
  assert.doesNotMatch(results.innerHTML, /ORD-01/);
  view.tab('shift');
  assert.match(results.innerHTML, /data-fu-refunds/);
  view.download();
  const csv = await view.link.blob.text();
  assert.match(csv, /70000,40000,/);
  assert.match(csv, /Chờ kết quả hoàn/);
  assert.doesNotMatch(csv, /ORD-02/);
  view.refunds();
  assert.match(results.innerHTML, /ORD-01/);
  assert.match(results.innerHTML, /ORD-02/);
});

test('conflicting batch metadata and repeated lines cannot report a match or imply a zero gap', async () => {
  const segment = { id: 'STL-07', net_vnd: 85000, bank_amount_vnd: 85000, bank_date: day,
    lines: [{ id: 'SL-01', type: 'sale', amount_vnd: 85000 }] };
  const view = await screen([
    { ...base, settlements: [segment] },
    { ...base, id: 'ORD-02', settlements: [{ ...segment, bank_amount_vnd: 90000 }] },
  ]);
  view.tab('batch');
  assert.match(view.results.innerHTML, /Trùng hoặc sai dữ liệu/);
  assert.match(view.results.innerHTML, /Tổng 1 dòng bảng kê/);
  assert.match(view.results.innerHTML, /Chênh lệch<\/small><strong>Chưa rõ/);
  assert.doesNotMatch(view.results.innerHTML, /Khớp lô/);
});

test('a stale page cannot export orders for the previous merchant', async () => {
  const view = await screen([base]);
  view.tab('shift');
  assert.equal(view.exportButton.disabled, false);
  view.state.store = 'MCH-02';
  view.download();
  assert.equal(view.link.clicked, undefined);
});

test('completed, pending and repeated refunds do not create another refund or reduce release obligations twice', async () => {
  const done = { id: 'REF-01', status: 'completed', at: day, amount_vnd: 30000 };
  const view = await screen([
    { ...base, refunds: [done], refund_due_vnd: 70000, case_key: 'A' },
    { ...base, id: 'ORD-02', refunds: [{ ...done, status: 'processing' }] },
    { ...base, id: 'ORD-03', refunds: [done, done] },
    { ...base, id: 'ORD-04', refunds: [{ ...done, id: 'REF-04' }] },
  ], { closed: [{ case_key: 'A', status: 'resolved' }] });
  view.tab('refund');
  assert.match(view.results.innerHTML, /Đã đóng/);
  assert.match(view.results.innerHTML, /70\.000 ₫/);
  assert.match(view.results.innerHTML, /Kiểm tra phần còn lại/);
  assert.match(view.results.innerHTML, /Không tạo thêm/);
  assert.match(view.results.innerHTML, /trùng mã hoàn/);
  view.input('group', 'done');
  assert.match(view.results.innerHTML, /REF-04/);
  assert.doesNotMatch(view.results.innerHTML, /REF-01/);
  view.input('query', 'vi tien');
  assert.match(view.results.innerHTML, /ORD-04/);
});

test('settlement totals count once, preserve signed fees and distinguish order issues from a balanced batch', async () => {
  const batch = { id: 'STL-01', bank_id: 'BNK-01', bank_date: day, bank_amount_vnd: 184000, net_vnd: 184000 };
  const row = (id, amount, extra = {}) => ({ ...base, id, settlements: [{ ...batch, ...extra,
    lines: [{ id: 'sale-' + id, type: 'sale', amount_vnd: amount }, { id: 'fee-' + id, type: 'commission', amount_vnd: -8000 }] }] });
  const view = await screen([
    row('ORD-01', 120000), { ...row('ORD-02', 80000), money_state: 'excess' },
    row('ORD-03', 11000, { id: 'STL-02', bank_amount_vnd: null }),
    row('ORD-04', 192000, { id: 'STL-03', bank_amount_vnd: 164000 }),
  ]);
  view.tab('batch');
  assert.match(view.results.innerHTML, /Chưa đủ số liệu/);
  assert.match(view.results.innerHTML, /-20\.000 ₫/);
  view.input('query', 'ORD-02');
  assert.equal((view.results.innerHTML.match(/<details /g) || []).length, 1);
  assert.match(view.results.innerHTML, /order-info:ORD-01/);
  assert.match(view.results.innerHTML, /Khớp lô/);
  assert.match(view.results.innerHTML, /1 đơn cần xem/);
  assert.match(view.results.innerHTML, /Tổng 4 dòng bảng kê/);
  assert.match(view.results.innerHTML, /184\.000 ₫/);
  assert.match(view.results.innerHTML, /-8\.000 ₫/);
  assert.doesNotMatch(view.results.innerHTML, /368\.000 ₫/);
});

test('handoff separates banking and cash, exports only selected rows and neutralizes spreadsheet formulas', async () => {
  const view = await screen([
    { ...base, id: 'ORD-01', method_code: 'CASH', bank_date: null, received_vnd: 93000 },
    { ...base, id: 'ORD-02', ordered_at: '2026-10-01', books_state: 'mismatch', books_gap_vnd: -2000, partner_name: '  @SUM(1)' },
    { ...base, id: 'ORD-03', money_state: 'in_transit', bank_date: null, received_vnd: null },
    { ...base, id: 'ORD-04' },
  ]);
  view.tab('shift');
  assert.match(view.results.innerHTML, /93\.000 ₫/);
  assert.doesNotMatch(view.results.innerHTML, /ORD-02/);
  view.input('basis', 'bank_date');
  assert.match(view.results.innerHTML, /170\.000 ₫/);
  assert.doesNotMatch(view.results.innerHTML, /ORD-01|ORD-03/);
  view.input('group', 'review');
  view.input('memo', '\t=SUM(1),"note"');
  view.download();
  assert.equal(view.link.clicked, true);
  const csv = await view.link.blob.text();
  assert.match(csv, /Ngày ghi có/);
  assert.match(csv, /ORD-02/);
  assert.match(csv, /,-2000,/);
  assert.doesNotMatch(csv, /ORD-01|ORD-03|ORD-04/);
  assert.ok(csv.includes("\"'  @SUM(1)\""));
  assert.doesNotMatch(csv, /note|Ghi chú bàn giao/);
  view.input('start', '2026-12-03');
  assert.equal(view.exportButton.disabled, true);
  assert.match(view.results.innerHTML, /khoảng ngày hợp lệ/);
});
