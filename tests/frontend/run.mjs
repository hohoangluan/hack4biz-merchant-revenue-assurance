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

test('generated merchant view models are scoped and count real orders and findings', () => {
  const { merchantView } = data.generated;
  for (const [id, findings, exceptions, inTransit] of [['MCH-018', 14, 8, 6], ['MCH-011', 13, 8, 5]]) {
    const view = merchantView(id);
    assert.equal(view.merchant.id, id);
    assert.deepEqual({ ...view.counts }, { orders: 59, findings, exceptions, inTransit });
    assert.ok(view.findings.every(finding => finding.merchant_id === id));
  }
  assert.equal(merchantView('absent'), null);
});

test('generated contract accepts the real bundle and identifies broken fields precisely', () => {
  const { validateContract } = data.generated;
  assert.deepEqual([...validateContract()], []);
  const broken = structuredClone(context.window.FINORA_DATA);
  delete broken.cutoff;
  delete broken.merchants[0].kpi.orders;
  broken.findings[0].exposure = '0';
  broken.findings[0].evidence[0] = false;
  assert.deepEqual([...validateContract(broken)], [
    'FINORA_DATA.cutoff: missing required field',
    'FINORA_DATA.merchants[0].kpi.orders: missing required field',
    'FINORA_DATA.findings[0].exposure: expected integer',
    'FINORA_DATA.findings[0].evidence[0]: expected string',
  ]);
  assert.deepEqual([...validateContract(null)], ['FINORA_DATA: expected object']);
});

test('preview selectors preserve baseline counts and cash totals for both demo merchants', () => {
  const { demoCashOrders, demoCases, demoMerchant, priority, totalDue } = data.demo;
  for (const [id, expected] of [
    ['MCH-018', { cases: 7, priority: 5, received: 46, transit: 2, short: 3, due: 13801399 }],
    ['MCH-011', { cases: 5, priority: 3, received: 170, transit: 1, short: 2, due: 52258150 }],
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
});

test('pure scenario calculation preserves default savings for both preview merchants', () => {
  for (const [id, saving] of [['MCH-018', 25575], ['MCH-011', 500746]]) {
    const { channels } = data.demo.demoMerchant(id);
    assert.equal(lib.scenario.calculateScenario(channels, { goal: 'fees', share: 20 }).saving, saving);
  }
});
