"""Cold start, model outage, read load and an application kill inside an open transaction.

After the kill, everything committed before it must still be there, nothing of the interrupted write may
show, and a restart must finish the queued work on the same releases. Isolated local process only.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, closing
from http.client import HTTPException
import json
import os
from pathlib import Path
import socket
import sqlite3
import subprocess
import sys
import tempfile
from threading import Thread
from time import monotonic, sleep
from urllib.error import URLError
from urllib.request import Request, urlopen

from run_services import ROOT, wait_for

SHOPS = ('MCH-011','MCH-018')
# Both model transports are replaced before the server starts. No live request or real key.
# Revoking a store assignment on HOLD_STORE stops after its last write and before the commit.
STUB = """
import os
from pathlib import Path
from time import sleep
from backend.agents import llm, gemini_decision
from backend.api.server import main
from database.store import Store
def slow(*a, **k):
    sleep(8)
    raise TimeoutError()
llm.OpenAICompatibleLLM._send = slow
gemini_decision._exchange = slow
append_audit = Store.append_audit
def hold(self, body):
    record = append_audit(self, body)
    if body['action'] == 'store_access_revoked' and body['merchant_id'] == os.environ['HOLD_STORE']:
        Path(os.environ['HOLD_MARK']).touch()
        sleep(600)
    return record
Store.append_audit = hold
main()
"""


def committed_rows(path):
    """Every row of every table, as a separate connection sees it: committed data only."""
    with closing(sqlite3.connect(path)) as db:
        tables = [name for name, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        return {name: sorted(map(repr, db.execute(f'SELECT * FROM "{name}"'))) for name in tables}


def check_consistency(path):
    """A half-written transaction would break one of these."""
    with closing(sqlite3.connect(path)) as db:
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        # Each artifact identity has an unbroken version chain and a pointer at its newest version.
        assert not db.execute(
            'SELECT 1 FROM (SELECT merchant_id, zone, kind, artifact_key, COUNT(*) total, MIN(version) first, '
            'MAX(version) last FROM artifacts GROUP BY 1, 2, 3, 4) a LEFT JOIN active_pointers p '
            'USING (merchant_id, zone, kind, artifact_key) '
            'WHERE a.first != 1 OR a.total != a.last OR p.version IS NOT a.last').fetchall()
        # An active release is published with its input and its view.
        assert not db.execute(
            'SELECT 1 FROM active_release a LEFT JOIN financial_releases r USING (merchant_id, release_id) '
            'LEFT JOIN ui_views v USING (merchant_id, release_id) '
            'LEFT JOIN source_snapshots s ON s.merchant_id=a.merchant_id AND s.snapshot_digest=r.snapshot_digest '
            'WHERE r.release_id IS NULL OR v.release_id IS NULL OR s.merchant_id IS NULL').fetchall()


def run(folder, seconds, clients):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        api = str(sock.getsockname()[1])
    database, mark = folder/'case.sqlite', folder/'transaction-open'
    env = dict(os.environ, FINORA_DB_PATH=str(database), FINORA_API_PORT=api, FINORA_DEMO='1',
               FINORA_API_HOST='127.0.0.1', FINORA_FEATURED=','.join(SHOPS),
               FINORA_ACCOUNT_STORES=','.join(s+':owner' for s in SHOPS),
               FINORA_AI_MODE='live', FINORA_DECISION2_MODE='enforce', AGENT_API_URL='http://127.0.0.1:1',
               AGENT_API_KEY='test', AGENT_MODEL='cx/gpt-6.1-terra', GEMINI_API_KEY='test',
               GEMINI_API_KEY_BACKUP='', FINORA_REFRESH='0', FINORA_POLICY_REFRESH_HOURS='0',
               HOLD_STORE=SHOPS[0], HOLD_MARK=str(mark),
               PYTHONPATH=str(ROOT/'src'), PYTHONIOENCODING='utf-8')
    base = 'http://127.0.0.1:'+api+'/api/'
    start = monotonic()

    def call(path, cookie=None, body=None, method=None, timeout=30):
        headers = {'Content-Type': 'application/json', **({'Cookie': cookie} if cookie else {})}
        request = Request(base+path, data=None if body is None else json.dumps(body).encode(),
                          headers=headers, method=method)
        with urlopen(request, timeout=timeout) as response:
            return json.load(response), response.headers

    def login(account):
        return call('session', body={'account_id': account})[1]['Set-Cookie'].split(';')[0]

    def boot(stack, slow):
        args = ['-c', STUB] if slow else ['-m', 'backend.api.server']
        # In a Windows virtual environment sys.executable only launches Python, and a kill would miss the application.
        python = getattr(sys, '_base_executable', None) or sys.executable
        proc = stack.enter_context(subprocess.Popen([python, '-B', *args], cwd=ROOT,
                     env=env | {'__PYVENV_LAUNCHER__': sys.executable} if python != sys.executable else env,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)))
        stack.callback(proc.kill)
        wait_for(base+'session/accounts', 'application', proc)
        return proc

    def fetch(mid, path='ai-progress'):
        return call('merchants/'+mid+'/'+path, cookie)[0]

    def assignment(mid, granted, version):
        return call('account/store-access', owner, dict(
            account_id='ACC-KHOA', store_id=mid, granted=granted, expected_version=version), timeout=600)[0]

    def khoa(matrix):
        return next(a['store_ids'] for a in matrix['accountants'] if a['account_id'] == 'ACC-KHOA')

    contact = {'contactEmail': 'kiem.tra@example.com', 'address': '1 Đường Kiểm Thử, Quận 1'}
    with ExitStack() as phase:
        app = boot(phase, True)
        cookie, owner = login('ACC-MAI'), login('ACC-LEHA')
        initial = {m:fetch(m) for m in SHOPS}
        ids = {m:initial[m]['release_id'] for m in SHOPS}
        assert all(r['published'] for r in initial.values())
        print('Ready seconds',round(monotonic()-start,2),flush=True)
        # Writes acknowledged during the outage: these must survive the kill.
        call('merchants/'+SHOPS[0]+'/contact', owner, contact, 'PUT')
        matrix = call('account/store-access', owner)[0]
        assert set(SHOPS) <= set(khoa(matrix))
        version = assignment(SHOPS[1], False, matrix['version'])['version']
        stop = monotonic()+seconds
        def worker(n):
            times, signals, count = [], Counter(), 0
            while monotonic()<stop:
                m = SHOPS[(count+n)%len(SHOPS)]
                before = monotonic()
                if count%12==3:
                    response = fetch(m, 'workspace')['ai_progress']
                    signals['workspace'] += 1
                else:
                    response = fetch(m)
                    assert response['published']
                    signals['progress'] += 1
                assert response['release_id']==ids[m]
                signals[m] += 1
                for key in ('slow','unavailable','pending','failed'):
                    signals[key] += int(response.get(key,False))
                times.append(monotonic()-before)
                count += 1
                sleep(.15)
            return times, signals
        with ThreadPoolExecutor(clients) as pool:
            runs = list(pool.map(worker,range(clients)))
        times = sorted(v for ts,_ in runs for v in ts)
        signals = sum((s for _,s in runs),Counter())
        print('Load',len(times),'p95 seconds',round(times[int(.95*len(times))],3),dict(signals),flush=True)
        assert signals['slow'] and signals['unavailable'] and signals['workspace']

        def interrupted():
            try:
                assignment(SHOPS[0], False, version)
            except (URLError, OSError, HTTPException):
                return                      # the application was killed before it could answer
            raise AssertionError('the held write was acknowledged')

        writer = Thread(target=interrupted)
        writer.start()
        deadline = monotonic()+120
        while not mark.exists():
            assert monotonic() < deadline and writer.is_alive(), 'the held transaction never opened'
            sleep(.05)
        # The open transaction holds the only connection, so nothing else can commit from here on.
        committed = committed_rows(database)
        app.kill()
        app.wait()
        writer.join(60)
        assert not writer.is_alive()
    assert committed_rows(database) == committed, 'the kill changed committed data'
    check_consistency(database)
    print('Killed inside a transaction: committed rows unchanged, nothing half-written',flush=True)

    env.update(FINORA_AI_MODE='off', FINORA_DECISION2_MODE='off')
    start = monotonic()
    with ExitStack() as phase:
        boot(phase, False)
        cookie, owner = login('ACC-MAI'), login('ACC-LEHA')
        while True:
            status = [fetch(m) for m in SHOPS]
            assert all(r['published'] and r['release_id']==ids[m] for r,m in zip(status,SHOPS))
            if all(not r['pending'] and not r['projection_pending_count'] for r in status):
                break
            if monotonic()-start > 240:
                raise TimeoutError('recovery')
            sleep(.5)
        assert not any(r.get('failed') for r in status)
        for m in SHOPS:
            assert fetch(m, 'workspace')['ai_progress']['release_id']==ids[m]
        print('Same releases and queues after restart, seconds',round(monotonic()-start,2))
        assert fetch(SHOPS[0], 'profile')['profile']['contactEmail'] == contact['contactEmail']
        matrix = call('account/store-access', owner)[0]
        assert matrix['version'] == version and SHOPS[0] in khoa(matrix) and SHOPS[1] not in khoa(matrix)
        # The interrupted write left no lock or version behind: the same request now commits.
        matrix = assignment(SHOPS[0], False, version)
        assert matrix['version'] == version+1 and SHOPS[0] not in khoa(matrix)
        print('Acknowledged writes kept, interrupted write retried cleanly')
    check_consistency(database)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seconds',type=int,default=120)
    p.add_argument('--clients',type=int,default=6)
    args=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='finora-recovery-') as directory:
        run(Path(directory),args.seconds,args.clients)
