"""Generate and order conditional strategies from observed evidence."""
from dataclasses import asdict, dataclass
from typing import Any, Literal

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
    """Focus process advice on the rail with the most observed exceptions."""
    known = [row for row in segments if row["method"] != "unknown"]
    return min(known or segments, key=lambda row: (-row["metrics"]["exception_rate"]["numerator"], *_segment_key(row)))


def candidates(segments: list[dict], context: dict[str, Any]) -> list[Candidate]:
    """Filter owner constraints before ranking; comparisons are advisory only."""
    methods = {row["method"] for row in segments}
    known = methods - {"unknown"}
    focus = process_segment(segments)["method"]
    if focus == "COD":
        change = Candidate("process_change", "Đối chiếu định kỳ khoản hãng chuyển về theo mã vận đơn.",
                           "Cần người rà soát bảng kê nhận thiếu và các dòng bị lệch.",
                           "Xác nhận hãng cung cấp mã vận đơn trên bảng kê chuyển tiền.")
    elif focus in {"VIETQR", "TRANSFER", "QR_GATEWAY"}:
        change = Candidate("process_change", "Dùng mã VietQR theo đơn hoặc tài khoản định danh để đối chiếu.",
                           "Vẫn cần tích hợp và rà soát các giao dịch thiếu mã.",
                           "Kiểm tra sao kê có trả về mã đơn ổn định.")
    else:
        change = Candidate("process_change", "Đối chiếu định kỳ mã đơn, giao dịch thu và dòng quyết toán.",
                           "Nhân viên cần duy trì danh sách kiểm tra và rà soát các dòng chưa khớp.",
                           "Kiểm tra quy trình thu hiện tại có thể cung cấp mã để đối chiếu.")
    options: dict[str, Candidate] = {
        "keep": Candidate("keep", "Giữ cách thanh toán quen thuộc của khách, không tốn công chuyển đổi.",
                          "Phí hiện tại và các khoản khó đối chiếu có thể tiếp tục phát sinh.",
                          "Theo dõi phí thực tế, thời gian tiền về và các khoản lệch trước khi thay đổi."),
    }
    if known and context.get("allow_process_changes", True):
        options["process_change"] = change
    if known - {"CASH"} and context.get("allow_provider_change", False):
        options["change_provider"] = Candidate(
            "change_provider", "So sánh nhà cung cấp tương đương với số liệu thu tiền thực tế.",
            "Chuyển đổi có thể phát sinh chi phí hoặc giảm khả năng nhận thanh toán và đối chiếu.",
            "Chỉ thử sau khi xác minh báo giá, kỳ chuyển tiền và tính năng trên cùng nhóm giao dịch.")
    if known and context.get("allow_new_channel", False):
        options["add"] = Candidate("add", "Thử thêm phương thức thu mà vẫn giữ lựa chọn hiện tại.",
                                   "Thêm phương thức làm tăng công thiết lập và đối chiếu.",
                                   "Xác nhận nhu cầu chưa đáp ứng và dữ liệu đối chiếu cần có trước khi thử.")
    obligations_clear = all(row["metrics"][key]["value"] == 0 for row in segments
                            for key in ("open_shortfall_vnd", "open_excess_vnd"))
    if (obligations_clear and all(not row["exposure_unknown_orders"] for row in segments)
            and len(known) == 1 and "unknown" not in methods and context.get("allow_drop", False)
            and context.get("replacement_confirmed", False)):
        options["drop"] = Candidate("drop", "Cân nhắc ngừng phương thức hiện tại sau khi xác nhận lựa chọn thay thế.",
                                    "Khách có thể mất một cách thanh toán; cửa hàng vẫn phải theo dõi các khoản chưa về.",
                                    "Giữ khả năng nhận thanh toán, bảo đảm theo dõi được nghĩa vụ còn lại và đánh giá kết quả thử.")

    goal = context.get("goal")
    recurring = any(row["metrics"]["exception_rate"]["numerator"] >= 3
                    and (row["metrics"]["exception_rate"]["value"] or 0) >= .10 for row in segments)
    preferred = {"reconciliation": "process_change", "lower_fees": "change_provider",
                 "faster_receipts": "change_provider", "broader_acceptance": "add", "simplify": "drop"}.get(goal)
    first = preferred or ("process_change" if goal is None and recurring else "keep")
    rejected = set(context.get("rejected_decisions", []))
    return [options[key] for key in dict.fromkeys((first, *DECISIONS)) if key in options and key not in rejected]


def owner_questions(method: str) -> list[str]:
    questions = ["Những phương thức thanh toán nào khách vẫn cần dùng?",
                 "Cửa hàng có thể dành bao nhiêu chi phí và công sức để đổi cách thu?",
                 "Có thể lấy báo giá trọn gói, kỳ chuyển tiền và bảng kê mẫu trên cùng nhóm giao dịch không?"]
    if method == "COD":
        questions.append("Hãng vận chuyển có xuất bảng kê chuyển tiền theo mã vận đơn không?")
    return questions
