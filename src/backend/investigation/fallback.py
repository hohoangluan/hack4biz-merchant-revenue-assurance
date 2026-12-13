"""Deterministic reporting without an available model."""
from __future__ import annotations

from backend.contracts.models import InvestigationReport

from .scope import CaseScope


_STEP_NAMES = {
    'order': 'đơn hàng', 'payment': 'thanh toán', 'settlement': 'đối soát đối tác',
    'bank': 'sao kê ngân hàng', 'books': 'sổ kế toán', 'carrier_collection': 'thu hộ COD',
    'carrier_fee': 'phí vận chuyển', 'carrier_remittance': 'chuyển tiền thu hộ COD',
    'platform_settlement': 'đối soát sàn',
}


def fallback_report(scope: CaseScope, report_id: str, prompt_version: str, cache_key: str,
                    trace: dict, cause_name: str | None, playbook: dict) -> InvestigationReport:
    """Describe engine observations and scoped gaps without deciding a cause."""
    case = scope.case
    party = scope.responsible_party or playbook.get('responsible_party')
    if case.money_state == 'in_transit':
        summary = 'Tiền đang về trong hạn; không ghi nhận là thất thoát.'
    elif case.money_state == 'books_only':
        summary = 'Đây là chênh lệch sổ sách, không phải tiền chưa nhận.'
    elif case.cause_status == 'verified':
        summary = 'Kết quả đối soát theo chứng từ hiện có được giữ nguyên. AI không có thêm phát hiện.'
    else:
        summary = 'Kết quả đối soát giữ nguyên; cần đối chiếu chứng từ trước khi kết luận thêm.'
    if cause_name and case.money_state != 'in_transit':
        label = 'Kết quả đối soát' if case.cause_status == 'verified' else 'Dấu hiệu sơ bộ'
        summary = f'{label}: {cause_name}. {summary}'
    basis = f'Mã đối soát: {case.primary_code}.'
    if case.first_divergence_step:
        step = _STEP_NAMES.get(case.first_divergence_step, case.first_divergence_step)
        basis += f' Vị trí lệch đầu tiên: {step}; vị trí lệch không tự xác lập nguyên nhân.'
    if case.cause_status != 'verified':
        basis += ' Nguyên nhân chưa được xác minh đầy đủ.'
        checklist = playbook.get('evidence_checklist', [])
        if checklist and case.money_state != 'in_transit':
            basis += f' Mục đối chiếu theo playbook (không mặc định là thiếu): {", ".join(checklist)}.'
    missing = [{'what': what, 'holder': party or 'accountant'} for what in sorted({
        gap for task in scope.tasks for gap in task.gaps
    })]
    return InvestigationReport(
        report_id=report_id, case_key=case.case_key, merchant_id=case.merchant_id,
        release_id=case.release_id, cause_codes=scope.codes, cause_status=case.cause_status,
        ai_assessment='insufficient', explanation={'accountant': f'{summary} {basis}', 'owner': summary},
        claims=[], rejected_claims=[], missing_data=missing, amount_at_stake_vnd=case.amount_at_stake_vnd,
        responsible_party=party, knowledge_used=[], similar_cases=[], questions_for_accountant=[],
        proposed_hypotheses=[], source='fallback', model=None, prompt_version=prompt_version,
        cache_key=cache_key, trace=trace,
    )
