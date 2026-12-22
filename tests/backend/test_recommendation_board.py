"""Board fields are suggestions, never a second financial contract."""
import pytest

from backend.agents.board import CASE, CASE_TEMPLATES, checked_board

GOOD = dict(template='claim', wording='direct', emphasis='evidence', blocks=['evidence'], refs=['payments:local'])


@pytest.mark.parametrize('bad', [
    dict(amount=12), dict(deadline='2000-01-01'), dict(owner='MCH-999'), dict(template='refund'),
    dict(wording='<img src=x>'), dict(emphasis='https://example.org'), dict(blocks=['approval', 'future']),
    dict(refs=['payments:foreign']), dict(refs=[{}]), dict(blocks=[None]), dict(blocks=['__proto__']),
])
def test_untrusted_layout_cannot_publish_values_or_hide_a_control(bad):
    board, status = checked_board({**GOOD, **bad}, 'claim', 'ai', records={'payments:local': {}})
    assert status in {'invalid_layout', 'unknown_reference'}
    assert board['template'] == 'claim' and board['blocks'] == list(CASE)
    assert board['refs'] == [] and set(board) == set(GOOD)


def test_valid_layout_preserves_decision_and_fills_missing_blocks():
    board, status = checked_board(GOOD, 'claim', 'ai', records={'payments:local': {}})
    assert status == 'accepted' and board['refs'] == GOOD['refs']
    assert board['blocks'] == ['evidence', 'owner', 'timing', 'approval']
    assert checked_board(GOOD, 'claim', 'fallback', records={})[1] == 'rules'


def test_every_action_kind_has_a_default_layout():
    for choice, template in CASE_TEMPLATES.items():
        assert checked_board(None, choice, 'ai', records={})[0]['template'] == template
