"""Signed-cookie dispatch through source intake, Z9, Investigation and Recovery. No sockets or models."""
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json
from threading import RLock
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from backend.api import session
from backend.api.server import make_handler
from backend.governance import agreements, decision_review, policy_gate, policy_sources
from backend.governance.identity import Principal
from backend.investigation.api import get_report, run_investigation
from backend.policy_engine import service
from backend.policy_intake import contract_reader, external, library
from backend.recovery.api import propose
from backend.resolution import api as resolution
from backend.shared_state.errors import VersionConflict
from backend.shared_state.zones import InMemoryZoneStore


MID, OTHER, KEY, CONTRACT = 'MCH-011', 'MCH-018', 'ORD-00655', 'CTR-0128'
MAKER, OWNER, FOREIGN = 'ACC-MAI', 'ACC-LEHA', 'ACC-KHOA'
ROOT = f'/api/merchants/{MID}/policy/sources'
CASE = f'/api/merchants/{MID}/cases/{KEY}/policy'
TEXT = 'Hợp đồng CTR-0128\nĐiều 3. Hiệu lực từ 2026-09-01. Chứng từ cần có: mã đơn hàng, biên bản bàn giao.'


@pytest.fixture
def intake(demo, monkeypatch):
    monkeypatch.delenv('FINORA_ALLOW_PRINCIPAL_HEADER', raising=False)
    monkeypatch.setenv('FINORA_AI_MODE', 'off')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
    monkeypatch.setattr(library, 'available', lambda: True)
    monkeypatch.setattr(policy_gate, 'ai_mode', lambda: 'live')
    score = Mock(side_effect=lambda data, questions: dict.fromkeys(questions, 0.01))
    monkeypatch.setattr(policy_gate.gemini_decision, 'score_checks', score)
    ctx, release = demo[MID]
    store = InMemoryZoneStore()
    people = {MAKER: Principal(MAKER, 'Mai', {MID: 'accountant'}),
              OWNER: Principal(OWNER, 'Hà', {MID: 'owner', OTHER: 'owner'}),
              FOREIGN: Principal(FOREIGN, 'Khoa', {OTHER: 'accountant'})}
    api = SimpleNamespace(binding=demo.__getitem__, principal=people.__getitem__, _lock=RLock(),
                          db=store._db, workflow=SimpleNamespace(store=store, llm=None))
    handler = make_handler(api, quiet=True)

    def request(path=ROOT, data=None, actor=MAKER, status=200):
        # Use the registered routes and real cookie/session guard but keep both streams in memory.
        req = handler.__new__(handler)
        req.path, req.command = path, 'GET' if data is None else 'POST'
        raw = json.dumps(data).encode() if data is not None else b''
        req.rfile = BytesIO(raw)
        req.headers = {'Content-Type': 'application/json', 'Content-Length': str(len(raw)),
                       'X-Finora-Principal': OWNER, 'Cookie': session.cookie(actor).split(';')[0] if actor else ''}
        response = []
        req._send = lambda code, body: response.append((code, body))
        req._dispatch(req.command)
        [(actual, body)] = response
        assert actual == status, body
        return body

    def upload(text=TEXT, *, actor=MAKER, status=200, **changes):
        body = dict(release_id=release.release_id, contract_id=CONTRACT, title='Hướng dẫn đối soát',
                    source_kind='private_contract', format='text', content=text, allow_remote=True)
        return request(data={**body, **changes}, actor=actor, status=status)

    return SimpleNamespace(store=store, ctx=ctx, release=release, request=request, upload=upload,
                           score=score, people=people)


def review(intake, row, actor=OWNER, decision='approve', status=200, index=0):
    return intake.request(ROOT + '/' + row['id'] + '/review', dict(
        release_id=row['release_id'], version=row['version'], clause_id=row['clauses'][index]['id'],
        decision=decision), actor, status)


def approve_all(intake, row):
    """The owner confirms every checked quote. Only then may the engine use it."""
    for index, clause in enumerate(row['clauses']):
        if clause['status'] == 'auto_verified':
            row = review(intake, row, index=index)['source']
    return row


def guidance(intake):
    return service.test_hypothesis(intake.store, intake.ctx, intake.release, KEY)['guidance']


def test_scoped_session_source_citation_and_duplicate_are_bound_to_real_content(intake):
    t = intake
    t.request(actor=None, status=401)
    t.request(actor=FOREIGN, status=403)
    t.upload(actor=FOREIGN, status=403)
    t.upload(contract_id='CTR-9999', status=403)
    t.upload(TEXT.replace(CONTRACT, 'CTR-9999'), status=400)
    t.upload(release_id='stale', status=409)
    t.score.assert_not_called()
    response = t.upload()
    row = response['source']
    [clause] = row['clauses']
    assert row['added_by'] == MAKER and not response['duplicate'] and row['scope_verified']
    assert row['sha256'] == sha256(TEXT.encode()).hexdigest() and row['version'] == 1
    assert clause['status'] == 'auto_verified' and clause['decision']['verdict'] == 'pass'
    assert clause['page'] == 1 and clause['excerpt'] in TEXT and 'Điều 3' in clause['reference']
    duplicate = t.upload(title='Cùng tài liệu đổi tên')
    assert duplicate['duplicate'] and duplicate['source']['id'] == row['id']
    t.score.assert_called_once()
    assert CONTRACT not in t.score.call_args.args[0]
    assert len(t.store.history('Z9', policy_sources.KIND, MID, row['id'])) == 1
    assert len(t.request()['sources']) == 1
    assert t.request(ROOT.replace(MID, OTHER), actor=FOREIGN)['sources'] == []
    t.request(CASE, actor=FOREIGN, status=403)
    [citation] = t.request(CASE)['policy_citations']
    assert citation['source_id'] == row['id'] and citation['clause_id'] == clause['id']
    assert citation['sha256'] == row['sha256'] and citation['page'] == 1 and citation['version'] == 1
    assert 'excerpt' not in citation


def test_only_an_owner_approved_reading_reaches_c03_and_c05_without_changing_the_amount_or_rights(intake):
    t = intake
    before = t.request(CASE)
    row = t.upload()['source']
    # A perfect automatic check is still a proposal: neither agent sees it and no report binds to it.
    assert row['clauses'][0]['status'] == 'auto_verified' and not guidance(t)
    unread = run_investigation(t.store, t.ctx, t.release, KEY, None, t.ctx.as_of, mode='off')
    assert not unread.trace.get('policy_evidence')
    [path] = service.query_recovery_policy(t.store, t.ctx, t.release, KEY)['resolution_paths']
    assert not path['policy_sources'] and not {'advisory_refs', 'advisory_evidence', 'advisory_contact'} & path.keys()
    review(t, row, actor=MAKER, status=403)
    review(t, row, actor=FOREIGN, status=403)
    row = approve_all(t, row)
    assert get_report(t.store, MID, KEY) is None
    [clause] = row['clauses']
    assert clause['status'] == 'reviewed' and clause['reviewed_by'] == OWNER
    ref = f"policy_source:{row['id']}/{clause['id']}@2"
    expected = clause['terms']['evidence']
    report = run_investigation(t.store, t.ctx, t.release, KEY, None, t.ctx.as_of, mode='off')
    assert report.amount_at_stake_vnd == 15000
    assert report.trace['policy_evidence'] == [dict(code='GENERAL', ref=ref, evidence=expected)]
    answer = service.query_recovery_policy(t.store, t.ctx, t.release, KEY)
    [path] = answer['resolution_paths']
    assert path['advisory_refs'] == [ref] and path['advisory_evidence'] == expected
    assert clause['excerpt'] not in str(answer)
    draft = propose(t.store, t.ctx, t.release, KEY, None, t.ctx.as_of)
    payload = t.store.get('Z5', 'proposal', MID, KEY)
    assert ref in payload['policy_sources'] and set(expected) <= set(draft.evidence_checklist)
    assert draft.action_kind == 'request_data' and draft.recoverable_vnd == 0
    assert 'claim' not in draft.valid_actions and not payload['deadline']
    after = t.request(CASE)
    assert before['claims'] == after['claims'] and before['resolution_paths'] == after['resolution_paths']
    assert not t.store.list('Z9', 'approvals', MID)


def test_updated_checklist_invalidates_old_report_and_prepared_draft(intake, monkeypatch):
    t = intake
    monkeypatch.setattr(decision_review, 'ai_mode', lambda: 'live')
    resolution.sync_cases(t.store, t.release)
    first = approve_all(t, t.upload()['source'])
    old = run_investigation(t.store, t.ctx, t.release, KEY, None, t.ctx.as_of, mode='off')
    p = propose(t.store, t.ctx, t.release, KEY, None, t.ctx.as_of, principal=t.people[MAKER])
    resolution.consume_plan_proposed(t.store, MID, t.store.outbox(MID, 'ResolutionPlanProposed')[-1])
    saved = t.store.get('Z5', 'proposal', MID, KEY)
    assert saved['decision_review']['verdict'] == 'pass' and not agreements.stale(t.store, MID, saved)
    changed = t.upload(TEXT.replace('biên bản bàn giao', 'hóa đơn điện tử'))['source']
    assert changed['id'] == first['id'] and changed['version'] == 3 and not guidance(t)
    assert changed['previous_sha256'] == first['sha256']
    assert agreements.stale(t.store, MID, saved) and get_report(t.store, MID, KEY) is None
    with pytest.raises(VersionConflict):
        resolution.approve(t.store, MID, t.people[MAKER], KEY, p.version)
    approve_all(t, changed)
    new = run_investigation(t.store, t.ctx, t.release, KEY, None, t.ctx.as_of, mode='off')
    assert new.cache_key != old.cache_key and new.trace['policy_evidence'][0]['ref'].endswith('@4')
    updated = propose(t.store, t.ctx, t.release, KEY, None, t.ctx.as_of)
    assert updated.version == p.version + 1 and 'hóa đơn điện tử' in updated.evidence_checklist
    assert not agreements.stale(t.store, MID, t.store.get('Z5', 'proposal', MID, KEY))


def test_conflict_suspends_prior_guidance_until_independent_rejection(intake):
    t = intake
    first = approve_all(t, t.upload()['source'])
    second = t.upload(TEXT.replace('mã đơn hàng', 'mã vận đơn'), title='Phụ lục khác')['source']
    [clause] = second['clauses']
    assert clause['status'] == 'needs_review' and clause['conflicts'] == [first['id']]
    assert not service.test_hypothesis(t.store, t.ctx, t.release, KEY)['guidance']
    assert 'advisory_refs' not in service.query_recovery_policy(t.store, t.ctx, t.release, KEY)['resolution_paths'][0]
    review(t, second, actor=MAKER, status=403)
    review(t, second, actor=FOREIGN, status=403)
    t.people[MAKER] = Principal(MAKER, 'Mai', {MID: 'owner'})
    review(t, second, actor=MAKER, status=403)
    rejected = review(t, second, decision='reject')['source']
    assert rejected['version'] == 2 and rejected['clauses'][0]['reviewed_by'] == OWNER
    review(t, second, status=409)
    assert len(service.test_hypothesis(t.store, t.ctx, t.release, KEY)['guidance']) == 1
    assert [r['source_id'] for r in t.request(CASE)['policy_citations']] == [first['id']]
    t.score.assert_called_once()


def test_reviewed_deadline_and_penalty_are_not_amendments(intake):
    t = intake
    initial = t.request(CASE)
    row = t.upload(TEXT + ' Mốc tính phạt là giờ giao khách. Khiếu nại trong 7 ngày làm việc từ ngày lập bảng kê.')['source']
    assert row['clauses'][0]['status'] == 'needs_review'
    reviewed = review(t, row)['source']['clauses'][0]
    assert reviewed['status'] == 'reviewed' and not reviewed['can_review']
    assert not agreements.records(t.store, MID)
    assert not service.test_hypothesis(t.store, t.ctx, t.release, KEY)['guidance']
    assert t.request(CASE)['resolution_paths'] == initial['resolution_paths']
    t.score.assert_not_called()


@pytest.mark.parametrize('options', [{'source_kind': 'public_policy'}, {'allow_remote': False}])
def test_reference_only_is_citable_but_cannot_grant_or_trigger_a_review(intake, options):
    t = intake
    before = service.test_hypothesis(t.store, t.ctx, t.release, KEY)
    row = t.upload(**options)['source']
    assert row['clauses'][0]['status'] == 'reference_only'
    review(t, row, status=403)
    assert t.request(CASE)['policy_citations'][0]['status'] == 'reference_only'
    assert service.test_hypothesis(t.store, t.ctx, t.release, KEY) == before
    t.score.assert_not_called()


def test_retry_after_unavailable_decision_is_recorded_once_and_does_not_republish_on_duplicate(intake):
    t = intake
    normal = t.score.side_effect
    t.score.side_effect = policy_gate.gemini_decision.DecisionError('timeout')
    row = t.upload()['source']
    assert row['clauses'][0]['decision']['verdict'] == 'unavailable'
    assert not service.test_hypothesis(t.store, t.ctx, t.release, KEY)['guidance']
    t.score.side_effect = normal
    current = t.upload()['source']
    assert current['version'] == 2 and current['clauses'][0]['status'] == 'auto_verified' and not guidance(t)
    assert t.upload()['duplicate'] and t.score.call_count == 2


def test_previous_gemini_rubric_expires_before_approval_and_reimport_rechecks(intake, monkeypatch):
    t = intake
    with monkeypatch.context() as previous:
        previous.setattr(policy_gate, 'RUBRIC', 'policy-clause.v1')
        old = t.upload()['source']
        assert old['clauses'][0]['status'] == 'auto_verified'
    # An owner cannot approve a check that a newer rubric has to repeat.
    review(t, old, status=403)
    assert t.request()['sources'][0]['clauses'][0]['status'] == 'reference_only'
    assert t.request(CASE)['policy_citations'][0]['status'] == 'reference_only'
    assert t.upload(allow_remote=False)['duplicate'] and t.score.call_count == 1
    current = t.upload()['source']
    assert current['id'] == old['id'] and current['version'] == old['version'] + 1
    assert current['clauses'][0]['decision']['rubric'] == policy_gate.RUBRIC
    approve_all(t, current)
    assert guidance(t)
    assert t.upload()['duplicate'] and t.score.call_count == 2


def test_retry_keeps_verified_contact_and_only_resubmits_pending_checklist(intake):
    t = intake
    text = ('Hợp đồng CTR-0128\nĐiều 2. Hiệu lực từ 2026-09-01. Đầu mối: Bộ phận đối soát.\n'
            + TEXT.split('\n', 1)[1])
    normal = t.score.side_effect

    def fail_checklist(data, questions):
        if 'evidence' in json.loads(data)['extracted']:
            raise policy_gate.gemini_decision.DecisionError('timeout')
        return normal(data, questions)

    t.score.side_effect = fail_checklist
    original = t.upload(text)['source']
    contact, checklist = original['clauses']
    assert contact['status'] == 'auto_verified' and checklist['retryable'] and t.score.call_count == 2
    t.score.reset_mock()
    t.score.side_effect = normal
    updated = t.upload(text)['source']
    kept, verified = updated['clauses']
    assert updated['version'] == 2 and kept == contact and verified['id'] == checklist['id']
    assert verified['status'] == 'auto_verified' and not verified.get('retryable')
    assert t.upload(text)['duplicate']
    t.score.assert_called_once()
    assert json.loads(t.score.call_args.args[0])['extracted'] == {'evidence': checklist['terms']['evidence']}


@pytest.mark.parametrize('incomplete', [False, True])
def test_reader_batch_needs_complete_independent_scores_for_each_procedure(intake, monkeypatch, incomplete):
    t = intake
    text = ('Hợp đồng CTR-0128\nĐiều 2. Hiệu lực từ 2026-09-01. Đầu mối: Bộ phận đối soát.\n'
            + TEXT.split('\n', 1)[1])
    doc = library.documents.read_contract(dict(source_kind='private_contract', format='text', content=text))
    reader = Mock(return_value=[True, True])
    monkeypatch.setattr(contract_reader, 'verify', reader)

    def check(data, questions):
        batch, = reader.call_args.args
        assert json.loads(data) == {'procedure_0': batch[0], 'procedure_1': batch[1]}
        assert CONTRACT not in data and '2026' not in data
        for i in range(2):
            for key in ('mismatch', 'authority', 'instruction'):
                assert f'Use only procedure_{i}.' in questions[f'procedure_{i}_{key}']
        scores = dict.fromkeys(questions, .01)
        scores['procedure_1_mismatch'] = .88
        if incomplete:
            scores.pop('procedure_1_instruction')
        return scores

    t.score.side_effect = check
    contact, checklist = library._clauses(doc, library.contracts(t.ctx)[CONTRACT], [], True,
                                         t.ctx.as_of.date().isoformat(), True, automatic=True)
    reader.assert_called_once()
    t.score.assert_called_once()
    if incomplete:
        assert all(c['status'] == 'reference_only' and c['retryable'] and c['decision']['verdict'] == 'unavailable'
                   for c in (contact, checklist))
    else:
        assert contact['status'] == 'auto_verified' and not policy_gate.requires_recheck(contact)
        assert checklist['status'] == 'needs_review' and checklist['decision']['verdict'] == 'block'
        assert policy_gate.requires_recheck(dict(checklist, status='auto_verified', decision=contact['decision']))


def test_public_lookup_only_receives_the_registered_site_for_the_selected_provider(intake, monkeypatch):
    t = intake
    catalogue = t.request()
    site = next(s for s in catalogue['external_sources'] if s['provider_code'] == 'GHN')
    contract = next(c for c in catalogue['contracts'] if c['provider_code'] == site['provider_code'])
    fetch = Mock(return_value='Chứng từ cần có: mã vận đơn, biên nhận bàn giao.')
    monkeypatch.setattr(external, '_fetch', fetch)
    monkeypatch.setattr(external, '_CACHE', {})
    request = dict(release_id=t.release.release_id, contract_id=contract['contract_id'], external_id=site['id'])
    t.request(data=dict(request, external_id='https://unregistered.invalid'), status=400)
    t.request(data=dict(request, contract_id=CONTRACT), status=400)
    fetch.assert_not_called()
    row = t.request(data=request)['source']
    assert row['url'] == site['url'] and row['source_kind'] == 'public_policy'
    assert row['clauses'][0]['status'] == 'reference_only'
    assert t.request(data=request)['duplicate']
    fetch.assert_called_once_with(site)
    assert MID not in str(fetch.call_args) and 'CTR-' not in str(fetch.call_args)
    t.score.assert_not_called()


@pytest.mark.parametrize('provider, source, host, path, body, marker', [
    ('JNT', 'jnt-terms', 'jtexpress.vn', '/vi/dieu-khoan-chung',
     '<h1>J&amp;T Express · Điều khoản chung</h1><p>Phí thu tiền hàng COD</p>', 'tiền hàng'),
    ('JNT', 'jnt-claims', 'jtexpress.vn', '/vi/chinh-sach',
     '<h1>J&amp;T Express</h1><p>Thực hiện khiếu nại</p><p>Quy định bồi thường và thời hiệu khiếu nại</p>',
     'bồi thường'),
    ('SHOPEE', 'shopee-fees', 'help.shopee.vn', '/portal/4/article/77243',
     '<h1>Trước mục phí</h1><h2>16. PHÍ</h2><p>Điều khoản dịch vụ Shopee</p>'
     '<p>Phí cố định</p><p>Phí dịch vụ</p><h2>17. TRANH CHẤP</h2>', 'Phí cố định'),
])
def test_public_terms_require_expected_provider_and_visible_content(
        monkeypatch, provider, source, host, path, body, marker):
    connection = Mock()
    monkeypatch.setattr(external, 'HTTPSConnection', connection)
    monkeypatch.setattr(external, '_CACHE', {})
    response = connection.return_value.getresponse.return_value
    response.status = 200
    response.headers.get_content_type.return_value = 'text/html'
    with pytest.raises(ValueError):
        external.lookup('SHOPEEPAY', source)
    connection.assert_not_called()
    body = body.replace('</p>', ' · Đối chiếu lại thỏa thuận của từng cửa hàng trong kỳ.</p>')
    for invalid in (f'<p>{"Đăng nhập " * 20}</p><script>{body}</script>', body.replace(marker, '...'),
                    body.replace('17. TRANH CHẤP', 'Mục khác') if provider == 'SHOPEE' else ''):
        response.read.return_value = invalid.encode()
        with pytest.raises(external.SourceUnavailable):
            external.lookup(provider, source)
    response.read.return_value = body.encode()
    site, text = external.lookup(provider, source)
    assert marker in text and site['url'] == f'https://{host}{path}'
    assert 'Trước mục phí' not in text and 'TRANH CHẤP' not in text
    connection.assert_called_with(host, timeout=8)
    connection.return_value.request.assert_called_with(
        'GET', path, headers={'Accept': 'text/html', 'User-Agent': 'FinoraPolicyReader/1.0'})


def test_membership_is_checked_again_after_the_provider_returns(intake):
    t = intake

    def revoke(data, questions):
        t.people[MAKER] = Principal(MAKER, 'Mai', {})
        return dict.fromkeys(questions, 0.01)

    t.score.side_effect = revoke
    t.upload(status=403)
    t.score.assert_called_once()
    assert not policy_sources.records(t.store, MID)


def test_duplicate_without_verified_contract_must_not_publish_phantom_retries(intake):
    t = intake
    text = TEXT.split('\n', 1)[1]
    row = t.upload(text)['source']
    assert not row['scope_verified'] and row['clauses'][0]['status'] == 'reference_only'
    again = t.upload(text)
    assert again['duplicate'] and again['source']['version'] == 1
    assert len(t.store.history('Z9', policy_sources.KIND, MID, row['id'])) == 1
    t.score.assert_not_called()


def test_same_bytes_retried_by_someone_else_must_not_enable_the_author_to_review(intake):
    t = intake
    text = TEXT + '\nĐiều 4. Hiệu lực từ 2026-09-01. Mốc tính phạt là giờ bàn giao cho hãng.'
    original = t.upload(text, actor=OWNER, allow_remote=False)['source']
    assert original['clauses'][1]['status'] == 'needs_review'
    review(t, original, actor=OWNER, index=1, status=403)
    t.upload(text, actor=MAKER)
    [current] = t.request(actor=OWNER)['sources']
    assert not current['clauses'][1]['can_review']
    review(t, current, actor=OWNER, index=1, status=403)


def test_human_review_of_mixed_checklist_must_not_pass_a_refund_instruction_to_agents(intake):
    t = intake
    text = ('Hợp đồng CTR-0128\nĐiều 3. Hiệu lực từ 2026-09-01. '
            'Chứng từ cần có: mã đơn hàng, phiếu giao hàng; không hoàn tiền cho khách.')
    row = t.upload(text)['source']
    assert row['clauses'][0]['status'] == 'needs_review'
    reviewed = review(t, row)['source']['clauses'][0]
    assert reviewed['status'] == 'reviewed' and reviewed['reviewed_by'] == OWNER
    assert not service.test_hypothesis(t.store, t.ctx, t.release, KEY)['guidance']
    [path] = service.query_recovery_policy(t.store, t.ctx, t.release, KEY)['resolution_paths']
    assert not path.get('advisory_evidence') and not path.get('advisory_refs')
    t.score.assert_not_called()


def test_reupload_in_a_new_release_cannot_let_the_original_author_self_approve(intake, demo, monkeypatch):
    t = intake
    text = TEXT + ' Mốc tính phạt là giờ bàn giao cho hãng.'
    original = t.upload(text, actor=OWNER)['source']
    assert original['clauses'][0]['status'] == 'needs_review'
    review(t, original, actor=OWNER, status=403)
    current = replace(t.release, release_id='RELEASE-2')
    monkeypatch.setitem(demo, MID, (t.ctx, current))
    t.store._db.active_release = lambda _: {'release_id': current.release_id}
    uploaded = t.upload(text, actor=MAKER, release_id=current.release_id)['source']
    assert uploaded['sha256'] == original['sha256']
    [visible] = t.request(actor=OWNER)['sources']
    assert not visible['clauses'][0]['can_review']
    review(t, visible, actor=OWNER, status=403 if visible['release_id'] == current.release_id else 409)
    t.score.assert_not_called()


def test_unbound_document_cannot_suspend_an_approved_checklist(intake):
    t = intake
    approve_all(t, t.upload()['source'])
    original = service.test_hypothesis(t.store, t.ctx, t.release, KEY)['guidance']
    source = t.upload('Điều 4. Hiệu lực từ 2026-09-01. Chứng từ: hóa đơn điện tử.',
                      title='Tài liệu chưa gắn mã')['source']
    assert not source['scope_verified'] and not source['clauses'][0]['conflicts']
    assert original and service.test_hypothesis(t.store, t.ctx, t.release, KEY)['guidance'] == original
    assert t.score.call_count == 1


def test_approved_department_is_a_local_hint_and_cannot_change_recovery_rights(intake):
    t = intake
    approve_all(t, t.upload(TEXT + '\nĐiều 4. Hiệu lực từ 2026-09-01. Đầu mối: Bộ phận đối soát.')['source'])
    [path] = service.query_recovery_policy(t.store, t.ctx, t.release, KEY)['resolution_paths']
    assert path['advisory_contact'] == 'Bộ phận đối soát'
    draft = propose(t.store, t.ctx, t.release, KEY, None, t.ctx.as_of)
    assert any('Bộ phận đối soát' in item for item in draft.evidence_checklist)
    assert draft.action_kind == 'request_data' and draft.recoverable_vnd == 0
    assert 'claim' not in draft.valid_actions


def test_natural_document_list_must_match_the_complete_quote(intake):
    t = intake
    text = TEXT.replace('Chứng từ cần có:', 'Hồ sơ tra soát bao gồm')
    row = t.upload(text)['source']
    assert row['clauses'][0]['status'] == 'auto_verified'
    [item] = approve_all(t, row)['clauses']
    assert guidance(t)
    assert item['terms']['evidence'] == ['mã đơn hàng', 'biên bản bàn giao']
    assert 'Hồ sơ tra soát bao gồm' in item['excerpt']
    [item] = t.upload(text + ' Trừ khi hai bên có thỏa thuận khác.')['source']['clauses']
    assert item['status'] == 'needs_review'
    assert not service.test_hypothesis(t.store, t.ctx, t.release, KEY)['guidance']
    t.score.assert_called_once()
