import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import http from 'node:http';
import test from 'node:test';
import vm from 'node:vm';
import { createServer } from '../../src/frontend/server.mjs';

// Bundle finora-ui/2 đầy đủ 40 cửa hàng, xuất bởi scripts/export_ui_fixture.py (cùng dữ liệu backend API phục vụ).
const fixture = JSON.parse(readFileSync(new URL('./fixtures/finora-data.json', import.meta.url), 'utf8'));
const context = vm.createContext({ window: { FINORA_DATA: fixture } });
for (const script of [
  'core/namespace', 'lib/format', 'lib/scenario', 'lib/stores',
  'data/demo-fixtures', 'data/demo-selectors', 'data/generated',
]) {
  const filename = new URL(`../../src/frontend/public/js/${script}.js`, import.meta.url);
  vm.runInContext(readFileSync(filename, 'utf8'), context, { filename: filename.pathname });
}

const { lib, data } = context.window.Finora;

test('formats Vietnamese money, fractions, dates and unknown case amounts', () => {
  assert.equal(lib.format.money(1234567), '1.234.567 \u20ab');
  assert.equal(lib.format.money(-418460), '-418.460 \u20ab');
  assert.equal(lib.format.fraction(12.568), '12,6');
  const stamp = lib.format.stamp(new Date('2026-12-02T18:30:00Z'));
  assert.match(stamp, /\b0?3\/12\/(?:20)?26\b/);
  assert.match(stamp, /\b01:30\b/);
  assert.equal(lib.format.caseAmount({ amount: null, type: 'books' }), '\u2014');
  assert.equal(lib.format.caseAmount({ amount: 0, type: 'books' }), '0 \u20ab');
  assert.ok(lib.format.sortKey('30/11', '23:59') < lib.format.sortKey('01/12', '00:00'));
  assert.equal(lib.format.esc('<a title="x">&</a>'), '&lt;a title=&quot;x&quot;&gt;&amp;&lt;/a&gt;');
});

test('engine view models are scoped per merchant and count cases by type', () => {
  const { merchantView } = data.generated;
  for (const [id, counts] of [
    ['MCH-018', { short: 7, loss: 0, refund: 0, books: 1, transit: 6, unknown: 0 }],
    ['MCH-011', { short: 3, loss: 0, refund: 2, books: 2, transit: 5, unknown: 0 }],
  ]) {
    const view = merchantView(id);
    assert.equal(view.id, id);
    assert.match(view.releaseId, /^REL-[0-9a-f]{24}$/);
    assert.deepEqual({ ...view.counts }, counts);
    assert.ok(view.caseIds.every(caseId => context.window.FINORA_DATA.cases[caseId].shop === id));
  }
  assert.equal(merchantView('absent'), null);
  assert.equal(context.window.FINORA_DATA.merchants.length, 40);
  assert.deepEqual([...context.window.FINORA_DATA.merchants.slice(0, 2)], ['MCH-018', 'MCH-011']);
});

test('engine findings for the case demo orders keep their amounts and dates', () => {
  const { cases } = context.window.FINORA_DATA;
  assert.equal(cases['ORD-00047'].code, 'COD_NOT_REMITTED');
  assert.equal(cases['ORD-00047'].amount, 418460);
  assert.equal(cases['ORD-00373'].code, 'DUPLICATE_CAPTURE');
  assert.equal(cases['ORD-00373'].amount, 931000);
  assert.equal(cases['ORD-02186'].code, 'IN_TRANSIT');
  assert.equal(cases['ORD-02186'].amount, 120990);
  assert.match(cases['ORD-02186'].description, /04\/12/);
});

test('data contract accepts the engine bundle and identifies broken fields precisely', () => {
  const { validateContract } = data.generated;
  assert.deepEqual([...validateContract()], []);
  const broken = structuredClone(context.window.FINORA_DATA);
  delete broken.as_of;
  delete broken.stores['MCH-018'].received;
  broken.cases['ORD-00047'].amount = '418460';
  assert.deepEqual([...validateContract(broken)], [
    'FINORA_DATA.as_of: missing required field',
    'FINORA_DATA.stores.MCH-018.received: missing required field',
    'FINORA_DATA.cases.ORD-00047.amount: expected integer or null',
  ]);
  assert.deepEqual([...validateContract(null)], ['FINORA_DATA: expected object']);
});

test('cash buckets list real orders whose amounts add up to each bucket', () => {
  const { demoCashOrders, demoCases, demoMerchant, priority, totalDue } = data.demo;
  for (const [id, expected] of [
    ['MCH-018', { cases: 14, priority: 8, received: 49, transit: 6, short: 7, due: 13801399 }],
    ['MCH-011', { cases: 12, priority: 7, received: 53, transit: 5, short: 3, due: 53909150 }],
  ]) {
    const merchant = demoMerchant(id);
    const cases = demoCases(id, {});
    assert.equal(cases.length, expected.cases);
    assert.equal(cases.filter(priority).length, expected.priority);
    assert.equal(totalDue(merchant), expected.due);
    for (const bucket of ['received', 'transit', 'short']) {
      const rows = demoCashOrders(id, bucket, {});
      assert.equal(rows.length, expected[bucket]);
      assert.equal(rows.reduce((sum, row) => sum + row.amount, 0), merchant[bucket]);
    }
  }
  for (const id of data.demo.demoMerchants()) {
    const merchant = demoMerchant(id);
    for (const bucket of ['received', 'transit', 'short']) {
      assert.equal(demoCashOrders(id, bucket, {}).reduce((sum, row) => sum + row.amount, 0), merchant[bucket], `${id} ${bucket}`);
    }
  }
});

test('pure scenario calculation preserves default savings for both preview merchants', () => {
  for (const [id, saving] of [['MCH-018', 24944], ['MCH-011', 500746]]) {
    const { channels } = data.demo.demoMerchant(id);
    assert.equal(lib.scenario.calculateScenario(channels, { goal: 'fees', share: 20 }).saving, saving);
  }
  for (const id of data.demo.demoMerchants()) {
    const { channels } = data.demo.demoMerchant(id);
    assert.ok(Number.isFinite(lib.scenario.calculateScenario(channels, { goal: 'fees', share: 20 }).saving), id);
  }
});

test('store picker groups account stores by access and searches without accents', () => {
  const directory = [
    { id: 'MCH-018', name: 'Organic Góc Bếp', location: 'Tạp hóa · Đà Nẵng', access: 'owner' },
    { id: 'MCH-003', name: 'Cơm Tấm Đường Xưa', location: 'Ẩm thực · TP. Hồ Chí Minh', access: 'manager' },
    { id: 'MCH-011', name: 'Bếp Nhà', location: 'Ẩm thực · Hà Nội' },
  ];
  const shape = query => lib.stores.groupStores(directory, query).map(g => [g.access, g.stores.map(s => s.id).join()]).join(';');
  assert.equal(shape(''), 'owner,MCH-018,MCH-011;manager,MCH-003');
  assert.equal(shape('  DUONG xua '), 'manager,MCH-003');
  assert.equal(shape('da nang'), 'owner,MCH-018');
  assert.equal(shape('mch-011'), 'owner,MCH-011');
  assert.equal(shape('zzz'), '');
  assert.equal(lib.stores.initials('Organic Góc Bếp'), 'OG');
  assert.equal(lib.stores.initials(''), '?');
});

function listen(server) {
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve(`http://127.0.0.1:${server.address().port}`)));
}

test('frontend server serves public files and proxies /api to the backend', async t => {
  const seen = [];
  const backend = http.createServer((req, res) => {
    seen.push(`${req.method} ${req.url}`);
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ ok: true }));
  });
  const backendUrl = await listen(backend);
  const web = createServer({ backend: backendUrl });
  const webUrl = await listen(web);
  t.after(() => { web.close(); backend.close(); });

  const page = await fetch(`${webUrl}/`);
  assert.equal(page.status, 200);
  assert.match(page.headers.get('content-type'), /text\/html/);
  assert.match(await page.text(), /js\/boot\.js/);
  assert.match((await fetch(`${webUrl}/js/boot.js`)).headers.get('content-type'), /javascript/);
  assert.equal((await fetch(`${webUrl}/missing.js`)).status, 404);
  assert.notEqual((await fetch(`${webUrl}/..%2F..%2Fserver.mjs`)).status, 200);

  const api = await fetch(`${webUrl}/api/merchants/MCH-018/orders?q=ORD`);
  assert.deepEqual(await api.json(), { ok: true });
  assert.deepEqual(seen, ['GET /api/merchants/MCH-018/orders?q=ORD']);
});

test('proxy preserves session cookies, including attributes and multiple response headers', async t => {
  const cookies = ['finora_session=opaque; HttpOnly; SameSite=Strict; Path=/', 'other=x; Path=/'];
  let seen;
  const backend = http.createServer((req, res) => {
    seen = req.headers.cookie;
    res.writeHead(204, { 'Set-Cookie': cookies });
    res.end();
  });
  const web = createServer({ backend: await listen(backend) });
  const url = await listen(web);
  t.after(() => { web.close(); backend.close(); });
  const response = await fetch(url + '/api/session', { method: 'DELETE', headers: { Cookie: 'finora_session=opaque; other=x' } });
  assert.equal(seen, 'finora_session=opaque; other=x');
  assert.equal(response.status, 204);
  assert.deepEqual(response.headers.getSetCookie(), cookies);
});

test('frontend server answers 502 when the backend is down', async t => {
  const web = createServer({ backend: 'http://127.0.0.1:9' });
  const webUrl = await listen(web);
  t.after(() => web.close());
  const response = await fetch(`${webUrl}/api/merchants`);
  assert.equal(response.status, 502);
  assert.match((await response.json()).error, /backend unavailable/);
});

import './accountant.test.mjs';
import './decision-review.test.mjs';
import './order-status.test.mjs';
import './order-ledger.test.mjs';
import './receipts.test.mjs';
import './policy.test.mjs';
import './policy-sources.test.mjs';
import './followup.test.mjs';
import './improvements.test.mjs';
import './owner.test.mjs';
import './owner-feedback.test.mjs';
import './approval-feedback.test.mjs';
import './owner-planner.test.mjs';
import './owner-channels.test.mjs';
import './owner-preparation.test.mjs';
import './owner-narrative.test.mjs';
import './agent-text.test.mjs';
import './recommendation-board.test.mjs';
import './bank-reference.test.mjs';
