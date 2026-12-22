"""What follows a handoff: a refusal goes back to investigation, silence becomes a dated reminder (BRD US-M10, US-M9)."""
from dataclasses import replace
from datetime import datetime, timedelta

import pytest

from backend.governance import evidence
from backend.governance.identity import Principal
from backend.investigation.human import finding_basis, record_disposition
from backend.contracts.cases import case_refs
from backend.orchestrator.service import Orchestrator
from backend.presentation.accountant import dossier, queue_row
from backend.resolution import api as resolution
from backend.shared_state.zones import InMemoryZoneStore

KEY = 'ORD-00047'


@pytest.fixture
def desk(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = demo['MCH-018']
    workflow = Orchestrator(store._db, None, None)
    workflow.store = store
    return store, ctx, release, Principal('acc', 'Accountant', {ctx.merchant_id: 'accountant'}), workflow


@pytest.fixture
def sent(desk, confirm_finding):
    store, ctx, release, maker, workflow = desk
    plan = workflow.propose(ctx, release, KEY)
    confirm_finding(store, ctx, release, KEY, maker)
    resolution.approve(store, ctx.merchant_id, maker, KEY, plan.version)
    resolution.handoff(store, ctx.merchant_id, maker, KEY, release, at=ctx.as_of + timedelta(hours=1))
    return plan


def state(store, mid):
    return store.get('Z6', 'CaseLifecycle', mid, KEY)


def test_a_refusal_returns_the_case_to_investigation_and_needs_a_fresh_review(desk, sent, confirm_finding):
    store, ctx, release, maker, workflow = desk
    mid = ctx.merchant_id
    resolution.report_progress(store, mid, maker, KEY, 'partner_declined', 'Hãng nói đã nộp', ctx=ctx, release=release)
    case = state(store, mid)
    assert case['status'] == 'reopened' and case['handoff_id'] is None and len(case['prior_handoffs']) == 1
    assert not case.get('live_handoffs')
    page = dossier(store, ctx, release, KEY, maker)
    # The debt and the refused request are both still on the page. Only the request is no longer current.
    assert page['case']['amount_at_stake_vnd'] == 418_460 and page['proposal'] is None
    assert page['prior_proposal'] == dict(version=sent.version, amount_vnd=418_460)
    assert [row['status'] for row in page['progress']] == ['partner_declined']
    assert page['confirmation']['state'] == 'stale'
    again = workflow.propose(ctx, release, KEY)
    assert again.version == sent.version + 1 and state(store, mid)['status'] == 'awaiting_confirmation'
    with pytest.raises(evidence.ConfirmationRequired):
        resolution.approve(store, mid, maker, KEY, again.version)
    confirm_finding(store, ctx, release, KEY, maker)
    resolution.approve(store, mid, maker, KEY, again.version)


@pytest.mark.parametrize('answer, reminded', [(None, True), ('submitted', True), ('no_response', True),
                                              ('partner_acknowledged', False)])
def test_five_silent_business_days_turn_into_a_reminder(desk, sent, answer, reminded):
    store, ctx, release, maker, _ = desk
    mid = ctx.merchant_id
    if answer:
        resolution.report_progress(store, mid, maker, KEY, answer, ctx=ctx, release=release)
    sent_on = datetime.fromisoformat(store.get('Z6', 'HandoffRecord', mid, state(store, mid)['handoff_id'])['at'])
    due = ctx.policy.calendar.add_business_days(sent_on.astimezone(ctx.as_of.tzinfo).date(), 5)

    def row(day):
        later = replace(ctx, as_of=ctx.as_of + (day - ctx.as_of_date))
        return queue_row(store, later, release, state(store, mid), {f.finding_key: f for f in release.findings})

    assert 'reminder_due_on' not in row(due - timedelta(days=1))
    after = row(due)
    assert ('reminder_due_on' in after) is reminded
    if reminded:
        assert after['reminder_due_on'] == due.isoformat() and after['title'].startswith('Nhắc đối tác')
        assert after['amount_at_stake_vnd'] == 418_460


def test_a_corrected_cause_asks_for_the_records_of_that_cause_and_moves_no_money(desk):
    store, ctx, release, maker, workflow = desk
    mid = ctx.merchant_id
    case = next(ref for ref in case_refs(release) if ref.case_key == KEY)
    with store.transaction(mid):
        record_disposition(store, maker, KEY, 'corrected', 'PAYOUT_NETTING', 'Hãng trừ phạt giao trễ', False, case=case,
                           basis=finding_basis(ctx, release, case))
    plan = workflow.propose(ctx, release, KEY)
    assert (plan.action_code, plan.recoverable_vnd) == ('request_evidence', 0)
    assert {'penalty_line', 'promised_at'} <= set(plan.evidence_checklist)
    assert dossier(store, ctx, release, KEY, maker)['case']['amount_at_stake_vnd'] == case.amount_at_stake_vnd
