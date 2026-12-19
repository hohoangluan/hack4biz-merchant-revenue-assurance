"""Exercise owner and accountant sessions on a disposable, seeded local demo database."""
import os
from pathlib import Path
import sys
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


BASE = os.environ.get('FINORA_WEB_URL', '').rstrip('/')
ENDPOINT = BASE + '/api/account/store-access'
TARGET = 'ACC-KHOA'


def capture(page, name):
    folder = os.getenv('FINORA_SCREENSHOTS')
    if folder:
        page.evaluate('document.fonts.ready')
        page.screenshot(path=Path(folder) / f'{name}-{page.viewport_size["width"]}.png', animations='disabled')


def check(browser, width):
    errors = []
    view = {'width': width, 'height': 844 if width == 390 else 900}

    def login(account, path):
        page = browser.new_page(viewport=view, reduced_motion='reduce')
        page.set_default_timeout(15000)
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto(BASE + path)
        page.locator(f'[data-account-id="{account}"]').click()
        return page

    owner = login('ACC-LEHA', '/#owner')
    entry = owner.locator('#nav [data-owner-tool="access"]')
    expect(entry).to_be_visible()
    entry.click()
    dialog = owner.locator('dialog[data-panel="access"]')
    picker = dialog.locator('#ow-access-account')
    picker.select_option(TARGET)
    expect(dialog.locator('[data-access-store]')).to_have_count(5)
    assert dialog.evaluate('d => d.scrollWidth <= d.clientWidth + 1')
    capture(owner, 'access')
    staff = login(TARGET, '/?shop=MCH-011&case=ORD-00655#workspace')
    expect(staff.locator('.rb-case')).to_contain_text('ORD-00655')
    expect(staff.locator('[data-owner-tool="access"]')).to_have_count(0)
    assert staff.request.get(ENDPOINT).status == 403
    assert staff.request.get(BASE + '/api/merchants/MCH-025/view').status == 403

    def row(mid):
        return dialog.locator(f'[data-access-store="{mid}"]')

    def change(mid, grant):
        expect(row(mid)).to_contain_text('Cấp quyền' if grant else 'Thu hồi')
        row(mid).click()
        expect(dialog).to_contain_text('Phạm Minh Khoa')
        expect(dialog).to_contain_text(mid)
        if mid == 'MCH-025' and grant:
            capture(owner, 'access-confirm')
        with owner.expect_response(lambda r: r.url == ENDPOINT and r.request.method == 'POST') as rw:
            dialog.locator('[data-access-confirm]').click()
        assert rw.value.status == 200, (rw.value.status, rw.value.text()[:90])
        expect(dialog.locator('[data-access-status]')).to_be_visible()
        expect(row(mid)).to_contain_text('Thu hồi' if grant else 'Cấp quyền')

    def roles():
        return staff.request.get(BASE + '/api/session').json()['principal']['roles']

    original = {'MCH-018': 'accountant', 'MCH-011': 'accountant'}
    assert roles() == original
    row('MCH-025').click()
    dialog.locator('[data-access-cancel]').click()
    assert roles() == original
    change('MCH-025', True)
    capture(owner, 'access-grant')
    assert staff.request.get(BASE + '/api/merchants/MCH-025/view').status == 200
    assert roles() == {**original, 'MCH-025': 'accountant'}
    change('MCH-025', False)
    assert staff.request.get(BASE + '/api/merchants/MCH-025/view').status == 403
    # Reopen a case immediately before the owner removes its store.
    staff.goto(BASE + '/?shop=MCH-011&case=ORD-00655#workspace')
    expect(staff.locator('.rb-case')).to_contain_text('ORD-00655')
    change('MCH-011', False)
    assert staff.request.get(BASE + '/api/merchants/MCH-011/cases/ORD-00655/workspace').status == 403
    expect(staff.locator('#session-title')).to_have_text('Quyền cửa hàng đã thay đổi', timeout=14000)
    expect(staff.locator('.rb-case')).to_have_count(0)
    assert 'ORD-00655' not in staff.url and 'MCH-011' not in staff.url
    staff.goto(BASE + '/?shop=MCH-011&case=ORD-00655#workspace')
    expect(staff.locator('.account')).to_be_visible()
    assert 'ORD-00655' not in staff.url and 'MCH-011' not in staff.url
    change('MCH-018', False)
    assert not roles()
    expect(staff.locator('#session-title')).to_have_text('Chưa được phân công cửa hàng', timeout=14000)
    retry = staff.get_by_role('button', name='Kiểm tra lại')
    retry.hover()
    assert retry.evaluate('''n => {
        const L = rgb => rgb.match(/[0-9]+/g).slice(0, 3).reduce((sum, v, i) => {
          const c = Number(v) / 255;
          return sum + [0.2126, 0.7152, 0.0722][i] * (c <= 0.04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4);
        }, 0);
        const cs = getComputedStyle(n), fg = L(cs.color), bg = L(cs.backgroundColor);
        return (Math.max(fg, bg) + .05) / (Math.min(fg, bg) + .05) >= 4.5;
    }''')
    capture(staff, 'access-empty')
    expect(staff.locator('[data-sign-out]')).to_be_visible()
    change('MCH-018', True)
    expect(staff.locator('.account')).to_be_visible(timeout=14000)
    change('MCH-011', True)
    assert roles() == original
    owner.keyboard.press('Escape')
    expect(dialog).not_to_be_visible()
    assert not errors, errors
    print(width, 'PASS grant, cancel, revoke, stale deep link, zero membership, restore', flush=True)
    owner.close()
    staff.close()


if __name__ == '__main__':
    if sys.argv[1:] != ['--disposable-demo'] or urlsplit(BASE).hostname not in ('127.0.0.1', 'localhost'):
        raise SystemExit('Use --disposable-demo and FINORA_WEB_URL for an isolated local demo only.')
    with sync_playwright() as p:
        instance = p.chromium.launch()
        for viewport in (1440, 390):
            check(instance, viewport)
        instance.close()
