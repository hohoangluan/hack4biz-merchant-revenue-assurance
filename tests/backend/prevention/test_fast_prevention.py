"""Real C07 orchestration and route handlers with gated models and an in-memory store."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, wait
import json
from threading import Barrier, Event, Lock
from types import SimpleNamespace

import pytest

from backend.agents import gemini_decision, llm
from backend.api.routes import HttpError
from backend.api.routes.prevention import routes
from backend.governance.identity import Principal
from backend.orchestrator.service import Orchestrator
from backend.prevention.api import apply_owner_context, get_recommendations
from backend.prevention.artifacts import latest_run
from backend.shared_state.zones import InMemoryZoneStore, VersionConflict

from submission import submit
from test_prevention_baseline import demo_releases


CHANNELS = {'POS', 'WEB'}
EXPLANATION = 'Giữ phương thức thu hiện tại trong lúc kiểm tra chất lượng bảng kê.'


class GatedModel:
    model = 'test-c07'

    def __init__(self):
        self.lock = Lock()
        self.calls = Counter()
        self.waiting = [Event(), Event()]
        self.resume = [Event(), Event()]
        self.repeated = Event()
        self.fail_once = None

    def complete(self, agent, messages, tools, *, timeout):
        assert agent == 'prevention' and len(tools) == 1
        assert tools[0]['function']['name'] == 'submit_improvement'
        channel = json.loads(messages[1]['content'])['channel']
        assert channel in CHANNELS
        with self.lock:
            generation = self.calls[channel]
            self.calls[channel] += 1
            if generation:
                self.repeated.set()
            if all(self.calls[k] > generation for k in CHANNELS):
                self.waiting[generation].set()
        assert self.resume[generation].wait(15), 'test did not release the model'
        if generation == 0 and self.fail_once == channel:
            raise TimeoutError('scripted timeout')
        return submit(decision='keep', rationale_vi=EXPLANATION)


@pytest.fixture
def shop(monkeypatch, demo_releases, scripted_guard):
    # Isolate the C07 concurrency barrier from C03, exercised by test_prevention_evidence.
    monkeypatch.setattr('backend.orchestrator.prevention_evidence.collect', lambda *a, **kw: {})
    monkeypatch.setattr('backend.orchestrator.prevention_evidence.policy_reader', lambda *a: None)
    monkeypatch.setenv('FINORA_AI_MODE', 'live')

    def no_network(*args, **kwargs):
        pytest.fail('Unexpected model transport')

    monkeypatch.setattr(llm, 'provider_request', no_network)
    monkeypatch.setattr(gemini_decision, 'provider_request', no_network)
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == 'MCH-018')
    mid, model = ctx.merchant_id, GatedModel()
    owner = Principal('owner', 'Demo', {mid: 'owner'})
    db = InMemoryZoneStore()._db
    workflow = Orchestrator(db, None, model)
    api = SimpleNamespace(db=db, dataset=None, binding=lambda _: (ctx, release), workflow=workflow,
                          principal=lambda _: owner)
    handlers = {path.rsplit('/', 1)[-1]: handler for _, path, handler in routes(api)}

    def get(**query):
        return handlers['recommendations$']((mid,), {'view': ['owner'], **{k: [v] for k, v in query.items()}}, {}, owner)

    def assign(task_id, expected):
        payload = dict(task_id=task_id, expected_version=expected, version=0, recipient=owner.account_id,
                       release_id=release.release_id, due=release.as_of[:10])
        return handlers['assign$']((mid,), {}, payload, owner)

    futures = []

    def join():
        job = workflow.preparation.start(ctx, release)
        futures.append(job)
        return job

    try:
        yield SimpleNamespace(get=get, assign=assign, join=join, jobs=workflow.preparation, model=model, db=db,
                              degraded=workflow.degraded,
                              store=workflow.store, mid=mid, release=release)
    finally:
        for event in model.resume:
            event.set()
        if futures:
            assert not wait(futures, timeout=15).not_done


def test_parallel_channels_share_one_run_across_two_owner_reads(shop):
    status = shop.get(status='1')
    assert status['preview'] and not status['preparing'] and status['version'] is None
    assert 'items' not in status and not shop.model.calls
    barrier = Barrier(2, timeout=10)

    def load():
        barrier.wait()
        return shop.get()

    with ThreadPoolExecutor(2) as pool:
        reads = [pool.submit(load) for _ in range(2)]
        assert shop.model.waiting[0].wait(10), 'both channels must enter the model before either completes'
        job = shop.join()
        assert shop.join() is job
        for read in reads:
            board = read.result(timeout=5)
            assert board['release_id'] == shop.release.release_id
            assert board['preview'] and board['preparing'] and not board['retryable']
            assert board['version'] is None and 'recipients' not in board
            assert {item['channel'] for item in board['items']} == CHANNELS
            for item in board['items']:
                assert item['source'] == 'fallback' and item['options'] == []
                assert item['decision'] is item['channel_decision'] is item['verified_plan'] is None
                assert not item['rationale']
                assert item['selected'] is None
    status = shop.get(status='1')
    assert status['preview'] and status['preparing'] and 'items' not in status
    task = (board['items'][0].get('plan_task') or {}).get('task_id', 'preview-task')
    with pytest.raises(HttpError) as invalid:
        shop.assign(task, board['version'])
    assert invalid.value.status == 400
    with pytest.raises(VersionConflict):
        shop.assign(task, 0)
    assert not shop.db.entries and not shop.db.audit_log
    assert not get_recommendations(shop.store, shop.mid)

    shop.model.resume[0].set()
    rows = job.result(timeout=10)
    assert rows == get_recommendations(shop.store, shop.mid)
    assert all(r['trace']['decision_review']['verdict'] == 'pass' for r in rows)
    published = shop.get(status='1')
    assert not published['preview'] and not published['preparing'] and not published['retryable']
    assert published['version'] == 1 and 'items' not in published
    board = shop.get()
    assert board['version'] == published['version']
    assert {item['channel'] for item in board['items']} == CHANNELS
    for item in board['items']:
        assert item['decision'] == 'keep' and item['source'] == 'ai' and not item['stale']
        assert item['rationale'] == EXPLANATION and 'keep' in item['options']
    assert shop.model.calls == {'POS': 1, 'WEB': 1}


def test_returning_to_previous_goal_does_not_join_stale_generation(shop):
    def set_goal(goal):
        apply_owner_context(shop.store, shop.mid, {'WEB': {'goal': goal}})
        return shop.jobs.key(shop.release)

    before = set_goal('reconciliation')
    old = shop.join()
    assert shop.model.waiting[0].wait(10)
    assert set_goal('continuity') != before
    current = set_goal('reconciliation')
    new = shop.join()
    assert before != current and old is not new
    shop.model.resume[0].set()
    with pytest.raises(VersionConflict):
        old.result(timeout=10)
    assert shop.model.waiting[1].wait(10)
    assert latest_run(shop.store, shop.mid) is None
    assert shop.jobs.status(current) == (True, False)
    shop.model.resume[1].set()
    assert new.result(timeout=10) == get_recommendations(shop.store, shop.mid)
    board = shop.get()
    assert not board['preview'] and not board['retryable'] and not board['preparing']
    assert shop.model.calls == {'POS': 2, 'WEB': 2}


def test_timeout_does_not_relaunch_on_reads_and_retry_only_recomputes_failed_channel(shop):
    shop.model.fail_once = 'WEB'
    initial = shop.join()
    assert shop.model.waiting[0].wait(10)
    shop.model.resume[0].set()
    first = {r['channel']: r for r in initial.result(timeout=10)}
    assert first['POS']['source'] == 'ai'
    assert first['WEB']['source'] == 'fallback' and first['WEB']['trace']['stop_reason'] == 'timeout'
    assert 'prevention_ai' in shop.degraded[shop.mid]
    for reply in (shop.get(status='1'), shop.get(), shop.get()):
        assert reply['retryable'] and not reply['preparing'] and not reply['preview']
    assert shop.model.calls == {'POS': 1, 'WEB': 1}

    retry = shop.get(retry='1')
    assert retry['preparing'] and not retry['retryable']
    assert shop.model.repeated.wait(10)
    job = shop.join()
    assert shop.get(retry='1')['preparing']
    assert shop.join() is job
    shop.model.resume[1].set()
    final = {r['channel']: r for r in job.result(timeout=10)}
    assert final['POS'] == first['POS']
    assert final['WEB']['source'] == 'ai' and final['WEB']['trace']['decision_review']['verdict'] == 'pass'
    ready = shop.get()
    assert not ready['preparing'] and not ready['retryable'] and not ready['preview']
    assert ready['version'] > retry['version']
    assert 'prevention_ai' not in shop.degraded.get(shop.mid, set())
    assert shop.model.calls == {'POS': 1, 'WEB': 2}
