"""The encrypted backup opens only with its key, unchanged, and gives back the same records."""
import base64
from pathlib import Path
import sys

import pytest

pytest.importorskip('cryptography')
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import backup_store
from database.store import Store


def audit(n):
    return dict(merchant_id='M1', actor='a', action='x', subject_ref=f's{n}', detail={})


@pytest.fixture
def saved(tmp_path, monkeypatch):
    monkeypatch.setenv('FINORA_BACKUP_KEY', base64.b64encode(b'k' * 32).decode())
    live, contracts, target = tmp_path / 'live.sqlite', tmp_path / 'contracts', tmp_path / 'b.finora'
    contracts.mkdir()
    (contracts / 'c.pdf').write_bytes(b'contract')
    store = Store(live)
    store.append_audit(audit(1))
    backup_store.create(target, live, contracts)   # the store is still open, as in a running application
    store.append_audit(audit(2))
    store.close()
    return target, tmp_path / 'out'


def test_a_backup_restores_one_moment_with_its_audit_log_and_contracts(saved):
    target, out = saved
    backup_store.restore(target, out)
    found = backup_store.check(out)
    assert (found['audit_entries'], found['contracts']) == (1, 1)
    assert (out / 'contracts/c.pdf').read_bytes() == b'contract'
    assert b'SQLite format' not in target.read_bytes() and b'contract' not in target.read_bytes()


def test_a_changed_file_or_another_key_does_not_open(saved, monkeypatch):
    target, out = saved
    raw = bytearray(target.read_bytes())
    raw[-20] ^= 1
    broken = target.with_name('broken')
    broken.write_bytes(raw)
    with pytest.raises(SystemExit, match='changed'):
        backup_store.restore(broken, out)
    monkeypatch.setenv('FINORA_BACKUP_KEY', base64.b64encode(b'z' * 32).decode())
    with pytest.raises(SystemExit, match='Wrong key'):
        backup_store.restore(target, out)
    assert not out.exists()
