from dataclasses import replace
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from backend.data_integration.models import Record, SourceRef
from backend.data_integration.service import ingest_package
from backend.data_integration.time_slice import slice_snapshot
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.financial_intelligence.model import Allocation, Ref
from backend.knowledge.alerts import detect_alerts, wilson_lower
from backend.knowledge.build import build_knowledge
from backend.knowledge.cohort import CaseObservation
from backend.knowledge.harvest import _outcomes, observation_key
from backend.knowledge.quality import coverage, precision_at_k
from backend.knowledge.retrieval import find_similar_cases, list_alerts, profile_at, search_knowledge
from backend.policy_catalog import build_policy
from backend.shared_state.zones import InMemoryZoneStore

PKG = Path(__file__).resolve().parents[3] / "H4B S1_Round 2_Topic 2_dataset" / "ai-merchant-revenue-assurance"
AS_OF = datetime.fromisoformat("2026-12-02T23:59:59+07:00")
RECEIVED = datetime.fromisoformat("2026-12-03T08:00:00+07:00")


@pytest.fixture(scope="module")
def btc():
    if not PKG.is_dir():
        pytest.skip("BTC dataset not present")
    snapshots = ingest_package(PKG, "KNOWLEDGE-TEST", RECEIVED,
                               merchants={"MCH-018", "MCH-011", "MCH-025"}).snapshots
    contexts = {key: EvaluationContext(snap, build_policy(snap), AS_OF) for key, snap in snapshots.items()}
    return {key: (ctx, evaluate(ctx)) for key, ctx in contexts.items()}


def test_snapshot_replay_omits_future_records_and_inherits_parent_time(btc):
    context, _ = btc["MCH-018"]
    cutoff = datetime.fromisoformat("2026-10-31T23:59:59+07:00")
    sliced = slice_snapshot(context.snapshot, cutoff)
    assert len(sliced.records("sales_orders")) < len(context.snapshot.records("sales_orders"))
    assert all(row.get("order_time") <= cutoff for row in sliced.records("sales_orders"))
    assert all(row.get("completed_at") is None or row.get("completed_at") <= cutoff
               for row in sliced.records("payments"))
    settlements = {row.key for row in sliced.records("settlements")}
    assert all(row.get("settlement_id") in settlements for row in sliced.records("settlement_lines"))
    assert sliced.snapshot_digest != context.snapshot.snapshot_digest


def observation(number: int, day: date, **fields) -> CaseObservation:
    row = CaseObservation(str(number), str(number), day.isoformat(), "PAY", "P", "WEB", "bank",
                          "provider", None, 0, False, [f"finding:{number}"])
    return replace(row, **fields)


def test_alert_boundaries():
    end = date(2026, 11, 30)
    recent = observation(1, end, amount_vnd=999_999)
    edge = observation(2, end - timedelta(days=29), amount_vnd=1)
    old = observation(3, end - timedelta(days=30))
    orders = {str(idx): "WEB" if idx < 10 else "POS" for idx in range(200)}
    assert detect_alerts("merchant", [recent, old], {}, end, "policy") == []
    alerts = detect_alerts("merchant", [recent, edge, old], orders, end, "policy")
    assert alerts == detect_alerts("merchant", [old, edge, recent], orders, end, "policy")
    assert {alert.type for alert in alerts} == {"recurring", "channel_concentration", "major_incident"}
    assert next(alert for alert in alerts if alert.type == "recurring").case_keys == ["1", "2"]
    no_sample = {key: value for key, value in orders.items() if key != "9"}
    assert "channel_concentration" not in {alert.type for alert in
                                           detect_alerts("merchant", [recent, edge], no_sample, end, "policy")}
    assert wilson_lower(0, 10) == pytest.approx(0)
    assert detect_alerts("merchant", [replace(recent, customer_money=True)], {}, end, "policy")[0].metric[
        "customer_money"]


def test_quality_treats_missing_slots_and_duplicate_hits_as_misses():
    assert precision_at_k(["hit", "hit"], {"hit"}, 3) == pytest.approx(1 / 3)
    assert coverage([[], ["hit"], []]) == pytest.approx(1 / 3)


def test_build_uses_real_releases_isolated_and_retry_safe(btc):
    store = InMemoryZoneStore()
    for merchant_id, (context, release) in sorted(btc.items()):
        result = build_knowledge(store, context, release, AS_OF)
        assert result["status"] == "ok", result
        assert build_knowledge(store, context, release, AS_OF) == result
        assert len(store.outbox(merchant_id, "KnowledgeUpdated")) == 1
        assert all(entry["version"] == 1 for entry in store.list("Z11", "item", merchant_id))
        items = search_knowledge(store, merchant_id, {}, AS_OF, 1000)
        observed = [item for item in items if item["tier"] == "observed"]
        assert observed and all(item["sample_size"] == sum(item["outcome_counts"].values()) for item in observed)
        assert all(item["tier"] in {"observed", "policy"} and not item["confirmed_by"] for item in items)
        assert not search_knowledge(store, merchant_id, {}, "2026-10-30", 1000)
        assert not search_knowledge(store, "other-merchant", {}, AS_OF, 1000)
        info = profile_at(store, merchant_id, AS_OF)
        assert info["business_type"] in {"household", "company"}
        assert all(row["masked_number"].startswith("****") for row in info["bank_accounts"])
        assert all(row.get("account_no") not in repr(info) for row in context.snapshot.records("bank_accounts"))
        alerts = list_alerts(store, merchant_id, AS_OF)
        print(merchant_id, {kind: sum(item.type == kind for item in alerts)
                            for kind in ("recurring", "channel_concentration", "major_incident")})
        print("recurring", [(item.subject, item.case_keys) for item in alerts if item.type == "recurring"])
        print("concentration", [(item.subject, item.metric["orders"], item.metric["exception_orders"],
                                 item.case_keys) for item in alerts if item.type == "channel_concentration"])
        print("outcomes", {kind: sum(row["outcome_counts"].get(kind, 0) for row in observed)
                           for kind in ("self_arrived_after_days", "partner_adjusted", "still_open")})
    assert find_similar_cases(store, "MCH-011", "ORD-00047", AS_OF, 5) == []
    matches = find_similar_cases(store, "MCH-018", "ORD-02186", AS_OF, 5)
    assert matches and len(matches) <= 5 and all(item.matched_features for item in matches)
    assert find_similar_cases(store, "MCH-018", "ORD-02186", "2026-10-30", 5) == []


def test_all_alert_types_have_real_dataset_examples(btc):
    store = InMemoryZoneStore()
    context, release = btc["MCH-018"]
    date_with_recurring = datetime.fromisoformat("2026-10-14T23:59:59+07:00")
    assert build_knowledge(store, context, release, date_with_recurring)["status"] == "ok"
    recurring = [row for row in list_alerts(store, "MCH-018", date_with_recurring) if row.type == "recurring"]
    assert any(row.subject["code"] == "SHIPPING_OMITTED" and row.case_keys == ["ORD-00394", "ORD-01107"]
               for row in recurring)

    for mid, alert_type in (("MCH-011", "major_incident"), ("MCH-025", "channel_concentration")):
        context, release = btc[mid]
        assert build_knowledge(store, context, release, AS_OF)["status"] == "ok"
        assert any(row.type == alert_type for row in list_alerts(store, mid, AS_OF))


def test_build_degrades_without_affecting_release(btc):
    class BrokenStore(InMemoryZoneStore):
        def get(self, *args, **kwargs):
            raise RuntimeError("storage failure")

    context, release = btc["MCH-011"]
    assert build_knowledge(BrokenStore(), context, release, AS_OF) == {
        "status": "degraded", "merchant_id": release.merchant_id, "reason": "RuntimeError",
    }
    assert release.integrity


def test_build_retries_outbox_and_expires_changed_contract_scope(btc):
    class RetryStore(InMemoryZoneStore):
        broken = True

        def emit(self, *args, **kwargs):
            if self.broken:
                raise RuntimeError("outbox failed")
            return super().emit(*args, **kwargs)

    ctx, release = btc["MCH-018"]
    store = RetryStore()
    mid = ctx.merchant_id
    assert build_knowledge(store, ctx, release, AS_OF)["status"] == "degraded"
    store.broken = False
    assert build_knowledge(store, ctx, release, AS_OF)["version"] == 1
    assert len(store.outbox(mid, "KnowledgeUpdated")) == 1
    original_items = search_knowledge(store, mid, {}, AS_OF, 1000)
    old_term = next(term for term in ctx.policy.contracts if term.effective_on(AS_OF.date()))
    old_ref = f"merchant_provider_contracts:{old_term.contract_id}"
    old_ids = {item["item_id"] for item in original_items if old_ref in item["source_refs"]}
    assert len(old_ids) >= 2
    new_term = replace(old_term, fixed_fee_vnd=old_term.fixed_fee_vnd + 100)
    new_policy = replace(ctx.policy, policy_id="POL-UPDATED-FEE", contracts=tuple(
        new_term if term.contract_id == old_term.contract_id else term for term in ctx.policy.contracts))
    new_ctx = replace(ctx, policy=new_policy, as_of=AS_OF + timedelta(seconds=1))
    assert build_knowledge(store, new_ctx, evaluate(new_ctx), new_ctx.as_of)["status"] == "ok"
    # Process metadata is unchanged but the fee term changes; its prior version is not searchable.
    old_fee = next(item for item in original_items if item["item_id"] in old_ids and "fee " in item["statement"])
    assert store.get("Z11", "item", mid, old_fee["item_id"])["status"] == "expired"
    assert old_fee in search_knowledge(store, mid, {}, AS_OF, 1000)


def test_later_outcomes_require_dated_receipts_and_the_same_adjusting_partner(btc):
    ctx, release = btc["MCH-018"]
    cutoff = date(2026, 10, 31)
    bank_day = date(2026, 11, 4)

    def record(collection: str, key: str, **fields) -> Record:
        ref = SourceRef("fixture", collection, key, ctx.merchant_id, "sha", "row:1", "1")
        return Record(collection, key, ctx.merchant_id, fields, ref)

    ctx = replace(ctx, snapshot=replace(ctx.snapshot, collections={
        "bank_statement": (record("bank_statement", "bank", booking_date=bank_day),),
        "settlements": (record("settlements", "payout", provider_code="P"),),
        "settlement_lines": (record("settlement_lines", "sale", settlement_id="payout", line_type="sale"),
                             record("settlement_lines", "adjust", settlement_id="payout", line_type="adjustment")),
    }))
    rows = [observation(1, cutoff, code="SETTLEMENT_LATE", amount_vnd=100),
            observation(2, cutoff, code="FEE_OVERCHARGE", amount_vnd=100),
            observation(3, cutoff, code="FEE_OVERCHARGE", partner="other")]
    template = release.orders[0]
    states = [replace(template, order_id=row.order_id, money_state="received",
                      expected=replace(template.expected, due_with_grace=cutoff)) for row in rows]
    allocations = [Allocation("bank->settlement", Ref("bank_statement", "bank"), Ref("settlements", "payout"),
                              300, "test")]
    for row, line in zip(rows, ("sale", "adjust", "adjust")):
        allocations.append(Allocation("settlement->order", Ref("settlement_lines", line),
                                      Ref("sales_orders", row.order_id), 100, "test"))
    baseline = replace(release, orders=states)
    settled = replace(release, orders=states, findings=[], obligations=[], allocations=allocations)
    seen = _outcomes(ctx, baseline, settled, rows, cutoff, bank_day)
    assert [seen[observation_key(row)]["kind"] for row in rows] == [
        "later_receipt_unattributed", "still_open", "still_open",
    ]
    assert seen[observation_key(rows[0])]["days_to_resolve"] is None
    assert "bank_statement:bank" in seen[observation_key(rows[0])]["source_refs"]
    assert not any(outcome['resolution_proven'] for outcome in seen.values())
    earlier = _outcomes(ctx, baseline, settled, rows, cutoff, bank_day - timedelta(days=1))
    assert all(outcome["kind"] == "still_open" for outcome in earlier.values())

def test_group_incident_counts_exposure_even_with_individual_incident():
    day = date(2026, 11, 30)
    rows = [observation(number, day, amount_vnd=amount) for number, amount in
            enumerate((1_000_000, 900_000, 900_000), 1)]
    alerts = detect_alerts('merchant', rows, {}, day, 'rules')
    assert sorted(item.metric['amount_vnd'] for item in alerts if item.type == 'major_incident') == [1_000_000, 2_800_000]
