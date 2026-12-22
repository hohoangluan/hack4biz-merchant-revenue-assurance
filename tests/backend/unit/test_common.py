from datetime import date, datetime

import pytest

from backend.common.calendar import BusinessCalendar
from backend.common.money import bps_fee
from backend.data_integration.normalization import FieldError, parse_value
from backend.data_integration.profiles import DATE, INSTANT, STR, VND


@pytest.mark.parametrize(("amount", "bps", "fee"), [(0, 5000, 0), (4999, 1, 0), (5000, 1, 1), (15000, 1, 2)])
def test_fee_rounds_half_up(amount, bps, fee):
    assert bps_fee(amount, bps) == fee


@pytest.mark.parametrize(("amount", "bps"), [(-1, 1), (1, -1)])
def test_fee_rejects_negative_inputs(amount, bps):
    with pytest.raises(ValueError):
        bps_fee(amount, bps)


def test_business_calendar():
    holiday = date(2026, 9, 2)
    calendar = BusinessCalendar(frozenset({holiday}))
    tuesday, thursday, friday, saturday, monday = (date(2026, 9, day) for day in (1, 3, 4, 5, 7))
    assert not calendar.is_business_day(holiday)
    assert not calendar.is_business_day(saturday)
    assert not calendar.is_business_day(date(2026, 9, 6))
    assert calendar.base_day(datetime.fromisoformat("2026-09-01T16:59:59+07:00"), 17) == tuesday
    assert calendar.base_day(datetime.fromisoformat("2026-09-01T17:00:00+07:00"), 17) == thursday
    assert calendar.base_day(datetime.fromisoformat("2026-09-01T23:59:59+07:00"), 24) == tuesday
    assert calendar.base_day(datetime.fromisoformat("2026-09-02T10:00:00+07:00"), 24) == thursday
    assert calendar.base_day(datetime.fromisoformat("2026-09-05T10:00:00+07:00"), 24) == monday
    assert calendar.add_business_days(tuesday, 0) == tuesday
    assert calendar.add_business_days(tuesday, 2) == friday
    assert calendar.add_business_days(tuesday, 3) == monday
    assert calendar.business_days_between(tuesday, monday) == 3
    assert calendar.business_days_between(monday, tuesday) == -3


@pytest.mark.parametrize(("raw", "kind", "expected"), [("", VND, None), ("", STR, None), ("0", VND, 0),
                                                        ("-30", VND, -30), ("00012", STR, "00012")])
def test_parse_values(raw, kind, expected):
    result = parse_value(raw, kind)
    assert result == expected and type(result) is type(expected)


def test_an_instant_is_dated_on_the_shop_clock():
    # 17:30 UTC on 31 August is already 1 September in Vietnam, the first day of a new contract version.
    parsed = parse_value("2026-08-31T17:30:00+00:00", INSTANT)
    assert parsed.isoformat() == "2026-09-01T00:30:00+07:00"
    assert parse_value("2026-09-01T00:30:00+07:00", INSTANT).isoformat() == parsed.isoformat()


@pytest.mark.parametrize(("raw", "kind", "code"), [("2026-09-02T10:30:00", INSTANT, "INSTANT_WITHOUT_OFFSET"),
                                                    ("2026-02-30", DATE, "TYPE_NOT_DATE")])
def test_reject_invalid_dates_and_instants(raw, kind, code):
    with pytest.raises(FieldError) as exc:
        parse_value(raw, kind)
    assert exc.value.code == code
