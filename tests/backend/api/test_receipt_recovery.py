"""Committed source, case projection and outcome event survive process interruption."""
from base64 import b64decode, b64encode
from contextlib import contextmanager
from datetime import datetime
from io import BytesIO
from pathlib import Path
from urllib.parse import urlencode
from zipfile import ZipFile

import pytest

from backend.api.pipeline import DEFAULT_DATASET, publication_body, run_pipeline
from backend.api.server import FinoraApi, serve
from backend.cli import DEFAULT_AS_OF
from backend.resolution.api import CASE_KIND
from backend.shared_state.errors import DatabaseUnavailable
from database.store import Store
from test_case_flow import call
from test_refund_receipts import MID, ORDER, PARTIAL, _start, baseline, stack  # noqa: F401


@contextmanager
def services(path, mid, dataset, *, initialize):
    client = Store(path)
    web = None
    try:
        if initialize:
            result, = run_pipeline(dataset, datetime.fromisoformat(DEFAULT_AS_OF), {mid}).results
            client.publish(mid, publication_body(result, None))
        api = FinoraApi(client, dataset=dataset, account_stores=((mid, 'owner'),))
        api.seed_identities()
        api.sync()
        web = serve(api, 0, quiet=True)
        url = _start(web)

        def request(path, data=None, actor='ACC-MAI', expected=200):
            status, result = call(url, f'/api/merchants/{mid}/' + path, data, actor)
            assert status == expected, (status, result)
            return result

        yield api, request
    finally:
        if web:
            web.shutdown()
            web.server_close()
        client.close()


@pytest.mark.parametrize('fault', ['publish', 'audit', 'emit', 'after_emit'])
def test_recover_full_first_receipt_and_confirm_twice_after_restart(stack, monkeypatch, tmp_path, fault):
    """Interrupt before any case exists, or between committing the case, audit and event."""
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    _, command = stack.preview(PARTIAL.replace('300.000', '931.000'))
    client = stack.client
    store = stack.api.workflow.store
    publish, emit, audit = client.publish, store.emit, store.audit

    def interrupted_publish(mid, body):
        publish(mid, body)
        raise DatabaseUnavailable('lost commit response')

    def interrupted_emit(event, *args):
        if event != 'CaseOutcomeRecorded':
            return emit(event, *args)
        if fault == 'after_emit':
            emit(event, *args)
        raise DatabaseUnavailable('lost outbox response')

    def interrupted_audit(mid, actor, action, key, detail):
        if action == 'case_transition' and detail['to'] == 'resolved':
            raise DatabaseUnavailable('lost audit connection')
        return audit(mid, actor, action, key, detail)

    with monkeypatch.context() as patch:
        if fault == 'publish':
            patch.setattr(client, 'publish', interrupted_publish)
        elif fault == 'audit':
            patch.setattr(store, 'audit', interrupted_audit)
        else:
            patch.setattr(store, 'emit', interrupted_emit)
        status, result = stack.post('apply', command)
        if fault == 'publish':
            assert status == 503
        else:
            assert status == 200 and result['projection_pending']
            assert call(stack.url, f'/api/merchants/{MID}/ai-progress')[1]['projection_pending_count'] == 1
            assert stack.post('apply', command)[1]['projection_pending']
        assert client.list_views()[0]['projection_pending']
        # Nothing half-written: a case is only resolved together with its audit row and its event.
        assert not client.list_outbox(MID, 'CaseOutcomeRecorded')
        assert not any(row['action'] == 'case_transition' and row['detail']['to'] == 'resolved'
                       for row in client.list_audit(MID))
    # Open a separate DB connection and API. No in-memory case or CSV is required for recovery.
    with services(tmp_path / 'receipts.sqlite', MID, DEFAULT_DATASET, initialize=False) as (fresh, request):
        head = fresh.db.active_release(MID)
        assert head['snapshot_version'] == 2
        assert not fresh.db.list_views()[0]['projection_pending']
        for _ in range(2):
            reply = request('receipts/apply', command)
            assert reply['duplicate'] and not reply['projection_pending'] and not reply['applied']
        state = request('ai-progress')
        assert state['published'] and not state['projection_pending_count']
        assert state['release_id'] == head['release_id'] and state['pending_seconds'] == 0
        assert any(c['case_key'] == ORDER for c in request('workspace')['closed'])
        case = fresh.workflow.store.get('Z6', CASE_KIND, MID, ORDER)
        assert case['status'] == 'resolved' and case['outcome']['amount_vnd'] == 931_000
        assert case['outcome']['confirmed_by'] == 'ACC-MAI'
        event, = fresh.db.list_outbox(MID, 'CaseOutcomeRecorded')
        assert event['attributes'] == case['outcome']
        assert event['attributes']['release_id'] == head['release_id']
        assert event['attributes']['base_release_id'] == command['release_id']
        audit = fresh.db.list_audit(MID)
        intake, = [row for row in audit if row['action'] == 'refund_receipt_applied']
        transition, = [row for row in audit if row['action'] == 'case_transition'
                       and row['subject_ref'] == ORDER and row['detail']['to'] == 'resolved']
        assert intake['subject_ref'] == transition['detail']['receipt_id'] == case['outcome']['receipt_id']
        assert intake['actor'] == transition['detail']['confirmed_by'] == 'ACC-MAI'
        assert len(fresh.db.list_outbox(MID, 'DataSnapshotReady')) == 1
        assert fresh.db.active_release(MID) == head


SYNTHETIC = Path(__file__).resolve().parents[3] / 'datasets/merchant-scenarios/package'
P06 = 'ORD-80006'
FIRST, WAITING, COMPLETED, FAILED = (
    path.read_bytes().decode('utf-8') for path in sorted((SYNTHETIC.parent / 'receipts').glob('0*.csv')))


@pytest.mark.parametrize('terminal', ['Đã hoàn', 'Thất bại'])
def test_p06_two_endings_and_stale_messages(tmp_path, monkeypatch, terminal):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    mid = 'MCH-901'
    key = f'cases/{P06}'
    path = tmp_path / 'p06.sqlite'
    with services(path, mid, SYNTHETIC, initialize=True) as (api, request):
        draft = request(key + '/propose', {})['proposal']
        assert draft['recoverable_vnd'] == 500_000
        release_id = api.binding(mid)[1].release_id
        request(key + '/disposition', dict(disposition='confirmed', release_id=release_id))
        proof = dict(release_id=release_id, reference='DEMO-P06-014',
                     transactions=[dict(payment_id='PAY-800014', provider_txn_id='TXN-800014', amount_vnd=500_000)])
        request('proposals/' + draft['proposal_id'] + '/approve',
                dict(version=draft['version'], refund_verification=proof))

        def apply(csv, expected):
            body = dict(release_id=api.binding(mid)[1].release_id, csv=csv)
            preview = request('receipts/preview', body)
            assert preview['can_apply'], preview
            command = dict(body, confirm=True, preview_id=preview['preview_id'])
            result = request('receipts/apply', command)
            assert result['applied'] and not result['projection_pending']
            balance = result['changes'][0]['after']
            assert tuple(balance[k] for k in ('remaining_vnd', 'pending_vnd', 'max_new_request_vnd')) == expected
            return command

        apply(FIRST, (300_000, 0, 300_000))
        request(key + '/approvals/step-2', dict(decision='approve', proposal_id=draft['proposal_id'],
                proposal_version=draft['version']), 'ACC-LEHA', 409)
        pending = apply(WAITING, (300_000, 300_000, 0))
        hold = request(key + '/propose', {})['proposal']
        assert hold['action_code'] == 'wait_and_recheck' and hold['recoverable_vnd'] == 0
        final = COMPLETED if terminal == 'Đã hoàn' else FAILED
        last = apply(final, (0, 0, 0) if terminal == 'Đã hoàn' else (300_000, 0, 300_000))
    with services(path, mid, SYNTHETIC, initialize=False) as (fresh, request):
        head = fresh.db.active_release(mid)
        for command in [pending, last, last]:
            assert request('receipts/apply', command)['duplicate']
        assert fresh.db.active_release(mid) == head
        replay = request('receipts/preview', dict(csv=WAITING, release_id=head['release_id']))
        assert replay['duplicate'] and not replay['can_apply']
        page = request(key + '/workspace')
        assert not page['handoff']
        if terminal == 'Đã hoàn':
            assert page['status'] == 'resolved' and not page['proposal']
            assert not page['report'] and not page['case']['recheck_on']
            assert len(page['outcome']['evidence_refs']) == 2 and page['outcome']['recovered_vnd'] == 0
            assert len(fresh.db.list_outbox(mid, 'CaseOutcomeRecorded')) == 1
        else:
            assert not page['outcome'] and page['status'] == 'reopened'
            again = request(key + '/propose', {})['proposal']
            assert again['recoverable_vnd'] == 300_000 and again['approval_requirement']['approvers_required'] == 2
            assert not request(key + '/workspace')['approvals']


BANK_HEADER = 'statement_line_id,merchant_id,booking_date,amount_vnd,bank_ref,end_to_end_id\n'


def supplement(request, files, day, *, repeat=False):
    bundle = []
    for source, text in files.items():
        mapping = {name: i for i, name in enumerate(text.splitlines()[0].split(','))}
        bundle.append(dict(source=source, data=b64encode(text.encode()).decode(), mapping=mapping,
                           complete=source == 'bank_statement'))
    body = dict(files=bundle, cutoff=day, release_id=request('workspace')['release_id'])
    staged = request('source-import/preview', body)
    if repeat:
        assert staged['duplicate'] and not staged['can_apply']
        return
    assert staged['can_apply'], staged
    command = dict(body, confirm=True, preview_id=staged['preview_id'])
    done = request('source-import/apply', command)
    assert done['applied'] and not done['projection_pending'], done
    return command


def handoff(request, key):
    plan = request('cases/' + key + '/propose', {})['proposal']
    assert plan['approval_requirement']['approvers_required'] == 1
    request('cases/' + key + '/disposition',
            dict(disposition='confirmed', release_id=request('workspace')['release_id']))
    request('proposals/' + plan['proposal_id'] + '/approve', dict(version=plan['version']))
    result = request('cases/' + key + '/handoff', dict(proposal_id=plan['proposal_id'], version=plan['version']))
    assert result['handoff']['simulated']
    return result['handoff']['handoff_id']


def test_b06_shared_batch_two_topups_no_per_order_claim(tmp_path, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    mid, batch = 'MCH-901', 'BATCH-STL-80025'
    with services(tmp_path / 'b06.sqlite', mid, SYNTHETIC, initialize=True) as (api, request):
        def remaining():
            page = request('workspace')
            assert not {'ORD-80024', 'ORD-80025'} & {r['case_key'] for r in page['queue']}
            return next((r['amount_at_stake_vnd'] for r in page['queue'] if r['case_key'] == batch), 0)

        assert remaining() == 27_000
        sent = handoff(request, batch)
        case_path = 'cases/' + batch
        selector = dict(status='partner_reported_paid', handoff_id=sent,
                        release_id=request('workspace')['release_id'], credit_ref='bank_statement:BST-800026')
        for invalid in ('bank_statement:BST-800019', 'settlement_lines:STL-80025-001', None, 110):
            request(case_path + '/progress', dict(selector, credit_ref=invalid), expected=400)
        request(case_path + '/progress', dict(selector, handoff_id='different'), expected=409)
        request(case_path + '/progress', selector, actor='ACC-LEHA', expected=403)
        request(case_path + '/progress', dict(status='partner_reported_paid', credit_ref=selector['credit_ref']),
                expected=400)
        request('cases/' + batch + '/progress',
                dict(status='partner_reported_paid', note='Đối tác đóng phiếu', partner_reference='COD-2570'))
        assert remaining() == 27_000
        first = {'bank_statement': BANK_HEADER + 'B06-A,MCH-901,2026-12-03,20000,ADJ-1,E2ESTL80025\n'}
        command = supplement(request, first, '2026-12-03')
        assert remaining() == 7_000
        request(case_path + '/progress', selector, expected=409)
        bound = request(case_path + '/progress', dict(selector, release_id=request('workspace')['release_id'],
                        credit_ref='bank_statement:B06-A', partner_reference='COD-2571'))['progress']
        assert set(bound['at_report_refs']) == {'settlements:STL-80025', 'settlement_lines:STL-80025-001',
                                              'settlement_lines:STL-80025-002', 'bank_statement:B06-A'}
        assert request('source-import/apply', command)['duplicate']
        supplement(request, first, '2026-12-03', repeat=True)
        assert remaining() == 7_000
        supplement(request, {'bank_statement': BANK_HEADER + 'B06-B,MCH-901,2026-12-04,7000,ADJ-2,E2ESTL80025\n'},
                   '2026-12-04')
        assert remaining() == 0
        case = request('cases/' + batch + '/workspace')
        general, specific = case['progress']
        assert general['link_state'] == 'case' and 'bank_statement:B06-A' not in general['at_report_refs']
        assert 'bank_statement:B06-B' in general['source_refs']
        assert specific['link_state'] == 'selected' and specific['source_refs'] == bound['at_report_refs']
        assert set(specific['source_refs']) <= case['evidence'].keys()
        assert request(case_path)['case']['progress'][-1]['source_refs'] == bound['at_report_refs']
        assert '20.000' in case['evidence']['bank_statement:B06-A']['detail']
        assert case['status'] == 'resolved' and case['outcome']['amount_vnd'] == 27_000
        assert case['outcome']['recovered_vnd'] == 0
        assert {'bank_statement:B06-A', 'bank_statement:B06-B', 'bank_statement:BST-800026'} <= set(
            case['outcome']['evidence_refs'])
        assert len([e for e in api.db.list_outbox(mid, 'CaseOutcomeRecorded') if e['subject_refs'] == [batch]]) == 1
        # A corrected statement may retain the same row ID. Do not apply a historical selection to new content.
        corrected = first['bank_statement'].replace('ADJ-1', 'ADJ-CORRECTED')
        mapping = {column:i for i,column in enumerate(corrected.splitlines()[0].split(','))}
        update = dict(source='bank_statement', data=b64encode(corrected.encode()).decode(), mapping=mapping,
                      correction=True)
        payload = dict(files=[update], cutoff='2026-12-04', release_id=request('workspace')['release_id'])
        preview = request('source-import/preview', payload)
        assert preview['can_apply']
        request('source-import/apply', dict(payload, confirm=True, preview_id=preview['preview_id']))
        prior = request(case_path + '/workspace')['progress'][-1]
        assert prior['link_state'] == 'changed' and not prior.get('source_refs')
        assert prior['at_report_refs'] == bound['at_report_refs']


@pytest.mark.skipif(not DEFAULT_DATASET.exists(), reason='BTC package required')
def test_cod_handover_acknowledgement_and_split_bank_receipts(tmp_path, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    mid, key = 'MCH-018', 'ORD-00047'
    case = 'cases/' + key
    with services(tmp_path / 'cod.sqlite', mid, DEFAULT_DATASET, initialize=True) as (api, request):
        request('workspace')
        sent = handoff(request, key)
        page = request(case + '/workspace')
        query = urlencode(dict(format='partner', release_id=api.binding(mid)[1].release_id,
                               status=page['status'], version=page['proposal']['version'],
                               signatures=len(page['approvals'])))
        archive = request(case + '/export?' + query)
        with ZipFile(BytesIO(b64decode(archive['content']))) as bundle:
            message = bundle.read('message.txt').decode()
            evidence = bundle.read('evidence.json').decode()
            assert all(term in message for term in ('418.460', 'mã lô', 'JNT00000002', 'TXN-000045'))
            assert 'TXN-000045' in evidence and 'Vận đơn' in evidence
            assert not any(word in evidence + message for word in ('ACC-MAI', 'ACC-KHOA', 'ar_subledger'))
        request(case + '/progress', dict(status='submitted'))
        snapshot = request(case + '/workspace', actor='ACC-KHOA')
        assert not snapshot['progress'][0]['partner_reference'] and not snapshot['outcome']
        assert snapshot['progress'][0]['source_refs'] == snapshot['progress'][0]['at_report_refs'] == []
        for invalid in ('0901234567', 'JNT0901234567', 'A <script>', 77):
            request(case + '/progress', dict(status='partner_acknowledged', partner_reference=invalid), expected=400)
        request(case + '/progress', dict(status='partner_acknowledged', partner_reference='JNT-12345'))
        board = request('workspace?work=1')
        request('assignments', dict(case_key=key, version=0, recipient='ACC-KHOA', due='2026-12-04',
                case_version=board['work']['cases'][key], release_id=board['release_id'], note='Kiểm mã lô và báo có'))
        request(case + '/progress', dict(status='partner_reported_paid', note='J&T báo chuyển, đợi ghi Có.'))
        supplement(request, {
            'settlements': 'settlement_id,merchant_id,provider_code,settlement_date,status,net_vnd,bank_reference\n'
                           'STL-COD1,MCH-018,JNT,2026-12-02,paid,418460,TRACK-COD1\n',
            'settlement_lines': 'line_id,settlement_id,merchant_id,provider_code,provider_txn_id,line_type,amount_vnd\n'
                                'COD1-A,STL-COD1,MCH-018,JNT,TXN-000045,sale,436000\n'
                                'COD1-B,STL-COD1,MCH-018,JNT,TXN-000045,payment_fee,-17540\n',
        }, '2026-12-02')
        before = request(case + '/workspace', actor='ACC-KHOA')
        lines = {'settlements:STL-COD1', 'settlement_lines:COD1-A', 'settlement_lines:COD1-B'}
        assert all(set(update['source_refs']) == lines for update in before['progress'])
        assert before['case']['amount_at_stake_vnd'] == 418_460 and not before['outcome']
        assert before['status'] == 'awaiting_response'
        supplement(request, {'bank_statement': BANK_HEADER + 'COD-1,MCH-018,2026-12-03,300000,ADJ-1,TRACK-COD1\n'},
                   '2026-12-03')
        during = request(case + '/workspace', actor='ACC-KHOA')
        assert during['case']['amount_at_stake_vnd'] == 118_460, during['case']
        assert during['case']['money_state'] == 'batch_review' and not during['outcome']
        assert during['assignment']['recipient'] == 'ACC-KHOA' and during['assignment']['due'] == '2026-12-04'
        assert during['assignment']['recipient_name'] == api.principal('ACC-KHOA').name
        assert during['progress'][1]['partner_reference'] == 'JNT-12345'
        assert during['progress'][1]['handoff_id'] == sent
        assert all(set(update['source_refs']) == lines | {'bank_statement:COD-1'} for update in during['progress'])
        assert 'STL-COD1' in during['evidence']['settlement_lines:COD1-A']['detail']
        assert '300.000' in during['evidence']['bank_statement:COD-1']['detail']
        assert 'BATCH-STL-COD1' not in {r['case_key'] for r in request('workspace')['queue']}
        supplement(request, {'bank_statement': BANK_HEADER + 'COD-2,MCH-018,2026-12-04,118460,ADJ-2,TRACK-COD1\n'},
                   '2026-12-04')
        after = request(case + '/workspace', actor='ACC-KHOA')
        assert all(set(update['source_refs']) == lines | {'bank_statement:COD-1', 'bank_statement:COD-2'}
                   for update in after['progress'])
        assert after['status'] == 'resolved' and after['outcome']['amount_vnd'] == 418_460
        assert after['outcome']['recovered_vnd'] == 0
        assert {'bank_statement:COD-1', 'bank_statement:COD-2'} <= set(after['outcome']['evidence_refs'])
