"""Generate and order conditional strategies from observed evidence."""
from dataclasses import asdict, dataclass
from typing import Any, Literal

from .economics import alternatives

Decision = Literal["keep", "change_provider", "add", "drop", "process_change"]
DECISIONS = ("keep", "change_provider", "add", "drop", "process_change")
GOALS = ("continuity", "reconciliation", "lower_fees", "faster_receipts", "broader_acceptance", "simplify")


@dataclass(frozen=True)
class Candidate:
    decision: Decision
    benefit: str
    drawback: str
    condition: str

    def payload(self) -> dict:
        return asdict(self)


def _segment_key(segment: dict) -> tuple:
    metrics = segment["metrics"]
    return (-metrics["sales_revenue_vnd"]["value"], -metrics["order_count"]["value"],
            segment["method"], segment["partner"])


def group_segments(segments: list[dict]) -> dict[str, list[dict]]:
    """Group by order channel, with the largest observed cohort first."""
    groups: dict[str, list[dict]] = {}
    for segment in segments:
        groups.setdefault(segment["channel"], []).append(segment)
    return {channel: sorted(rows, key=_segment_key) for channel, rows in sorted(groups.items())}


def process_segment(segments: list[dict]) -> dict:
    """A recurring cause takes priority over a mixture of unrelated exceptions."""
    return min(segments, key=lambda row: (-row.get('signal', {}).get('events', 0),
                                           -row.get('signal', {}).get('affected', 0), *_segment_key(row)))


def candidates(segments: list[dict], context: dict[str, Any], release_id=None) -> list[Candidate]:
    """Filter owner constraints before ranking; comparisons are advisory only."""
    eligible = {row['decision']: row for row in alternatives(segments, context, release_id) if row['eligible']}
    signal = process_segment(segments).get('signal')
    metrics = segments[0]['metrics']
    count = metrics['order_count']['value']
    issues = metrics['exception_rate']['numerator']
    reason = (f'Có {issues}/{count} đơn cần kiểm tra trong nhóm này. Chưa đủ căn cứ để đổi nhà cung cấp.'
              if issues else f'Chưa phát hiện chênh lệch trong {count} đơn của nhóm này.')
    if segments[0]['method'] == 'CASH':
        keep = Candidate('keep', reason, 'Tiền mặt cần kiểm đếm khi giao ca.',
                         'So số thu trên máy bán hàng với tiền kiểm đếm cuối ca.')
    else:
        keep = Candidate('keep', reason, 'Chưa xác minh chi phí chuyển đổi và khả năng đối soát của phương án khác.',
                         'Đối chiếu phí và ngày tiền về trên cùng nhóm giao dịch trước khi đổi.')
    options: dict[str, Candidate] = {'keep': keep}
    if signal and context.get('allow_process_changes', True) and 'keep' not in context.get('rejected_decisions', []):
        options['process_change'] = Candidate(
            'process_change', f"Cùng một dấu hiệu xuất hiện ở {signal['events']} {signal['event_unit']}. "
            "Chưa có căn cứ để đổi nhà cung cấp.",
            'Kiểm tra thêm có thể kéo dài thời gian chốt sổ.',
            'Chỉ thử trong nhóm giao dịch này khi có đủ chứng từ để đối chiếu từng đơn.')
    if "change_provider" in eligible:
        options["change_provider"] = Candidate(
            "change_provider", eligible["change_provider"]["summary"],
            "Chuyển đổi có thể phát sinh chi phí hoặc giảm khả năng nhận thanh toán và đối chiếu.",
            "Chỉ thử sau khi xác minh báo giá, kỳ chuyển tiền và tính năng trên cùng nhóm giao dịch.")
    if "add" in eligible:
        options["add"] = Candidate("add", eligible["add"]["summary"],
                                   "Thêm phương thức làm tăng công thiết lập và đối chiếu.",
                                   "Xác nhận nhu cầu chưa đáp ứng và dữ liệu đối chiếu cần có trước khi thử.")
    if "drop" in eligible:
        options["drop"] = Candidate("drop", eligible["drop"]["summary"],
                                    "Khách có thể mất một cách thanh toán. Cửa hàng vẫn phải theo dõi các khoản chưa về.",
                                    "Giữ khả năng nhận thanh toán, bảo đảm theo dõi được nghĩa vụ còn lại và đánh giá kết quả thử.")

    goal = context.get("goal")
    preferred = {"reconciliation": "process_change", "lower_fees": "change_provider",
                 "faster_receipts": "change_provider", "broader_acceptance": "add", "simplify": "drop"}.get(goal)
    first = preferred or ("process_change" if goal is None and signal else "keep")
    if eligible and goal not in ('continuity', 'reconciliation'):
        best = max(eligible, key=lambda k: (eligible[k]['net_benefit_vnd'], k == preferred))
        if best != 'keep':
            first = best
    rejected = set(context.get("rejected_decisions", []))
    return [options[key] for key in dict.fromkeys((first, *DECISIONS)) if key in options and key not in rejected]


def owner_questions(method: str) -> list[str]:
    if method == "CASH":
        return ["Cuối mỗi ca, ai đối chiếu tiền đếm thực tế với số ghi trên máy bán hàng?"]
    questions = ["Những phương thức thanh toán nào khách vẫn cần dùng?",
                 "Cửa hàng có thể dành bao nhiêu chi phí và công sức để đổi cách thu?",
                 "Có thể lấy báo giá trọn gói, kỳ chuyển tiền và bảng kê mẫu trên cùng nhóm giao dịch không?"]
    if method == "COD":
        questions.append("Hãng vận chuyển có xuất bảng kê chuyển tiền theo mã vận đơn không?")
    return questions
