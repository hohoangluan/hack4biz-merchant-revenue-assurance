"""A checklist item and the source field that answers it must never drift apart."""
from backend.data_integration.models import Record, SourceRef
from backend.data_integration.profiles import BTC_COLLECTIONS
from backend.policy_catalog.evidence import EVIDENCE_FIELDS, on_file
from backend.policy_catalog.partners import _PROCESS
from backend.policy_catalog.playbooks import _PLANS


def _asked():
    checklists = {name for plan in _PLANS.values() for name in plan['evidence_checklist']}
    return checklists | {name for ids, _ in _PROCESS.values() for name in ids}


def test_every_item_a_playbook_asks_for_says_where_it_lives():
    assert set(EVIDENCE_FIELDS) == _asked()


def test_every_mapped_field_exists_in_the_source_data():
    columns = {spec.name: set(spec.column_names) for spec in BTC_COLLECTIONS}
    missing = [(item, collection, field) for item, places in EVIDENCE_FIELDS.items()
               for collection, field in places if field not in columns.get(collection, ())]
    assert not missing


def _parcel(key, order, tracking_no):
    ref = SourceRef('t', 'cod_shipments', key, 'M', 'sha', 'row:1', 't@1')
    return Record('cod_shipments', key, 'M', dict(order_id=order, tracking_no=tracking_no), ref)


def _held(*rows, cited=()):
    return on_file({row.ref.short(): row for row in rows}, {'O1'}, set(cited), ('tracking_no', 'proof_of_delivery'))


def test_an_item_is_on_file_only_when_this_cases_own_records_carry_it():
    assert _held(_parcel('S1', 'O1', 'T1')) == {'tracking_no': ['cod_shipments:S1']}
    assert _held(_parcel('S2', 'OTHER', 'T2')) == {}
    assert _held(_parcel('S1', 'O1', 'T1'), _parcel('S3', 'O1', None)) == {}
    assert _held() == {}
