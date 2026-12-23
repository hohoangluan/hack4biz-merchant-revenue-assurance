"""Build a local, auditable judge bundle without staging, publishing or reading .env.

The ZIP follows sections 6.1 and 9.2 of the Round 2 booklet: one file per deliverable at the root, named after the team,
and everything else in "Supporting files".
Requires markdown-it-py (3 or 4), pypdf, python-docx and Playwright with Microsoft Edge. Video verification additionally needs ffprobe.
Example: python -B scripts/package_submission.py --commit <sha> --video film.mp4 --subtitles film.srt
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import posixpath as path
import re
import subprocess
import tempfile
from io import BytesIO
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
SUB = "docs/submission/"
ENTRY = SUB + "index.html"
TEAM = "Mây Trắng Qua Đồi"
REPO = "https://github.com/hohoangluan/hack4biz-merchant-revenue-assurance"
EXTRAS = "Supporting files"
# Paths below are relative to EXTRAS, so "../" is the root of the ZIP.
NAMED = {SUB + "finora-project-overview.pptx": f"../{TEAM}_Project Overview.pptx",
         SUB + "finora-project-overview-vi.pptx": f"../{TEAM}_Project Overview (Vietnamese).pptx",
         SUB + "finora-brd.docx": f"../{TEAM}_BRD.docx",
         SUB + "openapi.yaml": f"../{TEAM}_API Specification.yaml",
         SUB + "financial-model.xlsx": f"../{TEAM}_Financial Model.xlsx"}
FILM, CUES = f"../{TEAM}_Video Demo.mp4", f"../{TEAM}_Video Demo.srt"
OFFICE = ("finora-brd.docx", "financial-model.xlsx", "finora-project-overview.pptx",
          "finora-project-overview-vi.pptx")
DECK = SUB + "deck-v2/finora-deck-v2"
CORE = {"README.md", "docs/brd/brd.md", "docs/finora-system-overview.md", "docs/examples/showcase/README.md",
        *(SUB + f for f in ("README.md", "ui/README.md", "prompt-engineering.md",
                           "api-spec.md", "evaluation.md", "video/script.md"))}
# Do not include live video or build artefacts in the Git archive.
BLOCK = re.compile(r"(?i)(?:^|/)(?:\.env(?!\.example$)[^/]*|\.git|\.venv|\.cache|var|__pycache__|"
                   r"node_modules|\.claude|\.codex|H4B S1_Round 2_Topic 2_dataset|docs/competition)(?:/|$)|"
                   r"\.(?:log|sqlite.*|db|pem|pfx|key|pyc|mp4|srt|webm|mov)$|"
                   r"^docs/submission/(?:deck-v2/shots[^/]*|video/frames)/")
# Tracked on purpose, but left out here: the film is passed in with --video, raw measurements stay in the repository.
SKIP = re.compile(r"^docs/submission/(?:video/finora-demo\.(?:mp4|srt)|evaluation/(?:outputs\.csv|run\.json))$")
SECRET = re.compile(rb"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{55,}|"
                    rb"AIza[A-Za-z0-9_-]{32,}|sk-[A-Za-z0-9_-]{32,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
                    rb"(?i:[a-z]:[\\/]Users[\\/][^\\/\s]+[\\/]|file:/{3}home/[^/]+/))")
REF = re.compile(r'(?P<start>(?:href|src)="|url\()(?P<url>[^")]+)(?P<end>["\)])')
DIAGRAMS = ("business-flow-as-is", "business-flow-to-be", "sequence-investigation",
            "sequence-owner", "sequence-recovery")


def require(check, message):
    if not check:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def snapshot(commit):
    require(re.fullmatch("[0-9a-fA-F]{7,40}", commit), "Pass a Git commit hash")
    sha = git("rev-parse", "--verify", commit + "^{commit}").decode().strip()
    entries = {}
    for line in git("ls-tree", "-rz", sha).split(b"\0"):
        if not line:
            continue
        fields, name = line.split(b"\t", 1)
        mode, kind, blob = fields.split()
        name = name.decode()
        if SKIP.match(name):
            continue
        require(kind == b"blob" and mode in (b"100644", b"100755"), f"Not a file: {name}")
        require(not BLOCK.search(name), f"Excluded path in Git snapshot: {name}")
        entries[name] = (mode, blob)
    require(len({n.casefold() for n in entries}) == len(entries), "Case-insensitive name collision")
    # Read the unmodified Git blobs. Windows Git archive can apply core.autocrlf.
    request = b"".join(blob + b"\n" for _, blob in entries.values())
    stream = BytesIO(subprocess.check_output(["git", "cat-file", "--batch"], cwd=ROOT, input=request))
    files = {}
    for name, (_, expected) in entries.items():
        oid, kind, size = stream.readline().split()
        require(oid == expected and kind == b"blob", f"Missing blob: {name}")
        data = stream.read(int(size))
        require(len(data) == int(size) and stream.read(1) == b"\n", f"Incomplete blob: {name}")
        files[name] = data
    return sha, files, {n for n, (mode, _) in entries.items() if mode == b"100755"}


def validate(files):
    required = CORE | {ENTRY, SUB + "diagrams/index.html", DECK + ".html", DECK + "-vi.html",
                       "scripts/run_services.py", "pyproject.toml", ".env.example"}
    require(not required.difference(files), f"Missing: {sorted(required.difference(files))}")
    for name, data in files.items():
        require(not BLOCK.search(name) and not SECRET.search(data), f"Check sensitive material: {name}")
    env = files[".env.example"].decode("utf-8-sig")
    require(not re.search(r"(?im)^\w*(?:KEY|TOKEN|PASSWORD|SECRET)\w*\s*=[ \t]*[^\s#]", env),
            "Non-empty credential in .env.example")
    for file in OFFICE:
        with ZipFile(BytesIO(files[SUB + file])) as z:
            require(z.testzip() is None, f"Corrupt Office file: {file}")
            props = ET.fromstring(z.read("docProps/core.xml"))
            for tag in ("creator", "lastModifiedBy"):
                require(props.findtext("{*}" + tag) in (None, "", "Finora"), f"Metadata: {file}/{tag}")
            for n in z.namelist():
                if n.endswith((".xml", ".rels")):
                    require(not SECRET.search(z.read(n)), f"Check paths in {file}/{n}")
            if file.endswith("docx"):
                text = "".join(ET.fromstring(z.read("word/document.xml")).itertext())
                require(all(x in text for x in ("US-M5", "US-M6", "US-M8", "US-M9", "No action, wait",
                                               "20%", "50%", "NPV")), "BRD coverage")
    for name in DIAGRAMS:
        base = SUB + "diagrams/" + name
        root = ET.fromstring(files[base + ".svg"])
        require(root.tag.endswith("svg") and root.get("viewBox"), f"Invalid SVG: {name}")
        require(files[base + ".png"].startswith(b"\x89PNG") and files[base + ".mmd"], f"Missing diagram: {name}")
    for order in ("ORD-00047", "ORD-00373", "ORD-02186", "ORD-00655"):
        for file in ("README.md", "docs/brd/brd.md", ENTRY, SUB + "prompt-engineering.md"):
            require(order in files[file].decode(), f"{order} missing from {file}")


STYLE = """
body{max-width:1120px;margin:auto;padding:22px 4%;font:16px/1.62 Segoe UI,sans-serif;color:#29221c;
background:#fffdfa;overflow-wrap:anywhere}a{color:#075e53;text-underline-offset:3px}
h1,h2,h3{line-height:1.28}h1{font-size:clamp(26px,3.2vw,38px)}h2{margin:38px 0 16px;padding-top:20px;
border-top:1px solid #d8ccbe}h3{margin-top:28px}h2:target,h3:target,:target{background:#fff0cd}
nav{border-bottom:1px solid #d8ccbe;padding:0 0 14px}nav a{display:inline-block;margin-right:26px}
code,pre{font:14px/1.55 Consolas,monospace;background:#f3efe8}pre,blockquote{padding:12px;overflow:auto}
blockquote{border-left:3px solid #bf5a29;background:#f9f4ee}img{max-width:100%}
.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-size:15px}
td,th{padding:10px 12px;vertical-align:top;text-align:left;border-bottom:1px solid #e4dbcf;min-width:115px}
th{background:#23483d;color:white}th code{background:none;color:inherit}tr:nth-child(even){background:#f7f4ee}
details{background:#f4efe7;padding:12px 20px}summary{cursor:pointer;font-weight:bold}
pre span:target{display:inline-block;width:100%}pre span a{display:inline-block;min-width:4ch;margin-right:16px}
@media print{nav,summary{display:none}table{font-size:10pt}tr{break-inside:avoid}.scroll{overflow:visible}}
"""


def frame(title, content, location, original):
    start = path.relpath("index.html", path.dirname(location)) + "#documents"
    source = quote(path.relpath("source/" + original, path.dirname(location)))
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width,initial-scale=1"><title>{html.escape(title)} · Finora</title>'
            f'<style>{STYLE}</style><nav><a href="{start}">← Finora submission</a>'
            f'<a href="{source}">Source file</a></nav><main>{content}</main></html>').encode()


def render_markdown(raw):
    md = MarkdownIt("commonmark").enable("table")
    opts = {}
    tokens = md.parse(raw, opts)
    seen, toc = set(), []
    for i, token in enumerate(tokens):
        if token.type == "heading_open":
            label = tokens[i + 1].content
            key = re.sub(r"[^\w -]", "", label.lower()).replace(" ", "-")
            target, n = key, 1
            while target in seen:
                target, n = f"{key}-{n}", n + 1
            seen.add(target)
            token.attrSet("id", target)
            if token.tag == "h2":
                toc.append(f'<li><a href="#{target}">{html.escape(label)}</a></li>')
    body = md.renderer.render(tokens, md.options, opts)
    body = re.sub(r'&lt;a id=&quot;([\w-]+)&quot;&gt;&lt;/a&gt;', r'<a id="\1"></a>', body)
    body = body.replace("<table>", '<div class="scroll" tabindex="0"><table>').replace("</table>", "</table></div>")
    if len(toc) > 3:
        body = body.replace("</h1>", '</h1><details><summary>Contents</summary><ol>' +
                            "".join(toc) + "</ol></details>", 1)
    return body


def reader(files, sha, media):
    extra, source_pages = {}, set()
    markdown = CORE | {n for n in files if n.endswith(".md") and n.startswith("docs/quality/")}
    markdown |= {n for n in files if n.endswith(".md") and n.startswith(("docs/architecture/", "docs/components/",
                                                                         "docs/examples/", "datasets/"))}
    directories = {p.as_posix() for n in files for p in PurePosixPath(n).parents}
    refs, errors = [], []

    def rewrite(original, location, body):
        def replace(m):
            url = urlsplit(html.unescape(m["url"]))
            if url.scheme or url.netloc or m["url"] == "#":
                return m[0]
            target = (path.normpath(path.join(path.dirname(original), unquote(url.path)))
                      if url.path else original)
            if SKIP.match(target) and "/video/" in target:  # The film sits beside the index in the package.
                return m["start"] + quote(path.relpath(FILM if target.endswith("mp4") else CUES, path.dirname(location))) + m["end"]
            if target.startswith("../") or (target not in files and target not in directories):
                errors.append(f"{original} -> {target}")
                return m[0]
            if target in NAMED:
                destination = NAMED[target]
            elif target in markdown or target in (SUB + "diagrams/index.html", ENTRY):
                destination = "index.html" if target == ENTRY else "reader/" + target + ".html"
            elif target.endswith((".py", ".js", ".mjs", ".mmd", ".md")):
                source_pages.add(target)
                destination = "reader/" + target + ".html"
            else:
                destination = "source/" + target
            suffix = ("?" + url.query if url.query else "") + ("#" + url.fragment if url.fragment else "")
            if url.fragment and destination.endswith(".html"):
                refs.append((original, destination, unquote(url.fragment)))
            link = quote(path.relpath(destination, path.dirname(location))) + suffix
            return m["start"] + link + m["end"]
        return REF.sub(replace, body)

    for original in sorted(markdown):
        text = files[original].decode("utf-8-sig")
        location = "reader/" + original + ".html"
        title = text.splitlines()[0].strip("# ")
        body = rewrite(original, location, render_markdown(text))
        extra[location] = frame(title, body, location, original)
    original = SUB + "diagrams/index.html"
    location = "reader/" + original + ".html"
    extra[location] = rewrite(original, location, files[original].decode()).encode()
    index = rewrite(ENTRY, "index.html", files[ENTRY].decode())
    index = index.replace("<!--COMMIT-->", f'<code>Git · {sha[:12]}</code>')
    index = index.replace("<!--RELEASE-->", f'<div>Application commit · <code>{sha}</code><br>'
                          '<a href="SHA256SUMS.txt">SHA-256 checksums</a></div>')
    if media:
        index = index.replace("<!--VIDEO_BUTTON-->", '<a href="#video">Watch the demo film</a>')
        index = index.replace("<!--VIDEO_PLAYER-->", '<section id="video"><h2>The demo film, recorded on the submitted code</h2>'
                              '<video controls playsinline preload="metadata" src="' + quote(FILM) + '">'
                              'Open the MP4 file in a player on your computer.</video>'
                              '<a href="' + quote(CUES) + '">English subtitles · SRT</a></section>')
        index = re.sub("<!--VIDEO_LINK-->.*?<!--/VIDEO_LINK-->", '<a href="#video">Watch</a>'
                       f'<a href="{quote(FILM)}">MP4</a><a href="{quote(CUES)}">SRT</a>', index)
    else:
        index = re.sub("<!--VIDEO_LINK-->.*?<!--/VIDEO_LINK-->", "This preview does not include the film.", index)
    extra["index.html"] = index.encode()
    for source in sorted(source_pages):
        location = "reader/" + source + ".html"
        lines = []
        for i, line in enumerate(files[source].decode("utf-8-sig").splitlines(), 1):
            if source.endswith(".md") and re.fullmatch(r'<a id="[\w-]+"></a>', line.strip()):
                lines.append(line.strip())
            lines.append(f'<span id="L{i}"><a href="#L{i}">{i}</a>{html.escape(line)}</span>')
        extra[location] = frame(source, f'<h2>{html.escape(source)}</h2><pre>' + "\n".join(lines) + "</pre>",
                                location, source)
    for original, dest, anchor in refs:
        # The deck opens a slide by its number: finora-deck-v2.html#7
        slides = files[DECK + ".html"].count(b'<section class="slide') if dest in (f"source/{DECK}.html", f"source/{DECK}-vi.html") else 0
        if anchor.isdigit() and 1 <= int(anchor) <= slides:
            continue
        if f'id="{anchor}"'.encode() not in extra.get(dest, files.get(dest.removeprefix("source/"), b"")):
            errors.append(f"{original} -> {dest}#{anchor}")
    require(not errors, "Unresolved judge links:\n" + "\n".join(errors))
    return extra


def inspect_media(video, subtitles, sha):
    if video is None and subtitles is None:
        return {}
    require(video and subtitles, "Provide both MP4 and SRT")
    meta = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                      "stream=codec_type:format=duration,format_name", "-of", "json", str(video.resolve())]))
    seconds = float(meta["format"]["duration"])
    require("mp4" in meta["format"]["format_name"] and any(s["codec_type"] == "video" for s in meta["streams"]),
            "Expected MP4 with a video stream")
    require(180 <= seconds <= 300, f"Expected 180–300 s, got {seconds:.2f} s")
    sub = subtitles.read_bytes()
    text = sub.decode("utf-8-sig")
    require(not SECRET.search(sub) and not re.search(r"\bH(?:12|40)\b|5be31de", text), "Check SRT")
    # A film cannot show the commit that contains it, so its script names the source tree it was recorded from.
    tree = git("rev-parse", f"{sha}:src").decode().strip()
    script = git("show", f"{sha}:{SUB}video/script.md").decode()
    require(f"`{tree[:10]}`" in script, f"The film was not recorded from src {tree[:10]}")
    times = re.findall(r"(?m)^(\d\d:\d\d:\d\d,\d{3}) --> (\d\d:\d\d:\d\d,\d{3})\s*$", text)

    def to_seconds(value):
        h, m, s, ms = map(int, re.split("[:,]", value))
        require(m < 60 and s < 60, "Invalid SRT timestamp")
        return 3600 * h + 60 * m + s + ms / 1000

    require(times and len(times) == text.count("-->"), "Invalid SRT timing")
    last = 0
    for start, end in times:
        require(last <= to_seconds(start) < to_seconds(end) <= seconds + 0.1, f"SRT timing near {start}")
        last = to_seconds(end)
    print(f"Video {seconds:.2f}s, {len(times)} cues")
    return {FILM: video.read_bytes(), CUES: sub}


PRINT = """@page{size:A4 landscape;margin:12mm}@page tall{size:A4 portrait;margin:12mm}body{max-width:none;padding:0;font-size:10.5pt}h1{font-size:22pt}
h2{font-size:15pt;margin-top:22px}h1,h2,h3,h4{break-after:avoid}table{font-size:9pt}td,th{min-width:0;padding:6px 8px;overflow-wrap:break-word}th{overflow-wrap:normal}
pre{white-space:pre-wrap}code,pre{font-size:8.5pt}img{display:block;margin:auto;max-height:125mm}p:has(+p>img){break-after:avoid}p:has(>img){break-inside:avoid}
.sheet h2{border:0;margin:0;padding:0 0 8px}.sheet img{max-height:145mm}.sheet~.sheet{break-before:page;page:tall}.sheet~.sheet img{max-height:245mm}
.box{background:#e7f1eb;padding:10px 18px}"""


def use_cases(brd):
    """Chapter 6 and Appendix F.6 of the BRD as a Word file of their own. The text, tables and styles are the BRD's."""
    from docx import Document
    document = Document(BytesIO(brd))
    names = {s.style_id: s.name for s in document.styles}
    kept, found = False, []
    for node in list(document.element.body):
        style = node.find("{*}pPr/{*}pStyle")
        name = names.get(next(iter(style.attrib.values()))) if style is not None else ""
        text = "".join(t.text or "" for t in node.iter("{*}t")) if name in ("Heading 1", "Heading 2") else ""
        if name == "Heading 1" or (name == "Heading 2" and re.match(r"F\.\d", text)):
            kept = text.startswith(("6. ", "F.6. "))
            found += [text] * kept
        if not kept and not node.tag.endswith("}sectPr"):
            node.getparent().remove(node)
    require(len(found) == 2, f"Use case chapters: {found}")
    used = set(re.findall(r'(?:embed|link|id)="(rId\d+)"', document.element.xml))
    for rid, rel in list(document.part.rels.items()):
        if rel.reltype.endswith("/image") and rid not in used:
            del document.part.rels[rid]
    document.paragraphs[0].insert_paragraph_before("Chapter 6 and Appendix F.6 of the Finora BRD. References to other sections, "
                                                   "figures and tables point to the BRD.", style="Normal")
    document.core_properties.title = "Finora | Use Cases & User Stories"
    out = BytesIO()
    document.save(out)
    return out.getvalue()


def documents(files, sha):
    """The deliverables the booklet wants as PDF or PNG, printed from the same Markdown and diagrams as the repository."""
    from playwright.sync_api import sync_playwright
    from pypdf import PdfWriter

    def data_uri(name):
        kind = {"svg": "svg+xml", "png": "png"}[name.rsplit(".", 1)[1]]
        return f"data:image/{kind};base64," + base64.b64encode(files[name]).decode()

    def body(original):
        def replace(m):
            url = urlsplit(html.unescape(m["url"]))
            if url.scheme or not url.path:
                return m[0]
            target = path.normpath(path.join(path.dirname(original), unquote(url.path)))
            if m["start"].startswith("src"):
                return m["start"] + data_uri(target) + m["end"]
            kind = "blob" if target in files or SKIP.match(target) else "tree"
            return m["start"] + f"{REPO}/{kind}/{sha}/{quote(target)}" + ("#" + url.fragment if url.fragment else "") + m["end"]
        return REF.sub(replace, render_markdown(files[original].decode("utf-8-sig"))).replace("<details>", "<details open>")

    def figure(name, title):
        return f'<h2>{title}</h2><img src="{data_uri(SUB + "diagrams/" + name + ".svg")}">'

    links = (f'<div class="box"><h2 style="border:0;margin:0;padding:0">Source code and demo video</h2><ul>'
             f'<li>GitHub repository: <a href="{REPO}">{REPO}</a></li>'
             f'<li>Submitted commit: <a href="{REPO}/tree/{sha}">{sha}</a></li>'
             f'<li>Clone: <code>git clone {REPO}.git</code>, then <code>git checkout {sha}</code></li>'
             f'<li>Demo video: <a href="{REPO}/blob/{sha}/{SUB}video/finora-demo.mp4">on GitHub</a>, also in this package as '
             f'{html.escape(path.basename(FILM))}</li></ul></div>')
    pages = {
        "UI Mockup": body(SUB + "ui/README.md"),
        "Prompt Engineering": body(SUB + "prompt-engineering.md"),
        "API Specification": body(SUB + "api-spec.md"),
        "Source Code & README": links + body("README.md"),
        "Sequence Diagram": "<h1>Finora · Sequence diagrams</h1><p>Slide 8 of the Project Overview shows the whole case on one page. "
                            "These three diagrams go down to the API calls.</p>" + "".join(f'<div class="sheet">{figure(name, title)}</div>' for name, title in (
                                ("sequence-investigation", "1. Investigation"),
                                ("sequence-recovery", "2. Approval and handoff"),
                                ("sequence-owner", "3. Business owner and data rights")))}
    out = {f"../{TEAM}_Use Cases & User Stories.docx": use_cases(files[SUB + "finora-brd.docx"])}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page()
        for name, content in pages.items():
            page.set_content(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Finora | {html.escape(name)}</title>'
                             f"<style>{STYLE}{PRINT}</style>{content}</html>")
            page.evaluate("Promise.all([...document.images].map(i => i.decode()))")
            pdf = PdfWriter(clone_from=BytesIO(page.pdf(prefer_css_page_size=True, print_background=True)))
            pdf.add_metadata({"/Title": f"Finora | {name}", "/Author": "Finora"})
            raw = BytesIO()
            pdf.write(raw)
            out[f"../{TEAM}_{name}.pdf"] = raw.getvalue()
        page = browser.new_page(viewport={"width": 1900, "height": 1000}, device_scale_factor=1.5)
        page.set_content(f"<style>{STYLE}body{{max-width:none;padding:30px}}img{{width:100%}}h2{{border:0;margin:20px 0}}</style>"
                         + figure("business-flow-as-is", "As-Is · The accountant collects and matches by hand")
                         + figure("business-flow-to-be", "To-Be · Rules calculate, AI investigates and drafts, people confirm and sign"))
        page.evaluate("Promise.all([...document.images].map(i => i.decode()))")
        out[f"../{TEAM}_Business Flow.png"] = page.screenshot(full_page=True)
        browser.close()
    for name, data in out.items():
        # Compressed PDF and Word streams are checked in their sources, in validate().
        require(not SECRET.search(data), f"Check sensitive material: {name}")
    return out


def write_bundle(sha, files, executable, media, output):
    validate(files)
    pages = reader(files, sha, bool(media))
    payload = {NAMED.get(name, "source/" + name): data for name, data in files.items()}
    payload.update(pages)
    payload.update(documents(files, sha))
    payload.update(media)
    payload["COMMIT.txt"] = (sha + "\n").encode("ascii")
    payload["SHA256SUMS.txt"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(payload.items())).encode()
    payload = {path.normpath(f"{EXTRAS}/{name}"): data for name, data in payload.items()}
    source = EXTRAS + "/source/"
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as private:
        draft = Path(private) / output.name
        with ZipFile(draft, "w") as bundle:
            for name, data in sorted(payload.items()):
                info = ZipInfo(name)
                info.compress_type = ZIP_STORED if name.endswith(".mp4") else ZIP_DEFLATED
                info.external_attr = (0o100755 if name.removeprefix(source) in executable else 0o100644) << 16
                bundle.writestr(info, data)
        with ZipFile(draft) as bundle:
            require(bundle.testzip() is None and set(bundle.namelist()) == set(payload), "ZIP verification")
        draft.replace(output)
    print(f"{len(files)} source files, {len(pages)} reader pages, {output}")
    print(f"Git {sha}\nSHA-256 {hashlib.sha256(output.read_bytes()).hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--subtitles", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    sha, files, executable = snapshot(args.commit)
    media = inspect_media(args.video, args.subtitles, sha)
    output = args.output or ROOT / "var/submission" / (f"{TEAM}_Round 2_Deliverables.zip" if media else "Finora-Preview.zip")
    require(output.suffix.lower() == ".zip", "Output must be a ZIP")
    write_bundle(sha, files, executable, media, output)


if __name__ == "__main__":
    main()
