import pytest

from backend.agents.people import SHORT, People, fold, without_labels
from backend.agents.pii import looks_personal


def test_same_person_keeps_one_label_across_spellings():
    people = People(['Nguyễn Văn An', 'TRAN THI BINH'])
    assert people.label('Nguyễn Văn An') == 'Người A'
    assert people.text('NGUYEN VAN AN CK') == 'Người A CK'
    assert people.text('Trần Thị Bình trả tiền áo') == 'Người B trả tiền áo'


@pytest.mark.parametrize('raw,expected', [
    ('LE THI HOA CK 2 DON HOM QUA', 'Người A CK 2 DON HOM QUA'),
    ('Chị Lan mua hộ chồng, đơn chiều thứ ba', 'Chị Người A mua hộ chồng, đơn chiều thứ ba'),
    ('vợ anh Hùng ck tiền áo', 'vợ anh Người A ck tiền áo'),
    ('PHAM QUOC BAO TT DON POS00000144', 'Người A TT DON POS00000144'),
])
def test_unknown_names_are_replaced_and_business_words_kept(raw, expected):
    assert People().text(raw) == expected


@pytest.mark.parametrize('raw', [
    'CK 2 DON HOM QUA BU SHIP', 'Khách mua thêm 1 áo cùng mẫu', 'LE PHI VAN CHUYEN', 'HO TRO PHI SHIP',
    'Quyết toán STL-80001', 'Hãng trả gộp hai kỳ, trừ phí hoàn', 'MAI CK NOT', 'CK LAN 2 DON HOM QUA', 'Do hàng lỗi nên đổi mẫu khác'])
def test_business_text_is_untouched(raw):
    assert People().text(raw) == raw


def test_contacts_addresses_and_long_numbers_are_removed():
    text = People().text('Gọi 0912 345 678, a@b.vn, stk 19034567890123, giao 12 ngõ 5 Láng Hạ. Đơn WEB00000021 giữ nguyên')
    assert not any(part in text for part in ('0912', 'a@b.vn', '19034567890123', 'Láng'))
    assert 'WEB00000021' in text


def test_labels_do_not_look_like_people():
    assert without_labels('chị Người A trả thay Người B') == 'chị khách trả thay khách'


def test_fold_keeps_length():
    assert len(fold('Đặng Thuỳ Trâm')) == len('Đặng Thuỳ Trâm')


def test_given_name_points_to_the_only_known_person_and_stays_hidden():
    people = People(['VO NGOC LAN', 'TRAN THAO VY', 'NGUYEN VAN MINH', 'LE MINH'])
    assert people.label('VO NGOC LAN') == 'Người A'
    assert people.text('tra ho chi Ngoc Lan') == 'tra ho chi Người A (trùng tên gọi)'
    assert people.text('gui chi lan nhe') == 'gui chi Người A (trùng tên gọi) nhe'
    assert 'THAO' not in people.text('Nguoi nhan la me, con gai THAO VY thanh toan')
    # Two people are called Minh, so the text does not say which one.
    assert SHORT not in people.text('tra ho anh Minh') and 'Minh' not in people.text('tra ho anh Minh')


@pytest.mark.parametrize(('text', 'personal'), [
    ('Mã nhân viên nằm trong ghi chú đơn.', False),
    ('Trả cho đơn có ghi chú Combo B.', False),
    ('Đơn có ghi chú Mã CT08.', False),
    ('Kế toán xem lại ghi chú ở sổ quầy.', False),
    ('tra truoc 1 phan tien hang', False),
    ('GHN chuyen COD phan con lai sau khi bu vi am', False),
    ('PHAN TIEN DUNG da chuyen', True),
    ('tien cua phan van an', True),
    ('Theo ghi chú Lan đã trả tiền.', True),
    ('Gọi chú Đông để hỏi.', True),
    ('chị Ánh nhận hàng', True),
])
def test_a_note_about_an_order_is_not_a_person(text, personal):
    assert looks_personal(text) is personal


def test_a_letter_in_the_message_is_never_a_person():
    people = People(['Nguyễn Văn An', 'Trần Thị Bình'], wording=['nha A', 'lo c'])
    assert [people.label(name) for name in ('Nguyễn Văn An', 'Trần Thị Bình')] == ['Người B', 'Người D']
    assert people.text('NGUYEN VAN AN tra nha A') == 'Người B tra nha A'
