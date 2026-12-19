"""Create a demo owner session, then check the running dashboard with GET requests only."""
import sys
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

BASE = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else 'http://127.0.0.1:8080'
errors = []


def read_only(route):
    if route.request.method != 'GET':
        errors.append(route.request.method)
        route.abort()
    else:
        route.continue_()


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width': 1366, 'height': 820}, reduced_motion='reduce')
    login = page.request.post(f'{BASE}/api/session', data={'account_id': 'ACC-LEHA'})
    assert login.ok and login.json()['principal']['account_id'] == 'ACC-LEHA'
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.route('**/api/**', read_only)
    # Exercise a denied clipboard without changing the machine's clipboard.
    page.add_init_script("Object.defineProperty(navigator, 'clipboard', {value:undefined})")
    page.goto(f'{BASE}/#owner')
    expect(page.locator('.op-priority')).to_contain_text('Ưu tiên hoàn khách')
    expect(page.locator('.op-other-days summary')).to_contain_text('5.110.715')
    page.locator('.op-other-days summary').click()
    expect(page.locator('.op-other-days')).to_contain_text('01/12/2026')
    page.locator('.op-other-days summary').click()
    refund = page.locator('.op-refund strong').inner_text()
    for days in [7, 3, 1, 28]:
        with page.expect_response(lambda r: f'dashboard?period={days}d' in r.url) as response:
            page.locator('#ow-period').select_option(f'{days}d')
        data = response.value.json()
        amount = f"{data['totals']['received_vnd']:,}".replace(',', '.')
        expect(page.locator('.op-received strong')).to_have_text(amount + ' ₫')
        expect(page.locator('.op-refund strong')).to_have_text(refund)
    for width in [1366, 1200, 1024, 760, 390, 320]:
        page.set_viewport_size({'width': width, 'height': 820})
        assert page.evaluate('document.documentElement.scrollWidth') <= width, width
        page.locator('.op-priority').click()
        entry = page.locator('#op-refund [data-shop="MCH-011"][data-cause="CANCEL_NOT_REFUNDED"]')
        with page.expect_response(lambda r: '/orders?' in r.url) as response:
            entry.click()
        url = urlsplit(response.value.url)
        assert url.path == '/api/merchants/MCH-011/orders'
        assert parse_qs(url.query)['channel'] == ['TIKTOK']
        assert parse_qs(url.query)['cause'] == ['CANCEL_NOT_REFUNDED']
        expect(page.locator('.ow-order-results li')).to_have_count(1)
        expect(page.locator('.ow-order-results details[open]')).to_contain_text('ORD-00700')
        page.locator('.ow-order-results [data-copy-request]').click()
        assert 'ORD-00700' in page.locator('.ow-order-results textarea').input_value()
        assert page.locator('dialog[open]').evaluate('(el) => el.scrollWidth <= el.clientWidth'), width
        page.keyboard.press('Escape')
        expect(entry).to_be_focused()
    page.locator('.store-trigger').click()
    page.locator('.store-option').filter(has_text='Organic Góc Bếp').click()
    expect(page.locator('.ow-shop')).to_have_count(1)
    expect(page.locator('.op-priority')).to_contain_text('Khoản thiếu lớn nhất')
    page.locator('.op-priority').click()
    page.locator('#op-short [data-ow=related]:visible').first.click()
    expect(page.locator('.ow-order-scope')).to_contain_text('Organic Góc Bếp')
    expect(page.locator('.ow-order-results')).to_contain_text('ORD-00047')
    assert not errors, errors
    browser.close()
print('PASS: GET-only owner dashboard, periods, shop, related orders and clipboard fallback.')
