"""A bounded internal follow-up for future payments, outside the current claim and its evidence."""
from dataclasses import replace
import re
import unicodedata

from backend.policy_agent.service import payment_service_reference


VERSION = 'prevention.v1'
_QUESTIONS = {
    'match_order': 'Xin bảng kê mẫu để kiểm tra có thể ghép từng lần thu với mã đơn hay không.',
    'duplicate': 'Hỏi cách phân biệt hai lần thu cùng số tiền và truy vết lần đảo hoặc hoàn của từng giao dịch.',
    'settlement': 'Hỏi cách đối chiếu mã lô với từng đơn và xác minh lịch chuyển tiền trước khi thử.',
    'shipping': 'Xin bảng kê mẫu để kiểm tra cách tách tiền hàng và phí giao hàng theo từng đơn.',
    'fees': 'Xin báo giá đúng loại giao dịch và kiểm tra cách thể hiện từng khoản phí trên bảng kê mẫu.',
    'refund': 'Hỏi cách ghép mã hoàn với lần thu gốc và kiểm tra trạng thái chờ xử lý.',
}
_CHECKS = {
    'DUPLICATE_CAPTURE': 'duplicate', 'CANCEL_NOT_REFUNDED': 'refund', 'REFUND_NOT_SYNCED': 'refund',
    'FEE_OVERCHARGE': 'fees', 'SHIPPING_OMITTED': 'shipping', 'SETTLEMENT_LATE': 'settlement',
    'PROVIDER_HOLD': 'settlement', 'ORDER_MAPPING_ERROR': 'match_order', 'PARTIAL_PAYMENT': 'match_order',
    'TRANSFER_UNMATCHED': 'match_order', 'FALSE_PAYMENT_SUCCESS': 'match_order',
}


def reference(ctx, release, context, binding, records, dataset):
    code = context.ref.primary_code
    if (code not in _CHECKS or len(context.orders) != 1 or context.orders[0].order_id != context.ref.case_key
            or binding.get('human_review')):
        return None
    item = payment_service_reference(ctx, release, context.orders[0], binding, records, dataset=dataset)
    if not item:
        return None
    return dict(item, scope='future_payments_only', allowed_checks=[_CHECKS[code]])


def prompt_for(prompt):
    return replace(prompt, system=prompt.system + f"""
## Internal follow-up {VERSION}
After deciding this case solely from the actual documents and approved options, read vpbank_prevention.
It describes a public VPBank service analogue for future payments only. It may postdate the transaction.
Select one useful question ID from its allowed_checks for prevention_check, or omit this optional field.
Do not write the question. Never cite this reference as case evidence, a counterparty or contract.
No fees, timing, eligibility, export support, savings or exact payment-flow compatibility are established.
Do not mention the reference, bank, product or a switch in any other field, including partner correspondence.
""")


def selected_reference(item, check):
    if not isinstance(check, str) or check not in item['allowed_checks']:
        return None
    question = _QUESTIONS[check]
    if 'same_payment_flow' in item['unknowns']:
        question = 'Xác minh trước khả năng hỗ trợ đúng phương thức khách đang dùng. ' + question
    return {**{k: v for k, v in item.items() if k != 'allowed_checks'}, 'check': check, 'question_vi': question}


def wording_issue(text):
    """Do not let a reference leak into a draft, rationale, checklist or advice, including on cache hits."""
    plain = unicodedata.normalize('NFKD', text.casefold().replace('đ', 'd'))
    compact = re.sub('[^a-z]', '', plain)
    if any(word in compact for word in ('vpbank', 'vietnamthinhvuong', 'merchantqr', 'ecompay',
                                        'smartpos', 'softpos', 'preventioncheck', 'vpbankprevention',
                                        'chuyennhacungcap', 'doinhacungcap', 'chuyencongthanhtoan')):
        return 'prevention_only'
    return None
