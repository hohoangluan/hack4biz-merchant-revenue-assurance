"""Exercise an accountant's suggestion and the owner's acknowledgement on disposable services."""
from contextlib import ExitStack
import os
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from backend.agents import gemini_decision
from backend.agents.fake import ScriptedLLM
from backend.prevention.api import recommend


HERE = Path(__file__).resolve().parent
SCREENS = HERE.parents[1] / '.cache' / 'improvement-review'
fixtures = run_path(str(HERE / 'prevention-provenance-browser.py'))
MID, PLAN = fixtures['MID'], fixtures['shipping']['plan_vi']
SHIPPING = '[data-verified-plan][data-plan-partner="ONEPAY"][data-plan-code="SHIPPING_OMITTED"]'
NOTE = 'Em đề xuất kiểm riêng phí giao hàng trên bảng kê OnePay trước khi chốt lô từ kỳ tới.'


def capture(page, target, name):
    expect(target).to_be_visible()
    for width in (1366, 390, 320):
        page.set_viewport_size({'width': width, 'height': 900})
        page.evaluate('document.fonts.ready')
        target.scroll_into_view_if_needed()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (name, width)
        assert target.evaluate('''el => {
            const rect = el.getBoundingClientRect();
            return rect.left >= -1 && rect.right <= innerWidth + 1 && el.scrollWidth <= el.clientWidth + 1;
        }'''), (name, width)
        if width != 320:
            page.screenshot(path=SCREENS / f'{name}-{width}.png', animations='disabled')
    page.set_viewport_size({'width': 1366, 'height': 900})


def check(browser):
    with ExitStack() as stack:
        api, url = fixtures['service'](stack, mid=MID)
        base = url.split('?')[0]
        submissions = [fixtures['fixture']['KEEP'], fixtures['shipping']]
        model = ScriptedLLM({'prevention': [fixtures['submit'](**s) for s in submissions]})
        with patch.object(gemini_decision, 'score_checks', lambda data, q: dict.fromkeys(q, 0.01)):
            rows = recommend(api.workflow.store, *api.binding(MID), model)
        web = next(row for row in rows if row['channel'] == 'WEB')
        assert web['trace']['decision_review']['verdict'] == 'pass'
        assert web['process_trial']['amount_vnd'] == 70000
        assert len(model.calls) == len(submissions)
        errors = []

        def login(account, route):
            # Each new page has its own browser context, including cookies and local storage.
            page = browser.new_page(viewport={'width': 1366, 'height': 900}, reduced_motion='reduce')
            stack.callback(page.close)
            page.on('pageerror', lambda error: errors.append((account, str(error))))
            page.set_default_timeout(15000)
            assert page.request.post(base + 'api/session', data={'account_id': account}).ok
            page.goto(f'{base}?shop={MID}#{route}')
            return page

        owner = login('ACC-LEHA', 'owner-prevention')
        expect(owner.locator('#oo-base')).to_be_visible()
        byline = owner.locator('[data-suggested-by]')
        expect(byline).to_have_count(0)
        clerk = login('ACC-MAI', 'improvements')
        card = clerk.locator('#ip-channels ' + SHIPPING)
        expect(card).to_contain_text(PLAN['title'])
        expect(card).to_contain_text(PLAN['accountant'])
        send = clerk.locator('button[data-suggest-open]:visible')
        expect(send).to_have_count(1)
        expect(send).to_contain_text('Gửi chủ cửa hàng xem')
        capture(clerk, send, 'accountant')
        send.click()
        dialog = clerk.locator('dialog[data-suggest-dialog]')
        dialog.locator('textarea[name=note]').fill(NOTE)
        capture(clerk, dialog, 'accountant-preview')
        dialog.locator('button[data-suggest-send]').click()
        status = clerk.locator('[data-suggest-status]:visible')
        expect(status).to_contain_text('Đã gửi')
        clerk.reload()
        expect(status).to_contain_text('Đã gửi')
        expect(clerk.locator('button[data-suggest-open]:visible:enabled')).to_have_count(0)

        owner.reload()
        expect(byline).to_have_count(1)
        expect(byline).to_contain_text('Kế toán Nguyễn Thu Mai đề xuất')
        note = owner.locator('[data-suggest-note]')
        expect(note).to_have_text(NOTE)
        suggested = owner.locator(SHIPPING)
        expect(suggested).to_contain_text(PLAN['title'])
        expect(suggested).not_to_contain_text(PLAN['accountant'])
        seen = owner.locator('button[data-suggest-seen]')
        expect(seen).to_contain_text('Đánh dấu đã xem')
        capture(owner, note, 'owner-inbox')
        seen.click()
        expect(owner.locator('button[data-suggest-seen]:visible:enabled')).to_have_count(0)
        owner.reload()
        expect(byline).to_have_count(1)
        expect(note).to_have_text(NOTE)
        expect(owner.locator('button[data-suggest-seen]:visible:enabled')).to_have_count(0)
        clerk.reload()
        expect(status).to_contain_text('Chủ đã xem')
        capture(clerk, status, 'accountant-seen')
        assert not errors, errors
        print('PASS scripted shipping suggestion, separate sessions, reload, acknowledgement and responsive layout')


if __name__ == '__main__':
    with patch.dict(os.environ, FINORA_AI_MODE='cached', FINORA_DECISION2_MODE='enforce'), sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, channel=os.getenv('FINORA_BROWSER', 'msedge'))
        try:
            check(browser)
        finally:
            browser.close()
