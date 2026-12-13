from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from backend.api.routes.knowledge import routes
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
