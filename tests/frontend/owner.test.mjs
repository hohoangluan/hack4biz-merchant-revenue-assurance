import test from 'node:test';
import assert from 'node:assert/strict';
import { createOwnerApi } from '../../src/frontend/public/js/views/owner-api.js';
import { createOwnerFixture } from '../../src/frontend/public/js/data/mock-api/owner.js';
import { dashboard } from '../../src/frontend/public/js/views/owner-dashboard.js';
import { priority, schedule } from '../../src/frontend/public/js/views/owner-position.js';
import { storeDetail, rankedStores, storeMix, shortfallMix } from '../../src/frontend/public/js/views/owner-stores.js';
import { actionSteps } from '../../src/frontend/public/js/views/owner-ui.js';
import { verifiedPlan, reviewedResponse } from '../../src/frontend/public/js/components/verified-plan.js';
import { approvals } from '../../src/frontend/public/js/views/owner-approvals.js';
import { prevention } from '../../src/frontend/public/js/views/owner-channels.js';
import { consent } from '../../src/frontend/public/js/views/owner-consent.js';
import { accessList, confirmAccess } from '../../src/frontend/public/js/views/owner-access.js';
import {
  projectRecommendations,
} from '../../src/frontend/public/js/views/owner-projections.js';
const mid = 'MCH-018',
  mock = () =>
    createOwnerApi({
      mock: true,
      transport() {
        throw Error('Unexpected network request');
      },
    });
const status = (code) => (error) => error.status === code;

test('store assignments use the session cookie and a single versioned change, with no implicit retries', async () => {
  const calls = [];
  const api = createOwnerApi({ transport: async (path, options) => {
    assert.equal(path, '/api/account/store-access');
    assert.equal(options.credentials, 'same-origin');
    assert.equal(options.cache, 'no-store');
    assert.equal(options.headers['X-Finora-Principal'], undefined);
    calls.push([options.method, options.body && JSON.parse(options.body)]);
    const code = [200, 409, 403][calls.length - 1];
    return {ok: code === 200, status: code, json: async () => ({version: 7})};
  }});
  const change = {account_id: 'A', store_id: 'B', granted: false, expected_version: 7};
  assert.deepEqual(await api.storeAccess(), {version: 7});
  await assert.rejects(api.setStoreAccess({...change, principal: 'ignored'}), status(409));
  await assert.rejects(api.setStoreAccess({...change, granted: true}), status(403));
  assert.deepEqual(calls, [['GET', undefined], ['POST', change], ['POST', {...change, granted: true}]]);
});

test('owner sees only registered shops and confirms the selected accountant and store by name', () => {
  const stores = [{id: 'B', name: 'Bếp & Bánh'}, {id: 'C', name: 'Trà'}];
  const accountants = [{account_id: 'A', name: 'Mai', store_ids: []},
    {account_id: 'D', name: 'An <Đỗ>', store_ids: ['B', 'outside']}];
  const html = accessList({stores, accountants}, accountants[1]);
  assert.match(html, /value="D" selected>An &lt;Đỗ&gt;/);
  assert.match(html, /Phụ trách 1\/2/);
  assert.match(html, /data-access-store="B"\s+aria-label="Thu hồi · Bếp &amp; Bánh"/);
  assert.match(html, /data-access-store="C"\s+aria-label="Cấp quyền · Trà"/);
  assert.doesNotMatch(html, /outside|<Đỗ>|data-access-confirm/);
  assert.match(accessList({stores, accountants}, accountants[0]), /Phụ trách 0\/2/);
  assert.match(accessList({stores, accountants: []}), /Chưa có tài khoản/);
  assert.match(accessList({stores: [], accountants}, accountants[0]), /chưa có cửa hàng/);
  assert.match(confirmAccess(accountants[1], stores[0], false), /An &lt;Đỗ&gt;[\s\S]*Bếp &amp; Bánh[\s\S]*Xác nhận thu hồi/);
  assert.match(confirmAccess(accountants[0], stores[1], true), /Mai[\s\S]*Trà[\s\S]*duyệt hồ sơ[\s\S]*Xác nhận cấp quyền/);
});

test('owner order lookup pins store, channel and cause on every related-orders request', async () => {
  const paths = [];
  const api = createOwnerApi({ transport: async (path, options) => {
    assert.equal(options.method, 'GET');
    assert.equal(options.headers['X-Finora-Principal'], undefined);
    assert.equal(options.credentials, 'same-origin');
    paths.push(path);
    return { ok: true, json: async () => ({ rows:[] }) };
  }});
  await api.orders('MCH-011', 'đầm', 2, {channel:'TIKTOK', cause:'CANCEL_NOT_REFUNDED', title:'ignore'});
  await api.orders(mid, 'ORD-00047', 1);
  assert.deepEqual(paths, [
    '/api/merchants/MCH-011/orders?q=%C4%91%E1%BA%A7m&page=2&size=10&channel=TIKTOK&cause=CANCEL_NOT_REFUNDED',
    '/api/merchants/MCH-018/orders?q=ORD-00047&page=1&size=10',
  ]);
});

test('customer obligations stay visible across periods and precede store shortfalls', async () => {
  const api = mock();
  const data = await api.dashboard('1d');
  assert.match(priority(data), /data-priority="refund"/);
  assert.match(priority(await api.dashboard('1d', mid)), /data-priority="short"/);
  assert.equal(priority({position:null}), '');
  assert.equal(priority({position:{groups:[]}}), '');
  assert.match(dashboard(data,''), /data-ow="related" data-shop="MCH-011"/);
  assert.match(dashboard(data,'','sales_vnd',true), /Tra đơn cửa hàng/);
});

test('the seven-day calendar explains transit with earlier, later or unknown payout dates separately', () => {
  const scheduleRows = ['2026-12-01','2026-12-02','2026-12-03','2026-12-09','2026-12-10',null]
    .map((date, index) => ({date, amount_vnd:(index+1)*1000, order_count:1,
      stores:[{ merchant_id:mid, order_count:1, amount_vnd:(index+1)*1000 }]}));
  const model = {end:'2026-12-02', position:{schedule:scheduleRows}, directory:[{id:mid,name:'Bếp'}]};
  const html = schedule(model);
  assert.match(html, /Tổng 7 ngày tới<\/span><strong>7\.000 ₫/);
  assert.match(html, /ngoài lịch 7 ngày <strong>14\.000 ₫/);
  assert.match(html, /Chưa có ngày dự kiến/);
  assert.doesNotMatch(schedule({...model,position:{schedule:scheduleRows.slice(2,4)}}), /op-other-days/);
});

test('store statistics use the selected store and distinguish sources from outstanding shortages', async () => {
  const data = await mock().dashboard('28d');
  const [shop] = rankedStores(data);
  assert.equal(shop.id, mid);
  const html = storeDetail(data, shop);
  assert.match(html, /Doanh thu.*[\s\S]*Tiền đã về[\s\S]*Thiếu cần kiểm tra[\s\S]*Phải hoàn khách/);
  assert.doesNotMatch(html, /Bản đồ|Phải nhận sau phí|Tỷ lệ phí|Đang trong hạn/);
  assert.match(storeMix(shop), /Shopee/);
  assert.match(storeMix(shop), /TikTok Shop/);
  assert.doesNotMatch(storeMix(shop), /Sàn thu hộ/);
  assert.match(shortfallMix(shop), /COD qua J&amp;T/);
  assert.match(shortfallMix({...shop, short_mix:[]}), /Chưa đủ dữ liệu/);
  assert.doesNotMatch(storeMix({...shop, sales_vnd:0}), /NaN|Infinity|%/);
  const [missing] = rankedStores({...data, position:null});
  assert.match(storeDetail(data, missing), /Chưa đủ dữ liệu/);
});

test('source breakdown combines method and provider without counting a payment twice', () => {
  const rows = [
    ['ESCROW','SHOPEE',280], ['ESCROW','SHOPEE',20], ['ESCROW','TIKTOK',200],
    ['COD','GHN',125], ['COD','JNT',175], ['VIETQR','VIETQR',100],
    ['CASH','CASH',50], ['CARD','unknown',30], ['unknown','unknown',20],
  ].map(([method,partner,value]) => ({method,partner,sales_vnd:value,amount_vnd:value}));
  const shop = {sales_mix:rows, short_mix:rows, sales_vnd:1000, short_vnd:1000};
  for (const html of [storeMix(shop), shortfallMix(shop)]) {
    assert.equal(html.match(/Shopee/g).length, 1);
    assert.match(html, /30%/);
    assert.equal(html.match(/VietQR/g).length, 1);
    for (const label of ['TikTok Shop', 'COD qua GHN', 'COD qua J&amp;T', 'Tiền mặt', 'Thẻ', 'Chưa phân loại'])
      assert.ok(html.includes(label),label);
  }
});

test('only checked AI steps are eligible for the plan and rendered as text', () => {
  const focus = {method:'CARD',partner:'ONEPAY'};
  const item = {source:'ai', channel:'WEB', focus_segment:focus, decision:'add',
    plan_vi:{owner:'Unverified',accountant:'Unverified'},
    verified_plan:{...focus, channel:'WEB', code:null, current_title:'Now',current:'Fact',
      current_effect:'Effect',comparison:'Change',tradeoff:'Cost',title:'Title', owner:'<img>', impact:'Impact',measure:'Measure'}};
  assert.equal(verifiedPlan({...item, stale:true}), null);
  assert.equal(verifiedPlan({...item, source:'fallback'}), null);
  assert.equal(verifiedPlan({...item, verified_plan:null}), null);
  const {html,copy} = actionSteps(verifiedPlan(item));
  assert.match(html, /&lt;img&gt;/);
  assert.doesNotMatch(html + copy, /Unverified/);
});

test('an owner advice reply requires a passing review for that agent', () => {
  const receipt = {agent:'advice', mode:'enforce', verdict:'pass', blocking:false};
  const check = patch => reviewedResponse({source:'ai',trace:{decision_review:{...receipt,...patch}}},'advice');
  assert.ok(check({}));
  for (const patch of [{agent:'improvement'},{mode:'audit'},{error:'timeout'},{blocking:true},{verdict:'block'}])
    assert.equal(check(patch),false);
  assert.equal(reviewedResponse({source:'ai'},'advice'),false);
});

test('dashboard period and merchant scope change actual totals, cohorts and decisions', async () => {
  const api = mock(),
    all = await api.dashboard('28d'),
    short = await api.dashboard('7d'),
    three = await api.dashboard('3d'),
    today = await api.dashboard('1d'),
    one = await api.dashboard('28d', mid);
  assert.equal(all.stores.length, 4);
  assert.equal(one.stores.length, 1);
  assert.equal(one.directory.length, 4);
  assert.ok(all.totals.sales_vnd > short.totals.sales_vnd);
  assert.ok(short.totals.sales_vnd > three.totals.sales_vnd);
  assert.ok(three.totals.sales_vnd > today.totals.sales_vnd);
  assert.equal(three.start, '2026-11-30');
  assert.equal(today.start, today.end);
  assert.deepEqual(today.issues, all.issues);
  assert.equal(today.approvals_count, all.approvals_count);
  assert.ok(one.issues.every(row => row.merchant_id === mid));
  assert.match(dashboard(all, ''), /Nguyễn Thu Mai/);
  assert.match(dashboard(all, ''), /Mô phỏng, không tính vào tiền về/);
  assert.deepEqual(one.totals.sales_vnd, one.stores[0].sales_vnd);
  assert.deepEqual(one.discrepancies.map((row) => row.channel), ['SHOPEE', 'WEB', 'SHOPEE']);
  assert.deepEqual(three.discrepancies.map((row) => row.cause), ['DUPLICATE_CAPTURE', 'FEE_OVERCHARGE']);
  assert.deepEqual(today.discrepancies.map((row) => row.direction), ['excess']);
  assert.deepEqual((await api.dashboard('1d', mid)).discrepancies, []);
  for (const data of [all, short, three, today, one]) {
    for (const field of ['sales_vnd', 'received_vnd'])
      assert.equal(
        data.weekly.reduce((total, row) => total + row[field], 0),
        data.totals[field],
      );
    assert.equal(
      data.channels.reduce((total, row) => total + row.sales_vnd, 0),
      data.totals.sales_vnd,
    );
  }
  assert.match(dashboard(all, ''), /Phải hoàn khách/);
  assert.equal(one.position.refund_vnd, 0);
  assert.deepEqual(today.position, all.position);
  assert.deepEqual((await api.dashboard('1d', mid)).position,one.position);
  assert.equal(one.position.short_vnd,1385000);
  assert.equal(one.position.schedule.reduce((total, d) => total + d.amount_vnd, 0),one.position.transit_vnd);
  assert.ok(one.position.groups.every(group => group.stores.every(row => row.merchant_id === mid)));
  assert.match(dashboard(all, ''), /Khoản cần theo dõi/);
  assert.match(dashboard(one, mid), /Lịch tiền về/);
  assert.doesNotMatch(dashboard(today, ''), /Báo cáo trong kỳ|Chênh lệch phát sinh trong kỳ/);
  assert.doesNotMatch(dashboard(all, ''), /Doanh thu và tiền về theo tuần|Vấn đề kế toán báo chủ|Tiền về có bằng chứng/);
  assert.match(dashboard(today, ''), /value="1d" selected/);
  await assert.rejects(api.dashboard('28d', 'no-scope'), status(403));
  await assert.rejects(api.dashboard('365d'), status(400));
});
test('owner handoff sends only the approved proposal ID and version with the current session', async () => {
  const api = createOwnerApi({ principal: 'ACC-LEHA', transport: async (path, options) => {
    assert.equal(path, '/api/merchants/MCH-011/cases/ORD-00373/handoff');
    assert.equal(options.method, 'POST');
    assert.equal(options.headers['X-Finora-Principal'], undefined);
    assert.equal(options.credentials, 'same-origin');
    assert.deepEqual(JSON.parse(options.body), {proposal_id:'P-42',version:3});
    return {ok:true, json:async () => ({handoff:{simulated:true}})};
  }});
  const result = await api.handoff('MCH-011', 'ORD-00373', {proposal_id:'P-42',version:3, message:'ignored'});
  assert.equal(result.handoff.simulated, true);
});

test('second signature binds proposal and exact revision; rejection needs a note', async () => {
  const api = mock(),
    list = await api.inbox(mid),
    item = list.items[0],
    args = {
      proposal_id: item.proposal_id,
      proposal_version: item.proposal_version,
      decision: 'reject',
      note: '',
    };
  assert.match(approvals(list, 0), /MÔ PHỎNG/);
  await assert.rejects(api.approve(mid, item.case_key, args), status(400));
  await assert.rejects(
    api.approve(mid, item.case_key, { ...args, decision: 'approve', proposal_version: 0 }),
    status(409),
  );
  const result = await api.approve(mid, item.case_key, { ...args, decision: 'approve' });
  assert.equal(result.approval.step, 2);
  assert.notEqual(result.approval.actor, item.first.actor);
  await assert.rejects(api.approve(mid, item.case_key, { ...args, decision: 'approve' }), status(409));
  assert.equal((await api.inbox(mid)).items.length, 0);
  assert.equal((await api.dashboard('28d', mid)).approvals_count, 0);
});
test('a blocked customer refund shows the hold before the proposal and offers only a reasoned return', async () => {
  const {items} = await mock().inbox();
  const refund = {...items[0], customer_money:true, next_action:'refund', decision_review:{
    verdict:'review', mode:'enforce', blocking:true, reasons:['Kiểm tra bảng kê.'],
  }};
  const html = approvals({items:[refund,items[1]]},0);
  assert.match(html, /1 hồ sơ tạm dừng ký/);
  assert.match(html, /Tạm dừng ký · Bản 2/);
  assert.match(html, /Tạm dừng ký<\/span>[\s\S]*Tiền của khách/);
  assert.match(html, /Kiểm tra bảng kê\.[\s\S]*Từ chối bản 2[\s\S]*data-ow="reject"[\s\S]*Đề xuất của kế toán/);
  assert.doesNotMatch(html, /data-ow="approve"|Sau khi bạn ký/);
  assert.equal(html.match(/data-ow="reject"/g).length, 1);
  assert.match(approvals({items:[refund,items[1]]},1), /data-ow="approve"/);
  const stale = approvals({items:[{...refund,policy_stale:true,decision_review:null}]},0);
  assert.match(stale,/Điều khoản đã thay đổi/);
  assert.doesNotMatch(stale,/Gemini|data-ow="approve"/);
});
test('channel context updates the recommendation and invalidates stale or disallowed selections', async () => {
  const api = mock(),
    metrics = await api.channels(mid),
    recs = await api.recommendations(mid);
  const view = prevention(metrics, recs, 'store', 'Test', 'plan');
  for (const label of [
    'Biểu phí VPBank tham khảo',
    'Điều Finora không biết',
    'Chưa có cải tiến đủ căn cứ',
    'Chưa có báo giá',
  ])
    assert.ok(view.includes(label));
  await api.context(mid, {
    expected_version: recs.version,
    answers: { store: { allow_process_changes: false } },
  });
  const next = await api.recommendations(mid);
  assert.equal(next.items[0].decision, null);
  assert.deepEqual(next.items[0].options, ['keep']);
  assert.equal(next.items[0].questions[0].answer, false);
  for (const [expected_version, decision] of [
    [recs.version, 'keep'],
    [next.version, 'process_change'],
  ])
    await assert.rejects(api.select(mid, { expected_version, channel: 'store', decision }), status(409));
  assert.equal(
    (await api.select(mid, { expected_version: next.version, channel: 'store', decision: 'keep' }))
      .selected,
    'keep',
  );
  assert.equal((await api.recommendations('MCH-011')).items[0].selected, null);
});
test('purpose consent is opt-in, versioned, revocable and isolated by shop', async () => {
  const api = mock(),
    purpose = 'financing_share',
    before = await api.consent(mid);
  assert.equal(before.purposes[0].record, null);
  assert.match(consent(before, 'Test'), /0 \/ 2/);
  assert.doesNotMatch(consent(before, 'Test'), /data-ow="consent-preview"/);
  const grant = await api.setConsent(mid, { purpose, action: 'grant', expected_version: 0 });
  assert.equal(grant.record.revoked_at, null);
  const active = { ...(await api.consent(mid)), release_id: 'R1' };
  assert.equal(consent(active, 'Test').match(/data-ow="consent-preview"/g)?.length, 1);
  await assert.rejects(
    api.setConsent(mid, { purpose, action: 'revoke', expected_version: 0 }),
    status(409),
  );
  await api.setConsent(mid, { purpose, action: 'revoke', expected_version: 1 });
  const after = await api.consent(mid);
  assert.ok(after.purposes[0].record.revoked_at);
  assert.doesNotMatch(consent({ ...after, release_id: 'R1' }, 'Test'), /data-ow="consent-preview"/);
  assert.deepEqual(
    after.history.slice(0, 2).map((row) => row.action),
    ['revoke', 'grant'],
  );
  assert.deepEqual(before.purposes[1], after.purposes[1]);
  assert.equal((await api.consent('MCH-005')).history.length, 0);
  await assert.rejects(
    createOwnerApi({ mock: true, principal: 'ACC-MAI' }).setConsent(mid, {
      purpose,
      action: 'grant',
      expected_version: 0,
    }),
    status(403),
  );
});
test('live adapter sends identity and body without hiding errors behind fixtures', async () => {
  const calls = [],
    responses = [
      new Response(JSON.stringify({ error: 'not found' }), { status: 404 }),
      new Response(JSON.stringify({ items: [] })),
      new Response(JSON.stringify({ error: 'stale_version' }), { status: 409 }),
      new Response(JSON.stringify({ error: 'resource_not_found' }), { status: 404 }),
      new Response(JSON.stringify({ error: 'forbidden' }), { status: 403 }),
      new Response(JSON.stringify({ error: 'not found' }), { status: 404 }),
    ];
  const api = createOwnerApi({
    transport: async (...args) => {
      calls.push(args);
      return responses.shift();
    },
  });
  await assert.rejects(api.dashboard('28d'), status(404));
  assert.equal(api.previewFor('dashboard'), false);
  assert.deepEqual(await api.inbox(''), { items: [] });
  assert.equal(api.previewFor('approvals'), false);
  const body = { purpose: 'financing_share', action: 'grant', expected_version: 0 };
  await assert.rejects(api.setConsent(mid, body), status(409));
  assert.equal(calls[2][1].headers['X-Finora-Principal'], undefined);
    assert.equal(calls[2][1].credentials, 'same-origin');
  assert.equal(calls[2][1].body, JSON.stringify(body));
  assert.equal(calls[2][1].method, 'POST');
  await assert.rejects(api.consent(mid), status(404));
  await assert.rejects(api.consent(mid), status(403));
  assert.equal(api.previewFor('consent', mid), false);
  await assert.rejects(api.setConsent(mid, body), status(404));
});
test('owner recommendations compatibility preserves read-only state', () => {
  assert.deepEqual(projectRecommendations({ recommendations: [] }), { version: null, items: [] });
});
test('templates escape untrusted copy and do not represent unknown money as zero', () => {
  const data = createOwnerFixture()('/api/owner/dashboard?period=28d');
  data.stores[0].name = '<img src=x onerror=run()>';
  data.totals.received_vnd = null;
  const html = dashboard(data, '');
  assert.ok(html.includes('&lt;img'));
  assert.ok(!html.includes('<img src=x'));
  assert.ok(html.includes('Chưa đủ dữ liệu'));
  assert.doesNotMatch(html, /ORD-\d+/);
});
