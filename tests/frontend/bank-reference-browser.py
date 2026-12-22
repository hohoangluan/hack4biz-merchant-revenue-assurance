"""Check public tariff examples on an isolated storefront via the three local services."""
from contextlib import ExitStack
import os
from pathlib import Path
import re
from runpy import run_path

from playwright.sync_api import expect, sync_playwright

OUT = Path('.cache/bank-reference')
OUT.mkdir(exist_ok=True, parents=True)
os.environ.update(FINORA_AI_MODE='off', FINORA_DECISION2_MODE='enforce')
local_service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']


def check_opportunity(board, mid):
    expect(board).to_have_count(1)
    current = board.locator('.rb-main')
    solution = board.locator('.rb-improve')
    expect(solution).to_be_visible()
    expect(solution).to_contain_text('Đề xuất theo quy tắc')
    expect(solution).not_to_contain_text('Đề xuất AI')
    # The public tariff stays out of the plan. Only the incumbent's own fee is a figure to beat.
    expect(board.locator('[data-plan-vpbank]')).to_contain_text('Cần báo giá')
    expect(board.locator('.rb-bank, .oc-cost-comparison, .vp-strip, [data-vp-sample]')).to_have_count(0)
    expect(board).not_to_contain_text(re.compile(r'17\.653|27\.064'))
    if mid == 'MCH-018':
        expect(current).to_contain_text('OnePay')
        expect(current).to_contain_text('70.000 ₫ ở 2/8 đơn')
        expect(current).to_contain_text('2 lô thanh toán')
        expect(current).to_contain_text('8/8 đơn')
        expect(current).to_contain_text('6/8 đơn')
        expect(current).not_to_contain_text('2.042 ₫')
    else:
        expect(current).to_contain_text('MoMo')
        expect(current).to_contain_text('Lệch sổ 4.264 ₫')
        expect(current).not_to_contain_text('100.000 ₫')


def check_pair_layout(board, second, width):
    assert board.evaluate('(el)=>el.scrollWidth<=el.clientWidth+1')
    left = board.locator('.rb-main').bounding_box()
    right = board.locator(second).bounding_box()
    if width <= 390:
        assert right['y'] >= left['y'] + left['height'] - 1
    else:
        assert right['x'] >= left['x'] + left['width'] - 1


def check(browser, mid, channels):
    with ExitStack() as stack:
        api, url = local_service(stack, mid=mid)
        base = url.split('?')[0]
        api.workflow.recommend(*api.binding(mid))
        page = browser.new_page(viewport=dict(width=1366, height=900))
        stack.callback(page.close)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)[:100]))
        page.set_default_timeout(12000)
        assert page.request.post(base+'api/session', data={'account_id':'ACC-LEHA'}).ok
        endpoint = base+'api/merchants/'+mid+'/recommendations'
        raw = page.request.get(endpoint).json()['recommendations']
        print(mid, [(r['channel'],r.get('focus_segment')) for r in raw], flush=True)
        for channel in channels:
            row = next(r for r in raw if r['channel']==channel)
            page.goto(base+'?shop='+mid+'#owner-prevention/'+channel+'/plan')

            plan = page.locator('#oc-plan')
            plan.wait_for()
            expect(plan.locator('[data-review-task],.oc-assign,.oc-review')).to_have_count(0)
            slug = channel if channel != 'WEB' or mid=='MCH-011' else 'ONEPAY'
            fees = plan.locator('.oc-cost-comparison')
            expect(fees).to_have_count(1 if slug == 'ONEPAY' else 0)
            if channel == 'WEB':
                issue = plan.locator('[data-verified-plan]')
                check_opportunity(issue, mid)
                check_pair_layout(issue, '.rb-improve', 1366)
                if slug == 'ONEPAY':
                    expect(fees).not_to_be_visible()
                    plan.locator('[data-section=compare] > summary').click()
                board = fees if slug == 'ONEPAY' else issue
            else:
                expect(plan.locator('[data-verified-plan]')).to_have_count(0)
                expect(plan.locator('[data-keep-review] [data-plan-vpbank]')).to_be_visible()
                plan.locator('[data-section=compare] > summary').click()
                board = plan.locator('details.oc-rail').filter(has_text='Shopee' if channel == 'SHOPEE' else 'SmartPOS').first
                board.locator('summary').first.click()
            page.wait_for_timeout(240)
            clip_style = '.topbar,.skip,.mobile-nav { visibility:hidden !important; }'
            board.screenshot(path=OUT/(slug+'.png'),style=clip_style)
            if slug=='ONEPAY':
                check_pair_layout(fees, '.rb-bank', 1366)
                current = fees.locator('.rb-main')
                panel = fees.locator('.rb-bank')
                expect(current).to_contain_text('OnePay')
                expect(current).to_contain_text('44.717 ₫')
                expect(panel).to_contain_text('VPBank · EcomPay')
                expect(panel).to_contain_text('17.653 ₫')
                expect(panel).to_contain_text('27.064 ₫')
                expect(fees).not_to_contain_text('70.000 ₫')
                assert '54.128' not in board.inner_text()
                board.locator('.vp-strip summary').click()
                expect(board.locator('.vp-cases')).to_contain_text('Tốn thêm 9.411 ₫–13.715 ₫')
                board.locator('.vp-strip summary').click()
            if channel == 'SHOPEE':
                ref = row['vpbank_alternative']['fee_reference']
                assert ref['scope'] == 'web_card' and row['vpbank_alternative']['vpbank_fee_bps']['value'] is None
                expect(board).to_contain_text('15.000 ₫')
                expect(board.locator('[data-quote]')).to_have_count(0)
                expect(board).to_contain_text('0,7% + 1.500 ₫')
                expect(board).to_contain_text('1,4–1,6% + 3.000 ₫')
                board.locator('.vp-more summary').click()
                amount = board.locator('[data-vp-sample]')
                expect(board.locator('.vp-result')).to_contain_text('5.000 ₫')
                amount.fill('1000000')
                expect(board.locator('.vp-result')).to_contain_text('8.500 ₫')
                expect(board.locator('.vp-result')).to_contain_text('17.000 ₫–19.000 ₫')
                expect(board).to_contain_text('T+1')
                expect(board.locator('a').first).to_have_attribute('href',ref['url'])
                page.wait_for_timeout(400)
                board.screenshot(path=OUT/'SHOPEE-fees.png',style=clip_style)
                amount.fill('-1')
                expect(board.locator('.vp-result')).to_contain_text('Nhập số tiền')
                board.locator('.vp-more summary').click()
            if channel == 'POS':
                expect(page.locator('.ow-bank.oc-alt')).to_contain_text('SmartPOS')
                expect(page.locator('.ow-bank.oc-alt')).to_contain_text('1,2–2,2%')
            for width in (390,320):
                page.set_viewport_size(dict(width=width, height=844))
                page.wait_for_timeout(220)
                assert board.evaluate('(el)=>el.scrollWidth<=el.clientWidth+1')
                if channel == 'WEB':
                    check_pair_layout(issue, '.rb-improve', width)
                if slug=='ONEPAY':
                    check_pair_layout(fees, '.rb-bank', width)
                assert page.locator('body').evaluate('(el)=>el.scrollWidth<=innerWidth+1')
                if width==390:
                    board.screenshot(path=OUT/(slug+'-mobile.png'),style=clip_style)
            page.set_viewport_size(dict(width=1366, height=900))
        page.goto(base+'?shop='+mid+'#owner-prevention')
        expect(page.locator('#oo-base .rb-channel')).to_have_count(1)
        expect(page.locator('#oo-base .oc-cost-comparison, #oo-base .rb-bank, #oo-base .vp-strip')).to_have_count(0)
        issue = page.locator('#oo-base .oc-opportunity')
        check_opportunity(issue, mid)
        expect(page.locator('#oo-base .oc-plan-link')).to_have_attribute('href','#owner-prevention/WEB/plan')
        expect(page.locator('.rb-store,[data-compare],#oc-compare,.oc-timing')).to_have_count(0)
        expect(page.locator('[data-review-task], .oc-primary-task,.oc-first,.oc-review')).to_have_count(0)
        for width in (320,390,1366):
            page.set_viewport_size(dict(width=width,height=900))
            page.wait_for_timeout(180)
            check_pair_layout(issue, '.rb-improve', width)
            assert page.locator('body').evaluate('(el)=>el.scrollWidth<=innerWidth+1')
            if width==390:
                page.screenshot(path=OUT/(mid+'-overview-mobile.png'))
        page.wait_for_timeout(400)
        page.screenshot(path=OUT/(mid+'-overview.png'))
        assert not errors, errors


if __name__ == '__main__':
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, channel=os.getenv('FINORA_BROWSER', 'msedge'))
        check(browser, 'MCH-011', ['SHOPEE','WEB'])
        check(browser, 'MCH-018', ['POS','WEB'])
        browser.close()
    print('Bank reference checks passed')
