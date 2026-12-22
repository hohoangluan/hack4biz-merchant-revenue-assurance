"""Where every sourced case comes from: the page, the exact words, what was taken from it and what the team added.

python -B -m scripts.hard_cases.provenance            # write provenance.csv and sources.csv
python -B -m scripts.hard_cases.provenance --check    # open every page again and look for the quote
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import html
import io
import json
import re
import unicodedata
import urllib.request

from ..merchant_scenarios.build import read_csv, write_csv
from .build import SOURCED

# basis: source_confirms  the page states the confirmed cause, and the answer follows it
#        source_open      the page itself says the records do not settle it, so the money must stay open
#        team_variant     the same situation with proof added or removed by the team, so the answer is the team's own
CASES = {
    'S01': ('source_open', 'Hai khoản cùng 250.000 đ, ba đơn cùng 250.000 đ, một khoản ghi "chuyen tien", một khoản để trống.', 'Tên người, mã đơn, ngày. Khoản để trống được ghi là "CK".'),
    'S02': ('team_variant', 'Cùng ba đơn. Trang nêu mã đơn trong mã QR là cách phân biệt.', 'Nội dung "DH5102".'),
    'S03': ('source_open', 'Khách chuyển nhiều hơn hóa đơn để lấy lại tiền mặt.', 'Hai số tiền, câu chữ của nội dung.'),
    'S04': ('source_open', 'Khách báo thành công và đã trừ tiền, người bán chưa nhận được.', 'Khoản báo có của đơn khác cùng số tiền.'),
    'S05': ('source_confirms', 'Khách chuyển 50.000 đ, tài khoản cửa hàng không có biến động vì mã QR bị dán đè.', 'Phiếu ghi số tài khoản nhận, khoản 50.000 đ của người khác.'),
    'S06': ('source_confirms', 'Người quen cho mượn tiền sửa nhà vào cùng tài khoản bán hàng, không phải doanh thu.', 'Số tiền 5.000.000 đ bằng đúng đơn đang chờ.'),
    'S07': ('team_variant', 'Cùng tiệm tóc, tiền khách trả dịch vụ vào cùng tài khoản.', 'Nội dung nêu dịch vụ, hai đơn cùng số tiền.'),
    'S08': ('source_open', 'Khách chuyển tiền không ghi nội dung, nhiều hóa đơn cùng giá trị.', 'Số tiền, số lượng đơn, tên, ngày.'),
    'S09': ('team_variant', 'Biết người chuyển là điều phân định.', 'Phiếu ghi khách xác nhận người trả thay.'),
    'S10': ('team_variant', 'Nội dung chuyển khoản bị cắt trước khi vào sổ.', 'Hai đơn cùng phần đầu mã và cùng số tiền.'),
    'S11': ('team_variant', 'Nội dung chuyển khoản bị cắt trước khi vào sổ.', 'Phần mã còn lại chỉ khớp một đơn.'),
    'S12': ('source_confirms', 'Khoản về 1.050 là 1.650 của khách A trừ 600 hoàn cho khách B. Nhìn qua giống khách trả thiếu.', 'Đổi sang nghìn đồng, bỏ bảng kê của cổng nên phải để ngỏ.'),
    'S13': ('team_variant', 'Cùng ba con số 1.650, 1.050 và 600.', 'Một khách trả hai lần thật, đơn khác trùng 600.000 đ.'),
    'S14': ('source_confirms', 'Khách chuyển thiếu 1.000 đ nên đơn không được xác nhận.', 'Số tiền đơn, mã đơn, tên, ngày.'),
    'S15': ('team_variant', 'Cùng khoản thiếu 1.000 đ.', 'Khách bù 1.000 đ hôm sau. Đơn khác trùng số tiền của lần chuyển đầu.'),
    'S16': ('source_open', 'Máy POS báo timeout, khách đã bị trừ tiền, quán chưa nhận được.', 'Khoản báo có của đơn khác cùng số tiền.'),
    'S17': ('team_variant', 'Cùng lỗi máy POS.', 'Khách chuyển khoản lại hôm sau, đơn khác cùng số tiền.'),
    'S18': ('source_confirms', 'Tổng đơn và tiền thu lệch một đơn vị nhỏ do làm tròn.', 'Đổi 0,01 EUR thành 100 đ, mã đơn, tên, ngày.'),
    'S19': ('source_confirms', 'Có biên lai và mã chuẩn chi nhưng giao dịch thẻ chưa từng được gửi đi. Số 1.646 lấy từ nguồn.', 'Đổi sang nghìn đồng, đơn thứ hai và một khoản chuyển không rõ của ai.'),
    'S20': ('team_variant', 'Cùng giao dịch thẻ không thành công.', 'Khách chuyển khoản thay, nội dung nêu món hàng.'),
    'S21': ('source_confirms', 'Tiền tip lẫn vào doanh thu.', 'Số tiền, câu chữ của nội dung.'),
    'S22': ('source_open', 'Nhiều đơn COD giống nhau về số tiền nên không được ghép chỉ bằng số tiền.', 'Hai đơn 220.000 đ, phí hãng, tên, ngày, câu chữ của nội dung.'),
    'S23': ('team_variant', 'Cùng hai đơn COD bằng tiền.', 'Nội dung nêu nơi giao, chỉ một đơn giao tới đó.'),
    'S24': ('source_confirms', 'Tiền COD về thấp hơn tổng COD vì hãng trừ trước cước của đơn chưa hoàn tất.', 'Số tiền, ngày. Bỏ bảng kê của hãng nên phải để ngỏ.'),
    'S25': ('team_variant', 'Hãng cấn trừ cước phí vào tiền thu hộ.', 'Đơn hoàn có ghi cước 32.000 đ, nội dung nêu nơi giao, đơn thứ hai cùng số tiền.'),
    'S26': ('source_confirms', 'Khách đã nhận hàng và trả tiền mặt, bưu tá giữ tiền và không xác nhận đã giao.', 'Số tiền, đơn thứ hai cùng số tiền đã được hãng trả.'),
    'S27': ('team_variant', 'Cùng việc bưu tá giữ tiền thu hộ.', 'Hãng chuyển bù, phiếu ghi đơn nào bị giữ tiền.'),
    'S28': ('source_open', 'Đơn COD 5.700.000 đ đã giao, bưu cục nói tiền bị chuyển nhầm sang tài khoản khác.', 'Đơn thứ hai cùng số tiền đã được hãng trả, phí hãng, ngày.'),
    'S29': ('team_variant', 'Cùng đơn 5.700.000 đ bị chuyển nhầm tài khoản.', 'Hãng chuyển lại sau đó, nội dung nêu lý do.'),
    'S30': ('source_open', 'Hãng không chuyển tiền COD khi ví của người bán đang âm.', 'Số tiền, một khoản về đã bù ví âm mà không kèm bảng kê.'),
    'S31': ('source_open', 'Đã đối soát nhưng hãng tạm giữ tiền thu hộ.', 'Phiếu ghi đơn bị giữ, đơn thứ hai cùng số tiền, khoản về không nói đơn nào.'),
    'S32': ('team_variant', 'Đơn bị hoàn sau khi đã ghi doanh thu nên tiền sàn về thiếu.', 'Phiếu hoàn 150.000 đ của đơn cũ, đơn thứ hai cùng số tiền, nội dung nêu mã đơn.'),
    'S33': ('source_open', 'Sàn giữ lại một phần tiền theo chu kỳ thanh toán.', 'Số tiền giữ 30%, câu chữ của nội dung.'),
    'S34': ('source_confirms', 'Sàn trừ tiền bồi thường khiếu nại vào kỳ thanh toán.', 'Số tiền. Không có chứng từ khiếu nại nên phải để ngỏ.'),
    'S35': ('team_variant', 'Tiền hoàn cho khách bị trừ vào số dư chung của người bán.', 'Phiếu hoàn của đơn khác, đơn thứ hai cùng số tiền, nội dung nêu mã đơn.'),
    'S36': ('team_variant', 'Tiền hoàn cho khách bị trừ vào số dư chung của người bán.', 'Cửa hàng không có phiếu hoàn nào nên phải để ngỏ.'),
    'S37': ('source_confirms', 'Món hàng bán 183 chỉ được trả 47 vì phí của bốn món khác bị trừ chung.', 'Đổi sang chục nghìn đồng, bỏ bảng kê phí nên phải để ngỏ.'),
    'S38': ('team_variant', 'Cước của đơn thứ hai bị trừ vào tiền của đơn thứ nhất.', 'Thêm đơn cùng số tiền và đơn hoàn cùng cước, nội dung không chọn cách nào.'),
    'S39': ('team_variant', 'Cước của đơn thứ hai bị trừ vào tiền của đơn thứ nhất.', 'Thêm đơn cùng số tiền và đơn hoàn cùng cước, nội dung nêu mã đơn.'),
    'S40': ('source_open', 'Tổng các đơn không ra số tiền về vì sàn giữ dự phòng.', 'Số tiền đổi sang nghìn đồng và làm tròn, bỏ bảng kê dự phòng.'),
    'S41': ('team_variant', 'Đơn rơi vào kỳ thanh toán nào tùy giờ chốt của sàn.', 'Hai đơn cùng số tiền hoàn tất khác ngày, nội dung nêu ngày.'),
    'S42': ('team_variant', 'Đơn rơi vào kỳ thanh toán nào tùy giờ chốt của sàn.', 'Hai đơn cùng số tiền hoàn tất cùng ngày.'),
    'S43': ('team_variant', 'Tiền hãng chuyển về cho nhiều đơn không khớp với từng đơn.', 'Bốn đơn, nội dung nêu ba mã, đơn thứ tư cho ra cùng tổng.'),
    'S44': ('team_variant', 'Tiền hãng chuyển về cho nhiều đơn không khớp với từng đơn.', 'Bốn đơn, nội dung chỉ nói hai đơn.'),
    'S45': ('source_open', 'Người bán bị trả thiếu.', 'Số tiền, mã đơn, phần thiếu 5.000 đ.'),
}
FIELDS = ('case_id', 'source_id', 'url', 'site', 'page_date', 'accessed', 'quote', 'basis', 'taken_from_source', 'added_by_team', 'answer')


def write():
    sources = {row['id']: row for row in read_csv(SOURCED / 'sources.csv')[1]}
    rows = []
    for case in read_csv(SOURCED / 'answers.csv')[1]:
        basis, taken, added = CASES[case['case_id']]
        source = sources[case['group']]
        rows.append(dict(case_id=case['case_id'], source_id=source['id'], basis=basis, taken_from_source=taken, added_by_team=added,
                         answer=case['answer'] or 'để ngỏ', **{name: source[name] for name in ('url', 'site', 'page_date', 'accessed', 'quote')}))
    write_csv(SOURCED / 'provenance.csv', FIELDS, rows)
    return rows


def _plain(text):
    return re.sub(r'[\W_]+', '', unicodedata.normalize('NFC', html.unescape(text))).casefold()


def find(source):
    """True when every part of the quote is on the page today; None when the page cannot be read."""
    request = urllib.request.Request(source['url'], headers={'User-Agent': 'Mozilla/5.0', 'Accept-Language': 'vi,en'})
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            body = response.read(8_000_000)
        if body.startswith(b'%PDF'):
            from pypdf import PdfReader
            page = ' '.join(part.extract_text() for part in PdfReader(io.BytesIO(body)).pages)
        else:
            page = re.sub(r'<(script|style).*?</\1>|<[^>]+>', ' ', body.decode('utf-8', 'replace'), flags=re.S | re.I)
    except (OSError, ValueError, ImportError):
        return None
    page = _plain(page)
    return all(_plain(part) in page for part in re.split(r'\[(?:ẩn|hidden)\]', source['quote']) if part.strip())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true')
    if parser.parse_args().check:
        used = {row['group'] for row in read_csv(SOURCED / 'answers.csv')[1]}
        sources = [row for row in read_csv(SOURCED / 'sources.csv')[1]]
        with ThreadPoolExecutor(max_workers=6) as pool:
            found = dict(zip([row['id'] for row in sources], pool.map(find, sources)))
        print(json.dumps({key: {True: 'found', False: 'NOT FOUND', None: 'page not readable'}[value] for key, value in found.items()}, indent=1))
        raise SystemExit(any(found[key] is False for key in used))
    print(f'{len(write())} cases with a source')
