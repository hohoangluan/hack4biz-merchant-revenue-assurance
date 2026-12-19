"""Run against a disposable Finora stack. Writes internal notes only."""
import os
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


def check():
    base = os.environ['FINORA_TEST_WORK_URL'].rstrip('/')
    address = urlsplit(base)
    assert address.hostname in ('127.0.0.1', 'localhost') and address.port and address.port != 8080
    url = base + '/?principal=ACC-MAI&shop=MCH-011#followup'
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv('FINORA_BROWSER', 'msedge'))
        page = browser.new_page(viewport={'width': 1440, 'height': 960}, reduced_motion='reduce')
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto(url)
        page.locator('[data-fu-tab=shift]').click()
        outside = page.locator('.fu-carry')
        outside.locator('summary').click()
        for key in ['ORD-00481', 'ORD-00655', 'BOOKS-COMMISSION_NOT_ACCRUED', 'BOOKS-STALE_FEE_SCHEDULE']:
            expect(outside.locator(f'[data-action="case:{key}"]')).to_be_visible()
        with page.expect_download() as download:
            page.locator('[data-fu-export]').click()
        csv = download.value.path().read_text(encoding='utf-8-sig')
        assert 'ORD-00481' not in csv and 'ORD-00655' not in csv
        outside.locator('[data-action="case:ORD-00481"]').click()
        page.wait_for_url('**case=ORD-00481#workspace')
        page.go_back()
        expect(outside.locator('[data-action="case:ORD-00481"]')).to_be_visible()
        page.locator('[data-fu-field=memo]').fill('Kiểm tra bảng kê ca trước')
        handover = page.locator('[data-dw-key=shift]')
        handover.locator('select').select_option('ACC-KHOA')
        handover.locator('button').click()
        expect(page.locator('.dw-shift .dw-record')).to_contain_text('Kiểm tra bảng kê ca trước')
        page.locator('[data-fu-tab=refund]').click()
        page.locator('[data-fu-field=query]').fill('00373')
        page.locator('[data-action="case:ORD-00373"]').first.click()
        page.wait_for_url('**case=ORD-00373#workspace')
        page.go_back()
        expect(page.locator('[data-fu-tab=refund]')).to_have_attribute('aria-pressed', 'true')
        expect(page.locator('[data-fu-field=query]')).to_have_value('00373')
        page.go_forward()
        expect(page.locator('[data-accountant]')).to_be_visible()
        page.go_back()
        page.locator('[data-fu-tab=work]').click()
        page.locator('[data-dw-group=overdue]').click()
        expect(page.locator('[data-dw-item=ORD-00985]')).to_be_visible()
        expect(page.locator('[data-dw-item=ORD-00373]')).to_have_count(0)
        page.locator('[data-dw-group=overdue]').click()
        item = page.locator('[data-dw-item=ORD-00373]')
        item.locator('summary').click()
        form = item.locator('form')
        form.locator('select').select_option('ACC-KHOA')
        form.locator('[name=note]').fill('Rà soát giao dịch gốc')
        form.locator('button').click()
        expect(item.locator('.dw-main')).to_contain_text('Phạm Minh Khoa')
        page.goto(url.replace('ACC-MAI', 'ACC-KHOA'))
        page.locator('[data-fu-tab=work]').click()
        expect(page.locator('.dw-shift')).to_contain_text('Kiểm tra bảng kê ca trước')
        page.locator('[data-fu-field=assignee]').select_option('ACC-KHOA')
        item.locator('summary').click()
        item.locator('[data-dw-history]').click()
        expect(item.locator('.dw-history')).to_contain_text('Rà soát giao dịch gốc')
        for width in (1440, 1024, 760, 390, 320):
            page.set_viewport_size({'width': width, 'height': 900})
            for tab in ('work', 'shift', 'calendar', 'refund', 'batch'):
                page.locator(f'[data-fu-tab={tab}]').click()
                if tab == 'work' and not item.locator('details[open]').count():
                    item.locator('summary').click()
                if tab == 'shift':
                    outside.locator('summary').click()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, tab)
                assert page.locator('.fu').evaluate('e => e.scrollWidth <= e.clientWidth + 1'), (width, tab)
                if (width in (1440, 390) and tab in ('work', 'shift') and os.getenv('FINORA_WORK_SHOTS')):
                    page.evaluate('scrollTo(0, 0)')
                    page.screenshot(path=os.path.join(os.environ['FINORA_WORK_SHOTS'], f'{tab}-{width}.png'))
        page.goto(url.replace('followup', 'overview'))
        page.locator('[data-open-work]').click()
        expect(page.locator('[data-fu-tab=work]')).to_have_attribute('aria-pressed', 'true')
        assert not errors, errors
        browser.close()


if __name__ == '__main__':
    check()
