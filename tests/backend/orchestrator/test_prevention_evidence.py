"""Case-level reviews feeding a channel recommendation, with no live model or persistent store."""
from copy import deepcopy
from dataclasses import replace
from datetime import datetime
import json

import pytest

from backend.agents.fake import ScriptedLLM
from backend.common.paths import DEFAULT_DATASET
from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.governance import output_guard
from backend.investigation.api import REPORT_KIND
from backend.orchestrator import prevention_evidence as evidence
from backend.policy_catalog import build_policy
from backend.prevention.api import channel_metrics
from backend.prevention.recommend import group_segments
from backend.prevention.signals import attach_signals
from backend.shared_state.zones import InMemoryZoneStore


WEB = ('WEB', 'CARD', 'ONEPAY', 'SHIPPING_OMITTED')
ORDERS = ['ORD-00394', 'ORD-01107']


@pytest.fixture(scope='module')
def merchants():
    if not DEFAULT_DATASET.is_dir():
        pytest.skip('BTC dataset is not present')
    cutoff = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
    data = ingest_package(DEFAULT_DATASET, 'signals', cutoff, merchants={'MCH-018', 'MCH-005'})
    rows = {}
    for mid, snapshot in data.snapshots.items():
        ctx = EvaluationContext(snapshot, build_policy(snapshot), cutoff)
        release = evaluate(ctx)
        segments = channel_metrics(ctx, release)['segments']
        attach_signals(ctx, release, segments)
        rows[mid] = (ctx, release, group_segments(segments))
    return rows


def _model(keys):
    replies = []
    for key in keys:
        replies.extend([dict(tool_calls=[dict(id='read', type='function', function=dict(
            name='read_trace', arguments=json.dumps(dict(case_key=key))))]),
            dict(claims=[dict(ref='trace:1', field='status', relation='present', value=None,
                              stance='supporting', statement='Đã đối chiếu trạng thái.')], ai_assessment='agrees')])
    return ScriptedLLM(dict(investigation=replies))


def test_only_checked_investigations_enter_the_aggregate_without_individual_values(merchants, scripted_guard):
    ctx, release, groups = merchants['MCH-018']
    store, model = InMemoryZoneStore(), _model(ORDERS)
    result = evidence.collect(store, ctx, release, model, groups, mode='cached')
    inv, policy = result[WEB]['investigation'], result[WEB]['policy']
    assert inv['case_count'] == inv['reviewed'] == inv['order_count'] == 2
    assert sum(inv['assessments'].values()) == sum(inv['cause_status'].values()) == policy['checked'] == 2
    assert inv['claim_checks'] == [dict(record='trace', field='status', stance='supporting', count=2)]
    assert policy['no_verified_terms'] == 2 and policy['paths'] == []
    assert all(x not in str(result) for x in ('ORD-', 'PAY-', 'MCH-', 'STL-', 'INV-', 'rationale', 'action_code'))
    assert len(model.calls) == 4
    assert evidence.collect(store, ctx, release, model, groups, mode='live', retry=True) == result
    assert len(model.calls) == 4
    assert all(len(store.history('Z4a', REPORT_KIND, ctx.merchant_id, k)) == 1 for k in ORDERS)


def test_unresolved_dispute_and_partial_checklist_never_supply_a_cause(merchants, scripted_guard):
    ctx, release, groups = merchants['MCH-018']
    store = InMemoryZoneStore()
    evidence.collect(store, ctx, release, _model(ORDERS), groups, mode='cached')
    mid = ctx.merchant_id
    store.put('Z4b', 'HumanDisposition', mid, ORDERS[0],
              dict(disposition='rejected', evidence_status='disputed'), 'investigation')
    invalid = store.get('Z4a', REPORT_KIND, mid, ORDERS[1])
    invalid['trace']['decision_review']['checks'].pop()
    store.put('Z4a', REPORT_KIND, mid, ORDERS[1], invalid, 'investigation', 1)
    failed = ScriptedLLM({})
    result = evidence.collect(store, ctx, release, failed, groups, mode='cached')[WEB]
    assert len(failed.calls) == 1
    inv = result['investigation']
    assert inv['disputed'] == 1 and inv['reviewed'] == 0 and inv['unavailable'] == 2
    assert not inv['cause_status'] and not inv['claim_checks']
    assert len(store.history('Z4a', REPORT_KIND, mid, ORDERS[0])) == 1


def test_blocked_or_stale_report_is_not_a_cause_confirmation(merchants, scripted_guard, monkeypatch):
    ctx, release, groups = merchants['MCH-018']
    store, model = InMemoryZoneStore(), _model(ORDERS)
    monkeypatch.setattr(output_guard, '_score', lambda data, q: dict.fromkeys(q, .95))
    result = evidence.collect(store, ctx, release, model, groups, mode='cached')
    inv = result[WEB]['investigation']
    assert inv['reviewed'] == 0 and inv['unavailable'] == 2 and not inv['assessments']
    monkeypatch.setattr(output_guard, '_score', lambda data, q: dict.fromkeys(q, .01))
    current = evidence.collect(store, ctx, release, _model(ORDERS), groups, mode='cached', retry=True)
    assert current[WEB]['investigation']['reviewed'] == 2
    newer = replace(release, release_id='REL-newer')
    result = evidence.collect(store, ctx, newer, ScriptedLLM({}), groups, mode='cached')
    assert result[WEB]['investigation']['reviewed'] == 0


def test_off_single_order_mixed_rail_or_wrong_merchant_cannot_start_investigation(merchants, scripted_guard):
    ctx, release, groups = merchants['MCH-018']
    store, model = InMemoryZoneStore(), _model(ORDERS)
    assert evidence.collect(store, ctx, release, model, groups, mode='off') == {}
    segment = deepcopy(next(row for row in groups['WEB'] if row.get('signal')))
    segment['signals'] = [dict(segment['signal'], order_refs=ORDERS[:1])]
    assert evidence.collect(store, ctx, release, model, {'WEB': [segment]}, mode='cached') == {}
    segment['signals'][0]['order_refs'] = ORDERS
    segment['partner'] = 'OTHER'
    assert evidence.collect(store, ctx, release, model, {'WEB': [segment]}, mode='cached') == {}
    with pytest.raises(PermissionError):
        evidence.collect(store, ctx, replace(release, merchant_id='other'), model, groups, mode='cached')
    assert not model.calls and not store._db.entries


def test_books_entries_share_a_case_and_policy_scope(merchants, scripted_guard, monkeypatch):
    ctx, release, groups = merchants['MCH-005']
    group = ('SFOOD', 'ESCROW', 'SHOPEEFOOD', 'COMMISSION_NOT_ACCRUED')
    row = next(s for s in groups['SFOOD'] if s['partner'] == 'SHOPEEFOOD')
    segment = dict(row, signals=[s for s in row['signals'] if s['code'] == group[-1]])
    calls = []
    original = evidence.check_policy

    def policy(*args):
        calls.append(args[-1])
        result = original(*args)
        result['review_paths'] = {group[-1]: dict(agreement_status='resolved', deadline_state='open',
                                                  deadline_answer='Private clause'),
                                  'UNRELATED': dict(agreement_status='conflict')}
        return result

    monkeypatch.setattr(evidence, 'check_policy', policy)
    key = 'BOOKS-' + group[-1]
    result = evidence.collect(InMemoryZoneStore(), ctx, release, _model([key]),
                              {'SFOOD': [segment, segment]}, mode='cached')[group]
    assert calls == [key]
    assert result['investigation']['case_count'] == 1 and result['investigation']['order_count'] == 3
    assert result['policy']['paths'] == [dict(agreement_status='resolved', deadline_state='open',
                                             penalty_basis=None, count=1)]
    assert 'Private clause' not in str(result)
