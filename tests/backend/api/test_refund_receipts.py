"""End-to-end F1 source supplements over both HTTP layers, always on an isolated database."""
from __future__ import annotations

import hashlib
import json
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from backend.shared_state.errors import DatabaseUnavailable, VersionConflict
from backend.api.pipeline import DEFAULT_DATASET, PipelineRun, publication_body, run_pipeline
from backend.api.server import FinoraApi, serve
from backend.cli import DEFAULT_AS_OF
from database.store import Store

MID, ORDER = 'MCH-011', 'ORD-00373'
SAMPLES = Path(__file__).resolve().parents[3] / 'docs/examples/receipts'
PARTIAL, PENDING, COMPLETED = (path.read_bytes().decode('utf-8') for path in sorted(SAMPLES.glob('0*.csv')))


@pytest.fixture(scope='module')
def baseline():
    if not DEFAULT_DATASET.exists():
        pytest.skip('BTC package required')
    entry, = run_pipeline(DEFAULT_DATASET, datetime.fromisoformat(DEFAULT_AS_OF), {MID}).results
    return entry


def _start(server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{server.server_address[1]}'


@pytest.fixture
def stack(tmp_path, baseline, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    client = Store(tmp_path / 'receipts.sqlite')
    client.publish(MID, publication_body(baseline, None))
    api = FinoraApi(client, account_stores=((MID, 'owner'),))
    api.sync()
    api.seed_identities()
    web = serve(api, 0, quiet=True)
    url = _start(web)

    def post(endpoint, body, actor='ACC-MAI', mid=MID):
        headers = {'Content-Type': 'application/json'}
        if actor is not None:
            headers['X-Finora-Principal'] = actor
        req = urllib.request.Request(f'{url}/api/merchants/{mid}/receipts/{endpoint}',
                                     data=json.dumps(body, ensure_ascii=False).encode(), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                return response.status, json.loads(response.read())
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read())

    def preview(text):
        body = dict(csv=text, release_id=client.active_release(MID)['release_id'])
        status, result = post('preview', body)
        assert status == 200, result
        return result, dict(body, preview_id=result['preview_id'], confirm=True)

    try:
        yield SimpleNamespace(api=api, client=client, store=client, post=post, preview=preview, url=url)
    finally:
        web.shutdown()
        web.server_close()
        client.close()


def test_partial_pending_completed_and_duplicate_survive_restart_and_refresh(stack, baseline, monkeypatch):
    db = stack.client
    versions = []
    original_keys = {o.obligation_id for o in baseline.release.obligations if o.kind == 'refund_customer'
                     and any(ORDER in key for key in o.finding_keys)}
    assert len(original_keys) == 1
    for index, (text, before, remaining, pending, limit) in enumerate([
        (PARTIAL, 931_000, 631_000, 0, 631_000),
        (PENDING, 631_000, 631_000, 631_000, 0),
        (COMPLETED, 631_000, 0, 0, 0),
    ], 1):
        prior = db.active_release(MID)
        preview, command = stack.preview(text)
        assert db.active_release(MID) == prior
        assert preview['can_apply'] and not preview['applied'] and not preview['duplicate']
        change, = preview['changes']
        assert change['order_id'] == ORDER and change['before']['remaining_vnd'] == before
        assert change['after'] == dict(original_vnd=931_000, settled_vnd=931_000 - remaining,
                                       remaining_vnd=remaining, pending_vnd=pending, max_new_request_vnd=limit)
        assert preview['rows'][0]['action'] == ('update' if index == 3 else 'add')
        status, applied = stack.post('apply', command)
        assert status == 200 and applied['applied'] and not applied['projection_pending']
        assert applied['changes'] == preview['changes']
        assert db.active_release(MID)['snapshot_version'] == index + 1
        assert db.get_view(MID)['release_id'] == applied['release_id'] != prior['release_id']
        assert db.get_release(prior['release_id'])  # historical release still readable
        fresh = FinoraApi(db)
        fresh.sync()
        ctx, release = fresh.binding(MID)
        order, = [o for o in release.orders if o.order_id == ORDER]
        assert order.customer_refund_gross_vnd == remaining
        assert order.refund_balance['pending_vnd'] == pending
        active = [o for o in release.obligations if o.obligation_id in original_keys]
        if remaining:
            obligation, = active
            assert (obligation.amount_vnd, obligation.max_new_request_vnd) == (remaining, limit)
            versions.append(obligation.version)
        else:
            assert not active
        sha = hashlib.sha256(text.encode()).hexdigest()
        raw = db.get_artifact(MID, 'Z1', 'refund_csv', sha)['payload']
        assert raw['csv'] == text and raw['actor'] == 'ACC-MAI' and raw['base_release_id'] == prior['release_id']
        record, = [r for r in ctx.snapshot.records('refunds') if r.ref.artifact_sha256 == sha]
        assert record.ref.locator == 'line:2' and record.revision == (2 if index == 3 else 1)
        if index == 3:
            assert raw['rows'][0]['replaces'] == hashlib.sha256(PENDING.encode()).hexdigest()
            assert record.get('requested_at') < record.get('completed_at')
    assert len(set(versions)) == 2
    head = db.active_release(MID)
    assert stack.post('apply', command)[1]['duplicate']
    for csv in (COMPLETED, PENDING, PARTIAL, COMPLETED.replace('631.000', '631000').replace(';', ',')):
        replay, _ = stack.preview(csv)
        assert replay['duplicate'] and not replay['can_apply'] and not replay['changes']
    assert db.active_release(MID) == head
    assert len(db.list_outbox(MID, 'DataSnapshotReady')) == 3
    audits = [row for row in db.list_audit(MID) if row['action'] == 'refund_receipt_applied']
    assert len(audits) == 3 and 'csv' not in str(audits)
    monkeypatch.setattr('backend.api.server.run_pipeline', lambda *_: PipelineRun([baseline], {}))
    assert stack.api.refresh()['new_snapshots'] == 0
    assert db.active_release(MID)['release_id'] == head['release_id']
    assert stack.api.binding(MID)[1].release_id == head['release_id']


def test_verified_full_refund_before_drafting_stays_in_closed_list(stack):
    from backend.presentation.accountant import dossier, workspace
    for file in (PARTIAL, PENDING, COMPLETED):
        _, command = stack.preview(file)
        assert stack.post('apply', command)[0] == 200
    ctx, release = stack.api.binding(MID)
    store = stack.api.workflow.store
    page = workspace(store, ctx, release)
    assert ORDER in [item['case_key'] for item in page['closed']]
    details = dossier(store, ctx, release, ORDER, stack.api.principal('ACC-MAI'))
    assert details['status'] == 'resolved' and details['case']['amount_at_stake_vnd'] == 0
    assert details['proposal'] is None and details['outcome']['recovered_vnd'] == 0
    assert len(details['outcome']['evidence_refs']) == 2


def refund_check(release_id, amount=931_000):
    return dict(release_id=release_id, reference='VERIFY-363',
                transactions=[dict(payment_id='PAY-000369', provider_txn_id='TXN-000363', amount_vnd=amount)])


def test_refund_signature_binds_exact_charge_and_rejects_stale_or_crafted_requests(stack, monkeypatch):
    from test_case_flow import call, confirm
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    root = f'/api/merchants/{MID}'
    path = f'{root}/cases/{ORDER}'
    url = stack.url
    old_release = stack.api.binding(MID)[1].release_id
    _, command = stack.preview(PARTIAL)
    assert stack.post('apply', command)[0] == 200
    release = stack.api.binding(MID)[1]
    assert release.release_id != old_release
    proposal = call(url, path + '/propose', {})[1]['proposal']
    assert proposal['recoverable_vnd'] == 631_000
    approve = f"{root}/proposals/{proposal['proposal_id']}/approve"
    confirm(url, path)
    sign = dict(version=proposal['version'], note='Đã kiểm tra')
    proof = refund_check(release.release_id, 631_000)
    txn, = proof['transactions']
    assert call(url, approve, sign)[0] == 400
    for invalid in (
        {}, dict(proof, reference=''), dict(proof, reference='Nguyễn Văn A'), dict(proof, reference='TS-0901234567'),
        dict(proof, reference='a@b.com'), dict(proof, reference='<a>'),
        dict(proof, transactions=[]), dict(proof, transactions=[txn, txn]),
        dict(proof, transactions=[dict(txn, payment_id='PAY-000368', provider_txn_id='TXN-000362')]),
        dict(proof, transactions=[dict(txn, provider_txn_id='TXN-000362')]),
        dict(proof, transactions=[dict(txn, payment_id='PAY-000368')]),
        dict(proof, transactions=[dict(txn, amount_vnd=631_000.0)]),
        dict(proof, transactions=[dict(txn, amount_vnd=630_999)]),
        dict(proof, transactions=[dict(txn, amount_vnd=922_807)]), refund_check(release.release_id),
    ):
        assert call(url, approve, dict(sign, refund_verification=invalid))[0] == 400, invalid
    assert call(url, approve, dict(sign, refund_verification=refund_check(old_release, 631_000)))[0] == 409
    assert call(url, path + '/workspace')[1]['approvals'] == []
    status, first = call(url, approve, dict(sign, refund_verification=proof))
    assert status == 200 and first['approval']['refund_verification'] == proof
    assert call(url, approve, sign)[0] == 403
    assert call(url, approve, dict(sign, refund_verification=dict(proof, reference='CHANGE-123')), 'ACC-LEHA')[0] == 400
    item, = call(url, '/api/owner/approvals', actor='ACC-LEHA')[1]['items']
    assert item['first']['refund_verification'] == proof
    assert 'Đã kiểm tra' not in str(item['first'])
    _, command = stack.preview(PENDING)
    assert stack.post('apply', command)[0] == 200
    decision = dict(decision='approve', proposal_id=proposal['proposal_id'], proposal_version=proposal['version'])
    assert call(url, path + '/approvals/step-2', decision, 'ACC-LEHA')[0] == 409
    assert call(url, approve, sign, 'ACC-LEHA')[0] == 409
    assert not call(url, '/api/owner/approvals', actor='ACC-LEHA')[1]['items']
    assert call(url, path + '/workspace')[1]['handoff'] is None


@pytest.mark.parametrize('sequence', ['single', 'mixed', 'failed_first'])
def test_failed_refund_after_handoff_reopens_only_the_residual(stack, monkeypatch, confirm_finding, sequence):
    from backend.resolution import api as resolution
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    service = stack.api
    store = service.workflow.store
    maker, owner = service.principal('ACC-MAI'), service.principal('ACC-LEHA')
    ctx, release = service.binding(MID)
    resolution.sync_cases(store, release)
    draft = service.workflow.propose(ctx, release, ORDER, principal=maker)
    confirm_finding(store, ctx, release, ORDER, maker)
    resolution.approve(store, MID, maker, ORDER, draft.version, release=release,
                       refund_verification=refund_check(release.release_id))
    resolution.approve(store, MID, owner, ORDER, draft.version, release=release)
    record = resolution.handoff(store, MID, maker, ORDER, release, resolve_approver=service.principal)
    failed = COMPLETED.replace('Đã hoàn', 'Thất bại')
    pending_pair = PENDING.rstrip() + '\n' + PENDING.splitlines()[1].replace('002;', '001;').replace('631.', '300.')
    completed_part = COMPLETED.replace('002;', '001;').replace('631.', '300.')
    initial, final = {
        'single': ((PARTIAL, PENDING), failed),
        'mixed': ((pending_pair,), failed.rstrip() + '\n' + completed_part.splitlines()[1]),
        'failed_first': ((pending_pair, failed), completed_part),
    }[sequence]
    for file in initial:
        _, command = stack.preview(file)
        assert stack.post('apply', command)[0] == 200
        case = resolution.get_case(store, MID, ORDER)
        assert case['status'] == 'handed_off' and case['recheck_on'] and case['follow_up_owner'] == 'accountant'
    _, command = stack.preview(final)
    assert stack.post('apply', command)[0] == 200
    case = resolution.get_case(store, MID, ORDER)
    assert case['status'] == 'reopened' and case['prior_handoffs'] == [record.handoff_id]
    assert case['handoff_id'] is None and case['proposal_version'] == draft.version
    assert store.outbox(MID, 'CaseReopened')[-1]['attributes']['failed_ids'] == ['SAMPLE-REF-002']
    assert store.get('Z6', 'HandoffRecord', MID, record.handoff_id)
    revised = service.workflow.propose(*service.binding(MID), ORDER, principal=maker)
    assert revised.recoverable_vnd == 631000 and revised.version > draft.version
    from test_case_flow import call
    audit = f'/api/merchants/{MID}/cases/{ORDER}/audit?version='
    old = call(stack.url, audit + str(draft.version))[1]['audit']
    new = call(stack.url, audit + str(revised.version))[1]['audit']
    assert old and new
    assert all(row['detail']['release_id'] == release.release_id for row in old)
    assert all(row['detail']['release_id'] == service.binding(MID)[1].release_id != release.release_id for row in new)
    assert all(row['detail']['approver_names'] == [maker.name, owner.name] for row in old)
    assert all(not row['detail']['approver_names'] for row in new)
    handed = [row['detail'] for row in old if row['action'] == 'handoff_recorded']
    assert len(handed) == 1 and handed[0]['handoff_id'] == record.handoff_id and handed[0]['simulated']
    assert {'payments:PAY-000368', 'payments:PAY-000369'} <= set(handed[0]['evidence_refs'])
    assert all('SAMPLE-REF' not in str(row['detail']['evidence_refs']) for row in old)
    assert revised.approval_requirement['approvers_required'] == 2
    assert resolution.get_case(store, MID, ORDER, maker)['approvals'] == []


def test_refund_progress_shows_only_excess_charge_and_separate_receipt(stack, monkeypatch, confirm_finding):
    from backend.resolution import api as resolution
    from test_case_flow import call
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    service = stack.api
    store = service.workflow.store
    maker, owner = service.principal('ACC-MAI'), service.principal('ACC-LEHA')
    ctx, release = service.binding(MID)
    resolution.sync_cases(store, release)
    draft = service.workflow.propose(ctx, release, ORDER, principal=maker)
    confirm_finding(store, ctx, release, ORDER, maker)
    resolution.approve(store, MID, maker, ORDER, draft.version, release=release,
                       refund_verification=refund_check(release.release_id))
    resolution.approve(store, MID, owner, ORDER, draft.version, release=release)
    resolution.handoff(store, MID, maker, ORDER, release, resolve_approver=service.principal)
    path = f'/api/merchants/{MID}/cases/{ORDER}'
    assert call(stack.url, path + '/progress',
                dict(status='partner_acknowledged', partner_reference='REF-TEST-123'))[0] == 200
    detail = call(stack.url, path + '/workspace')[1]
    assert detail['progress_sources']['refund_refs'] == []
    lines = detail['progress_sources']['groups'][0]['lines']
    assert lines and all('TXN-000363' in detail['evidence'][line['ref']]['detail'] for line in lines)
    _, command = stack.preview(PARTIAL)
    assert stack.post('apply', command)[0] == 200
    revised = call(stack.url, path + '/workspace')[1]
    assert revised['progress_sources']['refund_refs'] == ['refunds:SAMPLE-REF-001']
    assert revised['case']['refund_balance']['remaining_vnd'] == 631000


def test_invalid_or_foreign_rows_never_authorize_a_partial_file(stack):
    head = stack.client.active_release(MID)
    for invalid in ('', 'x', PARTIAL.splitlines()[0], PARTIAL + 'bad,row', PARTIAL + '"broken',
                    PARTIAL.replace('MCH-011', 'MCH-018'), PARTIAL.replace(ORDER, 'ORD-00047'),
                    PARTIAL.replace('PAY-000369', 'PAY-000368'), PARTIAL.replace('PAY-000369', '=1+1'),
                    PARTIAL.replace('300.000', '300,000.55'), PARTIAL.replace('300.000', '-1'),
                    PARTIAL.replace('300.000', '0'), PARTIAL.replace('300.000', '931.001'),
                    PARTIAL.replace('16/09', '13/09'), PARTIAL.replace('16/09', '03/12'),
                    PARTIAL.replace('Đã hoàn', 'Đã gửi'), PARTIAL + PARTIAL.splitlines()[1].replace('300', '310')):
        preview, command = stack.preview(invalid)
        assert not preview['can_apply'] and not preview['changes']
        assert any(row['action'] == 'error' for row in preview['rows'])
    assert stack.post('apply', command)[0] == 400
    assert stack.client.active_release(MID) == head
    assert not stack.client.list_artifacts(MID, 'Z1', 'refund_csv')
    assert not stack.client.list_outbox(MID)
    text = '\ufeff' + (PARTIAL + PARTIAL.splitlines()[1]).replace(';', ',')
    preview, command = stack.preview(text)
    assert [row['action'] for row in preview['rows']] == ['add', 'duplicate']
    assert stack.post('apply', command)[1]['applied']
    sha = hashlib.sha256(text.encode()).hexdigest()
    assert stack.client.get_artifact(MID, 'Z1', 'refund_csv', sha)['payload']['csv'] == text
    for changed in (PARTIAL.replace('300.000', '299.999'), PARTIAL.replace('Đã hoàn', 'Đang chờ')):
        assert not stack.preview(changed)[0]['can_apply']


def test_authorization_preview_binding_and_replay_guards(stack):
    head = stack.client.active_release(MID)
    body = dict(csv=PARTIAL, release_id=head['release_id'])
    stack.client.put_account('LIMITED', dict(name='T', email='t@example.org',
                                            merchants=[dict(merchant_id=MID, access='manager')]))
    for actor in (None, 'LIMITED', 'unknown'):
        assert stack.post('preview', body, actor=actor)[0] == (403 if actor == 'LIMITED' else 401)
    assert stack.post('preview', body, mid='MCH-018')[0] == 403
    assert stack.post('preview', dict(body, csv='a' * (48 * 1024 + 1)))[0] == 413
    assert stack.post('preview', dict(body, actor='ACC-MAI'))[0] == 400
    _, command = stack.preview(PARTIAL)
    _, other = stack.preview(PENDING)
    for actor in (None, 'LIMITED'):
        assert stack.post('apply', command, actor=actor)[0] == (403 if actor == 'LIMITED' else 401)
    assert stack.post('apply', command, actor='ACC-KHOA')[0] == 409
    assert stack.post('apply', dict(command, csv=PENDING))[0] == 409
    assert stack.post('apply', dict(command, confirm=1))[0] == 400
    assert stack.post('apply', dict(command, amount=1))[0] == 400
    assert stack.client.active_release(MID) == head
    assert stack.post('apply', command)[0] == 200
    assert stack.post('apply', other) == (409, {'error': 'stale_version'})
    assert stack.post('preview', body)[0] == 409
    assert len(stack.client.list_outbox(MID, 'DataSnapshotReady')) == 1


def test_failed_publication_rolls_back_every_write_and_checks_pointer_revision(stack, baseline, monkeypatch):
    db = stack.client
    head = db.active_release(MID)
    _, command = stack.preview(PARTIAL)
    with monkeypatch.context() as patch:
        def fail(*_):
            raise DatabaseUnavailable('inject failure in last write')
        patch.setattr(stack.store, 'put_view', fail)
        assert stack.post('apply', command)[0] == 503
    assert db.active_release(MID) == head
    assert not db.list_artifacts(MID, 'Z1', 'refund_csv') and not db.list_audit(MID) and not db.list_outbox(MID)
    db.publish(MID, publication_body(baseline, head))
    assert db.active_release(MID)['revision'] == head['revision'] + 1
    assert stack.post('apply', command)[0] == 409
    with pytest.raises(VersionConflict):
        db.publish(MID, publication_body(baseline, head))
    _, current = stack.preview(PARTIAL)
    assert stack.post('apply', current)[1]['applied']
    with pytest.raises(VersionConflict):
        db.publish(MID, publication_body(baseline, db.active_release(MID)))


def test_simultaneous_confirmations_do_not_double_count_and_pending_can_fail(stack):
    _, command = stack.preview(PENDING)
    with ThreadPoolExecutor(max_workers=2) as workers:
        replies = list(workers.map(lambda _: stack.post('apply', command), range(2)))
    assert sorted((code, row['applied'], row['duplicate']) for code, row in replies) == [
        (200, False, True), (200, True, False)]
    assert len(stack.client.list_outbox(MID, 'DataSnapshotReady')) == 1
    assert not stack.preview(COMPLETED.replace('02/12', '14/11'))[0]['can_apply']
    failed = COMPLETED.replace('Đã hoàn', 'Thất bại')
    p, command = stack.preview(failed)
    change, = p['changes']
    assert change['before']['pending_vnd'] == 631_000 and change['after']['pending_vnd'] == 0
    assert change['before']['remaining_vnd'] == change['after']['remaining_vnd'] == 931_000
    assert stack.post('apply', command)[1]['applied']
    assert stack.preview(failed)[0]['duplicate']
    assert not stack.preview(COMPLETED)[0]['can_apply']


def test_membership_rechecked_in_transaction(stack, monkeypatch):
    _, command = stack.preview(PARTIAL)
    client = stack.client
    head = client.active_release(MID)
    publish = client.publish

    def revoke_before_commit(mid, body):
        client.put_account('ACC-MAI', dict(name='T', email='t@example.org', merchants=[]))
        return publish(mid, body)

    monkeypatch.setattr(client, 'publish', revoke_before_commit)
    assert stack.post('apply', command)[0] == 403
    assert client.active_release(MID) == head
    assert not client.list_artifacts(MID, 'Z1', 'refund_csv')


def test_inflight_preview_neither_blocks_confirmation_nor_returns_old_balance(stack, monkeypatch):
    from backend.api import receipts

    _, command = stack.preview(PARTIAL)
    started, resume = threading.Event(), threading.Event()
    calculate = receipts._candidate

    def delay(ctx, release, head, actor, text):
        if text == PENDING:
            started.set()
            assert resume.wait(15)
        return calculate(ctx, release, head, actor, text)

    monkeypatch.setattr(receipts, '_candidate', delay)
    with ThreadPoolExecutor(max_workers=2) as workers:
        pending = workers.submit(stack.post, 'preview', dict(csv=PENDING, release_id=command['release_id']))
        try:
            assert started.wait(5)
            confirmation = workers.submit(stack.post, 'apply', command)
            assert confirmation.result(timeout=10)[1]['applied']
        finally:
            resume.set()
        assert pending.result() == (409, {'error': 'stale_version'})


def _request(stack, path, post=False):
    request = urllib.request.Request(stack.url + '/api/merchants/' + path, b'{}' if post else None,
                                     {'X-Finora-Principal': 'ACC-MAI', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


@pytest.mark.parametrize('replace_release', [True, False])
def test_proposal_during_review_has_one_writer_and_a_pinned_release(stack, monkeypatch, replace_release):
    from backend.agents.fake import ScriptedLLM

    started, resume = threading.Event(), threading.Event()
    path = f'{MID}/cases/{ORDER}/propose'
    _, command = stack.preview(PARTIAL)
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
    stack.api.workflow.llm = ScriptedLLM({})

    def reviewer(data, questions):
        started.set()
        assert resume.wait(20)
        return dict.fromkeys(questions, 0.01)

    monkeypatch.setattr('backend.agents.gemini_decision.score_checks', reviewer)
    assert _request(stack, f'{MID}/workspace')[0] == 200
    with ThreadPoolExecutor(3) as pool:
        first = pool.submit(_request, stack, path, True)
        try:
            assert started.wait(8)
            assert pool.submit(_request, stack, f'{MID}/workspace').result(4)[0] == 200
            assert _request(stack, f'{MID}/ai-progress')[1]['pending']
            assert _request(stack, 'MCH-040/ai-progress')[0] == 403
            assert pool.submit(_request, stack, path, True).result(4)[0] == 409
            assert not stack.client.get_artifact(MID, 'Z5', 'proposal', ORDER)
            if replace_release:
                assert stack.post('apply', command)[1]['applied']
        finally:
            resume.set()
        status, result = first.result()
    expected = 0 if replace_release else 1
    assert status == (409 if replace_release else 200)
    assert len(stack.client.list_artifacts(MID, 'Z5', 'proposal', key=ORDER)) == expected
    assert len(stack.client.list_outbox(MID, 'ResolutionPlanProposed')) == expected
    assert sum(r['action'] == 'proposal_validated' for r in stack.client.list_audit(MID, ORDER)) == expected
    if expected:
        assert result['proposal']['decision_review']['verdict'] == 'pass'
        assert _request(stack, f'{MID}/ai-progress')[1]['rules'] == 1
    else:
        # Hit the SQLite guard directly, bypassing the process-local preflight.
        for zone, author in [('Z4a', 'investigation'), ('Z5', 'recovery'), ('Z7a', 'channel_review'), ('Z7b', 'channel_review')]:
            with pytest.raises(VersionConflict):
                stack.api.workflow.store.put(zone, 'stale', MID, ORDER, {'release_id': command['release_id']}, author)
            assert not stack.client.get_artifact(MID, zone, 'stale', ORDER)


def test_silent_provider_shows_slow_then_timeout_without_a_late_write(stack, monkeypatch):
    from backend.agents.llm import OpenAICompatibleLLM

    _, release = stack.api.binding(MID)
    progress = stack.api.workflow.progress
    entered, resume = threading.Event(), threading.Event()
    clock = [100.0]
    monkeypatch.setattr('backend.orchestrator.progress.monotonic', lambda: clock[0])
    client = OpenAICompatibleLLM('http://localhost', 'test', 'test')

    def stall(*args):
        entered.set()
        resume.wait(5)
        return {'content': '{}'}

    monkeypatch.setattr(client, '_send', stall)

    def run():
        with progress.operation(release, 'case', ORDER):
            client.complete('recovery', [], [], timeout=0.4)

    with ThreadPoolExecutor(1) as pool:
        request = pool.submit(run)
        try:
            assert entered.wait(2)
            assert not progress.read(MID, release.release_id)['slow']
            clock[0] += 6
            assert progress.read(MID, release.release_id)['slow']
            with pytest.raises(TimeoutError):
                request.result(2)
            state = progress.read(MID, release.release_id)
            assert state['unavailable'] and not state['pending']
        finally:
            resume.set()


def test_interrupted_first_boot_rebuilds_and_resumes_only_missing_work(stack, baseline, monkeypatch):
    api = FinoraApi(stack.client, account_stores=((MID, 'owner'),), demo=True, background=True)
    queued = []
    monkeypatch.setattr(api, '_enqueue', lambda entry: queued.append(entry.merchant_id))
    monkeypatch.setattr('backend.api.server.run_pipeline', lambda *_: PipelineRun([baseline], {}))
    api.workflow.mark_seed([MID], True)
    try:
        assert api.sync()['mode'] == 'computed'
        assert not api.workflow.seed_pending([MID])
        assert queued == [MID]
        assert api.sync()['mode'] == 'loaded'
        assert queued == [MID, MID]
        api.workflow.mark_preparation(baseline.release, True)
        assert api.sync()['mode'] == 'loaded'
        assert queued == [MID] * 3
        api.workflow.mark_preparation(baseline.release, False)
        assert api.sync()['mode'] == 'loaded'
        assert queued == [MID] * 3
    finally:
        api._workers.shutdown()
