"""Real C02 and Recovery data, isolated SQLite and HTTP. Only Decision 2 is stubbed."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import pytest

from test_case_flow import call
from test_refund_receipts import MID, baseline, stack  # noqa: F401

from backend.governance import decision_review
from backend.recovery.api import propose
from backend.resolution import api as resolution

COMMISSION = 'BOOKS-COMMISSION_NOT_ACCRUED'
STALE = 'BOOKS-STALE_FEE_SCHEDULE'


def _path(key):
    return f'/api/merchants/{MID}/cases/{key}/book-adjustment'


@pytest.fixture(autouse=True)
def review(confirm_finding, stack):
    stack.confirm = confirm_finding


def _proposal(stack, monkeypatch, key=COMMISSION, *, signed=True, mode='enforce'):
    api = stack.api
    api.demo = True
    monkeypatch.setenv('FINORA_DECISION2_MODE', mode)
    monkeypatch.setattr(decision_review, 'ai_mode', lambda: 'live')
    monkeypatch.setattr(decision_review.gemini_decision, 'score_checks', lambda data, q: dict.fromkeys(q, 0.01))
    ctx, release = api.binding(MID)
    store = api.workflow.store
    resolution.sync_cases(store, release)
    draft = propose(store, ctx, release, key, None, ctx.as_of, principal=api.principal('ACC-MAI'))
    resolution.consume_plan_proposed(store, MID, store.outbox(MID, 'ResolutionPlanProposed')[-1])
    stack.confirm(store, ctx, release, key, api.principal('ACC-MAI'))
    if signed:
        for actor in ('ACC-MAI', 'ACC-LEHA'):
            resolution.approve(store, MID, api.principal(actor), key, draft.version, release=release)
    return dict(version=draft.version, release_id=release.release_id)


@pytest.mark.parametrize('key,field,before,after,orders', [
    (COMMISSION, 'commission_booked_vnd', 0, 137200, ['ORD-00799']),
    (STALE, 'fee_booked_vnd', 11726, 15990, ['ORD-01255', 'ORD-01666']),
])
def test_apply_entire_adjustment_once_and_reconcile(stack, monkeypatch, key, field, before, after, orders):
    body = _proposal(stack, monkeypatch, key)
    path = _path(key)
    ctx, original = stack.api.binding(MID)
    base_version = stack.client.active_release(MID)['snapshot_version']
    status, view = call(stack.url, path)
    assert status == 200 and view['available'] and view['can_apply'], view
    assert view['field'] == field and view['before_vnd'] == before and view['after_vnd'] == after
    assert view['difference_vnd'] == after - before
    assert [r['order_id'] for r in view['rows']] == orders
    if key == COMMISSION:
        assert view['source_refs'] == ['ar_subledger:MCH-011|ORD-00799', 'settlement_lines:STL-00635-007']
    with ThreadPoolExecutor(2) as pool:
        responses = list(pool.map(lambda _: call(stack.url, path, body), range(2)))
    assert all(status == 200 for status, _ in responses), responses
    new_ctx, new = stack.api.binding(MID)
    assert new.release_id != original.release_id
    assert {r['release_id'] for _, r in responses} == {new.release_id}
    assert sorted((r['applied'], r['duplicate']) for _, r in responses) == [(False, True), (True, False)]
    assert new_ctx.snapshot.snapshot_version == base_version + 1
    assert new_ctx.as_of == ctx.as_of
    assert stack.client.get_release(original.release_id)
    for table in ('settlement_lines', 'payments', 'bank_statement'):
        assert ctx.snapshot.records(table) == new_ctx.snapshot.records(table)
    old_books = {r.get('order_id'): r for r in ctx.snapshot.records('ar_subledger')}
    for row in new_ctx.snapshot.records('ar_subledger'):
        oid = row.get('order_id')
        previous = old_books[oid]
        if oid not in orders:
            assert previous == row
            continue
        changed = {k for k in row.fields if row.get(k) != previous.get(k)}
        assert changed == {field, 'open_ar_vnd', 'updated_at'}
        assert previous.get('open_ar_vnd') == row.get(field) - previous.get(field) > 0
        assert row.get('open_ar_vnd') == 0 and row.revision == previous.revision + 1
        assert next(o for o in new.orders if o.order_id == oid).books_state == 'consistent'
    store = stack.api.workflow.store
    audit = store.audit_trail(MID)
    auth, = [a for a in audit if a['action'] == 'book_adjustment_authorized']
    applied, = [a for a in audit if a['action'] == 'source_bundle_applied']
    assert auth['detail']['signers'] == ['ACC-MAI', 'ACC-LEHA']
    assert auth['detail']['preview']['rows'] == view['rows']
    assert auth['detail']['sha256'] == applied['detail']['sha256']
    assert applied['subject_ref'] == responses[0][1]['receipt_id'] == responses[1][1]['receipt_id']
    assert not store.outbox(MID, 'OutcomeVerified')
    assert not store.outbox(MID, 'HandoffRecorded')
    assert key not in [case['case_ref']['case_key'] for case in resolution.queue(store, MID)]


def test_both_signatures_and_only_first_accountant_in_demo(stack, monkeypatch):
    body = _proposal(stack, monkeypatch, signed=False)
    api, path = stack.api, _path(COMMISSION)
    release = api.binding(MID)[1]
    assert call(stack.url, path, body, actor=None)[0] == 401
    assert call(stack.url, path.replace(MID, 'MCH-018'), body)[0] == 403
    assert call(stack.url, path, body)[0] == 409
    for actor in ('ACC-MAI', 'ACC-LEHA'):
        assert call(stack.url, path, body)[0] == 409
        assert call(stack.url, path)[1]['can_apply'] is False
        resolution.approve(api.workflow.store, MID, api.principal(actor), COMMISSION, body['version'], release=release)
    assert call(stack.url, path)[1]['can_apply']
    for actor in ('ACC-LEHA', 'ACC-KHOA'):
        assert not call(stack.url, path, actor=actor)[1]['can_apply']
        assert call(stack.url, path, body, actor=actor)[0] == 403
    assert call(stack.url, path, dict(body, after_vnd=1))[0] == 400
    assert call(stack.url, path, dict(body, version=True))[0] == 400
    assert call(stack.url, path, dict(body, version=999))[0] == 409
    assert call(stack.url, path, dict(body, release_id='stale'))[0] == 409
    owner = stack.client.get_account('ACC-LEHA')
    stack.client.put_account('ACC-LEHA', dict(owner, merchants=[]))
    assert not call(stack.url, path)[1]['can_apply']
    assert call(stack.url, path, body)[0] == 403
    stack.client.put_account('ACC-LEHA', owner)
    api.demo = False
    assert call(stack.url, path, body)[0] == 403
    assert stack.client.active_release(MID)['release_id'] == release.release_id


def test_decision2_must_have_passed_original_proposal(stack, monkeypatch):
    body = _proposal(stack, monkeypatch, mode='off')
    for mode in ('off', 'enforce'):
        monkeypatch.setenv('FINORA_DECISION2_MODE', mode)
        assert not call(stack.url, _path(COMMISSION))[1]['can_apply']
        assert call(stack.url, _path(COMMISSION), body) == (409, {'error': 'review_blocked'})
    assert stack.client.active_release(MID)['release_id'] == body['release_id']


def test_one_unsupported_fee_stops_the_entire_group(stack, monkeypatch):
    body = _proposal(stack, monkeypatch, STALE)
    ctx, release = stack.api.binding(MID)
    assert call(stack.url, _path(STALE))[1]['can_apply']
    lines = ctx.snapshot.records('settlement_lines')
    target = next(r for r in lines if r.key == 'STL-01251-002')
    for change in ({'provider_txn_id': 'TXN-001240'}, {'channel_order_ref': 'unrelated'},
                   {'line_type': 'commission'}, {'amount_vnd': -5000}, {'amount_vnd': 4965}, None):
        remaining = tuple(row for row in lines if row != target)
        if change:
            remaining += (replace(target, fields=dict(target.fields, **change)),)
        tables = dict(ctx.snapshot.collections, settlement_lines=remaining)
        bad = replace(ctx, snapshot=replace(ctx.snapshot, collections=tables))
        monkeypatch.setattr(stack.api, 'binding', lambda mid: (bad, release))
        assert not call(stack.url, _path(STALE))[1]['available']
        assert call(stack.url, _path(STALE), body)[0] == 409
    assert stack.client.active_release(MID)['release_id'] == body['release_id']
    assert not any(a['action'] == 'book_adjustment_authorized' for a in stack.api.workflow.store.audit_trail(MID))


def test_another_correction_invalidates_signed_plan(stack, monkeypatch):
    first = _proposal(stack, monkeypatch)
    second = _proposal(stack, monkeypatch, STALE)
    assert first['release_id'] == second['release_id']
    status, committed = call(stack.url, _path(COMMISSION), first)
    assert status == 200 and committed['applied']
    assert not call(stack.url, _path(STALE))[1]['can_apply']
    assert call(stack.url, _path(STALE), second)[0] == 409
    assert stack.client.active_release(MID)['release_id'] == committed['release_id']
