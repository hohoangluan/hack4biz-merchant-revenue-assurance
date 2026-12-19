"""The accountant's downloadable examples stay valid across formats and API changes."""
import base64
from pathlib import Path

import pytest

from backend.api.db_client import DatabaseClient
from backend.api.pipeline import publication_body
from backend.api.server import FinoraApi, serve
from backend.data_integration.merchant_files import SOURCES
from database.server import serve as serve_db
from test_case_flow import call
from test_refund_receipts import MID, _start, baseline  # noqa: F401


EXAMPLES = Path(__file__).resolve().parents[3] / 'docs/examples/merchant-import'
API = f'/api/merchants/{MID}/source-import/'
ORDER_PREFIX = 'DEMO-IMPORT-ORD-'
EXPECTED_ROWS = {
    'bank_statement': 1,
    'sales_orders': 3,
    'payments': 3,
    'cod_shipments': 1,
    'settlements': 1,
    'settlement_lines': 3,
    'ar_subledger': 3,
    'cash_drawer_daily': 1,
}


@pytest.fixture
def import_api(tmp_path, baseline, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
    database = serve_db(0, tmp_path / 'imports.sqlite', quiet=True, token='test-only')
    client = DatabaseClient(_start(database), token='test-only')
    server = None
    try:
        assert client.publish(MID, publication_body(baseline, None))
        api = FinoraApi(client, account_stores=((MID, 'owner'),))
        api.sync()
        api.seed_identities()
        server = serve(api, 0, quiet=True)
        yield client, _start(server)
    finally:
        for service in (server, database):
            if service is not None:
                service.shutdown()
                service.server_close()


@pytest.mark.parametrize('file_format', ['csv', 'xlsx'])
def test_examples_import_as_one_linked_release(import_api, file_format):
    client, url = import_api
    head = client.active_release(MID)
    files = []
    assert set(EXPECTED_ROWS) == set(SOURCES)
    for source, count in EXPECTED_ROWS.items():
        example = EXAMPLES / file_format / f'{source}.{file_format}'
        item = {'source': source, 'data': base64.b64encode(example.read_bytes()).decode('ascii')}
        status, result = call(url, API+'inspect', {'file': item})
        assert status == 200 and not result.get('errors'), result
        assert result['count'] == count
        assert result['sheets'] == ([source] if file_format == 'xlsx' else [])
        assert len(result['mapping']) == len(result['headers']), result
        assert {field['key'] for field in result['fields'] if field['required']} <= result['mapping'].keys()
        files.append(dict(item, mapping=result['mapping']))

    body = dict(files=files, cutoff='2026-12-02', release_id=head['release_id'])
    status, preview = call(url, API+'preview', body)
    assert status == 200 and preview['can_apply'], preview
    assert client.active_release(MID) == head
    assert {row['source']: row['counts'] for row in preview['summary']} == {
        source: {'add': count} for source, count in EXPECTED_ROWS.items()
    }
    orders = {row['order_id']: row['after'] for row in preview['changes'] if row['order_id'].startswith(ORDER_PREFIX)}
    assert set(orders) == {ORDER_PREFIX + suffix for suffix in ('01', '02', '03')}
    assert orders[ORDER_PREFIX + '01']['attributed_receipt_vnd'] == 396_000
    assert orders[ORDER_PREFIX + '03']['money_state'] == 'received'
    assert orders[ORDER_PREFIX + '03']['cash_collected_vnd'] == 220_000
    assert orders[ORDER_PREFIX + '02']['attributed_receipt_vnd'] == 0
    assert orders[ORDER_PREFIX + '02']['money_state'] == 'in_transit'

    command = dict(body, confirm=True, preview_id=preview['preview_id'])
    status, applied = call(url, API+'apply', command)
    assert status == 200 and applied['applied'], applied
    assert client.active_release(MID)['snapshot_version'] == head['snapshot_version'] + 1
    status, duplicate = call(url, API+'apply', command)
    assert status == 200 and duplicate['duplicate'], duplicate
