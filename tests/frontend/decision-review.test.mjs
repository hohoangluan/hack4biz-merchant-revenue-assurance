import test from 'node:test';
import assert from 'node:assert/strict';
import { accountantFixture } from './accountant-harness.mjs';
import { createOwnerApi } from '../../src/frontend/public/js/views/owner-api.js';
import { approvals } from '../../src/frontend/public/js/views/owner-approvals.js';

const review = (verdict, mode = 'enforce') => ({
  mode, model: 'gemini-decision-2', verdict, blocking: mode === 'enforce' && verdict !== 'pass',
  reasons: verdict === 'pass' ? [] : ['Xem <b>bảng kê</b> & sao kê.'],
  checks: [{ detail: 'private-check' }], fingerprint: 'private-field',
});
const proposal = decision_review => ({ proposal_id: 'P', version: 1, decision_review });
const detail = decision => ({
  case: { case_key: 'C', release_id: 'R', money_state: 'short' },
  status: 'awaiting_approval', approvals: [], proposal: proposal(decision),
});

test('Both screens render only the public review, keep audit advisory and leave disabled mode unchanged', async () => {
  const { finora } = accountantFixture();
  const inbox = await createOwnerApi({ mock: true }).inbox('MCH-018');
  for (const [render, action] of [
    [decision => finora.views.accountantCase.render(detail(decision)), /data-cmd="execute"/],
    [decision => approvals({items:[{ ...inbox.items[0], decision_review: decision }]}, 0), /data-ow="approve"/],
  ]) {
    assert.equal(render(null), render(undefined));
    assert.doesNotMatch(render(null), /Gemini|decision-review/);
    const pass = render(review('pass'));
    assert.match(pass, /không thay thế chữ ký/);
    assert.match(pass, action);
    for (const verdict of ['review', 'block', 'unavailable']) {
      const audit = render(review(verdict, 'audit'));
      assert.match(audit, /Chỉ tham khảo/);
      assert.match(audit, action);
      const held = render(review(verdict));
      assert.match(held, /Recovery Quality Gate/);
      assert.match(held, /Tạm dừng ký/);
      assert.match(held, /&lt;b&gt;bảng kê&lt;\/b&gt; &amp; sao kê/);
      assert.doesNotMatch(held, /private-field|private-check|<b>bảng kê/);
      assert.doesNotMatch(held, action);
      assert.match(held, /data-cmd="propose"|data-ow="reject"/);
    }
  }
});

test('An enforced hold prevents signing, refund approval and handoff, including on a fresh read', async () => {
  const { finora } = accountantFixture();
  const { accountantCase, accountantProposal } = finora.views;
  const held = detail(review('block'));
  held.case.customer_money = true;
  assert.equal(accountantProposal.ready(held), false);
  assert.match(accountantProposal.suggest(held, null), /Tạm dừng ký và bàn giao/);
  const run = () => accountantCase.execute(async (url, body) => {
    assert.equal(body, undefined, 'no writes after a blocked review');
    return held;
  }, 'M', 'C', {reviewed: detail(review('pass'))});
  await assert.rejects(run(), {code: 'review_blocked'});
  held.status = 'approved';
  assert.doesNotMatch(accountantCase.render(held), /data-cmd="execute"|data-cmd="refund-preview"/);
  await assert.rejects(run(), {code: 'review_blocked'});
});

test('A new draft with a passing review has no signature or handoff', async () => {
  const { finora } = accountantFixture({search:'?principal=ACC-MAI'});
  const draft = detail(review('pass'));
  const open = {...draft, proposal:null, status:'open'};
  const writes = [];
  const request = async (url, body) => {
    if (body) writes.push(url.split('/').pop());
    return writes.length ? draft : open;
  };
  assert.equal(await finora.views.accountantCase.execute(request,'M','C',{reviewed:open}),'recheck');
  assert.deepEqual(writes, ['propose']);
  assert.equal(await finora.views.accountantCase.execute(request,'M','C'),'recheck');
  assert.deepEqual(writes, ['propose']);
  assert.match(finora.views.accountantCase.render(draft), /không kích hoạt giao dịch/);
});

test('A newer signed version cannot be handed off from the previous confirmation', async () => {
  const { finora } = accountantFixture();
  const reviewed = detail(review('pass'));
  const writes = [];
  const request = async (url, body) => {
    if (body) writes.push(url.split('/').pop());
    return writes.length ? {...reviewed, proposal:{...reviewed.proposal,version:2},status:'approved'} : reviewed;
  };
  await assert.rejects(finora.views.accountantCase.execute(request,'M','C',{reviewed}), {status:409});
  assert.deepEqual(writes, ['approve']);
});

test('Editing an AI-reviewed proposal requires viewing the new version before signing', async () => {
  const { finora } = accountantFixture();
  const viewed = detail(review('pass'));
  viewed.proposal.draft_package = { message: 'A' };
  viewed.form = { message: 'A' };
  let current = viewed;
  const writes = [];
  const request = async (url, body) => {
    if (!body) return current;
    writes.push(url.split('/').pop());
    if (url.endsWith('/revise')) current = { ...viewed, form: {message: 'B'},
      proposal: { ...viewed.proposal, version: 2, draft_package: {message: 'B'} } };
    if (url.endsWith('/approve')) current = { ...current, status: 'approved' };
    return current;
  };
  const run = () => finora.views.accountantCase.execute(request, 'M', 'C', {reviewed: current, message: 'B'});
  assert.equal(await run(), 'recheck');
  assert.deepEqual(writes, ['revise']);
  assert.equal(await run(), 'done');
  assert.deepEqual(writes, ['revise', 'approve', 'handoff']);
});

test('A hold arriving after a signature stops the automatic handoff', async () => {
  const { finora } = accountantFixture();
  const reviewed = detail(review('pass'));
  const writes = [];
  const request = async (url, body) => {
    if (body) writes.push(url.split('/').pop());
    return writes.length ? { ...detail(review('unavailable')), status: 'approved' } : reviewed;
  };
  await assert.rejects(finora.views.accountantCase.execute(request, 'M', 'C', { reviewed }),
    { code: 'review_blocked' });
  assert.deepEqual(writes, ['approve']);
});
