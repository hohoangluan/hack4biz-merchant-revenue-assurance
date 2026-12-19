"""Display choices are per member, role and merchant. A threshold never changes the books."""
from datetime import datetime

import pytest
from backend.api.pipeline import DEFAULT_DATASET, run_pipeline

from test_case_flow import call
from test_refund_receipts import stack, MID  # noqa: F401

PATH = f'/api/merchants/{MID}/work-preferences'
OWNER = 'ACC-LEHA'


@pytest.fixture(scope='module')
def baseline():
    if not DEFAULT_DATASET.exists():
        pytest.skip('BTC package required')
    cut = datetime.fromisoformat('2026-09-19T23:59:59+07:00')
    return run_pipeline(DEFAULT_DATASET, cut, {MID}).results[0]


def test_personal_and_versioned(stack):
    assert call(stack.url, PATH, actor=None)[0] == 401
    assert call(stack.url, PATH.replace(MID, 'NO-SUCH-SHOP'))[0] == 403
    assert call(stack.url, PATH)[1]['reading'] == 'standard'
    assert call(stack.url, PATH, {'version': 0, 'reading': 'guided'})[1]['version'] == 1
    assert call(stack.url, PATH, {'version': 0, 'reading': 'proof'})[0] == 409
    assert call(stack.url, PATH, {'version': 1, 'reading': 'proof', 'account_id': OWNER})[0] == 400
    assert call(stack.url, PATH, {'version': 1, 'alert_vnd': 1})[0] == 400
    assert call(stack.url, PATH, {'version': 0, 'reading': 'proof'}, OWNER)[0] == 400
    assert call(stack.url, PATH)[1]['reading'] == 'guided'
    assert 'reading' not in call(stack.url, PATH, actor=OWNER)[1]


def test_threshold_does_not_change_financial_position(stack):
    # The reference shop's discrepancies predate the final 28 days of the contest.
    url = '/api/owner/dashboard?period=28d'
    before = call(stack.url, url, actor=OWNER)[1]
    assert before['watched'] == []
    for value in (True, -1, 0, '100', 1.5):
        assert call(stack.url, PATH, dict(version=0, alert_vnd=value), OWNER)[0] == 400
    assert call(stack.url, PATH, dict(version=0, alert_vnd=1), OWNER)[0] == 200
    now = call(stack.url, url, actor=OWNER)[1]
    assert now['watched'] and all(row['merchant_id'] == MID for row in now['watched'])
    assert now['position'] == before['position'] and now['discrepancies'] == before['discrepancies']
    assert call(stack.url, PATH, dict(version=1, alert_vnd=None), OWNER)[0] == 200
    assert call(stack.url, url, actor=OWNER)[1]['watched'] == []


def test_owner_reminders_need_confirmation_and_can_be_withdrawn(stack):
    path = f'/api/merchants/{MID}'
    url = path + '/recommendations?view=owner'
    fields = dict(subject={'topic': 'goal'}, statement='Ưu tiên nhận tiền sớm trong kỳ cao điểm.')
    assert call(stack.url, path+'/knowledge/notes', fields)[0] == 403
    row = call(stack.url, path+'/knowledge/notes', fields, OWNER)[1]['item']
    key = path + '/knowledge/' + row['item_id']
    assert call(stack.url, url, actor=OWNER)[1]['reminders'] == []
    confirmed = call(stack.url, key+'/confirm', dict(version=row['version']), OWNER)[1]['item']
    assert call(stack.url, url, actor=OWNER)[1]['reminders'][0]['statement'] == fields['statement']
    assert 'reminders' not in call(stack.url, url)[1]
    assert call(stack.url, key+'/withdraw', dict(version=confirmed['version']), OWNER)[0] == 200
    assert call(stack.url, url, actor=OWNER)[1]['reminders'] == []
