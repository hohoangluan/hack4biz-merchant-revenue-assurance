import base64
from io import BytesIO
import json
from urllib.parse import urlencode
from zipfile import ZipFile

from openpyxl import load_workbook

from test_case_flow import call, confirm
from test_refund_receipts import MID, ORDER, baseline, refund_check, stack  # noqa: F401
from backend.presentation.export_files import render_export


def _case(stack, key=ORDER):
    path = f'/api/merchants/{MID}/cases/{key}'
    status, case = call(stack.url, path + '/workspace')
    assert status == 200, case
    return path, dict(release_id=stack.api.binding(MID)[1].release_id, version=(case['proposal'] or {}).get('version', 0),
                      status=case['status'], signatures=len(case['approvals']))


def test_export_access_scope_version_and_archive(stack):
    path, args = _case(stack)
    url = path + '/export?' + urlencode(dict(args, format='zip'))
    assert call(stack.url, url, actor=None)[0] == 401
    assert call(stack.url, url.replace(MID, 'MCH-018'))[0] == 403
    assert call(stack.url, url.replace(ORDER, 'ORD-00047'))[0] == 404
    assert call(stack.url, url + '&order_id=ORD-00700')[0] == 400
    assert call(stack.url, url.replace('version=0', 'version=1'))[0] == 409
    assert call(stack.url, url.replace(args['release_id'], 'old'))[0] == 409
    status, result = call(stack.url, url)
    assert status == 200, result
    with ZipFile(BytesIO(base64.b64decode(result['content']))) as bundle:
        assert not bundle.testzip()
        assert set(bundle.namelist()) == {'dossier.html','dossier.xlsx','orders.json','message.txt','history.json','evidence.json'}
        html = bundle.read('dossier.html').decode()
        assert 'BẢN NHÁP' in html and 'ORD-00700' not in html
        assert 'TXN-000363' in html and '931.000' in html and 'merchant_provider_contracts.csv' in html
        assert 'BẢN NHÁP' in bundle.read('message.txt').decode()
        rows = json.loads(bundle.read('evidence.json'))
        assert any(r['Mã nguồn'] == 'payments:PAY-000369' for r in rows)
        assert all(s not in html for s in ('buyer_name', 'buyer_phone', 'bank_account', 'buyer_email', 'raw_payload'))
        book = load_workbook(BytesIO(bundle.read('dossier.xlsx')))
        assert book['Đơn liên quan']['B6'].value == ORDER
        assert book['Đối chiếu']['F6'].value == 931000
        assert not any(cell.data_type in ('e','f') for sheet in book for row in sheet for cell in row)
        assert len(book['Chứng từ']['B']) == len(rows) + 5


def test_export_group_includes_every_linked_order_and_no_unrelated_orders(stack):
    key = 'BOOKS-STALE_FEE_SCHEDULE'
    path, args = _case(stack, key)
    data = call(stack.url, path + '/workspace')[1]
    ids = {row['order_id'] for row in data['orders']}
    assert len(ids) > 1
    status, result = call(stack.url, path + '/export?' + urlencode(dict(args, format='xlsx')))
    assert status == 200, result
    book = load_workbook(BytesIO(base64.b64decode(result['content'])))
    assert {cell.value for cell in book['Đơn liên quan']['B'][5:]} == ids
    assert ORDER not in ids


def test_signed_export_rechecks_both_signatures_and_preserves_approved_template(stack, monkeypatch):
    monkeypatch.setenv('FINORA_DECISION2_MODE','off')
    path, args = _case(stack)
    proposal = call(stack.url, path + '/propose', {})[1]['proposal']
    approve = f"/api/merchants/{MID}/proposals/{proposal['proposal_id']}/approve"
    confirm(stack.url, path)
    _, draft = _case(stack)
    stale = path + '/export?' + urlencode(dict(draft, format='print'))
    assert call(stack.url, approve, dict(version=draft['version'], refund_verification=refund_check(args['release_id'])))[0] == 200
    assert call(stack.url, stale)[0] == 409
    _, first = _case(stack)
    assert 'BẢN NHÁP' in call(stack.url, path + '/export?' + urlencode(dict(first, format='print')))[1]['html']
    assert call(stack.url, approve, dict(version=draft['version']), 'ACC-LEHA')[0] == 200
    _, approved = _case(stack)
    status, result = call(stack.url, path + '/export?' + urlencode(dict(approved, format='print')))
    assert status == 200, result
    assert all(text in result['html'] for text in ('ĐÃ DUYỆT','ACC-MAI','ACC-LEHA','VERIFY-363','TXN-000363'))
    assert call(stack.url, path + '/workspace')[1]['handoff'] is None


def test_untrusted_template_is_plain_text_in_excel_and_html():
    message = '=1+1<script>alert(1)</script>'
    rows = [('Hồ sơ', ['Tên', 'Giá trị'], [32, 75], [('Trạng thái bản xuất', 'BẢN NHÁP'), ('Vấn đề', message)])]
    result = render_export('x', rows, 'xlsx')
    cell = load_workbook(BytesIO(base64.b64decode(result['content'])))['Hồ sơ']['C7']
    assert cell.value == message and cell.data_type == 's'
    assert '<script>' not in render_export('x', rows, 'print')['html']


def test_partner_archive_signed_evidence_only(stack, monkeypatch):
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'off')
    key = 'ORD-00655'
    path, _ = _case(stack, key)
    plan = call(stack.url, path + '/propose', {})[1]['proposal']
    _, draft = _case(stack, key)
    assert call(stack.url, path + '/export?' + urlencode(dict(draft, format='partner')))[0] == 409
    sign = f"/api/merchants/{MID}/proposals/{plan['proposal_id']}/approve"
    assert call(stack.url, sign, dict(version=plan['version'], note='Chỉ dùng nội bộ'))[0] == 200
    _, approved = _case(stack, key)
    url = path + '/export?' + urlencode(dict(approved, format='partner'))
    status, result = call(stack.url, url)
    assert status == 200, result
    with ZipFile(BytesIO(base64.b64decode(result['content']))) as bundle:
        assert set(bundle.namelist()) == {'dossier.html', 'message.txt', 'evidence.json', 'dossier.xlsx'}
        book = load_workbook(BytesIO(bundle.read('dossier.xlsx')))
        assert book.sheetnames == ['Hồ sơ', 'Chứng từ']
        message = bundle.read('message.txt').decode()
        assert all(term in message for term in ('STL-00513-006', 'bàn giao', 'TXN-000647', '29/09/2026'))
        assert 'Số tiền yêu cầu thanh toán · 0' in message and '15.000' in message
        assert 'TXN-000647' in bundle.read('evidence.json').decode()
        texts = [bundle.read(name).decode() for name in bundle.namelist() if not name.endswith('xlsx')]
        texts.append(str([cell.value for sheet in book for row in sheet for cell in row]))
        assert all(word not in text for text in texts for word in (
            'ACC-MAI', 'Chỉ dùng nội bộ', 'buyer_name', 'bank_account', 'ar_subledger', 'Lịch sử'))
    assert call(stack.url, path + '/workspace')[1]['handoff'] is None
