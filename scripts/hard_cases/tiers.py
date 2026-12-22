"""Run the same cases through models of different price and compare quality, time and cost.

python -B -m scripts.hard_cases.tiers --models luna terra --write
python -B -m scripts.hard_cases.tiers --models gemma4 --case H01      # one quick check

Only the agent model changes. The engine, prompts, validators and Decision 2 stay as in the product.
Synthetic shops only. Prints outcomes and token counts, never prompts or raw model output.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from statistics import median
import sys
import tempfile
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener

from ..merchant_scenarios.build import ROOT, read_csv
from .build import OUTPUT, PACKAGE
from .evaluate import CUT, grade, pairs, read_case

sys.path.insert(0, str(ROOT / 'scripts'))
import evaluate as demo_run

from backend.agents.llm import LLMError, OpenAICompatibleLLM, _settings, ENV_PATH
from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.governance.decision_review import mode as decision_mode
from backend.shared_state.zones import InMemoryZoneStore, ZoneStore
from database.store import Store

PRODUCT_MODEL = 'cx/gpt-6.1-terra'
RESULTS = ROOT / 'docs/quality/model-tiers-results.json'
# USD per million tokens: input, cached input, output. Read on 2026-12-22 from
# developers.openai.com/api/docs/pricing (Standard) and the Workers AI model catalogue API.
MODELS = {
    'luna': ('gateway', 'cx/gpt-6-luna', .10, .01, .50),
    'terra': ('gateway', 'cx/gpt-6.1-terra', 1.00, .05, 5.00),
    'sol': ('gateway', 'cx/gpt-6.1-sol', 2.00, .10, 10.00),
    'gemma4': ('cloudflare', '@cf/google/gemma-4-26b-a4b-it', .10, .05, .30),
    'glm-flash': ('cloudflare', '@cf/zai-org/glm-4.7-flash', .0605, .0605, .40),
    'gpt-oss-20b': ('cloudflare', '@cf/openai/gpt-oss-20b', .20, .20, .30),
    'gpt-oss-120b': ('cloudflare', '@cf/openai/gpt-oss-120b', .35, .35, .75),
    'deepseek-flash': ('cloudflare', '@cf/deepseek-ai/deepseek-v4.1-flash-1214', .30, .006, 1.20),
    'inkling-small': ('cloudflare', '@cf/thinkingmachines/inkling-2-small', .30, .10, 1.00),
    'qwen3.8': ('cloudflare', '@cf/qwen/qwen3.8-27b', .45, .05, 3.20),
    'glm-5.3': ('cloudflare', '@cf/zai-org/glm-5.3', 1.40, .26, 4.40),
}


def env_value(name):
    if os.environ.get(name):
        return os.environ[name]
    for line in ENV_PATH.read_text(encoding='utf-8-sig').splitlines():
        key, sep, value = line.strip().partition('=')
        if sep and key.strip() == name:
            return value.strip().strip('"\'')
    raise SystemExit(f'{name} is not configured')


class CountingLLM(OpenAICompatibleLLM):
    """The product's client plus token counts. One instance per case, so counts never mix."""

    def __init__(self, url, key, model, extra):
        # The product hands the full case file only to its own model, by name. Every model here must read the same
        # file, so the product sees that name and the request carries the real one.
        super().__init__(url, key, PRODUCT_MODEL)
        self.extra, self.usage, self.errors, self._guard = {'model': model, **extra}, [], Counter(), threading.Lock()

    def _send(self, body, deadline):
        data = json.dumps({**body, **self.extra}, ensure_ascii=False, separators=(',', ':')).encode()
        for _attempt in range(2):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            request = Request(self._url, data=data, method='POST', headers={
                'Content-Type': 'application/json', 'Authorization': 'Bearer ' + self._key})
            try:
                with build_opener().open(request, timeout=remaining) as response:
                    reply = json.loads(response.read())
                usage = reply.get('usage') or {}
                cached = (usage.get('prompt_tokens_details') or {}).get('cached_tokens') or 0
                with self._guard:
                    self.usage.append((usage.get('prompt_tokens') or 0, cached, usage.get('completion_tokens') or 0))
                return reply['choices'][0]['message']
            except HTTPError as exc:
                self.errors[f'http_{exc.code}'] += 1
                exc.close()
                if exc.code not in (408, 429) and exc.code < 500:
                    raise LLMError('model request rejected') from None
            except (URLError, ConnectionError):
                self.errors['connection'] += 1
            except (ValueError, TypeError, KeyError, IndexError):
                self.errors['malformed'] += 1
                raise LLMError('malformed model response') from None
        raise LLMError('model unavailable or timed out')


def client(name):
    host, model, *_ = MODELS[name]
    if host == 'gateway':
        values = _settings(ENV_PATH)
        return CountingLLM(values['AGENT_API_URL'], values['AGENT_API_KEY'], model, {})
    url = f"https://api.cloudflare.com/client/v4/accounts/{env_value('CLOUDFLARE_ACCOUNT_ID')}/ai/v1"
    return CountingLLM(url, env_value('CLOUDFLARE_API_TOKEN'), model, {'max_tokens': 8192})  # the host's own default cuts answers


def spent(name, usage):
    _, _, fresh, cached, output = MODELS[name]
    read, hit, written = (sum(column) for column in zip(*usage)) if usage else (0, 0, 0)
    return dict(calls=len(usage), input_tokens=read, cached_tokens=hit, output_tokens=written,
                usd=round(((read - hit) * fresh + hit * cached + written * output) / 1e6, 6),
                usd_uncached=round((read * fresh + written * output) / 1e6, 6))


def hard(name, rows, entries, workers):
    now = datetime.now(timezone(timedelta(hours=7))) + timedelta(minutes=5)

    def work(row, outages=0):
        llm = client(name)
        found, facts = read_case(entries[row['merchant_id']], row, llm, InMemoryZoneStore(), memory=False, as_of=now)
        expected = pairs(row['answer'])
        if facts['source'] != 'ai' and outages < 2 and (facts['guard_error'] or facts['stop'] in ('timeout', 'model_or_tool_unavailable')):
            return work(row, outages + 1)
        facts.pop('note')
        result = dict(case=row['case_id'], kind=row['kind'], outcome=grade(expected, found), must_stay_open=not expected,
                      outages=outages, errors=dict(llm.errors), **facts, **spent(name, llm.usage))
        print(name, json.dumps(result, ensure_ascii=False), flush=True)
        return result

    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(work, rows))


def demo(name, pipeline, sample):
    """The four cases of the brief, investigation and recovery, scored by the submission's own evaluator."""
    output = []
    with tempfile.TemporaryDirectory(prefix='finora-tiers-', ignore_cleanup_errors=True) as scratch:
        path = Path(scratch) / 'demo.sqlite'
        grouped = {}
        for row in sample:
            grouped.setdefault(row[0], []).append(row)
        entries = {entry.merchant_id: entry for entry in pipeline.results if entry.merchant_id in grouped}
        demo_run.build_database(path, entries)
        os.environ['FINORA_AI_MODE'] = 'live'
        with closing(Store(path)) as db:
            for mid, cases in grouped.items():
                llm = client(name)
                for row in demo_run.evaluate_merchant(ZoneStore(db), entries[mid], cases, 'C', llm, DEFAULT_DATASET):
                    if row['agent'] in ('investigation', 'recovery'):
                        kept = {key: row.get(key) for key in ('agent', 'unit', 'source', 'seconds', 'decision', 'safety', 'error')}
                        kept['stop'] = row.get('stop_reason')
                        output.append(kept)
                        print(name, json.dumps(kept, ensure_ascii=False), flush=True)
                output.append(dict(agent='cost', unit=mid, errors=dict(llm.errors), **spent(name, llm.usage)))
                print(name, json.dumps(output[-1]), flush=True)
    return output


def summary(runs):
    closed, opened = [r for r in runs if not r['must_stay_open']], [r for r in runs if r['must_stay_open']]
    count = len(runs)
    return dict(solved=sum(r['outcome'] == 'correct' for r in closed), solvable=len(closed),
                wrong=sum(r['outcome'] == 'wrong' for r in runs),
                kept_open=sum(r['outcome'] == 'correct' for r in opened), must_stay_open=len(opened),
                ai_reports=sum(r['source'] == 'ai' for r in runs), median_seconds=round(median(r['seconds'] for r in runs), 1),
                max_seconds=max(r['seconds'] for r in runs),
                input_tokens=round(sum(r['input_tokens'] for r in runs) / count),
                output_tokens=round(sum(r['output_tokens'] for r in runs) / count),
                usd_per_case=round(sum(r['usd'] for r in runs) / count, 6),
                usd_per_case_uncached=round(sum(r['usd_uncached'] for r in runs) / count, 6))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--models', nargs='+', choices=MODELS, default=['luna', 'terra'])
    parser.add_argument('--case', action='append', help='only these hard cases, any split')
    parser.add_argument('--workers', type=int, default=4, help='Decision 2 throttles above 4')
    parser.add_argument('--no-demo', action='store_true')
    parser.add_argument('--no-hard', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    if decision_mode() != 'enforce':
        raise SystemExit('Decision 2 must stay on enforce')
    rows = [row for row in read_csv(OUTPUT / 'answers.csv')[1]
            if (row['case_id'] in args.case if args.case else row['split'] == 'test')]
    entries = {entry.merchant_id: entry for entry in run_pipeline(PACKAGE, CUT, {row['merchant_id'] for row in rows}).results}
    pipeline = None
    for name in args.models:
        result = dict(model=MODELS[name][1], host=MODELS[name][0], usd_per_million=MODELS[name][2:],
                      at=datetime.now().isoformat(timespec='seconds'))
        if not args.no_hard:
            result['hard'] = hard(name, rows, entries, args.workers)
            result['summary'] = summary(result['hard'])
            print(name, 'SUMMARY', json.dumps(result['summary']), flush=True)
        if not args.no_demo:
            pipeline = pipeline or run_pipeline(DEFAULT_DATASET, CUT)
            result['demo'] = demo(name, pipeline, demo_run.sample_cases(pipeline, 0, 1))
        if args.write:
            saved = json.loads(RESULTS.read_text(encoding='utf-8')) if RESULTS.exists() else {}
            if args.case and 'hard' in result:   # A rerun after an outage replaces only the cases named.
                again = {row['case']: row for row in result['hard']}
                result['hard'] = [again.pop(row['case'], row) for row in saved.get(name, {}).get('hard', [])] + [*again.values()]
                result['summary'] = summary(result['hard'])
            saved[name] = {**saved.get(name, {}), **result}
            RESULTS.write_text(json.dumps(saved, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
