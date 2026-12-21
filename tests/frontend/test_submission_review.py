"""Verify published presentation inputs without writing or rendering any Office file."""
from pathlib import Path
from runpy import run_path

import pytest

review = run_path(str(Path(__file__).resolve().parents[2] / 'scripts/check_submission.py'))


def test_doc01_and_doc02_submitted_files():
    review['check']()


def test_doc01_imports_n18_percentages_and_positions_without_rewriting_submission():
    brd = (review['DOCS'] / 'brd/brd.md').read_text(encoding='utf8')
    template = (review['SUB'] / 'deck/slides/02-users.html').read_text(encoding='utf8')
    changed = brd.replace('47,0% thiếu quy trình', '45,5% thiếu quy trình')
    html = review['builder']['render_survey'](template, changed)
    assert '45,5%' in html and 'width:428px' in html and 'left:1025px' in html
    review['html_chart'](html, review['survey'](changed))
    with pytest.raises(ValueError):
        review['builder']['render_survey'](template, brd.replace('(N18)', ''))


@pytest.mark.parametrize('old,new', [
    ('53%', '54%'), ('width:442px', 'width:498px'), ('Thiếu chứng từ', 'Thiếu hồ sơ'),
])
def test_doc01_rejects_an_incorrect_label_value_or_bar(old, new):
    source = review['builder']['parse_slide'](review['SUB'] / 'deck/slides/02-users.html')['section']
    reference = review['survey']((review['DOCS'] / 'brd/brd.md').read_text(encoding='utf8'))
    with pytest.raises(AssertionError):
        review['html_chart'](source.replace(old, new), reference)


def test_doc02_stop_inconclusive_and_threshold_boundaries():
    gate = review['thresholds']((review['DOCS'] / 'brd/brd.md').read_text(encoding='utf8'))
    decision = review['decision']
    assert decision(gate, 19, 60, 0) == 'chưa đạt'
    assert decision(gate, 25, 49, 1) == 'chưa đạt'
    assert decision(gate, 20, 50, -1) == 'chưa đạt'
    assert decision(gate, 20, 50, 0) == 'tiếp tục kiểm chứng'
    assert decision(gate, 20, 50, 0, adequate=False) == 'chưa kết luận'
    assert decision(gate, 20, 50, 0, adequate=False, safe=False) == 'dừng'
