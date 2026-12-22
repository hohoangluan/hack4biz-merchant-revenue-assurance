import json
from datetime import datetime, timedelta, timezone

import pytest

from backend.agents.fake import ScriptedLLM
from backend.shared_state.errors import VersionConflict
from backend.contracts import HumanDisposition
from backend.governance.identity import Principal
from backend.knowledge.lifecycle import (add_business_note, confirm, expire_due, expire_on_policy_change,
                                         item_history, record_disposition, reject, revise, submit_candidate, withdraw)
from backend.knowledge.quality import count_negative_transfer
from backend.knowledge.retrieval import list_items, search_knowledge
from backend.shared_state.zones import InMemoryZoneStore


def tomorrow():
    return datetime.now(timezone.utc) + timedelta(days=1)

def test_narrative_only_buyer_pii_is_not_persisted():
    store = InMemoryZoneStore()
    item = submit_candidate(store, 'shop', {'subject': {'code': 'PAY'},
                            'statement': 'Harper Example lives at 21 Private Drive'}, 'investigation')
    assert item.statement == '[redacted]'
    assert 'Private Drive' not in str(store.history('Z11', 'item', 'shop', item.item_id))


def test_ai_can_only_submit_and_named_accountant_confirms_current_version():
    store = InMemoryZoneStore()
    subject = {"code": "PAY", "partner": "gateway"}
    llm = ScriptedLLM({"investigation": [{"code": "PAY", "refs": ["finding:abc"],
                                          "statement": "Check the payout ledger", "tier": "verified",
                                          "status": "active", "confirmed_by": "AI"}]})
    reply = llm.complete("investigation", [], [], timeout=1)
    candidate = submit_candidate(store, "merchant", json.loads(reply["content"]), "investigation")
    assert (candidate.tier, candidate.status, candidate.confirmed_by) == ("hypothesis", "pending", None)
    assert candidate.source_refs == ["finding:abc"]
    assert not search_knowledge(store, "merchant", subject, tomorrow(), 5)
    with pytest.raises(PermissionError):
        confirm(store, "AI", candidate.item_id, candidate.version, merchant_id="merchant")
    with pytest.raises(PermissionError):
        outsider = Principal("outside", "Other tenant", {"other": "accountant"})
        confirm(store, outsider, candidate.item_id, candidate.version, merchant_id="merchant")
    accountant = Principal("accountant", "Accountant", {"merchant": "accountant"})
    item = confirm(store, accountant, candidate.item_id, candidate.version)
    assert item.tier == "verified" and item.confirmed_by == accountant.account_id
    with pytest.raises(VersionConflict):
        confirm(store, accountant, item.item_id, candidate.version)
    edited = revise(store, accountant, item.item_id, item.version, {"statement": "Check the receipt first"})
    assert item_history(store, "merchant", item.item_id)[1]["status"] == "superseded"
    assert search_knowledge(store, "merchant", subject, tomorrow(), 5)[0]["version"] == edited.version
    assert [row["action"] for row in store.audit_trail("merchant", item.item_id)] == [
        "ConfirmKnowledge", "ReviseKnowledge",
    ]


def test_expiry_is_scoped_and_corrections_count_once():
    store = InMemoryZoneStore()
    accountant = Principal("accountant", "Accountant", {"merchant": "accountant"})
    one = add_business_note(store, accountant, "merchant",
                            {"subject": {"partner": "changed", "code": "PAY"}, "statement": "First note"})
    two = add_business_note(store, accountant, "merchant", {"subject": {"partner": "unchanged"},
                                                              "statement": "Second note"})
    one = confirm(store, accountant, one.item_id, one.version)
    two = confirm(store, accountant, two.item_id, two.version)
    cutoff = tomorrow()
    correction = HumanDisposition("case", "corrected", "BOOKS", "", accountant.account_id,
                                  cutoff.isoformat(), False)
    refs = [f"{one.item_id}@{one.version}"]
    assert record_disposition(store, accountant, "merchant", correction, refs) == [one.item_id]
    record_disposition(store, accountant, "merchant", correction, refs)
    assert count_negative_transfer(store, "merchant") == 1
    assert not search_knowledge(store, "merchant", one.subject, cutoff, 5)
    found = list_items(store, "merchant", cutoff, subject=one.subject)
    assert found[0]["needs_review"] and found[0]["negative_transfer_count"] == 1
    assert not found[0]["usable_as_context"]
    assert expire_on_policy_change(store, "merchant", "policy-2", changed_subjects=[{"partner": "changed"}],
                                   as_of=cutoff) == 1
    assert [row["item_id"] for row in search_knowledge(store, "merchant", two.subject, cutoff, 5)] == [two.item_id]
    previous = search_knowledge(store, "merchant", one.subject, cutoff - timedelta(hours=1), 5)
    assert not previous[0]["needs_review"]


def test_reject_context_authority_and_valid_to():
    store = InMemoryZoneStore()
    accountant = Principal("accountant", "Accountant", {"merchant": "accountant"})
    owner = Principal("owner", "Owner", {"merchant": "owner"})
    note = {"subject": {"topic": "constraint"}, "statement": "Keep one POS at the counter",
            "valid_to": tomorrow().isoformat()}
    with pytest.raises(PermissionError):
        add_business_note(store, accountant, "merchant", note)
    verified = add_business_note(store, owner, "merchant", note)
    verified = confirm(store, owner, verified.item_id, verified.version)
    candidate = submit_candidate(store, "merchant", note, "investigation")
    assert reject(store, owner, candidate.item_id, candidate.version).status == "rejected"
    cutoff = tomorrow() + timedelta(days=1)
    assert expire_due(store, "merchant", cutoff) == 1
    assert item_history(store, "merchant", verified.item_id)[-1]["status"] == "expired"


def test_note_is_pending_until_explicit_confirmation_and_can_be_withdrawn(monkeypatch):
    store = InMemoryZoneStore()
    actor = Principal("acct", "Accountant", {"shop": "accountant"})
    default = Principal("acct", "Accountant", {"shop": "accountant"}, explicit=False)
    subject = {"code": "COD_NOT_REMITTED", "partner": "GHN", "store_id": "A", "channel": "WEB"}
    now = datetime(2026, 10, 19, 10, tzinfo=timezone.utc)
    monkeypatch.setattr("backend.knowledge.lifecycle._clock", lambda: now)
    note = {"subject": subject, "statement": "Send waybill", "source_refs": [], "valid_to": "2026-10-31"}
    with pytest.raises(PermissionError):
        add_business_note(store, default, "shop", note)
    proposal = add_business_note(store, actor, "shop", note)
    assert proposal.status == "pending" and proposal.tier == "hypothesis" and proposal.confirmed_by is None
    assert proposal.source_refs == [f"note:{proposal.item_id}@1"]
    assert add_business_note(store, actor, "shop", note) == proposal
    assert not search_knowledge(store, "shop", subject, now, 1)
    with pytest.raises(PermissionError):
        confirm(store, default, proposal.item_id, proposal.version)
    with pytest.raises(ValueError):
        confirm(store, actor, proposal.item_id, proposal.version, edits={"subject": {"code": subject["code"]}})
    now += timedelta(days=1)
    approved = confirm(store, actor, proposal.item_id, proposal.version)
    assert approved.confirmed_by == actor.account_id and approved.valid_to == note["valid_to"]
    assert not search_knowledge(store, "shop", subject, "2026-10-19", 1)
    assert not search_knowledge(store, "shop", subject, "2026-11-01", 1)
    assert search_knowledge(store, "shop", subject, "2026-10-31T16:59:59+00:00", 1)
    assert not search_knowledge(store, "shop", subject, "2026-10-31T17:00:00+00:00", 1)
    for name, wrong in (("partner", "GHTK"), ("store_id", "B"), ("channel", "POS")):
        for query in ({**subject, name: wrong}, {**subject, name: None},
                      {key: value for key, value in subject.items() if key != name}):
            assert not search_knowledge(store, "shop", query, now, 1)
            assert not list_items(store, "shop", now, subject=query)
    assert not search_knowledge(store, "other", subject, now, 1)
    assert search_knowledge(store, "shop", subject, now, 1)[0]["version"] == approved.version
    now += timedelta(days=1)
    with pytest.raises(VersionConflict):
        withdraw(store, actor, proposal.item_id, proposal.version)
    retired = withdraw(store, actor, approved.item_id, approved.version)
    assert retired.invalidated_by == "withdrawn"
    assert not search_knowledge(store, "shop", subject, now, 1)
    assert search_knowledge(store, "shop", subject, "2026-10-20", 1)[0]["version"] == approved.version
    assert [row["action"] for row in store.audit_trail("shop", approved.item_id)] == [
        "AddBusinessNote", "ConfirmKnowledge", "WithdrawKnowledge"]


def test_old_feedback_cannot_hide_a_corrected_revision_or_approve_sourceless_text():
    store = InMemoryZoneStore()
    actor = Principal("acct", "Accountant", {"shop": "accountant"})
    note = {"subject": {"code": "PAY"}, "statement": "Check ledger"}
    missing = submit_candidate(store, "shop", note, "investigation")
    with pytest.raises(ValueError):
        confirm(store, actor, missing.item_id, missing.version)
    candidate = add_business_note(store, actor, "shop", note)
    approved = confirm(store, actor, candidate.item_id, candidate.version)
    correction = HumanDisposition("case", "corrected", "BOOKS", "", actor.account_id,
                                  datetime.now(timezone.utc).isoformat(), False)
    record_disposition(store, actor, "shop", correction, [f"{approved.item_id}@{approved.version}"])
    assert not search_knowledge(store, "shop", approved.subject, tomorrow(), 5)
    edited = revise(store, actor, approved.item_id, approved.version, {"statement": "Compare receipt and ledger"})
    assert search_knowledge(store, "shop", approved.subject, tomorrow(), 5)[0]["version"] == edited.version
