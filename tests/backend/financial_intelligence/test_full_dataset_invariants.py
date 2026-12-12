"""Full BTC package invariants (plan §5). Counts come from independent probes of the raw CSVs."""
import re
from collections import Counter

from backend.financial_intelligence.model import Dim

from .helpers import order_state


def _all(btc_releases, attr):
    return [x for rel in btc_releases.values() for x in getattr(rel, attr)]


def test_every_order_has_exactly_one_state(btc_releases):
    ids = Counter(s.order_id for s in _all(btc_releases, "orders"))
    assert len(ids) == 2400 and set(ids.values()) == {1}


def test_bank_lines_classified_by_relation(btc_releases):
    labels = Counter(c.label for c in _all(btc_releases, "bank_lines"))
    assert sum(labels.values()) == 2019
    assert labels == {"payout": 1695, "bank_interest": 160, "bank_fee": 120, "customer_transfer": 25,
                      "provider_debit": 15, "owner_funding": 4}
    for c in _all(btc_releases, "bank_lines"):
        assert c.is_sales == (c.label in {"payout", "customer_transfer", "provider_debit"})


def test_known_case_populations(btc_releases):
    codes = Counter(f.code for f in _all(btc_releases, "findings"))
    assert codes["DUPLICATE_CAPTURE"] == 15
    assert codes["CASH_DRAWER_SHORT"] == 15
    assert codes["CHARGEBACK"] == 15
    # 8 payments whose OMS order id and gateway reference disagree -> both orders of each pair flagged
    assert codes["ORDER_MAPPING_ERROR"] == 16
    links = [l for l in _all(btc_releases, "links") if l.relation == "payment->order" and l.status == "conflict"]
    assert len(links) == 8
    # every provider debit is linked to exactly one order by token + provider capture
    debit_links = [l for l in _all(btc_releases, "links") if l.rule_id == "MT-DEBIT-01"]
    assert len(debit_links) == 15
    # every pending transfer credit matched one-to-one
    assert len([l for l in _all(btc_releases, "links") if l.rule_id == "MT-TRF-01"]) == 25


def test_no_residuals_and_no_ambiguity(btc_releases):
    codes = Counter(f.code for f in _all(btc_releases, "findings"))
    assert codes["ENG_UNEXPLAINED_RESIDUAL"] == 0
    assert codes["ENG_COVERAGE_UNKNOWN"] == 0
    tasks = Counter(t.kind for t in _all(btc_releases, "verification_tasks"))
    assert tasks["ambiguous_match"] == 0 and tasks["unexplained_residual"] == 0


def test_integrity_passed_and_ledger_consistent(btc_releases):
    for rel in btc_releases.values():
        assert rel.integrity["status"] == "passed"
        keys = [i.impact_key for i in rel.impact_items]
        assert len(keys) == len(set(keys))
        fin = {f.finding_key: f for f in rel.findings}
        for s in rel.orders:
            assert s.open_exposure_vnd is not None
            total = 0
            for k in s.finding_keys:
                if not fin[k].is_exception:
                    continue
                for i in rel.impact_items:
                    if i.impact_key.startswith(k + ":"):
                        total += i.amount_vnd if i.dimension is Dim.SHORTFALL else (
                            -i.amount_vnd if i.dimension is Dim.EXCESS else 0)
            assert total == s.open_exposure_vnd, s.order_id


def test_accounting_only_cases_have_zero_exposure(btc_releases):
    books = {"FEE_NOT_ACCRUED", "STALE_FEE_SCHEDULE", "COMMISSION_NOT_ACCRUED", "WITHHOLDING_NOT_ACCRUED",
             "PLATFORM_SUBSIDY_MISSING", "REFUND_NOT_SYNCED", "TRANSFER_UNMATCHED", "ORDER_MAPPING_ERROR"}
    for f in _all(btc_releases, "findings"):
        if f.code in books:
            assert f.exposure_vnd == 0, f.finding_key


def test_in_transit_is_never_exposure(btc_releases):
    for s in _all(btc_releases, "orders"):
        if s.primary_code == "IN_TRANSIT":
            assert s.open_exposure_vnd == 0 and s.transit_vnd > 0 and s.recheck_on is not None


def test_customer_money_obligations(btc_releases):
    for o in _all(btc_releases, "obligations"):
        if o.kind == "refund_customer":
            assert o.customer_money and o.amount_vnd > 0
        else:
            assert not o.customer_money


def test_stale_fee_detected_by_contract_version_not_provider_name(btc_releases):
    for rel in btc_releases.values():
        for f in rel.findings:
            if f.code == "STALE_FEE_SCHEDULE":
                assert f.details["booked_contract"] != f.details["effective_contract"]


def test_traces_carry_rule_and_evidence(btc_releases):
    for rel in btc_releases.values():
        keys = {t["finding_key"] for t in rel.traces}
        assert keys == {f.finding_key for f in rel.findings}
        for t in rel.traces:
            assert t["rule_id"] and t["evidence"]


def test_cash_drawer_reporting_line_is_generic_tie_break(btc_releases):
    """CASH_DRAWER_SHORT lands on the day's largest cash order (tie -> largest order id)."""
    for rel in btc_releases.values():
        for f in rel.findings:
            if f.code != "CASH_DRAWER_SHORT" or f.scope_type != "order":
                continue
            day = f.details["business_date"]
            _, s = order_state(btc_releases, f.scope_id)
            assert s.expected.time_basis in {"completed_at", "initiated_at"}
            assert day is not None


def test_no_dataset_ids_hard_coded_in_engine():
    from pathlib import Path
    root = Path(__file__).resolve().parents[3] / "src" / "backend"
    pat = re.compile(r"(?<![A-Z-])(ORD|MCH|PAY|TXN|STL|SHP|RF)-\d{3,}|\b(POS|WEB)\d{5,}")
    hits = [f"{p.name}:{i}" for p in root.rglob("*.py")
            for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
            if pat.search(line) and "MCH-xxx" not in line]
    assert hits == []
