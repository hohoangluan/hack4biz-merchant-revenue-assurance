"""Determine eligibility without selecting a strategy for the agent."""
from dataclasses import dataclass
from typing import Any, Literal

from .economics import alternatives

Decision = Literal["keep", "change_provider", "add", "drop", "process_change"]
DECISIONS = ("keep", "change_provider", "add", "drop", "process_change")
GOALS = ("continuity", "reconciliation", "lower_fees", "faster_receipts", "broader_acceptance", "simplify")


@dataclass(frozen=True)
class Candidate:
    decision: Decision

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
    """Stable allowed IDs only. No suggested decision, benefit, action, or sample copy."""
    allowed = {row['decision'] for row in alternatives(segments, context, release_id) if row['eligible']}
    if process_segment(segments).get('signal') and context.get('allow_process_changes', True) and 'keep' in allowed:
        allowed.add('process_change')
    return [Candidate(k) for k in DECISIONS if k in allowed and k not in context.get('rejected_decisions', ())]
