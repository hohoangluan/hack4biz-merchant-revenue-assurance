from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.governance.validation import case_wording_issue, check_narrative
from backend.recovery.api import propose
from backend.recovery.context import bind_context
from backend.shared_state.zones import InMemoryZoneStore


def test_check_money_role_and_reference_not_just_presence(demo):
    case = bind_context(*demo['MCH-018'], 'ORD-00047')
    refs = ['payments:PAY-000045', 'ORD-00047']
    valid = 'ORD-00047 thu hộ 436.000 đ, phí 17.540 đ, ròng 418.460 đ.'
    assert not case_wording_issue(valid, case.trace, refs)
    for sentence in ['Chưa xác định được hạn nộp cụ thể.',
                     'Chưa có thông tin để kết luận hiện đã quá hạn.',
                     'Hãng vẫn trong hạn chuyển COD.']:
        assert case_wording_issue(sentence,case.trace,refs,overdue_cod=True)=='contradicts_known_remittance_deadline'
    assert not case_wording_issue('Chưa có ngày chuyển tiền thực tế.',case.trace,refs,overdue_cod=True)
    assert not case_wording_issue('Chưa ghi có dù đã quá hạn chuyển tiền.',case.trace,refs,overdue_cod=True)
    assert case_wording_issue('Thu hộ 418.460 đ, sau phí 436.000 đ.', case.trace, refs) == 'amount_role_mismatch'
    assert case_wording_issue(valid + ' Xem PAY-000369.', case.trace, refs) == 'unknown_case_reference'
    assert check_narrative('Quá hạn, đòi 120.990 đ.', {120990}, set(), in_transit=True,
                           settled=False) == 'premature_collection'
    assert check_narrative('Đòi 120.990 đ.', {120990}, set(), in_transit=True,
                           settled=False) == 'premature_collection'
    assert not check_narrative('Chưa quá hạn, chờ nhận 120.990 đ.', {120990}, set(), in_transit=True, settled=False)


def test_fee_proof_survives_model_fallback(demo, monkeypatch, agree_window):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    cut = demo['MCH-011'][0].as_of
    entry, = run_pipeline(DEFAULT_DATASET, cut, {'MCH-001'}).results
    store = InMemoryZoneStore()
    agree_window(store, entry.context, entry.release, 'ORD-00895', 'FEE_OVERCHARGE')
    draft = propose(store, entry.context, entry.release, 'ORD-00895', None, cut)
    assert draft.recoverable_vnd == 20000 and draft.approval_requirement['approvers_required'] == 1
    assert '[redacted]' not in str(draft.draft_package)
    assert f"Bên phụ trách: {draft.draft_package['partner']}." in draft.draft_package['body']
    for text in (draft.rationale, draft.draft_package['body']):
        assert all(ref in text for ref in ('CTR-0005', 'STL-00662-002', '21.848', '1.848', '20.000'))
