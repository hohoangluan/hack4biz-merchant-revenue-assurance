"""Exercise both Nguồn dữ liệu tabs with a disposable DB, private files and no live AI."""
from contextlib import ExitStack
import os
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[2]
MID = 'MCH-011'
BANK = ('Mã dòng sao kê;Mã cửa hàng;Ngày hạch toán;Số tiền;Mã tham chiếu;Bộ phận\n'
        'BB-900;MCH-011;02/12/2026;60.000;INCOMING-A;Kênh bán lẻ\n')
CUSTOM = ('Store ID;Mã đơn hàng;Kho riêng;Sales team\n'
          'MCH-011;LOCAL-1;Kho Đông;North\n'
          'MCH-011;LOCAL-2;Kho Tây;South\n')


def run():
    with ExitStack() as stack:
        folder = stack.enter_context(TemporaryDirectory())
        stack.enter_context(patch.dict(os.environ, FINORA_AI_MODE='off', FINORA_LIVE_AI='0',
                                       FINORA_LIVE_DECISION2='0', FINORA_POLICY_PROCEDURE_CHECKS='0',
                                       FINORA_CONTRACTS_DIR=folder))
        service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']
        api, url = service(stack)
        base = url.split('?')[0]
        engine = stack.enter_context(sync_playwright())
        browser = engine.chromium.launch(headless=True, channel=os.getenv('FINORA_BROWSER', 'msedge'))
        stack.callback(browser.close)
        page = browser.new_page(viewport={'width': 1366, 'height': 870}, reduced_motion='reduce')
        page.set_default_timeout(18000)
        page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        errors, writes = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))

        def record(request):
            path = urlsplit(request.url).path
            if request.method == 'POST' and '/source-import/' in path:
                writes.append(path.rsplit('/', 1)[1])

        def width_checks():
            for width in (1366, 390, 320):
                page.set_viewport_size({'width': width, 'height': 870})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), width
                if out := os.environ.get('FINORA_TEST_SCREENS'):
                    page.screenshot(path=Path(out) / f'finora-import-{width}.png', animations='disabled')
            page.set_viewport_size({'width': 1366, 'height': 870})

        page.on('request', record)
        login = page.request.post(base + 'api/session', data={'account_id': 'ACC-MAI'})
        assert login.ok and login.json()['principal']['roles'][MID] == 'accountant'
        page.goto(base + '?shop=' + MID + '#workspace')
        page.locator('#nav [href="#policy-sources"]').click()
        library = page.locator('[data-policy-library]')
        tabs = library.get_by_role('group', name='Nguồn dữ liệu')
        contracts = tabs.get_by_role('button', name='Hợp đồng', exact=True)
        tables = tabs.get_by_role('button', name='Dữ liệu', exact=True)
        expect(tabs.get_by_role('button')).to_have_count(2)
        expect(contracts).to_have_attribute('aria-pressed', 'true')
        expect(library.locator('[name=document]')).to_have_attribute('accept', '.pdf')
        before = api.db.active_release(MID)
        # Reuse the synthetic native PDF from the backend round-trip test.
        raw = run_path(str(ROOT / 'tests/backend/api/test_policy_originals.py'))['_pdf']()
        library.locator('[name=document]').set_input_files(
            dict(name='Hop-dong.pdf', mimeType='application/pdf', buffer=raw))
        # The side-by-side reader opens by itself after an upload.
        reader = page.locator('dialog.pt-dialog')
        expect(reader).to_be_visible(timeout=25000)
        reader.locator('[data-close]').click()
        original = library.get_by_role('button', name='Tải PDF gốc')
        expect(original).to_be_visible(timeout=25000)
        with page.expect_download() as downloading:
            original.click()
        assert downloading.value.path().read_bytes() == raw
        assert api.db.active_release(MID) == before
        tables.click()
        expect(tables).to_have_attribute('aria-pressed', 'true')
        expect(contracts).to_have_attribute('aria-pressed', 'false')
        expect(library.locator('[name=document]')).to_have_count(0)
        expect(library.get_by_role('table', name='Đối chiếu tiền theo từng đơn')).to_be_visible(timeout=20000)
        workbook = library.locator('[name=workbook]')
        expect(workbook).to_have_attribute('accept', '.xlsx,.csv')
        feedback = library.locator('[data-upload-feedback]')

        def upload(name, text, message, expected):
            writes.clear()
            expect(workbook).to_be_enabled(timeout=20000)
            workbook.set_input_files(dict(name=name, mimeType='text/csv', buffer=text.encode('utf-8-sig')))
            expect(feedback).to_contain_text(message, timeout=30000)
            expect(workbook).to_be_enabled(timeout=20000)
            assert writes == expected, writes
            assert not errors, errors

        upload('sao-ke.csv', BANK, 'Đã thêm 1 dòng', ['files', 'inspect', 'preview', 'apply'])
        expect(feedback).to_contain_text('Sao kê ngân hàng')
        after = api.db.active_release(MID)
        assert after['snapshot_version'] == before['snapshot_version'] + 1
        bank_rows = [row for row in api.binding(MID)[0].snapshot.records('bank_statement') if row.key == 'BB-900']
        assert len(bank_rows) == 1 and bank_rows[0].get('amount_vnd') == 60000
        archive = library.locator('.sg-files')
        archive.locator('summary').first.click()
        cells = archive.locator('[data-cells]')
        expect(cells).to_contain_text('Kênh bán lẻ')
        expect(archive.locator('.sg-caption')).to_contain_text('1 cột riêng')
        width_checks()

        upload('đổi-tên.csv', BANK, 'Dữ liệu đã có', ['files', 'inspect', 'preview'])
        assert api.db.active_release(MID) == after
        expect(archive.locator('[name=source-file] option')).to_have_count(1)
        upload('kho.csv', CUSTOM, 'Đã lưu bảng gốc, chưa đối soát', ['files'])
        assert api.db.active_release(MID) == after
        expect(archive.locator('[name=source-file] option')).to_have_count(2)
        expect(cells.locator('tbody tr')).to_have_count(2)
        expect(cells).to_contain_text('Kho riêng')
        archive.get_by_label('Lọc theo cột').select_option(label='Kho riêng')
        archive.get_by_label('Tìm trong bảng gốc').fill('kho tây')
        expect(cells.locator('tbody tr')).to_have_count(1)
        expect(cells).to_contain_text('LOCAL-2')
        expect(cells).not_to_contain_text('LOCAL-1')
        upload('khac-cua-hang.csv', BANK.replace(MID, 'MCH-018'), 'cửa hàng khác', ['files'])
        expect(feedback.locator('.ps-message')).to_be_visible()
        assert api.db.active_release(MID) == after
        assert len(api.db.list_artifacts(MID, 'Z1', 'table_file')) == 2
        assert len(api.db.list_artifacts(MID, 'Z1', 'source_bundle')) == 1
        contracts.click()
        expect(library.locator('[data-record]')).to_have_count(1)
        expect(library.locator('[name=workbook]')).to_have_count(0)
        page.reload()
        expect(library.locator('[data-record]')).to_have_count(1)
        tables.click()
        expect(archive.locator('[name=source-file] option')).to_have_count(2)
        assert not errors, errors
        print('2 tabs, PDF round trip, 1 new bank row, 1 duplicate, 1 searchable custom table, '
              '1 foreign file rejected, 3 widths, reload and 0 page errors passed.')


if __name__ == '__main__':
    run()
