"""Exercise merchant notes, personal reading choices and scoped owner alerts on a disposable DB."""
import os
from contextlib import ExitStack
from pathlib import Path
from runpy import run_path

from playwright.sync_api import expect, sync_playwright


def run():
    service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']
    with ExitStack() as stack:
        # This shop has its verified discrepancies earlier than the last 28-day reference period.
        _, url = service(stack, as_of='2026-09-19T23:59:59+07:00')
        browser = stack.enter_context(sync_playwright()).chromium.launch(headless=True, channel='msedge')
        stack.callback(browser.close)
        page = browser.new_page(viewport={'width': 1440, 'height': 900})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))

        def snapshot_ui(name):
            if directory := os.environ.get('FINORA_TEST_SCREENS'):
                page.screenshot(path=Path(directory)/f'finora-{name}.png', animations='disabled')

        def sign_in(account):
            assert page.request.post(url.split('?')[0] + 'api/session', data={'account_id': account}).ok

        sign_in('ACC-MAI')
        profile = url.split('&case=')[0] + '#profile'
        page.goto(profile)
        box = page.locator('[data-store-memory]')
        mode = box.locator('[name=reading]')
        expect(mode).to_have_value('standard', timeout=12000)
        mode.select_option('guided')
        box.locator('[data-form=pref] button').click()
        expect(box.locator('[role=status]')).to_contain_text('Đã lưu')
        box.locator('.wm-notes > summary').click()
        box.locator('.wm-create > summary').click()
        box.locator('[name=scope]').select_option(index=1)
        box.locator('[name=valid_to]').fill('2099-12-31')
        box.locator('[name=statement]').fill('Kế toán kiểm tra lô gộp khi nhận bảng kê cuối ngày.')
        box.locator('[data-form=new] button').click()
        card = box.locator('.wm-note').filter(has_text='Kế toán kiểm tra lô gộp')
        expect(card).to_contain_text('Chờ xác nhận')
        card.locator('[value=confirm]').click()
        expect(card).to_contain_text('Xác nhận bởi ACC-MAI')
        for width in (1440, 390, 320):
            page.set_viewport_size({'width': width, 'height': 900})
            box.scroll_into_view_if_needed()
            assert box.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
            snapshot_ui(f'memory-{width}')
        card.locator('[value=withdraw]').click()
        expect(card).to_contain_text('Đã ngừng')
        page.set_viewport_size({'width': 1440, 'height': 900})
        page.goto(url)
        expect(page.locator('.wm-guide')).to_be_visible(timeout=12000)
        snapshot_ui('guided-case')
        page.locator('.wm-guide [data-id=proof]').click()
        expect(page.locator('#ac-panel-proof')).to_be_visible()
        page.keyboard.press('/')
        expect(page.locator('#ac-query')).to_be_focused()
        page.keyboard.press('/')
        expect(page.locator('#ac-query')).to_have_value('/')
        page.locator('#ac-query').fill('')
        page.locator('#ac-query').blur()
        page.keyboard.press('Alt+ArrowDown')
        expect(page.locator('#ac-results .is-focus')).to_have_count(1)
        page.goto(profile)
        mode.select_option('proof')
        box.locator('[data-form=pref] button').click()
        expect(box.locator('[role=status]')).to_contain_text('Đã lưu')
        page.goto(url)
        expect(page.locator('#ac-panel-proof')).to_be_visible()
        sign_in('ACC-LEHA')
        page.goto(url.split('?')[0]+'?principal=ACC-LEHA&shop=MCH-011#owner')
        page.locator('[data-owner-tool=profile]:visible').first.click()
        threshold = box.locator('[name=alert_vnd]')
        expect(threshold).to_have_value('')
        threshold.fill('100000')
        box.locator('[data-form=pref] button').click()
        expect(box.locator('[role=status]')).to_contain_text('Đã lưu')
        page.keyboard.press('Escape')
        expect(page.locator('.wm-alert')).to_be_visible()
        page.locator('.wm-alert summary').click()
        page.set_viewport_size({'width': 390, 'height': 844})
        snapshot_ui('owner-watch')
        assert not errors, errors
        print('Merchant notes, guided/proof modes, shortcuts and thresholds passed.')


if __name__ == '__main__':
    run()
