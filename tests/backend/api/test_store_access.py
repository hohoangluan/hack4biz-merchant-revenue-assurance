"""The demo owner can change one link without rotating the accountant's cookie."""
import json
from dataclasses import replace
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener

import pytest

from backend.api.account import ACCOUNT_ID, DEMO_STORES
from backend.api.db_client import DatabaseClient
from backend.api.pipeline import ENGINE_VERSION
from backend.api.routes import load_routes
from backend.api.server import FinoraApi, serve
from database.server import serve as serve_database
from test_api import _start, _stop

PATH = 'account/store-access'
MAI, KHOA = 'ACC-MAI', 'ACC-KHOA'


@pytest.fixture
def access_api(tmp_path, monkeypatch):
    monkeypatch.delenv('FINORA_ALLOW_PRINCIPAL_HEADER', raising=False)
    db = serve_database(0, tmp_path / 'access.sqlite', token='test-only', quiet=True)
    client = DatabaseClient(_start(db), token='test-only')
    api = FinoraApi(client, demo=True)
    for mid in [m for m, _ in DEMO_STORES] + ['MCH-040']:
        client.put_view(mid, dict(release_id=mid, snapshot_digest=mid, engine_version=ENGINE_VERSION,
                                  payload=dict(merchant_id=mid, release_id=mid,
                                               store=dict(name='Shop ' + mid, location='VN', profile={}))))
    api.sync()
    web = serve(api, 0, quiet=True)
    base = _start(web)

    def login(actor=None):
        browser = build_opener(HTTPCookieProcessor(CookieJar()))

        def call(path=PATH, body=None, **headers):
            data = None if body is None else json.dumps(body).encode()
            request = Request(base + '/api/' + path, data, {'Content-Type': 'application/json', **headers})
            try:
                with browser.open(request, timeout=5) as response:
                    return response.status, json.load(response)
            except HTTPError as exc:
                return exc.code, json.load(exc)

        if actor:
            assert call('session', {'account_id': actor})[0] == 200
        return call

    try:
        yield api, login
    finally:
        _stop(web)
        _stop(db)
        db.store.close()


def change(matrix, mid, grant, target=KHOA):
    return dict(account_id=target, store_id=mid, granted=grant, expected_version=matrix['version'])


def test_grant_revoke_and_stale_tabs_use_the_same_signed_session(access_api):
    api, login = access_api
    owner, accountant = login(ACCOUNT_ID), login(KHOA)
    assert login()()[0] == 401
    status, before = owner()
    assert status == 200 and set(before) == {'version', 'stores', 'accountants'}
    assert before['stores'] == [{'id': mid, 'name': 'Shop ' + mid} for mid, _ in DEMO_STORES]
    assert before['accountants'] == [
        dict(account_id=MAI, name='Nguyễn Thu Mai', store_ids=[mid for mid, _ in DEMO_STORES]),
        dict(account_id=KHOA, name='Phạm Minh Khoa', store_ids=['MCH-018', 'MCH-011'])]
    profile = 'merchants/MCH-025/profile'
    assert accountant(profile)[0] == 403
    command = change(before, 'MCH-025', True)
    status, after = owner(body=command)
    assert status == 200 and after['version'] == before['version'] + 1
    assert after['accountants'][1]['store_ids'] == ['MCH-018', 'MCH-011', 'MCH-025']
    assert after['accountants'][0] == before['accountants'][0]
    assert owner() == (200, after)
    assert accountant(profile)[1]['access'] == 'accountant'
    assert owner(body=change(before, 'MCH-003', True)) == (409, {'error': 'stale_version'})
    assert owner(body=change(after, 'MCH-025', True)) == (200, after)
    status, final = owner(body=change(after, 'MCH-025', False))
    assert status == 200 and final == dict(before, version=after['version'] + 1)
    assert accountant(profile) == (403, {'error': 'forbidden'})
    assert accountant('merchants/MCH-011/profile')[0] == 200
    audit = api.db.list_audit('MCH-025', KHOA)
    assert [(a['actor'], a['action'], a['detail']['version']) for a in audit] == [
        (ACCOUNT_ID, 'store_access_granted', after['version']),
        (ACCOUNT_ID, 'store_access_revoked', final['version'])]


def test_revoking_last_store_preserves_login_and_does_not_reseed(access_api):
    api, login = access_api
    owner, accountant = login(ACCOUNT_ID), login(KHOA)
    matrix = owner()[1]
    for mid in matrix['accountants'][1]['store_ids']:
        matrix = owner(body=change(matrix, mid, False))[1]
    assert matrix['accountants'][1]['store_ids'] == []
    assert FinoraApi(api.db, demo=True).principal(KHOA).roles == {}
    for browser in (accountant, login(KHOA)):
        status, result = browser('session')
        assert status == 200 and result['principal']['roles'] == {}
        assert browser('account')[1]['stores'] == []
        assert browser('merchants') == (200, {'merchants': []})
        assert browser('merchants/MCH-018/workspace')[0] == 403
    assert owner(body=change(matrix, 'MCH-018', True))[0] == 200
    assert accountant('session')[1]['principal']['roles'] == {'MCH-018': 'accountant'}


def test_demo_only_explicit_owner_and_strict_command(access_api):
    api, login = access_api
    assert not any(pattern.fullmatch('/api/' + PATH) for _, pattern, _ in load_routes(FinoraApi(api.db)))
    handler = next(fn for verb, pattern, fn in load_routes(api)
                   if verb == 'GET' and pattern.fullmatch('/api/' + PATH))
    with pytest.raises(PermissionError):
        handler((), {}, {}, replace(api.principal(ACCOUNT_ID), explicit=False))
    owner, accountant = login(ACCOUNT_ID), login(MAI)
    before = owner()[1]
    command = change(before, 'MCH-025', True)
    for body in (None, command):
        assert accountant(body=body, **{'X-Finora-Principal': ACCOUNT_ID})[0] == 403
    for update in [dict(account_id=ACCOUNT_ID), dict(account_id='OTHER'), dict(store_id='MCH-040')]:
        assert owner(body=dict(command, **update))[0] == 403
    for update in [dict(actor=ACCOUNT_ID), dict(access='owner'), dict(account_id=[]), dict(store_id=''),
                   dict(granted=1), dict(granted='false'), dict(expected_version=True),
                   dict(expected_version=-1), dict(expected_version=1.5)]:
        assert owner(body=dict(command, **update)) == (400, {'error': 'invalid_input'})
    assert owner(body={})[0] == 400
    assert owner() == (200, before)
    assert api.db.list_audit('MCH-025') == []


def test_ownership_and_elevated_roles_are_checked_in_storage(access_api):
    api, login = access_api
    owner = login(ACCOUNT_ID)
    actor = api.db.get_account(ACCOUNT_ID)
    actor['merchants'][0]['access'] = 'manager'
    api.db.put_account(ACCOUNT_ID, actor)
    matrix = owner()[1]
    assert 'MCH-018' not in {s['id'] for s in matrix['stores']}
    assert all('MCH-018' not in a['store_ids'] for a in matrix['accountants'])
    assert owner(body=change(matrix, 'MCH-018', True))[0] == 403
    target = api.db.get_account(KHOA)
    for access in ('owner', 'manager'):
        target['merchants'][1]['access'] = access
        api.db.put_account(KHOA, target)
        matrix = owner()[1]
        assert [a['account_id'] for a in matrix['accountants']] == [MAI]
        assert owner(body=change(matrix, 'MCH-011', False))[0] == 403
        assert api.db.get_account(KHOA) == target
    for member in actor['merchants']:
        member['access'] = 'manager'
    api.db.put_account(ACCOUNT_ID, actor)
    assert owner()[0] == 403
