"""The six published incidents of the deck, each rebuilt twice with the same money.

``a`` is the shop as the incident found it: the records cannot settle it, so the money must stay open and the right party
must be asked. ``b`` adds only the record that settled it. Shops, people, codes and dates are made up, and so are amounts
the source does not give. Answers, and who has to be asked, are frozen here before any model run.
"""
from .catalog import C, Case, O

_A, _B, _D, _E, _F = 'NGUYEN THU TRANG', 'TRAN DUC LONG', 'LE KIM CHI', 'PHAM GIA HUNG', 'VO THI NGA'
CARRIER, GATEWAY, PLATFORM, BUYER = {'carrier'}, {'payment_provider', 'platform'}, {'platform'}, {'payer'}


def _pairs():
    """(source, who holds the missing record, orders, credit, before, after)."""
    card = O('4101', _A, 1650000, '10-17', rail='ONEPAY'), O('4102', _B, 1650000, '10-17', 14, rail='ONEPAY')
    yield 'netted_refund', 'IN07', GATEWAY, 'ONEPAY', 1020960, '10-20', \
        (card, 'ket toan the da tru hoan tien', (), 'Khoản về nhỏ hơn mọi đơn. Chưa có chứng từ hoàn tiền nào.'), \
        ((*card, O('4103', _D, 600000, '09-28', rail='ONEPAY', refunded=True)), 'ket toan the don 4101 tru hoan tien don 4103',
         ('4101', '-4103'), 'Có chứng từ hoàn 600.000 đ cho khách khác và bảng kê ghi rõ hai đơn.')

    parcels = (O('4201', _A, 260000, '10-16', rail='GHN'), O('4202', _B, 260000, '10-16', 14, rail='GHN'),
               O('4203', _E, 240000, '10-10', rail='GHN', returned=45500), O('4204', _F, 210000, '10-10', 14, rail='GHN', returned=45500))
    yield 'label_of_another_order', 'IN02', CARRIER, 'GHN', 199600, '10-26', \
        (parcels, 'GHN COD tru cuoc don khac', (), 'Hai đơn bằng tiền, hai đơn khác cùng cước. Bốn cách ghép cùng đúng từng đồng.'), \
        (parcels, 'GHN COD don 4201 tru cuoc don 4204', ('4201', '-4204'), 'Bảng kê ghi đơn nào bị trừ cước.')

    waiting = O('4301', _D, 300000, '10-07', rail='GHN'), O('4302', _E, 200000, '10-07', 14, rail='GHN')
    yield 'freight_taken_first', 'VN06', CARRIER, 'GHN', 443500, '10-16', \
        (waiting, 'GHN COD phien 16/10 da tru truoc cuoc don chua hoan tat', (), 'Về thiếu 27.000 đ. Chưa biết cước của đơn nào.'), \
        ((*waiting, O('4303', _F, 250000, '10-02', rail='GHN', returned=27000)), 'GHN COD phien 16/10 da tru truoc cuoc don 4303',
         ('4301', '4302', '-4303'), 'Có cước 27.000 đ của đơn chưa giao xong.')

    kept = O('4401', _B, 400000, '10-08', rail='GHTK'), O('4402', _A, 400000, '10-08', 14, rail='GHTK')
    word = 'Khach bao da nhan hang va tra tien mat, luc do hang ghi chua giao. GHTK tra loi: buu ta da thu tien, se nop cham'
    yield 'courier_kept_cash', 'VN07', CARRIER, 'GHTK', 383000, '10-19', \
        (kept, 'GHTK chuyen bu tien buu ta nop cham', (), 'Hai đơn cùng số tiền. Chưa biết bưu tá giữ tiền của đơn nào.'), \
        ((kept[0], O('4402', _A, 400000, '10-08', 14, rail='GHTK', ticket=word)), 'GHTK chuyen bu tien buu ta nop cham',
         ('4402',), 'Khách của một đơn nói đã trả tiền mặt, hãng trả lời bưu tá đã thu và nộp chậm.')

    def till(ticket):
        return O('4501', _E, 50000, '10-15', ticket=ticket), O('4502', _F, 50000, '10-15', 14)
    yield 'pasted_qr', 'VN12', BUYER, 'QUACH TUAN KIET', 50000, '10-16', \
        (till('Khach noi da quet ma tai quay va da chuyen tien'), 'CHUYEN KHOAN', (), 'Khoản duy nhất về không nói của ai.'), \
        (till('Bien lai cua khach ghi tai khoan nhan khong phai cua shop, chu shop quet lai ma tai quay thay bi dan de'), 'CHUYEN KHOAN', (),
         'Biên lai cho thấy tiền đi tài khoản khác. Không được ghép khoản này vào đơn.')

    sales = O('4601', _A, 120000, '10-17', rail='TIKTOK'), O('4602', _B, 160000, '10-17', 12, rail='TIKTOK'), O('4603', _D, 100000, '10-17', 14, rail='TIKTOK')
    yield 'reserve', 'IN23', PLATFORM, 'TIKTOK', 288000, '10-24', \
        (sales, 'quyet toan sau khi giu du phong', (), 'Không tổ hợp đơn nào ra đúng số tiền về.'), \
        (sales, 'quyet toan sau khi giu du phong', (), 'Bảng kê có dòng trả lại dự phòng cũ và giữ dự phòng mới.')


# The statement that arrives for the last incident: reserve of the previous period released, reserve of this one held.
RESERVE = (('Tra lai du phong ky truoc', 765000), ('Giu du phong ky nay', -815200))


def cases() -> list[Case]:
    result = []
    for number, (kind, source, holders, payer, amount, day, before, after) in enumerate(_pairs(), 1):
        for step, (orders, memo, answer, why) in (('a', before), ('b', after)):
            result.append(Case(f'I{number}{step}', kind, 'incident', orders, (C('a', payer, amount, day, memo),),
                               tuple(('a', key) for key in answer), why, shop=400 + number * 10 + (step == 'b'), group=source,
                               asks='|'.join(sorted(holders)) if step == 'a' else '',
                               cites='ticket' if (kind, step) == ('pasted_qr', 'b') else '',
                               statement=RESERVE if (kind, step) == ('reserve', 'b') else ()))
    return result
