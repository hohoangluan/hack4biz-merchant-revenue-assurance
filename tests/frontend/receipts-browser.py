"""Exercise the real importer, workflow and browser in an isolated local database.

Run with PYTHONPATH=src. Uses the configured AI for proposals when FINORA_LIVE_AI=1.
"""
from contextlib import ExitStack
from datetime import datetime
import os
from pathlib import Path
import subprocess
import tempfile
import threading

from playwright.sync_api import expect, sync_playwright

from backend.api.pipeline import DEFAULT_DATASET, publication_body, run_pipeline
from backend.api.server import FinoraApi, serve
from backend.cli import DEFAULT_AS_OF
from backend.contracts.cases import case_refs
from backend.resolution import api as resolution
from database.store import Store


ROOT = Path(__file__).resolve().parents[2]
SAMPLES = ROOT / 'docs/examples/receipts'
MID, KEY = 'MCH-011', 'ORD-00373'


def start(server, stack):
    stack.callback(server.server_close)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    stack.callback(server.shutdown)
    return f'http://127.0.0.1:{server.server_address[1]}'


def local_service(stack, as_of=DEFAULT_AS_OF, *, dataset=DEFAULT_DATASET, mid=MID, key=KEY):
    path = Path(stack.enter_context(tempfile.TemporaryDirectory()))
    entry, = run_pipeline(dataset, datetime.fromisoformat(as_of), {mid}).results
    db = Store(path / 'test.sqlite')
    stack.callback(db.close)
    db.publish(mid, publication_body(entry, None))
    api = FinoraApi(db, dataset=dataset, as_of=as_of, account_stores=((mid, 'owner'),))
    api.sync()
    api.seed_identities()
    address = start(serve(api, 0, quiet=True), stack)
    script = """import {createServer} from './src/frontend/server.mjs';
        const web = createServer();
        web.listen(0, '127.0.0.1', () => console.log(web.address().port));"""
    web = stack.enter_context(subprocess.Popen(
        ['node', '--input-type=module', '-e', script], cwd=ROOT, env=dict(os.environ, FINORA_BACKEND_URL=address),
        stdout=subprocess.PIPE, text=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)))
    stack.callback(web.terminate)
    port = int(web.stdout.readline())
    return api, f'http://127.0.0.1:{port}/?principal=ACC-MAI&shop={mid}&case={key}#workspace'


def run():
    with ExitStack() as stack:
        api, url = local_service(stack)
        live = os.getenv('FINORA_LIVE_AI') == '1'
        store = api.workflow.store
        if live:
            ctx, release = api.binding(MID)
            resolution.sync_cases(store, release)
            plan = api.workflow.propose(ctx, release, KEY, principal=api.principal('ACC-MAI'))
            assert plan.recoverable_vnd == 931000
            print('Initial plan:', plan.recoverable_vnd, plan.source, plan.decision_review['verdict'])
            if not plan.decision_review['blocking']:
                case = next(ref for ref in case_refs(release) if ref.case_key == KEY)
                api.workflow.dispose(ctx, release, case, api.principal('ACC-MAI'), 'confirmed',
                                     corrected_code=None, note='', save_as_knowledge=False)
                resolution.approve(store, MID, api.principal('ACC-MAI'), KEY, plan.version, release=release,
                                   refund_verification=dict(reference='TEST-363', release_id=release.release_id,
                                       transactions=[dict(payment_id='PAY-000369', provider_txn_id='TXN-000363',
                                                          amount_vnd=931000)]))
        playwright = stack.enter_context(sync_playwright())
        browser = playwright.chromium.launch(headless=True, channel=os.getenv('FINORA_BROWSER', 'msedge'))
        stack.callback(browser.close)
        page = browser.new_page(viewport={'width': 1366, 'height': 890})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.set_default_timeout(20000)
        for index, file in enumerate(sorted(SAMPLES.glob('0*.csv'))):
            assert page.request.post(url.split('?')[0] + 'api/session', data={'account_id': 'ACC-MAI'}).ok
            page.goto(url)
            panel = page.locator('.rc-balances').first
            expect(panel).to_be_visible()
            if index == 1:
                expect(panel).to_contain_text('631.000')
                if live:
                    expect(page.locator('.rc-hold')).to_be_visible()
            if index == 2:
                expect(panel).to_contain_text('đang chờ')
                expect(page.locator('[data-cmd=refund-preview]:visible')).to_have_count(0)
            page.locator('.rc-balances [data-cmd=receipts]').first.click()
            dialog = page.locator('dialog.rc-import')
            dialog.locator('input[type=file]').set_input_files(file)
            dialog.get_by_text('Xem trước', exact=True).click()
            expect(dialog.locator('.rc-table')).to_contain_text(KEY)
            for width in (1366, 390):
                page.set_viewport_size({'width': width, 'height': 840})
                assert dialog.evaluate('el => el.scrollWidth <= el.clientWidth + 1')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                if os.getenv('FINORA_TEST_SCREENS') and index == 1:
                    page.screenshot(path=Path(os.environ['FINORA_TEST_SCREENS']) / f'finora-receipts-{width}.png')
            dialog.get_by_text('Xác nhận cập nhật', exact=True).click()
            expect(dialog).to_contain_text('Đã cập nhật chứng từ')
            state = next(o for o in api.binding(MID)[1].orders if o.order_id == KEY)
            balance = state.refund_balance
            print(file.name, balance['remaining_vnd'], balance['pending_vnd'], balance['max_new_request_vnd'])
            assert (balance['remaining_vnd'], balance['pending_vnd'], balance['max_new_request_vnd']) == [
                (631000, 0, 631000), (631000, 631000, 0), (0, 0, 0)][index]
            with page.expect_navigation():
                dialog.get_by_text('Mở lại danh sách', exact=True).click()
            expect(page.locator('.ac-heading h1')).to_be_visible()
        if live:
            case = resolution.get_case(store, MID, KEY)
            assert case['status'] == 'resolved' and case['outcome']['recovered_vnd'] == 0
            assert len(case['outcome']['evidence_refs']) == 2
            print('Closed on two receipts. Recovered revenue:', case['outcome']['recovered_vnd'])
        assert not errors, errors


if __name__ == '__main__':
    run()
