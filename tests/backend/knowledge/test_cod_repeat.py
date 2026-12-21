"""Repeated COD work across two shops, with the real offline Recovery context."""
from datetime import timedelta
from pathlib import Path

import pytest

from backend.governance.identity import Principal
from backend.knowledge import lifecycle
from backend.knowledge.api import case_subject, search_knowledge
from backend.recovery import agent


SHOP, OTHER = 'MCH-902', 'MCH-901'
SUBJECT = {'partner': 'GHN', 'method': 'COD', 'channel': 'WEB'}
OLD = 'Tổ đối soát A nhận vận đơn và bảng kê.'
NEW = 'Tổ đối soát B nhận vận đơn, bảng kê và sao kê đã che.'
FOREIGN = 'Tổ đối soát C chỉ nhận biên bản giấy.'
EXPECTED = {
    'ORD-80037': ('claim_cod', 530_750, None),
    'ORD-80038': ('wait_and_recheck', 0, '2026-12-03'),
    'ORD-80039': ('claim_cod', 550_450, None),
}


@pytest.mark.parametrize('stage', ['absent', 'pending', 'confirmed', 'revised', 'expired'])
def test_ghn_contact_reuse_cannot_change_claim_or_grace(monkeypatch, stage):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[3] / 'scripts'))
    from merchant_scenarios import evaluate as bm

    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
    entry, = bm.run_pipeline(bm.PACKAGE, bm.CUT, {SHOP}).results
    store = bm.InMemoryZoneStore()
    ctx, release = entry.context, entry.release
    bm.sync_cases(store, release)
    assert bm.build_knowledge(store, ctx, release, bm.CUT, dataset=bm.PACKAGE)['status'] == 'ok'
    history = store.get('Z11', 'release_view', SHOP, 'current')['historical_cases']
    outcomes = {row['order_id']: row['outcome'] for row in history if row['partner'] == 'GHN'}
    assert {key: value['kind'] for key, value in outcomes.items()} == {
        'ORD-80032': 'later_receipt_unattributed',
        'ORD-80033': 'later_receipt_unattributed',
        'ORD-80034': 'later_receipt_unattributed',
        'ORD-80035': 'still_open',
        'ORD-80036': 'still_open',
    }
    assert not any(item['resolution_proven'] for item in outcomes.values())

    # A shared accountant can see two merchants with conflicting procedures.
    actor = Principal('ACC-MAI', 'Mai', {SHOP: 'accountant', OTHER: 'accountant'})
    created = bm.CUT - timedelta(days=12)
    monkeypatch.setattr(lifecycle, '_clock', lambda: created)
    foreign = lifecycle.add_business_note(store, actor, OTHER, dict(subject=SUBJECT, statement=FOREIGN))
    lifecycle.confirm(store, actor, foreign.item_id, foreign.version, merchant_id=OTHER)
    assert search_knowledge(store, OTHER, SUBJECT, bm.CUT, 1)[0]['statement'] == FOREIGN
    expected_notes = []
    if stage != 'absent':
        expiry = bm.CUT + timedelta(days=-1 if stage == 'expired' else 7)
        note = lifecycle.add_business_note(store, actor, SHOP, dict(
            subject=SUBJECT, statement=OLD, valid_to=expiry.isoformat()))
        if stage != 'pending':
            note = lifecycle.confirm(store, actor, note.item_id, note.version, merchant_id=SHOP)
        if stage == 'revised':
            changed = bm.CUT - timedelta(days=2)
            monkeypatch.setattr(lifecycle, '_clock', lambda: changed)
            note = lifecycle.revise(store, actor, note.item_id, note.version, {'statement': NEW}, merchant_id=SHOP)
            prior = search_knowledge(store, SHOP, SUBJECT, changed - timedelta(seconds=1), 1)
            assert prior[0]['statement'] == OLD and prior[0]['version'] == note.version - 1
        if stage in ('confirmed', 'revised'):
            expected_notes = [(note.item_id, note.version, NEW if stage == 'revised' else OLD,
                               actor.account_id, expiry.isoformat())]

    # Observe what actually reaches Recovery without substituting its decision.
    contexts = {}
    run_agent = agent.run_agent

    def capture(*args, **kwargs):
        context = kwargs['context']
        contexts[context['case']['case_key']] = context
        return run_agent(*args, **kwargs)

    monkeypatch.setattr(agent, 'run_agent', capture)
    for key, expected in EXPECTED.items():
        assert SUBJECT.items() <= case_subject(ctx, release, key).items()
        plan = bm.propose(store, ctx, release, key, None, bm.CUT, dataset=bm.PACKAGE)
        assert (plan.action_code, plan.recoverable_vnd, plan.recheck_on) == expected
        assert plan.source == 'fallback' and not plan.knowledge_cited
        items = contexts[key]['knowledge']
        assert all(row['merchant_id'] == SHOP and not row.get('can_suggest_wait') for row in items)
        assert [(row['item_id'], row['version'], row['statement'], row['confirmed_by'], row['valid_to'])
                for row in items if row['tier'] == 'verified'] == expected_notes
    assert {row['case_key'] for row in contexts['ORD-80037']['similar_cases']} == set(outcomes)
    assert not contexts['ORD-80038']['similar_cases']
