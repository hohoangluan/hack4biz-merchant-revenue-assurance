from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from backend.shared_state.errors import VersionConflict
from database.store import Store


def account(*members):
    return dict(name='Test', email='demo@example.org',
                merchants=[dict(merchant_id=mid, access=role) for mid, role in members])


@pytest.fixture
def db(tmp_path):
    store = Store(tmp_path / 'assignments.sqlite')
    store.put_account('owner', account(('A', 'owner'), ('B', 'manager')))
    store.put_account('other', account(('C', 'owner')))
    store.put_account('first', account(('C', 'accountant')))
    store.put_account('second', account())
    try:
        yield store
    finally:
        store.close()


TEAM = ('first', 'second')


def grant(version, target='first', mid='A'):
    return dict(account_id=target, store_id=mid, granted=True, expected_version=version)


def test_scope_isolation_and_persistence(db, tmp_path):
    other = db.store_access('other', TEAM)
    previous = db.store_access('owner', TEAM)
    assert previous['store_ids'] == ['A']
    assert previous['accountants'][0]['store_ids'] == []
    for mid in ('B', 'C'):
        with pytest.raises(PermissionError):
            db.store_access('owner', TEAM, grant(previous['version'], mid=mid))
    with pytest.raises(PermissionError):
        db.store_access('owner', ('second',), grant(previous['version']))
    saved = db.store_access('owner', TEAM, grant(previous['version']))
    assert db.store_access('other', TEAM) == other
    assert db.list_audit('C') == []
    again = Store(tmp_path / 'assignments.sqlite')
    try:
        assert again.store_access('owner', TEAM) == saved
        assert again.get_account('first')['merchants'] == account(('C', 'accountant'), ('A', 'accountant'))['merchants']
        assert len(again.list_audit('A', 'first')) == 1
    finally:
        again.close()


def test_audit_error_rolls_back_membership_and_version(db, monkeypatch):
    before = db.store_access('owner', TEAM)
    append = db.append_audit

    def fail_after_insert(body):
        append(body)
        raise RuntimeError('simulated audit failure')

    monkeypatch.setattr(db, 'append_audit', fail_after_insert)
    with pytest.raises(RuntimeError):
        db.store_access('owner', TEAM, grant(before['version']))
    assert db.store_access('owner', TEAM) == before
    assert db.list_audit('A') == []


def test_changed_owner_scope_invalidates_the_whole_matrix(db):
    db.put_account('owner', account(('A', 'owner'), ('B', 'owner')))
    before = db.store_access('owner', TEAM)
    db.put_account('owner', account(('A', 'owner')))
    with pytest.raises(PermissionError):
        db.store_access('owner', TEAM, grant(before['version'], mid='B'))
    with pytest.raises(VersionConflict):
        db.store_access('owner', TEAM, grant(before['version']))
    assert db.list_audit('A') == []


def test_concurrent_connections_cannot_apply_the_same_version(db, tmp_path):
    other = Store(tmp_path / 'assignments.sqlite')
    version = db.store_access('owner', TEAM)['version']
    race = Barrier(2)

    def write(store, target):
        race.wait(timeout=5)
        try:
            store.store_access('owner', TEAM, grant(version, target))
        except VersionConflict:
            return False
        return True

    try:
        with ThreadPoolExecutor(2) as pool:
            assert sum(pool.map(write, (db, other), TEAM)) == 1
        assert len(db.list_audit('A')) == 1
        assert db.store_access('owner', TEAM)['version'] == version + 1
    finally:
        other.close()
