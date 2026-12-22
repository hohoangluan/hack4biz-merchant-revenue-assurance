"""Static L2 dependency and ownership fences plus outbox wiring checks."""
import ast
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from backend.orchestrator.events import EVENTS
from backend.orchestrator.service import Orchestrator
from backend.shared_state.zones import INTERNAL_ZONE_OWNERS, InMemoryZoneStore, ZONE_OWNERS

ROOT = Path(__file__).resolve().parents[3]
BACKEND = ROOT / 'src/backend'

ALLOWED = {
    'common': set(),
    'data_integration': {'common'},
    'financial_intelligence': {'common', 'contracts', 'data_integration', 'policy_catalog'},
    'investigation': {'agents', 'common', 'contracts', 'data_integration', 'financial_intelligence',
                      'governance', 'knowledge', 'policy_engine', 'shared_state'},
    'recovery': {'agents', 'common', 'contracts', 'data_integration', 'financial_intelligence',
                 'governance', 'investigation', 'knowledge', 'policy_engine', 'resolution', 'shared_state'},
    'resolution': {'agents', 'common', 'contracts', 'financial_intelligence', 'governance', 'policy_catalog', 'shared_state'},
    # A rule-based review. It has no path to a model.
    'channel_review': {'common', 'contracts', 'financial_intelligence', 'governance', 'policy_catalog', 'shared_state'},
    'shared_state': {'common', 'data_integration'},
    'orchestrator': {'agents', 'common', 'data_integration', 'financial_intelligence', 'governance',
                     'investigation', 'knowledge', 'channel_review', 'recovery', 'resolution', 'shared_state'},
    'governance': {'agents', 'contracts', 'shared_state'},
    # No 'agents' and no 'policy_intake': a lookup is code, and reads documents only as approved Z9 rows.
    'policy_engine': {'common', 'contracts', 'financial_intelligence', 'governance', 'policy_catalog'},
    'policy_intake': {'agents', 'common', 'governance', 'policy_catalog', 'shared_state'},
    'policy_catalog': {'common', 'contracts', 'data_integration'},
    'presentation': {'policy_engine', 'agents', 'common', 'contracts', 'financial_intelligence', 'governance',
                     'investigation', 'knowledge', 'channel_review', 'orchestrator', 'resolution'},
    'knowledge': {'agents', 'common', 'contracts', 'data_integration', 'financial_intelligence',
                  'governance', 'policy_catalog', 'shared_state'},
    'contracts': {'data_integration', 'financial_intelligence'},
    'agents': {'contracts', 'shared_state'},
    'api': {'policy_engine', 'policy_intake', 'agents', 'cli', 'common', 'data_integration', 'financial_intelligence',
            'governance', 'investigation', 'knowledge', 'channel_review', 'orchestrator', 'policy_catalog', 'presentation',
            'recovery', 'resolution', 'shared_state'},
    'cli': {'common', 'data_integration', 'financial_intelligence', 'policy_catalog'},
    '__init__': set(),
}

L2_ZONE_OWNERS = {
    'Z1': ('C01', 'data_integration'), 'Z2': ('C12', 'policy_catalog'),
    'Z3': ('C02', 'financial_intelligence'), 'Z4a': ('C03', 'investigation'),
    'Z4b': ('C04', 'investigation'), 'Z5': ('C05', 'recovery'), 'Z6': ('C06', 'resolution'),
    'Z7a': ('C07', 'channel_review'), 'Z7b': ('C07', 'channel_review'), 'Z7c': ('C10', 'orchestrator'),
    'Z8': ('C13', 'orchestrator'), 'Z9': ('C11', 'governance'), 'Z10': ('C10', 'orchestrator'),
    'Z11': ('C14', 'knowledge'),
}

PRODUCER_PACKAGE = {
    'C02': 'financial_intelligence', 'C03': 'investigation', 'C04': 'investigation',
    'C05': 'recovery', 'C06': 'resolution', 'C10': 'orchestrator', 'C11': 'governance', 'C14': 'knowledge',
}


def backend_trees():
    for path in sorted(BACKEND.rglob('*.py')):
        relative = path.relative_to(BACKEND)
        yield relative, relative.parts[0] if len(relative.parts) > 1 else relative.stem, ast.parse(
            path.read_text(encoding='utf-8-sig'), filename=str(relative))


def imports(node):
    if isinstance(node, ast.Import):
        return [item.name for item in node.names]
    if isinstance(node, ast.ImportFrom) and not node.level:
        if node.module == 'backend':
            return ['backend.' + item.name for item in node.names]
        return [node.module]
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {'import_module', '_optional'}
            and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
        return [node.args[0].value]
    return []


def test_package_dependencies_follow_l2():
    violations = []
    for relative, source, tree in backend_trees():
        for node in ast.walk(tree):
            for name in imports(node):
                if not name or not name.startswith('backend.'):
                    continue
                target = name.split('.')[1]
                if (target not in ALLOWED[source] | {source} or
                        source == 'recovery' and target == 'resolution' and name != 'backend.resolution.queries'):
                    violations.append(f'{relative}:{node.lineno} -> {name}')
    assert not violations, '\n'.join(violations)


def test_policy_engine_imports_no_model_or_network_code():
    banned = {'http', 'socket', 'urllib', 'requests', 'httpx', 'openai', 'google', 'anthropic'}
    gates = {'policy_gate', 'output_guard', 'decision_review'}  # C11 modules that call a model.
    found = []
    for relative, source, tree in backend_trees():
        if source not in ('policy_engine', 'policy_catalog'):
            continue
        for node in ast.walk(tree):
            for name in imports(node):
                parts = (name or '').split('.')
                members = {item.name for item in node.names} if isinstance(node, ast.ImportFrom) else set()
                if parts[0] in banned or parts[:2] == ['backend', 'agents'] or gates & {*parts, *members}:
                    found.append(f'{relative}:{node.lineno} -> {name}')
    assert not found, '\n'.join(found)


def test_zone_owners_match_c09_and_literal_writes_respect_them():
    spec = (ROOT / 'docs/components/c09-shared-state.md').read_text(encoding='utf-8')
    section = spec.split('### 3.3 Ownership', 1)[1].split('### ', 1)[0]
    declared = {zone: author for zone, author in re.findall(r'^\| (Z[0-9abc]+) \|[^|]+\|[^|]+\| (C\d+)', section, re.M)}
    assert declared == {zone: owner[0] for zone, owner in L2_ZONE_OWNERS.items()}
    assert ZONE_OWNERS == {zone: owner[1] for zone, owner in L2_ZONE_OWNERS.items()}
    owners = {**ZONE_OWNERS, **INTERNAL_ZONE_OWNERS}
    for relative, source, tree in backend_trees():
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if node.func.attr == 'put' and node.args and isinstance(node.args[0], ast.Constant):
                zone = node.args[0].value
                if zone in owners:
                    assert source == owners[zone], f'{relative}:{node.lineno} cannot write {zone}'
            if relative.parts[:2] == ('api', 'routes') or source == 'presentation' or relative.as_posix() == 'resolution/queries.py':
                if isinstance(node.func.value, ast.Name) and node.func.value.id == 'store':
                    assert node.func.attr not in {'put', 'emit', 'audit'}, f'{relative}:{node.lineno} writes state'


def test_registry_covers_overview_and_actual_outbox_producers():
    overview = (ROOT / 'docs/finora-system-overview.md').read_text(encoding='utf-8')
    table = overview.split('## 10. Component interaction', 1)[1].split('**Consistency rules:**', 1)[0]
    logical_names = {name for cell in re.findall(r'^\| ([A-Z]\w+.*?) \|', table, re.M)
                     if cell != 'Event / command' for name in cell.split(' (', 1)[0].split(' / ')}
    assert logical_names <= EVENTS.keys()
    emitted = set()
    for relative, source, tree in backend_trees():
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'emit'
                    and node.args and isinstance(node.args[0], ast.Constant)):
                name = node.args[0].value
                assert source == PRODUCER_PACKAGE[EVENTS[name].producer], (relative, name)
                emitted.add(name)
    assert {name for name, route in EVENTS.items() if route.delivery == 'outbox'} <= emitted | {
        'GoalsOrConstraintsChanged', 'StrategySelected',
    }
    assert all(route.consumers for route in EVENTS.values())


@pytest.mark.parametrize('name', [name for name, route in EVENTS.items() if route.delivery == 'outbox'])
def test_every_consumed_outbox_event_has_a_replay_safe_orchestrator_dispatch(monkeypatch, name):
    store = InMemoryZoneStore()
    workflow = Orchestrator(store._db, None)
    route = EVENTS[name]
    calls = []
    monkeypatch.setattr(workflow, route.handler, lambda ctx, release, event: calls.append(event['event']))
    store.emit(name, 'merchant', ['subject'], {})
    release = SimpleNamespace(merchant_id='merchant')
    workflow.drain(None, release)
    workflow.drain(None, release)
    assert calls == [name]
    assert len(store.list('Z10', 'event_receipt', 'merchant')) == 1
