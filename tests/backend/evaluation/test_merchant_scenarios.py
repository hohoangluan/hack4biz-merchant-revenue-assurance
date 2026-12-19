"""Validate the input and its independent answer key, without freezing existing C02 bugs."""
import json
from collections import Counter, defaultdict
from datetime import datetime

import pytest

from scripts.merchant_scenarios.build import (
    OUTPUT, SOURCE, digest, generate, read_csv, source_tables, write_package,
)
from scripts.merchant_scenarios.coverage import batch_totals, coverage
from scripts.merchant_scenarios.evaluate import CUT, PACKAGE, evaluate, keyed


def rows(table):
    return read_csv(PACKAGE / "data" / f"{table}.csv")[1]


def test_separate_reproducible_inputs():
    manifest = json.loads((PACKAGE / "data/_manifest.json").read_text(encoding="utf-8"))
    assert len(manifest["files"]) == 18
    assert manifest["order_cases"] == len(rows("sales_orders")) == 56
    assert set(manifest["files"]) == {f.relative_to(PACKAGE).as_posix() for f in PACKAGE.rglob("*.csv")}
    for path, spec in manifest["files"].items():
        fields, records = read_csv(PACKAGE / path)
        assert len(records) == spec["rows"] and digest(PACKAGE / path) == spec["md5"]
        assert {"case_id", "expected_vnd", "criterion", "check"}.isdisjoint(fields)
        for record in records:
            for field in fields:
                if field.endswith("_at") or field == "order_time":
                    if record[field]:
                        assert datetime.fromisoformat(record[field]) <= CUT
    index, answers = keyed(OUTPUT / "index.csv"), keyed(OUTPUT / "expected.csv")
    assert len(index) == 52 and index.keys() == answers.keys()
    orders = [(o["merchant_id"], o["order_id"]) for o in rows("sales_orders")]
    assert len(set(orders)) == len(orders)
    assert Counter(orders) == Counter((r["merchant_id"], oid) for r in index.values()
                                      for oid in r["order_ids"].split("|"))
    assert Counter(s["settlement_id"] for s in rows("settlements")) == Counter(
        sid for r in index.values() for sid in r["settlement_ids"].split("|") if sid)


@pytest.mark.dataset
@pytest.mark.skipif(not SOURCE.is_dir(), reason="Needs contest reference data")
def test_regenerate_and_merge_without_overwriting_merchants(tmp_path):
    manifest, tables = source_tables()
    extra, index = generate(tables["reference/merchant_provider_contracts.csv"][1])
    assert index == read_csv(OUTPUT / "index.csv")[1]
    write_package(tmp_path / "isolated", manifest, tables, extra)
    for f in PACKAGE.rglob("*"):
        if f.is_file():
            assert f.read_bytes() == (tmp_path / "isolated" / f.relative_to(PACKAGE)).read_bytes()
    assert write_package(tmp_path / "combined", manifest, tables, extra, combine=True) == 2456
    for name, (fields, original) in tables.items():
        cols, combined = read_csv(tmp_path / "combined" / name)
        assert fields == cols and combined[:len(original)] == original
        for key in ("order_id", "settlement_id", "payment_id", "provider_txn_id", "channel_order_ref",
                    "merchant_id", "line_id", "contract_id", "journal_id", "statement_line_id",
                    "refund_id", "shipment_id", "bank_reference", "ticket_id"):
            if key in cols:
                old = {r[key] for r in original if r[key]}
                assert old.isdisjoint({r[key] for r in combined[len(original):] if r[key]})
    assert [(r["metric"], str(r["btc"]), str(r["synthetic"])) for r in coverage()] == [
        tuple(r.values()) for r in read_csv(OUTPUT / "coverage.csv")[1]]
    with pytest.raises(ValueError):
        write_package(SOURCE, manifest, tables, extra)


def test_keys_balances_and_accounting():
    orders = {o["order_id"]: o for o in rows("sales_orders")}
    for table in ("payments", "refunds", "gl_journal", "cod_shipments", "ops_tickets", "ar_subledger"):
        for r in rows(table):
            assert orders[r["order_id"]]["merchant_id"] == r["merchant_id"]
    payments = {p["payment_id"]: p for p in rows("payments")}
    assert len(payments) == len(rows("payments"))
    for r in rows("refunds"):
        assert payments[r["payment_id"]]["order_id"] == r["order_id"]
    txns = {(p["merchant_id"], p["provider_code"], p["provider_txn_id"], p["provider_order_ref"])
            for p in payments.values() if p["status"] == "success"}
    headers = {s["settlement_id"]: s for s in rows("settlements")}
    for line in rows("settlement_lines"):
        h = headers[line["settlement_id"]]
        assert (line["merchant_id"], line["provider_code"]) == (h["merchant_id"], h["provider_code"])
        if line["line_type"] != "adjustment":
            assert (line["merchant_id"], line["provider_code"], line["provider_txn_id"],
                    line["channel_order_ref"]) in txns
    for h in headers.values():
        assert int(h["net_vnd"]) == int(h["gross_credit_vnd"]) - int(h["gross_debit_vnd"])
    balances = {a["account_no"]: int(a["opening_balance_vnd"]) for a in rows("bank_accounts")}
    for b in rows("bank_statement"):
        balances[b["account_no"]] += int(b["amount_vnd"])
        assert balances[b["account_no"]] == int(b["balance_after_vnd"])
    journals, debits, ar = Counter(), Counter(), Counter()
    for r in rows("gl_journal"):
        delta = int(r["debit_vnd"]) - int(r["credit_vnd"])
        journals[r["journal_id"]] += delta
        if r["account_code"] == "131":
            debits[r["order_id"]] += int(r["debit_vnd"])
            ar[r["order_id"]] += delta
    assert journals and not any(journals.values())
    for r in rows("ar_subledger"):
        assert debits[r["order_id"]] == int(r["invoice_ar_vnd"])
        assert ar[r["order_id"]] == int(r["open_ar_vnd"])


def test_refund_oracle_uses_distinct_transactions_and_terminal_states():
    orders = {o["order_id"]: o for o in rows("sales_orders")}
    paid, refunds, queued = defaultdict(dict), defaultdict(dict), defaultdict(dict)
    for p in rows("payments"):
        if p["status"] == "success":
            paid[p["order_id"]][p["provider_code"], p["provider_txn_id"]] = int(p["amount_vnd"])
    for r in rows("refunds"):
        if r["status"] in {"completed", "pending"}:
            group = refunds if r["status"] == "completed" else queued
            group[r["order_id"]][r["provider_refund_id"]] = int(r["amount_vnd"])
    answers = keyed(OUTPUT / "expected.csv")
    for k, row in keyed(OUTPUT / "index.csv").items():
        if not k.startswith(("P", "R")):
            continue
        oid = row["order_ids"]
        order = orders[oid]
        price = 0 if order["fulfillment_status"] == "cancelled" else int(order["customer_payable_vnd"])
        due = sum(paid[oid].values()) - price - sum(refunds[oid].values())
        assert due == (0 if answers[k]["check"] == "receipt" else int(answers[k]["expected_vnd"])), k
        if answers[k]["check"] == "pending":
            assert sum(queued[oid].values()) == due


def test_only_declared_mismatches_and_correct_split_or_reversal_totals():
    totals = batch_totals(PACKAGE)
    answers = keyed(OUTPUT / "expected.csv")
    for k, row in keyed(OUTPUT / "index.csv").items():
        label = answers[k]
        for sid in filter(bool, row["settlement_ids"].split("|")):
            lines, header, bank = totals[sid]
            if label["check"] == "batch":
                assert (header-bank, lines-header) == (int(label["expected_vnd"]), int(label["secondary_vnd"]))
            elif label["check"] == "reversal":
                assert lines == header == int(label["expected_vnd"]) and bank == 0
            else:
                assert lines == header == bank, k
    drawers = {r["business_date"]: r for r in rows("cash_drawer_daily")}
    for date, d in drawers.items():
        cash = sum(int(p["amount_vnd"]) for p in rows("payments")
                   if p["method_code"] == "CASH" and p["completed_at"].startswith(date))
        assert int(d["expected_cash_vnd"]) == cash
        assert (int(d["variance_vnd"]) != int(d["counted_cash_vnd"]) - cash) == (date == "2026-11-03")


def test_finora_can_consume_fixture_without_network(monkeypatch):
    monkeypatch.setenv("FINORA_AI_MODE", "off")
    observations = evaluate()
    assert len(observations) == 52
    assert {o["merchant_id"] for o in observations} == {"MCH-901", "MCH-902", "MCH-903", "MCH-904"}
    assert all(r["status"] in {"PASS", "REVIEW", "GAP"} for r in observations)
    assert all(r["status"] == "PASS" for r in observations if r["kind"] in {"history", "baseline"})
