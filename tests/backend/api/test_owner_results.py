"""A settled customer refund is never cash recovered from a partner."""
from datetime import date

from backend.financial_intelligence.owner_metrics import recovery_amounts
from test_case_flow import call
from test_refund_receipts import COMPLETED, PARTIAL, PENDING, baseline, stack  # noqa: F401


def test_verified_refund_is_separate_from_inbound_cash(stack):  # noqa: F811
    for file in (PARTIAL, PENDING, COMPLETED):
        _, command = stack.preview(file)
        assert stack.post('apply', command)[0] == 200
    status, report = call(stack.url, '/api/owner/dashboard?period=28d&merchant_id=MCH-011', actor='ACC-LEHA')
    assert status == 200
    recovered = report['recovered']
    assert recovered['self_arrived_vnd'] == recovered['after_intervention_vnd'] == recovered['attributed_vnd'] == 0
    assert recovered['received_cases'] == 0 and recovered['refund_cases'] == 1
    assert recovered['refunded_vnd'] == 931000


def test_replayed_simulated_and_unproven_results_do_not_inflate_inbound_cash():
    cut = date(2026, 12, 2)

    def event(key, **changes):
        data = dict(amount_vnd=80000, obligation_ids=[key], evidence_refs=['evidence:' + key],
                    case_key=key, obligation_kind='collect_from_partner', attribution='self_arrived',
                    simulated=False, as_of=cut.isoformat())
        return dict(merchant_id='MCH-A', attributes={**data, **changes})
    good = event('A')
    values = recovery_amounts([good, good, dict(good, merchant_id='MCH-B'), event('B', obligation_ids=['A']),
                               event('C', evidence_refs=[]), event('D', simulated=True),
                               event('E', attribution='attributed_recovery', recovered_vnd=80000),
                               event('F', obligation_kind='book_correction'), event('G', attribution='after_intervention'),
                               event('H', effective_at='2026-11-14')], cut, cut)
    assert values == dict(self_arrived_vnd=160000, after_intervention_vnd=160000, attributed_vnd=80000,
                          simulated_vnd=80000, refunded_vnd=0, refund_cases=0, received_cases=4)


def test_only_current_audited_human_refusal_counts_and_later_receipt_supersedes(stack, monkeypatch, confirm_finding):  # noqa: F811
    from backend.governance.approval import record_approval
    from backend.resolution import api as resolution

    mid, order = 'MCH-011', 'ORD-00373'
    service = stack.api
    store, approver = service.workflow.store, service.principal('ACC-MAI')
    ctx, release = service.binding(mid)
    resolution.sync_cases(store, release)

    def read(period='28d'):
        status, data = call(stack.url, f'/api/owner/dashboard?period={period}&merchant_id={mid}', actor='ACC-LEHA')
        assert status == 200
        return data['rejected_refunds']

    empty = dict(cases=0, amount_vnd=None)
    assert read() == empty
    plan = service.workflow.propose(ctx, release, order, principal=approver)
    assert plan.action_kind == 'refund'
    assert read() == empty  # even a blocked or held draft is not a rejection
    confirm_finding(store, ctx, release, order, approver)
    record_approval(store, mid, approver, order, plan.version, 'reject', at='2026-11-28T09:00:00+07:00')
    resolution.reject(store, mid, approver, order, plan.version)
    resolution.reject(store, mid, approver, order, plan.version)
    assert read() == dict(cases=1, amount_vnd=931000)
    assert read('1d') == empty
    with monkeypatch.context() as patch:
        patch.setattr(store, 'audit_trail', lambda *_: [])
        assert read() == empty
    for file in (PARTIAL, PENDING, COMPLETED):
        _, command = stack.preview(file)
        assert stack.post('apply', command)[0] == 200
        assert read() == empty


def test_work_log_shows_what_the_accountant_did_and_when(stack):  # noqa: F811
    from backend.governance.approval import record_approval
    from backend.resolution import api as resolution

    mid, order = 'MCH-011', 'ORD-00373'
    service = stack.api
    store, accountant = service.workflow.store, service.principal('ACC-MAI')
    ctx, release = service.binding(mid)
    resolution.sync_cases(store, release)

    def read():
        status, data = call(stack.url, f'/api/owner/dashboard?period=28d&merchant_id={mid}', actor='ACC-LEHA')
        assert status == 200, data
        return data

    data = read()
    for kind in ('short', 'refund'):
        open_rows = [row for row in data['work'] if row['kind'] == kind and row['state'] != 'done']
        assert sum(row['amount_vnd'] for row in open_rows) == data['position'][kind + '_vnd']
    row, = [row for row in data['work'] if row['order_id'] == order]
    assert (row['state'], row['last_at'], row['last_by']) == ('untouched', None, None)
    assert row['accountant'] == 'Nguyễn Thu Mai'

    plan = service.workflow.propose(ctx, release, order, principal=accountant)
    record_approval(store, mid, accountant, order, plan.version, 'reject', at='2026-11-28T09:00:00+07:00')
    row, = [row for row in read()['work'] if row['order_id'] == order]
    assert row['state'] == 'working' and row['last_at']
    assert row['last_by'] == 'Nguyễn Thu Mai' and row['last_action'] == 'Đã trả lại hồ sơ'
