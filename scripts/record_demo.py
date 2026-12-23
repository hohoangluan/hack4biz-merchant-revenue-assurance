"""Film the running product: four BTC situations, the Investigation Agent on published incidents, two shops. Vietnamese narration.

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
from playwright.sync_api import TimeoutError as PlaywrightTimeout, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/submission/video"
HARD = ROOT / "datasets/hard-cases/package"
INCIDENTS = ROOT / "datasets/incident-cases/package"
API_PORT, WEB_PORT, HARD_API, HARD_WEB, INCIDENT_API, INCIDENT_WEB = 38000, 38080, 38001, 38081, 38002, 38082
WEB, WEB_HARD, WEB_INCIDENT = (f"http://127.0.0.1:{port}" for port in (WEB_PORT, HARD_WEB, INCIDENT_WEB))
SIZE = {"width": 1600, "height": 900}
FOOT = 108
VOICE = "vi-VN-HoaiMyNeural"
# With an ElevenLabs key in the environment the film is read by "Nhật Phong" instead.
ELEVEN_VOICE, ELEVEN_MODEL = "6adFm46eyy74snVn6YrT", "eleven_v3"
ORGANIC, DENIM = "MCH-018", "MCH-011"
CASES = [(ORGANIC, "ORD-00047"), (DENIM, "ORD-00373"), (ORGANIC, "ORD-02186"), (DENIM, "ORD-00655")]
# Published incidents I1 and I4 of datasets/incident-cases. I1 is shown before and after the record that settled it.
SHORT, NETTED = ("MCH-410", "ORD-70001"), ("MCH-411", "ORD-70003")
KEPT = ("MCH-441", "ORD-70022")
# Written by the team, with answers in datasets/hard-cases/answers.csv.
TAUGHT, LATER = ("MCH-805", "ORD-70109"), ("MCH-805", "ORD-70111")
EXPECTED = {SHORT: set(), NETTED: {("BNK-700002", "PAY-700003"), ("BNK-700002", "RFD-700005")},
            KEPT: {("BNK-700008", "PAY-700022")}, TAUGHT: set(), LATER: {("BNK-700063", "PAY-700111")}}
VOICES = Path(tempfile.gettempdir()) / "finora-voices"  # Speech is kept between runs.
LIMIT = 295  # BTC asks for three to five minutes.

SHELL = f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:Fin;src:url(/assets/font/Regular.ttf)}}@font-face{{font-family:Fin;src:url(/assets/font/Bold.ttf);font-weight:700}}
*{{box-sizing:border-box}}body{{margin:0;font:20px Fin,sans-serif;color:#191918;background:#e7e5e1}}
iframe,#card{{border:0;position:absolute;inset:0;width:100%;height:{900 - FOOT}px;background:#e7e5e1}}
#card{{padding:60px 96px;display:flex;flex-direction:column;justify-content:center}}#card[hidden]{{display:none}}
.eyebrow{{font-size:20px;font-weight:700;color:#285d44}}h1{{font-size:68px;line-height:1.15;margin:18px 0 22px;letter-spacing:-.03em}}
p{{font-size:27px;line-height:1.5;margin:8px 0;color:#3d3f3b}}.memo{{font:700 27px/1.6 Consolas,monospace;background:#fbe9e6;color:#973c37;border-radius:18px;padding:24px 30px;margin:18px 0}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:12px}}article{{background:#fbf9fa;border-radius:21px;padding:24px 28px}}article b{{display:block;font-size:26px;margin-bottom:8px;color:#285d44}}article p{{font-size:21px}}
.scene{{grid-template-columns:1fr 1fr 1fr;margin-top:26px}}.scene b{{font-size:22px}}.scene p{{font-size:29px;line-height:1.4;color:#191918}}.scene .bad{{background:#fbe9e6}}.scene .bad b{{color:#973c37}}
#card>*{{animation:rise .6s cubic-bezier(.2,.7,.2,1) both}}#card>*:nth-child(2){{animation-delay:.08s}}#card>*:nth-child(3){{animation-delay:.16s}}@keyframes rise{{from{{opacity:0;transform:translateY(34px)}}}}
.key iframe{{inset:12px 12px auto;width:calc(100% - 24px);height:{900 - FOOT - 24}px;border-radius:16px}}body.key{{background:#5b4fc9}}
.key #card{{background:#0c0c0d;color:#fff}}.key #card:before{{content:"";position:absolute;right:-180px;top:-220px;width:720px;height:720px;border-radius:50%;background:radial-gradient(circle,#5b4fc9,#5b4fc900 70%)}}
.key .eyebrow{{color:#0c0c0d;background:#c5f536;border-radius:99px;padding:8px 22px;align-self:flex-start;position:relative}}.key h1{{position:relative}}.key h1 em{{font-style:normal;color:#c5f536}}.key #card p{{color:#d6d6db;position:relative}}
.key article{{background:#1d1b2e;position:relative}}.key article b{{color:#cfc9ff}}.key .scene p{{color:#fff!important}}.key .scene .bad{{background:#3a1f2b}}.key .scene .bad b{{color:#ff9d8f}}.key .scene .good{{background:#c5f536}}.key .scene .good b,.key .scene .good p{{color:#0c0c0d!important}}
.pills{{display:flex;gap:20px;position:relative;margin-top:14px}}.pills span{{background:#c5f536;color:#0c0c0d;font-weight:700;font-size:34px;border-radius:18px;padding:16px 30px}}
.sums{{display:grid;grid-template-columns:1fr auto;gap:0 60px;width:1060px;margin-top:6px}}.sums>*{{font-size:34px;line-height:1.75;color:#d6d6db;border-bottom:1px solid #34323f}}.sums b{{text-align:right;color:#fff}}.sums .hit{{color:#c5f536;border:0;font-size:42px;font-weight:700}}
.pair{{grid-template-columns:1fr 1fr}}.key .pair p{{color:#fff!important;font-size:30px;line-height:1.45}}.pair p strong{{font-size:46px;color:#c5f536;letter-spacing:-.02em}}
iframe{{transform-origin:0 0;transition:transform .9s cubic-bezier(.3,.1,.2,1)}}body{{overflow:hidden}}
.four{{grid-template-columns:repeat(4,1fr)}}.key .four p{{color:#fff!important;font-size:25px;line-height:1.4}}.score{{grid-template-columns:repeat(3,1fr)}}.score b{{font-size:58px;letter-spacing:-.03em;color:#c5f536!important;margin-bottom:4px}}
.key footer{{border-top:6px solid #c5f536}}.key #tag{{background:#5b4fc9;color:#fff;border-radius:14px;padding:12px 18px;text-align:center}}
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

    return re.sub(r"\d{1,3}(?:\.\d{3})+", amount, text).replace("J&T", "Giây en Ti").replace("ZaloPay", "Za lo Pay").replace(" CK", " xê ca").replace("GB0", "gê bê không ").replace("không 1", "không một").replace("không 2", "không hai")


def eleven_speech(words: str, key: str, target: Path) -> None:
    request = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVEN_VOICE}?output_format=mp3_44100_128",
        data=json.dumps({"text": words, "model_id": ELEVEN_MODEL, "language_code": "vi"}).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=90) as response:
        target.write_bytes(response.read())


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


def source_commit() -> str:
    """The commit that holds the filmed code, or an empty text while src/ has uncommitted changes."""
    head = run("git", "rev-parse", "HEAD", "HEAD:src", cwd=ROOT, capture_output=True, text=True).stdout.split()
    return head[0][:10] if head[1][:10] == source_tree() else ""


def marker(index: int) -> int:
    """Grey level that marks a scene in the raw film. Levels repeat after 28 scenes; the cutter reads them in order."""
    return ((index - 1) % 28 + 1) * 8 - 6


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
        self.colours(web != WEB)
        self.app = self.page.frame(name="product")

    def colours(self, key: bool):
        """The part that sets Finora apart has its own colours, so a viewer sees at once where it begins and ends."""
        self.outline = "#5b4fc9" if key else "#285d44"
        self.page.evaluate("key=>document.body.classList.toggle('key',key)", key)

    def scenario(self, eyebrow, title, order, wrong, task):
        """Before each case: what the order is, what is wrong with it and what has to be found out."""
        self.card(eyebrow, title, f'<div class="grid scene"><article><b>Đơn này</b><p>{order}</p></article>'
                  f'<article class=bad><b>Chuyện gì xảy ra</b><p>{wrong}</p></article><article class=good><b>Câu hỏi</b><p>{task}</p></article></div>')

    def card(self, eyebrow, title, body):
        self.wide()
        self.page.locator("#card").evaluate("(el, content)=>{el.innerHTML=content;el.hidden=false}",
                                            f'<div class="eyebrow">{eyebrow}</div><h1>{title}</h1>{body}')

    def go(self, account, where, ready):
        assert self.page.request.post(self.web + "/api/session", data={"account_id": account}).ok
        self.wide()
        self.app.goto("about:blank")
        for attempt in range(3):  # A copy of the product can load blank once when the machine is busy.
            self.app.goto(f"{self.web}/?{where}")
            try:
                self.app.locator(ready).first.wait_for()
                break
            except PlaywrightTimeout:
                if attempt == 2:
                    raise
                print(f"Page not ready, loading again: {where}", flush=True)
                self.app.goto("about:blank")
        self.page.wait_for_timeout(1200)
        self.page.locator("#card").evaluate("el=>el.hidden=true")

    def case(self, mid, order):
        self.go("ACC-MAI", f"shop={mid}&case={order}#workspace", f'main :text("{order}"):visible')

    def click(self, selector):
        self.app.locator(selector).first.click()

    def mark(self, selector, block="center"):
        self.app.locator(selector).first.evaluate(
            """(el,[block,colour])=>{const line='4px solid '+colour;el.scrollIntoView({behavior:'smooth',block});
            el.animate([{outline:line,outlineOffset:'5px'},{outline:line,outlineOffset:'5px',offset:.85},{outline:'4px solid transparent'}],3200)}""", [block, self.outline])

    def zoom(self, selector, most=1.9):
        """Bring the evidence close enough to read. The product page itself is not changed."""
        box = self.app.locator(selector).first.evaluate("""el=>{el.scrollIntoView({block:'center'});
            const r=el.getBoundingClientRect();return [r.x,r.y,r.width,r.height]}""")
        self.page.evaluate("""([x,y,w,h,most])=>{const f=document.querySelector('iframe'),W=f.clientWidth,H=f.clientHeight;
            const s=Math.max(1,Math.min(most,.92*W/w,.9*H/h)),seen=Math.min(w,.92*W/s);
            const at=(mid,size)=>Math.min(0,Math.max(size-size*s,size/2-mid*s));
            f.style.transform=`translate(${at(x+seen/2,W)}px,${at(y+h/2,H)}px) scale(${s})`}""", [*box, most])

    def wide(self):
        self.page.evaluate("()=>{document.querySelector('iframe').style.transform=''}")

    def submit(self):
        self.click("dialog[open] button[type=submit], dialog[open] .primary")
        self.app.locator("dialog[open]").wait_for(state="hidden")
        self.page.wait_for_timeout(900)

    def shot(self, tag, caption, narration, *acts):
        """Record one scene as long as its narration. ``acts`` are (share of the scene, action)."""
        index = len(self.scenes) + 1
        voice = self.voices(narration)
        length = math.ceil((seconds_of(voice) + 0.7) * 25) / 25
        self.page.evaluate("""([n,label,text])=>{tag.innerHTML=label;caption.textContent=text;
            sync.style.background=`rgb(${n},${n},${n})`}""", [marker(index), tag, caption])
        if self.page.locator("#card").is_hidden() and self.app.locator(".ac-error").count():
            raise RuntimeError(f"Scene {index} shows an error")
        tag = tag.replace("<br>", " · ")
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
    tree, commit = source_tree(), source_commit()
    code = f"commit {commit} · src {tree}" if commit else f"src {tree}"
    foot = ".rv-side-foot [data-cmd]"

    d.card("VPBank Hack4Biz · Mùa 1 · Vòng 2 · Chủ đề 2", "Finora<br>Ai còn nợ ai, và chứng từ nào chứng minh?",
           f"<p>Dữ liệu mô phỏng của Ban tổ chức, chốt 02/12/2026.</p><p>Mã nguồn trong phim: <b>{code}</b></p>")
    d.shot("Finora", "Trợ lý đối soát doanh thu cho cửa hàng đa kênh",
           "Khách đã trả tiền, sao cửa hàng chưa nhận được? Ai đang giữ tiền, và đã đến lúc đòi chưa? Finora "
           "trả lời, kèm chứng từ.")

    d.go("ACC-MAI", f"shop={ORGANIC}#workspace", ".rv-row")
    d.shot("MCH-018 · Kế toán Mai", "Thứ tự ưu tiên: tiền của khách, rồi hạn xử lý, rồi số tiền",
           "Mai là kế toán một cửa hàng bán trên nhiều kênh. Finora đã đối chiếu sẵn và xếp việc cần làm "
           "trước. Ta xem bốn tình huống của đề bài.")

    d.scenario("Tình huống 1 / 4 · Tiền có rủi ro", "Khách trả rồi.<br>Hãng chưa chuyển tiền.", "ORD-00047. J&T giao hàng và thu hộ 436.000 đ.",
               "Hạn chót 15/09 đã qua mà tiền chưa về cửa hàng.", "Đòi ai? Đòi bao nhiêu?")
    d.shot("Kịch bản 1", "ORD-00047 · J&T thu hộ 436.000 đ · Quá hạn chưa chuyển",
           "Một. Khách đã trả J&T 436.000 đồng. Quá hạn rồi mà cửa hàng chưa nhận được đồng nào.")
    d.case(*CASES[0])
    d.shot("Tiền có rủi ro", "Quy tắc tính tiền: 436.000 − 17.540 = 418.460 đ · AI đọc chứng từ, soạn đề nghị",
           "Trừ phí, J&T còn phải trả 418.460 đồng. Con số này do quy tắc tính, không phải AI. AI đọc chứng từ "
           "và soạn thư hỏi hãng. Một AI thứ hai kiểm lại thư.",
           (0.05, lambda: d.zoom('main :text("Phải nhận sau phí")', 1.5)), (0.55, d.wide),
           (0.68, lambda: d.click('[data-cmd="section"]:text("Chứng từ")')))
    d.click('[data-cmd="section"]:text("Hồ sơ")')
    d.click('[data-cmd="disposition"]:visible')
    d.shot("Tiền có rủi ro", "Con người xác nhận nguyên nhân, sau đó mới được ký",
           "Mai xem chứng từ, xác nhận rồi mới ký. Chưa ai ký thì không có gì được gửi. Bước gửi trong phim là "
           "mô phỏng.",
           (0.35, d.submit), (0.6, lambda: d.click(foot)))
    d.submit()
    assert desk.case(*CASES[0])["approvals"]

    d.scenario("Tình huống 2 / 4 · Tiền chưa về", "Cũng chưa có tiền.<br>Có nên đòi?", "ORD-02186. 120.990 đ tiền thu hộ.",
               "Khách đặt tối 21/11. Đến 02/12 tiền vẫn chưa về.", "Tiền bị giữ, hay chưa tới hạn?")
    d.shot("Kịch bản 2", "ORD-02186 · 120.990 đ chưa về cửa hàng",
           "Hai. Khách đặt hàng từ ngày 21 tháng 11, tiền cũng chưa về. Có nên đòi luôn không?")
    d.case(*CASES[2])
    d.shot("Chưa mất, đừng đòi", "Đặt thứ Bảy 21/11 → tính từ thứ Hai 23/11 → hạn 02/12 → chậm thêm 1 ngày → kiểm lại 04/12",
           "Chưa. Đơn đặt tối thứ Bảy nên hạn tính từ thứ Hai. Cộng bảy ngày làm việc và một ngày được trễ. "
           "Finora hẹn Mai kiểm lại ngày bốn tháng mười hai.",
           (0.1, lambda: d.zoom('main :text("Kiểm lại 04/12/2026")', 1.6)), (0.3, lambda: d.mark('main :text("Kiểm lại 04/12/2026")')))

    d.scenario("Tình huống 3 / 4 · Tiền của khách", "Sao kê khớp từng đồng.<br>Vẫn sai.", "ORD-00373 của Denim Dust. Một đơn, 931.000 đ.",
               "Khách mua một lần nhưng bị thu hai lần, cách nhau 3 phút.", "Sao kê khớp thì làm sao phát hiện?")
    d.shot("Kịch bản 3", "ORD-00373 · 1 đơn hàng · 2 lần thu",
           "Ba. Vẫn là Mai, ở cửa hàng Denim Dust. Sao kê khớp từng đồng mà vẫn sai: khách mua một đơn nhưng "
           "bị thu hai lần.")
    d.case(*CASES[1])
    d.shot("Tiền của khách", "1 đơn hàng · Thu lúc 11:12 và 11:15 · Phải hoàn đủ 931.000 đ, không trừ phí",
           "Chỉ nhìn sao kê thì không thấy lỗi. Finora đối chiếu theo từng đơn nên thấy lần thu thừa. Phải "
           "hoàn khách đủ 931.000 đồng.",
           (0.05, lambda: d.zoom('main :text("TXN-000362")', 1.6)),
           (0.4, lambda: d.mark('main :text("14/09/2026 11:15:56")')), (0.94, d.wide))
    d.click('[data-cmd="disposition"]:visible')
    d.submit()
    d.click('main :text("Đã xác minh chưa yêu cầu hoàn")')
    d.page.wait_for_timeout(700)
    d.click(foot)
    d.app.locator("dialog[open] [name=transaction]").select_option(index=1)
    d.app.locator("dialog[open] [name=verification]").fill("TS-20261202")
    d.shot("Tiền của khách", "Đã xác minh chưa có lệnh hoàn · Mai ký bước 1",
           "Mai kiểm lại: chưa có lệnh hoàn nào, nên sẽ không hoàn hai lần. Hoàn tiền cần thêm người thứ hai "
           "duyệt.")
    d.submit()
    assert len(desk.case(*CASES[1])["approvals"]) == 1
    d.go("ACC-LEHA", f"shop={DENIM}#owner-approvals", '[data-ow="approve"]')
    d.shot("Tiền của khách", "Lê Hà, chủ doanh nghiệp, duyệt bước 2 · Tiền không tự chuyển",
           "Người đó là chủ cửa hàng Lê Hà. Finora không tự chuyển tiền. Hồ sơ vẫn mở đến khi có chứng từ "
           "hoàn.",
           (0.55, lambda: d.click('main [data-ow="approve"]')))
    d.submit()
    assert len(desk.case(*CASES[1])["approvals"]) == 2

    d.scenario("Tình huống 4 / 4 · Đội tự chọn", "Sàn phạt giao trễ.<br>Khách lại nhận sớm.", "ORD-00655 bán qua Shopee.",
               "Bị trừ 15.000 đ tiền phạt, trong khi khách nhận sớm 20 phút.", "Sàn phạt sai? Có nên đòi lại?")
    d.shot("Kịch bản 4", "ORD-00655 · Bị trừ 15.000 đ vì giao trễ",
           "Bốn. Shopee phạt 15.000 đồng vì giao trễ, trong khi khách nhận hàng sớm hai mươi phút. Sàn phạt "
           "sai?")
    d.case(*CASES[3])
    ruled_here = " · Câu ở đây do quy tắc viết" if CASES[3][1] in desk.template else ""
    d.shot("Đội tự chọn", "Chưa đòi 15.000 đ · Chỉ hỏi Shopee căn cứ phạt" + ruled_here,
           "Chưa chắc. Có thể cửa hàng bàn giao trễ, mà giờ bàn giao thì chưa có chứng từ. Nên Finora chỉ hỏi "
           "căn cứ phạt, chưa đòi tiền.",
           (0.08, lambda: d.zoom('main :text("Chưa có giờ bàn giao")', 1.5)), (0.3, lambda: d.mark('main :text("Chưa có giờ bàn giao")')),
           (0.72, d.wide), (0.8, lambda: d.mark('main :text("Yêu cầu thanh toán")')))

    d.go("ACC-LEHA", f"shop={DENIM}#owner", 'main :text("Tiền bán đã về")')
    d.shot("MCH-011 · Chủ doanh nghiệp", "28 ngày · Đã về 16.239.675 đ · Chưa đến ngày 3.614.346 đ · Thiếu 1.838.585 đ · Phải hoàn khách 1.854.000 đ",
           "Đó là từng đơn. Còn đây là cả cửa hàng, trên màn hình của chủ: tiền đã về, tiền chưa đến ngày, "
           "tiền thiếu và tiền phải hoàn khách.")
    d.go("ACC-LEHA", f"shop={DENIM}#owner-prevention/WEB/plan", ".oc-match")
    d.app.locator(".oc-match summary").first.click()
    d.shot("MCH-011 · Kênh Website", "Nhận đủ tiền 22/26 đơn đủ điều kiện · Đơn không tính có ghi lý do · Giữ kênh, hỏi J&T 1.723.585 đ quá hạn",
           "Riêng website, 22 trong 26 đơn đã nhận đủ tiền. Đơn nào không tính đều ghi rõ lý do. Finora khuyên "
           "giữ kênh, và hỏi J&T 1.723.585 đồng quá hạn.",
           (0.08, lambda: d.zoom(".oc-match", 1.5)), (0.68, d.wide), (0.74, lambda: d.mark('main :text("1.723.585")')))
    d.go("ACC-LEHA", f"shop={DENIM}#owner-prevention/WEB/fees", 'main :text("Ví MoMo đang tốn")')
    d.shot("MCH-011 · So với VPBank", "Phí ví MoMo: 86.085 đ trên 5.739.000 đ, khoảng 1,50% · VPBank EcomPay chưa có báo giá",
           "Ví MoMo ở đây tốn khoảng một phẩy năm phần trăm phí. Dịch vụ VPBank gần nhất là EcomPay. Chưa có "
           "báo giá nên Finora chưa khuyên đổi.",
           (0.05, lambda: d.zoom('main :text("Ví MoMo đang tốn")', 1.5)))
    d.go("ACC-LEHA", f"shop={ORGANIC}#owner-prevention/WEB/plan", 'main :text("OnePay")')
    d.shot("MCH-018 · Kênh bán", "Bảng kê OnePay thiếu phí giao hàng ở 2/8 đơn · Thiếu 70.000 đ",
           "Ở cửa hàng của Mai, bảng kê OnePay thiếu phí giao hàng ở hai trong tám đơn. Finora khuyên yêu cầu "
           "OnePay tách riêng khoản này trước khi chốt.",
           (0.12, lambda: d.mark('main :text("OnePay")', "start")))
    d.go("ACC-LEHA", f"shop={ORGANIC}#owner-prevention/WEB/fees", 'main :text("VPBank")')
    d.shot("MCH-018 · So với VPBank", "Phí thẻ OnePay hiện tại: 44.717 đ trên 2.152.000 đ · VPBank EcomPay chưa có báo giá",
           "Khi nào nên đổi sang VPBank? Khi tổng phí thấp hơn hiện nay và tiền không về chậm hơn.",
           (0.3, lambda: d.mark('main :text("VPBank")')))
    d.go("ACC-LEHA", f"shop={ORGANIC}#owner-consent", '[data-ow="permission"]')
    d.shot("Quyền dữ liệu", "Mỗi mục đích cần một lần đồng ý riêng, thu hồi được",
           "Chủ cửa hàng có thể cho phép dùng doanh thu đã xác minh để xem nhu cầu vốn, hoặc gợi ý dịch vụ "
           "ngân hàng. Mỗi mục đích đồng ý riêng, và rút lại được.")

    hard_cases(d, hard, sources)

    d.stage(WEB)
    answered = sources.count("ai")
    ruled = f" {', '.join(sorted(desk.template))} hiện câu theo quy tắc." if desk.template else ""
    d.card("Finora · Đội Mây Trắng Qua Đồi", "Khớp tiền chưa chắc đã đúng.<br>Thiếu căn cứ thì để ngỏ.",
           f"<div class=grid><article><b>AI thật</b><p>{answered}/{len(sources)} câu trả lời của Agent trong phim do mô "
           f"hình tạo. Phần chờ được cắt.{ruled}</p></article><article><b>Mô phỏng</b><p>Bàn giao và biên nhận. Không có tiền "
           "nào được chuyển.</p></article><article><b>Thử lại</b><p>README, mục Testing: bốn tình huống, hai cửa hàng, "
           "sáu sự cố.</p></article></div>")
    d.shot("Finora", "Mã nguồn kèm bài nộp · README, mục Testing: tự chạy lại từng ca",
           "Finora chỉ ra tiền đang ở đâu, nói rõ điều chưa chắc, và để con người quyết định.")


def measured() -> dict:
    """The figures of the closing card, read from the saved live runs so the film cannot disagree with them."""
    def saved(folder, name):
        return json.loads((ROOT / f"datasets/{folder}/results.json").read_text(encoding="utf-8"))[name]
    incident = saved("incident-cases", "incident")
    steady = {key.split("/")[1]: row["runs"] == row["correct"] for key, row in incident["stable"].items()}
    # The statement of the sixth incident settles it by rule, so no agent runs there. A test holds that result.
    before, after = (sum(steady[f"I{n}{step}"] for n in range(1, 7) if f"I{n}{step}" in steady) for step in "ab")
    good = lambda name, arm: [row["outcome"] == "correct" for row in saved("hard-cases", name)["runs"]
                              if row["arm"] == arm and row["split"] == "repeat"]
    first, later = good("learning_v12", "agent"), good("learning_taught_v12", "agent_taught")
    return dict(before=before, after=after + 1, turns=incident["repeat"], wrong=sum(row["outcome"] == "wrong" for row in incident["runs"] if row["arm"] == "agent"),
                untaught=sum(first), taught=sum(later), later=len(later))


def hard_cases(d: Director, desk: Desk, sources: list[str]) -> None:
    """What sets Finora apart: published incidents before and after the settling record, then a habit it is taught once."""
    proof = '[data-cmd="section"][data-id="proof"]'
    m = measured()
    tag = "Điểm khác biệt"
    d.stage(WEB_INCIDENT)
    d.card("★ Điểm khác biệt của Finora", "Investigation Agent<br><em>hiểu cửa hàng của bạn</em>",
           "<div class='grid four'><article><b>1 · Thử</b><p>Từng cách giải thích, trên bản sao của sổ</p></article><article><b>2 · Hỏi</b>"
           "<p>Chưa rõ thì nói cần xin chứng từ nào</p></article><article><b>3 · Nhớ</b><p>Điều kế toán đã dạy và xác nhận</p></article>"
           "<article><b>4 · Kiểm</b><p>Quy tắc và một mô hình khác, rồi mới đến Mai</p></article></div>")
    d.shot(tag, "Investigation Agent · AI điều tra vì sao tiền chưa khớp",
           "Giờ là phần khác biệt nhất của Finora: những ca nhìn số tiền không thể biết. AI thử từng cách giải "
           "thích, hỏi chứng từ còn thiếu và nhớ điều kế toán dạy.")

    d.card("Sự cố có thật 1 · Diễn đàn QuickBooks, 2023 · Dựng lại bằng số mô phỏng", "Tiền thẻ về<br>nhỏ hơn mọi đơn.",
           "<div class=sums><span>Khách trả bằng thẻ</span><b>1.650.000 đ</b><span>Trừ phí thẻ của OnePay</span><b>− 29.040 đ</b>"
           "<span>Đáng lẽ phải về</span><b>1.620.960 đ</b><span>Ngân hàng chỉ nhận</span><b>1.020.960 đ</b>"
           "<span class=hit>Thiếu, chưa ai giải thích</span><b class=hit>600.000 đ</b></div>")
    d.shot("Kịch bản · Sự cố 1", "1.650.000 − 29.040 phí − 1.020.960 đã về = thiếu 600.000 đ",
           "Một kế toán kể chuyện này trên diễn đàn QuickBooks. Nhóm dựng lại bằng số mô phỏng. Trừ phí rồi, "
           "tiền về vẫn thiếu 600.000 đồng. Tiền đi đâu?")
    d.case(*SHORT)
    d.click(proof)
    d.app.locator(".ac-ask").first.wait_for()
    d.shot(tag + "<br>Bản 1: thiếu chứng từ", "Bản 1: Thiếu chứng từ · Chưa chọn đơn · Cần xin OnePay bảng kê khoản này",
           "Cửa hàng có hai đơn cùng số tiền, đơn nào cũng có thể khớp. Thiếu chứng từ nên AI không đoán, mà "
           "chỉ rõ cần xin OnePay bảng kê nào.",
           (0.08, lambda: d.zoom(".ac-ask")), (0.3, lambda: d.mark(".ac-ask")))
    d.case(*NETTED)
    d.click(proof)
    d.app.locator(".ac-match").first.wait_for()
    d.shot(tag + "<br>Bản 2: thêm chứng từ", "Bản 2: Có thêm chứng từ · OnePay trả đơn 4101, trừ 600.000 đ tiền hoàn của đơn 4103",
           "Có thêm chứng từ thì rõ: OnePay trả tiền đơn này, nhưng trừ luôn 600.000 đồng hoàn cho khách của "
           "đơn kia. AI chỉ đúng đơn, kèm câu gốc để Mai kiểm.",
           (0.05, lambda: d.zoom(".ac-match")), (0.35, lambda: d.mark(".ac-match")))

    d.card("Sự cố có thật 2 · Báo Thanh Niên, 09/2026 · Dựng lại bằng số mô phỏng", "Hai đơn giống hệt.<br>Tiền chỉ đủ một đơn.",
           "<div class='grid pair'><article><b>Đơn A</b><p>400.000 − 17.000 cước<br><strong>= 383.000 đ</strong></p></article>"
           "<article><b>Đơn B</b><p>400.000 − 17.000 cước<br><strong>= 383.000 đ</strong></p></article></div>"
           "<p>Hãng chuyển bù 383.000 đ. Không ghi là của đơn nào.</p>")
    d.shot("Kịch bản · Sự cố 2", "Khách trả tiền mặt, hệ thống ghi chưa giao · Hãng chuyển bù 383.000 đ",
           "Chuyện thứ hai, từ báo Thanh Niên. Hãng chuyển bù 383.000 đồng, nhưng có hai đơn cùng số tiền này. "
           "Tiền của đơn nào?")
    d.case(*KEPT)
    d.click(proof)
    d.app.locator(".ac-match").first.wait_for()
    d.shot(tag + "<br>Đọc lời, không chỉ đọc số", "Hãng: “bưu tá đã thu tiền, sẽ nộp chậm” · Tiền về: “bưu tá nộp chậm”",
           "Số tiền giống nhau, nên AI đọc lời trong chứng từ. Một khách khiếu nại, hãng trả lời: bưu tá đã "
           "thu tiền, sẽ nộp chậm. Khoản tiền về cũng ghi: bưu tá nộp chậm. AI đề xuất đơn của khách đó, để "
           "Mai quyết định.",
           (0.05, lambda: d.zoom(".ac-match")), (0.45, lambda: d.mark(".ac-match")))

    d.stage(WEB_HARD)
    d.scenario("Thói quen riêng của cửa hàng", "Khách ghi “hộp quà”.<br>Máy không hiểu.", "Hai đơn cùng 275.000 đ, một ghi gói GB01, một ghi gói GB02.",
               "Khách chuyển khoản chỉ ghi “tien hop qua”.", "Làm sao AI biết được?")
    d.shot("Kịch bản · Học từ Mai", "“Hộp quà” là gói GB01 hay GB02?",
           "Có chuyện chỉ người trong cửa hàng mới biết. Khách ghi hộp quà, còn đơn chỉ có mã gói. Hộp quà là "
           "mã nào?")
    d.case(*TAUGHT)
    d.click(proof)
    d.page.wait_for_timeout(700)
    d.click('[data-cmd="teach"]:visible')
    form = d.app.locator("dialog.ac-dialog").last
    form.locator('input[value="bank_statement:BNK-700062"]').check()
    note = form.locator("[name=note]")
    d.shot(tag + "<br>Học nhanh", "Mai giải thích một lần, bằng lời của mình",
           "Mai giải thích một lần, bằng lời của mình: hộp quà là GB02, còn GB01 là túi vải.",
           (0.05, lambda: note.press_sequentially(
               "khách ghi hộp quà tức là gói GB02, GB01 là túi vải thôi", delay=30)))
    keep = d.app.locator("dialog.ac-dialog").filter(has_text="Ghi nhớ này đúng chưa?")
    silent = form.get_by_text("AI chưa trả lời")
    for attempt in range(3):  # The wait is cut from the film. A silent model is asked again, as the accountant would.
        form.locator("[type=submit]").click()
        d.page.wait_for_timeout(1500)
        keep.or_(silent).first.wait_for(timeout=300000)
        if keep.count():
            break
        print(f"Lesson: the model did not answer (try {attempt + 1})", flush=True)
        d.page.wait_for_timeout(20000)
    keep.wait_for(timeout=1000)
    if not keep.locator("p", has_text="Đã thử lại").count():
        raise RuntimeError("The lesson was not tried on its own case. Film again.")
    d.shot(tag + "<br>Thử lại rồi mới nhớ", "Tự làm lại đơn này mà không nhìn đáp án · Đúng thì Mai mới cho nhớ",
           "AI không chép lại đáp án. Nó làm lại đơn cũ từ đầu, không được xem đáp án. Làm đúng và Mai đồng ý "
           "thì mới nhớ.",
           (0.1, lambda: d.mark("dialog[open] .ac-sign-step")))
    keep.locator("[type=submit]").click()
    keep.wait_for(state="hidden")
    sources += desk.investigated(LATER)
    d.case(*LATER)
    d.click(proof)
    d.app.locator(".ac-match").first.wait_for()
    d.shot(tag + "<br>Ba tuần sau", "Đơn khác, khách khác, 315.000 đ · Tự nhận ra gói GB02 · Vẫn chờ Mai duyệt",
           "Ba tuần sau, khách khác, đơn khác, cũng ghi hộp quà. Không cần dạy lại, AI tự nhận ra. Mai chỉ còn "
           "kiểm và duyệt.",
           (0.05, lambda: d.zoom(".ac-match")), (0.35, lambda: d.mark(".ac-match")))
    d.card(f"★ Đo với AI thật · Dữ liệu mô phỏng · {m['turns']} lượt chạy, kết quả như nhau", "Thiếu thì để ngỏ.<br><em>Đủ thì kết luận đúng.</em>",
           f"<div class='grid pair'><article><b>Điều tra · 6 sự cố dựng lại</b><p><strong>{m['before']}/6</strong> thiếu chứng từ: không đoán<br>"
           f"<strong>{m['after']}/6</strong> đủ chứng từ: đúng ({m['after'] - 1} do AI, 1 do quy tắc)</p></article>"
           f"<article><b>Học · {m['later']} đơn khác, cùng một thói quen</b><p><strong>{m['untaught']}/{m['later']}</strong> trước khi Mai giải thích<br>"
           f"<strong>{m['taught']}/{m['later']}</strong> sau một lần giải thích</p></article></div>")
    assert (m['before'], m['after'], m['turns'], m['wrong'], m['taught'], m['later']) == (6, 6, 5, 0, 12, 12)  # The narration says so in words.
    d.shot(tag, f"Chọn sai đơn: {m['wrong']} · Nhóm đã dùng bộ này để hoàn thiện Finora, chưa thử trên bộ hoàn toàn mới",
           "Có phải may mắn không? Nhóm dựng lại sáu sự cố và chạy năm lượt. Thiếu chứng từ, không lần nào "
           "đoán bừa. Đủ chứng từ, cả sáu đều đúng. Dạy một lần, mười hai đơn khác đều đúng. Nhưng đây là bộ "
           "nhóm đã dùng để hoàn thiện Finora, chưa phải bộ hoàn toàn mới.")


# --- editing -----------------------------------------------------------------------------------------------

def cut(raw: Path, scenes: list[tuple], temp: Path) -> tuple[Path, float]:
    ff = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    level = run(*ff, "-i", raw, "-vf", "fps=25,crop=8:8:1592:892,scale=1:1:flags=area,format=rgb24", "-f", "rawvideo",
                 "-", capture_output=True).stdout[::3]
    cursor, clips = 0, []
    for index, (length, _, _, _, voice) in enumerate(scenes, 1):
        while True:
            while cursor < len(level) and level[cursor] >= 231:
                cursor += 1
            start = cursor
            while cursor < len(level) and level[cursor] < 231:
                cursor += 1
            if cursor >= len(level):
                raise RuntimeError(f"Missing sync marker for scene {index}")
            samples = sorted(level[start:cursor])
            if len(samples) >= 25 and abs(samples[len(samples) // 2] - marker(index)) <= 4:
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
        "cửa hàng dùng dữ liệu của Ban tổ chức. Hai sự cố ở phần Investigation Agent dựng lại từ nguồn đã công bố, ca dạy AI do đội viết. Có lời đọc tiếng Việt bằng giọng tổng hợp và [phụ đề](finora-demo.srt).", "",
        f"- **AI thật.** {sources.count('ai')}/{len(sources)} câu trả lời của hai Agent trong phim do mô hình tạo, "
        f"trước khi quay hoặc giữa hai cảnh, trong đó {again} lần phải hỏi lại vì mô hình trả lời chậm hoặc câu trả lời không qua kiểm soát. "
        "Phần chờ được cắt, nên phim không cho biết tốc độ của AI."
        + (f" Ở {', '.join(sorted(template))}, màn hình hiện câu theo quy tắc ở phần lời AI bị bộ kiểm "
           "chặn hoặc thuộc nhóm nhạy cảm như tiền phạt, và ghi rõ điều đó." if template else ""),
        "- **Mô phỏng.** Bàn giao và biên nhận là mẫu. Không có tiền nào được chuyển.",
        f"- **Đối chiếu mã nguồn.** Phim quay từ commit `{source_commit() or 'chưa commit'}`, cây `src/` có mã `{source_tree()}`, "
        "cả hai hiện ở cảnh đầu. Commit nộp chỉ thêm tài liệu và phim: mười ký tự đầu của `git rev-parse HEAD:src` phải giống mã trên.",
        "- **Tự chạy lại.** Bốn tình huống, hai cửa hàng và sáu sự cố ở [README](../../../README.md#testing). Nguồn, đáp án và kết quả của sự cố ở "
        "[datasets/incident-cases](../../../datasets/incident-cases/README.md), cách đo phần học ở "
        "[datasets/hard-cases](../../../datasets/hard-cases/README.md).",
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

        key = os.environ.get("ELEVENLABS_API_KEY") or os.environ.get("elevenlab_api_key")

        def voice(text):
            words = spoken(text)
            name = ELEVEN_VOICE + ELEVEN_MODEL if key else VOICE
            path = VOICES / f"{hashlib.sha256((name + words).encode()).hexdigest()[:16]}.mp3"
            if path.exists():
                return path
            VOICES.mkdir(exist_ok=True)
            part = path.with_suffix(".part")
            for wait in (3, 10, 30, None):  # The speech service drops a connection now and then.
                try:
                    if key:
                        eleven_speech(words, key, part)
                    else:
                        asyncio.run(edge_tts.Communicate(words, VOICE, rate="+8%").save(str(part)))
                    return part.replace(path)
                except Exception as error:
                    if wait is None:
                        raise
                    print(f"Speech failed ({type(error).__name__}), trying again in {wait}s", flush=True)
                    time.sleep(wait)

        # Playwright owns the event loop of this thread, so speech is made in another one.
        def extra(name, dataset, *ports):
            orders = (dataset / "data/sales_orders.csv").read_text("utf-8-sig")
            shops = sorted({mid for mid, order in EXPECTED if f"{order},{mid}," in orders})
            return services(temp / name, *ports, FINORA_DATASET=str(dataset), FINORA_DEMO="0", FINORA_FEATURED=",".join(shops),
                            FINORA_ACCOUNT_STORES=",".join(f"{mid}:owner" for mid in shops))

        with (services(database),
              extra("hard.sqlite", HARD, HARD_API, HARD_WEB),
              extra("incident.sqlite", INCIDENTS, INCIDENT_API, INCIDENT_WEB),
              ThreadPoolExecutor(1) as speaker, sync_playwright() as playwright):
            desk, hard, incident = Desk(), Desk(web=WEB_HARD), Desk(web=WEB_INCIDENT)
            sources = []
            for mid, order in CASES:
                sources += desk.answered(mid, order)
            if options.keep:
                copy_database(database, options.keep)
            for case in (SHORT, NETTED, KEPT):
                sources += incident.investigated(case)
            sources += hard.investigated(TAUGHT)
            browser = playwright.chromium.launch(channel="msedge")
            context = browser.new_context(viewport=SIZE, record_video_dir=temp, record_video_size=SIZE, locale="vi-VN",
                                          timezone_id="Asia/Ho_Chi_Minh")
            page = context.new_page()
            page.on("pageerror", lambda error: print("Page error:", error, flush=True))
            page.on("requestfailed", lambda request: print("Request failed:", request.url, request.failure, flush=True))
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
            publish(movie, actual, director.scenes, sources, sum(sum(one.again.values()) for one in (desk, hard, incident)), desk.template)


if __name__ == "__main__":
    main()
