"""Render a simulated package from verified evidence slots."""
from collections.abc import Iterable

from backend.agents.pii import mask_pii
from backend.common.canonical import digest

from .actions import Disposition, Option
from .context import RecoveryContext


def render(context: RecoveryContext, option: Option, known_pii: Iterable[str]) -> dict[str, str] | None:
    action = option.action
    if action.kind in Disposition:
        return None
    subject = {'claim': 'Đề nghị đối soát khoản tiền chưa về', 'refund': 'Xác minh khoản cần hoàn cho KH-••••',
               'book_correction': 'Đề nghị kiểm tra bút toán cần điều chỉnh',
               'chargeback_response': 'Đề nghị kiểm tra chứng từ tranh chấp',
               'request_data': 'Đề nghị bổ sung chứng từ'}[action.kind]
    basis = {'net': 'sau khấu trừ', 'gross': 'trước khấu trừ', 'none': ''}[action.basis]
    amount = f'Số tiền cần đối chiếu: {option.amount_vnd:,} VND ({basis}).' if basis else ''
    identifiers = '; '.join(f'{field}: {value}' for field, value in option.identifiers)
    body = '\n'.join(item for item in [subject, f'Mã hồ sơ: {context.ref.case_key}.', amount, identifiers,
                     f'Bên phụ trách: {option.responsible_party}.' if option.responsible_party else '',
                     f'Chứng từ tham chiếu: {", ".join(option.evidence_refs)}.' if option.evidence_refs else '',
                     'Kính đề nghị đối chiếu chứng từ và phản hồi bước tiếp theo. Đây là bản nháp, chưa được gửi.'] if item)
    return mask_pii(dict(subject=subject, recipient=option.responsible_party or 'merchant_finance',
                         channel=option.contact or 'Chưa có kênh liên hệ trong dữ liệu thử nghiệm', body=body),
                    known_values=known_pii)


def scopes(context: RecoveryContext, option: Option) -> tuple[list[str], str]:
    subjects = sorted(item.obligation_id for item in option.obligations) or [context.ref.case_key]
    return subjects, digest([context.ref.merchant_id, option.action.family, option.responsible_party, subjects])
