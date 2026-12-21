"""Measure an isolated cold start and restart with providers disabled. No existing DB is touched."""
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from contextlib import ExitStack
from pathlib import Path

from run_services import ROOT, wait_for


def measure(path):
    with ExitStack() as stack:
        with ExitStack() as ports:
            sockets = [ports.enter_context(socket.socket()) for _ in range(3)]
            for sock in sockets:
                sock.bind(('127.0.0.1', 0))
            db, api, web = [str(sock.getsockname()[1]) for sock in sockets]
        token = secrets.token_urlsafe(32)
        env = dict(os.environ, FINORA_DB_PATH=str(path), FINORA_DB_TOKEN=token,
                   FINORA_DB_PORT=db, FINORA_API_PORT=api, FINORA_WEB_PORT=web, FINORA_DEMO='1',
                   FINORA_DB_URL='http://127.0.0.1:' + db, FINORA_BACKEND_URL='http://127.0.0.1:' + api,
                   FINORA_FEATURED='MCH-018,MCH-011', FINORA_ACCOUNT_STORES='MCH-018:owner,MCH-011:owner',
                   FINORA_AI_MODE='off', FINORA_DECISION2_MODE='off', FINORA_REFRESH='0',
                   PYTHONPATH=str(ROOT / 'src'), PYTHONIOENCODING='utf-8')
        start = time.monotonic()
        elapsed = lambda: round(time.monotonic() - start, 3)
        measures = {}
        for name, cmd, url in (
            ('database', [sys.executable, '-B', '-m', 'database.server'], env['FINORA_DB_URL'] + '/health'),
            ('api', [sys.executable, '-B', '-m', 'backend.api.server'], env['FINORA_BACKEND_URL'] + '/api/session/accounts'),
            ('web', ['node', 'src/frontend/server.mjs'], 'http://127.0.0.1:' + web + '/'),
        ):
            proc = stack.enter_context(subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)))
            stack.callback(proc.terminate)
            wait_for(url, name, proc, token=token if name == 'database' else None)
            measures[name] = elapsed()
        base = env['FINORA_BACKEND_URL']
        request = urllib.request.Request(base + '/api/session', data=b'{"account_id":"ACC-MAI"}',
                                         headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(request, timeout=15) as response:
            cookie = response.headers['Set-Cookie'].split(';')[0]
        for mid in ('MCH-018', 'MCH-011'):
            measures[mid] = {}
        while elapsed() < 180:
            for mid in ('MCH-018', 'MCH-011'):
                item = measures[mid]
                if 'idle' in item:
                    continue
                request = urllib.request.Request(f'{base}/api/merchants/{mid}/ai-progress', headers={'Cookie': cookie})
                with urllib.request.urlopen(request, timeout=30) as response:
                    status = json.load(response)
                if status['published']:
                    item.setdefault('published', elapsed())
                    if not status['pending'] and not status['projection_pending_count']:
                        item.update(idle=elapsed(), review=status['review'], failed=status.get('failed', False))
            if all('idle' in measures[m] for m in ('MCH-011', 'MCH-018')):
                return measures
            time.sleep(.25)
        raise TimeoutError(measures)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='finora-readiness-') as directory:
        for phase in ('cold', 'restart'):
            print(phase, json.dumps(measure(Path(directory) / 'trial.sqlite')), flush=True)
