"""Optional visual + interaction check. Start the frontend, then run with its port."""
import sys
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8080'
SCREENS = Path(__file__).resolve().parents[2] / 'docs/design/screens'

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
    errors, requests = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda request: requests.append(request.url))

    def visit(route):
        page.goto(f'{BASE}/?mock=1#{route}')
        expect(page.locator('.ow-page h1')).to_be_visible()
        page.evaluate('document.fonts.ready')

    def shot(name):
        page.screenshot(path=SCREENS / f'ui-p3b-{name}.png')

    visit('owner')
    expect(page.locator('.ow-shop')).to_have_count(4)
    assert page.locator('.ow-shop').last.bounding_box()['y'] < 850
    shot('dashboard')
    page.locator('.ow-shop').first.click()
    expect(page.locator('.ow-shop')).to_have_count(1)
    page.locator('#ow-period').select_option('7d')
    expect(page.locator('.ow-head')).to_contain_text('26/11/2026')
    page.get_by_text('Xem tất cả cửa hàng').click()
    expect(page.locator('.ow-shop')).to_have_count(4)
    page.locator('#ow-period').select_option('28d')
    expect(page.locator('.ow-head')).to_contain_text('05/11/2026')
    page.locator('.ow-trend').scroll_into_view_if_needed()
    shot('trends')
    visit('owner-approvals')
    page.locator('.ow-proof summary').first.click()
    shot('approvals')
    page.get_by_role('button', name='Duyệt bước 2', exact=True).click()
    expect(page.locator('dialog[open]')).to_be_visible()
    page.keyboard.press('Escape')
    expect(page.locator('.ow-entry')).to_have_count(2)
    page.get_by_role('button',name='Duyệt bước 2',exact=True).click()
    page.get_by_role('button', name='Xác nhận duyệt',exact=True).click()
    expect(page.locator('.ow-entry')).to_have_count(1)
    page.get_by_role('button',name='Trả lại kế toán').click()
    page.locator('textarea').fill('Cần thêm căn cứ điều chỉnh.')
    page.get_by_role('button',name='Xác nhận trả lại').click()
    expect(page.locator('.ow-page')).to_contain_text('Không còn hồ sơ chờ duyệt')
    visit('owner-channels')
    shot('channels')
    page.locator('[name="answer-0"]').select_option('1')
    page.get_by_role('button', name='Cập nhật đề xuất').click()
    expect(page.locator('.ow-title').last).to_have_text('Giữ cách thu hiện tại')
    page.locator('[name="decision"]').select_option('keep')
    page.get_by_role('button',name='Lưu chiến lược').click()
    expect(page.locator('#ow-strategy')).to_contain_text('Đã chọn: Giữ cách thu hiện tại')
    page.locator('#ow-strategy').scroll_into_view_if_needed()
    shot('strategy')
    visit('owner-consent')
    shot('consent')
    page.locator('.ow-purpose button').first.click()
    page.get_by_role('button',name='Quay lại').click()
    expect(page.locator('.ow-permission h2')).to_contain_text('0 / 2')
    page.locator('.ow-purpose button').first.click()
    page.get_by_role('button',name='Tôi đồng ý cấp quyền').click()
    expect(page.locator('.ow-permission h2')).to_contain_text('1 / 2')
    page.locator('.ow-purpose button').first.click()
    page.get_by_role('button',name='Xác nhận thu hồi').click()
    expect(page.locator('.ow-permission h2')).to_contain_text('0 / 2')
    for width in [1024,390]:
        page.set_viewport_size({'width':width,'height':844})
        for route in ['owner','owner-approvals','owner-channels','owner-consent']:
            visit(route)
            assert page.evaluate('document.documentElement.scrollWidth') <= width, (route,width)
    page.locator('#ow-actor').select_option('ACC-MAI')
    expect(page.get_by_role('alert')).to_contain_text('không có quyền')
    assert not errors, errors
    assert not [url for url in requests if urlsplit(url).netloc!=urlsplit(BASE).netloc or '/api/' in url], requests
    browser.close()
    print('PASS: owner journeys, 1440/1024/390 layouts, identity denial and offline fixtures.')
