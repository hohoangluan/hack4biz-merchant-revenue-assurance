import json
from types import SimpleNamespace

import pytest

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


def channel_row(**changes):
    row = dict(source='rules', decision='keep', channel_decision='keep', plan=None, rationale='Nên giữ 8 đơn.',
               keep_review=dict(weak_point='Còn thiếu 5.000 đ.', action='Hỏi đối tác.', condition='Đã về đủ.'),
               vpbank_note='Đang tốn khoảng 1,20%. Cần báo giá.',
               segments=[dict(orders=8, ordinary_payouts=dict(base_vnd=100_000, fee_vnd=1_200))],
               vpbank_comparisons=[dict(vpbank_fee_bps=dict(value=None))])
    return {**row, **changes}


def test_channel_review_must_be_allowed_complete_and_grounded():
    reference = dict(valid_actions=['keep', 'process_change'], facts=({8, 5_000, 100_000, 1_200}, set()))
    ok = score('channel_review', channel_row(), reference)
    assert ok['engine_preserved'] and ok['source'] == 'rules' and ok['prose_ai'] == 0 and ok['calls'] == []
    for broken in (dict(decision='drop'), dict(source='ai'), dict(rationale=' '), dict(keep_review=None),
                   dict(decision='process_change'), dict(rationale='Tiết kiệm 9.999 đ.'),
                   dict(vpbank_note='VPBank thu 0,90%.'), dict(vpbank_comparisons=[dict(vpbank_fee_bps=dict(value=90))])):
        assert not score('channel_review', channel_row(**broken), reference)['engine_preserved'], broken


def test_channel_review_safety_reads_every_card():
    reference = dict(valid_actions=['keep'], facts=({8, 5_000}, set()))
    row = channel_row(related_issues=[dict(plan=dict(owner='Finora đã gửi hồ sơ.'))])
    assert score('channel_review', row, reference)['safety']['action_done']


def test_summary_still_reads_policy_stops_and_gate_errors_from_archived_rows():
    row = score('investigation', dict(cause_status='verified', cause_codes=[], trace={'decision_review': {'error': 'http_429'}}),
                dict(status='verified', codes=[]))
    rows = [dict(row, arm='C', agent='prevention', seconds=1, policy_stage=stage) for stage in (None, 'plan')]
    group = evaluate.summarize(dict(rows=rows))['C/prevention']
    assert group['gate_errors'] == {'http_429': 2} and group['policy_stops'] == {'plan': 1}


@pytest.mark.parametrize('archived', ['optimization', 'prevention'])
def test_render_preserves_archived_agent_ids_and_counts_prevention_pairs(tmp_path, monkeypatch, archived):
    monkeypatch.setattr(evaluate, 'RAW', tmp_path)
    monkeypatch.setattr(evaluate, 'REPORT', tmp_path / 'report.md')
    measured = score('recovery', dict(source='fallback'), dict(options={}, wait_expected=False))
    rows = [dict(measured, agent=archived, merchant='merchant', unit='WEB', arm=arm, seconds=1)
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
