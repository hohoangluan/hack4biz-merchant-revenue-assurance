"""R13 over HTTP: finding, accountant's confirmation, signature, handoff, on real C02 data and isolated SQLite."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import pytest

from test_case_flow import call, confirm
from test_refund_receipts import MID, ORDER, PARTIAL, baseline, refund_check, stack  # noqa: F401

from backend.api.pipeline import evaluate_snapshot, publication_body
from backend.contracts.cases import case_refs
from backend.data_integration.snapshot import seal
from backend.investigation.human import record_disposition
from backend.policy_catalog import build_policy
from backend.recovery import api as recovery

ROOT = f'/api/merchants/{MID}'
CASE = f'{ROOT}/cases/{ORDER}'
LETTER = f'{ROOT}/cases/ORD-00655'  # a penalty whose terms are unknown, so only a 0 VND request is possible


@pytest.fixture(autouse=True)
def no_second_model(monkeypatch):
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')


def draft(stack, case=CASE):
    status, body = call(stack.url, case + '/propose', {})
    assert status == 200, body
    return body['proposal']


def page(stack, case=CASE, actor='ACC-MAI'):
    return call(stack.url, case + '/workspace', actor=actor)[1]


def sign(stack, plan, actor='ACC-MAI', *, amount=None):
    body = dict(version=plan['version'])
    if amount:
        body['refund_verification'] = refund_check(stack.api.binding(MID)[1].release_id, amount)
    return call(stack.url, f"{ROOT}/proposals/{plan['proposal_id']}/approve", body, actor)


def review(stack, disposition, note='', case=CASE, actor='ACC-MAI', **extra):
    body = dict(disposition=disposition, note=note, release_id=stack.api.binding(MID)[1].release_id, **extra)
    return call(stack.url, case + '/disposition', body, actor)


def handoff(stack, plan, case=CASE, actor='ACC-MAI'):
    return call(stack.url, case + '/handoff', dict(proposal_id=plan['proposal_id'], version=plan['version']), actor)


def refusals(stack, key=ORDER):
    return [row for row in stack.api.workflow.store.audit_trail(MID, key)
            if row['action'] == 'finding_confirmation_required']


def test_money_cannot_be_signed_or_handed_off_before_confirmation(stack):
    plan = draft(stack)
    data = page(stack)
    assert data['status'] == 'awaiting_confirmation'
    assert data['confirmation'] == dict(state='missing', required=True)
    events = len(stack.client.list_outbox(MID))
    for status, body in (sign(stack, plan, amount=931_000), sign(stack, plan, 'ACC-LEHA'), handoff(stack, plan)):
        assert status == 409 and body['error'] == 'confirmation_required'
        assert 'xác nhận nguyên nhân' in body['message']
    assert page(stack)['approvals'] == [] and page(stack)['status'] == 'awaiting_confirmation'
    assert len(stack.client.list_outbox(MID)) == events
    assert not stack.api.workflow.store.list('Z6', 'HandoffRecord', MID)
    rows = refusals(stack)
    assert [(row['actor'], row['detail']['stage'], row['detail']['state']) for row in rows] == [
        ('ACC-MAI', 'approval', 'missing'), ('ACC-LEHA', 'approval', 'missing'), ('ACC-MAI', 'handoff', 'missing')]
    assert all(row['detail']['proposal_version'] == plan['version'] for row in rows)


def test_confirmation_opens_the_same_draft_and_the_confirmer_may_sign_first(stack, monkeypatch):
    plan = draft(stack)

    def no_model(*args, **kwargs):
        raise AssertionError('confirming must not draft again')

    monkeypatch.setattr(recovery, 'select', no_model)
    confirm(stack.url, CASE)
    data = page(stack)
    assert data['status'] == 'awaiting_approval' and data['proposal']['version'] == plan['version']
    assert data['proposal']['recoverable_vnd'] == plan['recoverable_vnd'] == 931_000
    assert (data['confirmation']['state'], data['confirmation']['actor_name']) == ('confirmed', 'Nguyễn Thu Mai')
    assert sign(stack, plan, amount=931_000)[0] == 200
    assert sign(stack, plan)[1]['error'] == 'duplicate_signer'
    item, = call(stack.url, '/api/owner/approvals', actor='ACC-LEHA')[1]['items']
    assert (item['confirmation']['state'], item['confirmation']['actor_name']) == ('confirmed', 'Nguyễn Thu Mai')
    assert item['confirmation']['at'] == data['confirmation']['at']
    assert sign(stack, plan, 'ACC-LEHA')[0] == 200
    assert handoff(stack, plan)[0] == 200
    assert not refusals(stack)


def test_new_evidence_makes_the_confirmation_stale(stack):
    draft(stack)
    confirm(stack.url, CASE)
    _, command = stack.preview(PARTIAL)
    assert stack.post('apply', command)[0] == 200
    plan = draft(stack)
    assert plan['recoverable_vnd'] == 631_000
    data = page(stack)
    assert (data['status'], data['confirmation']['state']) == ('awaiting_confirmation', 'stale')
    status, body = sign(stack, plan, amount=631_000)
    assert status == 409 and 'xác nhận lại' in body['message']
    assert refusals(stack)[-1]['detail']['state'] == 'stale'
    confirm(stack.url, CASE)
    assert sign(stack, plan, amount=631_000)[0] == 200


def test_republishing_the_same_facts_keeps_the_confirmation(stack, baseline):
    draft(stack)
    confirm(stack.url, CASE)
    ctx = baseline.context
    rows = dict(ctx.snapshot.collections)
    rows['sales_orders'] = tuple(replace(row, fields=dict(row.fields, note='Giao giờ hành chính'))
                                 if row.key == ORDER else row for row in rows['sales_orders'])
    snapshot = seal(replace(ctx.snapshot, collections=rows))
    update = evaluate_snapshot(replace(ctx, snapshot=snapshot, policy=build_policy(snapshot)))
    head = stack.client.active_release(MID)
    stack.client.publish(MID, publication_body(update, head))
    stack.api.sync()
    assert stack.client.active_release(MID)['release_id'] != head['release_id']
    assert page(stack)['confirmation']['state'] == 'confirmed'
    plan = draft(stack)
    assert page(stack)['status'] == 'awaiting_approval'
    assert sign(stack, plan, amount=931_000)[0] == 200


def test_correcting_or_rejecting_needs_a_reason_and_closes_the_draft(stack):
    plan = draft(stack)
    confirm(stack.url, CASE)
    for body in (review(stack, 'rejected'), review(stack, 'rejected', '   '),
                 review(stack, 'corrected', corrected_code='PARTIAL_PAYMENT')):
        assert body[0] == 400 and body[1]['error'] == 'reason_required' and 'lý do' in body[1]['message']
    assert page(stack)['status'] == 'awaiting_approval'
    assert review(stack, 'rejected', 'Hai lần thu là hai đơn khác nhau')[0] == 200
    data = page(stack)
    assert data['proposal'] is None and data['status'] == 'reopened'
    assert data['confirmation']['state'] == 'held' and data['case']['amount_at_stake_vnd'] == 931_000
    assert sign(stack, plan, amount=931_000)[0] == handoff(stack, plan)[0] == 409
    # R13.3: until the objection is settled the case offers only a 0 VND request.
    request = draft(stack)
    assert (request['action_kind'], request['recoverable_vnd']) == ('request_data', 0)
    assert request['valid_actions'] == ['request_evidence']
    assert sign(stack, request)[0] == 200


def test_zero_value_request_needs_no_confirmation(stack):
    plan = draft(stack, LETTER)
    assert (plan['action_kind'], plan['recoverable_vnd']) == ('request_data', 0)
    data = page(stack, LETTER)
    assert data['status'] == 'awaiting_approval' and data['confirmation']['required'] is False
    assert sign(stack, plan)[0] == 200
    assert handoff(stack, plan, LETTER)[0] == 200


def test_handoff_checks_the_review_again(stack):
    plan = draft(stack)
    confirm(stack.url, CASE)
    assert sign(stack, plan, amount=931_000)[0] == sign(stack, plan, 'ACC-LEHA')[0] == 200
    # The review alone, without the lifecycle change that normally follows it in the same transaction.
    case = next(ref for ref in case_refs(stack.api.binding(MID)[1]) if ref.case_key == ORDER)
    record_disposition(stack.api.workflow.store, stack.api.principal('ACC-KHOA'), ORDER, 'rejected', None,
                       'Chưa khớp sao kê', False, case=case)
    status, body = handoff(stack, plan)
    assert status == 409 and body['error'] == 'confirmation_required'
    assert refusals(stack)[-1]['detail'] == dict(refusals(stack)[-1]['detail'], stage='handoff', state='held')
    assert not stack.api.workflow.store.list('Z6', 'HandoffRecord', MID)


def test_only_an_accountant_of_this_store_can_confirm(stack):
    plan = draft(stack)
    stack.client.put_account('ACC-OTHER', dict(name='Kế toán nơi khác', email='other@merchant.example', merchants=[
        dict(merchant_id='MCH-018', access='accountant')]))
    assert review(stack, 'confirmed', actor='ACC-OTHER')[0] in (401, 403)
    assert review(stack, 'confirmed', actor='ACC-LEHA')[0] == 403
    assert page(stack)['confirmation']['state'] == 'missing'
    assert sign(stack, plan, amount=931_000)[0] == 409
    assert call(stack.url, CASE + '/disposition', dict(disposition='confirmed'))[0] == 400
    assert call(stack.url, CASE + '/disposition', dict(disposition='confirmed', release_id='old'))[0] == 409


@pytest.mark.parametrize('decision', ['confirmed', 'rejected'])
def test_concurrent_review_and_signature_leave_one_consistent_story(stack, decision):
    plan = draft(stack)
    if decision == 'rejected':
        confirm(stack.url, CASE)
    with ThreadPoolExecutor(2) as pool:
        signing = pool.submit(sign, stack, plan, amount=931_000)
        reviewing = pool.submit(review, stack, decision, 'Đối chiếu lại')
    assert reviewing.result()[0] == 200
    signed, data = signing.result()[0], page(stack)
    assert signed in (200, 409)
    if decision == 'confirmed':
        assert data['status'] == 'awaiting_approval' and len(data['approvals']) == (signed == 200)
    else:
        assert data['proposal'] is None and data['status'] == 'reopened'
        assert handoff(stack, plan)[0] == 409


def test_draft_from_before_the_rule_is_replaced_not_signed(stack, monkeypatch):
    with monkeypatch.context() as patch:
        patch.setattr(recovery, 'finding_basis', lambda *args: None)
        old = draft(stack)
    confirm(stack.url, CASE)
    assert page(stack)['proposal'] is None
    assert sign(stack, old, amount=931_000)[0] == 409
    plan = draft(stack)
    assert plan['version'] > old['version'] and page(stack)['status'] == 'awaiting_approval'
