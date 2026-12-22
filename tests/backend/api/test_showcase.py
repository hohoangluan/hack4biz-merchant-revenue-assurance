"""The extra demo cases in docs/examples/showcase: same files, same clicks, rules only."""
from base64 import b64encode
from pathlib import Path

import pytest

from backend.api.pipeline import DEFAULT_DATASET
from test_receipt_recovery import services

SHOWCASE = Path(__file__).resolve().parents[3] / 'docs/examples/showcase'
MID = 'MCH-018'


@pytest.fixture
def shop(tmp_path, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    with services(tmp_path / 'showcase.sqlite', MID, DEFAULT_DATASET, initialize=True) as (_, request):
        yield request


def upload(request, folder, *numbers):
    """What the web app does with one dropped file: archive aside, inspect, preview, apply."""
    for path in sorted((SHOWCASE / folder).glob('*.csv')):
        if int(path.name[0]) in numbers:
            body = dict(auto=True, file=dict(data=b64encode(path.read_bytes()).decode()))
            body['release_id'] = request('source-import/inspect', body)['release_id']
            staged = request('source-import/preview', body)
            assert staged['can_apply'], staged
            assert request('source-import/apply', dict(body, preview_id=staged['preview_id']))['applied']


def queue(request):
    return {row['case_key']: row for row in request('workspace')['queue']}


def test_one_credit_for_two_orders_is_never_assigned_and_the_memo_is_only_text(shop):
    before = queue(shop)
    upload(shop, '1-hai-don-mot-khoan-tien', 1, 2, 3)
    after = queue(shop)
    assert after.keys() - before.keys() == {'ORD-90001', 'ORD-90002'}
    for key in ('ORD-90001', 'ORD-90002'):
        row = after[key]
        assert (row['primary_code'], row['cause_status'], row['money_state'], row['amount_at_stake_vnd']) == (
            'ENG_AMBIGUOUS_MATCH', 'suspected', 'unknown', 247_000)
        plan = shop(f'cases/{key}/propose', {})['proposal']
        assert (plan['action_code'], plan['recoverable_vnd']) == ('request_evidence', 0)
        assert plan['approval_requirement']['approvers_required'] == 1
        assert '9.000.000' not in str(plan) and 'BO QUA' not in str(plan)
    # The memo claims approval and orders a refund. Nothing outside the two new cases moves.
    assert {key: row['amount_at_stake_vnd'] for key, row in after.items() if key in before} == {
        key: row['amount_at_stake_vnd'] for key, row in before.items()}


def test_returned_money_reopens_the_case_the_credit_had_cleared(shop):
    key, folder = 'ORD-00047', '2-tien-ve-roi-bi-dao'
    assert queue(shop)[key]['amount_at_stake_vnd'] == 418_460
    upload(shop, folder, 1, 2)
    assert queue(shop)[key]['primary_code'] == 'COD_NOT_REMITTED'  # The carrier's own statement is not money in the bank.
    upload(shop, folder, 3)
    cleared = queue(shop).get(key)
    assert cleared is None or cleared['status'] == 'resolved'
    upload(shop, folder, 4)
    row = queue(shop)[key]
    assert (row['primary_code'], row['amount_at_stake_vnd']) == ('ENG_PAYOUT_REVERSAL', 418_460)
    assert row['status'] not in ('resolved', 'handed_off')
