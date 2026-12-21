"""No live model calls. Artificial clock values here are only for testing the scorer."""
from itertools import count
from statistics import median

import pytest

from scripts.merchant_scenarios.reader_trial import ORACLE, benchmark
from scripts.merchant_scenarios.time_study import ROOT, SEQUENCES, arm_for, prepare, read, save, score
from scripts.merchant_scenarios.timed_reader import step


@pytest.fixture
def packets(tmp_path):
    records = {}
    for case in SEQUENCES['A']:
        task = dict(order=case, status='test', payable=123, grace='2026-01-01', docs=[[ORACLE[case][2], 'demo']])
        records[case] = {arm: dict(task=dict(task, text='explanation'), elapsed_s=cost)
                         for arm, cost in [('live', 8), ('off', 1)]}
    save(tmp_path / 'generation.json', dict(records=records))
    prepare(tmp_path)
    return tmp_path


def test_reader_never_exposes_labels_and_cannot_reset_clock_or_skip_proof(packets):
    timer = count(1_000_000_000, 1_000_000_000).__next__
    start = step(packets, 'A', ['start'], timer)
    assert 'live' not in start and 'off' not in start
    with pytest.raises(ValueError):
        step(packets, 'A', ['start'], timer)
    with pytest.raises(ValueError):
        step(packets, 'A', ['open', 'elsewhere'], timer)
    with pytest.raises(ValueError):
        step(packets, 'A', ['submit', 'wait', '0', ORACLE['P06'][2]], timer)
    with pytest.raises(ValueError):
        score(packets)
    with pytest.raises(ValueError, match='already started'):
        prepare(packets)


def test_trial_scores_all_cases_with_paired_timings_and_includes_errors(packets):
    for letter, cases in SEQUENCES.items():
        now = 0

        def send(*command):
            return step(packets, letter, list(command), lambda: now)

        send('start')
        tasks = read(packets / f'packet-{letter}.json')
        assert len({t['order'] for t in tasks}) == 6
        assert sum(arm_for(letter, c) == 'live' for c in cases) == 3
        for case, task in zip(cases, tasks):
            arm = arm_for(letter, case)
            assert bool(task['text']) == (arm != 'manual')
            action, amount, ref = ORACLE[case]
            now += 1_000_000_000
            send('open', ref)
            now += 2_000_000_000 if arm == 'live' else 4_000_000_000
            send('submit', action, str(amount), ref)
    result = score(packets)
    for baseline in ('manual', 'off'):
        comparison = result[baseline]['comparison']
        assert comparison['active_saved_s'] == 12 and comparison['active_saved_pct'] == 40
        assert comparison['median_paired_saved_s'] == 2 and comparison['faster_cases'] == 6
        assert comparison['exact_delta_pp'] == comparison['requests_saved'] == 0
        assert result[baseline]['summary']['live']['median_find_s'] == 1
        assert comparison['combined_saved_s'] == (-36 if baseline == 'manual' else -30)
    file = packets / 'answers-A.json'
    data = read(file)
    data['rows'][0]['amount'] += 1
    save(file, data)
    assert score(packets)['off']['summary']['live']['exact'] == 5
    data['rows'][0]['seconds'] = float('nan')
    save(file, data)
    with pytest.raises(ValueError):
        score(packets)


@pytest.mark.parametrize('field', ['negative', 'infinite', 'mismatched', 'incorrect_packet'])
def test_changed_inputs_not_scored(packets, field):
    file = packets / 'generation.json'
    data = read(file)
    record = data['records']['P06']['off']
    if field == 'mismatched':
        record['task']['payable'] += 1
    elif field == 'incorrect_packet':
        save(packets / 'packet-A.json', [])
    else:
        record['elapsed_s'] = float('inf') if field == 'infinite' else -1
    save(file, data)
    with pytest.raises(ValueError):
        score(packets)


def test_saved_synthetic_study_replays_and_matches_independent_business_expectations():
    folder = ROOT / 'docs/quality/ai-time-study'
    result = score(folder)
    assert result == read(folder / 'results.json')
    expected = benchmark.keyed(benchmark.OUTPUT / 'expected.csv')
    records = read(folder / 'generation.json')['records']
    for case, pair in records.items():
        target = expected[case]
        action = {'pending': 'wait', 'claim_cod': 'claim', 'refund': 'refund'}[target['check']]
        amount = int(target['secondary_vnd' if action == 'wait' else 'expected_vnd'])
        assert ORACLE[case][:2] == (action, amount)
        for record in pair.values():
            audit = record['audit']
            assert (audit['action'], audit['amount']) == ('wait_and_recheck' if action == 'wait' else action, amount)
            assert audit['signatures'] == {'refund': 2, 'claim': 1, 'wait': 0}[action]
        assert pair['off']['audit']['calls'] == 0
        assert pair['live']['audit']['investigation_guard'] == pair['live']['audit']['review'] == 'pass'
    live = [pair['live'] for pair in records.values()]
    assert sum(item['audit']['calls'] for item in live) == 49
    assert sum(item['audit']['explanation'] == 'ai' for item in live) == 4
    assert all(item['audit']['fields']['rationale_vi']['source'] == 'ai' for item in live)
    assert round(median(item['elapsed_s'] for item in live), 2) == 52.18
    for baseline, pct, requests in [('manual', 28.3, 3), ('off', 14.6, 1)]:
        summary = result[baseline]['summary']
        delta = result[baseline]['comparison']
        assert summary[baseline]['exact'] == summary['live']['exact'] == 6
        assert round(delta['active_saved_pct'], 1) == pct and delta['requests_saved'] == requests
        assert delta['combined_saved_s'] < 0
        assert all(pair[baseline]['reader'] != pair['live']['reader'] for pair in result[baseline]['pairs'].values())
    assert min(result['manual']['comparison']['leave_one_out_saved_pct'].values()) > 0
    assert result['off']['comparison']['leave_one_out_saved_pct']['P06'] < 0
