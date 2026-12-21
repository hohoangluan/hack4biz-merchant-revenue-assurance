import test from 'node:test';
import assert from 'node:assert/strict';
import { matchesWork, workPanel } from '../../src/frontend/public/js/views/owner-work.js';

const row = {merchant_id:'MCH-011', order_id:'ORD-1', kind:'short', title:'<b>x</b>', amount_vnd:5000,
  state:'working', ordered_on:'2026-11-10', last_at:'2026-11-28T18:30:00+00:00', last_by:'Mai', last_action:'Đã ký duyệt'};

test('work filter covers state, store and both date bases in Vietnam time', () => {
  assert.equal(matchesWork(row, {}), true);
  assert.equal(matchesWork(row, {state:'untouched'}), false);
  assert.equal(matchesWork(row, {store:'MCH-018'}), false);
  assert.equal(matchesWork(row, {from:'2026-11-10', to:'2026-11-10'}), true);
  assert.equal(matchesWork(row, {basis:'updated', from:'2026-11-29'}), true);
  assert.equal(matchesWork(row, {basis:'updated', to:'2026-11-28'}), false);
  assert.equal(matchesWork({...row, last_at:null}, {basis:'updated', to:'2026-12-31'}), false);
});

test('work panel escapes content, says when nobody acted and hides without data', () => {
  const data = {work:[row, {...row, order_id:'ORD-2', state:'untouched', last_at:null}], directory:[], end:'2026-12-02'};
  const html = workPanel(data);
  assert.doesNotMatch(html, /<b>x<\/b>/);
  assert.match(html, /Chưa có thao tác nào/);
  assert.match(html, /29\/11\/2026/);
  assert.match(workPanel({directory:[], end:'2026-12-02'}), /Chưa có dữ liệu tiến độ/);
});

test('progress page names the store accountant and opens on the chosen store', () => {
  const directory = [{id:'MCH-011', name:'Denim'}, {id:'MCH-018', name:'Organic'}];
  const other = {...row, merchant_id:'MCH-018', order_id:'ORD-9', kind:'refund', state:'untouched', accountant:'Mai'};
  const html = workPanel({work:[row, other], directory, end:'2026-12-02'}, 'MCH-018');
  assert.match(html, />Kế toán phụ trách<\/th>/);
  assert.doesNotMatch(html, />(Cần làm|Hạn)<\/th>/);
  assert.match(html, /data-label="Kế toán phụ trách">Mai</);
  assert.match(html, /data-work-store="MCH-018" aria-pressed="true"/);
  assert.match(html, /data-store="MCH-011"\s+data-ordered="[^"]*" data-updated="[^"]*" hidden/);
  assert.match(html, /1 hồ sơ<\/p>/);
});
