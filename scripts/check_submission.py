"""Read-only DOC01/02 checks against the submitted BRD, native PowerPoint and HTML."""
import argparse
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import re
from runpy import run_path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DOCS = Path(__file__).resolve().parents[1] / 'docs'
SUB = DOCS / 'submission'
DECK = SUB / 'finora-deck.html'
builder = run_path(str(SUB / 'deck/build.py'))
survey = builder['survey']


def xml_text(package, member):
    doc = ET.fromstring(package.read(member))
    return '\n'.join(''.join(t.text or '' for t in p.findall('.//{*}t')) for p in doc.findall('.//{*}p'))


def ppt_chart(ppt):
    rel = ET.fromstring(ppt.read('ppt/slides/_rels/slide2.xml.rels'))
    assert any(n.get('Target') == '../charts/chart1.xml' for n in rel)
    chart = ET.fromstring(ppt.read('ppt/charts/chart1.xml'))
    series, = chart.findall('.//{*}barChart/{*}ser')
    assert series.find('{*}dLbls/{*}showVal').get('val') == '1'
    assert series.find('{*}dLbls/{*}numFmt').get('formatCode') == '0%'
    assert series.findtext('{*}cat/{*}strRef/{*}f') == 'Sheet1!$A$2:$A$4'
    assert series.findtext('{*}val/{*}numRef/{*}f') == 'Sheet1!$B$2:$B$4'
    rel = ET.fromstring(ppt.read('ppt/charts/_rels/chart1.xml.rels'))
    book, = [n.get('Target') for n in rel if n.get('Type').endswith('/package')]
    with ZipFile(BytesIO(ppt.read('ppt/' + book.removeprefix('../')))) as embedded:
        sheet = ET.fromstring(embedded.read('xl/worksheets/sheet1.xml'))
        cells = {n.get('r'): ''.join(n.itertext()) for n in sheet.findall('.//{*}c')}
    rows = {}
    for i in range(3):
        label = series.findtext(f"{{*}}cat//{{*}}pt[@idx='{i}']/{{*}}v")
        value = Decimal(series.findtext(f"{{*}}val//{{*}}pt[@idx='{i}']/{{*}}v"))
        assert cells[f'A{i + 2}'] == label and Decimal(cells[f'B{i + 2}']) == value, label
        rows[label] = value * 100
    return rows


def html_chart(source, expected):
    rows = list(re.finditer(r'>([^<>]+)</div>\s*<div aria-hidden="true" [^>]*?width:(\d+)px;'
                            r'height:32px;[^>]*></div>\s*<div [^>]*>(\d+(?:,\d+)?)%</div>', source))
    assert len(rows) == len(expected) and '80 SME' in source and 'N18' in source
    scale = Decimal(rows[0][2]) / Decimal(rows[0][3].replace(',', '.'))
    for row, (label, value) in zip(rows, expected.items()):
        assert row[1] == label and Decimal(row[3].replace(',', '.')) == value, label
        assert abs(Decimal(row[2]) - scale * value) <= 1, f'Bar width for {label}'


def thresholds(text, slide=False):
    if slide:
        pattern = r'giảm ≥(\d+)% thời gian trung vị cho 100 đơn và dùng lại ≥(\d+)%'
        assert 'Độ chính xác phải giữ nguyên hoặc tăng' in text
        assert 'Chưa đủ mẫu thì chưa kết luận' in text
    else:
        pattern = r'trung vị phút/100 đơn giảm ít nhất (\d+)%[^,]*, dùng lại ít nhất (\d+)%'
        assert 'độ đúng không giảm' in text and 'Thiếu mẫu' in text
        assert 'Giảm 19%, dùng lại 60%, độ đúng giữ nguyên vẫn chưa đạt' in text
    assert 'Dừng nhánh vi phạm an toàn' in text
    gate, = set(re.findall(pattern, text))
    return tuple(map(int, gate))


def decision(gate, reduction, reuse, accuracy_change, *, safe=True, adequate=True):
    if not safe:
        return 'dừng'
    if not adequate:
        return 'chưa kết luận'
    if reduction < gate[0] or reuse < gate[1] or accuracy_change < 0:
        return 'chưa đạt'
    return 'tiếp tục kiểm chứng'


def check_prompts():
    """Compare the rendered system messages, including the two board extensions."""
    sys.path.insert(0, str(DOCS.parent / 'src'))
    try:
        from backend.agents.prompts import load_prompt
        from backend.agents.board import board_prompt
        from backend.policy_agent.contract_reader import _PROMPT
    finally:
        sys.path.pop(0)
    text = (SUB / 'prompt-engineering.md').read_text(encoding='utf-8')
    versions = [('investigation', 5), ('policy', 2), ('policy', 3), ('recovery', 5),
                ('prevention', 6), ('note', None), ('owner_advice', 2)]
    for agent, version in versions:
        prompt = load_prompt(agent, version)
        if agent in ('prevention', 'recovery'):
            prompt = board_prompt(prompt, channel=agent == 'prevention')
        fingerprint = sha256(prompt.system.encode()).hexdigest()
        assert f'| {agent} {prompt.prompt_version} | `{fingerprint}` |' in text, agent
    assert sha256(_PROMPT.encode()).hexdigest() in text, 'contract_reader'
    print('Mục 8 · 7 system prompts + contract_reader OK')


def check():
    check_prompts()
    markdown = (DOCS / 'brd/brd.md').read_text(encoding='utf8')
    with ZipFile(SUB / 'finora-brd.docx') as doc:
        word = xml_text(doc, 'word/document.xml')
    reference = survey(markdown)
    assert survey(word) == reference, 'N18 Word vs Markdown'
    with ZipFile(SUB / 'finora-project-overview.pptx') as ppt:
        assert 'N18' in xml_text(ppt, 'ppt/slides/slide2.xml')
        assert ppt_chart(ppt) == reference, 'N18 native PowerPoint chart vs BRD'
        roadmap = xml_text(ppt, 'ppt/slides/slide10.xml')
    rendered = DECK.read_text(encoding='utf8')
    slides = []
    for filename in ('02-users.html', '10-roadmap.html'):
        section = builder['parse_slide'](SUB / 'deck/slides' / filename)['section']
        assert section in rendered, f'HTML differs from {filename}'
        slides.append(section)
    html_chart(slides[0], reference)
    gates = [thresholds(markdown), thresholds(word), thresholds(roadmap, True), thresholds(slides[1], True)]
    for gate in gates:
        assert gate == (20, 50) and decision(gate, 19, 60, 0) == 'chưa đạt'
    print('DOC01 · N18 ·', ', '.join(f'{label} {value:g}%' for label, value in reference.items()))
    print('DOC02 · Word, Markdown, PowerPoint, HTML · 19% / 60% / giữ nguyên → chưa đạt')


def screen():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as lib:
        browser = lib.chromium.launch(channel=os.getenv('FINORA_BROWSER', 'msedge'))
        for width in (1280, 1920):
            page = browser.new_page(viewport=dict(width=width, height=width * 9 // 16), reduced_motion='reduce')
            page.goto(DECK.as_uri() + '#2')
            chart = page.locator('#s02.active')
            chart.wait_for()
            page.evaluate('document.fonts.ready')
            result = chart.evaluate("""el => {
              const scale = el.getBoundingClientRect().width / el.offsetWidth;
              const nodes = [...el.children].filter(n => n.textContent.trim());
              const problem = nodes.filter(n => n.scrollWidth > n.clientWidth + 1 ||
                n.offsetLeft < 0 || n.offsetTop < 0 || n.offsetLeft + n.offsetWidth > el.clientWidth ||
                n.offsetTop + n.offsetHeight > el.clientHeight).map(n => n.textContent);
              const size = n => parseFloat(getComputedStyle(n).fontSize) * scale;
              return {problem, label: size(nodes.find(n=>n.textContent.includes('Thiếu chứng từ'))),
                percent: size(nodes.find(n=>/^\\d+%$/.test(n.textContent))), min: Math.min(...nodes.map(size))};
            }""")
            assert not result['problem'], result
            print(width, 'px', result)
            page.close()
        browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--screen', action='store_true')
    args = parser.parse_args()
    check()
    if args.screen:
        screen()
