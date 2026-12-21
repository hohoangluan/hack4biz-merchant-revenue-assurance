"""Build four synthetic Vietnamese OCR holdout pages without invoking any recognizer.

Run python -B scripts/ocr_holdout.py from the repository root. The output directory
contains only synthetic PNG files and their answer key. Never pass the answer key
to a recognizer. Cell IDs and boxes are positional, not derived from predictions.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import unicodedata

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont


OUTPUT = Path(__file__).resolve().parents[1] / '.cache' / 'cfocr-holdout'
WIDTH = 1440
MARGIN = 48
TOP = 128

# All amounts, codes and statements are invented. Repetitions and reversals are
# intentional. In particular a number occurring elsewhere is not evidence for a cell.
PAGES = [
    dict(id='h01', title='Bảng điều chỉnh phí', widths=[212, 402, 300, 430], align='lrrr',
         height=90, font='sans', size=42, ruled=True, rows=[
             ['Mã dòng', 'Điều chỉnh (đ)', 'Tỷ lệ', 'Ngày ghi sổ'],
             ['D-081', '-1.080.900', '0,08%', '03/09/2027'],
             ['D-018', '1.080.900', '0,80%', '09/03/2027'],
             ['D-180', '-1.008.900', '0,08%', '03/09/2027'],
             ['D-108', '1.008.900', '0,80%', '09/03/2027'],
             ['D-801', '1.080.090', '1,05%', '29/02/2028'],
             ['D-810', '-1.080.090', '1,50%', '28/02/2028'],
         ]),
    dict(id='h02', title='Phụ lục thay đổi điều kiện', widths=[160, 592, 592], align='lll',
         height=86, font='serif', size=40, ruled=False, rows=[
             ['Mục', 'Bản trước', 'Bản thay thế'],
             ['A.01', 'Đã hoàn trả', 'Đã hoãn trả'],
             ['A.10', 'Đã hoãn trả', 'Đã hoàn trả'],
             ['B.03', 'Được miễn phí hoàn', 'Không được miễn phí hoàn'],
             ['B.08', 'Không được miễn phí hoàn', 'Được miễn phí hoàn'],
             ['C.06', 'Đã thu hộ', 'Chưa thu hộ'],
             ['C.09', 'Chưa thu hộ', 'Đã thu hộ'],
             ['D.05', 'Tính từ ngày gửi', 'Tính đến ngày gửi'],
             ['D.50', 'Tính đến ngày gửi', 'Tính từ ngày gửi'],
         ]),
    dict(id='h03', title='Điều khoản tra soát', widths=[1344], align='l', height=79,
         font='sans', size=38, ruled=False, soft=True, rows=[
             ['Điều kiện theo từng gói dịch vụ'],
             ['Gói A. Không phạt nếu bàn giao trước 08:05 ngày 05/08/2027.'],
             ['Gói B. Phạt nếu bàn giao trước 08:50 ngày 08/05/2027.'],
             ['Gói C. Hạn khiếu nại là 17 ngày làm việc kể từ ngày đối soát.'],
             ['Gói D. Hạn khiếu nại là 7 ngày làm việc kể từ ngày đối soát.'],
             ['Gói E. Phí thu hộ tối thiểu 10.050 đ, tối đa 100.500 đ.'],
             ['Gói F. Phí thu hộ tối thiểu 10.500 đ, tối đa 100.050 đ.'],
             ['Gói G. Không tính lãi chậm trả trong kỳ hạn T+1.'],
             ['Gói H. Tính lãi chậm trả trong kỳ hạn T+7.'],
         ]),
    dict(id='h04', title='Đối chiếu số dư từng lô (đồng)', widths=[186, 260, 298, 302, 298],
         align='llrrr', height=73, font='serif', size=35, ruled=True, soft=True, rows=[
             ['Mã lô', 'Ngày chốt', 'Số dư đầu', 'Biến động', 'Số dư cuối'],
             ['L-007', '12/01/2028', '800.008', '(80.008)', '720.000'],
             ['L-070', '01/12/2028', '800.008', '80.008', '880.016'],
             ['L-700', '12/01/2028', '880.016', '(80.008)', '800.008'],
             ['L-017', '21/02/2028', '720.000', '80.008', '800.008'],
             ['L-071', '12/02/2028', '1.000.000', '-11.100', '988.900'],
             ['L-107', '21/02/2028', '1.000.000', '-1.110', '998.890'],
             ['L-170', '12/02/2028', '998.890', '1.110', '1.000.000'],
             ['L-710', '21/02/2028', '988.900', '11.100', '1.000.000'],
         ]),
]


def _font(family, size, bold=False):
    face = ('times' if family == 'serif' else 'arial') + ('bd' if bold else '') + '.ttf'
    try:
        return ImageFont.truetype(face, size)
    except OSError:
        fallback = 'DejaVu' + family.capitalize() + ('-Bold' if bold else '') + '.ttf'
        return ImageFont.truetype(fallback, size)


def _render(spec, output):
    widths, row_height = spec['widths'], spec['height']
    assert sum(widths) == WIDTH - 2*MARGIN
    title = spec['title'] + ' · Mẫu giả lập'
    rows = [[title], *spec['rows']]
    height = TOP + row_height * len(spec['rows']) + MARGIN
    image = Image.new('L', (WIDTH, height), 255)
    draw = ImageDraw.Draw(image)
    cells = []
    for r, row in enumerate(rows, 1):
        top = MARGIN//2 if r == 1 else TOP + (r-2)*row_height
        bottom = TOP-14 if r == 1 else top + row_height
        if r == 2:
            draw.rectangle((MARGIN, top, WIDTH-MARGIN, bottom), fill=232)
        if r >= 2:
            draw.line((MARGIN, bottom, WIDTH-MARGIN, bottom), fill=160 if spec['ruled'] else 222)
        x = MARGIN
        spans = widths if r > 1 else [sum(widths)]
        assert len(spans) == len(row)
        for c, (value, span) in enumerate(zip(row, spans), 1):
            if spec['ruled'] and r >= 2 and c > 1:
                draw.line((x, top, x, bottom), fill=164)
            size = 43 if r == 1 else spec['size']
            while True:
                font = _font(spec['font'], size, r < 3)
                left, up, right, down = font.getbbox(value)
                if right-left <= span - 44 and down-up <= bottom-top-22:
                    break
                size -= 1
                if size < 25:
                    raise ValueError(f"Text too wide for {spec['id']} row {r} column {c}")
            offset = x+22 if r == 1 or spec['align'][c-1] == 'l' else x+span-22-(right-left)
            y = (top+bottom-(down-up))//2
            # Measure the actual ink rather than a font's typographic side bearings.
            ink = Image.new('L', (right-left, down-up))
            ImageDraw.Draw(ink).text((-left, -up), value, font=font, fill=255)
            image.paste(22, (offset, y, offset+ink.width, y+ink.height), ink)
            a, b, u, v = ink.getbbox()
            box = [round(n/d, 7) for n, d in zip((offset+a, y+b, offset+u, y+v), image.size * 2)]
            cells.append(dict(id=f"{spec['id']}.{r}.{c}", row=r, col=c, text=value,
                              box=box, critical=r > 2))
            x += span
    if spec.get('soft'):
        # A second, lower-resolution printing condition without geometric distortion.
        image = image.resize((WIDTH//2, height//2), Image.Resampling.LANCZOS)
        image = image.resize((WIDTH, height), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(.55))
        light = Image.linear_gradient('L').resize(image.size).point(lambda n: 208 + 47*n/255)
        image = ImageChops.multiply(image, light)
    path = output / (spec['id'] + '.png')
    image.convert('RGB').save(path)
    return dict(id=spec['id'], image=path.name, width=WIDTH, height=height,
                sha256=sha256(path.read_bytes()).hexdigest(), text='\n'.join('\t'.join(row) for row in rows),
                rows=rows, cells=cells)


def _norm(value):
    return ' '.join(unicodedata.normalize('NFC', value).split()) if isinstance(value, str) else ''


def score_cells(page, predictions):
    """Score by cell ID. A match in a different row or column cannot rescue an error."""
    expected = {c['id']: c['text'] for c in page['cells']}
    critical = {c['id'] for c in page['cells'] if c['critical']}
    wrong = [key for key, value in expected.items() if _norm(predictions.get(key)) != _norm(value)]
    extra = sorted(set(predictions) - expected.keys())
    return dict(correct=len(expected)-len(wrong), total=len(expected),
                critical_correct=len(critical.difference(wrong)), critical_total=len(critical),
                wrong=wrong, extra=extra, exact=not wrong and not extra)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=OUTPUT)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    pages = [_render(spec, args.out) for spec in PAGES]
    (args.out / 'expected.json').write_text(json.dumps(pages, ensure_ascii=False, indent=2) + '\n', 'utf-8')
    for page in pages:
        print(page['image'], len(page['cells']), 'cells,', sum(c['critical'] for c in page['cells']), 'critical')


if __name__ == '__main__':
    main()
