from datetime import date, datetime

import pytest

from backend.resolution.lifecycle import InvalidTransition, transition
from backend.resolution.outcome import VerifiedOutcome, classify, recheck_due


def test_handoff_requires_approved_state():
    with pytest.raises(InvalidTransition):
        transition('awaiting_approval', 'handed_off')
    assert transition('approved', 'handed_off') == 'handed_off'


def test_watch_reopens_on_engine_recheck_day():
    assert not recheck_due('watching', '2026-12-04', date(2026, 12, 3))
    assert recheck_due('watching', '2026-12-04', date(2026, 12, 4))
    assert transition('watching', 'reopened') == 'reopened'


@pytest.mark.parametrize(('observed', 'reference', 'expected'), [
    ('2026-12-03T12:00:00+07:00', 'REQUEST', 'self_arrived'),
    ('2026-12-05T12:00:00+07:00', None, 'after_intervention'),
    ('2026-12-05T12:00:00+07:00', 'REQUEST', 'attributed_recovery'),
    (None, 'REQUEST', None),
])
def test_attribution_uses_evidence_time_and_exact_reference(observed, reference, expected):
    handoff = {'at': '2026-12-04T12:00:00+07:00', 'handoff_id': 'REQUEST', 'scope_key': 'scope'}
    outcome = VerifiedOutcome(100, datetime.fromisoformat(observed) if observed else None, reference)
    assert classify(outcome, handoff) == expected
