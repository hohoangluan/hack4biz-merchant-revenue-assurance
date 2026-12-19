"""Order lookup and evidence on real BTC releases via isolated HTTP services."""
import json
from urllib.parse import urlencode

import pytest

from backend.presentation.order_status import order_facts
from test_api import get, stack  # noqa: F401 - use the API and temporary SQLite fixture

pytestmark = pytest.mark.dataset


@pytest.fixture(scope='module')
def views(stack):
    selected = {}
    for mid in ('MCH-011', 'MCH-018'):
        status, payload = get(stack['url'], f'/api/merchants/{mid}/view')
        assert status == 200
        assert set(payload['stores']) == {mid}
        selected[mid] = payload['stores'][mid]
    return selected


def orders(stack, mid='MCH-011', **query):
    path = f'/api/merchants/{mid}/orders?' + urlencode(dict(size=200, **query))
    status, payload = get(stack['url'], path)
    assert status == 200 and payload['merchant_id'] == mid
    assert payload['total'] == len(payload['rows'])
    return payload['rows']


def test_order_states_reconcile_to_each_merchant_release(stack):
    releases = stack['api']._releases
    assert releases
    for mid, entry in releases.items():
        rows = order_facts(entry.context, entry.release, entry.view['cases']).values()
        store = entry.view['store']
        assert len(rows) == len(entry.context.snapshot.records('sales_orders')), mid
        for field, total in [('received_vnd', 'received'), ('transit_vnd', 'transit'), ('refund_due_vnd', 'refund')]:
            assert sum(row[field] or 0 for row in rows) == store[total], (mid, total)
        short = sum(row['amount_at_stake_vnd'] or 0 for row in rows
                    if row['money_state'] in ('short', 'realized_loss'))
        assert short == store['short'], mid
        for row in rows:
            if row['primary_code'] == 'CASH_DRAWER_SHORT':
                assert row['received_vnd'] is None, row['id']
            if row['primary_code'] == 'PARTIAL_PAYMENT':
                assert row['collected_vnd'] + row['amount_at_stake_vnd'] == row['payable_vnd'], row['id']
            if row['books_state'] == 'mismatch':
                assert row['book_issues'], row['id']


def test_marketplace_batch_is_not_order_revenue_and_a_paid_order_can_need_a_book_correction(views):
    facts = views['MCH-011']['orderFacts']
    item = facts['ORD-00799']
    assert item['method_code'] == 'ESCROW' and item['payments'][0]['status'] == 'success'
    assert item['collected_vnd'] == 1332000
    assert item['expected_net_vnd'] == item['received_vnd'] == 1248160
    batch, = item['settlements']
    assert (batch['id'], batch['bank_id'], batch['bank_amount_vnd']) == ('STL-00635', 'BNK-000525', 2712280)
    assert sum(line['amount_vnd'] for line in batch['lines']) == item['received_vnd']
    assert facts['ORD-00790']['received_vnd'] + item['received_vnd'] == batch['bank_amount_vnd']
    assert (item['money_state'], item['books_state']) == ('received', 'mismatch')
    assert item['components']['commission'] == -137200 and item['ledger']['commission_booked_vnd'] == 0
    assert item['books_gap_vnd'] == item['ledger']['open_ar_vnd'] == 137200
    assert item['case_key'] == 'BOOKS-COMMISSION_NOT_ACCRUED'
    assert [s['step'] for s in item['journey'] if s['status'] == 'bad'] == ['books']


def test_duplicate_charge_keeps_gross_refund_separate_from_excess_net_receipt(views):
    item = views['MCH-011']['orderFacts']['ORD-00373']
    assert item['primary_code'] == 'DUPLICATE_CAPTURE' and item['money_state'] == 'excess'
    assert [(row['txn_ref'], row['amount_vnd'], row['fee_vnd']) for row in item['payments']] == [
        ('TXN-000362', 931000, 8193), ('TXN-000363', 931000, 8193)]
    assert item['collected_vnd'] == 1862000 and item['payable_vnd'] == 931000
    assert item['received_vnd'] == 1845614 and item['expected_net_vnd'] == 922807
    assert item['refund_due_vnd'] == 931000 and not item['refunds']
    assert item['refund_balance']['transactions'] == [
        dict(payment_id='PAY-000369', provider_txn_id='TXN-000363', amount_vnd=931000)]
    assert item['settlements'][0]['bank_id'] == 'BNK-000512'


def test_cod_net_receivable_and_shipment_dates_come_from_carrier_records(views):
    item = views['MCH-018']['orderFacts']['ORD-00047']
    assert (item['carrier'], item['tracking_no'], item['primary_code']) == ('J&T', 'JNT00000002', 'COD_NOT_REMITTED')
    assert item['collected_vnd'] == 436000 and item['carrier_fee_vnd'] == 17540
    assert item['expected_net_vnd'] == item['amount_at_stake_vnd'] == 418460
    assert item['received_vnd'] == 0 and item['bank_date'] is None and item['remitted_at'] is None
    assert item['delivered_at'].startswith('2026-09-03') and item['due_date'] == '2026-09-14'
    assert item['due_with_grace'] == '2026-09-15'
    assert next(s for s in item['journey'] if s['step'] == 'carrier_collection')['date'] == '2026-09-03'


def test_penalty_is_an_explicit_settlement_line_on_an_on_time_delivery(views):
    item = views['MCH-011']['orderFacts']['ORD-00655']
    assert item['primary_code'] == 'PAYOUT_NETTING'
    assert item['delivered_at'] < item['promise_deliver_by']
    assert (item['expected_net_vnd'], item['received_vnd'], item['amount_at_stake_vnd']) == (146100, 131100, 15000)
    batch, = item['settlements']
    assert [(line['id'], line['amount_vnd']) for line in batch['lines'] if line['type'] == 'penalty'] == [
        ('STL-00513-006', -15000)]
    assert batch['bank_amount_vnd'] == 131100


@pytest.mark.parametrize('mid,query,expected', [
    ('MCH-011', 'txn-000363', {'ORD-00373'}),
    ('MCH-011', 'PAY-000368', {'ORD-00373'}),
    ('MCH-011', 'STL-00513-006', {'ORD-00655'}),
    ('MCH-011', 'BNK-000525', {'ORD-00790', 'ORD-00799'}),
    ('MCH-011', 'STL-00635', {'ORD-00790', 'ORD-00799'}),
    ('MCH-011', 'E2ESTL00635', {'ORD-00790', 'ORD-00799'}),
    ('MCH-011', 'BOOKS-COMMISSION_NOT_ACCRUED', {'ORD-00799'}),
    ('MCH-018', 'JNT00000002', {'ORD-00047'}),
    ('MCH-018', 'TXN-000363', set()),
])
def test_search_evidence_within_the_selected_merchant(stack, mid, query, expected):
    assert {row['id'] for row in orders(stack, mid, q=query)} == expected


def test_credited_orders_include_partially_settled_and_customer_money_once(stack, views):
    store = views['MCH-011']
    rows = orders(stack, state='credited')
    ids = {row['id'] for row in rows}
    assert len(rows) == len(ids) == 53
    assert ids == {row[0] for row in store['receivedRows']}
    assert sum(row['received'] for row in rows) == store['received'] == 48456219
    assert {'ORD-00799', 'ORD-00373', 'ORD-00655'} <= ids
    assert {row['id'] for row in orders(stack, state='refund_credited')} == {'ORD-00373', 'ORD-00700'}
    assert {row['id'] for row in orders(stack, state='books')} == {'ORD-00799', 'ORD-01255', 'ORD-01666'}
    assert not orders(stack, 'MCH-018', state='credited', q='ORD-00047')


def test_order_facts_and_sources_are_merchant_scoped_and_exclude_private_fields(stack, views):
    private = {'payer_name', 'customer_name', 'customer_phone_masked', 'account_no', 'bank_account_no',
               'counterparty', 'address', 'description', 'failure_reason', 'reason_text', 'balance_after_vnd'}
    for mid, store in views.items():
        ctx, _ = stack['api'].binding(mid)
        source_orders = ctx.snapshot.records('sales_orders')
        facts = store['orderFacts']
        assert len(facts) == store['orderCount'] == len(source_orders)
        assert set(facts) == {order.key for order in source_orders}
        sources = {item['key']: item for item in store['sourceSummary']}
        assert set(sources) == {'sales_orders', 'payments', 'settlements', 'bank_statement', 'ar_subledger',
                                'refunds', 'cod_shipments', 'cash_drawer_daily'}
        assert all(item['count'] == len(ctx.snapshot.records(key)) for key, item in sources.items())
        payload = json.dumps([facts, sources, orders(stack, mid)], ensure_ascii=False)
        assert not any(f'"{field}":' in payload for field in private)
        sensitive = {row.get(field) for source, fields in (
            ('sales_orders', ('customer_name', 'customer_phone_masked')),
            ('payments', ('payer_name',)), ('bank_statement', ('account_no',))) for row in ctx.snapshot.records(source)
                     for field in fields if row.get(field)}
        assert sensitive and not any(value in payload for value in sensitive)
    refunds = next(row for row in views['MCH-018']['sourceSummary'] if row['key'] == 'refunds')
    assert refunds['count'] == 0 and refunds['available']
    assert refunds['earliest'] is None and refunds['latest'] is None
