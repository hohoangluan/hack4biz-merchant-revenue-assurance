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
        change = Candidate("process_change", "Match carrier remittances to shipment references on a regular schedule.",
                           "Someone must review incomplete remittance files and exceptions.",
                           "Confirm that the carrier provides shipment-level remittance references.")
    elif focus in {"VIETQR", "TRANSFER", "QR_GATEWAY"}:
        change = Candidate("process_change", "Use an order-specific VietQR reference or virtual account for matching.",
                           "Integration and reference exceptions still need review.",
                           "Verify the service returns a stable order reference on the merchant statement.")
    else:
        change = Candidate("process_change", "Match order, collection and settlement references on a regular schedule.",
                           "Staff must maintain the checklist and review unmatched items.",
                           "Verify that the existing checkout or cash process can produce usable references.")
    options: dict[str, Candidate] = {
        "keep": Candidate("keep", "Preserve customer acceptance and avoid migration work.",
                          "Existing fees and matching gaps may continue.",
                          "Monitor the observed fee, receipt timing and exceptions before changing the setup."),
    }
    if known and context.get("allow_process_changes", True):
        options["process_change"] = change
    if known - {"CASH"} and context.get("allow_provider_change", False):
        options["change_provider"] = Candidate(
            "change_provider", "Compare a like-for-like provider against the observed collection baseline.",
            "Migration can add setup costs or reduce acceptance and reconciliation coverage.",
            "Pilot only after verifying the quote, settlement terms and feature parity on the same cohort.")
    if known and context.get("allow_new_channel", False):
        options["add"] = Candidate("add", "Pilot an additional collection rail without removing existing choices.",
                                   "Extra rails increase onboarding and reconciliation effort.",
                                   "Confirm unmet customer demand and required reconciliation data before piloting.")
    obligations_clear = all(row["metrics"][key]["value"] == 0 for row in segments
                            for key in ("open_shortfall_vnd", "open_excess_vnd"))
    if (obligations_clear and all(not row["exposure_unknown_orders"] for row in segments)
            and len(known) == 1 and "unknown" not in methods and context.get("allow_drop", False)
            and context.get("replacement_confirmed", False)):
        options["drop"] = Candidate("drop", "Consider retiring the rail after confirming a suitable replacement.",
                                    "Customers could lose a way to pay and outstanding payouts still need tracking.",
                                    "Preserve acceptance, confirm that obligations remain trackable and review a pilot.")

    goal = context.get("goal")
    recurring = any(row["metrics"]["exception_rate"]["numerator"] >= 3
                    and (row["metrics"]["exception_rate"]["value"] or 0) >= .10 for row in segments)
    preferred = {"reconciliation": "process_change", "lower_fees": "change_provider",
                 "faster_receipts": "change_provider", "broader_acceptance": "add", "simplify": "drop"}.get(goal)
    first = preferred or ("process_change" if goal is None and recurring else "keep")
    rejected = set(context.get("rejected_decisions", []))
    return [options[key] for key in dict.fromkeys((first, *DECISIONS)) if key in options and key not in rejected]


def owner_questions(method: str) -> list[str]:
    questions = ["Which payment methods must stay available to customers?",
                 "What is your acceptable cost and effort to change the collection setup?",
                 "Can you share a comparable quote, settlement terms and a sample reconciliation export?"]
    if method == "COD":
        questions.append("Can the carrier export remittances with shipment references?")
    return questions
