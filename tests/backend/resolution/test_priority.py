"""R07: customer money, then responses that are about to lapse, then the rest."""
from datetime import date

from backend.common.calendar import BusinessCalendar
from backend.contracts import CaseRef
from backend.policy_catalog.case_priority import deadline_at_risk, priority_key

TODAY, CALENDAR = date(2026, 12, 2), BusinessCalendar(frozenset())


def case(key, amount, customer=False):
    return CaseRef(case_key=key, merchant_id='MCH-T', release_id='R', finding_keys=[], obligation_ids=[],
                   primary_code='PAYOUT_NETTING', cause_status='supported', money_state='short',
                   amount_at_stake_vnd=amount, customer_money=customer, involves_books=False)


def test_only_unknown_or_near_response_deadlines_jump_the_queue():
    near, far = date(2026, 12, 4), date(2026, 12, 7)
    risk = {day: deadline_at_risk(day, TODAY, CALENDAR, tracked=True) for day in (near, far, None)}
    assert risk == {near: True, far: False, None: True}
    assert not deadline_at_risk(None, TODAY, CALENDAR, tracked=False)
    rows = [(case('FAR', 9_000_000), far), (case('NEAR', 10), near), (case('ASK', 5), None),
            (case('REFUND', 1, customer=True), far), (case('OPEN', 9_900_000), None)]
    ordered = sorted(rows, key=lambda row: priority_key(
        row[0], row[1].isoformat() if row[1] else None, row[0].case_key != 'OPEN' and risk[row[1]]))
    assert [item.case_key for item, _ in ordered] == ['REFUND', 'ASK', 'NEAR', 'FAR', 'OPEN']
