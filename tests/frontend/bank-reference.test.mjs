import test from 'node:test';
import assert from 'node:assert/strict';
import {bankReferences} from '../../src/frontend/public/js/data/bank-references.js';
import {bankReference, bankImpact, cardExample, feeScenario, lowestFee} from '../../src/frontend/public/js/components/bank-reference.js';
import {channelBoard} from '../../src/frontend/public/js/components/recommendation-board.js';
import {compareProviders} from '../../src/frontend/public/js/views/owner-channels.js';

const fee = {basis:'observed', value:207.7928, numerator:44717, denominator:2152000, sample_size:8};
const bank = {channel:'WEB', product:'EcomPay', partner:'ONEPAY', method:'CARD',status:'incomplete',
  sources:['Published snapshot'], incumbent_fee_bps:fee, fee_reference:bankReferences.EcomPay};
test('Napas-only and international-only outcomes share the observed capture base, not missing money',()=>{
  assert.deepEqual(feeScenario(bank),{volume:2152000, count:8, paid:44717, napas:27064, other:[54128,58432], delta:17653});
  const text = bankImpact(bank);
  assert.match(text,/17.653 ₫ tiền phí/);
  assert.match(text,/Nếu cả 8 giao dịch dùng thẻ Napas/);
  assert.doesNotMatch(text,/54.128|thẻ quốc tế/);
  assert.match(bankReference(bank,'calculator'),/Tốn thêm 9.411 ₫–13.715 ₫/);
  for (const override of [{basis:'assumed'}, {sample_size:0}, {denominator:0}, {sample_size:10000}, {numerator:null}])
    assert.equal(feeScenario({...bank,incumbent_fee_bps:{...fee,...override}}), null);
  assert.equal(feeScenario({...bank,method:'EWALLET'}), null);
  assert.equal(feeScenario({...bank,status:'no_direct_equivalent'}), null);
  assert.equal(bankReference({...bank,fee_reference:null}), '');
  assert.equal(bankImpact({...bank,partner:'VPBANK'}), '');
  assert.equal(bankReference({...bank,fee_reference:{...bank.fee_reference,url:'https://www.vpbank.com.vn.evil.com/#page=2'}}), '');
});

test('one best choice, only show tied minima together, distinguish uncertain ranges',()=>{
  assert.deepEqual(lowestFee({paid:12,napas:8,other:[21,24]}),['napas']);
  assert.deepEqual(lowestFee({paid:12,napas:8,other:[4,6]}),['international']);
  assert.deepEqual(lowestFee({paid:3,napas:8,other:[4,6]}),['current']);
  assert.deepEqual(lowestFee({paid:15,napas:8,other:[8,8]}),['napas','international']);
  assert.deepEqual(lowestFee({paid:8,napas:8,other:[10,20]}),['current','napas']);
  assert.deepEqual(lowestFee({paid:12,napas:8,other:[6,10]}),[]);
  assert.deepEqual(lowestFee({paid:12,napas:8,other:[6,1]}),[]);
  const tied = bankImpact({...bank,incumbent_fee_bps:{...fee,numerator:27064}});
  assert.match(tied,/ngang nhau/);
  assert.match(tied,/Cách thu hiện tại hoặc Napas/);
  assert.doesNotMatch(tied,/Thẻ quốc tế|Có thể giảm/);
});

test('Marketplace shortfall is checked with the platform. A saved response can show a separate website example',()=>{
  const {fee_reference,...rest}=bank;
  const alt={...rest, channel:'SHOPEE',partner:'SHOPEE',method:'ESCROW',status:'no_direct_equivalent'};
  const item={channel:alt.channel,source:'fallback',decision:'keep',focus_segment:alt,vpbank:alt,
    review_priorities:[{...alt,kind:'shortfall',amount_vnd:15000, affected:1}],
    metrics:{match_rate:{numerator:8,denominator:11},open_shortfall_vnd:{value:15000}}};
  const html = channelBoard(item,'Shopee');
  assert.match(html,/1 đơn còn thiếu 15.000 ₫/);
  assert.match(html,/8\/11 đơn/);
  assert.match(html,/không thay được sàn thu hộ/);
  assert.match(html,/Phí Napas 5.000 ₫/);
  assert.doesNotMatch(html,/17.653|3 đơn còn thiếu|tiết kiệm|đã mất|Chưa xác minh phí/);
  assert.equal(bankImpact({...alt,sources:[]}), '');
  assert.equal(bankReference({...alt,product:'POS/SmartPOS'}), '');
});

test('Fee examples accept integer VND only and cannot blend separate providers or methods',()=>{
  const rates=[70,1500,140,160,3000];
  assert.equal(cardExample('1.000.000', rates),'Napas 8.500 ₫ · Quốc tế 17.000 ₫–19.000 ₫');
  for(const v of ['0','-1','1.2','500,3','1e7','<b>','1000000000000']) assert.equal(cardExample(v,rates),'');
  const rail=(partner,method='EWALLET')=>({partner,method,metrics:{effective_fee_bps:fee}});
  const mix=[rail('MOMO'),rail('ONEPAY','CARD'),rail('SHOPEE','ESCROW')];
  assert.equal(compareProviders({rails:mix}),'');
  const html=compareProviders({rails:[...mix,rail('ZALOPAY')]});
  assert.match(html,/MoMo/);
  assert.match(html,/ZaloPay/i);
  assert.doesNotMatch(html,/OnePay|Shopee/i);
});
