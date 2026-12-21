"""Role review on synthetic stores only, independent of network and customer data."""
import base64
import json
from datetime import datetime, timedelta
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pytest
from openpyxl import load_workbook

from backend.agents import gemini_decision
from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import run_pipeline
from backend.api.routes.exports import _partner_snapshot
from backend.governance import agreements, decision_review
from backend.governance.identity import Principal
from backend.investigation.api import run_investigation
from backend.knowledge import api as knowledge, lifecycle
from backend.policy_agent.service import _public_facts, explain_policy, resolve_policy
from backend.presentation.accountant import dossier, proposal_history, workspace
from backend.presentation.dossier_export import partner_sections
from backend.presentation.export_files import render_export
from backend.recovery.api import propose
from backend.recovery.context import bind_context
from backend.resolution import api as resolution
from backend.shared_state.errors import VersionConflict
from backend.shared_state.zones import InMemoryZoneStore


DATASET = Path(__file__).resolve().parents[3] / 'datasets/merchant-scenarios/package'
CUT = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
MID, M02, COD, TRANSIT = 'MCH-904', 'ORD-80052', 'ORD-80037', 'ORD-80038'
AUTHOR = Principal('maker', 'Kế toán', {MID:'accountant', 'MCH-902':'accountant'})
OWNER = Principal('checker', 'Chủ cửa hàng', {MID:'owner'})


@pytest.fixture(scope='module')
def synthetic():
    return {e.release.merchant_id: (e.context, e.release)
            for e in run_pipeline(DATASET, CUT, {MID, 'MCH-902'}).results}


@pytest.fixture
def mixed(synthetic, monkeypatch):
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    store = InMemoryZoneStore()
    ctx, release = synthetic[MID]
    resolution.sync_cases(store, release)
    return store, ctx, release


def issue(store, ctx, release, key=M02, llm=None):
    draft = propose(store, ctx, release, key, llm, CUT, principal=AUTHOR, dataset=DATASET)
    resolution.consume_plan_proposed(store, ctx.merchant_id, store.outbox(ctx.merchant_id, 'ResolutionPlanProposed')[-1])
    return draft


def test_partner_fee_package_only_includes_proven_fee_and_all_lookups(mixed):
    store, ctx, release = mixed
    draft = issue(*mixed)
    assert 'tra soát phí' in draft.draft_package['subject']
    assert 'khoản tiền chưa về' not in draft.draft_package['body']
    assert '15.000' in draft.draft_package['body'] and 'kiểm tra riêng' in draft.draft_package['body']
    with pytest.raises(VersionConflict):
        _partner_snapshot(*mixed, dossier(*mixed, M02, AUTHOR), lambda _: AUTHOR)
    resolution.approve(store, MID, AUTHOR, M02, draft.version, release=release)
    data = dossier(*mixed, M02, AUTHOR)
    out = _partner_snapshot(*mixed, data, lambda _: AUTHOR)
    package = render_export(M02, out, 'partner')
    with ZipFile(BytesIO(base64.b64decode(package['content']))) as archive:
        assert not archive.testzip()
        assert set(archive.namelist()) == {'message.txt', 'dossier.xlsx', 'evidence.json', 'dossier.html'}
        evidence = json.loads(archive.read('evidence.json'))
        assert [item['Mã nguồn'] for item in evidence] == ['STL-80039-002']
        assert 'TXN-800067' in evidence[0]['Trích dữ liệu đã lọc']
        message = archive.read('message.txt').decode()
        assert all(s in message for s in ('4.000', '11.200', '7.200', 'SIM-904-CTR-0114', 'STL-80039-002',
                                          'TXN-800067', '06/11/2026', 'không thuộc yêu cầu này'))
        book = load_workbook(BytesIO(archive.read('dossier.xlsx')))
        assert book.sheetnames == ['Hồ sơ', 'Chứng từ']
        cells = [c.value for sheet in book for row in sheet for c in row]
        assert 4000 in cells and 19000 not in cells and 15000 not in cells
        visible = [archive.read(name).decode() for name in archive.namelist() if not name.endswith('.xlsx')]
        for text in visible + [str(cells)]:
            assert not any(token in text for token in ('maker', '15.000', '19.000', 'STL-80039-005', 'buyer_name'))
    plan = store.get('Z5', 'proposal', MID, M02)
    for changes in (dict(evidence_refs=[]), dict(recoverable_vnd=19000), dict(obligation_ids=['other'])):
        with pytest.raises(ValueError):
            partner_sections(ctx, release, data, dict(plan, **changes))


def test_mixed_causes_are_isolated_in_policy_and_explanation(mixed):
    store, ctx, release = mixed
    answer = resolve_policy(ctx, release, M02)
    paths = _public_facts(answer)['paths']
    assert len(paths) == 2
    assert 'biểu phí' in paths[0]['guidance'] and 'bàn giao' in paths[1]['guidance']
    assert all(p['guidance'] in answer['fallback_summary'] for p in paths)
    assert {c['path_code'] for c in answer['claims'] if c['topic'] == 'deadline'} == {'FEE_OVERCHARGE','PAYOUT_NETTING'}
    llm = ScriptedLLM({'policy':[dict(summary='Đối chiếu phí. Khách nhận đúng giờ nên sàn phạt sai.',
                                      topics=['right','fee'])]})
    result = explain_policy(ctx, release, M02, mode='live', llm=llm)
    assert len(llm.calls) == 1 and result['source'] == 'fallback'
    assert result['trace']['stop_reason'] == 'unsupported_claim'
    assert result['prompt_version'] == 'v5'
    assert all(value not in str(llm.calls) for value in ('SHOPEE', 'ORD-80052', 'SIM-904-CTR-0114', '2026-11'))


def test_signed_history_opens_exact_superseded_reference_versions(mixed, monkeypatch):
    store, ctx, release = mixed
    answer = resolve_policy(ctx, release, M02)
    body = dict(contract_id=answer['contracts'][0]['contract_id'], release_id=release.release_id,
                document='Phụ lục xử lý phạt', reference='Điều 5', excerpt='Xác minh giờ bàn giao cho hãng.',
                effective_from=answer['contracts'][0]['transaction_date'], penalty_basis='handover')
    for invalid in ({}, dict(path_code='FEE_OVERCHARGE'), dict(path_code='COD_NOT_REMITTED')):
        with pytest.raises(ValueError):
            agreements.submit(store, MID, AUTHOR, answer, dict(body, **invalid))
    amend = agreements.submit(store, MID, AUTHOR, answer, dict(body, path_code='PAYOUT_NETTING'))
    agreements.decide(store, MID, OWNER, amend['agreement_id'], 1, 'approve')
    paths = resolve_policy(ctx, release, M02, amendments=agreements.records(store, MID))['resolution_paths']
    assert not paths[0]['agreement_ids'] and paths[1]['agreement_ids'] == [amend['agreement_id']]
    monkeypatch.setattr(lifecycle, '_clock', lambda: CUT - timedelta(hours=1))
    note = knowledge.add_business_note(store, AUTHOR, MID, dict(subject={'code':'FEE_OVERCHARGE'},
        statement='Lưu bản đối chiếu trong thư mục phí.', source_refs=['case:' + M02]))
    confirmed = knowledge.confirm(store, AUTHOR, note.item_id, note.version)
    plan = issue(*mixed)
    resolution.approve(store, MID, AUTHOR, M02, plan.version, release=release)
    signed = dossier(*mixed, M02, AUTHOR)['proposal']['review_basis']
    assert signed['knowledge'][0]['statement'] == note.statement
    assert signed['knowledge'][0]['role'] == 'context'
    assert not signed['missing'] and not signed['legacy']
    assert any(t['reference'] == body['contract_id'] for t in signed['terms'])
    assert any(t['excerpt'] == body['excerpt'] and t['version'] == 2 for t in signed['terms'])
    knowledge.revise(store, AUTHOR, confirmed.item_id, 2, dict(statement='Đã đổi nơi lưu.'))
    agreements.decide(store, MID, OWNER, amend['agreement_id'], 2, 'retire', 'Đã thay phụ lục.')
    historical, = proposal_history(store, MID, M02)
    assert historical['review_basis'] == signed and historical['decisions'][0]['actor'] == AUTHOR.account_id
    assert not proposal_history(store, 'MCH-902', M02)


@pytest.mark.parametrize('key,sentence,issue_code', [
    (COD, 'Hãng thu hộ tổng cộng 550.000 đ, chuyển về cho cửa hàng 530.750 đ.', None),
    (COD, 'Hãng thu hộ tổng cộng 530.750 đ, chuyển về cho cửa hàng 550.000 đ.', 'amount_role_mismatch'),
    (COD, 'Số tiền chuyển về cho cửa hàng là 550.000 đ.', 'amount_role_mismatch'),
    (COD, 'Tiền gộp 530.750 đ, tiền ròng 550.000 đ.', 'amount_role_mismatch'),
    (TRANSIT, 'Chưa quá hạn, chờ nhận 540.600 đ.', None),
    (TRANSIT, 'Chưa cần yêu cầu đối tác thanh toán ngay 540.600 đ.', None),
    (TRANSIT, 'Đòi 540.600 đ.', 'premature_collection'),
    (TRANSIT, 'Yêu cầu đối tác thanh toán ngay 540.600 đ.', 'premature_collection'),
    (TRANSIT, 'Đề nghị hãng chuyển tiền ngay 540.600 đ.', 'premature_collection'),
])
def test_same_role_check_in_investigation_and_proposal(synthetic, monkeypatch, scripted_guard,
                                                       key, sentence, issue_code):
    ctx, release = synthetic['MCH-902']
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    case = bind_context(ctx, release, key)
    store = InMemoryZoneStore()
    ref = next(ref for step in case.trace for ref in step.source_refs if ref.startswith('cod_shipments:'))
    read = {'tool_calls':[dict(id='read-1', type='function', function=dict(
        name='read_records', arguments=json.dumps(dict(ref_list=[ref], fields=['cod_amount_vnd']))))]}
    answer = dict(claims=[dict(statement=sentence, ref=ref, field='cod_amount_vnd', relation='eq',
                               value=550000 if key == COD else 560000, stance='supporting')],
                  ai_assessment='agrees', explanation={'accountant': sentence, 'owner': sentence})
    report = run_investigation(store, ctx, release, key, ScriptedLLM({'investigation':[read, answer]}), CUT)
    assert report.source == 'ai'
    assert report.trace['narrative']['explanation:accountant'] == (issue_code or 'ai')
    assert (report.claims[0].statement == sentence) == (issue_code is None)
    baseline = propose(store, ctx, release, key, ScriptedLLM({}), CUT, dataset=DATASET)
    original = store.get('Z5', 'proposal', ctx.merchant_id, key)
    tracking = next(r.get('tracking_no') for r in ctx.snapshot.records('cod_shipments') if r.ref.short() == ref)
    message = f'{key} · {tracking} · {sentence}'
    payload = dict(option_id=original['selected_option_id'], action_code=baseline.action_code, knowledge_cited=[],
                   recoverable_vnd=baseline.recoverable_vnd, amount_basis=baseline.amount_basis,
                   rationale_vi=sentence, draft_message_vi=message)
    draft = propose(store, ctx, release, key, ScriptedLLM({'recovery':[payload]}), CUT, dataset=DATASET)
    trace = store.get('Z5', 'proposal', ctx.merchant_id, key)['trace']['narrative']
    assert draft.source == 'ai' and trace['rationale_vi'].get('reason') == issue_code
    assert (draft.rationale == sentence) == (issue_code is None)
    if key == COD:
        assert trace['draft_message_vi'].get('reason') == issue_code
        assert (draft.draft_package['body'] == message) == (issue_code is None)
    else:
        assert draft.valid_actions == ['wait_and_recheck'] and draft.recheck_on == '2026-12-03'


def test_review_timeout_blocks_queue_detail_signature_and_export(mixed, monkeypatch):
    store, ctx, release = mixed
    monkeypatch.setenv('FINORA_AI_MODE', 'live')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
    def timeout(*args):
        raise gemini_decision.DecisionError('timeout')
    monkeypatch.setattr(gemini_decision, 'score_checks', timeout)
    draft = issue(*mixed, llm=ScriptedLLM({'recovery':[TimeoutError()]}))
    row = next(row for row in workspace(*mixed)['queue'] if row['case_key'] == M02)
    assert row['review_blocked'] and row['group'] == 'check|' + M02
    data = dossier(*mixed, M02, AUTHOR)
    assert data['proposal']['decision_review']['blocking'] and data['proposal']['source'] == 'fallback'
    with pytest.raises(decision_review.ReviewBlocked):
        resolution.approve(store, MID, AUTHOR, M02, draft.version, release=release)
    with pytest.raises(VersionConflict):
        _partner_snapshot(*mixed, data, lambda _: AUTHOR)
    assert not store.get('Z9', 'approvals', MID, f'{draft.version}:{M02}')
