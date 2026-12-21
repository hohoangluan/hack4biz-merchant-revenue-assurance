import test from 'node:test';
import assert from 'node:assert/strict';
import { caseBoard, channelBoard, approvalBoard, portfolio } from '../../src/frontend/public/js/components/recommendation-board.js';

const people = [{account_id:'a',name:'Mai',roles:{store:'accountant'}},
  {account_id:'b',name:'Hà',roles:{store:'owner'}},{name:'Private',roles:{foreign:'owner'}}];
const board = {template:'wait',wording:'cautious',emphasis:'timing',blocks:['timing','approval'],refs:['payments:local']};
const data = {case:{merchant_id:'store',case_key:'A',money_state:'in_transit',amount_at_stake_vnd:73000},
  proposal:{source:'ai',case_key:'A',action_kind:'wait_and_recheck',amount_basis:'none',recoverable_vnd:0,
    recheck_on:'2026-12-04',approval_requirement:{approvers_required:0},board},evidence:{'payments:local':{}}};
const render = changes => caseBoard({...data,proposal:{...data.proposal,...changes}},people,'a');

test('a monitored transfer with no current proposal only shows live evidence and its review date',()=>{
  const item = {status:'watching',case:{...data.case,recheck_on:'2026-12-04'},proposal:null,
    evidence:{'cod_shipments:current':{}},prior_proposal:{source:'ai',recoverable_vnd:999999}};
  const html=caseBoard(item);
  assert.match(html,/Kiểm tra lại 04\/12\/2026/);
  assert.match(html,/cod_shipments:current/);
  assert.doesNotMatch(html,/999.999|ký|Đề xuất AI/);
  assert.equal(caseBoard({...item,status:'resolved'}),'');
  assert.equal(caseBoard({...item,case:{...item.case,evidence_hold:true}}),'');
  assert.equal(caseBoard({...item,evidence:{}}),'');
});

test('inline facts are local and waiting cannot become a loss or a payment', () => {
  const html = render({});
  assert.match(html,/Chưa cần xử lý · Kiểm lại 04\/12/);
  assert.match(html,/73.000 ₫[\s\S]*Kiểm tra lại[\s\S]*Không cần ký[\s\S]*Mai[\s\S]*payments:local/);
  assert.doesNotMatch(html,/Private|tổn thất/);
  assert.equal(render({merchant_id:'foreign'}),'');
  assert.equal(render({case_key:'foreign'}),'');
  assert.equal(render({policy_stale:true}),'');
  assert.doesNotMatch(render({source:'fallback'}),/Đề xuất AI/);
});

test('a checked recovery rationale replaces generic prose only for a passed, AI-authored field', () => {
  const row = {rationale:'Đang chờ 73000 đ qua <cổng>.',narrative:{rationale_vi:{source:'ai'}},
    decision_review:{verdict:'pass',blocking:false}};
  assert.match(render(row),/Đang chờ <span class="rb-sum">73000 đ<\/span> qua &lt;cổng&gt;\./);
  for (const change of [{decision_review:null},{decision_review:{verdict:'block',blocking:true}},
    {narrative:{rationale_vi:{source:'fallback'}}},{source:'fallback'}]) {
    assert.doesNotMatch(render({...row,...change}),/73000 đ|&lt;cổng&gt;|<cổng>/);
  }
});

test('unknown blocks, links, fabricated values and foreign refs never render', () => {
  for (const patch of [{refs:['payments:foreign']},{blocks:['__proto__']},{template:'refund'},
    {wording:'<img src=x>'},{blocks:null},{emphasis:'https://bad.site'},{amount:980017,approver:'Private'}]) {
    const html = render({board:{...board,...patch}});
    assert.doesNotMatch(html,/foreign|__proto__|refund|img|https|980017|Private|bad.site/);
    assert.match(html,/73.000 ₫/);
    assert.match(html,/Không cần ký/);
  }
});

test('penalty evidence pairs the actual line and on-time order without inferring carrier handover', () => {
  const code = 'PAYOUT_NETTING', line = 'settlement_lines:fine', order = 'sales_orders:A';
  const delivery = {code,hypothesis:'late_delivery',observed:'on_time',source_refs:[order],
    comparison:{actual:'2026-05-01T10:10:00+07:00',promised:'2026-05-01T10:44:00+07:00'}};
  const handover = {code,hypothesis:'late_handover',observed:'unknown',applicability:'unresolved',
    required_evidence:['scan','promise'],missing_evidence:['scan','promise']};
  const report = {case_key:'A',merchant_id:'store',release_id:'R',trace:{
    counterevidence:[{kind:'penalty',source_refs:[line]}],hypothesis_tests:[delivery,handover]}};
  const item = {case:{...data.case,release_id:'R',primary_code:code,partner_name:'Sàn A'},
    proposal:{...data.proposal,action_kind:'request_data',board:{...board,template:'evidence',wording:'direct'}},
    evidence:{'settlement_lines:sale':{},'settlement_lines:fee':{},...data.evidence,[order]:{},[line]:{}},report};
  const html = caseBoard(item);
  assert.match(html,/Đề nghị Sàn A bổ sung chứng từ/);
  assert.match(html,/sớm hơn cam kết 34 phút.*Chưa có giờ bàn giao cho hãng/);
  assert.match(html,/settlement_lines:fine · sales_orders:A/);
  assert.doesNotMatch(html,/settlement_lines:(sale|fee)|payments:local/);
  for (const patch of [{report:null},{report:{...report,release_id:'older'}},{evidence:{[line]:{}}},
    {report:{...report,trace:{...report.trace,hypothesis_tests:[{...delivery,comparison:null}]}}}]) {
    const fallback = caseBoard({...item,...patch});
    assert.match(fallback,/Kiểm tra căn cứ tính phạt/);
    assert.doesNotMatch(fallback,/sớm hơn|Chưa có giờ bàn giao|settlement_lines:(sale|fee)/);
  }
  handover.applicability = 'not_applicable';
  assert.doesNotMatch(caseBoard(item),/Chưa có giờ bàn giao/);
});

test('owner gets actual signer, book controls and verified amount', () => {
  const html = approvalBoard({merchant_id:'store',case_key:'A',first:{actor:'a',name:'Mai'},owner_name:'Hà',
    source:'fallback',next_action:'book_correction',reason:'books_change',amount_vnd:60000,amount_basis:'net'});
  assert.match(html,/Theo quy tắc[\s\S]*60.000 ₫[\s\S]*Có sửa sổ[\s\S]*Mai → Hà/);
});

test('channel requires exact rail. Gross refunds never come from net ageing', () => {
  const row = {source:'fallback',channel:'WEB',decision:'keep',focus_segment:{method:'CARD',partner:'A'},
    vpbank:{channel:'WEB',method:'CARD',partner:'B',product:'Foreign'},
    segments:[{shortfall_ageing_vnd:{'0-5':0,'6-20':0,'>20':15000,unknown:0},
      excess_ageing_vnd:{'0-5':0,'6-20':0,'>20':0,unknown:70000}}]};
  assert.doesNotMatch(channelBoard(row,'Website'),/Foreign|Đề xuất AI/);
  assert.equal(channelBoard({...row,stale:true},'Website'),'');
  assert.match(portfolio([row],1),/Đã đối chiếu 1 kênh[\s\S]*15.000 ₫[\s\S]*Thừa 70.000 ₫/);
  assert.doesNotMatch(portfolio([row],1), /Kiểm tra tiền khách trước|Giữ 1 kênh/);
  assert.doesNotMatch(portfolio([row],2),/15.000|70.000|Giữ 2/);
});
