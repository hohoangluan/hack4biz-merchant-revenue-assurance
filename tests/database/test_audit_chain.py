import sqlite3

import pytest

from database.store import Store


def filled(path, rows=4):
    store = Store(path)
    for number in range(rows):
        store.append_audit(dict(merchant_id='M1', actor='ACC-MAI', action='approve', subject_ref=f'case/{number}',
                                detail={'số tiền': number}))
    return store


def tamper(path, sql):
    """Someone with the file itself can drop the triggers. The chain must still show the change."""
    with sqlite3.connect(path) as db:
        for name in ('audit_log_keep', 'audit_log_stay', 'audit_chain_keep', 'audit_chain_stay'):
            db.execute(f'DROP TRIGGER {name}')
        db.execute(sql)
    db.close()


def test_the_database_refuses_to_change_the_audit_log(tmp_path):
    store = filled(tmp_path / 's.sqlite')
    state = store.verify_audit()
    assert state['ok'] and state['entries'] == 4 and len(state['head']) == 64
    store.close()
    with sqlite3.connect(tmp_path / 's.sqlite') as db:
        for sql in ("UPDATE audit_log SET actor='x'", 'DELETE FROM audit_log', 'DELETE FROM audit_chain'):
            with pytest.raises(sqlite3.IntegrityError, match='append-only'):
                db.execute(sql)
    db.close()


@pytest.mark.parametrize('sql,at', [
    ("UPDATE audit_log SET actor='ACC-KHOA' WHERE subject_ref='case/1'", 2),
    ("DELETE FROM audit_log WHERE subject_ref='case/2'", 3),
    ("INSERT INTO audit_log VALUES ('z', 'M1', 'ACC-MAI', 'approve', 'case/9', '{}', '2026-12-22')", 5),
    ("DELETE FROM audit_chain WHERE seq=1", 1),
])
def test_an_edit_behind_the_application_is_found(tmp_path, sql, at):
    filled(tmp_path / 's.sqlite').close()
    tamper(tmp_path / 's.sqlite', sql)
    store = Store(tmp_path / 's.sqlite')
    state = store.verify_audit()
    store.close()
    assert not state['ok'] and state['broken_at'] == at


def test_an_older_store_is_sealed_once(tmp_path):
    filled(tmp_path / 's.sqlite').close()
    tamper(tmp_path / 's.sqlite', 'DROP TABLE audit_chain')
    store = Store(tmp_path / 's.sqlite')
    assert store.verify_audit()['ok']
    store.append_audit(dict(merchant_id='M1', actor='a', action='b', subject_ref='c', detail={}))
    assert store.verify_audit()['entries'] == 5
    store.close()


def test_a_rolled_back_change_leaves_no_seal(tmp_path):
    store = filled(tmp_path / 's.sqlite')
    with pytest.raises(RuntimeError), store.transaction():
        store.append_audit(dict(merchant_id='M1', actor='a', action='b', subject_ref='c', detail={}))
        raise RuntimeError
    assert store.verify_audit()['ok'] and store.verify_audit()['entries'] == 4
    store.close()
