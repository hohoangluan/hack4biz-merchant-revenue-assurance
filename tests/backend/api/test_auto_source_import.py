"""Automatic file supplements use the current cut and a separate, one-file preview."""
from base64 import b64encode
from datetime import datetime
from io import BytesIO
import json
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
from openpyxl import Workbook

from backend.api.routes.source_import import routes
from backend.cli import DEFAULT_AS_OF
from backend.data_integration.merchant_files import SOURCES
from backend.governance.identity import Principal
from test_case_flow import call
from test_refund_receipts import baseline, stack, MID  # noqa: F401


API = f'/api/merchants/{MID}/source-import/'
EXAMPLES = Path(__file__).resolve().parents[3] / 'docs/examples/merchant-import'
HEADER = 'Mã dòng sao kê;Mã cửa hàng;Ngày hạch toán;Số tiền;Mã tham chiếu'
ROW = 'A-11;MCH-011;02/12/2026;60.000;REF-11'
SAMPLE = HEADER + '\n' + ROW


def item(data):
    raw = data.encode() if isinstance(data, str) else data
    return dict(data=b64encode(raw).decode('ascii'))


@pytest.fixture
def inspect():
    ctx = NS(merchant_id=MID, as_of=datetime.fromisoformat(DEFAULT_AS_OF), snapshot=NS(snapshot_digest='sha'))
    ctx.as_of_date = ctx.as_of.date()
    release = NS(merchant_id=MID, release_id='R1', may_activate=True)
    api = NS(binding=lambda mid: (ctx, release),
             db=NS(active_release=lambda mid: dict(release_id='R1', snapshot_digest='sha')))
    handler = routes(api)[1][-1]
    actor = Principal('ACC-MAI', 'Accountant', {MID: 'accountant'})
    return lambda data: handler((MID, 'inspect'), {}, dict(auto=True, file=item(data)), actor)


@pytest.mark.parametrize('source', SOURCES)
@pytest.mark.parametrize('fmt', ['csv', 'xlsx'])
def test_all_supported_formats_without_filenames_or_saved_mappings(inspect, source, fmt):
    data = (EXAMPLES / fmt / f'{source}.{fmt}').read_bytes()
    result = inspect(data)
    assert set(result) == {'merchant_id', 'source', 'name', 'mapping', 'sheet', 'count', 'release_id', 'cutoff'}
    assert result['source'] == source and result['name'] == SOURCES[source]
    assert result['sheet'] == (source if fmt == 'xlsx' else None)
    assert result['merchant_id'] == MID and result['count'] > 0
    assert result['release_id'] == 'R1' and result['cutoff'] == DEFAULT_AS_OF[:10]


@pytest.mark.parametrize('order', ['Mã đơn hàng', 'Mã đơn', 'Order ID', '  ORDER_id ', 'Ma_don HANG', 'Order No.'])
def test_normalized_synonyms(inspect, order):
    text = f'Store_CODE;{order};NGAY_cap_nhat;Phải thu còn lại\n{MID};ORD-123;02/12/2026;20.000'
    result = inspect(text)
    assert result['source'] == 'ar_subledger'
    assert result['mapping'] == dict(merchant_id=0, order_id=1, updated_at=2, open_ar_vnd=3)


def test_credit_debit_and_private_extra_column(inspect):
    text = ('BANK_TRANSACTION_ID;Mã điểm bán;Ngày vào sổ;Credit;Tiền ra;Nội bộ\n'
            f'X;{MID};02/12/2026;;20.000;PRIVATE-TEXT')
    result = inspect(text)
    assert result['source'] == 'bank_statement'
    assert result['mapping'] == dict(statement_line_id=0, merchant_id=1, booking_date=2, credit_vnd=3, debit_vnd=4)
    assert 'PRIVATE-TEXT' not in str(result) and 'Nội bộ' not in str(result)
    assert 'Ghi nợ' in inspect(text.replace('Tiền ra', 'X'))['errors'][0]['message']


def test_excel_cover_sheet_multiple_exports_and_formulas(inspect):
    book = Workbook()
    book.active.append(['Hướng dẫn'])
    sheet = book.create_sheet('Dữ liệu')
    for line in SAMPLE.splitlines():
        sheet.append(line.split(';'))

    def run():
        stream = BytesIO()
        book.save(stream)
        return inspect(stream.getvalue())

    assert run()['sheet'] == 'Dữ liệu'
    book.copy_worksheet(sheet)
    assert 'nhiều trang tính' in run()['errors'][0]['message']
    sheet['D2'] = '=1+1'
    assert 'công thức' in run()['errors'][0]['message']


@pytest.mark.parametrize('text, detail', [
    (SAMPLE.replace('Mã cửa hàng', 'X'), 'Mã cửa hàng'),
    (SAMPLE.replace(MID, 'MCH-018'), 'khác cửa hàng'),
    (SAMPLE.replace('02/12/2026', '03/12/2026'), 'ngày chốt'),
    (HEADER, 'tiêu đề'),
    (SAMPLE.replace('Số tiền', 'Unknown SECRET'), 'Số tiền'),
    (SAMPLE.replace('Số tiền', 'Số tiền;Amount').replace('60.000', '60.000;60.000'), 'Số tiền'),
    (SAMPLE.replace('Mã tham chiếu', 'Mã tham chiếu;Reference'), 'Mã tham chiếu'),
    (HEADER + ';Mã đơn;Cập nhật lúc\n' + ROW + ';ORD-1;02/12/2026', 'nhiều loại'),
])
def test_safe_and_specific_errors(inspect, text, detail):
    result = inspect(text)
    assert not result['can_apply'] and detail in result['errors'][0]['message']
    assert 'SECRET' not in str(result) and 'REF-11' not in str(result)


def test_auto_add_requires_its_own_actor_file_release_and_preview(stack):
    head = stack.client.active_release(MID)
    text = HEADER + ';Trường nội bộ\n' + ROW + ';PRIVATE-TEXT'
    base = dict(file=item(text), auto=True)
    assert call(stack.url, API + 'inspect', base, actor=None)[0] == 401
    info = call(stack.url, API + 'inspect', base)[1]
    preview = dict(base, release_id=info['release_id'])
    status, result = call(stack.url, API + 'preview', preview)
    assert status == 200 and result['can_apply'] and result['summary'][0]['counts'] == {'add': 1}
    command = dict(preview, preview_id=result['preview_id'])
    manual_file = dict(base['file'], **{k: info[k] for k in ('source', 'mapping', 'sheet')})
    manual = dict(files=[manual_file], cutoff=info['cutoff'], release_id=info['release_id'])
    manual_token = call(stack.url, API + 'preview', manual)[1]['preview_id']
    assert call(stack.url, API + 'apply', dict(manual, confirm=True, preview_id=result['preview_id']))[0] == 409
    for patch in [dict(preview_id=manual_token), dict(release_id='old'), dict(preview_id='bad'),
                  dict(file=item(text.replace('60.000', '61.000')))]:
        assert call(stack.url, API + 'apply', {**command, **patch})[0] == 409
    assert call(stack.url, API + 'apply', command, actor='ACC-LEHA')[0] == 409
    for patch in [dict(confirm=True), dict(complete=True), dict(file=dict(base['file'], correction=True)),
                  dict(files=[manual_file]), dict(file=dict(base['file'], bind_shop=True)), dict(cutoff='2026-12-03')]:
        assert call(stack.url, API + 'apply', {**command, **patch})[1]['errors']
    assert stack.client.active_release(MID) == head
    before = stack.api.binding(MID)[0].snapshot.coverage['bank_statement']
    status, done = call(stack.url, API + 'apply', command)
    assert status == 200 and done['applied']
    receipt, = stack.client.list_artifacts(MID, 'Z1', 'source_bundle')
    assert json.loads(receipt['payload']['bundle'])['files'][0]['data'] == base['file']['data']
    assert 'PRIVATE-TEXT' not in str([info, result, done])
    after = stack.api.binding(MID)[0].snapshot.coverage['bank_statement']
    assert after.usable_window == before.usable_window and after.attested_complete == before.attested_complete
    assert call(stack.url, API + 'apply', command)[0] == 409
    current = dict(preview, release_id=done['release_id'])
    assert call(stack.url, API + 'preview', current)[1]['duplicate']
    replacement = dict(current, file=item(SAMPLE.replace('60.000', '61.000')))
    rejected = call(stack.url, API + 'preview', replacement)[1]
    assert rejected['errors'] and not rejected['can_apply'] and 'preview_id' not in rejected
    mixed = dict(current, file=item(SAMPLE + '\n' + ROW.replace('A-11', 'A-12').replace('REF-11', 'REF-12')))
    checked = call(stack.url, API + 'preview', mixed)[1]
    assert checked['can_apply'] and checked['summary'][0]['counts'] == {'duplicate': 1, 'add': 1}
    assert stack.client.active_release(MID)['release_id'] == done['release_id']
