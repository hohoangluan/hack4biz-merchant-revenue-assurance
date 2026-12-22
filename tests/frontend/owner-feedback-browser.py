"""Run with PYTHONPATH=src. Exercise the owner workflows in disposable local services only."""
import base64
from contextlib import ExitStack
import os
from pathlib import Path
import re
from runpy import run_path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from backend.resolution.api import sync_cases


def no_accounting_shortcuts(page):
    expect(page.locator('[data-review-task], .oc-assign, .oc-review, [data-ow=review-goal], '
                        '[data-ow=refunds], [data-section=others]')).to_have_count(0)


def web_opportunity(page, partner, amount):
    expect(page.locator('#oo-base')).to_be_visible()
    no_accounting_shortcuts(page)
    cards = page.locator('#oo-base .rb-channel')
    web = cards.filter(has=page.locator('a.oc-plan-link[href*="/WEB/plan"]'))
    expect(web).to_be_visible()
    expect(web.locator('.rb-main')).to_contain_text(partner)
    expect(web.locator('.rb-main')).to_contain_text(amount)
    for card in cards.all():
        expect(card.locator('.rb-main')).to_contain_text(re.compile(r'\d[\d.]*\s*₫'))
        expect(card.locator('.rb-improve')).to_be_visible()
        expect(card.locator('.rb-improve')).to_contain_text(re.compile(r'\S+'))
        expect(card.locator('a.oc-plan-link')).to_have_text('Xem phân tích')


def seed_clerk_review(page, base, mid):
    """Exercise the separate follow-up inbox without adding a work queue to the owner view."""
    path = f'{base}api/merchants/{mid}/recommendations'
    response = page.request.get(path + '?view=owner')
    assert response.ok
    recs = response.json()
    web = next(item for item in recs['items'] if item['channel'] == 'WEB')
    task = next(t for t in web['review_priorities'] if 'STL-00295' in t['batch_ids'])
    assert 'STL-00877' in task['batch_ids']
    assigned = page.request.post(path + '/assign', data=dict(
        task_id=task['task_id'], version=0, expected_version=recs['version'], release_id=recs['release_id'],
        recipient='ACC-MAI', due='2026-12-05'))
    assert assigned.ok and assigned.json()['recipient'] == 'ACC-MAI'


def run():
    with ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ, FINORA_AI_MODE='off', FINORA_DECISION2_MODE='off'))
        service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']
        playwright = stack.enter_context(sync_playwright())
        browser = playwright.chromium.launch(headless=True, channel=os.getenv('FINORA_BROWSER', 'msedge'))
        stack.callback(browser.close)
        page = browser.new_page(viewport={'width':390, 'height':844}, reduced_motion='reduce')
        page.set_default_timeout(18000)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))

        def widths(name, element):
            for width in (1366, 390, 320):
                page.set_viewport_size({'width':width, 'height':844})
                element.scroll_into_view_if_needed()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (name, width)
                if out := os.environ.get('FINORA_TEST_SCREENS'):
                    page.screenshot(path=Path(out) / f'owner-{name}-{width}.png', animations='disabled')
                assert element.evaluate('el => el.scrollWidth <= el.clientWidth + 1'), (name, width,
                    element.evaluate("el => [...el.querySelectorAll('*')].filter(c=>c.getBoundingClientRect().right>el.getBoundingClientRect().right+1).map(c=>[c.className,c.tagName,c.offsetWidth])"))
            page.set_viewport_size({'width':390, 'height':844})

        for mid in ('MCH-018', 'MCH-011'):
            api, url = service(stack, mid=mid)
            store = api.workflow.store
            ctx, release = api.binding(mid)
            sync_cases(store, release)
            base = url.split('?')[0]
            assert page.request.post(base+'api/session', data={'account_id':'ACC-LEHA'}).ok
            owner = base + '?shop=' + mid
            if mid == 'MCH-018':
                page.goto(owner + '&period=28d#owner')
                expect(page.locator('.op-received strong')).to_have_text('1.802.268 ₫')
                # The owner overview has no bank reconciliation; channel chart sits beside the trend.
                expect(page.locator('.ow-statement')).to_have_count(0)
                page.set_viewport_size({'width':1366, 'height':844})
                trend, channels = (card.bounding_box() for card in page.locator('.op-charts > .ow-card').all())
                assert channels['x'] >= trend['x'] + trend['width'] + 8, (trend, channels)
                widths('charts', page.locator('.op-charts'))
                page.locator('#ow-period').select_option('7d')
                expect(page.locator('.op-received strong')).to_have_text('240.175 ₫')
                # Progress lives on its own page only; the overview has no copy of it.
                expect(page.locator('.ow-work-counts')).to_have_count(0)
                page.locator('.nav-link[href="#owner-progress"]').click()
                expect(page.locator('.ow-head h1')).to_have_text('Tiến độ xử lý')
                work = page.locator('.ow-work')
                expect(work).to_contain_text('02/09/2026')
                total = work.locator('[data-work]').count()
                work.locator('[data-work-filter=state]').select_option('done')
                expect(work.locator('[data-work]:visible')).to_have_count(0)
                expect(work.locator('[data-work-shown]')).to_have_text('Không có hồ sơ khớp bộ lọc.')
                work.locator('[data-work-filter=state]').select_option('')
                expect(work.locator('[data-work]:visible')).to_have_count(total)
                widths('work', work)
                # One store in this service, so there is nothing to choose between.
                expect(page.locator('[data-work-store]')).to_have_count(0)
                page.goto(owner + '#owner-stores')
                page.locator('#os-detail .os-improve').click()
                expect(page).to_have_url(re.compile(r'shop=MCH-018.*#owner-prevention$'))
                web_opportunity(page, 'OnePay', '70.000 ₫')
                expect(page.locator('.oo-fees,.oo-growth,.oi-impact')).to_have_count(0)
                widths('overview', page.locator('#oo-base'))
                page.goto(owner + '#owner-prevention/WEB/fees')
                expect(page).to_have_url(owner + '#owner-prevention/WEB/plan')
                expect(page.locator('#oc-plan')).not_to_contain_text('Kịch bản giả định')
                no_accounting_shortcuts(page)
                web = page.locator('#oc-plan [data-verified-plan]')
                expect(web.locator('.rb-main')).to_contain_text('OnePay')
                expect(web.locator('.rb-main')).to_contain_text('70.000 ₫')
                expect(web.locator('.rb-improve')).to_be_visible()
                widths('solution', web)
                page.locator('[data-section=timing] > summary').click()
                expect(page.locator('details[data-section=timing][open]')).to_be_visible()
                seed_clerk_review(page, base, mid)
                page.reload()
                expect(web).to_be_visible()
                no_accounting_shortcuts(page)
                clerk = browser.new_page(viewport={'width':390, 'height':844}, reduced_motion='reduce')
                assert clerk.request.post(base+'api/session', data={'account_id':'ACC-MAI'}).ok
                clerk.goto(owner + '#followup')
                received = clerk.locator('[data-dw-improvements]')
                expect(received).to_contain_text('STL-00295')
                expect(received).to_contain_text('STL-00877')
                expect(received).to_contain_text('05/12/2026')
                assert clerk.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                clerk.close()
                page.locator('[data-section=compare] > summary').click()
                rail = page.locator('details.oc-rail').filter(has_text='OnePay').first
                expect(rail).to_contain_text('6/8 đơn')
                if not rail.evaluate('el => el.open'):
                    rail.locator('summary').first.click()
                quote = rail.locator('.oc-quote:has(form[data-quote])')
                quote.locator('summary').click()
                fields = dict(on='2026-12-02', domestic='75', fee='1', foreign='2', integration='1000', lookup='2000', days='2')
                for field, value in fields.items():
                    rail.locator(f'[name={field}]').fill(value)
                expect(rail.locator('output')).to_contain_text('14.817 ₫')
                expect(rail.locator('output')).to_contain_text('Chưa đủ điều kiện')
                for field in ('trace', 'acceptance'):
                    rail.locator(f'[name={field}]').select_option('yes')
                expect(rail.locator('output')).to_contain_text('Kết quả mô phỏng')
                expect(rail.locator('output')).not_to_contain_text('Có thể thử')
                widths('quote', quote)
                page.reload()
                expect(rail.locator('[name=fee]')).to_have_value('')
                expect(rail.locator('output')).to_contain_text('Cần ngày báo giá')
                page.locator('[data-section=decision] > summary').click()
                page.locator('.oc-constraints summary').click()
                page.locator('#ow-context [name="answer-0"]').select_option(label='Không')
                page.locator('#ow-context button').click()
                expect(page.locator('#oc-plan [data-keep-review]')).to_contain_text('Giữ có điều kiện')
                expect(page.locator('#oc-plan [data-verified-plan]')).to_have_count(0)
                page.locator('.oo-back').click()
                expect(page.locator('[data-kept-channels]')).to_contain_text('Giữ có điều kiện · 2 kênh')
                expect(page.locator('.rb-channel')).to_have_count(0)
                page.locator('.oc-settings summary').click()
                page.locator('.oc-settings a[href*="/WEB/plan"]').click()
                expect(page.locator('#ow-context [name="answer-0"] option:checked')).to_have_text('Không')
                continue

            page.goto(owner + '#owner-prevention')
            web_opportunity(page, 'MoMo', '4.264 ₫')
            page.goto(owner + '#owner-prevention/WEB/growth')
            expect(page).to_have_url(owner + '#owner-prevention/WEB/plan')
            drivers = page.locator('#oc-plan .oc-drivers')
            expect(drivers).to_be_visible()
            expect(drivers).to_contain_text('MoMo')
            expect(drivers).to_contain_text('4.264 ₫')
            expect(drivers).not_to_contain_text('100.000 ₫')
            no_accounting_shortcuts(page)
            widths('priority', drivers)
            decision = page.locator('details[data-section=decision]')
            decision.locator(':scope > summary').click()
            context = page.locator('#ow-context')
            goal = context.locator('select').filter(has_text='Giảm công đối soát')
            goal.select_option(label='Giảm công đối soát')
            context.locator('button').click()
            expect(page.locator('details[data-section=decision]:not([open])')).to_have_count(1)
            expect(page.locator('#oc-plan')).to_contain_text('MoMo')
            expect(page.locator('#oc-plan')).to_contain_text('4.264 ₫')
            no_accounting_shortcuts(page)
            # A saved choice alone cannot start measurement. Confirm a date and scope separately.
            decision.locator(':scope > summary').click()
            expect(goal.locator('option:checked')).to_have_text('Giảm công đối soát')
            strategy = page.locator('#ow-strategy')
            strategy.locator('select').select_option(index=1)
            strategy.locator('button').click()
            expect(strategy).to_contain_text('Đã chọn')
            tracking = page.locator('details[data-section=tracking]')
            tracking.locator(':scope > summary').click()
            trial = tracking.locator('.st-panel')
            expect(trial).to_contain_text('Chưa có ngày bắt đầu được xác nhận')
            trial.locator('[name=start]').fill('2026-11-07')
            trial.locator('[data-st-compare] button').click()
            trial.locator('[data-st-start] input').check()
            trial.locator('[data-st-start] button').click()
            expect(trial.locator('.st-result')).to_contain_text('Đã bắt đầu')
            expect(trial).not_to_contain_text('Đã cập nhật từ dữ liệu mới nhập')
            sample = ('Mã dòng sao kê;Mã cửa hàng;Ngày hạch toán;Số tiền;Mã tham chiếu\n'
                      'BB-900;MCH-011;02/12/2026;60.000;INCOMING-A\n')
            data = dict(source='bank_statement', data=base64.b64encode(sample.encode()).decode())
            endpoint = base + 'api/merchants/' + mid + '/source-import/'
            data['mapping'] = page.request.post(endpoint + 'inspect', data={'file':data}).json()['mapping']
            body = dict(files=[data], cutoff='2026-12-02', release_id=release.release_id)
            preview = page.request.post(endpoint + 'preview', data=body).json()
            assert page.request.post(endpoint + 'apply', data=dict(body, confirm=True, preview_id=preview['preview_id'])).json()['applied']
            # Imported lines must not bring the reconciliation block back on the overview.
            page.goto(owner + '&period=1d#owner')
            expect(page.locator('.op-charts')).to_be_visible()
            expect(page.locator('.ow-statement')).to_have_count(0)
            page.goto(owner + '#owner-prevention/WEB/plan')
            tracking.locator(':scope > summary').click()
            expect(trial).to_contain_text('Đã cập nhật từ dữ liệu mới nhập')
            widths('monitoring', trial.locator('.st-result'))
        assert not errors, errors
        print('PASS: owner overview, COD, clerk follow-up, owner solutions, channel priorities, quote and trial data.')


if __name__ == '__main__':
    run()
