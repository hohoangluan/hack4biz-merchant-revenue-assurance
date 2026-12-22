"""Replay a local copy of the independent synthetic print probe through actual PDF ingestion."""
import argparse
from io import BytesIO
from pathlib import Path
import re
import runpy
import sys
from time import monotonic

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from backend.policy_catalog.pdf_reader import read_pdf
from backend.policy_intake.transcription import _rebuild, _regions, suggestion


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('probe', type=Path, help='Path to the trusted synthetic probe.py fixture')
    opts = cmd.parse_args()
    fixture = runpy.run_path(str(opts.probe))
    hits = total = pages = suggested = clean = mapped = regions = 0
    for parts in fixture['SAMPLES']:
        key, im, _, labels = fixture['sample'](parts)
        for variant in fixture['KINDS']:
            image = Image.fromarray(fixture['capture'](im, variant))
            data = BytesIO()
            image.save(data, 'PDF', resolution=image.width/8.27 if image.width < image.height else image.height/8.27,
                       quality=97)
            then = monotonic()
            result, _ = read_pdf(data.getvalue())
            page = result[0]
            assert page['method'] == 'ocr' and page['confidence'] is not None
            text = fixture['norm'](page['text'])
            missing = [k for k,v in labels.items() if not re.search(r'(?<!\w)'+re.escape(v)+r'(?!\w)',text)]
            cells,suffix = _regions(page['text'],page.get('layout',[]))
            regions += len(cells)
            mapped += sum(bool(cell['box']) for cell in cells)
            assert _rebuild(cells,[c['text'] for c in cells],suffix)[0]==page['text']
            after = fixture['norm'](_rebuild(cells,[suggestion(c['text']) for c in cells],suffix)[0])
            unresolved = [k for k,v in labels.items() if not re.search(r'(?<!\w)'+re.escape(v)+r'(?!\w)',after)]
            suggested += len(labels)-len(unresolved)
            clean += not unresolved
            hits += len(labels)-len(missing)
            total += len(labels)
            pages += not missing
            print(key, variant, page['confidence'], round(monotonic()-then,2), missing, unresolved, flush=True)
    print(hits, '/', total, 'exact pages', pages)
    print('If all spelling suggestions were taken', suggested, '/', total, 'exact pages', clean)
    print('Regions with source coordinates',mapped,'/',regions)


if __name__ == '__main__':
    main()
