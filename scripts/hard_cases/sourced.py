"""Consumer retail cases rebuilt from situations people published: help pages, news, seller and accounting forums.

Only shops that sell to consumers, paid by transfer, by cash on delivery or through a marketplace.

The situation comes from the source named in ``source``. Shops, people, codes and dates are made up, and so are amounts
the source does not give. Most situations appear twice: as published, where the records cannot settle it and the money
must stay open, and with the proof the source says would settle it. Answers are frozen here before any model run.
"""
from .catalog import C, Case, O

_A, _B, _D, _E, _F, _G = ('NGUYEN THU TRANG', 'TRAN DUC LONG', 'LE KIM CHI', 'PHAM GIA HUNG', 'VO THI NGA', 'DANG MINH KHOI')


def _situations():
    three = (O('5101', _A, 250000, '10-05'), O('5102', _B, 250000, '10-05', 11), O('5103', _D, 250000, '10-05', 12))
    yield 'same_amount', 'VN21', three, (C('a', 'LUU GIA PHUC', 250000, '10-05', 'chuyen tien'), C('b', 'PHAN HOANG YEN', 250000, '10-05', 'CK')), (), \
        'Hai khoản 250.000 đ, ba đơn 250.000 đ, nội dung không có mã đơn.'
    yield 'same_amount', 'VN21', three, (C('a', 'LUU GIA PHUC', 250000, '10-05', 'DH5102'),), (('a', '5102'),), 'Nội dung có mã đơn từ mã QR.'

    yield 'overpaid_for_cash', 'VN23', (O('5701', _B, 380000, '10-14'),), (
        C('a', _B, 500000, '10-14', 'ck 500k shop thoi lai tien mat'),), (), 'Khách chuyển dư để lấy tiền mặt. Phần dư chưa có chứng từ chi.'

    yield 'no_credit', 'VN19', (O('5801', _D, 430000, '10-15', ticket='Khach gui anh bao chuyen thanh cong, da tru tien'), O('5803', _E, 430000, '10-15', 14)), (
        C('a', 'TRINH MY LINH', 430000, '10-16', 'tt don 5803'),), (), 'Khách nói đã chuyển. Khoản báo có duy nhất thuộc đơn khác.'
    yield 'no_credit', 'VN12', (O('5805', _F, 50000, '10-15', ticket='Khach quet ma tai quay, so tai khoan nhan tren may khach khong phai cua shop'),
                                O('5807', _G, 50000, '10-15', 14)), (
        C('a', 'QUACH TUAN KIET', 50000, '10-16', 'CHUYEN KHOAN'),), (), 'Mã QR bị dán đè. Tiền của đơn này đi tài khoản khác.'

    yield 'not_sales', 'VN13', (O('5901', _A, 5000000, '10-18'),), (
        C('a', 'BUI QUOC VIET', 5000000, '10-19', 'cho chi muon sua nha'),), (), 'Tiền cho mượn bằng đúng tiền đơn.'
    yield 'not_sales', 'VN13', (O('5903', _A, 5000000, '10-18', note='Combo goi dau va nhuom'), O('5905', _B, 5000000, '10-18', 15, note='Hap toc')), (
        C('a', 'BUI QUOC VIET', 5000000, '10-19', 'tien nhuom toc hom qua'),), (('a', '5903'),), 'Nội dung nêu dịch vụ đã làm.'

    same = (O('6201', _A, 320000, '10-11'), O('6202', _B, 320000, '10-11', 11), O('6203', _D, 320000, '10-11', 12))
    yield 'no_reference', 'IN32', (*same, O('6204', _E, 320000, '10-11', 13)), (C('a', 'TA HONG NHUNG', 320000, '10-12', 'chuyen khoan'),), (), \
        'Bốn đơn bằng tiền, người chuyển lạ, nội dung không nói đơn nào.'
    yield 'no_reference', 'IN32', (*same, O('6206', _E, 320000, '10-11', 13, ticket='Khach goi lai xac nhan da tra bang tai khoan vo la TA HONG NHUNG')), (
        C('a', 'TA HONG NHUNG', 320000, '10-12', 'chuyen khoan'),), (('a', '6206'),), 'Khách đã xác nhận người chuyển.'

    yield 'cut_reference', 'IN36', (O('6311', _F, 410000, '10-14'), O('6313', _G, 410000, '10-14', 11)), (
        C('a', 'KIEU ANH TU', 410000, '10-15', 'thanh toan don hang DH63'),), (), 'Mã đơn bị cắt còn DH63, hai đơn cùng bắt đầu bằng 63.'
    yield 'cut_reference', 'IN36', (O('6321', _F, 410000, '10-14'), O('6413', _G, 410000, '10-14', 11)), (
        C('a', 'KIEU ANH TU', 410000, '10-15', 'thanh toan don hang DH64'),), (('a', '6413'),), 'Mã đơn bị cắt còn DH64, chỉ một đơn bắt đầu bằng 64.'

    yield 'netted_refund', 'IN07', (O('6501', _A, 1650000, '10-17'),), (
        C('a', 'CONG THANH TOAN', 1050000, '10-18', 'ket toan the trong ngay da tru hoan tien'),), (), \
        'Khoản về đã trừ hoàn tiền của khách khác. Thiếu bảng kê nên chưa ghép.'
    yield 'netted_refund', 'IN07', (O('6503', _A, 1650000, '10-17'), O('6505', _B, 600000, '10-17', 14)), (
        C('a', _A, 1050000, '10-18', 'tra truoc 1 phan tien hang'), C('b', _A, 600000, '10-20', 'tra not 600k con lai')), (
        ('a', '6503'), ('b', '6503')), 'Một khách trả hai lần, cộng lại đủ. Lần sau trùng số tiền của đơn khác.'

    yield 'short_paid', 'VN03', (O('7101', _A, 350000, '10-21'),), (C('a', _A, 349000, '10-21', 'DH7101'),), (), 'Khách chuyển thiếu 1.000 đ.'
    yield 'short_paid', 'VN03', (O('7103', _A, 350000, '10-21'), O('7105', _B, 349000, '10-21', 14)), (
        C('a', _A, 349000, '10-21', 'DH7103'), C('b', _A, 1000, '10-22', 'bu 1000 con thieu DH7103')), (
        ('a', '7103'), ('b', '7103')), 'Chuyển thiếu rồi bù. Lần đầu trùng số tiền của đơn khác.'

    yield 'pos_timeout', 'VN24', (O('7501', _G, 185000, '10-16', ticket='May POS bao timeout, khach dua tin nhan da bi tru tien'), O('7503', _A, 185000, '10-16', 14)), (
        C('a', 'NGO THI LAN', 185000, '10-17', 'tt don 7503'),), (), 'Khách đã bị trừ tiền qua thẻ. Khoản báo có duy nhất thuộc đơn khác.'
    yield 'pos_timeout', 'VN24', (O('7505', _A, 185000, '10-16'), O('7507', _G, 185000, '10-16', 14, ticket='May POS loi, khach hen ve chuyen khoan lai')), (
        C('a', 'NGO THI LAN', 185000, '10-17', 'chuyen lai tien an, hom qua may quet the bi loi'),), (('a', '7507'),), 'Phiếu và nội dung cùng nói máy thẻ lỗi.'

    yield 'rounding', 'IN11', (O('7601', _B, 532000, '10-14'),), (C('a', _B, 531900, '10-15', 'tt DH7601'),), (), 'Lệch 100 đ do làm tròn, chưa có chứng từ cho phần lệch.'

    yield 'never_sent', 'IN14', (O('7701', _D, 1646000, '10-08', ticket='Khach co bien lai the va ma chuan chi, shop chua thay tien'), O('7703', _E, 1646000, '10-08', 14)), (
        C('a', 'VU DINH KHANG', 1646000, '10-09', 'chuyen tien'),), (), 'Giao dịch thẻ chưa từng gửi đi. Khoản chuyển khoản không nói của ai.'
    yield 'never_sent', 'IN14', (O('7705', _E, 1646000, '10-08', note='Quat dieu hoa'), O('7707', _D, 1646000, '10-08', 14, note='Tu lanh mini', ticket='Giao dich the khong thanh cong, khach se chuyen khoan thay')), (
        C('a', 'VU DINH KHANG', 1646000, '10-09', 'tra tien tu lanh vi the khong quet duoc'),), (('a', '7707'),), 'Nội dung nêu món hàng và lý do trả lại.'

    yield 'tip_inside', 'IN08', (O('7801', _F, 1000000, '10-25'),), (
        C('a', _F, 1050000, '10-25', 'tt hoa don va tip nhan vien'),), (), 'Tiền hàng và tiền tip nằm chung một khoản.'

    # Money a carrier or a marketplace pays out. It arrives after their fee, for several orders at once.
    away = dict(rail='GHN', city='Đà Nẵng')
    yield 'same_payout', 'VN26', (O('8001', _A, 220000, '10-05', rail='GHN'), O('8002', _B, 220000, '10-05', 14, rail='GHN')), (
        C('a', 'GHN', 205700, '10-14', 'GHN chuyen tien COD'),), (), 'Hai đơn cùng số thực nhận, hãng không nói đơn nào.'
    yield 'same_payout', 'VN26', (O('8005', _A, 220000, '10-05', rail='GHN'), O('8006', _B, 220000, '10-05', 14, **away)), (
        C('a', 'GHN', 205700, '10-14', 'GHN COD don giao Da Nang'),), (('a', '8006'),), 'Nội dung nêu nơi giao, chỉ một đơn giao Đà Nẵng.'

    yield 'freight_taken_off', 'VN06', (O('8101', _D, 300000, '10-07', rail='GHN'), O('8102', _E, 200000, '10-07', 14, rail='GHN')), (
        C('a', 'GHN', 443500, '10-16', 'GHN COD phien 16/10 da tru truoc cuoc don chua hoan tat'),), (), 'Về thiếu 27.000 đ. Cước bị trừ trước chưa có chứng từ.'
    yield 'freight_taken_off', 'VN29', (O('8103', _D, 300000, '10-07', rail='GHN'), O('8104', _E, 300000, '10-07', 14, rail='GHN', city='Huế'),
                                        O('8105', _F, 250000, '10-02', rail='GHN', returned=32000)), (
        C('a', 'GHN', 252500, '10-16', 'COD don giao Hue, can tru cuoc don hoan'),), (('a', '8104'), ('a', '-8105')), 'Tiền một đơn trừ cước hàng trả của đơn khác.'

    yield 'driver_kept_it', 'VN07', (O('8201', _G, 400000, '10-08', rail='GHTK', ticket='Khach bao da nhan hang va tra tien mat, hang van ghi chua giao'),
                                     O('8202', _A, 400000, '10-08', 14, rail='GHTK')), (
        C('a', 'GHTK', 383000, '10-19', 'GHTK COD don 8202'),), (), 'Khách đã trả tiền. Khoản hãng chuyển thuộc đơn khác.'
    yield 'driver_kept_it', 'VN07', (O('8203', _G, 400000, '10-08', rail='GHTK'),
                                     O('8204', _A, 400000, '10-08', 14, rail='GHTK', ticket='Hang xac nhan buu ta giu tien cua don nay, hen chuyen bu')), (
        C('a', 'GHTK', 383000, '10-19', 'GHTK chuyen bu tien buu ta nop cham'),), (('a', '8204'),), 'Phiếu ghi đơn nào bị bưu tá giữ tiền.'

    lost = 'Buu cuc noi tien da tra nhung chuyen nham sang tai khoan nguoi khac'
    yield 'wrong_account', 'VN18', (O('8301', _B, 5700000, '10-09', rail='JNT', ticket=lost), O('8302', _D, 5700000, '10-09', 14, rail='JNT')), (
        C('a', 'JNT', 5603500, '10-20', 'COD don 8302'),), (), 'Bưu cục nhận đã chuyển nhầm. Khoản duy nhất về thuộc đơn khác.'
    yield 'wrong_account', 'VN18', (O('8303', _B, 5700000, '10-09', rail='JNT'), O('8304', _D, 5700000, '10-09', 14, rail='JNT', ticket=lost)), (
        C('a', 'JNT', 5603500, '10-28', 'chuyen lai tien COD truoc do chuyen nham tai khoan'),), (('a', '8304'),), 'Hãng chuyển lại khoản đã gửi nhầm, phiếu ghi đơn nào.'

    yield 'held_by_carrier', 'IN35', (O('8401', _E, 350000, '10-12', rail='GHN'),), (
        C('a', 'GHN', 120000, '10-23', 'GHN chuyen COD phan con lai sau khi bu vi am'),), (), 'Hãng giữ lại phần bù ví âm, chưa có chứng từ cho phần này.'
    yield 'held_by_carrier', 'VN30', (O('8501', _F, 450000, '10-12', rail='GHTK', ticket='Hang bao da doi soat nhung tam giu tien cho xu ly don khac'),
                                      O('8502', _G, 450000, '10-12', 14, rail='GHTK')), (
        C('a', 'GHTK', 432250, '10-23', 'GHTK chuyen tien COD'),), (), 'Hãng nói đang giữ tiền của đơn này. Khoản về không nói đơn nào.'

    yield 'refund_taken_off', 'VN27', (O('8601', _A, 500000, '10-13', rail='SHOPEE'), O('8602', _B, 500000, '10-13', 14, rail='SHOPEE'),
                                       O('8603', _D, 150000, '09-28', rail='SHOPEE', refunded=True)), (
        C('a', 'SHOPEE', 305000, '10-19', 'thanh toan don 8602 da tru hoan tien don 8603'),), (('a', '8602'), ('a', '-8603')), 'Sàn trừ tiền hoàn của đơn cũ vào đơn mới.'
    yield 'held_by_platform', 'VN32', (O('8605', _E, 500000, '10-13', rail='SHOPEE'),), (
        C('a', 'SHOPEE', 318500, '10-19', 'thanh toan ky nay, phan con lai tam giu theo chu ky'),), (), 'Sàn mới trả một phần, chưa có bảng kê phần giữ lại.'
    yield 'claim_taken_off', 'VN33', (O('8701', _F, 300000, '10-14', rail='SHOPEE'), O('8702', _G, 400000, '10-14', 14, rail='SHOPEE')), (
        C('a', 'SHOPEE', 547000, '10-20', 'thanh toan don 8701 8702 tru boi thuong khieu nai'),), (), 'Về thiếu 90.000 đ. Khoản bồi thường chưa có chứng từ.'
    yield 'refund_taken_off', 'VN25', (O('8801', _A, 400000, '10-15', rail='TIKTOK'), O('8802', _B, 400000, '10-15', 14, rail='TIKTOK'),
                                       O('8803', _D, 120000, '09-30', rail='TIKTOK', refunded=True)), (
        C('a', 'TIKTOK', 236000, '10-22', 'quyet toan don 8801 tru hoan tien 8803'),), (('a', '8801'), ('a', '-8803')), 'Tiền hoàn cho khách khác bị trừ vào số dư chung.'
    yield 'refund_taken_off', 'VN25', (O('8805', _A, 400000, '10-15', rail='TIKTOK'),), (
        C('a', 'TIKTOK', 236000, '10-22', 'quyet toan ky nay da tru hoan tien'),), (), 'Sàn nói đã trừ hoàn tiền, cửa hàng không có phiếu hoàn nào.'

    yield 'fees_of_others', 'IN01', (O('8811', _E, 1830000, '10-16', rail='SHOPEE'),), (
        C('a', 'SHOPEE', 470000, '10-22', 'thanh toan don hang'),), (), 'Đơn 1.830.000 đ chỉ về 470.000 đ, phí của các đơn khác bị trừ chung.'
    pile = (O('8901', _A, 260000, '10-16', rail='GHN'), O('8902', _B, 260000, '10-16', 14, rail='GHN'),
            O('8903', _E, 240000, '10-10', rail='GHN', returned=45500), O('8904', _F, 210000, '10-10', 14, rail='GHN', returned=45500))
    yield 'fees_of_others', 'IN02', pile, (C('a', 'GHN', 199600, '10-26', 'GHN COD tru cuoc don hoan'),), (), \
        'Hai đơn bằng tiền và hai đơn hoàn cùng cước. Có bốn cách ghép.'
    yield 'fees_of_others', 'IN02', pile, (C('a', 'GHN', 199600, '10-26', 'GHN COD don 8901 tru cuoc don 8904'),), (('a', '8901'), ('a', '-8904')), \
        'Nội dung chọn một trong bốn cách ghép.'
    yield 'reserve', 'IN23', (O('8911', _A, 120000, '10-17', rail='TIKTOK'), O('8912', _B, 160000, '10-17', 12, rail='TIKTOK'), O('8913', _D, 100000, '10-17', 14, rail='TIKTOK')), (
        C('a', 'TIKTOK', 288000, '10-24', 'quyet toan sau khi giu du phong'),), (), 'Không tổ hợp đơn nào ra đúng số tiền về, phần giữ lại chưa có bảng kê.'

    yield 'cut_off_day', 'IN04', (O('9101', _E, 250000, '10-05', rail='SHOPEE'), O('9102', _F, 250000, '10-06', rail='SHOPEE')), (
        C('a', 'SHOPEE', 227500, '10-12', 'thanh toan don hoan tat ngay 07/10'),), (('a', '9101'),), 'Nội dung nêu ngày hoàn tất, chỉ một đơn hoàn tất ngày đó.'
    yield 'cut_off_day', 'IN04', (O('9103', _E, 250000, '10-05', rail='SHOPEE'), O('9104', _F, 250000, '10-05', 14, rail='SHOPEE')), (
        C('a', 'SHOPEE', 227500, '10-12', 'thanh toan don hoan tat ngay 07/10'),), (), 'Hai đơn cùng hoàn tất ngày đó.'

    batch = (O('9201', _A, 260000, '10-06', rail='GHTK'), O('9202', _B, 180000, '10-06', 11, rail='GHTK'),
             O('9203', _D, 180000, '10-06', 13, rail='GHTK'), O('9204', _E, 260000, '10-06', 15, rail='GHTK'))
    yield 'batch', 'VN31', batch, (C('a', 'GHTK', 577700, '10-15', 'COD 3 don 9201 9202 9203'),), (
        ('a', '9201'), ('a', '9202'), ('a', '9203')), 'Một khoản cho ba đơn. Đơn thứ tư cũng cho ra đúng tổng này.'
    yield 'batch', 'VN31', batch, (C('a', 'GHTK', 411400, '10-15', 'GHTK chuyen COD 2 don'),), (), 'Có bốn cặp đơn cùng ra số tiền này.'
    yield 'paid_short', 'VN28', (O('9301', _G, 320000, '10-07', rail='GHN'),), (C('a', 'GHN', 299200, '10-16', 'COD don 9301'),), (), 'Hãng trả thiếu 5.000 đ, không nêu lý do.'


def cases() -> list[Case]:
    return [Case(f'S{i:02}', kind, 'sourced', orders, credits, answer, why, shop=600 + i, group=source)
            for i, (kind, source, orders, credits, answer, why) in enumerate(_situations(), 1)]
