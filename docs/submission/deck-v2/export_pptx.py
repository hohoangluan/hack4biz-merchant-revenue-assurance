"""Turn the built deck into a PowerPoint file: one sharp picture per slide, the spoken script as notes.
Parts arrive with the timing of the HTML deck and slides fade into each other. On the architecture slide each click fades to the next cluster. The full diagram lies on top, so a printed or still copy is complete.

python docs/submission/deck-v2/export_pptx.py OUT.pptx [vi]    English deck, or the Vietnamese one with vi
Needs python-pptx, Pillow, Playwright and Microsoft Edge. Never writes over an existing file.
"""
from io import BytesIO
from pathlib import Path
import re
import sys

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from pptx import Presentation
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Emu, Pt

from build import SCRIPT

HERE = Path(__file__).parent
EASE = [float(v) for v in re.search(r'--e:cubic-bezier\(([^)]*)\)', (HERE / 'deck.src.html').read_text(encoding='utf-8'))[1].split(',')]
FILL = 'fill="hold"'
SLOWING = 'decel="100000" ' + FILL
out = Path(sys.argv[1])
vietnamese = sys.argv[2:] == ['vi']
source = HERE / f"finora-deck-v2{'-vi' if vietnamese else ''}.html"
if out.exists():
    sys.exit(f'{out} already exists')
name, start, end = SCRIPT['vi' if vietnamese else 'en']
script = (HERE / name).read_text(encoding='utf-8')
script = script[script.index(start):script.index(end)]
notes = ['\n'.join(line[1:].strip() for line in part.splitlines() if line.startswith('>'))
         for part in script.split('### Slide ')[1:]]


def clusters(page):
    """One sharp picture per cluster of the architecture slide."""
    page.add_style_tag(content='#s6 *{transition:none!important}')   # each picture shows its final state
    for step in range(1, page.evaluate('architectureSteps.length') + 1):
        page.evaluate(f'architectureSteps.show({step})')
        page.wait_for_timeout(100)
        yield BytesIO(page.screenshot(type='png'))
    page.evaluate('architectureSteps.show(0)')
    page.wait_for_timeout(100)


def layers_of(page):
    """The slide cut the way the HTML animates it: the still background, then each moving part as a clear picture."""
    parts = page.evaluate("""() => [...document.querySelectorAll('section.slide.active :is(.rv,.dr,.wf>svg)')].map((e, i) => {
        e.dataset.layer = i;
        const c = e.classList, d = getComputedStyle(e).getPropertyValue('--d').trim() || (c.contains('rv') ? '0s' : '.3s');   // the workflow arrows lie on the lanes, so they follow them
        const ms = d.endsWith('ms') ? parseFloat(d) : parseFloat(d) * 1000;
        return {ms, way: c.contains('dr') ? 'draw' : !c.contains('rv') ? 'fade' : c.contains('l') ? 'left' : c.contains('r') ? 'right' : c.contains('z') ? 'zoom' : 'up'}})""")
    shots = []
    for number in range(-1, len(parts)):
        page.evaluate("""n => { let t = document.getElementById('cut'); if (!t) { t = document.createElement('style'); t.id = 'cut'; document.head.append(t) }
            t.textContent = n < 0 ? '[data-layer],[data-layer] *{visibility:hidden!important}' :
              `html,body{background:none!important} body *{visibility:hidden!important}
               [data-layer="${n}"],[data-layer="${n}"] *{visibility:visible!important}
               [data-layer="${n}"] [data-layer],[data-layer="${n}"] [data-layer] *{visibility:hidden!important}` }""", number)
        shots.append(page.screenshot(type='png', omit_background=number >= 0))
    page.evaluate("document.getElementById('cut').remove()")
    return shots[0], list(zip(parts, shots[1:]))


def ease(t, x1=EASE[0], y1=EASE[1], x2=EASE[2], y2=EASE[3]):
    """The deck's CSS easing curve."""
    low, high = 0.0, 1.0
    for _ in range(40):
        k = (low + high) / 2
        low, high = (k, high) if 3 * (1 - k) ** 2 * k * x1 + 3 * (1 - k) * k * k * x2 + k ** 3 < t else (low, k)
    return 3 * (1 - k) ** 2 * k * y1 + 3 * (1 - k) * k * k * y2 + k ** 3


class Timeline:
    """PowerPoint animation of one slide: parts arrive by themselves, then each click fades to the next picture."""

    def __init__(self):
        self.last, self.steps = 2, []

    def node(self, attributes, children, start='<p:cond delay="0"/>'):
        self.last += 1
        return f'<p:par><p:cTn id="{self.last}" {attributes} fill="hold"><p:stCondLst>{start}</p:stCondLst><p:childTnLst>{children}</p:childTnLst></p:cTn></p:par>'

    def act(self, shape, ms, name='', more='', delay=None):
        self.last += 1
        wait = '' if delay is None else f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst>'
        name = name and f'<p:attrNameLst><p:attrName>{name}</p:attrName></p:attrNameLst>'
        return f'<p:cBhvr><p:cTn id="{self.last}" dur="{ms}" {more}>{wait}</p:cTn><p:tgtEl><p:spTgt spid="{shape.shape_id}"/></p:tgtEl>{name}</p:cBhvr>'

    def visible(self, shape, value, delay):
        return f'<p:set>{self.act(shape, 1, "style.visibility", FILL, delay)}<p:to><p:strVal val="{value}"/></p:to></p:set>'

    def step(self, effects, start):
        self.steps.append(self.node('', self.node('', ''.join(effects)), start))

    def arrive(self, moving):
        effects = []
        for shape, part in moving:
            way, body = part['way'], self.visible(shape, 'visible', 0)
            if way == 'draw':
                body += f'<p:animEffect transition="in" filter="wipe(left)">{self.act(shape, 900)}</p:animEffect>'
            else:
                body += f'<p:animEffect transition="in" filter="fade">{self.act(shape, 400)}</p:animEffect>'
            if way == 'zoom':
                body += f'<p:animScale>{self.act(shape, 850, more=SLOWING)}<p:from x="90000" y="90000"/><p:to x="100000" y="100000"/></p:animScale>'
            elif way not in ('draw', 'fade'):
                axis, offset = {'up': ('ppt_y', 24 / 720), 'left': ('ppt_x', -34 / 1280), 'right': ('ppt_x', 34 / 1280)}[way]
                keys = ''.join(f'<p:tav tm="{k * 5000}"><p:val><p:strVal val="#{axis}{offset * (1 - ease(k / 20)):+.5f}"/></p:val></p:tav>' for k in range(20))
                body += (f'<p:anim calcmode="lin" valueType="num">{self.act(shape, 850, axis, FILL)}<p:tavLst>{keys}'
                         f'<p:tav tm="100000"><p:val><p:strVal val="#{axis}"/></p:val></p:tav></p:tavLst></p:anim>')
            effects.append(self.node('presetID="10" presetClass="entr" presetSubtype="0" nodeType="withEffect"', body, f'<p:cond delay="{part["ms"]:.0f}"/>'))
        self.step(effects, '<p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>')

    def fade_out_on_click(self, shapes, ms=600):
        self.step([self.node(f'presetID="10" presetClass="exit" presetSubtype="0" nodeType="{"withEffect" if number else "clickEffect"}"',
                             f'<p:animEffect transition="out" filter="fade">{self.act(shape, ms)}</p:animEffect>' + self.visible(shape, 'hidden', ms - 1))
                   for number, shape in enumerate(shapes)], '<p:cond delay="indefinite"/>')

    def attach(self, slide, ms=350):
        fade = '<p:transition spd="med"{}><p:fade/></p:transition>'.format
        slow = fade(f' p14:dur="{ms}"')
        slide._element.append(parse_xml(
            f'<mc:AlternateContent {nsdecls("p")} xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">'
            f'<mc:Choice xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" Requires="p14">{slow}</mc:Choice>'
            f'<mc:Fallback>{fade("")}</mc:Fallback></mc:AlternateContent>'))
        turn = '<p:{0}CondLst><p:cond evt="on{1}" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:{0}CondLst>'.format
        slide._element.append(parse_xml(
            f'<p:timing {nsdecls("p")}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(self.steps)}'
            f'</p:childTnLst></p:cTn>{turn("prev", "Prev")}{turn("next", "Next")}</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'))


deck = Presentation()
deck.slide_width, deck.slide_height = Emu(12192000), Emu(6858000)
with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge')
    page = browser.new_page(viewport={'width': 1280, 'height': 720}, device_scale_factor=2, reduced_motion='reduce')
    for number, note in enumerate(notes, 1):
        page.goto(source.resolve().as_uri() + f'#{number}')
        page.reload()
        page.wait_for_timeout(3000)   # entrance animations end
        section = page.locator('section.slide.active')
        heading = section.locator('h1, h2').first
        title = re.sub(r'\s+', ' ', heading.inner_text()) if heading.count() else f'Slide {number}'
        title = title.replace('Fin ra', 'Finora')   # the logo draws its o as a ball
        slide = deck.slides.add_slide(deck.slide_layouts[5])   # title only: keeps an outline for screen readers
        slide.shapes.title.text = title
        slide.shapes.title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
        full = (0, 0, deck.slide_width, deck.slide_height)
        whole = page.screenshot(type='png')
        under = []
        if section.get_attribute('id') == 's6':
            under = [slide.shapes.add_picture(image, *full) for image in reversed(list(clusters(page)))]
        still, parts = layers_of(page)
        picture = slide.shapes.add_picture(BytesIO(still), *full)
        picture._element.nvPicPr.cNvPr.set('descr', re.sub(r'\s+', ' ', section.inner_text())[:1500])
        rebuilt, moving = Image.open(BytesIO(still)).convert('RGBA'), []
        for part, shot in parts:
            image = Image.open(BytesIO(shot)).convert('RGBA')
            box = image.getchannel('A').getbbox()
            if not box:
                continue
            rebuilt.alpha_composite(image)
            data = BytesIO()
            image.crop(box).save(data, 'PNG', optimize=True)
            data.seek(0)
            unit = deck.slide_width / image.width
            left, top, right, bottom = (round(v * unit) for v in box)
            moving.append((slide.shapes.add_picture(data, left, top, right - left, bottom - top), part))
        gap = ImageChops.difference(rebuilt.convert('RGB'), Image.open(BytesIO(whole)).convert('RGB')).convert('L')
        off = sum(gap.histogram()[24:])
        print(f'slide {number}: {len(moving)} moving parts, {off} pixels differ from the HTML', gap.point(lambda v: 255 * (v > 23)).getbbox() or '')
        timeline = Timeline()
        timeline.arrive(moving)
        if under:
            timeline.fade_out_on_click([picture, *(shape for shape, _ in moving)])
            for shape in reversed(under[1:]):
                timeline.fade_out_on_click([shape])
        timeline.attach(slide)
        slide.notes_slide.notes_text_frame.text = note
    browser.close()
assert len(deck.slides) == 10
deck.core_properties.author = deck.core_properties.last_modified_by = 'Finora'
deck.core_properties.title = 'Finora, Tổng quan dự án' if vietnamese else 'Finora, Project Overview'
deck.save(out)
print(out, f'{out.stat().st_size / 1e6:.1f} MB')
