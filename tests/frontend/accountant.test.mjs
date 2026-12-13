import test from 'node:test';
import assert from 'node:assert/strict';
import { accountantFixture } from './accountant-harness.mjs';
const base = '/api/merchants/MCH-018',
  cod = base + '/cases/ORD-00047';
test('P3a: scoped release, searchable queue, six linked sections and escaped evidence', async () => {
  const { finora } = accountantFixture(),
    read = finora.accountantApi.request;
  const w = await read(base + '/workspace'),
    d = await read(cod + '/workspace');
  assert.equal(w.release_id, d.case.release_id);
  assert.equal(d.case.amount_at_stake_vnd, 418460);
  assert.equal(finora.views.accountant.filtered(w.queue, 'nop tien', 'review').length, 2);
  assert.ok(w.queue.every((row) => row.merchant_id === 'MCH-018'));
  assert.equal((await read('/api/merchants/MCH-011/workspace')).queue[0].customer_money, true);
  await assert.rejects(read('/api/merchants/MCH-999/workspace'), { status: 403 });
  d.case.title = '<script>invalid</script>';
  const html = finora.views.accountantCase.render(d);
  assert.ok(html.includes('&lt;script&gt;'));
  assert.equal((html.match(/class="ac-section"/g) || []).length, 6);
  assert.match(html, /418\.460đ/);
  assert.match(html, /data-ref=/);
  const orders = await finora.api.orders('MCH-018', { q: 'ORD-02186' });
  assert.equal(orders.rows[0].expected_payout_date, '2026-12-02');
  assert.equal(orders.rows[0].contractual_net_vnd, 120990);
});
test('P3a: citing claims, disposition creates only a candidate, confirmed knowledge uses version', async () => {
  const { finora } = accountantFixture(),
    read = finora.accountantApi.request;
  const mixed = await read(base + '/cases/ORD-00085/workspace');
  assert.ok(mixed.report.claims.every((claim) => mixed.evidence[claim.ref]));
  assert.equal(mixed.report.claims[1].stance, 'contradicting');
  const before = await read(cod + '/workspace');
  await read(cod + '/disposition', {
    disposition: 'corrected',
    corrected_code: 'COD_NOT_REMITTED',
    note: 'Cần bảng kê mới.',
    save_as_knowledge: true,
  });
  const d = await read(cod + '/workspace');
  assert.equal(d.case.cause_status, before.case.cause_status);
  assert.equal(d.human_disposition.actor, 'ACC-MAI');
  const pending = (await read(base + '/knowledge?status=pending')).items[0];
  assert.equal(pending.statement, 'Cần bảng kê mới.');
  const path = `${base}/knowledge/${pending.item_id}/confirm`;
  await read(path, { version: pending.version });
  await assert.rejects(read(path, { version: pending.version }), { status: 409 });
  const alert = (await read(base + '/workspace')).alerts[0];
  finora.identity.select('owner');
  await assert.rejects(read(`${base}/alerts/${alert.alert_id}/escalate`, {}), { status: 403 });
});
test('P3a: active proposal, distinct signers, simulated handoff and progress are not recovery', async () => {
  const { finora } = accountantFixture(),
    read = finora.accountantApi.request,
    root = '/api/merchants/MCH-011',
    path = root + '/cases/ORD-00373';
  const { proposal } = await read(path + '/propose', {}),
    approve = root + '/proposals/' + proposal.proposal_id + '/approve';
  await assert.rejects(read(path + '/handoff', {}), { status: 409 });
  await assert.rejects(read(approve, { version: 0, note: '' }), { status: 409 });
  await read(approve, { version: proposal.version, note: 'Đã kiểm tra' });
  await assert.rejects(read(approve, { version: proposal.version, note: '' }), { status: 403 });
  finora.identity.select('accountant2');
  await read(approve, { version: proposal.version, note: '' });
  await read(path + '/handoff', {});
  await read(path + '/progress', { status: 'partner_reported_paid', note: 'Chưa có sao kê' });
  const after = await read(path + '/workspace');
  assert.ok(after.handoff.simulated);
  assert.equal(after.outcome, null);
  assert.equal(after.approvals[1].actor, 'ACC-KHOA');
  assert.equal(after.status, 'awaiting_response');
  assert.match(finora.views.accountantCase.render(after), /MÔ PHỎNG/);
});
test('Live accountant routes never fall back to fixtures', async () => {
  for (const [status, error] of [
    [403, 'forbidden'],
    [409, 'stale_version'],
    [404, 'case not found'],
    [404, 'not found'],
    [502, 'offline'],
  ]) {
    const { finora } = accountantFixture({
      search: '',
      apiFetch: async () => ({ ok: false, status, json: async () => ({ error }) }),
    });
    await assert.rejects(finora.accountantApi.request(cod + '/workspace'), { status });
    assert.equal(finora.accountantApi.isMock(cod + '/workspace'), false);
  }
  const { finora, requests } = accountantFixture({
    search: '',
    apiFetch: async () => ({ ok: false, status: 404, json: async () => ({ error: 'not found' }) }),
  });
  await assert.rejects(finora.accountantApi.request(base + '/workspace'), { status: 404 });
  await assert.rejects(finora.accountantApi.request(cod + '/disposition', {
    disposition: 'confirmed',
    corrected_code: null,
    note: 'Đã rà',
    save_as_knowledge: false,
  }), { status: 404 });
  assert.equal(requests.filter((row) => row.path.startsWith('/api')).length, 2);
  assert.equal(requests[0].options.headers['X-Finora-Principal'], 'ACC-MAI');
  const live = accountantFixture({
    search: '',
    apiFetch: async () => ({ ok: true, json: async () => ({ queue: [], alerts: [] }) }),
  });
  assert.equal((await live.finora.accountantApi.request(base + '/workspace')).queue.length, 0);
  assert.equal(live.finora.accountantApi.isMock(base + '/workspace'), false);
});
