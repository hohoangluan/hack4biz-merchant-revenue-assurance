"""Exact ranges on synthetic tables and the public mixed Vietnamese demo."""
from base64 import b64decode
from io import BytesIO
import os
from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject, RectangleObject

from backend.policy_catalog import pdf_reader


def _table():
    writer = PdfWriter()
    font = DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'),
                             NameObject('/BaseFont'): NameObject('/Helvetica')})
    for angle in (0, 90, 180, 270):
        page = writer.add_blank_page(600, 800)
        page.cropbox = RectangleObject([40, 40, 440, 640])
        page.rotate(angle)
        page[NameObject('/Resources')] = DictionaryObject({
            NameObject('/Font'): DictionaryObject({NameObject('/F1'): font})})
        stream = DecodedStreamObject()
        stream.set_data(b'BT /F1 12 Tf 80 580 Td (Fee COD) Tj 170 0 Td (4.000) Tj '
                        b'100 0 Td (4.000) Tj -270 -24 Td (Next row) Tj ET')
        page[NameObject('/Contents')] = writer._add_object(stream)
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


def _slices(row):
    values = []
    position = 0
    for start, end, (x, y, u, v) in row['layout']:
        assert 0 <= x < u <= 1 and 0 <= y < v <= 1
        assert position <= start < end <= len(row['text'])
        assert not row['text'][position:start].strip()
        value = row['text'][start:end]
        assert value.strip() == value and len(value.splitlines()) == 1
        values.append(value)
        position = end
    assert not row['text'][position:].strip()
    return values


def test_native_repeated_table_cells_match_actual_cropped_rotated_previews():
    pytest.importorskip('pypdfium2')
    image = pytest.importorskip('PIL.Image')
    raw = _table()
    pages, warnings = pdf_reader.read_pdf(raw)
    assert len(pages) == 4 and not warnings
    for page, row in zip(PdfReader(BytesIO(raw)).pages, pages):
        assert row['text'] == page.extract_text()
        assert _slices(row) == ['Fee COD', '4.000', '4.000', 'Next row']
        assert row['layout'][1][2] != row['layout'][2][2]
        with image.open(BytesIO(b64decode(pdf_reader.preview(raw, row['page'])))) as preview:
            w, h = preview.size
            for _, _, (x, y, u, v) in row['layout']:
                assert preview.crop((x*w, y*h, u*w, v*h)).convert('L').getextrema()[0] < 60
    assert pages[0]['layout'][1][2][0] == pytest.approx(.525, abs=.005)
    assert pages[0]['layout'][2][2][0] == pytest.approx(.775, abs=.005)


def test_vietnamese_mixed_demo_preserves_ocr_lines_and_repeated_dates():
    for library in ('pypdfium2', 'PIL.Image', 'tesserocr'):
        pytest.importorskip(library)
    model = Path(os.getenv('FINORA_OCR_TESSDATA') or Path.home() / '.cache' / 'finora' / 'tessdata')
    if not (model / 'vie.traineddata').exists():
        pytest.skip('Optional Vietnamese OCR model is not installed')
    raw = (Path(__file__).resolve().parents[3] / 'docs/examples/policy/contract-mixed-demo.pdf').read_bytes()
    (native, scan), _ = pdf_reader.read_pdf(raw)
    assert native['text'] == PdfReader(BytesIO(raw)).pages[0].extract_text()
    assert scan['method'] == 'ocr' and scan['lines']
    assert ' '.join(scan['text'].split()) == ' '.join(line for line, _ in scan['lines'] if line)
    for row in (native, scan):
        values = _slices(row)
        assert len(values) >= 12
        dates = [entry for label, entry in zip(values, row['layout']) if '2026-09-01' in label]
        assert len(dates) == 2 and dates[0][2][3] < dates[1][2][1]
    assert scan['layout'][0][2][2] < scan['layout'][1][2][0]  # a distant right-hand header


def test_exact_code_point_offsets_and_fail_closed_on_ambiguous_transcription():
    tokens = [('A💶', (0, 0, 15, 10), True), ('Phí', (20, 0, 32, 10), False),
              ('10', (80, 0, 100, 10), False), ('10', (80, 20, 100, 30), True)]
    text = 'A💶 Phí 10\r\n10'
    assert pdf_reader._layout(text, tokens, 100, 100) == [
        [0, 6, [0, 0, .32, .1]], [7, 9, [.8, 0, 1, .1]], [11, 13, [.8, .2, 1, .3]]]
    assert not pdf_reader._layout(text, tokens[:-1], 100, 100)
    assert not pdf_reader._layout(text.replace('10', '11', 1), tokens, 100, 100)
    assert not pdf_reader._layout(text, tokens[1:], 100, 100)
    many = [('X', (0, 0, 10, 10), True)] * (pdf_reader.MAX_LAYOUT + 10)
    assert len(pdf_reader._layout('X' * len(many), many, 100, 100)) == pdf_reader.MAX_LAYOUT
