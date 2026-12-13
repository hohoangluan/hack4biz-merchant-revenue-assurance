"""Harvest policy facts and dated evidence from engine replay."""
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import date, datetime, time
from pathlib import Path
from statistics import median

from backend.contracts import KnowledgeItem
from backend.data_integration.time_slice import slice_snapshot
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.financial_intelligence.model import FinancialStateRelease, RunMode
from backend.policy_catalog.partners import load_partner_profiles
from backend.policy_catalog.playbooks import load_playbooks

from .cohort import CaseObservation, observations
from .profile import active_contracts, contract_source
from .settings import dataset_root
from .storage import identity


def policy_item(ctx: EvaluationContext, subject: dict[str, str | None], statement: str,
                refs: list[str], valid_from: str, valid_to: str | None = None, *, undated: bool = False) -> dict:
    key = identity("KNW", "policy", ctx.merchant_id, subject, refs, statement,
                   None if undated else valid_from, valid_to)
    return KnowledgeItem(key, ctx.merchant_id, "policy", subject, statement, "policy_source", refs,
                         "knowledge", None, "active", 0, valid_from, valid_to).to_dict()


def contract_items(ctx: EvaluationContext, as_of: datetime) -> list[dict]:
    result = []
    for term in active_contracts(ctx, as_of):
        sla = ctx.policy.sla.get((term.provider_code, term.method_code))
        subject = {"partner": term.provider_code, "method": term.method_code, "rail": term.rail_code}
        refs = [contract_source(term)]
        statement = (f"{term.provider_code}/{term.method_code}/{term.rail_code}: "
                     f"payout T+{term.sla_business_days} business days, cutoff {term.cutoff_hour}:00 local; "
                     f"fee {term.percent_bps} bps + {term.fixed_fee_vnd} VND, "
                     f"commission {term.commission_bps} bps, payment fee {term.payment_fee_bps} bps, "
                     f"withholding {term.withholding_bps} bps.")
        if sla:
            refs.append(f"sla_policies:{term.provider_code}|{term.method_code}")
            statement += f" SLA grace: {sla.grace_business_days} business days."
        result.append(policy_item(ctx, subject, statement, refs, term.effective_from.isoformat(),
                                  term.effective_to.isoformat() if term.effective_to else None))
    return result


def catalog_items(ctx: EvaluationContext, as_of: datetime, dataset: str | Path | None) -> list[dict]:
    """Join sandbox process metadata to only the merchant's pinned C12 subjects."""
    root = dataset_root(dataset)
    try:
        playbooks = load_playbooks(root)
        partners = load_partner_profiles(root)
    except FileNotFoundError:
        return []
    result = []
    for code, root_cause in sorted(ctx.policy.root_causes.items()):
        playbook = playbooks.get(code)
        if not playbook or playbook["default_action_vi"] != root_cause.default_action_vi:
            continue
        checks = ", ".join(playbook["preconditions"])
        evidence = ", ".join(playbook["evidence_checklist"])
        steps = " ".join(step["instruction"] for step in playbook["steps"])
        statement = f"Playbook {code}: {steps}"
        if checks:
            statement += f" Preconditions: {checks}."
        if evidence:
            statement += f" Evidence: {evidence}."
        if playbook["prohibitions"]:
            statement += f" Prohibitions: {', '.join(playbook['prohibitions'])}."
        refs = [f"{playbook['sources'][0]}#{code}", *playbook["sources"][1:]]
        result.append(policy_item(ctx, {"code": code}, statement, refs, as_of.isoformat(), undated=True))
    for term in active_contracts(ctx, as_of):
        partner = partners.get((term.provider_code, term.method_code))
        if not partner or term.rail_code not in partner.rails:
            continue
        subject = {"partner": term.provider_code, "method": term.method_code, "rail": term.rail_code,
                   "topic": "partner_process"}
        statement = (f"Sandbox partner process: {partner.claim_unit}; reference fields: "
                     f"{', '.join(partner.required_ids) or 'unknown'}. Claim window: {partner.claim_window}; "
                     f"response expectation: {partner.response_expectation}.")
        result.append(policy_item(ctx, subject, statement, [contract_source(term)], term.effective_from.isoformat(),
                                  term.effective_to.isoformat() if term.effective_to else None))
    return result


def replay(ctx: EvaluationContext, cutoff: datetime) -> tuple[EvaluationContext, FinancialStateRelease]:
    snapshot = slice_snapshot(ctx.snapshot, cutoff)
    policy = replace(ctx.policy, contracts=tuple(term for term in ctx.policy.contracts
                                                 if term.effective_from <= cutoff.date()))
    historical = replace(ctx, snapshot=snapshot, policy=policy, as_of=cutoff, run_mode=RunMode.REPLAY,
                         previous_release=None, verification_inputs=(), outcome_evidence_inputs=(),
                         governance_decisions=())
    return historical, evaluate(historical)


def historical_cohort(ctx: EvaluationContext, release: FinancialStateRelease, as_of: datetime,
                      horizon: date) -> tuple[list[CaseObservation], dict[tuple[str, str, str], dict]]:
    if as_of.date() < horizon:
        return [], {}
    cutoff = min(datetime.combine(horizon, time.max, as_of.tzinfo), as_of)
    historical, baseline = replay(ctx, cutoff)
    rows = [row for row in observations(historical, baseline) if row.is_exception]
    outcomes = _outcomes(ctx, baseline, release, rows, cutoff.date(), as_of.date())
    return rows, outcomes


def observation_key(row: CaseObservation) -> tuple[str, str, str]:
    return row.case_key, row.order_id or "", row.code


def _outcomes(ctx: EvaluationContext, baseline: FinancialStateRelease, release: FinancialStateRelease,
              rows: list[CaseObservation], horizon: date, as_of: date) -> dict[tuple[str, str, str], dict]:
    states = {state.order_id: state for state in release.orders}
    old_states = {state.order_id: state for state in baseline.orders}
    open_codes = {(item.scope_id, item.code) for item in release.findings if item.is_exception}
    lines = {row.key: row for row in ctx.snapshot.records("settlement_lines")}
    providers = {row.key: row.get("provider_code") for row in ctx.snapshot.records("settlements")}
    banks = {row.key: row.get("booking_date") for row in ctx.snapshot.records("bank_statement")}
    payouts = {item.target.key: item.source.key for item in release.allocations
               if item.layer == "bank->settlement" and item.target}
    dated: dict[str, list[tuple[date, str, str, str, str]]] = defaultdict(list)
    for allocation in release.allocations:
        if allocation.target is None or allocation.amount_vnd <= 0:
            continue
        line = lines.get(allocation.source.key) if allocation.layer == "settlement->order" else None
        if line:
            bank = payouts.get(line.get("settlement_id"))
        elif allocation.layer == "bank->order":
            bank = allocation.source.key
        else:
            continue
        day = banks.get(bank)
        if bank and day and horizon < day <= as_of:
            kind = line.get("line_type") if line else "transfer"
            ref = line.ref.short() if line else f"bank_statement:{bank}"
            partner = providers.get(line.get("settlement_id")) if line else None
            dated[allocation.target.key].append((day, kind, ref, bank, partner or ""))
    result = {}
    for row in rows:
        order_id = row.order_id or ""
        state = states.get(order_id)
        outcome = {"kind": "still_open", "days_to_resolve": None, "observed_by_as_of": as_of.isoformat(),
                   "source_refs": [], "resolution_proven": False}
        if state and (order_id, row.code) not in open_codes:
            candidates = sorted(dated[order_id])
            adjustments = [entry for entry in candidates if entry[1] == "adjustment" and entry[4] == row.partner]
            receipts = [entry for entry in candidates if entry[1] in {"sale", "transfer"}]
            if adjustments and (row.partner is not None):
                evidence = adjustments
                kind = "partner_adjusted"
            elif receipts and state.money_state == "received" and row.code in {
                "SETTLEMENT_LATE", "COD_NOT_REMITTED", "PROVIDER_HOLD",
            }:
                evidence = receipts
                kind = "self_arrived_after_days"
            else:
                evidence = []
                kind = "still_open"
            if evidence:
                arrival = evidence[-1][0]
                due = old_states[order_id].expected.due_with_grace or horizon
                outcome.update(kind=kind, days_to_resolve=max(0, ctx.policy.calendar.business_days_between(due, arrival)),
                               event_date=arrival.isoformat(), resolution_proven=True,
                               source_refs=sorted({ref for _, _, line_ref, bank, _ in evidence
                                                   for ref in (line_ref, f"bank_statement:{bank}")}))
        result[observation_key(row)] = outcome
    return result


def observed_items(ctx: EvaluationContext, baseline_rows: list[CaseObservation], outcomes: dict,
                   as_of: datetime, horizon: date, min_sample: int) -> list[dict]:
    grouped: dict[tuple, dict[tuple[str, str, str], CaseObservation]] = defaultdict(dict)
    for row in baseline_rows:
        grouped[tuple(row.subject.items())][observation_key(row)] = row
    result = []
    for fields, members in grouped.items():
        subject = dict(fields)
        sample = [outcomes[key] for key in members]
        counts = Counter(row["kind"] for row in sample)
        delays = [row["days_to_resolve"] for row in sample if row["kind"] == "self_arrived_after_days"]
        size = len(sample)
        statement = (f"Observed {counts['self_arrived_after_days']}/{size} later receipts with no intervention inferred, "
                     f"{counts['partner_adjusted']} partner adjustments, and "
                     f"{counts['still_open']} with no evidenced resolution by {as_of.date()}.")
        if delays:
            statement += f" Median observed delay: {median(delays):g} business days after grace."
        if size < min_sample:
            statement += " Small sample; not a basis for waiting."
        refs = sorted({ref for row in members.values() for ref in row.source_refs}
                      | {ref for row in sample for ref in row["source_refs"]})
        key = identity("KNW", "observed", ctx.merchant_id, subject, horizon)
        item = KnowledgeItem(key, ctx.merchant_id, "observed", subject, statement, "record_backed", refs,
                             "knowledge", None, "active", 0, as_of.isoformat()).to_dict()
        result.append({**item, "sample_size": size, "data_window": {"baseline": horizon.isoformat(),
                        "through": as_of.isoformat()}, "outcome_counts": dict(counts),
                       "median_arrival_business_days": median(delays) if delays else None,
                       "can_suggest_wait": size >= min_sample and bool(delays)})
    return sorted(result, key=lambda item: item["item_id"])
