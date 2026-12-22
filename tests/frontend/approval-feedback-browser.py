"""Two real sessions on a disposable stack. Deterministic rules run, no model calls."""
from contextlib import ExitStack
import os
from pathlib import Path
from runpy import run_path

from playwright.sync_api import expect, sync_playwright

from backend.common.paths import REPO

service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']
ROOT = REPO / 'datasets/merchant-scenarios'
MID, KEY = 'MCH-901', 'ORD-80006'


def run():
    os.environ.update(FINORA_AI_MODE='off', FINORA_DECISION2_MODE='off')
    with ExitStack() as stack:
        _, url = service(stack, dataset=ROOT / 'package', mid=MID, key=KEY)
        base = url.split('?')[0]
        merchant = f'{base}api/merchants/{MID}'
        case = f'{merchant}/cases/{KEY}'
        errors = []
        browser = stack.enter_context(sync_playwright()).chromium.launch(
            channel=os.getenv('FINORA_BROWSER', 'msedge'), headless=True)
        stack.callback(browser.close)

        def session(actor):
            page = browser.new_page(viewport={'width': 1366, 'height': 900}, reduced_motion='reduce')
            page.set_default_timeout(20000)
            page.on('pageerror', lambda error: errors.append(str(error)))
            login = page.request.post(base + 'api/session', data={'account_id': actor})
            assert login.ok and login.json()['principal']['account_id'] == actor
            return page

        def check_layout(page, name):
            for width in (1366, 390, 320):
                page.set_viewport_size({'width': width, 'height': 900})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (name, width)
                assert page.locator('.rb-case:visible,.rv-side-foot:visible,.ac-scroll:visible').evaluate_all(
                    'els => els.every(el => el.scrollWidth <= el.clientWidth + 1)'), (name, width)
                if output := os.getenv('FINORA_TEST_SCREENS'):
                    page.screenshot(path=Path(output) / f'finora-{name}-{width}.png', animations='disabled')
            page.set_viewport_size({'width': 390, 'height': 900})

        def state():
            response = mai.request.get(case + '/workspace')
            assert response.ok, response.status
            return response.json()

        def confirm_finding():
            step = mai.locator('#ac-panel-summary .ac-finding')
            expect(step).to_contain_text('Đề nghị đang là bản nháp', timeout=30000)
            expect(mai.locator('.ac-dossier [data-cmd=refund-preview], .ac-dossier [data-cmd=execute]')).to_have_count(0)
            check_layout(mai, 'finding')
            mai.set_viewport_size({'width': 1366, 'height': 900})
            step.get_by_role('button', name='Bác bỏ').click()
            dialog = mai.locator('dialog[open]')
            assert dialog.locator('[name=note]').evaluate('el => el.required')
            expect(dialog.locator('[name=corrected_code]')).to_be_hidden()
            dialog.locator('[name=disposition]').select_option('corrected')
            expect(dialog.locator('[name=corrected_code]')).to_be_visible()
            if output := os.getenv('FINORA_TEST_SCREENS'):
                mai.screenshot(path=Path(output) / 'finora-finding-dialog.png', animations='disabled')
            dialog.locator('[type=submit]').click()
            expect(dialog).to_be_visible()  # the reason and the replacement cause are both missing
            mai.keyboard.press('Escape')
            assert state()['status'] == 'awaiting_confirmation'
            mai.locator('.rv-side-foot [data-cmd=disposition]').click()
            dialog.locator('[type=submit]').click()
            expect(step).to_have_count(0, timeout=30000)
            assert state()['status'] == 'awaiting_approval'

        def sign(ticket, first=False):
            mai.locator('.rv-side-foot [data-cmd=propose]').click()
            mai.locator('dialog[open] [type=submit]').click()
            if first:
                confirm_finding()
            mai.locator('[name=refund-status][value=clear]').check()
            mai.locator('.rv-side-foot [data-cmd=refund-preview]').click()
            dialog = mai.locator('dialog[open]')
            assert dialog.locator('[name=transaction] option').evaluate_all(
                'rows => rows.map(o => o.value)') == ['', 'TXN-800014']
            dialog.locator('[name=transaction]').select_option('TXN-800014')
            dialog.locator('[name=verification]').fill(ticket)
            dialog.get_by_role('button', name='Ký và gửi chủ duyệt').click()
            expect(mai.locator('.rv-side-foot')).to_contain_text('Chờ chủ cửa hàng duyệt', timeout=30000)

        def apply(index):
            file, = (ROOT / 'receipts').glob(f'{index:02}-*.csv')
            payload = dict(csv=file.read_text(encoding='utf-8'), release_id=state()['case']['release_id'])
            preview = mai.request.post(merchant + '/receipts/preview', data=payload).json()
            assert preview['can_apply']
            applied = mai.request.post(merchant + '/receipts/apply',
                                       data=dict(payload, preview_id=preview['preview_id'], confirm=True))
            assert applied.ok and not applied.json()['projection_pending']

        mai, owner = session('ACC-MAI'), session('ACC-LEHA')
        mai.goto(url)
        sign('TRACE-801', first=True)
        owner.goto(base + f'?shop={MID}#owner-approvals')
        board = owner.locator('.rb-case')
        expect(board).to_contain_text('TXN-800014')
        assert board.inner_text().index('PAY-800014') < board.inner_text().index('PAY-800012')
        expect(owner.locator('.ow-steps')).to_contain_text('Xác nhận nguyên nhân')
        check_layout(owner, 'refund-owner')
        owner.locator('[data-ow=reject]').click()
        reason = 'Kiểm tra mã hoàn với cổng thanh toán.'
        owner.locator('dialog[open] textarea').fill(reason)
        owner.get_by_role('button', name='Xác nhận từ chối').click()
        expect(owner.locator('.ow-entry')).to_have_count(0)
        mai.reload()
        expect(mai.locator('#ac-panel-summary .ac-return')).to_contain_text(reason)
        expect(mai.locator('#ac-panel-plan .ac-return')).to_contain_text('trả lại bản 1')
        check_layout(mai, 'returned')
        assert not state()['handoff']
        sign('TRACE-802')
        owner.reload()
        expect(owner.locator('.ow-decision')).to_contain_text(reason)
        expect(owner.locator('.ow-decision')).to_contain_text('TRACE-802')
        old = state()['proposal']
        apply(1)
        stale = owner.request.post(case + '/approvals/step-2',
                                   data=dict(proposal_id=old['proposal_id'], proposal_version=old['version'],
                                             decision='approve', note=''))
        assert stale.status == 409
        owner.reload()
        expect(owner.locator('.ow-inbox-clear')).to_be_visible()
        apply(2)
        mai.reload()
        expect(mai.locator('.rc-hold')).to_contain_text('Bản 2 đã dừng')
        expect(mai.locator('.rc-summary')).to_contain_text('Đang chờ hoàn')
        expect(mai.locator('.ac-dossier [data-cmd=refund-preview], .ac-dossier [data-cmd=execute]')).to_have_count(0)
        assert mai.request.post(case + '/propose', data={}).ok
        mai.reload()
        expect(mai.locator('.rv-side-foot')).to_contain_text('đề nghị mới hiện là 0')
        expect(mai.locator('.rc-summary')).to_contain_text('300.000')
        check_layout(mai, 'pending')
        apply(3)
        for page in (mai, session('ACC-KHOA')):
            if page == mai:
                page.reload()
            else:
                page.goto(url.replace('?principal=ACC-MAI&', '?'))
            expect(page.locator('.rv-side-foot')).to_contain_text('đã đóng', timeout=20000)
            expect(page.locator('.rc-summary')).to_contain_text('Đã hoàn đủ')
            expect(page.locator('.ac-dossier .rb-case, .ac-dossier [data-cmd=refund-preview], '
                                '.ac-dossier [data-cmd=propose], .ac-dossier [data-cmd=execute]')).to_have_count(0)
            expect(page.locator('#ac-panel-summary')).not_to_contain_text('đang chờ')
            history = page.locator('#ac-panel-proof [data-section=evidence] > .ac-history')
            expect(history).to_have_count(1)
            expect(history).to_contain_text('Bản 3')
        check_layout(mai, 'closed')
        owner.reload()
        expect(owner.locator('.ow-inbox-clear')).to_be_visible()
        result = state()
        assert result['proposal'] is None and result['report'] is None
        assert result['case']['amount_at_stake_vnd'] == result['outcome']['recovered_vnd'] == 0
        assert len(result['outcome']['evidence_refs']) == 2 and not errors, errors
        print('P06 passed · owner return, revision, stale signature 409, pending, closed, reload and second accountant')


def verify_reminder():
    """Create and revise a reminder without signing or replacing the verification-only draft."""
    os.environ.update(FINORA_AI_MODE='off', FINORA_DECISION2_MODE='off')
    mid, key = 'MCH-011', 'ORD-00655'
    with ExitStack() as stack:
        _, url = service(stack, mid=mid, key=key)
        root = url.split('?')[0]
        case = f'{root}api/merchants/{mid}/cases/{key}'
        browser = stack.enter_context(sync_playwright()).chromium.launch(
            channel=os.getenv('FINORA_BROWSER', 'msedge'), headless=True)
        stack.callback(browser.close)
        page = browser.new_page(viewport={'width': 390, 'height': 850}, reduced_motion='reduce')
        page.set_default_timeout(60000)
        assert page.request.post(root + 'api/session', data={'account_id': 'ACC-MAI'}).ok
        assert page.request.post(case + '/propose', data={}).ok

        def state():
            return page.request.get(case + '/workspace').json()

        def screen(label):
            if output := os.getenv('FINORA_TEST_SCREENS'):
                page.screenshot(path=Path(output) / f'penalty-defer-{label}.png', animations='disabled')

        original = state()
        page.goto(url, wait_until='domcontentloaded')
        cases = [('ACC-KHOA', '2026-12-03', 'Kiểm giờ bàn giao cho hãng'),
                 ('ACC-MAI', '2026-12-04', 'Hỏi thêm điều khoản tính phạt')]
        for i, (actor, due, note) in enumerate(cases):
            button = page.locator('[data-cmd=defer]')
            expect(button).to_be_visible(timeout=60000)
            button.scroll_into_view_if_needed()
            expect(page.locator('.rv-side-foot')).to_contain_text('Xác minh 15.000đ · Yêu cầu trả 0đ')
            screen(f'trigger-{i}')
            button.click()
            dialog = page.locator('dialog.ac-defer[open]')
            expect(dialog).to_be_visible(timeout=30000)
            select = dialog.locator('[name=recipient]')
            assert set(select.locator('option').evaluate_all('els => els.map(el => el.value)')) == {
                '', 'ACC-MAI', 'ACC-KHOA'}
            if i:
                expect(select).to_have_value(cases[0][0])
                expect(dialog.locator('[name=note]')).to_have_value(cases[0][2])
            else:
                assert not state()['assignment']
            select.select_option(actor)
            dialog.locator('[name=due]').fill(due)
            dialog.locator('[name=note]').fill(note)
            assert dialog.evaluate('el => el.scrollWidth <= el.clientWidth + 1')
            screen(f'editor-{i}')
            dialog.locator('[type=submit]').click()
            expect(dialog).to_have_count(0, timeout=30000)
            page.reload(wait_until='domcontentloaded')
            summary = page.locator('#ac-panel-summary .ac-transfer')
            expect(summary).to_contain_text(note, timeout=60000)
            expect(summary).not_to_contain_text('[redacted]')
            screen(f'saved-{i}')
            updated = state()
            assert updated['assignment']['recipient'] == actor and updated['assignment']['due'] == due
            assert updated['proposal'] == original['proposal'] and updated['status'] == original['status']
            assert not updated['approvals'] and not updated['handoff']
        print('P02 passed · reminder changed assignee, date and note, draft preserved without signature or handoff')


if __name__ == '__main__':
    run()
    verify_reminder()
