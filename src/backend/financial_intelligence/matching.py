"""S01 Evidence & matching (C02 §4 S01, L3 l3-core-design.md §4).

Builds one merchant-scoped index over the snapshot, resolves links on exact
non-null keys only, classifies every bank line by structural relations
(end-to-end id, counterparty vs the merchant's own bank / legal name /
contracted providers) and records the allocation ledger.

Nothing here reads description wording to decide a label: free text is used
only through the reference tokens C01 extracted, and only to *confirm* a
candidate that already satisfies structural constraints.
"""
from __future__ import annotations

import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta

from backend.data_integration.models import NormalizedDataSnapshot, Record

from .context import EngineConfig
from .model import Allocation, BankLineClass, Link, Ref

CAPTURE_OK = frozenset({"success", "collected_by_carrier"})


def norm_name(s: str | None) -> str:
    """Upper-case, diacritics removed, single spaces (Vietnamese đ/Đ folded to D)."""
    if not s:
        return ""
    s = s.replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return " ".join(s.upper().split())


def r(rec: Record) -> Ref:
    return Ref(rec.collection, rec.key)


@dataclass
class Ambiguity:
    kind: str                 # ambiguous_match
    target: str               # ref string of the thing that could not be matched
    discriminator: str
    candidates: tuple[str, ...]


@dataclass
class MatchIndex:
    merchant_id: str
    merchant: Record | None
    orders: dict[str, Record]
    order_by_ref: dict[str, str]
    payments: dict[str, Record]
    pay_order: dict[str, str | None] = field(default_factory=dict)           # payment_id -> resolved order
    pay_conflict: dict[str, tuple[str, str]] = field(default_factory=dict)   # payment_id -> (oms order, gateway order)
    pays_by_order: dict[str, list[Record]] = field(default_factory=lambda: defaultdict(list))
    pay_by_txn: dict[str, Record] = field(default_factory=dict)
    settlements: dict[str, Record] = field(default_factory=dict)
    settlement_bank: dict[str, Record] = field(default_factory=dict)        # settlement_id -> payout bank line
    line_order: dict[str, str | None] = field(default_factory=dict)          # line_id -> order
    lines_by_order: dict[str, list[Record]] = field(default_factory=lambda: defaultdict(list))
    lines_by_payment: dict[str, list[Record]] = field(default_factory=lambda: defaultdict(list))
    period_lines: list[Record] = field(default_factory=list)
    bank_lines: dict[str, Record] = field(default_factory=dict)
    bank_class: dict[str, BankLineClass] = field(default_factory=dict)
    bank_order: dict[str, str] = field(default_factory=dict)                 # statement_line_id -> order (transfer / provider debit)
    bank_payment: dict[str, str] = field(default_factory=dict)               # statement_line_id -> payment (transfer)
    debits_by_order: dict[str, list[Record]] = field(default_factory=lambda: defaultdict(list))
    transfers_by_order: dict[str, list[Record]] = field(default_factory=lambda: defaultdict(list))
    refunds_by_order: dict[str, list[Record]] = field(default_factory=lambda: defaultdict(list))
    shipments_by_order: dict[str, list[Record]] = field(default_factory=lambda: defaultdict(list))
    ar_by_order: dict[str, Record] = field(default_factory=dict)
    cash_days: dict[date, Record] = field(default_factory=dict)
    links: list[Link] = field(default_factory=list)
    allocations: list[Allocation] = field(default_factory=list)
    ambiguities: list[Ambiguity] = field(default_factory=list)
    issues: list[str] = field(default_factory=list)

    # ------------------------------------------------------------------ helpers
    def captures(self, order_id: str) -> list[Record]:
        return sorted(self.pays_by_order.get(order_id, ()), key=_pay_sort)

    def settled(self, line: Record) -> bool:
        """A settlement line counts as received once its header reached the bank."""
        return line.get("settlement_id") in self.settlement_bank


def _pay_sort(p: Record):
    t = p.get("completed_at") or p.get("initiated_at")
    return (t.isoformat() if t else "", p.key)


def _mine(rec: Record, mid: str) -> bool:
    return rec.merchant_id == mid


def build_index(snapshot: NormalizedDataSnapshot, contracted_providers: frozenset[str],
                config: EngineConfig) -> MatchIndex:
    mid = snapshot.merchant_id
    merchants = [m for m in snapshot.records("merchants") if _mine(m, mid)]
    orders = {o.key: o for o in snapshot.records("sales_orders") if _mine(o, mid)}
    ix = MatchIndex(mid, merchants[0] if merchants else None, orders, {},
                    {p.key: p for p in snapshot.records("payments") if _mine(p, mid)})

    # 1. channel_order_ref -> order (exact, non-null; duplicated refs are ambiguous, never guessed)
    seen: dict[str, list[str]] = defaultdict(list)
    for o in orders.values():
        ref = o.get("channel_order_ref")
        if ref:
            seen[ref].append(o.key)
    for ref, oids in seen.items():
        if len(oids) == 1:
            ix.order_by_ref[ref] = oids[0]
        else:
            ix.ambiguities.append(Ambiguity("ambiguous_match", f"channel_order_ref:{ref}", "duplicate channel ref",
                                            tuple(f"sales_orders:{o}" for o in sorted(oids))))

    # 2. payment -> order (gateway ref wins when configured; conflict recorded as evidence)
    for p in sorted(ix.payments.values(), key=lambda x: x.key):
        oms = p.get("order_id") if p.get("order_id") in orders else None
        gw_ref = p.get("provider_order_ref")
        gw = ix.order_by_ref.get(gw_ref) if gw_ref else None
        if gw and config.gateway_ref_precedence:
            target, basis, rule = gw, f"provider_order_ref={gw_ref}", "MT-REF-01"
        elif oms:
            target, basis, rule = oms, "order_id", "MT-OMS-01"
        else:
            target, basis, rule = gw, f"provider_order_ref={gw_ref}", "MT-REF-01"
        ix.pay_order[p.key] = target
        if target:
            ix.pays_by_order[target].append(p)
            ix.links.append(Link("payment->order", r(p), Ref("sales_orders", target), basis, rule))
        if gw and oms and gw != oms:
            ix.pay_conflict[p.key] = (oms, gw)
            ix.links.append(Link("payment->order", r(p), Ref("sales_orders", oms), "order_id", "MT-REF-02", "conflict"))
        if p.get("provider_txn_id"):
            ix.pay_by_txn[p.get("provider_txn_id")] = p

    # 3. settlement lines -> payment / order; adjustment without order ref -> period
    ix.settlements = {s.key: s for s in snapshot.records("settlements") if _mine(s, mid)}
    for line in sorted((x for x in snapshot.records("settlement_lines") if _mine(x, mid)), key=lambda x: x.key):
        txn, ref = line.get("provider_txn_id"), line.get("channel_order_ref")
        pay = ix.pay_by_txn.get(txn) if txn else None
        by_pay = ix.pay_order.get(pay.key) if pay else None
        by_ref = ix.order_by_ref.get(ref) if ref else None
        if pay:
            ix.lines_by_payment[pay.key].append(line)
            ix.links.append(Link("line->payment", r(line), r(pay), f"provider_txn_id={txn}", "MT-TXN-01"))
        target = by_pay or by_ref
        if by_pay and by_ref and by_pay != by_ref:
            ix.links.append(Link("line->order", r(line), Ref("sales_orders", by_ref), f"channel_order_ref={ref}",
                                 "MT-LREF-01", "conflict"))
        if target:
            ix.line_order[line.key] = target
            ix.lines_by_order[target].append(line)
            ix.links.append(Link("line->order", r(line), Ref("sales_orders", target),
                                 "provider_txn_id" if by_pay else f"channel_order_ref={ref}", "MT-LINE-01"))
        else:
            ix.line_order[line.key] = None
            ix.period_lines.append(line)
            if txn or ref:
                ix.ambiguities.append(Ambiguity("ambiguous_match", f"settlement_lines:{line.key}",
                                                "line reference resolves to no order", ()))

    # 4. bank lines: settlement header -> payout by end-to-end id
    ix.bank_lines = {b.key: b for b in snapshot.records("bank_statement") if _mine(b, mid)}
    e2e: dict[str, list[Record]] = defaultdict(list)
    for b in ix.bank_lines.values():
        if b.get("end_to_end_id"):
            e2e[b.get("end_to_end_id")].append(b)
    for s in sorted(ix.settlements.values(), key=lambda x: x.key):
        ref = s.get("bank_reference")
        hits = e2e.get(ref, []) if ref else []
        if len(hits) == 1:
            ix.settlement_bank[s.key] = hits[0]
            ix.links.append(Link("settlement->bank", r(s), r(hits[0]), f"end_to_end_id={ref}", "MT-E2E-01"))
        elif len(hits) > 1:
            ix.ambiguities.append(Ambiguity("ambiguous_match", f"settlements:{s.key}", "end_to_end_id on several lines",
                                            tuple(f"bank_statement:{h.key}" for h in hits)))

    _classify_bank(ix, contracted_providers)
    _match_transfers(ix, config)
    _match_provider_debits(ix)

    # 5. other per-order evidence
    for rf in snapshot.records("refunds"):
        if not _mine(rf, mid):
            continue
        oid = ix.pay_order.get(rf.get("payment_id")) if rf.get("payment_id") in ix.payments else None
        oid = oid or (rf.get("order_id") if rf.get("order_id") in orders else None)
        if oid:
            ix.refunds_by_order[oid].append(rf)
    for sh in snapshot.records("cod_shipments"):
        if _mine(sh, mid) and sh.get("order_id") in orders:
            ix.shipments_by_order[sh.get("order_id")].append(sh)
    for a in snapshot.records("ar_subledger"):
        if _mine(a, mid) and a.get("order_id") in orders:
            ix.ar_by_order[a.get("order_id")] = a
    for c in snapshot.records("cash_drawer_daily"):
        if _mine(c, mid):
            ix.cash_days[c.get("business_date")] = c

    _allocate(ix)
    return ix


# ---------------------------------------------------------------------- bank classification
def _classify_bank(ix: MatchIndex, contracted_providers: frozenset[str]) -> None:
    payout_lines = {b.key: s for s, b in ix.settlement_bank.items()}
    m = ix.merchant
    own_bank = norm_name(m.get("bank_name")) if m else ""
    own_names = {norm_name(m.get("legal_name")), norm_name(m.get("bank_account_name"))} - {""} if m else set()
    providers = {norm_name(p) for p in contracted_providers}
    for b in sorted(ix.bank_lines.values(), key=lambda x: x.key):
        amt = b.get("amount_vnd") or 0
        cp = norm_name(b.get("counterparty"))
        line_bank = norm_name(b.get("bank_name"))
        if b.key in payout_lines:
            label, basis, rule, sales = "payout", f"end_to_end_id->settlements:{payout_lines[b.key]}", "BK-PAYOUT", True
        elif cp and cp in {own_bank, line_bank} - {""}:
            label, basis, rule, sales = ("bank_interest" if amt > 0 else "bank_fee"), "counterparty=account bank", \
                "BK-BANK", False
        elif cp and cp in own_names:
            label, basis, rule, sales = "owner_funding", "counterparty=merchant legal/account name", "BK-OWNER", False
        elif cp and cp in providers and amt < 0:
            label, basis, rule, sales = "provider_debit", "counterparty=contracted provider", "BK-PROVIDER", True
        elif amt > 0:
            label, basis, rule, sales = "customer_transfer", "unidentified incoming credit", "BK-CREDIT", True
        else:
            label, basis, rule, sales = "unclassified_debit", "outgoing debit with no known relation", "BK-DEBIT", False
        ix.bank_class[b.key] = BankLineClass(r(b), label, basis, rule, amt, sales)


def _match_transfers(ix: MatchIndex, config: EngineConfig) -> None:
    """Incoming credits -> pending TRANSFER payments by hard constraints; payer name discriminates."""
    credits = [ix.bank_lines[k] for k, c in ix.bank_class.items() if c.label == "customer_transfer"]
    pays = [p for p in ix.payments.values()
            if p.get("method_code") == "TRANSFER" and p.get("status") not in CAPTURE_OK
            and not ix.lines_by_payment.get(p.key) and p.get("amount_vnd")]
    win = timedelta(days=config.transfer_window_days)

    def ok(b: Record, p: Record) -> bool:
        start = p.get("initiated_at").date()
        return b.get("amount_vnd") == p.get("amount_vnd") and start <= b.get("booking_date") <= start + win

    def name_ok(b: Record, p: Record) -> bool:
        return bool(norm_name(b.get("counterparty"))) and norm_name(b.get("counterparty")) == norm_name(p.get("payer_name"))

    cand_b = {b.key: [p for p in pays if ok(b, p)] for b in credits}
    cand_p = {p.key: [b for b in credits if ok(b, p)] for p in pays}
    for b in sorted(credits, key=lambda x: x.key):
        cs = cand_b[b.key]
        if len(cs) > 1:
            cs = [p for p in cs if name_ok(b, p)]
        if len(cs) != 1:
            if cand_b[b.key]:
                ix.ambiguities.append(Ambiguity("ambiguous_match", f"bank_statement:{b.key}",
                                                "amount+date window match several payments",
                                                tuple(f"payments:{p.key}" for p in cand_b[b.key])))
            continue
        p = cs[0]
        back = cand_p[p.key]
        if len(back) > 1:
            back = [x for x in back if name_ok(x, p)]
        if len(back) != 1 or back[0].key != b.key:
            ix.ambiguities.append(Ambiguity("ambiguous_match", f"payments:{p.key}",
                                            "several credits satisfy the payment constraints",
                                            tuple(f"bank_statement:{x.key}" for x in cand_p[p.key])))
            continue
        oid = ix.pay_order.get(p.key)
        ix.bank_payment[b.key] = p.key
        basis = "amount=payment, booking within window" + (", payer name equal" if name_ok(b, p) else "")
        ix.links.append(Link("bank->payment", r(b), r(p), basis, "MT-TRF-01"))
        if oid:
            ix.bank_order[b.key] = oid
            ix.transfers_by_order[oid].append(b)


def _match_provider_debits(ix: MatchIndex) -> None:
    """Provider debit -> order: explicit reference token equal to an in-scope ref + capture by that provider."""
    for k, c in sorted(ix.bank_class.items()):
        if c.label != "provider_debit":
            continue
        b = ix.bank_lines[k]
        cp = norm_name(b.get("counterparty"))
        cands = []
        for tok in b.tokens:
            oid = ix.order_by_ref.get(tok) or ix.order_by_ref.get(tok.upper())
            if oid and any(norm_name(p.get("provider_code")) == cp and p.get("status") in CAPTURE_OK
                           for p in ix.pays_by_order.get(oid, ())):
                cands.append(oid)
        cands = sorted(set(cands))
        if len(cands) == 1:
            ix.bank_order[k] = cands[0]
            ix.debits_by_order[cands[0]].append(b)
            ix.links.append(Link("bank->order", r(b), Ref("sales_orders", cands[0]), "reference token + provider capture",
                                 "MT-DEBIT-01"))
        else:
            ix.ambiguities.append(Ambiguity("ambiguous_match", f"bank_statement:{k}",
                                            "provider debit without a unique order reference",
                                            tuple(f"sales_orders:{o}" for o in cands)))


def _allocate(ix: MatchIndex) -> None:
    """Allocation ledger; every bank line and every settlement line lands in exactly one allocation."""
    for sid, b in sorted(ix.settlement_bank.items()):
        ix.allocations.append(Allocation("bank->settlement", r(b), Ref("settlements", sid), b.get("amount_vnd"), "AL-01"))
    for line in sorted((l for ls in ix.lines_by_order.values() for l in ls), key=lambda x: x.key):
        ix.allocations.append(Allocation("settlement->order", r(line), Ref("sales_orders", ix.line_order[line.key]),
                                         line.get("amount_vnd"), "AL-02"))
    for line in sorted(ix.period_lines, key=lambda x: x.key):
        ix.allocations.append(Allocation("settlement->period", r(line), None, line.get("amount_vnd"), "AL-03"))
    payout_keys = {b.key for b in ix.settlement_bank.values()}
    for k, b in sorted(ix.bank_lines.items()):
        if k in payout_keys:
            continue
        cls = ix.bank_class[k]
        if k in ix.bank_order:
            ix.allocations.append(Allocation("bank->order", r(b), Ref("sales_orders", ix.bank_order[k]),
                                             b.get("amount_vnd"), "AL-04"))
        elif cls.is_sales:
            ix.allocations.append(Allocation("bank->unapplied", r(b), None, b.get("amount_vnd"), "AL-05"))
        else:
            ix.allocations.append(Allocation("bank->non_sales", r(b), None, b.get("amount_vnd"), "AL-06"))
