import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pytest

from backend.data_integration.models import CoverageStatus, Severity
from backend.data_integration.service import ingest_package


@pytest.mark.dataset
def test_btc_ingest():
    root = (Path(__file__).resolve().parents[3] / "H4B S1_Round 2_Topic 2_dataset"
            / "ai-merchant-revenue-assurance")
    if not root.is_dir():
        pytest.skip("BTC dataset is not present")
    manifest = json.loads((root / "data/_manifest.json").read_text(encoding="utf-8-sig"))
    result = ingest_package(root, "btc-first", datetime.fromisoformat("2026-12-12T09:00:00+07:00"))
    assert len(result.intake.verified_collections) == len(manifest["files"]) == 18
    assert {result.profile.spec(name).file for name in result.intake.verified_collections} == set(manifest["files"])
    assert not result.intake.blocked
    assert not [issue for issue in result.issues if issue.severity is Severity.BLOCKING]
    assert sum(map(len, result.batch.records.values())) == 36705
    assert len(result.snapshots) == 40
    assert sum(len(snapshot.records("sales_orders")) for snapshot in result.snapshots.values()) == 2400
    assert sum(len(snapshot.records("order_lines")) for snapshot in result.snapshots.values()) == 3970

    def source_rows(filename):
        with (root / filename).open(encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))

    methods = defaultdict(set)
    for row in source_rows("reference/merchant_provider_contracts.csv") + source_rows("data/payments.csv"):
        methods[row["merchant_id"]].add(row["method_code"])
    cash_status, cod_status = Counter(), Counter()
    for mid, snapshot in result.snapshots.items():
        order_ids = {order.get("order_id") for order in snapshot.records("sales_orders")}
        assert all(line.merchant_id == mid and line.get("order_id") in order_ids
                   for line in snapshot.records("order_lines"))
        for coverage in snapshot.coverage.values():
            assert coverage.rows_seen == (coverage.rows_accepted + coverage.rows_duplicate
                                          + coverage.rows_quarantined + coverage.rows_out_of_scope)
        cash = snapshot.coverage["cash_drawer_daily"]
        cod = snapshot.coverage["cod_shipments"]
        assert cash.expected == ("CASH" in methods[mid])
        assert cod.expected == ("COD" in methods[mid])
        assert cash.status is (CoverageStatus.COMPLETE if cash.expected else CoverageStatus.NOT_APPLICABLE)
        assert cod.status is (CoverageStatus.COMPLETE if cod.expected else CoverageStatus.NOT_APPLICABLE)
        cash_status[cash.status] += 1
        cod_status["with_rows" if cod.rows_accepted else "empty" if cod.expected else "not_applicable"] += 1
        if cod.expected and not cod.rows_accepted:
            assert cod.reasons == ("ATTESTED_EMPTY",)
    assert cash_status == {CoverageStatus.COMPLETE: 36, CoverageStatus.NOT_APPLICABLE: 4}
    assert cod_status == {"with_rows": 22, "empty": 1, "not_applicable": 17}

    repeated = ingest_package(root, "btc-repeat", datetime.fromisoformat("2026-12-12T10:00:00+07:00"))
    assert {mid: (snap.semantic_digest, snap.snapshot_digest) for mid, snap in result.snapshots.items()} == {
        mid: (snap.semantic_digest, snap.snapshot_digest) for mid, snap in repeated.snapshots.items()
    }
