import test from 'node:test';
import assert from 'node:assert/strict';
import { accountantFixture } from './accountant-harness.mjs';

const sale = {
  id: 'ORD-00799', channel: 'TikTok', method_code: 'ESCROW', method: 'TikTok Shop', payment_status: 'Đã thanh toán',
  payable: 1332000, received_vnd: 1248160, expected_net_vnd: 1248160,
  money_state: 'received', books_state: 'mismatch', books_gap_vnd: 137200, case_key: 'BOOKS-COMMISSION_NOT_ACCRUED',
  book_issues: [{ title: 'Chưa ghi hoa hồng', gap_vnd: 137200 }], items: [], journey: [], refunds: [],
  payments: [{ id: 'PAY-000797', txn_ref: 'TXN-000789' }],
  settlements: [{ id: 'STL-00635', bank: [{ id: 'BNK-000525' }], lines: [{ id: 'L1' }] }],
};

test('Same order has both money and ledger status, searchable by grouped evidence', () => {
  const { finora } = accountantFixture();
  finora.state.store = {shop: () => ({ orderFacts: {[sale.id]: sale} })};
  const { orderStatus, accountant } = finora.views;
  for (const html of [orderStatus.peek(sale), orderStatus.full(sale), orderStatus.lookup(sale, '<img>')]) {
    assert.match(html, /Đã nhận/);
    assert.match(html, /Lệch sổ/);
    assert.ok(html.includes('137.200đ') && html.includes('1.248.160đ'));
    assert.doesNotMatch(html, /Không có vấn đề|<img>/);
  }
  const queue = [{case_key: sale.case_key, order_ids: [sale.id], money_state: 'books_only', status:'open'}];
  for (const value of [sale.id, 'txn-000789', 'STL-00635', 'BNK-000525']) {
    assert.equal(accountant.filtered(queue, value, 'books').length, 1);
  }
});

test('Advisory sections accept custom headings, retain relevant evidence and cannot inject markup or actions', () => {
  const { finora } = accountantFixture();
  const data = {
    case: {primary_code:'CUSTOM', money_state:'short', summary:'Đối chiếu đơn'},
    status:'awaiting_approval', approvals:[], evidence:{'payments:PAY-000797':{}},
    proposal:{ source:'ai', narrative:{rationale_vi:{source:'ai'}}, rationale:'Xem lần ghi nhận thứ hai.',
      advisory_sections: [
        { title:'Hỏi bộ phận giao nhận', body:'So mã thanh toán với phiếu giao hàng.',refs:['payments:PAY-000797','payments:OTHER'] },
        { title:'Một hướng khác', body:'<button data-action="anything">Gửi</button>',refs:[] },
        null,
      ] },
    report:{claims:[{stance:'contradicting',statement:'Khác giờ giao hàng',ref:'payments:PAY-000797'}]},
  };
  const render = () => finora.views.accountantProposal.suggest(data,sale);
  const html = render();
  assert.match(html, /Đề xuất AI/);
  assert.match(html, /Điểm cần kiểm chứng/);
  assert.match(html, /Hỏi bộ phận giao nhận/);
  assert.match(html, /Một hướng khác/);
  assert.match(html, /data-ref="payments:PAY-000797"/);
  assert.doesNotMatch(html, /payments:OTHER|data-action="anything"/);
  data.proposal.source = 'fallback';
  assert.doesNotMatch(render(), /Đề xuất AI|Hỏi bộ phận giao nhận/);
  assert.match(render(), /Đề xuất theo quy tắc/);
});

test('Refund requires checking the gateway and the version before any write', async () => {
  const { finora } = accountantFixture();
  const reviewed = {case:{case_key:'ORD-00373',customer_money:true,release_id:'A'},proposal:{version:1,proposal_id:'P'},
    status:'awaiting_approval', approvals:[]};
  const request = async (url,body) => {
    assert.equal(body, undefined);
    return reviewed;
  };
  const run = options => finora.views.accountantCase.execute(request,'MCH-011','ORD-00373',options);
  await assert.rejects(run({reviewed}), {status:400});
  await assert.rejects(run({reviewed:{...reviewed, proposal:{version:0}}}), {status:409});
  const order = {...sale,refund_due_vnd:931000,refunds:[{status:'pending'}]};
  const html = finora.views.accountantProposal.suggest(reviewed,order);
  assert.match(html,/value="clear"\s+disabled/);
  assert.equal((html.match(/name="refund-status"/g)||[]).length,5);
});

test('Refund signature requires every remaining allocation from the reviewed release', () => {
  const {finora} = accountantFixture();
  const {verification, preview, refundable} = finora.views.accountantProposal;
  const transactions = [
    {payment_id:'P1', provider_txn_id:'T1', amount_vnd:31},
    {payment_id:'P2', provider_txn_id:'T2', amount_vnd:90},
  ];
  const balance = {release_id:'A',status:'open',pending_vnd:0,remaining_vnd:121,max_new_request_vnd:121,transactions};
  const order = {...sale, refund_due_vnd:121, refund_balance:balance};
  const data = {case:{case_key:sale.id,release_id:'A',refund_balance:balance},proposal:{recoverable_vnd:121,amount_basis:'gross'}};
  const values = {transaction:'T1','transaction-1':'T2',verification:'TS-123'};
  const html = preview(order,'clear');
  assert.match(html,/P1.*31đ.*T1.*P2.*90đ.*T2/s);
  assert.doesNotMatch(html,/TXN-000789/);
  assert.deepEqual(verification(order,data,values).transactions,transactions);
  for (const patch of [{'transaction-1':undefined},{transaction:'TXN-000789'},{verification:'TS-0901234567'}])
    assert.throws(() => verification(order,data,{...values,...patch}));
  for (const patch of [{release_id:'B'},{status:'unverified'},{pending_vnd:5},{max_new_request_vnd:0}])
    assert.equal(refundable({...order,refund_balance:{...balance,...patch}},data).length,0);
});

test('Marketplace payout explains subsidy and fees without inferring missing payment data', () => {
  const { finora } = accountantFixture();
  const order = {...sale, primary_code:'PAYOUT_NETTING',components:{sale:162000,platform_subsidy:20000},
    payments:[{...sale.payments[0],amount_vnd:142000,fee_vnd:35900,net_vnd:146100}]};
  const html = finora.views.orderStatus.payments(order);
  assert.match(html,/142\.000đ.*Tiền bán hàng.*162\.000đ.*Trợ giá sàn.*20\.000đ.*-35\.900đ.*Dự kiến trước phạt.*146\.100đ/s);
  delete order.components;
  assert.doesNotMatch(finora.views.orderStatus.payments(order), /Trợ giá sàn|Sau phí 146/);
});

test('Partial collection distinguishes the original due amount and remaining debt', () => {
  const { finora } = accountantFixture();
  const partial = {...sale, primary_code:'PARTIAL_PAYMENT', payable:503000, collected_vnd:403000, amount_at_stake_vnd:100000};
  const html = finora.views.orderStatus.amounts(partial);
  assert.match(html,/Khách phải trả.*503\.000đ.*Khách đã trả.*403\.000đ.*Còn nợ.*100\.000đ/s);
  assert.equal(finora.views.orderStatus.money(null),'Chưa rõ');
  assert.equal(finora.views.orderStatus.money(0),'0đ');
});

test('Cancelled marketplace sale shows the original value and routes refund verification to the marketplace', () => {
  const { finora } = accountantFixture();
  const order = { ...sale, primary_code: 'CANCEL_NOT_REFUNDED', method_code: 'ESCROW', payable: 923000,
    refund_due_vnd: 923000, collected_vnd: 923000, refunds: [] };
  const data = { case: { customer_money: true }, proposal: { version: 1 }, status: 'awaiting_approval', approvals: [] };
  const advice = finora.views.accountantProposal.suggest(data, order);
  assert.match(advice, /Đã có yêu cầu hoàn trên sàn chưa/);
  assert.match(advice, /Sàn báo hoàn đủ/);
  for (const compact of [false, true]) {
    const html = finora.views.orderStatus.amounts(order, compact);
    assert.match(html, /Giá trị trước hủy.*923\.000đ.*Phải hoàn khách/s);
    assert.doesNotMatch(html, /Khách phải trả|Phải nhận sau phí/);
  }
});
