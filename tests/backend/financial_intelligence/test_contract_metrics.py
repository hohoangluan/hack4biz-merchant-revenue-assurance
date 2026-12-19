from datetime import date, timedelta

from backend.common.calendar import BusinessCalendar
from backend.financial_intelligence.owner_metrics import channel_summary


def test_due_date_and_open_payouts_across_all_channels(btc_releases):
    rows = {(mid, row['channel']): row for mid, release in btc_releases.items()
            for row in channel_summary(release)['channels']}
    assert len(rows) == 99
    for key, expected in {
        ('MCH-018', 'POS'): (14, 17, 0, 0),
        ('MCH-018', 'WEB'): (23, 30, 5, 1567890),
        ('MCH-011', 'WEB'): (22, 24, 1, 1723585),
        ('MCH-011', 'SHOPEE'): (8, 10, 1, 15000),
        ('MCH-011', 'TIKTOK'): (19, 19, 0, 0),
    }.items():
        row = rows[key]
        assert (row['on_time_count'], row['on_time_samples']) == expected[:2]
        assert (row['ageing'][2]['count'], row['ageing'][2]['amount_vnd']) == expected[2:]
    for row in rows.values():
        assert row['on_time'] == dict(numerator=row['on_time_count'], denominator=row['on_time_samples'],
                                      basis=row['on_time']['basis'])
        assert row['on_time']['basis']
        assert [a['band'] for a in row['ageing']] == ['0-5', '6-20', '>20']
        assert all(a['unit'] == 'business_days_after_grace' for a in row['ageing'])
    assert [sum(r['on_time'][k] for r in rows.values()) for k in ('numerator', 'denominator')] == [1741, 1965]
    assert [sum(r['ageing'][i]['amount_vnd'] for r in rows.values()) for i in range(3)] == [20000, 3630047, 26867638]
    assert sum(a['count'] for r in rows.values() for a in r['ageing']) == 95
    assert sum(r['fee_base_vnd'] for r in rows.values()) == 1237351000
    assert sum(r['fee_vnd'] for r in rows.values()) == 16571795


def test_ageing_starts_strictly_after_grace():
    from backend.financial_intelligence.analytics import _age_band
    cal = BusinessCalendar(frozenset({date(2026, 9, 2)}))
    grace = date(2026, 8, 28)
    assert _age_band(cal, None, grace) == _age_band(cal, grace, grace) == 'unknown'
    assert _age_band(cal, grace, grace + timedelta(days=1)) == '0-5'
    assert [_age_band(cal, grace, cal.add_business_days(grace, n)) for n in (5, 6, 20, 21)] == [
        '0-5', '6-20', '6-20', '>20']
