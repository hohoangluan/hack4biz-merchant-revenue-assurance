"""Private original round trips via the signed-cookie dispatcher, without a socket."""
from base64 import b64decode, b64encode
from datetime import date, datetime
from hashlib import sha256
from io import BytesIO
import json
import os
from threading import RLock
from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from backend.api import session
from backend.api.server import make_handler
from backend.governance import policy_gate, policy_sources as ledger
from backend.governance.identity import Principal
from backend.policy_intake import contract_reader, library, originals
from backend.shared_state.zones import InMemoryZoneStore


MID, OTHER, CONTRACT = 'MCH-011', 'MCH-018', 'CTR-0128'
MAKER, OWNER, OTHER_USER = 'ACC-MAI', 'ACC-LEHA', 'ACC-KHOA'
ROOT = f'/api/merchants/{MID}/policy/sources'


def _pdf(*, size=0, days=7, contract=CONTRACT):
    writer = PdfWriter()
    page = writer.add_blank_page(600, 800)
    font = DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'),
                             NameObject('/BaseFont'): NameObject('/Helvetica')})
    page[NameObject('/Resources')] = DictionaryObject({
        NameObject('/Font'): DictionaryObject({NameObject('/F1'): font})})
    layer = DecodedStreamObject()
    text = f'{contract}. Effective from 2026-09-01. Evidence: order id.'
    if days is not None:
        text += f' Deadline {days} business days from settlement date.'
    layer.set_data(f'BT /F1 10 Tf 12 760 Td ({text}) Tj ET'.encode())
    page[NameObject('/Contents')] = writer._add_object(layer)
    if size:
        padding = DecodedStreamObject()
        writer._add_object(padding)
        padding.set_data(b' ' * (size - 800))
        sample = BytesIO()
        writer.write(sample)
        padding.set_data(b' ' * (size - 800 + size - sample.tell()))
    stream = BytesIO()
    writer.write(stream)
    assert not size or stream.tell() == size
    return stream.getvalue()


@pytest.fixture
def api(monkeypatch, tmp_path):
    root = tmp_path / 'private'
    monkeypatch.setenv('FINORA_CONTRACTS_DIR', str(root))
    monkeypatch.setenv('FINORA_DB_PATH', str(tmp_path / 'demo.sqlite'))
    monkeypatch.delenv('FINORA_ALLOW_PRINCIPAL_HEADER', raising=False)
    monkeypatch.setattr(library, 'available', lambda: False)
    actors = {MAKER: Principal(MAKER, 'Accountant', {MID: 'accountant'}),
              OWNER: Principal(OWNER, 'Owner', {MID: 'owner', OTHER: 'owner'}),
              OTHER_USER: Principal(OTHER_USER, 'Other', {OTHER: 'accountant'})}
    store = InMemoryZoneStore()

    def binding(mid):
        contract = NS(merchant_id=mid, contract_id=CONTRACT, provider_code='GHN', method_code='COD',
                      effective_from=date(2026, 1, 1), effective_to=None, effective_on=lambda _: True)
        policy = NS(merchant_id=mid, contracts=[contract])
        return (NS(merchant_id=mid, policy=policy, as_of=datetime(2026, 12, 2)),
                NS(merchant_id=mid, release_id='R1', may_activate=True))

    server = NS(binding=binding, principal=actors.__getitem__, _lock=RLock(),
                db=store._db, workflow=NS(store=store, llm=None))
    handler = make_handler(server, quiet=True)
    cookies = {actor: session.cookie(actor).split(';')[0] for actor in actors}

    def request(path=ROOT, body=None, actor=MAKER, expected=200):
        req = handler.__new__(handler)
        req.path, req.command = path, 'GET' if body is None else 'POST'
        data = b'' if body is None else json.dumps(body).encode()
        req.headers = {'Content-Type': 'application/json', 'Content-Length': str(len(data)),
                       'Cookie': cookies.get(actor, '')}
        req.rfile, req.wfile = BytesIO(data), BytesIO()
        req.connection = Mock(spec=['settimeout'])  # 401 drains an unread request body.
        headers, status = {}, []
        req.send_response = status.append
        req.send_header = headers.__setitem__
        req.end_headers = lambda: None
        req._dispatch(req.command)
        raw = req.wfile.getvalue()
        assert headers['Cache-Control'] == 'no-store'
        assert int(headers['Content-Length']) == len(raw)
        assert status == [expected]
        result = json.loads(raw)
        if expected != 200:
            assert set(result) == {'error'} and str(root) not in str(result)
        return result

    def upload(raw, *, expected=200, **changes):
        body = dict(release_id='R1', contract_id=CONTRACT, title='Nguồn hợp đồng',
                    format='pdf', source_kind='private_contract', allow_remote=False,
                    content=b64encode(raw).decode())
        return request(body={**body, **changes}, expected=expected)

    return NS(root=root, actors=actors, upload=upload, request=request, store=store, server=server)


def _url(row):
    return f"{ROOT}/{row['id']}/original"


@pytest.fixture
def pdf_checks(monkeypatch):
    monkeypatch.setenv('FINORA_POLICY_PROCEDURE_CHECKS', '1')
    monkeypatch.setattr(contract_reader, 'available', lambda: True)
    monkeypatch.setattr(library, 'available', lambda: True)
    monkeypatch.setattr(policy_gate, 'ai_mode', lambda: 'live')
    monkeypatch.setattr(policy_gate, 'mode', lambda: 'enforce')
    reader = Mock(return_value=[True])
    score = Mock(side_effect=lambda data, questions: dict.fromkeys(questions, .01))
    monkeypatch.setattr(contract_reader, 'verify', reader)
    monkeypatch.setattr(policy_gate.gemini_decision, 'score_checks', score)
    body = dict(release_id='R1', filename='contract.pdf', content=b64encode(_pdf(days=None)).decode())
    return body, reader, score


def test_automatic_reader_match_requires_independent_procedure_gate(api, pdf_checks):
    body, reader, score = pdf_checks
    score.side_effect = policy_gate.gemini_decision.DecisionError('timeout')
    source = api.request(body=body)['source']
    [clause] = source['clauses']
    assert clause['reader'] == dict(model='cx/gpt-6.1-terra', source='terra',
                                    rubric='contract-procedure.v1', result='matched')
    assert clause['status'] == 'reference_only' and clause['retryable']
    assert clause['decision']['verdict'] == 'unavailable'
    assert api.request(_url(source), actor=OWNER)['content'] == body['content']
    scope = dict(contract_id=CONTRACT, transaction_date='2026-12-01', codes=['GENERAL'])
    assert not ledger.guidance([source], scope)
    score.side_effect = lambda data, questions: dict.fromkeys(questions, .01)
    checked = api.request(body=body)['source']
    assert checked['id'] == source['id'] and checked['version'] == source['version'] + 1
    [clause] = checked['clauses']
    assert clause['status'] == 'auto_verified' and not clause.get('retryable')
    assert clause['decision']['gate_name'] == 'Contract Procedure Quality Gate'
    assert clause['decision']['source'] == 'gemini' and clause['decision']['verdict'] == 'pass'
    assert not ledger.guidance([checked], scope)
    assert api.request(body=body)['duplicate']
    assert score.call_count == reader.call_count == 2
    assert json.loads(score.call_args.args[0]) == reader.call_args.args[0][0] == {
        'citation': ['evidence: order id'], 'extracted': {'evidence': ['order id']}}
    legacy = dict(clause, decision=dict(source='terra', model=contract_reader.MODEL,
                                        rubric='contract-procedure.v1', verdict='pass', checks=[]))
    assert not ledger.guidance([dict(checked, clauses=[legacy])], scope)
    current = library._current_status(legacy)
    assert current['status'] == 'reference_only' and current['decision']['verdict'] == 'not_run'
    assert current['reader']['result'] == 'matched'
    decision = dict(release_id='R1', version=checked['version'], clause_id=clause['id'], decision='approve')
    review = f"{ROOT}/{checked['id']}/review"
    api.request(review, decision, actor=OWNER, expected=400)
    seen = dict(decision, compared=True, sha256=checked['sha256'])
    api.request(review, seen, expected=403)
    approved = api.request(review, seen, actor=OWNER)['source']
    assert ledger.guidance([approved], scope)[0]['evidence'] == ['order id']
    forged = dict(approved, clauses=[{**approved['clauses'][0], 'reviewed_by': None}])
    assert not ledger.guidance([forged], scope)


@pytest.mark.parametrize('stage', ['reader_error', 'reader_mismatch', 'gate_disabled', 'gate_block'])
def test_pdf_never_approves_a_partial_or_failed_verification(api, pdf_checks, monkeypatch, stage):
    body, reader, score = pdf_checks
    if stage == 'reader_error':
        reader.return_value = None
    if stage == 'reader_mismatch':
        reader.return_value = [False]
    if stage == 'gate_disabled':
        monkeypatch.setattr(library, 'available', lambda: False)
    score.side_effect = lambda data, questions: dict.fromkeys(questions, .96)
    [clause] = api.request(body=body)['source']['clauses']
    assert clause['status'] in ('needs_review', 'reference_only')
    assert clause['decision']['verdict'] == ('block' if stage == 'gate_block' else 'not_run')
    if stage == 'gate_disabled':
        assert api.request(body=body)['duplicate']
    assert score.call_count == int(stage == 'gate_block')
    reader.assert_called_once()


@pytest.mark.parametrize('reason', ['feature_off', 'ocr', 'denied', 'scope'])
def test_pdf_requires_native_verified_scope_and_granted_permission_for_both_checks(api, pdf_checks,
                                                                                  monkeypatch, reason):
    body, reader, score = pdf_checks
    if reason == 'feature_off':
        monkeypatch.setenv('FINORA_POLICY_PROCEDURE_CHECKS', '0')
    if reason == 'ocr':
        read = library.documents.read_contract

        def recognize(doc):
            parsed = read(doc)
            parsed['pages'][0].update(method='ocr', confidence=.99)
            return parsed

        monkeypatch.setattr(library.documents, 'read_contract', recognize)
    if reason == 'scope':
        body['content'] = b64encode(_pdf(days=None, contract='GHN')).decode()
    if reason == 'denied':
        response = api.upload(b64decode(body['content']), allow_remote=False)
    else:
        response = api.request(body=body)
    assert all(c['status'] != 'auto_verified' for c in response['source']['clauses'])
    reader.assert_not_called()
    score.assert_not_called()


def test_draft_and_confirm(api):
    row = api.upload(_pdf())['source']
    url = f"{ROOT}/{row['id']}"
    before = api.request(url + '/transcript')
    original = before['pages'][0]['text']
    values = [original.replace('7 business', '17 business')]
    body = dict(release_id='R1', version=1, sha256=row['sha256'], draft_version=0, contract_id=CONTRACT,
                regions=[values], reason='Kiểm tra ngày trên bản gốc')
    for changes in [dict(sha256='a' * 64), dict(version=2), dict(release_id='R2')]:
        api.request(url + '/draft', dict(body, **changes), expected=409)
    api.request(url + '/draft', dict(body, regions=[[]]), expected=400)
    api.request(url + '/draft', body, actor=OTHER_USER, expected=403)
    api.request(url + '/draft', body, actor=OWNER, expected=403)
    assert api.request(url + '/draft', body)['draft_version'] == 1
    loaded = api.request(url + '/transcript')
    assert loaded['draft']['regions'] == [values] and loaded['draft']['actor'] == MAKER
    assert loaded['draft']['version'] == 1 and loaded['draft']['reason'] == body['reason']
    assert loaded['pages'] == before['pages'] and loaded['history'] == before['history']
    owner = api.request(url + '/transcript', actor=OWNER)
    assert 'draft' not in owner and owner['pages'] == before['pages']
    assert values[0] not in str(api.request())
    # A stale tab cannot overwrite another draft or bypass it through a submission.
    api.request(url + '/draft', body, expected=409)
    submit = dict(body, compared=True, checked={'1.1': values[0]})
    api.request(url + '/corrections', submit, expected=409)
    submit['draft_version'] = 1
    api.request(url + '/corrections', dict(submit, checked={'1.1': original}), expected=400)
    saved = api.request(url + '/corrections', submit)['source']
    assert saved['version'] == 2 and saved['confirmed_fields'] == ['1.1']
    assert api.request(url + '/transcript')['draft'] is None
    assert api.request(url + '/versions/1', actor=OWNER)['pages'][0]['text'] == original
    assert api.request(url + '/versions/2', actor=OWNER)['pages'][0]['text'] == values[0]
    api.request(url + '/draft', dict(body, draft_version=1), expected=409)
    review = dict(release_id='R1', version=2, sha256=row['sha256'], compared=True,
                  decision='approve_document', note='', checked={'1.1': original})
    api.request(url + '/review', review, actor=OWNER, expected=400)
    # A newer work in progress blocks signing the previous version, even with the correct value.
    api.request(url + '/draft', dict(body, version=2, regions=[[original]]))
    review['checked'] = {'1.1': values[0]}
    api.request(url + '/review', review, actor=OWNER, expected=409)
    api.request(url + '/review', dict(release_id='R1', version=2, decision='return_document',
                note='Cần chỉnh lại', compared=False, sha256=row['sha256']), actor=OWNER, expected=409)
    revised = dict(submit, version=2, regions=[[original]], checked={'1.1': original})
    api.request(url + '/corrections', revised)
    api.request(url + '/review', review, actor=OWNER, expected=409)
    api.request(url + '/review', dict(review, version=3), actor=OWNER, expected=400)
    approved = api.request(url + '/review', dict(review, version=3, checked={'1.1': original}), actor=OWNER)
    assert approved['source']['reviewed_fields'] == ['1.1']
    assert approved['source']['checked_by'] == OWNER


def test_draft_revoked_session(api):
    row = api.upload(_pdf())['source']
    url = f"{ROOT}/{row['id']}"
    payload = dict(release_id='R1', version=1, sha256=row['sha256'], draft_version=0, contract_id=CONTRACT,
                   regions=[['CTR-0128. Phí COD 2%.']])
    api.request(url + '/draft', payload)
    api.actors[MAKER] = Principal(MAKER, 'Accountant', {})
    api.request(url + '/transcript', expected=403)
    api.request(url + '/versions/1', expected=403)
    api.request(url + '/draft', dict(payload, draft_version=1), expected=403)
    api.request(url + '/corrections', dict(payload, draft_version=1, compared=True,
                checked={'1.1': payload['regions'][0][0]}), expected=403)
    assert ledger.records(api.store, MID)[0]['version'] == 1


def test_owner_warning(api):
    assert api.request()['can_submit_own_upload']
    assert not api.request(actor=OWNER)['can_submit_own_upload']
    row = api.request(body=dict(release_id='R1', filename='scan.pdf',
                               content=b64encode(_pdf()).decode()), actor=OWNER)['source']
    assert row['id'] in api.request()['without_reviewer']
    assert not api.request(actor=OWNER)['sources'][0]['independent_reviewer']
    api.actors[OTHER_USER] = Principal(OTHER_USER, 'Second owner', {MID: 'owner'})
    assert api.request(actor=OWNER)['can_submit_own_upload']
    assert api.request()['without_reviewer'] == []
    assert api.request(actor=OTHER_USER)['sources'][0]['independent_reviewer']
    api.actors[OTHER_USER] = Principal(OTHER_USER, 'Second owner', {OTHER: 'owner'})
    assert api.request()['without_reviewer'] == [row['id']]


@pytest.mark.parametrize('method, marker', [('ocr', ''), ('native', ''), ('ocr', 'MCH-018'), ('ocr', 'Shopee')])
def test_ocr_rebind(api, monkeypatch, method, marker):
    from backend.policy_intake import second_reader
    # The original says CTR-0128. The simulated first pass misreads the last digit.
    ctx, release = api.server.binding(MID)
    original_contract = vars(ctx.policy.contracts[0])
    ctx.policy.contracts.extend([
        NS(**dict(original_contract, contract_id='CTR-0123')),
        NS(**dict(original_contract, contract_id='CTR-0125', provider_code='GHTK')),
        NS(**dict(original_contract, contract_id='CTR-0199', merchant_id=OTHER)),
    ])
    api.server.binding = lambda mid: (ctx, release)
    monkeypatch.setenv('FINORA_POLICY_PROCEDURE_CHECKS', '0')
    monkeypatch.setattr(second_reader, 'available', lambda: True)
    corrected = 'CTR-0128. Phí thu hộ COD 1,25%.'
    machine = f'CTR-0123. {marker} Phí thu hộ COD 1,25%.'
    monkeypatch.setattr(second_reader, 'read', lambda raw, number, regions: [corrected])
    raw = _pdf()
    source = library.documents.read_contract

    def recognize(doc):
        result = source(doc)
        result['pages'][0].update(method=method, confidence=.97, text=machine,
                                  layout=[[0, len(machine), [.1, .1, .8, .2]]])
        return result

    monkeypatch.setattr(library.documents, 'read_contract', recognize)
    upload = dict(release_id='R1', filename='scan.pdf', content=b64encode(raw).decode())
    row = api.request(body=upload)['source']
    url = f"{ROOT}/{row['id']}"
    body = dict(release_id='R1', version=1, sha256=row['sha256'], contract_id=CONTRACT,
                compared=True, regions=[[corrected]], checked={'1.1': corrected},
                reason='Đối chiếu số cuối trên ảnh gốc là 8.')
    if method == 'native' or marker:
        # A reason and rewritten text cannot override native IDs, another store or another provider.
        api.request(url + '/corrections', body, expected=400)
        assert ledger.records(api.store, MID)[0]['version'] == 1
        return
    assert row['contract_id'] == 'CTR-0123'
    observed = api.request(url + '/transcript')['pages'][0]['regions'][0]
    assert observed['comparison'] == 'disagree' and observed['critical'] and observed['second'] == corrected
    for key, expected in [('CTR-0125', 400), ('CTR-0199', 403)]:
        altered = corrected.replace(CONTRACT, key)
        api.request(url + '/corrections', dict(body, contract_id=key, regions=[[altered]],
                    checked={'1.1': altered}), expected=expected)
    for why in ['', '   ', 'OCR', 'x' * 301]:
        api.request(url + '/corrections', dict(body, reason=why), expected=400)
    for invalid in ['Phí thu hộ COD 1,25%.', 'MCH-018 ' + corrected, 'Shopee ' + corrected]:
        api.request(url + '/corrections', dict(body, regions=[[invalid]], checked={'1.1': invalid}), expected=400)
    api.request(url + '/corrections', dict(body, checked={'1.1': machine}), expected=400)
    saved = api.request(url + '/corrections', body)['source']
    assert saved['contract_id'] == CONTRACT and not saved['scope_verified']
    assert saved['binding_change'] == dict(previous='CTR-0123', corrected=CONTRACT, actor=MAKER,
                                          reason=body['reason'], recognized=['CTR-0123'])
    assert api.request(_url(saved), actor=OWNER)['content'] == upload['content']
    page = api.request(url + '/transcript', actor=OWNER)['pages'][0]
    assert page['machine'] == machine and page['text'] == corrected
    assert page['regions'][0]['comparison'] == 'disagree' and page['regions'][0]['critical']
    assert api.request(url + '/versions/1', actor=OWNER)['pages'][0]['text'] == machine
    assert api.request(body=upload)['source']['contract_id'] == CONTRACT
    assert len(api.request()['sources']) == 1


def test_full_transcription_reparses_fees_preserves_machine_and_signer_separation(api):
    raw = _pdf()
    row = api.upload(raw)['source']
    url = f"{ROOT}/{row['id']}"
    api.request(url+'/review',dict(release_id='R1',version=1,decision='approve',compared=True,
                sha256=row['sha256'],clause_id=row['clauses'][0]['id']),actor=OWNER,expected=403)
    before=api.request(url+'/transcript')
    assert '7 business days' in before['pages'][0]['text']
    api.request(url+'/transcript',actor=OTHER_USER,expected=403)
    payload = dict(release_id='R1', version=1, sha256=row['sha256'],
                   texts=['CTR-0128. Hiệu lực từ 2026-09-01. Phí thu hộ COD là 1,25%. Phí hoàn hàng mỗi lượt là 15.000 đồng.'],
                   contract_id=CONTRACT, compared=True)
    correct = url+'/corrections'
    api.request(correct,dict(payload, compared=False),expected=400)
    api.request(correct,dict(payload, texts=[]),expected=400)
    api.request(correct,dict(payload, texts=['']),expected=400)
    api.request(correct,dict(payload, sha256='a'*64),expected=409)
    api.request(correct,dict(payload, contract_id='CTR-0999'),expected=403)
    api.request(correct,dict(payload, texts=['MCH-018. Phí 1%.']),expected=400)
    for text in ['Phí 1%.', 'CTR-012B. Phí 1%.', 'CTR-0128. CTR-012B. Phí 1%.', 'CTR-0128.\nPhí 1%.']:
        api.request(correct,dict(payload, texts=[text], checked={'1.1':text}),expected=400)
    api.request(correct,payload,actor=OTHER_USER,expected=403)
    api.request(correct,payload,actor=OWNER,expected=403)
    api.request(correct,payload,expected=400)
    payload['checked']={'1.1':payload['texts'][0]}
    updated = api.request(correct,payload)['source']
    assert updated['version']==2 and not updated['clauses'][0]['can_review']
    edited = updated['clauses'][0]
    assert api.request(url+'/transcript')['pages'][0]['machine']==before['pages'][0]['text']
    assert api.request(url+'/transcript')['pages'][0]['regions'][0]['box']==before['pages'][0]['regions'][0]['box']
    assert edited['terms']==dict(effective_from='2026-09-01')
    assert edited['financial_terms']==dict(cod_fee_bps=125,return_flat_vnd=15000)
    assert edited['status']=='needs_review' and not edited['period_verified']
    api.request(correct,payload,expected=409)
    review = dict(release_id='R1', version=2, clause_id=edited['id'], decision='approve')
    api.request(url+'/review',review,actor=OWNER,expected=403)
    confirmed = dict(release_id='R1',version=2,decision='approve_document',note='',compared=True,sha256=row['sha256'])
    api.request(url+'/review',dict(confirmed,compared=False),actor=OWNER,expected=400)
    api.request(url+'/review',confirmed,actor=MAKER,expected=403)
    api.request(url+'/review',confirmed,actor=OWNER,expected=400)
    confirmed['checked']=payload['checked']
    returned = api.request(url+'/review',dict(confirmed,decision='return_document',note='Kiểm tra phí.'),actor=OWNER)['source']
    assert returned['transcription_status']=='returned' and returned['authors']==[MAKER]
    api.request(url+'/review',dict(confirmed,version=3),actor=OWNER,expected=409)
    api.request(correct,dict(payload,version=3))
    approved = api.request(url+'/review',dict(confirmed,version=4),actor=OWNER)['source']
    assert approved['clauses'][0]['status']=='reviewed'
    assert not ledger.guidance([approved],dict(contract_id=CONTRACT,codes=[edited['code']],transaction_date='2026-09-03'))
    assert b64decode(api.request(_url(row))['content'])==raw
    assert api.upload(raw)['source']['version']==5
    assert len(api.store.history('Z9', ledger.KIND, MID, row['id']))==5
    ctx, release = api.server.binding(MID)
    release.release_id='R2'
    api.server.binding=lambda mid:(ctx,release)
    renewed=api.request(body=dict(release_id='R2',filename='new.pdf',content=b64encode(raw).decode()))['source']
    assert renewed['version']==6 and renewed['transcription_status']=='returned'
    assert 'checked_by' not in renewed and 'reviewed_by' not in renewed['clauses'][0]
    assert api.request(url+'/transcript')['pages'][0]['text']==payload['texts'][0]
    api.request(url+'/review',dict(confirmed,version=6,release_id='R2'),actor=OWNER,expected=409)


def test_repeat_cell_values_have_distinct_immutable_coordinates(api,monkeypatch):
    from backend.policy_intake import transcription
    raw = _pdf()
    original=library.documents.read_contract
    line='CTR-0128\nPhí dịch vụ\n4.000     4.000\n'
    first=line.index('4.000')
    last=line.rindex('4.000')
    boxes=[[.1,.1,.3,.2],[.1,.3,.3,.4],[.1,.5,.3,.6],[.6,.5,.8,.6]]
    def table(doc):
        data=original(doc)
        data['pages'][0].update(text=line,layout=[
            [0,8,boxes[0]],[9,first-1,boxes[1]],[first,first+5,boxes[2]],[last,last+5,boxes[3]]])
        return data
    monkeypatch.setattr(library.documents,'read_contract',table)
    src=api.request(body=dict(release_id='R1',filename='scan.pdf',content=b64encode(raw).decode()))['source']
    url=f"{ROOT}/{src['id']}"
    get=lambda:api.request(url+'/transcript')['pages'][0]
    assert [r['box'] for r in get()['regions']]==boxes
    merged = 'CTR-0128. Phí dịch vụ 4.000'
    api.request(url+'/corrections',dict(release_id='R1',version=1,sha256=src['sha256'],texts=[merged],
                contract_id=CONTRACT,compared=True,checked={'1.1':merged}),expected=400)
    values=['CTR-0128','Phí dịch vụ bổ sung','4.000','14.000']
    patch=dict(release_id='R1',version=1,sha256=src['sha256'],regions=[values],
               contract_id=CONTRACT,compared=True)
    for bad in ([],values[:-1],values+[''],[*values[:-1],dict(box=boxes[2])],
                [*values[:-1],''],[*values[:-1],'4.000\n14.000']):
        api.request(url+'/corrections',dict(patch,regions=[bad]),expected=400)
    api.request(url+'/corrections',patch,expected=400)
    patch['checked']={f'1.{n}':v for n,v in enumerate(values,1)}
    api.request(url+'/corrections',patch)
    revised=get()
    assert revised['text']=='CTR-0128\nPhí dịch vụ bổ sung\n4.000     14.000\n'
    assert revised['machine']==line
    assert [r['box'] for r in revised['regions']]==boxes
    assert revised['regions'][-1]['original']=='4.000'
    assert 'original' not in revised['regions'][-2]
    api.request(url+'/corrections',patch,expected=409)
    values[2]='3.000'
    api.request(url+'/corrections',dict(patch,version=2),expected=400)
    patch['checked']['1.3']='3.000'
    api.request(url+'/corrections',dict(patch,version=2))
    assert [r['text'] for r in get()['regions']]==values
    assert get()['regions'][-1]['original']=='4.000'
    assert transcription.suggestion('HỢP ĐÒNG 15.000 đ')=='HỢP ĐỒNG 15.000 đ'


@pytest.mark.parametrize('footer', ['', 'Trang 2'])
def test_unreadable_page(api, monkeypatch, footer):
    from backend.policy_intake import document_review
    source = library.documents.read_contract

    def mixed(doc):
        result = source(doc)
        result['pages'].append(dict(page=2, text=footer, method='native' if footer else 'ocr',
            confidence=None, incomplete=bool(footer), layout=[[0, len(footer), [.1,.9,.2,.94]]] if footer else []))
        return result

    monkeypatch.setattr(library.documents, 'read_contract', mixed)
    row = api.request(body=dict(release_id='R1', filename='scan.pdf', content=b64encode(_pdf()).decode()))['source']
    url = f"{ROOT}/{row['id']}"
    pages = api.request(url + '/transcript')['pages']
    page = pages[1]
    assert page['requires_transcription'] and page['incomplete'] == bool(footer)
    assert page['regions'][0]['box'] is None and page['regions'][0]['critical']
    first = pages[0]['text']
    base = dict(release_id='R1', version=1, sha256=row['sha256'], compared=True, contract_id=CONTRACT)
    for invalid in ['', footer, ' ' + footer + ' ']:
        checked = {'1.1': first, '2.1': invalid}
        api.request(url + '/corrections', dict(base, regions=[[first], [invalid]], checked=checked), expected=400)
        api.request(url + '/corrections', dict(base, texts=[first, invalid], checked=checked), expected=400)
    with pytest.raises(ValueError):
        document_review.verify(pages, {'1.1': first, '2.1': footer})
    manual = 'Hiệu lực từ 2026-09-01.\nPhí thu hộ COD 1%.'
    checked = {'1.1': first, '2.1': manual}
    api.request(url + '/corrections', dict(base, regions=[[first], [manual]], checked=checked))
    page = api.request(url + '/transcript', actor=OWNER)['pages'][1]
    assert page['machine'] == footer and page['text'] == manual
    assert page['requires_transcription'] and len(page['regions']) == 1
    review = dict(release_id='R1', version=2, sha256=row['sha256'], decision='approve_document',
                  compared=True, note='', checked={'1.1': first, '2.1': footer})
    api.request(url + '/review', review, actor=OWNER, expected=400)
    api.request(url + '/review', dict(review, checked=checked), actor=OWNER)


def test_legacy_second_read(api, monkeypatch):
    from backend.policy_intake import second_reader
    raw = _pdf()
    source = library.documents.read_contract
    calls = []

    def recognize(doc):
        result = source(doc)
        result['pages'][0].update(method='ocr', confidence=.98, text='CTR-0128. Phí COD 2%.',
                                  layout=[[0, len('CTR-0128. Phí COD 2%.'), [.1,.1,.6,.2]]])
        return result

    def reread(pdf, page, regions):
        calls.append(page)
        assert pdf == raw and regions[0]['box'] == [.1,.1,.6,.2]
        return ['CTR-0128. Phí COD 3%.']

    monkeypatch.setattr(library.documents, 'read_contract', recognize)
    monkeypatch.setattr(second_reader, 'available', lambda: False)
    row = api.upload(raw)['source']
    url = f"{ROOT}/{row['id']}"
    before = ledger.records(api.store, MID)[0]
    monkeypatch.setattr(second_reader, 'available', lambda: True)
    monkeypatch.setattr(second_reader, 'read', reread)
    region = api.request(url + '/transcript')['pages'][0]['regions'][0]
    assert region['comparison'] == 'disagree' and '3%' in region['second'] and '2%' in region['text']
    assert region['critical'] and ledger.records(api.store, MID)[0] == before
    assert 'second' not in originals.read_text(MID, before, before['machine_text'])[0]
    api.request(url + '/draft', dict(release_id='R1', sha256=row['sha256'], version=1, draft_version=0,
                regions=[[region['text']]], contract_id=CONTRACT))
    assert calls == [1]


@pytest.fixture
def cloudflare_scan(api, monkeypatch):
    from backend.policy_intake import cloudflare_ocr, second_reader
    image = pytest.importorskip('PIL.Image')
    raw = _pdf()
    first, second = 'CTR-0128', 'Phí COD 2%.'
    text = first + '\n' + second + '\nChưa định vị'
    layout = [[0, len(first), [.05, .02, .25, .12]],
              [len(first)+1, len(first)+1+len(second), [.2, .25, .7, .6]]]

    def recognize(pdf):
        return [dict(page=1, method='ocr', confidence=.98, text=text, layout=layout)], []

    # Pixels outside region 1.2 must never reach the remote transcriber.
    page = image.new('RGB', (400, 200), 'red')
    page.paste('blue', (80, 50, 280, 120))
    stream = BytesIO()
    page.save(stream, 'PNG')
    preview = Mock(return_value=b64encode(stream.getvalue()).decode())
    transcribe = Mock(return_value='Phí COD 3%.')
    monkeypatch.setattr(library.documents, 'read_pdf', recognize)
    monkeypatch.setattr(second_reader, 'available', lambda: False)
    monkeypatch.setattr('backend.api.routes.policy_sources.preview', preview)
    monkeypatch.setattr(cloudflare_ocr, 'available', lambda: True)
    monkeypatch.setattr(cloudflare_ocr, 'transcribe', transcribe)
    row = api.upload(raw)['source']
    return NS(url=f"{ROOT}/{row['id']}/compare", raw=raw, preview=preview, transcribe=transcribe,
              body=dict(release_id='R1', sha256=row['sha256'], version=1, region='1.2'))


def test_cloudflare_only_transcribes_server_crop_and_never_commits(api, cloudflare_scan):
    image = pytest.importorskip('PIL.Image')
    scan = cloudflare_scan
    before = ledger.records(api.store, MID)
    result = api.request(scan.url, scan.body)
    assert result == dict(region='1.2', sha256=sha256(scan.raw).hexdigest(),
                          second_read=dict(status='disagree', text='Phí COD 3%.'))
    scan.preview.assert_called_once_with(scan.raw, 1)
    scan.transcribe.assert_called_once()
    (jpeg,), options = scan.transcribe.call_args
    assert options == dict(timeout=15, max_tokens=512)
    with image.open(BytesIO(jpeg)) as crop:
        assert crop.format == 'JPEG' and crop.size == (200, 70)
        red, green, blue = crop.getextrema()
        assert red[1] < 5 and green[1] < 5 and blue[0] > 250
    scan.transcribe.return_value = 'Phí COD 2%.'
    assert api.request(scan.url, scan.body, actor=OWNER)['second_read']['status'] == 'match'
    scan.transcribe.return_value = 'Liên hệ private@example.invalid'
    assert api.request(scan.url, scan.body)['second_read'] == dict(status='unavailable')
    assert ledger.records(api.store, MID) == before


def test_cloudflare_rejects_untrusted_region_or_session_before_render(api, cloudflare_scan, monkeypatch):
    scan = cloudflare_scan
    for actor, expected in [(None, 401), (OTHER_USER, 403)]:
        api.request(scan.url, scan.body, actor=actor, expected=expected)
    for change in [dict(version=2), dict(sha256='a'*64), dict(release_id='R2')]:
        api.request(scan.url, dict(scan.body, **change), expected=409)
    for region in [None, 1, '0.1', '1.0', '1.02', '1.2\n', '1.3', '1.4', '2.1']:
        api.request(scan.url, dict(scan.body, region=region), expected=400)
    for change in [dict(box=[0, 0, 1, 1]), dict(image='other'), dict(text='other'),
                   dict(version=True), dict(version='1')]:
        api.request(scan.url, dict(scan.body, **change), expected=400)
    for key in ('version', 'sha256', 'release_id'):
        api.request(scan.url, {k: v for k, v in scan.body.items() if k != key}, expected=400)
    for role, explicit in [('manager', True), ('accountant', False)]:
        api.actors[OWNER] = Principal(OWNER, 'Revoked', {MID: role}, explicit=explicit)
        api.request(scan.url, scan.body, actor=OWNER, expected=403)
    monkeypatch.setattr('backend.policy_intake.cloudflare_ocr.available', lambda: False)
    api.request(scan.url, scan.body, expected=503)
    scan.preview.assert_not_called()
    scan.transcribe.assert_not_called()


@pytest.mark.parametrize('stage', ['preview', 'transcribe'])
def test_cloudflare_rechecks_access_around_external_call(api, cloudflare_scan, stage):
    scan = cloudflare_scan
    worker = getattr(scan, stage)

    def revoke(*args, **kwargs):
        api.actors[MAKER] = Principal(MAKER, 'Revoked', {MID: 'manager'})
        return worker.return_value

    worker.side_effect = revoke
    api.request(scan.url, scan.body, expected=403)
    assert scan.transcribe.call_count == int(stage == 'transcribe')


def test_cloudflare_discards_read_after_replacement(api, cloudflare_scan):
    scan = cloudflare_scan

    def replace(*args, **kwargs):
        assert api.upload(_pdf(days=9))['source']['sha256'] != scan.body['sha256']
        return 'Phí COD 3%.'

    scan.transcribe.side_effect = replace
    api.request(scan.url, scan.body, expected=409)
    scan.transcribe.assert_called_once()


def test_cloudflare_rejects_native_pdf(api, monkeypatch):
    monkeypatch.setattr('backend.policy_intake.cloudflare_ocr.available', lambda: True)
    transcribe = Mock(side_effect=AssertionError('native pages must stay local'))
    monkeypatch.setattr('backend.policy_intake.cloudflare_ocr.transcribe', transcribe)
    row = api.upload(_pdf())['source']
    body = dict(region='1.1', release_id='R1', sha256=row['sha256'], version=1)
    api.request(f"{ROOT}/{row['id']}/compare", body, expected=400)
    transcribe.assert_not_called()


def test_page_scoped_read_and_correction_on_unmatched_pdf(api, monkeypatch):
    monkeypatch.setattr('backend.api.routes.policy_sources.preview',lambda raw,n:'image')
    body=dict(release_id='R1',filename='scan.pdf',content=b64encode(_pdf(contract='Agreement')).decode())
    src=api.request(body=body)['source']
    url=f"{ROOT}/{src['id']}"
    assert api.request(url+'/pages/1')['sha256']==src['sha256']
    api.request(url+'/pages/1',actor=OTHER_USER,expected=403)
    payload=dict(release_id='R1',version=1,sha256=src['sha256'],
                 texts=['CTR-0128. Phí COD 1%.'],contract_id=CONTRACT,compared=True)
    payload['checked']={'1.1':payload['texts'][0]}
    row=api.request(url+'/corrections',payload)['source']
    assert not row['scope_verified'] and row['contract_id']==CONTRACT
    assert api.request(_url(row))['content']==body['content']
    assert api.request(body=body)['duplicate'] and len(api.request()['sources'])==1
    bad = api.request(body=dict(body,content=b64encode(_pdf(contract='MCH-018')).decode()))['source']
    api.request(f"{ROOT}/{bad['id']}/corrections", dict(payload,sha256=bad['sha256']),expected=400)


def test_optional_vision_only_receives_region_and_cannot_change_the_terms(monkeypatch):
    from backend.policy_intake import vision
    image=pytest.importorskip('PIL.Image')
    out=BytesIO()
    image.new('RGB',(600,800)).save(out,'JPEG')
    content=b64encode(out.getvalue()).decode()
    clause=dict(method='ocr',region=[.1,.2,.9,.4],excerpt='Phí COD 1%.')
    monkeypatch.delenv('FINORA_OCR_GEMMA',raising=False)
    assert vision.compare(content,clause) is None

    def read(agent,messages,tools,**options):
        crop=b64decode(messages[0]['content'][1]['image_url']['url'].split(',')[1])
        assert image.open(BytesIO(crop)).size==(480,160)
        return dict(content=json.dumps(dict(text='Phí COD 2%.')))

    monkeypatch.setattr(vision,'_client',lambda:NS(complete=read))
    assert vision.compare(content,clause)['status']=='disagree'
    assert clause['excerpt']=='Phí COD 1%.'
    monkeypatch.setattr(vision,'_client',lambda:NS(complete=lambda *a,**kw: {}))
    assert vision.compare(content,clause)==dict(status='unavailable')


def test_max_size_pdf_authenticated_read_and_revocation(api):
    raw = _pdf(size=2_000_000)
    row = api.upload(raw)['source']
    assert row['original_available'] and row['sha256'] == sha256(raw).hexdigest()
    assert api.request()['sources'] == [row]
    assert 'content' not in row and 'original_available' not in ledger.records(api.store, MID)[0]
    result = api.request(_url(row), actor=OWNER)
    assert set(result) == {'filename', 'content', 'sha256'}
    assert result['filename'].endswith('.pdf') and result['sha256'] == row['sha256']
    assert b64decode(result['content'], validate=True) == raw
    api.request(_url(row), actor=None, expected=401)
    api.request(_url(row), actor=OTHER_USER, expected=403)
    api.request(_url(row).replace(MID, OTHER), actor=OTHER_USER, expected=404)
    assert api.request(ROOT.replace(MID, OTHER), actor=OTHER_USER)['sources'] == []
    for roles, explicit in [({MID: 'manager'}, True), ({MID: 'accountant'}, False), ({}, True)]:
        api.actors[MAKER] = Principal(MAKER, 'Accountant', roles, explicit=explicit)
        api.request(_url(row), expected=403)
        api.request(expected=403)


@pytest.mark.parametrize('contract', [CONTRACT, None])
def test_pdf_only_flow_keeps_unmatched_originals_private(api, contract):
    raw = _pdf(contract=contract or 'Agreement')
    body = dict(release_id='R1', filename='../../unknown.pdf', content=b64encode(raw).decode())
    row = api.request(body=body)['source']
    assert row['contract_id'] == contract and row['original_available']
    assert api.request()['sources'][0]['original_available']
    assert api.request(_url(row))['content'] == body['content']
    assert api.request(body=body)['duplicate']
    api.request(_url(row), actor=OTHER_USER, expected=403)


def test_missing_blob_duplicate_recovery_and_integrity(api):
    raw = _pdf()
    row = api.upload(raw)['source']
    path, = api.root.rglob('*.pdf')
    path.unlink()
    api.request(_url(row), expected=404)
    assert not api.request()['sources'][0]['original_available']
    restored = api.upload(raw)
    assert restored['duplicate'] and restored['source'] == row
    assert path.read_bytes() == raw
    path.write_bytes(_pdf(days=8))
    assert not api.request()['sources'][0]['original_available']
    api.request(_url(row), expected=409)
    assert api.upload(raw)['duplicate'] and path.read_bytes() == raw
    assert len(api.store.history('Z9', ledger.KIND, MID, row['id'])) == 1
    next_row = api.upload(_pdf(days=9))['source']
    assert next_row['id'] == row['id'] and next_row['sha256'] != row['sha256']
    assert api.request(_url(row))['sha256'] == next_row['sha256']
    api.request(_url(row) + '?sha256=' + row['sha256'], expected=400)
    api.request(ROOT + '/..%2Fother/original', expected=404)


def test_no_public_or_invalid_pdf_is_archived(api):
    row = api.upload(_pdf(), source_kind='public_policy')['source']
    assert not row['original_available']
    api.request(_url(row), expected=404)
    api.upload(b'%PDF-invalid', expected=400)
    api.upload(_pdf(size=2_000_001), expected=400)
    assert not api.root.exists()


def test_revocation_while_reading_prevents_any_write(api, monkeypatch):
    prepare = library.prepare

    def revoke(*args):
        prepared = prepare(*args)
        api.actors[MAKER] = Principal(MAKER, 'Accountant', {})
        return prepared

    monkeypatch.setattr(library, 'prepare', revoke)
    api.upload(_pdf(), expected=403)
    assert not api.root.exists() and not ledger.records(api.store, MID)


def test_atomic_write_failure_blocks_publication_and_cleans_temporary(api, monkeypatch):
    def abort(*args):
        raise OSError('unavailable')

    monkeypatch.setattr(originals.os, 'replace', abort)
    api.upload(_pdf(), expected=503)
    assert not ledger.records(api.store, MID)
    assert not any(path.is_file() for path in api.root.rglob('*'))


def test_storage_separates_db_merchant_and_unmatched_contracts(api, monkeypatch):
    raw = _pdf()
    body = dict(release_id='R1', filename='../../untrusted.pdf', content=b64encode(raw).decode())
    row = dict(merchant_id=MID, contract_id=None, format='pdf', source_kind='private_contract',
               sha256=sha256(raw).hexdigest())
    originals.save(MID, row, body)
    assert originals.download(MID, row)['content'] == body['content']
    assert not originals.available(MID, dict(row, contract_id=CONTRACT))
    assert not originals.available(OTHER, dict(row, merchant_id=OTHER))
    assert not originals.available(OTHER, row)
    assert not originals.available(MID, dict(row, sha256='../untrusted'))
    assert not originals.available(MID, dict(row, source_kind='public_policy'))
    monkeypatch.setenv('FINORA_DB_PATH', 'another.sqlite')
    assert not originals.available(MID, row)
    monkeypatch.setenv('FINORA_CONTRACTS_DIR', str(originals._WEB / 'unsafe'))
    with pytest.raises(originals.IntegrityError):
        originals.save(MID, row, body)


def test_link_to_another_file_is_never_read_or_replaced(api, tmp_path):
    raw = _pdf()
    row = api.upload(raw)['source']
    path, = api.root.rglob('*.pdf')
    target = tmp_path / 'different.pdf'
    target.write_bytes(raw)
    path.unlink()
    os.link(target, path)
    api.request(_url(row), expected=409)
    api.upload(raw, expected=503)
    assert target.read_bytes() == raw
    path.unlink()
    try:
        path.symlink_to(target)
    except OSError:
        return  # Windows without symlink privileges still exercised the hard-link rejection.
    api.request(_url(row), expected=409)
    api.upload(raw, expected=503)
    assert target.read_bytes() == raw
