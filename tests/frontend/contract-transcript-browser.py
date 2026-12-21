"""Real synthetic PDF, separate browser sessions, private temporary storage."""
from contextlib import ExitStack
import os
from pathlib import Path
from runpy import run_path
import tempfile
from unittest.mock import patch

from playwright.sync_api import sync_playwright, expect


def run():
    with ExitStack() as stack:
        tmp = stack.enter_context(tempfile.TemporaryDirectory())
        stack.enter_context(patch.dict(os.environ, FINORA_AI_MODE='off', FINORA_OCR_GEMMA='0',
                                      FINORA_CONTRACTS_DIR=tmp))
        local_service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']
        api,url = local_service(stack)
        base = url.split('?')[0]
        playwright = stack.enter_context(sync_playwright())
        browser = playwright.chromium.launch(headless=True, channel=os.getenv('FINORA_BROWSER','msedge'))
        stack.callback(browser.close)
        errors = []

        def login(actor,route):
            page = browser.new_page(viewport={'width':1366,'height':890}, reduced_motion='reduce')
            page.on('pageerror', lambda err: errors.append(str(err)))
            assert page.request.post(base+'api/session', data={'account_id':actor}).ok
            page.goto(base+'?shop=MCH-011#'+route)
            page.wait_for_load_state('networkidle')
            page.set_default_timeout(35000)
            return page

        page = login('ACC-MAI','policy-sources')
        page.locator('input[name=document]').set_input_files('docs/examples/policy/contract-mixed-demo.pdf')
        dialog = page.locator('dialog.pt-dialog')
        area=dialog.locator('.pt-scroll')
        cells=dialog.locator('.pt-zone input')
        expect(cells.first).to_be_visible(timeout=55000)
        expect(dialog.locator('.pt-source img').first).to_be_visible(timeout=20000)
        assert dialog.locator('[data-full], [data-page], textarea').count()==0
        assert cells.count()>=24
        assert dialog.locator('.pt-pair').count()==2
        assert area.evaluate('d=>d.scrollHeight>d.clientHeight')
        area.evaluate('e=>{e.scrollTop=e.scrollHeight}')
        expect(dialog.locator('.pt-source img')).to_have_count(2,timeout=20000)
        def snap(name):
            if out := os.getenv('FINORA_TEST_SCREENS'):
                page.screenshot(path=Path(out)/f'contract-{name}.png')

        area.evaluate('e=>{e.scrollTop=0}')
        snap('start')
        for width in (1366,390,320):
            page.set_viewport_size({'width':width,'height':890})
            page.wait_for_timeout(120)
            area.evaluate("""e=>{const p=e.querySelectorAll('.pt-pair')[1];
                e.scrollTop+=p.getBoundingClientRect().top-e.getBoundingClientRect().top-e.clientHeight*.38}""")
            snap(width)
            assert dialog.evaluate('d => d.scrollWidth <= d.clientWidth+1')
            assert area.evaluate('d=>d.scrollWidth<=d.clientWidth+1')
            assert cells.first.is_visible()
            if width<760:
                dialog.locator('[data-toggle]').click()
                expect(dialog.locator('.pt-source img').first).to_be_visible()
                dialog.locator('[data-toggle]').click()
                expect(cells.first).to_be_visible()
        page.set_viewport_size({'width':1366,'height':890})
        def verify_all(d):
            expect(d.locator('[data-check]')).to_be_disabled()
            d.locator('[data-next]').click()
            for _ in range(80):
                if d.locator('[data-next]').is_disabled():
                    break
                d.locator('[data-verify]').click(timeout=3500)
            expect(d.locator('[data-check]')).to_be_enabled()
        title=dialog.get_by_label('Phụ lục đối soát đơn hàng')
        title.fill('Phụ lục đối soát đã sửa')
        expect(dialog.locator('[data-status]')).to_contain_text('Đã lưu nháp',timeout=8000)
        dialog.locator('[data-close]').click()
        page.locator('.ps-record[open] [data-transcript]').first.click()
        expect(title).to_have_value('Phụ lục đối soát đã sửa')
        expect(dialog.locator('[data-status]')).to_contain_text('Đã khôi phục nháp')
        area.evaluate('e=>{e.scrollTop=e.scrollHeight}')
        expect(dialog.locator('.pt-source img')).to_have_count(2,timeout=20000)
        if dialog.locator('.pt-disagree').count():
            dialog.locator('.pt-disagree').first.click()
            expect(dialog.locator('[data-tip]')).to_contain_text('Lần đọc 2 khác')
            snap('difference')
            dialog.locator('[data-use-second]').click()
            dialog.locator('[data-undo]').click()
        else:
            expect(dialog.locator('[data-sheet="2"] input.pt-risk').first).to_be_visible()
        days=dialog.get_by_label('7 ngày làm việc')
        original=days.input_value()
        days.fill(original.replace('7 ngày','17 ngày'))
        expect(dialog.locator('[data-save]')).to_be_disabled()
        assert dialog.locator('input.pt-edited').count()==2
        assert dialog.locator('[data-sheet="2"] .pt-target').count()==1
        expect(dialog.locator('[data-undo]')).to_be_visible()
        dialog.locator('[data-undo]').click()
        assert days.input_value()==original
        for cell in dialog.locator('[data-sheet="2"] input.pt-suggested').all():
            before=cell.input_value()
            cell.click()
            dialog.locator('[data-suggest]').click()
            assert cell.input_value()!=before
        # One correction on each page must survive the same save, even when OCR is perfect.
        days.fill(original.replace('7 ngày','bảy (7) ngày'))
        assert days.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        days.evaluate("el=>el.scrollIntoView({block:'center'})")
        page.wait_for_timeout(150)
        snap('correct')
        with page.expect_download() as d:
            dialog.locator('[data-copy]').click()
        exported=Path(d.value.path()).read_text(encoding='utf-8-sig')
        assert 'Phụ lục đối soát đã sửa' in exported and 'bảy (7) ngày làm việc' in exported
        values=cells.evaluate_all("els=>els.map(e=>e.value)")
        verify_all(dialog)
        dialog.locator('[data-check]').check()
        dialog.locator('[data-save]').click()
        expect(page.locator('.ps-notice')).to_contain_text('Đã lưu bản chép',timeout=10000)
        owner = login('ACC-LEHA','owner-sources')
        owner.locator('.ps-record > summary').first.click()
        owner.locator('[data-transcript]').first.click()
        dlg = owner.locator('dialog.pt-dialog')
        reread=dlg.locator('.pt-zone input')
        expect(reread.first).to_be_visible(timeout=20000)
        assert reread.evaluate_all("els=>els.map(e=>e.value)")==values
        assert reread.evaluate_all("els=>els.every(e=>e.readOnly)")
        dlg.locator('.pt-scroll').evaluate("e=>e.scrollTop=e.scrollHeight")
        expect(dlg.locator('.pt-source img')).to_have_count(2,timeout=20000)
        with owner.expect_download() as reviewed:
            dlg.locator('[data-copy]').click()
        assert Path(reviewed.value.path()).read_text(encoding='utf-8-sig')==exported
        dlg.locator('[data-history]').click()
        expect(dlg.locator('[data-diff]')).to_contain_text('Phụ lục đối soát đã sửa')
        dlg.locator('[data-history]').click()
        verify_all(dlg)
        dlg.locator('[data-check]').check()
        dlg.locator('[data-save]').click()
        expect(owner.locator('.ps-notice')).to_contain_text('Đã xác nhận toàn văn')
        expect(owner.locator('.ps-record').first).to_contain_text('Đã rà căn cứ')
        # Two distinct columns with identical printed amounts. A long replacement
        # must not move the other field or make it impossible to find after reload.
        from io import BytesIO
        from pypdf import PdfReader, PdfWriter
        table=run_path('tests/backend/policy_catalog/test_pdf_layout.py')['_table']()
        first=PdfReader(BytesIO(table)).pages[0]
        stream=first['/Contents']
        stream.set_data(stream.get_data().replace(b'Fee COD',b'CTR-0128'))
        out=BytesIO()
        writer=PdfWriter()
        writer.add_page(first)
        writer.write(out)
        page.locator('input[name=document]').set_input_files(dict(
            name='Phi.pdf',mimeType='application/pdf',buffer=out.getvalue()))
        amounts=dialog.get_by_label('4.000')
        expect(amounts).to_have_count(2,timeout=25000)
        expect(dialog.locator('.pt-source img')).to_have_count(1,timeout=15000)
        assert amounts.first.bounding_box()['x'] < amounts.last.bounding_box()['x']
        amounts.last.fill('14.000')
        expect(amounts.first).to_have_value('4.000')
        verify_all(dialog)
        dialog.locator('[data-check]').check()
        dialog.locator('[data-save]').click()
        expect(dialog).to_have_count(0)
        expect(page.locator('.ps-record[open]')).to_contain_text('Bản 2')
        page.locator('.ps-record[open] [data-transcript]').first.click()
        expect(dialog.locator('.pt-zone input').nth(1)).to_have_value('4.000')
        expect(dialog.locator('.pt-zone input').nth(2)).to_have_value('14.000')
        assert not errors, errors
        print('Continuous contract, 2-page scroll + edits, export, single save and independent review passed.')


if __name__ == '__main__':
    run()
