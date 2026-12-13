import json
from datetime import datetime, timedelta, timezone

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.db_client import VersionConflict
from backend.contracts import HumanDisposition
from backend.governance.identity import Principal
from backend.knowledge.lifecycle import (add_business_note, confirm, expire_due, expire_on_policy_change,
                                         item_history, record_disposition, reject, revise, submit_candidate)
from backend.knowledge.quality import count_negative_transfer
from backend.knowledge.retrieval import search_knowledge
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
    cutoff = tomorrow()
    correction = HumanDisposition("case", "corrected", "BOOKS", "", accountant.account_id,
                                  cutoff.isoformat(), False)
    refs = [f"{one.item_id}@{one.version}"]
    assert record_disposition(store, accountant, "merchant", correction, refs) == [one.item_id]
    record_disposition(store, accountant, "merchant", correction, refs)
    assert count_negative_transfer(store, "merchant") == 1
    found = search_knowledge(store, "merchant", {"code": "PAY"}, cutoff, 5)
    assert found[0]["needs_review"] and found[0]["negative_transfer_count"] == 1
    assert expire_on_policy_change(store, "merchant", "policy-2", changed_subjects=[{"partner": "changed"}],
                                   as_of=cutoff) == 1
    assert [row["item_id"] for row in search_knowledge(store, "merchant", {}, cutoff, 5)] == [two.item_id]
    previous = search_knowledge(store, "merchant", {"code": "PAY"}, cutoff - timedelta(hours=1), 5)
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
    candidate = submit_candidate(store, "merchant", note, "investigation")
    assert reject(store, owner, candidate.item_id, candidate.version).status == "rejected"
    cutoff = tomorrow() + timedelta(days=1)
    assert expire_due(store, "merchant", cutoff) == 1
    assert item_history(store, "merchant", verified.item_id)[-1]["status"] == "expired"
