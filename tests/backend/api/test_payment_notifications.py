"""U01: repeated notification vs. a distinct second provider charge with the same gross."""
from base64 import b64encode
from dataclasses import replace
from datetime import datetime

from backend.api.pipeline import run_pipeline
from backend.cli import DEFAULT_AS_OF
from backend.financial_intelligence.engine import evaluate
from backend.presentation.accountant import dossier, workspace
from backend.resolution import api as resolution
from backend.shared_state.zones import InMemoryZoneStore
from test_receipt_recovery import SYNTHETIC, services


MID, ORDER = 'MCH-901', 'ORD-80019'
SAMPLES = SYNTHETIC.parent / 'accounting'
HEADER, CHARGE, SECOND = (SAMPLES / 'distinct-payments.csv').read_text(encoding='utf-8').splitlines(True)
REPLAY = (SAMPLES / 'replayed-payment.csv').read_text(encoding='utf-8').splitlines(True)[-1]
PENDING = (SAMPLES / 'linked-refund.csv').read_text(encoding='utf-8')


def test_two_imports_and_unlinked_refund(tmp_path, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    with services(tmp_path / 'duplicate.sqlite', MID, SYNTHETIC, initialize=True) as (api, request):
        head = api.db.active_release(MID)
        def stage(text):
            body = dict(auto=True, file=dict(data=b64encode((HEADER + text).encode()).decode()))
            info = request('source-import/inspect', body)
            assert info['source'] == 'payments'
            body.update(release_id=info['release_id'])
            return request('source-import/preview', body), body

        for rows in (CHARGE, REPLAY, REPLAY + REPLAY):
            preview, _ = stage(rows)
            assert preview['duplicate'] and not preview['can_apply'] and not preview['changes']
            summary, = preview['summary']
            assert summary['counts'] == {'duplicate': len(rows.splitlines())}
            assert summary['payment_replays'][0]['payment_id'] == 'PAY-800034'
        for rows in (REPLAY.replace('364470', '364471'), REPLAY.replace('success', 'failed'),
                     REPLAY.replace('ORD-80019', 'ORD-80020')):
            invalid, _ = stage(rows)
            assert invalid['errors'] and not invalid['can_apply']
        assert api.db.active_release(MID) == head
        assert ORDER not in {c['case_key'] for c in request('workspace')['queue']}

        preview, body = stage(CHARGE + SECOND)
        assert preview['can_apply'] and preview['summary'][0]['counts'] == {'duplicate': 1, 'add': 1}
        applied = request('source-import/apply', dict(body, preview_id=preview['preview_id']))
        assert applied['applied'] and not applied['projection_pending']
        assert stage(CHARGE + SECOND)[0]['duplicate']
        path = 'cases/' + ORDER + '/workspace'
        case = request(path)['case']
        assert case['primary_code'] == 'DUPLICATE_CAPTURE'
        assert case['refund_balance']['max_new_request_vnd'] == 364470
        assert [(r['provider_txn_id'], r['excess_vnd']) for r in case['payment_roles']] == [
            ('TXN-800034', 0), ('TXN-EXTRA', 364470)]
        q, = [c for c in request('workspace')['queue'] if c['case_key'] == ORDER]
        assert q['refund_balance'] == case['refund_balance']
        new_head = api.db.active_release(MID)
        for wrong in ('', 'UNKNOWN', 'PAY-800034', 'PAY-800033'):
            change = dict(csv=PENDING.replace('PAY-EXTRA', wrong), release_id=new_head['release_id'])
            invalid = request('receipts/preview', change)
            assert not invalid['can_apply'] and not invalid['changes']
            row, = invalid['rows']
            assert row['unlinked'] and row['refund_id'] == 'RF-120'
            assert [c['payment_id'] for c in row['verify_charges']] == ['PAY-EXTRA']
            request('receipts/apply', dict(change, preview_id=invalid['preview_id'], confirm=True), expected=400)
        assert api.db.active_release(MID) == new_head
        valid = dict(csv=PENDING, release_id=new_head['release_id'])
        preview = request('receipts/preview', valid)
        assert preview['can_apply']
        assert request('receipts/apply', dict(valid, preview_id=preview['preview_id'], confirm=True))['applied']
        pending = request(path)['case']
        assert pending['refund_balance']['pending_vnd'] == 364470
        assert pending['refund_balance']['max_new_request_vnd'] == 0


def test_unlinked_refund_in_initial_snapshot_surfaces_for_manual_review():
    result, = run_pipeline(SYNTHETIC, datetime.fromisoformat(DEFAULT_AS_OF), {MID}).results
    snap = result.snapshot
    original = next(r for r in snap.records('refunds') if r.get('order_id') == 'ORD-80008')
    rows = [replace(r, fields=dict(r.fields, payment_id='MISSING')) if r == original else r
            for r in snap.records('refunds')]
    ctx = replace(result.context, snapshot=replace(snap, collections=dict(snap.collections, refunds=tuple(rows))))
    release = evaluate(ctx)
    store = InMemoryZoneStore()
    resolution.sync_cases(store, release)
    key = original.get('order_id')
    q, = [c for c in workspace(store, ctx, release)['queue'] if c['case_key'] == key]
    assert q['unlinked_refunds'] == ['refunds:' + original.key]
    assert q['evidence_hold'] and q['refund_balance']['max_new_request_vnd'] == 0
    page = dossier(store, ctx, release, key, None)
    assert original.get('provider_refund_id') in page['evidence'][q['unlinked_refunds'][0]]['detail']
