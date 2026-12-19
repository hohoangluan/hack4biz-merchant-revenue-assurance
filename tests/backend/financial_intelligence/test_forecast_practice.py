"""Forecast oracle: practice_t2_payouts.csv (50 rows), Case Appendix A.

The oracle is the BTC file itself, not the engine: every row must match on both
``contractual_net_vnd`` and ``expected_payout_date``, blanks included.
"""
import csv

from backend.financial_intelligence.forecast import practice_net

from .helpers import PKG, order_state


def _oracle():
    with open(PKG / "practice_set" / "practice_t2_payouts.csv", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def test_practice_set_50_of_50(btc_releases):
    rows = _oracle()
    assert len(rows) == 50
    mismatches = []
    for row in rows:
        _, s = order_state(btc_releases, row["order_id"])
        value = practice_net(s.expected)
        net = "" if value is None else str(value)
        day = "" if s.expected.expected_payout_date is None else s.expected.expected_payout_date.isoformat()
        if (net, day) != (row["contractual_net_vnd"], row["expected_payout_date"]):
            mismatches.append((row["order_id"], row["contractual_net_vnd"], row["expected_payout_date"], net, day,
                               s.expected.reason, s.expected.rail_basis))
    assert mismatches == [], f"{len(mismatches)} practice rows differ: {mismatches}"


def test_blank_net_reasons_are_explicit(btc_releases):
    """A blank contractual net is never silent: either no eligible capture (reason) or rail unverified."""
    for row in _oracle():
        if row["contractual_net_vnd"]:
            continue
        _, s = order_state(btc_releases, row["order_id"])
        e = s.expected
        assert e.reason or e.rail_basis == "domestic_fallback", row["order_id"]
        if e.rail_basis == "domestic_fallback":
            assert e.investigation_net_vnd is not None and e.assumptions
            assert e.expected_payout_date is not None     # date still known, only the rail is not


def test_appendix_a_domestic_net_is_labelled_and_unverified(btc_releases):
    expected = {'ORD-00223': 280966, 'ORD-01267': 1004995, 'ORD-01475': 165043, 'ORD-02156': 83504}
    actual = {}
    for release in btc_releases.values():
        for state in release.orders:
            e = state.expected
            if e.rail_basis == 'domestic_fallback' and e.eligible:
                actual[state.order_id] = e.contractual_net_vnd
                assert e.rail_code == 'CARD_DOM' and e.assumptions
                assert any(f.scope_id == state.order_id and f.verification_status == 'assumed' for f in release.findings)
    assert actual == expected
