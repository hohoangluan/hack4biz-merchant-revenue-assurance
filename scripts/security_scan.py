"""List every library Finora needs, look each one up in the public OSV list of flaws, and look for leaked keys.

python -B scripts/security_scan.py            # exit code 1 when something is found
python -B scripts/security_scan.py --write    # also save docs/quality/sbom.json (CycloneDX 1.6)

Only library names and versions leave the machine. The web server uses Node's own modules and has no packages.
"""
import argparse
import json
from importlib import metadata
from pathlib import Path
import re
import subprocess
import sys
import tomllib
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SBOM = ROOT / 'docs/quality/sbom.json'
GROUPS = ('security', 'ocr', 'second-ocr')
NAME = re.compile(r'[A-Za-z0-9._-]+')
SECRET = re.compile(r'(?<![A-Za-z0-9_])(?:sk|cfut|ghp|github_pat)[-_][A-Za-z0-9_-]{24,}|AIza[A-Za-z0-9_-]{30,}|AKIA[A-Z0-9]{16}|'
                    r'-----BEGIN [A-Z ]*PRIVATE KEY-----')


def libraries():
    """The declared libraries and everything they pull in, at the installed version."""
    project = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))['project']
    wanted = [*project['dependencies'], *(d for g in GROUPS for d in project['optional-dependencies'].get(g, ()))]
    found, missing = {}, set()
    while wanted:
        name = NAME.match(wanted.pop())[0]
        folded = re.sub(r'[-_.]+', '-', name).lower()
        if folded in found or folded in missing:
            continue
        try:
            package = metadata.distribution(name)
        except metadata.PackageNotFoundError:
            missing.add(folded)
            continue
        found[folded] = package.version
        wanted += [r for r in package.requires or () if 'extra ==' not in r]
    return dict(sorted(found.items())), sorted(missing)


def flaws(found):
    queries = [dict(package=dict(name=n, ecosystem='PyPI'), version=v) for n, v in found.items()]
    request = Request('https://api.osv.dev/v1/querybatch', json.dumps(dict(queries=queries)).encode(),
                      {'Content-Type': 'application/json'})
    with urlopen(request, timeout=30) as reply:
        results = json.load(reply)['results']
    assert len(results) == len(queries)
    return {name: [v['id'] for v in result.get('vulns', ())] for name, result in zip(found, results) if result.get('vulns')}


def leaked():
    """Files Git tracks or would add. Prints names only, never the text that matched."""
    names = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '-z'], cwd=ROOT, capture_output=True,
                           check=True).stdout.decode('utf-8').split('\0')
    hits = []
    for name in filter(None, names):
        file = ROOT / name
        if file.is_file() and file.stat().st_size < 5_000_000 and SECRET.search(file.read_text('utf-8', 'ignore')):
            hits.append(name)
    return hits


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    found, missing = libraries()
    known, files = flaws(found), leaked()
    print(f'{len(found)} libraries, {len(known)} with a known flaw, {len(files)} files with a possible key')
    for name, ids in known.items():
        print(' ', name, found[name], ', '.join(ids))
    for name in files:
        print('  possible key in', name)
    if missing:
        print('  not installed, not checked:', ', '.join(missing))
    if args.write:
        SBOM.write_text(json.dumps(dict(
            bomFormat='CycloneDX', specVersion='1.6', version=1,
            metadata=dict(component=dict(type='application', name='finora')),
            components=[{'type': 'library', 'name': n, 'version': v, 'purl': f'pkg:pypi/{n}@{v}',
                         'bom-ref': f'pkg:pypi/{n}@{v}'} for n, v in found.items()]), indent=1) + '\n',
            encoding='utf-8', newline='\n')
    return bool(known or files)


if __name__ == '__main__':
    sys.exit(main())
