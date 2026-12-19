"""Exercise both principals against an isolated, freshly seeded Finora service with AI off.

python -B tests/frontend/policy-browser.py --isolated-base http://127.0.0.1:19423
This writes two synthetic contract amendments and their decisions.
"""
import argparse
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--isolated-base', required=True)
base = parser.parse_args().isolated_base.rstrip('/')
if urlsplit(base).hostname not in ('localhost', '127.0.0.1'):
    parser.error('Use a disposable local service.')
screens = os.environ.get('FINORA_TEST_SCREENS')


def screenshot(name):
    if screens:
        page.screenshot(path=Path(screens) / f'finora-policy-{name}.png')


def fits():
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    for node in page.locator('.ac-scroll, .ac-tabs, .pc-panel, dialog[open], .pc-record:visible').all():
        assert node.evaluate('el => el.scrollWidth <= el.clientWidth + 1')


def open_case(shop, key):
    page.goto(f'{base}/?principal=ACC-MAI&shop={shop}&case={key}#workspace')
    page.locator('[data-cmd=section][data-id=policy]').click()
    expect(page.locator('.pc-contract').first).to_be_visible(timeout=15000)


def fill(document, effective, penalty=False):
    page.locator('[data-policy-action=add]').click()
    form = page.locator('dialog.pc-dialog')
    form.locator('[name=document]').fill(document)
    form.locator('[name=reference]').fill('Điều 3')
    form.locator('[name=effective_from]').fill(effective)
    if penalty:
        form.locator('[name=excerpt]').fill('Dùng giờ giao khách. Khiếu nại trong 7 ngày theo lịch từ ngày lập bảng kê.')
        form.locator('[name=penalty_basis]').select_option('delivery')
        form.locator('[name=deadline_event]').select_option('settlement_date')
        form.locator('[name=deadline_days]').fill('7')
        form.locator('[name=day_type]').select_option('calendar')
    else:
        expect(form.locator('[name=penalty_basis]')).to_have_count(0)
        form.locator('[name=excerpt]').fill('Bộ phận thu hộ nhận vận đơn và bảng kê.')
        form.locator('[name=contact]').fill('Bộ phận thu hộ')
        form.locator('[name=evidence]').fill('Vận đơn\nBảng kê')
    fits()
    screenshot('form-' + effective)
    form.locator('[type=submit]').click()
    expect(form).to_have_count(0)
    expect(page.locator('.pc-panel [data-policy-status]')).to_contain_text('Đã gửi')
    expect(page.locator('.pc-amendment').filter(has_text=document).first).to_contain_text('Chờ duyệt')


def decide(document, action, reason=None):
    row = page.locator('.pc-inbox .pc-amendment').filter(has_text=document).filter(has=page.locator(f'[data-decision={action}]'))
    row.locator('summary').click()
    expect(row.locator('blockquote')).to_be_visible()
    if action == 'approve':
        expect(row.locator('.pc-facts')).to_contain_text('7 ngày theo lịch từ ngày lập bảng kê')
        expect(row.locator('.pc-preview')).to_contain_text('Nếu duyệt phụ lục này')
        expect(row.locator('.pc-preview')).to_contain_text('06/10/2026 · Đã qua hạn')
        expect(row.locator('.pc-preview')).to_contain_text('02/12/2026')
    elif action == 'reject':
        expect(row.locator('.pc-preview')).to_contain_text('Chưa xác minh được hạn phản hồi')
    else:
        expect(row.locator('.pc-preview')).to_have_count(0)
    fits()
    row.locator(f'[data-decision={action}]').evaluate('el => el.scrollIntoView({block:"center"})')
    screenshot('owner-' + action)
    row.locator(f'[data-decision={action}]').click()
    dialog = page.locator('.ow-dialog[open]')
    expect(dialog).to_contain_text(document)
    if reason:
        dialog.locator('button.primary').click()
        expect(dialog).to_be_visible()
        dialog.locator('[name=note]').fill(reason)
    with page.expect_response(lambda response: response.url.endswith('/decision')) as result:
        dialog.locator('button.primary').click()
    assert result.value.ok, result.value.status
    expect(row).to_have_count(0, timeout=15000)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
    errors, ai = [], []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('request', lambda req: ai.append(req.post_data_json) if req.url.endswith('/policy/explain') else None)
    open_case('MCH-011', 'ORD-00655')
    expect(page.locator('.pc-panel')).to_contain_text('CTR-0128')
    expect(page.locator('.pc-path')).to_contain_text('Chưa xác minh')
    fits()
    screenshot('case')
    page.locator('.pc-claim summary').first.click()
    expect(page.locator('.pc-source').first).to_be_visible()
    assert not ai
    page.locator('[data-policy-action=explain]').click()
    expect(page.locator('[data-policy-status]')).to_contain_text('Chưa có diễn giải AI', timeout=15000)
    assert ai == [{}]
    fill('Kiểm thử sàn', '2026-09-25', True)
    accountant = page
    page = browser.new_page(viewport={'width': 390, 'height': 844}, reduced_motion='reduce')
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('request', lambda req: ai.append(req.post_data_json) if req.url.endswith('/policy/explain') else None)
    open_case('MCH-018', 'ORD-00047')
    expect(page.locator('.pc-panel')).to_contain_text('CTR-0211')
    fits()
    screenshot('mobile')
    fill('Kiểm thử thu hộ', '2026-09-02')
    page.goto(f'{base}/?principal=ACC-LEHA#owner-approvals')
    expect(page.locator('.pc-inbox')).to_be_visible(timeout=15000)
    decide('Kiểm thử thu hộ', 'reject', 'Đối chiếu lại số phụ lục.')
    page.set_viewport_size({'width': 1440, 'height': 900})
    decide('Kiểm thử sàn', 'approve')
    owner, page = page, accountant
    page.locator('.pc-reload').click()
    expect(page.locator('.pc-path')).to_contain_text('Đã qua hạn')
    expect(page.locator('.pc-path')).to_contain_text('06/10/2026')
    expect(page.locator('.pc-panel')).to_contain_text('Đang áp dụng')
    expect(page.locator('.ac-dossier > .rv-side-foot')).to_contain_text('Lập lại đề xuất')
    expect(page.locator('.ac-dossier')).to_contain_text('Điều khoản áp dụng đã thay đổi')
    expect(page.locator('.pc-panel')).to_contain_text('ngày bắt đầu là ngày 0')
    screenshot('approved')
    page = owner
    page.goto(f'{base}/?principal=ACC-LEHA&shop=MCH-011#owner-approvals')
    page.locator('.pc-history > summary').click()
    decide('Kiểm thử sàn', 'retire', 'Đính chính mốc bắt đầu.')
    page = accountant
    page.set_viewport_size({'width': 320, 'height': 720})
    page.locator('.pc-reload').click()
    expect(page.locator('.pc-path')).to_contain_text('Chưa xác minh')
    expect(page.locator('.pc-panel')).to_contain_text('Đã thu hồi')
    fits()
    screenshot('retired')
    assert not errors, errors
    assert ai == [{}]
    browser.close()
    print('PASS: policy lookup, evidence, AI fallback, propose, independent decisions, expiry and mobile layouts.')
