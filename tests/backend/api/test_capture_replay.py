"""Demo capture playback uses the current financial release without publishing anything."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from backend.api.routes.demo import routes
from backend.api.server import serve
from backend.financial_intelligence.capture_replay import capture_replay
from backend.governance.identity import Principal
from test_case_flow import call
from test_refund_receipts import MID, ORDER, PARTIAL, _start, baseline, stack  # noqa: F401


PATH = f'/api/merchants/{MID}/cases/{ORDER}/capture-replay'


def test_demo_http_is_scoped_read_only_and_refuses_refunded_orders(stack):
    db = stack.client

    def saved():
        return (db.active_release(MID), db.list_audit(MID), db.list_outbox(MID),
                db.list_artifacts(MID, 'Z5', 'proposal'), db.list_artifacts(MID, 'Z6', 'CaseLifecycle'))

    assert call(stack.url, PATH)[0] == 404
    stack.api.demo = True
    server = serve(stack.api, 0, quiet=True)
    base = _start(server)
    try:
        before = saved()
        assert call(base, PATH.replace(MID, 'MCH-018'))[0] == 403
        assert call(base, PATH.replace(ORDER, 'missing'))[0] == 404
        assert call(base, PATH.replace(ORDER, 'ORD-00700'))[0] == 404  # cancellation
        status, result = call(base, PATH)
        assert status == 200
        assert result == dict(simulated=True, merchant_id=MID, case_key=ORDER,
                              release_id=before[0]['release_id'], payable_vnd=931000, frames=[
            dict(at='2026-09-14T11:12:56+07:00', payment_id='PAY-000368', provider_txn_id='TXN-000362',
                 amount_vnd=931000, captured_vnd=931000, excess_vnd=0, status='matched'),
            dict(at='2026-09-14T11:15:56+07:00', payment_id='PAY-000369', provider_txn_id='TXN-000363',
                 amount_vnd=931000, captured_vnd=1862000, excess_vnd=931000, status='excess'),
        ])
        assert call(base, PATH) == (200, result)
        assert saved() == before
        _, apply = stack.preview(PARTIAL)
        assert stack.post('apply', apply)[1]['applied']
        assert call(base, PATH)[0] == 404
    finally:
        server.shutdown()
        server.server_close()


def test_requires_explicit_investigator_before_reading():
    api = SimpleNamespace(demo=True)
    handler, = [f for verb, pattern, f in routes(api) if verb == 'GET' and pattern.endswith('/capture-replay')]
    for role, explicit in [('accountant', False), ('manager', True)]:
        with pytest.raises(PermissionError):
            handler((MID, ORDER), {}, {}, Principal('demo', 'Demo', {MID: role}, explicit=explicit))


def test_single_matched_capture_is_not_a_customer_excess(baseline):
    result = capture_replay(baseline.context, baseline.release, 'ORD-00655')
    frame, = result['frames']
    assert frame['captured_vnd'] == result['payable_vnd'] == 142000
    assert frame['status'] == 'matched' and frame['excess_vnd'] == 0


def test_canonical_order_and_ambiguous_evidence(baseline):
    ctx, release = baseline.context, baseline.release
    payments = ctx.snapshot.records('payments')
    first, second = sorted((row for row in payments if row.get('order_id') == ORDER),
                           key=lambda row: row.get('completed_at'))

    def replay(rows):
        snapshot = replace(ctx.snapshot, collections={**ctx.snapshot.collections, 'payments': tuple(rows)})
        return capture_replay(replace(ctx, snapshot=snapshot), release, ORDER)

    expected = capture_replay(ctx, release, ORDER)
    assert replay(reversed(payments)) == expected
    duplicate = replace(second, key='RETRY', fields={**second.fields, 'payment_id': 'RETRY'})
    assert replay((*payments, duplicate)) == expected
    for patch in ({'completed_at': first.get('completed_at')}, {'completed_at': None},
                  {'provider_txn_id': first.get('provider_txn_id')}, {'amount_vnd': 0},
                  {'amount_vnd': 100000}, {'status': 'failed'}):
        changed = replace(second, fields={**second.fields, **patch})
        assert replay(changed if row == second else row for row in payments) is None
    bad = replace(release, input_versions={**release.input_versions, 'snapshot_digest': 'stale'})
    with pytest.raises(ValueError):
        capture_replay(ctx, bad, ORDER)
