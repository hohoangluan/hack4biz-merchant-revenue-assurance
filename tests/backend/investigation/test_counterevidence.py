"""C03 must keep the decision and evidence bound together, including when no model answers."""
import json
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.contracts.cases import case_refs
from backend.financial_intelligence.engine import evaluate
from backend.governance import agreements
from backend.governance.identity import Principal
from backend.investigation.api import get_report, run_investigation
from backend.investigation.human import get_questions
from backend.investigation.scope import CaseScope
from backend.policy_engine import service as policy_engine
from backend.shared_state.zones import InMemoryZoneStore

CUT = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
SCENARIOS = Path(__file__).resolve().parents[3] / 'datasets' / 'merchant-scenarios' / 'package'


@pytest.fixture(scope='module')
def cases():
    samples = run_pipeline(SCENARIOS, CUT, {'MCH-901'})
    btc = run_pipeline(DEFAULT_DATASET, CUT, {'MCH-007', 'MCH-011', 'MCH-018'})
    return {e.merchant_id: (e.context, e.release) for e in (*samples.results, *btc.results)}


def _report(entry, key, *responses):
    context, release = entry
    store = InMemoryZoneStore()
    llm = ScriptedLLM({'investigation': list(responses)}) if responses else None
    report = run_investigation(store, context, release, key, llm, CUT, mode='live' if responses else 'off')
    assert get_report(store, context.merchant_id, key) == report
    scope = CaseScope(context, release, key)
    assert report.cause_status == scope.case.cause_status
    assert report.amount_at_stake_vnd == scope.case.amount_at_stake_vnd
    for row in report.trace['counterevidence']:
        assert row['against'] and row['effect'] and row['source_refs']
        assert set(row['source_refs']) <= scope.records.keys()
    return report


def _tool(name, **args):
    return {'tool_calls': [{'id': 'read', 'type': 'function',
                            'function': {'name': name, 'arguments': json.dumps(args)}}]}


def _claim(ref, field, value, **extras):
    return dict(ref=ref, field=field, relation='eq', value=value, statement='Thông tin trên chứng từ.',
                stance='contradicting' if 'against' in extras else 'supporting', **extras)


@pytest.mark.parametrize('failed,delta,accepted', [(True, 0, True), (False, 0, False), (True, 1, False)])
def test_only_a_failed_contributor_can_challenge_duplicate(cases, failed, delta, accepted):
    from backend.investigation.tools import InvestigationTools, KnowledgeReads
    from backend.investigation.validate import checked_report
    entry = cases['MCH-011']
    key, ref = 'ORD-00373', 'payments:PAY-000368'
    scope = CaseScope(*entry, key)
    base = _report(entry, key)
    row = scope.records[ref]
    if failed:
        scope.records[ref] = replace(row, fields={**row.fields, 'status': 'failed',
                                                 'amount_vnd': row.get('amount_vnd') + delta})
    tools = InvestigationTools(scope, entry[0].policy, KnowledgeReads(lambda _: [], lambda: [], lambda: []),
                               lambda _: None, set())
    tools.read_records([ref], ['status'])
    claim = _claim(ref, 'status', 'failed', against=dict(kind='engine_cause', target='DUPLICATE_CAPTURE'))
    result = checked_report(base, dict(claims=[claim]), tools, 'test')
    assert result.amount_at_stake_vnd == base.amount_at_stake_vnd == 931000
    assert result.cause_status == base.cause_status
    assert bool(result.trace.get('recheck_before_refund')) is accepted
    if accepted:
        assert result.trace['checked_conflicts'][0]['ref'] == ref
        assert 'trước khi hoàn' in result.explanation['accountant']
    else:
        assert result.rejected_claims and not result.trace.get('checked_conflicts')


@pytest.mark.dataset
def test_collection_does_not_disprove_overdue_remittance_even_with_valid_target(cases):
    entry = cases['MCH-018']
    key, ref = 'ORD-00047', 'payments:PAY-000045'
    status = CaseScope(*entry, key).records[ref].get('status')
    false = 'Hãng đã chuyển tiền về ngân hàng.'
    result = _report(entry, key, _tool('read_records', ref_list=[ref], fields=['status']),
                     {'claims': [_claim(ref, 'status', status),
                                 _claim(ref, 'status', status, against=dict(kind='engine_cause', target='COD_NOT_REMITTED'))],
                      'ai_assessment': 'alternative_suspected', 'explanation': dict(accountant=false, owner=false)})
    assert result.source == 'ai' and result.ai_assessment == 'insufficient'
    assert len(result.claims) == 1 and not result.trace['checked_conflicts']
    assert result.rejected_claims[0]['reason'] == 'no_validated_conflicting_proposition'
    assert false not in result.explanation.values()
    assert '418.460 đ' in result.explanation['accountant']
    assert len(result.questions_for_accountant) == 1 and result.trace['question_gaps'][0]['impact']


@pytest.mark.dataset
def test_carrier_confirmation_refutes_nonremittance_but_does_not_establish_bank_receipt(cases):
    context, _ = cases['MCH-018']
    key, ref = 'ORD-00047', 'cod_shipments:SHP-000003'
    collections = dict(context.snapshot.collections)
    collections['cod_shipments'] = tuple(
        replace(row, fields={**row.fields, 'remitted_at': CUT, 'remittance_status': 'remitted'})
        if row.ref.short() == ref else row for row in collections['cod_shipments'])
    updated = replace(context, snapshot=replace(context.snapshot, collections=collections, snapshot_digest='new-proof'))
    entry = updated, evaluate(updated)
    item = _claim(ref, 'remittance_status', 'remitted', against=dict(kind='engine_cause', target='COD_NOT_REMITTED'))
    report = _report(entry, key, _tool('read_records', ref_list=[ref], fields=['remittance_status']),
                     {'claims': [item], 'ai_assessment': 'alternative_suspected'})
    assert report.ai_assessment == 'alternative_suspected' and report.cause_status == 'verified'
    assert report.trace['counterevidence'] == _report(entry, key).trace['counterevidence']
    assert 'chưa khớp với tiền về ngân hàng' in report.explanation['owner']
    assert not report.questions_for_accountant


@pytest.mark.dataset
def test_null_is_not_a_reason_to_ask_while_payment_is_in_transit(cases):
    entry = cases['MCH-018']
    key, ref = 'ORD-02186', 'cod_shipments:SHP-000136'
    hint = dict(ref=ref, field='remitted_at', what='Hãng đã chuyển vào ngày nào?', holder='carrier')
    report = _report(entry, key, _tool('read_records', ref_list=[ref], fields=['remitted_at']),
                     {'claims': [{**_claim(ref, 'remitted_at', None), 'relation': 'missing'}],
                      'questions_for_accountant': [hint], 'missing_data': [hint]})
    assert report.source == 'ai'
    assert not report.questions_for_accountant and not report.missing_data
    assert '04/12/2026' in report.explanation['accountant']


@pytest.mark.dataset
def test_one_misallocated_receipt_has_two_order_refs_and_no_new_question(cases):
    report = _report(cases['MCH-007'], 'BOOKS-ORDER_MAPPING_ERROR')
    [row] = report.trace['counterevidence']
    assert row['source_refs'] == ['payments:PAY-000404', 'sales_orders:ORD-00408', 'sales_orders:ORD-00409']
    assert all(ref.split(':')[1] in report.explanation['accountant'] for ref in row['source_refs'])
    assert report.cause_status == 'verified' and not report.questions_for_accountant


@pytest.mark.dataset
def test_penalty_refutes_expected_payout_but_does_not_prove_entitlement(cases):
    ref = 'settlement_lines:STL-00513-006'
    item = _claim(ref, 'amount_vnd', -15000, against=dict(kind='expected_step', target='platform_settlement'))
    false = 'Khoản phạt hoàn toàn hợp lệ.'
    result = _report(cases['MCH-011'], 'ORD-00655', _tool('read_records', ref_list=[ref], fields=['amount_vnd']),
                     {'claims': [{**item, 'statement': false}], 'ai_assessment': 'alternative_suspected',
                      'explanation': dict(accountant=false, owner=false)})
    assert result.claims[0].stance == 'contradicting' and false not in result.claims[0].statement
    assert result.trace['checked_conflicts'][0]['against'] == item['against']
    assert result.ai_assessment == 'insufficient'
    assert all(t in result.explanation['accountant'] for t in ('STL-00513-006', '15.000', '146.100', '131.100',
                                                              'mốc tính phạt', 'Chưa xác minh hạn'))
    assert result.trace['hypothesis_tests'] == _report(cases['MCH-011'], 'ORD-00655').trace['hypothesis_tests']


@pytest.mark.parametrize('basis', [None, 'delivery', 'handover', 'conflict'])
def test_policy_selects_the_test_while_investigation_checks_actual_evidence(cases, basis):
    mid, key = 'MCH-011', 'ORD-00655'
    ctx, release = cases[mid]
    maker = Principal('maker', 'Kế toán', {mid: 'accountant'})
    owner = Principal('owner', 'Chủ cửa hàng', {mid: 'owner'})
    store = InMemoryZoneStore()
    policy = policy_engine.resolve_policy(ctx, release, key)
    for event in (['delivery', 'handover'] if basis == 'conflict' else [basis] if basis else []):
        terms = dict(release_id=release.release_id, contract_id='CTR-0128', document='Phụ lục riêng',
                     reference='Điều riêng ' + event, excerpt='Nội dung dành riêng cho người thẩm định.',
                     effective_from='2026-09-01', penalty_basis=event)
        row = agreements.submit(store, mid, maker, policy, terms)
        agreements.decide(store, mid, owner, row['agreement_id'], 1, 'approve')
    response = policy_engine.test_hypothesis(store, ctx, release, key)
    rules = response['hypothesis_tests']
    assert {rule['hypothesis'] for rule in rules} == {'late_delivery', 'late_handover'}
    assert all('source_refs' not in rule and 'observed' not in rule for rule in rules)
    serialized = json.dumps(rules, ensure_ascii=False)
    for private in (mid, key, 'CTR-0128', 'Phụ lục riêng', 'Điều riêng', 'Nội dung dành riêng', 'AMD-'):
        assert private not in serialized

    report = run_investigation(store, ctx, release, key, None, CUT, mode='off')
    assert report.source == 'fallback' and report.amount_at_stake_vnd == 15000 and not report.claims
    assert get_report(store, mid, key).trace['hypothesis_tests'] == report.trace['hypothesis_tests']
    checks = {row['hypothesis']: row for row in report.trace['hypothesis_tests']}
    delivery, handover = checks['late_delivery'], checks['late_handover']
    assert delivery['alternative'] == 'late_handover' and handover['alternative'] == 'late_delivery'
    assert delivery['observed'] == 'on_time' and delivery['source_refs'] == ['sales_orders:ORD-00655']
    assert delivery['comparison']['actual'] < delivery['comparison']['promised']
    assert handover['observed'] == 'unknown' and handover['source_refs'] == []
    assert handover['comparison'] is None
    assert 'biên bản bàn giao' in ' '.join(handover['missing_evidence']).lower()
    if basis == 'delivery':
        assert delivery['result'] == 'contradicted' and handover['result'] == 'not_applicable'
    elif basis == 'handover':
        assert delivery['result'] == 'not_applicable' and handover['result'] == 'insufficient'
        assert 'chưa chứng minh' in report.explanation['accountant']
    else:
        expected = 'conflict' if basis == 'conflict' else 'unresolved'
        assert delivery['result'] == handover['result'] == expected
    assert all(row['result'] != 'supported' for row in checks.values())


@pytest.mark.parametrize('actual, expected', [
    (None, 'insufficient'),
    ('2026-12-03T00:00:00+07:00', 'insufficient'),
    ('2026-09-25T10:51:00+07:00', 'contradicted'),
    ('2026-09-25T10:52:00+07:00', 'supported'),
])
def test_delivery_test_requires_a_recorded_event_up_to_the_cut(cases, actual, expected):
    ctx, release = cases['MCH-011']
    key = 'ORD-00655'
    scope = CaseScope(ctx, release, key)
    rules = policy_engine.test_hypothesis(InMemoryZoneStore(), ctx, release, key)['hypothesis_tests']
    delivery = next(rule for rule in rules if rule['hypothesis'] == 'late_delivery')
    ref = 'sales_orders:' + key
    order = scope.records[ref]
    scope.records[ref] = replace(order, fields=dict(order.fields, delivered_at=datetime.fromisoformat(actual)
                                                   if actual else None))
    scope.check_hypotheses([dict(delivery, applicability='applicable')], CUT)
    test, = scope.hypothesis_tests
    assert test['result'] == expected
    assert bool(test['missing_evidence']) == (expected == 'insufficient')
    assert bool(test['source_refs']) == (expected != 'insufficient')


def test_balancing_differences_do_not_cancel_and_share_one_engine_question(cases):
    key, entry = 'BATCH-STL-80029', cases['MCH-901']
    result = _report(entry, key)
    assert {r['stage'] for r in result.trace['counterevidence']} == {'header_minus_bank', 'detail_minus_header'}
    assert '480.000' in result.explanation['accountant'] and '490.000' in result.explanation['accountant']
    [question] = get_questions(CaseScope(*entry, key), result)
    assert question['source'] == 'engine' and 'unknown' in question['options']


@pytest.mark.parametrize('key,settled,remaining,limit', [
    ('ORD-80008', 300000, 631000, 631000), ('ORD-80011', 0, 931000, 0), ('ORD-80013', 310000, 621000, 621000),
    ('ORD-80016', 0, 923000, 0), ('ORD-80017', 200000, 723000, 723000),
])
def test_model_and_fallback_do_not_confuse_original_balance_with_new_request(cases, key, settled, remaining, limit):
    entry = cases['MCH-901']
    fallback = _report(entry, key)
    [row] = fallback.trace['counterevidence']
    false = 'Có thể lập yêu cầu hoàn toàn bộ khoản gốc ngay.'
    ai = _report(entry, key, _tool('read_trace', case_key=key),
                 {'claims': [{**_claim('trace:review:1', 'max_new_request_vnd', limit), 'statement': false}],
                  'explanation': dict(accountant=false, owner=false)})
    assert ai.source == 'ai' and fallback.source == 'fallback'
    assert ai.explanation == fallback.explanation and ai.trace['counterevidence'] == fallback.trace['counterevidence']
    assert false not in ai.claims[0].statement and false not in ai.explanation.values()
    assert (row['settled_vnd'], row['remaining_vnd'], row['max_new_request_vnd']) == (settled, remaining, limit)
    if not limit:
        assert 'Chưa lập yêu cầu mới' in ai.explanation['owner']
        [question] = get_questions(CaseScope(*entry, key), fallback)
        assert 'unknown' in question['options'] and question['what'] in ai.questions_for_accountant
    else:
        assert not ai.questions_for_accountant
    if key == 'ORD-80013':
        assert row['receipts'] == {'refunds:REF-800007': 'completed'}
    if key == 'ORD-80017':
        assert row['receipts'] == {'refunds:REF-800013': 'failed', 'refunds:REF-800014': 'completed'}


def test_equal_pending_refunds_keep_separate_questions_and_retire_after_refresh(cases):
    ctx, original = cases['MCH-901']
    key = 'ORD-80016'
    collections = dict(ctx.snapshot.collections)
    pending = next(row for row in collections['refunds'] if row.get('order_id') == key)
    collections['refunds'] = tuple(row for row in collections['refunds'] if row != pending) + tuple(
        replace(pending, key=ref, ref=replace(pending.ref, key=ref),
                fields={**pending.fields, 'refund_id': ref, 'provider_refund_id': f'provider-{ref}', 'amount_vnd': 300000})
        for ref in ('REF-A', 'REF-B'))
    updated = replace(ctx, snapshot=replace(ctx.snapshot, collections=collections, snapshot_digest='two-pending'))
    entry = updated, evaluate(updated)
    report = _report(entry, key)
    questions = get_questions(CaseScope(*entry, key), report)
    assert len({q['question_key'] for q in questions}) == 2
    assert {q['ref'] for q in report.trace['question_gaps']} == {'refunds:REF-A', 'refunds:REF-B'}
    assert not get_questions(CaseScope(ctx, original, key), report)


@pytest.mark.parametrize('code,kind,words', [
    ('AI-T10', 'failed_but_paid', ('PAY-000368', 'STL-00203-001', '931.000')),
    ('AI-T11', 'batch', ('141.100', '131.100', 'STL-00513')),
])
def test_an_order_shows_when_its_payout_statement_contradicts_another_source(tmp_path, code, kind, words):
    from backend.recovery.context import bind_context
    from backend.recovery.policy import options_for
    from scripts.hard_cases.conflicts import CASES, pipeline
    entry, order = pipeline(code, tmp_path), CASES[code][1]
    report = _report((entry.context, entry.release), order)
    # The disagreement between the documents is read before anything that relies on one of them.
    assert report.trace['counterevidence'][0]['kind'] == kind
    assert all(word in report.explanation['accountant'] for word in words)
    options = options_for(entry.context, bind_context(entry.context, entry.release, order), set())
    assert {option.action.kind for option in options} == {'request_data'}


def test_consistent_statements_raise_no_document_conflict(cases):
    for context, release in cases.values():
        for case in case_refs(release):
            assert CaseScope(context, release, case.case_key)._statement_conflicts() == []
