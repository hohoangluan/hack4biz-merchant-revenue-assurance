"""Accountant-to-owner suggestions share a current plan, never an approval or a trial."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.cli import DEFAULT_AS_OF
from backend.governance.identity import Principal
from backend.orchestrator.suggestions import KIND, suggest, suggestions
from backend.prevention.api import apply_owner_context, get_recommendations, recommend
from backend.shared_state.errors import VersionConflict
from backend.shared_state.zones import InMemoryZoneStore
from test_case_flow import call
from test_refund_receipts import MID, PARTIAL, baseline, stack  # noqa: F401

OWNER = 'ACC-LEHA'
URL = f'/api/merchants/{MID}/recommendations'


def submission(code=None, fee='phí MoMo'):
    data = dict(decision='keep', rationale_vi='Giữ cách thu hiện tại vì chưa có căn cứ để đổi.')
    if code:
        data = dict(decision='process_change', rationale_vi=f'{fee} trên sổ không khớp bảng kê.',
                    plan_vi=dict(cause_code=code, current_title=f'Sai lệch {fee} trên sổ',
                                 current=f'Số {fee} đã ghi khác với bảng kê.',
                                 current_effect='Chi phí trên sổ có thể sai.',
                                 title=f'Tách riêng {fee} khi chốt lô',
                                 owner=f'Tách riêng {fee} từng đơn trước khi chốt lô.',
                                 accountant='Ghép từng dòng phí với đúng mã đơn.',
                                 impact='Giúp ghi đúng chi phí trên sổ.',
                                 comparison='So với kiểm tổng lô, so từng đơn dễ tìm ra dòng phí sai.',
                                 tradeoff='Kế toán cần thêm thời gian ghép phí.',
                                 measure='So tỷ lệ đơn lệch phí giữa các lô tương tự.'))
    return dict(tool_calls=[dict(id='test', type='function', function=dict(
        name='submit_improvement', arguments=json.dumps(data, ensure_ascii=False)))])


def test_send_and_seen_are_scoped_idempotent_and_non_financial(stack, monkeypatch, scripted_guard):
    store = stack.api.workflow.store
    ctx, release = stack.api.binding(MID)
    url = stack.url
    owner = URL + '?view=owner'

    def post(body, actor='ACC-MAI'):
        return call(url, URL + '/suggest', body, actor)

    def read(path=URL, actor='ACC-MAI'):
        status, data = call(url, path, actor=actor)
        assert status == 200
        return data['suggestions']

    recommend(store, ctx, release, None)
    assert read() == []  # Observations alone are not a reviewed plan.
    monkeypatch.setenv('FINORA_AI_MODE', 'cached')
    model = ScriptedLLM({'prevention': [submission(), submission(), submission('STALE_FEE_SCHEDULE')]})
    recommend(store, ctx, release, model)
    candidate, = read()
    assert candidate == dict(id=candidate['id'], decision='process_change', channel='WEB', method='EWALLET',
                             partner='MOMO', code='STALE_FEE_SCHEDULE', sent=None)
    assert read(owner, OWNER) == []
    key = candidate['id']
    seen = dict(action='seen', release_id=release.release_id, id=key)
    send = dict(seen, action='send', note='  Xin thử trước khi chốt lô.  ')
    assert post(send, None)[0] == 401
    assert post(send, OWNER)[0] == post(seen)[0] == 403
    assert post(seen, OWNER)[0] == 409
    assert call(url, URL.replace(MID, 'MCH-018') + '/suggest', send)[0] == 403
    assert call(url, URL + '/suggest?view=owner', send)[0] == 400
    for patch in (dict(actor=OWNER), dict(author_name='Giả tên'), dict(note=True), dict(id=None),
                  dict(note='x'*501), dict(note='a\x00b'), dict(action='approve'), dict(amount_vnd=1)):
        assert post(send | patch)[0] == 400, patch
    assert post(dict(send, id='missing'))[0] == post(dict(send, release_id='old'))[0] == 409
    assert post(dict(seen, note=''), OWNER)[0] == 400
    # A fallback on a different channel cannot suppress a reviewed MoMo plan.
    stack.api.workflow.degraded[MID] = {'prevention_ai'}
    with ThreadPoolExecutor(2) as pool:
        first, retry = pool.map(post, [send, send])
    assert first == retry and first[0] == 200
    result = first[1]
    assert result['sent'] == dict(author_name='Nguyễn Thu Mai', note=send['note'].strip(),
                                  at=result['sent']['at'], seen_at=None)
    assert post(send, 'ACC-KHOA')[0] == post(dict(send, note='Ghi đè'))[0] == 409
    assert read() == read(owner, OWNER) == [result]
    assert read(owner) == read(URL, OWNER) == []
    assert 'suggestions' not in call(url, owner + '&status=1', actor=OWNER)[1]
    status, viewed = post(seen, OWNER)
    assert status == 200 and viewed['sent']['seen_at']
    assert viewed == dict(result, sent=dict(result['sent'], seen_at=viewed['sent']['seen_at']))
    assert post(seen, OWNER) == post(send) == (200, viewed)
    assert read() == read(owner, OWNER) == [viewed]
    assert len(store.history('Z7c', KIND, MID, key)) == 2
    trail = store.audit_trail(MID, key)
    assert [row['action'] for row in trail] == ['improvement_sent', 'improvement_seen']
    assert send['note'].strip() not in str(trail)
    assert not store.list('Z7c', 'selection', MID) and not store.list('Z7c', 'StrategyTrial', MID)
    _, command = stack.preview(PARTIAL)
    assert stack.post('apply', command)[1]['applied']
    assert read() == read(owner, OWNER) == []
    assert post(send)[0] == post(seen, OWNER)[0] == 409


def test_secondary_issue_is_independent_of_the_main_plan_and_checks_membership(monkeypatch, scripted_guard):
    if not DEFAULT_DATASET.exists():
        pytest.skip('BTC package required')
    mid = 'MCH-005'
    entry, = run_pipeline(DEFAULT_DATASET, datetime.fromisoformat(DEFAULT_AS_OF), {mid}).results
    monkeypatch.setenv('FINORA_AI_MODE', 'cached')
    store = InMemoryZoneStore()
    model = ScriptedLLM({'prevention': [submission(), submission('COMMISSION_NOT_ACCRUED', 'phí hoa hồng'),
                                        submission('WITHHOLDING_NOT_ACCRUED', 'thuế khấu trừ')]})
    rows = recommend(store, entry.context, entry.release, model)
    primary, secondary = suggestions(store, entry.release, rows)
    assert primary['channel'] == secondary['channel'] == 'SFOOD'
    assert primary['partner'] == secondary['partner'] == 'SHOPEEFOOD'
    assert primary['id'] != secondary['id'] and secondary['code'] == 'WITHHOLDING_NOT_ACCRUED'
    body = dict(action='send', release_id=entry.release.release_id, id=secondary['id'], note='')
    for principal in (Principal('a', 'Mai', {mid: 'accountant'}, explicit=False),
                      Principal('a', 'Mai', {mid: 'manager'}), Principal('a', 'Mai', {MID: 'accountant'})):
        with pytest.raises(PermissionError):
            suggest(store, entry.release, principal, body)
    result = suggest(store, entry.release, Principal('a', 'Mai', {mid: 'accountant'}), body)
    assert result['sent']['note'] == ''
    assert suggestions(store, entry.release, rows, sent_only=True) == [result]
    assert suggestions(store, entry.release, rows) == [primary, result]
    rows[-1]['related_issues'][0]['plan_vi']['title'] = 'Nội dung chưa được kiểm tra.'
    assert suggestions(store, entry.release, rows, sent_only=True) == []
    apply_owner_context(store, mid, {'SFOOD': {'allow_process_changes': False}})
    assert suggestions(store, entry.release, get_recommendations(store, mid)) == []
    with pytest.raises(VersionConflict):
        suggest(store, entry.release, Principal('a', 'Mai', {mid: 'accountant'}), body)
