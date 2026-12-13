"""Expose merchant-scoped C05 proposal creation."""
from __future__ import annotations

from threading import Lock
from typing import TYPE_CHECKING

from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.model import FinancialStateRelease
from backend.governance.authz import require
from backend.governance.identity import Principal
from backend.policy_catalog import build_policy
from backend.recovery.api import propose
from backend.resolution.api import evaluate_outcomes
from backend.shared_state.zones import ZoneStore

from ..pipeline import run_pipeline
from . import HttpError, Route

if TYPE_CHECKING:
    from ..server import FinoraApi


class ReleaseBinding:
    """Until P2 provides scoped inputs, bind the published release by identity."""

    def __init__(self, api: FinoraApi) -> None:
        self.api = api
        self._cache: dict[str, tuple[EvaluationContext, FinancialStateRelease]] = {}
        self._lock = Lock()

    def __call__(self, merchant_id: str) -> tuple[EvaluationContext, FinancialStateRelease]:
        view = self.api.db.get_view(merchant_id)
        if view is None:
            raise HttpError(404, 'merchant release not found')
        expected = view['payload']['release_id']
        with self._lock:
            found = self._cache.get(merchant_id)
            if not found or found[1].release_id != expected:
                result = run_pipeline(self.api.dataset, self.api.as_of, {merchant_id})
                item = next((item for item in result.results if item.release.release_id == expected), None)
                if item is None:
                    raise HttpError(409, 'cannot bind the active release to its evidence snapshot')
                found = EvaluationContext(item.snapshot, build_policy(item.snapshot), self.api.as_of), item.release
                self._cache[merchant_id] = found
            return found


def routes(api: FinoraApi) -> list[Route]:
    store, bind = ZoneStore(api.db), ReleaseBinding(api)

    def handle(match: tuple[str, ...], query: dict, body: dict, principal: Principal | None) -> dict:
        mid, case_key = match
        if principal is None:
            raise PermissionError('principal required')
        require(principal, mid, 'propose')
        if body:
            raise HttpError(400, 'proposal body must be empty; financial facts come from the release')
        ctx, release = bind(mid)
        evaluate_outcomes(store, release, ctx=ctx)
        try:
            proposal = propose(store, ctx, release, case_key, None, ctx.as_of, principal=principal,
                               ensure_current=lambda: bind(mid)[1].release_id == release.release_id,
                               dataset=api.dataset)
        except KeyError as exc:
            raise HttpError(404, 'case not found') from exc
        except ValueError as exc:
            raise HttpError(409, str(exc)) from exc
        return {'proposal': proposal.to_dict()}

    return [('POST', r'/api/merchants/([^/]+)/cases/([^/]+)/propose', handle)]
