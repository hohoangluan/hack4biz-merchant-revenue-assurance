"""Install or verify the optional Vietnamese second reader, without any document input.

Online:  python -B scripts/setup_second_ocr.py --install --download
Offline: python -B scripts/setup_second_ocr.py --source path/to/model-directory
"""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backend.policy_intake.second_reader import FILES, MODEL, REVISION, available, model_dir


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install', action='store_true', help='Install the optional runtime dependencies')
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--download', action='store_true', help='Fetch pinned ONNX weights and vocabulary')
    source.add_argument('--source', type=Path, help='Local folder with ppocrv5_vi_rec.onnx and vi_dict.txt')
    args = parser.parse_args()
    if args.install:
        project = tomllib.loads((ROOT / 'pyproject.toml').read_text('utf-8'))
        packages = project['project']['optional-dependencies']['second-ocr']
        subprocess.run([sys.executable, '-m', 'pip', 'install', *packages], check=True)
    directory = model_dir()
    if args.download or args.source:
        directory.mkdir(parents=True, exist_ok=True)
        base = f'https://huggingface.co/dekthedev/{MODEL}/resolve/{REVISION}'
        with TemporaryDirectory(prefix='.stage-', dir=directory) as stage:
            for name, (size, digest) in FILES.items():
                with (urlopen(f'{base}/{name}', timeout=45) if args.download
                      else (args.source / name).open('rb')) as src:
                    data = src.read(size + 1)
                if len(data) != size or sha256(data).hexdigest() != digest:
                    parser.error(f'Unexpected model file {name}. No model files were replaced.')
                (Path(stage) / name).write_bytes(data)
            for name in FILES:
                (Path(stage) / name).replace(directory / name)
    if not available():
        parser.error('Missing dependencies or unverified model. Use --install --download or --source.')
    print(f'Local Vietnamese second reader verified at {directory}')


if __name__ == '__main__':
    main()
