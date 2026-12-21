"""Paired timing study for synthetic Finora accountant triage. No service database writes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from math import isfinite
import os
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from unittest.mock import patch

from . import reader_trial as trial

ROOT = trial.benchmark.ROOT
WORK = ROOT / '.cache' / 'accountant-timing'
SEQUENCES = {'A': ('P06', 'C08', 'R05', 'R01', 'C06', 'R10'),
             'B': ('R05', 'R01', 'C06', 'R10', 'P06', 'C08'),
             'C': ('R10', 'C06', 'R01', 'R05', 'C08', 'P06'),
             'D': ('C08', 'P06', 'R10', 'C06', 'R01', 'R05')}


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str) + '\n', encoding='utf8')


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def arm_for(letter, case):
    # Reuse the allocation from the earlier, independently answered A/B study.
    if (list(trial.ORACLE).index(case) % 2 == 0) == (letter in 'AC'):
        return 'live'
    return 'off' if letter in 'AB' else 'manual'


def question(records, letter, case):
    arm = arm_for(letter, case)
    if arm == 'manual':
        return dict(records[case]['off']['task'], text='')
    return records[case][arm]['task']


def check_records(records):
    if set(records) != set(SEQUENCES['A']):
        raise ValueError('Incomplete paired run')
    for case, pair in records.items():
        if set(pair) != {'live', 'off'}:
            raise ValueError('Missing arm')
        for generated in pair.values():
            elapsed = generated['elapsed_s']
            if type(elapsed) not in (int, float) or not isfinite(elapsed) or elapsed <= 0:
                raise ValueError('Invalid system time')
            if trial.ORACLE[case][2] not in dict(generated['task']['docs']):
                raise ValueError('Missing evidence')
        facts = [{k: v for k, v in pair[arm]['task'].items() if k != 'text'} for arm in ('live', 'off')]
        if facts[0] != facts[1]:
            raise ValueError('Different source documents')


def prepare(folder):
    records = read(folder / 'generation.json')['records']
    check_records(records)
    if any((folder / f'answers-{letter}.json').exists() for letter in SEQUENCES):
        raise ValueError('A reader has already started this trial')
    for letter, sequence in SEQUENCES.items():
        tasks = [question(records, letter, case) for case in sequence]
        save(folder / f'packet-{letter}.json', tasks)


def measure(folder):
    """Time generation on both arms from the same frozen pipeline release."""
    if (folder / 'generation.json').exists():
        raise ValueError('Choose a new study folder to preserve the first run.')
    folder.mkdir(exist_ok=True, parents=True)
    bench = trial.benchmark
    index = bench.keyed(bench.OUTPUT / 'index.csv')
    run = bench.run_pipeline(bench.PACKAGE, bench.CUT, {'MCH-901', 'MCH-902'})
    if run.failures:
        raise RuntimeError('Synthetic input failed validation')
    entries = {e.merchant_id: e for e in run.results}
    started = datetime.now(timezone.utc).isoformat()
    records = {}
    for arm in ('off', 'live'):
        with patch.dict(os.environ, FINORA_AI_MODE=arm, FINORA_DECISION2_MODE='off' if arm == 'off' else 'enforce',
                        AGENT_MODEL='cx/gpt-6.1-terra', GEMINI_DECISION_MODEL='gemini-decision-2'):
            model = trial.OpenAICompatibleLLM.from_env() if arm == 'live' else None
            if arm == 'live' and (not model or model.model != 'cx/gpt-6.1-terra'):
                raise RuntimeError('Configured Terra model required')

            def generate(case):
                doc = index[case]
                entry = entries[doc['merchant_id']]
                begin = perf_counter_ns()
                task, audit = trial.exercise(entry, doc['order_ids'], model)
                elapsed = (perf_counter_ns() - begin) / 1e9
                if trial.ORACLE[case][2] not in dict(task['docs']):
                    raise ValueError('Missing source document')
                print(case, arm, round(elapsed, 3), audit['calls'], audit['review'], flush=True)
                return dict(task=task, audit=audit, elapsed_s=elapsed)

            with ThreadPoolExecutor(max_workers=2) as pool:
                jobs = {case: pool.submit(generate, case) for case in SEQUENCES['A']}
                for case, job in jobs.items():
                    records.setdefault(case, {})[arm] = job.result()
    save(folder / 'generation.json', dict(started_utc=started, records=records))
    prepare(folder)


def score_pair(folder, records, letters, baseline):
    """Use every submitted response, including mistakes and live fallbacks."""
    pairs = {case: {} for case in SEQUENCES['A']}
    for letter in letters:
        packet = folder / f'packet-{letter}.json'
        if packet.exists() and read(packet) != [question(records, letter, c) for c in SEQUENCES[letter]]:
            raise ValueError('Displayed packet differs from stored task')
        data = read(folder / f'answers-{letter}.json')
        rows = data['rows']
        if data['form'] != letter or len(rows) != len(pairs):
            raise ValueError('Missing or mismatched reader sheet')
        for case, row in zip(SEQUENCES[letter], rows):
            task = question(records, letter, case)
            arm = arm_for(letter, case)
            opened = row['opened']
            seconds = row['seconds']
            if (row['order'] != task['order'] or not isinstance(opened, dict) or row['proof'] not in opened
                    or not set(opened) <= set(dict(task['docs']))
                    or type(seconds) not in (int, float) or not 0 < seconds < 86400
                    or any(type(at) not in (int, float) or not 0 <= at <= seconds for at in opened.values())
                    or type(row['requests']) is not int or row['requests'] < len(opened)
                    or type(row['amount']) is not int or row['amount'] < 0
                    or row['action'] not in ('refund', 'claim', 'clear', 'wait', 'verify')):
                raise ValueError('Invalid reader measurement')
            expected = trial.ORACLE[case]
            exact = (row['action'], row['amount'], row['proof']) == expected
            system = 0 if arm == 'manual' else records[case][arm]['elapsed_s']
            pairs[case][arm] = dict(reader=letter, active_s=seconds, system_s=system,
                                    combined_s=seconds + system, requests=row['requests'],
                                    exact=exact, found_s=opened.get(expected[2]))
    summary = {}
    for arm in (baseline, 'live'):
        rows = [pair[arm] for pair in pairs.values()]
        found = [r['found_s'] for r in rows if r['found_s'] is not None]
        summary[arm] = dict(n=len(rows), exact=sum(r['exact'] for r in rows),
                            requests=sum(r['requests'] for r in rows), found=len(found),
                            median_find_s=median(found) if found else None,
                            **{field: sum(r[field] for r in rows) for field in ('active_s', 'system_s', 'combined_s')})
    gains = [p[baseline]['active_s'] - p['live']['active_s'] for p in pairs.values()]
    saved = sum(gains)
    omit_one = {case: 100 * (saved - diff) / (summary[baseline]['active_s'] - pairs[case][baseline]['active_s'])
                for case, diff in zip(pairs, gains)}
    comparison = dict(active_saved_s=saved, active_saved_pct=100 * saved / summary[baseline]['active_s'],
                      median_paired_saved_s=median(gains), faster_cases=sum(v > 0 for v in gains),
                      leave_one_out_saved_pct=omit_one,
                      combined_saved_s=summary[baseline]['combined_s'] - summary['live']['combined_s'],
                      requests_saved=summary[baseline]['requests'] - summary['live']['requests'],
                      exact_delta_pp=100 * (summary['live']['exact'] - summary[baseline]['exact']) / len(pairs))
    return dict(pairs=pairs, summary=summary, comparison=comparison)


def score(folder):
    records = read(folder / 'generation.json')['records']
    check_records(records)
    return {baseline: score_pair(folder, records, letters, baseline)
            for letters, baseline in [('AB', 'off'), ('CD', 'manual')]}


def publish_evidence(source, destination):
    """Keep rendered synthetic prompts, provider status and anonymous responses without host clock offsets."""
    result = score(source)
    destination.mkdir(exist_ok=False, parents=True)
    save(destination / 'generation.json', read(source / 'generation.json'))
    for letter in SEQUENCES:
        path = f'answers-{letter}.json'
        sheet = read(source / path)
        save(destination / path, dict(form=sheet['form'], rows=sheet['rows']))
    if result != score(destination):
        raise ValueError('Export changed scoring')
    save(destination / 'results.json', result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, default=WORK)
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument('--measure-live', action='store_true')
    command.add_argument('--prepare', action='store_true')
    command.add_argument('--score', action='store_true')
    command.add_argument('--export', type=Path)
    args = parser.parse_args()
    if args.measure_live:
        measure(args.folder)
    elif args.prepare:
        prepare(args.folder)
    elif args.export:
        publish_evidence(args.folder, args.export)
    else:
        print(json.dumps(score(args.folder), ensure_ascii=False, indent=2))
