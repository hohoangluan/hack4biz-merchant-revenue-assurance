"""Exercise real workbook and PDF bytes as well as private and public pasted terms."""
import base64
from io import BytesIO
from types import SimpleNamespace

import pytest

from backend.api.routes import HttpError
from backend.api.routes.policy import routes
from backend.governance import agreements
from backend.governance.identity import Principal
from backend.investigation.policy_agent import resolve_policy
from backend.policy_catalog.documents import extract
from backend.shared_state.zones import InMemoryZoneStore

MID, KEY = 'MCH-011', 'ORD-00655'
AUTHOR = Principal('maker', 'Kế toán', {MID: 'accountant'})
OWNER = Principal('owner', 'Chủ cửa hàng', {MID: 'owner'})
TEXT = ('Điều 4.2. Hiệu lực từ 01/09/2026. Ngày ký 02/09/2026. Mốc tính phạt là giờ bàn giao cho hãng. '
        'Khiếu nại trong 7 ngày làm việc kể từ ngày lập bảng kê. Chứng từ: Biên nhận bàn giao.')


def _file(kind):
    file = BytesIO()
    if kind == 'xlsx':
        from openpyxl import Workbook
        book = Workbook()
        book.active.title = 'Phụ lục'
        book.active.append(['Hợp đồng', 'Hiệu lực từ', 'Mốc tính phạt', 'Hạn phản hồi', 'Chứng từ'])
        book.active.append(['CTR-0128', '2026-09-01', 'Giờ bàn giao cho hãng',
                            '7 ngày làm việc kể từ ngày lập bảng kê', 'Biên nhận bàn giao'])
        book.save(file)
    else:
        from pypdf import PdfWriter
        from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
        writer = PdfWriter()
        writer.add_blank_page(800, 600)
        page = writer.add_blank_page(800, 600)
        font = DictionaryObject({NameObject('/Type'):NameObject('/Font'), NameObject('/Subtype'):NameObject('/Type1'),
                                 NameObject('/BaseFont'):NameObject('/Helvetica')})
        page[NameObject('/Resources')] = DictionaryObject({
            NameObject('/Font'):DictionaryObject({NameObject('/F1'):font})})
        stream = DecodedStreamObject()
        stream.set_data(b'BT /F1 10 Tf 10 500 Td (Article 4.2. Effective from 2026-09-01. '
                        b'Appeal within 7 business days from settlement date. Penalty basis: handover.) Tj ET')
        page[NameObject('/Contents')] = stream
        writer.write(file)
    return base64.b64encode(file.getvalue()).decode()


@pytest.mark.parametrize('kind,location', [('pdf','Trang 2 · Article 4.2'), ('xlsx','Phụ lục · dòng 2')])
def test_extract_private_files(kind, location):
    result = extract(dict(format=kind, content=_file(kind), source_kind='private_contract'))
    [candidate] = result['candidates']
    assert candidate['reference'] == location and len(result['sha256']) == 64
    fields = candidate['fields']
    assert fields['deadline_days'] == 7 and fields['deadline_event'] == 'settlement_date'
    assert fields['day_type'] == 'business' and fields['penalty_basis'] == 'handover'
    assert fields['effective_from'] == '2026-09-01'


def test_preview_is_not_authority_or_evidence_of_retroactivity(demo):
    ctx, release = demo[MID]
    store = InMemoryZoneStore()
    scope = (MID, KEY)
    get, _, submit, _, decide, preview = [r[-1] for r in routes(SimpleNamespace(
        binding=lambda mid: (ctx, release), workflow=SimpleNamespace(store=store, llm=None)))]
    data = dict(format='text', content=TEXT, source_kind='private_contract', release_id=release.release_id)
    public = preview(scope, {}, dict(data, source_kind='public_policy'), AUTHOR)
    assert not public['candidates'][0].get('origin')
    private = preview(scope, {}, data, AUTHOR)
    [candidate] = private['candidates']
    assert not agreements.records(store, MID) and candidate['reference'] == 'Dòng 1 · Điều 4.2'
    assert any('hồi tố' in w for w in candidate['warnings'])
    body = dict(release_id=release.release_id, contract_id='CTR-0128', document='Điều kiện giao hàng',
                reference=candidate['reference'], excerpt=TEXT, source_verified=True,
                origin=candidate['origin'], **candidate['fields'])
    with pytest.raises(HttpError):
        submit(scope, {}, body, AUTHOR)
    body['retroactive_reference'] = 'Điều 4.2'
    for override in ({'source_verified':False}, {'excerpt':'Hợp đồng khác'}, {'reference':'1'},
                     {'signed_on':None}, {'origin':dict(candidate['origin'], source_kind='public_policy')}):
        with pytest.raises(HttpError):
            submit(scope, {}, dict(body, **override), AUTHOR)
    assert not agreements.records(store, MID)
    row = submit(scope, {}, body, AUTHOR)['amendment']
    assert KEY in row['affected_cases'] and 'seal' not in row['origin']
    assert get(scope, {}, {}, AUTHOR)['resolution_paths'][0]['deadline'] is None
    decide((MID, row['agreement_id']), {}, dict(version=1, decision='approve'), OWNER)
    assert get(scope, {}, {}, AUTHOR)['resolution_paths'][0]['deadline'] == '2026-10-08'
    [approved] = agreements.records(store, MID)
    assert not resolve_policy(ctx, release, KEY, amendments=[
        dict(approved, source_kind='public_policy')])['resolution_paths'][0]['deadline']
    conflict = preview(scope, {}, dict(data, content=TEXT.replace('7 ngày', '5 ngày')), AUTHOR)
    assert any('Khác điều khoản' in s for s in conflict['candidates'][0]['warnings'])
    mismatch = preview(scope, {}, dict(data, content=TEXT + ' Hợp đồng CTR-9999.'), AUTHOR)
    assert 'origin' not in mismatch['candidates'][0]
    private_data = preview(scope, {}, dict(data, content=TEXT + ' Liên hệ: person@example.org.'), AUTHOR)
    assert not private_data['candidates'] and private_data['skipped'] == 1


FEES = ('Điều 5.2. Hiệu lực từ 01/01/2027. Phí COD 1,2%, miễn phí cho đơn trên 1.000.000đ. '
        'Chuyển tiền T+3 ngày làm việc. Phí hoàn nội tỉnh 12.000đ, liên tỉnh 25.000đ.')


def test_excel_percent_format_opt_in_for_contract_only():
    from openpyxl import Workbook
    from backend.data_integration.workbooks import read_sheets
    book = Workbook()
    book.active.title = 'COD'
    book.active.append(['Phí COD', 'Miễn phí', 'Kỳ chuyển tiền', 'Phí hoàn'])
    book.active.append([0.012, 'từ 1 triệu', 'T+3 ngày làm việc', 'theo khu vực'])
    book.active['A2'].number_format = '0.00%'
    file = BytesIO()
    book.save(file)
    assert read_sheets(file.getvalue())['COD'][1][0] == '0.012'
    content = base64.b64encode(file.getvalue()).decode()
    [candidate] = extract(dict(format='xlsx', content=content, source_kind='private_contract'))['candidates']
    assert candidate['reference'] == 'COD · dòng 2'
    assert candidate['financial_terms'] == dict(cod_fee_bps=120, waiver_vnd=1000000, waiver_operator='gte',
                                                payout_days=3, payout_day_type='business', return_fee_by_region=True)


@pytest.mark.parametrize('operator,expected', [('trên', 'gt'), ('>', 'gt'), ('từ', 'gte'), ('>=', 'gte'), ('≥', 'gte')])
def test_reference_threshold_boundary_and_non_deadline(operator, expected):
    [candidate] = extract(dict(format='text', source_kind='private_contract',
                               content=FEES.replace('trên', operator)))['candidates']
    assert candidate['reference'] == 'Dòng 1 · Điều 5.2'
    assert candidate['fields'] == {'effective_from': '2027-01-01'}
    assert candidate['financial_terms'] == {
        'cod_fee_bps': 120, 'waiver_vnd': 1000000, 'waiver_operator': expected, 'payout_days': 3,
        'payout_day_type': 'business', 'return_fee_vnd': {'nội tỉnh': 12000, 'liên tỉnh': 25000}}


def test_references_visible_to_both_roles_without_affecting_workflow_or_fees(demo):
    from backend.presentation.owner import _amendment_inbox
    ctx, release = demo[MID]
    store = InMemoryZoneStore()
    scope = (MID, KEY)
    get, _, submit, _, _, preview = [r[-1] for r in routes(SimpleNamespace(
        binding=lambda mid: (ctx, release), workflow=SimpleNamespace(store=store, llm=None)))]
    data = dict(format='text', content=FEES, source_kind='private_contract', release_id=release.release_id)
    before = get(scope, {}, {}, AUTHOR)
    [public] = preview(scope, {}, dict(data, source_kind='public_policy'), AUTHOR)['candidates']
    assert 'reference_origin' not in public
    [private] = preview(scope, {}, data, AUTHOR)['candidates']
    assert any('Chưa đến ngày hiệu lực' in warning for warning in private['warnings'])
    assert 'origin' not in private
    body = dict(release_id=release.release_id, reference_only=True, document='Phụ lục COD',
                reference=private['reference'], excerpt=private['excerpt'], source_verified=True,
                origin=private['reference_origin'])
    for override in ({'source_verified': False}, {'excerpt': FEES.replace('1,2%', '2%')},
                     {'origin': dict(body['origin'], financial_terms={'cod_fee_bps': 700})}):
        with pytest.raises(HttpError):
            submit(scope, {}, dict(body, **override), AUTHOR)
    assert not agreements.references(store, MID)
    submit(scope, {}, body, AUTHOR)
    assert not agreements.records(store, MID)
    after = get(scope, {}, {}, AUTHOR)
    assert before['resolution_paths'] == after['resolution_paths'] and before['claims'] == after['claims']
    [source] = after['references']
    assert source['financial_terms']['payout_days'] == 3 and not source['can_decide']
    [owner] = _amendment_inbox([({'id': MID, 'name': 'Shop'}, ctx, release)], OWNER, store)
    assert owner['reference_only'] and owner['excerpt'] == FEES and not owner['can_decide']
    [other] = preview(scope, {}, dict(data, content=FEES.replace('trên', '>=')), AUTHOR)['candidates']
    assert any('khác nguồn' in w for w in other['warnings'])
    submit(scope, {}, dict(body, origin=other['reference_origin'], excerpt=other['excerpt']), AUTHOR)
    assert all(row['conflicts'] for row in agreements.references(store, MID))
    [earlier] = preview(scope, {}, dict(data, content=FEES.replace(
        '01/01/2027', '01/01/2026 đến hết 31/12/2026')), AUTHOR)['candidates']
    assert not any('khác nguồn' in w for w in earlier['warnings'])
    assert not agreements.records(store, MID)
