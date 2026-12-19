"""Local PDF worker. Pass bytes over pipes, never via argv or a shared upload path."""
from __future__ import annotations

from contextlib import ExitStack, closing
from io import BytesIO
import json
from math import ceil, isfinite
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore

MAX_PAGES = 50
MAX_CHARS = 200_000
MAX_SCANS = 10
MAX_PIXELS = 12_000_000
MAX_TOTAL_PIXELS = 90_000_000
MAX_SECONDS = 30
DPI = 300
MIN_CONFIDENCE = 0.80
_SLOTS = BoundedSemaphore(2)


def read_pdf(raw: bytes) -> tuple[list[dict], list[str]]:
    """Isolate parsing and rendering. A hard deadline covers the entire document."""
    if not raw.startswith(b'%PDF-') or not _SLOTS.acquire(blocking=False):
        raise ValueError('invalid PDF or reader busy')
    try:
        env = {k: os.environ[k] for k in ('SYSTEMROOT', 'WINDIR', 'PATH', 'LANG', 'LC_ALL', 'USERPROFILE',
                                        'HOME', 'LOCALAPPDATA') if k in os.environ}
        model = os.getenv('FINORA_OCR_TESSDATA') or Path.home() / '.cache' / 'finora' / 'tessdata'
        env['FINORA_OCR_TESSDATA'] = str(Path(model).resolve())
        if deps := os.getenv('FINORA_OCR_DEPS'):
            env['PYTHONPATH'] = str(Path(deps).resolve())
        with TemporaryDirectory(prefix='finora-pdf-') as temp:
            env.update(TMP=temp, TEMP=temp, TMPDIR=temp, OMP_THREAD_LIMIT='1', OMP_NUM_THREADS='1')
            result = subprocess.run(
                [sys.executable, '-B', '-P', str(Path(__file__).resolve())], cwd=temp, env=env,
                input=raw, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=MAX_SECONDS,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), check=True)
        pages, warnings = json.loads(result.stdout)
        return pages, warnings
    except subprocess.TimeoutExpired:
        raise ValueError('PDF reading timed out') from None
    except (OSError, subprocess.SubprocessError, ValueError):
        raise ValueError('unreadable PDF') from None
    finally:
        _SLOTS.release()


def _limit_worker():
    memory = 768 * 1024 * 1024
    if os.name == 'posix':
        import resource
        resource.setrlimit(resource.RLIMIT_CPU, (MAX_SECONDS, MAX_SECONDS))
        resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
    elif os.name == 'nt':
        try:
            import win32api
            import win32job
        except ImportError:
            return  # Base Windows installation still supports native text with the wall-clock cap.
        job = win32job.CreateJobObject(None, '')
        info = win32job.QueryInformationJobObject(job, win32job.JobObjectExtendedLimitInformation)
        info['ProcessMemoryLimit'] = memory
        info['BasicLimitInformation']['LimitFlags'] = win32job.JOB_OBJECT_LIMIT_PROCESS_MEMORY
        win32job.SetInformationJobObject(job, win32job.JobObjectExtendedLimitInformation, info)
        win32job.AssignProcessToJobObject(job, win32api.GetCurrentProcess())
        return job


def _native_page(page):
    """A searchable footer can hide a scan. A high-resolution logo alone is not a scan."""
    resources = page.get('/Resources')
    objects = resources.get_object().get('/XObject') if resources else None
    image_area = 0.0

    def measure(op, operands, matrix, text_matrix):
        nonlocal image_area
        if op == b'Do' and objects and operands:
            item = objects.get_object().get(operands[0])
            if not item or item.get_object().get('/Subtype') != '/Image':
                return
        elif op != b'INLINE IMAGE':
            return
        # Images paint the transformed unit square, regardless of source DPI.
        a, b, c, d = matrix[:4]
        image_area += abs(a * d - b * c)

    native = page.extract_text(visitor_operand_before=measure) or ''
    area = float(page.cropbox.width) * float(page.cropbox.height)
    needs_ocr = image_area >= 0.2 * area or '\ufffd' in native or (
        not native.strip() and bool(page.get('/Contents')))
    return native, needs_ocr


def _render(page, engine, budget):
    width, height = page.get_size()
    if not all(isfinite(n) and 0 < n <= 1440 for n in (width, height)):
        raise ValueError('unsupported page dimensions')
    pixels = ceil(width * DPI / 72) * ceil(height * DPI / 72)
    if pixels > min(MAX_PIXELS, budget):
        raise ValueError('rendering budget exceeded')
    with closing(page.render(scale=DPI / 72, grayscale=True)) as bitmap:
        with bitmap.to_pil() as image:
            engine.SetImage(image)
            engine.SetSourceResolution(DPI)
            text = engine.GetUTF8Text()
            score = max(0, min(engine.MeanTextConf(), 100)) / 100
            engine.Clear()
    return text, score, pixels


def _scan_reader(stack, raw):
    model = Path(os.environ['FINORA_OCR_TESSDATA'])
    if not (model / 'vie.traineddata').is_file():
        return None
    try:
        import pypdfium2
        import tesserocr
        import PIL.Image  # noqa: F401 - verify the optional bitmap adapter before rendering.
        engine = stack.enter_context(tesserocr.PyTessBaseAPI(path=str(model), lang='vie',
                                                            psm=tesserocr.PSM.AUTO))
    except (ImportError, OSError, RuntimeError):
        return None
    return stack.enter_context(pypdfium2.PdfDocument(raw)), engine


def _read(raw):
    from pypdf import PdfReader
    reader = PdfReader(BytesIO(raw))
    if reader.is_encrypted or not 0 < len(reader.pages) <= MAX_PAGES:
        raise ValueError('unsupported PDF')
    pages, warnings, scans = [], [], []
    total = 0
    for number, page in enumerate(reader.pages, 1):
        native, needs_ocr = _native_page(page)
        total += len(native)
        if total > MAX_CHARS:
            raise ValueError('document too large')
        pages.append(dict(page=number, text=native, method='native', confidence=None))
        if needs_ocr:
            scans.append(pages[-1])
    if not scans:
        return pages, warnings
    with ExitStack() as stack:
        scanner = _scan_reader(stack, raw)
        if scanner is None:
            for row in scans:
                if not row['text'].strip():
                    row['method'] = 'ocr'
                else:
                    row['incomplete'] = True
                warnings.append(f"Trang {row['page']} cần OCR. Chưa cài hoặc chưa cấu hình OCR tiếng Việt. "
                                'Hãy kiểm tra ảnh gốc hoặc dán văn bản.')
            return pages, warnings
        renderer, engine = scanner
        if len(scans) > MAX_SCANS or len(renderer) != len(pages):
            raise ValueError('unsupported scan count')
        remaining = MAX_TOTAL_PIXELS
        for row in scans:
            number = row['page']
            with closing(renderer[number - 1]) as image_page:
                text, score, pixels = _render(image_page, engine, remaining)
            remaining -= pixels
            total += len(text) - len(row['text'])
            if total > MAX_CHARS:
                raise ValueError('document too large')
            row.update(text=text, method='ocr', confidence=score)
            if not text.strip() or score < MIN_CONFIDENCE:
                warnings.append(f'Trang {number} có chất lượng OCR thấp. Cần đối chiếu bản gốc.')
            else:
                warnings.append(f'Trang {number} dùng OCR. Đối chiếu số tiền, ngày và điều kiện với ảnh gốc.')
    return pages, warnings


if __name__ == '__main__':
    limits = _limit_worker()
    sys.stdout.buffer.write(json.dumps(_read(sys.stdin.buffer.read()), ensure_ascii=False).encode('utf-8'))
