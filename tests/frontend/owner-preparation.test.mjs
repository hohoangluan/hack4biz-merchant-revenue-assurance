import test from 'node:test';
import assert from 'node:assert/strict';
import {createOwnerApi} from '../../src/frontend/public/js/views/owner-api.js';
import {prevention} from '../../src/frontend/public/js/views/owner-channels.js';
import {createOwnerFixture} from '../../src/frontend/public/js/data/mock-api/owner.js';
import {readPrevention, watchPreparation, preparationNotice} from '../../src/frontend/public/js/views/owner-preparation.js';

const mid = 'MCH-018';
const scope = {merchant_id:mid, release_id:'current'};
const done = {...scope, version:2, preparing:false, items:[]};
const flush = () => new Promise(resolve => setImmediate(resolve));

test('a preview remains readable but cannot assign, select, or claim AI provenance', () => {
  const fixture = createOwnerFixture();
  const metrics = fixture('/api/merchants/MCH-018/channels?view=owner');
  const recs = fixture('/api/merchants/MCH-018/recommendations?view=owner');
  Object.assign(recs, {preview:true, preparing:true, recipients:[{account_id:'a',name:'Mai'}]});
  Object.assign(recs.items[0], {source:'ai', selected:'keep', channel_decision:'keep',
    narrative:{rationale_vi:{source:'ai'}}, plan_task:{task_id:'test'}});
  for (const view of ['plan','overview']) {
    const page = prevention(metrics, recs, recs.items[0].channel, 'Góc Bếp', view);
    assert.match(page, /Góc Bếp/);
    assert.match(page, /Xem trước số liệu/);
    assert.match(page, /Đang phân tích các kênh/);
    assert.doesNotMatch(page, /ow-strategy|ow-context|data-ow="review-goal"|data-review-task|data-copy-request|Đề xuất AI|data-verified-plan|Đã lưu|data-strategy-tracking|retry-prevention/);
  }
  assert.equal(recs.items[0].selected, 'keep');
  assert.match(preparationNotice({retryable:true}), /retry-prevention/);
  assert.doesNotMatch(preparationNotice({preparing:true,retryable:true}), /retry-prevention/);
  assert.equal(preparationNotice({version:1}), '');
});

test('status checks never request retries and an explicit retry remains a scoped read', async () => {
  const signal = new AbortController().signal;
  const calls = [];
  const api = createOwnerApi({transport: async (path, init) => {
    assert.equal(init.method,'GET');
    assert.equal(init.signal,signal);
    calls.push(path);
    return {ok:true, status:200, json:async()=>done};
  }});
  await api.recommendationStatus(mid,signal);
  await api.recommendations(mid,{signal,retry:true});
  await api.recommendations(mid,{signal});
  const base = '/api/merchants/MCH-018/recommendations?view=owner';
  assert.deepEqual(calls,[base+'&status=1',base+'&retry=1',base]);
});

test('reuse observations only for the same store and release, always reread the recommendations', async () => {
  const signal = new AbortController().signal;
  let metrics = {...scope}, recs = done, reads = 0, calls = 0;
  const api = {
    recommendations:async()=>{ calls++; return recs; },
    channels:async()=>{ reads++; return metrics; },
  };
  const page = await readPrevention(api,mid,null,signal);
  recs = {...done,version:3};
  assert.equal((await readPrevention(api,mid,page,signal)).recs.version,3);
  assert.equal(reads,1);
  assert.equal(calls,2);
  metrics = {...scope,release_id:'new'};
  recs = {...done,release_id:'new'};
  assert.equal((await readPrevention(api,mid,page,signal)).metrics.release_id,'new');
  assert.equal(reads,2);
  await assert.rejects(readPrevention(api,'other',page,signal),{status:409});
  recs = {...done,merchant_id:'other'};
  await assert.rejects(readPrevention(api,mid,page,signal),{status:409});
  recs = done;
  await assert.rejects(readPrevention(api,mid,null,signal),{status:409});
});

test('poll status with backoff, fetch one completed projection and stop', async t => {
  t.mock.timers.enable({apis:['setTimeout']});
  const controller = new AbortController();
  let polls = 0, reads = 0;
  const events = [];
  const api = {
    recommendationStatus: async()=>({...scope,preparing:++polls < 2}),
    recommendations: async()=>{ reads++; return done; },
  };
  watchPreparation(api,mid,'current',controller.signal,r=>events.push(r),e=>events.push(e));
  t.mock.timers.tick(1500); await flush();
  assert.deepEqual([polls,reads],[1,0]);
  t.mock.timers.tick(3000); await flush();
  t.mock.timers.tick(60000); await flush();
  assert.deepEqual([polls,reads],[2,1]);
  assert.deepEqual(events,[done]);
});

test('late status or final data cannot reappear on a different store or after a release change', async t => {
  t.mock.timers.enable({apis:['setTimeout']});
  for (const kind of ['abort','status','response']) {
    const controller = new AbortController();
    let resolve, reads = 0;
    const events = [];
    const api = {
      recommendationStatus:()=>new Promise(r=>{resolve=r;}),
      recommendations:async()=>{ reads++; return {...done,merchant_id:'other'}; },
    };
    watchPreparation(api,mid,'current',controller.signal,r=>events.push(r),e=>events.push(e.status));
    t.mock.timers.tick(1500);
    if (kind === 'abort') controller.abort();
    resolve({...scope,release_id:kind === 'status' ? 'other' : 'current'});
    await flush();
    assert.deepEqual(events,kind === 'abort' ? [] : [409]);
    assert.equal(reads,kind === 'response' ? 1 : 0);
  }
});

test('permission loss stops at once, and a broken connection pauses after three reads without re-running AI', async t => {
  t.mock.timers.enable({apis:['setTimeout']});
  for (const status of [403,503]) {
    const controller = new AbortController();
    let reads = 0;
    const events = [];
    const api = {
      recommendationStatus:async()=>{
        reads++;
        throw Object.assign(Error('not available'),{status});
      },
    };
    watchPreparation(api,mid,'current',controller.signal,r=>events.push(r),e=>events.push(e.status));
    for (const delay of [1500,3000,4500,6000,60000]) {
      t.mock.timers.tick(delay);
      await flush();
    }
    assert.deepEqual(events,[status]);
    assert.equal(reads,status === 403 ? 1 : 3);
  }
  const paused = preparationNotice({preview:true,preparing:true},'paused');
  assert.match(paused,/data-ow="reload"/);
  assert.doesNotMatch(paused,/retry-prevention/);
});
