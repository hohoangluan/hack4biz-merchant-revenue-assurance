"""Two real local recognizers plus deterministic checks of isolation and failure handling."""
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest

from backend.policy_intake import second_reader as second
from backend.policy_catalog import pdf_reader


def test_only_geometry_and_pdf_enter_worker_and_positions_are_preserved(monkeypatch):
    monkeypatch.setattr(second, 'available', lambda: True)
    monkeypatch.setenv('FINORA_DB_TOKEN', 'fake-private-token')
    raw = b'%PDF-test'
    box = [.2, .2, .6, .4]
    regions = [dict(box=box, text='primary-guess'), dict(box=None), dict(box=[0, 0, 0, 0]),
               dict(box=[0, 0, 1, float('nan')]), dict(box=box, text='primary-guess')]

    def run(args, **kw):
        assert 'fake-private-token' not in str(kw) and 'primary-guess' not in str(kw)
        assert raw.decode() not in str(args)
        geometry, pdf = kw['input'].split(b'\n', 1)
        assert pdf == raw
        assert json.loads(geometry) == [2, [box, None, None, None, box]]
        assert kw['timeout'] == 15 and kw['stderr'] == subprocess.DEVNULL
        return SimpleNamespace(stdout=json.dumps(['100', 'unexpected', None, None, '110']).encode())

    monkeypatch.setattr(second.subprocess, 'run', run)
    assert second.read(raw, 2, regions) == ['100', None, None, None, '110']


def test_missing_or_corrupted_weights_and_timeouts_never_echo_primary(monkeypatch, tmp_path):
    monkeypatch.setenv('FINORA_SECOND_OCR_DIR', str(tmp_path))
    regions = [dict(box=[.2, .2, .3, .4], text='99.999')]
    assert not second.available()
    for name, (size, _) in second.FILES.items():
        (tmp_path / name).write_bytes(b'x' * size)
    assert not second.available()
    assert second.read(b'%PDF-dummy', 1, regions) == [None]
    monkeypatch.setattr(second, 'available', lambda: True)

    def fail(*args, **kwargs):
        raise subprocess.TimeoutExpired('isolated', timeout=15)

    monkeypatch.setattr(second.subprocess, 'run', fail)
    for _ in range(3):
        assert second.read(b'%PDF-dummy', 1, regions) == [None]
    monkeypatch.setattr(second.subprocess, 'run', lambda *a, **k: SimpleNamespace(stdout=b'["ok"]'))
    assert second.read(b'%PDF-dummy', 1, regions) == ['ok']
    assert second.read(b'%PDF-dummy', 1, regions * 2) == [None, None]
    assert second.read(b'%PDF-dummy', 51, regions) == [None]
    assert second.read(b'%PDF-' + bytes(2_000_000), 1, regions) == [None]
    assert second.read(b'%PDF-dummy', 1, regions * 601) == [None] * 601


def _require_models():
    directory = Path(os.getenv('FINORA_OCR_TESSDATA') or Path.home() / '.cache' / 'finora' / 'tessdata')
    if not second.available() or not (directory / 'vie.traineddata').exists():
        pytest.skip('Install the two optional local OCR readers to run this integration check')


def test_actual_second_reader_mixed_demo_is_independent_of_primary():
    _require_models()
    raw = (Path(__file__).resolve().parents[3] / 'docs/examples/policy/contract-mixed-demo.pdf').read_bytes()
    _, page = pdf_reader.read_pdf(raw)[0]
    primary = [page['text'][a:b] for a, b, _ in page['layout']]
    # Intentionally pass false suggestions. They must have no influence on the model.
    regions = [dict(box=box, text='9999-01-01') for _, _, box in page['layout']]
    values = second.read(raw, 2, regions)
    assert len(values) == len(primary) and all(values)
    assert values.count('Hiệu lực từ 2026-09-01.') == 2
    assert 'HỢP ĐỒNG CTR-0128' in values
    assert any('hãng vận chuyển.' in v for v in values)
    print('demo regions, matching, differing', len(values), sum(a == b for a, b in zip(values, primary)),
          sum(a != b for a, b in zip(values, primary)))


def test_synthetic_scan_with_amounts_days_and_negation():
    _require_models()
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype('arial.ttf', 40)
    except OSError:
        pytest.skip('Reproducible print probe needs Arial')
    labels = ['Phí vận chuyển 12.000 đồng', 'Mã hợp đồng CTR-0033', 'Hiệu lực từ 2026-09-01.',
              'Điều 4. Chiết khấu 2,5%', 'Không quá 15 ngày làm việc.', 'Giá trị còn lại 3.000.000 VND',
              'Hạn khiếu nại 12/12/2026']
    image = Image.new('L', (1200, 1600), 255)
    draw = ImageDraw.Draw(image)
    for i, text in enumerate(labels):
        draw.text((90, 120 + i * 90), text, font=font, fill=0)
    data = BytesIO()
    image.save(data, 'PDF', resolution=150, quality=97)
    raw = data.getvalue()
    page = pdf_reader.read_pdf(raw)[0][0]
    regions = [dict(text=page['text'][a:b], box=box) for a, b, box in page['layout']]
    values = second.read(raw, 1, regions)
    assert values == labels
    print('print probe labels, primary exact, secondary exact', len(labels),
          sum(r['text'] == label for r, label in zip(regions, labels)), len(values))
