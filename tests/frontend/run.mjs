import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

const context = vm.createContext({ window: {} });
for (const script of [
  'core/namespace', 'lib/format', 'lib/scenario', 'data',
  'data/demo-fixtures', 'data/demo-selectors', 'data/generated',
]) {
  const filename = new URL(`../../src/frontend/js/${script}.js`, import.meta.url);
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
