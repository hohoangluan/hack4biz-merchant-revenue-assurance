"""Khung đơn của kế toán: thông tin đơn, hành trình, sửa biểu mẫu, duyệt và thực hiện."""
from __future__ import annotations

import json
import urllib.error
import urllib.request

from test_api import stack  # noqa: F401 - shared module-scoped service stack

MERCHANT = '/api/merchants/MCH-018'


def call(base, path, body=None, actor='ACC-MAI'):
    headers = {'Content-Type': 'application/json'}
    if actor is not None:
        headers['X-Finora-Principal'] = actor
    request = urllib.request.Request(base + path, data=None if body is None else json.dumps(body).encode(),
                                     headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


def confirm(base, case, actor='ACC-MAI'):
    """R13: the accountant confirms the finding on the release the workspace shows."""
    release_id = call(base, case + '/workspace', actor=actor)[1]['case']['release_id']
    status, result = call(base, case + '/disposition', dict(disposition='confirmed', release_id=release_id), actor)
    assert status == 200, result


def test_case_shows_order_journey_and_shared_form(stack, monkeypatch):  # noqa: F811
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    url = stack['url']
    _, workspace = call(url, f'{MERCHANT}/workspace')
    row = next(item for item in workspace['queue'] if item['case_key'] == 'ORD-00047')
    assert row['group'] == 'COD_NOT_REMITTED|JNT' and row['approvers_required'] == 1

    status, dossier = call(url, f'{MERCHANT}/cases/ORD-00047/workspace')
    assert status == 200
    order = dossier['orders'][0]
    assert order['items'] and order['method'].startswith('COD') and order['tracking_no']
    assert order['expected_net_vnd'] == 418460
    assert any(step['status'] == 'bad' for step in dossier['journey'])
    assert dossier['stuck'] and dossier['kind'] == 'Chậm trả, đã quá hạn'
    assert dossier['form']['message'].startswith('Kính gửi J&T')
    assert 'ORD-00047' in dossier['form']['lines'][0]
    assert 'ORD-00047' not in dossier['form']['message']

    status, note = call(url, f'{MERCHANT}/cases/ORD-00047/note')
    assert status == 200 and note['source'] in ('fallback', 'none')


def test_edit_form_then_approve_and_execute(stack, monkeypatch):  # noqa: F811
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    url, case = stack['url'], f'{MERCHANT}/cases/ORD-00047'
    assert call(url, f'{case}/propose', {})[0] == 200
    _, dossier = call(url, f'{case}/workspace')
    version = dossier['proposal']['version']
    assert 'đang tắt' in dossier['proposal']['fallback_note']

    status, revised = call(url, f'{case}/revise', {'version': version, 'message': 'Kính gửi J&T, nhờ chuyển tiền.'})
    assert status == 200, revised
    proposal = revised['proposal']
    assert proposal['version'] == version + 1
    assert 'ORD-00047' in proposal['draft_package']['body']
    assert call(url, f'{case}/revise', {'version': version, 'message': 'cũ'})[0] == 409

    _, dossier = call(url, f'{case}/workspace')
    assert dossier['status'] == 'awaiting_confirmation' and dossier['approvals'] == []
    assert dossier['form']['message'] == 'Kính gửi J&T, nhờ chuyển tiền.'
    confirm(url, case)
    assert call(url, f'{case}/workspace')[1]['status'] == 'awaiting_approval'

    approve = f'{MERCHANT}/proposals/{proposal["proposal_id"]}/approve'
    assert call(url, approve, {'version': proposal['version'], 'note': ''})[0] == 200
    target = {'proposal_id': proposal['proposal_id'], 'version': proposal['version']}
    endpoint = f'{case}/handoff'
    assert call(url, endpoint, target, actor=None)[0] == 401
    for invalid in ({}, {'version': 1}, {'proposal_id': target['proposal_id']},
                    dict(target, proposal_id='  '), dict(target, version=True),
                    dict(target, version=0), dict(target, message='replacement')):
        assert call(url, endpoint, invalid)[0] == 400
    assert call(url, endpoint, dict(target, version=version))[0] == 409
    assert call(url, endpoint, dict(target, proposal_id='another'))[0] == 409
    assert call(url, f'{case}/workspace')[1]['status'] == 'approved'
    status, handoff = call(url, endpoint, target)
    assert status == 200, handoff
    assert handoff['handoff']['package']['message'] == 'Kính gửi J&T, nhờ chuyển tiền.'
    assert handoff['handoff']['proposal_version'] == target['version']
    assert call(url, endpoint, target) == (200, handoff)
    assert call(url, endpoint, dict(target, version=version))[0] == 409


def test_review_is_server_owned_and_http_cannot_override_it(stack, monkeypatch):  # noqa: F811
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
    url, mid = stack['url'], '/api/merchants/MCH-011'
    path = f'{mid}/cases/ORD-00373'
    assert call(url, f'{path}/propose', {'decision_review': {'verdict': 'pass'}})[0] == 400
    status, result = call(url, f'{path}/propose', {})
    assert status == 200, result
    p = result['proposal']
    assert p['decision_review']['verdict'] == 'unavailable'
    _, workspace = call(url, f'{path}/workspace')
    review = workspace['proposal']['decision_review']
    assert review['blocking'] and 'fingerprint' not in review
    confirm(url, path)
    approve = f'{mid}/proposals/{p["proposal_id"]}/approve'
    assert call(url, approve, {'version': p['version'], 'blocking': False})[0] == 400
    assert call(url, approve, {'version': p['version']}) == (409, {'error': 'review_blocked'})
    assert call(url, f'{path}/workspace')[1]['approvals'] == []
