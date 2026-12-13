"""Explicit post-cutoff simulation for configured demo cases only."""
from backend.governance.authz import require
from backend.orchestrator.simulation import replay_outcome

from . import HttpError


def routes(api):
    if not getattr(api, 'demo', False):
        return []

    def handle(match, query, body, principal):
        mid, key = body.get('merchant_id'), body.get('case_key')
        if set(body) != {'merchant_id', 'case_key'} or not isinstance(mid, str) or not isinstance(key, str):
            raise HttpError(400, 'invalid_input')
        require(principal, mid, 'handoff')
        if not principal.explicit:
            raise PermissionError('explicit principal required')
        if key not in api.workflow.cases.get(mid, ()):
            raise HttpError(404, 'case not found')
        try:
            return {'simulated': True, 'outcome': replay_outcome(api, mid, key, principal)}
        except ValueError as exc:
            raise HttpError(409, 'stale_version') from exc

    return [('POST', '/api/demo/post-cutoff', handle)]
