"""Export the official Word BRD to docs/brd/brd.md, or verify that both still match.

docs/submission/finora-brd.docx is the source of truth. Never edit brd.md by hand.
Usage: python -B scripts/sync_brd.py [--check]
"""
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
WORD = ROOT / 'docs/submission/finora-brd.docx'
MARKDOWN = ROOT / 'docs/brd/brd.md'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
FIGURES = ('01-as-is', '02-to-be', '05-requirement-tree', '06-use-case', '04-finding-resolution',
           '03-case-lifecycle')
ANCHORS = {'6. ': 'use-cases', '11.7. ': 'pilot'}
SKIP = ('TABLE OF CONTENTS', 'LIST OF FIGURES', 'LIST OF TABLES')
HEAD = '''# Finora | Business Requirements Document (BRD)

The GitHub reading copy of the [official Word BRD](../submission/finora-brd.docx), exported by `scripts/sync_brd.py`. The draw.io sources of the diagrams are in [diagrams](diagrams/).
'''


def escape(text):
    return re.sub(r'([\\*<>|])', r'\\\1', text)


def runs(node, links, bold=True):
    """Return Markdown for the runs of a paragraph, merging neighbours with equal weight."""
    parts = []
    for child in node:
        if child.tag == W + 'hyperlink':
            text = ''.join(t.text or '' for t in child.iter(W + 't'))
            url = links.get(child.get(R + 'id'))
            if url and child.get(W + 'anchor'):
                url += '#' + child.get(W + 'anchor')
            if url and text != url and not text.startswith('http'):
                text = f'[{escape(text)}]({url})'
            elif not url:
                text = escape(text)
            parts.append((False, text))
        elif child.tag == W + 'r':
            text = ''.join(t.text or '' if t.tag == W + 't' else ' ' for t in child
                           if t.tag in (W + 't', W + 'tab', W + 'br'))
            weight = child.find(f'{W}rPr/{W}b')
            heavy = bold and weight is not None and weight.get(W + 'val') not in ('0', 'false')
            if text:
                parts.append((heavy, escape(text)))
    out = ''
    while parts:
        heavy, text = parts.pop(0)
        while parts and parts[0][0] == heavy:
            text += parts.pop(0)[1]
        if heavy and text.strip():
            lead, tail = text[:len(text) - len(text.lstrip())], text[len(text.rstrip()):]
            text = f'{lead}**{text.strip()}**{tail}'
        out += text
    return out.strip()


def plain(node):
    return ''.join(t.text or '' for t in node.iter(W + 't')).strip()


def card(rows):
    """Render a requirement, use case, scenario or user story card; Gherkin stays fenced for QE."""
    title = plain(rows[0][0])
    anchor = re.sub(r'[^a-z0-9]+', '-', title.split('.')[0].lower()).strip('-')
    out = [f'<a id="{anchor}"></a>', '#### ' + title]
    for label, value in rows[1:]:
        name, *rest = [plain(p) for p in label.findall(W + 'p')]
        lines = [plain(p) for p in value.findall(W + 'p')]
        if name.startswith('AC-'):
            out += [f'**{name} · {" ".join(rest)}**', '```gherkin\n' + '\n'.join(lines) + '\n```']
        elif name == 'User Story':
            out.append('> ' + ' '.join(re.sub(r'^(As a|I want|so that)', r'**\1**', escape(x)) for x in lines))
        else:
            name += f' ({" ".join(rest)})' if rest else ''
            out.append(f'**{name}.** ' + escape(' '.join(lines)))
    return out


def table(node, links):
    rows = [row.findall(W + 'tc') for row in node.findall(W + 'tr')]
    if len(rows[0]) == 1 and len(rows) > 1:
        return card(rows)
    body = []
    for i, row in enumerate(rows):
        cells = [' · '.join(filter(None, (runs(p, links, bold=False) for p in cell.findall(W + 'p')))) for cell in row]
        body.append('| ' + ' | '.join(cells) + ' |')
        if i == 0:
            body.append('|' + '---|' * len(cells))
    return ['\n'.join(body)]


def export(path=WORD):
    with ZipFile(path) as package:
        document = ET.fromstring(package.read('word/document.xml'))
        links = {n.get('Id'): n.get('Target') for n in
                 ET.fromstring(package.read('word/_rels/document.xml.rels')) if n.get('TargetMode') == 'External'}
    out, figures, started, skipping = [HEAD.strip()], iter(FIGURES), False, False
    figure = None
    for node in document.find(W + 'body'):
        if node.tag == W + 'tbl' and started and not skipping:
            out += table(node, links)
        if node.tag != W + 'p':
            continue
        style = node.find(f'{W}pPr/{W}pStyle')
        style = style.get(W + 'val') if style is not None else ''
        level = re.fullmatch(r'Heading(\d)', style)
        if style == 'TOCHeading':
            started, skipping = True, plain(node).startswith(SKIP)
            if not skipping:
                out.append('## ' + plain(node))
            continue
        started = started or bool(level)
        skipping = skipping and not level
        if not started or skipping or style.startswith(('TOC', 'TableofFigures')):
            continue
        if next(node.iter(W + 'drawing'), None) is not None:
            figure = next(figures)
            continue
        text = plain(node)
        if not text:
            continue
        if level:
            anchor = next((a for start, a in ANCHORS.items() if text.startswith(start)), None)
            if anchor:
                out.append(f'<a id="{anchor}"></a>')
            out.append('#' * (int(level[1]) + 1) + ' ' + text)
        elif style == 'Caption' and figure:
            out += [f'![{text}](diagrams/{figure}.png)', f'*{escape(text)}*']
            figure = None
        elif style == 'Caption':
            out.append(f'**{escape(text)}**')
        elif style == 'ListBullet':
            out.append('- ' + runs(node, links))
        else:
            text = runs(node, links)
            out.append(re.sub(r'^• ?', '- ', text))
    assert next(figures, None) is None, 'Figure list differs from the Word BRD'
    return '\n\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if '--check' in sys.argv:
        assert MARKDOWN.read_text(encoding='utf-8') == export(), 'brd.md differs from finora-brd.docx, run sync_brd.py'
        print('BRD Markdown matches the Word file')
    else:
        MARKDOWN.write_text(export(), encoding='utf-8', newline='\n')
        print(MARKDOWN.relative_to(ROOT))
