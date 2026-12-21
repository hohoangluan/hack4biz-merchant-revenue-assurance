import assert from 'node:assert/strict';
import test from 'node:test';
import { compareQuote, observedRails, quoteForm, quoteResult, railEvidence } from '../../src/frontend/public/js/views/owner-comparison.js';
import { statement, allocationTotal } from '../../src/frontend/public/js/views/owner-dashboard.js';

test('batch and orders share one signed allocation, preserving separate stores and adjustments', () => {
  const rows = [{batch:{net_vnd:131100, orders:[{amount_vnd:131100}]}},
    {batch:{net_vnd:60000, orders:[{amount_vnd:75000}, {amount_vnd:-10000}], period_vnd:-5000}}];
  assert.deepEqual(allocationTotal(rows, ['0:all','0:0']), {total:131100, overlap:true});
  assert.deepEqual(allocationTotal(rows, ['0:0','0:0','1:0','1:1']), {total:196100, overlap:false});
  assert.deepEqual(allocationTotal(rows, ['0:0','1:all','1:0','1:1']), {total:191100, overlap:true});
  assert.deepEqual(allocationTotal(rows, ['1:1']), {total:-10000, overlap:false});
});

const rail = {method:'CARD', partner:'ONEPAY', metrics:{
  effective_fee_bps:{value:207.7928, sample_size:8, numerator:44717, denominator:2152000},
  settlement_business_days:{sample_size:6, value:2}, match_rate:{numerator:6, denominator:8},
  settlement_business_days_p90:{value:3}, open_shortfall_vnd:{value:70000},
}};
const offer = {on:'2026-12-02', fee:'1', foreign:'2', domestic:'75', days:'2', lookup:'2000',
  integration:'1000', trace:'yes', acceptance:'yes'};

test('compare only same-rail processing charges and incremental costs, never the shortfall', () => {
  assert.deepEqual(compareQuote(rail, offer), {quoted:26900, cost:3000, delta:14817, ceiling:41717, needs:[]});
  assert.match(quoteResult(compareQuote(rail, {...offer, trace:''})), /Chưa đủ điều kiện.*mã tra/);
  const loss = quoteResult(compareQuote(rail, {...offer, integration:'20000'}));
  assert.match(loss, /Cao hơn/);
  assert.doesNotMatch(loss + quoteResult(compareQuote(rail, offer)), /Giữ cách thu|Có thể thử/);
  assert.match(quoteResult(compareQuote(rail, {...offer, days:3})), /lịch tiền về/);
  for (const key of ['fee','foreign','days','integration','lookup','on','domestic'])
    assert.equal(compareQuote(rail, {...offer, [key]:''}), null);
  assert.equal(compareQuote(rail, {...offer, domestic:101}), null);
  assert.equal(compareQuote(rail, {...offer, on:'2026-02-30'}), null);
  const small = {...rail, metrics:{...rail.metrics, effective_fee_bps:{sample_size:1,numerator:103,denominator:10000}}};
  assert.equal(compareQuote(small, {...offer, domestic:100, fee:'1,015',foreign:''}).quoted, 102);
  assert.equal(compareQuote(small, {...offer, domestic:0, fee:'',foreign:'1,015'}).quoted, 102);
  assert.equal(quoteForm(rail, {status:'no_direct_equivalent', sources:['sample']}, 0), '');
  assert.match(railEvidence(rail), /6\/8 đơn.*[\s\S]*44.717 ₫ \/ 2.152.000 ₫ \(2,078%\).*?[\s\S]*P90 3/);
  assert.match(railEvidence({metrics:{}}), /Chưa có mẫu/);
});

test('bank credit list keeps write target after sorting unknowns first and escapes owner text', () => {
  const html = statement({directory:[{id:'m',name:'<img>'}], bank_credits:{
    total_vnd:110, sales_credits_vnd:0, non_sales_vnd:80, unidentified_vnd:30, incomplete_stores:[],
    items:[{merchant_id:'m', source:'bank_interest',statement_id:'b1', amount_vnd:80},
      {merchant_id:'m', source:'unidentified_credit',statement_id:'b2',amount_vnd:30,editable:true}],
  }});
  assert.match(html, /b2[\s\S]*data-index="1"[\s\S]*b1/);
  assert.doesNotMatch(html, /<img>|data-index="0"/);
});

test('observations are available even if there is no comparable bank product', () => {
  const detail = {channel:'WEB',rails:[rail,{method:'CASH',partner:'unknown',metrics:{}}]};
  const unmatched = observedRails(detail, [rail]);
  assert.match(unmatched, /Chưa có mẫu/);
  assert.doesNotMatch(unmatched, /44.717/);
  assert.match(observedRails(detail, [{...rail,channel:'STORE'}]), /44.717/);
  assert.equal(observedRails(detail, detail.rails), '');
});
