from datetime import date

import pytest

from backend.data_integration.models import CoverageStatus, Severity, Window
from backend.data_integration.source_registry import CORE_EXPECTED

A, B = "tenant-a", "tenant-b"


def assert_accounted(coverage):
    assert coverage.rows_seen == (coverage.rows_accepted + coverage.rows_duplicate
                                  + coverage.rows_quarantined + coverage.rows_out_of_scope)


def test_bom_and_multiline_count_as_one_record(package):
    rows = [{"merchant_id": A, "order_id": "0001", "note": "line one\nline two"}]
    snapshots = []
    for encoding in ("utf-8", "utf-8-sig"):
        package.write("sales_orders", rows, encoding=encoding)
        package.manifest()
        result = package.ingest()
        assert len(result.intake.tables["sales_orders"].rows) == 1
        snapshot = result.snapshots[A]
        assert snapshot.records("sales_orders")[0].get("note") == "line one\nline two"
        assert snapshot.coverage["sales_orders"].status is CoverageStatus.COMPLETE
        snapshots.append(snapshot)
    assert snapshots[0].semantic_digest == snapshots[1].semantic_digest
    assert snapshots[0].snapshot_digest != snapshots[1].snapshot_digest


@pytest.mark.parametrize(("case", "code"), [
    ("double-bom", "UNEXPECTED_BOM"), ("missing-column", "SCHEMA_MISSING_COLUMN"),
    ("md5", "INTEGRITY_DIGEST_MISMATCH"), ("rows", "INTEGRITY_ROWCOUNT_MISMATCH"),
    ("bad-quoting", "UNREADABLE_CSV"), ("duplicate-header", "SCHEMA_DUPLICATE_COLUMN"),
])
def test_unusable_files_block_collection(package, case, code):
    path = package.write("sales_orders", [{"merchant_id": A}],
                         omit=("merchant_id",) if case == "missing-column" else (),
                         extra=("order_id",) if case == "duplicate-header" else (),
                         encoding="utf-8-sig" if case == "double-bom" else "utf-8")
    entry = package.files["data/sales_orders.csv"]
    if case == "double-bom":
        path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
    elif case == "md5":
        entry["md5"] = "f" * 32
    elif case == "rows":
        entry["rows"] += 1
    elif case == "bad-quoting":
        path.write_bytes(path.read_bytes().splitlines(keepends=True)[0] + b'"never closed')
    package.manifest()
    result = package.ingest()
    assert result.intake.blocked == {"sales_orders": code}
    assert any(issue.code == code and issue.severity is Severity.BLOCKING for issue in result.issues)
    cov = result.snapshots[A].coverage["sales_orders"]
    assert cov.status is CoverageStatus.MISSING
    assert cov.reasons == (f"RECEIVED_BUT_UNUSABLE:{code}",)
    assert not cov.attested_complete


def test_missing_and_unattested_sources_are_not_complete(package):
    package.write("sales_orders", [{"merchant_id": A}])
    snapshot = package.ingest().snapshots[A]
    assert snapshot.coverage["sales_orders"].status is CoverageStatus.UNKNOWN
    assert snapshot.coverage["bank_statement"].status is CoverageStatus.MISSING
    assert snapshot.coverage["bank_statement"].reasons == ("NOT_RECEIVED",)
    assert all(snapshot.coverage[name].expected for name in CORE_EXPECTED)
    del package.files["data/sales_orders.csv"]
    package.manifest()
    assert package.ingest().snapshots[A].coverage["sales_orders"].status is CoverageStatus.UNKNOWN


def test_registry_attested_empty_and_window_gap(package):
    package.write("merchant_provider_contracts", [
        {"merchant_id": A, "method_code": "CASH", "contract_id": "cash"},
        {"merchant_id": B, "method_code": "COD", "contract_id": "cod"},
    ])
    package.write("payments", [{"merchant_id": A, "method_code": "COD"}])
    package.write("cash_drawer_daily", [])
    package.write("cod_shipments", [])
    snapshots = package.ingest().snapshots
    assert snapshots[A].coverage["cash_drawer_daily"].reasons == ("EMPTY_NOT_ATTESTED",)
    assert snapshots[A].coverage["cash_drawer_daily"].status is CoverageStatus.UNKNOWN
    package.manifest()
    snapshots = package.ingest().snapshots
    for merchant, name in ((A, "cash_drawer_daily"), (A, "cod_shipments"), (B, "cod_shipments")):
        cov = snapshots[merchant].coverage[name]
        assert cov.expected and cov.attested_complete and cov.status is CoverageStatus.COMPLETE
        assert cov.reasons == ("ATTESTED_EMPTY",)
    assert snapshots[B].coverage["cash_drawer_daily"].status is CoverageStatus.NOT_APPLICABLE
    window = Window(date(2026, 9, 4), date(2026, 9, 5))
    cov = package.ingest(export_windows={"cash_drawer_daily": window}).snapshots[A].coverage["cash_drawer_daily"]
    assert cov.status is CoverageStatus.PARTIAL and cov.usable_window == window
    assert "WINDOW_GAP" in cov.reasons


def test_cash_capture_without_contract_and_cod_not_applicable(package):
    package.write("payments", [{"merchant_id": A, "method_code": "CASH", "status": "success"}])
    package.write("cash_drawer_daily", [])
    package.write("cod_shipments", [])
    package.manifest()
    snapshots = package.ingest().snapshots
    assert snapshots[A].coverage["cash_drawer_daily"].status is CoverageStatus.COMPLETE
    assert snapshots[A].coverage["cod_shipments"].status is CoverageStatus.NOT_APPLICABLE


def test_failed_cash_attempt_does_not_make_drawer_expected(package):
    package.write("payments", [{"merchant_id": A, "method_code": "CASH", "status": "failed"}])
    package.write("cash_drawer_daily", [{"merchant_id": A}])
    package.manifest()
    snapshot = package.ingest().snapshots[A]
    cov = snapshot.coverage["cash_drawer_daily"]
    assert not cov.expected and cov.status is CoverageStatus.NOT_APPLICABLE and cov.usable_window is None
    assert len(snapshot.records("cash_drawer_daily")) == 1
    assert_accounted(cov)


def test_normalized_values_tokens_and_duplicates(package):
    order = {"merchant_id": A, "order_id": "0003", "channel_order_ref": "  Ab12  ", "note": "  keep  "}
    package.write("sales_orders", [order, order, {**order, "channel_order_ref": "Ab12"}])
    package.write("payments", [{"merchant_id": A, "provider_txn_id": ""}])
    package.write("bank_statement", [{"merchant_id": A, "description": "abc 222 ab12; CD34 / ab12"}])
    package.manifest()
    snapshot = package.ingest().snapshots[A]
    record, = snapshot.records("sales_orders")
    assert record.key == "0003"
    assert record.get("channel_order_ref") == "Ab12"
    assert record.get("channel_order_ref__raw") == "  Ab12  "
    assert record.get("note") == "  keep  " and "note__raw" not in record.fields
    assert record.transforms == ("TRIM:channel_order_ref",)
    assert snapshot.records("payments")[0].get("provider_txn_id") is None
    assert snapshot.records("bank_statement")[0].tokens == ("AB12", "CD34")
    cov = snapshot.coverage["sales_orders"]
    assert (cov.rows_seen, cov.rows_accepted, cov.rows_duplicate) == (3, 1, 2)
    assert_accounted(cov)


def test_parent_scope_conflicts_row_accounting_and_issue_privacy(package):
    private_name, private_account = "Jane Confidential", "0020040034999"
    package.write("sales_orders", [
        {"merchant_id": A, "order_id": "unique"},
        {"merchant_id": A, "order_id": "shared"}, {"merchant_id": B, "order_id": "shared"},
        {"merchant_id": A, "order_id": "clash", "customer_name": private_name},
        {"merchant_id": A, "order_id": "clash", "gmv_vnd": "30"},
        {"merchant_id": "unregistered", "order_id": "outside"},
    ], extra=(private_name, private_account))
    package.write("order_lines", [{"line_id": name, "order_id": parent} for name, parent in
                                 [("ok", "unique"), ("orphan", "absent"), ("ambiguous", "shared")]])
    package.manifest()
    result = package.ingest(merchants={A, B})
    assert set(result.snapshots) == {A, B}
    assert {issue.code for issue in result.issues if issue.collection == "order_lines"} == {
        "ORPHAN_PARENT", "AMBIGUOUS_PARENT_SCOPE",
    }
    assert len([issue for issue in result.issues if issue.code == "IDENTITY_CONFLICT"]) == 2
    assert any(issue.code == "SCHEMA_UNKNOWN_COLUMN" and issue.severity is Severity.WARNING
               for issue in result.issues)
    assert all(issue.code and issue.severity and issue.retryability and issue.remediation
               and private_name not in issue.detail and private_account not in issue.detail for issue in result.issues)
    assert (result.batch.stats["unregistered", "sales_orders"].out_of_scope,
            result.batch.stats["unregistered", "sales_orders"].accepted) == (1, 0)
    first, second = result.snapshots[A], result.snapshots[B]
    assert {record.key for record in first.records("sales_orders")} == {"unique", "shared"}
    assert [record.key for record in second.records("sales_orders")] == ["shared"]
    line, = first.records("order_lines")
    assert line.merchant_id == A and line.ref.merchant_id == A and line.key == "ok"
    assert not second.records("order_lines")
    cov = first.coverage["sales_orders"]
    assert cov.status is CoverageStatus.PARTIAL and cov.rows_quarantined == 2
    assert first.coverage["order_lines"].status is CoverageStatus.PARTIAL
    for mid, snapshot in result.snapshots.items():
        assert all(record.merchant_id == mid for records in snapshot.collections.values() for record in records)
        assert all(record.merchant_id in (None, mid) for records in snapshot.reference_inputs.values()
                   for record in records)
        assert all(issue.merchant_id == mid or (issue.merchant_id is None and issue.locator is None)
                   for issue in snapshot.issues)
        for coverage in snapshot.coverage.values():
            assert_accounted(coverage)
    assert not any(issue.code == "IDENTITY_CONFLICT" for issue in second.issues)
