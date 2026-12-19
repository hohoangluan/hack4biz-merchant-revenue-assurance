import test from 'node:test';
import assert from 'node:assert/strict';
import { targetFor } from '../../src/frontend/public/js/views/owner-impact.js';
import { pendingCheck } from '../../src/frontend/public/js/views/owner-adviser.js';
import { prevention } from '../../src/frontend/public/js/views/owner-channels.js';
import { createOwnerFixture } from '../../src/frontend/public/js/data/mock-api/owner.js';

function sample() {
  const api = createOwnerFixture();
  const metrics = api('/api/merchants/MCH-018/channels?view=owner');
  const recs = api('/api/merchants/MCH-018/recommendations?view=owner');
  return { metrics, recs };
}

test('channel comparison keeps timing samples separate from all-order issues', () => {
  const { metrics, recs } = sample();
  Object.assign(metrics.channels[0], {
    on_time_count: 8, on_time_samples: 8,
    on_time: { numerator: 8, denominator: 10, basis: 'Gồm đơn còn thiếu & chưa về.' },
    ageing: ['>20','0-5','6-20'].map((band, i) => ({
      band, unit: 'business_days_after_grace', amount_vnd: [78000,0,900][i], count: [2,0,1][i],
    })), exception_orders: 3, order_count: 13,
    settlement_min_bd: 0, settlement_max_bd: 3, settlement_samples: 12,
  });
  Object.assign(metrics.channels[1], {
    fee_bps: null, on_time_count: 0, on_time_samples: 0, settlement_samples: 0,
  });
  const html = prevention(metrics, recs, metrics.channels[1].channel, 'Cửa hàng');
  assert.match(html, /Gồm đơn còn thiếu &amp; chưa về/);
  assert.match(html, /0–5 ngày<\/span>0 ₫[\s\S]*6–20 ngày<\/span>900 ₫[\s\S]*Trên 20 ngày<\/span>78.000 ₫<small>2 đơn/);
  assert.doesNotMatch(html, /8\/8 đơn<|Các đơn chưa nhận đủ nằm ngoài mẫu/);
  assert.match(html, /3\/13 đơn có vấn đề/);
  assert.match(html, /80%<small>8\/10 đơn/);
  assert.match(html, /0–3 ngày<small>12 đơn/);
  assert.match(html, /data-index="1" aria-pressed="false"/);
  assert.match(html, /Chưa đủ dữ liệu/);
  assert.doesNotMatch(html, /NaN|0\/0 đơn|undefined/);
});

test('owner preference fields preserve command indices and read-only mode omits writes', () => {
  const { metrics, recs } = sample();
  const item = recs.items[0];
  item.questions[1].choices.push({ value: null, label: 'Không đặt ưu tiên riêng' });
  item.questions_for_owner_vi = ['<img src=x>'];
  const html = prevention(metrics, recs, item.channel, 'Cửa hàng', 'plan');
  assert.ok(html.indexOf('name="answer-1"') < html.indexOf('name="answer-0"'));
  assert.match(html, /option value="2" selected>Không đặt ưu tiên riêng/);
  assert.match(html, /&lt;img src=x&gt;/);
  assert.doesNotMatch(html, /<img src=x>/);
  recs.version = null;
  const readonly = prevention(metrics, recs, item.channel, 'Cửa hàng', 'plan');
  assert.match(readonly, /chỉ đọc/);
  assert.doesNotMatch(readonly, /<form/);
});

test('prevention overview separates what-if amounts from the prioritized recommendation', () => {
  const { metrics, recs } = sample();
  const item = recs.items[1];
  item.metrics = {
    match_rate: { numerator: 6, denominator: 8 },
    open_shortfall_vnd: { value: 70000 },
    sales_revenue_vnd: { value: 1947000, sample_size: 8 },
  };
  item.focus_segment = { method:'CARD', partner:'ONEPAY' };
  item.scenarios = [
    { name: 'base', status: 'conditional', metrics: {
      annual_fee_savings_vnd: { value:18915 }, fee_delta_bps: { value:25 }, working_capital_released_vnd: { value:20289 },
    } },
    { name: 'low', status: 'conditional', metrics: {
      annual_fee_savings_vnd: { value:-18915 }, fee_delta_bps: { value:-25 }, working_capital_released_vnd: { value:-20289 },
    } },
  ];
  const view = prevention(metrics, recs, '', 'Cửa hàng');
  assert.match(view, /<h1>Cải tiến vận hành<\/h1>/);
  assert.match(view, /Cửa hàng · Dữ liệu \d{2}\/\d{2}\/\d{4} – \d{2}\/\d{2}\/\d{4}/);
  for (const text of ['70.000 ₫','75%','6/8 đơn','#owner-prevention/marketplace/plan'])
    assert.ok(view.includes(text), text);
  assert.doesNotMatch(view, /<form|Lưu chiến lược|20.289 ₫|18.915 ₫|Cần thêm 1 đơn|data-adviser|data-strategy-tracking/);
  const fees = prevention(metrics,recs,item.channel,'Cửa hàng','fees');
  assert.match(fees, /Giả định/);
  assert.match(fees, /Phí tăng mỗi năm/);
  assert.match(fees, /Vốn cần thêm một lần/);
  assert.doesNotMatch(fees, /Doanh thu mục tiêu|39.204 ₫/);
  item.stale = true;
  const stale = prevention(metrics,recs,item.channel,'Cửa hàng','plan');
  assert.doesNotMatch(stale, /Lưu chiến lược|70.000 ₫|18.915 ₫/);
  assert.match(stale, /Dữ liệu đã thay đổi/);
});

test('sales target requires paid sales and rounds the required additional orders up', () => {
  const sales = { value: 1947000, sample_size: 8 };
  assert.deepEqual(targetFor(sales,10), { extra:194700, target:2141700, orders:1 });
  assert.equal(targetFor(sales,20).orders,2);
  assert.equal(targetFor({value:0, sample_size:8},20),null);
  assert.equal(targetFor({value:1947000, sample_size:0},20),null);
  assert.equal(targetFor(null,20),null);
});

test('open advice keeps a link to customer money before merchant shortfalls', () => {
  const { metrics, recs } = sample();
  assert.equal(pendingCheck(recs,metrics), '');
  recs.items[0].metrics = { open_shortfall_vnd: {value:100000} };
  recs.items[1].metrics = { open_excess_vnd: {value:70000} };
  assert.match(pendingCheck(recs,metrics), /marketplace\/plan[\s\S]*Thu thừa sau phí 70.000 ₫/);
  recs.items[1].stale = true;
  assert.match(pendingCheck(recs,metrics), /store\/plan[\s\S]*Còn thiếu 100.000 ₫/);
});

test('cash stays separate from wallet alternatives with scoped samples and unknown VPBank terms', () => {
  const { metrics, recs } = sample();
  const item = recs.items[0];
  Object.assign(item, {
    source:'fallback', decision:'keep', channel_decision:'keep', focus_segment:{method:'CASH',partner:'CASH'},
    metrics:{order_count:{value:9}}, vpbank:null, vpbank_note_vi:'Ghi chú không thuộc tiền mặt',
    vpbank_comparisons:[{
      channel:item.channel, method:'EWALLET',partner:'MOMO',order_count:6,product:'MerchantQR',
      comparison:'Chưa xác nhận nhận đúng loại ví.',when_better:'Thử cùng nhóm khách.',
      incumbent_fee_bps:{value:100,sample_size:4},incumbent_settlement_days:{value:2,sample_size:4},
    }],
  });
  const html = prevention(metrics, recs, item.channel, 'Cửa hàng', 'plan');
  assert.match(html, /Tiền mặt · 9 đơn/);
  assert.match(html, /Ví điện tử · MoMo · 6 đơn ↔ MerchantQR/);
  assert.match(html, /Phí 1% trên 4 giao dịch/);
  assert.match(html, /Phí và thời gian tiền về của VPBank chưa được xác nhận/);
  assert.match(html, /Thử cùng nhóm khách/);
  assert.doesNotMatch(html, /Ghi chú không thuộc tiền mặt|undefined|NaN/);
});

test('keeping a channel and testing a process are both visible without inventing an AI plan', () => {
  const { metrics, recs } = sample();
  const item = recs.items[0];
  Object.assign(item, {
    source:'fallback', decision:'process_change', channel_decision:'keep', selected:null,
    focus_segment:{method:'CARD',partner:'ONEPAY'}, rationale:'Chưa có căn cứ đổi nhà cung cấp.',
    process_trial:{
      method:'CARD',partner:'ONEPAY',recommended:true,title:'Kiểm tra phí vận chuyển',
      affected:2,total:8,other_orders:6,events:2,event_unit:'lô đối soát',amount_vnd:70000,
      dimension:'merchant_cash_shortfall',accountant:'So cột phí <script>.',stop:'Dừng khi trễ chốt sổ.',
    },
  });
  const html = prevention(metrics, recs, item.channel, 'Cửa hàng', 'plan');
  for (const label of ['Giữ cách thu hiện tại','2/8 đơn','2 lô đối soát','70.000 ₫','6 đơn còn lại',
    'So cột phí &lt;script&gt;','Dừng khi trễ chốt sổ.']) assert.ok(html.includes(label),label);
  assert.doesNotMatch(html, /<script>|Chưa có đề xuất AI/);
});

test('owner timing never substitutes legacy received-only samples, ambiguous bands or in-transit balances', () => {
  const { metrics, recs } = sample();
  const row = metrics.channels[0];
  const bucket = { band:'0-5', unit:'business_days_after_grace', count:1, amount_vnd:123456789 };
  Object.assign(row, { on_time: { numerator:0, denominator:0, basis:'Tất cả đơn đến hạn' },
    on_time_count:73, on_time_samples:74, ageing:[bucket, bucket, {...bucket, band:'6-20', unit:'calendar_days'}] });
  const html = prevention(metrics, recs, '', 'Shop');
  assert.match(html, /Chưa có đơn đến hạn/);
  assert.doesNotMatch(html, /73\/74|123.456.789|NaN|undefined/);
  assert.match(prevention({ ...metrics, channels:[] }, { items:[] }, '', 'Shop'), /Chưa có đề xuất/);
});
