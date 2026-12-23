"""Live: an accountant shows Finora how one transfer was recognised, and the next order is solved with it.

Run with PYTHONPATH=src, FINORA_AI_MODE=live and FINORA_DECISION2_MODE=enforce. Uses the hard-case shops and a disposable database.
"""
from contextlib import ExitStack
import csv
import os
from pathlib import Path
from runpy import run_path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2] / 'datasets/hard-cases'
WAIT = 300_000


def run():
    service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']
    with (ROOT / 'answers.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = {row['case_id']: row for row in csv.DictReader(f)}
    first, later = rows['L3a'], rows['L3b']
    credit, payment = first['answer'].split('>')
    with ExitStack() as stack:
        api, url = service(stack, as_of='2026-12-02T23:59:59+07:00', dataset=ROOT / 'package',
                           mid=first['merchant_id'], key=first['order_id'])
        browser = stack.enter_context(sync_playwright()).chromium.launch(
            headless=True, channel=os.getenv('FINORA_BROWSER', 'msedge'))
        stack.callback(browser.close)
        page = browser.new_page(viewport={'width': 1366, 'height': 900})
        page.set_default_timeout(20000)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))

        def shot(name):
            if folder := os.getenv('FINORA_TEST_SCREENS'):
                page.screenshot(path=Path(folder) / f'finora-lesson-{name}.png', animations='disabled')

        def open_case(key):
            page.goto('about:blank')
            page.goto(url.replace(first['order_id'], key))
            # The account picker is a page on the first visit and a dialog later. It may open after the case is drawn.
            who = page.get_by_role('button', name='Nguyễn Thu Mai Kế toán', exact=True)
            tab = page.locator('[data-cmd=section][data-id=proof]')
            expect(who.or_(tab).first).to_be_visible(timeout=20000)
            page.wait_for_timeout(800)
            if who.count():
                who.click()
                expect(who).to_have_count(0)
            tab.click()

        open_case(first['order_id'])
        page.locator('[data-cmd=teach]:visible').click()
        dialog = page.locator('dialog.ac-dialog').last
        dialog.locator(f'input[value="bank_statement:{credit}"]').check()
        expect(dialog.locator(f'input[value="payments:{payment}"]')).to_be_checked()
        dialog.locator('[name=note]').fill('đơn này rõ ràng mà bạn')
        shot('1-form')
        for width in (1366, 390):
            page.set_viewport_size({'width': width, 'height': 900})
            assert dialog.evaluate('el => el.scrollWidth <= el.clientWidth + 1'), width
        shot('1-form-390')
        page.set_viewport_size({'width': 1366, 'height': 900})
        dialog.locator('[type=submit]').click()
        expect(dialog.locator('.ac-feedback')).to_contain_text('?', timeout=WAIT)
        shot('2-asks-for-a-sign')
        print('vague note ->', dialog.locator('.ac-feedback').inner_text())

        dialog.locator('[name=note]').fill(
            'chốt live là khách mua lúc mình livestream, đơn đó ghi chú mã LV, còn IB là nhắn tin đặt')
        dialog.locator('[type=submit]').click()
        keep = page.locator('dialog.ac-dialog').filter(has_text='Ghi nhớ này đúng chưa?')
        expect(keep).to_be_visible(timeout=WAIT)
        print('lesson ->', keep.locator('.ac-sign-step').inner_text(), '|', keep.locator('p').first.inner_text())
        expect(keep).to_contain_text('AI tìm ra cùng kết quả với bạn')
        for width in (1366, 390):
            page.set_viewport_size({'width': width, 'height': 900})
            assert keep.evaluate('el => el.scrollWidth <= el.clientWidth + 1'), width
            shot(f'3-confirm-{width}')
        page.set_viewport_size({'width': 1366, 'height': 900})
        keep.locator('[type=submit]').click()
        expect(keep).to_have_count(0, timeout=20000)

        open_case(later['order_id'])
        page.locator('[data-cmd=run]:visible').click()
        block = page.locator('.ac-match')
        expect(block).to_be_visible(timeout=WAIT)
        block.scroll_into_view_if_needed()
        expect(block).to_contain_text('Đối soát lại')
        shot('4-next-order')
        report = api.workflow.store.get('Z4a', 'InvestigationReport', later['merchant_id'], later['order_id'])
        found = {(row['source'].split(':')[1], row['target'].split(':')[1])
                 for group in report['trace']['proposed_links'] for row in group['links']}
        assert found == {tuple(pair.split('>')) for pair in later['answer'].split('|')} and report['knowledge_used']
        print('next order ->', found, 'lesson used', len(report['knowledge_used']))
        assert not errors, errors


if __name__ == '__main__':
    run()
