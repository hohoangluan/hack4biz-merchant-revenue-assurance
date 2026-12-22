"""Write the hard transfer cases as a source package. Run with python -B -m scripts.hard_cases.build."""
from collections import defaultdict

from ..merchant_scenarios.build import DAY, ROOT, at, day, source_tables, write_csv, write_package
from .catalog import cases

OUTPUT = ROOT / 'datasets/hard-cases'
PACKAGE = OUTPUT / 'package'


def _shop(t, mid, contract):
    title = f'Ca khó {mid[-3:]}'
    account = 'TEST' + mid[-3:]
    t['merchants'].append(dict(merchant_id=mid, legal_name=title, trade_name=title, business_type='household',
        mst=f'TEST-{mid[-3:]}', industry_code='RETAIL', industry_name='Bán lẻ', city='Hà Nội', vat_registered=0,
        size_band='micro', bank_name='VPBank', bank_account_no=account, bank_account_name=title,
        onboarded_date='2026-08-01', channels='POS|WEB'))
    t['bank_accounts'].append(dict(merchant_id=mid, bank_name='VPBank', account_no=account, account_name=title,
        currency='VND', opening_date='2026-08-01', opening_balance_vnd=0))
    t['merchant_provider_contracts'].append(dict(contract, merchant_id=mid, contract_id=f'HARD-{mid[-3:]}'))


def _order(t, mid, order):
    number = len(t['sales_orders']) + 1
    oid, d = f'ORD-7{number:04}', day(order.day)
    keys = dict(order_id=oid, merchant_id=mid)
    ref, stamp = f'{order.channel}{order.key}', at(d, order.hour, 20)
    done = at(d, order.hour + 1)
    t['sales_orders'].append(dict(**keys, channel_code=order.channel, channel_order_ref=ref, order_time=stamp,
        fulfillment_status='delivered', promise_deliver_by=at(d + DAY, 18), delivered_at=done, cancelled_at='',
        oms_payment_status='pending_transfer', oms_settlement_status='unsettled', oms_paid_amount_vnd=0, currency='VND',
        gmv_vnd=order.amount, discount_merchant_vnd=0, discount_platform_vnd=0, shipping_customer_vnd=0,
        shipping_merchant_vnd=0, seller_basis_vnd=order.amount, customer_payable_vnd=order.amount, vat_rate_bps=0,
        vat_base_vnd=0, vat_amount_vnd=0, einvoice_status='not_required', customer_name=order.buyer.title(),
        ship_city='Hà Nội', note=order.note))
    t['order_lines'].append(dict(line_id=f'{oid}-1', order_id=oid, sku='HARD-01', product_name='Hàng bán lẻ mô phỏng',
        qty=1, unit_price_vnd=order.amount, line_amount_vnd=order.amount))
    t['payments'].append(dict(**keys, payment_id=f'PAY-7{number:05}', channel_code=order.channel,
        provider_code='BANK_TRANSFER', method_code='TRANSFER', provider_txn_id='', provider_order_ref=ref,
        initiated_at=stamp, completed_at='', status='pending', amount_vnd=order.amount, fee_vnd=0, net_vnd=order.amount,
        payer_name=order.buyer, description='Cho chuyen khoan'))
    t['ar_subledger'].append(dict(**keys, invoice_ar_vnd=order.amount, revenue_511_vnd=order.amount, vat_amount_vnd=0,
        fee_booked_vnd=0, commission_booked_vnd=0, withholding_booked_vnd=0, shipping_expense_booked_vnd=0,
        bank_booked_vnd=0, cash_booked_vnd=0, open_ar_vnd=order.amount, liability_3387_vnd=0, updated_at=done))
    for line, (code, debit, credit) in enumerate((('131', order.amount, 0), ('511', 0, order.amount)), 1):
        t['gl_journal'].append(dict(**keys, journal_id=f'HARDJ-{number:04}', line_no=line, posted_at=done,
            account_code=code, debit_vnd=debit, credit_vnd=credit, memo='Phải thu theo đơn'))
    if order.ticket:
        t['ops_tickets'].append(dict(**keys, ticket_id=f'TKT-7{number:04}', opened_at=at(d + DAY, 9),
            updated_at=at(d + DAY, 10), status='open', priority='medium', assigned_team='merchant_finance',
            symptom='Kiểm tra chuyển khoản', amount_claimed_vnd=0, latest_note=order.ticket))
    return oid, f'PAY-7{number:05}'


def generate(templates):
    t, index = defaultdict(list), []
    contract = next(c for c in templates if c['rail_code'] == 'TRANSFER')
    for case in cases():
        mid = f'MCH-{case.shop}'
        if not any(row['merchant_id'] == mid for row in t['merchants']):
            _shop(t, mid, contract)
        ids = {order.key: _order(t, mid, order) for order in case.orders}
        lines = {}
        for credit in case.credits:
            lines[credit.key] = key = f"BNK-7{len(t['bank_statement']) + 1:05}"
            t['bank_statement'].append(dict(statement_line_id=key, merchant_id=mid, bank_name='VPBank',
                account_no='TEST' + mid[-3:], booking_date=day(credit.day), value_date=day(credit.day),
                amount_vnd=credit.amount, counterparty=credit.payer, description=credit.memo,
                bank_ref=f'HARDFT-{key[-5:]}', end_to_end_id=''))
        target = case.answer[0][1] if case.answer else case.orders[0].key
        index.append(dict(case_id=case.code, kind=case.kind, split=case.split, group=case.group, merchant_id=mid,
            order_id=ids[target][0], answer='|'.join(f'{lines[c]}>{ids[o][1]}' for c, o in case.answer),
            why=case.why, lesson=case.lesson))
    balances = defaultdict(int)
    t['bank_statement'].sort(key=lambda r: (r['merchant_id'], r['booking_date'], r['statement_line_id']))
    for row in t['bank_statement']:
        balances[row['merchant_id']] += row['amount_vnd']
        row['balance_after_vnd'] = balances[row['merchant_id']]
    return t, index


if __name__ == '__main__':
    manifest, tables = source_tables()
    extra, index = generate(tables['reference/merchant_provider_contracts.csv'][1])
    count = write_package(PACKAGE, manifest, tables, extra)
    write_csv(OUTPUT / 'answers.csv', index[0].keys(), index)
    print(f'{len(index)} cases, {count} synthetic orders in {PACKAGE}')
