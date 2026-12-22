import json
from datetime import date, datetime
from types import SimpleNamespace

import pytest

from backend.agents.fake import ScriptedLLM
from backend.recovery.actions import Action, Option, eligible_options, overlaps, permitted
from backend.recovery.agent import select
from backend.recovery.checks import unique_options, verify
from backend.recovery.context import RecoveryContext
from backend.recovery.policy import _prerequisites
from backend.resolution.queries import blocked_scopes
from backend.shared_state.zones import InMemoryZoneStore


def context(**values):
    ref = SimpleNamespace(**{'merchant_id': 'shop', 'case_key': 'case', 'release_id': 'release',
                            'money_state': 'short', 'primary_code': 'SETTLEMENT_LATE', 'cause_status': 'verified',
                            'customer_money': False, 'first_divergence_step': 'bank', **values})
    ref.to_dict = lambda: {key: value for key, value in vars(ref).items() if key != 'to_dict'}
    return RecoveryContext(ref, (), (), (SimpleNamespace(order_id='ORD-DEMO', channel_code='WEB', expected=SimpleNamespace(
        expected_payout_date=date(2026, 12, 3), due_with_grace=date(2026, 12, 4))),), (),
                           datetime.fromisoformat('2026-12-05T12:00:00+07:00'), None, frozenset())


CLAIM = Action('claim', 'claim', 'payout', 'net', False)


@pytest.mark.parametrize('mistake, expected', [
    (None, 'completed'), ('bad_key', 'invalid_option_id'), ('amount', 'option_facts_mismatch'),
    ('basis', 'option_facts_mismatch'), ('other_action', 'option_facts_mismatch'),
])
def test_pending_refund_short_id_must_still_match_every_fact(monkeypatch, mistake, expected):
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    wait = Option(Action('wait', 'wait_and_recheck', 'watch', 'none', False),
                  preconditions=('refund_pending',))

    class Model:
        model = 'exact-option-test'

        def complete(self, agent, messages, tools, **kwargs):
            option, = json.loads(messages[1]['content'])['options']
            code = option['option_id']
            assert code.startswith('OPT-') and len(code) < 20
            assert wait.selection_id('release') not in messages[1]['content']
            reply = dict(option_id=code, action_code='wait', recoverable_vnd=0, amount_basis='none',
                         knowledge_cited=[])
            if mistake:
                reply.update({'bad_key': dict(option_id=code + '0'), 'amount': dict(recoverable_vnd=923000),
                              'basis': dict(amount_basis='gross'), 'other_action': dict(action_code='refund')}[mistake])
            return {'content': json.dumps(reply)}

    option, result = select(InMemoryZoneStore(), context(customer_money=True), [wait], Model(),
                            'policy', None, [], [], ())
    assert result.trace['stop_reason'] == expected
    assert result.source == ('ai' if mistake is None else 'fallback')
    assert result.payload['option_id'] == wait.selection_id('release')
    assert option == wait and result.payload['recoverable_vnd'] == 0


def test_customer_obligation_blocks_merchant_claim_even_without_refund():
    review = Option(Action('review', 'request_data', 'customer_evidence_review', 'none', False))
    assert eligible_options(context(customer_money=True), [Option(CLAIM), review], set()) == [review]


def test_chargeback_response_needs_a_known_and_open_deadline():
    action = Action('dispute', 'chargeback_response', 'dispute', 'net', False)
    assert not permitted(action, 'dispute_debit', context(), 'net', None)
    assert not permitted(action, 'dispute_debit', context(), 'net', date(2026, 12, 4))
    assert permitted(action, 'dispute_debit', context(), 'net', date(2026, 12, 5))

@pytest.mark.parametrize('code,kind,field,collection', [
    ('CHARGEBACK', 'chargeback_response', 'acquirer_response_deadline', 'bank_statement'),
    ('PAYOUT_NETTING', 'claim', 'claim_deadline', 'settlement_lines'),
])
def test_dispute_prerequisites_block_known_expiry_even_with_other_unknown_windows(code, kind, field, collection):
    action = Action('dispute', kind, 'dispute', 'net', False)
    record = SimpleNamespace(collection=collection)
    unknown = SimpleNamespace(code=code, details={})
    expired = SimpleNamespace(code=code, details={field: '2026-12-04'})
    assert _prerequisites(code, action, context(), (unknown,), (record,), ())
    assert not _prerequisites(code, action, context(), (unknown, expired), (record,), ())
    if code == 'CHARGEBACK':
        assert not _prerequisites(code, action, context(), (unknown,), (SimpleNamespace(collection='payments'),), ())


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
    claim = Option(CLAIM, (SimpleNamespace(obligation_id='OBL-1', amount_vnd=450000),),
                   responsible_party='gateway', checklist=('payment_ref',), evidence_refs=('settlement_lines:row',))
    idle = Option(Action('no_action', 'no_action', 'review', 'none', False))
    gap = {'ref': 'settlement_lines:row', 'field': 'payout_ref', 'holder': 'payment_provider'}
    report = {'trace': {'question_gaps': [gap]}}
    knowledge = [dict(item_id='wrong', subject={'code': 'SETTLEMENT_LATE', 'partner': 'different'}),
                 dict(item_id='right', subject={'code': 'SETTLEMENT_LATE', 'partner': 'gateway', 'channel': 'WEB'})]
    rationale = 'Đề nghị đối chiếu khoản 450.000 VND tại ngày 05/12/2026 trước khi nhắc thanh toán.'
    alternative = 'Không theo dõi sẽ bỏ qua bảng kê còn thiếu mã chuyển tiền.'
    addition = 'Xác minh payout_ref trên settlement_lines:row với bên đối soát.'
    draft = 'Kính đề nghị kiểm tra hồ sơ case và settlement_lines:row cho khoản 450.000 VND sau khấu trừ.'
    payload = dict(option_id=claim.selection_id('release'), action_code='claim', recoverable_vnd=450000,
                   amount_basis='net', knowledge_cited=['right'], rationale_vi=rationale,
                   rejected_vi=[dict(option_id=idle.selection_id('release'), reason_vi=alternative)],
                   checklist_additions_vi=[addition], draft_message_vi=draft)
    store = InMemoryZoneStore()
    fallback_option, baseline = select(store, current, [claim, idle], None, 'policy', report, knowledge, [], ())
    assert baseline.source == 'fallback' and fallback_option.checklist == ('payment_ref',)
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    options = [claim, idle]
    selected, result = select(store, current, options, ScriptedLLM({'recovery': [payload]}), 'policy', report,
                              knowledge, [], ())
    assert result.source == 'ai' and result.prompt_version == 'v6'
    assert result.payload['advisory_sections'] == []
    assert result.payload['rationale_vi'] == rationale
    assert result.payload['rejected_vi'][0]['reason_vi'] == alternative
    assert result.payload['checklist_additions_vi'] == [addition]
    assert result.payload['draft_package']['body'] == draft
    assert all(row['source'] == 'ai' for row in result.trace['narrative'].values())
    _, rejected = select(store, current, options, ScriptedLLM({'recovery': [{**payload, 'knowledge_cited': ['wrong']}]}),
                         'policy', report, knowledge, [], ())
    assert rejected.source == 'fallback'
    assert rejected.trace['stop_reason'] == 'invalid_citation'
    _, tampered = select(store, current, options, ScriptedLLM({'recovery': [{**payload, 'recoverable_vnd': 1}]}),
                         'policy', report, knowledge, [], ())
    assert tampered.trace['stop_reason'] == 'option_facts_mismatch'
    assert tampered.payload['rationale_vi'].startswith('Chuẩn bị xử lý')
    assert all(row['source'] == 'fallback' for row in tampered.trace['narrative'].values())

@pytest.mark.parametrize('text,reason', [
    ('Khoản 123.456 VND còn phải theo dõi.', 'ungrounded_number'),
    ('Kiểm tra lại ngày 06/12/2026.', 'ungrounded_date'),
    ('Finora đã gửi yêu cầu đối chiếu.', 'asserts_action_taken'),
    ('Khoản tiền đang về bị thất thoát.', 'labels_in_transit_as_loss'),
])
def test_unsafe_recovery_rationale_falls_back_per_field(monkeypatch, text, reason):
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    current = context(money_state='in_transit')
    wait = Option(Action('wait', 'wait_and_recheck', 'watch', 'none', False))
    idle = Option(Action('idle', 'no_action', 'review', 'none', False))
    comparison = 'Chờ sao kê tốt hơn bỏ theo dõi.'
    model = ScriptedLLM({'recovery': [dict(option_id=wait.selection_id('release'), action_code='wait',
        recoverable_vnd=0, amount_basis='none', knowledge_cited=[], rationale_vi=text,
        rejected_vi=[dict(option_id=idle.selection_id('release'), reason_vi=comparison)])]})
    _, result = select(InMemoryZoneStore(), current, [wait, idle], model, 'policy', None, [], [], ())
    assert result.payload['rationale_vi'].startswith('Khoản tiền vẫn trong hạn')
    assert result.trace['narrative']['rationale_vi'] == {'source': 'fallback', 'reason': reason}
    assert result.payload['rejected_vi'][0]['reason_vi'] == comparison


def test_rationale_may_quote_the_due_dates_the_engine_computed(monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    wait = Option(Action('wait', 'wait_and_recheck', 'watch', 'none', False))
    text = 'Hạn dự kiến là 03/12/2026, gia hạn đến 04/12/2026, nên chờ kiểm tra lại.'
    model = ScriptedLLM({'recovery': [dict(option_id=wait.selection_id('release'), action_code='wait',
        recoverable_vnd=0, amount_basis='none', knowledge_cited=[], rationale_vi=text)]})
    _, result = select(InMemoryZoneStore(), context(money_state='in_transit'), [wait], model, 'policy', None, [], [], ())
    assert result.payload['rationale_vi'] == text


@pytest.mark.parametrize('status,live', [('awaiting_confirmation', True), ('awaiting_approval', True),
                                         ('handed_off', True), ('reopened', False)])
def test_an_obligation_takes_one_direction_at_a_time(status, live):
    store = InMemoryZoneStore()

    def bind(key, oids, family, kind):
        store.put('Z5', 'proposal', 'M', key, dict(action_kind=kind, family=family, obligation_ids=oids,
                                                   scope_subjects=oids or [key]), 'recovery', 0)
        store.put('Z6', 'CaseLifecycle', 'M', key, dict(status=status, handoff_id=None, proposal_version=1),
                  'resolution', 0)

    bind('A', ['OBL-1'], 'partner_claim', 'claim')
    bind('B', [], 'evidence_review', 'request_data')
    blocked = blocked_scopes(store, 'M', 'C')
    books = Action('correct', 'book_correction', 'books', 'net', True)
    assert overlaps(books, ['OBL-1'], blocked) is live
    assert not overlaps(books, ['OBL-2'], blocked)
    assert not overlaps(books, ['B'], blocked)  # asking for documents does not claim the obligation
    assert not overlaps(Action('wait_and_recheck', 'wait_and_recheck', 'watch', 'none', False), ['OBL-1'], blocked)
    if status == 'awaiting_confirmation':
        assert not overlaps(books, ['OBL-1'], blocked_scopes(store, 'M', 'A'))  # a draft may be replaced
