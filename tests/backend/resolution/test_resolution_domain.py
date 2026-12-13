from datetime import date, datetime
from types import SimpleNamespace

import pytest

from backend.resolution.lifecycle import InvalidTransition, transition
from backend.financial_intelligence.model import Allocation, Ref
from backend.resolution.outcome import VerifiedOutcome, classify, recheck_due, verified_outcome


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

def test_same_scope_cannot_attribute_real_recovery_to_simulated_handoff():
    handoff = {'at': '2026-12-04T12:00:00+07:00', 'handoff_id': 'REQUEST', 'scope_key': 'scope', 'simulated': True}
    time = datetime.fromisoformat('2026-12-05T12:00:00+07:00')
    assert classify(VerifiedOutcome(100, time, 'different', 'scope'), handoff) == 'after_intervention'
    assert classify(VerifiedOutcome(100, time, 'REQUEST', 'scope'), handoff) == 'after_intervention'
    assert classify(VerifiedOutcome(100, time, simulated=True), None) is None

def test_closure_needs_pinned_incremental_net_and_no_open_successor():
    prior = '2026-12-02T23:59:59+07:00'
    cut = '2026-12-06T23:59:59+07:00'
    source = SimpleNamespace(key='credit', merchant_id='shop', get={'booking_date': date(2026, 12, 4)}.get)
    ctx = SimpleNamespace(merchant_id='shop', as_of=datetime.fromisoformat(cut), snapshot=SimpleNamespace(
        snapshot_digest='snapshot', records=lambda collection: [source] if collection == 'bank_statement' else []))
    ref = dict(merchant_id='shop', release_id='old', case_key='order', obligation_ids=['old'], amount_at_stake_vnd=100)
    case = dict(case_ref=ref, order_ids=['order'])
    proposal = dict(obligation_kind='collect_from_partner', release_as_of=prior, release_id='old',
                    recoverable_vnd=100, action_kind='claim')
    release = SimpleNamespace(merchant_id='shop', as_of=cut, release_id='new', input_versions={'snapshot_digest': 'snapshot'},
                              may_activate=True, obligations=[], findings=[], event_intents=[], allocations=[],
                              orders=[SimpleNamespace(order_id='order', merchant_id='shop', money_state='received',
                                                      attributed_receipt_vnd=130)])
    assert verified_outcome(release, case, proposal) is None
    assert verified_outcome(release, case, proposal, ctx=ctx) is None
    release.allocations = [Allocation('bank->order', Ref('bank_statement', 'credit'), Ref('sales_orders', 'order'),
                                      30, 'test')]
    assert verified_outcome(release, case, proposal, ctx=ctx) is None
    release.allocations[0] = Allocation('bank->order', Ref('bank_statement', 'credit'), Ref('sales_orders', 'order'),
                                        100, 'test')
    assert verified_outcome(release, case, proposal, ctx=ctx).amount_vnd == 100
    release.findings = [SimpleNamespace(finding_key='successor-finding', scope_id='order')]
    release.obligations = [SimpleNamespace(obligation_id='successor', status='open', amount_vnd=30,
                                           kind='collect_from_partner', finding_keys=('successor-finding',))]
    assert verified_outcome(release, case, proposal, ctx=ctx) is None
