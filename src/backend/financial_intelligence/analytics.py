"""S06 Channel & partner analytics (C02 §4 S06). Observational only, no simulation."""
from __future__ import annotations

from collections import defaultdict

from backend.policy_catalog import PolicySnapshot

from .diagnosis import Diagnosis
from .forecast import primary_capture
from .matching import MatchIndex
from .model import Dim


def _pct(values: list[int], q: float) -> int | None:
    if not values:
        return None
    v = sorted(values)
    idx = max(0, min(len(v) - 1, int(round(q * (len(v) - 1)))))
    return v[idx]


def compute_metrics(ix: MatchIndex, diag: Diagnosis, policy: PolicySnapshot, as_of) -> dict:
    cal = policy.calendar
    groups: dict[str, dict] = defaultdict(lambda: {
        "orders": 0, "captured_vnd": 0, "received_orders": 0, "received_vnd": 0, "fee_vnd": 0, "fee_base_vnd": 0,
        "durations": [], "on_time": 0, "with_due": 0, "exception_orders": 0, "open_shortfall_vnd": 0,
        "open_excess_vnd": 0, "transit_vnd": 0, "ageing": {"0-5": 0, "6-20": 0, ">20": 0}})
    state_by_order = {s.order_id: s for s in diag.orders}
    fin_by_key = {f.finding_key: f for f in diag.findings}
    imp_by_finding: dict[str, list] = defaultdict(list)
    for i in diag.impacts:
        imp_by_finding[i.impact_key.rsplit(":", 2)[0]].append(i)

    for oid in sorted(ix.orders):
        pay, ok = primary_capture(ix, oid)
        if pay is None:
            continue
        g = groups[f"{pay.get('provider_code')}/{pay.get('method_code')}"]
        st = state_by_order[oid]
        a = diag.actuals[oid]
        f = diag.expected[oid]
        g["orders"] += 1
        g["captured_vnd"] += pay.get("amount_vnd") or 0
        if a.received_lines:
            g["received_orders"] += 1
            comps = a.components()
            g["received_vnd"] += sum(comps.values())
            g["fee_vnd"] += -comps.get("payment_fee", 0)
            # fee base = every capture whose money is in the received lines (duplicates included)
            g["fee_base_vnd"] += sum(p.get("amount_vnd") or 0 for p in a.ok_captures
                                     if p.key in a.components_by_payment) or (pay.get("amount_vnd") or 0)
            paid_days = sorted({ix.settlements[l.get("settlement_id")].get("settlement_date")
                                for l in a.received_lines if l.get("settlement_id") in ix.settlements} - {None})
            t = pay.get("completed_at") or pay.get("initiated_at")
            if paid_days and t:
                g["durations"].append(cal.business_days_between(t.date(), paid_days[0]))
                if f.due_with_grace:
                    g["with_due"] += 1
                    g["on_time"] += paid_days[0] <= f.due_with_grace
        fs = [fin_by_key[k] for k in st.finding_keys]
        if any(x.is_exception for x in fs):
            g["exception_orders"] += 1
        for x in fs:
            if not x.is_exception:
                continue
            for i in imp_by_finding.get(x.finding_key, ()):
                if i.dimension is Dim.SHORTFALL:
                    g["open_shortfall_vnd"] += i.amount_vnd or 0
                    due = x.details.get("due_with_grace")
                    if due:
                        late = cal.business_days_between(due, as_of)
                        g["ageing"]["0-5" if late <= 5 else "6-20" if late <= 20 else ">20"] += i.amount_vnd or 0
                elif i.dimension is Dim.EXCESS:
                    g["open_excess_vnd"] += i.amount_vnd or 0
        g["transit_vnd"] += st.transit_vnd or 0

    out = {}
    for k, g in sorted(groups.items()):
        d = g.pop("durations")
        out[k] = {**g,
                  "match_rate_count": round(g["received_orders"] / g["orders"], 4) if g["orders"] else None,
                  "effective_fee_bps": round(g["fee_vnd"] * 10000 / g["fee_base_vnd"], 1) if g["fee_base_vnd"] else None,
                  "settlement_bd_median": _pct(d, 0.5), "settlement_bd_p90": _pct(d, 0.9), "settlement_n": len(d),
                  "on_time_rate": round(g["on_time"] / g["with_due"], 4) if g["with_due"] else None,
                  "exception_rate": round(g["exception_orders"] / g["orders"], 4) if g["orders"] else None}
    non_sales: dict[str, dict] = defaultdict(lambda: {"count": 0, "amount_vnd": 0})
    for c in ix.bank_class.values():
        if not c.is_sales:
            non_sales[c.label]["count"] += 1
            non_sales[c.label]["amount_vnd"] += c.amount_vnd
    return {"by_provider_method": out, "non_sales_bank_lines": dict(sorted(non_sales.items())),
            "period_costs_vnd": sum(l.get("amount_vnd") for l in ix.period_lines)}
