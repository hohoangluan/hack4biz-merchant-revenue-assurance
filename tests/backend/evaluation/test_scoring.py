import json

from backend.agents.fake import ScriptedLLM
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
