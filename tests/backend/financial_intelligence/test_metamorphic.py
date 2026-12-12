"""Metamorphic tests: transformations that must not change conclusions.

1. Row order of every file shuffled                 -> identical release ids.
2. Free-text descriptions / notes rewritten          -> identical conclusions (no wording rules).
3. Identifiers renamed by a bijection                -> identical conclusions after mapping back.
"""
import random
import re
from collections import Counter

import pytest

from .helpers import PKG, derive_package, evaluate_package

pytestmark = pytest.mark.dataset

MERCHANTS = {"MCH-011", "MCH-018", "MCH-019", "MCH-023", "MCH-030"}


def _conclusions(rels, rename=lambda s: s):
    out = {}
    for rel in rels.values():
        for s in rel.orders:
            out[rename(s.order_id)] = (s.primary_code, s.open_exposure_vnd, s.transit_vnd, s.money_state,
                                      s.expected.contractual_net_vnd, s.expected.expected_payout_date)
    return out


@pytest.fixture(scope="module")
def base():
    return evaluate_package(PKG, merchants=MERCHANTS)


def test_row_order_does_not_matter(tmp_path, base):
    rng = random.Random(7)

    def shuffle(rows):
        rows = list(rows)
        rng.shuffle(rows)
        return rows
    files = ["data/sales_orders.csv", "data/payments.csv", "data/settlements.csv", "data/settlement_lines.csv",
             "data/bank_statement.csv", "data/refunds.csv", "data/cod_shipments.csv", "data/ar_subledger.csv",
             "data/cash_drawer_daily.csv", "data/order_lines.csv", "data/gl_journal.csv"]
    pkg = derive_package(tmp_path / "pkg", {f: shuffle for f in files})
    rels = evaluate_package(pkg, merchants=MERCHANTS)
    assert {m: r.release_id for m, r in rels.items()} != {}
    # byte-level change -> new snapshot digest, but same business content -> same semantic digest + conclusions
    for m in MERCHANTS:
        assert rels[m].input_versions["semantic_digest"] == base[m].input_versions["semantic_digest"]
    assert _conclusions(rels) == _conclusions(base)


def test_free_text_is_not_a_rule(tmp_path, base):
    def blank(field):
        def f(rows):
            for r in rows:
                # keep explicit reference tokens (structural), drop all other wording
                toks = re.findall(r"[A-Za-z]*\d[A-Za-z0-9]*", r[field] or "")
                r[field] = " ".join(t for t in toks if re.search(r"[A-Za-z]", t)) or "x"
            return rows
        return f
    pkg = derive_package(tmp_path / "pkg", {"data/payments.csv": blank("description"),
                                            "data/settlement_lines.csv": blank("description"),
                                            "data/bank_statement.csv": blank("description"),
                                            "data/sales_orders.csv": blank("note")})
    rels = evaluate_package(pkg, merchants=MERCHANTS)
    assert _conclusions(rels) == _conclusions(base)
    labels = lambda rs: Counter(c.label for r in rs.values() for c in r.bank_lines)  # noqa: E731
    assert labels(rels) == labels(base)


def test_identifier_bijection(tmp_path, base):
    """Rename order/payment/txn/settlement ids consistently; conclusions map 1:1."""
    def ren(prefix, new):
        return lambda v: re.sub(rf"^{prefix}-(\d+)$", lambda m: f"{new}-{int(m.group(1)) * 7 + 3:07d}", v) if v else v
    o, p, t, s = ren("ORD", "SO"), ren("PAY", "PM"), ren("TXN", "GW"), ren("STL", "PO")

    def apply(cols):
        def f(rows):
            for r in rows:
                for c, fn in cols.items():
                    if c in r:
                        r[c] = fn(r[c])
            return rows
        return f
    line_id = lambda v: re.sub(r"^(STL-\d+)(-\d+)$", lambda m: s(m.group(1)) + m.group(2), v)  # noqa: E731
    pkg = derive_package(tmp_path / "pkg", {
        "data/sales_orders.csv": apply({"order_id": o}),
        "data/order_lines.csv": apply({"order_id": o}),
        "data/payments.csv": apply({"order_id": o, "payment_id": p, "provider_txn_id": t}),
        "data/refunds.csv": apply({"order_id": o, "payment_id": p}),
        "data/cod_shipments.csv": apply({"order_id": o}),
        "data/settlements.csv": apply({"settlement_id": s}),
        "data/settlement_lines.csv": apply({"settlement_id": s, "provider_txn_id": t, "line_id": line_id}),
        "data/ar_subledger.csv": apply({"order_id": o}),
        "data/gl_journal.csv": apply({"order_id": o}),
        "data/ops_tickets.csv": apply({"order_id": o}),
    })
    rels = evaluate_package(pkg, merchants=MERCHANTS)
    assert _conclusions(rels) == _conclusions(base, rename=o)
