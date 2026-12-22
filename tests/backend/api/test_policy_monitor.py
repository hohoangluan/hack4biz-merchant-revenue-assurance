"""S10 public checks use the real registration, cache and ledger with offline HTTP."""
from datetime import datetime
from threading import RLock
from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest

from backend.api import background, policy_monitor as monitor
from backend.api.account import ACCOUNT_ID
from backend.governance import policy_sources as ledger
from backend.governance.identity import Principal
from backend.policy_intake import external, library
from backend.shared_state.zones import InMemoryZoneStore


MID, AUTHOR = 'MER-011', 'ACC-MAI'


@pytest.fixture
def demo(monkeypatch):
    web = NS(now=0, days=7, calls=[], unavailable=set(), on_response=lambda: None)

    class Connection:
        def __init__(self, hostname, timeout):
            assert hostname == 'ghn.vn' and timeout == 8

        def request(self, method, path, headers):
            assert method == 'GET' and set(headers) == {'Accept', 'User-Agent'}
            self.path = path
            web.calls.append(path)

        def getresponse(self):
            web.on_response()
            if self.path in web.unavailable:
                raise TimeoutError('offline timeout')
            raw = (f'<p>Điều kiện khiếu nại trong {web.days} ngày làm việc kể từ ngày lập bảng kê. '
                   'Chứng từ cần có gồm mã đơn hàng và biên bản bàn giao.</p>').encode()
            return NS(status=200, headers=NS(get_content_type=lambda: 'text/html'),
                      read=lambda limit: raw[:limit])

        def close(self):
            pass

    monkeypatch.setattr(external, 'HTTPSConnection', Connection)
    monkeypatch.setattr(external, 'monotonic', lambda: web.now)
    monkeypatch.setattr(external, '_CACHE', {})
    people = {ACCOUNT_ID: Principal(ACCOUNT_ID, 'Owner', {MID: 'owner', 'OTHER': 'manager'}),
              AUTHOR: Principal(AUTHOR, 'Accountant', {MID: 'accountant'})}
    contract = NS(merchant_id=MID, contract_id='CTR-0128', provider_code='GHN')
    ctx = NS(merchant_id=MID, as_of=datetime(2026, 12, 2), policy=NS(merchant_id=MID, contracts=[contract]))
    release = NS(merchant_id=MID, release_id='R1', may_activate=True)
    store = InMemoryZoneStore()
    api = NS(workflow=NS(store=store), principal=people.__getitem__, binding=lambda mid: (ctx, release), _lock=RLock())

    def register(external_id):
        body = dict(release_id=release.release_id, contract_id=contract.contract_id, external_id=external_id)
        row, observed, duplicate = library.prepare(store, ctx, release, people[AUTHOR], body)
        assert not duplicate
        return ledger.publish(store, MID, people[AUTHOR], row, observed)

    initial = register('ghn-terms')
    web.days = 10
    web.now = 300
    return NS(api=api, people=people, store=store, web=web, initial=initial, register=register,
              release=release)


def test_refresh_uses_cache_and_audits_changed_public_reference(demo):
    demo.web.now = 299
    assert monitor.refresh_registered(demo.api, [MID, MID]) == dict(
        checked=1, changed=0, unchanged=1, skipped=0, failed=0)
    assert len(demo.web.calls) == 1
    demo.web.now = 300
    assert monitor.refresh_registered(demo.api, [MID])['changed'] == 1
    assert len(demo.web.calls) == 2
    row, = ledger.records(demo.store, MID)
    assert row['version'] == 2 and row['previous_sha256'] == demo.initial['sha256'] != row['sha256']
    assert row['added_by'] == monitor.SYSTEM and row['registered_by'] == AUTHOR
    assert row['external_id'] == 'ghn-terms' and not row['scope_verified']
    assert {c['status'] for c in row['clauses']} == {'reference_only'}
    assert demo.store.get('Z9', ledger.KIND, MID, row['id'], version=1) == demo.initial
    event = demo.store.audit_trail(MID, row['id'])[-1]
    assert event['actor'] == monitor.SYSTEM and event['action'] == 'policy_source_refreshed'
    assert event['detail']['registered_by'] == AUTHOR and 'excerpt' not in event['detail']
    demo.web.now += 301
    demo.release.release_id = 'R2'
    assert monitor.refresh_registered(demo.api, [MID])['unchanged'] == 1
    assert ledger.records(demo.store, MID) == [row]
    demo.web.now += 301
    demo.people[AUTHOR] = Principal(AUTHOR, 'Accountant', {})
    assert monitor.refresh_registered(demo.api, [MID])['skipped'] == 1
    assert len(demo.web.calls) == 3


def test_unregistered_uploads_and_other_tenants_are_never_fetched(demo, monkeypatch):
    rows = [dict(demo.initial, **patch) for patch in (
        dict(source_kind='private_contract'), dict(url=None), dict(superseded=True),
        dict(merchant_id='OTHER'), dict(url='https://invalid.example/'), dict(id='SRC-foreign'),
        dict(external_id='ghtk-faq'), dict(provider_code='GHTK'), dict(added_by=monitor.SYSTEM))]
    records = Mock(return_value=rows)
    monkeypatch.setattr(ledger, 'records', records)
    assert monitor.refresh_registered(demo.api, [MID, 'OTHER', 'UNASSIGNED']) == dict(
        checked=0, changed=0, unchanged=0, skipped=len(rows) + 2, failed=0)
    records.assert_called_once_with(demo.store, MID)
    assert len(demo.web.calls) == 1


def test_timeout_preserves_existing_source_and_other_sources_continue(demo):
    demo.web.unavailable.add(demo.web.calls[0])
    second = demo.register('ghn-compensation')
    demo.web.days = 20
    demo.web.now += 301
    assert monitor.refresh_registered(demo.api, [MID]) == dict(
        checked=2, changed=1, unchanged=0, skipped=0, failed=1)
    assert demo.store.get('Z9', ledger.KIND, MID, demo.initial['id']) == demo.initial
    assert len(demo.store.audit_trail(MID, demo.initial['id'])) == 1
    assert demo.store.get('Z9', ledger.KIND, MID, second['id'])['version'] == 2


def test_intervening_manual_publication_wins(demo, monkeypatch):
    prepare = library.prepare

    def prepare_with_manual_update(*args):
        row, observed, duplicate = prepare(*args)
        manual = dict(row, added_by=AUTHOR)
        ledger.publish(demo.store, MID, demo.people[AUTHOR], manual, observed)
        return row, observed, duplicate

    monkeypatch.setattr(library, 'prepare', prepare_with_manual_update)
    assert monitor.refresh_registered(demo.api, [MID])['skipped'] == 1
    row, = ledger.records(demo.store, MID)
    assert row['version'] == 2 and row['added_by'] == AUTHOR
    assert len(demo.store.audit_trail(MID)) == 2


def test_deleted_owner_never_triggers_requests(demo):
    demo.api.principal = Mock(side_effect=PermissionError)
    assert monitor.refresh_registered(demo.api, None)['skipped'] == 1
    assert len(demo.web.calls) == 1


@pytest.mark.parametrize('revoked', [AUTHOR, ACCOUNT_ID, 'release', 'shutdown'])
def test_revocation_during_fetch_blocks_publication(demo, revoked):
    stop = background.Event()

    def revoke():
        if revoked == 'shutdown':
            stop.set()
        elif revoked == 'release':
            demo.api.binding = lambda mid: (None, NS(release_id='R2'))
        else:
            demo.people[revoked] = Principal(revoked, 'Manager', {MID: 'manager'})

    demo.web.on_response = revoke
    assert monitor.refresh_registered(demo.api, [MID], _stop=stop) == dict(
        checked=1, changed=0, unchanged=0, skipped=1, failed=0)
    assert ledger.records(demo.store, MID) == [demo.initial]
    assert len(demo.store.audit_trail(MID)) == 1


@pytest.mark.parametrize('setting', [None, '0', '-1', 'invalid', 'nan', 'inf'])
def test_monitor_is_opt_in(monkeypatch, setting):
    monkeypatch.delenv('FINORA_POLICY_REFRESH_HOURS', raising=False)
    if setting is not None:
        monkeypatch.setenv('FINORA_POLICY_REFRESH_HOURS', setting)
    thread = Mock()
    monkeypatch.setattr(background, 'Thread', thread)
    monitor.start_monitor(None)()
    thread.assert_not_called()


@pytest.mark.parametrize('hours,interval', [('0.2', 3600), ('2', 7200)])
def test_automatic_checks_wait_one_full_interval(demo, monkeypatch, hours, interval):
    monkeypatch.setenv('FINORA_POLICY_REFRESH_HOURS', hours)
    event, thread = Mock(), Mock()

    def wait(seconds):
        assert seconds == interval
        assert len(demo.web.calls) == event.wait.call_count
        return event.wait.call_count > 1

    def new_thread(*, target, name, daemon):
        assert daemon
        thread.start.side_effect = target
        return thread

    event.wait.side_effect = wait
    event.is_set.return_value = False
    monkeypatch.setattr(background, 'Event', lambda: event)
    monkeypatch.setattr(background, 'Thread', new_thread)
    stop = monitor.start_monitor(demo.api)
    thread.start.assert_called_once()
    assert event.wait.call_count == 2 and len(demo.web.calls) == 2
    assert ledger.records(demo.store, MID)[0]['version'] == 2
    stop()
    event.set.assert_called_once()
    thread.join.assert_called_once_with(timeout=1)
