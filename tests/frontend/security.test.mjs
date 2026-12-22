import assert from 'node:assert/strict';
import http from 'node:http';
import test from 'node:test';
import { createServer } from '../../src/frontend/server.mjs';

const listen = async server => {
  await new Promise(done => server.listen(0, '127.0.0.1', done));
  return `http://127.0.0.1:${server.address().port}`;
};

test('every answer carries the security headers and a client cannot call without limit', async () => {
  const backend = http.createServer((req, res) => {
    res.writeHead(200, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
    res.end('{}');
  });
  const web = createServer({ backend: await listen(backend), limits: { calls: 3, signIns: 2 } });
  const base = await listen(web);
  const get = cookie => fetch(`${base}/api/merchants`, { headers: { cookie: `finora_session=${cookie}` } });
  const signIn = () => fetch(`${base}/api/session`, { method: 'POST', body: '{}' });
  try {
    for (const path of ['/', '/khong-co', '/api/merchants']) {
      const { headers } = await fetch(base + path);
      assert.match(headers.get('content-security-policy'), /default-src 'self'.*object-src 'none'/, path);
      assert.equal(headers.get('x-content-type-options'), 'nosniff', path);
    }
    assert.equal((await get('a')).headers.get('cache-control'), 'no-store');
    assert.deepEqual([(await get('a')).status, (await get('a')).status], [200, 200]);
    const refused = await get('a');
    assert.equal(refused.status, 429);
    assert.ok(Number(refused.headers.get('retry-after')) > 0);
    assert.deepEqual(await refused.json(), { error: 'too_many_requests' });
    assert.equal((await get('b')).status, 200, 'another person is not held back');
    assert.deepEqual([(await signIn()).status, (await signIn()).status, (await signIn()).status], [200, 200, 429]);
  } finally {
    web.close();
    backend.close();
  }
});
