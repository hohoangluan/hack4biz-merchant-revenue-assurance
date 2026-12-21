import assert from 'node:assert/strict';
import test from 'node:test';
import { accountantFixture } from './accountant-harness.mjs';
import { policyPanel, reviewedDraft } from '../../src/frontend/public/js/views/policy.js';
import { amendmentBody, amendmentForm } from '../../src/frontend/public/js/views/amendments.js';
import { decisionsFor, approvals } from '../../src/frontend/public/js/views/owner-approvals.js';
import { createOwnerApi } from '../../src/frontend/public/js/views/owner-api.js';

const contract = {
  contract_id: 'CTR-0128', provider_code: 'SHOPEE', method_code: 'ESCROW', rail_code: 'SHOPEE',
  effective_from: '2026-01-01', effective_to: '2026-12-31', transaction_date: '2026-09-25',
};
const row = {
  ...contract, case_key: 'ORD-00655', merchant_id: 'MCH-011', agreement_id: 'AMD-1', version: 1,
  code: 'PAYOUT_NETTING', document: 'Phụ lục <A>', reference: 'Điều "1"', excerpt: 'Bảng kê & <b>biên nhận</b>',
  proposed_by: 'ACC-MAI', proposed_at: '2026-11-04', deadline_days: 0, deadline_event: 'settlement_date',
  day_type: 'business', penalty_basis: 'delivery', status: 'pending', can_decide: true,
};
const path = {
  code: row.code, next_step: 'Xác minh với <sàn>', contact: 'Đối soát', deadline_status: 'insufficient',
  deadline_state: 'unknown', reminder_on: '2026-12-02', evidence: ['Biên nhận'], missing: ['Ngày lập bảng kê'],
};
const answer = {
  case_key: row.case_key, release_id: 'REL', contracts: [contract], resolution_paths: [path],
  as_of: '2026-12-02', can_propose_amendment: true, amendments: [row],
};

function reviewedSample() {
  const citation = {source_id:'SRC-01', clause_id:'CL-01', version:2, sha256:'abc123', title:'Hợp đồng số 1',
    reference:'Trang 3 · Điều 2', page:3, source_kind:'private_contract', status:'reviewed', code:row.code};
  const clause = {id:citation.clause_id, status:citation.status, code:row.code, excerpt:'Phạt theo giờ giao khách.',
    page:citation.page, reference:citation.reference, terms:{effective_from:'2026-02-01', signed_on:'2026-01-01',
      penalty_basis:'delivery', evidence:['Mã đơn','Biên nhận'], deadline_event:'settlement_date',
      day_type:'business', deadline_days:0, contact:'Đối soát', origin:{seal:'fake'}, source_verified:true,
      cod_fee_bps:200, decision:'approve', contract_id:'OTHER'}};
  const source = {id:citation.source_id, version:citation.version, title:citation.title, sha256:citation.sha256,
    release_id:answer.release_id, merchant_id:row.merchant_id, contract_id:contract.contract_id,
    provider_code:contract.provider_code, source_kind:citation.source_kind, clauses:[clause]};
  return {source,clause,selection:{...row,release_id:answer.release_id},current:{...answer,policy_citations:[citation]}};
}

test('A reviewed private citation supplies only the original text and allowed workflow fields for a draft', () => {
  const {current,selection,source,clause} = reviewedSample();
  const draft = reviewedDraft(current,selection,source,clause);
  assert.deepEqual(draft,{document:source.title, reference:clause.reference, excerpt:clause.excerpt, fields:{
    effective_from:'2026-02-01', signed_on:'2026-01-01', penalty_basis:'delivery', evidence:['Mã đơn','Biên nhận'],
    deadline_event:'settlement_date', deadline_days:0, day_type:'business', contact:'Đối soát',
  }});
  draft.fields.evidence.pop();
  assert.equal(clause.terms.evidence.length,2);
  clause.terms.deadline_event = 'unknown_event';
  clause.terms.penalty_basis = 'unverified';
  const fields = reviewedDraft(current,selection,source,clause).fields;
  for (const key of ['penalty_basis','deadline_event','deadline_days','day_type']) assert.ok(!(key in fields));
});

test('Draft requires a fresh citation for this case, merchant, release, provider, contract and code', () => {
  const {current,selection,source,clause} = reviewedSample();
  for (const override of [{case_key:'OTHER'}, {release_id:'NEW'}, {can_propose_amendment:false},
    {contracts:[contract,contract]}, {resolution_paths:[{code:'OTHER'}]}, {policy_citations:[]},
    {policy_citations:[{...current.policy_citations[0],status:'rejected'}]}]) {
    assert.equal(reviewedDraft({...current,...override},selection,source,clause),null);
  }
  for (const override of [{id:'OTHER'}, {sha256:'changed'}, {version:3}, {release_id:'OLD'}, {superseded:true},
    {source_kind:'public_policy'}, {merchant_id:'OTHER'}, {provider_code:'OTHER'}, {contract_id:'OTHER'}]) {
    assert.equal(reviewedDraft(current,selection,{...source,...override},clause),null);
  }
  for (const override of [{status:'auto_verified'}, {status:'needs_review'}, {code:'GENERAL'}, {id:'OTHER'}]) {
    const modified = {...clause,...override};
    assert.equal(reviewedDraft(current,selection,{...source,clauses:[modified]},modified),null);
  }
});

test('Contract view keeps internal dates, missing clauses, document extracts and changes distinct', () => {
  const previous = {document: 'Hợp đồng', reference: 'Bản cũ', version: 1, locator: 'row:22', excerpt: 'Phí cũ'};
  const current = {...previous, reference: 'Bản mới', version: 2, excerpt: 'Phí mới'};
  const html = policyPanel({...answer,
    changes: [{ title: 'Đổi phí', differences: ['Phí từ 1% sang 2%'], impact: 'So sánh lại.', previous, current }],
    claims: [{title: 'Phí', status: 'resolved', answer: 'Phí theo hợp đồng.', sources: [current]},
      {title: 'Phạt', status: 'candidate', answer: 'Chờ kiểm tra.', missing: ['Cam kết <giao>']}]});
  assert.match(html, /Nhắc nội bộ<\/dt><dd>02\/12\/2026/);
  assert.match(html, /Hạn phản hồi<\/dt><dd[^>]*><b>Chưa xác minh/);
  assert.match(html, /Bản trước · Hợp đồng · Bản cũ/);
  assert.match(html, /Áp dụng · Hợp đồng · Bản mới/);
  assert.match(html, /Phí từ 1% sang 2%/);
  assert.match(html, /Cần xác minh/);
  assert.match(html, /Cam kết &lt;giao&gt;/);
  assert.match(html, /Phụ lục &lt;A&gt;/);
  assert.doesNotMatch(html, /<sàn>|<giao>|<b>biên nhận|<A>/);
  assert.doesNotMatch(policyPanel({...answer, contracts: [contract, contract]}), /data-policy-action="add"/);
  assert.doesNotMatch(policyPanel({...answer, can_propose_amendment: false}), /data-policy-action="add"/);
});

test('Financial references keep both boundary conditions and never offer owner approval', () => {
  const reference = { ...row, reference_only:true, status:'reference', financial_terms: {
    cod_fee_bps:120, waiver_operator:'gt', waiver_vnd:1000000, payout_days:3, payout_day_type:'business',
    return_fee_vnd:{ 'nội tỉnh':12000 } }, conflicts:['Phụ lục B · Điều 2'] };
  const owner = approvals({items:[], amendments:[reference]}, 0);
  const accountant = policyPanel({...answer, can_propose_amendment:false, can_review_source:true, references:[reference]});
  for (const html of [owner, accountant]) {
    assert.match(html, /Trên 1\.000\.000 đ \(không gồm mức này\)/);
    assert.match(html, /1,2%/);
    assert.match(html, /T\+3 ngày làm việc/);
    assert.match(html, /nội tỉnh<\/dt><dd>12\.000 đ/);
    assert.match(html, /Phụ lục B · Điều 2/);
    assert.doesNotMatch(html, /data-decision=/);
  }
  assert.doesNotMatch(accountant, /data-policy-action="add"/);
  reference.financial_terms.waiver_operator = 'gte';
  assert.match(approvals({items:[], amendments:[reference]}, 0), /Từ 1\.000\.000 đ \(gồm mức này\)/);
});

test('Only a checked explanation is shown, without passing internal checks through to the user', () => {
  const explained = { ...answer, source: 'ai', summary: 'Giải thích <AI>', guard: {verdict: 'pass', checks: ['private']} };
  assert.doesNotMatch(policyPanel(explained), /Giải thích &lt;AI&gt;/);
  assert.match(policyPanel(explained, true), /Giải thích &lt;AI&gt;[\s\S]*Policy Quality Gate/);
  assert.match(policyPanel({...explained,summary:'Mức phí 3000 đ.'},true), /Mức phí <span class="rb-sum">3000 đ<\/span>\./);
  for (const guard of [null, {verdict:'pass', blocking:true}, {verdict:'unavailable'}, {verdict:'review'},
    {verdict:'block', blocking:true, reasons:['Tránh <x>'], checks:['private']}]) {
    const html = policyPanel({...explained, guard}, true);
    assert.doesNotMatch(html, /Giải thích &lt;AI&gt;|private|<x>/);
    assert.match(html, /căn cứ trong hồ sơ/);
  }
  assert.doesNotMatch(policyPanel({...explained, source:'fallback'}, true), /Giải thích &lt;AI&gt;/);
});

test('Input belongs to the released contract, restricts dates, allows day zero and never edits fees', () => {
  const html = amendmentForm(answer);
  assert.match(html, /min="2026-01-01" max="2026-09-25"/);
  assert.match(html, /min="2026-09-25" max="2026-12-31"/);
  assert.match(html, /name="penalty_basis"/);
  assert.doesNotMatch(amendmentForm({...answer, resolution_paths:[{code:'COD_NOT_REMITTED'}]}), /name="penalty_basis"/);
  const values = {...row, deadline_days: '0', contract_id:'OTHER', fee:'123', evidence: ' Biên nhận \r\n\nBảng kê ', contact:''};
  const body = amendmentBody(answer, values);
  assert.equal(body.deadline_days, 0);
  assert.equal(body.contract_id, contract.contract_id);
  assert.equal(body.release_id, answer.release_id);
  assert.deepEqual(body.evidence, ['Biên nhận', 'Bảng kê']);
  assert.ok(!('fee' in body));
  assert.equal(amendmentBody(answer, {...values, deadline_event:''}).deadline_days, null);
  assert.throws(() => amendmentBody(answer, {...values, evidence:' ', deadline_event:'', penalty_basis:''}));
  assert.throws(() => amendmentBody(answer, {...values, evidence:'a\n'.repeat(13)}));
});

test('A mixed dossier names the branch and keeps a reviewed penalty separate from fee terms', () => {
  const {current, selection, source, clause} = reviewedSample();
  current.resolution_paths = [{...path, code:'FEE_OVERCHARGE'}, path];
  assert.match(amendmentForm(current), /name="path_code".*Thu phí vượt mức.*Khoản phạt của sàn/s);
  const draft = reviewedDraft(current, selection, source, clause);
  assert.equal(draft.fields.path_code, 'PAYOUT_NETTING');
  const values = {...row, evidence:'Biên nhận', contact:''};
  assert.throws(() => amendmentBody(current, values));
  assert.throws(() => amendmentBody(current, {...values, path_code:'FEE_OVERCHARGE'}));
  assert.equal(amendmentBody(current, {...values, path_code:'PAYOUT_NETTING'}).path_code, row.code);
  const html = policyPanel({...current, claims:[{title:'Hạn',path_code:'PAYOUT_NETTING'}]});
  assert.match(html, /Khoản phạt của sàn · Hạn/);
});

test('Owner sees hypothetical deadlines, conflict warnings and only permitted, versioned decisions', async () => {
  assert.deepEqual(decisionsFor(row), ['reject','approve']);
  assert.deepEqual(decisionsFor({...row, stale_scope:true}), ['reject']);
  const stale = approvals({items:[], amendments:[{...row, stale_scope:true}]}, 0);
  assert.match(stale, /Dữ liệu đã đổi/);
  assert.doesNotMatch(stale, /data-decision="approve"/);
  assert.deepEqual(decisionsFor({...row, status:'approved'}), ['retire']);
  assert.deepEqual(decisionsFor({...row, can_decide:false}), []);
  for (const status of ['rejected','retired']) assert.deepEqual(decisionsFor({...row, status}), []);
  const inbox = preview => approvals({items:[], amendments:[{ ...row, preview }]}, 0);
  const html = inbox({...path, deadline:'2026-10-06', deadline_state:'past', deadline_status:'resolved'});
  assert.match(html, /Nếu duyệt phụ lục này/);
  assert.match(html, /06\/10\/2026 · Đã qua hạn/);
  assert.match(html, /0 ngày làm việc từ ngày lập bảng kê/);
  assert.doesNotMatch(html, /<sàn>|<b>biên nhận|<A>|Không còn hồ sơ/);
  const conflict = inbox({...path, deadline_status:'conflict', agreement_status: 'conflict'});
  assert.match(conflict, /mâu thuẫn/);
  assert.match(conflict, /Ngày lập bảng kê/);
  assert.doesNotMatch(inbox(null), /Nếu duyệt phụ lục này/);
  const api = createOwnerApi({principal:'ACC-LEHA', transport:async (url, init) => {
    assert.equal(url, '/api/merchants/MCH-011/policy/amendments/AMD%2F1/decision');
    assert.equal(init.method, 'POST');
    assert.equal(init.headers['X-Finora-Principal'], undefined);
    assert.equal(init.credentials, 'same-origin');
    assert.deepEqual(JSON.parse(init.body), {version:2, decision:'retire', note:'Đính chính'});
    return {ok:true, json:async () => ({amendment:row})};
  }});
  await api.decideAmendment('MCH-011', 'AMD/1', {version:2, decision:'retire', note:'Đính chính'});
});

test('A stale agreement blocks both signers, including an accountant who loaded the prior version', async () => {
  const {finora} = accountantFixture();
  const details = {case:{case_key:'ORD', money_state:'short'}, status:'awaiting_approval',
    proposal:{policy_stale:true}, approvers_required:2, approvals:[{decision:'approve'}]};
  const view = finora.views.accountantCase;
  assert.equal(view.waitsForOwner(details), false);
  assert.match(view.render(details), /Lập lại đề xuất/);
  assert.doesNotMatch(view.render(details), /data-cmd="execute"/);
  await assert.rejects(view.execute(async (url, body) => {
    assert.equal(body, undefined);
    return details;
  }, 'MCH', 'ORD'), {code:'review_blocked'});
  const inbox = await createOwnerApi({ mock:true }).inbox('MCH-018');
  const html = approvals({items:[{...inbox.items[0], policy_stale:true}]}, 0);
  assert.doesNotMatch(html, /data-ow="approve"/);
  assert.match(html, /Điều khoản đã thay đổi/);
});
