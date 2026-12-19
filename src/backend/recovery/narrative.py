"""Review advisory text without changing the validated recovery option."""
from dataclasses import replace

from backend.agents.pii import mask_pii
from backend.agents.runner import AgentResult
from backend.governance.validation import NarrativeReview, grounded_facts, text_facts

from .actions import Disposition, Option
from .advisory import review_sections
from .checks import RATIONALES, reasons_for
from .context import RecoveryContext
from .draft import render, verification_message

def reviewed(context: RecoveryContext, option: Option, by_id: dict[str, Option], result: AgentResult,
             input_context: dict, known_pii: tuple[str, ...]) -> AgentResult:
    safe = mask_pii(input_context, known_values=known_pii, authored='guard')
    numbers, dates = grounded_facts(safe['case'], safe['as_of'], safe['trace'], safe['options'],
                                    safe['investigation'].get('claims', []))
    review = NarrativeReview(numbers, dates, context.ref.money_state == 'in_transit',
                             context.ref.money_state == 'received',
                             result.trace['stop_reason'] if result.source == 'fallback' else None,
                             penalty_review=context.ref.primary_code == 'PAYOUT_NETTING' or
                             option.action.code == 'dispute_penalty')
    payload = dict(result.payload)
    # A verified contradiction limits all generated text, including optional
    # advice and the shared letter used for grouped proposals.
    hold = option.policy_instruction if option.action.kind == 'request_data' else None
    if message := hold or verification_message(option.preconditions):
        reason = message
        if hold:
            reason += ' Chỉ xác minh chứng từ, chưa yêu cầu hoàn tiền.'
        if option.deadline:
            reason += f' Hạn phản hồi theo phụ lục là {option.deadline:%d/%m/%Y}.'
        if not hold and 'check_late_exception' in option.preconditions:
            reason += ' Đã qua hạn tại ngày chốt. Cần xác nhận ngoại lệ tiếp nhận.'
        for field in ('rationale_vi', 'draft_message_vi', 'checklist_additions_vi', 'rejected_vi'):
            review.record(field, 'evidence_hold')
        payload.update(draft_package=render(context, option, known_pii), rationale_vi=reason,
                       checklist_additions_vi=[], rejected_vi=[], advisory_sections=[],
                       valid_actions=[option.action.code])
        return replace(result, payload=payload, trace={**result.trace, 'narrative': review.trace,
                                                      'advisory_sections': [{'reason': 'evidence_hold'}]})
    reason = RATIONALES[reasons_for(option)[0]]
    if option.policy_instruction:
        reason = option.policy_instruction
    if option.action.kind == 'refund' and len(context.orders) == 1 and context.orders[0].refund_balance:
        balance = context.orders[0].refund_balance
        money = lambda amount: f'{amount:,}'.replace(',', '.') + ' đ'
        reason = (f"Cần trả khách {money(balance['original_vnd'])}, đã hoàn {money(balance['settled_vnd'])}, "
                  f"đang chờ {money(balance['pending_vnd'])}. Kiểm tra lần thu gốc và trạng thái hoàn mới nhất "
                  f"trước khi trình duyệt phần còn lại {money(option.amount_vnd)}.")
    payload['rationale_vi'] = review.text('rationale_vi', payload.get('rationale_vi'), reason, 700)
    rows = payload.get('rejected_vi')
    alternatives = {key: [row.get('reason_vi') for row in rows if isinstance(row, dict)
                          and row.get('option_id') == key] for key in by_id} if isinstance(rows, list) else {}
    payload['rejected_vi'] = [dict(option_id=key, action_code=other.action.code, counterparty=other.responsible_party,
                                  reason_vi=review.text(f'rejected_vi.{key}', reasons[0] if len(reasons) == 1 else None,
                                                        _alternative(option, other), 400))
                              for key, other in by_id.items() if other != option
                              for reasons in [alternatives.get(key, [])]]
    if not payload['rejected_vi']:
        review.record('rejected_vi', 'no_other_eligible_option')
    draft = render(context, option, known_pii)
    if option.action.kind in Disposition:
        payload['checklist_additions_vi'] = []
        review.record('checklist_additions_vi', 'not_applicable')
        review.record('draft_message_vi', 'not_applicable')
    else:
        additions = [f"Xác minh mục {row['field']} trên chứng từ {row['ref']}." for row in safe['investigation_gaps'][:5]]
        if option.policy_instruction:
            additions = [option.policy_instruction]
        additions = additions or ['Đối chiếu mã hồ sơ và chứng từ với bên phụ trách trước khi trình duyệt.']
        payload['checklist_additions_vi'] = review.items('checklist_additions_vi', payload.get('checklist_additions_vi'),
                                                        additions, 5, 300)
        message = payload.get('draft_message_vi')
        references = [value for _, value in option.identifiers if value != context.ref.case_key] or option.evidence_refs
        complete = (isinstance(message, str) and context.ref.case_key in message
                    and (not references or any(ref in message for ref in references))
                    and (option.action.basis == 'none' or option.amount_vnd in text_facts(message)[0]))
        issue = None if complete else 'missing_case_reference_or_amount'
        if complete and option.action.code == 'dispute_penalty':
            wording = message.casefold()
            if (not any(term in wording for term in ('căn cứ', 'điều khoản', 'mốc tính phạt'))
                    or ('review_deadline_unknown' in option.preconditions and not any(
                        term in wording for term in ('hạn khiếu nại', 'hạn phản hồi', 'hạn tra soát', 'hạn tiếp nhận')))
                    or ('hoàn' in wording and 'nếu' not in wording)):
                issue = 'missing_penalty_basis_or_condition'
        draft['body'] = review.text('draft_message_vi', message, draft['body'], 1200, extra_issue=issue)
    sections, checks = review_sections(payload.get('advisory_sections'), safe, option, review)
    payload.update(draft_package=draft, valid_actions=[other.action.code for other in by_id.values()],
                   advisory_sections=sections)
    return replace(result, payload=payload, trace={**result.trace, 'narrative': review.trace,
                                                  'advisory_sections': checks})

def _alternative(selected: Option, other: Option) -> str:
    if other.action.kind == 'no_action':
        return 'Không xử lý sẽ bỏ qua bước kiểm tra hoặc chuẩn bị hồ sơ đang được đề xuất.'
    if selected.action.kind == 'refund':
        return 'Phương án này không giải quyết trước khoản thu thừa của khách.'
    if selected.action.kind == 'wait_and_recheck':
        return 'Phương án này sẽ xử lý sớm hơn mốc kiểm tra lại đang được đề xuất.'
    if other.action.kind == 'wait_and_recheck':
        return 'Chờ kiểm tra lại sẽ lùi bước xác minh với bên phụ trách.'
    return 'Phương án này cần xem xét riêng nghĩa vụ và chứng từ tương ứng.'
