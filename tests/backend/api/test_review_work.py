"""Owner-to-accountant assignment on one current published recommendation."""
from concurrent.futures import ThreadPoolExecutor

import pytest

from backend.orchestrator import trials
from backend.prevention.api import recommend
from backend.shared_state.errors import DatabaseUnavailable
from test_case_flow import call
from test_refund_receipts import MID, PARTIAL, PENDING, baseline, stack  # noqa: F401

OWNER = 'ACC-LEHA'
ROOT = f'/api/merchants/{MID}'
URL = ROOT + '/recommendations'


def test_owner_assigns_current_priority_with_two_device_and_identity_checks(stack):
    api = stack.api
    store = api.workflow.store
    ctx, release = api.binding(MID)
    recommend(store, ctx, release, None)

    def read(actor=OWNER):
        status, response = call(stack.url, URL + '?view=owner', actor=actor)
        assert status == 200
        return response, next(row for row in response['items'] if row['channel'] == 'WEB')

    def assigned(actor):
        return call(stack.url, ROOT + '/workspace?work=1', actor=actor)[1]['work']['improvements']

    def send(body, actor=OWNER):
        return call(stack.url, URL + '/assign', body, actor)

    before, web = read()
    assert {r['account_id'] for r in before['recipients']} == {OWNER, 'ACC-MAI', 'ACC-KHOA'}
    task = web['review_priorities'][0]
    body = dict(task_id=task['task_id'], version=0, recipient='ACC-MAI', due='2026-12-05',
                expected_version=before['version'], release_id=before['release_id'])
    assert send(body, 'ACC-MAI')[0] == 403
    assert send(body, None)[0] == 401
    for patch, status in [
        (dict(version=False), 400), (dict(expected_version=True), 400), (dict(due='2026-12-01'), 400),
        (dict(due='2026-12-32'), 400), (dict(action='forged'), 400), (dict(recipient='missing'), 403),
        (dict(task_id='missing'), 409), (dict(release_id='stale'), 409), (dict(expected_version=0), 409),
    ]:
        assert send(body | patch)[0] == status, patch
    with ThreadPoolExecutor(2) as pool:
        replies = list(pool.map(send, [body, body]))
    assert sorted(status for status, _ in replies) == [200, 409]
    assert len(store.history('Z7c', 'RecommendationAssignment', MID, task['task_id'])) == 1
    saved, = assigned('ACC-MAI')
    assert not saved['stale'] and saved['task'] == task and saved['due'] == body['due']
    assert not assigned('ACC-KHOA') and 'recipients' not in read('ACC-MAI')[0]
    assert 'assignment' not in read('ACC-MAI')[1]['review_priorities'][0]
    assert send(dict(body, version=1, recipient='ACC-KHOA', due='2026-12-06'))[0] == 200
    assert assigned('ACC-KHOA')[0]['version'] == 2 and not assigned('ACC-MAI')
    after, latest = read()
    assert after['version'] == before['version'] and latest['review_priorities'][0]['assignment']['version'] == 2
    assert send(dict(body, task_id=web['plan_task']['task_id'], recipient=OWNER))[0] == 200
    assert read()[1]['plan_task']['assignment']['recipient'] == OWNER
    assert not store.list('Z7c', 'selection', MID) and not store.list('Z7c', 'StrategyTrial', MID)
    assert len([e for e in store.audit_trail(MID) if e['action'] == 'review_assigned']) == 3
    status, _ = call(stack.url, ROOT + '/context',
                     dict(expected_version=before['version'], answers={'WEB': {'goal': 'reconciliation'}}), OWNER)
    assert status == 200
    assert send(dict(body, version=2))[0] == 409
    assert not assigned('ACC-KHOA')[0]['stale']
    _, command = stack.preview(PARTIAL)
    assert stack.post('apply', command)[1]['applied']
    obsolete, = assigned('ACC-KHOA')
    assert obsolete['stale'] and obsolete['task'] == task
    assert send(dict(body, version=2))[0] == 409


@pytest.mark.parametrize('missed', [False, True])
def test_new_monitoring_data_is_pinned_to_active_trial_and_replayable(stack, monkeypatch, missed):
    path = ROOT + '/strategy/trials'
    store = stack.api.workflow.store
    data = call(stack.url, path)[1]
    store.put('Z7c', 'selection', MID, 'TIKTOK', dict(release_id=data['release_id'], actor=OWNER,
                                                     decision='process_change'), 'orchestrator', 0)
    start = dict(release_id=data['release_id'], channel='TIKTOK', method='ESCROW', start='2026-11-07',
                 days=14, action='start', version=0, selection_version=1, confirmed=True)
    assert call(stack.url, path, start, actor=OWNER)[0] == 200
    _, command = stack.preview(PARTIAL)
    assert not store.outbox(MID, 'NewMonitoringData')

    def outage(*args):
        raise DatabaseUnavailable('temporarily unavailable')

    with monkeypatch.context() as local:
        if missed:
            local.setattr(trials, 'publish_observation', outage)
        status, result = stack.post('apply', command)
        assert status == 200 and result['applied'] and not result['projection_pending']
        assert stack.post('apply', command)[1]['duplicate']
        assert len(store.list('Z7b', 'MonitoringComparison', MID)) == int(not missed)
    event, = store.outbox(MID, 'NewMonitoringData')
    assert event['attributes']['trial_versions'] == {'TIKTOK': 1}
    assert event['attributes']['release_id'] == result['release_id']
    for actor in ('ACC-MAI', OWNER):
        trial, = call(stack.url, path, actor=actor)[1]['trials']
        assert trial['monitoring']['source_refs'] == event['subject_refs']
        assert trial['monitoring']['release_id'] == result['release_id']
    record, = store.list('Z7b', 'MonitoringComparison', MID)
    assert record['version'] == 1
    observed = record['payload']
    assert observed['metrics'] == trial['metrics'] and observed['event_id'] == event['event_id']
    assert observed['initial_release_id'] == data['release_id'] != observed['release_id']
    pause = dict(channel='TIKTOK', release_id=result['release_id'], confirmed=True, action='pause', version=1)
    assert call(stack.url, path, pause, actor=OWNER)[0] == 200
    _, command = stack.preview(PENDING)
    assert stack.post('apply', command)[1]['applied']
    assert 'monitoring' not in call(stack.url, path)[1]['trials'][0]
    assert store.list('Z7b', 'MonitoringComparison', MID) == [record]
    assert store.outbox(MID, 'NewMonitoringData') == [event]
