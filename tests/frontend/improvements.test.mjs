import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';
import * as boards from '../../src/frontend/public/js/components/recommendation-board.js';

function load() {
  const ctx = vm.createContext({ window: { matchMedia: () => ({ matches: false }) } });
  for (const name of ['core/namespace', 'core/config', 'lib/format', 'lib/scenario', 'components/ui', 'views/improvements']) {
    const file = new URL(`../../src/frontend/public/js/${name}.js`, import.meta.url);
    vm.runInContext(readFileSync(file, 'utf8'), ctx, { filename: file.pathname });
  }
  ctx.window.Finora.components.boards = boards;
  return ctx.window.Finora;
}

const { summarize, simulate, repeats, period, canRecord, draft } = load().views.improvements;
const day = '2026-12-02';
const approved = {
  current_title:'Hiện trạng của agent', current:'Nhóm đã đối chiếu', current_effect:'Ảnh hưởng hiện tại',
  comparison:'So sánh với hiện tại.', tradeoff:'Phần cần đánh đổi.',
};

test('an empty channel list points to COD reconciliation without inventing advice', () => {
  const html = load().views.improvements.channels({ merchant_id: 'S', recommendations: [] }, 'r');
  assert.match(html, /data-ip="show-cod"/);
  assert.doesNotMatch(html, /Đề xuất AI/);
});

test('channel proposals show evidence and advice for the current shop and release only', () => {
  const { channels } = load().views.improvements;
  const row = {
    merchant_id: 'store', release_id: 'r1', channel: 'WEB', source: 'rules', rule_version: 'v1', decision: 'process_change',
    questions_for_owner: ['Báo giá <mới>?'], rationale: 'Chưa kiểm tra lý do',
    approved_rationale:'Ghép theo <mã giao dịch>',
    process_trial:{method:'CARD',partner:'ONEPAY',code:'SHIPPING_OMITTED',recommended:true},
    verified_plan:{...approved, method:'CARD',partner:'ONEPAY',channel:'WEB',code:'SHIPPING_OMITTED',
      title:'Tên từ agent',owner:'Chi tiết cho chủ',accountant:'Đối chiếu sao kê.',impact:'Lợi ích đã duyệt',measure:'Cách đo đã duyệt'},
    focus_segment: { method: 'CARD', partner: 'ONEPAY' },
    metrics: { exception_rate: { numerator: 3, denominator: 8 }, open_excess_vnd: { value: 70000 } }
  };
  const html = channels({ merchant_id: 'store', recommendations: [
    row, { ...row, source: 'ai', channel: 'SFOOD' },
    { ...row, release_id: 'r0' }, { ...row, merchant_id: 'other' }, { ...row, freshness: 'needs_recheck' }
  ] }, 'r1');
  assert.equal(html.match(/<article/g).length, 2);
  assert.equal(html.match(/Ghép theo &lt;mã giao dịch&gt;/g).length, 1);
  assert.equal(html.match(/data-verified-plan/g).length, 1);
  assert.doesNotMatch(html, /Chưa kiểm tra lý do|Đề xuất AI|<mới>/);
  assert.match(html, /Trao đổi với chủ cửa hàng<\/h3><ul class="ai-list"><li>Báo giá &lt;mới&gt;\?/);
  for (const info of ['Thẻ · ONEPAY', '3/8 đơn', 'Đề xuất theo quy tắc', 'Chưa có đề xuất', 'Thu thừa sau phí', 'ShopeeFood',
      'Đối chiếu sao kê.', 'Lợi ích đã duyệt', 'Cách đo đã duyệt','Chi tiết cho chủ'])
    assert.ok(html.includes(info), info);
  assert.doesNotMatch(html, /<mã giao dịch>/);
  const missing = channels({merchant_id:'store', recommendations:[{...row, verified_plan:null}]}, 'r1');
  assert.doesNotMatch(missing, /data-verified-plan|Đề xuất (AI|theo quy tắc)|Ghép theo/);
});

function fixture() {
  const orderFacts = {};
  // Sample order values and channel amounts at the 02/12 cutoff.
  const payments = [436000, 766000, 134000, 74000, 67000, 105000, 62000, 213000, 262000, 255000];
  payments.forEach((payable, i) => {
    const id = 'ORD-' + i;
    const fee = 11000 + Math.round(payable * 0.015);
    const net = payable - fee;
    orderFacts[id] = {
      id, method_code: 'COD', payable, fixed_fee_vnd: 11000, carrier_fee_vnd: fee,
      money_state: i < 2 ? 'short' : i === 2 ? 'in_transit' : 'received',
      primary_code: i < 2 ? 'COD_NOT_REMITTED' : i === 2 ? 'IN_TRANSIT' : 'NONE',
      expected_net_vnd: net, received_vnd: i < 3 ? 0 : net, amount_at_stake_vnd: i < 3 ? net : null,
      due_with_grace: i === 2 ? '2026-12-03' : '2026-11-30',
    };
  });
  orderFacts.other = { method_code: 'CARD', money_state: 'short' };
  return { name: 'Cửa hàng mẫu', orderFacts, channels: [['Thu hộ COD', 2374000, 145610, 7], ['QR cổng', 1477000, 12997, 1]] };
}

test('separates received, within grace and confirmed overdue COD using net amounts', () => {
  const model = summarize(fixture(), day);
  assert.equal(model.rows.length, 10);
  assert.equal(model.received, 945430);
  assert.equal(model.pending, 120990);
  assert.equal(model.late, 1161970);
  assert.equal(model.net, model.received + model.pending + model.late);
  assert.equal(model.overdue.length, 2);
  assert.equal(model.matured, 9);
  assert.equal(period(model).perOrder, 14561);
});

test('missing evidence, different shortfalls and the last grace day never create overdue COD', () => {
  const shop = fixture();
  shop.orderFacts['ORD-0'].primary_code = 'FEE_OVERCHARGE';
  shop.orderFacts['ORD-1'].due_with_grace = day;
  shop.orderFacts['ORD-3'].received_vnd = null;
  const model = summarize(shop, day);
  assert.equal(model.overdue.length, 0);
  assert.equal(model.unknown.length, 3);
  assert.equal(period(model), null);
});

test('QR costs stay conditional and allow both lower and higher total fees', () => {
  const model = summarize(fixture(), day);
  const result = simulate(model, 20, 'unknown');
  assert.equal(result.moved, 474800);
  assert.equal(result.currentFee, 29122);
  assert.equal(result.projected, 4178);
  assert.equal(result.waivedDelta, 24944);
  assert.equal(result.delta, null);
  assert.equal(simulate(model, 20, 'fixed').delta, 2944);
  assert.equal(simulate(model, 20, 'waived').delta, 24944);
  assert.equal(simulate(model, 20, 'custom', 17500).delta, -10056);
  assert.equal(simulate(model, 30, 'custom', 11000).retained, 33000);
  for (const price of [-1, 1.5, NaN, '', null]) assert.equal(simulate(model, 20, 'custom', price).delta, null);
  assert.equal(simulate(model, 0, 'fixed'), null);
});

test('requires observed QR fees, reconciled COD and known contract fees for the fixed-cost case', () => {
  const shop = fixture();
  shop.orderFacts['ORD-0'].fixed_fee_vnd = null;
  assert.equal(simulate(summarize(shop, day), 20, 'fixed').delta, null);
  shop.channels[0][2] += 1;
  assert.equal(simulate(summarize(shop, day), 20, 'waived'), null);
  shop.channels[0][2] -= 1;
  shop.channels[1] = ['QR cổng', 0, 0, 1, 88];
  assert.equal(simulate(summarize(shop, day), 20, 'waived'), null);
  assert.equal(simulate(summarize({}, day), 20, 'waived'), null);
});

test('repeated issues are scoped by party, open case, cause and customer-money flag', () => {
  const row = { case_key: 'A', primary_code: 'COD_NOT_REMITTED', partner: 'X', status: 'open' };
  const groups = repeats([row, row, { ...row, case_key: 'B' }, { ...row, case_key: 'C', partner: 'Y' },
    { ...row, case_key: 'D', status: 'resolved' }, { ...row, case_key: 'E', customer_money: true },
    { ...row, case_key: 'F', money_state: 'in_transit' }, { ...row, case_key: 'G', primary_code: 'OTHER' }]);
  assert.equal(groups.length, 1);
  assert.deepEqual(Array.from(groups[0], r => r.case_key), ['A', 'B']);
});

test('distinguishes no COD activity from incomplete order evidence', () => {
  assert.equal(summarize({}, day).noCOD, false);
  assert.equal(summarize({ orderCount: 0, orderFacts: {} }, day).noCOD, true);
  const partial = summarize({ ...fixture(), orderCount: 12 }, day);
  assert.equal(partial.qrReady, false);
  assert.equal(period(partial), null);
});

test('baseline accepts two strictly later cutoffs, without reusing one snapshot', () => {
  const base = period(summarize(fixture(), day));
  const next = { ...base, day: '2026-12-09' };
  const last = { ...base, day: '2026-12-16' };
  assert.equal(canRecord([], null), false);
  assert.ok(canRecord([], base));
  assert.equal(canRecord([base], base), false);
  assert.ok(canRecord([base], next));
  assert.ok(canRecord([base, next], last));
  assert.equal(canRecord([base, next], base), false);
  assert.equal(canRecord([base, next, last], { ...base, day: '2026-12-23' }), false);
});

test('draft includes evidence and assumptions, quotes separate from VPBank and no claimed approval', () => {
  const shop = fixture(), model = summarize(shop, day);
  const text = draft(shop, model, [], simulate(model, 20, 'unknown'), [period(model)]);
  assert.match(text, /Cửa hàng mẫu/);
  assert.match(text, /ORD-0/);
  assert.doesNotMatch(text, /ORD-2/);
  assert.match(text, /Chưa gửi/);
  assert.match(text, /Chưa thể chốt/);
  assert.match(text, /tổng cước giao hàng cho phần chuyển sang QR dưới 24\.944 ₫/);
  assert.match(text, /báo giá riêng cho VPBank/);
  assert.match(text, /2\/9 đơn quá hạn/);
});

test('draft flags closed cases separately from cutoff money and never recommends a loss-making fee change', () => {
  const shop = fixture();
  shop.orderFacts['ORD-0'].case_key = 'ORD-0';
  const model = summarize(shop, day, [{ case_key: 'ORD-0' }]);
  const text = draft(shop, model, [], simulate(model, 20, 'custom', 17500), []);
  assert.match(text, /Hồ sơ đã kết thúc/);
  assert.match(text, /Phí tăng 10\.056/);
  assert.match(text, /17\.500 ₫\/đơn/);
  assert.match(text, /Chưa có đề xuất cho thu hộ COD/);
  assert.doesNotMatch(text, /Phương án đề nghị|Thử mời khách|Nhắc theo hạn/);
});

test('COD draft includes only the verified remedy for a matching COD issue and release', () => {
  const {codProposals} = load().views.improvements;
  const focus = {method:'COD',partner:'JNT'};
  const trial = {...focus,code:'COD_NOT_REMITTED',recommended:true,
    dimension:'merchant_cash_shortfall',amount_vnd:1259485,affected:2,total:3};
  const plan = {...approved,...trial, channel:'WEB',title:'Đã duyệt',owner:'Chủ cửa hàng',accountant:'Theo vận đơn',impact:'Lợi ích',measure:'Đo tỷ lệ'};
  const row = {source:'rules',rule_version:'v1',decision:'process_change',channel:'WEB',merchant_id:'S',release_id:'r1',
    focus_segment:focus,process_trial:trial,verified_plan:plan};
  const proposals = codProposals({merchant_id:'S',recommendations:[row, {...row,release_id:'r0'}, {...row,merchant_id:'T'},
    {...row,verified_plan:{...plan,partner:'OTHER'}}, {...row,stale:true}, {...row,source:'ai'}]},'r1');
  assert.equal(proposals.length,1);
  assert.match(draft(fixture(),summarize(fixture(),day),proposals,null,[]),/Đề xuất theo quy tắc · WEB · JNT/);
  const text = draft(fixture(),summarize(fixture(),day),proposals,null,[]);
  assert.match(text,/Thiếu 1\.259\.485 ₫ ở 2\/3 đơn/);
  assert.ok(text.includes('Rủi ro · '+plan.tradeoff));
  for (const value of [...Object.values(approved),plan.title,plan.owner,plan.accountant,plan.impact,plan.measure]) assert.ok(text.includes(value));
});

test('mount rejects a stale workspace before rendering any order or proposal', async () => {
  const app = load();
  const page = { isConnected: true };
  app.identity = { id: 'ACC' };
  app.state.store = { state: { store: 'S' }, shop: fixture };
  app.data.fixtures = { release: { releases: { S: 'current' } } };
  app.accountantApi = { request: async () => ({ release_id: 'old', merchant_id: 'S', queue: [], as_of: day }) };
  await app.views.improvements.mount({ querySelector: () => page });
  assert.match(page.innerHTML, /đồng bộ/);
  assert.doesNotMatch(page.innerHTML, /ORD-0/);
});
