import test from 'node:test';
import assert from 'node:assert/strict';
import { agentList, agentText, planText } from '../../src/frontend/public/js/components/agent-text.js';
import { accountantFixture } from './accountant-harness.mjs';

test('only exact, unambiguous snippets receive the four supported styles', () => {
  const plan = {current:'Đơn thiếu 70.000 đ.',title:'Thử cách thu mới',owner:'Thử trong hai kỳ',
    tradeoff:'Tốn thời gian',emphasis:[
      {field:'current',text:'thiếu 70.000 đ',style:'risk'},
      {field:'title',text:'cách thu',style:'highlight'},
      {field:'owner',text:'hai kỳ',style:'strong'},
      {field:'tradeoff',text:'Tốn thời gian',style:'note'}]};
  assert.equal(planText(plan,'current'),'Đơn <strong class="ai-risk">thiếu <span class="rb-sum">70.000 đ</span></strong>.');
  assert.equal(planText(plan,'title'),'Thử <mark class="ai-highlight">cách thu</mark> mới');
  assert.equal(planText(plan,'owner'),'Thử trong <strong class="ai-strong">hai kỳ</strong>');
  assert.equal(planText(plan,'tradeoff'),'<em class="ai-note">Tốn thời gian</em>');
  plan.emphasis[0].text='70.000';
  assert.equal(planText(plan,'current'),'Đơn thiếu <span class="rb-sum"><strong class="ai-risk">70.000</strong> đ</span>.');
  plan.emphasis.push(plan.emphasis[0]);
  assert.equal(planText(plan,'title'),plan.title);
});

test('style names and HTML from model text cannot create executable markup or change the wording', () => {
  const raw = 'Xem <img src=x onerror="alert(1)"> & xem lại.';
  const safe = 'Xem &lt;img src=x onerror=&quot;alert(1)&quot;&gt; &amp; xem lại.';
  const valid = {field:'owner',text:'Xem',style:'strong'};
  for (const patch of [{style:'risk'},{style:'prototype'},{style:'__proto__'},{style:'note" onclick="x'},
    {text:'không tồn tại'},{text:' '},{text:'e'},{field:'impact'},{text:12}]) {
    assert.equal(agentText(raw,'owner',[{...valid,...patch}]),safe);
  }
  assert.equal(agentText(raw,'owner',[{...valid,text:raw}]),'<strong class="ai-strong">'+safe+'</strong>');
  assert.equal(agentList(['A & B','<script>']),'<ul class="ai-list"><li>A &amp; B</li><li>&lt;script&gt;</li></ul>');
  assert.equal(agentText('2/8 đơn, 70.000 đồng.'),'2/8 đơn, <span class="rb-sum">70.000 đồng</span>.');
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
