"""Shared owner/accountant results with isolated selections and transaction fencing."""
from datetime import date

from backend.financial_intelligence.trial_metrics import compare
from backend.orchestrator.trials import weekly_hours_delta
from test_api import stack  # noqa: F401
from test_case_flow import call

MID = 'MCH-011'
PATH = f'/api/merchants/{MID}/strategy/trials'
OWNER = 'ACC-LEHA'


def test_trial_measurement():
    start = date(2026, 11, 5)
    def group(day, fee, received, grace):
        return [dict(date=date(2026, 11, day), method_code='COD', expected_net_vnd=9000,
                     money_state='received', received_vnd=9000, bank_date=received, balance=0,
                     carrier_fee_vnd=fee, due_with_grace=grace) for _ in range(5)]
    rows = group(1, 500, '2026-11-03', '2026-11-02') + group(5, 400, '2026-11-06', '2026-11-07')
    rows.append(dict(rows[-1], money_state='short', balance=9000, bank_date=None, primary_code='COD_NOT_REMITTED'))
    rows.append(dict(rows[-1], balance=300, primary_code='FEE_OVERCHARGE'))
    fmt = lambda cut: compare(rows, start, 14, date(2026, 10, 1), cut)
    result = fmt(date(2026, 11, 28))
    assert result['changes'] == dict(fee=-100, days=-1, late=-83.3, open=9300)
    assert result['after']['days']['sample'] == 5
    assert result['after']['late']['sample'] == 6
    assert result['after']['open']['sample'] == 7
    item = dict(metrics=result, days=14, time_logs={'before': {'minutes': 120}})
    assert weekly_hours_delta(item) is None
    item['time_logs']['after'] = {'minutes': 60}
    assert weekly_hours_delta(item) == -0.5
    assert weekly_hours_delta(dict(item, metrics=fmt(date(2026, 11, 10)))) is None
    assert all(x is None for x in fmt(date(2026, 11, 10))['changes'].values())
    rows.pop(0)
    assert all(x is None for x in fmt(date(2026, 11, 28))['changes'].values())


def test_trial_api(stack):  # noqa: F811
    base = stack['url']
    status, data = call(base, PATH)
    assert status == 200 and not data['trials']
    scope = dict(release_id=data['release_id'], channel='TIKTOK', method='ESCROW', start='2026-11-07', days=14)
    status, preview = call(base, PATH + '/compare', scope)
    assert status == 200 and preview['metrics']['changes']['fee'] is None
    assert preview['metrics']['before']['orders'] == 3 and preview['metrics']['after']['orders'] == 5
    assert call(base, PATH + '/compare', dict(scope, method='COD'))[0] == 400
    assert call(base, PATH + '/compare', dict(scope, days=3))[0] == 400
    assert call(base, PATH + '/compare', dict(scope, start='2026-12-03'))[0] == 400
    assert call(base, PATH + '/compare', dict(scope, release_id='prior'))[0] == 409
    start = dict(scope, action='start', version=0, selection_version=1, confirmed=True)
    assert call(base, PATH, start, actor=OWNER)[0] == 409
    store = stack['api'].workflow.store
    store.put('Z7c', 'selection', MID, 'TIKTOK', dict(release_id=data['release_id'], actor=OWNER,
                                                     decision='process_change'), 'orchestrator', 0)
    for actor in [None, 'ACC-MAI']:
        assert call(base, PATH, start, actor=actor)[0] == (401 if actor is None else 403)
    for patch, status in [({'version': True}, 400), ({'selection_version': 3}, 409), ({'actor': 'forged'}, 400),
                          ({'confirmed': False}, 400), ({'release_id': 'old'}, 409)]:
        assert call(base, PATH, dict(start, **patch), actor=OWNER)[0] == status
    assert call(base, PATH, start, actor=OWNER)[0] == 200
    assert call(base, PATH, start, actor=OWNER)[0] == 409
    assert call(base, PATH, dict(start, version=1), actor=OWNER)[0] == 409
    row = call(base, PATH, actor='ACC-KHOA')[1]['trials'][0]
    assert row['actor'] == OWNER and row['metrics'] == preview['metrics']
    cmd = dict(channel='TIKTOK', release_id=data['release_id'], confirmed=True, action='continue', version=1)
    assert call(base, PATH, cmd, actor=OWNER)[0] == 200
    assert call(base, PATH, dict(cmd, version=2, action='pause'), actor=OWNER)[0] == 200
    assert call(base, PATH, dict(cmd, version=3), actor=OWNER)[0] == 409
    assert call(base, PATH, dict(start, version=3), actor=OWNER)[0] == 200
    assert call(base, PATH, dict(cmd, version=4, action='stop'), actor=OWNER)[0] == 200
    row = call(base, PATH)[1]['trials'][0]
    assert [i['action'] for i in row['history']] == ['stop', 'start', 'pause', 'continue', 'start']
    time = PATH + '/time'
    log = dict(channel='TIKTOK', release_id=data['release_id'], confirmed=True, version=5, minutes={'before': 0})
    for actor in (None, 'ACC-MAI'):
        assert call(base, time, log, actor=actor)[0] == (401 if actor is None else 403)
    for invalid in [{}, {'before': -1}, {'after': True}, {'after': 14 * 24 * 60 + 1}, {'outside': 5}]:
        assert call(base, time, dict(log, minutes=invalid), actor=OWNER)[0] == 400
    status, result = call(base, time, log, actor=OWNER)
    assert status == 200 and result['trials'][0]['weekly_hours_delta'] is None
    assert call(base, time, log, actor=OWNER)[0] == 409
    assert call(base, time, dict(log, version=6, minutes={'after': 180}), actor=OWNER)[0] == 200
    result = call(base, PATH)[1]['trials'][0]
    assert result['weekly_hours_delta'] is None  # the first period has only three orders
    assert result['time_logs']['before']['minutes'] == 0
    assert result['time_logs']['after']['actor'] == OWNER
    assert result['time_logs']['after']['source'] == 'owner_declared'
    assert result['history'][0]['action'] == 'time' and result['action'] == 'stop'
    assert call(base, PATH, dict(start, version=7, start='2026-12-01'), actor=OWNER)[0] == 200
    assert call(base, time, dict(log, version=8, minutes={'after': 60}), actor=OWNER)[0] == 400
    assert not call(base, PATH)[1]['trials'][0].get('time_logs')
    assert call(base, PATH.replace('011', '018'))[1]['trials'] == []
