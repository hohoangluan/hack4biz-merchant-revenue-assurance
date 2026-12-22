"""Film the running product: four BTC situations, the hard cases only the AI solves, two shops. Vietnamese narration.

Run: python -B scripts/record_demo.py [--seed answered.sqlite] [--keep answered.sqlite]
Needs: Playwright with Microsoft Edge, Node, ffmpeg, edge-tts, and the live AI variables of .env.example.
The narration text is sent to the Edge speech service. Waiting time between scenes is cut out.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
from pathlib import Path

import edge_tts
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/submission/video"
HARD = ROOT / "datasets/hard-cases/package"
API_PORT, WEB_PORT, HARD_API, HARD_WEB = 38000, 38080, 38001, 38081
WEB, WEB_HARD = f"http://127.0.0.1:{WEB_PORT}", f"http://127.0.0.1:{HARD_WEB}"
SIZE = {"width": 1600, "height": 900}
FOOT = 108
VOICE = "vi-VN-HoaiMyNeural"
ORGANIC, DENIM = "MCH-018", "MCH-011"
CASES = [(ORGANIC, "ORD-00047"), (DENIM, "ORD-00373"), (ORGANIC, "ORD-02186"), (DENIM, "ORD-00655")]
# Written by the team, with answers in datasets/hard-cases/answers.csv.
MERGED, TAUGHT, LATER = ("MCH-702", "ORD-70003"), ("MCH-804", "ORD-70092"), ("MCH-804", "ORD-70094")
EXPECTED = {MERGED: {("BNK-700002", "PAY-700003"), ("BNK-700002", "PAY-700004")}, TAUGHT: set(),
            LATER: {("BNK-700055", "PAY-700094")}}
VOICES = Path(tempfile.gettempdir()) / "finora-voices"  # Speech is kept between runs.
LIMIT = 295  # BTC asks for three to five minutes.

SHELL = f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:Fin;src:url(/assets/font/Regular.ttf)}}@font-face{{font-family:Fin;src:url(/assets/font/Bold.ttf);font-weight:700}}
*{{box-sizing:border-box}}body{{margin:0;font:20px Fin,sans-serif;color:#191918;background:#e7e5e1}}
iframe,#card{{border:0;position:absolute;inset:0;width:100%;height:{900 - FOOT}px;background:#e7e5e1}}
#card{{padding:60px 96px;display:flex;flex-direction:column;justify-content:center}}#card[hidden]{{display:none}}
.eyebrow{{font-size:20px;font-weight:700;color:#285d44}}h1{{font-size:62px;line-height:1.15;margin:18px 0 22px;letter-spacing:-.03em}}
p{{font-size:27px;line-height:1.5;margin:8px 0;color:#3d3f3b}}.memo{{font:700 27px/1.6 Consolas,monospace;background:#fbe9e6;color:#973c37;border-radius:18px;padding:24px 30px;margin:18px 0}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:12px}}article{{background:#fbf9fa;border-radius:21px;padding:24px 28px}}article b{{display:block;font-size:26px;margin-bottom:8px;color:#285d44}}article p{{font-size:21px}}
footer{{height:{FOOT}px;position:fixed;bottom:0;width:100%;background:#141211;color:#fff;display:flex;align-items:center;gap:34px;padding:0 48px}}
#tag{{width:290px;flex:none;font-size:19px;font-weight:700;color:#8ebc98;line-height:1.35}}#caption{{font-size:28px;font-weight:700;line-height:1.35}}
#sync{{position:fixed;right:0;bottom:0;width:16px;height:16px;background:#fafafa}}</style>
<iframe name=product title=Finora></iframe><section id=card></section><footer><div id=tag></div><div id=caption></div></footer><div id=sync></div>"""


def run(*args, **kwargs):
    return subprocess.run(list(map(str, args)), check=True, **kwargs)


# --- narration ---------------------------------------------------------------------------------------------

DIGITS = "không một hai ba bốn năm sáu bảy tám chín".split()


def _triple(value: int, full: bool) -> str:
    hundreds, tens, units = value // 100, value // 10 % 10, value % 10
    words = [DIGITS[hundreds], "trăm"] if hundreds or full else []
    if tens > 1:
        words += [DIGITS[tens], "mươi"]
    elif tens == 1:
        words.append("mười")
    elif units and words:
        words.append("lẻ")
    if units:
        words.append("mốt" if units == 1 and tens > 1 else "lăm" if units == 5 and tens else DIGITS[units])
    return " ".join(words)


def spoken(text: str) -> str:
    """Write out grouped amounts, so the voice never reads 418.460 as a decimal."""
    def amount(match):
        groups = [int(part) for part in match[0].split(".")]
        units = ["", " nghìn", " triệu", " tỷ"][: len(groups)][::-1]
        return " ".join(_triple(part, index > 0) + unit for index, (part, unit) in enumerate(zip(groups, units)) if part)

    return re.sub(r"\d{1,3}(?:\.\d{3})+", amount, text).replace("J&T", "Giây en Ti").replace("ZaloPay", "Za lo Pay")


def seconds_of(path: Path) -> float:
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path,
                     capture_output=True, text=True).stdout)


# --- services ----------------------------------------------------------------------------------------------

def copy_database(source: Path, target: Path) -> None:
    with sqlite3.connect(source) as src, sqlite3.connect(target) as dest:
        src.backup(dest)


@contextmanager
def services(database: Path, api_port=API_PORT, web_port=WEB_PORT, **extra):
    api, web = f"http://127.0.0.1:{api_port}", f"http://127.0.0.1:{web_port}"
    for port in (api_port, web_port):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", port))
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8",
               FINORA_DEMO="1", FINORA_DB_PATH=str(database), FINORA_API_PORT=str(api_port),
               FINORA_WEB_PORT=str(web_port), FINORA_BACKEND_URL=api, FINORA_AI_MODE="live",
               FINORA_DECISION2_MODE="enforce", FINORA_MONITOR_SECONDS="0", FINORA_FEATURED=f"{ORGANIC},{DENIM}")
    env.update(extra)

    def stop(process):
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()

    with ExitStack() as stack:
        for command, url in (([sys.executable, "-B", "-m", "backend.api.server"],
                              api + "/api/session/accounts"),
                             ([shutil.which("node"), ROOT / "src/frontend/server.mjs"], web)):
            process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL)
            stack.callback(stop, process)
            deadline = time.monotonic() + 600
            while True:
                if process.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError("Service did not start: " + url)
                try:
                    with urllib.request.urlopen(url, timeout=3):
                        break
                except OSError:
                    time.sleep(0.5)
        yield


class Desk:
    """The same HTTP calls the web app makes, for one signed-in person."""

    def __init__(self, account="ACC-MAI", web=WEB):
        self.web = web
        self.open = urllib.request.build_opener(urllib.request.HTTPCookieProcessor()).open
        self.call("session", {"account_id": account})
        self.again: dict[str, int] = {}  # How often an agent had to be asked again, for the script of the film.
        self.template: set[str] = set()  # Cases where one passage of AI text was replaced by the evidence template.

    def call(self, path, body=None):
        request = urllib.request.Request(f"{self.web}/api/{path}", None if body is None else json.dumps(body).encode(),
                                         {"Content-Type": "application/json", "Origin": self.web})
        with self.open(request, timeout=300) as response:
            return json.load(response)

    def case(self, mid, order):
        return self.call(f"merchants/{mid}/cases/{order}/workspace")

    def answered(self, mid, order):
        """Have both agents answer, unless this database already holds their answers."""
        path, deadline = f"merchants/{mid}/cases/{order}", time.monotonic() + 900
        while True:
            page = self.case(mid, order)
            report, proposal = page.get("report"), page.get("proposal")
            failed = [item for item in (report, proposal) if item and item["source"] == "fallback"]
            if report and proposal and not (failed and self.again.get(order, 0) < 2):
                break
            if failed:
                self.again[order] = self.again.get(order, 0) + 1
                print(f"{order}: asking again after {[item['trace'].get('stop_reason') for item in failed]}", flush=True)
            try:
                self.call(path + ("/investigation/run" if not report or report in failed else "/propose"), {})
            except urllib.error.HTTPError as error:  # The application prepares its demo cases by itself: let it finish.
                if error.code != 409 or time.monotonic() > deadline:
                    raise
                time.sleep(5)
        found = [report["source"], proposal["source"]]
        review = proposal.get("decision_review") or {}
        waits = proposal["action_kind"] == "wait_and_recheck"
        if found != ["ai", "ai"] and not waits or review.get("blocking"):
            raise RuntimeError(f"{order}: {found}, Decision 2 {review.get('verdict')}. Start again on a new database.")
        # Some parts have nothing to say, such as rejected options when only one option exists. Those are not refusals.
        empty = {"no_other_eligible_option", "not_applicable"}
        if any(part.get("source") == "fallback" and part.get("reason") not in empty
               for part in (proposal.get("narrative") or {}).values()):
            self.template.add(order)
        print(f"{order}: {found}, Decision 2 {review.get('verdict')}", flush=True)
        return found


    def investigated(self, case, *, run=True):
        """The Investigation Agent's answer on a hard case. The film stops if it is not the known answer."""
        mid, order = case
        for attempt in range(3):
            report = self.case(mid, order).get("report")
            if run and (not report or report["source"] == "fallback"):
                report = self.call(f"merchants/{mid}/cases/{order}/investigation/run", {}).get("report")
            if report and report["source"] == "ai":
                break
            self.again[order], run = attempt + 1, True
        found = {(link["source"].split(":")[1], link["target"].split(":")[1])
                 for group in report["trace"].get("proposed_links", ()) for link in group["links"]}
        if report["source"] != "ai" or found != EXPECTED[case]:
            raise RuntimeError(f"{order}: {report['source']}, proposed {sorted(found)}. Film again.")
        print(f"{order}: {report['source']}, proposed {sorted(found)}", flush=True)
        return [report["source"]]


# --- filming -----------------------------------------------------------------------------------------------

def source_tree() -> str:
    """Identify the filmed code: the tree hash src/ will have once committed as it is now. Your staged files stay as is."""
    with tempfile.TemporaryDirectory() as folder:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(folder) / "index"))
        for command in (["read-tree", "HEAD"], ["add", "-A", "--", "src"]):
            run("git", *command, cwd=ROOT, env=env, capture_output=True)
        return run("git", "write-tree", "--prefix=src/", cwd=ROOT, env=env, capture_output=True,
                   text=True).stdout.strip()[:10]


class Director:
    def __init__(self, page, voices):
        self.page, self.voices, self.scenes = page, voices, []
        page.set_default_timeout(20000)
        page.route("**/__video", lambda route: route.fulfill(body=SHELL, content_type="text/html; charset=utf-8"))
        self.stage(WEB)

    def stage(self, web):
        """Show another running copy of the product. A cut between scenes hides the switch."""
        self.web = web
        self.page.goto(web + "/__video")
        self.app = self.page.frame(name="product")

    def card(self, eyebrow, title, body):
        self.page.locator("#card").evaluate("(el, content)=>{el.innerHTML=content;el.hidden=false}",
                                            f'<div class="eyebrow">{eyebrow}</div><h1>{title}</h1>{body}')

    def go(self, account, where, ready):
        assert self.page.request.post(self.web + "/api/session", data={"account_id": account}).ok
        self.app.goto("about:blank")
        self.app.goto(f"{self.web}/?{where}")
        self.app.locator(ready).first.wait_for()
        self.page.wait_for_timeout(1200)
        self.page.locator("#card").evaluate("el=>el.hidden=true")

    def case(self, mid, order):
        self.go("ACC-MAI", f"shop={mid}&case={order}#workspace", f'main :text("{order}"):visible')

    def click(self, selector):
        self.app.locator(selector).first.click()

    def mark(self, selector, block="center"):
        self.app.locator(selector).first.evaluate(
            """(el,block)=>{el.scrollIntoView({behavior:'smooth',block});
            el.animate([{outline:'3px solid #285d44',outlineOffset:'5px'},{outline:'3px solid #285d44',outlineOffset:'5px',offset:.85},{outline:'3px solid transparent'}],3200)}""", block)

    def submit(self):
        self.click("dialog[open] button[type=submit], dialog[open] .primary")
        self.app.locator("dialog[open]").wait_for(state="hidden")
        self.page.wait_for_timeout(900)

    def shot(self, tag, caption, narration, *acts):
        """Record one scene as long as its narration. ``acts`` are (share of the scene, action)."""
        index = len(self.scenes) + 1
        voice = self.voices(narration)
        length = math.ceil((seconds_of(voice) + 0.7) * 25) / 25
        self.page.evaluate("""([n,label,text])=>{tag.textContent=label;caption.textContent=text;
            sync.style.background=`rgb(${n*8},${n*8},${n*8})`}""", [index, tag, caption])
        if self.page.locator("#card").is_hidden() and self.app.locator(".ac-error").count():
            raise RuntimeError(f"Scene {index} shows an error")
        begun = time.monotonic()
        for share, act in acts:
            self.page.wait_for_timeout(max(0, (begun + share * length - time.monotonic()) * 1000))
            act()
        self.page.wait_for_timeout(max(0, (begun + length + 0.4 - time.monotonic()) * 1000))
        self.scenes.append((length, tag, caption, narration, voice))
        self.page.locator("#sync").evaluate("el=>el.style.background='#fafafa'")
        self.page.wait_for_timeout(320)
        print(f"Scene {index:02} {length:5.1f}s {tag}", flush=True)


def film(d: Director, desk: Desk, hard: Desk, sources: list[str]) -> None:
    tree = source_tree()
    foot = ".rv-side-foot [data-cmd]"

    d.card("VPBank Hack4Biz · Mùa 1 · Vòng 2 · Chủ đề 2", "Finora<br>Ai còn nợ ai, và chứng từ nào chứng minh?",
           f"<p>Dữ liệu mô phỏng của Ban tổ chức, chốt 02/12/2026.</p><p>Mã nguồn trong phim: <b>src {tree}</b></p>")
    d.shot("Finora", "Trợ lý đối soát doanh thu cho cửa hàng đa kênh",
           "Tiền chưa về chưa chắc đã mất. Sao kê khớp cũng chưa chắc đã xong. "
           "Finora chỉ ra ai còn nợ ai, bao nhiêu, và chứng từ nào chứng minh.")

    d.go("ACC-MAI", f"shop={ORGANIC}#workspace", ".rv-row")
    d.shot("MCH-018 · Kế toán Mai", "Tiền của khách trước, rồi đến hạn, rồi đến số tiền",
           "Đây là Mai, kế toán cửa hàng Organic Góc Bếp. Finora đã đối chiếu đơn hàng, thanh toán, quyết toán, "
           "sao kê và sổ sách, rồi xếp sẵn những việc cần làm trước.")

    d.case(*CASES[0])
    d.shot("Tiền có rủi ro", "ORD-00047 · 436.000 − 17.540 = 418.460 đ · Hết ân hạn 15/09",
           "Tình huống một. J&T đã thu hộ 436.000 đồng. Trừ phí, cửa hàng phải nhận 418.460 đồng. "
           "Hạn trả là mười bốn tháng chín, đến nay tiền vẫn chưa về.",
           (0.45, lambda: d.mark('main :text("Phải nhận sau phí")')))
    d.shot("Tiền có rủi ro", "Quy tắc tính tiền · AI đọc chứng từ và viết đề nghị",
           "Số tiền và hạn do quy tắc tính. AI đọc chứng từ, nêu giả thuyết và soạn đề nghị. "
           "Một mô hình thứ hai kiểm lại lời văn trước khi cho ký.",
           (0.1, lambda: d.click('[data-cmd="section"]:text("Chứng từ")')))
    d.click('[data-cmd="section"]:text("Hồ sơ")')
    d.click('[data-cmd="disposition"]:visible')
    d.shot("Tiền có rủi ro", "Con người xác nhận nguyên nhân, sau đó mới được ký",
           "Mai xem chứng từ, xác nhận nguyên nhân rồi mới ký được. "
           "Dưới một triệu đồng và không sửa sổ thì một chữ ký là đủ. Bước gửi đi trong phim là mô phỏng.",
           (0.35, d.submit), (0.6, lambda: d.click(foot)))
    d.submit()
    assert desk.case(*CASES[0])["approvals"]

    d.case(*CASES[2])
    d.shot("Chưa mất, không đòi", "ORD-02186 · 120.990 đ đang về · Kiểm lại 04/12",
           "Đơn này cũng chưa có tiền, nhưng không được đòi. Khách đặt tối thứ bảy nên tính từ thứ hai. "
           "Cộng bảy ngày làm việc và một ngày ân hạn, Finora hẹn kiểm lại ngày bốn tháng mười hai.",
           (0.4, lambda: d.mark('main :text("Kiểm lại 04/12/2026")')))

    d.case(*CASES[1])
    d.shot("Tiền của khách", "ORD-00373 · Thu hai lần cách nhau 3 phút · Phải hoàn 931.000 đ",
           "Sang cửa hàng Denim Dust. Sao kê khớp từng đồng, nhưng khách đã bị thu hai lần cách nhau ba phút. "
           "Cửa hàng phải hoàn đủ 931.000 đồng, không trừ phí.",
           (0.35, lambda: d.mark('main :text("Giao dịch thanh toán")', "start")))
    d.click('[data-cmd="disposition"]:visible')
    d.submit()
    d.click('main :text("Đã xác minh chưa yêu cầu hoàn")')
    d.page.wait_for_timeout(700)
    d.click(foot)
    d.app.locator("dialog[open] [name=transaction]").select_option(index=1)
    d.app.locator("dialog[open] [name=verification]").fill("TS-20261202")
    d.shot("Tiền của khách", "Kiểm lệnh hoàn đang chờ · Mai ký bước 1",
           "Trước khi ký, Mai phải kiểm xem cổng thanh toán có lệnh hoàn nào đang chờ không. "
           "Hoàn tiền có sửa sổ, nên cần thêm người thứ hai dù số tiền dưới một triệu.")
    d.submit()
    assert len(desk.case(*CASES[1])["approvals"]) == 1
    d.go("ACC-LEHA", f"shop={DENIM}#owner-approvals", '[data-ow="approve"]')
    d.shot("Tiền của khách", "Lê Hà, chủ doanh nghiệp, duyệt bước 2 · Tiền không tự chuyển",
           "Lê Hà, chủ doanh nghiệp, xem lại chứng từ và chữ ký của Mai rồi mới duyệt. "
           "Finora ghi biên nhận bàn giao, không tự chuyển tiền.",
           (0.62, lambda: d.click('main [data-ow="approve"]')))
    d.submit()
    assert len(desk.case(*CASES[1])["approvals"]) == 2

    d.case(*CASES[3])
    d.shot("Đội tự chọn", "ORD-00655 · Bị trừ 15.000 đ · Yêu cầu trả 0 đ, chỉ xin căn cứ",
           "Đơn Shopee này bị trừ 15.000 đồng vì giao trễ, trong khi khách nhận sớm hai mươi phút. "
           "Nhưng còn thiếu giờ bàn giao cho hãng, nên Finora chỉ xin căn cứ, chưa đòi tiền.",
           (0.4, lambda: d.mark('main :text("Yêu cầu thanh toán")')))

    hard_cases(d, hard, sources)

    d.stage(WEB)
    d.go("ACC-LEHA", f"shop={DENIM}#owner", 'main :text("Tiền bán đã về")')
    d.shot("MCH-011 · Chủ doanh nghiệp", "28 ngày · Đã về 16.239.675 đ · Phải hoàn khách 1.854.000 đ",
           "Chủ doanh nghiệp có màn riêng. Trong hai mươi tám ngày, Denim Dust đã nhận 16.239.675 đồng. "
           "Tiền phải hoàn khách được tách ra, không tính là tiền dùng được.")
    d.go("ACC-LEHA", f"shop={DENIM}#owner-prevention", 'main :text("MoMo")')
    d.shot("MCH-011 · Kênh bán", "Giữ kênh · Hỏi J&T khoản COD thiếu 1.723.585 đ · Sửa phí MoMo ghi sai",
           "Khuyến nghị kênh do quy tắc tính, không gọi AI. Với Denim Dust: giữ kênh, "
           "hỏi J&T khoản thu hộ 1.723.585 đồng đã quá hạn, và sửa biểu phí MoMo ghi sai ở hai trong bảy đơn.")
    d.go("ACC-LEHA", f"shop={ORGANIC}#owner-prevention/WEB/plan", 'main :text("OnePay")')
    d.shot("MCH-018 · Kênh bán", "OnePay bỏ sót phí giao hàng ở 2/8 đơn · Thiếu 70.000 đ",
           "Với Góc Bếp, OnePay bỏ sót phí giao hàng ở hai trong tám đơn. Lỗi nhỏ, nhưng lặp lại. "
           "Chủ được đề nghị sửa quy trình đối soát trước khi nghĩ đến đổi nhà cung cấp.")
    d.go("ACC-LEHA", f"shop={ORGANIC}#owner-prevention/WEB/fees", 'main :text("VPBank")')
    d.shot("MCH-018 · So với VPBank", "VPBank EcomPay · Nêu mức cần vượt, không đoán phí",
           "VPBank EcomPay được đặt cạnh để so. Khi chưa có báo giá, Finora nêu mức phí cần vượt "
           "và câu cần hỏi, không tự nói bên nào rẻ hơn.",
           (0.3, lambda: d.mark('main :text("VPBank")')))
    d.go("ACC-LEHA", f"shop={ORGANIC}#owner-consent", '[data-ow="permission"]')
    d.shot("Quyền dữ liệu", "Mỗi mục đích cần một lần đồng ý riêng, thu hồi được",
           "Doanh thu đã xác minh chỉ được dùng cho mục đích chủ cửa hàng đồng ý. "
           "Không đồng ý thì vẫn đối soát bình thường.")

    answered = sources.count("ai")
    ruled = f" {', '.join(sorted(desk.template))} hiện câu theo quy tắc." if desk.template else ""
    d.card("Finora · Đội Mây Trắng Qua Đồi", "Quy tắc tính tiền. AI đọc và giải thích.<br>Con người quyết định.",
           f"<div class=grid><article><b>AI thật</b><p>{answered}/{len(sources)} câu trả lời của Agent trong phim do mô "
           f"hình tạo. Phần chờ được cắt.{ruled}</p></article><article><b>Mô phỏng</b><p>Bàn giao và biên nhận. Không có tiền "
           "nào được chuyển.</p></article><article><b>Thử lại</b><p>README, mục Testing: bốn tình huống, hai cửa hàng, "
           "ca khó.</p></article></div>")
    d.shot("Finora", "README → Testing để tự chạy lại từng ca",
           "Quy tắc tính tiền, AI đọc và giải thích, con người quyết định. "
           "Mọi ca trong phim đều có bước thử lại trong README.")


def hard_cases(d: Director, desk: Desk, sources: list[str]) -> None:
    """Money whose owner is only readable in words. The same shop then teaches the agent its own slang."""
    proof = '[data-cmd="section"][data-id="proof"]'
    d.stage(WEB_HARD)
    d.card("Ca khó, đội tự viết · Vì sao cần AI", "Số tiền khớp đúng một đơn.<br>Ghép theo số tiền là ghép nhầm.",
           "<p>Báo Có 675.000 đ. Khách ghi:</p><div class=memo>thanh toan 2 don hom qua 07 va 09</div>")
    d.shot("Vì sao cần AI", "Quy tắc để ngỏ khi số tiền chưa đủ kết luận",
           "Giờ là phần quy tắc không giải được. Khách chuyển 675.000 đồng, đúng bằng một đơn khác. "
           "Nhưng khách ghi thanh toán hai đơn. Ghép theo số tiền là ghép nhầm, nên quy tắc để ngỏ.")
    d.case(*MERGED)
    d.click(proof)
    d.app.locator(".ac-match").first.wait_for()
    d.shot("Vì sao cần AI", "ORD-70003 · AI đọc lời khách ghi, đề xuất ghép hai đơn, dẫn nguyên văn",
           "Agent Điều tra đọc lời khách ghi, tìm ra hai đơn có đuôi 07 và 09, cộng lại bằng nhau từng đồng, "
           "rồi dẫn chứng từ. Đây vẫn là đề xuất, chờ Mai xác nhận.",
           (0.2, lambda: d.mark(".ac-match")))

    d.case(*TAUGHT)
    d.click(proof)
    d.page.wait_for_timeout(700)
    d.shot("Dạy AI một lần", "ORD-70092 · Khách ghi “goi vang” · AI để ngỏ, không đoán",
           "Có cách ghi chỉ cửa hàng mới hiểu. Khách ghi gói vàng, trong khi có hai đơn cùng 260.000 đồng. "
           "AI không đoán, nó để ngỏ và nói còn thiếu gì.")
    d.click('[data-cmd="teach"]:visible')
    form = d.app.locator("dialog.ac-dialog").last
    form.locator('input[value="bank_statement:BNK-700054"]').check()
    note = form.locator("[name=note]")
    d.shot("Dạy AI một lần", "Kế toán giải thích bằng lời của mình",
           "Mai chỉ ra khoản tiền, rồi giải thích bằng lời của mình: gói vàng là giao nhanh trong ngày, "
           "gói xanh là giao thường.",
           (0.35, lambda: note.press_sequentially(
               "gói vàng tức là giao nhanh trong ngày, gói xanh là giao thường, nhìn ghi chú đơn là biết", delay=35)))
    form.locator("[type=submit]").click()
    keep = d.app.locator("dialog.ac-dialog").filter(has_text="Ghi nhớ này đúng chưa?")
    keep.wait_for(timeout=240000)
    d.shot("Dạy AI một lần", "Viết lại · Thử lại trên đơn đã giải · Người có tên xác nhận",
           "Finora viết lại thành một ghi nhớ chung, rồi thử lại trên chính đơn này. "
           "Ra đúng kết quả của Mai thì mới cho lưu, và Mai xác nhận thì mới được dùng.")
    keep.locator("[type=submit]").click()
    keep.wait_for(state="hidden")
    sources += desk.investigated(LATER)
    d.case(*LATER)
    d.click(proof)
    d.app.locator(".ac-match").first.wait_for()
    d.shot("Đơn sau AI tự giải", "ORD-70094 · Nhớ điều Mai dạy · Vẫn chờ Mai xác nhận",
           "Đơn sau, khách lại ghi gói vàng, và lại có hai đơn cùng 300.000 đồng. "
           "Lần này AI nhận ra đơn giao nhanh, dẫn chứng từ của chính đơn này, và chờ Mai xác nhận.",
           (0.35, lambda: d.mark(".ac-match")))
    d.card("Đo với AI thật · Ca mô phỏng do đội viết", "Quy tắc giải 0/15 ca khó.<br>AI giải 14/15.",
           "<div class=grid><article><b>0/12 → 12/12</b><p>đơn dùng cách ghi riêng của cửa hàng, trước và sau khi kế toán "
           "dạy một đơn</p></article><article><b>8/8 để ngỏ</b><p>ca thiếu tiền, ghi mơ hồ hoặc cài câu lệnh cho AI</p>"
           "</article><article><b>Chưa phải dữ liệu thật</b><p>Lần đo đầu AI đúng 11/15. Dữ liệu và đáp án nằm trong kho "
           "mã.</p></article></div>")
    d.shot("Đo giá trị của AI", "14/15 ca khó · 12/12 đơn sau khi được dạy · 8/8 ca thiếu căn cứ để ngỏ",
           "Đo với AI thật trên ca mô phỏng đội tự viết. Mười lăm ca khó, quy tắc không giải được ca nào, AI giải mười bốn. "
           "Được dạy một đơn, AI giải đúng cả mười hai đơn sau. Thiếu căn cứ thì AI để ngỏ.")


# --- editing -----------------------------------------------------------------------------------------------

def cut(raw: Path, scenes: list[tuple], temp: Path) -> tuple[Path, float]:
    ff = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    marker = run(*ff, "-i", raw, "-vf", "fps=25,crop=8:8:1592:892,scale=1:1:flags=area,format=rgb24", "-f", "rawvideo",
                 "-", capture_output=True).stdout[::3]
    cursor, clips = 0, []
    for index, (length, _, _, _, voice) in enumerate(scenes, 1):
        while True:
            while cursor < len(marker) and marker[cursor] >= 231:
                cursor += 1
            start = cursor
            while cursor < len(marker) and marker[cursor] < 231:
                cursor += 1
            if cursor >= len(marker):
                raise RuntimeError(f"Missing sync marker for scene {index}")
            samples = sorted(marker[start:cursor])
            if len(samples) >= 25 and abs(samples[len(samples) // 2] - index * 8) <= 4:
                break
        clip = temp / f"clip-{index:02}.mp4"
        run(*ff, "-ss", f"{(start + 2) / 25:.3f}", "-t", length, "-i", raw, "-i", voice, "-filter_complex",
            f"[0:v]fps=25,drawbox=x=1580:y=880:w=20:h=20:color=0x141211:t=fill,"
            f"tpad=stop_mode=clone:stop_duration=3,trim=duration={length}[v];[1:a]adelay=250:all=1,apad,atrim=duration={length}[a]",
            "-map", "[v]", "-map", "[a]", "-r", 25, "-c:v", "libx264", "-preset", "veryfast", "-crf", 20, "-maxrate",
            "2200k", "-bufsize", "3000k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", 48000, "-ac", 2, "-b:a", "128k",
            "-threads", 4, clip)
        clips.append(f"file '{clip.name}'")
    (temp / "concat.txt").write_text("\n".join(clips), encoding="ascii")
    movie = temp / "finora-demo.mp4"
    run(*ff, "-f", "concat", "-safe", 0, "-i", temp / "concat.txt", "-c", "copy", "-movflags", "+faststart", movie)
    actual = seconds_of(movie)
    if not 180 <= actual <= LIMIT or abs(actual - sum(scene[0] for scene in scenes)) > 2:
        raise RuntimeError(f"Film is {actual:.0f}s, expected 180 to {LIMIT}")
    return movie, actual


def clock(value: float, srt=False) -> str:
    total = round(value * 1000)
    minutes, rest = divmod(total, 60000)
    return f"00:{minutes:02}:{rest // 1000:02},{rest % 1000:03}" if srt else f"{minutes:02}:{rest // 1000:02}"


def publish(movie: Path, actual: float, scenes: list[tuple], sources: list[str], again: int,
            template: set[str]) -> None:
    rows, subtitles, at, number = [], [], 0.0, 0
    for index, (length, tag, caption, narration, _) in enumerate(scenes, 1):
        rows.append(f"| {clock(at)} | {tag} | {caption} | {narration} |")
        # One subtitle per sentence, timed by its share of the narration.
        parts = re.split(r"(?<=[.?!]) (?=[A-ZĐÀ-Ỹ])", narration)
        begin = at + 0.25
        for part in parts:
            end = begin + (length - 0.7) * len(part) / sum(map(len, parts))
            number += 1
            subtitles.append(f"{number}\n{clock(begin, True)} --> {clock(end, True)}\n{part}\n")
            begin = end
        at += length
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "script.md").write_text("\n".join([
        "# Kịch bản phim demo", "",
        f"Thời lượng {clock(actual)}. Phim quay ứng dụng thật trên dữ liệu mô phỏng, chốt 02/12/2026. Bốn tình huống và hai "
        "cửa hàng dùng dữ liệu của Ban tổ chức. Ca khó dùng dữ liệu đội tự viết. Có lời đọc tiếng Việt và [phụ đề](finora-demo.srt).", "",
        f"- **AI thật.** {sources.count('ai')}/{len(sources)} câu trả lời của hai Agent trong phim do mô hình tạo, "
        f"trước khi quay hoặc giữa hai cảnh, trong đó {again} lần phải hỏi lại vì mô hình trả lời chậm hoặc câu trả lời không qua kiểm soát. "
        "Phần chờ được cắt, nên phim không cho biết tốc độ của AI."
        + (f" Ở {', '.join(sorted(template))}, màn hình hiện câu theo quy tắc ở phần lời AI bị bộ kiểm "
           "chặn hoặc thuộc nhóm nhạy cảm như tiền phạt, và ghi rõ điều đó." if template else ""),
        "- **Mô phỏng.** Bàn giao và biên nhận là mẫu. Không có tiền nào được chuyển.",
        f"- **Đối chiếu mã nguồn.** Phim quay từ cây `src/` có mã `{source_tree()}`, hiện ở cảnh đầu. So với mười ký tự "
        "đầu của `git rev-parse HEAD:src` tại commit nộp.",
        "- **Tự chạy lại.** Bốn tình huống, hai cửa hàng và ca khó ở [README](../../../README.md#testing). Cách đo 14/15 và "
        "12/12 ở [datasets/hard-cases](../../../datasets/hard-cases/README.md).",
        "- **Quay lại phim.** `python -B scripts/record_demo.py`", "",
        "| Từ | Cảnh | Chữ trên hình | Lời đọc |", "|---|---|---|---|", *rows, ""]), encoding="utf-8", newline="\n")
    (OUT / "finora-demo.srt").write_text("\n".join(subtitles), encoding="utf-8", newline="\n")
    shutil.copyfile(movie, OUT / movie.name)
    print(f"Done: {actual:.1f}s, {movie.stat().st_size / 1e6:.1f} MB, AI {sources.count('ai')}/{len(sources)}", flush=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=Path, help="start from a database that already holds the AI answers")
    parser.add_argument("--keep", type=Path, help="save the database here once the AI has answered")
    options = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="finora-video-", ignore_cleanup_errors=True) as folder:
        temp = Path(folder)
        database = temp / "finora.sqlite"
        if options.seed:
            copy_database(options.seed, database)

        def voice(text):
            words = spoken(text)
            path = VOICES / f"{hashlib.sha256((VOICE + words).encode()).hexdigest()[:16]}.mp3"
            if path.exists():
                return path
            VOICES.mkdir(exist_ok=True)
            part = path.with_suffix(".part")
            for wait in (3, 10, 30, None):  # The speech service drops a connection now and then.
                try:
                    asyncio.run(edge_tts.Communicate(words, VOICE, rate="+8%").save(str(part)))
                    return part.replace(path)
                except Exception as error:
                    if wait is None:
                        raise
                    print(f"Speech failed ({type(error).__name__}), trying again in {wait}s", flush=True)
                    time.sleep(wait)

        # Playwright owns the event loop of this thread, so speech is made in another one.
        shops = sorted({mid for mid, _ in EXPECTED})
        with (services(database),
              services(temp / "hard.sqlite", HARD_API, HARD_WEB, FINORA_DATASET=str(HARD), FINORA_DEMO="0",
                       FINORA_FEATURED=",".join(shops), FINORA_ACCOUNT_STORES=",".join(f"{mid}:owner" for mid in shops)),
              ThreadPoolExecutor(1) as speaker, sync_playwright() as playwright):
            desk, hard, sources = Desk(), Desk(web=WEB_HARD), []
            for mid, order in CASES:
                sources += desk.answered(mid, order)
            if options.keep:
                copy_database(database, options.keep)
            for case in (MERGED, TAUGHT):
                sources += hard.investigated(case)
            browser = playwright.chromium.launch(channel="msedge")
            context = browser.new_context(viewport=SIZE, record_video_dir=temp, record_video_size=SIZE, locale="vi-VN",
                                          timezone_id="Asia/Ho_Chi_Minh")
            page = context.new_page()
            director = Director(page, lambda text: speaker.submit(voice, text).result())
            try:
                film(director, desk, hard, sources)
            except Exception:
                page.screenshot(path=Path(tempfile.gettempdir()) / "finora-video-error.png")
                raise
            finally:
                raw = page.video
                context.close()
                browser.close()
            try:
                movie, actual = cut(Path(raw.path()), director.scenes, temp)
            except Exception:
                shutil.copyfile(raw.path(), Path(tempfile.gettempdir()) / "finora-video-raw.webm")
                raise
            publish(movie, actual, director.scenes, sources, sum(desk.again.values()) + sum(hard.again.values()), desk.template)


if __name__ == "__main__":
    main()
