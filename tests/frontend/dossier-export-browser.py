"""Run against the isolated local three-service fixture. No messages, uploads or signatures."""
from contextlib import ExitStack
import os
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from openpyxl import load_workbook
from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader

local_service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']


def run():
    with ExitStack() as stack:
        _, url = local_service(stack)
        output = Path(os.environ.get('FINORA_TEST_SCREENS') or stack.enter_context(TemporaryDirectory()))
        playwright = stack.enter_context(sync_playwright())
        browser = playwright.chromium.launch(headless=True, channel=os.getenv('FINORA_BROWSER', 'msedge'))
        stack.callback(browser.close)
        page = browser.new_page(viewport={'width': 1366, 'height': 890})
        page.set_default_timeout(15000)
        errors, writes = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))
        login = page.request.post(url.split('?')[0] + 'api/session', data={'account_id': 'ACC-MAI'})
        assert login.ok
        page.on('request', lambda r: writes.append(r.url) if r.method == 'POST' else None)
        page.goto(url)
        button = page.locator('[data-cmd=export]')
        expect(button).to_be_visible()
        page.screenshot(path=output / 'case-desktop.png')
        for width in (390, 320):
            page.set_viewport_size({'width': width, 'height': 844})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            button.click()
            dialog = page.locator('dialog.ac-export-dialog')
            expect(dialog).to_be_visible()
            assert dialog.evaluate('el => el.scrollWidth <= el.clientWidth + 1')
            if width == 390:
                page.screenshot(path=output / 'case-mobile.png', animations='disabled')
            page.keyboard.press('Escape')
        page.set_viewport_size({'width': 1366, 'height': 890})
        button.click()
        for kind in ('zip','xlsx'):
            with page.expect_download() as info:
                dialog.locator(f'[data-export="{kind}"]').click()
            download = info.value
            assert download.suggested_filename == f'Finora-ORD-00373.{kind}'
            download.save_as(output / download.suggested_filename)
        with ZipFile(output / 'Finora-ORD-00373.zip') as archive:
            assert archive.testzip() is None
            assert b'PAY-000369' in archive.read('evidence.json')
        sheet = load_workbook(output / 'Finora-ORD-00373.xlsx')['Đối chiếu']
        assert sheet['F6'].value == 931000
        dialog.locator('[data-export=print]').click()
        frame = dialog.locator('iframe')
        expect(frame.content_frame.locator('body')).to_contain_text('TXN-000363')
        expect(dialog.get_by_role('button', name='In / Lưu PDF')).to_be_enabled()
        page.screenshot(path=output / 'dossier-preview.png')
        preview = browser.new_page()
        preview.set_content(frame.get_attribute('srcdoc'))
        preview.pdf(path=output / 'dossier.pdf', prefer_css_page_size=True, print_background=True)
        reader = PdfReader(output / 'dossier.pdf')
        text = '\n'.join(p.extract_text() for p in reader.pages)
        assert 'ORD-00373' in text and '931.000' in text and 'TXN-000363' in text
        assert not writes and not errors, (writes, errors)
        print('ZIP + Excel + PDF', len(reader.pages), 'pages. No submissions.')


if __name__ == '__main__':
    run()
