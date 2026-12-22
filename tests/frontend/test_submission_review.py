"""Verify published presentation inputs without writing or rendering any Office file."""
from pathlib import Path
from runpy import run_path

import pytest

review = run_path(str(Path(__file__).resolve().parents[2] / 'scripts/check_submission.py'))


def brd():
    return (review['DOCS'] / 'brd/brd.md').read_text(encoding='utf8')


def test_submitted_brd_deck_and_prompts_agree():
    review['check']()


def test_survey_requires_the_cited_source():
    assert set(review['survey'](brd()).values()) == {42, 53, 47}
    with pytest.raises(ValueError):
        review['survey'](brd().replace('[14]', ''))


@pytest.mark.parametrize('old,new', [('189.55', '198.55'), ('<section', '<div')])
def test_deck_check_rejects_a_changed_figure_or_missing_slide(old, new):
    source = review['DECKS'][0].read_text(encoding='utf8')
    assert old in source
    with pytest.raises(AssertionError):
        review['check_deck'](source.replace(old, new), review['survey'](brd()), review['bank_npv'](brd()))


def test_pilot_stop_inconclusive_and_threshold_boundaries():
    gate = review['thresholds'](brd())
    decision = review['decision']
    assert decision(gate, 19, 60, 0) == 'chưa đạt'
    assert decision(gate, 25, 49, 1) == 'chưa đạt'
    assert decision(gate, 20, 50, -1) == 'chưa đạt'
    assert decision(gate, 20, 50, 0) == 'tiếp tục kiểm chứng'
    assert decision(gate, 20, 50, 0, adequate=False) == 'chưa kết luận'
    assert decision(gate, 20, 50, 0, adequate=False, safe=False) == 'dừng'
