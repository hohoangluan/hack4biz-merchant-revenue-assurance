import assert from 'node:assert/strict';
import test from 'node:test';
import {
  citations, importBody, libraryForm, mountPolicySources, officialSources, sourceDetail, sourceError,
} from '../../src/frontend/public/js/views/policy-sources.js';

const contract = {contract_id:'CTR-12', provider_code:'SHOPEE', method_code:'ESCROW'};
const site = {id:'seller', title:'Trung tâm <đối tác>', url:'https://seller.example/rules', provider_code:'SHOPEE'};
const data = {merchant_id:'MCH-11', release_id:'REL', remote_available:true, can_review:true,
  contracts:[contract, {contract_id:'CTR-21',provider_code:'OTHER'}], external_sources:[site], sources:[]};
const upload = {kind:'private_contract', contractId:'CTR-12', title:' Phụ lục 1 ', text:'Kèm vận đơn.'};
const clause = {
  id:'c1', code:'PAYOUT_NETTING', reference:'Điều 2', page:2, method:'ocr', confidence:0.91, excerpt:'Giữ <biên nhận>',
  status:'needs_review', can_review:true, decision:{source:'gemini',verdict:'review',model:'gemini-test'},
  terms:{deadline_days:2,day_type:'business',deadline_event:'settlement_date',evidence:['Vận đơn']},
  financial_terms:{cod_fee_bps:200}, reasons:['Cần so lại mốc.'], warnings:['<Kiểm tra>'],
};
const record = {id:'doc1', title:'Phụ lục <gốc>', contract_id:'CTR-12', provider_code:'SHOPEE',
  source_kind:'private_contract', pages:2, ocr_pages:1, version:5, clauses:[clause], sha256:'abc123'};
const context = {selected:'doc1',canReview:true,amendCode:clause.code};

test('Archive accepts a PDF directly and hides technical review settings', async () => {
  const html = libraryForm(data, 'private_contract', '', false);
  assert.match(html,/name="document" accept=".pdf"/);
  assert.doesNotMatch(html,/name="allow_remote"|Gemini|data-source-kind|name="title"/);
  await assert.rejects(importBody(data,{...upload,contractId:'OUTSIDE'}), /hợp đồng/);
  assert.deepEqual(await importBody(data,upload), {
    contract_id:'CTR-12', release_id:'REL', title:'Phụ lục 1', format:'text', content:upload.text,
    source_kind:'private_contract', allow_remote:false,
  });
  const consent = {...upload,remote:true};
  assert.equal((await importBody(data,consent)).allow_remote,true);
  assert.equal((await importBody({...data,remote_available:false},consent)).allow_remote,false);
  assert.equal((await importBody(data,{...consent,kind:'public_policy'})).allow_remote,false);
});

test('Official retrieval is limited to matching providers and never includes file content or consent', async () => {
  const html = libraryForm(data,'public_policy','CTR-12',false);
  assert.match(html,/Trung tâm &lt;đối tác&gt;/);
  assert.doesNotMatch(html,/allow_remote/);
  assert.deepEqual(officialSources(data,'CTR-21'), []);
  const query = {...upload,kind:'public_policy',web:site.id,remote:true};
  assert.deepEqual(await importBody(data,query),{contract_id:'CTR-12',release_id:'REL',external_id:'seller'});
  await assert.rejects(importBody(data,{...query,contractId:'CTR-21'}), /đúng đối tác/);
  await assert.rejects(importBody(data,{...query,web:'https://not-listed.example'}), /đúng đối tác/);
  await assert.rejects(importBody(data,{...query,kind:'private_contract'}), /đúng đối tác/);
});

test('PDF and XLSX bytes survive encoding and TXT keeps Vietnamese text', async () => {
  const bytes = new Uint8Array(16385).fill(255);
  for (const format of ['pdf','xlsx']) {
    const file = new File([bytes], 'Số 1.' + format.toUpperCase());
    const body = await importBody(data,{...upload,text:'',file});
    assert.equal(body.format,format);
    assert.equal(body.content,Buffer.from(bytes).toString('base64'));
  }
  const text = 'Gửi đủ hồ sơ trong 2 ngày làm việc.';
  const body = await importBody(data,{...upload,text:'',file:new File([text],'a.txt')});
  assert.equal(body.format,'text');
  assert.equal(body.content,text);
});

test('Upload checks the 2 MB byte limit, ambiguous input, empty and unsupported files before reading', async () => {
  const withFile = file => importBody(data,{...upload,text:'',file});
  await assert.rejects(withFile({name:'big.pdf',size:2_000_001}),/2 MB/);
  await assert.rejects(importBody(data,{...upload,text:'ấ'.repeat(700000)}),/2 MB/);
  await assert.rejects(importBody(data,{...upload,file:{name:'a.pdf'}}),/Chỉ chọn/);
  await assert.rejects(withFile({name:'a.pdf.exe',size:1}),/PDF/);
  await assert.rejects(withFile({name:'empty.txt',size:0}),/rỗng/);
  await assert.rejects(withFile(new File([new Uint8Array([0xff])],'bad.txt')), /UTF-8/);
  await assert.rejects(withFile(new File(['a'.repeat(200001)],'big.txt')), /200.000 ký tự/);
});

test('Clause details distinguish OCR, explicit model result, warnings and financial reference', () => {
  const html = sourceDetail(record,0,context);
  for (const label of ['Bản 5','1 trang OCR','Trang 2 · Điều 2','OCR bản quét','91%','Căn cứ áp dụng',
    'Cần so lại mốc.', '2 ngày làm việc từ ngày lập bảng kê', 'Vận đơn','Chỉ đối chiếu','Phí COD','2%',
    'abc123','&lt;biên nhận&gt;','&lt;Kiểm tra&gt;','data-compared','data-review="approve" disabled']) {
    assert.ok(html.includes(label),label);
  }
  assert.doesNotMatch(html, /<biên nhận>|<gốc>|<Kiểm tra>|data-open-amendment/);
  const checked = {...clause,decision:{...clause.decision,gate_name:'Contract Procedure Quality Gate'}};
  assert.match(sourceDetail({...record,clauses:[checked]},0,context), /Kiểm tra đầu ra AI/);
  const rules = {...clause,decision:{source:'rules',verdict:'unavailable'}};
  assert.match(sourceDetail({...record,clauses:[rules]},0,context), /Chưa thể kiểm tra tự động/);
});

test('Only independent reviewers may confirm an active private clause. Reviewed terms still need an amendment', () => {
  const render = (row, options = {}, source = {}) =>
    sourceDetail({...record,...source,clauses:[{...clause,...row}]},0,{...context,...options});
  for (const html of [render({can_review:false}), render({},{canReview:false}), render({status:'rejected'}),
    render({},{},{superseded:true}),render({},{},{source_kind:'public_policy'})]) {
    assert.doesNotMatch(html,/data-review|data-open-amendment/);
  }
  const reviewed = render({status:'reviewed'});
  assert.match(reviewed,/Đã rà căn cứ/);
  assert.match(reviewed,/trình phụ lục riêng/);
  assert.match(reviewed,/data-open-amendment/);
  assert.doesNotMatch(render({status:'reviewed'},{amendCode:'OTHER'}),/data-open-amendment/);
  // An automatic check never replaces the owner, and a stored PDF does not hide that decision.
  for (const source of [{}, {original_available:true}]) {
    const checked = render({status:'auto_verified',method:'native'},{},source);
    assert.match(checked,/Chờ chủ cửa hàng duyệt/);
    assert.match(checked,/data-review="approve" disabled/);
  }
  const waiting = render({status:'auto_verified',can_review:false});
  assert.match(waiting,/Chưa dùng cho hồ sơ đến khi chủ cửa hàng xác nhận/);
  assert.doesNotMatch(waiting,/data-review/);
});

test('Citations open the exact clause. Only safe HTTPS links to public sources are clickable', () => {
  const citation = {...record,source_id:record.id,clause_id:'c2',reference:'Điều 3',page:2,status:'reference_only'};
  const link = citations([citation]);
  assert.match(link,/data-policy-action="sources" data-citation="0"/);
  assert.match(link,/Trang 2 · Điều 3/);
  const full = citations(Array(5).fill({...citation,reference:'Trang 2 · Điều 3'}));
  assert.match(full,/Xem thêm 2 trích dẫn/);
  assert.doesNotMatch(full,/Trang 2 · Trang 2/);
  const html = sourceDetail({...record,url:site.url,clauses:[clause,{...clause,id:'c2'}]},0,{...context,citation});
  assert.match(html,/data-clause="1" open/);
  assert.doesNotMatch(html,/data-clause="0" open/);
  assert.match(html,/rel="noreferrer noopener"/);
  for (const url of ['javascript:alert(1)','https://other@some.example']) {
    assert.doesNotMatch(sourceDetail({...record,url},0,context),/class="ps-url"/);
  }
});

test('Source failures give actionable instructions without exposing internal messages', () => {
  assert.match(sourceError({status:400,code:'no_readable_text'}),/bản quét rõ hơn/);
  assert.match(sourceError({status:400,code:'no_clauses'}),/Chưa tìm thấy điều khoản/);
  assert.match(sourceError({status:502,code:'source_unavailable'}),/nhập tệp công khai/);
  assert.match(sourceError({status:403}),/không có quyền/);
  assert.match(sourceError({status:409}),/Phiên bản đã thay đổi/);
  assert.doesNotMatch(sourceError({status:500,message:'SECRET'}),/SECRET/);
});

test('Source view discards mismatched merchants, releases and results arriving after a role switch', async () => {
  const previous = globalThis.window;
  const identity = {id:'accountant'};
  try {
    globalThis.window = {Finora:{identity}};
    const root = {isConnected:true, closest:() => null, querySelector:() => ({}), addEventListener(){}};
    const mount = request => mountPolicySources(root,{mid:data.merchant_id,releaseId:'REL',request});
    for (const invalid of [{merchant_id:'MCH-12'}, {release_id:'OLD'}]) {
      await mount(async () => ({...data,...invalid,sources:[record]}));
      assert.match(root.innerHTML,/Phiên bản đã thay đổi/);
      assert.doesNotMatch(root.innerHTML,/Phụ lục/);
    }
    await mount(async () => { identity.id = 'owner'; return {...data,sources:[record]}; });
    assert.doesNotMatch(root.innerHTML,/ps-form|Phụ lục/);
  } finally {
    if (previous === undefined) delete globalThis.window;
    else globalThis.window = previous;
  }
});
