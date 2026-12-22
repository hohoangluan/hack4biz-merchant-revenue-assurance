"""Compare local OCR and Workers AI using synthetic fixtures only. No PDF upload API."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import os
import re
import sys
from tempfile import TemporaryDirectory
from time import monotonic
import unicodedata

from PIL import Image
from rapidfuzz.distance import Levenshtein

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backend.agents.llm import LLMError
from backend.policy_intake.cloudflare_ocr import MODEL, transcribe
from backend.policy_intake.transcription import suggestion
from backend.policy_catalog.pdf_reader import read_pdf
from ocr_holdout import PAGES, _render
from ocr_print_fixtures import KINDS, SAMPLES, capture, sample


def fixtures():
    for parts in SAMPLES:
        key, image, ref, labels = sample(parts)
        for variant in KINDS:
            yield key+'-'+variant, Image.fromarray(capture(image,variant)), ref, labels, None
    with TemporaryDirectory() as tmp:
        for spec in PAGES:
            page = _render(spec, Path(tmp))
            with Image.open(Path(tmp)/page['image']) as image:
                yield page['id'], image.copy(), page['text'], None, page['rows']


def norm(value):
    return ' '.join(unicodedata.normalize('NFC',value).lower().split())


def score(text, ref, labels, rows):
    expected = norm(ref)
    observed = norm(text)
    result = dict(edits=Levenshtein.distance(expected, observed), chars=len(expected))
    if labels:
        missing = [k for k,v in labels.items() if not re.search(r'(?<!\w)'+re.escape(v)+r'(?!\w)',observed)]
        result.update(correct=len(labels)-len(missing), total=len(labels), missing=missing)
    else:
        # Whole-row equality: signs, order, diacritics and all values must match.
        # Ignore only Markdown column separators, not punctuation inside the values.
        lines = [norm(line.replace('|',' ')) for line in text.splitlines() if line.strip()]
        from collections import Counter
        actual = Counter(lines)
        body = [norm(' '.join(row)) for row in rows[2:]]
        missing = []
        for i,line in enumerate(body,3):
            if actual[line]:
                actual[line] -= 1
            else:
                missing.append(i)
        result.update(correct=len(body)-len(missing), total=len(body), missing=missing)
    return result


def run(item):
    key, image, ref, labels, rows = item
    pdf = BytesIO()
    dpi = min(image.size)/8.27 if not rows else 170
    image.save(pdf,'PDF',resolution=dpi,quality=97)
    raw = pdf.getvalue()
    # Pillow's PDF encoder embeds a single DCT image. Send exactly that JPEG.
    start = raw.index(b'\xff\xd8')
    jpeg = raw[start:raw.index(b'\xff\xd9',start)+2]
    with Image.open(BytesIO(jpeg)) as check:
        assert check.size == image.size
    out = dict(id=key, image_sha256=sha256(jpeg).hexdigest())
    for name in ('local', 'cloudflare'):
        then = monotonic()
        try:
            if name=='local':
                pages,_ = read_pdf(raw)
                assert pages[0]['method']=='ocr'
                text = pages[0]['text']
            else:
                text = transcribe(jpeg)
        except (LLMError,ValueError) as error:
            out[name+'_error'] = type(error).__name__
            text = ''
        out[name] = dict(seconds=round(monotonic()-then,3), **score(text,ref,labels,rows))
        if name=='local':
            out['local_suggested'] = score(suggestion(text),ref,labels,rows)
    print(key, *(f"{name} {out[name]['correct']}/{out[name]['total']} {out[name]['seconds']}s" for name in ('local','cloudflare')),flush=True)
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live',required=True,action='store_true',help='send only generated images to Cloudflare')
    parser.add_argument('--out',type=Path,default=ROOT/'.cache/cloudflare-ocr/results.json')
    args=parser.parse_args()
    for key,sub in [('FINORA_OCR_DEPS','deps'),('FINORA_OCR_TESSDATA','tessdata')]:
        resource=ROOT/'var/policy-ocr'/sub
        if resource.is_dir():
            os.environ.setdefault(key,str(resource))
    args.out.parent.mkdir(parents=True,exist_ok=True)
    data = dict(model=MODEL,results=[])
    with ThreadPoolExecutor(max_workers=2) as pool:
        for result in pool.map(run,fixtures()):
            data['results'].append(result)
            args.out.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
