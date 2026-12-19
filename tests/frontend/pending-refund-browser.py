"""R10: confirm a pending full refund cannot be requested twice, even after an AI review."""
import os
from contextlib import ExitStack
from pathlib import Path
from runpy import run_path

from playwright.sync_api import expect, sync_playwright

from backend.agents.llm import ai_mode
from backend.governance.decision_review import mode
from backend.common.paths import REPO
from backend.recovery.api import PROPOSAL_KIND, propose
from backend.resolution.api import get_case, sync_cases

MID, KEY = 'MCH-901', 'ORD-80016'
PACKAGE = REPO / 'datasets/merchant-scenarios/package'


def run():
    assert ai_mode() == 'live' and mode() == 'enforce'
    service = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']
    with ExitStack() as stack:
        api, url = service(stack, dataset=PACKAGE, mid=MID, key=KEY)
        ctx, release = api.binding(MID)
        store = api.workflow.store
        sync_cases(store, release)
        draft = propose(store, ctx, release, KEY, api.workflow.llm, ctx.as_of, dataset=PACKAGE)
        row = store.get('Z5', PROPOSAL_KIND, MID, KEY, draft.version)
        case = get_case(store, MID, KEY)
        print('R10', draft.source, row['trace']['stop_reason'], draft.action_kind,
              draft.recoverable_vnd, draft.decision_review['verdict'])
        assert draft.action_kind == 'wait_and_recheck' and draft.recoverable_vnd == 0
        assert row['preconditions'] == ['refund_pending'] and not case['approvals'] and not case['handoff']
        browser = stack.enter_context(sync_playwright()).chromium.launch(channel='msedge', headless=True)
        stack.callback(browser.close)
        page = browser.new_page(viewport={'width': 1440, 'height': 960})
        errors = []
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        page.goto(url)
        expect(page.locator('.rv-side-head')).to_contain_text('Chờ biên nhận hoàn', timeout=25000)
        expect(page.locator('.rv-side-foot')).to_contain_text('Mức được đề nghị mới hiện là 0', timeout=25000)
        expect(page.locator('.rv-side-foot [data-cmd=execute], .rv-side-foot [data-cmd=refund-preview]')).to_have_count(0)
        for width in (1440, 390):
            page.set_viewport_size({'width': width, 'height': 960})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            if output := os.getenv('FINORA_TEST_SCREENS'):
                page.screenshot(path=Path(output)/f'finora-pending-{width}.png', animations='disabled')
        assert not errors, errors
        assert draft.source == 'ai', row['trace']['stop_reason']
        assert draft.decision_review['verdict'] == 'pass'


if __name__ == '__main__':
    run()
