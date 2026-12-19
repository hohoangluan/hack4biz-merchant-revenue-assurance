import assert from 'node:assert/strict';
import test from 'node:test';
import { orderDelta, orderFact, orderTable } from '../../src/frontend/public/js/views/order-ledger.js';

const row = {
  id:'ORD-36', summary:'Hàng <mẫu>', channel:'Sàn & web', date:'02/10', time:'10:21',
  contractual_net_vnd:82000, received:82000, verification:'record_backed', moneyState:'received',
};

test('Ledger signs the difference relative to expected net only for comparable, record-backed amounts', () => {
  assert.equal(orderDelta(row),0);
  assert.equal(orderDelta({...row,moneyState:'short',received:70000}),-12000);
  assert.equal(orderDelta({...row,moneyState:'excess',received:90000}),8000);
  assert.equal(orderDelta({...row,moneyState:'short',received:0}),-82000);
  for (const change of [{received:null},{contractual_net_vnd:null},{moneyState:'in_transit'},
    {verification:'needs_verification'}, {net_assumption:'Mức phí chưa rõ'}, {refund_due_vnd:1500},
    {primaryCode:'CASH_DRAWER_SHORT'}, {primaryCode:'DUPLICATE_CAPTURE'}, {moneyState:'unknown'},
    {received:70000,books_gap_vnd:12000}, {received:70000,moneyState:'excess'}])
    assert.equal(orderDelta({...row,...change}),null,JSON.stringify(change));
});

test('Ledger cannot attach receipts from a different store, changed release or changed order', () => {
  const fact = {id:row.id,money_state:row.moneyState,received_vnd:row.received,expected_net_vnd:row.contractual_net_vnd};
  const view = {releases:{N:'R'}, stores:{N:{orderFacts:{[row.id]:fact}}}};
  assert.equal(orderFact(view,'N',row,'R'),fact);
  assert.equal(orderFact(view,'M',row,'R'),null);
  assert.equal(orderFact(view,'N',row,'OLD'),null);
  assert.equal(orderFact(view,'N',row,null),null);
  assert.equal(orderFact(view,'N',{...row,received:123},'R'),null);
  assert.equal(orderFact(view,'N',{...row,id:'ORD-37'},'R'),null);
});

test('Order table includes ordinary sales with escaped labels, separate book flags and paging', () => {
  const html = orderTable({rows:[row,{...row,id:'ORD-38',booksState:'mismatch'}],total:14,page:2,pages:2,size:12});
  assert.match(html,/Hàng &lt;mẫu&gt;/);
  assert.match(html,/Sàn &amp; web/);
  assert.match(html,/Đã nhận/);
  assert.match(html,/Lệch sổ/);
  assert.match(html,/13–14 trên 14 đơn/);
  assert.match(html,/data-ol-next[^>]*disabled/);
  assert.doesNotMatch(html,/data-ol-prev[^>]*disabled/);
  assert.match(orderTable({rows:[]}),/data-ol-reset/);
});
