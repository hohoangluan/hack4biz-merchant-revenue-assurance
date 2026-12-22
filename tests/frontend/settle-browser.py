"""An open partner payout shows every way the money fits, and the one record that settles it. No model is called.

Run with PYTHONPATH=src and FINORA_AI_MODE=off. Uses the published-case shops and a disposable database.
"""
from contextlib import ExitStack
import csv
import os
from pathlib import Path
from runpy import run_path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2] / 'datasets/sourced-cases'


def run():
    service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']
    with (ROOT / 'answers.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = {row['case_id']: row for row in csv.DictReader(f)}
    for case, heading, words in (('S38', '4 cách ghép cùng đủ tiền', 'Xin GHN bảng kê của khoản 199.600 đ'),
                                 ('S24', 'Khoản tiền chưa giải thích hết', '27.000'),
                                 ('S08', '4 cách ghép cùng đủ tiền', 'Hỏi người chuyển khoản 320.000 đ')):
        row = rows[case]
        with ExitStack() as stack:
            _, url = service(stack, as_of='2026-12-02T23:59:59+07:00', dataset=ROOT / 'package',
                             mid=row['merchant_id'], key=row['order_id'])
            browser = stack.enter_context(sync_playwright()).chromium.launch(
                headless=True, channel=os.getenv('FINORA_BROWSER', 'msedge'))
            stack.callback(browser.close)
            page = browser.new_page(viewport={'width': 1366, 'height': 900})
            page.set_default_timeout(20000)
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(url)
            who = page.get_by_role('button', name='Nguyễn Thu Mai Kế toán', exact=True)
            tab = page.locator('[data-cmd=section][data-id=proof]')
            expect(who.or_(tab).first).to_be_visible()
            page.wait_for_timeout(800)
            if who.count():
                who.click()
                expect(who).to_have_count(0)
            tab.click()
            page.locator('[data-cmd=run]:visible').click()
            panel = page.locator('.ac-settle:visible')
            expect(panel).to_contain_text(heading)
            expect(panel).to_contain_text(words)
            for width in (1366, 390):
                page.set_viewport_size({'width': width, 'height': 900})
                panel.scroll_into_view_if_needed()
                assert panel.evaluate('el => el.scrollWidth <= el.clientWidth + 1'), (case, width)
                if folder := os.getenv('FINORA_TEST_SCREENS'):
                    page.screenshot(path=Path(folder) / f'finora-settle-{case}-{width}.png', animations='disabled')
            if case == 'S08':
                page.set_viewport_size({'width': 1366, 'height': 900})
                panel.locator('[data-cmd=teach]').nth(1).click()
                dialog = page.locator('dialog.ac-dialog').last
                assert dialog.locator('[name=credit]:checked').count() == 1
                assert dialog.locator('[name=payment]:checked').count() == 1
            else:
                assert panel.locator('[data-cmd=teach]').count() == 0
            assert not errors, errors
        print(case, 'ok', flush=True)


if __name__ == '__main__':
    run()
