"""Non-destructive smoke test for a seeded demo server with signed sessions."""
import os
import re
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get('FINORA_WEB_URL', 'http://127.0.0.1:8080').rstrip('/') + '/'


def check_remedy(page, issue, merchant, drivers=None):
    solution = issue.locator('.rb-improve')
    source = solution.locator('.rb-kicker')
    expect(source).to_be_visible()
    response = page.request.get(BASE + f'api/merchants/MCH-{merchant}/recommendations?view=owner')
    assert response.ok
    snapshot = response.json()
    web = next(row for row in snapshot['items'] if row['channel'] == 'WEB')
    plan = web.get('verified_plan')
    if not plan:
        assert issue.get_attribute('data-verified-plan') is None
        expect(solution).not_to_contain_text(re.compile('Ngăn bỏ sót phí giao hàng|Tự cập nhật biểu phí'))
        if web.get('decision') == 'keep' and web.get('approved_rationale'):
            expect(page.locator('#oc-plan') if drivers is not None else solution).to_contain_text(web['approved_rationale'])
        else:
            expect(source).to_contain_text('Chưa có đề xuất đã duyệt')
        return
    expect(source).to_contain_text('Đề xuất AI')
    assert plan and plan['code'] == ('SHIPPING_OMITTED' if merchant == '018' else 'STALE_FEE_SCHEDULE')
    assert plan['partner'] == ('ONEPAY' if merchant == '018' else 'MOMO')
    expect(issue.locator('[data-plan-current] h3')).to_have_text(plan['current_title'])
    trial = web['process_trial']
    evidence = issue.locator('[data-plan-current] h3 + [data-plan-evidence]')
    expect(evidence).to_be_visible()
    expect(evidence.locator('.rb-sum')).to_have_text(f"{trial['amount_vnd']:,} ₫".replace(',', '.'))
    expect(evidence).to_contain_text(f"{trial['affected']}/{trial['total']} đơn")
    for field in ('current_title', 'current', 'current_effect'):
        expect(issue.locator('[data-plan-current]')).to_contain_text(plan[field])
    for field in ('title', 'owner', 'impact', 'comparison', 'tradeoff', 'measure'):
        expect(solution).to_contain_text(plan[field])
    if plan.get('vpbank'):
        expect(issue.locator('[data-plan-vpbank]')).to_contain_text(plan['vpbank'])
    else:
        expect(issue.locator('[data-plan-vpbank]')).to_have_count(0)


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
    expect(page.locator('[data-fu-export]')).to_have_count(0)
    expect(page.locator('#nav [href="#improvements"]')).to_be_visible()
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
        expect(page.locator('#oo-base .rb-channel').first).to_be_visible()
        expect(page.locator('.rb-store,[data-compare],#oc-compare,.oc-timing')).to_have_count(0)
        expect(page.locator('#oo-base .rb-channel')).to_have_count(1)
        expect(page.locator('#oo-base .oc-cost-comparison, #oo-base .rb-bank, #oo-base .vp-strip')).to_have_count(0)
        issue = page.locator('#oo-base .oc-opportunity')
        expect(issue.locator('.rb-main')).to_contain_text('OnePay' if merchant=='018' else 'MoMo')
        check_remedy(page, issue, merchant)
        if merchant == '018':
            expect(issue.locator('.rb-main')).to_contain_text('2/8 đơn')
            expect(issue.locator('.rb-main')).to_contain_text(re.compile(r'70\.000 (?:đ|₫)'))
            expect(issue.locator('.rb-main')).not_to_contain_text(re.compile(r'VPBank|EcomPay|17\.653'))
        expect(page.locator('[data-review-task],.oc-primary-task,[data-ow="refunds"]')).to_have_count(0)
        expect(page.locator('[data-adviser], [data-strategy-tracking]')).to_have_count(0)
        page.locator('.oc-plan-link[href*="/WEB/"]').click()
        drivers = page.locator('#oc-plan .oc-drivers')
        expect(drivers).to_be_visible()
        check_remedy(page, page.locator('#oc-plan .oc-opportunity'), merchant, drivers)
        expect(page.locator('#oc-plan .oc-opportunity .rb-bank')).to_have_count(0)
        fees = page.locator('#oc-plan .oc-cost-comparison')
        if merchant == '018':
            expect(fees).not_to_be_visible()
            page.locator('[data-section=compare] > summary').click()
            expect(fees.locator('.rb-main')).to_contain_text('44.717 ₫')
            expect(fees.locator('.rb-bank')).to_contain_text('VPBank · EcomPay')
            expect(fees.locator('.rb-bank')).to_contain_text('17.653 ₫')
        else:
            expect(fees).to_have_count(0)
        page.go_back()
        expect(page.locator('#oo-base .rb-channel').first).to_be_visible()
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
