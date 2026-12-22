"""Internal shift/assignment records are merchant-scoped, versioned and financially inert."""
from test_api import stack  # noqa: F401
from test_case_flow import call

ROOT = '/api/merchants/MCH-011'
PATH = f'{ROOT}/assignments'
KEY = 'ORD-00373'


def test_work_assignment(stack):  # noqa: F811
    base = stack['url']
    _, before = call(base, ROOT + '/workspace?work=1')
    assert {item['account_id'] for item in before['work']['recipients']} == {'ACC-MAI', 'ACC-KHOA'}
    assert all(set(item) == {'account_id', 'name'} for item in before['work']['recipients'])
    _, owner = call(base, ROOT + '/workspace?work=1', actor='ACC-LEHA')
    assert not owner['work']['recipients']
    body = dict(case_key=KEY, release_id=before['release_id'], version=0, recipient='ACC-KHOA',
                case_version=before['work']['cases'][KEY], due=before['as_of'], note='Rà lại giao dịch gốc')
    for patch, code in [
        ({'version': False}, 400), ({'case_version': True}, 400), ({'case_version': 0}, 409),
        ({'release_id': 'old'}, 409), ({'case_key': 'unknown'}, 409), ({'actor': 'ACC-KHOA'}, 400),
        ({'recipient': 'ACC-LEHA'}, 403), ({'recipient': 'unknown'}, 403),
        ({'note': '  '}, 400), ({'note': 'Gọi 0901234567'}, 400), ({'due': '2026-02-29'}, 400),
        ({'due': '2025-10-15'}, 400),
    ]:
        assert call(base, PATH, {**body, **patch})[0] == code, patch
    for actor in [None, 'ACC-LEHA']:
        assert call(base, PATH, body, actor=actor)[0] == (401 if actor is None else 403)
    stack['api'].workflow.degraded['MCH-011'] = set()  # Every publish leaves this entry, empty when all went well.
    status, saved = call(base, PATH, body)
    assert status == 200 and saved['actor'] == 'ACC-MAI' and saved['version'] == 1
    assert call(base, PATH, body)[0] == 409
    assert call(base, PATH, dict(body, version=1, recipient='ACC-MAI'), actor='ACC-KHOA')[0] == 200
    _, after = call(base, ROOT + '/workspace?work=1')
    assert before['queue'] == after['queue'] and before['work']['cases'] == after['work']['cases']
    assert after['work']['assignments'][KEY]['version'] == 2
    _, dashboard = call(base, '/api/owner/dashboard?merchant_id=MCH-011', actor='ACC-LEHA')
    assert any(shop.get('assignee') == 'Nguyễn Thu Mai'
               for group in dashboard['position']['groups'] for shop in group['stores'])
    history = call(base, f'{PATH}/{KEY}')[1]['history']
    assert [(row['version'], row['actor']) for row in history] == [(2, 'ACC-KHOA'), (1, 'ACC-MAI')]
    assert not call(base, f'/api/merchants/MCH-018/assignments/{KEY}')[1]['history']
    assert call(base, f'/api/merchants/MCH-001/assignments/{KEY}')[0] == 403


def test_shift_handover(stack):  # noqa: F811
    base = stack['url']
    _, report = call(base, ROOT + '/workspace?work=1')
    body = dict(case_key='shift', release_id=report['release_id'], version=0, recipient='ACC-KHOA',
                start='2026-11-26', end=report['as_of'], basis='ordered_at', group='all', note='Kiểm tra sổ')
    for patch in [dict(start='2026-12-03'), dict(end='2026-12-04'), dict(group='none'), dict(basis='unknown')]:
        assert call(base, PATH, dict(body, **patch))[0] == 400
    assert call(base, PATH, body)[0] == 200
    assert call(base, PATH, body)[0] == 409
    _, view = call(base, ROOT + '/workspace?work=1', actor='ACC-KHOA')
    assert view['work']['assignments']['shift']['note'] == body['note']
    assert view['queue'] == report['queue']
