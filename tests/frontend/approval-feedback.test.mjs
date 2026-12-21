import assert from 'node:assert/strict';
import test from 'node:test';
import { accountantFixture } from './accountant-harness.mjs';
import * as boards from '../../src/frontend/public/js/components/recommendation-board.js';
import { approvals } from '../../src/frontend/public/js/views/owner-approvals.js';

function fixture(order = {}) {
  const {finora} = accountantFixture();
  const o = {id:'ORD-00655', method_code:'ESCROW', primary_code:'PAYOUT_NETTING', money_state:'short',
    amount_at_stake_vnd:15000, expected_net_vnd:146100, received_vnd:131100,
    payments:[], refunds:[], items:[], journey:[], settlements:[], ...order};
  o.order_id = o.id;
  finora.components.boards = boards;
  finora.state.store = {shop:() => ({orderFacts:{[o.id]:o}})};
  const data = {case:{...o, case_key:o.id, merchant_id:'M', release_id:'R', title:'Đối chiếu', partner_name:'Shopee'},
    orders:[o], evidence:{}, status:'awaiting_approval', approvals:[],
    proposal:{action_kind:'request_data', amount_basis:'none', recoverable_vnd:0, version:1, source:'ai',
      release_id:'R', approval_requirement:{approvers_required:1}}};
  return {finora, data, render:() => finora.views.accountantCase.render(data)};
}

test('internal reminders are explicit and keep the same verification draft and signature state', () => {
  const {finora,data,render} = fixture();
  finora.accountantApi.isMock = () => false;
  finora.demoPrincipals = [{account_id:finora.identity.id,name:'Mai',roles:{M:'accountant'}},
    {account_id:'other',name:'Khoa',role:'accountant'}, {account_id:'owner',name:'Hà',role:'owner'}];
  const before = JSON.stringify(data);
  assert.match(render(), /data-cmd="defer".*Để theo dõi/s);
  assert.equal(JSON.stringify(data), before);
  const board = {merchant_id:'M',release_id:'R',work:{assignments:{A:{version:1,due:'2026-12-05',
    case_key:'A',merchant_id:'M',recipient:'other',recipient_name:'Khoa',note:'Đối chiếu giờ bàn giao'}}}};
  const create = () => finora.views.dailyWork.create(board,{today:'2026-12-02'},{});
  assert.doesNotMatch(create().editor('A',true), /value="other"/);
  board.work.recipients = [{account_id:finora.identity.id,name:'Mai'},{account_id:'other',name:'Khoa'}];
  const daily = create();
  const form = daily.editor('A',true);
  assert.match(form, /value="other" selected.*2026-12-05.*Đối chiếu giờ bàn giao/s);
  assert.doesNotMatch(form, /value="owner"/);
  board.work.recipients = [];
  assert.equal(create().canSave,false);
  data.status = 'resolved';
  assert.doesNotMatch(render(), /data-cmd="defer"/);
});

test('a penalty needs evidence and shows zero requested in both the overview and signing bar', () => {
  const {data, render} = fixture();
  const html = render();
  assert.match(html, /Đã bị trừ 15\.000 ₫.*Yêu cầu thanh toán.*0 ₫/s);
  assert.match(html, /rv-side-foot.*Xác minh 15\.000đ · Yêu cầu trả 0đ.*Xem yêu cầu bổ sung chứng từ/s);
  assert.doesNotMatch(html, /Còn thiếu/);
  data.proposal.decision_review = {blocking:true, verdict:'review'};
  assert.match(render(), /Tạm dừng ký/);
  assert.doesNotMatch(render(), /data-cmd="execute"/);
});

test('without a model the penalty proof still targets the right line and customer delivery event', () => {
  const {data,render} = fixture({
    delivered_at:'2026-09-25T10:31:44+07:00',promise_deliver_by:'2026-09-25T10:51:44+07:00',
    settlements:[{id:'STL-00513',lines:[{id:'STL-00513-001',type:'sale',amount_vnd:162000},
      {id:'STL-00513-006',type:'penalty',amount_vnd:-15000}]}]});
  data.proposal.source = 'fallback';
  data.evidence = {'settlement_lines:STL-00513-001':{},'settlement_lines:STL-00513-006':{},'sales_orders:ORD-00655':{}};
  const board = () => render().match(/<section class="rb rb-case.*?<\/section>/s)[0];
  assert.match(board(), /Khách nhận sớm 20 phút.*giờ hẹn.*giờ bàn giao.*STL-00513-006.*sales_orders:ORD-00655/s);
  assert.doesNotMatch(board(), /STL-00513-001/);
  delete data.evidence['settlement_lines:STL-00513-006'];
  assert.doesNotMatch(board(), /Khách nhận sớm|STL-00513-006|STL-00513-001/);
});

test('a documented fee and a domestic card assumption have distinct proof and labels', () => {
  const fee = fixture({id:'ORD-00895', primary_code:'FEE_OVERCHARGE', amount_at_stake_vnd:20000,
    components:{payment_fee:-1848}, contract_id:'CTR-0005',
    settlements:[{id:'STL-00662', lines:[{id:'STL-00662-002', type:'payment_fee', amount_vnd:-21848}]}]});
  fee.data.evidence['settlement_lines:STL-00662-002'] = {};
  assert.match(fee.render(), /Phí thực trừ 21\.848đ − phí theo hợp đồng 1\.848đ = 20\.000đ.*CTR-0005.*STL-00662-002/s);
  const assumed = fixture({id:'ORD-00223', primary_code:'FEE_OVERCHARGE', expected_net_vnd:280966,
    rail_basis:'domestic_fallback', net_assumption:'Hai nguồn mâu thuẫn về loại thẻ.'});
  assert.match(assumed.render(), /Giả định thẻ nội địa.*280\.966đ.*Hai nguồn mâu thuẫn/s);
  assert.doesNotMatch(assumed.render(), /Còn thiếu/);
});

test('outdated advice, drafts and approvals do not appear after a new balance or a new release', () => {
  const {data,render} = fixture({primary_code:'DUPLICATE_CAPTURE', customer_money:true,
    refund_balance:{status:'open', original_vnd:931000, remaining_vnd:631000, settled_vnd:300000,
      pending_vnd:0, max_new_request_vnd:631000}});
  Object.assign(data.proposal,{action_kind:'refund', recoverable_vnd:931000, amount_basis:'gross',
    approval_requirement:{approvers_required:2}, rationale:'SUPERSEDED'});
  data.form = {message:'OLD-DRAFT'};
  data.approvals = [{actor:'previous',decision:'approve'}];
  for (const status of ['awaiting_approval','approved','resolved']) {
    data.status = status;
    assert.doesNotMatch(render(), /SUPERSEDED|OLD-DRAFT|previous|data-cmd="(execute|refund-preview)"/);
  }
  data.status = 'awaiting_approval';
  Object.assign(data.proposal,{recoverable_vnd:631000, release_id:'older'});
  assert.doesNotMatch(render(), /OLD-DRAFT|SUPERSEDED|rb-case/);
});

test('historical terms and context keep the signed version and escape user text', () => {
  const {data, render} = fixture();
  data.proposal.version = 2;
  data.proposal_history = [{version:1, action_kind:'request_data', decisions:[{decision:'approve',name:'Mai'}],
    review_basis:{terms:[{document:'Phụ lục',reference:'Điều 4',version:2,excerpt:'Mốc bàn giao <A>'}],
      knowledge:[{role:'context',ref:'KB-1@2',statement:'Ghi chú <script>'}]}}];
  const html = render();
  assert.match(html, /Lịch sử đề xuất.*Căn cứ của bản 1.*Điều 4.*Mốc bàn giao &lt;A&gt;.*KB-1@2.*Ghi chú &lt;script&gt;/s);
  assert.doesNotMatch(html, /Ghi chú <script>/);
});

test('a revoked first signature leaves a reason and only the return action available', () => {
  const html = approvals({items:[{merchant_id:'M', case_key:'A', proposal_version:2, amount_vnd:631000,
    next_action:'refund', first:{name:'Mai',valid:false,at:'2026-12-02'}, reason:'books_change'}]},0);
  assert.match(html, /Quyền của người ký đầu đã thay đổi/);
  assert.match(html, /data-ow="reject"/);
  assert.doesNotMatch(html, /data-ow="approve"/);
});

test('field provenance reports mixed sources and never prints an unknown fallback reason', () => {
  const plan = {narrative:{rationale_vi:{source:'fallback',reason:'ungrounded_number'},
    draft_message_vi:{source:'ai'}}};
  const mixed = boards.narrativeSources(plan,{trace:{narrative:{decision:'<opaque>'}}});
  assert.match(mixed, /Diễn giải điều tra.*dùng mẫu an toàn.*Lý do đề xuất.*số liệu thiếu căn cứ.*Thư nháp.*AI/s);
  assert.doesNotMatch(mixed, /opaque/);
  assert.match(boards.narrativeSources({...plan,revised_by:'ACC-MAI'}), /Thư nháp.*Người dùng chỉnh sửa/);
});
