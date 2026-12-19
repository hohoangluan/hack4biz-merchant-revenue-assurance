"""Compare frozen business expectations with Finora outputs. No AI, API server or persistent store."""
import os
import sys
from collections import Counter
from datetime import datetime

from .build import OUTPUT, ROOT, read_csv, write_csv
from .coverage import batch_totals

sys.path.insert(0, str(ROOT / "src"))

from backend.api.pipeline import run_pipeline
from backend.contracts.cases import case_refs
from backend.knowledge.api import build_knowledge
from backend.recovery.api import propose
from backend.resolution.api import sync_cases
from backend.shared_state.zones import InMemoryZoneStore

CUT = datetime.fromisoformat("2026-12-02T23:59:59+07:00")
PACKAGE = OUTPUT / "package"


def keyed(path):
    rows = read_csv(path)[1]
    result = {r["case_id"]: r for r in rows}
    if len(result) != len(rows):
        raise ValueError(f"Duplicate ID in {path}")
    return result


def observe(entry, store, package):
    rel = entry.release
    sync_cases(store, rel)
    proposals = [(set(case.finding_keys), propose(store, entry.context, rel, case.case_key, None, CUT,
                                                  dataset=package)) for case in case_refs(rel)]
    build_knowledge(store, entry.context, rel, CUT, dataset=package)
    view = store.get("Z11", "release_view", entry.merchant_id, "current")
    history = {h["order_id"]: h["outcome"] for h in view["historical_cases"]}
    return rel, proposals, history


def compare(row, observed, totals):
    rel, proposals, history = observed
    ids = row["order_ids"].split("|")
    sids = row["settlement_ids"].split("|") if row["settlement_ids"] else []
    by_id = {o.order_id: o for o in rel.orders}
    group = [by_id[oid] for oid in ids]
    order = group[0]
    keys = {k for o in group for k in o.finding_keys}
    findings = [f for f in rel.findings if f.finding_key in keys or f.scope_id in sids]
    codes = {f.code for f in findings}
    actions = [p for links, p in proposals if keys & links]
    amount = int(row["expected_vnd"])
    secondary = int(row["secondary_vnd"] or 0)
    exposure = sum(o.open_exposure_vnd or 0 for o in group)
    receipt = sum(o.attributed_receipt_vnd or 0 for o in group)
    quiet = all(o.primary_code == "NONE" and o.open_exposure_vnd == 0 for o in group)
    quiet &= not any(f.is_exception for f in findings) and not any(p.recoverable_vnd for p in actions)
    refunds = sum(p.recoverable_vnd or 0 for p in actions if p.action_code == "refund_customer")
    pending = history.get(order.order_id, {})
    facts = order.expected
    verification = sorted({t.kind for t in rel.verification_tasks
                           if t.target.split(":")[-1] in ids + sids})

    def proposed(action, value):
        return any(p.action_code == action and p.recoverable_vnd == value for p in actions)

    def result(ok, observed_values):
        detail = " | ".join(f"{name}={value}" for name, value in observed_values.items())
        return dict(**row, status="GAP" if ok is None else "PASS" if ok else "REVIEW",
                    observed=detail, codes="|".join(sorted(codes)) or order.primary_code,
                    exposure_vnd=exposure, attributed_receipt_vnd=receipt,
                    actions="|".join(f"{p.action_code}={p.recoverable_vnd}" for p in actions),
                    verification="|".join(verification),
                    evidence_lines_header_bank="|".join("/".join(map(str, totals[sid])) for sid in sids))

    check = row["check"]
    if check == "receipt":
        return result(quiet and receipt == amount and refunds == 0,
                      dict(receipt=receipt, proposed_refund=refunds))
    if check == "refund":
        due = order.customer_refund_gross_vnd
        return result((due, refunds) == (amount, amount), dict(customer_due=due, proposed_refund=refunds))
    if check == "pending":
        due = order.customer_refund_gross_vnd
        hold = any(p.action_code in ("wait_and_recheck", "request_evidence") for p in actions)
        return result((due, refunds) == (amount, secondary) and hold,
                      dict(customer_due=due, proposed_refund=refunds, hold=hold))
    if check == "netted":
        return result(exposure == amount and order.customer_refund_gross_vnd == 0
                      and not any(p.recoverable_vnd for p in actions),
                      dict(exposure=exposure, proposed_refund=refunds))
    if check == "batch":
        lines, header, bank = totals[sids[0]]
        if (header-bank, lines-header) != (amount, secondary):
            raise ValueError(f"Inconsistent fixture for {row['case_id']}")
        # Compare signed gaps at settlement level only. In v0.1.3 there is no
        # such finding. Do not credit the engine for the evaluator's arithmetic.
        reported = [f.exposure_vnd for f in findings if f.scope_id == sids[0] and f.is_exception]
        wanted = [v for v in (amount, secondary) if v]
        ok = None if not reported else Counter(reported) == Counter(wanted) and exposure == 0
        return result(ok, dict(raw_header_minus_bank=header-bank, raw_lines_minus_header=lines-header,
                               reported_batch_gaps=reported))
    if check == "reversal":
        tagged = any(b.label == "provider_debit" and b.amount_vnd == -amount
                     and any(s in b.basis for s in sids) for b in rel.bank_lines)
        return result(tagged and exposure == amount, dict(linked_reversal=tagged, exposure=exposure))
    if check == "period":
        period = -sum(a.amount_vnd for a in rel.allocations if a.layer == "settlement->period"
                      and any(a.source.key.startswith(s + "-") for s in sids))
        return result(quiet and (period, receipt) == (amount, secondary), dict(period=period, receipt=receipt))
    if check in ("claim_cod", "claim_payout"):
        return result(exposure == amount and proposed(check, amount), dict(exposure=exposure))
    if check in ("late_receipt", "open_history"):
        late = check == "late_receipt"
        expected = "later_receipt_unattributed" if late else "still_open"
        ok = pending.get("kind") == expected and pending.get("resolution_proven") is False
        ok &= (quiet and receipt == amount) if late else (exposure == amount and proposed("claim_cod", amount))
        return result(ok, dict(outcome=pending.get("kind"), proven=pending.get("resolution_proven")))
    if check == "wait":
        return result(order.transit_vnd == amount and exposure == 0 and proposed("wait_and_recheck", 0)
                      and str(order.recheck_on) == "2026-12-03",
                      dict(transit=order.transit_vnd, recheck=order.recheck_on))
    if check == "fee":
        fee = -facts.components["payment_fee"]
        return result(quiet and (receipt, facts.contractual_net_vnd, fee) == (amount, amount, secondary)
                      and str(facts.expected_payout_date) == "2026-10-16",
                      dict(fee=fee, net=facts.contractual_net_vnd, due=facts.expected_payout_date))
    if check in ("shipping_fee", "commission", "penalty_fee"):
        pair = {"shipping_fee": ("SHIPPING_OMITTED", "FEE_OVERCHARGE"),
                "commission": ("COMMISSION_NOT_ACCRUED", "PAYOUT_NETTING"),
                "penalty_fee": ("PAYOUT_NETTING", "FEE_OVERCHARGE")}[check]
        observed_amounts = {code: sum(o.amount_vnd or 0 for o in rel.obligations
                                     if keys.intersection(o.finding_keys) and o.basis.startswith(code + ":"))
                            for code in pair}
        cash = secondary if check == "commission" else amount + secondary
        return result(tuple(observed_amounts.values()) == (amount, secondary) and exposure == cash,
                      observed_amounts)
    if check in ("drawer", "drawer_tie", "balanced"):
        affected = [o.order_id for o in group if o.open_exposure_vnd]
        ok = exposure == amount
        if check == "drawer_tie":
            ok &= affected == [max(ids)] and "CASH_DRAWER_SHORT" in codes
        if check == "balanced":
            ok &= quiet
        return result(ok, dict(exposure=exposure, affected="|".join(affected)))
    if check == "subsidy":
        return result(exposure == amount and bool(verification or any(f.is_exception for f in findings)),
                      dict(exposure=exposure))
    if check in ("one_approver", "two_approvers"):
        approvers = [p.approval_requirement["approvers_required"] for p in actions
                     if p.action_code == "claim_payout" and p.recoverable_vnd == amount]
        return result(approvers == [1 if check == "one_approver" else 2], dict(approvers=approvers))
    raise ValueError(check)


def evaluate(package=PACKAGE):
    index = keyed(OUTPUT / "index.csv")
    answers = keyed(OUTPUT / "expected.csv")
    if index.keys() != answers.keys():
        raise ValueError("Fixture and expected IDs differ")
    run = run_pipeline(package, CUT, merchants={row["merchant_id"] for row in index.values()})
    if run.failures:
        raise RuntimeError(run.failures)
    store = InMemoryZoneStore()
    observed = {e.merchant_id: observe(e, store, package) for e in run.results}
    totals = batch_totals(package)
    return [compare({**row, **answers[key]}, observed[row["merchant_id"]], totals)
            for key, row in index.items()]


if __name__ == "__main__":
    os.environ["FINORA_AI_MODE"] = "off"
    results = evaluate()
    write_csv(OUTPUT / "results.csv", results[0].keys(), results)
    print(Counter(row["status"] for row in results))
    for row in results:
        if row["status"] != "PASS":
            print(row["case_id"], row["status"], row["observed"], row["actions"])
