import test from 'node:test';
import assert from 'node:assert/strict';
import { accountantFixture } from './accountant-harness.mjs';
const base = '/api/merchants/MCH-018',
  cod = base + '/cases/ORD-00047';
test('Overview and workspace assign the next step using the current approval and release', async () => {
  const { finora } = accountantFixture();
  const { classify, statusText } = finora.views.accountant;
  const pending = {
    case_key: 'ORD-00047', merchant_id: 'MCH-018', release_id: 'r1', status: 'awaiting_approval',
    approvers_required: 2, money_state: 'short',
  };
  const detail = { case: pending, status: pending.status, approvers_required: 2, approvals: [] };
  const waiting = await classify([pending], async () => detail);
  assert.equal(statusText(waiting.todo[0]), 'Chờ bạn duyệt');
  const signed = await classify([pending], async () => ({ ...detail, approvals: [{ decision: 'approve', step: 1 }] }));
  assert.equal(statusText(signed.owner[0]), 'Chờ chủ duyệt');
  assert.equal(signed.todo.length, 0);
  const stale = await classify([pending], async () => ({ ...detail, case: { ...pending, release_id: 'r2' } }));
  assert.equal(stale.unknown.length, 1);
  assert.equal(stale.todo.length, 0);
  assert.equal(stale.owner.length, 0);
  const groups = await classify([
    { status: 'no_action', money_state: 'in_transit' },
    { status: 'open', money_state: 'in_transit' },
    { status: 'open', money_state: 'excess', customer_money: true },
  ]);
  assert.equal(groups.closed.length, 1);
  assert.equal(groups.follow.length, 1);
  assert.equal(groups.todo.length, 1);
  assert.equal(groups.todo[0], groups.customer[0]);
  assert.equal(groups.owed.length, 0);
});

test('P3a: scoped release, searchable queue, panel sections and escaped evidence', async () => {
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
  assert.deepEqual([...html.matchAll(/data-section="([a-z]+)"/g)].map((m) => m[1]), ['journey', 'plan', 'note', 'evidence']);
  assert.match(html, /J&amp;T nộp lại tiền/);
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
test('Case notes require confirmation, stay with the carrier and can be withdrawn', async () => {
  const { finora } = accountantFixture();
  const read = finora.accountantApi.request, other = base + '/cases/ORD-00710';
  const { item } = await read(base + '/knowledge/notes', {
    case_key: 'ORD-00710', statement: 'Kèm mã vận đơn khi hỏi GHN.', valid_to: null,
  });
  assert.equal(item.status, 'pending');
  assert.equal(item.subject.partner, 'GHN');
  assert.equal((await read(other + '/note')).pending[0].item_id, item.item_id);
  assert.ok(!(await read(cod + '/note')).pending.some(row => row.item_id === item.item_id));
  const decision = base + '/knowledge/' + item.item_id;
  finora.identity.select('owner');
  await assert.rejects(read(decision + '/confirm', { version: 1 }), { status: 403 });
  finora.identity.select('accountant2');
  const { item: approved } = await read(decision + '/confirm', { version: 1 });
  assert.equal(approved.confirmed_by, 'ACC-KHOA');
  assert.ok((await read(other + '/note')).confirmed.some(row => row.item_id === item.item_id));
  assert.ok(!(await read(cod + '/note')).confirmed.some(row => row.item_id === item.item_id));
  await assert.rejects(read(decision + '/withdraw', { version: 1 }), { status: 409 });
  await read(decision + '/withdraw', { version: approved.version });
  assert.ok(!(await read(other + '/note')).confirmed.some(row => row.item_id === item.item_id));
});

test('P3a: active proposal, distinct signers, simulated handoff and progress are not recovery', async () => {
  const { finora } = accountantFixture(),
    read = finora.accountantApi.request,
    root = '/api/merchants/MCH-011',
    path = root + '/cases/ORD-00373';
  const { proposal } = await read(path + '/propose', {}),
    approve = root + '/proposals/' + proposal.proposal_id + '/approve';
  const binding = { proposal_id: proposal.proposal_id, version: proposal.version };
  await assert.rejects(read(path + '/handoff', binding), { status: 409 });
  await assert.rejects(read(approve, { version: 0, note: '' }), { status: 409 });
  await assert.rejects(read(approve, { version: proposal.version, note: '' }), { status: 409, code: 'confirmation_required' });
  const { release_id } = (await read(path + '/workspace')).case;
  await read(path + '/disposition', { disposition: 'confirmed', release_id });
  await read(approve, { version: proposal.version, note: 'Đã kiểm tra' });
  await assert.rejects(read(approve, { version: proposal.version, note: '' }), { status: 403 });
  finora.identity.select('accountant2');
  await read(approve, { version: proposal.version, note: '' });
  await assert.rejects(read(path + '/handoff', {...binding, version:0}), {status:409});
  await assert.rejects(read(path + '/handoff', {...binding, proposal_id:'OTHER'}), {status:409});
  await read(path + '/handoff', binding);
  await read(path + '/progress', { status: 'partner_reported_paid', note: 'Chưa có sao kê' });
  const after = await read(path + '/workspace');
  assert.ok(after.handoff.simulated);
  assert.equal(after.outcome, null);
  assert.equal(after.approvals[1].actor, 'ACC-KHOA');
  assert.equal(after.status, 'awaiting_response');
  after.handoff.at = '2026-12-22T21:26:40+00:00';   // 04:26 on the 23rd in Vietnam
  assert.match(finora.views.accountantCase.render(after), /Đã bàn giao mô phỏng · [^·]*· [^<]*23\/12/);
  assert.match(finora.views.accountantCase.render(after), /Đây là mô phỏng, Finora không gửi thật/);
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
  assert.equal(requests[0].options.headers['X-Finora-Principal'], undefined);
    assert.equal(requests[0].options.credentials, 'same-origin');
  const live = accountantFixture({
    search: '',
    apiFetch: async () => ({ ok: true, json: async () => ({ queue: [], alerts: [] }) }),
  });
  assert.equal((await live.finora.accountantApi.request(base + '/workspace')).queue.length, 0);
  assert.equal(live.finora.accountantApi.isMock(base + '/workspace'), false);
});

test('progress distinguishes slow, interrupted, unavailable and rules-only results', () => {
  const { progressText } = accountantFixture().finora.views.accountant;
  assert.equal(progressText({pending:true, slow:true}), 'AI vẫn đang xử lý, lâu hơn dự kiến');
  assert.equal(progressText({failed:true}), 'Không thể hoàn tất phân tích');
  assert.equal(progressText({unavailable:true, rules:3}), 'AI không phản hồi · 3 chỉ dùng quy tắc');
  assert.equal(progressText({ai:1, rules:2}), '1 kết quả AI · 2 chỉ dùng quy tắc');
  assert.equal(progressText({ai:0, rules:0}), '');
  assert.equal(progressText({monitoring:{enabled:false}}), '');
  assert.equal(progressText({monitoring:{waiting_evidence:0, evidence_needed_on:null, failures:[]}}), '');
  assert.match(progressText({monitoring:{waiting_evidence:2, evidence_needed_on:'2026-12-05', failures:[]}}),
    /^2 hồ sơ đến hẹn kiểm lại, cần sao kê và bảng kê đến .*12/);
  assert.equal(progressText({monitoring:{failures:[{gave_up:false}]}}), '');
  assert.equal(progressText({monitoring:{failures:[{gave_up:true}]}}), 'Kiểm lại tự động gặp lỗi, cần tải lại dữ liệu');
});

test('R13: the signing step opens only after the accountant confirms the finding', async () => {
  const { finora } = accountantFixture(), read = finora.accountantApi.request, view = finora.views.accountantCase;
  const review = body => read(cod + '/disposition', body);
  const draft = await read(cod + '/workspace');
  assert.equal(draft.status, 'awaiting_confirmation');
  assert.equal(finora.views.accountant.statusText(draft.case), 'Cần xác nhận');
  assert.equal(finora.views.accountant.phase(draft.case), 'todo');
  const html = view.render(draft);
  assert.match(html, /Xác nhận nguyên nhân trước khi ký/);
  assert.deepEqual([...html.matchAll(/data-cmd="disposition" data-id="(\w+)"/g)].map(m => m[1]).slice(0, 3),
    ['confirmed', 'corrected', 'rejected']);
  assert.ok(!html.includes('data-cmd="execute"'));
  await assert.rejects(view.execute(read, 'MCH-018', 'ORD-00047', { me: 'ACC-MAI', reviewed: draft }),
    { status: 409, code: 'confirmation_required' });

  const { release_id } = draft.case;
  await assert.rejects(review({ disposition: 'confirmed' }), { status: 400 });
  await assert.rejects(review({ disposition: 'confirmed', release_id: 'old' }), { status: 409 });
  await assert.rejects(review({ disposition: 'rejected', note: ' ' }), { status: 400, code: 'reason_required' });
  finora.identity.select('owner');
  await assert.rejects(review({ disposition: 'confirmed', release_id }), { status: 403 });
  finora.identity.select('accountant');
  await review({ disposition: 'confirmed', release_id });
  const open = await read(cod + '/workspace');
  assert.equal(open.status, 'awaiting_approval');
  assert.equal(open.proposal.version, draft.proposal.version);
  assert.equal(open.proposal.recoverable_vnd, draft.proposal.recoverable_vnd);
  const ready = view.render(open);
  assert.match(ready, /data-cmd="execute"/);
  assert.match(ready, /Nguyễn Thu Mai đã xác nhận nguyên nhân/);
  assert.ok(!ready.includes('Xác nhận nguyên nhân trước khi ký'));
});

test('R13: rejecting closes the draft and leaves a 0 VND request that needs no confirmation', async () => {
  const { finora } = accountantFixture(), read = finora.accountantApi.request;
  const before = await read(cod + '/workspace');
  await read(cod + '/disposition', { disposition: 'rejected', note: 'Hãng báo đã chuyển theo lô' });
  const held = await read(cod + '/workspace');
  assert.equal(held.status, 'reopened');
  assert.equal(held.confirmation.state, 'held');
  assert.equal(held.case.amount_at_stake_vnd, before.case.amount_at_stake_vnd);
  const { proposal } = await read(cod + '/propose', {});
  assert.deepEqual([proposal.action_kind, proposal.recoverable_vnd], ['request_data', 0]);
  await read(`${base}/proposals/${proposal.proposal_id}/approve`, { version: proposal.version });
  assert.equal((await read(cod + '/workspace')).status, 'approved');
  assert.match(finora.views.accountantCase.render({ ...before, confirmation: { state: 'stale', required: true,
    actor_name: '<b>Mai</b>', at: '2026-12-02T02:00:00Z' } }), /thay đổi sau lần xác nhận của &lt;b&gt;Mai/);
});
