"""Mandatory demo situations of the Case §7.2, checked against hand-derived values.

ORD-00047  COD 436,000; carrier fee 150 bps + 11,000 = 17,540; net 418,460; order 2026-09-02,
           SLA 7 BD (2026-09-02 holiday) -> expected 2026-09-14, grace -> 2026-09-15 < 2026-12-02.
ORD-00373  two successful captures of 931,000; extra capture net received 922,807 (931,000 - 8,193).
ORD-02186  COD 134,000 - 13,010 = 120,990; Saturday order -> base Mon 2026-11-23, +7 BD = 2026-12-02,
           grace -> 2026-12-03 >= as_of: in transit; becomes overdue on 2026-12-04 (recheck date).
"""
from datetime import date

from backend.financial_intelligence.model import Dim

from .helpers import findings_of, order_state


def test_ord_00047_cod_not_remitted(btc_releases):
    rel, s = order_state(btc_releases, "ORD-00047")
    assert s.primary_code == "COD_NOT_REMITTED"
    assert s.open_exposure_vnd == 418_460
    assert s.expected.expected_payout_date == date(2026, 9, 14)
    assert s.expected.due_with_grace == date(2026, 9, 15)
    assert s.money_state == "short"
    obl = [o for o in rel.obligations if any(k.endswith("COD_NOT_REMITTED") for k in o.finding_keys)
           and "ORD-00047" in o.finding_keys[0]]
    assert len(obl) == 1 and obl[0].kind == "collect_from_partner" and obl[0].amount_vnd == 418_460
    assert obl[0].counterparty in {"GHN", "GHTK", "JNT"} and not obl[0].customer_money


def test_ord_00373_duplicate_capture_customer_money(btc_releases):
    rel, s = order_state(btc_releases, "ORD-00373")
    assert s.primary_code == "DUPLICATE_CAPTURE"
    assert s.open_exposure_vnd == -922_807
    assert s.customer_refund_gross_vnd == 931_000
    assert s.money_state == "excess"
    f = next(f for f in findings_of(rel, "ORD-00373") if f.code == "DUPLICATE_CAPTURE")
    dims = {i.dimension: i.amount_vnd for i in rel.impact_items if i.impact_key.startswith(f.finding_key)}
    assert dims == {Dim.EXCESS: 922_807, Dim.CUSTOMER_REFUND: 931_000}
    obl = [o for o in rel.obligations if f.finding_key in o.finding_keys]
    assert len(obl) == 1 and obl[0].kind == "refund_customer" and obl[0].customer_money
    assert obl[0].amount_vnd == 931_000


def test_ord_02186_in_transit_no_chase(btc_releases):
    rel, s = order_state(btc_releases, "ORD-02186")
    assert s.primary_code == "IN_TRANSIT"
    assert s.open_exposure_vnd == 0
    assert s.transit_vnd == 120_990
    assert s.expected.expected_payout_date == date(2026, 12, 2)
    assert s.expected.due_with_grace == date(2026, 12, 3)
    assert s.recheck_on == date(2026, 12, 4)
    assert s.money_state == "in_transit"
    kinds = {o.kind for o in rel.obligations if any("ORD-02186" in k for k in o.finding_keys)}
    assert kinds == {"watch"}
