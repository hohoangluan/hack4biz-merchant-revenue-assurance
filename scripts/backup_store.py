"""Encrypted backup of the Finora database and contract files, with a restore test.

python -B scripts/backup_store.py key                          # print a new key, keep it outside the project
python -B scripts/backup_store.py create OUT.finora            # safe while the application is running
python -B scripts/backup_store.py verify OUT.finora            # restore to a temporary folder and check it
python -B scripts/backup_store.py restore OUT.finora FOLDER    # FOLDER must not exist yet

The key comes from FINORA_BACKUP_KEY. AES-256-GCM: a file changed by one bit no longer opens.
Needs `pip install -e .[security]`.
"""
import argparse
from base64 import b64decode, b64encode
from contextlib import closing
from io import BytesIO
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import ZIP_DEFLATED, ZipFile

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
MAGIC = b'FINORA-BACKUP-1\n'
DATABASE = 'finora.sqlite'


def key():
    try:
        raw = b64decode(os.environ.get('FINORA_BACKUP_KEY', ''), validate=True)
    except ValueError:
        raw = b''
    if len(raw) != 32:
        raise SystemExit('FINORA_BACKUP_KEY must hold 32 bytes in base64. Make one with: backup_store.py key')
    return AESGCM(raw)


def create(target, database, contracts):
    with TemporaryDirectory() as folder:
        copy = Path(folder) / DATABASE
        # SQLite's own online backup: one consistent moment, even while the application writes.
        with closing(sqlite3.connect(f'{database.resolve().as_uri()}?mode=ro', uri=True)) as source, \
                closing(sqlite3.connect(copy)) as destination:
            source.backup(destination)
        packed = BytesIO()
        with ZipFile(packed, 'w', ZIP_DEFLATED, compresslevel=1) as archive:
            archive.write(copy, DATABASE)
            for file in sorted(contracts.rglob('*')) if contracts.is_dir() else ():
                if file.is_file() and not file.is_symlink():
                    archive.write(file, 'contracts/' + file.relative_to(contracts).as_posix())
    nonce = os.urandom(12)
    sealed = key().encrypt(nonce, packed.getvalue(), MAGIC)
    partial = target.with_name(target.name + '.partial')
    partial.write_bytes(MAGIC + nonce + sealed)
    partial.replace(target)


def restore(source, folder):
    raw = source.read_bytes()
    if not raw.startswith(MAGIC):
        raise SystemExit('Not a Finora backup')
    start = len(MAGIC)
    try:
        packed = key().decrypt(raw[start:start + 12], raw[start + 12:], MAGIC)
    except InvalidTag:
        raise SystemExit('Wrong key, or the file was changed') from None
    with ZipFile(BytesIO(packed)) as archive:
        archive.extractall(folder)


def check(folder):
    from database.store import Store
    with closing(sqlite3.connect(folder / DATABASE)) as db:
        assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',), 'The restored database is damaged'
        merchants = db.execute('SELECT count(*) FROM active_release').fetchone()[0]
    store = Store(folder / DATABASE)
    try:
        audit = store.verify_audit()
    finally:
        store.close()
    assert audit['ok'], f"The audit log was changed at entry {audit['broken_at']}"
    contracts = sum(p.is_file() for p in (folder / 'contracts').rglob('*')) if (folder / 'contracts').is_dir() else 0
    return dict(merchants=merchants, audit_entries=audit['entries'], audit_head=audit['head'], contracts=contracts)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('action', choices=('key', 'create', 'verify', 'restore'))
    parser.add_argument('file', nargs='?', type=Path)
    parser.add_argument('folder', nargs='?', type=Path)
    parser.add_argument('--database', type=Path, default=Path(os.environ.get('FINORA_DB_PATH') or ROOT / 'var' / DATABASE))
    parser.add_argument('--contracts', type=Path,
                        default=Path(os.environ.get('FINORA_CONTRACTS_DIR') or ROOT / 'var/policy-contracts'))
    args = parser.parse_args()
    if args.action == 'key':
        return print(b64encode(AESGCM.generate_key(256)).decode())
    if args.file is None or (args.action == 'restore') != (args.folder is not None):
        parser.error('give the backup file, and a new folder only for restore')
    started = perf_counter()
    if args.action == 'create':
        create(args.file, args.database, args.contracts)
        print(f'{args.file.name}: {args.file.stat().st_size / 1e6:.1f} MB, encrypted in {perf_counter() - started:.1f} s')
    elif args.action == 'verify':
        with TemporaryDirectory() as folder:
            restore(args.file, Path(folder))
            print(f'Restored and checked in {perf_counter() - started:.1f} s', check(Path(folder)))
    else:
        args.folder.mkdir(parents=True)   # never on top of live data
        restore(args.file, args.folder)
        print(f'Restored in {perf_counter() - started:.1f} s', check(args.folder))


if __name__ == '__main__':
    main()
