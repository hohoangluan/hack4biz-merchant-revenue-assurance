"""Private original round trips via the signed-cookie dispatcher, without a socket."""
from base64 import b64decode, b64encode
from datetime import date, datetime
from hashlib import sha256
from io import BytesIO
import json
import os
from threading import RLock
from types import SimpleNamespace as NS

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from backend.api import session
from backend.api.server import make_handler
from backend.governance import policy_sources as ledger
from backend.governance.identity import Principal
from backend.policy_agent import library, originals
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
    text = (f'{contract}. Effective from 2026-09-01. Evidence: order id. '
            f'Deadline {days} business days from settlement date.')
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

    return NS(root=root, actors=actors, upload=upload, request=request, store=store)


def _url(row):
    return f"{ROOT}/{row['id']}/original"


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
