"""Cold start, model outage, read load and abrupt API+DB restart. Isolated local services only."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
from time import monotonic, sleep
from urllib.request import Request, urlopen

from run_services import ROOT, wait_for

SHOPS = ('MCH-011','MCH-018')
# Both model transports are replaced before the server starts. No live request or real key.
STUB = """
from time import sleep
from backend.agents import llm, gemini_decision
from backend.api.server import main
def slow(*a, **k):
    sleep(8)
    raise TimeoutError()
llm.OpenAICompatibleLLM._send = slow
gemini_decision._exchange = slow
main()
"""


def run(folder, seconds, clients):
    with ExitStack() as ports:
        sockets = [ports.enter_context(socket.socket()) for _ in range(2)]
        for sock in sockets:
            sock.bind(('127.0.0.1', 0))
        db, api = [str(s.getsockname()[1]) for s in sockets]
    token = secrets.token_urlsafe(32)
    env = dict(os.environ, FINORA_DB_PATH=str(folder/'case.sqlite'), FINORA_DB_TOKEN=token,
               FINORA_DB_PORT=db, FINORA_API_PORT=api, FINORA_DEMO='1', FINORA_API_HOST='127.0.0.1',
               FINORA_DB_URL='http://127.0.0.1:'+db, FINORA_FEATURED=','.join(SHOPS),
               FINORA_ACCOUNT_STORES=','.join(s+':owner' for s in SHOPS),
               FINORA_AI_MODE='live', FINORA_DECISION2_MODE='enforce', AGENT_API_URL='http://127.0.0.1:1',
               AGENT_API_KEY='test', AGENT_MODEL='cx/gpt-6.1-terra', GEMINI_API_KEY='test',
               GEMINI_API_KEY_BACKUP='', FINORA_REFRESH='0', FINORA_POLICY_REFRESH_HOURS='0',
               PYTHONPATH=str(ROOT/'src'), PYTHONIOENCODING='utf-8')
    base = 'http://127.0.0.1:'+api+'/api/'
    start = monotonic()
    def boot(stack, slow):
        for module, url in [('database.server',env['FINORA_DB_URL']+'/health'), ('backend.api.server',base+'session/accounts')]:
            args = ['-c',STUB] if slow and module=='backend.api.server' else ['-m',module]
            proc = stack.enter_context(subprocess.Popen([sys.executable,'-B',*args], cwd=ROOT, env=env,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)))
            stack.callback(proc.kill)
            wait_for(url,module,proc,token=token if module=='database.server' else None)
        with urlopen(Request(base+'session',data=b'{"account_id":"ACC-MAI"}',
                             headers={'Content-Type':'application/json'}), timeout=20) as response:
            return response.headers['Set-Cookie'].split(';')[0]

    def fetch(mid, path='ai-progress'):
        req = Request(base+'merchants/'+mid+'/'+path,headers={'Cookie':cookie})
        with urlopen(req, timeout=30) as response:
            return json.load(response)

    with ExitStack() as phase:
        cookie = boot(phase, True)
        initial = {m:fetch(m) for m in SHOPS}
        ids = {m:initial[m]['release_id'] for m in SHOPS}
        assert all(r['published'] for r in initial.values())
        print('Ready seconds',round(monotonic()-start,2),flush=True)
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
        # ExitStack kills both of this probe's processes while the model transport is failing.
    env.update(FINORA_AI_MODE='off', FINORA_DECISION2_MODE='off')
    start = monotonic()
    with ExitStack() as phase:
        cookie = boot(phase, False)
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


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seconds',type=int,default=120)
    p.add_argument('--clients',type=int,default=6)
    args=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='finora-recovery-') as directory:
        run(Path(directory),args.seconds,args.clients)
