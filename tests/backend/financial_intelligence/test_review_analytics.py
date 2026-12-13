from datetime import date
from types import SimpleNamespace

from backend.contracts.trace import _sum
from backend.common.calendar import BusinessCalendar
from backend.financial_intelligence.analytics import _capture_rail, _full_receipt_day
from backend.financial_intelligence.forecast import first_overdue_date


def test_partial_payout_and_late_offset_do_not_mark_full_coverage():
    first, second, third = date(2026, 12, 2), date(2026, 12, 4), date(2026, 12, 5)
    assert _full_receipt_day({first: 1}, 100) is None
    assert _full_receipt_day({first: 1, second: 99}, 100) == second
    assert _full_receipt_day({first: 1, second: 99, third: -5}, 100) is None


def test_mixed_rail_assignment_ignores_record_identifiers_and_row_order():
    def capture(key, method):
        return SimpleNamespace(key=key, get={'provider_code': 'gateway', 'method_code': method}.get)

    assert _capture_rail([capture('a', 'CARD'), capture('b', 'VIETQR')]) == (None, None)
    assert _capture_rail([capture('a2', 'VIETQR'), capture('b2', 'CARD')]) == (None, None)


def test_trace_sum_does_not_treat_unknown_as_zero():
    known = SimpleNamespace(get={'amount_vnd': 100}.get)
    unknown = SimpleNamespace(get=dict().get)
    zero = SimpleNamespace(get={'amount_vnd': 0}.get)
    assert _sum([known, unknown]) is None
    assert _sum([zero]) == 0
    assert _sum([]) is None


def test_grace_uses_business_days_but_expiry_uses_next_calendar_day():
    holiday = date(2026, 9, 2)
    calendar = BusinessCalendar(frozenset({holiday}))
    assert calendar.add_business_days(date(2026, 9, 1), 1) == date(2026, 9, 3)
    assert first_overdue_date(date(2026, 9, 1)) == holiday
    assert first_overdue_date(date(2026, 12, 4)) == date(2026, 12, 5)
