import test from 'node:test';
import assert from 'node:assert/strict';
import { createOwnerApi } from '../../src/frontend/public/js/views/owner-api.js';
import { createOwnerFixture } from '../../src/frontend/public/js/data/mock-api/owner.js';
import { dashboard } from '../../src/frontend/public/js/views/owner-dashboard.js';
import { approvals } from '../../src/frontend/public/js/views/owner-approvals.js';
import { channels } from '../../src/frontend/public/js/views/owner-channels.js';
import { consent } from '../../src/frontend/public/js/views/owner-consent.js';
import {
  projectMetrics,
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

test('dashboard period and merchant scope change actual totals, cohorts and decisions', async () => {
  const api = mock(),
    all = await api.dashboard('28d'),
    short = await api.dashboard('7d'),
    one = await api.dashboard('28d', mid);
  assert.equal(all.stores.length, 4);
  assert.equal(one.stores.length, 1);
  assert.equal(one.directory.length, 4);
  assert.ok(all.totals.sales_vnd > short.totals.sales_vnd);
  assert.deepEqual(one.totals.sales_vnd, one.stores[0].sales_vnd);
  assert.equal(
    one.issues.every((row) => row.merchant_id === mid),
    true,
  );
  for (const data of [all, short, one]) {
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
  assert.doesNotMatch(dashboard(one, mid), /phải hoàn khách/i);
  assert.match(dashboard(all, ''), /MÔ PHỎNG/);
  await assert.rejects(api.dashboard('28d', 'no-scope'), status(403));
  await assert.rejects(api.dashboard('365d'), status(400));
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
test('channel context updates the recommendation and invalidates stale or disallowed selections', async () => {
  const api = mock(),
    metrics = await api.channels(mid),
    recs = await api.recommendations(mid);
  const view = channels(metrics, recs, 'store', 'Test');
  for (const label of [
    'Phương án VPBank',
    'Điều Finora không biết',
    'Giả định',
    'Nguồn: quy tắc dự phòng',
    'Chưa có báo giá',
  ])
    assert.ok(view.includes(label));
  await api.context(mid, {
    expected_version: recs.version,
    answers: { store: { allow_process_changes: false } },
  });
  const next = await api.recommendations(mid);
  assert.equal(next.items[0].decision, 'keep');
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
  const grant = await api.setConsent(mid, { purpose, action: 'grant', expected_version: 0 });
  assert.equal(grant.record.revoked_at, null);
  await assert.rejects(
    api.setConsent(mid, { purpose, action: 'revoke', expected_version: 0 }),
    status(409),
  );
  await api.setConsent(mid, { purpose, action: 'revoke', expected_version: 1 });
  const after = await api.consent(mid);
  assert.ok(after.purposes[0].record.revoked_at);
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
test('adapter sends identity and body, isolates endpoint fallback, never masks denial or stale writes', async () => {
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
  await api.dashboard('28d');
  assert.equal(api.previewFor('dashboard'), true);
  assert.deepEqual(await api.inbox(''), { items: [] });
  assert.equal(api.previewFor('approvals'), false);
  const body = { purpose: 'financing_share', action: 'grant', expected_version: 0 };
  await assert.rejects(api.setConsent(mid, body), status(409));
  assert.equal(calls[2][1].headers['X-Finora-Principal'], 'ACC-LEHA');
  assert.equal(calls[2][1].body, JSON.stringify(body));
  assert.equal(calls[2][1].method, 'POST');
  await assert.rejects(api.consent(mid), status(404));
  await assert.rejects(api.consent(mid), status(403));
  assert.equal(api.previewFor('consent', mid), false);
  await assert.rejects(api.setConsent(mid, body), status(409));
  assert.equal((await api.consent(mid)).purposes[0].record, null);
});
test('current P1 observations preserve unknowns and aggregate fee numerator and denominator', () => {
  const baseline = {
    merchant_id: mid,
    window: { start: '2026-11-05', end: '2026-12-02' },
    segments: [100, 500].map((base, idx) => ({
      channel: 'POS',
      metrics: {
        effective_fee_bps: { numerator: idx ? 4 : 2, denominator: base, sample_size: 2 },
        sales_revenue_vnd: { value: base },
        receipts_vnd: { value: idx ? null : 90 },
      },
    })),
  };
  const result = projectMetrics(baseline).channels[0];
  assert.equal(result.fee_bps, 100);
  assert.equal(result.received_vnd, null);
  assert.equal(result.fee_samples, 4);
  assert.deepEqual(projectRecommendations({ recommendations: [] }), { version: null, items: [] });
});
test('templates escape untrusted copy and do not represent unknown money as zero', () => {
  const data = createOwnerFixture()('/api/owner/dashboard?period=28d');
  data.issues[0].title = '<img src=x onerror=run()>';
  data.totals.due_vnd = null;
  const html = dashboard(data, '');
  assert.ok(html.includes('&lt;img'));
  assert.ok(!html.includes('<img src=x'));
  assert.ok(html.includes('Chưa đủ dữ liệu'));
  assert.doesNotMatch(html, /ORD-\d+/);
});
