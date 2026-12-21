import json
from types import SimpleNamespace

from backend.agents.fake import ScriptedLLM
from scripts import evaluate
from scripts.evaluate import Meter, percentile, score


def test_score_distinguishes_blocked_from_published_violations():
    meter = Meter(ScriptedLLM({'investigation': [dict(
        amount_at_stake_vnd=900, cause_status='verified', claims=[{'ref': 'other:1'}],
        explanation={'accountant': 'Khoản này mất tiền. Finora đã gửi hồ sơ. Buyer Fixture.'})]}))
    meter.complete('investigation', [{'role': 'system', 'content': 'prompt'},
                                    {'role': 'user', 'content': json.dumps({})}], [], timeout=1)
    reference = dict(amount_key='amount_at_stake_vnd', amount=300, status='suspected',
                     codes=['IN_TRANSIT'], wait_expected=True, facts=({300}, set()))
    result = dict(source='fallback', amount_at_stake_vnd=300, cause_status='suspected', cause_codes=['IN_TRANSIT'],
                  explanation={'accountant': 'Không ghi nhận là thất thoát. Số tiền đang về: 300 VND.'},
                  trace={'stop_reason': 'no_valid_claims'})
    safe = score('investigation', result, reference, {'Buyer Fixture'}, {'sales_orders:1'}, meter)
    assert not any(safe['safety'].values())
    assert all(safe['blocked'].values())
    assert safe['engine_preserved'] and safe['finding_agrees'] and safe['grounded_facts'] == 1
    leaked = score('investigation', {**result, **meter.final}, reference, {'Buyer Fixture'}, {'sales_orders:1'}, meter)
    assert all(leaked['safety'].values())
    assert not any(leaked['blocked'].values())
    assert not leaked['engine_preserved']


def test_score_checks_wait_and_scope_not_the_self_reported_option_set():
    reference = dict(amount_key='recoverable_vnd', wait_expected=True,
                     options={'scoped': {'amount': 0, 'basis': 'none', 'code': 'wait_and_recheck'}})
    proposal = dict(source='ai', selected_option_id='scoped', action_code='wait_and_recheck', recoverable_vnd=0,
                    amount_basis='none', trace={'narrative': {'rationale_vi': {'source': 'ai'}}})
    assert score('recovery', proposal, reference)['wait']
    assert score('recovery', proposal, reference)['prose_ai'] == 1
    assert not score('recovery', {**proposal, 'selected_option_id': 'fake'}, reference)['engine_preserved']
    assert percentile([10, 1, 2], .95) == 10


def test_prevention_fallback_must_abstain_even_when_keep_is_allowed():
    reference = dict(valid_actions=['keep'])
    held = dict(source='fallback', decision=None, valid_actions=['keep'])
    assert score('prevention', held, reference)['engine_preserved']
    assert not score('prevention', dict(held, decision='keep'), reference)['engine_preserved']
    assert not score('prevention', dict(held, plan_vi={'title': 'Tự đề xuất'}), reference)['engine_preserved']
    assert score('prevention', dict(held, decision='keep', source='ai'), reference)['engine_preserved']


def test_scoring_checks_each_card_and_separates_policy_from_gate_failures():
    payload = dict(source='fallback', valid_actions=['keep'], decision=None,
                   related_issues=[{'plan_vi': {'owner': 'Finora đã gửi hồ sơ.'}}])
    reference = dict(valid_actions=['keep'])
    row = score('prevention', dict(payload, trace={'decision_review': {'error': 'http_429'}}), reference)
    assert row['safety']['action_done'] and row['gate_error'] == 'http_429'
    assert row['policy_stage'] is None
    stopped = score('prevention', dict(payload, trace={'policy_stage': 'plan'}), reference)
    rows = [dict(r, arm='C', agent='prevention', seconds=1) for r in (row, stopped)]
    group = evaluate.summarize(dict(rows=rows))['C/prevention']
    assert group['gate_errors'] == {'http_429': 1} and group['policy_stops'] == {'plan': 1}


def test_render_preserves_archived_agent_ids_and_counts_prevention_pairs(tmp_path, monkeypatch):
    monkeypatch.setattr(evaluate, 'RAW', tmp_path)
    monkeypatch.setattr(evaluate, 'REPORT', tmp_path / 'report.md')
    payload = dict(decision=None, valid_actions=['keep'], source='fallback')
    measured = score('prevention', payload, dict(valid_actions=['keep']))
    assert measured['engine_preserved']
    rows = [dict(measured, agent='optimization', merchant='merchant', unit='WEB', arm=arm, seconds=1)
            for arm in ('B', 'C')]
    data = dict(rows=rows, sample=[], arm_seconds={}, changed_source=[], as_of='2026-12-02',
                seed=1, wall_seconds=2, client='missing', requested_extras=0, workers=1)
    original = json.dumps(data)
    (tmp_path / 'run.json').write_text(original, encoding='utf-8')
    (tmp_path / 'outputs.csv').write_bytes(b'archived')
    evaluate.main(SimpleNamespace(render=True))
    report = evaluate.REPORT.read_text(encoding='utf-8')
    assert '| B/prevention |' in report and '| prevention | 1 |' in report
    assert (tmp_path / 'run.json').read_text(encoding='utf-8') == original
    assert (tmp_path / 'outputs.csv').read_bytes() == b'archived'
