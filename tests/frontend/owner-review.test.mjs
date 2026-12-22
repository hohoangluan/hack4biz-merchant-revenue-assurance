import test from 'node:test';
import assert from 'node:assert/strict';
import {readReview} from '../../src/frontend/public/js/views/owner-review.js';
import {prevention} from '../../src/frontend/public/js/views/owner-channels.js';
import {channelBoard} from '../../src/frontend/public/js/components/recommendation-board.js';

const mid = 'MCH-018';
const scope = {merchant_id:mid, release_id:'current'};
const done = {...scope, version:2, items:[]};

test('reuse observations only for the same store and release, always reread the review', async () => {
  const signal = new AbortController().signal;
  let metrics = {...scope}, recs = done, reads = 0, calls = 0;
  const api = {
    recommendations:async(_,passed)=>{ assert.equal(passed,signal); calls++; return recs; },
    channels:async()=>{ reads++; return metrics; },
  };
  const page = await readReview(api,mid,null,signal);
  recs = {...done,version:3};
  assert.equal((await readReview(api,mid,page,signal)).recs.version,3);
  assert.equal(reads,1);
  assert.equal(calls,2);
  metrics = {...scope,release_id:'new'};
  recs = {...done,release_id:'new'};
  assert.equal((await readReview(api,mid,page,signal)).metrics.release_id,'new');
  assert.equal(reads,2);
  await assert.rejects(readReview(api,'other',page,signal),{status:409});
  recs = {...done,merchant_id:'other'};
  await assert.rejects(readReview(api,mid,page,signal),{status:409});
  recs = done;
  await assert.rejects(readReview(api,mid,null,signal),{status:409});
});

test('a superseded read cannot return another store', async () => {
  const controller = new AbortController();
  const api = {recommendations:async()=>{ controller.abort(); return done; }, channels:async()=>scope};
  await assert.rejects(readReview(api,mid,null,controller.signal),{name:'AbortError'});
});

function review(patch = {}) {
  const metric = {channel:'WEB',label:'Website',rails:[{method:'COD',partner:'GHN',metrics:{}}]};
  const item = {channel:'WEB',source:'rules',rule_version:'v1',decision:'keep',channel_decision:'keep',
    focus_segment:{method:'CARD',partner:'ONEPAY'},options:['keep'],questions:[],
    approved_rationale:'Chưa có báo giá <img>.',vpbank_note:'EcomPay cần báo giá.',
    keep_review:{weak_point:'COD qua GHN còn thiếu 743.510 đ.',action:'Hỏi GHN ngày trả tiền.',
      condition:'Khoản thiếu đã về đủ.',review_on:'2026-12-15',review_basis:'Sau một kỳ tiền về',
      method:'COD',partner:'GHN'},...patch};
  const recs = {items:[item],version:1};
  return {item, overview:prevention({channels:[metric]},recs,'WEB','Shop'),
    plan:prevention({channels:[metric]},recs,'WEB','Shop','plan'), accountant:channelBoard(item,'Website')};
}

test('keeping a channel names the weak point, action, condition and review date for both roles', () => {
  const {overview,plan,accountant} = review();
  for (const html of [plan,accountant]) {
    const card = html.match(/<section [^>]*data-keep-review[\s\S]*?<\/section>/)[0];
    assert.match(card,/Đề xuất theo quy tắc · Thu hộ khi giao hàng · GHN[\s\S]*Giữ có điều kiện/);
    assert.match(card,/Điểm cần xử lý<\/b> · COD qua GHN còn thiếu <span class="rb-sum">743\.510 đ<\/span>/);
    assert.match(card,/Việc cần làm<\/b> · Hỏi GHN[\s\S]*Chỉ giữ khi<\/b> · Khoản thiếu[\s\S]*Xem lại<\/b> · 15\/12\/2026 · Sau một kỳ/);
    assert.match(card,/Phương án VPBank[\s\S]*EcomPay cần báo giá/);
    assert.match(card,/Chưa có báo giá &lt;img&gt;/);
    assert.equal(html.match(/data-keep-review/g).length,1);
  }
  assert.match(overview,/data-kept-channels open>[\s\S]*Giữ có điều kiện · 1 kênh[\s\S]*Website<\/a> · COD qua GHN[\s\S]*Xem lại 15\/12\/2026/);
  for (const html of [overview,plan,accountant]) assert.doesNotMatch(html,/<img>|Đề xuất AI|Quality Gate/);
});

test('money that may belong to a customer is read before a plan for the shop', () => {
  const plan = {channel:'WEB',method:'COD',partner:'GHN',code:'COD_NOT_REMITTED',...Object.fromEntries(
    ['current_title','current','current_effect','title','owner','impact','comparison','tradeoff','measure'].map(k=>[k,'Kế hoạch']))};
  const {item} = review();
  for (const customer_money of [true,false]) {
    const {plan:page,accountant} = review({decision:'process_change',focus_segment:{method:'COD',partner:'GHN'},
      process_trial:{method:'COD',partner:'GHN',code:plan.code,recommended:true},verified_plan:plan,options:['process_change'],
      keep_review:{...item.keep_review,customer_money}});
    assert.equal(accountant.indexOf('data-keep-review') < accountant.indexOf('data-verified-plan'),customer_money);
    assert.match(page,/data-keep-review/);
  }
});

test('an incomplete, stale or AI review is never shown as a condition to keep', () => {
  for (const patch of [{source:'ai'},{rule_version:null},{stale:true},{freshness:'needs_recheck'},
    {channel_decision:'change_provider'},{keep_review:null},{keep_review:{weak_point:'Thiếu tiền'}}]) {
    const {overview,plan,accountant} = review(patch);
    for (const html of [overview,plan,accountant]) assert.doesNotMatch(html,/Giữ có điều kiện|data-keep-review/);
  }
});

test('a review without a payout cycle leaves the date out', () => {
  const {item} = review();
  const {plan,overview} = review({keep_review:{...item.keep_review,review_on:null}});
  assert.match(plan,/Xem lại<\/b> · Sau một kỳ tiền về/);
  assert.doesNotMatch(plan+overview,/Invalid|null|undefined|Xem lại —/);
});

test('owner limits that leave no option explain the way out instead of a choice', () => {
  const {plan,accountant} = review({decision:null,channel_decision:null,keep_review:null,approved_rationale:null,
    rationale:'Hãy nới một giới hạn <b>.',options:[]});
  for (const html of [plan,accountant]) assert.match(html,/Hãy nới một giới hạn &lt;b&gt;/);
  assert.match(plan,/Chưa có lựa chọn phù hợp/);
  assert.doesNotMatch(plan,/ow-strategy|Giữ có điều kiện/);
});
