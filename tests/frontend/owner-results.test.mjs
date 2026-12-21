import test from 'node:test';
import assert from 'node:assert/strict';
import { createOwnerApi } from '../../src/frontend/public/js/views/owner-api.js';
import { dashboard } from '../../src/frontend/public/js/views/owner-dashboard.js';

test('the overview drops the period report and keeps money that came back after handling', async () => {
  const data = await createOwnerApi({ mock: true }).dashboard('28d');
  const html = dashboard({ ...data, rejected_refunds: { cases: 1, amount_vnd: 931000 } }, '');
  assert.doesNotMatch(html, /Đề xuất hoàn bị từ chối|Báo cáo trong kỳ/);
  assert.match(html, /Tiền về sau xử lý/);
  const none = dashboard({ ...data, recovered: { ...data.recovered, after_intervention_vnd: 0 } }, '');
  assert.doesNotMatch(none, /Tiền về sau xử lý/);
});
