"""Counter sales paid by transfer: bills of the same amount that only the clock can tell apart.

The situation is published by two Vietnamese shop guides (see ``SOURCES``). Shops, people, codes, amounts and minutes are
made up. Every solvable case has a look-alike that must stay open. Answers are frozen here before any model run.
"""
from .catalog import C, Case, O

SOURCES = {
    'T-A': ('http://nhahangdep.vn/thu-chuyen-khoan-khong-lech-quy-nha-hang-khach-san-nho.html',
            'Có hai khoản cùng số tiền, không rõ của bàn nào.'),
    'T-B': ('https://vmass.vn/quan-ly-quan-cafe-chot-tien-mat-app-chuyen-khoan-khong-sot-bill/',
            'So từng giao dịch với từng đơn chuyển khoản theo giờ'),
}
_A, _B, _D = 'NGUYEN THU TRANG', 'TRAN DUC LONG', 'LE KIM CHI'
_X, _Y = 'LUU GIA PHUC', 'PHAN HOANG YEN'
# Minutes from bill to money in earlier sales of the shop. The slowest customer took nine minutes.
PACE = (1, 2, 2, 3, 1, 4, 2, 5, 3, 2, 1, 6, 2, 3, 4, 2, 9, 1, 3, 2, 5, 2, 1, 4)


def _bill(key, buyer, at, day='10-06', amount=85000, note=''):
    hour, minute = map(int, at.split(':'))
    return O(key, buyer, amount, day, hour, 'POS', note, minute=minute)


def _paid(key, payer, at, memo='CK', day='10-06', amount=85000, booked=''):
    return C(key, payer, amount, day, memo, time=at, booked=booked)


def _situations():
    morning, noon = _bill('1101', _A, '10:20'), _bill('1102', _B, '14:05')
    yield 'issue_order', 'T-A', (morning, noon), (_paid('a', _X, '10:24'),), (('a', '1101'),), 'Bill thứ hai in sau khi tiền đã về.', ()
    yield 'issue_order', 'T-A', (morning, _bill('1104', _B, '10:21')), (_paid('a', _X, '10:24'),), (), \
        'Hai bill cách nhau một phút, đều in trước khi tiền về.', ()

    first = _bill('1201', _A, '12:01')
    yield 'two_tables', 'T-B', (_bill('1202', _B, '12:08'), first), (_paid('a', _X, '12:04'), _paid('b', _Y, '12:11')), (('b', '1202'),), \
        'Khoản đầu về trước khi in bill thứ hai, nên khoản sau là của bill thứ hai.', ()
    yield 'two_tables', 'T-B', (_bill('1204', _B, '12:02'), first), (_paid('a', _X, '12:04'), _paid('b', _Y, '12:05')), (), \
        'Hai bàn chuyển gần như cùng lúc, đổi chỗ cho nhau vẫn hợp lý.', ()

    late = (_bill('1302', _B, '18:44'), _bill('1301', _A, '18:00'))
    yield 'shop_pace', 'T-B', late, (_paid('a', _X, '18:47'),), (('a', '1302'),), \
        'Khách của quán chưa từng trả chậm hơn 9 phút. Bill kia đã chờ 47 phút.', PACE
    yield 'shop_pace', 'T-B', late, (_paid('a', _X, '18:47'),), (), 'Quán mới, chưa có lịch sử để biết khách thường trả sau bao lâu.', ()

    yield 'table_and_time', 'T-A', (_bill('1402', _B, '11:40', note='Ban 5'), _bill('1401', _A, '11:00', note='Ban 5'), _bill('1403', _D, '11:41', note='Ban 2')), (
        _paid('a', _X, '11:44', 'ban 5 ck'),), (('a', '1402'),), 'Bàn 5 có hai lượt khách. Giờ loại lượt trước, số bàn loại bàn 2.', PACE
    yield 'table_and_time', 'T-A', (_bill('1404', _A, '10:20', note='Ban 2'), _bill('1405', _B, '14:05', note='Ban 5')), (
        _paid('a', _X, '10:24', 'ban 5 ck'),), (), 'Giờ chỉ bàn 2, nội dung ghi bàn 5. Hai căn cứ trái nhau.', ()

    yield 'booked_next_day', 'T-B', (_bill('1501', _A, '22:40'), _bill('1502', _B, '08:10', '10-07')), (
        _paid('a', _X, '22:46', booked='10-07'),), (('a', '1501'),), 'Ngân hàng ghi sổ hôm sau, giờ giao dịch vẫn là tối hôm trước.', ()
    yield 'booked_next_day', 'T-B', (_bill('1503', _A, '22:40'), _bill('1504', _B, '08:10', '10-07')), (
        C('a', _X, 85000, '10-07', 'CK'),), (), 'Sao kê không ghi giờ nên không phân định được.', ()

    yield 'forgotten_bill', 'T-A', (_bill('1603', _D, '19:30'), _bill('1601', _A, '19:00'), _bill('1602', _B, '19:08')), (
        _paid('a', _X, '19:03'), _paid('b', _Y, '19:33')), (('b', '1603'),), 'Ba bill, hai khoản. Bill 19:08 là bill chưa trả.', PACE
    yield 'forgotten_bill', 'T-A', (_bill('1604', _A, '09:28'), _bill('1605', _B, '09:30')), (
        _paid('a', _X, '09:29'),), (), 'Khách quét mã lúc máy còn đang in, nên bill 09:30 chưa loại được.', ()


def cases() -> list[Case]:
    return [Case(f'T{i:02}', kind, 'counter', orders, credits, answer, why, shop=900 + i, group=source, history=pace)
            for i, (kind, source, orders, credits, answer, why, pace) in enumerate(_situations(), 1)]
