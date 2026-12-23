"""Write the hard transfer cases as source packages. Run with python -B -m scripts.hard_cases.build."""
from collections import defaultdict

from ..merchant_scenarios.build import DAY, ROOT, at, day, source_tables, write_csv, write_package
from . import catalog, counter, incidents, sourced

OUTPUT = ROOT / 'datasets/hard-cases'
PACKAGE = OUTPUT / 'package'
SOURCED = ROOT / 'datasets/sourced-cases'
COUNTER = ROOT / 'datasets/counter-cases'
INCIDENTS = ROOT / 'datasets/incident-cases'
STATEMENT = 'data/bank_statement.csv'
MARKETS, GATEWAYS = ('SHOPEE', 'TIKTOK'), ('ONEPAY',)


def _shop(t, mid, contracts, name='Ca khó'):
    title = f'{name} {mid[-3:]}'
    account = 'TEST' + mid[-3:]
    t['merchants'].append(dict(merchant_id=mid, legal_name=title, trade_name=title, business_type='household',
        mst=f'TEST-{mid[-3:]}', industry_code='RETAIL', industry_name='Bán lẻ', city='Hà Nội', vat_registered=0,
        size_band='micro', bank_name='VPBank', bank_account_no=account, bank_account_name=title,
        onboarded_date='2026-08-01', channels='POS|WEB|SHOPEE|TIKTOK'))
    t['bank_accounts'].append(dict(merchant_id=mid, bank_name='VPBank', account_no=account, account_name=title,
        currency='VND', opening_date='2026-08-01', opening_balance_vnd=0))
    for rail, contract in contracts.items():
        t['merchant_provider_contracts'].append(dict(contract, merchant_id=mid, contract_id=f'HARD-{mid[-3:]}{rail and "-" + rail}'))


def _fee(rail, amount):
    """The fee of the simulated contracts: a carrier takes 1.5% and 11,000 đ, a marketplace its commission
    and payment fee, a card gateway 1.76%."""
    percent, fixed = {'': (0, 0), 'SHOPEE': (900, 0), 'TIKTOK': (1100, 0), 'ONEPAY': (176, 0)}.get(rail, (150, 11000))
    assert amount * percent % 10000 == 0
    return amount * percent // 10000 + fixed


def _order(t, mid, order, *, split_fee=False):
    number = len(t['sales_orders']) + 1
    oid, pid, d = f'ORD-7{number:04}', f'PAY-7{number:05}', day(order.day)
    keys = dict(order_id=oid, merchant_id=mid)
    market, card = order.rail in MARKETS, order.rail in GATEWAYS
    cod = bool(order.rail) and not market and not card
    channel = order.rail if market else order.channel
    ref, stamp = f'{channel}{order.key}', at(d, order.hour, order.minute)
    done = at(d + 2 * DAY if order.rail else d, order.hour + 1)
    fee = _fee(order.rail, order.amount)
    settled = order.refunded                # an older sale: paid out in full, then refunded
    t['sales_orders'].append(dict(**keys, channel_code=channel, channel_order_ref=ref, order_time=stamp,
        fulfillment_status='returned' if order.returned or order.refunded else 'delivered', promise_deliver_by=at(d + 4 * DAY, 18),
        delivered_at='' if order.returned else done, cancelled_at='',
        oms_payment_status='failed' if order.returned else 'paid' if market or card else 'cod_collected' if cod else 'pending_transfer',
        oms_settlement_status='settled' if settled else 'unsettled',
        oms_paid_amount_vnd=order.amount if order.rail and not order.returned else 0, currency='VND',
        gmv_vnd=order.amount, discount_merchant_vnd=0, discount_platform_vnd=0, shipping_customer_vnd=0,
        shipping_merchant_vnd=0, seller_basis_vnd=order.amount, customer_payable_vnd=order.amount, vat_rate_bps=0,
        vat_base_vnd=0, vat_amount_vnd=0, einvoice_status='not_required', customer_name=order.buyer.title(),
        ship_city=order.city, note=order.note))
    t['order_lines'].append(dict(line_id=f'{oid}-1', order_id=oid, sku='HARD-01', product_name='Hàng bán lẻ mô phỏng',
        qty=1, unit_price_vnd=order.amount, line_amount_vnd=order.amount))
    t['payments'].append(dict(**keys, payment_id=pid, channel_code=channel, provider_code=order.rail or 'BANK_TRANSFER',
        method_code='ESCROW' if market else 'CARD' if card else 'COD' if cod else 'TRANSFER', provider_txn_id=f'HARDTXN-{number:05}' if order.rail else '',
        provider_order_ref=ref, initiated_at=stamp, completed_at=done if market or card else '',
        status='failed' if order.returned else 'success' if market or card else 'collected_by_carrier' if cod else 'pending',
        amount_vnd=order.amount, fee_vnd=fee, net_vnd=order.amount - fee, payer_name=order.buyer,
        description='Tien giu tai san' if market else 'Thanh toan the' if card else 'Thu ho COD' if cod else 'Cho chuyen khoan'))
    if cod:
        t['cod_shipments'].append(dict(**keys, shipment_id=f'SHP-7{number:05}', carrier=order.rail, tracking_no=f'HARDVD{number:06}',
            picked_at=at(d, order.hour + 3), delivered_at='' if order.returned else done, cod_amount_vnd=order.amount,
            carrier_fee_vnd=order.returned or fee, expected_remit_date=d + 11 * DAY, remittance_status='pending', remitted_at=''))
    if settled:
        paid_out, sid = d + 5 * DAY, f'STL-7{number:04}'
        for line, (kind, amount) in enumerate((('sale', order.amount), ('payment_fee' if card else 'commission', -fee)), 1):
            t['settlement_lines'].append(dict(line_id=f'{sid}-{line:03}', settlement_id=sid, merchant_id=mid, provider_code=order.rail,
                channel_order_ref=ref, provider_txn_id=f'HARDTXN-{number:05}', line_type=kind, amount_vnd=amount, description=''))
        t['settlements'].append(dict(settlement_id=sid, merchant_id=mid, provider_code=order.rail, settlement_date=paid_out,
            status='paid', gross_credit_vnd=order.amount, gross_debit_vnd=fee, net_vnd=order.amount - fee,
            bank_reference=f'E2E{sid}', bank_account_no='TEST' + mid[-3:], paid_out_at=at(paid_out, 17, 30)))
        t['bank_statement'].append(dict(statement_line_id=f'BNK-6{number:05}', merchant_id=mid, bank_name='VPBank',
            account_no='TEST' + mid[-3:], booking_date=paid_out, value_date=paid_out, amount_vnd=order.amount - fee,
            counterparty=order.rail, description=f'PAYOUT {order.rail} {sid}', bank_ref=f'E2E{sid}', end_to_end_id=f'E2E{sid}'))
        t['refunds'].append(dict(**keys, refund_id=f'RFD-7{number:05}', payment_id=pid, provider_refund_id=f'HARDRF-{number:05}',
            requested_at=at(d + 9 * DAY, 9), completed_at=at(d + 10 * DAY, 9), status='completed', amount_vnd=order.amount,
            reason_code='CUSTOMER_RETURN', reason_text='Khach tra hang'))
    sold = 0 if order.returned else order.amount
    cost, banked = (fee if order.rail and sold else 0), order.amount - fee if settled else 0
    commission = -_charges(order)[0][1] if split_fee and market else 0      # the shop books the two fees apart
    t['ar_subledger'].append(dict(**keys, invoice_ar_vnd=sold, revenue_511_vnd=sold, vat_amount_vnd=0,
        fee_booked_vnd=cost - commission, commission_booked_vnd=commission, withholding_booked_vnd=0, shipping_expense_booked_vnd=0,
        bank_booked_vnd=banked, cash_booked_vnd=0, open_ar_vnd=sold - cost - banked, liability_3387_vnd=0, updated_at=done))
    entries = [('131', sold, 0), ('511', 0, sold)] if sold else []
    entries += [('642', cost - commission, 0), *([('6422', commission, 0)] if commission else []), ('131', 0, cost)] if cost else []
    entries += [('112', banked, 0), ('131', 0, banked)] if banked else []
    for line, (code, debit, credit) in enumerate(entries, 1):
        t['gl_journal'].append(dict(**keys, journal_id=f'HARDJ-{number:04}', line_no=line, posted_at=done,
            account_code=code, debit_vnd=debit, credit_vnd=credit, memo='Phải thu theo đơn'))
    if order.ticket:
        t['ops_tickets'].append(dict(**keys, ticket_id=f'TKT-7{number:04}', opened_at=at(d + DAY, 9),
            updated_at=at(d + DAY, 10), status='open', priority='medium', assigned_team='merchant_finance',
            symptom='Kiểm tra chuyển khoản', amount_claimed_vnd=0, latest_note=order.ticket))
    # What a credit is linked to: the payment, or the record of what the partner took off.
    return oid, f'SHP-7{number:05}' if order.returned else f'RFD-7{number:05}' if order.refunded else pid


def _history(t, mid, minutes):
    """Earlier counter sales of the shop, each paid by its own buyer, so the engine has booked every one of them."""
    for i, waited in enumerate(minutes):
        order = catalog.O(f'8{i:03}', f'KHACH QUEN {chr(65 + i)}', 41000 + 1000 * i, f'09-{3 + i:02}', 9 + i % 10, 'POS', minute=10)
        _order(t, mid, order)
        key, d = f'BNK-8{mid[-3:]}{i:02}', day(order.day)
        t['bank_statement'].append(dict(statement_line_id=key, merchant_id=mid, bank_name='VPBank', account_no='TEST' + mid[-3:],
            booking_date=d, value_date=d, amount_vnd=order.amount, counterparty=order.buyer, description='CK',
            bank_ref=f'HARDFT-{key[-5:]}', end_to_end_id='', transaction_at=at(d, order.hour, 10 + waited)))


def _charges(order):
    """The lines a marketplace takes off one sale: commission and payment fee, as its contract names them."""
    commission = order.amount * {'SHOPEE': 750, 'TIKTOK': 900}[order.rail] // 10000
    return ('commission', -commission), ('payment_fee', commission - _fee(order.rail, order.amount))


def _statement(t, mid, case, credit, key):
    """The partner's own statement of one credit: every sale after fees, then the lines that are no sale."""
    sid, d = f'STL-{key[4:]}', day(credit.day)
    lines = [(kind, amount, f'{order.rail}{order.key}', next(p['provider_txn_id'] for p in t['payments']
                                                           if p['merchant_id'] == mid and p['provider_order_ref'].endswith(order.key)), '')
             for order in case.orders for kind, amount in (('sale', order.amount), *_charges(order))]
    lines += [('adjustment', amount, '', '', text) for text, amount in case.statement]
    assert sum(line[1] for line in lines) == credit.amount
    for number, (kind, amount, ref, txn, text) in enumerate(lines, 1):
        t['settlement_lines'].append(dict(line_id=f'{sid}-{number:03}', settlement_id=sid, merchant_id=mid, provider_code=credit.payer,
            channel_order_ref=ref, provider_txn_id=txn, line_type=kind, amount_vnd=amount, description=text))
    gross = sum(line[1] for line in lines if line[1] > 0)
    t['settlements'].append(dict(settlement_id=sid, merchant_id=mid, provider_code=credit.payer, settlement_date=d, status='paid',
        gross_credit_vnd=gross, gross_debit_vnd=gross - credit.amount, net_vnd=credit.amount, bank_reference=f'E2E{sid}',
        bank_account_no='TEST' + mid[-3:], paid_out_at=at(d, 17, 30)))
    return f'E2E{sid}'


def generate(templates, cases):
    t, index, number = defaultdict(list), [], 0
    base = next(c for c in templates if c['rail_code'] == 'TRANSFER')
    terms = {'SHOPEE': dict(method_code='ESCROW', commission_bps=750, payment_fee_bps=150, sla_business_days=2),
             'TIKTOK': dict(method_code='ESCROW', commission_bps=900, payment_fee_bps=200, sla_business_days=3),
             'ONEPAY': dict(rail_code='CARD_DOM', method_code='CARD', percent_bps=176, sla_business_days=2)}
    cod = dict(rail_code='COD', method_code='COD', percent_bps=150, fixed_fee_vnd=11000, sla_business_days=7)
    for case in cases:
        mid = f'MCH-{case.shop}'
        if not any(row['merchant_id'] == mid for row in t['merchants']):
            rails = {order.rail for other in cases if other.shop == case.shop for order in other.orders if order.rail}
            _shop(t, mid, {'': base, **{rail: dict(base, provider_code=rail, **(dict(dict(rail_code=rail), **terms[rail]) if rail in terms else cod))
                                        for rail in sorted(rails)}}, 'Cửa hàng' if case.split == 'incident' else 'Ca khó')
        _history(t, mid, case.history)
        ids = {order.key: _order(t, mid, order, split_fee=case.split == 'incident') for order in case.orders}
        lines = {}
        for credit in case.credits:
            number += 1
            lines[credit.key] = key = f'BNK-7{number:05}'
            t['bank_statement'].append(dict(statement_line_id=key, merchant_id=mid, bank_name='VPBank',
                account_no='TEST' + mid[-3:], booking_date=day(credit.booked or credit.day), value_date=day(credit.booked or credit.day),
                amount_vnd=credit.amount, counterparty=credit.payer, description=credit.memo,
                bank_ref=f'HARDFT-{key[-5:]}', end_to_end_id=_statement(t, mid, case, credit, key) if case.statement else '', **({'transaction_at': at(day(credit.day), *map(int, credit.time.split(':')))} if credit.time else {})))
        target = case.answer[0][1] if case.answer else case.orders[0].key
        index.append(dict(case_id=case.code, kind=case.kind, split=case.split, group=case.group, merchant_id=mid,
            order_id=ids[target][0], answer='|'.join(f"{lines[c]}>{ids[o.lstrip('-')][1]}" for c, o in case.answer),
            why=case.why, lesson=case.lesson, **(dict(asks=case.asks, cites=case.cites) if case.split == 'incident' else {})))
    balances = defaultdict(int)
    t['bank_statement'].sort(key=lambda r: (r['merchant_id'], r['booking_date'], r['statement_line_id']))
    for row in t['bank_statement']:
        balances[row['merchant_id']] += row['amount_vnd']
        row['balance_after_vnd'] = balances[row['merchant_id']]
    return t, index


if __name__ == '__main__':
    manifest, tables = source_tables()
    fields, rows = tables[STATEMENT]
    timed = dict(tables, **{STATEMENT: ([*fields, 'transaction_at'], rows)})      # a statement that prints the minute
    for output, cases in ((OUTPUT, catalog.cases()), (SOURCED, sourced.cases()), (COUNTER, counter.cases()), (INCIDENTS, incidents.cases())):
        extra, index = generate(tables['reference/merchant_provider_contracts.csv'][1], cases)
        count = write_package(output / 'package', manifest, timed if output == COUNTER else tables, extra)
        write_csv(output / 'answers.csv', index[0].keys(), index)
        print(f'{len(index)} cases, {count} synthetic orders in {output}')
