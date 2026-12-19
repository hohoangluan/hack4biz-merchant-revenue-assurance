from copy import deepcopy
from datetime import date

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.db_client import VersionConflict
from backend.api.routes import HttpError, load_routes
from backend.api.server import FinoraApi
from backend.shared_state.zones import InMemoryZoneStore


@pytest.fixture(scope='module')
def demo():
    db = InMemoryZoneStore()._db
    accounts, releases, views = {}, {}, {}
    db.put_account = lambda key, body: accounts.update({key: {**body, 'account_id': key}})
    db.get_account = lambda key: deepcopy(accounts.get(key))
    db.put_release = lambda key, body: releases.update({key: body})
    db.put_snapshot = lambda *args: {'created': True}
    db.put_view = lambda key, body: views.update({key: body})
    db.get_view = lambda key: deepcopy(views.get(key))
    llm = ScriptedLLM({'investigation': [{'claims': []}] * 8})
    with pytest.MonkeyPatch.context() as env:
        env.setenv('FINORA_AI_MODE', 'cached')
        env.setenv('FINORA_DECISION2_MODE', 'enforce')
        env.setattr('backend.agents.gemini_decision.score_checks', lambda data, questions: dict.fromkeys(questions, 0.01))
        api = FinoraApi(db, llm=llm, demo=True)
        api.refresh()
        handlers = load_routes(api)
        assert any(call['agent'] == 'investigation' for call in llm.calls)

        def request(method, path, *, actor='ACC-MAI', body=None, query=None):
            for verb, pattern, handler in handlers:
                match = pattern.fullmatch('/api' + path)
                if match and verb == method:
                    try:
                        return 200, handler(match.groups(), query or {}, body or {}, api.principal(actor))
                    except HttpError as exc:
                        return exc.status, {}
                    except PermissionError:
                        return 403, {}
                    except VersionConflict:
                        return 409, {}
            return 404, {}

        yield api, request


@pytest.mark.parametrize('mid,key,code,action,required', [
    ('MCH-018', 'ORD-00047', 'COD_NOT_REMITTED', 'claim_cod', 1),
    ('MCH-011', 'ORD-00373', 'DUPLICATE_CAPTURE', 'refund_customer', 2),
    ('MCH-018', 'ORD-02186', 'IN_TRANSIT', 'wait_and_recheck', 0),
    ('MCH-011', 'ORD-00655', 'PAYOUT_NETTING', 'request_evidence', 1),
])
def test_situation(demo, mid, key, code, action, required):
    api, request = demo
    merchant = f'/merchants/{mid}'
    case = f'{merchant}/cases/{key}'
    status, data = request('GET', f'{case}/workspace')
    assert status == 200
    assert data['case']['primary_code'] == code
    assert data['report']['source'] in {'ai', 'fallback'}
    assert data['trace'] and data['evidence']
    assert data['case']['release_id'] == api.binding(mid)[1].release_id
    proposal = data['proposal']
    assert proposal['action_code'] == action
    assert proposal['decision_review']['verdict'] == 'pass'
    assert proposal['approval_requirement']['approvers_required'] == required
    if code == 'PAYOUT_NETTING':
        assert 'căn cứ tính phạt' in data['case']['title']
        letter = data['form']['message']
        assert all(word in letter for word in ('điều khoản', 'hạn khiếu nại', 'giờ bàn giao', 'giờ giao cho khách'))
        assert 'đề nghị hoàn' not in letter and 'phạt giao trễ' not in letter
        assert 'khoản phạt' in proposal['draft_package']['subject']
        assert 'mốc tính phạt' in proposal['rationale']
        assert proposal['amount_under_review_vnd'] == data['case']['amount_at_stake_vnd'] == 15_000
        assert proposal['recoverable_vnd'] == 0 and proposal['priority_rank'] == 2
        assert proposal['valid_actions'] == ['request_evidence']
        assert proposal['deadline'] is None and proposal['deadline_basis'] == 'review'
        assert any('xác nhận hạn với sàn' in entry for entry in proposal['evidence_checklist'])
        assert 'sales_orders:ORD-00655' in data['evidence']
        assert len([ref for ref in data['evidence'] if ref.startswith('settlement_lines:STL-00513-')]) == 6
    if required:
        approve = f"{merchant}/proposals/{proposal['proposal_id']}/approve"
        target = {'proposal_id': proposal['proposal_id'], 'version': proposal['version']}
        assert data['status'] == 'awaiting_approval' and not data['approvals']
        assert request('POST', case + '/handoff', body=target)[0] == 409
        assert request('POST', approve, body={'version': proposal['version'] + 1})[0] == 409
        signing = {'version': proposal['version']}
        if action == 'refund_customer':
            verification = dict(release_id=data['case']['release_id'], reference='VERIFY-363',
                                transactions=[dict(payment_id='PAY-000369', provider_txn_id='TXN-000363',
                                                   amount_vnd=931_000)])
            signing.update(refund_verification=verification)
        status, first = request('POST', approve, body=signing)
        assert status == 200 and first['approval']['step'] == 1
        if required == 2:
            assert request('POST', case + '/handoff', body=target)[0] == 409
            _, inbox = request('GET', '/owner/approvals', actor='ACC-LEHA')
            item = next(row for row in inbox['items'] if row['case_key'] == key)
            assert item['amount_vnd'] == 931_000 and item['excess_after_fees_vnd'] == 922_807
            assert item['first']['refund_verification'] == first['approval']['refund_verification'] == verification
            assert any('PAY-000368' in group['refs'] and 'PAY-000369' in group['refs']
                       for group in item['evidence_refs'])
            _, owner = request('GET', '/owner/dashboard', actor='ACC-LEHA', query={'period': ['1d']})
            assert owner['approvals_count'] == len(inbox['items'])
            assert any(s['merchant_id'] == mid and s['proposal_id'] == item['proposal_id']
                       and s['proposal_version'] == item['proposal_version']
                       for g in owner['position']['groups'] for s in g['stores'])
            status, second = request('POST', approve, actor='ACC-KHOA', body={'version': proposal['version']})
            assert status == 200 and second['approval']['step'] == 2
        status, response = request('POST', case + '/handoff', body=target)
        assert status == 200 and response['handoff']['simulated']
        if code == 'PAYOUT_NETTING':
            assert response['handoff']['mode'] == 'handed_off'
        if action == 'refund_customer':
            assert response['handoff']['package']['refund_verification'] == verification
        assert request('GET', case + '/workspace')[1]['outcome'] is None
    else:
        assert data['status'] == 'watching' and proposal['recoverable_vnd'] == 0
    payload = {'merchant_id': mid, 'case_key': key}
    result = request('POST', '/demo/post-cutoff', body=payload)
    if code == 'PAYOUT_NETTING':
        # A request for documents cannot simulate recovering the money under review.
        assert result[0] == 409
        _, current = request('GET', case + '/workspace')
        assert current['status'] == 'handed_off' and current['outcome'] is None
        assert current['case']['amount_at_stake_vnd'] == 15_000
        assert not any(event['subject_refs'][0] == key for event in api.workflow.store.outbox(mid, 'CaseOutcomeRecorded'))
        return
    assert result[0] == 200 and result[1]['outcome']['simulated']
    assert result[1]['outcome']['recovered_vnd'] == 0
    assert result == request('POST', '/demo/post-cutoff', body=payload)
    store = api.workflow.store
    assert sum(event['subject_refs'][0] == key for event in store.outbox(mid, 'CaseOutcomeRecorded')) == 1
    assert request('GET', case + '/workspace')[1]['status'] == 'resolved'


def test_store_without_configured_case_still_gets_knowledge_alerts(demo):
    _, request = demo
    status, workspace = request('GET', '/merchants/MCH-025/workspace')
    assert status == 200
    alert = next(row for row in workspace['alerts'] if row['type'] == 'channel_concentration')
    assert alert['case_keys'] and alert['metric']['exception_orders'] == 8


@pytest.mark.parametrize('mid', ['MCH-018', 'MCH-011'])
def test_merchant_channels_and_scope(demo, mid):
    api, request = demo
    merchant = f'/merchants/{mid}'
    assert request('GET', merchant + '/view', actor='ACC-LEHA')[0] == 200
    assert request('GET', merchant + '/channels', query={'view': ['owner']})[1]['channels']
    recs = request('GET', merchant + '/recommendations', query={'view': ['owner']})[1]['items']
    assert any(row['vpbank'] and row['vpbank']['sources'] for row in recs)
    assert request('GET', '/merchants/MCH-040/workspace')[0] == 403
    before = api.binding(mid)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr('backend.api.server.run_pipeline', lambda *args: pytest.fail('re-ingested on read'))
        assert request('GET', merchant + '/workspace')[0] == 200
        assert api.binding(mid)[1] is before[1]


def test_owner_advice_uses_snapshot_and_does_not_select_strategy(demo, monkeypatch):
    api, request = demo
    actor = 'ACC-LEHA'
    prefix = '/merchants/MCH-018'
    path = prefix + '/owner-advice'
    query = {'view': ['owner']}
    _, plans = request('GET', prefix + '/recommendations', actor=actor, query=query)
    payload = dict(expected_version=plans['version'], release_id=plans['release_id'],
                   brief='Muốn có khách quay lại mà không tăng chi phí quảng cáo.')
    fake = ScriptedLLM({'owner_advice': [{'plans': [
        dict(title='Thử giỏ hàng lưu sẵn', body='Để khách tự chọn lưu giỏ hàng.'),
        dict(title='Theo dõi khách quay lại', body='So sánh tần suất đặt lại của các nhóm khách.'),
    ]}]})
    monkeypatch.setattr(api.workflow, 'llm', fake)
    assert request('POST', path, actor='ACC-MAI', body=payload)[0] == 403
    assert request('POST', path, actor=actor, body={**payload, 'release_id': 'stale'})[0] == 409
    assert request('POST', path, actor=actor, body={**payload, 'expected_version': -1})[0] == 409
    assert request('POST', path, actor=actor, body={**payload, 'brief': ['unexpected']})[0] == 400
    assert not fake.calls
    status, result = request('POST', path, actor=actor, body=payload)
    assert status == 200 and result['source'] == 'ai' and len(result['plans']) == 2
    assert result['plans'][0]['title'] == 'Thử giỏ hàng lưu sẵn'
    assert result['version'] == plans['version'] and result['release_id'] == plans['release_id']
    assert request('GET', prefix + '/recommendations', actor=actor, query=query)[1] == plans


def test_owner_context_consent_and_drain_replay(demo):
    api, request = demo
    mid = 'MCH-011'
    actor = 'ACC-LEHA'
    merchant = f'/merchants/{mid}'
    _, dashboard = request('GET', '/owner/dashboard', actor=actor)
    assert len(dashboard['stores']) > 1
    assert dashboard['totals']['sales_vnd'] == sum(row['sales_vnd'] for row in dashboard['stores'])
    assert dashboard['discrepancies']
    assert all(row['order_count'] > 0 and row['amount_vnd'] > 0 for row in dashboard['discrepancies'])
    for period, days in [('3d', 3), ('1d', 1)]:
        status, shorter = request('GET', '/owner/dashboard', actor=actor,
                                  query={'period': [period], 'merchant_id': [mid]})
        assert status == 200
        assert shorter['period'] == period
        assert (date.fromisoformat(shorter['end']) - date.fromisoformat(shorter['start'])).days == days - 1
        assert [row['id'] for row in shorter['stores']] == [mid]
    assert request('GET', merchant + '/owner-history', actor='ACC-MAI')[0] == 403
    _, initial = request('GET', merchant + '/recommendations', actor=actor, query={'view': ['owner']})
    channel = initial['items'][0]['channel']
    status, update = request('POST', merchant + '/context', actor=actor,
                             body={'expected_version': initial['version'], 'answers': {
                                 channel: {'allow_process_changes': True}}})
    assert status == 200 and update['version'] > initial['version']
    assert request('POST', merchant + '/strategy/select', actor=actor, body={
        'expected_version': update['version'], 'channel': channel, 'decision': 'keep'})[0] == 200
    consent = {'purpose': 'financing_share', 'action': 'grant', 'expected_version': 0}
    assert request('POST', merchant + '/consent', body=consent)[0] == 403
    assert request('POST', merchant + '/consent', actor=actor, body=consent)[0] == 200
    status, history = request('GET', merchant + '/owner-history', actor=actor)
    assert status == 200
    assert history['items'][0]['title'] == 'Đã cấp quyền sử dụng dữ liệu'
    assert history['items'][0]['actor'] == actor
    assert all(set(row) == {'title', 'actor', 'at'} for row in history['items'])
    store = api.workflow.store
    ctx, release = api.binding(mid)
    before = store.list('Z10', 'event_receipt', mid)
    api.workflow.drain(ctx, release)
    assert store.list('Z10', 'event_receipt', mid) == before
    assert store.get('Z7c', 'selection', mid, channel)['decision'] == 'keep'
    assert store.get('Z10', 'consent_state', mid, consent['purpose'])['granted_by'] == actor
