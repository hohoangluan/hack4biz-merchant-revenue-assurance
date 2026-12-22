from dataclasses import replace
from datetime import date, datetime

import pytest

from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.agents.fake import ScriptedLLM
from backend.shared_state.errors import VersionConflict
from backend.contracts.cases import case_refs
from backend.governance.identity import Principal
from backend.recovery import api as recovery
from backend.recovery.context import bind_context
from backend.resolution import api as resolution
from backend.resolution.handoff import SIMULATION_LABEL
from backend.resolution.lifecycle import InvalidTransition
from backend.orchestrator.service import Orchestrator
from backend.shared_state.zones import InMemoryZoneStore


def propose_and_drain(store, ctx, release, key, llm):
    workflow = Orchestrator(store._db, None, llm)
    workflow.store = store
    return workflow.propose(ctx, release, key)

def test_cod_overdue_uses_net_obligation(demo, monkeypatch, confirm_finding):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    result = recovery.propose(store, ctx, release, 'ORD-00047', None, ctx.as_of)
    assert resolution.get_case(store, ctx.merchant_id, result.case_key) is None
    workflow = Orchestrator(store._db, None)
    workflow.drain(ctx, release)
    workflow.drain(ctx, release)
    case = store.get('Z6', 'CaseLifecycle', ctx.merchant_id, result.case_key)
    assert case['plan_bindings'] == [dict(proposal_id=result.proposal_id, version=result.version, release_id=release.release_id)]
    obligation = next(item for item in bind_context(ctx, release, 'ORD-00047').obligations
                      if item.kind == 'collect_from_partner')
    assert result.action_kind == 'claim' and result.amount_basis == 'net'
    assert result.recoverable_vnd == obligation.amount_vnd == 418_460
    assert result.responsible_party == obligation.counterparty
    assert result.approval_requirement['approvers_required'] == 1
    assert resolution.get_case(store, ctx.merchant_id, result.case_key)['status'] == 'awaiting_confirmation'
    accountant = Principal('acc', 'Accountant', {ctx.merchant_id: 'accountant'})
    confirm_finding(store, ctx, release, result.case_key, accountant)
    assert resolution.get_case(store, ctx.merchant_id, result.case_key)['status'] == 'awaiting_approval'
    assert len(store.outbox(ctx.merchant_id, 'ResolutionPlanProposed')) == 1


def test_duplicate_capture_uses_customer_gross_and_tops_queue(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-011']
    resolution.sync_cases(store, release)
    result = propose_and_drain(store, ctx, release, 'ORD-00373', None)
    assert (result.action_kind, result.amount_basis, result.recoverable_vnd) == ('refund', 'gross', 931_000)
    assert result.priority_rank == 1
    assert resolution.queue(store, ctx.merchant_id)[0]['case_ref']['customer_money'] is True


def test_in_transit_no_chase_or_approval(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    result = propose_and_drain(store, ctx, release, 'ORD-02186', None)
    assert result.action_kind == 'wait_and_recheck'
    assert set(result.valid_actions) <= {'wait_and_recheck', 'no_action'}
    assert date.fromisoformat(result.recheck_on) == date(2026, 12, 4)
    assert result.recoverable_vnd == result.approval_requirement['approvers_required'] == 0
    assert resolution.get_case(store, ctx.merchant_id, result.case_key)['status'] == 'watching'


@pytest.mark.parametrize(('invalid_action', 'amount'), [(True, 418_460), (False, 1)])
def test_agent_cannot_select_unlisted_action_or_change_amount(demo, monkeypatch, invalid_action, amount):
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    monkeypatch.setattr('backend.agents.gemini_decision.score_checks', lambda data, questions: dict.fromkeys(questions, 0.01))
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    baseline = propose_and_drain(store, ctx, release, 'ORD-00047', ScriptedLLM({}))
    output = dict(action_code='invalid' if invalid_action else baseline.action_code,
                  recoverable_vnd=amount, amount_basis='net',
                  knowledge_cited=[])
    llm = ScriptedLLM({'recovery': [output, output]})   # One correction turn, then the rule-based plan.
    result = propose_and_drain(store, ctx, release, 'ORD-00047', llm)
    assert len(llm.calls) == 2
    assert result.source == 'fallback'
    assert result.action_code == baseline.action_code and result.recoverable_vnd == 418_460
    assert result.version == baseline.version + 1
    assert len(resolution.queue(store, ctx.merchant_id)) == 1


def test_exact_active_version_two_distinct_signers_and_simulated_progress(demo, monkeypatch, confirm_finding):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    mid, key = ctx.merchant_id, 'ORD-00047'
    ids = {item.obligation_id for item in bind_context(ctx, release, key).obligations
           if item.kind == 'collect_from_partner'}
    release = replace(release, obligations=[replace(item, amount_vnd=1_000_001) if item.obligation_id in ids else item
                                           for item in release.obligations])
    maker = Principal('acc-first', 'First Accountant', {mid: 'accountant'})
    owner = Principal('acc-owner', 'Owner', {mid: 'owner'})
    other = Principal('acc-other', 'Other Store', {'elsewhere': 'accountant'})
    first = propose_and_drain(store, ctx, release, key, None)
    assert first.approval_requirement['approvers_required'] == 2
    confirm_finding(store, ctx, release, key, maker)
    resolution.approve(store, mid, maker, key, first.version)
    second = propose_and_drain(store, ctx, release, key, None)
    with pytest.raises(VersionConflict):
        resolution.approve(store, mid, maker, key, first.version)
    with pytest.raises(PermissionError):
        resolution.approve(store, mid, other, key, second.version)
    with pytest.raises(PermissionError):
        resolution.approve(store, mid, owner, key, second.version)
    resolution.approve(store, mid, maker, key, second.version)
    with pytest.raises(PermissionError):
        resolution.approve(store, mid, maker, key, second.version)
    with pytest.raises(InvalidTransition):
        resolution.handoff(store, mid, maker, key, release)
    resolution.approve(store, mid, owner, key, second.version)
    sent = resolution.handoff(store, mid, maker, key, release)
    assert sent.mode == 'sent_simulated' and sent.simulated and sent.label == SIMULATION_LABEL
    assert resolution.handoff(store, mid, maker, key, release) == sent
    assert len(store.outbox(mid, 'HandoffRecorded')) == 1
    reported = resolution.report_progress(store, mid, maker, key, 'partner_reported_paid', 'Gọi chị Lan 0901234567 xác nhận')
    assert reported['simulated'] and '0901234567' not in reported['note']
    case = resolution.get_case(store, mid, key, maker)
    assert case['status'] == 'awaiting_response' and len(case['approvals']) == 2 and case['outcome'] is None


def test_simulated_outcome_cannot_close_real_case(demo, monkeypatch, confirm_finding):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    mid, key = ctx.merchant_id, 'ORD-00047'
    maker = Principal('acc', 'Accountant', {mid: 'accountant'})
    proposal = propose_and_drain(store, ctx, release, key, None)
    confirm_finding(store, ctx, release, key, maker)
    resolution.approve(store, mid, maker, key, proposal.version)
    handed = resolution.handoff(store, mid, maker, key, release,
                                at=datetime.fromisoformat('2026-12-05T10:00:00+07:00'))
    selected = store.get('Z5', 'proposal', mid, key)
    obligations = selected['obligation_ids']
    event = dict(event='OutcomeVerified', merchant_id=mid, release_id='follow-up', case_key=key,
                 obligation_ids=obligations, amount_vnd=proposal.recoverable_vnd, remaining_vnd=0,
                 evidence_refs=['bank_statement:credit'], effective_at='2026-12-04T14:00:00+07:00',
                 request_ref=handed.handoff_id, simulated=True)
    newer = replace(release, release_id='follow-up', as_of='2026-12-06T23:59:59+07:00', event_intents=[event],
                    obligations=[item for item in release.obligations if item.obligation_id not in obligations])
    assert resolution.evaluate_outcomes(store, newer, ctx=replace(ctx, as_of=datetime.fromisoformat(newer.as_of))) == []
    assert resolution.get_case(store, mid, key)['outcome'] is None
    assert not store.outbox(mid, 'CaseOutcomeRecorded')


def test_book_correction_requires_two_signers_even_below_threshold(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-011']
    cases = [item for item in case_refs(release) if item.money_state == 'books_only']
    for ref in cases:
        result = propose_and_drain(store, ctx, release, ref.case_key, None)
        if result.action_kind == 'book_correction' and result.recoverable_vnd <= 1_000_000:
            assert result.involves_books
            assert result.approval_requirement == {'approvers_required': 2, 'reason': 'books_change'}
            return
    pytest.fail('expected a record-backed sub-threshold book correction')


def test_due_watch_reopens_without_recording_a_recovery(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    key = 'ORD-02186'
    propose_and_drain(store, ctx, release, key, None)
    newer = replace(release, release_id='later-cut', as_of='2026-12-04T23:59:59+07:00')
    [case] = resolution.evaluate_outcomes(store, newer)
    assert case['status'] == 'reopened' and case['outcome'] is None
    assert not store.outbox(ctx.merchant_id, 'CaseOutcomeRecorded')

@pytest.mark.parametrize('failure', ['approval_recorded', 'ApprovalRecorded', 'case_transition', 'advance'])
def test_approval_retry_repairs_durable_interruption(demo, monkeypatch, failure, confirm_finding):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')

    class InterruptedStore(InMemoryZoneStore):
        stage = None

        def interrupt(self, stage):
            if self.stage == stage:
                self.stage = None
                raise RuntimeError('interrupted')

        def audit(self, merchant_id, actor, action, subject_ref, detail):
            self.interrupt(action)
            return super().audit(merchant_id, actor, action, subject_ref, detail)

        def emit(self, event, merchant_id, subject_refs, attributes):
            self.interrupt(event)
            return super().emit(event, merchant_id, subject_refs, attributes)

        def put(self, zone, kind, merchant_id, key, payload, author, expected_version=None, **kwargs):
            if zone == 'Z6' and payload.get('status') == 'approved':
                self.interrupt('advance')
            return super().put(zone, kind, merchant_id, key, payload, author, expected_version, **kwargs)

    store = InterruptedStore()
    ctx, release = demo['MCH-018']
    mid, key = ctx.merchant_id, 'ORD-00047'
    maker = Principal('demo-maker', 'Accountant', {mid: 'accountant'})
    proposal = propose_and_drain(store, ctx, release, key, None)
    confirm_finding(store, ctx, release, key, maker)
    store.stage = failure
    with pytest.raises(RuntimeError, match='interrupted'):
        resolution.approve(store, mid, maker, key, proposal.version)
    record = resolution.approve(store, mid, maker, key, proposal.version)
    assert record.actor == maker.account_id
    assert resolution.get_case(store, mid, key, maker)['status'] == 'approved'
    assert len(store.outbox(mid, 'ApprovalRecorded')) == 1
    assert len([row for row in store.audit_trail(mid, key) if row['detail'].get('to') == 'approved']) == 1

def test_queue_refresh_hides_absent_case_without_erasing_history(demo):
    _, release = demo['MCH-018']
    mid, key = release.merchant_id, 'ORD-00047'
    store = InMemoryZoneStore()
    resolution.sync_cases(store, release)
    case = resolution.get_case(store, mid, key)
    current = replace(release, release_id='new-cut', as_of='2026-12-05T23:00:00+07:00', orders=[])
    resolution.sync_cases(store, current)
    assert resolution.queue(store, mid) == []
    archived = resolution.get_case(store, mid, key)
    assert archived['case_ref'] == case['case_ref'] and archived['current_financial'] is None

def test_c02_outcome_requires_full_dated_refund_on_bound_capture(demo):
    from types import SimpleNamespace

    from backend.financial_intelligence.outcomes import close_outcomes

    ctx, release = demo['MCH-018']
    key = 'ORD-00047'
    case = bind_context(ctx, release, key)
    finding = next(item for item in case.findings if item.code == case.ref.primary_code)
    obligation = next(item for item in case.obligations if item.kind == 'collect_from_partner')
    before = replace(release, findings=[replace(item, code='CANCEL_NOT_REFUNDED', evidence=('payments:bound',))
                                       if item == finding else item for item in release.findings],
                     obligations=[replace(item, kind='refund_customer', amount_vnd=100)
                                  if item == obligation else item for item in release.obligations])
    current = replace(release, release_id='new', obligations=[])
    cut = datetime.fromisoformat('2026-12-04T23:00:00+07:00')
    ctx = replace(ctx, previous_release=before, as_of=cut)
    refund = {'payment_id': 'other', 'amount_vnd': 100, 'completed_at': cut}
    row = SimpleNamespace(ref=SimpleNamespace(short=lambda: 'refunds:source'), get=refund.get)
    diag = SimpleNamespace(actuals={key: SimpleNamespace(refunds_completed=[row])})
    assert close_outcomes(ctx, current, diag) == []
    refund.update(payment_id='bound', amount_vnd=1)
    assert close_outcomes(ctx, current, diag) == []
    refund['amount_vnd'] = 100
    [outcome] = close_outcomes(ctx, current, diag)
    assert outcome['obligation_ids'] == [obligation.obligation_id] and outcome['amount_vnd'] == 100
    assert outcome['previous_release_id'] == before.release_id and not outcome['simulated']


@pytest.mark.parametrize('mid,key,code,amount', [('MCH-012', 'ORD-00658', 'FEE_OVERCHARGE', 31_000),
                                                 ('MCH-016', 'ORD-00825', 'SHIPPING_OMITTED', 30_000)])
def test_a_deduction_is_claimed_only_inside_a_known_window(demo, monkeypatch, agree_window, mid, key, code, amount):
    # R13.3. Late COD and late payouts are owed without a window: see test_cod_overdue_uses_net_obligation.
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    cut = demo['MCH-011'][0].as_of
    entry, = run_pipeline(DEFAULT_DATASET, cut, {mid}).results
    ctx, release = entry.context, entry.release
    store = InMemoryZoneStore()
    question = recovery.propose(store, ctx, release, key, None, cut)
    assert (question.action_code, question.action_kind, question.recoverable_vnd) == ('request_evidence', 'request_data', 0)
    assert question.valid_actions == ['request_evidence'] and question.responsible_party
    assert 'hạn khiếu nại' in question.draft_package['body'] and 'hạn khiếu nại' in question.rationale
    plan = store.get('Z5', 'proposal', mid, key)
    assert plan['deadline'] is None and plan['deadline_risk'] and not plan['obligation_ids']
    agree_window(store, ctx, release, key, code)
    claim = recovery.propose(store, ctx, release, key, None, cut)
    assert (claim.action_code, claim.recoverable_vnd) == ('claim_payout', amount)
    assert store.get('Z5', 'proposal', mid, key)['deadline'] >= cut.date().isoformat()
