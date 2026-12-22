import test from 'node:test';
import assert from 'node:assert/strict';
import { agentList, agentText, planText } from '../../src/frontend/public/js/components/agent-text.js';
import { accountantFixture } from './accountant-harness.mjs';

test('amounts stay with their currency and text cannot create markup or change the wording', () => {
  const raw = 'Xem <img src=x onerror="alert(1)"> & xem lại 70.000 đ.';
  const safe = 'Xem &lt;img src=x onerror=&quot;alert(1)&quot;&gt; &amp; xem lại <span class="rb-sum">70.000 đ</span>.';
  assert.equal(agentText(raw),safe);
  assert.equal(planText({current:raw,emphasis:[{field:'current',text:'Xem',style:'strong'}]},'current'),safe);
  assert.equal(agentList(['A & B','<script>']),'<ul class="ai-list"><li>A &amp; B</li><li>&lt;script&gt;</li></ul>');
  assert.equal(agentText('2/8 đơn, 70.000 đồng.'),'2/8 đơn, <span class="rb-sum">70.000 đồng</span>.');
  assert.equal(agentText(null),'');
});

test('approved recovery paragraphs and checklists preserve literal figures and escape untrusted data', () => {
  const { finora } = accountantFixture();
  const proposal = {source:'ai',decision_review:{verdict:'pass',blocking:false},
    narrative:{rationale_vi:{source:'ai'},'checklist_additions_vi.0':{source:'ai'}},
    rationale:'Cần đối chiếu 70000 đ.',advisory_sections:[{title:'Ghi chú',body:'Còn 2500 đ <img>.'}],
    checklist_additions_vi:['So chứng từ <gốc>.']};
  const data = {case:{money_state:'short',primary_code:'CUSTOM'},proposal,status:'awaiting_approval',
    evidence:{},approvals:[]};
  const html = finora.views.accountantProposal.suggest(data,null);
  assert.match(html,/Cần đối chiếu <span class="rb-sum">70000 đ<\/span>/);
  assert.match(html,/Còn <span class="rb-sum">2500 đ<\/span> &lt;img&gt;/);
  assert.match(html,/<ul class="ai-list"><li>So chứng từ &lt;gốc&gt;\.<\/li><\/ul>/);
  assert.doesNotMatch(html,/70\.000|<img>|<gốc>/);
});

test('an allocation trial is shown as a trial with its reason, even when the AI prose is not', () => {
  const { finora } = accountantFixture();
  const trial = {basis:'simulation_only',mode:'stated',outcome:'ambiguous',summary:'Có 2 cách phân bổ cùng hợp lệ. Giữ 240.000 đ còn mở.',
    truncated:true,needed:['Biên lai của người trả <gốc>.'],alternatives:1,conflicts:[],batches:['Lô L1 ghi 383.000 đ.'],
    pairs:[{source:'bank_statement:B1',target:'payments:P1',status:'ambiguous',text:'Còn 1 khả năng khác <b>.'},
      {source:'bank_statement:B1',target:'outside_case',status:'ambiguous',text:'Khớp.'}]};
  const report = {source:'fallback',trace:{simulations:{'simulation:1':trial}},explanation:{accountant:'Giữ nguyên.'},
    claims:[],questions_for_accountant:[],missing_data:[]};
  const data = {case:{case_key:'CASE-A',release_id:'R',money_state:'short'},status:'open',approvals:[],evidence:{},report};
  const html = finora.views.accountantCase.render(data,'proof');
  assert.match(html,/Phép thử phân bổ/);
  assert.match(html,/Phép thử, không phải bằng chứng\. Sổ và số dư không thay đổi\./);
  assert.match(html,/Chưa phân định được[\s\S]*Giữ 240\.000 đ còn mở[\s\S]*Lô L1 ghi 383\.000 đ[\s\S]*chưa liệt kê hết/);
  assert.match(html,/Xem 2 cặp đã thử[\s\S]*data-ref="payments:P1"[\s\S]*&lt;b&gt;[\s\S]*Khoản ngoài hồ sơ/);
  assert.match(html,/người trả &lt;gốc&gt;/);
  assert.doesNotMatch(html,/simulation:1|outside_case|<gốc>/);
  report.trace = {};
  assert.doesNotMatch(finora.views.accountantCase.render(data,'proof'),/Phép thử/);
});

test('an investigation keeps the reviewed explanation, a conflicting claim and its reference together', () => {
  const { finora } = accountantFixture();
  const data = {case:{case_key:'CASE-A',release_id:'R',money_state:'short'},status:'open',approvals:[],
    evidence:{'payments:p1':{}},report:{source:'ai',trace:{decision_review:{verdict:'pass',blocking:false}},
      explanation:{accountant:'Còn thiếu 25000 đ. AI không có thêm phát hiện.'},
      claims:[{statement:'Đã thu 25000 đ <ảnh>.',stance:'contradicting',ref:'payments:p1'}],
      questions_for_accountant:['Có bảng kê không?'],missing_data:[]}};
  const html = finora.views.accountantCase.render(data,'proof');
  assert.match(html,/Còn thiếu <span class="rb-sum">25000 đ<\/span>\. AI không có thêm phát hiện\./);
  assert.match(html,/ai-list ai-conflict[\s\S]*Đã thu [\s\S]*&lt;ảnh&gt;[\s\S]*data-ref="payments:p1"/);
  assert.match(html,/<ul class="ai-list"><li>Có bảng kê không\?<\/li>/);
});

test('a checked allocation waits for the accountant, and names appear only in the legend', () => {
  const { finora } = accountantFixture();
  const trace = {decision_review:{verdict:'pass',blocking:false},proposed_links:[{total_vnd:730000,status:'needs_accountant',
    links:[{source:'bank_statement:B1',target:'payments:P1',order:'sales_orders:O1'},
      {source:'bank_statement:B1',target:'payments:P2',order:'sales_orders:O2'}],
    support:[{ref:'bank_statement:B1',quote:'tt 2 don <b>'}],
    checks:{placed:['2026-09-08T10:20:00+07:00'],booked:['2026-09-17'],days:9,name_check:'other',rivals:['sales_orders:O3']}}]};
  const report = {source:'ai',trace,explanation:{accountant:'Người A trả hai đơn.'},claims:[],
    questions_for_accountant:[],missing_data:[]};
  const data = {case:{case_key:'CASE-A',release_id:'R',money_state:'unknown'},status:'open',approvals:[],evidence:{},
    report,people:[{label:'Người A',name:'Lan <i>',refs:[]}]};
  const html = finora.views.accountantCase.render(data,'proof');
  assert.match(html,/Đề xuất ghép tiền/);
  assert.match(html,/Chờ kế toán xác nhận/);
  assert.match(html,/730\.000/);
  assert.match(html,/tt 2 don &lt;b&gt;/);
  assert.match(html,/Đặt 08\/09\/2026 10:20, tiền về 17\/09\/2026\. Sau 9 ngày/);
  assert.match(html,/Tên người chuyển khác người mua[\s\S]*1 đơn khác cùng số tiền còn chờ[\s\S]*sales_orders:O3/);
  assert.match(html,/Người A: Lan &lt;i&gt;/);
  trace.proposed_links[0].checks.name_check = '[redacted]';
  const older = finora.views.accountantCase.render(data,'proof');
  assert.match(older,/1 đơn khác cùng số tiền còn chờ/);
  assert.doesNotMatch(older,/Người trả/);
  assert.doesNotMatch(older,/Trừ của/);
  trace.proposed_links[0].links[1].target = 'cod_shipments:S2';
  assert.match(finora.views.accountantCase.render(data,'proof'),/Trả cho<\/dt>(?:(?!O2)[\s\S])*Trừ của<\/dt><dd>[\s\S]*sales_orders:O2/);
  const blocked = {...data,people:[],report:{...report,source:'fallback'}};
  assert.doesNotMatch(finora.views.accountantCase.render(blocked,'proof'),/Đề xuất ghép tiền|là ai/);
});

test('an open transfer lets the accountant show which money paid and how to recognise it', () => {
  const { finora } = accountantFixture();
  const teachable = {credits:[{ref:'bank_statement:B1',amount_vnd:300000,date:'2026-10-20',text:'cong trinh Phu Huu <b>'}],
    payments:[{ref:'payments:P1',order_id:'ORD-1',amount_vnd:300000,own:true},{ref:'payments:P2',order_id:'ORD-2',amount_vnd:300000,own:false}]};
  const data = {case:{case_key:'CASE-A',release_id:'R',money_state:'unknown'},status:'open',approvals:[],evidence:{},report:null,teachable};
  const view = finora.views.accountantCase;
  assert.match(view.render(data,'proof'),/Tôi đã tìm ra, chỉ cho Finora/);
  assert.doesNotMatch(view.render({...data,teachable:{}},'proof'),/chỉ cho Finora/);
  assert.doesNotMatch(view.render({...data,status:'resolved'},'proof'),/chỉ cho Finora/);
  const form = view.lessonForm(data);
  assert.match(form,/cong trinh Phu Huu &lt;b&gt;/);
  assert.match(form,/value="payments:P1" checked/);
  assert.doesNotMatch(form,/value="payments:P2" checked/);
  assert.match(view.LESSON_SAYS.conflict({existing:{statement:'A <i>'}}),/đính chính/);
});

test('a match by the clock says why each other bill was ruled out', () => {
  const { finora } = accountantFixture();
  const bill = (id, minutes, fit) => ({payment:`payments:${id}`,order:`sales_orders:O${id}`,minutes,fit});
  const trace = {decision_review:{verdict:'pass',blocking:false},proposed_links:[{total_vnd:85000,status:'needs_accountant',
    links:[{source:'bank_statement:B1',target:'payments:1',order:'sales_orders:O1'}],support:[],
    checks:{placed:['2026-10-06T18:44:00+07:00'],booked:['2026-10-06'],days:0,name_check:'other',rivals:['sales_orders:O2'],
      clock:{settled:'payments:1',basis:'shop_pace',pace:{payments:24,slowest:9},
        bills:[bill('1',3,'fits'),bill('2',47,'slower_than_ever'),bill('3',-20,'before_bill')]},
      recheck:{status:'closes',problems:[],orders:[{order:'sales_orders:O1'}],touched:[],others_tried:2,others_close:2}}}]};
  const report = {source:'ai',trace,explanation:{accountant:'Giờ chỉ còn một bill.'},claims:[],questions_for_accountant:[],missing_data:[]};
  const html = finora.views.accountantCase.render({case:{case_key:'CASE-T',release_id:'R',money_state:'unknown'},status:'open',approvals:[],
    evidence:{},report,people:[]},'proof');
  assert.match(html,/In bill lúc 18:44, tiền về sau 3 phút/);
  assert.match(html,/đã chờ 47 phút[\s\S]*24 lần, chậm nhất 9 phút[\s\S]*in sau khi tiền đã về/);
  assert.match(html,/Đối soát lại[\s\S]*Đơn nhận đủ tiền, đơn khác không đổi\. Còn 2 cách khác cũng đủ tiền/);
  assert.doesNotMatch(html,/Lời ghi/);
});

test('a proposal never hides the other ways: each shows its own rerun and can be chosen instead', () => {
  const { finora } = accountantFixture();
  const way = (order, reconciles) => ({orders:[`sales_orders:${order}`],taken_off:[],pairs:[['bank_statement:B1',`payments:${order}`]],tell:order,reconciles});
  const trace = {proposed_links:[],settling:{credits:['bank_statement:B1'],ways:[way('O1','closes'),way('O2','closes'),way('O3','fails')],total:9,
    chosen:0,gap:null,holder:'payer',ask:''}};
  const report = {source:'ai',trace,explanation:{accountant:'Ghép O1.'},claims:[],questions_for_accountant:[],missing_data:[]};
  const teachable = {credits:[{ref:'bank_statement:B1',amount_vnd:85000,date:'2026-10-06',text:'CK'}],payments:[]};
  const html = finora.views.accountantCase.render({case:{case_key:'CASE-W',release_id:'R',money_state:'unknown'},status:'open',approvals:[],
    evidence:{},report,people:[],teachable},'proof');
  assert.match(html,/9 cách ghép cùng đủ tiền/);
  assert.match(html,/Đối soát lại: không khép sổ/);
  assert.equal(html.split('Chọn cách này thay').length - 1, 2);
  assert.match(html,/Còn 6 cách khác chưa hiển thị/);
  // Beyond six, the rest are folded away but still there to choose.
  trace.settling = {...trace.settling, ways:Array.from({length:9},(_,i) => way(`O${i + 1}`,'closes'))};
  const many = finora.views.accountantCase.render({case:{case_key:'CASE-W',release_id:'R',money_state:'unknown'},status:'open',approvals:[],
    evidence:{},report,people:[],teachable},'proof');
  assert.match(many,/Xem thêm 3 cách/);
  assert.equal(many.split('Chọn cách này thay').length - 1, 8);
  assert.match(many,/Cách 9/);
});
