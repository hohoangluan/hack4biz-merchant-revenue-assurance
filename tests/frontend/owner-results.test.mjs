import test from 'node:test';
import assert from 'node:assert/strict';
import { createOwnerApi } from '../../src/frontend/public/js/views/owner-api.js';
import { dashboard } from '../../src/frontend/public/js/views/owner-dashboard.js';

test('rejected refund proposals are a separate evidence metric, with a non-monetary empty state', async () => {
  const data = await createOwnerApi({ mock: true }).dashboard('28d');
  const rejected = value => dashboard({ ...data, rejected_refunds: value }, '')
    .split('Đề xuất hoàn bị từ chối')[1].split('</details>')[0];
  const empty = rejected({ cases: 0, amount_vnd: null });
  assert.match(empty, /Chưa có căn cứ/);
  assert.doesNotMatch(empty, /₫/);
  const known = rejected({ cases: 1, amount_vnd: 931000 });
  assert.match(known, /931\.000 ₫/);
  assert.match(known, /quyết định từ chối trong kỳ/);
  assert.match(known, /chưa chứng minh/);
});
