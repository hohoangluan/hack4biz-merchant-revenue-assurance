import test from 'node:test';
import assert from 'node:assert/strict';
import { estimateExpense, parseVnd } from '../../src/frontend/public/js/views/owner-planner.js';

const model = {
  as_of: '2026-12-30',
  position: {
    refund_vnd: 930_000,
    schedule: [
      { date: null, amount_vnd: 1_000_000 },
      { date: '2026-12-29', amount_vnd: 900_000 },
      { date: '2026-12-30', amount_vnd: 800_000 },
      { date: '2026-12-31', amount_vnd: 100_000 },
      { date: '2027-01-01', amount_vnd: 300_000 },
      { date: '2027-01-06', amount_vnd: 500_000 },
      { date: '2027-01-07', amount_vnd: 200_000 },
    ],
  },
};

test('VND rejects negative, fractional, unsafe or malformed values without silently changing scale', () => {
  assert.equal(parseVnd('0'), 0);
  assert.equal(parseVnd(' 1.050.000 '), 1_050_000);
  assert.equal(parseVnd('1050000'), 1_050_000);
  for (const value of ['', '-2', '5,20', '2.3', '1e3', '9007199254740992']) assert.equal(parseVnd(value), null);
});

test('only future scheduled deposits through the chosen day count, across a year boundary', () => {
  const before = structuredClone(model);
  assert.deepEqual(estimateExpense(model, '2027-01-01', 200_000, 600_000),
    { incoming: 400_000, now: -400_000, onTime: 0, atRisk: 400_000 });
  assert.equal(estimateExpense(model, '2026-12-31', 0, 100_000).incoming, 100_000);
  assert.equal(estimateExpense(model, '2027-01-06', 0, 100_000).incoming, 900_000);
  for (const day of ['2026-12-30', '2027-01-07', 'bad-date']) {
    assert.equal(estimateExpense(model, day, 0, 100_000), null);
  }
  assert.deepEqual(model, before);
});

test('cash already excludes reserves, and the delayed amount at risk is bounded by the funding gap', () => {
  const plan = (cash, cost) => estimateExpense(model, '2027-01-01', cash, cost);
  assert.deepEqual(plan(600_000, 500_000), { incoming: 400_000, now: 100_000, onTime: 500_000, atRisk: 0 });
  assert.equal(plan(500_000, 500_000).now, 0);
  assert.equal(plan(500_000, 650_000).atRisk, 150_000);
  assert.deepEqual(plan(0, 700_000), { incoming: 400_000, now: -700_000, onTime: -300_000, atRisk: 400_000 });
});

test('missing data is different from a known empty calendar and invalid input has no result', () => {
  const run = schedule => estimateExpense({ end: model.as_of, position: { schedule } }, '2027-01-01', 0, 500);
  assert.equal(run(undefined), null);
  assert.equal(run([{ date: '2026-12-31', amount_vnd: null }]), null);
  assert.deepEqual(run([]), { incoming: 0, now: -500, onTime: -500, atRisk: 0 });
  for (const [cash, cost] of [[null, 500], [-1, 500], [0, 0], [0, -1], [0, 1.5]]) {
    assert.deepEqual(estimateExpense(model, '2026-12-31', cash, cost), { incoming: 100_000 });
  }
});

const stores = [{ id: 'a', name: 'Denim' }, { id: 'b', name: 'Bếp Nhà' }, { id: 'c', name: 'An' }];
const credit = (merchant_id, amount_vnd) => ({ merchant_id, amount_vnd });
const when = (date, ...stores) => ({ date, stores, amount_vnd: stores.reduce((n, item) => n + item.amount_vnd, 0) });
const combined = {
  as_of: '2026-12-02', stores,
  position: { schedule: [
    when('2026-12-02', credit('c', 9_000_000)),
    when('2026-12-03', credit('a', 1_836_246), credit('b', 191_090), credit('c', 80_287)),
    when('2026-12-04', credit('b', 1_700_000)),
    when('2026-12-08', credit('c', 9_000_000)),
  ] },
};

test('combined cash exposes the largest store dependency over the whole eligible window', () => {
  const plan = day => estimateExpense(combined, day, 500_000, 2_000_000);
  assert.deepEqual(plan('2026-12-03').delay,
    { name: 'Denim', amount: 1_836_246, other: 271_377, balance: -1_228_623 });
  assert.deepEqual(plan('2026-12-04').delay,
    { name: 'Bếp Nhà', amount: 1_891_090, other: 1_916_533, balance: 416_533 });
  assert.equal(estimateExpense(combined, '2026-12-03', 2_000_000, 2_000_000).delay, undefined);
  assert.equal(estimateExpense({ ...combined, stores: stores.slice(0, 1) }, '2026-12-03', 0, 500_000).delay, undefined);
});

test('insufficient or out-of-scope breakdowns disable only the store delay scenario', () => {
  for (const split of [undefined, [], [credit('b', 199)], [credit('other', 200)], [credit('a', 201), credit('b', -1)]]) {
    const schedule = [combined.position.schedule[1], { date: '2026-12-04', amount_vnd: 200, stores: split }];
    const plan = estimateExpense({ ...combined, position: { schedule } }, '2026-12-04', 500_000, 2_000_000);
    assert.equal(plan.delay, null);
    assert.equal(plan.onTime, 607_823);
  }
});
