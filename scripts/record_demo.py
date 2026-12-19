"""Record Finora's real UI. Run: python -B scripts/record_demo.py"""

from __future__ import annotations

import csv
import html
import json
import os
import re
import secrets
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from contextlib import ExitStack, contextmanager
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/submission/video"
GATE = ROOT / "docs/plans/2026-12-13-mvp-completion/ai-meaningful.md"
WEB = "http://127.0.0.1:38080"
MIDS = ["MCH-018", "MCH-011"]
CASES = [
    ("MCH-018", "ORD-00047"),
    ("MCH-011", "ORD-00373"),
    ("MCH-018", "ORD-02186"),
    ("MCH-011", "ORD-00655"),
]
API = "http://127.0.0.1:38000/api/"
SIZE = {"width": 1600, "height": 900}
DATA = next(ROOT.glob("*dataset/**/sales_orders.csv")).parent


def run(*args, **kwargs):
    return subprocess.run(list(map(str, args)), check=True, **kwargs)


def api(path, principal="ACC-MAI", payload=None):
    request = urllib.request.Request(
        API + path,
        headers={"X-Finora-Principal": principal, "Content-Type": "application/json"},
        data=None if payload is None else json.dumps(payload).encode(),
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)


def case(mid, order):
    return api(f"merchants/{mid}/cases/{order}/workspace")


def csv_rows(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def seed_cache(target):
    with sqlite3.connect(target) as dest:
        for path in sorted((ROOT / "var").glob("*.sqlite")):
            with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as source:
                for table in ("artifacts", "active_pointers"):
                    if not source.execute("select 1 from sqlite_master where name=?", (table,)).fetchone():
                        continue
                    rows = source.execute(
                        f"select * from {table} where zone='AI' and kind='ai_cache' and merchant_id in (?,?)",
                        MIDS,
                    ).fetchall()
                    if rows:
                        dest.executemany(
                            f"insert or ignore into {table} values ({','.join('?' for _ in rows[0])})", rows
                        )


@contextmanager
def services(directory, mode):
    for port in [38100, 38000, 38080]:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", port))
    token = secrets.token_urlsafe(32)
    database = directory / "finora.sqlite"
    env = dict(
        os.environ,
        PYTHONPATH=str(ROOT / "src"),
        PYTHONDONTWRITEBYTECODE="1",
        FINORA_DEMO="1",
        FINORA_ALLOW_PRINCIPAL_HEADER="1",
        FINORA_DATASET=str(DATA.parent),
        FINORA_DB_PATH=str(database),
        FINORA_DB_PORT="38100",
        FINORA_API_PORT="38000",
        FINORA_WEB_PORT="38080",
        FINORA_DB_TOKEN=token,
        FINORA_DB_URL="http://127.0.0.1:38100",
        FINORA_BACKEND_URL=API[:-5],
        FINORA_AI_MODE=mode,
        FINORA_ACCOUNT_STORES="MCH-018:owner,MCH-011:owner",
        FINORA_FEATURED=",".join(MIDS),
        FINORA_AS_OF="2026-12-02T23:59:59+07:00",
        PYTHONIOENCODING="utf-8",
    )
    if mode == "cached":
        env["AGENT_API_URL"] = "http://127.0.0.1:1"

    def stop(process):
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

    with ExitStack() as stack:
        for cmd, url in [
            ([sys.executable, "-B", "-m", "database.server"], env["FINORA_DB_URL"] + "/health"),
            ([sys.executable, "-B", "-m", "backend.api.server"], API + "session/accounts"),
            ([shutil.which("node"), ROOT / "src/frontend/server.mjs"], WEB),
        ]:
            proc = subprocess.Popen(
                cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            stack.callback(stop, proc)
            deadline = time.monotonic() + 2400
            while True:
                if proc.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError("Service did not start: " + url)
                try:
                    req = urllib.request.Request(
                        url, headers={"Authorization": "Bearer " + token} if ":38100" in url else {}
                    )
                    with urllib.request.urlopen(req, timeout=2):
                        break
                except OSError:
                    time.sleep(0.35)
            if ":38100" in url and mode == "cached":
                seed_cache(database)
        yield


def source_summary():
    sources = []
    for mid, order in CASES:
        detail = case(mid, order)
        sources += [detail["report"]["source"], detail["proposal"]["source"]]
    for mid in MIDS:
        sources.extend(
            row["source"]
            for row in api(f"merchants/{mid}/recommendations?view=owner", "ACC-LEHA")["items"]
            if row["decision"]
        )
    return sources


def gate():
    for attempt in range(91):
        if GATE.is_file():
            return
        if attempt < 90:
            time.sleep(60)
    raise RuntimeError("Engineering handoff not found after 90 minutes")


SHELL = """<!doctype html><meta charset=utf-8><style>
@font-face{font-family:Fin;src:url(/assets/font/Regular.ttf)}@font-face{font-family:Fin;src:url(/assets/font/Bold.ttf);font-weight:700}
*{box-sizing:border-box}body{margin:0;font:20px Fin,Segoe UI,sans-serif;color:#35281e;background:#fff9ef}
iframe,#card{border:0;position:absolute;inset:0;width:100%;height:792px;background:#fff9ef}#card{padding:70px 88px;display:flex;flex-direction:column;justify-content:center;background:radial-gradient(ellipse at top right,#ffdfb7,transparent 61%),#fff9ef}
#card[hidden]{display:none}.eyebrow,.tag{font-size:17px;letter-spacing:.14em;text-transform:uppercase;font-weight:bold;color:#a44215}h1{font-size:72px;line-height:1.07;margin:22px 0 26px;letter-spacing:-.045em}h2{font-size:38px;margin:12px 0 19px}p{font-size:28px;line-height:1.5;margin:7px 0}.meta{margin-top:24px;font:22px Consolas,monospace;color:#695748}.grid{display:grid;grid-template-columns:1fr 1fr;gap:30px}article{border-top:3px solid #d98240;padding:14px 0}strong{color:#834012}table{border-collapse:collapse;font-size:23px;width:100%}td,th{padding:7px 14px;text-align:left;border-bottom:1px solid #d8c7b3}th{font-size:17px;color:#796653}
footer{height:108px;position:fixed;bottom:0;width:100%;background:#fff6e9;border-top:3px solid #cd692f;display:flex;align-items:center;gap:30px;padding:10px 44px}.tag{width:252px;flex:none;font-size:16px;line-height:1.6}.tag b{color:#392619;font-size:19px;letter-spacing:.02em}#caption{white-space:pre-line;font-size:26px;line-height:1.35;font-weight:bold}#sync{position:fixed;right:0;bottom:0;width:16px;height:16px}</style>
<iframe name="product" title="Finora"></iframe><section id="card"></section><footer><div class="tag" id="tag"></div><div id="caption"></div></footer><div id="sync"></div>"""


class Director:
    def __init__(self, page, quick):
        self.page, self.quick, self.scenes = page, quick, []
        self.forbidden = {
            row[key].casefold()
            for row in csv_rows("sales_orders")
            for key in ("customer_name", "customer_phone_masked")
            if len(row[key].strip()) >= 5
        }
        page.route(
            "**/__video", lambda route: route.fulfill(body=SHELL, content_type="text/html; charset=utf-8")
        )
        page.goto(WEB + "/__video")
        self.app = page.frame(name="product")
        page.set_default_timeout(10000)
        page.add_init_script(
            """new MutationObserver(()=>document.querySelectorAll('.ac-chip').forEach(el=>{if(el.textContent.startsWith('AI · '))el.textContent='AI'})).observe(document,{childList:true,subtree:true})"""
        )

    def card(self, kicker, title, body):
        self.page.locator("#card").evaluate(
            "(el, content)=>{el.innerHTML=content;el.hidden=false}",
            f'<div class="eyebrow">{kicker}</div><h1>{title}</h1>{body}',
        )

    def show(self):
        self.page.locator("#card").evaluate("el=>el.hidden=true")

    def workspace(self, mid, order):
        login = self.app.page.context.request.post(API + "session", data={"account_id": "ACC-MAI"})
        assert login.ok
        self.app.goto(f"{WEB}/?shop={mid}&case={order}#workspace")
        self.app.locator(".ac-dossier-head").filter(has_text=order).wait_for()
        self.show()

    def step(self, number):
        self.app.locator(f'[data-step="{number}"]').click()
        self.focus(f"#ac-step-{number} .ac-section-title", "start")

    def focus(self, selector, block="center"):
        target = self.app.locator(selector).first
        target.evaluate(
            """(el,block)=>{el.scrollIntoView({behavior:'smooth',block});el.animate([{outline:'3px solid #cd692f',outlineOffset:'2px'},{outline:'3px solid #cd692f',offset:.76},{outline:'3px solid transparent'}],2000)}""",
            block,
        )
        self.page.wait_for_timeout(610)

    def shot(self, seconds, label, caption, action, proof, animate=None):
        index = len(self.scenes) + 1
        assert len(caption.splitlines()) <= 2 and seconds >= 3.5 * len(caption.splitlines())
        self.page.evaluate(
            """([n,label,text])=>{tag.innerHTML=`FINORA &nbsp; / &nbsp; ${('0'+n).slice(-2)}<br><b>${label}</b>`;caption.textContent=text;sync.style.background=`rgb(${n*8},${n*8},${n*8})`}""",
            [index, label, caption],
        )
        self.page.evaluate(
            """()=>{const el=document.querySelector('#caption');el.style.whiteSpace='pre';el.style.fontSize='26px';while(el.getBoundingClientRect().right>1560 && parseInt(el.style.fontSize)>22)el.style.fontSize=(parseInt(el.style.fontSize)-1)+'px';if(el.getBoundingClientRect().right>1590)throw Error('Caption overflow')}"""
        )
        print(f"Scene {index:02}: {label}", flush=True)
        self.page.wait_for_timeout(400)
        if animate:
            animate()
        if self.page.locator("#card").is_hidden():
            text = self.app.locator("body").inner_text().casefold()
            if any(
                re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", text)
                for value in self.forbidden
                if value in text
            ):
                raise RuntimeError("Buyer identifier in product UI; refusing to export")
            if self.app.locator(".ac-error,.ow-crumb small, .ac-head-meta .ac-cream").count():
                raise RuntimeError("Error or mock surface in recorded view")
        self.page.wait_for_timeout(250 if self.quick else 1750)
        self.scenes.append((seconds, label, caption, action, proof))
        self.page.locator("#sync").evaluate("el=>el.style.background='#fafafa'")
        self.page.wait_for_timeout(200)


def film(director, mode, sources, revision):
    app, shot = director.app, director.shot
    click = lambda css: app.locator(css).first.click()
    focus, step, work, card = director.focus, director.step, director.workspace, director.card
    changed = run("git", "status", "--porcelain", "--", "src", cwd=ROOT, capture_output=True).stdout.strip()
    provenance = revision + (" · có thay đổi chưa commit" if changed else "")
    card(
        "HACK4BIZ S1 &nbsp; / &nbsp; VÒNG 2 &nbsp; / &nbsp; VPBANK",
        "Finora",
        '<p>Tiền chưa về: phải đòi, phải hoàn, hay chỉ cần chờ?</p><p>Dữ liệu: bộ dữ liệu BTC, ngày cắt dữ liệu <strong>02/12/2026</strong>.</p><div class="meta">git rev-parse --short HEAD → '
        + provenance
        + "</div>",
    )
    shot(
        10,
        "Bài toán",
        "Một khoản lệch, ba quyết định khác nhau.\nTheo chân kế toán và chủ cửa hàng qua bốn hồ sơ.",
        "Thẻ mở: Finora · " + provenance + " · ngày cắt 02/12/2026.",
        "BA · phân biệt vấn đề trước khi hành động.",
    )
    work(*CASES[0])
    step(1)
    shot(
        12,
        "MCH-018 / COD",
        "ORD-00047 · J&T đã thu 436.000 đ.\nTrừ phí 17.540 đ, cửa hàng phải nhận 418.460 đ.",
        "Mở Truy vết: PAY-000045, SHP-000003.",
        "MVP · tính đúng số tiền theo hợp đồng.",
        lambda: focus('[data-ref$="SHP-000003"]'),
    )
    shot(
        10,
        "MCH-018 / COD",
        "Đến hạn 14/09, đã qua cả ân hạn; ngân hàng nhận 0 đ.\nKế toán đối chiếu vận đơn, lập yêu cầu tra soát J&T.",
        "Chuyển sang Đề xuất & duyệt của ORD-00047.",
        "MVP · quá hạn, đối tác và người chịu trách nhiệm.",
        lambda: step(4),
    )
    work(*CASES[1])
    step(1)
    shot(
        12,
        "MCH-011 / Tiền khách",
        "ORD-00373 · Một đơn 931.000 đ nhưng có hai lần thu thành công.\nPAY-000368 + PAY-000369 = 1.862.000 đ.",
        "Mở truy vết thanh toán; soi hai capture.",
        "MVP · đối chiếu từng giao dịch, không chỉ tổng lô.",
        lambda: focus('[data-ref$="PAY-000369"]'),
    )
    assert not any(row["order_id"] == "ORD-00373" for row in csv_rows("refunds"))
    shot(
        11,
        "MCH-011 / Tiền khách",
        "Chưa có bản ghi hoàn. Dù quyết toán khớp ngân hàng,\ncửa hàng đang giữ thừa 931.000 đ của khách, không phải số sau phí.",
        "Đối chiếu STL-00203 và BNK-000512 với số dòng refunds của đơn = 0.",
        "Thiết kế · ưu tiên tiền của khách.",
        lambda: focus('[data-ref$="BNK-000512"]'),
    )
    step(4)
    focus('[data-cmd="approve"]')
    click('[data-cmd="approve"]')
    shot(
        9,
        "01 / Kế toán duyệt",
        "Mai kiểm hồ sơ hoàn 931.000 đ và ký bước 1.\nChữ ký chỉ có hiệu lực cho đúng phiên bản đề xuất.",
        "Mở hộp thoại Duyệt; xác nhận bằng danh tính ACC-MAI.",
        "Thiết kế · maker/checker trên đúng phiên bản.",
    )
    click("dialog[open] button[type=submit]")
    app.locator("dialog[open]").wait_for(state="hidden")
    refund = case(*CASES[1])
    assert len(refund["approvals"]) == 1
    proposal = refund["proposal"]
    path = f"merchants/MCH-011/proposals/{proposal['proposal_id']}/approve"
    codes = []
    for version in [proposal["version"] + 1, proposal["version"]]:
        try:
            api(path, payload={"version": version, "note": ""})
        except urllib.error.HTTPError as error:
            codes.append(error.code)
    assert codes == [409, 403] and len(case(*CASES[1])["approvals"]) == 1
    card(
        "Kiểm tra API thật · ORD-00373",
        "Một chữ ký không thể thành hai.",
        f'<div class="grid"><article><h2>409 · Sai phiên bản</h2><p>Gửi bản {proposal["version"]+1} khi bản có hiệu lực là {proposal["version"]}.</p></article><article><h2>403 · Trùng người duyệt</h2><p>ACC-MAI ký lại đúng bản. Số chữ ký hợp lệ vẫn là 1.</p></article></div>',
    )
    shot(
        9,
        "Chốt kiểm soát",
        "Thử ký sai bản: HTTP 409. Mai ký lần hai: HTTP 403.\nCả hai yêu cầu đều không thêm chữ ký.",
        "Thẻ kết quả lấy từ hai POST /approve thật và GET lại hồ sơ.",
        "MVP · biên an toàn, không tự gửi lại.",
    )
    director.show()
    click('[data-action="panel:role"]')
    shot(
        8,
        "Đổi danh tính",
        "Mai đã ký. Chuyển sang Lê Hà để chủ cửa hàng xét duyệt độc lập.",
        "Bộ đổi danh tính thật → Lê Hà.",
        "Thiết kế · ranh giới vai trò.",
    )
    click('[data-action="role:owner"]')
    app.locator(".ow-balance").wait_for()
    click('a[href="#owner-approvals"]')
    app.locator('[data-ow="approve"]').wait_for()
    focus(".ow-sign")
    shot(
        10,
        "02 / Chủ duyệt",
        "Chuyển sang Lê Hà. Hộp duyệt cho thấy chữ ký bước 1.\nChủ xem chứng từ rồi mới quyết định có duyệt bước 2.",
        "Bộ đổi danh tính → Chủ → Hộp duyệt → chữ ký của Mai.",
        "Thiết kế · hai người độc lập.",
    )
    click('[data-ow="approve"]')
    shot(
        8,
        "02 / Chủ duyệt",
        "Lê Hà xác nhận đúng bản cho hồ sơ hoàn khách.\nDuyệt không gửi yêu cầu, cũng không chuyển tiền.",
        "Mở xác nhận bước 2; chỉ xác nhận sau khi đọc phiên bản.",
        "Thiết kế · tách duyệt và thực thi.",
    )
    click("dialog[open] .primary")
    app.locator("dialog[open]").wait_for(state="hidden")
    app.locator(".ow-feedback").wait_for()
    assert len(case(*CASES[1])["approvals"]) == 2
    app.locator("#ow-actor").select_option("ACC-MAI")
    work(*CASES[1])
    step(4)
    click('[data-cmd="handoff"]')
    click("dialog[open] button[type=submit]")
    app.locator("dialog[open]").wait_for(state="hidden")
    focus('.ac-callout:has-text("Đã bàn giao")')
    assert case(*CASES[1])["handoff"]
    shot(
        10,
        "Bàn giao",
        "MÔ PHỎNG · Hồ sơ đã bàn giao, không hạch toán, không hoàn thật.\nChưa có chứng từ tiền về: thu hồi ghi nhận vẫn là 0 đ.",
        "Kế toán → Bàn giao mô phỏng → xác nhận → đọc biên nhận.",
        "Thiết kế · không nhận công thu hồi khi chưa có chứng từ.",
    )
    work(*CASES[2])
    step(1)
    shot(
        11,
        "MCH-018 / Trong hạn",
        "ORD-02186 · 134.000 − 13.010 = 120.990 đ đang về.\nTại ngày cắt 02/12, khoản COD này vẫn trong thời gian chờ.",
        "Đọc PAY-002183 và SHP-000136 trong Truy vết.",
        "MVP · phân biệt độ trễ và mất tiền.",
        lambda: focus('[data-ref$="SHP-000136"]'),
    )
    step(4)
    focus('#ac-step-4 p:has-text("Kiểm tra lại ngày")')
    shot(
        9,
        "MCH-018 / Trong hạn",
        "Hẹn kiểm tra lại ngày 04/12.\nKhông khiếu nại, không xin duyệt, không ghi nhận thất thoát.",
        "Đề xuất & duyệt → ngày kiểm tra lại ORD-02186.",
        "MVP · tình huống không hành động.",
    )
    work(*CASES[3])
    step(1)
    focus('[data-ref$="STL-00513-006"]')
    shot(
        10,
        "MCH-011 / Quyết toán",
        "ORD-00655 · Đáng lẽ nhận 146.100 đ; thực nhận 131.100 đ.\nVì sao tiền vào ngân hàng thiếu đúng 15.000 đ?",
        "Xem chuỗi STL-00513-001…006, BNK-000518.",
        "BA · tìm điểm lệch theo chứng từ.",
    )
    order = next(row for row in csv_rows("sales_orders") if row["order_id"] == "ORD-00655")
    lines = [
        row
        for row in csv_rows("settlement_lines")
        if row["line_id"].startswith("STL-00513-") and row["channel_order_ref"] == order["channel_order_ref"]
    ]
    assert (
        len(lines) == 6
        and int(lines[-1]["amount_vnd"]) == -15000
        and order["delivered_at"] < order["promise_deliver_by"]
    )
    rows = "".join(
        f'<tr><td>{row["line_id"]}</td><td>{html.escape(row["line_type"])}</td><td>{int(row["amount_vnd"]):,} đ</td></tr>'.replace(
            ",", "."
        )
        for row in lines
    )
    card(
        "Trích chứng từ BTC · ORD-00655 / Shopee",
        "Giao sớm 20 phút, vẫn bị phạt.",
        f'<div class="grid"><div><table><tr><th>Dòng quyết toán</th><th>Loại</th><th>Số tiền</th></tr>{rows}</table></div><article><h2>25/09/2026</h2><p>Hẹn giao &nbsp; <strong>{order["promise_deliver_by"][11:19]}</strong></p><p>Đã giao &nbsp; <strong>{order["delivered_at"][11:19]}</strong></p><p>Dòng 006: phạt giao trễ.</p></article></div>',
    )
    shot(
        13,
        "Đối chứng / Shopee",
        "Năm dòng đầu giải thích số phải nhận; dòng 006 trừ phí phạt.\nĐối chiếu giờ giao thực tế với giờ hẹn: lý do “giao trễ” không khớp.",
        "Thẻ trích sáu dòng settlement_lines và hai mốc thời gian sales_orders.",
        "BA + MVP · phương pháp có thể kiểm chứng; ca nhóm chọn.",
    )
    director.show()
    step(4)
    shot(
        10,
        "MCH-011 / Khiếu nại",
        "Kế toán đề nghị Shopee xem lại khoản phạt 15.000 đ.\nChưa xác minh hạn khiếu nại: gửi sớm kèm quyết toán và bằng chứng giao hàng.",
        "Đề xuất của ORD-00655 → dispute_penalty.",
        "MVP · đề xuất đúng đối tác, không bịa hạn khiếu nại.",
    )
    step(2)
    source = case(*CASES[3])["report"]["source"]
    focus("#ac-step-2 .ac-rowhead")
    shot(
        9,
        "Nguồn nhận định",
        (
            "Nhãn AI: đọc nhận định cùng mã chứng từ để kiểm lại."
            if source == "ai"
            else "Nhãn “Dự phòng · theo quy tắc”: đây không phải lời của AI."
        )
        + "\nNhận định không thay số đối soát hay quyền phê duyệt.",
        "Điều tra → nguồn và chứng từ của nhận định.",
        "Thiết kế · minh bạch nguồn, kiểm chứng AI.",
    )
    click('[data-action="panel:role"]')
    click('[data-action="role:owner"]')
    app.locator(".ow-balance").wait_for()
    for mid, channel, channelname in [(MIDS[1], "SHOPEE", "Shopee"), (MIDS[0], "WEB", "Website")]:
        if not app.locator(".ow-balance").count():
            click('a[href="#owner"]')
        app.locator(".ow-balance").wait_for()
        app.locator("#ow-shop").select_option(mid)
        totals = api("owner/dashboard?merchant_id=" + mid + "&period=28d", "ACC-LEHA")["totals"]
        cash = lambda num: f"{num:,}".replace(",", ".") + " đ"
        app.locator(".ow-big").filter(has_text=cash(totals["due_vnd"]).split()[0]).wait_for()
        focus(".ow-balance")
        shot(
            10,
            mid + " / Dòng tiền",
            f'28 ngày · Phải nhận {cash(totals["due_vnd"])}; đã về {cash(totals["received_vnd"])}.\nTrong hạn {cash(totals["within_vnd"])}; số quá hạn trong kỳ không phải toàn bộ hồ sơ lịch sử.',
            "Chủ → Dòng tiền → lọc " + mid + " → tổng quan 05/11–02/12.",
            "MVP · dòng tiền từng merchant.",
        )
        click('a[href="#owner-prevention"]')
        app.locator('[data-ow="channel"]').filter(has_text=channelname).click()
        rec = next(
            row
            for row in api(f"merchants/{mid}/recommendations?view=owner", "ACC-LEHA")["items"]
            if row["channel"] == channel
        )
        focus('.ow-card:has(h2:text-is("Phương án đề xuất"))', "start")
        verb = {
            "keep": "Giữ cách thu hiện tại",
            "process_change": "Điều chỉnh quy trình",
            "change_provider": "Đổi nhà cung cấp",
            "add": "Bổ sung kênh",
            "drop": "Ngừng một kênh",
        }[rec["decision"]]
        shot(
            10,
            mid + " / " + channelname,
            f"{channelname}: {verb}. "
            + (
                "Thanh toán trên sàn theo cơ chế của Shopee."
                if channel == "SHOPEE"
                else "Kiểm tra khả năng khớp tham chiếu theo đơn."
            )
            + "\nSo lợi ích kỳ vọng với chi phí và ràng buộc trước khi đổi.",
            "Kênh thu tiền → " + channelname + " → phương án, lợi ích và đánh đổi.",
            "MVP · khuyến nghị theo từng kênh.",
        )
        focus(".ow-bank")
        shot(
            9,
            mid + " / VPBank",
            (
                "EcomPay chỉ để so cho doanh số độc lập khi shop kiểm soát checkout.\nKhông có báo giá; không mặc định VPBank rẻ hơn Shopee."
                if channel == "SHOPEE"
                else "VPBank EcomPay là phương án đối chiếu cho website.\nCần kiểm phí, kỳ tiền về và khả năng ghép mã đơn trước khi chọn."
            ),
            "Cuộn đến thẻ Phương án VPBank trên cùng kênh.",
            "MVP · giới hạn khả thi và giả định của phương án VPBank.",
        )
    click('a[href="#owner-consent"]')
    app.locator('[data-ow="permission"]').first.click()
    shot(
        8,
        "MCH-018 / Đồng ý",
        "Đối soát không đồng nghĩa với chia sẻ doanh thu.\nChủ đọc mục đích và chủ động cấp quyền riêng cho cửa hàng.",
        "Quyền dữ liệu → Xem và cấp quyền → hộp xác nhận.",
        "Thiết kế · consent theo mục đích.",
    )
    click("dialog[open] .primary")
    app.locator(".ow-event").wait_for()
    focus(".ow-event")
    shot(
        8,
        "MCH-018 / Nhật ký",
        "Lịch sử ghi ai cấp, lúc nào, cho mục đích gì.\nQuyền còn lại không tự bật; chủ có thể thu hồi.",
        "Xác nhận cấp → đọc sự kiện trong Lịch sử đồng ý.",
        "Thiết kế · consent có dấu vết.",
    )
    ai = "AI: phát lại từ cache đã ghi" if mode == "cached" else "AI: trực tiếp"
    fallback = sources.count("fallback")
    card(
        "FINORA &nbsp; / &nbsp; PHẠM VI BẢN CHẠY",
        "Từ phát hiện đến quyết định.",
        f'<div class="grid"><article><h2>Đã chạy thật</h2><p>Đối soát, điều tra, đề xuất, chữ ký và nhật ký đồng ý trên DB riêng.</p></article><article><h2>Chỉ mô phỏng</h2><p>Bàn giao hồ sơ. Không gửi đối tác, chuyển tiền hay ghi sổ.</p></article></div><p><strong>{ai}</strong> · {len(sources)-fallback}/{len(sources)} đầu ra kiểm tra có nguồn AI; {fallback} dự phòng.</p><div class="meta">README.md → Testing &nbsp; / &nbsp; docs/submission/ → API, đánh giá và hồ sơ</div>',
    )
    shot(
        11,
        "Kết thúc",
        ai
        + ". Quy tắc xác lập số tiền; con người chịu trách nhiệm.\nXem README → Testing để tái hiện bốn hồ sơ.",
        "Thẻ kết: thật / mô phỏng, nguồn AI và nơi đọc tài liệu.",
        "Trình diễn · phạm vi và khả năng tái hiện.",
    )
    return provenance


def stamp(seconds, srt=False):
    minutes, remainder = divmod(seconds, 60)
    return f"00:{minutes:02}:{remainder:02},000" if srt else f"{minutes:02}:{remainder:02}"


def cut(raw, scenes, temp):
    ff = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    marker = run(
        *ff,
        "-i",
        raw,
        "-vf",
        "fps=25,crop=8:8:1592:892,scale=1:1:flags=area,format=rgb24",
        "-f",
        "rawvideo",
        "-",
        capture_output=True,
    ).stdout[::3]
    cursor = 0
    for index, (seconds, *_) in enumerate(scenes, 1):

        while cursor < len(marker):
            while cursor < len(marker) and marker[cursor] >= 231:
                cursor += 1
            start = cursor
            while cursor < len(marker) and marker[cursor] < 231:
                cursor += 1
            samples = sorted(marker[start:cursor])
            if len(samples) >= 9:
                if abs(samples[len(samples) // 2] - index * 8) > 4:
                    raise RuntimeError(f"Wrong sync marker for scene {index}")
                break
        else:
            raise RuntimeError(f"Missing sync marker for scene {index}")
        duration = min(seconds, (cursor - start - 3) / 25)
        vf = f"trim=duration={duration},setpts=PTS-STARTPTS,fps=30,drawbox=x=1584:y=884:w=16:h=16:color=0xfff6e9:t=fill,tpad=stop_mode=clone:stop_duration={seconds}"
        run(
            *ff,
            "-ss",
            f"{(start+1)/25:.3f}",
            "-i",
            raw,
            "-vf",
            vf,
            "-frames:v",
            seconds * 30,
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-maxrate",
            "2100k",
            "-bufsize",
            "2500k",
            "-pix_fmt",
            "yuv420p",
            temp / f"clip-{index:02}.mp4",
        )
    listing = temp / "concat.txt"
    listing.write_text(
        "\n".join(f"file 'clip-{index:02}.mp4'" for index in range(1, len(scenes) + 1)), encoding="ascii"
    )
    movie = temp / "finora-demo.mp4"
    run(*ff, "-f", "concat", "-safe", "0", "-i", listing, "-c", "copy", "-movflags", "+faststart", movie)
    result = json.loads(
        run(
            "ffprobe",
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-print_format",
            "json",
            movie,
            capture_output=True,
        ).stdout
    )
    actual = float(result["format"]["duration"])
    stream = result["streams"][0]
    assert (
        abs(actual - sum(scene[0] for scene in scenes)) < 0.12
        and 210 <= actual <= 285
        and movie.stat().st_size <= 80_000_000
    )
    assert (stream["codec_name"], stream["r_frame_rate"], stream["width"], stream["height"]) == (
        "h264",
        "30/1",
        1600,
        900,
    )
    frames = temp / "frames"
    frames.mkdir()
    run(
        *ff,
        "-i",
        movie,
        "-vf",
        r"select=gte(n\,150)*not(mod(n-150\,300))",
        "-fps_mode",
        "vfr",
        "-threads",
        "2",
        frames / "frame-%02d.png",
    )
    assert 20 <= len(list(frames.glob("frame-*.png"))) <= 30
    return movie, frames, actual


def publish(movie, frames, actual, scenes, provenance, mode, sources):
    out = [
        "# Finora · Kịch bản video vòng 2",
        "",
        f'**Bản quay:** {provenance} · {stamp(round(actual))} · 1600 × 900 · H.264 / 30 fps · {movie.stat().st_size:,} byte. Chế độ `{mode}`; {sources.count("ai")}/{len(sources)} kết quả điều tra, đề xuất xử lý và đề xuất kênh có nguồn AI (không đồng nghĩa mọi đoạn do AI viết).',
        "",
        "Dữ liệu BTC tại 23:59:59 ngày 02/12/2026 (UTC+7). Video không cần thuyết minh: hai dòng dưới khung sản phẩm là lời dẫn; tệp SRT có cùng mốc. Các thẻ toàn màn hình là chú thích dựng phim, không phải màn sản phẩm. Thẻ lỗi HTTP lấy kết quả từ API; thẻ sáu dòng Shopee đọc đúng các trường trong CSV. Không dùng fixture giao diện.",
        "",
        "**Đối chiếu đề:** [§7, §8 mục 11 và Part C](../../competition/H4B%20S1_Round%202_Topic%202_Case.md). BA = phân tích kinh doanh; Thiết kế = giải pháp và vận hành có trách nhiệm; MVP = đúng số liệu, quy trình và biên; Trình diễn = khả năng kiểm chứng.",
        "",
        "| Thời gian | Cảnh | Phụ đề trên hình | Thao tác và chứng từ | Tiêu chí được chứng minh |",
        "|---|---|---|---|---|",
    ]
    subs = []
    at = 0
    for index, (seconds, label, caption, action, proof) in enumerate(scenes, 1):
        end = at + seconds
        out.append(
            f'| {stamp(at)}–{stamp(end)} | {label} | {caption.replace(chr(10),"<br>")} | {action} | {proof} |'
        )
        subs.append(f"{index}\n{stamp(at,True)} --> {stamp(end,True)}\n{caption}\n")
        at = end
    out += [
        "",
        "**Quay lại:** từ gốc repo, chạy `python -B scripts/record_demo.py` (Python Playwright có bộ ghi video, Microsoft Edge, Node, Git, ffmpeg/ffprobe). Ba cổng 38100/38000/38080 phải trống. Recorder dùng DB tạm; thử cache trên DB mới, vô hiệu mạng nhà cung cấp khi thử cache, chỉ gọi là phát lại nếu toàn bộ đầu ra cần có đều trúng. Nếu không, khởi động lại sạch với AI trực tiếp. Không sao chép tệp cấu hình bí mật.",
        "",
        "Để khớp chính xác commit nộp, chạy trên cây `src/` sạch tại commit đó. Ảnh QA lấy ở giây 5, 15, 25…; không ghi dữ liệu người mua vào storyboard.",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / "frames"
    dest.mkdir(exist_ok=True)
    for frame in frames.glob("frame-*.png"):
        shutil.copyfile(frame, dest / frame.name)
    (OUT / "script.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    (OUT / "finora-demo.srt").write_text("\n".join(subs), encoding="utf-8")
    shutil.copyfile(movie, OUT / movie.name)
    print(f"Done: {actual:.2f}s, {movie.stat().st_size} bytes, {mode}", flush=True)


def produce(temp, mode, sources):
    revision = run(
        "git", "rev-parse", "--short", "HEAD", cwd=ROOT, capture_output=True, text=True
    ).stdout.strip()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge")
        context = browser.new_context(
            viewport=SIZE,
            record_video_dir=temp,
            record_video_size=SIZE,
            locale="vi-VN",
            timezone_id="Asia/Ho_Chi_Minh",
        )
        page = context.new_page()
        video = page.video
        try:
            director = Director(page, False)
            provenance = film(director, mode, sources, revision)
        finally:
            context.close()
            browser.close()
        raw = video.path()
    (temp / "edit-list.json").write_text(
        json.dumps([str(raw), director.scenes, provenance, mode, sources], ensure_ascii=False),
        encoding="utf8",
    )
    movie, frames, actual = cut(raw, director.scenes, temp)
    publish(movie, frames, actual, director.scenes, provenance, mode, sources)


def main():
    gate()
    with tempfile.TemporaryDirectory(prefix="finora-video-") as folder:
        temp = Path(folder)
        for mode in ["cached", "live"]:
            database = temp / mode
            database.mkdir()
            print("Starting " + mode, flush=True)
            with services(database, mode):
                sources = source_summary()
                if mode == "cached" and "fallback" in sources:
                    continue
                produce(temp, mode, sources)
                break


if __name__ == "__main__":
    main()
