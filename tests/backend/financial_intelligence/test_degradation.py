"""Capability gating (Input Requirement Matrix): missing coverage never becomes a money conclusion."""
import pytest

from .helpers import PKG, derive_package, evaluate_package

pytestmark = pytest.mark.dataset

ABSENCE_CODES = {"SETTLEMENT_LATE", "COD_NOT_REMITTED", "PROVIDER_HOLD", "FALSE_PAYMENT_SUCCESS"}
MERCHANT = "MCH-018"     # has COD, card, hold and late cases in the sandbox


@pytest.fixture(scope="module")
def baseline():
    return evaluate_package(PKG, merchants={MERCHANT})[MERCHANT]


@pytest.mark.parametrize("dropped", ["data/bank_statement.csv", "data/settlement_lines.csv"])
def test_missing_money_evidence_gives_unknown_not_loss(tmp_path, baseline, dropped):
    pkg = derive_package(tmp_path / "pkg", drop={dropped})
    rel = evaluate_package(pkg, merchants={MERCHANT})[MERCHANT]
    codes = {f.code for f in rel.findings}
    assert not codes & ABSENCE_CODES
    base_absence = {f.scope_id for f in baseline.findings if f.code in ABSENCE_CODES}
    assert base_absence, "baseline must contain absence-based findings for this test to mean anything"
    states = {s.order_id: s for s in rel.orders}
    for oid in base_absence:
        assert states[oid].money_state == "unknown"
        assert states[oid].open_exposure_vnd is None
    assert any(t.kind == "coverage_gap" for t in rel.verification_tasks)
    assert all(s.attributed_receipt_vnd is None for s in rel.orders)
    assert not rel.capabilities["payout_absence"]["available"]
    assert rel.integrity["status"] == "passed"


def test_missing_manifest_means_unknown_completeness(tmp_path):
    pkg = derive_package(tmp_path / "pkg")
    (pkg / "data" / "_manifest.json").unlink()
    rel = evaluate_package(pkg, merchants={MERCHANT})[MERCHANT]
    assert not rel.capabilities["payout_absence"]["available"]
    assert not {f.code for f in rel.findings} & ABSENCE_CODES
    # positive evidence still works: received payouts are still reconciled by component
    assert any(s.money_state == "received" for s in rel.orders)


def test_missing_refunds_blocks_cancel_conclusion(tmp_path):
    pkg = derive_package(tmp_path / "pkg", drop={"data/refunds.csv"})
    rels = evaluate_package(pkg)
    codes = {f.code for rel in rels.values() for f in rel.findings}
    assert "CANCEL_NOT_REFUNDED" not in codes
    assert "ENG_COVERAGE_UNKNOWN" in codes
