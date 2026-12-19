from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from backend.api.routes.knowledge import routes
from backend.api.routes import HttpError
from backend.governance.identity import Principal
from backend.shared_state.zones import InMemoryZoneStore


def test_alert_routes_scope_visibility_and_audited_escalation():
    store = InMemoryZoneStore()
    merchant_id = "merchant"
    accountant = Principal("accountant", "Accountant", {merchant_id: "accountant"})
    owner = Principal("owner", "Owner", {merchant_id: "owner"})
    outsider = Principal("outsider", "Other merchant", {"other": "owner"})
    day = datetime(2026, 11, 30, tzinfo=timezone.utc).isoformat()
    common = {"merchant_id": merchant_id, "subject": {}, "case_keys": ["case"], "threshold": {},
              "created_at": day, "escalated_to_owner_by": None}
    alerts = [{**common, "alert_id": "recurring", "type": "recurring", "metric": {}},
              {**common, "alert_id": "major", "type": "major_incident", "metric": {"customer_money": True}}]
    store.put("Z11", "release_view", merchant_id, "current", {"_effective_at": day, "alerts": alerts}, "knowledge")
    handlers = routes(SimpleNamespace(db=store._db))
    list_alerts = next(fn for verb, path, fn in handlers if verb == "GET" and path.endswith("/alerts"))
    escalate = next(fn for verb, path, fn in handlers if verb == "POST" and path.endswith("/escalate"))
    assert len(list_alerts((merchant_id,), {}, {}, accountant)["alerts"]) == 2
    assert [row["alert_id"] for row in list_alerts((merchant_id,), {}, {}, owner)["alerts"]] == ["major"]
    with pytest.raises(PermissionError):
        list_alerts((merchant_id,), {}, {}, outsider)
    with pytest.raises(PermissionError):
        escalate((merchant_id, "recurring"), {}, {}, owner)
    for _ in range(2):
        reply = escalate((merchant_id, "recurring"), {}, {}, accountant)
        assert reply["alert"]["escalated_to_owner_by"] == accountant.account_id
    assert len(list_alerts((merchant_id,), {}, {}, owner)["alerts"]) == 2
    assert len(store.audit_trail(merchant_id, "recurring")) == 1


def test_readers_only_see_active_context_and_consent_cannot_be_set_by_note():
    store = InMemoryZoneStore()
    handlers = routes(SimpleNamespace(db=store._db))
    notes = next(fn for verb, path, fn in handlers if path.endswith("/notes"))
    decide = next(fn for verb, path, fn in handlers if "confirm|" in path)
    read = next(fn for verb, path, fn in handlers if path.endswith("/knowledge"))
    manager = Principal("mgr", "Manager", {"shop": "manager"})
    accountant = Principal("acct", "Accountant", {"shop": "accountant"})
    body = {"subject": {"partner": "GHN", "code": "COD_NOT_REMITTED"}, "statement": "Include waybill"}
    for invalid in ({**body, "subject": {"topic": "financing_share"}}, {**body, "consent": True},
                    {**body, "source_refs": ["case:another-shop"]}):
        with pytest.raises(HttpError) as error:
            notes(("shop",), {}, invalid, accountant)
        assert error.value.status == 400
    assert not store.list("Z9", "consent", "shop")
    item = notes(("shop",), {}, body, accountant)["item"]
    key = item["item_id"]
    assert item["status"] == "pending" and not read(("shop",), {}, {}, manager)["items"]
    with pytest.raises(PermissionError):
        decide(("shop", key, "confirm"), {}, {"version": 1}, manager)
    decided = decide(("shop", key, "confirm"), {}, {"version": 1}, accountant)["item"]
    assert decided["status"] == "active" and read(("shop",), {}, {}, manager)["items"][0]["item_id"] == key
    decide(("shop", key, "withdraw"), {}, {"version": 2}, accountant)
    assert not read(("shop",), {}, {}, manager)["items"]
    with pytest.raises(PermissionError):
        read(("other",), {}, {}, manager)
