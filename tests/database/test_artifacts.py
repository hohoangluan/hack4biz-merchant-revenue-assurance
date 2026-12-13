import sqlite3

import pytest

from database.store import Conflict, Store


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
