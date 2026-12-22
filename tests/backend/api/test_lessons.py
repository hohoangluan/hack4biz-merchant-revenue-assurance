"""The feedback loop over HTTP: a reviewed cause becomes a lesson, and a lesson reaches the next investigation."""
import pytest

from test_case_flow import call
from test_refund_receipts import MID, ORDER, baseline, stack  # noqa: F401

from backend.knowledge import api as knowledge

ROOT = f'/api/merchants/{MID}'
CASE = f'{ROOT}/cases/{ORDER}'
REASON = 'Phiếu ghi "đổi size" là khách đổi hàng, không phải trả hàng, xem trong ghi chú đơn.'


@pytest.fixture(autouse=True)
def no_models(monkeypatch):
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    monkeypatch.setenv('FINORA_AI_MODE', 'off')


def teach(stack, actor='ACC-MAI', **body):
    body.setdefault('release_id', stack.api.binding(MID)[1].release_id)
    return call(stack.url, CASE + '/lesson', body, actor)


def test_a_rejection_with_a_reason_can_teach_and_waits_for_confirmation(stack):
    release = stack.api.binding(MID)[1].release_id
    status, body = teach(stack, note=REASON)
    assert status == 400 and body['error'] == 'invalid_lesson' and 'báo có' in body['message']
    status, body = call(stack.url, CASE + '/disposition', dict(
        disposition='rejected', note='Khách đổi size.', release_id=release), 'ACC-MAI')
    assert status == 200, body
    status, body = teach(stack, note=REASON)
    assert status == 200 and (body['status'], body['check']) == ('ready', 'unchecked')
    item, ctx = body['item'], stack.api.binding(MID)[0]
    read = lambda: [row['statement'] for row in knowledge.current_knowledge(
        stack.api.workflow.store, MID, item['subject'], ctx.as_of, 50) if row['tier'] == 'verified']
    assert item['status'] == 'pending' and REASON not in read()
    status, body = call(stack.url, f"{ROOT}/knowledge/{item['item_id']}/confirm", dict(version=item['version']), 'ACC-MAI')
    assert status == 200, body
    assert REASON in read(), 'a lesson confirmed after the data was closed must still be used'
    assert call(stack.url, ROOT + '/knowledge', actor='ACC-MAI')[1]['ai_record']['reviewed'] == 0, 'no AI report was judged'
    actions = [row['action'] for row in stack.api.workflow.store.audit_trail(MID, ORDER)]
    assert 'LessonTaught' in actions


def test_only_the_accountant_teaches_and_only_on_the_current_release(stack):
    assert teach(stack, actor='ACC-LEHA', note=REASON)[0] == 403
    assert teach(stack, note=REASON, release_id='old')[0] == 409
    status, body = teach(stack, note='ok')
    assert status == 400 and 'dấu hiệu' in body['message']
