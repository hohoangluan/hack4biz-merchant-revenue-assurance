"""Three isolated services. Verify that both roles show the published rule text, without any model call."""
from contextlib import ExitStack
import os
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright


HERE = Path(__file__).parent
CURRENT = ('current_title', 'current', 'current_effect')
SOLUTION = ('title', 'owner', 'impact', 'comparison', 'tradeoff', 'measure')
KEEP = ('weak_point', 'action', 'condition')
# Shop, channel, plans of the channel as partner, cause, amount and orders.
SHOPS = [
    ('MCH-018', 'WEB', [('ONEPAY', 'SHIPPING_OMITTED', '70.000 ₫', '2/8')]),
    ('MCH-011', 'WEB', [('MOMO', 'STALE_FEE_SCHEDULE', '4.264 ₫', '2/7')]),
]
service = run_path(str(HERE / 'receipts-browser.py'))['local_service']


def shot(target, name):
    if out := os.getenv('FINORA_TEST_SCREENS'):
        target.screenshot(path=Path(out) / f'{name}.png', animations='disabled')


def fits(page, target, name):
    for width in (1366, 390, 320):
        page.set_viewport_size({'width': width, 'height': 900})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (name, width)
        assert target.evaluate('el => el.scrollWidth <= el.clientWidth + 1'), (name, width)
        if width != 320:
            shot(target, f'{name}-{width}')
    page.set_viewport_size({'width': 1366, 'height': 900})


def check_plan(card, plan, amount, orders, accountant):
    title = card.locator('[data-plan-current] h3')
    assert title.text_content() == plan['current_title']
    current = card.locator('[data-plan-current]').inner_text()
    assert current.count(orders + ' đơn') >= 1 and amount.split()[0] in current
    for field in (*CURRENT, *SOLUTION):
        assert plan[field] in card.text_content(), field
    kicker = card.locator('.rb-improve .rb-kicker').first
    expect(kicker).to_contain_text('Đề xuất theo quy tắc')
    expect(card.locator('[data-plan-vpbank] p')).to_have_text(plan['vpbank'])
    expect(card.locator('[data-accountant-step]')).to_have_count(int(accountant))
    if accountant:
        assert plan['accountant'] in card.text_content()
    left, right = (card.locator(name).bounding_box() for name in ('.rb-main', '.rb-improve'))
    assert right['x'] >= left['x'] + left['width'] - 1


def check_keep(card, item):
    expect(card).to_have_count(1)
    expect(card).to_contain_text('Giữ có điều kiện')
    for field in KEEP:
        expect(card).to_contain_text(item['keep_review'][field])
    if day := item['keep_review']['review_on']:
        expect(card).to_contain_text('/'.join(reversed(day.split('-'))))
    # The VPBank answer is shown once per channel: in the plan, or here.
    expect(card.locator('[data-plan-vpbank]')).to_have_count(0 if item['verified_plan'] else 1)


def check(browser, mid, channel, plans):
    with ExitStack() as stack:
        _, url = service(stack, mid=mid)
        base = url.split('?')[0]
        errors = []

        def login(account, route):
            page = browser.new_page(viewport={'width': 1366, 'height': 900}, reduced_motion='reduce')
            stack.callback(page.close)
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.set_default_timeout(10000)
            assert page.request.post(base + 'api/session', data={'account_id': account}).ok
            page.goto(f'{base}?shop={mid}#{route}')
            return page

        owner, clerk = login('ACC-LEHA', 'owner-prevention'), login('ACC-MAI', 'improvements')
        endpoint = f'{base}api/merchants/{mid}/recommendations'
        view = owner.request.get(endpoint + '?view=owner').json()
        public = {row['channel']: row for row in view['items']}
        full = {row['channel']: row for row in clerk.request.get(endpoint).json()['recommendations']}
        assert set(public) == set(full) and all(row['source'] == 'rules' for row in full.values())

        overview, channels = owner.locator('#oo-base'), clerk.locator('#ip-channels')
        kept = overview.locator('[data-kept-channels]')
        for row in public.values():
            expect(kept).to_contain_text(row['keep_review']['weak_point'])
        expect(channels.locator('[data-keep-review]')).to_have_count(len(full))
        for page, target in ((owner, overview), (clerk, channels)):
            expect(target).not_to_contain_text('Đề xuất AI')
            fits(page, target, f'{mid}-{"owner" if page is owner else "accountant"}')
        for partner, code, amount, orders in plans:
            select = f'[data-plan-partner="{partner}"][data-plan-code="{code}"]'
            published = {p['verified_plan']['code']: p['verified_plan'] for p in full[channel]['issue_plans']}[code]
            expect(overview.locator(select)).to_have_count(1)
            check_plan(channels.locator(select), published, amount, orders, True)

        for name, row in public.items():
            owner.goto(f'{base}?shop={mid}#owner-prevention/{name}/plan')
            detail = owner.locator('#oc-plan')
            check_keep(detail.locator('[data-keep-review]'), row)
            expect(detail.locator('[data-verified-plan]')).to_have_count(len(row['issue_plans']))
            fits(owner, detail, f'{mid}-{name}-plan')
        owner.goto(f'{base}?shop={mid}#owner-prevention/{channel}/plan')
        for partner, code, amount, orders in plans:
            card = detail.locator(f'[data-plan-partner="{partner}"][data-plan-code="{code}"]')
            check_plan(card, public[channel]['issue_plans'][0]['verified_plan'], amount, orders, False)

        # The new answer is effective in the same command. No pending state, no retry.
        detail.locator('[data-section=decision] > summary').click()
        detail.locator('.oc-constraints summary').click()
        detail.locator('#ow-context [name="answer-0"]').select_option(label='Không')
        detail.locator('#ow-context button').click()
        expect(detail.locator('[data-verified-plan]')).to_have_count(0)
        expect(detail.locator('[data-keep-review]')).to_be_visible()
        assert not errors, errors
        print('PASS channel review', mid, flush=True)


if __name__ == '__main__':
    def refuse(*_, **__):
        raise AssertionError('a model was called')

    with patch.dict(os.environ, FINORA_AI_MODE='live', FINORA_DECISION2_MODE='enforce'), \
            patch('backend.agents.llm.provider_request', refuse), \
            patch('backend.agents.gemini_decision.score_checks', refuse), sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, channel=os.getenv('FINORA_BROWSER', 'msedge'))
        for shop in SHOPS:
            check(browser, *shop)
        browser.close()
