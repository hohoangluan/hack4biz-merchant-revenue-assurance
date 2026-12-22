"""How many orders can one Finora process reconcile, and does the answer stay right when the volume grows?

python -B scripts/measure_capacity.py                  # 2,400 then 7,200 orders, then 5, 20 and 50 callers
python -B scripts/measure_capacity.py --write          # also save docs/quality/capacity-results.json

Every copy of the dataset must give the same findings as the original, so speed is never bought with a wrong answer.
No model is called. One CPU core. The BTC package is only read.
"""
import argparse
import csv
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime
from hashlib import md5
import json
import os
from pathlib import Path
import platform
import re
import shutil
import socket
from statistics import median
import subprocess
import sys
import tempfile
import time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from backend.api.pipeline import evaluate_snapshot, publication_body
from backend.cli import DEFAULT_AS_OF
from backend.common.paths import DEFAULT_DATASET
from backend.contracts.cases import case_refs
from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.policy_catalog import build_policy
from database.store import Store
from run_services import wait_for

RESULTS = ROOT / 'docs/quality/capacity-results.json'
AS_OF = datetime.fromisoformat(DEFAULT_AS_OF)


def copied(source, target, copies):
    """Repeat the shops under new shop numbers. Orders, amounts, dates and references stay as they are."""
    shutil.copytree(source, target, ignore=shutil.ignore_patterns('*.sqlite'))
    for path in target.rglob('*.csv'):
        with open(path, encoding='utf-8-sig', newline='') as file:
            header, *rows = csv.reader(file)
        text = path.read_text(encoding='utf-8-sig')
        if not re.search(r'\bMCH-\d{3}\b', text):
            continue
        body = [row for index in range(copies) for row in (
            [[re.sub(r'\bMCH-(\d{3})\b', lambda m: f'MCH-{int(m[1]) + 40 * index:03d}', cell) for cell in row] for row in rows])]
        with open(path, 'w', encoding='utf-8-sig', newline='') as file:
            csv.writer(file).writerows([header, *body])
    # The intake refuses a package whose files do not match its manifest, so the copy needs its own.
    for path in target.rglob('_manifest.json'):
        manifest = json.loads(path.read_text(encoding='utf-8'))
        for name, entry in manifest['files'].items():
            data = (target / name).read_bytes()
            entry.update(rows=len(list(csv.reader(data.decode('utf-8-sig').splitlines()))) - 1, md5=md5(data).hexdigest())
        manifest['order_cases'] *= copies
        path.write_text(json.dumps(manifest), encoding='utf-8')


def findings(result):
    """What a shop is told, without its number: cause, state, amount for every case, and the money totals."""
    return Counter((case.case_key, case.primary_code, case.money_state, case.cause_status, case.amount_at_stake_vnd)
                   for case in case_refs(result.release, result.context))


def measure(package, scratch):
    started = time.perf_counter()
    snapshots = ingest_package(package, receipt_id='RCPT-CAPACITY', received_at=AS_OF).snapshots
    ingest = time.perf_counter() - started
    seconds, answers, orders, cases, publish = [], {}, 0, 0, 0.0
    with closing(Store(Path(scratch) / 'capacity.sqlite')) as db:
        shops = len(snapshots)
        while snapshots:  # A finished shop is let go, as in real use, so memory does not grow with the batch.
            mid, snapshot = snapshots.popitem()
            started = time.perf_counter()
            result = evaluate_snapshot(EvaluationContext(snapshot, build_policy(snapshot), AS_OF))
            seconds.append(time.perf_counter() - started)
            started = time.perf_counter()
            db.publish(mid, publication_body(result, None))
            publish += time.perf_counter() - started
            answers[mid] = findings(result)
            orders += len(result.release.orders)
            cases += len(answers[mid])
    total = ingest + sum(seconds) + publish
    return dict(shops=shops, orders=orders, cases=cases, ingest_seconds=round(ingest, 2),
                engine_seconds=round(sum(seconds), 2), save_seconds=round(publish, 2), total_seconds=round(total, 2),
                orders_per_second=round(orders / total), shop_median_seconds=round(median(seconds), 3),
                shop_slowest_seconds=round(max(seconds), 3)), answers


def users(shops, levels, seconds):
    """Accountants opening the real API at once: one workspace for every eleven progress polls, no pause between calls."""
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = str(sock.getsockname()[1])
    base, names, rows = f'http://127.0.0.1:{port}/api/', [f'MCH-{i:03d}' for i in range(1, shops + 1)], []
    with tempfile.TemporaryDirectory(prefix='finora-capacity-', ignore_cleanup_errors=True) as folder:
        env = dict(os.environ, FINORA_DB_PATH=str(Path(folder) / 'load.sqlite'), FINORA_API_PORT=port, FINORA_DEMO='1',
                   FINORA_API_HOST='127.0.0.1', FINORA_FEATURED=','.join(names), FINORA_AI_MODE='off',
                   FINORA_ACCOUNT_STORES=','.join(name + ':owner' for name in names), FINORA_DECISION2_MODE='off',
                   FINORA_REFRESH='0', FINORA_POLICY_REFRESH_HOURS='0', PYTHONPATH=str(ROOT / 'src'))
        server = subprocess.Popen([sys.executable, '-B', '-m', 'backend.api.server'], cwd=ROOT, env=env,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            wait_for(base + 'session/accounts', 'application', server)
            login = Request(base + 'session', data=b'{"account_id":"ACC-MAI"}', headers={'Content-Type': 'application/json'})
            with urlopen(login, timeout=30) as response:
                cookie = response.headers['Set-Cookie'].split(';')[0]

            def person(number, stop):
                times, failed, count = [], 0, number
                while time.monotonic() < stop:
                    page = 'workspace' if count % 12 == 0 else 'ai-progress'
                    url = f'{base}merchants/{names[count % shops]}/{page}'
                    started = time.perf_counter()
                    try:
                        with urlopen(Request(url, headers={'Cookie': cookie}), timeout=30) as response:
                            response.read()
                        times.append((page, time.perf_counter() - started))
                    except OSError:
                        failed += 1
                    count += 1
                return times, failed

            for level in levels:
                stop = time.monotonic() + seconds
                with ThreadPoolExecutor(level) as pool:
                    results = list(pool.map(lambda n: person(n, stop), range(level)))
                row = dict(people=level, requests=sum(len(t) for t, _ in results), failed=sum(f for _, f in results))
                row['requests_per_second'] = round(row['requests'] / seconds)
                for page in ('workspace', 'ai-progress'):
                    values = sorted(v for t, _ in results for kind, v in t if kind == page)
                    row[page + '_p95_seconds'] = round(values[int(.95 * len(values))], 3)
                rows.append(row)
                print(json.dumps(row), flush=True)
        finally:
            server.kill()
            server.wait()
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--copies', type=int, nargs='+', default=[1, 3])
    parser.add_argument('--part', choices=('orders', 'users', 'all'), default='all')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    rows, reference = [], None
    for copies in args.copies if args.part != 'users' else []:
        with tempfile.TemporaryDirectory(prefix='finora-capacity-', ignore_cleanup_errors=True) as scratch:
            package = Path(DEFAULT_DATASET)
            if copies > 1:
                package = Path(scratch) / 'package'
                copied(DEFAULT_DATASET, package, copies)
            row, answers = measure(package, scratch)
            reference = reference or answers
            wrong = [mid for mid, answer in answers.items()
                     if answer != reference[f'MCH-{(int(mid[4:]) - 1) % 40 + 1:03d}']]
            row.update(copies=copies, shops_with_a_different_answer=len(wrong))
            rows.append(row)
            print(json.dumps(row), flush=True)
    load = users(40, [5, 20, 50], 6) if args.part != 'orders' else []
    data = dict(at=datetime.now().isoformat(timespec='seconds'), cpu=platform.processor(), cores_used=1,
                machine_threads=os.cpu_count(), python=platform.python_version(), orders=rows, users=load)
    if args.write:   # The two parts can run apart; a part that did not run keeps its last result.
        saved = json.loads(RESULTS.read_text(encoding='utf-8')) if RESULTS.exists() else {}
        data.update({part: saved.get(part, []) for part in ('orders', 'users') if not data[part]})
        RESULTS.write_text(json.dumps(data, indent=1) + '\n', encoding='utf-8', newline='\n')
    if any(row['shops_with_a_different_answer'] for row in rows):
        raise SystemExit('A copy gave a different answer')


if __name__ == '__main__':
    main()
