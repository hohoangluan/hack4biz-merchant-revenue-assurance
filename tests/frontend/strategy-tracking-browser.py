"""Disposable stack with MCH-005/SFOOD recommendations. Records internal trial decisions only."""
import os
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


def check():
    base = os.environ['FINORA_TEST_WORK_URL'].rstrip('/')
    address = urlsplit(base)
    assert address.hostname in ('127.0.0.1', 'localhost') and address.port and address.port != 8080
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv('FINORA_BROWSER', 'msedge'))
        page = browser.new_page(viewport={'width': 1440, 'height': 960}, reduced_motion='reduce')
        page.set_default_timeout(10000)
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        url = base + '/?principal=ACC-LEHA&shop=MCH-005#owner-prevention/SFOOD/plan'
        page.goto(url)
        page.locator('#ow-strategy select').select_option('process_change')
        page.locator('#ow-strategy button').click()
        expect(page.locator('.ow-feedback')).to_contain_text('Đã lưu chiến lược')
        compare = page.locator('[data-st-compare]')
        decision = page.locator('[data-st-decision="SFOOD"]')
        expect(compare).to_be_visible()
        if decision.count():
            decision.locator('select').select_option('stop')
            decision.locator('button').click()
            expect(decision).to_have_count(0)
        compare.locator('[name=start]').fill('2026-11-04')
        compare.locator('[name=days]').select_option('28')
        compare.locator('button').click()
        expect(page.locator('[data-st-preview]')).to_contain_text('Chưa đủ dữ liệu')
        start = page.locator('[data-st-start]')
        start.locator('input').check()
        start.locator('button').click()
        expect(decision).to_be_visible()
        page.locator('.st-time summary').click()
        log = page.locator('[data-st-time=SFOOD]')
        log.locator('[name=beforeHours]').fill('8')
        log.locator('[name=beforeMinutes]').fill('30')
        log.locator('[name=afterHours]').fill('4')
        log.locator('[name=afterMinutes]').fill('30')
        log.locator('[type=checkbox]').check()
        log.locator('button').click()
        expect(page.locator('.st-time')).to_contain_text('Giảm 1 giờ/tuần')
        for action in ('continue', 'pause'):
            decision.locator('select').select_option(action)
            with page.expect_response(lambda r: r.url.endswith('/strategy/trials') and r.request.method == 'POST') as response:
                decision.locator('button').click()
            assert response.value.ok, response.value.status
        expect(decision).to_have_count(0)
        for role in ('owner', 'accountant'):
            if role == 'owner':
                page.goto(url.split('/SFOOD')[0])
                page.locator('[data-strategy-tracking] .st-panel > summary').click()
            else:
                page.goto(base + '/?principal=ACC-MAI&shop=MCH-005#improvements')
                page.locator('[data-ip-view=trials]').click()
            expect(page.locator('.st-result').first).to_be_visible()
            expect(page.locator('.st-result').first).to_contain_text('Tạm dừng')
            expect(page.locator('.st-result').first).to_contain_text('10 đơn')
            expect(page.locator('.st-result').first).to_contain_text('13 đơn')
            expect(page.locator('.st-time')).to_contain_text('Giảm 1 giờ/tuần')
            expect(page.locator('.st-time')).to_contain_text('Lê Hà khai báo')
            if role == 'accountant':
                expect(page.locator('[data-st-time]')).to_have_count(0)
            expect(page.locator('[data-st-start]')).to_have_count(0)
            for width in (1440, 760, 390, 320):
                page.set_viewport_size({'width': width, 'height': 940})
                assert page.locator('.st-panel').evaluate('e => e.scrollWidth <= e.clientWidth + 1'), (width, role)
                if os.environ.get('FINORA_WORK_SHOTS') and width in (1440, 390):
                    page.locator('.st-panel').evaluate("e => e.scrollIntoView({block:'start',behavior:'instant'})")
                    page.screenshot(path=os.path.join(os.environ['FINORA_WORK_SHOTS'], f'trial-{role}-{width}.png'))
        assert not errors, errors
        browser.close()


if __name__ == '__main__':
    check()
