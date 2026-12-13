"""Expose scoped C03/C04 reports, questions, dispositions and trace."""
from __future__ import annotations

from threading import Lock
from typing import TYPE_CHECKING

from backend.agents.pii import mask_pii
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.model import FinancialStateRelease
from backend.governance.authz import require
from backend.governance.identity import Principal
from backend.investigation.api import get_report, run_investigation
from backend.investigation.human import get_disposition, get_questions, record_disposition
from backend.investigation.scope import CaseScope
from backend.investigation.tools import snapshot_pii
from backend.policy_catalog import build_policy
from backend.shared_state.zones import ZoneStore

from ..pipeline import run_pipeline
from . import HttpError, Route, RouteHandler

if TYPE_CHECKING:
    from ..server import FinoraApi


def routes(api: FinoraApi) -> list[Route]:
    prefix = r'/api/merchants/([^/]+)/cases/([^/]+)'
    store = ZoneStore(api.db)
    bindings: dict[str, tuple[EvaluationContext, FinancialStateRelease]] = {}
    lock = Lock()

    def active_release(mid: str) -> str:
        view = api.db.get_view(mid)
        if view is None:
            raise HttpError(404, 'merchant release not found')
        return view['payload']['release_id']

    def bind(mid: str, case_key: str) -> tuple[EvaluationContext, FinancialStateRelease, CaseScope]:
        expected = active_release(mid)
        with lock:
            current = bindings.get(mid)
            if current is None or current[1].release_id != expected:
                result = run_pipeline(api.dataset, api.as_of, {mid})
                entry = next((item for item in result.results if item.release.release_id == expected), None)
                if entry is None:
                    raise HttpError(409, 'cannot bind the published release to its evidence snapshot')
                current = (EvaluationContext(entry.snapshot, build_policy(entry.snapshot), api.as_of), entry.release)
                bindings[mid] = current
        ctx, release = current
        try:
            return ctx, release, CaseScope(ctx, release, case_key)
        except KeyError as exc:
            raise HttpError(404, 'case not found') from exc

    def handle(operation: str, permission: str) -> RouteHandler:
        def request(match: tuple[str, ...], query: dict[str, list[str]], body: dict,
                    principal: Principal | None) -> dict:
            mid, case_key = match
            if principal is None:
                raise PermissionError('principal required')
            require(principal, mid, permission)
            report = get_report(store, mid, case_key)
            if operation == 'report':
                if report is None or report.release_id != active_release(mid):
                    raise HttpError(404, 'current investigation report not found')
                disposition = get_disposition(store, mid, case_key)
                return {'report': report.to_dict(), 'disposition': disposition.to_dict() if disposition else None}
            ctx, release, scope = bind(mid, case_key)
            if operation == 'run':
                modes = query.get('mode', [])
                if modes and modes != ['fallback']:
                    raise HttpError(400, 'mode must be fallback when supplied')
                report = run_investigation(store, ctx, release, case_key, None, ctx.as_of,
                                           mode=modes[0] if modes else None, force=True)
                return {'report': report.to_dict()}
            if operation == 'questions':
                return {'questions': get_questions(scope, report)}
            if operation == 'trace':
                trace = [{**step.to_dict(), 'source_refs': [ref for ref in step.source_refs if ref in scope.records]}
                         for step in scope.trace]
                return {'case_key': case_key, 'release_id': release.release_id,
                        'trace': mask_pii(trace, known_values=snapshot_pii(scope, ctx.snapshot))}
            if not isinstance(body, dict) or set(body) - {'disposition', 'corrected_code', 'note', 'save_as_knowledge'}:
                raise HttpError(400, 'invalid disposition fields')
            try:
                result = record_disposition(store, principal, case_key, body.get('disposition'),
                                            body.get('corrected_code'), body.get('note', ''),
                                            body.get('save_as_knowledge', False), case=scope.case,
                                            allowed_codes=ctx.policy.root_causes.keys() | set(scope.codes),
                                            known_pii=snapshot_pii(scope, ctx.snapshot))
            except ValueError as exc:
                raise HttpError(400, str(exc)) from exc
            return {'disposition': result.to_dict(), 'cause_status': scope.case.cause_status}

        return request

    return [
        ('GET', f'{prefix}/investigation', handle('report', 'read')),
        ('POST', f'{prefix}/investigation/run', handle('run', 'investigate')),
        ('GET', f'{prefix}/questions', handle('questions', 'read')),
        ('POST', f'{prefix}/disposition', handle('disposition', 'dispose')),
        ('GET', f'{prefix}/trace', handle('trace', 'read')),
    ]
