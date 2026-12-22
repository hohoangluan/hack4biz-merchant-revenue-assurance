from types import SimpleNamespace

import pytest

from backend.api.pipeline import DEFAULT_DATASET
from backend.api.routes.investigation import routes as investigation_routes
from backend.api.routes.recovery import ReleaseBinding, routes as recovery_routes
from backend.api.routes.resolution import routes as resolution_routes
from backend.governance.identity import Principal
from backend.orchestrator.service import Orchestrator
from backend.shared_state.zones import InMemoryZoneStore


def test_route_handlers_use_scoped_principal_and_exact_proposal_binding(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    ctx, release = demo['MCH-018']
    mid, case_key = ctx.merchant_id, 'ORD-00047'
    accountant = Principal('acc-first', 'First Accountant', {mid: 'accountant'})
    other_store = Principal('acc-other', 'Other Accountant', {'other': 'accountant'})
    store = InMemoryZoneStore()
    api = SimpleNamespace(db=store._db, binding=demo.get, dataset=DEFAULT_DATASET, principal=lambda _: accountant,
                          workflow=Orchestrator(store._db, DEFAULT_DATASET))
    monkeypatch.setattr(ReleaseBinding, '__call__', lambda self, merchant: demo[merchant])
    handlers = {pattern.rsplit('/', 1)[-1]: handler for _, pattern, handler in
                investigation_routes(api) + recovery_routes(api) + resolution_routes(api)}
    with pytest.raises(PermissionError):
        handlers['propose']((mid, case_key), {}, {}, other_store)
    result = handlers['propose']((mid, case_key), {}, {}, accountant)['proposal']
    proposal_id = result['proposal_id']
    handlers['disposition']((mid, case_key), {}, {'disposition': 'confirmed', 'release_id': release.release_id},
                            accountant)
    approval = handlers['approve']((mid, proposal_id), {}, {'version': result['version']}, accountant)['approval']
    assert approval['proposal_id'] == proposal_id
    target = {'proposal_id': proposal_id, 'version': result['version']}
    handoff = handlers['handoff']((mid, case_key), {}, target, accountant)['handoff']
    assert handoff['simulated'] is True
    audit = handlers['audit']((mid, case_key), {}, {}, accountant)['audit']
    assert {row['action'] for row in audit} >= {'approval_recorded', 'proposal_validated', 'case_transition'}
