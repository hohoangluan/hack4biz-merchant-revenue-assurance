"""Scheduled rechecks against the real Core, lifecycle and database, driven by the business clock."""
import threading
from collections import Counter
from contextlib import contextmanager
from dataclasses import replace
from datetime import date, datetime
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from backend.api import background, case_monitor, receipts
from backend.api.case_monitor import MAX_ATTEMPTS, SYSTEM, CaseMonitor
from backend.api.pipeline import DEFAULT_DATASET, evaluate_snapshot, publication_body, run_pipeline
from backend.api.server import FinoraApi
from backend.cli import DEFAULT_AS_OF
from backend.contracts.cases import case_refs
from backend.data_integration.models import Window
from backend.data_integration.snapshot import seal
from backend.investigation.api import REPORT_KIND, get_report
from backend.policy_catalog import build_policy
from backend.resolution import api as resolution
from backend.resolution.api import CASE_KIND
from backend.shared_state.errors import DatabaseUnavailable, VersionConflict
from database.store import Store
from test_receipt_recovery import BANK_HEADER, handoff, services, supplement
from test_refund_receipts import COMPLETED, PARTIAL, PENDING, refund_check

pytestmark = pytest.mark.skipif(not DEFAULT_DATASET.exists(), reason='BTC package required')
MID, OTHER = 'MCH-018', 'MCH-011'
WATCH, WATCH_DAY = 'ORD-02186', '2026-12-04'   # Engine recheck day: the first day after the grace period.
SOONER = {'ORD-02259', 'ORD-02290'}            # Same shop, one day earlier.
CLAIM = 'ORD-00047'
REFUND = 'ORD-00373'                           # Two captures, 931.000 đ owed to the customer (OTHER).
TABLES = ('artifacts', 'active_pointers', 'audit_log', 'outbox', 'financial_releases', 'source_snapshots', 'ui_views',
          'active_release')


@pytest.fixture(scope='module')
def entries():
    return {row.merchant_id: row for row in
            run_pipeline(DEFAULT_DATASET, datetime.fromisoformat(DEFAULT_AS_OF), {MID, OTHER}).results}


def at(day):
    return datetime.fromisoformat(f'{day}T23:59:59+07:00')


def delivered_through(entry, day):
    """The same package, exported by the sources through a later day than the last financial cut."""
    end = date.fromisoformat(day)
    coverage = {name: replace(cov, usable_window=Window(cov.usable_window.start, end)) if cov.usable_window else cov
                for name, cov in entry.snapshot.coverage.items()}
    return evaluate_snapshot(replace(entry.context, snapshot=seal(replace(entry.snapshot, coverage=coverage))))


@contextmanager
def shop(tmp_path, monkeypatch, *results):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    db = Store(tmp_path / 'monitor.sqlite')
    try:
        for result in results:
            db.publish(result.merchant_id, publication_body(result, None))
        api = FinoraApi(db, account_stores=tuple((result.merchant_id, 'owner') for result in results))
        api.sync()
        monitor = api.monitor = CaseMonitor(api)
        store = api.workflow.store

        def tick(day=None, stop=None):
            if day:
                api.as_of = at(day)
            monitor.tick(stop)

        def propose(key, mid=MID):
            ctx, release = api.binding(mid)
            return api.workflow.propose(ctx, release, key, principal=api.principal('ACC-MAI'))

        yield SimpleNamespace(api=api, db=db, store=store, monitor=monitor, tick=tick, propose=propose,
                              case=lambda key, mid=MID: store.get('Z6', CASE_KIND, mid, key),
                              written=lambda: {name: db._rows(f'SELECT * FROM {name}') for name in TABLES})
    finally:
        db.close()


def test_recheck_waits_for_its_day_then_becomes_an_open_case(tmp_path, monkeypatch, entries):
    with shop(tmp_path, monkeypatch, delivered_through(entries[MID], '2026-12-10')) as s:
        plan = s.propose(WATCH)
        assert plan.action_kind == 'wait_and_recheck' and plan.recheck_on == WATCH_DAY
        s.tick('2026-12-02')
        first = s.db.active_release(MID)['release_id']
        assert s.monitor.status(MID)['next_recheck'] == '2026-12-03'

        s.tick('2026-12-03')
        head = s.db.active_release(MID)['release_id']
        assert head != first and s.api.binding(MID)[1].as_of.startswith('2026-12-03')
        assert s.case(WATCH)['status'] == 'watching' and s.case(WATCH)['recheck_on'] == WATCH_DAY
        state = {order.order_id: order.money_state for order in s.api.binding(MID)[1].orders}
        assert state[WATCH] == 'in_transit' and {state[key] for key in SOONER} == {'short'}
        assert all(s.case(key)['status'] == 'open' for key in SOONER)

        s.tick(WATCH_DAY)
        case = s.case(WATCH)
        assert case['status'] == 'reopened' and case['recheck_on'] is None
        row = next(row for row in resolution.queue(s.store, MID) if row['case_ref']['case_key'] == WATCH)
        assert row['case_ref']['money_state'] == 'short' and row['case_ref']['amount_at_stake_vnd'] > 0
        audit = [row for row in s.db.list_audit(MID) if row['action'] == 'cases_rechecked'][-1]
        assert audit['actor'] == SYSTEM and audit['detail']['base_release_id'] == head
        assert {'case_key': WATCH, 'status': 'reopened', 'recheck_on': None} in audit['detail']['moves']
        # Rechecking leaves every decision to people: no signature, no plan and no handoff of its own.
        assert not s.store.list('Z9', 'approvals', MID) and not s.store.list('Z6', 'HandoffRecord', MID)
        assert [row['key'] for row in s.store.list('Z5', 'proposal', MID)] == [WATCH]
        assert s.monitor.status(MID)['counts']['reopened'] == 1 and not s.monitor.status(MID)['failures']


def test_repeated_ticks_write_nothing(tmp_path, monkeypatch, entries):
    with shop(tmp_path, monkeypatch, delivered_through(entries[MID], '2026-12-10')) as s:
        s.propose(WATCH)
        for day in ('2026-12-02', '2026-12-03', WATCH_DAY):
            s.tick(day)
            before = s.written()
            s.tick()
            s.tick()
            assert s.written() == before
        # A restarted process reads the same schedule from the database.
        again = FinoraApi(s.db, account_stores=((MID, 'owner'),))
        again.sync()
        again.as_of = at(WATCH_DAY)
        CaseMonitor(again).tick()
        assert s.written() == before


@pytest.mark.parametrize('through,cut,waiting', [('2026-12-02', '2026-12-02', 6), ('2026-12-03', '2026-12-03', 4)])
def test_missing_statement_is_reported_and_never_read_as_missing_money(
        tmp_path, monkeypatch, entries, through, cut, waiting):
    with shop(tmp_path, monkeypatch, delivered_through(entries[MID], through)) as s:
        s.propose(WATCH)
        s.tick('2026-12-05')
        ctx, release = s.api.binding(MID)
        assert release.as_of.startswith(cut)
        assert not any(order.money_state == 'unknown' for order in release.orders)
        assert s.case(WATCH)['status'] == 'watching'
        status = s.monitor.status(MID)
        assert status['waiting_evidence'] == waiting and status['evidence_needed_on'] == '2026-12-05'
        assert status['checked_through'] == cut and status['as_of'] == '2026-12-05'
        before = s.written()
        s.tick()
        assert s.written() == before


def test_early_check_inside_grace_only_sets_the_next_date(tmp_path, monkeypatch, entries):
    with shop(tmp_path, monkeypatch, delivered_through(entries[MID], '2026-12-10')) as s:
        s.propose(WATCH)
        entry = s.store.get_entry('Z6', CASE_KIND, MID, WATCH)
        s.store.put('Z6', CASE_KIND, MID, WATCH, dict(entry['payload'], recheck_on='2026-12-03'), 'resolution')
        s.tick('2026-12-03')
        case = s.case(WATCH)
        assert case['status'] == 'watching' and case['recheck_on'] == WATCH_DAY
        row, = [row for row in s.db.list_audit(MID, WATCH) if row['action'] == 'recheck_scheduled']
        assert (row['detail']['from'], row['detail']['to']) == ('2026-12-03', WATCH_DAY)
        assert not s.db.list_outbox(MID, 'CaseReopened')
        assert s.monitor.status(MID)['counts']['rescheduled'] == 1


def _credit(request, key='COD1', order_ref='TXN-000045', day='2026-12-03', bank_day=None):
    supplement(request, {
        'settlements': 'settlement_id,merchant_id,provider_code,settlement_date,status,net_vnd,bank_reference\n'
                       f'STL-{key},MCH-018,JNT,2026-12-02,paid,418460,TRACK-{key}\n',
        'settlement_lines': 'line_id,settlement_id,merchant_id,provider_code,provider_txn_id,line_type,amount_vnd\n'
                            f'{key}-A,STL-{key},MCH-018,JNT,{order_ref},sale,436000\n'
                            f'{key}-B,STL-{key},MCH-018,JNT,{order_ref},payment_fee,-17540\n',
        'bank_statement': BANK_HEADER + f'{key}-IN,MCH-018,{bank_day or day},418460,ADJ-{key},TRACK-{key}\n'}, day)


def test_credit_closes_and_reversal_reopens_with_a_fresh_investigation(tmp_path, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    with services(tmp_path / 'reversal.sqlite', MID, DEFAULT_DATASET, initialize=True) as (api, request):
        store, monitor = api.workflow.store, CaseMonitor(api)
        case = 'cases/' + CLAIM
        request('workspace')
        sent = handoff(request, CLAIM)
        request(case + '/investigation/run', {})
        _credit(request)
        monitor.tick()
        closed = store.get('Z6', CASE_KIND, MID, CLAIM)
        assert closed['status'] == 'resolved' and closed['outcome']['amount_vnd'] == 418_460

        supplement(request, {'bank_statement': BANK_HEADER +
                             'COD1-OUT,MCH-018,2026-12-04,-418460,ADJ-OUT,TRACK-COD1\n'}, '2026-12-04')
        monitor.tick()
        reopened = store.get('Z6', CASE_KIND, MID, CLAIM)
        assert reopened['status'] == 'reopened' and not reopened['outcome'] and not reopened['handoff_id']
        assert reopened['prior_handoffs'] == [sent] and reopened['prior_outcomes'][0]['amount_vnd'] == 418_460
        event = store.outbox(MID, 'CaseReopened')[-1]
        assert event['subject_refs'] == [CLAIM] and event['attributes']['reason'] == 'reversal'
        page = request(case + '/workspace')
        assert page['status'] == 'reopened' and page['case']['primary_code'] == 'ENG_PAYOUT_REVERSAL'

        # The report on the missing payout is history. Only a new run explains the reversal.
        old, = store.history('Z4a', REPORT_KIND, MID, CLAIM)
        assert get_report(store, MID, CLAIM) is None and not page['report']
        request(case + '/investigation', expected=404)
        fresh = request(case + '/investigation/run', {})['report']
        rid = api.binding(MID)[1].release_id
        assert fresh['release_id'] == rid != old['payload']['release_id']
        assert [row['payload']['release_id'] for row in store.history('Z4a', REPORT_KIND, MID, CLAIM)] == [
            old['payload']['release_id'], rid]
        # The finished handoff must not block the next plan for the same money.
        assert request(case + '/propose', {})['proposal']['valid_actions']
        assert store.get('Z5', 'proposal', MID, CLAIM)['release_id'] == rid
        monitor.tick()
        assert store.get('Z6', CASE_KIND, MID, CLAIM)['status'] != 'resolved'


def _reversal(entry, key, kind):
    """The engine's own release with one more open obligation on an order."""
    order = next(row for row in entry.release.orders if row.order_id == key)
    model = next(row for row in entry.release.findings if row.finding_key in order.finding_keys)
    obligation = entry.release.obligations[0]
    finding = replace(model, finding_key='F-NEW', code='CHARGEBACK', is_exception=True, obligation_ids=('OBL-NEW',))
    return replace(entry.release, release_id='REL-NEW', as_of=at('2026-12-03').isoformat(),
                   orders=[replace(row, finding_keys=(*row.finding_keys, 'F-NEW'), money_state='realized_loss')
                           if row is order else row for row in entry.release.orders],
                   findings=[*entry.release.findings, finding],
                   obligations=[*entry.release.obligations, replace(
                       obligation, obligation_id='OBL-NEW', kind=kind, amount_vnd=50_000, status='open',
                       finding_keys=('F-NEW',))])


@pytest.mark.parametrize('status', ['handed_off', 'awaiting_response', 'no_action', 'resolved'])
@pytest.mark.parametrize('kind,reopens', [('dispute_debit', True), ('refund_customer', True),
                                          ('correct_books', False)])
def test_new_reversal_reopens_every_waiting_or_closed_state(tmp_path, monkeypatch, entries, status, kind, reopens):
    with shop(tmp_path, monkeypatch, entries[MID]) as s:
        s.propose(CLAIM)
        entry = s.store.get_entry('Z6', CASE_KIND, MID, CLAIM)
        plan = s.store.get('Z5', 'proposal', MID, CLAIM)
        outcome = dict(as_of=plan['release_as_of'], release_id='REL-CLOSED', obligation_ids=plan['obligation_ids'])
        s.store.put('Z6', CASE_KIND, MID, CLAIM, dict(
            entry['payload'], status=status, handoff_id=None if status == 'no_action' else 'HO-1',
            outcome=outcome if status == 'resolved' else None), 'resolution')
        release = _reversal(entries[MID], CLAIM, kind)
        release.obligations = [replace(row, status='closed') if row.obligation_id in plan['obligation_ids'] else row
                               for row in release.obligations]
        resolution.evaluate_outcomes(s.store, release)
        case = s.case(CLAIM)
        assert case['status'] == ('reopened' if reopens else status)
        if reopens:
            assert s.db.list_outbox(MID, 'CaseReopened')[-1]['attributes'] == dict(
                release_id='REL-NEW', reason='reversal', obligation_ids=['OBL-NEW'])
            assert case['handoff_id'] is None
            before = s.written()
            assert not resolution.evaluate_outcomes(s.store, release) and s.written() == before


def test_interrupted_import_projection_is_finished_without_ai(tmp_path, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    with services(tmp_path / 'pending.sqlite', MID, DEFAULT_DATASET, initialize=True) as (api, request):
        monitor, case = CaseMonitor(api), 'cases/' + CLAIM
        request('workspace')
        handoff(request, CLAIM)
        real = receipts.project_receipt
        broken = Mock(side_effect=DatabaseUnavailable('locked'))
        monkeypatch.setattr(receipts, 'project_receipt', broken)
        with pytest.raises(AssertionError):   # The import is saved, only its projection is missing.
            _credit(request)
        rid = api.db.active_release(MID)['release_id']
        for _ in range(40):
            monitor.tick()
        assert broken.call_count == 1 + MAX_ATTEMPTS
        failure, = monitor.status(MID)['failures']
        assert failure['gave_up'] and failure['kind'] == 'projection' and failure['attempts'] == MAX_ATTEMPTS
        assert [row['subject_ref'] for row in api.db.list_audit(MID) if row['action'] == 'monitoring_failed'] == [rid]
        assert api.workflow.store.get('Z6', CASE_KIND, MID, CLAIM)['status'] == 'sent_simulated'

        monkeypatch.setattr(receipts, 'project_receipt', real)
        monkeypatch.setenv('FINORA_AI_MODE', 'live')
        api.background = True
        restarted = CaseMonitor(api)
        restarted.tick()
        assert api.workflow.store.get('Z6', CASE_KIND, MID, CLAIM)['status'] == 'resolved'
        assert not restarted.status(MID)['failures'] and api.db.active_release(MID)['release_id'] == rid


def test_events_retry_with_backoff_in_order_and_stop_visibly(tmp_path, monkeypatch, entries):
    with shop(tmp_path, monkeypatch, entries[MID]) as s:
        s.tick()
        for purpose in ('ConsentGranted', 'ConsentRevoked'):
            s.store.emit(purpose, MID, ['ai'], {'status': purpose})
        ticks = []

        def fail(ctx, release, event):
            ticks.append(s.monitor._ticks)
            raise RuntimeError('secret detail')

        with monkeypatch.context() as patch:
            patch.setattr(s.api.workflow, '_project_consent', fail)
            for _ in range(60):
                s.tick()
        assert [later - earlier for earlier, later in zip(ticks, ticks[1:])] == [1, 2, 4, 8]
        failure, = s.monitor.status(MID)['failures']
        assert failure['gave_up'] and failure['name'] == 'ConsentGranted' and failure['error'] == 'RuntimeError'
        assert 'secret' not in str(s.monitor.status(MID)) and s.monitor.status(MID)['pending_events'] == 2
        assert not s.store.get('Z10', 'consent_state', MID, 'ai')
        # The next request that drains the outbox recovers both, in order, and clears the warning.
        s.api.workflow.drain(*s.api.binding(MID))
        s.tick()
        assert s.store.get('Z10', 'consent_state', MID, 'ai') == {'status': 'ConsentRevoked'}
        assert not s.monitor.status(MID)['failures'] and not s.monitor.status(MID)['pending_events']


def test_scheduler_applies_owner_context_without_starting_models(tmp_path, monkeypatch, entries):
    with shop(tmp_path, monkeypatch, entries[MID]) as s:
        s.tick()
        monkeypatch.setenv('FINORA_AI_MODE', 'live')
        for name in ('propose', 'investigate'):
            monkeypatch.setattr(s.api.workflow, name, Mock(side_effect=AssertionError(name)))
        s.store.emit('GoalsOrConstraintsChanged', MID, ['REL'], dict(
            answers={'WEB': {'allow_provider_change': False}}, actor='owner'))
        s.tick()
        assert s.store.get('Z8', 'owner_context', MID, 'current')['answers'] == {'WEB': {'allow_provider_change': False}}
        assert not s.monitor.status(MID)['failures'] and not s.api.workflow.pending_events(MID)


def test_one_failing_merchant_does_not_stop_the_others(tmp_path, monkeypatch, entries):
    results = [delivered_through(entries[mid], '2026-12-10') for mid in (OTHER, MID)]
    with shop(tmp_path, monkeypatch, *results) as s:
        s.tick()
        real = case_monitor.evaluate_snapshot

        def evaluate(ctx):
            if ctx.merchant_id == OTHER:
                raise ArithmeticError('broken source')
            return real(ctx)

        monkeypatch.setattr(case_monitor, 'evaluate_snapshot', evaluate)
        s.tick('2026-12-05')
        assert s.api.binding(MID)[1].as_of.startswith('2026-12-05')
        assert s.api.binding(OTHER)[1].as_of.startswith('2026-12-02')
        failure, = s.monitor.status(OTHER)['failures']
        assert failure['kind'] == 'recheck' and failure['error'] == 'ArithmeticError'
        assert not s.monitor.status(MID)['failures']
        monkeypatch.setattr(case_monitor, 'evaluate_snapshot', real)
        s.tick()
        assert s.api.binding(OTHER)[1].as_of.startswith('2026-12-05') and not s.monitor.status(OTHER)['failures']


def test_failed_commit_leaves_the_previous_release_active(tmp_path, monkeypatch, entries):
    with shop(tmp_path, monkeypatch, delivered_through(entries[MID], '2026-12-10')) as s:
        s.propose(WATCH)
        s.tick()
        before = s.written()
        monkeypatch.setattr(resolution, 'sync_cases', Mock(side_effect=DatabaseUnavailable('disk')))
        s.tick(WATCH_DAY)
        assert s.written() == before
        assert s.api.binding(MID)[1].release_id == s.db.active_release(MID)['release_id']


def test_stop_during_a_tick_commits_nothing_more(tmp_path, monkeypatch, entries):
    results = [delivered_through(entries[mid], '2026-12-10') for mid in (OTHER, MID)]
    with shop(tmp_path, monkeypatch, *results) as s:
        s.tick()
        stop, real = threading.Event(), case_monitor.evaluate_snapshot

        def evaluate(ctx):
            stop.set()
            return real(ctx)

        monkeypatch.setattr(case_monitor, 'evaluate_snapshot', evaluate)
        before = s.written()
        s.tick('2026-12-05', stop)
        assert s.written() == before


def test_signature_and_recheck_never_mix_two_versions(tmp_path, monkeypatch, entries, confirm_finding):
    with shop(tmp_path, monkeypatch, delivered_through(entries[MID], '2026-12-10')) as s:
        plan = s.propose(CLAIM)
        s.tick()
        ctx, release = s.api.binding(MID)
        actor, real = s.api.principal('ACC-MAI'), case_monitor.evaluate_snapshot
        confirm_finding(s.store, ctx, release, CLAIM, actor)
        computing, signed = threading.Event(), threading.Event()

        def evaluate(ctx):
            computing.set()
            assert signed.wait(10)
            return real(ctx)

        monkeypatch.setattr(case_monitor, 'evaluate_snapshot', evaluate)
        worker = threading.Thread(target=s.tick, args=('2026-12-03',))
        worker.start()
        assert computing.wait(10)
        # Core runs outside the locks, so a person can sign the version on screen meanwhile.
        with s.api._lock:
            resolution.approve(s.store, MID, actor, CLAIM, plan.version, release=release,
                               resolve_approver=s.api.principal)
        assert s.case(CLAIM)['status'] == 'approved'
        signed.set()
        worker.join(30)
        assert not worker.is_alive() and s.case(CLAIM)['status'] == 'reopened'
        current = s.api.binding(MID)[1]
        assert current.release_id != release.release_id
        with pytest.raises(VersionConflict):
            resolution.handoff(s.store, MID, actor, CLAIM, current)
        assert len(s.store.list('Z9', 'approvals', MID)) == 1 and not s.store.list('Z6', 'HandoffRecord', MID)


def test_import_during_a_recheck_wins(tmp_path, monkeypatch, entries):
    with shop(tmp_path, monkeypatch, delivered_through(entries[MID], '2026-12-10')) as s:
        s.tick()
        real = case_monitor.evaluate_snapshot
        ctx, _ = s.api.binding(MID)
        newer = real(replace(ctx, as_of=at('2026-12-04')))

        def evaluate(value):
            s.db.publish(MID, publication_body(newer, s.db.active_release(MID)))
            s.api.sync()
            return real(value)

        monkeypatch.setattr(case_monitor, 'evaluate_snapshot', evaluate)
        s.tick('2026-12-03')
        assert s.db.active_release(MID)['release_id'] == newer.release.release_id
        assert not s.monitor.status(MID)['failures']


def test_status_is_scoped_and_shared_with_the_accountant(tmp_path, monkeypatch, entries):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    with services(tmp_path / 'status.sqlite', MID, DEFAULT_DATASET, initialize=True) as (api, request):
        assert request('ai-progress')['monitoring'] == {'enabled': False}
        api.monitor = CaseMonitor(api, 60)
        api.monitor._failures[OTHER] = {('event', 'E'): dict(kind='event', name='X', attempts=1, error='E', at='',
                                                          gave_up=False, retry_tick=9)}
        api.monitor.tick()
        status = request('ai-progress')['monitoring']
        assert status == request('workspace')['ai_progress']['monitoring']
        assert status['enabled'] and status['last_tick'] < status['next_tick'] and status['failures'] == []
        assert status['next_recheck'] == '2026-12-03' and OTHER not in str(status)
        assert set(api.health()['monitoring']) == {'enabled', 'last_tick', 'next_tick'}


@pytest.mark.parametrize('setting', ['0', '-5'])
def test_scheduler_can_be_turned_off(monkeypatch, setting):
    monkeypatch.setenv('FINORA_MONITOR_SECONDS', setting)
    thread = Mock()
    monkeypatch.setattr(background, 'Thread', thread)
    api = SimpleNamespace(monitor=None)
    case_monitor.start_monitor(api)()
    thread.assert_not_called()
    assert api.monitor is None


@pytest.mark.parametrize('setting,first,interval', [(None, 5, 300), ('invalid', 5, 300), ('nan', 5, 300), ('2', 2, 2)])
def test_first_run_follows_startup(monkeypatch, setting, first, interval):
    monkeypatch.delenv('FINORA_MONITOR_SECONDS', raising=False)
    if setting:
        monkeypatch.setenv('FINORA_MONITOR_SECONDS', setting)
    run = Mock()
    monkeypatch.setattr(case_monitor, 'run_every', run)
    case_monitor.start_monitor(SimpleNamespace())
    assert run.call_args.args[:2] == ('case-monitor', interval) and run.call_args.kwargs['first'] == first


def test_loop_survives_a_failed_run_and_stops_during_a_job():
    runs, entered = Counter(), threading.Event()

    def job(stopping):
        runs['calls'] += 1
        if runs['calls'] == 1:
            raise RuntimeError('first run fails')
        entered.set()
        assert stopping.wait(10)
        runs['stopped'] += 1

    stop = background.run_every('test-loop', 0.01, job, first=0, join=10)
    assert entered.wait(10)
    stop()
    assert runs == {'calls': 2, 'stopped': 1}
    assert not any(thread.name == 'test-loop' for thread in threading.enumerate())


# ---------------------------------------------------------------- one settlement never closes, or repeats, another
@contextmanager
def live(tmp_path, monkeypatch, mid, *, initialize=True):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    with services(tmp_path / 'live.sqlite', mid, DEFAULT_DATASET, initialize=initialize) as (api, request):
        monitor = CaseMonitor(api)

        def state(key):
            """The stored case, and the workspace list that shows it."""
            monitor.tick()
            page = request('workspace')
            shown = [name for name in ('queue', 'closed') if key in {row['case_key'] for row in page[name]}]
            return api.workflow.store.get('Z6', CASE_KIND, mid, key), shown
        yield SimpleNamespace(api=api, request=request, state=state, store=api.workflow.store)


def _import(s, mid, day, **changes):
    """Publish the current sources again through ``day``, with each named table rewritten."""
    ctx, _ = s.api.binding(mid)
    tables = {name: list(rows) for name, rows in ctx.snapshot.collections.items()}
    for name, change in changes.items():
        tables[name] = change(tables[name])
    end = date.fromisoformat(day)
    coverage = {name: replace(cov, usable_window=replace(cov.usable_window, end=max(end, cov.usable_window.end)))
                if cov.usable_window else cov for name, cov in ctx.snapshot.coverage.items()}
    snapshot = seal(replace(ctx.snapshot, coverage=coverage,
                            collections={name: tuple(rows) for name, rows in tables.items()}))
    result = evaluate_snapshot(replace(ctx, snapshot=snapshot, policy=build_policy(snapshot), as_of=at(day)))
    s.api.db.publish(mid, publication_body(result, s.api.db.active_release(mid)))
    s.api._releases.pop(mid, None)
    s.api.sync()
    return result.release


def _chargeback(s, day, amount):
    """A card dispute on the order that is also owed a refund."""
    sources = s.api.binding(OTHER)[0].snapshot
    order = next(row for row in sources.records('sales_orders') if row.key == REFUND)
    partner = next(row for row in sources.records('payments') if row.get('order_id') == REFUND).get('provider_code')

    def add(rows):
        key = 'BANK-DISPUTE-' + day
        fields = dict(rows[0].fields, statement_line_id=key, booking_date=date.fromisoformat(day),
                      value_date=date.fromisoformat(day), amount_vnd=-amount, counterparty=partner,
                      end_to_end_id=key, bank_ref=key, description='chargeback')
        return [*rows, replace(rows[0], key=key, ref=replace(rows[0].ref, key=key), fields=fields,
                               tokens=(order.get('channel_order_ref') or REFUND,))]
    return _import(s, OTHER, day, bank_statement=add)


def _send(s, key, **checks):
    plan = s.request(f'cases/{key}/propose', {})['proposal']
    s.request(f'cases/{key}/disposition', dict(disposition='confirmed', release_id=s.api.binding(OTHER)[1].release_id))
    approve = f"proposals/{plan['proposal_id']}/approve"
    s.request(approve, dict(version=plan['version'], **checks))
    if plan['approval_requirement']['approvers_required'] == 2:
        s.request(approve, dict(version=plan['version']), 'ACC-LEHA')
    return s.request(f'cases/{key}/handoff', dict(proposal_id=plan['proposal_id'], version=plan['version']))['handoff']


def _receipt(s, text):
    body = dict(csv=text, release_id=s.api.binding(OTHER)[1].release_id)
    preview = s.request('receipts/preview', body)
    assert preview['can_apply'], preview
    done = s.request('receipts/apply', dict(body, preview_id=preview['preview_id'], confirm=True))
    assert not done.get('projection_pending'), done


def _propose(s, key):
    s.request(f'cases/{key}/propose', {})
    return s.store.get('Z5', 'proposal', OTHER, key)


def test_a_sent_refund_is_never_requested_again_after_reversals_or_a_restart(tmp_path, monkeypatch):
    with live(tmp_path, monkeypatch, OTHER) as s:
        s.request('workspace')
        refund = _send(s, REFUND, refund_verification=refund_check(s.api.binding(OTHER)[1].release_id))
        _chargeback(s, '2026-12-03', 100_000)
        case, shown = s.state(REFUND)
        assert case['status'] == 'reopened' and shown == ['queue']
        assert case['live_handoffs'] == case['prior_handoffs'] == [refund['handoff_id']]
        plan = _propose(s, REFUND)
        assert plan['valid_actions'] == ['verify_chargeback_deadline'] and plan['recoverable_vnd'] == 0
        _send(s, REFUND)
        _chargeback(s, '2026-12-04', 50_000)
        s.state(REFUND)
    with live(tmp_path, monkeypatch, OTHER, initialize=False) as s:
        case, _ = s.state(REFUND)
        assert refund['handoff_id'] in case['live_handoffs']
        assert case['status'] == 'reopened' and 'refund_customer' not in _propose(s, REFUND)['valid_actions']
        refunds = [row for row in s.store.list('Z6', 'HandoffRecord', OTHER)
                   if row['payload']['case_key'] == REFUND and s.store.get(
                       'Z5', 'proposal', OTHER, REFUND, row['payload']['proposal_version'])['action_kind'] == 'refund']
        assert len(refunds) == 1

        # The late receipt settles the first handoff. The disputes stay open under their own plan.
        _receipt(s, PARTIAL.replace('300.000', '931.000'))
        case, shown = s.state(REFUND)
        assert case['status'] != 'resolved' and shown == ['queue']
        assert refund['handoff_id'] not in case['live_handoffs']
        outcome, = case['prior_outcomes']
        assert outcome['amount_vnd'] == 931_000
        event, = [row for row in s.store.outbox(OTHER, 'CaseOutcomeRecorded') if row['subject_refs'] == [REFUND]]
        assert event['attributes'] == outcome


def test_only_a_failed_receipt_releases_a_sent_refund(tmp_path, monkeypatch):
    with live(tmp_path, monkeypatch, OTHER) as s:
        s.request('workspace')
        refund = _send(s, REFUND, refund_verification=refund_check(s.api.binding(OTHER)[1].release_id))
        _receipt(s, PARTIAL)
        _receipt(s, PENDING)
        _chargeback(s, '2026-12-03', 100_000)
        assert s.state(REFUND)[0]['live_handoffs'] == [refund['handoff_id']]
        _receipt(s, COMPLETED.replace('Đã hoàn', 'Thất bại'))
        case, _ = s.state(REFUND)
        assert case['live_handoffs'] == [] and case['status'] == 'reopened'
        plan = _propose(s, REFUND)
        assert plan['action_code'] == 'refund_customer' and plan['recoverable_vnd'] == 631_000


def test_a_refund_in_flight_is_only_watched_once_nothing_else_is_open(tmp_path, monkeypatch):
    with live(tmp_path, monkeypatch, OTHER) as s:
        s.request('workspace')
        _send(s, REFUND, refund_verification=refund_check(s.api.binding(OTHER)[1].release_id))
        _chargeback(s, '2026-12-03', 100_000)
        s.state(REFUND)
        _import(s, OTHER, '2026-12-04', bank_statement=lambda rows: [
            row for row in rows if not row.key.startswith('BANK-DISPUTE')])
        assert s.state(REFUND)[0]['status'] == 'reopened'
        assert _propose(s, REFUND)['valid_actions'] == ['wait_and_recheck']
        _receipt(s, PARTIAL.replace('300.000', '931.000'))
        case, shown = s.state(REFUND)
        assert case['status'] == 'resolved' and shown == ['closed'] and case['live_handoffs'] == []


def test_a_settled_refund_leaves_an_open_dispute_in_the_queue(tmp_path, monkeypatch):
    with live(tmp_path, monkeypatch, OTHER) as s:
        _chargeback(s, '2026-12-03', 100_000)
        s.request('workspace')
        _send(s, REFUND, refund_verification=refund_check(s.api.binding(OTHER)[1].release_id))
        _receipt(s, PARTIAL.replace('300.000', '931.000'))
        for day in ('2026-12-04', '2026-12-05'):
            case, shown = s.state(REFUND)
            assert case['status'] == 'reopened' and shown == ['queue'] and not case.get('live_handoffs')
            assert [row['amount_vnd'] for row in case['prior_outcomes']] == [931_000]
            _import(s, OTHER, day)
        assert s.store.outbox(OTHER, 'CaseReopened')[-1]['attributes']['reason'] == 'obligation_settled'
        assert _propose(s, REFUND)['action_code'] == 'verify_chargeback_deadline'


def test_a_case_closed_over_an_open_dispute_by_an_older_version_reopens(tmp_path, monkeypatch):
    with live(tmp_path, monkeypatch, OTHER) as s:
        _chargeback(s, '2026-12-03', 100_000)
        s.request('workspace')
        _send(s, REFUND, refund_verification=refund_check(s.api.binding(OTHER)[1].release_id))
        _receipt(s, PARTIAL.replace('300.000', '931.000'))
        old = dict(s.store.get('Z6', CASE_KIND, OTHER, REFUND), status='resolved')
        old['outcome'] = old.pop('prior_outcomes')[0]
        s.store.put('Z6', CASE_KIND, OTHER, REFUND, old, 'resolution')
        _import(s, OTHER, '2026-12-04')
        case, shown = s.state(REFUND)
        assert case['status'] == 'reopened' and shown == ['queue']
        assert s.store.outbox(OTHER, 'CaseReopened')[-1]['attributes']['reason'] == 'obligation_open'


def test_a_credit_imported_after_its_booking_day_still_closes_the_claim(tmp_path, monkeypatch):
    with live(tmp_path, monkeypatch, MID) as s:
        s.request('workspace')
        handoff(s.request, CLAIM)
        _credit(s.request, bank_day='2026-12-02')   # Booked on the day the claim was based on, imported a day later.
        case, shown = s.state(CLAIM)
        assert case['status'] == 'resolved' and shown == ['closed']
        assert case['outcome']['amount_vnd'] == 418_460 and case['outcome']['attribution'] == 'self_arrived'


def test_a_repaid_reversal_closes_again_and_a_doubtful_match_reopens(tmp_path, monkeypatch):
    with live(tmp_path, monkeypatch, MID) as s:
        s.request('workspace')
        handoff(s.request, CLAIM)
        _credit(s.request)
        assert s.state(CLAIM)[0]['status'] == 'resolved'
        for day, amount, name in (('2026-12-04', -418_460, 'OUT'), ('2026-12-05', 418_460, 'IN2')):
            assert (s.request(f'cases/{CLAIM}/propose', {}) if amount > 0 else True)
            supplement(s.request, {'bank_statement': BANK_HEADER +
                                   f'COD1-{name},MCH-018,{day},{amount},ADJ-{name},TRACK-COD1\n'}, day)
            case, shown = s.state(CLAIM)
            assert (case['status'], shown) == (('reopened', ['queue']) if amount < 0 else ('resolved', ['closed']))
        assert 'bank_statement:COD1-IN2' in case['outcome']['evidence_refs']
        assert 'bank_statement:COD1-IN' not in case['outcome']['evidence_refs']

        # A second payout with the same bank reference: the credit may belong to either.
        supplement(s.request, {'settlements':
                               'settlement_id,merchant_id,provider_code,settlement_date,status,net_vnd,bank_reference\n'
                               'STL-TWIN,MCH-018,JNT,2026-12-02,paid,418460,TRACK-COD1\n'}, '2026-12-06')
        case, shown = s.state(CLAIM)
        assert case['status'] == 'reopened' and shown == ['queue']
        assert s.store.outbox(MID, 'CaseReopened')[-1]['attributes']['reason'] == 'evidence_unknown'


def _corrected(s, key):
    """Add the missing fee to the ledger row of each order in a books case."""
    _, release = s.api.binding(OTHER)
    gaps = {item.obligation_id: item.amount_vnd for item in release.obligations}
    case = s.store.get('Z6', CASE_KIND, OTHER, key)
    missing = {item.scope_id: gaps[item.obligation_ids[0]] for item in release.findings
               if item.finding_key in case['case_ref']['finding_keys']}
    return lambda rows: [replace(row, fields=dict(
        row.fields, open_ar_vnd=0, updated_at=datetime.fromisoformat('2026-12-03T10:00:00+07:00'),
        fee_booked_vnd=(row.get('fee_booked_vnd') or 0) + missing[row.get('order_id')]))
        if row.get('order_id') in missing else row for row in rows]


def test_corrected_books_close_their_case(tmp_path, monkeypatch):
    key = 'BOOKS-STALE_FEE_SCHEDULE'
    with live(tmp_path, monkeypatch, OTHER) as s:
        s.request('workspace')
        _send(s, key)
        _import(s, OTHER, '2026-12-03', ar_subledger=_corrected(s, key))
        case, shown = s.state(key)
        assert case['status'] == 'resolved' and shown == ['closed']
        assert any(ref.startswith('ar_subledger:') for ref in case['outcome']['evidence_refs'])


def test_a_sent_case_whose_problem_vanished_without_proof_stays_visible(tmp_path, monkeypatch):
    key = 'BOOKS-STALE_FEE_SCHEDULE'
    with live(tmp_path, monkeypatch, OTHER) as s:
        s.request('workspace')
        _send(s, key)
        change = _corrected(s, key)
        # No posting date: nothing proves when, or that, the correction was made.
        _import(s, OTHER, '2026-12-03', ar_subledger=lambda rows: [
            replace(new, fields=dict(new.fields, updated_at=None)) if new is not old else old
            for old, new in zip(rows, change(rows))])
        case, shown = s.state(key)
        assert case['status'] == 'handed_off' and shown == ['queue']
        row, = [row for row in s.request('workspace')['queue'] if row['case_key'] == key]
        assert row['title'] == 'Chờ chứng từ để đóng hồ sơ' and row['amount_at_stake_vnd'] == 0
        assert s.request(f'cases/{key}/workspace')['status'] == 'handed_off'


def test_a_shortfall_in_the_payout_does_not_put_the_refund_in_doubt(tmp_path, monkeypatch):
    with live(tmp_path, monkeypatch, OTHER) as s:
        ctx, release = s.api.binding(OTHER)
        finding = next(row for row in release.findings if row.scope_id == REFUND and row.code == 'DUPLICATE_CAPTURE')
        payout = {row.get('settlement_id') for row in ctx.snapshot.records('settlement_lines')
                  if f'settlement_lines:{row.key}' in finding.evidence}
        reference = {row.get('bank_reference') for row in ctx.snapshot.records('settlements') if row.key in payout}
        release = _import(s, OTHER, '2026-12-02', bank_statement=lambda rows: [
            replace(row, fields=dict(row.fields, amount_vnd=row.get('amount_vnd') - 1000))
            if row.get('end_to_end_id') in reference else row for row in rows])
        assert any(task.kind != 'ambiguous_match' and len(task.candidates) > 1 for task in release.verification_tasks)
        assert next(ref for ref in case_refs(release) if ref.case_key == REFUND).cause_status == 'verified'
        s.request('workspace')
        assert _propose(s, REFUND)['action_code'] == 'refund_customer'
