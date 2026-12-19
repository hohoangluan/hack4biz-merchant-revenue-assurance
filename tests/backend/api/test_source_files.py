"""The merchant table archive is searchable, private and never a financial publication."""
from base64 import b64encode
from io import BytesIO
from types import SimpleNamespace as NS
from urllib.parse import urlencode

import pytest
from openpyxl import Workbook

from backend.api.routes import HttpError, source_files
from backend.governance.identity import Principal
from backend.shared_state.zones import InMemoryZoneStore
from test_case_flow import call
from test_refund_receipts import baseline, stack, MID  # noqa: F401


OTHER = 'MCH-018'
ROOT = f'/api/merchants/{MID}/source-import/files'
CUSTOM = 'Màu đơn;Warehouse zone;Tên cột riêng\nĐỏ;A-07;Kho Tây\nXanh;B-02;Kho Nam'


def upload(data=CUSTOM, name='Theo dõi kho.csv'):
    raw = data.encode('utf-8-sig') if isinstance(data, str) else data
    return dict(filename=name, file=dict(data=b64encode(raw).decode()))


def workbook(rows):
    book = Workbook()
    book.active.title = 'Kho Việt Nam'
    for row in rows:
        book.active.append(row)
    stream = BytesIO()
    book.save(stream)
    return upload(stream.getvalue(), 'Kế hoạch kho.xlsx')


def test_real_archive_preserves_custom_columns_search_and_release(stack):
    head = stack.client.active_release(MID)
    before = stack.client.list_outbox(MID, 'DataSnapshotReady')
    headers = ['Mã giao dịch', 'Store_ID', 'Ngày hạch toán', 'Amount', 'Kho nội bộ', 'Sales team']
    rows = [[f'B-{i}', MID, '02/12/2026', str(1000 + i), 'Đà Nẵng' if i % 2 == 0 else 'Hà Nội',
             f'West-{i:03d}'] for i in range(45)]
    body = workbook([headers, *rows])
    assert call(stack.url, ROOT, body, actor=None)[0] == 401
    status, saved = call(stack.url, ROOT, body)
    assert status == 200 and not saved['duplicate']
    record = saved['file']
    assert record['headers'] == headers and record['count'] == 45 and record['sheet'] == 'Kho Việt Nam'
    assert record['extra'] == [4, 5] and record['source'] == 'bank_statement'
    assert 'West-000' not in str(saved)
    path = ROOT + '/' + record['id']
    duplicate = call(stack.url, ROOT, dict(body, filename='Renamed.xlsx'))[1]
    assert duplicate['duplicate'] and duplicate['file'] == record
    assert call(stack.url, ROOT, actor='ACC-LEHA')[1]['files'] == [record]
    assert call(stack.url, path, actor=None)[0] == 401
    all_rows = []
    for page in (1, 2, 3):
        answer = call(stack.url, f'{path}?page={page}')[1]
        assert (answer['count'], answer['page'], answer['pages']) == (45, page, 3)
        assert len(answer['rows']) <= 20
        all_rows.extend(answer['rows'])
    assert all_rows == rows
    filtered = call(stack.url, path + '?' + urlencode({'q': 'đÀ NẴNG', 'page': 2}))[1]
    assert filtered['count'] == 23 and filtered['pages'] == 2 and filtered['rows'] == rows[::2][20:]
    assert call(stack.url, path + '?q=WEST-032')[1]['rows'] == [rows[32]]
    assert call(stack.url, path + '?q=not-found')[1]['rows'] == []
    for query in ('page=invalid', 'q=' + 'x' * 161, 'other=1'):
        assert call(stack.url, path + '?' + query)[0] == 400
    events = stack.client.list_audit(MID, record['id'])
    assert len(events) == 1 and events[0]['actor'] == 'ACC-MAI' and events[0]['action'] == 'table_archived'
    assert 'West-000' not in str(events) and 'Kho nội bộ' not in str(events)
    assert head == stack.client.active_release(MID)
    assert before == stack.client.list_outbox(MID, 'DataSnapshotReady')
    assert not stack.client.list_artifacts(MID, 'Z1', 'source_bundle')


def test_filing_incomplete_unknown_or_invalid_data_never_updates_finance(stack):
    head = stack.client.active_release(MID)
    for text in [CUSTOM, 'Mã cửa hàng;Mã đơn hàng;Đội giao\nMCH-011;ORDER-LOCAL;Miền Bắc',
                 'Mã cửa hàng;Mã dòng sao kê;Ngày hạch toán;Số tiền\nMCH-011;S-1;02/12/2026;Sai định dạng']:
        body = upload(text)
        status, result = call(stack.url, ROOT, body)
        assert status == 200 and result['file']['issue'] and result['file']['source'] is None
        record = result['file']
        assert record['extra'] == list(range(len(record['headers'])))
        archive = call(stack.url, ROOT + '/' + record['id'])[1]
        assert archive['rows'] == [row.split(';') for row in text.splitlines()[1:]]
        check = dict(auto=True, file=body['file'], release_id=head['release_id'])
        preview = call(stack.url, ROOT.rsplit('/', 1)[0] + '/preview', check)[1]
        assert preview['errors'] and not preview['can_apply']
    assert head == stack.client.active_release(MID)
    assert not stack.client.list_artifacts(MID, 'Z1', 'source_bundle')


@pytest.fixture
def local():
    people = {'A': Principal('A', 'First', {MID: 'accountant'}),
              'B': Principal('B', 'Second', {OTHER: 'owner'})}
    api = NS(workflow=NS(store=InMemoryZoneStore()), principal=people.__getitem__)
    read, post, detail = [route[-1] for route in source_files.routes(api)]
    return NS(people=people, read=read, post=post, detail=detail, store=api.workflow.store)


def test_same_input_stays_in_separate_merchant_archives(local):
    a, b = local.people.values()
    original = local.post((MID,), {}, upload(), a)['file']
    assert local.read((OTHER,), {}, {}, b)['files'] == []
    with pytest.raises(HttpError) as missing:
        local.detail((OTHER, original['id']), {}, {}, b)
    assert missing.value.status == 404
    other = local.post((OTHER,), {}, upload(), b)['file']
    assert original['id'] != other['id']
    assert local.read((MID,), {}, {}, a)['files'] == [original]
    for actor in [None, b, Principal('A', 'First', {MID: 'manager'}),
                  Principal('A', 'First', {MID: 'owner'}, explicit=False)]:
        for fn, match, body in [(local.read, (MID,), {}), (local.post, (MID,), upload()),
                                (local.detail, (MID, original['id']), {})]:
            with pytest.raises(PermissionError):
                fn(match, {}, body, actor)


def test_revocation_before_write_leaves_no_metadata_or_rows(local):
    old = local.people['A']
    local.people['A'] = Principal('A', 'First', {})
    with pytest.raises(PermissionError):
        local.post((MID,), {}, upload(), old)
    assert not local.store.list('Z1', 'table_values', MID)
    assert not local.store.list('Z1', 'table_file', MID)


@pytest.mark.parametrize('bad', [
    upload('Mã cửa hàng;Ghi chú\nMCH-011;A\nMCH-018;B'),
    upload('Store code;Nội bộ\n;B'),
    upload('Mã điểm bán;Mã cửa hàng;Ghi chú\nMCH-011;MCH-018;X'),
    upload('Note;Price\nTệp của MCH-018;45'),
    upload('Header;Only'),
    upload(name='../../another.csv'),
    workbook([['Kho', 'Vị trí'], ['A', '=1+1']]),
    dict(filename='File.csv', file={'data': '%not-base64'}),
])
def test_foreign_or_invalid_values_cannot_be_archived(local, bad):
    response = local.post((MID,), {}, bad, local.people['A'])
    assert response['errors'] and OTHER not in str(response)
    assert not local.store.list('Z1', 'table_file', MID)
    assert not local.store.list('Z1', 'table_values', MID)
