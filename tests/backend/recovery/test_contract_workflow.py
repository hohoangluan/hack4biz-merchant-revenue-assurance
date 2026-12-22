"""Local clauses change the permitted procedure, never the shop's ledger."""
import json
from dataclasses import replace
from types import SimpleNamespace
from datetime import timedelta

import pytest

from backend.api.routes import HttpError
from backend.api.routes.policy import routes
from backend.governance import agreements, decision_review
from backend.governance.identity import Principal
from backend.investigation.api import get_report, run_investigation
from backend.policy_engine.service import query_recovery_policy, resolve_policy
from backend.recovery.api import propose, revise
from backend.resolution import api as resolution
from backend.resolution.lifecycle import InvalidTransition
from backend.shared_state.errors import VersionConflict
from backend.shared_state.zones import InMemoryZoneStore

MID, KEY = 'MCH-011', 'ORD-00655'
AUTHOR = Principal('maker', 'Kế toán', {MID: 'accountant'})
OWNER = Principal('checker', 'Chủ cửa hàng', {MID: 'owner'})


@pytest.fixture
def contract(demo, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    ctx, release = demo[MID]
    result = resolve_policy(ctx, release, KEY)
    terms = dict(release_id=release.release_id, contract_id='CTR-0128', document='Phụ lục vận chuyển',
                 reference='Điều 4.2', excerpt='Tra soát trong bảy ngày làm việc sau ngày lập bảng kê.',
                 effective_from='2026-09-01', effective_to=None, deadline_event='settlement_date',
                 deadline_days=7, day_type='business', penalty_basis='handover', contact='Bộ phận đối soát sàn',
                 evidence=['Biên nhận bàn giao'])
    return InMemoryZoneStore(), ctx, release, result, terms


def test_fee_claim_excludes_penalty_and_other_merchants_contract(contract, agree_window):
    from pathlib import Path
    from backend.api.pipeline import run_pipeline

    _, original, _, _, body = contract
    dataset = Path(__file__).resolve().parents[3] / 'datasets/merchant-scenarios/package'
    mid, key = 'MCH-904', 'ORD-80052'
    entry, = run_pipeline(dataset, original.as_of, {mid}).results
    ctx, release = entry.context, entry.release
    store = InMemoryZoneStore()
    answer = resolve_policy(ctx, release, key)
    assert [r['contract_id'] for r in answer['contracts']] == ['SIM-904-CTR-0114']
    assert {f.code: f.exposure_vnd for f in release.findings if f.scope_id == key} == {
        'FEE_OVERCHARGE': 4000, 'PAYOUT_NETTING': 15000}
    actor = Principal('maker', 'Kế toán', {mid: 'accountant'})
    with pytest.raises(ValueError):
        agreements.submit(store, mid, actor, answer, dict(body, release_id=release.release_id))
    agree_window(store, ctx, release, key, 'FEE_OVERCHARGE')
    draft = propose(store, ctx, release, key, None, ctx.as_of, dataset=dataset)
    assert draft.action_kind == 'claim' and draft.recoverable_vnd == 4_000
    for text in (draft.rationale, draft.draft_package['body']):
        assert all(ref in text for ref in ('SIM-904-CTR-0114', 'STL-80039-002', '11.200', '7.200', '4.000',
                                            '15.000', 'STL-80039-005', 'kiểm tra riêng'))
        assert 'CTR-0128' not in text


def test_confirmed_note_rechecked_on_approved_amendment_only(contract):
    from backend.knowledge import api as knowledge
    from backend.knowledge.lifecycle import item_history
    from backend.knowledge.retrieval import list_items
    from datetime import datetime, timezone

    store, ctx, release, answer, body = contract
    subject = knowledge.case_subject(ctx, release, KEY)
    note = knowledge.add_business_note(store, AUTHOR, MID, dict(
        subject=subject, statement='Giao khách sớm đủ đòi phạt.', source_refs=['case:' + KEY]))
    entry = knowledge.confirm(store, AUTHOR, note.item_id, note.version)
    now = lambda: datetime.now(timezone.utc)
    lookup = lambda: knowledge.search_knowledge(store, MID, subject, now(), 5)
    row = agreements.submit(store, MID, AUTHOR, answer, body)
    assert lookup()[0]['version'] == 2
    agreements.decide(store, MID, OWNER, row['agreement_id'], 1, 'approve')
    assert not lookup()
    flagged, = list_items(store, MID, now())
    assert flagged['needs_review'] and flagged['review_reason'] == 'contract_amended'
    assert not knowledge.search_knowledge(store, 'MCH-018', subject, now(), 5)
    revised = knowledge.revise(store, AUTHOR, entry.item_id, 2, dict(statement='Xin giờ bàn giao từ hãng.'))
    assert lookup()[0]['statement'] == revised.statement
    assert item_history(store, MID, entry.item_id)[1]['statement'] == entry.statement
    draft = propose(store, ctx, release, KEY, None, ctx.as_of)
    assert draft.recoverable_vnd == 0 and draft.action_kind == 'request_data'
    assert release.release_id == row['release_id']


def test_amendment_requires_independent_review_and_keeps_ledger(contract):
    store, ctx, release, answer, body = contract
    workflow = SimpleNamespace(store=store, llm=None)
    get, submit, history, decide, _ = [r[-1] for r in routes(SimpleNamespace(
        binding=lambda mid: (ctx, release), workflow=workflow))]
    case = (MID, KEY)
    assert get(case, {}, {}, AUTHOR)['can_propose_amendment']
    for forbidden in (Principal('other', 'Other shop', {'MCH-018': 'owner'}),
                      Principal('manager', 'Manager', {MID: 'manager'})):
        with pytest.raises(PermissionError):
            get(case, {}, {}, forbidden)
    row = submit(case, {}, body, AUTHOR)['amendment']
    assert row['status'] == 'pending' and row['version'] == 1
    assert history((MID,), {}, {}, OWNER)['amendments'][0]['can_decide']
    assert not get(case, {}, {}, AUTHOR)['resolution_paths'][0]['agreement_ids']
    initial = run_investigation(store, ctx, release, KEY, None, ctx.as_of)
    assert 'Chưa xác minh hạn' in initial.explanation['accountant']
    with pytest.raises(VersionConflict):
        submit(case, {}, body, AUTHOR)
    pair = (MID, row['agreement_id'])
    approve = dict(version=1, decision='approve')
    for person in (AUTHOR, Principal(AUTHOR.account_id, 'Also owner', {MID: 'owner'}),
                   Principal('implicit', 'Default', {MID: 'owner'}, explicit=False)):
        with pytest.raises(PermissionError):
            decide(pair, {}, approve, person)
    accepted = decide(pair, {}, approve, OWNER)['amendment']
    assert accepted['status'] == 'approved' and accepted['version'] == 2
    with pytest.raises(VersionConflict):
        decide(pair, {}, approve, OWNER)
    current = get(case, {}, {}, AUTHOR)
    assert current['release_id'] == answer['release_id']
    assert [r for r in current['claims'] if r['topic'] == 'fee'] == [r for r in answer['claims'] if r['topic'] == 'fee']
    path = current['resolution_paths'][0]
    assert path['deadline_state'] == 'past' and path['deadline'] == '2026-10-08'
    assert path['right_status'] == 'insufficient' and path['penalty_basis'] == 'handover'
    assert get_report(store, MID, KEY) is None
    report = run_investigation(store, ctx, release, KEY, None, ctx.as_of)
    assert report.cache_key != initial.cache_key
    for summary in report.explanation.values():
        assert '08/10/2026' in summary and '7 ngày làm việc' in summary and 'bàn giao' in summary
        assert 'Chưa xác minh hạn' not in summary
    draft = propose(store, ctx, release, KEY, None, ctx.as_of)
    assert draft.action_kind == 'request_data' and not draft.recoverable_vnd
    assert 'bàn giao' in draft.draft_package['body'] and '08/10/2026' in draft.rationale
    assert 'claim' not in draft.valid_actions
    decide(pair, {}, dict(version=2, decision='retire', note='Đã thay phụ lục'), OWNER)
    assert not get(case, {}, {}, AUTHOR)['resolution_paths'][0]['agreement_ids']
    assert get_report(store, MID, KEY) is None
    assert [r['action'] for r in store.audit_trail(MID, pair[1])] == [
        'contract_pending', 'contract_approved', 'contract_retired']
    assert [r['version'] for r in store.history('Z9', agreements.KIND, MID, pair[1])] == [1, 2, 3]


@pytest.mark.parametrize('bad', [
    {'merchant_id': 'MCH-018'}, {'status': 'approved'}, {'contract_id': 'CTR-0211'},
    {'effective_from': '2026-09-26'}, {'effective_to': '2026-09-24'},
    {'deadline_days': True}, {'deadline_days': -1}, {'deadline_days': 1.5}, {'deadline_event': None},
    {'contact': 'sales@example.com'}, {'evidence': [None]}, {'document': ''}, {'excerpt': '<script>'},
    {'fee_bps': 40}, {'penalty_basis': 'promise'}, {'day_type': 'work'}, {'effective_to': 'bad'},
])
def test_invalid_private_term(contract, bad):
    store, _, _, answer, body = contract
    with pytest.raises(ValueError):
        agreements.submit(store, MID, AUTHOR, answer, dict(body, **bad))
    assert agreements.records(store, MID) == []


@pytest.mark.parametrize('fields', [{}, {'day_type': ''}, {'day_type': None}], ids=['missing', 'empty', 'null'])
def test_deadline_requires_explicit_day_type(contract, fields):
    store, ctx, release, _, body = contract
    api = SimpleNamespace(binding=lambda _: (ctx, release), workflow=SimpleNamespace(store=store, llm=None))
    submit = next(handler for method, path, handler in routes(api)
                  if method == 'POST' and path.endswith('/policy/amendments'))
    body.pop('day_type')
    body['excerpt'] = 'Tra soát trong bảy ngày sau ngày lập bảng kê.'
    with pytest.raises(HttpError) as error:
        submit((MID, KEY), {}, dict(body, **fields), AUTHOR)
    assert error.value.status == 400
    assert agreements.records(store, MID) == []


@pytest.mark.parametrize('unit, label, deadline', [
    ('calendar', 'ngày theo lịch', '2026-10-06'),
    ('business', 'ngày làm việc', '2026-10-08'),
])
def test_deadline_uses_approved_day_type(contract, unit, label, deadline):
    store, ctx, release, answer, body = contract
    body.update(day_type=unit, excerpt=f'Tra soát trong bảy {label} sau ngày lập bảng kê.')
    row = agreements.submit(store, MID, AUTHOR, answer, body)
    agreements.decide(store, MID, OWNER, row['agreement_id'], 1, 'approve')
    path = resolve_policy(ctx, release, KEY, amendments=agreements.records(store, MID))['resolution_paths'][0]
    assert path['deadline'] == deadline


def test_no_day_type_required_without_deadline(contract):
    store, _, _, answer, body = contract
    for field in ('deadline_days', 'deadline_event', 'day_type'):
        body.pop(field)
    body['excerpt'] = 'Cần biên nhận bàn giao.'
    row = agreements.submit(store, MID, AUTHOR, answer, body)
    assert row['deadline_days'] is None and row['deadline_event'] is None


def test_policy_binding_holds_only_related_plans(contract):
    store, ctx, release, answer, body = contract
    resolution.sync_cases(store, release)
    p = propose(store, ctx, release, KEY, None, ctx.as_of, principal=AUTHOR)
    resolution.consume_plan_proposed(store, MID, store.outbox(MID, 'ResolutionPlanProposed')[-1])
    payload = store.get('Z5', 'proposal', MID, KEY)
    other = 'ORD-00373'
    propose(store, ctx, release, other, None, ctx.as_of, principal=AUTHOR)
    row = agreements.submit(store, MID, AUTHOR, answer, body)
    assert not agreements.stale(store, MID, payload)
    agreements.decide(store, MID, OWNER, row['agreement_id'], 1, 'approve')
    assert not agreements.stale(store, MID, store.get('Z5', 'proposal', MID, other))
    assert decision_review.for_display(payload, store=store, merchant_id=MID)['blocking']
    with pytest.raises(VersionConflict):
        resolution.approve(store, MID, AUTHOR, KEY, p.version)
    with pytest.raises(VersionConflict):
        revise(store, ctx, release, KEY, p.version, 'Kiểm tra', 'Kiểm tra', principal=AUTHOR)
    renewed = propose(store, ctx, release, KEY, None, ctx.as_of, principal=AUTHOR)
    assert renewed.version == 2 and renewed.action_kind == 'request_data'
    assert not agreements.stale(store, MID, store.get('Z5', 'proposal', MID, KEY))


def test_pending_amendment_cannot_follow_a_new_release_without_a_new_scope_review(contract):
    store, ctx, release, answer, body = contract
    first = agreements.submit(store, MID, AUTHOR, answer, body)
    active = replace(release, release_id='NEW-RELEASE')
    api = SimpleNamespace(binding=lambda _: (ctx, active), workflow=SimpleNamespace(store=store, llm=None))
    _, submit, history, decide, _ = [route[-1] for route in routes(api)]
    key = first['agreement_id']
    assert history((MID,), {}, {}, OWNER)['amendments'][0]['stale_scope']
    with pytest.raises(VersionConflict):
        decide((MID, key), {}, dict(version=1, decision='approve'), OWNER)
    store._db.active_release = lambda _: {'release_id': active.release_id}
    with pytest.raises(VersionConflict):
        agreements.decide(store, MID, OWNER, key, 1, 'approve')
    with pytest.raises(VersionConflict):
        agreements.submit(store, MID, AUTHOR, answer, dict(body, reference='Điều 5'))
    assert [row['status'] for row in agreements.records(store, MID)] == ['pending']
    assert len(store.audit_trail(MID, key)) == 1
    # Re-propose on B without having to approve or delete A, then reject A for history.
    fresh = submit((MID, KEY), {}, dict(body, release_id=active.release_id), AUTHOR)['amendment']
    assert fresh['agreement_id'] != key and KEY in fresh['affected_cases']
    result = decide((MID, fresh['agreement_id']), {}, dict(version=1, decision='approve'), OWNER)
    assert result['amendment']['status'] == 'approved'
    assert agreements.decide(store, MID, OWNER, key, 1, 'reject', 'Hồ sơ đã đổi')['status'] == 'rejected'


def test_private_terms_never_become_agent_prompt(contract, monkeypatch):
    store, ctx, release, answer, body = contract
    row = agreements.submit(store, MID, AUTHOR, answer, body)
    agreements.decide(store, MID, OWNER, row['agreement_id'], 1, 'approve')
    response = query_recovery_policy(store, ctx, release, KEY)
    serialized = json.dumps(response, ensure_ascii=False)
    for field in ('document', 'reference', 'excerpt'):
        assert body[field] not in serialized
    assert 'penalty_basis' not in serialized and 'agreement_ids' not in serialized
    assert response['resolution_paths'][0]['decision']['allowed_actions'] == ['request_evidence']
    calls = []
    from backend.agents import gemini_decision
    from backend.agents.fake import ScriptedLLM
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
    monkeypatch.setattr(gemini_decision, 'score_checks',
                        lambda s, q: calls.append(s) or dict.fromkeys(q, 0.01))
    llm = ScriptedLLM({})
    p = propose(store, ctx, release, KEY, llm, ctx.as_of)
    assert p.decision_review['verdict'] == 'pass' and calls
    assert body['evidence'][0] in p.evidence_checklist
    assert body['evidence'][0] not in str(llm.calls) + str(calls)
    for field in ('document', 'reference', 'excerpt', 'contact'):
        assert body[field] not in str(llm.calls) + str(calls)


def test_deadline_requires_documented_start(contract):
    store, ctx, release, _, body = contract
    key = 'ORD-00985'
    answer = resolve_policy(ctx, release, key)
    record = answer['contracts'][0]
    terms = dict(body, contract_id=record['contract_id'], effective_from=record['transaction_date'],
                 penalty_basis=None, deadline_days=1, day_type='calendar')
    row = agreements.submit(store, MID, AUTHOR, answer, terms)
    agreements.decide(store, MID, OWNER, row['agreement_id'], 1, 'approve')
    path = resolve_policy(ctx, release, key, amendments=agreements.records(store, MID))['resolution_paths'][0]
    assert path['deadline_start_missing'] and path['deadline'] is None
    draft = propose(store, ctx, release, key, None, ctx.as_of)
    assert draft.action_kind == 'request_data' and not draft.recoverable_vnd
    assert path['deadline_missing'] in draft.evidence_checklist
    assert store.get('Z5', 'proposal', MID, key)['deadline_risk']


def test_expired_window_allows_only_approved_exception_inquiry(contract):
    store, ctx, release, answer, body = contract
    row = agreements.submit(store, MID, AUTHOR, answer, dict(body, penalty_basis='delivery'))
    agreements.decide(store, MID, OWNER, row['agreement_id'], 1, 'approve')
    draft = propose(store, ctx, release, KEY, None, ctx.as_of)
    resolution.consume_plan_proposed(store, MID, store.outbox(MID, 'ResolutionPlanProposed')[-1])
    assert draft.action_kind == 'request_data' and not draft.recoverable_vnd
    assert 'check_late_exception' in draft.preconditions
    assert store.get('Z5', 'proposal', MID, KEY)['deadline'] == '2026-10-08'
    with pytest.raises(InvalidTransition):
        resolution.handoff(store, MID, AUTHOR, KEY, release, at=ctx.as_of)
    resolution.approve(store, MID, AUTHOR, KEY, draft.version, release=release)
    receipt = resolution.handoff(store, MID, AUTHOR, KEY, release, at=ctx.as_of)
    assert receipt.mode == 'handed_off' and receipt.simulated
    assert 'ngoại lệ' in draft.draft_package['body']


def test_open_window_binds_contact_checklist_and_clause(contract, confirm_finding):
    store, ctx, release, answer, body = contract
    body.update(penalty_basis='delivery', deadline_days=90, day_type='calendar',
                excerpt='Đối chiếu ngày giao hàng trong chín mươi ngày sau bảng kê.')
    row = agreements.submit(store, MID, AUTHOR, answer, body)
    agreements.decide(store, MID, OWNER, row['agreement_id'], 1, 'approve')
    p = propose(store, ctx, release, KEY, None, ctx.as_of)
    payload = store.get('Z5', 'proposal', MID, KEY)
    assert payload['deadline'] == '2026-12-28' and payload['deadline_basis'] == 'approved_amendment'
    assert body['evidence'][0] in p.evidence_checklist
    assert p.draft_package['channel'] == body['contact']
    assert any(row['agreement_id'] in ref for ref in payload['policy_sources'])
    resolution.consume_plan_proposed(store, MID, store.outbox(MID, 'ResolutionPlanProposed')[-1])
    resolution.sync_cases(store, release)
    assert next(r for r in resolution.queue(store, MID) if r['case_ref']['case_key'] == KEY)['deadline'] == '2026-12-28'
    assert p.action_kind == 'claim' and p.recoverable_vnd > 0
    confirm_finding(store, ctx, release, KEY, AUTHOR)
    resolution.approve(store, MID, AUTHOR, KEY, p.version, release=release)
    if p.approval_requirement['approvers_required'] == 2:
        resolution.approve(store, MID, OWNER, KEY, p.version, release=release)
    with pytest.raises(InvalidTransition, match='deadline has elapsed'):
        resolution.handoff(store, MID, AUTHOR, KEY, release, at=ctx.as_of + timedelta(days=30))


@pytest.mark.parametrize('terms, expected, excluded', [
    ({'penalty_basis': None, 'deadline_event': None, 'deadline_days': None},
     ('mốc tính phạt', 'hạn khiếu nại'), ()),
    ({'penalty_basis': None, 'deadline_days': 90, 'day_type': 'calendar'},
     ('mốc tính phạt',), ('xác nhận hạn khiếu nại',)),
    ({'penalty_basis': 'delivery', 'deadline_event': None, 'deadline_days': None},
     ('hạn khiếu nại',), ('giờ bàn giao',)),
    ({'penalty_basis': 'handover', 'deadline_days': 90, 'day_type': 'calendar'},
     ('biên bản bàn giao',), ('xác nhận hạn khiếu nại',)),
])
def test_partial_penalty_terms_only_request_missing_evidence(contract, terms, expected, excluded):
    store, ctx, release, answer, body = contract
    body.update(terms, evidence=[])
    row = agreements.submit(store, MID, AUTHOR, answer, body)
    agreements.decide(store, MID, OWNER, row['agreement_id'], 1, 'approve')
    draft = propose(store, ctx, release, KEY, None, ctx.as_of)
    payload = store.get('Z5', 'proposal', MID, KEY)
    assert draft.action_kind == 'request_data' and draft.recoverable_vnd == 0 and draft.amount_basis == 'none'
    assert draft.valid_actions == ['request_evidence'] and 'verify_penalty' in draft.preconditions
    assert draft.recheck_on == '2026-12-03'  # The working day after the cut-off, never the cut-off itself.
    assert not payload['obligation_ids'] and payload['handoff_mode'] == 'do_elsewhere'
    assert 'settlement_lines:STL-00513-006' in payload['evidence_refs']
    assert all(term in draft.draft_package['body'] for term in expected)
    assert all(term not in draft.draft_package['body'] for term in (*excluded, 'đề nghị hoàn'))
    assert draft.approval_requirement['approvers_required'] == 1
    with pytest.raises(ValueError):
        revise(store, ctx, release, KEY, draft.version, 'Yêu cầu hoàn ngay', 'Yêu cầu hoàn ngay', principal=AUTHOR)


def test_penalty_conflict_closes_former_dispute_even_if_client_reselects_it(contract):
    store, ctx, release, answer, body = contract
    body.update(penalty_basis='delivery', deadline_days=90, day_type='calendar')
    row = agreements.submit(store, MID, AUTHOR, answer, body)
    agreements.decide(store, MID, OWNER, row['agreement_id'], 1, 'approve')
    allowed = propose(store, ctx, release, KEY, None, ctx.as_of)
    assert allowed.action_code == 'dispute_penalty' and allowed.recoverable_vnd == 15_000
    assert 'giờ bàn giao' not in allowed.draft_package['body']
    proposal = store.get('Z5', 'proposal', MID, KEY)
    row = agreements.submit(store, MID, AUTHOR, answer, dict(body, reference='Điều 5', penalty_basis='handover'))
    agreements.decide(store, MID, OWNER, row['agreement_id'], 1, 'approve')
    assert agreements.stale(store, MID, proposal)
    with pytest.raises(ValueError, match='not eligible'):
        propose(store, ctx, release, KEY, None, ctx.as_of, option_id=proposal['selected_option_id'])
    inquiry = propose(store, ctx, release, KEY, None, ctx.as_of)
    assert inquiry.action_kind == 'request_data' and not inquiry.recoverable_vnd
    assert 'verify_conflicting_terms' in inquiry.preconditions and 'ưu tiên' in inquiry.rationale
    assert inquiry.valid_actions == ['request_evidence']


def test_dispute_eligibility_is_not_a_guaranteed_refund(contract, monkeypatch):
    from backend.agents.fake import ScriptedLLM

    store, ctx, release, answer, body = contract
    body.update(penalty_basis='delivery', deadline_days=90, day_type='calendar')
    row = agreements.submit(store, MID, AUTHOR, answer, body)
    agreements.decide(store, MID, OWNER, row['agreement_id'], 1, 'approve')
    baseline = propose(store, ctx, release, KEY, None, ctx.as_of)
    stored = store.get('Z5', 'proposal', MID, KEY)
    assert stored['policy_decision']['allowed_actions'] == ['dispute_penalty']
    unsupported = 'Khách nhận đúng giờ nên sàn phạt sai và phải hoàn khoản đã trừ.'
    reply = dict(option_id=stored['selected_option_id'], action_code=baseline.action_code, amount_basis='net',
                 recoverable_vnd=baseline.recoverable_vnd, knowledge_cited=[], rationale_vi=unsupported,
                 advisory_sections=[dict(title='Kết luận', body=unsupported, refs=['settlement_lines:STL-00513-006'])])
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    revised = propose(store, ctx, release, KEY, ScriptedLLM({'recovery': [reply]}), ctx.as_of)
    stored = store.get('Z5', 'proposal', MID, KEY)
    assert revised.source == 'ai' and unsupported not in revised.rationale
    assert stored['trace']['narrative']['rationale_vi']['reason'] == 'unsupported_penalty_claim'
    assert stored['trace']['advisory_sections'] == [{'index': 0, 'reason': 'unsupported_penalty_claim'}]
    assert 'nếu xác nhận' in revised.draft_package['body']
