import sqlite3
import json
from io import BytesIO

import pytest

from database.store import Conflict, Store
from database.server import make_handler


def test_artifacts_version_history_and_scope(tmp_path):
    store = Store(tmp_path / 'state.sqlite')
    try:
        key = ('merchant', 'Z9', 'approval', 'case/1')
        assert store.put_artifact(*key, {'author': 'governance', 'payload': {'step': 1}, 'expected_version': 0}) == {
            'version': 1, 'revision': 1}
        with pytest.raises(Conflict):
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
            with pytest.raises(Conflict):
                store.put_artifact(*key, dict(write, active_guard=dict(guard, version=expected)))
        store.put_artifact(*key, dict(write, active_guard=dict(guard, version=2)))
        with pytest.raises(Conflict):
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
        with pytest.raises(Conflict):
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

def test_internal_token_and_artifact_scope_are_checked_at_dispatch():
    store = Store(':memory:')
    handler = make_handler(store, token='fixture-only')

    def dispatch(path, method, body=None, **headers):
        request = handler.__new__(handler)
        raw = json.dumps(body or {}).encode()
        request.path, request.rfile = path, BytesIO(raw)
        request.headers = {'Content-Length': str(len(raw)), **headers}
        responses = []
        request._send = lambda status, payload: responses.append((status, payload))
        request._dispatch(method)
        return responses[0][0]

    try:
        for path in ('/health', '/views', '/audit/shop', '/outbox?merchant_id=shop', '/artifacts/shop/Z9/consent/x'):
            assert dispatch(path, 'GET') == 401
        authorized = {'Authorization': 'Bearer fixture-only', 'X-Finora-Merchant': 'shop'}
        path = '/artifacts/shop/Z9/consent/example'
        assert dispatch(path, 'PUT', {'author': 'recovery', 'payload': {}}, **authorized) == 403
        assert dispatch(path, 'PUT', {'author': 'governance', 'payload': {'nested': {'merchant_id': 'foreign'}}},
                        **authorized) == 403
        assert dispatch('/artifacts/foreign/Z9/consent/example', 'PUT', {'author': 'governance', 'payload': {}},
                        **authorized) == 403
        assert dispatch(path, 'PUT', {'author': 'governance', 'payload': {'merchant_id': 'shop'}}, **authorized) == 200
    finally:
        store.close()
