"""DOC04/05. Two real HTTP approval paths with a refund failure between versions."""
from test_case_flow import call, confirm
from test_refund_receipts import (COMPLETED, MID, ORDER, PARTIAL, PENDING, baseline,  # noqa: F401
                                  refund_check, stack)


def test_two_handoffs_remain_independently_auditable(stack, monkeypatch):
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    base = f'/api/merchants/{MID}'
    case = f'{base}/cases/{ORDER}'
    second = case + '/approvals/step-2'
    handoff = case + '/handoff'
    audit = case + '/audit?version='
    url = stack.url
    versions = []
    for amount, maker, reviewer in [(931_000, 'ACC-MAI', 'ACC-LEHA'), (631_000, 'ACC-KHOA', 'ACC-MAI')]:
        if versions:
            for csv in (PARTIAL, PENDING, COMPLETED.replace('Đã hoàn', 'Thất bại')):
                _, command = stack.preview(csv)
                assert stack.post('apply', command)[0] == 200
        release_id = stack.api.binding(MID)[1].release_id
        status, draft = call(url, case + '/propose', {}, maker)
        assert status == 200, draft
        plan = draft['proposal']
        assert plan['recoverable_vnd'] == amount
        proposal, version = plan['proposal_id'], plan['version']
        assert version == len(versions) + 1
        approve = f'{base}/proposals/{proposal}/approve'
        send = dict(proposal_id=proposal, version=version)
        if versions:
            assert call(url, handoff, versions[0][0])[0] == 409
        confirm(url, case, maker)
        assert call(url, approve, dict(version=version), maker)[0] == 400
        proof = refund_check(release_id, amount)
        sign = dict(version=version, refund_verification=proof)
        assert call(url, approve, sign, maker)[0] == 200
        assert call(url, approve, dict(version=version), maker)[0] == 403
        status, blocked = call(url, handoff, send, maker)
        assert status == 409 and blocked['error'] == 'approval_required'
        assert (blocked['signed'], blocked['required']) == (1, 2)
        decision = dict(proposal_id=proposal, proposal_version=version, decision='approve')
        assert call(url, second, decision, maker)[0] == 403
        if reviewer == 'ACC-LEHA':
            assert call(url, second, dict(decision, decision='reject'), reviewer)[0] == 400
            assert call(url, second, decision, reviewer)[0] == 200
            assert call(url, second, decision, reviewer)[0] == 409
        else:
            assert call(url, approve, dict(version=version), reviewer)[0] == 200
        status, result = call(url, handoff, send, maker)
        assert status == 200, result
        assert call(url, handoff, send, maker) == (200, result)
        versions.append((send, release_id, [maker, reviewer], result['handoff']['handoff_id']))

    assert versions[0][1] != versions[1][1] and versions[0][3] != versions[1][3]
    for send, release_id, actors, receipt in versions:
        version = send['version']
        status, result = call(url, audit + str(version))
        assert status == 200
        trail = result['audit']
        for row in trail:
            detail = row['detail']
            assert detail['release_id'] == release_id and detail['proposal_version'] == version
            assert detail['proposal_id'] == send['proposal_id']
            assert [s['actor'] for s in detail['signers']] == actors
            assert [(s['step'], s['decision']) for s in detail['signers']] == [(1, 'approve'), (2, 'approve')]
            assert detail['approver_names'] == [stack.api.principal(actor).name for actor in actors]
        sent, = [row['detail'] for row in trail if row['action'] == 'handoff_recorded']
        assert sent['simulated'] and sent['handoff_id'] == receipt
        assert {'payments:PAY-000368', 'payments:PAY-000369'} <= set(sent['evidence_refs'])
    assert call(url, audit + '1', actor=None)[0] == 401
    assert call(url, audit + '0')[0] == 400
    assert call(url, audit + '1&version=2')[0] == 400
    assert call(url, audit + '99')[0] == 404
