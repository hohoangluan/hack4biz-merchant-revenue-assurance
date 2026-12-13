from datetime import date, datetime
from types import SimpleNamespace

from backend.agents.fake import ScriptedLLM
from backend.recovery.actions import Action, Option, eligible_options, permitted
from backend.recovery.agent import select
from backend.recovery.checks import unique_options, verify
from backend.recovery.context import RecoveryContext
from backend.recovery.draft import render
from backend.shared_state.zones import InMemoryZoneStore


def context(**values):
    ref = SimpleNamespace(**{'merchant_id': 'shop', 'case_key': 'case', 'release_id': 'release',
                            'money_state': 'short', 'primary_code': 'SETTLEMENT_LATE', 'cause_status': 'verified',
                            'customer_money': False, 'first_divergence_step': 'bank', **values})
    ref.to_dict = lambda: {key: value for key, value in vars(ref).items() if key != 'to_dict'}
    return RecoveryContext(ref, (), (), (SimpleNamespace(channel_code='WEB', expected=SimpleNamespace(
        due_with_grace=date(2026, 12, 4))),), (),
                           datetime.fromisoformat('2026-12-05T12:00:00+07:00'), None, frozenset())


CLAIM = Action('claim', 'claim', 'payout', 'net', False)


def test_customer_obligation_blocks_merchant_claim_even_without_refund():
    review = Option(Action('review', 'request_data', 'customer_evidence_review', 'none', False))
    assert eligible_options(context(customer_money=True), [Option(CLAIM), review], set()) == [review]


def test_chargeback_requires_documented_unexpired_deadline():
    action = Action('dispute', 'chargeback_response', 'dispute', 'net', False)
    assert not permitted(action, 'dispute_debit', context(), 'net', None)
    assert not permitted(action, 'dispute_debit', context(), 'net', date(2026, 12, 4))
    assert permitted(action, 'dispute_debit', context(), 'net', date(2026, 12, 5))


def test_same_code_options_require_exact_group_selection():
    first, second = Option(CLAIM, responsible_party='first'), Option(CLAIM, responsible_party='second')
    options = unique_options([first, second, first])
    assert options == [first, second]
    payload = dict(action_code='claim', recoverable_vnd=0, amount_basis='net', rationale='evidence_ready',
                   knowledge_cited=[])
    assert verify(payload, options, set(), 'release') is None
    assert verify({**payload, 'option_id': second.selection_id('release')}, options, set(), 'release') == second
    assert verify({**payload, 'option_id': second.selection_id('old')}, options, set(), 'release') is None


def test_reasoning_adds_checked_draft_gap_and_rejects_unrelated_citation(monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    current = context()
    claim = Option(CLAIM, responsible_party='gateway', checklist=('payment_ref',))
    idle = Option(Action('no_action', 'no_action', 'review', 'none', False))
    gap = {'ref': 'settlement_lines:row', 'field': 'payout_ref', 'holder': 'payment_provider'}
    report = {'trace': {'question_gaps': [gap]}}
    knowledge = [dict(item_id='wrong', subject={'code': 'SETTLEMENT_LATE', 'partner': 'different'}),
                 dict(item_id='right', subject={'code': 'SETTLEMENT_LATE', 'partner': 'gateway', 'channel': 'WEB'})]
    payload = dict(action_code='claim', recoverable_vnd=0, amount_basis='net', rationale='evidence_ready',
                   knowledge_cited=['right'], gap_ids=['settlement_lines:row:payout_ref'],
                   considered_option_ids=[idle.selection_id('release')])
    store = InMemoryZoneStore()
    fallback_option, baseline = select(store, current, [claim, idle], None, 'policy', report, knowledge, [], ())
    assert baseline.source == 'fallback' and fallback_option.checklist == ('payment_ref',)
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    options = [claim, idle]
    selected, result = select(store, current, options, ScriptedLLM({'recovery': [payload]}), 'policy', report,
                              knowledge, [], ())
    assert result.source == 'ai' and result.prompt_version == 'v2' and result.payload['alternatives']
    assert 'payout_ref' in render(current, selected, ())['body']
    _, rejected = select(store, current, options, ScriptedLLM({'recovery': [{**payload, 'knowledge_cited': ['wrong']}]}),
                         'policy', report, knowledge, [], ())
    assert rejected.source == 'fallback'
