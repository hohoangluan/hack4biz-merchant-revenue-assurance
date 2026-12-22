"""Exact citations, OCR fallback and the public preview boundary."""
import base64
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import subprocess
import unicodedata

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject, NumberObject

from backend.policy_catalog import pdf_reader
from backend.policy_catalog.documents import extract, read_contract, verify_quote


def _body(raw, kind='pdf'):
    return dict(format=kind, source_kind='private_contract', content=base64.b64encode(raw).decode())


def _bytes(writer):
    file = BytesIO()
    writer.write(file)
    return file.getvalue()


def _mixed(image=None, *, logo=False, footer=True):
    """One text page, one scanned page with a searchable footer but no searchable clause."""
    writer = PdfWriter()
    font = DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'),
                             NameObject('/BaseFont'): NameObject('/Helvetica')})
    first = writer.add_blank_page(600, 800)
    first[NameObject('/Resources')] = DictionaryObject({
        NameObject('/Font'): DictionaryObject({NameObject('/F1'): font})})
    layer = DecodedStreamObject()
    layer.set_data(b'BT /F1 12 Tf 20 700 Td (Article 2. Appeal within 17 business days from settlement date.) Tj ET')
    first[NameObject('/Contents')] = writer._add_object(layer)

    second = writer.add_blank_page(600, 800)
    bitmap = DecodedStreamObject()
    width, height = image.size if image is not None else (600, 800)
    bitmap.update({NameObject('/Type'): NameObject('/XObject'), NameObject('/Subtype'): NameObject('/Image'),
                   NameObject('/Width'): NumberObject(width), NameObject('/Height'): NumberObject(height),
                   NameObject('/BitsPerComponent'): NumberObject(8), NameObject('/ColorSpace'): NameObject('/DeviceGray')})
    bitmap.set_data(image.tobytes() if image is not None else b'\xff' * width * height)
    second[NameObject('/Resources')] = DictionaryObject({
        NameObject('/Font'): DictionaryObject({NameObject('/F1'): font}),
        NameObject('/XObject'): DictionaryObject({NameObject('/Scan'): writer._add_object(bitmap.flate_encode())})})
    layer = DecodedStreamObject()
    size = b'60 0 0 80' if logo else b'600 0 0 800'
    layer.set_data(b'q ' + size + b' 0 0 cm /Scan Do Q' + (b' BT /F1 10 Tf 300 15 Td (2) Tj ET' if footer else b''))
    second[NameObject('/Contents')] = writer._add_object(layer)
    return _bytes(writer)


def test_missing_ocr_keeps_text_layer_and_warns_on_affected_page(monkeypatch, tmp_path):
    monkeypatch.setenv('FINORA_OCR_TESSDATA', str(tmp_path))
    raw = _mixed()
    doc = read_contract(_body(raw))
    assert doc['sha256'] == sha256(raw).hexdigest()
    assert [(p['page'], p['method'], p['confidence']) for p in doc['pages']] == [
        (1, 'native', None), (2, 'native', None)]
    assert len(doc['warnings']) == 1
    assert 'Trang 2' in doc['warnings'][0] and 'OCR' in doc['warnings'][0]
    assert verify_quote(doc, 1, '17 business days')
    assert not verify_quote(doc, 1, '7 business days')
    assert not verify_quote(doc, 2, '17 business days')
    preview = extract(_body(raw))
    assert 'pages' not in preview and preview['warnings'] == doc['warnings']
    [candidate] = preview['candidates']
    assert candidate['reference'] == 'Trang 1 · Article 2'
    assert verify_quote(doc, candidate['page'], candidate['excerpt'])


def test_no_ocr_empty_scan_and_small_logo(monkeypatch, tmp_path):
    monkeypatch.setenv('FINORA_OCR_TESSDATA', str(tmp_path))
    doc = read_contract(_body(_mixed(footer=False)))
    assert doc['pages'][1] == dict(page=2, method='ocr', text='', confidence=None)
    assert 'OCR' in doc['warnings'][0]
    logo = read_contract(_body(_mixed(logo=True)))
    assert not logo['warnings'] and logo['pages'][1]['method'] == 'native'


def test_exact_quote_verification_and_text_digest():
    text = 'Điều 2.\n Phản hồi trong 7 ngày làm việc.'
    doc = read_contract(dict(format='text', source_kind='public_policy', content=text))
    assert doc['sha256'] == sha256(text.encode()).hexdigest()
    assert doc['pages'] == [dict(page=1, text=text, method='native', confidence=None)]
    assert verify_quote(doc, 1, unicodedata.normalize('NFD', text.replace('\n', ' ')))
    assert not verify_quote(doc, 1, text.replace('7 ngày', '2 ngày'))
    for page, quote in [(1, ''), (1, None), (True, text), (0, text), (2, text)]:
        assert not verify_quote(doc, page, quote)
    amount = read_contract(dict(format='text', source_kind='private_contract', content='Phí 125.000 đồng'))
    assert not verify_quote(amount, 1, 'Phí 125')
    assert not verify_quote(amount, 1, '000 đồng')


def test_excel_keeps_sheets_separate_and_preserves_row_references():
    from openpyxl import Workbook
    book = Workbook()
    for number, sheet in enumerate([book.active, book.create_sheet('Phụ lục')], 1):
        sheet.append(['Phí COD'])
        sheet.append([None])
        sheet.append([f'{number}%'])
    stream = BytesIO()
    book.save(stream)
    body = _body(stream.getvalue(), 'xlsx')
    doc = read_contract(body)
    assert doc['pages'][1]['text'].splitlines()[2] == 'Phí COD: 2%'
    assert verify_quote(doc, 2, 'Phí COD: 2%') and not verify_quote(doc, 1, 'Phí COD: 2%')
    assert extract(body)['candidates'][1]['reference'] == 'Phụ lục · dòng 3'


def test_low_confidence_page_is_not_a_financial_candidate(monkeypatch):
    warning = 'Trang 1 có chất lượng OCR thấp.'
    page = dict(page=1, method='ocr', text='Điều 1. Phí COD 2%.', confidence=0.51)
    monkeypatch.setattr('backend.policy_catalog.documents.read_pdf', lambda raw: ([page], [warning]))
    result = extract(_body(b'%PDF-'))
    assert not result['candidates'] and result['skipped'] == 1 and result['warnings'] == [warning]


def test_reject_bad_payloads_and_oversize_documents():
    many = PdfWriter()
    for _ in range(pdf_reader.MAX_PAGES + 1):
        many.add_blank_page(600, 800)
    encrypted = PdfWriter()
    encrypted.add_blank_page(600, 800)
    encrypted.encrypt('synthetic')
    for body in [_body(_bytes(many)), _body(_bytes(encrypted)), _body(b'%PDF-not-a-document'),
                 _body(b''), dict(_body(b''), content='not-base64'),
                 dict(_body(b''), source_kind='untrusted'),
                 dict(_body(b''), format='text', content='x' * (pdf_reader.MAX_CHARS + 1)),
                 _body(b'a' * (2 * 1024 * 1024 + 1))]:
        with pytest.raises(ValueError):
            read_contract(body)


def test_timeout_does_not_persist_content_or_expose_credentials(monkeypatch):
    secret = 'private-synthetic-data'
    monkeypatch.setenv('FINORA_DB_TOKEN', secret)
    work = []

    def timed_out(argv, **params):
        assert secret not in str(argv) + str(params['env'])
        assert params['stderr'] == subprocess.DEVNULL
        work.append(Path(params['cwd']))
        assert work[-1].is_dir()
        raise subprocess.TimeoutExpired(argv, params['timeout'])

    monkeypatch.setattr(pdf_reader.subprocess, 'run', timed_out)
    with pytest.raises(ValueError, match='timed out') as error:
        read_contract(_body(b'%PDF-' + secret.encode()))
    assert secret not in str(error.value)
    assert not work[0].exists()


def test_scan_pixel_budget_is_enforced_before_rendering():
    class BoundPage:
        def get_size(self):
            return 1200, 1200

    with pytest.raises(ValueError, match='budget'):
        pdf_reader._render(BoundPage(), None, pdf_reader.MAX_TOTAL_PIXELS)


def test_real_vietnamese_scan_and_wrong_day():
    for library in ('pypdfium2', 'PIL.Image', 'tesserocr'):
        pytest.importorskip(library)
    model = Path(os.getenv('FINORA_OCR_TESSDATA') or Path.home() / '.cache' / 'finora' / 'tessdata')
    if not (model / 'vie.traineddata').exists():
        pytest.skip('Optional Vietnamese OCR model is not installed')
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype('arial.ttf', 35)
    except OSError:
        font = ImageFont.truetype('DejaVuSans.ttf', 35)
    image = Image.new('L', (1200, 1600), 'white')
    draw = ImageDraw.Draw(image)
    draw.multiline_text((80, 200), 'Điều 4. Thời hạn khiếu nại\n'
                        'Khiếu nại trong 7 ngày làm việc kể từ ngày lập bảng kê.\n'
                        'Đối chiếu số tiền và chứng từ trước khi gửi yêu cầu.',
                        font=font, fill='black', spacing=25)
    body = _body(_mixed(image))
    doc = read_contract(body)
    first, second = doc['pages']
    assert first['method'] == 'native' and second['method'] == 'ocr'
    assert 0.80 <= second['confidence'] <= 1
    assert verify_quote(doc, 2, '7 ngày làm việc')
    assert not verify_quote(doc, 2, '2 ngày làm việc')
    assert not verify_quote(doc, 1, '7 ngày làm việc')
    preview = extract(body)
    candidate = next(row for row in preview['candidates'] if row['page'] == 2)
    assert candidate['reference'].startswith('Trang 2')
    assert candidate['method'] == 'ocr' and candidate['fields']['deadline_days'] == 7
    assert verify_quote(doc, 2, candidate['excerpt'])
