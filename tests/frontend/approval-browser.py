"""Exercise real AI review and separate user confirmations on a disposable database.

PYTHONPATH=src FINORA_AI_MODE=live FINORA_DECISION2_MODE=enforce python tests/frontend/approval-browser.py
"""
from contextlib import ExitStack
import os
from pathlib import Path
from runpy import run_path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from backend.agents.llm import ai_mode
from backend.governance.decision_review import mode

local_service = run_path(str(Path(__file__).with_name("receipts-browser.py")))["local_service"]


def run():
    assert ai_mode() == "live" and mode() == "enforce"
    with ExitStack() as stack:
        _, url = local_service(stack)
        playwright = stack.enter_context(sync_playwright())
        browser = playwright.chromium.launch(headless=True, channel=os.getenv("FINORA_BROWSER", "msedge"))
        stack.callback(browser.close)
        writes, errors = [], []
        base = url.split("?")[0]

        def signed_page(account):
            # Each signer uses a separate browser context and a real session cookie.
            tab = browser.new_page(viewport={"width": 1366, "height": 890})
            tab.set_default_timeout(12000)
            login = tab.request.post(base + "api/session", data={"account_id": account})
            assert login.ok and login.json()["principal"]["account_id"] == account
            tab.on("pageerror", lambda e: errors.append(str(e)))
            tab.on("request", lambda r: writes.append(urlsplit(r.url).path.split("/")[-1]) if r.method == "POST" else None)
            return tab

        def capture(name):
            if os.getenv("FINORA_TEST_SCREENS"):
                page.evaluate("document.fonts.ready")
                page.screenshot(path=Path(os.environ["FINORA_TEST_SCREENS"]) / f"finora-{name}.png",
                                animations="disabled", full_page=name == "human-approval")

        def state():
            return page.evaluate("""() => Finora.accountantApi.request(
                '/api/merchants/MCH-011/cases/ORD-00373/workspace')""")

        page = accountant = signed_page("ACC-MAI")
        page.goto(url)
        dialog = page.locator("dialog[open]")
        page.locator(".rv-side-foot [data-cmd=propose]").click()
        expect(dialog).to_contain_text("chỉ kiểm tra nội dung")
        page.keyboard.press("Escape")
        expect(dialog).to_have_count(0)
        assert writes == [], writes
        page.locator(".rv-side-foot [data-cmd=propose]").click()
        dialog.locator("[type=submit]").click()
        expect(dialog).to_have_count(0, timeout=150000)
        expect(page.locator("#ac-panel-summary .decision-review").first).to_contain_text("Kiểm tra đầu ra AI")
        case = state()
        review = case["proposal"]["decision_review"]
        print("Draft", case["proposal"]["source"], review["verdict"], "writes", writes, flush=True)
        assert writes == ["propose"] and not case["approvals"] and not case["handoff"]
        assert not errors, errors
        capture("draft")
        if review["blocking"]:
            expect(page.locator("[data-cmd=execute], [data-cmd=refund-preview]")).to_have_count(0)
            print("Held for review before either signature")
            return
        assert review["verdict"] == "pass"
        assert case["status"] == "awaiting_confirmation"
        expect(page.locator("[data-cmd=execute], [data-cmd=refund-preview]")).to_have_count(0)
        page.locator(".rv-side-foot [data-cmd=disposition]").click()
        dialog.locator("[type=submit]").click()
        expect(dialog).to_have_count(0, timeout=30000)
        assert writes == ["propose", "disposition"] and state()["status"] == "awaiting_approval"
        page.locator('[name=refund-status][value=clear]').check()
        preview = page.locator(".rv-side-foot [data-cmd=refund-preview]")
        preview.click()
        expect(dialog).to_contain_text("không thay thế chữ ký")
        expect(dialog).to_contain_text("Bạn ký bước 1")
        expect(page.locator(".toast.on")).to_have_count(0, timeout=7000)
        capture("confirm-sign")
        for width in (390, 320):
            page.set_viewport_size({"width": width, "height": 844})
            assert dialog.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
            if width == 390:
                capture("confirm-phone")
        page.set_viewport_size({"width": 1366, "height": 890})
        page.keyboard.press("Escape")
        expect(dialog).to_have_count(0)
        assert writes == ["propose", "disposition"] and not state()["approvals"]
        preview.click()
        options = dialog.locator("[name=transaction] option")
        assert options.evaluate_all("rows => rows.map(row => row.value)") == ["", "TXN-000363"]
        expect(dialog).to_contain_text("PAY-000369")
        dialog.locator("[name=transaction]").select_option("TXN-000363")
        dialog.locator("[name=verification]").fill("TEST-VERIFY-000363")
        dialog.get_by_role("button", name="Ký và gửi chủ duyệt").click()
        expect(dialog).to_have_count(0, timeout=30000)
        case = state()
        assert writes == ["propose", "disposition", "approve"] and len(case["approvals"]) == 1 and not case["handoff"], writes
        assert case["status"] == "awaiting_approval"
        proof = case['approvals'][0]['refund_verification']
        assert proof == dict(reference='TEST-VERIFY-000363', release_id=case['case']['release_id'],
                             transactions=[dict(payment_id='PAY-000369', provider_txn_id='TXN-000363', amount_vnd=931000)])
        print("After accountant signature", case["status"], writes, flush=True)
        page = signed_page("ACC-LEHA")
        page.goto(base + "?shop=MCH-011#owner-approvals")
        dialog = page.locator("dialog[open]")
        owner_button = page.locator('[data-ow="approve"]')
        expect(owner_button).to_be_visible()
        for code in ("PAY-000369", "TXN-000363", "TEST-VERIFY-000363"):
            expect(page.locator(".ow-evidence-note").first).to_contain_text(code)
        capture("human-approval")
        owner_button.click()
        expect(dialog).to_contain_text("TXN-000363")
        expect(dialog).to_contain_text("TEST-VERIFY-000363")
        expect(dialog).to_contain_text("không gửi hồ sơ hay chuyển tiền thật")
        page.keyboard.press("Escape")
        expect(page.get_by_role("dialog")).to_have_count(0)
        assert writes == ["propose", "disposition", "approve"]
        owner_button.click()
        dialog.get_by_role("button", name="Duyệt và bàn giao", exact=True).click()
        expect(page.locator(".ow-entry")).to_have_count(0, timeout=30000)
        page = accountant
        page.reload()
        expect(page.locator(".ac-tabs")).to_be_visible()
        case = state()
        assert writes == ["propose", "disposition", "approve", "step-2", "handoff"], writes
        assert {a["actor"] for a in case["approvals"]} == {"ACC-MAI", "ACC-LEHA"}
        assert case["handoff"]["simulated"] and case["outcome"] is None
        assert case["handoff"]["package"]["refund_verification"] == proof
        assert not errors, errors
        print("After owner confirmation", case["status"], "simulated only", writes)


if __name__ == "__main__":
    run()
