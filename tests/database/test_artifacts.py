import sqlite3
from concurrent.futures import ThreadPoolExecutor
from threading import Event

import pytest

from backend.shared_state.errors import DatabaseUnavailable, VersionConflict
from database.store import Store


def test_artifacts_version_history_and_scope(tmp_path):
    store = Store(tmp_path / 'state.sqlite')
    try:
        key = ('merchant', 'Z9', 'approval', 'case/1')
        assert store.put_artifact(*key, {'author': 'governance', 'payload': {'step': 1}, 'expected_version': 0}) == {
            'version': 1, 'revision': 1}
        with pytest.raises(VersionConflict):
            store.put_artifact(*key, {'author': 'governance', 'payload': {}, 'expected_version': 0})
        assert store.put_artifact(*key, {'author': 'governance', 'payload': {'step': 2}, 'expected_revision': 1}) == {
            'version': 2, 'revision': 2}
        assert store.get_artifact(*key)['payload'] == {'step': 2}
        assert [item['supersedes'] for item in store.artifact_history(*key)] == [None, 1]
        assert not store.list_artifacts('other', 'Z9', 'approval')
        assert not store.list_artifacts('merchant', 'Z9', 'approval', 'case%')
    finally:
        store.close()


def test_document_write_checks_absent_and_concurrent_drafts_atomically(tmp_path):
    store = Store(tmp_path / 'state.sqlite')
    try:
        key = ('merchant', 'Z9', 'policy_source', 'contract')
        draft_key = ('merchant', 'Z9', 'policy_transcript_draft', 'contract-1')
        write = dict(author='governance', payload={})
        store.put_artifact(*key, write)
        guard = dict(zone='Z9', kind=draft_key[2], key=draft_key[3], version=0)
        draft = dict(write, active_guard=dict(zone='Z9', kind=key[2], key=key[3], version=1))
        store.put_artifact(*draft_key, draft)
        store.put_artifact(*draft_key, draft)
        for expected in (0, 1):
            with pytest.raises(VersionConflict):
                store.put_artifact(*key, dict(write, active_guard=dict(guard, version=expected)))
        store.put_artifact(*key, dict(write, active_guard=dict(guard, version=2)))
        with pytest.raises(VersionConflict):
            store.put_artifact(*draft_key, draft)
        assert store.get_artifact(*key)['version'] == 2
        assert store.get_artifact(*draft_key)['version'] == 2
    finally:
        store.close()


def test_artifact_financial_release_pin_is_atomic_with_the_write(tmp_path):
    store = Store(tmp_path / 'pin.sqlite')
    key = ('shop', 'Z9', 'contract_amendment', 'clause')
    try:
        view = dict(snapshot_digest='inputs', engine_version='test', payload={})
        store.put_view('shop', dict(view, release_id='A'))
        pending = dict(author='governance', payload={'status':'pending'}, expected_version=0, expected_release_id='A')
        store.put_artifact(*key, pending)
        store.put_view('shop', dict(view, release_id='B'))
        with pytest.raises(VersionConflict):
            store.put_artifact(*key, dict(pending, payload={'status':'approved'}, expected_version=1))
        assert store.get_artifact(*key)['payload']['status'] == 'pending'
        assert len(store.artifact_history(*key)) == 1
    finally:
        store.close()


def test_legacy_roles_migrate_without_losing_memberships(tmp_path):
    path = tmp_path / 'legacy.sqlite'
    with sqlite3.connect(path) as connection:
        connection.execute('CREATE TABLE account_merchants (account_id TEXT, merchant_id TEXT, '
                           "access TEXT CHECK(access IN ('owner', 'manager')), position INTEGER, "
                           'PRIMARY KEY (account_id, merchant_id))')
        connection.execute("INSERT INTO account_merchants VALUES ('legacy', 'shop', 'manager', 0)")
    connection.close()
    store = Store(path)
    try:
        body = {'name': 'Demo', 'email': 'demo@example.test',
                'merchants': [{'merchant_id': 'shop', 'access': 'accountant'}]}
        store.put_account('new', body)
        assert store.get_account('new')['merchants'] == body['merchants']
        assert store._row('SELECT access FROM account_merchants WHERE account_id=?', ('legacy',)) == ('manager',)
    finally:
        store.close()


def test_zone_owner_and_merchant_scope_are_checked_before_any_write():
    store = Store(':memory:')
    key = ('shop', 'Z9', 'consent', 'example')
    try:
        for bad in (dict(author='recovery', payload={}),
                    dict(author='governance', payload={'nested': {'merchant_id': 'foreign'}}),
                    dict(author='governance', payload={}, active_guard=dict(
                        merchant_id='foreign', zone='Z9', kind='consent', key='x', version=0))):
            with pytest.raises(PermissionError):
                store.put_artifact(*key, bad)
        assert store.get_artifact(*key) is None
        store.put_artifact(*key, dict(author='governance', payload={'merchant_id': 'shop'}))
        assert store.get_artifact('foreign', *key[1:]) is None
    finally:
        store.close()


def _write(store):
    store.put_artifact('shop', 'Z6', 'CaseLifecycle', 'ORD-1', dict(author='resolution', payload={'status': 'open'}))
    store.append_audit(dict(merchant_id='shop', actor='a', action='case_opened', subject_ref='ORD-1', detail={}))
    store.append_outbox(dict(merchant_id='shop', event='CaseReopened', subject_refs=['ORD-1'], attributes={}))


def _count(store):
    return (len(store.artifact_history('shop', 'Z6', 'CaseLifecycle', 'ORD-1')), len(store.list_audit('shop')),
            len(store.list_outbox('shop')))


def test_transaction_commits_state_audit_and_event_together_or_not_at_all(tmp_path):
    path = tmp_path / 'atomic.sqlite'
    store = Store(path)
    try:
        with pytest.raises(RuntimeError), store.transaction():
            _write(store)
            assert _count(store) == (1, 1, 1)
            raise RuntimeError('process interrupted')
        assert _count(store) == (0, 0, 0)
        with store.transaction():
            with store.transaction():   # a composed write does not commit on its own
                _write(store)
            other = sqlite3.connect(path)
            assert other.execute('SELECT count(*) FROM artifacts').fetchone() == (0,)
            other.close()
        assert _count(store) == (1, 1, 1)
        with pytest.raises(VersionConflict), store.transaction():
            _write(store)
            store.put_artifact('shop', 'Z6', 'CaseLifecycle', 'ORD-1',
                               dict(author='resolution', payload={}, expected_version=9))
        assert _count(store) == (1, 1, 1)
    finally:
        store.close()


def test_other_threads_never_see_an_uncommitted_transaction(tmp_path):
    store = Store(tmp_path / 'isolated.sqlite')
    started = Event()
    try:
        with ThreadPoolExecutor(1) as pool:
            with store.transaction():
                _write(store)
                seen = pool.submit(lambda: (started.set(), _count(store))[1])
                assert started.wait(5)
            assert seen.result(5) == (1, 1, 1)
    finally:
        store.close()


def test_storage_failure_is_reported_as_unavailable(tmp_path):
    store = Store(tmp_path / 'closed.sqlite')
    store.close()
    for call in (store.health, store.list_views, lambda: _write(store)):
        with pytest.raises(DatabaseUnavailable):
            call()
