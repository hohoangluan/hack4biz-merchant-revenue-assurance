"""Show every sourced case on one page: the quote, the records rebuilt from it, the answer and what each reader did.

python -B -m scripts.hard_cases.pages
"""
from collections import defaultdict
import json

from ..merchant_scenarios.build import read_csv
from .build import SOURCED

BASIS = {'source_confirms': 'trang nguồn nêu nguyên nhân', 'source_open': 'trang nguồn nói chưa đủ căn cứ',
         'team_variant': 'biến thể do nhóm đặt từ cùng tình huống'}
DID = {'correct': 'đúng', 'left_open': 'để ngỏ, chưa giải', 'wrong': 'GHÉP SAI'}


def money(value):
    return f'{int(value):,}'.replace(',', '.') + ' đ'


def cell(text):
    return ' '.join(str(text or '').split()).replace('|', '/')


def table(name):
    rows = defaultdict(list)
    for row in read_csv(SOURCED / f'package/data/{name}.csv')[1]:
        rows[row['merchant_id']].append(row)
    return rows


def main():
    orders, bank, tickets = table('sales_orders'), table('bank_statement'), table('ops_tickets')
    answers = {row['case_id']: row for row in read_csv(SOURCED / 'answers.csv')[1]}
    saved = json.loads((SOURCED / 'results.json').read_text(encoding='utf-8'))
    runs = {row['case']: row for row in saved['sourced_v12']['runs'] if row['arm'] == 'agent'}
    payments = {row['order_id']: row for rows in table('payments').values() for row in rows}
    parcels = {row['order_id']: row for rows in table('cod_shipments').values() for row in rows}
    refunds = {row['order_id']: row for rows in table('refunds').values() for row in rows}
    pay = {row['payment_id']: f"trả cho {order}" for order, row in payments.items()}
    pay |= {row['shipment_id']: f"trừ cước hàng trả của {order}" for order, row in parcels.items()}
    pay |= {row['refund_id']: f"trừ hoàn tiền của {order}" for order, row in refunds.items()}

    def seen(item):
        """What the records of a partner add to an order."""
        order, payment = item['order_id'], payments[item['order_id']]
        if payment['method_code'] == 'TRANSFER':
            return item['note']
        text = [f"{payment['provider_code']}, giao {item['ship_city']}" if order in parcels else payment['provider_code']]
        if item['fulfillment_status'] == 'returned' and order in parcels:
            text.append(f"hàng trả về, cước {money(parcels[order]['carrier_fee_vnd'])}")
        elif order in refunds:
            text.append(f"kỳ trước đã trả, sau đó hoàn khách {money(refunds[order]['amount_vnd'])}")
        else:
            text.append(f"thực nhận {money(payment['net_vnd'])}")
            if payment['completed_at']:
                text.append(f"hoàn tất {payment['completed_at'][:10]}")
        return ', '.join(filter(None, (*text, item['note'])))
    titles = {row['id']: row['title'] for row in read_csv(SOURCED / 'sources.csv')[1]}
    out = ['# 45 ca mơ hồ và nguồn của từng ca', '',
           'Tình huống lấy từ trang nguồn. Đơn, tên và sao kê là giả lập. Trang này do `python -B -m scripts.hard_cases.pages` tạo '
           'từ [provenance.csv](provenance.csv), [answers.csv](answers.csv), [package](package/data) và [results.json](results.json). '
           'Cột cuối là lần chạy ngày 23/12/2026 với `investigation.v12`. Lần chạy đầu tiên ở khóa `sourced_first_run`.', '',
           '| Ca | Tình huống trong nguồn | Nguồn | Đáp án | Agent |', '|---|---|---|---|---|']
    rows = read_csv(SOURCED / 'provenance.csv')[1]
    for row in rows:
        solved = 'ghép được' if answers[row['case_id']]['answer'] else 'phải để ngỏ'
        out.append(f"| [{row['case_id']}](#{row['case_id'].lower()}) | {cell(titles[row['source_id']])} | [{row['site']}]({row['url']}) | {solved} | "
                   f"{DID[runs[row['case_id']]['outcome']]} |")
    for row in rows:
        case, mid = answers[row['case_id']], answers[row['case_id']]['merchant_id']
        out += ['', f"## {row['case_id']}", '', f"> {cell(row['quote'])}", '>',
                f"> [{row['site']}]({row['url']}){', ' + row['page_date'] if row['page_date'] else ''}", '',
                f"- **Lấy từ nguồn:** {row['taken_from_source']}", f"- **Nhóm thêm:** {row['added_by_team']}",
                f"- **Căn cứ của đáp án:** {BASIS[row['basis']]}", '',
                '| Chứng từ | Ngày | Ai | Số tiền | Chữ ghi trên đó |', '|---|---|---|---:|---|']
        for item in orders[mid]:
            mark = ' (đơn đang xét)' if item['order_id'] == case['order_id'] else ''
            out.append(f"| Đơn {item['order_id']} · {item['channel_order_ref']}{mark} | {item['order_time'][:10]} | {cell(item['customer_name'])} | "
                       f"{money(item['customer_payable_vnd'])} | {cell(seen(item))} |")
        for item in bank[mid]:
            out.append(f"| Báo có {item['statement_line_id']} | {item['booking_date']} | {cell(item['counterparty'])} | "
                       f"{money(item['amount_vnd'])} | {cell(item['description'])} |")
        for item in tickets[mid]:
            out.append(f"| Phiếu của {item['order_id']} | {item['opened_at'][:10]} | | | {cell(item['latest_note'])} |")
        answer = ', '.join(f"{credit} {pay[payment]}" for credit, payment in
                           (pair.split('>') for pair in case['answer'].split('|') if pair)) or 'Để ngỏ'
        run = runs[row['case_id']]
        out += ['', f"**Đáp án:** {answer}. {case['why']}", '', f"**Agent, {DID[run['outcome']]}:** {cell(run['note'])}"]
    (SOURCED / 'cases.md').write_text('\n'.join(out) + '\n', encoding='utf-8', newline='\n')
    print(f'{len(rows)} cases')


if __name__ == '__main__':
    main()
