"""Build finora-deck-v2.html: inline fonts, images and speaker notes from notes.md.
Usage: python build.py [--shots]  (English only)"""
import base64, io, json, re, sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
FONTS = HERE / 'assets/fonts'
MD = HERE / 'notes.md'
OUT = HERE / 'finora-deck-v2.html'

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

def notes():
    text = MD.read_text(encoding='utf-8')
    res = {}
    for m in re.finditer(r'^### (\d+)\. .*?(?=^### |^## )', text, re.S | re.M):
        body = m.group(0)
        q = re.search(r'\*\*Lời thuyết trình\*\*\s*\n((?:\s*>.*\n?)+)', body)
        if q:
            res[int(m.group(1))] = ' '.join(l.lstrip('> ').strip() for l in q.group(1).splitlines() if l.strip())
    return [res.get(i, '') for i in range(10)]

def inline_img(m):
    p = HERE / m.group(1)
    im = Image.open(p).convert('RGB')
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=86, optimize=True)
    return 'src="data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode() + '"'

def main():
    shots_dir = 'shots'
    html = (HERE / 'deck.src.html').read_text(encoding='utf-8')
    html = html.replace('/*FONTS*/', fonts_css())
    html = html.replace('/*NOTES*/[]', json.dumps(notes(), ensure_ascii=False))
    html = re.sub(r'src="(assets/[^"]+)"', inline_img, html)
    OUT.write_text(html, encoding='utf-8')
    print(f'{OUT.name}: {OUT.stat().st_size/1024:.0f} KB')
    if '--shots' in sys.argv:
        from playwright.sync_api import sync_playwright
        (HERE / shots_dir).mkdir(exist_ok=True)
        with sync_playwright() as p:
            try: b = p.chromium.launch()
            except Exception: b = p.chromium.launch(channel='chrome')
            pg = b.new_page(viewport={'width': 1920, 'height': 1080})
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            for i in range(10):
                pg.goto(OUT.as_uri() + f'#{i+1}'); pg.reload(); pg.wait_for_timeout(3600)
                pg.screenshot(path=str(HERE / shots_dir / f'{i:02d}.png'))
            print('js errors:', errs); b.close()

if __name__ == '__main__':
    main()
