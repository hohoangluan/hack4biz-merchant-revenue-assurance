#!/usr/bin/env python3
"""Build one self-contained slide HTML from one-file-per-slide sources.

usage:
  python build.py [DECK_DIR]              build the deck (default: folder of this script)
  python build.py [DECK_DIR] --shots      build, then screenshot every slide into DECK_DIR/shots
  python build.py [DECK_DIR] --shots 4 8:2  screenshot slide 4, and slide 8 after 2 steps

Deck layout: deck.json, slides/NN-name.html, theme/{shell.html,fonts.css,base.css,engine.js}, assets/
deck.json keys: title, footer, sections (list), output (path relative to deck),
                optional: lang ("vi" | "en" ...), theme (folder), palette (css file), newline ("crlf" | "lf")
"""
import base64
import json
import mimetypes
import re
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

BLOCKS = {
    "style": re.compile(r"<style data-slide>\n(.*?)\n</style>", re.S),
    "hook": re.compile(r"<script data-hook>\n(.*?)\n</script>", re.S),
    "init": re.compile(r"<script data-init>\n(.*?)\n</script>", re.S),
    "notes": re.compile(r'<script type="text/notes">\n(.*?)\n?</script>', re.S),
}
SECTION = re.compile(r"<section\b.*</section>", re.S)
ASSET = re.compile(r'(\bsrc="|url\()((?:assets|evidence)/[^"()]+)(?=["\)])')
MIME = {".woff2": "font/woff2", ".woff": "font/woff", ".webp": "image/webp", ".svg": "image/svg+xml"}


def fail(msg):
    sys.exit("build error: " + msg)


def read(path):
    if not path.is_file():
        fail(f"missing file {path}")
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def parse_notes(text):
    notes = {"say": [], "remind": []}
    for para in re.split(r"\n\s*\n", text.strip()):
        para = " ".join(line.strip() for line in para.split("\n")).strip()
        if not para:
            continue
        if para.startswith(">"):
            notes["remind"].append(para[1:].strip())
        else:
            notes["say"].append(para)
    return notes


N18 = (
    ('Thiếu chứng từ nền tảng', 'thiếu chứng từ kế toán giao dịch nền tảng'),
    ('Thiếu quy trình kiểm soát hoàn, chiết khấu', 'thiếu quy trình kiểm soát hoàn đơn, chiết khấu'),
    ('Không đối chiếu được doanh thu hai sàn', 'không đối chiếu được doanh thu Shopee, TikTok'),
)


def survey(text):
    """Import the three published rates in BRD §04, without inferring counts from the survey size."""
    paragraph, = [s for s in text.splitlines() if '80 SME' in s and '(N18)' in s and 'Bảng 2' in s]
    if '2024' not in paragraph or 'có thể trùng' not in paragraph:
        raise ValueError('N18 sample or survey period has changed')
    rows = {}
    for label, phrase in N18:
        literal, = re.findall(r'(\d+(?:,\d+)?)% ' + re.escape(phrase), paragraph)
        value = Decimal(literal.replace(',', '.'))
        if not 0 < value <= 100:
            raise ValueError(f'Invalid N18 rate for {label}')
        rows[label] = value
    return rows


def render_survey(template, brd):
    rates = survey(brd)
    scale = min(Decimal('9.4'), Decimal(498) / max(rates.values()))
    for key, (label, value) in zip(('evidence', 'refunds', 'sales'), rates.items()):
        width = round(value * scale)
        parts = dict(label=label, width=width, left=575 + width + 22,
                     value=format(value.normalize(), 'f').replace('.', ','))
        for field, replacement in parts.items():
            token = '{{N18.' + key + '.' + field + '}}'
            if template.count(token) != 1:
                raise ValueError(f'Missing or duplicate survey field {token}')
            template = template.replace(token, str(replacement))
    return template


def parse_slide(path):
    text = read(path)
    if '{{N18.' in text:
        text = render_survey(text, read(path.parents[3] / 'brd/brd.md'))
    slide = {"name": path.name}
    for key, rx in BLOCKS.items():
        found = rx.findall(text)
        if len(found) > 1:
            fail(f"{path.name}: more than one {key} block")
        slide[key] = found[0] if found else ""
        text = rx.sub("", text)
    match = SECTION.search(text)
    if not match:
        fail(f"{path.name}: no <section>...</section>")
    slide["section"] = match.group(0)
    return slide


def lint(slides, sections):
    ids = {}
    for s in slides:
        html, name = s["section"], s["name"]
        opening = html[: html.index(">") + 1]
        sid = re.search(r'\sid="([^"]+)"', opening)
        if sid:
            if sid.group(1) in ids:
                fail(f'{name}: section id "{sid.group(1)}" already used by {ids[sid.group(1)]}')
            ids[sid.group(1)] = name
        sec = re.search(r'data-sec="(\d+)"', opening)
        if not sec or not re.search(r'data-dur="\d+"', opening):
            fail(f"{name}: <section> needs data-sec and data-dur")
        if not 1 <= int(sec.group(1)) <= len(sections):
            fail(f"{name}: data-sec={sec.group(1)} but deck.json has {len(sections)} sections")
        nodes = set(re.findall(r'data-n="([^"]+)"', html))
        for edge in re.findall(r'data-e="([^"]+)"', html):
            for end in edge.split(">"):
                if end.split(":")[0] not in nodes:
                    fail(f'{name}: edge "{edge}" points to missing node data-n="{end.split(":")[0]}"')


def inline_assets(html, roots):
    missing = set()

    def repl(m):
        for root in roots:
            file = root / m.group(2)
            if file.is_file():
                mime = MIME.get(file.suffix.lower()) or mimetypes.guess_type(file.name)[0] or "application/octet-stream"
                return f"{m.group(1)}data:{mime};base64,{base64.b64encode(file.read_bytes()).decode()}"
        if m.group(2).startswith("assets/"):
            fail(f"missing asset {m.group(2)}")
        missing.add(m.group(2))
        return m.group(0)

    return ASSET.sub(repl, html), sorted(missing)


def build(deck):
    cfg = json.loads(read(deck / "deck.json"))
    theme = (deck / cfg.get("theme", "theme")).resolve()
    out = (deck / cfg["output"]).resolve()
    files = sorted((deck / "slides").glob("*.html"))
    if not files:
        fail(f"no slides in {deck / 'slides'}")
    slides = [parse_slide(f) for f in files]
    sections = cfg["sections"]
    lint(slides, sections)

    css = read(theme / "fonts.css") + read(theme / "base.css")
    slide_css = "".join(s["style"] + "\n\n" for s in slides if s["style"])
    css = css.replace("/*@slide-css*/", slide_css, 1) if "/*@slide-css*/" in css else css + slide_css
    if cfg.get("palette"):
        css += read(deck / cfg["palette"])

    notes = json.dumps([parse_notes(s["notes"]) for s in slides], ensure_ascii=False).replace("</script", "<\\/script")
    secs = "[" + ",".join("'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'" for s in sections) + "]"
    js = read(theme / "engine.js")
    for marker, value in (
        ("/*@sections*/", secs),
        ("/*@hooks*/", ",\n".join(s["hook"] for s in slides if s["hook"])),
        ("/*@init*/", "\n\n".join(s["init"] for s in slides if s["init"])),
        ("/*@notes*/", notes),
    ):
        js = js.replace(marker, value, 1)

    html = read(theme / "shell.html").replace("{{title}}", cfg["title"]).replace("{{lang}}", cfg.get("lang", "vi")).replace("{{footer}}", cfg["footer"])
    body = "".join(f"<!-- {i:02d} -->\n{s['section']}\n\n" for i, s in enumerate(slides, 1))
    for marker, value in (("/*@css*/", css), ("<!--@slides-->", body), ("/*@js*/", js)):
        html = html.replace(marker, value, 1)

    html, missing = inline_assets(html, [deck, theme.parent, out.parent])
    if cfg.get("newline") == "crlf":
        html = html.replace("\n", "\r\n")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(html.encode("utf-8"))
    total = sum(int(re.search(r'data-dur="(\d+)"', s["section"]).group(1)) for s in slides)
    print(f"built {out} ({len(slides)} slides, {out.stat().st_size // 1024} KB, {total // 60}:{total % 60:02d} talk time)")
    if missing:
        print(f"not found, left as placeholder: {', '.join(missing)}")
    return out, len(slides)


def screenshots(deck, out, count, wanted):
    candidates = [
        shutil.which("msedge"), shutil.which("chrome"), shutil.which("chromium"), shutil.which("google-chrome"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    browser = next((c for c in candidates if c and Path(c).is_file()), None)
    if not browser:
        fail("no Edge/Chrome found for --shots")
    shots = deck / "shots"
    shots.mkdir(exist_ok=True)
    # screenshot a copy where every transition, animation and counter is already finished
    freeze = ("<style>*,*::before,*::after{transition:none!important;animation-duration:.01ms!important;"
              "animation-delay:0s!important;animation-iteration-count:1!important}</style>"
              "<script>window.requestAnimationFrame=f=>setTimeout(()=>f(performance.now()+1e6),0)</script></head>")
    page = out.read_text(encoding="utf-8").replace("</head>", freeze, 1)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for item in wanted or [str(n) for n in range(1, count + 1)]:
            n, _, step = item.partition(":")
            n, step = int(n), int(step or 0)
            copy = Path(tmp) / f"shot-{n}-{step}.html"
            advance = f"<script>for(let i=0;i<{step};i++)next()</script></body>"
            copy.write_text(page.replace("</body>", advance, 1) if step else page, encoding="utf-8")
            png = shots / (f"{n:02d}-step{step}.png" if step else f"{n:02d}.png")
            png.unlink(missing_ok=True)
            subprocess.run(
                [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                 f"--user-data-dir={Path(tmp) / 'profile'}", "--window-size=1280,720", "--force-device-scale-factor=1",
                 "--virtual-time-budget=5000", f"--screenshot={png}", f"{copy.as_uri()}#{n}"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90,
            )
            print(f"shot {png}" if png.is_file() else f"shot FAILED for slide {item}")


def export_presentation(deck, out):
    from playwright.sync_api import sync_playwright
    from pptx import Presentation
    from win32com.client import DispatchEx

    output = deck.parent / 'finora-project-overview.pptx'
    archive = deck.parent / 'archive' / 'finora-project-overview-native.pptx'
    if output.exists() and not archive.is_file():
        fail('archive the native presentation before replacing it')
    presentation = Presentation()
    presentation.slide_width, presentation.slide_height = 12192000, 6858000
    presentation.core_properties.title = 'Finora | AI Merchant Revenue Assurance'
    presentation.core_properties.author = 'Finora'
    renders = deck / 'shots' / 'full-hd'
    renders.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel='msedge')
        page = browser.new_page(viewport={'width':1280,'height':720}, device_scale_factor=1.5,
                                reduced_motion='reduce')
        page.goto(out.as_uri())
        page.add_style_tag(content='#nav{display:none!important} *{transition:none!important}')
        page.evaluate('document.fonts.ready')
        for index, source in enumerate(sorted((deck / 'slides').glob('*.html'))):
            page.evaluate('index => {go(index); setStep(Number(slides[index].dataset.steps || 0))}', index)
            page.evaluate('async () => {await Promise.all([...document.images].map(image=>image.decode())); await document.fonts.ready; await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))}')
            page.wait_for_function('!document.querySelector(".slide.leaving")')
            image = renders / f'{index+1:02d}.png'
            page.screenshot(path=str(image))
            slide = presentation.slides.add_slide(presentation.slide_layouts[6])
            picture = slide.shapes.add_picture(str(image), 0, 0, presentation.slide_width, presentation.slide_height)
            picture.name = page.locator('.slide.active h1, .slide.active h2:visible').first.inner_text()
            notes = parse_notes(parse_slide(source)['notes'])
            slide.notes_slide.notes_text_frame.text = '\n\n'.join(notes['say'] + notes['remind'])
        browser.close()
    presentation.save(output)
    previews = deck.parent / 'slides-preview'
    previews.mkdir(exist_ok=True)
    app = DispatchEx('PowerPoint.Application')
    document = app.Presentations.Open(str(output), ReadOnly=True, WithWindow=False)
    try:
        for slide in document.Slides:
            slide.Export(str(previews / f'slide-{slide.SlideIndex:02d}.png'), 'PNG', 1600, 900)
    finally:
        document.Close()
        if not app.Presentations.Count:
            app.Quit()
    print(f'exported {output} and {len(presentation.slides)} PowerPoint previews')

if __name__ == "__main__":
    args = sys.argv[1:]
    pptx = '--pptx' in args
    if pptx:
        args.remove('--pptx')
    shots = "--shots" in args
    wanted = []
    if shots:
        i = args.index("--shots")
        wanted = args[i + 1:]
        args = args[:i]
    deck_dir = Path(args[0]).resolve() if args else Path(__file__).resolve().parent
    result, n_slides = build(deck_dir)
    if shots:
        screenshots(deck_dir, result, n_slides, wanted)
    if pptx:
        export_presentation(deck_dir, result)
