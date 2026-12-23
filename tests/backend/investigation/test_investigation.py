import json
import os
from dataclasses import replace
from datetime import datetime
from io import BytesIO
from types import SimpleNamespace

import pytest

from backend.agents.fake import ScriptedLLM
from backend.agents.llm import OpenAICompatibleLLM
from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.api.server import make_handler
from backend.governance.identity import Principal
from backend.investigation.api import get_report, run_investigation
from backend.investigation.human import get_disposition, get_questions, record_disposition
from backend.investigation.scope import CaseScope
from backend.financial_intelligence.context import EvaluationContext
from backend.policy_catalog import build_policy
from backend.shared_state.zones import InMemoryZoneStore


@pytest.fixture(scope='module')
def btc():
    as_of = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
    result = run_pipeline(DEFAULT_DATASET, as_of, {'MCH-018', 'MCH-011'})
    return {item.merchant_id: (EvaluationContext(item.snapshot, build_policy(item.snapshot), as_of), item.release)
            for item in result.results}


def tool(name, **arguments):
    return {'tool_calls': [{'id': f'call-{name}', 'type': 'function',
                            'function': {'name': name, 'arguments': json.dumps(arguments)}}]}


def claim(ref, field, value, relation='eq', stance='supporting'):
    return {'ref': ref, 'field': field, 'value': value, 'relation': relation, 'stance': stance,
            'statement': 'Đã đối chiếu bản ghi.'}


def run(store, ctx, release, key, *replies, **options):
    llm = ScriptedLLM({'investigation': list(replies)})
    return run_investigation(store, ctx, release, key, llm, ctx.as_of, **options), llm


@pytest.mark.dataset
@pytest.mark.parametrize('mid,key,expected_code', [
    ('MCH-018', 'ORD-00047', 'COD_NOT_REMITTED'), ('MCH-011', 'ORD-00373', 'DUPLICATE_CAPTURE'),
    ('MCH-018', 'ORD-02186', 'IN_TRANSIT'),
])
def test_three_cases_ai_and_fallback(btc, mid, key, expected_code):
    store = InMemoryZoneStore()
    ctx, release = btc[mid]
    case = CaseScope(ctx, release, key).case
    report, llm = run(store, ctx, release, key, tool('read_trace', case_key=key),
                      {'claims': [claim('trace:1', 'status', 'ok')]})
    fallback = run_investigation(store, ctx, release, key, llm, ctx.as_of, mode='fallback')
    assert len(llm.calls) == 2
    assert report.source == 'ai' and fallback.source == 'fallback'
    for output in (report, fallback):
        assert output.cause_codes[0] == expected_code
        assert output.cause_status == case.cause_status
        assert output.amount_at_stake_vnd == case.amount_at_stake_vnd
        if expected_code == 'IN_TRANSIT':
            assert 'không ghi nhận là thất thoát' in output.explanation['owner']
    assert get_report(store, mid, key) == report
    assert store.outbox(mid, 'InvestigationCompleted')[0]['attributes']['report_id'] == report.report_id
    if expected_code != 'IN_TRANSIT':
        order = next(item for item in ctx.snapshot.records('sales_orders') if item.key == key)
        assert order.get('customer_name') and order.get('customer_phone_masked')
        sent = json.dumps(llm.calls, ensure_ascii=False)
        assert order.get('customer_name').casefold() not in sent.casefold()
        assert order.get('customer_phone_masked') not in sent


@pytest.mark.dataset
def test_relations_projection_and_engine_authority(btc):
    mid, key = 'MCH-018', 'ORD-00047'
    ctx, release = btc[mid]
    ref = f'sales_orders:{key}'
    scope = CaseScope(ctx, release, key)
    foreign_order = next(item for item in btc['MCH-011'][0].snapshot.records('sales_orders')
                         if item.ref.short() not in scope.records)
    payable = scope.records[ref].get('customer_payable_vnd')
    finding = next(item for item in scope.findings if item.code == scope.case.primary_code)
    release = replace(release, findings=[replace(item, verification_status='pending_verification')
                                        if item == finding else item for item in release.findings])
    assert CaseScope(ctx, release, key).case.cause_status != 'verified'
    report, llm = run(InMemoryZoneStore(), ctx, release, key,
                      tool('read_records', ref_list=[ref], fields=['customer_payable_vnd', 'customer_name', 'invented']),
                      {'claims': [claim(ref, 'customer_payable_vnd', payable),
                                  claim(foreign_order.ref.short(), 'customer_payable_vnd', payable),
                                  claim(ref, 'invented', None, 'missing'),
                                  claim(ref, 'customer_payable_vnd', payable + 1)],
                       'amount_at_stake_vnd': payable + 101, 'cause_status': 'verified'})
    assert report.source == 'ai' and len(report.claims) == 1
    assert 'customer_name' not in llm.calls[-1]['messages'][-1]['content']
    assert [item['reason'] for item in report.rejected_claims] == [
        'ref_not_allowed', 'field_not_allowed', 'relation_not_supported', 'engine_amount_mismatch',
        'engine_status_mismatch',
    ]
    assert report.cause_status != 'verified' and report.amount_at_stake_vnd == scope.case.amount_at_stake_vnd


@pytest.mark.dataset
def test_invalid_claims_tool_scope_and_budget(btc):
    ctx, release = btc['MCH-018']
    key = 'ORD-00047'
    unexposed, _ = run(InMemoryZoneStore(), ctx, release, key, {'claims': [claim('trace:1', 'status', 'ok')]})
    assert unexposed.source == 'fallback' and unexposed.trace['stop_reason'] == 'no_valid_claims'
    forbidden, _ = run(InMemoryZoneStore(), ctx, release, key, tool('read_trace', case_key='ORD-00373'))
    assert forbidden.trace['stop_reason'] == 'scope_denied'
    over, llm = run(InMemoryZoneStore(), ctx, release, key, *[tool('read_trace', case_key=key)] * 7)
    assert over.source == 'fallback' and over.trace['stop_reason'] == 'round_limit'
    assert len(llm.calls) == over.trace['rounds'] == 6


@pytest.mark.dataset
def test_cached_reports_and_knowledge_version(btc):
    store = InMemoryZoneStore()
    mid, key = 'MCH-018', 'ORD-00047'
    ctx, release = btc[mid]
    responses = (tool('read_trace', case_key=key), {'claims': [claim('trace:1', 'status', 'ok')]})
    first, _ = run(store, ctx, release, key, *responses, mode='cached')
    second, llm = run(store, ctx, release, key, mode='cached')
    assert first == second and not llm.calls
    store.put('Z11', 'item', mid, 'knowledge-test', {'statement': 'changed'}, 'knowledge')
    refreshed, _ = run(store, ctx, release, key, *responses, mode='cached')
    assert refreshed.cache_key != first.cache_key


@pytest.mark.dataset
def test_questions_retire_and_disposition_is_not_financial_truth(btc):
    mid, key = 'MCH-018', 'ORD-00047'
    ctx, release = btc[mid]
    store = InMemoryZoneStore()
    scope = CaseScope(ctx, release, key)
    ref = next(ref for ref in scope.records if ref.startswith('cod_shipments:'))
    assert scope.records[ref].get('remitted_at') is None
    hints = [{'ref': ref, 'field': 'remitted_at', 'what': 'Ngày chuyển COD theo hãng vận chuyển là ngày nào?',
              'holder': 'carrier'},
             {'ref': ref, 'field': 'cod_amount_vnd', 'what': 'Số tiền COD là bao nhiêu?', 'holder': 'carrier'}]
    report, _ = run(store, ctx, release, key, tool('read_records', ref_list=[ref], fields=['remitted_at', 'cod_amount_vnd']),
                    {'claims': [claim(ref, 'remitted_at', None, 'missing')], 'questions_for_accountant': hints})
    # the grounded AI wording is kept; the question about an already-known field is dropped
    expected_question = 'Ngày chuyển COD theo hãng vận chuyển là ngày nào?'
    assert report.questions_for_accountant == [expected_question]
    assert [item['what'] for item in get_questions(scope, report) if item['source'] == 'ai_hint'] == [expected_question]
    next_scope = CaseScope(ctx, replace(release, release_id='new-release'), key)
    assert not any(item['source'] == 'ai_hint' for item in get_questions(next_scope, report))

    accountant = Principal('accountant', 'Test accountant', {mid: 'accountant'})
    unrelated_owner = Principal('other', 'Other store owner', {'MCH-011': 'owner'})
    result = record_disposition(store, accountant, key, 'confirmed', None, 'Confirmed from testimony.', True)
    assert get_disposition(store, mid, key) == result
    assert store.audit_trail(mid, key)[0]['detail']['evidence_basis'] == 'human_confirmed'
    assert store.outbox(mid, 'HumanDispositionRecorded')[0]['attributes']['save_as_knowledge']
    assert get_report(store, mid, key).cause_status == scope.case.cause_status
    with pytest.raises(PermissionError):
        record_disposition(store, unrelated_owner, key, 'confirmed', None, '', False, case=scope.case)


@pytest.mark.dataset
def test_unrelated_capture_cannot_refute_overdue_remittance_or_supply_owner_prose(btc):
    ctx, release = btc['MCH-018']
    key = 'ORD-00047'
    scope = CaseScope(ctx, release, key)
    ref = next(ref for ref, row in scope.records.items() if row.collection == 'payments')
    evidence = claim(ref, 'status', scope.records[ref].get('status'))
    result, _ = run(InMemoryZoneStore(), ctx, release, key, tool('read_records', ref_list=[ref], fields=['status']),
                    {'claims': [evidence, {**evidence, 'stance': 'contradicting'}], 'cause_status': 'suspected',
                     'ai_assessment': 'alternative_suspected',
                     'explanation': {'owner': 'The carrier already paid everything.', 'accountant': 'No gap.'}})
    assert result.cause_status == 'verified' and result.ai_assessment == 'insufficient'
    assert result.prompt_version == 'v12'
    assert 'paid everything' not in result.explanation['owner']
    assert {issue['reason'] for issue in result.rejected_claims} == {
        'no_validated_conflicting_proposition', 'engine_status_mismatch'}

def _dispatch(handler, method, path, principal, body=None):
    request = handler.__new__(handler)
    raw = json.dumps(body).encode() if body is not None else b''
    request.command, request.path, request.rfile = method, path, BytesIO(raw)
    request.headers = {'X-Finora-Principal': principal, 'Content-Length': str(len(raw)),
                       'Content-Type': 'application/json'}
    response = []
    request._send = lambda status, payload: response.append((status, payload))
    request._dispatch(method)
    return response[0]


@pytest.mark.dataset
def test_second_review_reloads_sources_and_separates_contract_and_playbook(btc, monkeypatch):
    from backend.governance import output_guard
    scores = iter([0.4, 0.01])
    monkeypatch.setattr(output_guard, '_score', lambda data, questions: dict.fromkeys(questions, next(scores)))
    ctx, release = btc['MCH-018']
    key = 'ORD-00047'
    attempt = [tool('read_trace', case_key=key), {'claims': [claim('trace:1', 'status', 'ok')]}]
    result, llm = run(InMemoryZoneStore(), ctx, release, key, *attempt, *attempt)
    assert result.source == 'ai' and len(llm.calls) == 4
    assert result.trace['previous_review']['verdict'] == 'review'
    assert result.trace['decision_review']['verdict'] == 'pass'
    assert json.loads(llm.calls[2]['messages'][1]['content'])['review_feedback']
    definitions = {r['function']['name']: r['function']['parameters'] for r in llm.calls[0]['tools']}
    assert 'read_policy' not in definitions
    assert definitions['read_contract']['required'] == ['contract_id']
    assert definitions['read_playbook']['required'] == ['code']


@pytest.mark.dataset
@pytest.mark.parametrize('risk,verdict,calls', [(1.0, 'block', 2), (0.5, 'review', 4)])
def test_investigation_holds_after_at_most_one_correction(btc, monkeypatch, risk, verdict, calls):
    from backend.governance import output_guard
    monkeypatch.setattr(output_guard, '_score', lambda data, questions: dict.fromkeys(questions, risk))
    ctx, release = btc['MCH-018']
    key = 'ORD-00047'
    attempt = [tool('read_trace', case_key=key), {'claims': [claim('trace:1', 'status', 'ok')]}]
    result, llm = run(InMemoryZoneStore(), ctx, release, key, *attempt, *attempt)
    assert result.source == 'fallback' and len(llm.calls) == calls
    assert result.trace['decision_review']['verdict'] == verdict
    assert not result.claims and not result.proposed_hypotheses


@pytest.mark.dataset
def test_in_process_routes(btc, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    mid, key = 'MCH-018', 'ORD-00047'
    ctx, release = btc[mid]
    principals = {'accountant': Principal('accountant', 'Test accountant', {mid: 'accountant'}),
                  'owner': Principal('owner', 'Unassigned owner', {'MCH-011': 'owner'}),
                  'manager': Principal('manager', 'Test manager', {mid: 'manager'})}
    store = InMemoryZoneStore()
    db = store._db
    db.get_view = lambda merchant_id: {'payload': {'release_id': release.release_id}} if merchant_id == mid else None
    from backend.orchestrator.service import Orchestrator
    from threading import RLock

    api = SimpleNamespace(db=db, dataset=DEFAULT_DATASET, as_of=ctx.as_of, principal=principals.__getitem__,
                          binding=lambda _: (ctx, release), workflow=Orchestrator(db, DEFAULT_DATASET), _lock=RLock())
    handler = make_handler(api, quiet=True)
    prefix = f'/api/merchants/{mid}/cases/{key}'
    assert _dispatch(handler, 'GET', prefix + '/investigation', 'accountant')[0] == 404
    status, body = _dispatch(handler, 'POST', prefix + '/investigation/run?mode=fallback', 'accountant')
    assert status == 200 and body['report']['trace']['stop_reason'] == 'ablation'
    status, body = _dispatch(handler, 'POST', prefix + '/investigation/run', 'accountant')
    assert status == 200 and body['report']['source'] == 'fallback'
    status, body = _dispatch(handler, 'GET', prefix + '/trace', 'accountant')
    assert status == 200 and body['trace'][0]['step'] == 'order'
    assert _dispatch(handler, 'GET', prefix + '/questions', 'accountant')[0] == 200
    review = {'disposition': 'confirmed', 'release_id': release.release_id}
    for principal in ('owner', 'manager'):
        assert _dispatch(handler, 'POST', prefix + '/disposition', principal, review)[0] == 403
    assert _dispatch(handler, 'POST', prefix + '/disposition', 'accountant', {'disposition': 'confirmed'})[0] == 400
    assert _dispatch(handler, 'POST', prefix + '/disposition', 'accountant', dict(review, release_id='old'))[0] == 409
    assert _dispatch(handler, 'POST', prefix + '/disposition', 'accountant', review)[0] == 200
    status, body = _dispatch(handler, 'GET', prefix + '/investigation', 'accountant')
    assert status == 200 and body['disposition']['disposition'] == 'confirmed'
    assert body['report']['cause_status'] == CaseScope(ctx, release, key).case.cause_status


@pytest.mark.dataset
def test_knowledge_is_context_not_case_evidence(btc):
    store = InMemoryZoneStore()
    ctx, release = btc['MCH-018']
    key = 'ORD-00047'
    store.put('Z11', 'item', ctx.merchant_id, 'KB-EXAMPLE', {
        'item_id': 'KB-EXAMPLE', 'merchant_id': ctx.merchant_id, 'tier': 'observed', 'status': 'active', 'version': 1,
        'evidence_basis': 'record_backed', 'statement': 'Prior cases had a carrier delay.',
        'subject': {'code': 'COD_NOT_REMITTED'}, '_effective_at': '2026-10-31', 'valid_from': '2026-10-31',
    }, 'knowledge')
    report, llm = run(store, ctx, release, key, tool('search_knowledge', subject={'code': 'COD_NOT_REMITTED'}),
                      tool('read_trace', case_key=key),
                      {'claims': [claim('trace:1', 'status', 'ok'),
                                  claim('KB-EXAMPLE', 'statement', 'Prior cases had a carrier delay.')],
                       'knowledge_used': ['KB-EXAMPLE', 'not-returned']})
    assert 'KB-EXAMPLE' in llm.calls[-1]['messages'][-3]['content']
    assert 'Prior cases had a carrier delay.' in llm.calls[-1]['messages'][-3]['content']
    assert report.knowledge_used == ['KB-EXAMPLE@1']
    assert len(report.claims) == 1 and report.rejected_claims[0]['reason'] == 'ref_not_allowed'


@pytest.mark.dataset
@pytest.mark.skipif(os.environ.get('FINORA_LIVE_AI') != '1', reason='explicit live AI opt-in required')
def test_live_investigation_smoke(btc):
    ctx, release = btc['MCH-018']
    llm = OpenAICompatibleLLM.from_env()
    if llm is None:
        pytest.skip('live AI credentials are not configured')
    report = run_investigation(InMemoryZoneStore(), ctx, release, 'ORD-00047', llm, ctx.as_of, mode='live')
    assert report.source == 'ai', report.trace['stop_reason']
    assert report.claims
