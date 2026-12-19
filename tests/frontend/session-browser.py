"""Non-destructive smoke test for a seeded demo server with signed sessions."""
import os
import re
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get('FINORA_WEB_URL', 'http://127.0.0.1:8080').rstrip('/') + '/'


def check(browser, width):
    context = browser.new_context(viewport={'width': width, 'height': 844 if width == 390 else 900},
                                  has_touch=width == 390, is_mobile=width == 390, reduced_motion='reduce')
    page = context.new_page()
    errors, calls = [], []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('request', lambda req: calls.append((req.url, req.headers)))
    page.set_default_timeout(10000)
    page.add_init_script("sessionStorage.setItem('finora.principal','ACC-LEHA')")
    page.goto(BASE + '?mock=1&principal=ACC-LEHA&shop=MCH-011&case=ORD-00373#workspace')
    choices = page.locator('[data-account-id]')
    expect(choices).to_have_count(3)
    assert all('/api/' not in path or '/api/session' in path for path, _ in calls)
    assert 'principal=' not in page.url and 'mock=' not in page.url
    choices.first.focus()
    page.keyboard.press('Enter')
    expect(page.locator('.rb-case')).to_contain_text('ORD-00373')
    cookie = next(c for c in context.cookies() if c['name'] == 'finora_session')
    assert cookie['httpOnly'] and cookie['sameSite'] == 'Strict' and cookie['path'] == '/'
    page.reload()
    for shop, order in [('011', '00373'), ('018', '00047'), ('018', '02186'), ('011', '00655')]:
        page.goto(BASE + f'?shop=MCH-{shop}&case=ORD-{order}#workspace')
        board = page.locator('.rb-case')
        expect(board).to_contain_text('ORD-' + order)
        page.evaluate('document.fonts.ready')
        rect = board.bounding_box()
        clearance = page.locator('.rv-side-foot').bounding_box()['y'] - rect['y'] - rect['height']
        print(width, order, 'clearance', round(clearance, 1), flush=True)
        assert clearance >= 0
        board.locator('[data-ref]').first.click()
        expect(page.locator('dialog[open]')).to_contain_text('Tham chiếu chứng từ')
        page.keyboard.press('Escape')
    page.goto(BASE + '?shop=MCH-011#followup')
    expect(page.locator('[data-fu-tab]')).to_have_count(3)
    expect(page.locator('[data-fu-export], #nav [href="#improvements"]')).to_have_count(0)
    page.locator('.account').click()
    page.locator('[data-sign-out]').click()
    expect(choices).to_have_count(3)
    assert not any(c['name'] == 'finora_session' for c in context.cookies())
    page.locator('[data-account-id="ACC-KHOA"]').click()
    expect(page.locator('.account')).to_have_attribute('aria-label', re.compile('Khoa'))
    context.clear_cookies()
    page.evaluate("Finora.api.account().catch(() => {})")
    expect(choices).to_have_count(3)
    page.locator('[data-account-id="ACC-LEHA"]').click()
    expect(page.locator('#ow-account')).to_be_visible()
    for merchant in ['018', '011']:
        page.goto(BASE + f'?shop=MCH-{merchant}#owner-prevention')
        expect(page.locator('.rb-store')).to_be_visible()
        expect(page.locator('.rb-bank').first).to_contain_text('VPBank')
        expect(page.locator('.oc-timing')).to_contain_text('sau ân hạn')
        expect(page.locator('[data-adviser], [data-strategy-tracking]')).to_have_count(0)
        page.locator('.oc-timing-row[href*="/WEB/"]').click()
        expect(page.locator('#oc-plan .rb-bank')).to_be_visible()
        page.go_back()
        expect(page.locator('.rb-store')).to_be_visible()
    context.clear_cookies()
    page.locator('#nav [href="#owner-consent"]').click()
    expect(choices).to_have_count(3)
    assert not any('x-finora-principal' in headers or 'mock-api/' in path or '/owner-advice' in path
                   for path, headers in calls)
    assert not errors, errors
    context.close()
    print(width, 'OK')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for size in [1440, 390]:
            check(browser, size)
        browser.close()
