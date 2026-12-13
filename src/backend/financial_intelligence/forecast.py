"""S02 Forecast: contractual net and expected payout date (Case Appendix A, C02 §4 S02).

Fee rounding: each fee component is rounded on its own with ``bps_fee`` and the
results are added (percent fee, fixed fee, marketplace payment fee, commission,
withholding). Verified against the 50-row practice set.
"""
from __future__ import annotations

from datetime import date, timedelta

from backend.common.money import bps_fee
from backend.data_integration.models import Record
from backend.policy_catalog import ContractTerm, PolicySnapshot

from .matching import CAPTURE_OK, MatchIndex
from .model import ExpectedFacts


def expected_components(order: Record, c: ContractTerm, paid: int) -> dict[str, int]:
    """Expected settlement components, signed from the merchant's view."""
    sb = order.get("seller_basis_vnd") or 0
    processing = bps_fee(paid, c.percent_bps) + c.fixed_fee_vnd + bps_fee(paid, c.payment_fee_bps)
    return {
        "sale": sb + (order.get("shipping_customer_vnd") or 0),
        "platform_subsidy": order.get("discount_platform_vnd") or 0,
        "payment_fee": -processing,
        "commission": -bps_fee(sb, c.commission_bps),
        "withholding": -bps_fee(sb, c.withholding_bps),
        "shipping_fee": -(order.get("shipping_merchant_vnd") or 0),
    }


def observed_fee(ix: MatchIndex, pay: Record) -> int | None:
    lines = [l for l in ix.lines_by_payment.get(pay.key, ()) if l.get("line_type") == "payment_fee"]
    if lines:
        return -sum(l.get("amount_vnd") for l in lines)
    return pay.get("fee_vnd")


def clock_time(order: Record, pay: Record):
    if pay.get("method_code") == "COD":
        return order.get("order_time"), "order_time"
    if pay.get("completed_at"):
        return pay.get("completed_at"), "completed_at"
    return pay.get("initiated_at"), "initiated_at"


def payout_dates(policy: PolicySnapshot, pay: Record, c: ContractTerm, t) -> tuple[date, date | None]:
    cal = policy.calendar
    sla = policy.cod_sla_business_days if pay.get("method_code") == "COD" else c.sla_business_days
    expected = cal.add_business_days(cal.base_day(t, c.cutoff_hour), sla)
    grace = policy.grace(pay.get("provider_code"), pay.get("method_code"))
    return expected, (cal.add_business_days(expected, grace) if grace is not None else None)

def first_overdue_date(grace_end: date) -> date:
    return grace_end + timedelta(days=1)


def primary_capture(ix: MatchIndex, order_id: str) -> tuple[Record | None, list[Record]]:
    caps = ix.captures(order_id)
    ok = [p for p in caps if p.get("status") in CAPTURE_OK]
    if ok:
        return ok[0], ok
    return (caps[0] if caps else None), []


def forecast_order(ix: MatchIndex, policy: PolicySnapshot, order: Record) -> ExpectedFacts:
    pay, ok = primary_capture(ix, order.key)
    if pay is None:
        return ExpectedFacts(order.key, False, "none", "no payment linked to the order")
    status = pay.get("status")
    t, t_basis = clock_time(order, pay)
    res = policy.resolve(ix.merchant_id, pay.get("provider_code"), pay.get("method_code"), t.date())
    eligible = status in CAPTURE_OK
    basis = {"success": "success", "collected_by_carrier": "carrier_collected"}.get(status, "none")
    if res.status != "resolved":
        return ExpectedFacts(order.key, False, basis, f"contract {res.status}: {res.reason}",
                             paid_amount_vnd=pay.get("amount_vnd"))
    paid = pay.get("amount_vnd") or 0
    assumptions: list[str] = []
    if len(res.candidates) == 1:
        c, rail_basis = res.candidates[0], "single_rail"
    else:
        obs = observed_fee(ix, pay)
        hits = [c for c in res.candidates if obs is not None
                and -expected_components(order, c, paid)["payment_fee"] == obs]
        if len(hits) == 1:
            c, rail_basis = hits[0], "fee_match"
        else:
            dom = [c for c in res.candidates if c.rail_code in policy.domestic_rail_codes]
            c = dom[0] if dom else res.candidates[0]
            rail_basis = "domestic_fallback"
            assumptions.append(f"rail not identified from observed fee; {c.rail_code} used for exposure (assumption)")
    comps = expected_components(order, c, paid)
    net = sum(comps.values())
    expected, due = payout_dates(policy, pay, c, t)
    f = ExpectedFacts(order.key, eligible, basis, None, c.contract_id, c.rail_code, rail_basis, paid, comps,
                      None, net, None, due, None, tuple(assumptions), time_basis=t_basis)
    if eligible:
        f.contractual_net_vnd = net if rail_basis != "domestic_fallback" else None
        f.expected_payout_date = expected
    else:
        # held / partial / failed / pending: no Appendix-A forecast; keep an internal schedule for held money
        f.reason = f"capture status {status}: no successful capture"
        f.due_with_grace = due if status == "held" else None
        f.investigation_payout_date = expected if status == "held" else None
        if status != "held":
            f.investigation_net_vnd = net if status == "partial" else None
    return f
