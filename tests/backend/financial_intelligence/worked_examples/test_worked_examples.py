"""Four literal answers per sample, transcribed from BTC worked_examples.md."""

from datetime import datetime

import pytest

from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.policy_catalog import build_policy

from .builder import BTC, MERCHANT, ORDER, build_package


AS_OF = datetime.fromisoformat("2026-12-02T23:59:59+07:00")
RECEIVED_AT = datetime.fromisoformat("2026-12-03T08:00:00+07:00")
ANSWERS = (
    (1, "NONE", 0, 43_762, 43_762),
    (2, "IN_TRANSIT", 0, 394_835, 0),
    (3, "FEE_NOT_ACCRUED", 0, 325_174, 325_174),
    (4, "FEE_OVERCHARGE", 28_000, 299_342, 271_342),
    (5, "STALE_FEE_SCHEDULE", 0, 134_945, 134_945),
    (6, "SETTLEMENT_LATE", 373_682, 373_682, 0),
    (7, "REFUND_NOT_SYNCED", 0, 234_430, -3_570),
    (8, "COD_NOT_REMITTED", 374_135, 374_135, 0),
    # Pending gateway record: the bank confirms receipt, not an eligible payout forecast.
    (9, "TRANSFER_UNMATCHED", 0, 741_000, 741_000),
    (10, "DUPLICATE_CAPTURE", -122_909, 122_909, 245_818),
    # Partial capture: 83,000 is the full-order comparison, not a scheduled payout.
    (11, "PARTIAL_PAYMENT", 20_000, 83_000, 63_000),
    (12, "PLATFORM_SUBSIDY_MISSING", 0, 304_050, 304_050),
    (13, "COMMISSION_NOT_ACCRUED", 0, 337_510, 337_510),
    # Held money: internal net used to investigate overdue funds, no public payout date.
    (14, "PROVIDER_HOLD", 865_318, 865_318, 0),
    (15, "SHIPPING_OMITTED", 20_000, 257_712, 237_712),
    (16, "CHARGEBACK", 150_000, 49_120, -100_880),
    (17, "CANCEL_NOT_REFUNDED", -189_888, 189_888, 189_888),
    # Failed capture: hypothetical net had the buyer paid, not loss or expected cash.
    (18, "FALSE_PAYMENT_SUCCESS", 102_000, 100_878, 0),
    (19, "CASH_DRAWER_SHORT", 20_000, 605_000, 0),
    (20, "WITHHOLDING_NOT_ACCRUED", 0, 256_088, 256_088),
    (21, "PAYOUT_NETTING", 15_000, 1_275_450, 1_260_450),
)


@pytest.mark.parametrize("sample,code,exposure,net,receipt", ANSWERS,
                         ids=[f"SAMPLE-{row[0]:02}-{row[1]}" for row in ANSWERS])
def test_worked_example(tmp_path, sample, code, exposure, net, receipt):
    if not BTC.is_dir():
        pytest.skip("BTC dataset not present")
    root = build_package(tmp_path / "package", sample)
    package = ingest_package(root, "example-receipt", RECEIVED_AT)
    assert len(package.intake.verified_collections) == 18
    assert set(package.snapshots) == {MERCHANT}
    snapshot = package.snapshots[MERCHANT]
    release = evaluate(EvaluationContext(snapshot, build_policy(snapshot), AS_OF))
    order, = release.orders
    assert order.order_id == ORDER
    assert order.primary_code == code
    assert order.open_exposure_vnd == exposure
    assert order.attributed_receipt_vnd == receipt
    if sample in {9, 11, 14, 18}:
        assert order.expected.contractual_net_vnd is None
        assert order.expected.expected_payout_date is None
        assert order.expected.investigation_net_vnd == net
    else:
        assert order.expected.contractual_net_vnd == net
