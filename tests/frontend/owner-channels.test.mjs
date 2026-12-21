import test from 'node:test';
import assert from 'node:assert/strict';
import { pendingCheck } from '../../src/frontend/public/js/views/owner-adviser.js';
import { prevention, trialPlan } from '../../src/frontend/public/js/views/owner-channels.js';
import { improvements } from '../../src/frontend/public/js/views/owner-improvement.js';
import { channelBoard } from '../../src/frontend/public/js/components/recommendation-board.js';
import { planFees } from '../../src/frontend/public/js/components/verified-plan.js';
import { bankReferences } from '../../src/frontend/public/js/data/bank-references.js';
import { createOwnerFixture } from '../../src/frontend/public/js/data/mock-api/owner.js';

function sample() {
  const api = createOwnerFixture();
  const metrics = api('/api/merchants/MCH-018/channels?view=owner');
  const recs = api('/api/merchants/MCH-018/recommendations?view=owner');
  return { metrics, recs };
}

const approved = {
  current_title:'Hiện trạng của agent', current:'Dữ liệu đã kiểm chứng <b>.',
  current_effect:'Ảnh hưởng thực tế.', comparison:'So sánh trước và sau.', tradeoff:'Chi phí cần thêm.',
};

function channelData() {
  const signal = {code:'SHIPPING_OMITTED',affected:2,events:2,amount_vnd:70000,
    dimension:'merchant_cash_shortfall',event_unit:'lô đối soát'};
  const rail = {partner:'ONEPAY',method:'CARD',causes:[signal],
    timing:{due_orders:8,first_on_time_orders:8,first_late_orders:0,late_events:0,full_on_time_orders:6},
    metrics:{order_count:{value:8},open_shortfall_vnd:{value:70000}}};
  const metric = {channel:'WEB', label:'Website', rails:[rail]};
  const item = {channel:'WEB', decision:'keep',focus_segment:{method:'VIETQR',partner:'VIETQR'},
    options:['keep','process_change'],questions:[],review_priorities:[{action:'Giao kế toán kiểm tra'}],
    process_trial:{...signal,method:'CARD',partner:'ONEPAY',total:8}};
  const view = (mode='overview')=>prevention({channels:[metric]},{items:[item],version:1},'WEB','Store',mode);
  return {item,metric,signal,rail,view};
}

test('owner advice needs the same cause on independent events, regardless of raw shortfall or a cached trial',()=>{
  const {item,signal,rail,view} = channelData();
  assert.match(view(),/OnePay[\s\S]*70.000 ₫ ở 2\/8 đơn[\s\S]*8\/8 đơn[\s\S]*6\/8 đơn/);
  assert.doesNotMatch(view(),/VietQR|Giao kế toán|trễ|data-review-task/);
  for (const patch of [{events:1},{events:null},{affected:1},{amount_vnd:0},{affected:9},
                       {dimension:null},{code:''}]) {
    rail.causes=[{...signal,...patch}];
    assert.doesNotMatch(view(),/rb-channel|70.000 ₫|Xem phân tích/);
  }
  rail.causes=[{...signal,events:1},{...signal,events:1,code:'PAYOUT_NETTING'}];
  assert.doesNotMatch(view(),/rb-channel/);
  rail.causes=[signal];
  item.allow_process_suggestions=false;
  assert.doesNotMatch(view(),/rb-channel/);
  item.allow_process_suggestions=true;
  item.stale=true;
  assert.doesNotMatch(view(),/rb-channel/);
});

test('both roles show every reviewed issue once, including new causes and other partners in the same channel',()=>{
  const {item,metric,rail,signal,view} = channelData();
  const second = {...signal,code:'NEW_CAUSE',dimension:'accounting_adjustment',amount_vnd:4200};
  rail.causes.push(second);
  rail.metrics.sales_revenue_vnd = {value:1700000};
  const other = {method:'CARD',partner:'OTHER',causes:[{...second,amount_vnd:5400}],
    metrics:{order_count:{value:5},sales_revenue_vnd:{value:1200000}}};
  metric.rails.push(other);
  const make = (group,cause,key) => {
    const focus = {method:group.method,partner:group.partner};
    return {channel:'WEB',source:'ai',decision:'process_change',focus_segment:focus,
      process_trial:{...focus,...cause,total:group.metrics.order_count.value,recommended:true},
      verified_plan:{...focus,...approved,channel:'WEB',code:cause.code,current_title:'Hiện tại '+key,
        title:'Xử lý '+key,owner:'Hành động '+key,impact:'Lợi ích '+key,measure:'Cách đo '+key},
      approved_rationale:'Lý do '+key};
  };
  const main = make(rail,signal,'A'), sibling = make(rail,second,'B'), partner = make(other,other.causes[0],'C');
  partner.verified_plan.vpbank = 'Dịch vụ VPBank phù hợp & có căn cứ.';
  const invalid = make(other,other.causes[0],'D');
  invalid.verified_plan.current_effect='';
  Object.assign(item,main,{segments:metric.rails,metrics:rail.metrics,
    issue_plans:[main,invalid,sibling,partner,partner,{...partner,channel:'POS'}],
    channel_summary:{order_count:13,sales_revenue_vnd:2900000,exception_orders:4,
      partners:metric.rails.map(r => ({method:r.method,partner:r.partner,order_count:r.metrics.order_count.value,
        sales_revenue_vnd:r.metrics.sales_revenue_vnd.value,exception_orders:2}))}});
  const accountant = () => channelBoard(item,'Website');
  for (const page of [view(),view('plan'),accountant()]) {
    const cards = page.match(/<section [^>]*data-verified-plan[\s\S]*?<\/section>/g);
    assert.equal(cards.length,3);
    for (const [key,value,count,sales] of [['A','70.000',8,'1.700.000'],['B','4.200',8,'1.700.000'],['C','5.400',5,'1.200.000']]) {
      const card = cards.find(c=>c.includes('Xử lý '+key));
      assert.ok(card.includes('Hiện tại '+key));
      assert.ok(card.includes('<span class="rb-sum">'+value+' ₫</span> ở 2/'+count+' đơn'));
      assert.ok(card.includes('Doanh thu nhóm</dt><dd>'+sales+' ₫'));
      assert.ok(card.includes('13 đơn · Doanh thu 2.900.000 ₫ · 4 đơn có vấn đề'));
      assert.ok(card.includes('Xem 2 nhóm thanh toán'));
      if (card.includes('od-decision')) assert.match(card,/Ảnh hưởng[\s\S]*Vấn đề và số liệu[\s\S]*Giải pháp/);
      else assert.match(card,/Vấn đề[\s\S]*Ảnh hưởng[\s\S]*Giải pháp/);
      assert.match(card,/Giải pháp[\s\S]*rb-benefits[\s\S]*rb-tradeoff[\s\S]*Cách đo/);
      assert.equal(card.includes('data-plan-vpbank'),key==='C');
    }
    assert.match(page,/Dịch vụ VPBank phù hợp &amp; có căn cứ/);
    assert.doesNotMatch(page,/Xử lý D|Dữ liệu đã kiểm chứng <b>|Phần thiếu trên bảng kê bằng đúng/);
  }
  assert.equal(view('plan').match(/id="ow-strategy"/g).length,1);
  assert.match(view('plan'),/Lý do A[\s\S]*Lý do C[\s\S]*Lý do B/);
  Object.assign(item,{source:'fallback',decision:null,verified_plan:null,issue_plans:[partner,invalid]});
  for (const html of [view(),view('plan'),accountant()]) {
    assert.equal(html.match(/data-verified-plan/g).length,1);
    assert.match(html,/Xử lý C/);
    assert.doesNotMatch(html,/Xử lý [ABD]/);
  }
  assert.doesNotMatch(view('plan'),/data-copy-request|value="process_change" selected/);
  item.stale=true;
  for (const html of [view(),view('plan'),accountant()]) assert.doesNotMatch(html,/data-verified-plan/);
});

test('owner prioritizes signed-in accountant suggestions without duplicating the AI card or exposing internal steps',()=>{
  const {metric,item,rail,signal} = channelData();
  const focus = {method:rail.method,partner:rail.partner};
  const build = (cause,title) => ({channel:'WEB',source:'ai',decision:'process_change',focus_segment:focus,
    process_trial:{...focus,...cause,total:8,recommended:true},
    verified_plan:{...focus,...approved,channel:'WEB',code:cause.code,title,
      owner:'Quy tắc cho cửa hàng',accountant:'Hướng dẫn ghép phí riêng',impact:'Tác động',measure:'Đo lại'}});
  const book = {...signal,code:'STALE_FEE_SCHEDULE',dimension:'accounting_adjustment',amount_vnd:4264};
  rail.causes.push(book);
  const child = build(book,'Kiểm phí trước khi dùng báo cáo');
  Object.assign(item,build(signal,'Giao hàng'),{issue_plans:[child]});
  const candidate = {id:'reviewed',channel:'WEB',...focus,code:book.code,decision:'process_change',
    sent:{author_name:'Mai <b>',at:'2026-12-20T00:00:00Z',note:'Thử <img> & xem',seen_at:null}};
  const view = (entry,preview=false)=>prevention({channels:[metric]},
    {items:[item],version:1,suggestions:[entry],preview},'WEB','Store');
  const before = view({...candidate,sent:null});
  assert.match(before,/Dòng tiền cần lưu ý[\s\S]*<details class="od-section od-books">/);
  const sent = view(candidate);
  assert.match(sent,/Kế toán gửi bạn xem[\s\S]*Kế toán Mai &lt;b&gt; đề xuất[\s\S]*Thử &lt;img&gt; &amp; xem[\s\S]*Dòng tiền cần lưu ý/);
  assert.match(sent,/Khoản lệch trên sổ chưa cho thấy cửa hàng bị mất tiền/);
  assert.match(sent,/data-suggest-seen="reviewed"/);
  assert.equal(sent.match(/data-plan-code="STALE_FEE_SCHEDULE"/g).length,1);
  assert.doesNotMatch(sent,/Hướng dẫn ghép phí riêng|<img>/);
  assert.doesNotMatch(view(candidate,true),/data-suggested-by|data-suggest-seen/);
  for (const patch of [{channel:'POS'},{code:'OTHER'},{method:'CASH'},{partner:'MOMO'},{decision:'keep'}])
    assert.doesNotMatch(view({...candidate,...patch}),/data-suggested-by|data-suggest-seen/);
  candidate.sent.seen_at = '2026-12-20T00:04:00Z';
  assert.match(view(candidate),/Bạn đã xem/);
  assert.doesNotMatch(view(candidate),/data-suggest-seen/);
  const accountant = channelBoard(item,'Website','',[{...candidate,sent:null}]);
  assert.match(accountant,/Việc kế toán cần làm[\s\S]*Hướng dẫn ghép phí riêng/);
  assert.equal(accountant.match(/data-suggest-open/g).length,1);
  assert.match(accountant,/data-plan-code="STALE_FEE_SCHEDULE"[\s\S]*Gửi chủ cửa hàng xem/);
});

test('fee evidence requires a complete same-order comparison for the approved partner, even if fees rise',()=>{
  const {item,rail,view} = channelData();
  const focus = {method:'CARD',partner:'ONEPAY'};
  const fee = {method:focus.method,from_partner:focus.partner,to_partner:'OTHER',count:8,
    from_fee_vnd:4000,to_fee_vnd:5500,pricing_basis:'same_orders_contract_replay',source:'Hợp đồng <mẫu>'};
  const plan = {...approved,...focus,code:item.process_trial.code,channel:item.channel,title:'Tiêu đề',
    owner:'Nội dung',impact:'Kết quả',measure:'Đo hiệu quả',fee_comparison:fee};
  Object.assign(item,{source:'ai',decision:'process_change',focus_segment:focus,verified_plan:plan,metrics:rail.metrics});
  item.process_trial.recommended=true;
  for (const html of [view(),view('plan'),channelBoard(item,'Website')]) {
    assert.match(html,/data-plan-fees>Phí cho cùng 8 đơn · OnePay <span class="rb-sum">4.000 ₫<\/span> → OTHER <span class="rb-sum">5.500 ₫<\/span> · Hợp đồng &lt;mẫu&gt; · Trước chi phí chuyển đổi/);
    assert.doesNotMatch(html,/tiết kiệm|<mẫu>/i);
  }
  for (const patch of [{method:'COD'},{from_partner:'OTHER'},{to_partner:'ONEPAY'},{source:''},
    {from_fee_vnd:null},{to_fee_vnd:-1},{count:0},{pricing_basis:'assumed'}]) {
    assert.equal(planFees({...plan,fee_comparison:{...fee,...patch}}),'');
  }
});

test('only the approved plan for this cause can supply the proposal, benefit and measurement',()=>{
  const {item,rail,view} = channelData();
  const plan = {...approved,channel:'WEB',method:'CARD',partner:'ONEPAY',code:'SHIPPING_OMITTED',
    title:'So phí giao hàng trước khi chốt lô',owner:'Đánh dấu dòng chênh lệch <img>.',
    impact:'Hạn chế thiếu phí vận chuyển.',measure:'Đo số lô sai trước và sau.'};
  Object.assign(item,{source:'ai',decision:'process_change',focus_segment:{method:'CARD',partner:'ONEPAY'},
    verified_plan:plan,plan_vi:{owner:'Chưa kiểm chứng'}});
  item.process_trial.recommended=true;
  assert.match(view(),/Đề xuất AI[\s\S]*So phí giao hàng trước khi chốt lô[\s\S]*Đánh dấu dòng chênh lệch &lt;img&gt;[\s\S]*Hạn chế thiếu phí vận chuyển/);
  assert.doesNotMatch(view(),/Chưa kiểm chứng|<img>|Ngăn bỏ sót phí giao hàng/);
  assert.match(view(),/Đo số lô sai trước và sau/);
  assert.match(view('plan'),/Đo số lô sai trước và sau/);
  assert.match(view('plan'),/oc-drivers[\s\S]*Improve and Prevent Quality Gate/);
  assert.doesNotMatch(view(),/Quality Gate/);
  assert.match(view('plan'),/data-copy-request="[^"]*Đo số lô sai trước và sau/);
  for (const patch of [{code:'FEE_OVERCHARGE'},{partner:'OTHER'},{method:'TRANSFER'},{channel:'POS'},{impact:''},
    ...Object.keys(approved).map(key => ({[key]:' '}))]) {
    item.verified_plan={...plan,...patch};
    assert.doesNotMatch(view(),/Đề xuất AI|So phí giao hàng trước khi chốt lô|Đánh dấu dòng/);
    assert.match(view(),/Chưa có đề xuất đã duyệt/);
    assert.doesNotMatch(view('plan'),/theo quy tắc|Ngăn bỏ sót phí giao hàng|data-copy-request|data-verified-plan|Quality Gate/);
  }
  item.verified_plan=plan;
  rail.causes[0].amount_vnd++;
  assert.doesNotMatch(view(),/Đề xuất AI/);
});

test('a reviewed title can carry either figure without duplicating or removing the other group evidence',()=>{
  const {item,rail,view} = channelData();
  const focus = {method:'CARD',partner:'ONEPAY'};
  rail.metrics.sales_revenue_vnd={value:1947000};
  const plan = {...approved,...focus,channel:'WEB',code:item.process_trial.code,title:'Giải pháp',
    owner:'Lời đề xuất',impact:'Tác động',measure:'Đo lại'};
  Object.assign(item,{source:'ai',decision:'process_change',focus_segment:focus,verified_plan:plan,metrics:rail.metrics});
  item.process_trial.recommended=true;
  for (const sum of ['70.000 đ','70.000 ₫','70000 đồng','70 000đ']) {
    plan.current_title = `OnePay thiếu ${sum} phí giao hàng ở 2/8 đơn`;
    for (const html of [view(),view('plan'),channelBoard(item,'Website')]) {
      const title = html.match(/data-plan-current><h3>(.*?)<\/h3>/)[1];
      assert.equal(title.replace(/<[^>]+>/g,''),plan.current_title);
      assert.ok(title.includes(`<span class="rb-sum">${sum}</span>`));
      assert.doesNotMatch(html,/class="rb-figure"/);
      assert.match(html,/Doanh thu nhóm<\/dt><dd>1.947.000 ₫/);
    }
  }
  for (const phrase of ['170.000 đ','70.000 đơn','70.000 điểm','70.000']) {
    plan.current_title = `Đối chiếu ${phrase} <img>`;
    assert.match(view(),/data-plan-evidence>Thiếu <span class="rb-sum">70.000 ₫<\/span> ở 2\/8 đơn/);
    assert.doesNotMatch(view(),/<img>/);
  }
  for (const [title,expected] of [
    ['OnePay thiếu 70.000 đồng phí giao hàng','2/8 đơn'],
    ['OnePay thiếu phí giao hàng ở 2/8 đơn','Thiếu 70.000 ₫'],
    ['OnePay thiếu phí giao hàng ở 12/8 đơn','Thiếu 70.000 ₫ ở 2/8 đơn'],
  ]) {
    plan.current_title = title;
    for (const html of [view(),view('plan'),channelBoard(item,'Website')]) {
      assert.equal(html.match(/data-plan-evidence>(.*?)<\/p>/)[1].replace(/<[^>]+>/g,''),expected);
    }
  }
});

test('both roles separate the exact issue, scoped accounting evidence, reviewed benefit and risk',()=>{
  const {item,rail,signal,view} = channelData();
  const focus = {method:'VIETQR',partner:'VIETQR'};
  Object.assign(signal,{code:'REFUND_NOT_SYNCED',dimension:'accounting_adjustment',amount_vnd:278000});
  Object.assign(rail,focus);
  const plan = {...approved,...focus,channel:item.channel,code:signal.code,
    current_title:'Khách đã nhận tiền hoàn nhưng doanh thu VietQR vẫn bị tính dư',
    title:'Đối chiếu các khoản hoàn',owner:'So sánh các khoản hoàn với sổ.',
    impact:'Điều chỉnh 278.000 đ doanh thu ghi dư.',comparison:'Sổ phản ánh đúng tiền hoàn, số dư ngân hàng giữ nguyên.',
    tradeoff:'Ghi nhận hai lần có thể làm giảm doanh thu sai.',measure:'Đếm khoản hoàn chưa ghi sổ.'};
  Object.assign(item,{source:'ai',decision:'process_change',focus_segment:focus,verified_plan:plan,
    process_trial:{...signal,...focus,total:8,recommended:true}});
  for (const html of [view(),view('plan'),channelBoard(item,'Website')]) {
    const current = html.match(/data-plan-current>([\s\S]*?)<\/div>/)[1];
    assert.ok(current.startsWith('<h3>'+plan.current_title+'</h3>'));
    assert.match(current,/<\/h3>\s*<p [^>]*data-plan-evidence>Lệch sổ <span class="rb-sum">278.000 ₫<\/span> ở 2\/8 đơn/);
    assert.equal(current.match(/278\.000/g).length,1);
    assert.equal(current.match(/2\/8 đơn/g).length,1);
    assert.doesNotMatch(current,/Mất|Thiếu|Thu thừa/);
    assert.match(html,/rb-benefits"><b>Lợi ích<\/b>[\s\S]*data-plan-impact>Điều chỉnh <span class="rb-sum">278.000 đ<\/span> doanh thu ghi dư\./);
    assert.ok(html.includes('<li data-plan-comparison>'+plan.comparison+'</li>'));
    assert.ok(html.includes('<b>Rủi ro</b><ul><li data-plan-tradeoff>'+plan.tradeoff+'</li>'));
  }
  plan.impact='Sổ phản ánh đúng các khoản đã hoàn.';
  for (const html of [view(),channelBoard(item,'Website')]) {
    assert.ok(html.includes('<li data-plan-impact>'+plan.impact+'</li>'));
  }
});

test('only a scoped, catalog-backed VPBank alternative gets an official source link',()=>{
  const {item,view} = channelData();
  const focus = {method:'CARD',partner:'ONEPAY'};
  const ref = {product:'MerchantQR',source:bankReferences.MerchantQR.url,as_of:'2026-01-01',
    fit:'different_payment_flow',alternative_method:'VIETQR'};
  const plan = {...approved,...focus,channel:'WEB',code:item.process_trial.code,title:'Duyệt từng lô',
    owner:'Đối chiếu các khoản thiếu.',impact:'Giảm sai lệch.',measure:'Đếm số lô còn sai.',
    vpbank:'MerchantQR áp dụng cho nhóm QR khác. <a href="https://example.com/">Xem</a>',vpbank_reference:ref};
  Object.assign(item,{source:'ai',decision:'process_change',focus_segment:focus,verified_plan:plan});
  item.process_trial.recommended=true;
  const pages = () => [view(),view('plan'),channelBoard(item,'Website')];
  for (const html of pages()) {
    assert.ok(html.includes('data-plan-vpbank-source href="'+ref.source+'" target="_blank" rel="noopener noreferrer"'));
    assert.match(html,/Nguồn VPBank · MerchantQR · 01\/01\/2026/);
    assert.doesNotMatch(html,/<a href="https:\/\/example.com/);
  }
  for (const patch of [{fit:'same_payment_flow'},{product:'Other'},{alternative_method:'COD'},{as_of:'invalid'},
         {source:'javascript:alert(1)'},{source:ref.source+'?redirect=bad'},{source:'https://www.vpbank.com.vn@fake.example/'}]) {
    plan.vpbank_reference={...ref,...patch};
    for (const html of pages()) {
      assert.match(html,/MerchantQR áp dụng cho nhóm QR khác/);
      assert.doesNotMatch(html,/data-plan-vpbank-source/);
    }
  }
  plan.vpbank_reference=ref;
  delete plan.vpbank;
  for (const html of pages()) assert.doesNotMatch(html,/data-plan-vpbank/);
});

test('fallback and keep preserve the observations without selecting or authoring a process change',()=>{
  const {item,view} = channelData();
  item.source = 'fallback';
  item.decision = null;
  item.process_trial.recommended = false;
  item.plan_vi = {title:'Nội dung bị chặn'};
  item.approved_rationale = 'Nội dung bị chặn';
  const html = view('plan');
  assert.match(html,/70.000 ₫ ở 2\/8 đơn[\s\S]*Chưa có đề xuất đã duyệt/);
  assert.match(html,/name="decision"[\s\S]*value="process_change"/);
  assert.doesNotMatch(html,/Nội dung bị chặn|Đề xuất AI|data-copy-request|value="process_change" selected|Ngăn bỏ sót/);
  item.source='ai';
  item.decision='keep';
  item.focus_segment={method:'CARD',partner:'ONEPAY'};
  item.approved_rationale='Chưa đủ số liệu để đổi cách thu.';
  for (const page of [view(),view('plan')]) {
    assert.match(page,/Giữ cách thu hiện tại[\s\S]*Chưa đủ số liệu để đổi cách thu/);
    assert.doesNotMatch(page,/Nội dung bị chặn|value="process_change" selected|data-copy-request|Ngăn bỏ sót/);
  }
  item.focus_segment={method:'CASH',partner:'CASH'};
  assert.doesNotMatch(view().split('</section>')[0],/Chưa đủ số liệu để đổi cách thu/);
  assert.match(view(),/Tiền mặt[\s\S]*Chưa đủ số liệu để đổi cách thu/);
});

test('exact approved scope leads the overview and stays isolated from other causes, fees and manual decisions',()=>{
  const {item,rail,signal,metric,view} = channelData();
  const plan = {...approved,channel:'WEB',method:'CARD',partner:'ONEPAY',code:'SHIPPING_OMITTED',title:'Tiêu đề duyệt',
    owner:'Nội dung duyệt',impact:'Lợi ích duyệt',measure:'Phép đo duyệt'};
  Object.assign(item,{source:'ai',decision:'process_change',focus_segment:{method:'CARD',partner:'ONEPAY'},
    verified_plan:plan,options:['add','process_change','keep']});
  item.process_trial.recommended=true;
  rail.causes.unshift({...signal,code:'FEE_OVERCHARGE',amount_vnd:80000});
  item.alternatives=[{decision:'add',eligible:true,basis:'owner_scenario',cost_vnd:5000,benefit_vnd:105000,net_benefit_vnd:100000}];
  assert.match(view(),/70.000 ₫[\s\S]*Tiêu đề duyệt/);
  assert.doesNotMatch(view(),/80.000 ₫|100.000 ₫/);
  assert.equal(view('plan').match(/data-verified-plan/g)?.length,1);
  assert.doesNotMatch(trialPlan(item,'Website','Store',{channels:[metric]},'add'),/Nội dung duyệt|Phép đo duyệt/);
  assert.doesNotMatch(trialPlan(item,'Website','Store',{channels:[metric]},'keep'),/Nội dung duyệt|Phép đo duyệt/);
  item.decision='add';
  item.verified_plan={...plan,code:null};
  item.alternatives.push({...item.alternatives[0],decision:'drop',net_benefit_vnd:200000,benefit_vnd:205000});
  item.options.push('drop');
  assert.match(view(),/100.000 ₫[\s\S]*Tiêu đề duyệt/);
  assert.doesNotMatch(view(),/200.000 ₫|70.000 ₫|80.000 ₫/);
  assert.equal(view('plan').match(/data-verified-plan/g)?.length,1);
  item.verified_plan.partner='OTHER';
  assert.doesNotMatch(view('plan'),/Tiêu đề duyệt|data-verified-plan/);
});

test('a fee comparison is separate from the cause and appears only once per observed cohort',()=>{
  const {item,signal,rail,view} = channelData();
  const fee={basis:'observed',value:207.7928,numerator:44717,denominator:2152000,sample_size:8};
  rail.metrics.effective_fee_bps=fee;
  item.vpbank={channel:'WEB',product:'EcomPay',method:'CARD',partner:'ONEPAY',status:'incomplete',
    sources:['Snapshot'],fee_reference:bankReferences.EcomPay,incumbent_fee_bps:fee};
  rail.causes.push({...signal,code:'FEE_OVERCHARGE',amount_vnd:5400});
  assert.match(view(),/Chưa có đề xuất đã duyệt/);
  assert.doesNotMatch(view(),/VPBank|17\.653|27\.064|44\.717|vp-strip/);
  const html=view('plan');
  assert.equal(html.match(/oc-cost-comparison/g)?.length,1);
  const [issues,prices]=html.split('oc-cost-comparison');
  assert.doesNotMatch(issues,/VPBank|17\.653|27\.064|44\.717|vp-strip/);
  assert.match(prices,/OnePay[\s\S]*44\.717[\s\S]*VPBank[\s\S]*17\.653[\s\S]*27\.064/);
  assert.doesNotMatch(prices.split('</section>')[0],/70\.000|giao hàng/);
  rail.metrics.effective_fee_bps={...fee,sample_size:7};
  assert.doesNotMatch(view('plan'),/oc-cost-comparison/);
});

test('a single delayed payout, missing credits and partial receipts cannot establish recurring late arrivals',()=>{
  const {rail,view} = channelData();
  rail.causes=[];
  Object.assign(rail.timing,{first_on_time_orders:5,first_late_orders:2,no_receipt_orders:1,late_events:1});
  assert.doesNotMatch(view(),/rb-channel/);
  rail.timing.late_events=2;
  assert.match(view(),/2\/8 đơn có tiền về trễ/);
  assert.doesNotMatch(view(),/70.000|phí giao hàng/);
  rail.timing.first_late_orders=null;
  assert.doesNotMatch(view(),/rb-channel/);
});

test('positive eligible scenarios are separate financial comparisons and do not create advice',()=>{
  const {metric,item,rail,view} = channelData();
  rail.causes=[];
  item.options=['keep','add','drop'];
  const a={decision:'add',eligible:true,basis:'owner_scenario',cost_vnd:5000,benefit_vnd:15000,net_benefit_vnd:10000};
  for (const delta of [{eligible:false},{cost_vnd:null},{cost_vnd:1},{basis:'incomplete'},
                       {cost_vnd:15000,net_benefit_vnd:0},{cost_vnd:15001,net_benefit_vnd:-1}]) {
    item.alternatives=[{...a,...delta}];
    assert.deepEqual(improvements(metric,item),[]);
  }
  item.alternatives=[a,{...a,decision:'drop',cost_vnd:10000,net_benefit_vnd:5000}];
  assert.match(view(),/10.000 ₫[\s\S]*Bổ sung kênh/);
  assert.doesNotMatch(view(),/Ngừng một kênh/);
  item.alternatives[1]={...a,decision:'drop'};
  assert.match(view('plan'),/Bổ sung kênh[\s\S]*Ngừng một kênh/);
  assert.doesNotMatch(view('plan'),/Đề xuất AI|data-verified-plan|data-copy-request/);
});

test('bank advice stays scoped to verified services and the matching repeated cohort',()=>{
  const {item,view} = channelData();
  const bank={channel:'WEB',partner:'ONEPAY',method:'CARD',product:'EcomPay',as_of:'2026-12-07'};
  item.process_trial.service_check={...bank,question_vi:'Mẫu bảng kê có tách phí giao hàng?'};
  Object.assign(item,{source:'ai',service_reference:bank,vpbank:bank,vpbank_comparisons:[bank],
    narrative:{vpbank_note_vi:{source:'ai'}},vpbank_note_vi:'Chưa có báo giá riêng <img>.'});
  assert.doesNotMatch(view('plan'),/Góc nhìn AI|&lt;img&gt;|tách phí giao hàng|data-plan-vpbank/);
  assert.doesNotMatch(view(),/Mẫu bảng kê|Góc nhìn AI|<img>/);
  item.service_reference={...bank,method:'COD'};
  item.process_trial.service_check={...bank,channel:'POS',question_vi:'Sai phạm vi'};
  assert.doesNotMatch(view('plan'),/Góc nhìn AI|Sai phạm vi/);
});

test('overview omits store-wide tables and keeps timing only in the individual channel', () => {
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
  const overview = prevention(metrics, recs, metrics.channels[1].channel, 'Cửa hàng');
  assert.doesNotMatch(overview,/oc-compare|rb-store|oc-timing|data-compare|So sánh các kênh|Tuổi khoản thiếu/);
  const html = prevention(metrics, recs, metrics.channels[0].channel, 'Cửa hàng','plan');
  assert.match(html, /Gồm đơn còn thiếu &amp; chưa về/);
  assert.match(html, /0–5 ngày<\/span>0 ₫[\s\S]*6–20 ngày<\/span>900 ₫[\s\S]*Trên 20 ngày<\/span>78.000 ₫<small>2 đơn/);
  assert.doesNotMatch(html, /8\/8 đơn<|Các đơn chưa nhận đủ nằm ngoài mẫu/);
  assert.doesNotMatch(html, /3\/13 đơn có vấn đề/);
  assert.match(html, /80%<small>8\/10 đơn/);
  assert.doesNotMatch(html, /0–3 ngày<small>12 đơn|data-index="1" aria-pressed="false"/);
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

test('owner overview and channel plan keep the evidence and discard hypothetical projections', () => {
  const { metrics, recs } = sample();
  const item = recs.items[1];
  item.metrics = {
    match_rate: { numerator: 6, denominator: 8 },
    open_shortfall_vnd: { value: 70000 },
    sales_revenue_vnd: { value: 1947000, sample_size: 8 },
  };
  item.focus_segment = { method:'CARD', partner:'ONEPAY' };
  item.process_trial = {...item.focus_segment, code:'SHIPPING_OMITTED', amount_vnd:70000, affected:2,
    total:8, events:2, event_unit:'lô đối soát', dimension:'merchant_cash_shortfall', recommended:true};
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
  for (const text of ['70.000 ₫','25%','2/8 đơn','2 lô thanh toán','#owner-prevention/marketplace/plan'])
    assert.ok(view.includes(text), text);
  assert.doesNotMatch(view, /<form|Lưu chiến lược|20.289 ₫|18.915 ₫|Cần thêm 1 đơn|data-adviser|data-strategy-tracking/);
  const plan = prevention(metrics,recs,item.channel,'Cửa hàng','plan');
  assert.match(plan, /Lưu chiến lược/);
  assert.match(plan, /70.000 ₫/);
  assert.doesNotMatch(plan, /Kịch bản giả định|Thử mức phí|Doanh thu mục tiêu|20.289 ₫|18.915 ₫|data-choice/);
  for (const legacy of ['fees','growth'])
    assert.equal(prevention(metrics,recs,item.channel,'Cửa hàng',legacy), plan);
  item.stale = true;
  const stale = prevention(metrics,recs,item.channel,'Cửa hàng','plan');
  assert.doesNotMatch(stale, /Lưu chiến lược|70.000 ₫|18.915 ₫/);
  assert.match(stale, /Dữ liệu đã thay đổi/);
});

test('extended tools retain trial tracking and advice without extra fee or sales calculators', () => {
  const { metrics, recs } = sample();
  const item = recs.items[0];
  item.metrics = {sales_revenue_vnd:{value:1947000,sample_size:8}};
  item.scenarios = [{name:'base',status:'conditional',metrics:{
    annual_fee_savings_vnd:{value:18915},fee_delta_bps:{value:25},
  }}];
  const original = globalThis.window;
  try {
    globalThis.window = {Finora:{config:{extendedTools:true}}};
    const html = prevention(metrics,recs,'','Cửa hàng');
    assert.match(html, /data-strategy-tracking/);
    assert.match(html, /data-adviser/);
    assert.doesNotMatch(html, /Tính thử trước|Giả định về phí|Mục tiêu thử|18.915 ₫|\/(fees|growth)"/);
  } finally {
    if (original === undefined) delete globalThis.window;
    else globalThis.window = original;
  }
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

function bankPlan(overrides = {}, terms = {}) {
  const { metrics, recs } = sample();
  const channel = overrides.channel || 'WEB';
  const row = {
    channel, method:'CARD', partner:'ONEPAY', product:'EcomPay', status:'incomplete',
    comparison:'Kiểm tra phí.', when_better:'Cần báo giá riêng.', sources:['Hồ sơ sản phẩm (2026-12-07)'],
    public_terms:{kind:'tariff', title:'Biểu phí thẻ <web>', notes:['Phí <thử> chưa gồm VAT.'],
      url:'https://www.vpbank.com.vn/card.pdf#page=2', ...terms}, ...overrides,
  };
  const rail = {method:row.method, partner:row.partner, metrics:{
    effective_fee_bps:{value:120, sample_size:8, numerator:12000, denominator:1000000},
  }};
  Object.assign(metrics.channels[0], {channel, rails:[rail]});
  Object.assign(recs.items[0], {channel, focus_segment:rail, vpbank_comparisons:[row]});
  return prevention(metrics, recs, channel, 'Cửa hàng', 'plan');
}

test('VPBank public card fees and QR promotion are separate references, never prefilled offers', () => {
  const web = bankPlan();
  assert.match(web, /Biểu phí thẻ &lt;web&gt; · Tham khảo/);
  assert.match(web, /Phí &lt;thử&gt; chưa gồm VAT/);
  assert.match(web, /href="https:\/\/www\.vpbank\.com\.vn\/card\.pdf#page=2" target="_blank" rel="noopener noreferrer"/);
  const pos = bankPlan({channel:'POS', product:'POS/SmartPOS'},
    {title:'Biểu phí tại quầy', notes:['Thuê máy đã gồm VAT.'], url:'https://www.vpbank.com.vn/card.pdf#page=1'});
  assert.match(pos, /Biểu phí tại quầy · Tham khảo/);
  assert.match(pos, /Thuê máy đã gồm VAT/);
  assert.doesNotMatch(pos, /page=2/);
  const qr = bankPlan({channel:'POS', method:'VIETQR', product:'MerchantQR'},
    {kind:'promotion', title:'QR Payment năm 2026', notes:['Không mặc định áp dụng cho VietQR chuyển khoản.'],
      url:'https://www.vpbank.com.vn/uu-dai/sme/qr'});
  assert.match(qr, /QR Payment năm 2026 · Tham khảo/);
  assert.match(qr, /Không mặc định áp dụng cho VietQR chuyển khoản/);
  assert.doesNotMatch(qr, /name="foreign"/);
  for (const html of [web, pos, qr]) {
    assert.match(html, /Chưa có báo giá riêng/);
    assert.match(html, /Cần xác nhận mức hiện hành cho cửa hàng/);
    assert.match(html, /Phí và thời gian tiền về của VPBank chưa được xác nhận/);
    assert.equal(html.match(/Xem công bố của VPBank/g)?.length, 1);
    const form = html.match(/<form data-quote=.*?<\/form>/s)?.[0];
    assert.match(form, /Cần ngày báo giá/);
    assert.doesNotMatch(form, /<input[^>]+value=|Có thể thử trên nhóm/);
  }
});

test('mismatched, indirect or unsourced products cannot present tariffs or offer comparisons', () => {
  for (const overrides of [
    {status:'no_direct_equivalent'}, {sources:[]}, {sources:['']}, {method:'COD', product:'MerchantQR'},
    {method:'ESCROW'}, {method:'CASH'}, {product:'POS/SmartPOS'}, {partner:'VPBANK'},
  ]) {
    assert.doesNotMatch(bankPlan(overrides), /Xem công bố của VPBank|data-quote=|Tham khảo/);
  }
  for (const [row, terms] of [
    [{}, {url:'https://www.vpbank.com.vn.example.org/'}], [{}, {url:'javascript:void(0)'}],
    [{}, {kind:'promotion'}], [{}, {notes:[]}], [{method:'EWALLET'}, {}], [{method:'QR_GATEWAY'}, {}],
    [{method:'TRANSFER', product:'MerchantQR'}, {kind:'promotion'}],
  ]) {
    const html = bankPlan(row, terms);
    assert.doesNotMatch(html, /Xem công bố của VPBank|Biểu phí thẻ|javascript:|example\.org/);
    assert.match(html, /data-quote=/);
  }
});

test('keeping a channel and testing a process are both visible without inventing an AI plan', () => {
  const { metrics, recs } = sample();
  const item = recs.items[0];
  Object.assign(item, {
    source:'fallback', decision:'process_change', channel_decision:'keep', selected:null,
    focus_segment:{method:'CARD',partner:'ONEPAY'}, rationale:'Chưa có căn cứ đổi nhà cung cấp.',
    process_trial:{
      method:'CARD',partner:'ONEPAY',code:'SHIPPING_OMITTED',recommended:true,title:'Kiểm tra phí vận chuyển',
      affected:2,total:8,other_orders:6,events:2,event_unit:'lô đối soát',amount_vnd:70000,
      dimension:'merchant_cash_shortfall',accountant:'So cột phí <script>.',stop:'Dừng khi trễ chốt sổ.',
    },
  });
  const html = prevention(metrics, recs, item.channel, 'Cửa hàng', 'plan');
  for (const label of ['Giữ cách thu hiện tại','2/8 đơn','2 lô đối soát','70.000 ₫','Chưa có đề xuất đã duyệt'])
    assert.ok(html.includes(label),label);
  assert.doesNotMatch(html, /<script>|Đề xuất AI|So cột phí|trễ chốt sổ|Ngăn bỏ sót|Đo hiệu quả ở kỳ sau|Giao kế toán|data-review-task/);
});

test('owner timing never substitutes legacy received-only samples, ambiguous bands or in-transit balances', () => {
  const { metrics, recs } = sample();
  const row = metrics.channels[0];
  const bucket = { band:'0-5', unit:'business_days_after_grace', count:1, amount_vnd:123456789 };
  Object.assign(row, { on_time: { numerator:0, denominator:0, basis:'Tất cả đơn đến hạn' },
    on_time_count:73, on_time_samples:74, ageing:[bucket, bucket, {...bucket, band:'6-20', unit:'calendar_days'}] });
  const html = prevention(metrics, recs, row.channel, 'Shop', 'plan');
  assert.match(html, /Chưa có đơn đến hạn/);
  assert.doesNotMatch(html, /73\/74|123.456.789|NaN|undefined/);
  assert.match(prevention({ ...metrics, channels:[] }, { items:[] }, '', 'Shop'), /Chưa có đề xuất/);
});
