"""Regression examples from the merchant-scoped BTC releases, with no HTTP services."""
from dataclasses import replace
from datetime import datetime

import pytest

from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.contracts.cases import case_refs
from backend.presentation.evidence import evidence_for, source_summary
from backend.presentation.journey import OrderBook, case_detail

pytestmark = pytest.mark.dataset


@pytest.fixture(scope='module')
def books():
    cutoff = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
    result = run_pipeline(DEFAULT_DATASET, cutoff, {'MCH-003', 'MCH-005', 'MCH-011', 'MCH-015', 'MCH-018', 'MCH-020'})
    assert not result.failures
    return {row.merchant_id: OrderBook(row.context, row.release) for row in result.results}


def detail(book, key, partner):
    case = next(row for row in case_refs(book.release) if row.case_key == key)
    return case_detail(book, book.release, dict(case.to_dict(), partner=partner), None)


def test_cash_shortage_is_daily_not_an_allocated_receipt(books):
    book = books['MCH-015']
    info = book.info('ORD-00736')
    assert info['payments'][0]['amount_vnd'] == 293000
    assert info['received_vnd'] is None
    step = next(row for row in book.traces['ORD-00736'] if row.step == 'cash_drawer')
    assert step.actual_vnd == 263000 and step.status == 'diverged'


def test_partial_receipt_is_not_zero_and_only_recorded_funds_reach_the_bank(books):
    book = books['MCH-003']
    row = book.info('ORD-00512')
    assert row['payable_vnd'] == 85000 and row['received_vnd'] == 51000
    assert row['expected_net_vnd'] is None and row['payment_status'] == 'Đã thanh toán một phần'
    trace = {step.step: step for step in book.traces['ORD-00512']}
    assert trace['payment'].status == 'diverged' and trace['payment'].actual_vnd == 51000
    assert trace['bank'].actual_vnd == 51000 and trace['bank'].status == 'ok'
    assert not any('Khách hàng quyết toán' in step['label'] for step in book.journey('ORD-00512', 'Khách hàng'))


def test_absent_held_failed_and_unapplied_payments_do_not_create_fictitious_receipts(books):
    for mid, oid in [('MCH-003', 'ORD-02050'), ('MCH-020', 'ORD-00027'), ('MCH-018', 'ORD-00085')]:
        trace = {step.step: step for step in books[mid].traces[oid]}
        assert trace['payment'].actual_vnd is None
        assert trace['bank'].status == 'diverged'
        assert 'Chưa có báo có' in next(item for item in books[mid].journey(oid) if item['step'] == 'bank')['note']
    book = books['MCH-005']
    item = book.info('ORD-00242')
    assert item['money_state'] == 'unapplied' and item['received_vnd'] == 320000
    assert item['payments'][0]['status'] == 'pending'
    assert 'chờ gắn' in item['payment_status']


def test_unknown_coverage_does_not_imply_zero_or_consistent_books(books):
    book = books['MCH-003']
    original = book.states['ORD-02050']
    missing = replace(original, primary_code='ENG_COVERAGE_UNKNOWN', money_state='unknown',
                      books_state='unknown', attributed_receipt_vnd=None)
    copy = OrderBook(book.ctx, replace(book.release, orders=[missing]))
    assert copy.info(original.order_id)['received_vnd'] is None
    trace = {step.step: step for step in copy.traces[original.order_id]}
    assert all(trace[key].actual_vnd is None and trace[key].status == 'missing'
               for key in ('payment', 'bank', 'books'))


def test_cod_uses_carrier_events_and_never_presents_a_due_date_as_a_remittance(books):
    book = books['MCH-018']
    journey = {s['step']: s for s in book.journey('ORD-00249', 'Website')}
    assert journey['carrier_collection']['date'] == '2026-09-11'
    assert journey['carrier_remittance']['date'] == '2026-09-21'
    assert journey['carrier_remittance']['label'].startswith('J&T')
    assert book.info('ORD-00249')['bank_date'] == '2026-09-21'
    late = book.info('ORD-00047')
    assert late['carrier_fee_vnd'] == 17540 and late['expected_net_vnd'] == 418460
    assert late['remitted_at'] is None and late['received_vnd'] == 0
    info = book.info('ORD-02186')
    assert (info['due_date'], info['due_with_grace'], info['recheck_on']) == (
        '2026-12-02', '2026-12-03', '2026-12-04')
    transit = detail(book, 'ORD-02186', 'WEB')
    assert transit['owner_party'] == 'GHTK'
    step = next(s for s in transit['journey'] if s['step'] == 'carrier_remittance')
    assert step['status'] == 'wait' and step['date'] is None


def test_cash_and_platform_use_distinct_evidence(books):
    book = books['MCH-018']
    cash = book.info('ORD-02146')
    assert (cash['method_code'], cash['received_vnd'], cash['bank_date'], cash['due_date']) == (
        'CASH', 179000, None, None)
    cash_steps = {step['step'] for step in book.journey('ORD-02146')}
    assert 'bank' not in cash_steps and 'cash_drawer' in cash_steps
    platform = books['MCH-003'].info('ORD-02187')
    assert platform['payment_status'] == 'Sàn đã ghi nhận thanh toán'
    assert platform['payments'][0]['provider'] == 'GrabFood'
    assert platform['method_code'] == 'ESCROW' and platform['money_state'] == 'in_transit'


def test_duplicate_charge_shows_both_payments_and_routes_gross_refund_to_payments_team(books):
    book = books['MCH-011']
    case = detail(book, 'ORD-00373', 'customer')
    info = case['orders'][0]
    assert book.payment_provider('ORD-00373') == 'VNPAY'
    assert [p['id'] for p in info['payments']] == ['PAY-000368', 'PAY-000369']
    assert all(set(row) == {'id', 'txn_ref', 'at', 'status', 'amount_vnd', 'fee_vnd', 'net_vnd', 'provider',
                            'contract_id', 'contractual_fee_vnd', 'fee_assumed', 'settlement_lines'}
               for row in info['payments'])
    assert all(row['contract_id'] == 'CTR-0121' and row['contractual_fee_vnd'] == row['fee_vnd'] == 8193
               and row['fee_assumed'] is False and row['amount_vnd'] == 931000 and row['net_vnd'] == 922807
               for row in info['payments'])
    assert [(row['txn_ref'], row['settlement_lines']) for row in info['payments']] == [
        ('TXN-000362', ['STL-00203-001', 'STL-00203-002']),
        ('TXN-000363', ['STL-00203-003', 'STL-00203-004']),
    ]
    assert info['received_vnd'] == 1845614 and info['refunds'] == []
    assert 'VNPAY quyết toán' in [step['label'] for step in case['journey']]
    assert case['form']['party'] == 'Bộ phận thanh toán'
    assert all(value in case['form']['lines'][0] for value in ['931.000', 'TXN-000362', 'TXN-000363'])
    assert 'chỉ hoàn khoản thu trùng' in case['form']['message']
    refund = next(step for step in case['journey'] if step['step'] == 'refund')
    assert refund['status'] == 'bad' and '931.000' in refund['note']


def test_completed_refund_and_per_order_book_adjustments(books):
    book = books['MCH-015']
    refund = book.info('ORD-00055')['refunds'][0]
    assert set(refund) == {'id', 'at', 'status', 'amount_vnd'}
    assert refund['status'] == 'completed' and refund['amount_vnd'] == 407000
    trace = {step.step: step for step in book.traces['ORD-00055']}
    assert trace['refund'].status == trace['bank'].status == trace['settlement'].status == 'ok'
    assert trace['books'].status == 'diverged'
    case = detail(books['MCH-018'], 'BOOKS-FEE_NOT_ACCRUED', 'merchant_finance')
    assert case['orders'][0]['adjustment_vnd'] == 2042
    assert '2.042' in case['form']['lines'][0]
    grouped = detail(books['MCH-011'], 'BOOKS-STALE_FEE_SCHEDULE', 'merchant_finance')
    assert [row['adjustment_vnd'] for row in grouped['orders']] == [2940, 1324]
    assert '2.940' in grouped['form']['lines'][0] and '1.324' in grouped['form']['lines'][1]


def test_evidence_links_payment_batch_bank_and_ledger_without_source_text_or_account(books):
    book = books['MCH-011']
    payment = evidence_for(book, 'payments:PAY-000368')['detail']
    for part in ['TXN-000362', '14/09/2026 11:12:56', '931.000', '8.193', '922.807', 'STL-00203', 'BNK-000512']:
        assert part in payment
    assert 'TXN-000363' not in payment
    fee = evidence_for(book, 'settlement_lines:STL-00203-002')['detail']
    assert all(text in fee for text in ('Phí thanh toán', '-8.193', 'STL-00203', 'BNK-000512'))
    statement = evidence_for(book, 'bank_statement:BNK-000512')['detail']
    assert 'STL-00203' in statement and 'tổng cả lô' in statement
    raw = book.records['bank_statement:BNK-000512']
    assert all(raw.get(field) not in statement for field in ('account_no', 'counterparty', 'description')
               if raw.get(field))
    ledger_ref = next(ref for ref in books['MCH-018'].records if ref.startswith('ar_subledger:') and
                      ref.endswith('ORD-00315'))
    ledger = evidence_for(books['MCH-018'], ledger_ref)['detail']
    assert 'Phí đã ghi · 0 ₫' in ledger and 'Tiền gửi đã ghi · 113.958 ₫' in ledger
    assert 'Dòng sao kê · BNK-' in evidence_for(books['MCH-005'], 'payments:PAY-000238')['detail']
    assert 'TXN-000362' not in evidence_for(books['MCH-018'], 'payments:PAY-000368')['detail']
    assert 'Chưa có chứng từ' in evidence_for(book, 'bad:unknown')['detail']


def test_source_summary_uses_business_dates_and_distinguishes_attested_empty_from_missing(books):
    book = books['MCH-018']
    rows = {item['key']: item for item in source_summary(book.ctx, book.release)}
    assert len(rows) == 8
    assert rows['sales_orders']['count'] == 59
    assert (rows['sales_orders']['earliest'], rows['sales_orders']['latest']) == ('2026-09-01', '2026-12-01')
    assert rows['ar_subledger']['latest'] == '2026-12-01'
    assert rows['refunds']['available'] and rows['refunds']['count'] == 0
    assert rows['refunds']['earliest'] is None and rows['refunds']['latest'] is None
    coverage = {**book.release.coverage, 'refunds': dict(status='missing')}
    capabilities = {**book.release.capabilities, 'bank_absence': dict(available=False, reasons=['bank_statement:partial']),
                    'payout_absence': dict(available=False, reasons=['bank_statement:partial'])}
    limited = replace(book.release, coverage=coverage, capabilities=capabilities)
    restricted = {item['key']: item for item in source_summary(book.ctx, limited)}
    assert not restricted['refunds']['available'] and not restricted['bank_statement']['available']
    assert restricted['settlements']['available']
    with pytest.raises(ValueError):
        source_summary(books['MCH-011'].ctx, book.release)
