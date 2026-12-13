"""Expose scoped C06 queue, approval, handoff, progress and audit."""
from __future__ import annotations

from typing import TYPE_CHECKING

from backend.governance.authz import require
from backend.governance.identity import Principal
from backend.resolution import api as lifecycle
from backend.resolution.binding import PROPOSAL_KIND
from backend.resolution.lifecycle import InvalidTransition
from backend.shared_state.zones import ZoneStore

from . import HttpError, Route
from .recovery import ReleaseBinding

if TYPE_CHECKING:
    from ..server import FinoraApi


def routes(api: FinoraApi) -> list[Route]:
    store, bind = ZoneStore(api.db), ReleaseBinding(api)
    prefix = r'/api/merchants/([^/]+)'
    cases = f'{prefix}/cases/([^/]+)'
    proposals = f'{prefix}/proposals/([^/]+)'

    def handle(operation: str, permission: str):
        def request(match: tuple[str, ...], query: dict, body: dict, principal: Principal | None) -> dict:
            mid = match[0]
            case_key = match[1] if len(match) == 2 else None
            if principal is None:
                raise PermissionError('principal required')
            require(principal, mid, permission)
            try:
                if operation == 'queue':
                    ctx, release = bind(mid)
                    lifecycle.evaluate_outcomes(store, release, ctx=ctx)
                    lifecycle.sync_cases(store, release)
                    return {'queue': lifecycle.queue(store, mid)}
                if operation in {'approve', 'reject'}:
                    if (set(body) - {'version', 'note'} or type(body.get('version')) is not int
                            or body['version'] < 1 or not isinstance(body.get('note', ''), str)):
                        raise HttpError(400, 'provide an integer version and an optional text note')
                    item = next((entry for entry in store.list('Z5', PROPOSAL_KIND, mid)
                                 if entry['payload']['proposal_id'] == case_key), None)
                    if item is None:
                        raise HttpError(404, 'proposal not found')
                    ctx, release = bind(mid)
                    lifecycle.evaluate_outcomes(store, release, ctx=ctx)
                    if item['payload']['release_id'] != release.release_id:
                        raise HttpError(409, 'proposal release is no longer current')
                    command = lifecycle.approve if operation == 'approve' else lifecycle.reject
                    return {'approval': command(store, mid, principal, item['key'], body['version'],
                                                body.get('note', '')).to_dict()}
                if operation == 'handoff':
                    if body:
                        raise HttpError(400, 'handoff uses the approved package; body must be empty')
                    ctx, release = bind(mid)
                    lifecycle.evaluate_outcomes(store, release, ctx=ctx)
                    return {'handoff': lifecycle.handoff(store, mid, principal, case_key, release,
                                                         resolve_approver=api.principal).to_dict()}
                if operation == 'get':
                    ctx, release = bind(mid)
                    lifecycle.evaluate_outcomes(store, release, ctx=ctx)
                    lifecycle.sync_cases(store, release)
                case = lifecycle.get_case(store, mid, case_key, principal)
                if case is None:
                    raise HttpError(404, 'case not found')
                if operation == 'audit':
                    return {'audit': store.audit_trail(mid, case_key)}
                if operation == 'progress':
                    if (set(body) - {'status', 'note'} or not isinstance(body.get('status'), str)
                            or not isinstance(body.get('note', ''), str)):
                        raise HttpError(400, 'provide a progress status and optional text note')
                    return {'progress': lifecycle.report_progress(store, mid, principal, case_key, body['status'],
                                                                  body.get('note', ''))}
                return {'case': case}
            except KeyError as exc:
                raise HttpError(404, 'case not found') from exc
            except InvalidTransition as exc:
                raise HttpError(409, str(exc)) from exc
            except ValueError as exc:
                raise HttpError(400, str(exc)) from exc

        return request

    return [('GET', f'{prefix}/queue', handle('queue', 'read')),
            ('GET', cases, handle('get', 'read')),
            ('POST', f'{proposals}/approve', handle('approve', 'approve_1')),
            ('POST', f'{proposals}/reject', handle('reject', 'approve_1')),
            ('POST', f'{cases}/handoff', handle('handoff', 'handoff')),
            ('POST', f'{cases}/progress', handle('progress', 'handoff')),
            ('GET', f'{cases}/audit', handle('audit', 'read'))]
