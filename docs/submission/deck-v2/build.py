"""Build the two decks from one source: finora-deck-v2.html in English, finora-deck-v2-vi.html in Vietnamese.
Layout and figures live once, in deck.src.html. vi.json holds the Vietnamese for each piece of text on a slide.
Both get inline fonts, images and the speaker notes, from script.md in English and script-vi.md in Vietnamese.
Usage: python build.py [--shots]"""
import base64, io, json, re, sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
FONTS = HERE / 'assets/fonts'
SCRIPT = {'en': ('script.md', '## Script by slide', '## Questions the judges are likely to ask'),
          'vi': ('script-vi.md', '## Lời nói từng slide', '## Câu hỏi giám khảo')}
OUT = {'en': HERE / 'finora-deck-v2.html', 'vi': HERE / 'finora-deck-v2-vi.html'}

RANGES = {
 'vietnamese': 'U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB',
 'latin-ext': 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF',
 'latin': 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD',
}

def fonts_css():
    out = []
    for w in (400, 500, 600, 700, 800):
        for sub, rng in RANGES.items():
            b = base64.b64encode((FONTS / f'be-vietnam-pro-{w}-{sub}.woff2').read_bytes()).decode()
            out.append(f"@font-face{{font-family:'Be Vietnam Pro';font-weight:{w};font-style:normal;font-display:swap;"
                       f"src:url(data:font/woff2;base64,{b}) format('woff2');unicode-range:{rng}}}")
    return '\n'.join(out)

def notes(language):
    name, start, end = SCRIPT[language]
    text = (HERE / name).read_text(encoding='utf-8')
    parts = text[text.index(start):text.index(end)].split('### Slide ')[1:]
    return [' '.join(line[1:].strip() for line in part.splitlines() if line.startswith('>')) for part in parts]

def inline_img(m):
    p = HERE / m.group(1)
    im = Image.open(p).convert('RGB')
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=86, optimize=True)
    return 'src="data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode() + '"'

def vietnamese(html):
    """Swap every piece of English on the slides. A piece without a translation, or a translation nobody uses, stops the build."""
    words, used, missing = json.loads((HERE / 'vi.json').read_text(encoding='utf-8')), set(), []
    same = re.compile(r'(Finora|Fin|ra|VPBank( \+)?|MISA|SePay|Haravan|Mai|Khoa|Hà|Denim Dust|Góc Bếp|\d+[ab]|[A-D](–D)?|, Mây Trắng.*|.*\.(com|vn)(, \d+)?|NPV &gt; 0)')

    def slide(match):
        name = re.search(r'id="(\w+)"', match[0])[1]

        def piece(found):
            left, text, right = re.fullmatch(r'(\s*)(.*?)(\s*)', found[1], re.S).groups()
            key = next((k for k in (f'{name}|{text}', text) if k in words), None)
            if key:
                used.add(key)
                text = words[key]
            elif not re.search(r'[^\W\d_]', text):   # a bare number: Vietnamese swaps the two separators
                text = re.sub(r'(?<=\d)[.,](?=\d)', lambda dot: '.' if dot[0] == ',' else ',', text)
            elif not same.fullmatch(text):
                missing.append(text)
            return f'>{left}{text}{right}<'
        return re.sub(r'>([^<>]+)<', piece, match[0])

    html = re.sub(r'<section class="slide".*?</section>', slide, html, flags=re.S)
    assert not missing and not set(words) - used, (missing, set(words) - used)
    for old, new in (('<html lang="en">', '<html lang="vi">'), ('<title>Finora | Project Overview,', '<title>Finora | Tổng quan dự án,'), ('S1 Topic 2</title>', 'S1 Chủ đề 2</title>'),
                     ('Speaker notes, N to close', 'Lời nói, bấm N để đóng'), ('title="Previous"', 'title="Trang trước"'), ('title="Next"', 'title="Trang sau"'), ('Fullscreen (F)', 'Toàn màn hình (F)')):
        assert html.count(old) == 1, old
        html = html.replace(old, new)
    return html


def main():
    shots_dir = 'shots'
    source = (HERE / 'deck.src.html').read_text(encoding='utf-8')
    for language, out in OUT.items():
        html = vietnamese(source) if language == 'vi' else source
        html = html.replace('/*FONTS*/', fonts_css())
        html = html.replace('/*NOTES*/[]', json.dumps(notes(language), ensure_ascii=False))
        html = re.sub(r'src="(assets/[^"]+)"', inline_img, html)
        out.write_text(html, encoding='utf-8')
        print(f'{out.name}: {out.stat().st_size/1024:.0f} KB')
    if '--shots' in sys.argv:
        from playwright.sync_api import sync_playwright
        (HERE / shots_dir).mkdir(exist_ok=True)
        with sync_playwright() as p:
            try: b = p.chromium.launch()
            except Exception: b = p.chromium.launch(channel='chrome')
            pg = b.new_page(viewport={'width': 1920, 'height': 1080})
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            for language, out in OUT.items():
                for i in range(10):
                    pg.goto(out.as_uri() + f'#{i+1}'); pg.reload(); pg.wait_for_timeout(3600)
                    pg.screenshot(path=str(HERE / shots_dir / f'{language}-{i:02d}.png'))
            print('js errors:', errs); b.close()

if __name__ == '__main__':
    main()
