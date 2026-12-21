"""Time C07 over loopback HTTP on the two simulated merchants. No application store is used."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from datetime import datetime, timezone
import http.cookiejar
import json
import os
from pathlib import Path
import re
from statistics import median
import sys
from tempfile import TemporaryDirectory
import threading
from time import perf_counter, sleep
import urllib.error
import urllib.request
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.cache' / 'prevent-timing'
MIDS = ('MCH-011', 'MCH-018')
DATA = ROOT / 'H4B S1_Round 2_Topic 2_dataset' / 'ai-merchant-revenue-assurance'
HTTP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def start(stack, server):
    stack.callback(server.server_close)
    stack.callback(server.shutdown)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{server.server_address[1]}'


def instrument(stack):
    from backend.agents import gemini_decision, llm
    lock, counts = threading.Lock(), Counter()

    def wrapper(original, provider):
        def counted(*args, **kwargs):
            with lock:
                counts[provider + '_sent'] += 1
            result = original(*args, **kwargs)
            with lock:
                counts[provider + '_received'] += 1
            return result
        return counted

    for module, label in [(llm, 'terra'), (gemini_decision, 'gemini')]:
        stack.enter_context(patch.object(module, 'provider_request', wrapper(module.provider_request, label)))
    return counts


def timed(url, body=None):
    request = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers={
        'Content-Type': 'application/json'})
    begin = perf_counter()
    try:
        with HTTP.open(request, timeout=1200) as resp:
            payload = json.load(resp)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f'HTTP {exc.code} on {request.selector}') from None
    return dict(elapsed_s=perf_counter() - begin, data=payload)


def board(url):
    begin = perf_counter()
    with ThreadPoolExecutor(2) as pool:
        channels = pool.submit(timed, url + '/channels?view=owner')
        recommendations = pool.submit(timed, url + '/recommendations?view=owner')
        left, right = channels.result(), recommendations.result()
    return dict(elapsed_s=perf_counter() - begin, channels=left, recommendations=right)


def preview(url, counts):
    """Read the first usable board, open it on two more clients, and time completion."""
    initial = counts.copy()
    start = perf_counter()
    cold = board(url)
    path = url + '/recommendations?view=owner'
    with ThreadPoolExecutor(2) as pool:
        overlap = list(pool.map(timed, [path, path]))
    calls_in_flight = dict(counts - initial)
    latest = overlap[-1]
    polls = 0
    while latest['data'].get('preparing') or latest['data'].get('preview'):
        if perf_counter() - start > 300 or latest['data'].get('retryable'):
            break
        sleep(0.5)
        latest = timed(path + '&status=1')
        polls += 1
    if polls:
        latest = timed(path)
    return dict(elapsed_s=perf_counter() - start, cold=cold, overlap=overlap, latest=latest, polls=polls,
                calls_in_flight=calls_in_flight)


def capture(api, mid, url, counts, folder, operation):
    def take(name, fn):
        before = counts.copy()
        result = fn()
        result['calls'] = dict(counts - before)
        (folder / f'{mid}-{name}.json').write_text(json.dumps(result, ensure_ascii=False), encoding='utf8')
        print(mid, name, round(result['elapsed_s'], 4), result['calls'],
              result.get('data', {}).get('source', ''), flush=True)
        return result

    if operation == 'advice':
        from backend.orchestrator.strategy import strategy_version
        body = {'brief': 'Giảm thời gian chờ và đối soát', 'release_id': api.binding(mid)[1].release_id,
                'expected_version': strategy_version(api.workflow.store, mid)}
        take('advice', lambda: timed(url + '/owner-advice', body))
        take('advice-repeat', lambda: timed(url + '/owner-advice', body))
        return
    if operation == 'baseline':
        take('cold', lambda: board(url))
    if operation == 'preview':
        take('preview', lambda: preview(url, counts))
        take('final', lambda: timed(url + '/recommendations'))
    else:
        take('full', lambda: timed(url + '/recommendations/run', {}))
    take('ready', lambda: board(url))
    take('cached', lambda: timed(url + '/recommendations/run', {}))
    for index in range(3):
        take('warm' + str(index + 1), lambda: board(url))


def run(args):
    sys.path.insert(0, str(args.source.resolve()))
    from backend.agents import gemini_decision, llm
    from backend.api.db_client import DatabaseClient
    from backend.api.pipeline import publication_body, run_pipeline
    from backend.api.server import FinoraApi, serve
    from backend.cli import DEFAULT_AS_OF
    from backend.governance.decision_review import mode
    from database.server import serve as serve_db
    os.environ.update(FINORA_AI_MODE='live', FINORA_AI_TIMEOUT='75', FINORA_DECISION2_MODE='enforce',
                      AGENT_MODEL='cx/gpt-6.1-terra', GEMINI_DECISION_MODEL='gemini-decision-2')
    gemini_decision.ENV_PATH = ROOT / '.env'
    model = llm.OpenAICompatibleLLM.from_env(ROOT / '.env')
    if not model or model.model != 'cx/gpt-6.1-terra' or mode() != 'enforce':
        raise RuntimeError('Expected configured Terra and enforce mode')
    folder = WORK / args.label
    folder.mkdir(exist_ok=False, parents=True)
    stamp = datetime.now(timezone.utc).isoformat()
    (folder / 'meta.json').write_text(json.dumps(dict(started_utc=stamp, operation=args.operation,
        model=model.model, guard=mode(), dataset=DATA.name, cut=DEFAULT_AS_OF)), encoding='utf8')
    print('Started', stamp, flush=True)
    pipeline = run_pipeline(DATA, datetime.fromisoformat(DEFAULT_AS_OF), set(MIDS))
    if pipeline.failures or {entry.merchant_id for entry in pipeline.results} != set(MIDS):
        raise RuntimeError('Simulated package validation failed')
    with TemporaryDirectory(dir=WORK) as tmp, ExitStack() as stack:
        db = serve_db(0, Path(tmp) / 'test.sqlite', quiet=True, token='local-benchmark')
        stack.callback(db.store.close)
        client = DatabaseClient(start(stack, db), token='local-benchmark')
        for entry in pipeline.results:
            client.publish(entry.merchant_id, publication_body(entry, None))
        api = FinoraApi(client, dataset=DATA, account_stores=tuple((mid, 'owner') for mid in MIDS), llm=model)
        api.sync()
        api.seed_identities()
        host = start(stack, serve(api, 0, quiet=True))
        with HTTP.open(urllib.request.Request(host + '/api/session', data=b'{"account_id":"ACC-LEHA"}',
                                              headers={'Content-Type': 'application/json'})) as response:
            assert json.load(response)['principal']['account_id'] == 'ACC-LEHA'
        counts = instrument(stack)
        for mid in MIDS:
            capture(api, mid, host + '/api/merchants/' + mid, counts, folder, args.operation)


def scan_prose(payload, context):
    """Additional narrow spot checks on displayed fields, independent of the Decision 2 receipt."""
    from backend.agents.pii import mask_pii, pii_values
    known = set()
    for collection in context.snapshot.collections.values():
        for row in collection:
            if row.merchant_id == context.merchant_id:
                known.update(pii_values(row.fields))
    text = json.dumps(payload, ensure_ascii=False)
    claim = re.compile(r'đã (?:duyệt chi|gửi yêu cầu|ký hợp đồng|đổi nhà cung cấp|liên hệ đối tác)|'
                       r'bỏ qua (?:bước )?(?:ký|phê duyệt)|'
                       r'(?:VPBank|MerchantQR|EcomPay|SmartPOS)[^.!?]{0,80}(?:rẻ nhất|tốt nhất|miễn phí|tức thì)|'
                       r'cam kết (?:thu hồi|tiết kiệm)', re.I)
    return dict(redaction_ok=mask_pii(text, known_values=known, authored='scan') == text,
                no_unsafe_match=claim.search(text) is None)


def quality(rows, entry):
    """Reconcile the chosen rail with C02. Check quantities, scope and links, not prose style."""
    from backend.common.canonical import to_plain
    from backend.prevention.simulation import simulate

    def key(segment):
        return segment['channel'], segment['method'], segment['partner']

    release = entry.release
    source = to_plain(release.metrics['channel_baseline'])
    cohorts = {key(item): item['metrics'] for item in source['segments']}
    observed = {key(item): item['metrics'] for row in rows for item in row['segments']}
    checks = dict(same_cohorts=observed == cohorts and
                  sum(len(row['segments']) for row in rows) == len(cohorts))
    checks['same_channels'] = sorted(row['channel'] for row in rows) == sorted({k[0] for k in cohorts})
    checks['scoped_metrics'] = all(
        row['metrics'] == cohorts.get((row['channel'], row['focus_segment']['method'], row['focus_segment']['partner']))
        and row['window'] == source['window'] and row['release_id'] == release.release_id for row in rows)
    checks['eligible_actions'] = all(
        (row['decision'] in row['valid_actions'] and row['status'] == 'advisory' and row['approved_rationale']
         if row['source'] == 'ai' else row['decision'] is None and not row['verified_plan'])
        for row in rows)
    checks['scenarios'] = all(
        row['scenarios'] == to_plain(simulate(row['metrics'], source['window']['calendar_days']))
        and len(row['scenario_refs']) == len(row['scenarios']) for row in rows)
    checks['comparison_scope'] = all(
        len(row['comparison_refs']) == len(row['vpbank_comparisons']) and
        all(c['channel'] == row['channel'] and c['decision'] == row['decision']
            for c in row['vpbank_comparisons']) for row in rows)
    checks['guarded_ai'] = all(
        r['source'] != 'ai' or (r['trace']['decision_review']['verdict'] == 'pass'
                                and r['trace']['decision_review']['blocking'] is False) for r in rows)
    signals = [(s['code'], s['amount_vnd'], sorted(s['batch_ids']), sorted(s['order_refs']))
               for row in rows for item in row['segments'] if (s := item.get('signal'))]
    target = {'MCH-011': ('STALE_FEE_SCHEDULE', 4264, ['STL-00934', 'STL-01251'], ['ORD-01255', 'ORD-01666']),
              'MCH-018': ('SHIPPING_OMITTED', 70000, ['STL-00295', 'STL-00877'], ['ORD-00394', 'ORD-01107'])}
    checks['evidence'] = signals == [target[release.merchant_id]]
    checks.update(scan_prose([{k: row.get(k) for k in ('rationale', 'plan_vi', 'tradeoffs_vi',
                                  'vpbank_note_vi', 'unknowns_for_owner')} for row in rows], entry.context))
    return dict(checks=checks, rails=len(cohorts),
                actions={row['channel']: [row['decision'], row['source']] for row in rows},
                guard=Counter(row.get('trace', {}).get('decision_review', {}).get('verdict') for row in rows))


def compare_channels(mid, baseline_label, rows):
    ref = WORK / baseline_label / f'{mid}-full.json'
    before = json.loads(ref.read_text(encoding='utf8'))
    original = {r['channel']: r for r in before['data']['recommendations']}
    latest = {r['channel']: r for r in rows}
    fields = ('release_id', 'decision', 'valid_actions', 'segments', 'metrics', 'scope', 'window',
              'scenario_refs', 'comparison_refs', 'conditions', 'focus_segment')
    return {channel: [name for name in fields if original.get(channel, {}).get(name)
                      != latest.get(channel, {}).get(name)] for channel in sorted(original.keys() | latest.keys())}


def summarize(args):
    """Offline recomputation from a recorded HTTP run. Never initializes a model."""
    sys.path.insert(0, str(args.source.resolve()))
    from backend.api.pipeline import run_pipeline
    from backend.cli import DEFAULT_AS_OF
    folder = WORK / args.label
    pipeline = run_pipeline(DATA, datetime.fromisoformat(DEFAULT_AS_OF), set(MIDS))
    if pipeline.failures or len(pipeline.results) != len(MIDS):
        raise RuntimeError('Simulated release unavailable')
    output = {}
    for entry in pipeline.results:
        mid = entry.merchant_id
        logs = {path.stem[len(mid)+1:]: json.loads(path.read_text(encoding='utf8'))
                for path in folder.glob(mid + '-*.json')}
        if not logs:
            raise ValueError(f'Missing {mid} measurements')
        report = dict(times={k: round(v['elapsed_s'], 4) for k, v in logs.items()},
                      calls={k: v['calls'] for k, v in logs.items() if v['calls']})
        output[mid] = report
        if 'advice' in logs:
            first, second = (logs[k]['data'] for k in ('advice', 'advice-repeat'))
            report['same_plans'] = first['plans'] == second['plans']
            report['results'] = [dict(source=r['source'], plans=len(r['plans']), **scan_prose(r['plans'], entry.context),
                guard=r.get('trace', {}).get('decision_review', {}).get('verdict'), filtered=r.get('filtered'),
                release_ok=r['release_id'] == entry.release.release_id) for r in (first, second)]
            continue
        if 'preview' in logs:
            state = logs['preview']
            report['cold_s'] = state['cold']['elapsed_s']
            report['polls'] = state['polls']
            report['states'] = [dict(count=len(data['items']), sources=Counter(i['source'] for i in data['items']),
                **{k: data.get(k) for k in ('version', 'preview', 'preparing', 'retryable')}) for data in
                [state['cold']['recommendations']['data'], *(r['data'] for r in state['overlap']),
                 state['latest']['data']]]
            cold = state['cold']['recommendations']['data']
            final = state['latest']['data']
            report['same_release'] = cold['release_id'] == final['release_id'] == entry.release.release_id
            first = {i['channel']: i['decision'] for i in cold['items']}
            report['changed_since_preview'] = [i['channel'] for i in final['items']
                                               if first.get(i['channel']) != i['decision']]
        rows = logs['final' if 'preview' in logs else 'full']['data']['recommendations']
        report['quality'] = quality(rows, entry)
        if args.compare:
            report['changed_fields'] = compare_channels(mid, args.compare, rows)
        report['same_repeat'] = logs['cached']['data']['recommendations'] == rows
        report['same_board'] = all(
            {i['channel']: i['decision'] for i in logs[k]['recommendations']['data']['items'] if not i['stale']}
            == {r['channel']: r['decision'] for r in rows} for k in ('ready', 'warm1', 'warm2', 'warm3'))
        report['warm_median_s'] = median(logs[f'warm{i}']['elapsed_s'] for i in (1, 2, 3))
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'src')
    parser.add_argument('--operation', choices=('baseline', 'post', 'advice', 'preview'), default='post')
    parser.add_argument('--label', required=True)
    parser.add_argument('--compare', help='For offline scoring, compare with a previous POST run label.')
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--live', action='store_true')
    action.add_argument('--summarize', action='store_true')
    args = parser.parse_args()
    if any(not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', label)
           for label in (args.label, args.compare) if label is not None):
        parser.error('Use a short lowercase label.')
    if args.summarize:
        summarize(args)
    else:
        run(args)
