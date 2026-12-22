"""A former accountant's signature remains historical, never permission for a second signature."""
from test_case_flow import call, confirm
from test_refund_receipts import MID, ORDER, baseline, refund_check, stack  # noqa: F401


def test_membership_revoked_after_signature_blocks_both_paths(stack, monkeypatch):
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    base = f'/api/merchants/{MID}'
    case = f'{base}/cases/{ORDER}'
    release_id = stack.api.binding(MID)[1].release_id
    proposal = call(stack.url, case + '/propose', {})[1]['proposal']
    version = proposal['version']
    confirm(stack.url, case)
    sign = f"{base}/proposals/{proposal['proposal_id']}/approve"
    proof = refund_check(release_id)
    assert call(stack.url, sign, dict(version=version, refund_verification=proof))[0] == 200
    first = stack.client.get_account('ACC-MAI')
    stack.client.put_account('ACC-MAI', dict(name=first['name'], email=first['email'], merchants=[]))
    decision = dict(decision='approve', proposal_id=proposal['proposal_id'], proposal_version=version)
    owner = 'ACC-LEHA'
    assert call(stack.url, case + '/approvals/step-2', decision, owner)[0] == 409
    assert call(stack.url, sign, dict(version=version), owner)[0] == 409
    current = call(stack.url, case + '/workspace', actor=owner)[1]
    assert current['handoff'] is None and current['status'] == 'awaiting_approval'
    assert [row['actor'] for row in current['approvals']] == ['ACC-MAI']
    assert any(row['action'] == 'approval_assignment_changed'
               for row in stack.api.workflow.store.audit_trail(MID, ORDER))
    # The owner must be able to return the case to an eligible replacement.
    returned = dict(decision, decision='reject', note='Cần kế toán mới kiểm lại chứng từ')
    assert call(stack.url, case + '/approvals/step-2', returned, owner)[0] == 200
