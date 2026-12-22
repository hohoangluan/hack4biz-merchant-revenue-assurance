"""M02 on an isolated three-service stack. Synthetic approvals only, no outside requests."""
from contextlib import ExitStack
from os import environ
from pathlib import Path
from runpy import run_path
from unittest.mock import patch
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

from backend.agents import gemini_decision
from backend.agents.fake import ScriptedLLM
from backend.common.paths import REPO
from backend.contracts.cases import case_refs
from backend.resolution import api as resolution

service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']
MID, KEY = 'MCH-904', 'ORD-80052'


def run():
    with ExitStack() as stack:
        stack.enter_context(patch.dict(environ, FINORA_AI_MODE='off', FINORA_DECISION2_MODE='off'))
        api, url = service(stack, dataset=REPO / 'datasets/merchant-scenarios/package', mid=MID, key=KEY)
        ctx, release = api.binding(MID)
        store = api.workflow.store
        actor = api.principal('ACC-MAI')
        resolution.sync_cases(store, release)
        with patch.dict(environ, FINORA_AI_MODE='live', FINORA_DECISION2_MODE='enforce'), \
                patch.object(api.workflow, 'llm', ScriptedLLM({'recovery':[TimeoutError()]})), \
                patch.object(gemini_decision, 'score_checks', side_effect=gemini_decision.DecisionError('timeout')):
            held = api.workflow.propose(ctx, release, KEY, principal=actor)
            assert held.decision_review['blocking']
        browser = stack.enter_context(sync_playwright()).chromium.launch(
            channel=environ.get('FINORA_BROWSER', 'msedge'), headless=True)
        stack.callback(browser.close)
        errors = []
        page = browser.new_page(viewport={'width':1366,'height':900}, reduced_motion='reduce')
        page.set_default_timeout(30000)
        page.on('pageerror', lambda error: errors.append(str(error)))
        assert page.request.post(url.split('?')[0] + 'api/session', data={'account_id':'ACC-MAI'}).ok
        page.goto(url)
        expect(page.locator('.rv-side-foot')).to_contain_text('Lập lại đề xuất', timeout=30000)
        expect(page.locator('.ac-rows [data-id=ORD-80052]').first).to_contain_text('Đang kiểm tra')
        expect(page.locator('[data-cmd=execute]')).to_have_count(0)
        plan = api.workflow.propose(ctx, release, KEY, principal=actor)
        assert plan.version > held.version and plan.recoverable_vnd == 4000
        case = next(ref for ref in case_refs(release) if ref.case_key == KEY)
        api.workflow.dispose(ctx, release, case, actor, 'confirmed', corrected_code=None, note='', save_as_knowledge=False)
        resolution.approve(store, MID, actor, KEY, plan.version, release=release)
        page.reload()
        page.locator('.ac-tabs [data-id=policy]').click()
        expect(page.locator('.pc-path')).to_have_count(2)
        for label in ('Khoản phạt của sàn', 'Thu phí vượt mức'):
            expect(page.locator('.pc-claim').filter(has_text=label + ' · Hạn phản hồi')).to_have_count(1)
        page.locator('[data-policy-action=add]').click()
        form = page.locator('dialog.pc-dialog')
        branch = form.locator('[name=path_code]')
        expect(branch).to_have_value('')
        branch.select_option('FEE_OVERCHARGE')
        expect(form.locator('[name=penalty_basis]')).to_be_disabled()
        branch.select_option('PAYOUT_NETTING')
        form.locator('[name=penalty_basis]').select_option('handover')
        form.locator('[name=document]').fill('Phụ lục thử nghiệm')
        form.locator('[name=reference]').fill('Điều 4')
        form.locator('[name=excerpt]').fill('Xác minh giờ bàn giao cho hãng.')
        form.locator('[name=effective_from]').fill('2026-11-04')
        with page.expect_response(lambda res: res.url.endswith('/policy/amendments') and res.request.method == 'POST') as result:
            form.locator('[type=submit]').click()
        assert result.value.ok and result.value.json()['amendment']['code'] == 'PAYOUT_NETTING'
        expect(form).to_have_count(0)
        page.locator('.ac-tabs [data-id=plan]').click()
        basis = page.locator('#ac-panel-plan .ac-history').first
        basis.locator('summary').first.click()
        expect(basis).to_contain_text('SIM-904-CTR-0114')
        for width in (1366, 390, 320):
            page.set_viewport_size({'width':width,'height':900})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            assert page.locator('.ac-scroll:visible,.ac-history:visible').evaluate_all(
                'els => els.every(el => el.scrollWidth <= el.clientWidth + 1)'), width
        page.locator('[data-cmd=export]').click()
        with page.expect_download() as downloaded:
            page.locator('[data-export=partner]').click()
        with ZipFile(downloaded.value.path()) as archive:
            message = archive.read('message.txt').decode()
            assert '4.000' in message and '15.000' not in message and '19.000' not in message
            assert 'STL-80039-002' in message and 'STL-80039-005' not in message
        assert not errors, errors
        print('M02 queue, blocked detail, addendum, history and narrowed partner ZIP passed.')


if __name__ == '__main__':
    run()
