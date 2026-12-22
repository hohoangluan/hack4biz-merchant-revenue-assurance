"""AC-K1.2: the receivable subledger can be right while the general ledger is posted to the wrong account."""
from dataclasses import replace
from datetime import timedelta

import pytest

from backend.api.pipeline import DEFAULT_DATASET
from backend.contracts.cases import case_refs
from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.policy_catalog import build_policy
from backend.recovery.api import propose
from backend.shared_state.zones import InMemoryZoneStore

from .helpers import AS_OF, RECEIVED


@pytest.fixture(scope='module')
def clean():
    snapshot = ingest_package(DEFAULT_DATASET, 'general-ledger', RECEIVED).snapshots['MCH-011']
    return EvaluationContext(snapshot, build_policy(snapshot), AS_OF)


def changed(ctx, collection, pick, **fields):
    rows = tuple(replace(row, fields=dict(row.fields, **fields)) if pick(row) else row
                 for row in ctx.snapshot.collections[collection])
    return replace(ctx, snapshot=replace(ctx.snapshot, collections={**ctx.snapshot.collections, collection: rows}))


def ledger_findings(release):
    return [item for item in release.findings if item.rule_id == 'BK-GL-01']


def test_wrong_account_opens_a_books_case_and_moves_no_money(clean, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    before = evaluate(clean)
    assert not ledger_findings(before)
    line = next(row for row in clean.snapshot.records('gl_journal') if row.get('account_code') == '642')
    order, fee = line.get('order_id'), line.get('debit_vnd')
    after = evaluate(changed(clean, 'gl_journal', lambda row: row.key == line.key, account_code='811'))
    finding, = ledger_findings(after)
    assert finding.scope_id == order and finding.exposure_vnd == 0
    assert finding.details['account_gaps'] == {'642': -fee, '811': fee}
    assert f'gl_journal:{line.key}' in finding.evidence
    books, = [item for item in after.obligations if finding.finding_key in item.finding_keys]
    assert (books.kind, books.amount_vnd, books.involves_books) == ('correct_books', fee, True)
    state = {name: next(row for row in release.orders if row.order_id == order)
             for name, release in (('before', before), ('after', after))}
    assert state['after'].money_state == state['before'].money_state and state['after'].books_state == 'mismatch'
    case, = [item for item in case_refs(after) if finding.finding_key in item.finding_keys]
    assert (case.case_key, case.money_state, case.amount_at_stake_vnd) == ('BOOKS-ENG_BOOKS_MISMATCH', 'books_only', fee)
    wrong = changed(clean, 'gl_journal', lambda row: row.key == line.key, account_code='811')
    draft = propose(InMemoryZoneStore(), wrong, after, case.case_key, None, AS_OF)
    assert (draft.action_code, draft.approval_requirement['approvers_required']) == ('correct_books', 2)


def test_a_newer_subledger_is_not_compared_with_an_older_journal(clean):
    book = next(row for row in clean.snapshot.records('ar_subledger') if row.get('fee_booked_vnd'))
    same = lambda row: row.key == book.key  # noqa: E731
    raised = book.get('fee_booked_vnd') + 1
    assert len(ledger_findings(evaluate(changed(clean, 'ar_subledger', same, fee_booked_vnd=raised)))) == 1
    later = book.get('updated_at') + timedelta(days=400)
    assert not ledger_findings(evaluate(changed(clean, 'ar_subledger', same, fee_booked_vnd=raised, updated_at=later)))
