"""Order work by customer money, deadline risk, then exposure."""
from datetime import date

from backend.contracts import CaseRef


def priority_rank(case: CaseRef, deadline_risk: bool) -> int:
    return 1 if case.customer_money else 2 if deadline_risk else 3


def priority_key(case: CaseRef, deadline: str | None, deadline_risk: bool) -> tuple:
    return (priority_rank(case, deadline_risk), deadline or ('' if deadline_risk else date.max.isoformat()),
            -(case.amount_at_stake_vnd or 0), case.case_key)
