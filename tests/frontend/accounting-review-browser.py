"""Two accountant sessions, synthetic payment files and two bank top-ups in a disposable stack."""
from base64 import b64encode
from contextlib import ExitStack
import os
from pathlib import Path
from runpy import run_path

from playwright.sync_api import expect, sync_playwright

from backend.common.paths import REPO


MID, ORDER, BATCH = 'MCH-901', 'ORD-80019', 'BATCH-STL-80025'
SCENARIOS = REPO / 'datasets/merchant-scenarios'
FILES = SCENARIOS / 'accounting'


def check_layout(page, label):
    for width in (1366, 390, 320):
        page.set_viewport_size(dict(width=width, height=880))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (width, label)
        assert page.locator('.ac-scroll:visible, .ac-transfer:visible, dialog[open]').evaluate_all(
            'els => els.every(el => el.scrollWidth <= el.clientWidth + 1)'), (width, label)
        if output := os.environ.get('FINORA_TEST_SCREENS'):
            page.screenshot(path=Path(output) / f'finora-{label}-{width}.png', animations='disabled')
    page.set_viewport_size(dict(width=1366, height=880))


def run():
    os.environ.update(FINORA_AI_MODE='off', FINORA_DECISION2_MODE='off', FINORA_POLICY_PROCEDURE_CHECKS='0')
    service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']
    with ExitStack() as stack:
        api, url = service(stack, dataset=SCENARIOS / 'package', mid=MID, key=ORDER)
        base = url.split('?')[0]
        merchant = f'{base}api/merchants/{MID}/'
        errors = []
        browser = stack.enter_context(sync_playwright()).chromium.launch(
            channel=os.getenv('FINORA_BROWSER', 'msedge'), headless=True)
        stack.callback(browser.close)

        def session(actor):
            page = browser.new_page(viewport=dict(width=1366, height=880), reduced_motion='reduce')
            page.set_default_timeout(30000)
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
            response = page.request.post(base + 'api/session', data=dict(account_id=actor))
            assert response.ok and response.json()['principal']['roles'][MID] == 'accountant'
            return page

        def request(path, body=None):
            response = (mai.request.get(merchant + path) if body is None else
                        mai.request.post(merchant + path, data=body))
            assert response.ok, (path, response.status)
            return response.json()

        def top_up(number, amount):
            day = f'2026-12-0{number+2}'
            header = 'statement_line_id,merchant_id,booking_date,amount_vnd,bank_ref,end_to_end_id'
            csv = f'{header}\nTOP-{number},{MID},{day},{amount},ADJ-{number},E2ESTL80025\n'
            item = dict(source='bank_statement', complete=True,
                        data=b64encode(csv.encode()).decode(), mapping={s:i for i,s in enumerate(header.split(','))})
            body = dict(files=[item], cutoff=day, release_id=request('workspace')['release_id'])
            preview = request('source-import/preview', body)
            assert preview['can_apply'], preview
            assert request('source-import/apply', dict(body, preview_id=preview['preview_id'], confirm=True))['applied']

        mai = session('ACC-MAI')
        mai.goto(base + f'?shop={MID}#policy-sources')
        library = mai.locator('[data-policy-library]')
        library.get_by_role('button', name='Dữ liệu', exact=True).click()
        upload = library.locator('[name=workbook]')
        feedback = library.locator('[data-upload-feedback]')
        before = api.db.active_release(MID)
        upload.set_input_files(FILES / 'replayed-payment.csv')
        expect(feedback).to_contain_text('Xác minh trùng dữ liệu', timeout=30000)
        expect(feedback).to_contain_text('TXN-800034')
        feedback.locator('button').first.click()
        expect(library.locator('[data-ol-open]')).to_have_count(1, timeout=15000)
        library.locator('[data-ol-open]').click()
        dialog = mai.locator('dialog[open]')
        expect(dialog).to_contain_text('TXN-800034')
        expect(dialog).not_to_contain_text('PAY-REPLAY')
        dialog.get_by_role('button', name='Đóng').click()
        assert before == api.db.active_release(MID)
        assert ORDER not in {row['case_key'] for row in request('workspace')['queue']}

        upload.set_input_files(FILES / 'distinct-payments.csv')
        link = feedback.get_by_role('link', name='Kiểm tra hoàn lần thu thừa · ' + ORDER)
        expect(link).to_be_visible(timeout=30000)
        expect(upload).to_be_enabled(timeout=30000)
        link.click()
        panel = mai.locator('#ac-panel-summary')
        expect(panel).to_contain_text('TXN-EXTRA', timeout=30000)
        expect(panel).to_contain_text('TXN-800034')
        expect(panel.locator('.os-payment').filter(has_text='Lần thu thừa')).to_contain_text('PAY-EXTRA')
        expect(panel.locator('.rc-summary')).to_contain_text('364.470')
        row = mai.locator(f'.ac-rows [data-cmd=case][data-id="{ORDER}"]')
        expect(row).to_contain_text('364.470')
        expect(row).to_contain_text('Kiểm tra hoàn')
        queue = request('workspace')['queue']
        assert [row['amount_at_stake_vnd'] for row in queue if row['case_key'] == ORDER] == [364470]
        before = api.db.active_release(MID)
        panel.locator('[data-cmd=receipts]').first.click()
        dialog.locator('input[type=file]').set_input_files(FILES / 'unlinked-refund.csv')
        dialog.locator('.rc-submit').click()
        expect(dialog).to_contain_text('RF-120')
        expect(dialog).to_contain_text('PAY-EXTRA')
        expect(dialog).to_contain_text('Mã hoàn chưa gắn')
        expect(dialog.locator('.rc-submit')).to_be_disabled()
        assert before == api.db.active_release(MID)
        check_layout(mai, 'unlinked-refund')
        dialog.locator('input[type=file]').set_input_files(FILES / 'linked-refund.csv')
        dialog.locator('.rc-submit').click()
        expect(dialog.locator('.rc-submit')).to_have_text('Xác nhận cập nhật', timeout=15000)
        dialog.locator('.rc-submit').click()
        expect(dialog).to_contain_text('Đã cập nhật chứng từ', timeout=30000)
        mai.goto(url)
        expect(panel.locator('.rc-summary')).to_contain_text('Đang chờ hoàn', timeout=30000)
        expect(panel).to_contain_text('RF-120')
        expect(row).to_contain_text('Chờ hoàn')
        expect(mai.locator('.rv-side-foot [data-cmd=execute], .rv-side-foot [data-cmd=refund-preview]')).to_have_count(0)

        path = f'cases/{BATCH}/'
        plan = request(path + 'propose', {})['proposal']
        request(path + 'disposition', dict(disposition='confirmed',
                                           release_id=request(path + 'workspace')['case']['release_id']))
        request(f"proposals/{plan['proposal_id']}/approve", dict(version=plan['version']))
        request(path + 'handoff', dict(version=plan['version'], proposal_id=plan['proposal_id']))
        request(path + 'progress', dict(status='partner_acknowledged', partner_reference='B06-101'))
        top_up(1, 20000)
        mai.goto(url.replace(ORDER, BATCH))
        mai.locator('.rv-side-foot [data-cmd=progress]').click()
        dialog.locator('[name=status]').select_option('partner_reported_paid')
        dialog.locator('[name=partner_reference]').fill('B06-102')
        dialog.locator('[name=credit_ref]').select_option('bank_statement:TOP-1')
        dialog.locator('[type=submit]').click()
        expect(panel.locator('.ac-transfer')).to_contain_text('B06-102', timeout=30000)
        assert request(path + 'workspace')['case']['amount_at_stake_vnd'] == 7000
        top_up(2, 7000)
        khoa = session('ACC-KHOA')
        khoa.goto(url.replace(ORDER, BATCH))
        updates = khoa.locator('#ac-panel-summary .ac-transfer article')
        expect(updates).to_have_count(2, timeout=30000)
        specific = updates.filter(has_text='B06-102')
        specific.locator('summary').click()
        expect(specific).to_contain_text('20.000')
        expect(specific).not_to_contain_text('TOP-2')
        check_layout(khoa, 'partner-trace')
        for ref, expected in [('settlements:STL-80025','Thực chi cả lô'),
                              ('settlement_lines:STL-80025-002','180.000'), ('bank_statement:TOP-1','20.000')]:
            specific.locator(f'[data-ref="{ref}"]').click()
            proof = khoa.locator('dialog[open]')
            expect(proof).to_contain_text(expected)
            proof.locator('.ac-close').click()
        general = updates.filter(has_text='B06-101')
        general.locator('summary').click()
        expect(general).to_contain_text('TOP-2')
        assert request(path + 'workspace')['status'] == 'resolved'
        assert not errors, errors
        print('MCH-901, two sessions, repeated vs distinct equal charges, unlinked receipt blocked, '
              'pending 364470, exact 20000 credit on B06-102, all three source dialogs and three widths passed.')


if __name__ == '__main__':
    run()
