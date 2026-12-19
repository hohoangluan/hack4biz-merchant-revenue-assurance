"""Serve the release-bound accountant workspace."""
from backend.governance.authz import require
from backend.governance.validation import UnsafeRevision
from backend.presentation.accountant import current_case, dossier, workspace
from backend.presentation.note import case_note
from backend.resolution.api import evaluate_outcomes
from backend.resolution import daily_work
from backend.shared_state.errors import VersionConflict

from . import HttpError


def routes(api):
    def handle(match, query, body, principal):
        mid = match[0]
        require(principal, mid, 'investigate')
        ctx, release = api.binding(mid)
        store = api.workflow.store
        api.workflow.ensure_cases(release)
        progress = api.workflow.progress.read(mid, release.release_id)
        try:
            result = dossier(store, ctx, release, match[1], principal) if len(match) == 2 else workspace(
                store, ctx, release)
        except KeyError as exc:
            raise HttpError(404, 'case not found') from exc
        if len(match) == 1 and query.get('work') == ['1']:
            result['work'] = daily_work.board(store, mid)
        if api.binding(mid)[1].release_id != release.release_id:
            raise VersionConflict('workspace release changed')
        return {**result, 'degraded': sorted(api.workflow.degraded.get(mid, ())), 'ai_progress': progress}

    def progress(match, query, body, principal):
        mid, = match
        require(principal, mid, 'investigate')
        return api.workflow.progress.read(mid, api.binding(mid)[1].release_id)

    def work_history(match, query, body, principal):
        mid, key = match
        require(principal, mid, 'investigate')
        return {'history': daily_work.history(api.workflow.store, mid, key)}

    def assign(match, query, body, principal):
        mid = match[0]
        require(principal, mid, 'investigate')
        if not isinstance(body.get('recipient'), str) or 'case_key' not in body:
            raise HttpError(400, 'invalid assignment')
        if mid in api.workflow.degraded:
            raise HttpError(409, 'read-only')
        ctx, release = api.binding(mid)
        try:
            return daily_work.assign(api.workflow.store, ctx, release, principal,
                                     api.principal(body['recipient']), body)
        except VersionConflict:
            raise
        except ValueError as exc:
            raise HttpError(400, 'invalid assignment') from exc

    def note(match, query, body, principal):
        mid, key = match
        require(principal, mid, 'investigate')
        ctx, release = api.binding(mid)
        try:
            row = current_case(api.workflow.store, ctx, release, key, principal)
        except KeyError as exc:
            raise HttpError(404, 'case not found') from exc
        result = case_note(api.workflow.store, ctx, release, row['case'], api.workflow.llm)
        api.workflow.store.require_active_release(mid, release.release_id)
        return result

    def revise(match, query, body, principal):
        mid, key = match
        require(principal, mid, 'propose')
        version, message = body.get('version'), body.get('message')
        if set(body) - {'version', 'message'} or type(version) is not int or not isinstance(message, str):
            raise HttpError(400, 'provide the proposal version and the edited message')
        ctx, release = api.binding(mid)
        store = api.workflow.store
        evaluate_outcomes(store, release, ctx=ctx)
        try:
            proposal = api.workflow.revise(ctx, release, key, version, message, message, principal=principal)
        except KeyError as exc:
            raise HttpError(404, 'case not found') from exc
        except VersionConflict:
            raise
        except UnsafeRevision as exc:
            raise HttpError(400, 'unsafe revision') from exc
        except ValueError as exc:
            raise HttpError(409, str(exc)) from exc
        return {'proposal': proposal.to_dict()}

    prefix = r'/api/merchants/([^/]+)'
    cases = f'{prefix}/cases/([^/]+)'
    revise.model_work = note.model_work = True
    handle.snapshot_read = progress.snapshot_read = True
    return [('GET', f'{prefix}/ai-progress', progress),
            ('GET', f'{cases}/note', note), ('POST', f'{cases}/revise', revise),
            ('POST', f'{prefix}/assignments', assign), ('GET', f'{prefix}/assignments/([^/]+)', work_history),
            ('GET', f'{prefix}/workspace', handle), ('GET', f'{prefix}/cases/([^/]+)/workspace', handle)]
