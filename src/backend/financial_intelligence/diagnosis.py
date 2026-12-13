"""S04 Reconciliation & diagnosis (C02 §4 S04, L3 l3-core-design.md §6).

Each predicate is evidence-based and named by a ``rule_id``. Money deltas are
compared per settlement *component*; every explained delta becomes one
ImpactItem with a stable key, and what is left is an engine residual — never
forced into a catalogue code. Conclusions based on the *absence* of a record
are only drawn when the capability from the Input Requirement Matrix holds.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date

from backend.common.canonical import digest
from backend.data_integration.models import Record
from backend.policy_catalog import PolicySnapshot

from .actuals import OrderActuals, order_actuals
from .context import EvaluationContext
from .forecast import expected_components, first_overdue_date, forecast_order, primary_capture
from .matching import MatchIndex
from .model import Dim, ExpectedFacts, Finding, ImpactItem, Obligation, OrderState

EXCEPTION_DIMS_SIGN = {Dim.SHORTFALL: 1, Dim.EXCESS: -1}
FEE_COMPONENTS = ("payment_fee", "commission", "withholding", "shipping_fee")


@dataclass
class Uncertainty:
    kind: str                 # coverage_gap | rail_unverified | unexplained_residual
    target: str
    discriminator: str
    gaps: tuple[str, ...] = ()
    candidates: tuple[str, ...] = ()


@dataclass
class Diagnosis:
    orders: list[OrderState] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    impacts: list[ImpactItem] = field(default_factory=list)
    obligations: list[Obligation] = field(default_factory=list)
    uncertainties: list[Uncertainty] = field(default_factory=list)
    expected: dict[str, ExpectedFacts] = field(default_factory=dict)
    actuals: dict[str, OrderActuals] = field(default_factory=dict)


class _Book:
    """Collects findings/impacts/obligations with stable keys."""

    def __init__(self, ctx: EvaluationContext, policy: PolicySnapshot):
        self.ctx, self.policy, self.mid = ctx, policy, ctx.merchant_id
        self.d = Diagnosis()
        self.by_scope: dict[str, list[Finding]] = defaultdict(list)

    def add(self, scope_type: str, scope_id: str, code: str, rule_id: str, summary: str, evidence,
            impacts: list[tuple[Dim, int, str, str]] = (), exposure: int | None = 0, assumptions=(),
            obligation: tuple[str, str, int | None, bool, bool] | None = None, details: dict | None = None,
            suffix: str = "", certainty: str = "record_backed") -> Finding:
        rc = self.policy.root_causes.get(code)
        fkey = f"{self.mid}:{scope_type}:{scope_id}:{code}" + (f":{suffix}" if suffix else "")
        order_id = scope_id if scope_type == "order" else None
        items = []
        for dim, amount, component, basis in impacts:
            ik = f"{fkey}:{dim.value}:{component}"
            items.append(ImpactItem(ik, order_id, self.mid, dim, amount, basis, component, tuple(sorted(evidence)),
                                    certainty))
        f = Finding(fkey, "", self.mid, scope_type, scope_id, code, rc is not None,
                    bool(rc.is_exception) if rc else False, rc.loss_stage if rc else "engine",
                    rc.default_owner if rc else None, rule_id, summary, tuple(sorted(set(evidence))),
                    tuple(i.impact_key for i in items), exposure, "record_backed" if certainty == "record_backed"
                    else certainty, tuple(assumptions), (), dict(details or {}))
        if obligation:
            kind, counterparty, amount, customer_money, books = obligation
            oid = "OBL-" + digest([fkey, kind])[:16]
            self.d.obligations.append(Obligation(oid, self.mid, kind, counterparty, amount, f"{code}:{rule_id}",
                                                 (fkey,), f.impact_keys, customer_money, books,
                                                 details.get("due_basis") if details else None))
            f.obligation_ids = (oid,)
        f.version = digest({"code": code, "exposure": exposure, "impacts": [(i.dimension, i.amount_vnd) for i in items],
                            "evidence": f.evidence, "assumptions": f.assumptions})[:16]
        self.d.findings.append(f)
        self.d.impacts.extend(items)
        self.by_scope[f"{scope_type}:{scope_id}"].append(f)
        return f


def _net(comps: dict[str, int] | None) -> int | None:
    return sum(comps.values()) if comps else None


def _paid_status(ctx: EvaluationContext, order: Record) -> bool:
    return (order.get("oms_payment_status") or "") in ctx.engine_config.oms_collected_statuses


def _books_cash(ar: Record | None) -> int:
    if ar is None:
        return 0
    return (ar.get("bank_booked_vnd") or 0) + (ar.get("cash_booked_vnd") or 0)


def _set_comparison_net(policy: PolicySnapshot, order: Record, expected: ExpectedFacts) -> None:
    """Value the full order without treating the comparison as a payout forecast."""
    payable = order.get("customer_payable_vnd")
    if not expected.contract_id or payable is None:
        return
    term = next((term for term in policy.contracts if term.contract_id == expected.contract_id), None)
    if term is not None:
        expected.components = expected_components(order, term, payable)
        expected.investigation_net_vnd = sum(expected.components.values())
        expected.assumptions += ("full-order comparison at contracted terms; not a scheduled payout",)


def diagnose(ctx: EvaluationContext, policy: PolicySnapshot, ix: MatchIndex, caps: dict) -> Diagnosis:
    bk = _Book(ctx, policy)
    cfg = ctx.engine_config
    as_of = ctx.as_of_date
    cal = policy.calendar
    has = {k: v.available for k, v in caps.items()}
    money_usable = has["settlement_components"] and has["bank_receipt"]
    missing = {k: v.reasons for k, v in caps.items() if not v.available}

    conflict_orders: dict[str, tuple[str, str, Record]] = {}
    for pid, (oms, gw) in ix.pay_conflict.items():
        conflict_orders[oms] = (oms, gw, ix.payments[pid])
        conflict_orders[gw] = (oms, gw, ix.payments[pid])

    states: dict[str, dict] = {}
    for oid in sorted(ix.orders):
        o = ix.orders[oid]
        f = forecast_order(ix, policy, o)
        a = order_actuals(ix, oid, money_usable)
        bk.d.expected[oid] = f
        bk.d.actuals[oid] = a
        st = {"money": None, "transit": 0, "refund_gross": 0, "recheck": None, "unknown": False}
        states[oid] = st
        scope = ("order", oid)
        ev_order = [f"sales_orders:{oid}"]
        pay, ok = primary_capture(ix, oid)

        if f.rail_basis == "domestic_fallback":
            bk.d.uncertainties.append(Uncertainty("rail_unverified", f"sales_orders:{oid}",
                                                  "observed fee matches no contracted rail"))

        def unknown(gap_caps: list[str], why: str) -> None:
            gaps = tuple(g for c in gap_caps for g in missing.get(c, ()))
            bk.add(*scope, "ENG_COVERAGE_UNKNOWN", "CV-01", why, ev_order, exposure=None,
                   details={"capabilities": gap_caps, "gaps": list(gaps)})
            bk.d.uncertainties.append(Uncertainty("coverage_gap", f"sales_orders:{oid}", why, gaps))
            st["unknown"] = True

        # ---------------------------------------------------------------- order mapping conflict
        if oid in conflict_orders:
            oms, gw, p = conflict_orders[oid]
            amount = p.get("amount_vnd") or 0
            sign = 1 if oid == gw else -1
            bk.add(*scope, "ORDER_MAPPING_ERROR", "DX-MAP-01",
                   "OMS order id and gateway order reference point to different orders; gateway reference wins",
                   [f"payments:{p.key}", f"sales_orders:{oms}", f"sales_orders:{gw}"],
                   [(Dim.ALLOCATION, sign * amount, "payment_allocation", "gateway_ref_precedence")], 0,
                   ("exposure kept at 0 while the allocation is corrected (C02 O1 open)",),
                   ("correct_books", "merchant_finance", amount, False, True))
            if oid == oms and not a.ok_captures:
                st["money"] = "misallocated"
                continue

        # ---------------------------------------------------------------- no successful capture
        if not a.ok_captures:
            status = pay.get("status") if pay else None
            if status == "held":
                _held(bk, ctx, ix, o, f, a, pay, has, unknown, st)
                continue
            if status == "partial":
                debt = (o.get("customer_payable_vnd") or 0) - (pay.get("amount_vnd") or 0)
                if (o.get("fulfillment_status") or "") in cfg.fulfilled_statuses and debt > 0:
                    bk.add(*scope, "PARTIAL_PAYMENT", "DX-PART-01", "goods delivered, customer paid only part",
                           ev_order + [f"payments:{pay.key}"],
                           [(Dim.SHORTFALL, debt, "customer_payable", "payable - paid"),
                            (Dim.CUSTOMER_DEBT, debt, "customer_payable", "payable - paid")], debt,
                           obligation=("collect_from_customer", "customer", debt, False, False))
                    st["money"] = "short"
                    _reconcile_received(bk, ctx, policy, ix, o, f, a, set(), st, partial_paid=pay.get("amount_vnd"))
                    continue
            if a.transfer_credits:
                _set_comparison_net(policy, o, f)
                amt = sum(b.get("amount_vnd") for b in a.transfer_credits)
                bk.add(*scope, "TRANSFER_UNMATCHED", "DX-TRF-01",
                       "bank credit matched one-to-one to the pending transfer; apply it to the order",
                       ev_order + [f"bank_statement:{b.key}" for b in a.transfer_credits]
                       + ([f"payments:{pay.key}"] if pay else []),
                       [(Dim.UNAPPLIED, amt, "bank_credit", "matched credit")], 0,
                       obligation=("allocate_receipt", "merchant_finance", amt, False, True))
                st["money"] = "unapplied"
                continue
            if _paid_status(ctx, o) and _books_cash(a.ar) > 0:
                # "no money for this order" needs complete captures AND attributable payouts (lines + bank)
                if not (has["capture_absence"] and has["bank_absence"] and has["payout_absence"]):
                    unknown(["capture_absence", "bank_absence", "payout_absence"],
                            "cannot confirm absence of capture/bank credit")
                    continue
                _set_comparison_net(policy, o, f)
                amt = o.get("customer_payable_vnd") or 0
                bk.add(*scope, "FALSE_PAYMENT_SUCCESS", "DX-FPS-01",
                       "OMS and books record money but no successful capture and no bank credit exist",
                       ev_order + ([f"payments:{pay.key}"] if pay else []) + [f"ar_subledger:{a.ar.key}"],
                       [(Dim.SHORTFALL, amt, "customer_payable", "customer_payable")], amt,
                       obligation=("investigate_shortfall", pay.get("provider_code") if pay else "pos", amt, False, True))
                st["money"] = "short"
                continue
            bk.add(*scope, "ENG_UNPAID_NO_CAPTURE", "DX-NOCAP-01", "no successful capture and nothing booked as paid",
                   ev_order + ([f"payments:{pay.key}"] if pay else []), exposure=0)
            st["money"] = "no_capture"
            continue

        # ---------------------------------------------------------------- successful capture(s)
        extra = [p for p in a.ok_captures[1:] if p.get("provider_txn_id") != a.ok_captures[0].get("provider_txn_id")]
        excluded = {p.key for p in extra}
        if extra:
            gross = sum(p.get("amount_vnd") or 0 for p in extra)
            got, assum = 0, []
            for p in extra:
                rcv = a.received_for_payment(p.key)
                if rcv is None:
                    rcv = f.investigation_net_vnd or 0
                    assum.append(f"payments:{p.key} not yet paid out; expected net used")
                got += rcv
            bk.add(*scope, "DUPLICATE_CAPTURE", "DX-DUP-01", "two successful captures for one order",
                   ev_order + [f"payments:{p.key}" for p in a.ok_captures],
                   [(Dim.EXCESS, got, "duplicate_net", "net of the extra capture"),
                    (Dim.CUSTOMER_REFUND, gross, "duplicate_gross", "gross of the extra capture")], -got, assum,
                   ("refund_customer", "customer", gross, True, True))
            st["refund_gross"] += gross
            st["money"] = "excess"

        if (o.get("fulfillment_status") or "") in cfg.cancelled_statuses and not a.refunds_completed:
            if not has["refund_absence"]:
                unknown(["refund_absence"], "cannot confirm that no refund exists")
            else:
                got = _net(a.components(excluded)) if a.received_lines else None
                assum = ()
                if got is None:
                    got, assum = f.investigation_net_vnd or 0, ("payout not yet received; expected net used",)
                gross = pay.get("amount_vnd") or 0
                bk.add(*scope, "CANCEL_NOT_REFUNDED", "DX-CANC-01", "order cancelled, money received, no refund",
                       ev_order + [f"payments:{pay.key}"], [(Dim.EXCESS, got, "cancelled_net", "net received"),
                                                            (Dim.CUSTOMER_REFUND, gross, "cancelled_gross", "captured")],
                       -got, assum, ("refund_customer", "customer", gross, True, True))
                st["refund_gross"] += gross
                st["money"] = "excess"

        for b in a.provider_debits:
            amt = -(b.get("amount_vnd") or 0)
            bk.add(*scope, "CHARGEBACK", "DX-CB-01", "provider debited the account for this order",
                   ev_order + [f"bank_statement:{b.key}"], [(Dim.SHORTFALL, amt, "provider_debit", "|debit|")], amt,
                   ("Dispute fee cannot be separated from the debit; one impact kept",),
                   ("dispute_debit", pay.get("provider_code"), amt, False, True), suffix=b.key)
            st["money"] = st["money"] or "realized_loss"

        method = pay.get("method_code")
        if method in cfg.self_custody_methods:
            # money stays with the merchant (cash drawer); no payout is ever expected
            if st["money"] is None:
                st["money"] = "received"
            _books(bk, ctx, policy, ix, o, f, a, excluded, st)
            continue

        if a.received_lines:
            _reconcile_received(bk, ctx, policy, ix, o, f, a, excluded, st)
            continue

        # ---------------------------------------------------------------- nothing received yet
        due = f.due_with_grace
        net = f.investigation_net_vnd
        is_cod = method in cfg.carrier_methods
        need = "cod_remittance" if is_cod else "payout_absence"
        if due is None:
            unknown([need], "no grace policy for the rail; overdue status cannot be decided")
            continue
        if as_of > due:
            if not has[need] or (is_cod and not has["payout_absence"]):
                unknown([need, "payout_absence"], "payout absence cannot be confirmed with current coverage")
                continue
            if is_cod:
                carrier = (a.shipments[0].get("carrier") if a.shipments else None) or pay.get("provider_code")
                bk.add(*scope, "COD_NOT_REMITTED", "DX-COD-01",
                       "carrier collected COD, no remittance line or payout after due date + grace",
                       ev_order + [f"payments:{pay.key}"] + [f"cod_shipments:{s.key}" for s in a.shipments],
                       [(Dim.SHORTFALL, net, "cod_net", "COD net of carrier fee")], net, f.assumptions,
                       ("collect_from_partner", carrier, net, False, False), details={"due_with_grace": due})
            else:
                bk.add(*scope, "SETTLEMENT_LATE", "DX-LATE-01",
                       "successful capture, no payout line after due date + grace, not on hold",
                       ev_order + [f"payments:{pay.key}"], [(Dim.SHORTFALL, net, "expected_net", f.rail_basis or "")],
                       net, f.assumptions, ("collect_from_partner", pay.get("provider_code"), net, False, False),
                       details={"due_with_grace": due})
            st["money"] = st["money"] or "short"
        else:
            if not has[need]:
                unknown([need], "cannot tell in-transit from received with current coverage")
                continue
            recheck = first_overdue_date(due)
            bk.add(*scope, "IN_TRANSIT", "DX-TRANSIT-01", "payout not due yet (within SLA + grace)",
                   ev_order + [f"payments:{pay.key}"], [(Dim.TRANSIT, net, "expected_net", "expected net")], 0,
                   f.assumptions, ("watch", pay.get("provider_code"), net, False, False),
                   details={"due_with_grace": due, "recheck_on": recheck, "due_basis": "due_with_grace"})
            st["transit"] = net or 0
            st["recheck"] = recheck
            st["money"] = st["money"] or "in_transit"

    _cash_drawer(bk, ctx, ix, has, missing)
    _finalize_states(bk, ix, states, has)
    return bk.d


# ---------------------------------------------------------------------------- held
def _held(bk: _Book, ctx, ix: MatchIndex, o: Record, f: ExpectedFacts, a: OrderActuals, pay, has, unknown,
          st) -> None:
    oid, cal, as_of = o.key, bk.policy.calendar, ctx.as_of_date
    due, net = f.due_with_grace, f.investigation_net_vnd
    ev = [f"sales_orders:{oid}", f"payments:{pay.key}"]
    if a.received_lines:            # the hold was released and paid out: reconcile like any payout
        _reconcile_received(bk, ctx, bk.policy, ix, o, f, a, set(), st)
        return
    if due is None:
        unknown(["payout_absence"], "no internal schedule for the held capture")
        return
    if as_of > due:
        if not has["payout_absence"]:
            unknown(["payout_absence"], "payout absence cannot be confirmed")
            return
        bk.add("order", oid, "PROVIDER_HOLD", "DX-HOLD-01", "capture on hold past the internal schedule + grace",
               ev, [(Dim.SHORTFALL, net, "held_net", "internal schedule net")], net,
               f.assumptions, ("collect_from_partner", pay.get("provider_code"), net, False, False),
               details={"due_with_grace": due, "hold_reason": pay.get("failure_reason")})
        st["money"] = "short"
    else:
        if not has["payout_absence"]:
            unknown(["payout_absence"], "cannot tell in-transit from received with current coverage")
            return
        recheck = first_overdue_date(due)
        bk.add("order", oid, "IN_TRANSIT", "DX-TRANSIT-02", "held capture still inside internal schedule + grace",
               ev, [(Dim.TRANSIT, net or 0, "held_net", "internal schedule net")], 0, f.assumptions,
               ("watch", pay.get("provider_code"), net, False, False),
               details={"due_with_grace": due, "recheck_on": recheck})
        st["transit"], st["recheck"], st["money"] = net or 0, recheck, "in_transit"


# ---------------------------------------------------------------------------- received payout: components
def _reconcile_received(bk: _Book, ctx, policy, ix, o: Record, f: ExpectedFacts, a: OrderActuals,
                        excluded: set[str], st, partial_paid: int | None = None) -> None:
    oid = a.order_id
    if not a.received_lines:
        return
    if f.components is None:
        bk.d.uncertainties.append(Uncertainty("unexplained_residual", f"sales_orders:{oid}",
                                              "payout received but no contractual expectation"))
        return
    exp = dict(f.components)
    if partial_paid is not None:
        exp["sale"] = partial_paid
    act = a.components(excluded)
    ev = [f"sales_orders:{oid}"] + [f"settlement_lines:{l.key}" for l in a.received_lines]
    pay = a.ok_captures[0] if a.ok_captures else (a.captures[0] if a.captures else None)
    prov = pay.get("provider_code") if pay else None
    residual: dict[str, int] = {}

    # sale: shipping omitted is an exact, evidence-backed shape of the delta
    d_sale = act.get("sale", 0) - exp["sale"]
    ship = o.get("shipping_customer_vnd") or 0
    if d_sale == -ship and ship > 0 and exp["sale"] != 0:
        bk.add("order", oid, "SHIPPING_OMITTED", "DX-SHIP-01", "sale line lacks exactly the customer shipping fee",
               ev, [(Dim.SHORTFALL, ship, "sale", "shipping_customer")], ship,
               obligation=("collect_from_partner", prov, ship, False, False))
        st["money"] = st["money"] or "short"
    elif d_sale:
        residual["sale"] = d_sale

    for comp in ("platform_subsidy",):
        d = act.get(comp, 0) - exp[comp]
        if d:
            residual[comp] = d

    for comp in FEE_COMPONENTS:
        d = act.get(comp, 0) - exp[comp]
        if d < 0:
            bk.add("order", oid, "FEE_OVERCHARGE", "DX-FEE-01", f"{comp} deducted above the effective contract",
                   ev + ([f"contracts:{f.contract_id}"] if f.contract_id else []),
                   [(Dim.SHORTFALL, -d, comp, f"actual - contract ({f.rail_basis})")], -d, f.assumptions,
                   ("collect_from_partner", prov, -d, False, False), suffix=comp,
                   certainty="assumed" if f.rail_basis == "domestic_fallback" else "record_backed")
            st["money"] = st["money"] or "short"
        elif d > 0:
            residual[comp] = d

    pen = act.get("penalty", 0)
    if pen:
        delivered, promise = o.get("delivered_at"), o.get("promise_deliver_by")
        if delivered and promise and delivered <= promise:
            bk.add("order", oid, "PAYOUT_NETTING", "DX-NET-01", "penalty deducted although delivery was on time",
                   ev, [(Dim.SHORTFALL, -pen, "penalty", "|penalty|")], -pen,
                   obligation=("collect_from_partner", prov, -pen, False, False))
            st["money"] = st["money"] or "short"
        elif not (delivered and promise):
            residual["penalty"] = pen
        # late delivery: penalty is a valid deduction, explained

    ref = act.get("refund", 0)
    if ref:
        refunded = sum(rf.get("amount_vnd") or 0 for rf in a.refunds_completed)
        if -ref != refunded:
            residual["refund"] = ref + refunded

    adj = act.get("adjustment", 0)
    if adj:
        residual["adjustment"] = adj

    if residual:
        total = sum(residual.values())
        bk.add("order", oid, "ENG_UNEXPLAINED_RESIDUAL", "DX-RES-01",
               "component deltas not explained by any evidence-based predicate", ev,
               [(Dim.RESIDUAL, v, k, "actual - expected") for k, v in sorted(residual.items())], 0,
               details={"residual_by_component": residual, "total": total})
        bk.d.uncertainties.append(Uncertainty("unexplained_residual", f"sales_orders:{oid}",
                                              f"residual {total} on {sorted(residual)}"))

    st["money"] = st["money"] or "received"
    _books(bk, ctx, policy, ix, o, f, a, excluded, st)


# ---------------------------------------------------------------------------- books
def _books(bk: _Book, ctx, policy: PolicySnapshot, ix, o: Record, f: ExpectedFacts, a: OrderActuals,
           excluded: set[str], st) -> None:
    oid, ar = a.order_id, a.ar
    if ar is None or excluded:
        return          # duplicate capture: books naturally differ, handled by the refund/void case
    act = a.components(excluded)
    ev = [f"sales_orders:{oid}", f"ar_subledger:{ar.key}"] + [f"settlement_lines:{l.key}" for l in a.received_lines]

    def acc(code, rule, summary, gap, comp, suffix=""):
        bk.add("order", oid, code, rule, summary, ev, [(Dim.ACCOUNTING, gap, comp, "settlement - booked")], 0,
               obligation=("correct_books", "merchant_finance", gap, False, True), suffix=suffix)

    fee = -act.get("payment_fee", 0)
    booked = ar.get("fee_booked_vnd") or 0
    if fee and booked != fee:
        stale = None
        pay = a.ok_captures[0] if a.ok_captures else None
        if pay and f.contract_id:
            cur = next((c for c in policy.contracts if c.contract_id == f.contract_id), None)
            for v in policy.versions_of_rail(ix.merchant_id, cur.provider_code, cur.method_code, cur.rail_code):
                if v.contract_id != cur.contract_id and -expected_components(o, v, f.paid_amount_vnd or 0)["payment_fee"] == booked:
                    stale = v
        if booked == 0:
            acc("FEE_NOT_ACCRUED", "BK-FEE-01", "settlement fee not booked", fee, "payment_fee")
        elif stale is not None:
            bk.add("order", oid, "STALE_FEE_SCHEDULE", "BK-FEE-02",
                   "books use a fee from another contract version of the same rail", ev + [f"contracts:{stale.contract_id}"],
                   [(Dim.ACCOUNTING, fee - booked, "payment_fee", "settlement - booked")], 0,
                   obligation=("correct_books", "merchant_finance", fee - booked, False, True),
                   details={"booked_contract": stale.contract_id, "effective_contract": f.contract_id})
        else:
            acc("ENG_BOOKS_MISMATCH", "BK-GEN-01", "fee booked differs from settlement", fee - booked, "payment_fee",
                "payment_fee")
    for comp, col, code in (("commission", "commission_booked_vnd", "COMMISSION_NOT_ACCRUED"),
                            ("withholding", "withholding_booked_vnd", "WITHHOLDING_NOT_ACCRUED"),
                            ("shipping_fee", "shipping_expense_booked_vnd", None)):
        actual = -act.get(comp, 0)
        b = ar.get(col) or 0
        if actual and b != actual:
            if b == 0 and code:
                acc(code, "BK-" + comp.upper()[:4], f"{comp} on the payout not booked", actual, comp)
            else:
                acc("ENG_BOOKS_MISMATCH", "BK-GEN-01", f"{comp} booked differs from settlement", actual - b, comp, comp)
    sub = act.get("platform_subsidy", 0)
    if sub > 0 and (ar.get("liability_3387_vnd") or 0) > 0:
        acc("PLATFORM_SUBSIDY_MISSING", "BK-SUB-01", "platform subsidy received but parked in 3387 instead of revenue",
            ar.get("liability_3387_vnd"), "platform_subsidy")
    ref = -act.get("refund", 0)
    if ref and a.refunds_completed and (ar.get("revenue_511_vnd") or 0) > 0:
        acc("REFUND_NOT_SYNCED", "BK-REF-01", "refund completed and deducted from payout, revenue not reversed",
            ref, "refund")


# ---------------------------------------------------------------------------- cash drawer
def _cash_drawer(bk: _Book, ctx, ix: MatchIndex, has, missing) -> None:
    if not ix.cash_days:
        return
    cfg = ctx.engine_config
    by_day: dict[date, list[Record]] = defaultdict(list)
    for oid, o in ix.orders.items():
        pay, ok = primary_capture(ix, oid)
        if pay and ok and pay.get("method_code") in cfg.self_custody_methods:
            t = pay.get("completed_at") or pay.get("initiated_at")
            by_day[t.date()].append(o)
    for day, rec in sorted(ix.cash_days.items()):
        var = rec.get("variance_vnd")
        if var is None or var >= 0:
            continue
        if not has["cash_drawer"]:
            continue
        orders = by_day.get(day, [])
        ev = [f"cash_drawer_daily:{rec.key}"]
        if orders:
            # sandbox reporting convention: largest payable, tie -> largest order id
            target = max(orders, key=lambda o: (o.get("customer_payable_vnd") or 0, o.key))
            bk.add("order", target.key, "CASH_DRAWER_SHORT", "DX-CASH-01",
                   f"cash count short on {day.isoformat()}; reported on the largest cash order of the day",
                   ev + [f"sales_orders:{target.key}"], [(Dim.SHORTFALL, -var, "cash_drawer", "|variance|")], -var,
                   obligation=("recover_cash_shortage", "store", -var, False, True),
                   details={"business_date": day, "merchant_day": True})
        else:
            bk.add("merchant_day", f"{ix.merchant_id}:{day.isoformat()}", "CASH_DRAWER_SHORT", "DX-CASH-02",
                   "cash count short on a day without cash orders", ev,
                   [(Dim.SHORTFALL, -var, "cash_drawer", "|variance|")], -var,
                   obligation=("recover_cash_shortage", "store", -var, False, True))


# ---------------------------------------------------------------------------- order states
MONEY_PRECEDENCE = ("unknown", "excess", "realized_loss", "short", "misallocated", "unapplied", "in_transit",
                    "received", "no_capture")


def _finalize_states(bk: _Book, ix: MatchIndex, states: dict[str, dict], has) -> None:
    prio = {c: i for i, c in enumerate(bk.ctx.engine_config.primary_label_priority)}
    for oid in sorted(ix.orders):
        o = ix.orders[oid]
        st = states[oid]
        fs = bk.by_scope.get(f"order:{oid}", [])
        codes = {f.code for f in fs}
        if "CHARGEBACK" in codes or "CASH_DRAWER_SHORT" in codes:
            if st["money"] not in ("excess",):
                st["money"] = "realized_loss" if not st["unknown"] else st["money"]
        money = "unknown" if st["unknown"] else (st["money"] or "no_capture")
        exp = None
        if not st["unknown"]:
            exp = 0
            for f in fs:
                if f.is_exception and f.exposure_vnd is not None:
                    exp += f.exposure_vnd
        primary = min((f.code for f in fs), key=lambda c: prio.get(c, len(prio))) if fs else "NONE"
        books_codes = {"FEE_NOT_ACCRUED", "STALE_FEE_SCHEDULE", "COMMISSION_NOT_ACCRUED", "WITHHOLDING_NOT_ACCRUED",
                       "PLATFORM_SUBSIDY_MISSING", "REFUND_NOT_SYNCED", "ENG_BOOKS_MISMATCH"}
        if not has["books"] or oid not in ix.ar_by_order:
            books = "unknown"
        elif codes & books_codes:
            books = "mismatch"
        elif money == "in_transit":
            books = "pending_expected"
        else:
            books = "consistent"
        f = bk.d.expected[oid]
        a = bk.d.actuals[oid]
        verification = "needs_verification" if any(
            x.verification_status != "record_backed" or (x.code.startswith("ENG_") and x.code != "ENG_UNPAID_NO_CAPTURE")
            for x in fs) else "record_backed"
        bk.d.orders.append(OrderState(oid, ix.merchant_id, o.get("channel_code"), f, a.attributed_receipt_vnd, money,
                                      books, primary, exp, st["transit"], st["refund_gross"],
                                      tuple(sorted(x.finding_key for x in fs)), verification, st["recheck"]))
