"""Serve the release-bound accountant workspace."""
from backend.governance.authz import require
from backend.presentation.accountant import dossier, workspace
from backend.resolution.api import sync_cases

from . import HttpError


def routes(api):
    def handle(match, query, body, principal):
        mid = match[0]
        require(principal, mid, 'investigate')
        ctx, release = api.binding(mid)
        store = api.workflow.store
        if mid not in api.workflow.degraded:
            sync_cases(store, release)
        try:
            result = dossier(store, ctx, release, match[1], principal) if len(match) == 2 else workspace(
                store, ctx, release)
        except KeyError as exc:
            raise HttpError(404, 'case not found') from exc
        return {**result, 'degraded': sorted(api.workflow.degraded.get(mid, ()))}

    prefix = r'/api/merchants/([^/]+)'
    return [('GET', f'{prefix}/workspace', handle), ('GET', f'{prefix}/cases/([^/]+)/workspace', handle)]
