"""The public method/path table must match the running registry, including alternations."""
from pathlib import Path
import re

import yaml

from backend.api.routes import load_routes
from backend.api.server import FinoraApi


def _registry(demo):
    for method, pattern, _ in load_routes(FinoraApi(None, demo=demo)):
        path = pattern.pattern.removesuffix('$').replace('([^/]+)', '{id}').replace('(MCH-[A-Za-z0-9_-]+)', '{id}')
        alternatives = re.search(r'\(([a-z_|]+)\)', path)
        if not alternatives:
            yield method, path
        else:
            for option in alternatives[1].split('|'):
                yield method, path.replace(alternatives[0], option)


def test_published_route_table_covers_each_merchant_operation_once():
    root = Path(__file__).resolve().parents[3]
    doc = (root / 'docs/submission/api-spec.md').read_text(encoding='utf8')
    table = doc.split('## Route catalogue', 1)[1].split('\n## ', 1)[0]
    merchant = '/api/merchants/{id}'
    prefixes = {'M': merchant, 'K': merchant + '/cases/{id}', 'P': merchant + '/proposals/{id}'}
    public = []
    for verb, path in re.findall(r'^\| ([A-Z]+) \| `([^`]+)` \|', table, re.M):
        route = prefixes.get(path[0], path[0]) + path[1:]
        public.append((verb, route.replace('{statement_id}', '{id}')))
    sessions = {('GET', '/api/session/accounts'), ('GET', '/api/session'), ('POST', '/api/session'),
                ('DELETE', '/api/session')}
    assert len(public) == len(set(public))
    assert set(public) == set(_registry(True)) | sessions
    demo_only = {('GET', '/api/account/store-access'), ('POST', '/api/account/store-access'),
                 ('GET', prefixes['K'] + '/capture-replay'), ('POST', '/api/demo/post-cutoff')}
    assert set(public) - demo_only == set(_registry(False)) | sessions
    assert f'{len(public)} HTTP operations' in table
    assert f'{len(public) - len(demo_only)} HTTP operations' in table
    assert f'{len(public)} HTTP operations' in (root / 'README.md').read_text(encoding='utf8')


def test_openapi_file_holds_only_running_routes_and_the_fourteen_main_steps():
    root = Path(__file__).resolve().parents[3]
    spec = yaml.safe_load((root / 'docs/submission/openapi.yaml').read_text(encoding='utf8'))
    steps = {(verb.upper(), re.sub(r'\{[^}]+\}', '{id}', path))
             for path, item in spec['paths'].items() for verb in item if verb != 'parameters'}
    assert len(steps) == 14
    assert steps <= set(_registry(True)) | {('POST', '/api/session')}
