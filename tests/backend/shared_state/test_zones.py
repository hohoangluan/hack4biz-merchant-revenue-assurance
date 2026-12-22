import pytest

from backend.shared_state.errors import VersionConflict
from backend.shared_state.zones import InMemoryZoneStore


def test_zone_authority_scope_and_history():
    store = InMemoryZoneStore()
    with pytest.raises(PermissionError):
        store.put('Z9', 'approval', 'shop', 'case', {}, 'recovery')
    store.put('Z9', 'approval', 'shop', 'case', {'items': []}, 'governance', 0)
    store.get('Z9', 'approval', 'shop', 'case')['items'].append('not persisted')
    with pytest.raises(VersionConflict):
        store.put('Z9', 'approval', 'shop', 'case', {}, 'governance', 0)
    assert store.history('Z9', 'approval', 'shop', 'case')[0]['payload'] == {'items': []}
    assert store.get('Z9', 'approval', 'other', 'case') is None
    assert store.list('Z9', 'approval', 'shop', 'ca')[0]['version'] == 1


def test_audit_and_events_are_merchant_local():
    store = InMemoryZoneStore()
    store.audit('shop', 'actor', 'decision', 'case', {})
    store.emit('Decision', 'shop', ['case'], {})
    assert len(store.audit_trail('shop', 'case')) == len(store.outbox('shop', 'Decision')) == 1
    assert not store.audit_trail('other') and not store.outbox('other')
