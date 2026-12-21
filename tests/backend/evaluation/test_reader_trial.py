"""Offline checks for the shipped, counterbalanced decision exercises."""
import json
from pathlib import Path

import pytest

from scripts.merchant_scenarios.reader_trial import ORACLE, packet, reprint, score, score_files

FOLDER = Path(__file__).resolve().parents[3] / 'docs/quality/reader-trial'
KEY = json.loads((FOLDER / 'facilitator.json').read_text(encoding='utf8'))


def response(letter):
    rows = []
    for order, case in KEY[letter].items():
        action, amount, ref = ORACLE[case['case']]
        rows.append(dict(order=order, action=action, amount=amount, proof=ref, opened={ref: 1.5},
                         seconds=8 if case['arm'] == 'live' else 12, edits=0, repeated=0))
    return dict(form=letter, experience='new', rows=rows)


def test_counterbalanced_packet_and_offline_reprint(tmp_path):
    reprint(FOLDER, tmp_path)
    assert (FOLDER / 'facilitator.json').read_bytes() == (tmp_path / 'facilitator.json').read_bytes()
    versions = {}
    for letter in 'AB':
        sheet, encoded = packet(FOLDER, letter)
        assert packet(tmp_path, letter)[1] == encoded
        assert len(sheet['tasks']) == len(KEY[letter]) == 10
        assert {task['order'] for task in sheet['tasks']} == set(KEY[letter])
        assert [row['arm'] for row in KEY[letter].values()].count('live') == 3
        assert [row['arm'] for row in KEY[letter].values()].count('off') == 3
        versions[letter] = {task['order']: task for task in sheet['tasks']}
        for task in sheet['tasks']:
            assert 'arm' not in task and 'audit' not in task and 'case' not in task
            assert ORACLE[KEY[letter][task['order']]['case']][2] in dict(task['docs'])
    assert list(versions['A']) == list(reversed(versions['B']))
    for order, task in versions['A'].items():
        assert task['docs'] == versions['B'][order]['docs']
        assert {KEY[letter][order]['arm'] for letter in 'AB'} in ({'live', 'off'}, {'control'})
    live = [item['audit'] for form in KEY.values() for item in form.values() if item['arm'] == 'live']
    assert sum(row['calls'] for row in live) == 51
    assert all(row['review'] == row['investigation_guard'] == 'pass' for row in live)
    assert sum(row['explanation'] == 'ai' for row in live) == 4
    assert sum(row['fields']['rationale_vi']['source'] == 'ai' for row in live) == 5


def test_comparison_counts_controls_separately_and_uses_signed_deltas():
    a, b = response('A'), response('B')
    assert not score(KEY, [a])['new/comparison']['both_forms']
    result = score(KEY, [a, b])
    for arm in ('live', 'off'):
        assert result[f'new/{arm}']['exact'] == result[f'new/{arm}']['n'] == 6
        assert result[f'new/{arm}']['forms'] == {'A': 1, 'B': 1}
        assert result[f'new/{arm}']['responses'] == 2
        assert result[f'new/{arm}']['median_find'] == 1.5
    assert result['new/control']['n'] == result['new/handover']['n'] == 4
    assert result['new/comparison'] == dict(both_forms=True, median_seconds_saved=4,
                                            exact_delta_pp=0, serious_delta_pp=0)
    # Wrong evidence on a refund leaves the action and amount correct but is a serious error.
    a['rows'][0].update(proof='PAY-800012', opened={'PAY-800012': 1})
    result = score(KEY, [a, b])
    assert result['new/live']['action_ok'] == 6 and result['new/live']['exact'] == 5
    assert result['new/live']['found'] == 5
    assert result['new/comparison']['exact_delta_pp'] == -16.67
    assert result['new/comparison']['serious_delta_pp'] == 16.67
    b['experience'] = 'experienced'
    assert score(KEY, [a, b])['experienced/live']['n'] == 3
    assert score(KEY, [a, b])['experienced/live']['forms'] == {'A': 0, 'B': 1}


@pytest.mark.parametrize('field,value', [
    ('order', 'ORD-9410'), ('action', 'transfer'), ('amount', True), ('amount', 3.5), ('edits', -1),
    ('repeated', False), ('seconds', 0), ('seconds', float('nan')), ('seconds', float('inf')),
    ('opened', []), ('opened', {}), ('opened', {'PAY-800014': 9}), ('opened', {'PAY-800014': -1}),
    ('opened', {'PAY-800014': True}), ('opened', {'PAY-800014': float('nan')}), ('proof', 'UNREAD'),
])
def test_invalid_measurements_fail_closed(field, value):
    a = response('A')
    a['rows'][0][field] = value
    with pytest.raises(ValueError):
        score(KEY, [a])


def test_unknown_groups_incomplete_forms_and_replays(tmp_path):
    a = response('A')
    for responses in ([], [dict(a, form='X')], [dict(a, experience='ambiguous')], [dict(a, rows=a['rows'][:-1])]):
        with pytest.raises(ValueError):
            score(KEY, responses)
    file = tmp_path / 'result.json'
    file.write_text(json.dumps(a), encoding='utf8')
    assert score_files(FOLDER, [file])['new/live']['exact'] == 3
    with pytest.raises(ValueError, match='Duplicate response'):
        score_files(FOLDER, [file, file])
    a['rows'][0].update(proof='QC-410', opened={'QC-410': 1})
    file.write_text(json.dumps(a), encoding='utf8')
    with pytest.raises(ValueError, match='outside this case'):
        score_files(FOLDER, [file])
