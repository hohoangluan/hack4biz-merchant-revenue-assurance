"""Serve channel observations and scoped optimization advice."""
from __future__ import annotations

from typing import TYPE_CHECKING

from backend.financial_intelligence.context import EvaluationContext
from backend.governance.audit import record_audit
from backend.governance.authz import require
from backend.governance.identity import Principal
from backend.optimization.api import get_recommendations, recommend
from backend.policy_catalog import build_policy
from backend.shared_state.zones import ZoneStore

from ..pipeline import run_pipeline
from . import HttpError, Route

if TYPE_CHECKING:
    from ..server import FinoraApi


def routes(api: FinoraApi) -> list[Route]:
    prefix = r"/api/merchants/([^/]+)"
    store = ZoneStore(api.db)

    def active_release(merchant_id: str) -> tuple[str, dict]:
        view = api.db.get_view(merchant_id)
        if view is None:
            raise HttpError(404, "merchant release not found")
        release_id = view["payload"]["release_id"]
        stored = api.db.get_release(release_id)
        if stored is None or stored["merchant_id"] != merchant_id:
            raise HttpError(404, "merchant release not found")
        return release_id, stored["payload"]

    def handler(operation: str, permission: str):
        def request(match: tuple[str, ...], query: dict[str, list[str]], body: dict,
                    principal: Principal | None) -> dict:
            merchant_id, = match
            if principal is None:
                raise PermissionError("principal required")
            require(principal, merchant_id, permission)
            release_id, stored = active_release(merchant_id)
            if operation == "channels":
                baseline = stored["metrics"].get("channel_baseline")
                if baseline is None:
                    raise HttpError(409, "publish a release with channel analytics first")
                return dict(merchant_id=merchant_id, release_id=release_id, as_of=stored["as_of"],
                            coverage=stored["coverage"], **baseline)
            if operation == "read":
                rows = [row if row["release_id"] == release_id else {**row, "freshness": "needs_recheck"}
                        for row in get_recommendations(store, merchant_id)]
                return dict(merchant_id=merchant_id, release_id=release_id, recommendations=rows)
            if body or query:
                raise HttpError(400, "recommendation runs do not accept overrides")
            if "channel_baseline" not in stored["metrics"]:
                raise HttpError(409, "publish a release with channel analytics first")
            run = run_pipeline(api.dataset, api.as_of, {merchant_id})
            entry = next((item for item in run.results if item.release.release_id == release_id), None)
            if entry is None or entry.release.metrics["channel_baseline"] != stored["metrics"]["channel_baseline"]:
                raise HttpError(409, "published release does not match its evidence snapshot")
            ctx = EvaluationContext(entry.snapshot, build_policy(entry.snapshot), api.as_of)
            rows = recommend(store, ctx, entry.release, None, dataset=api.dataset)
            record_audit(store, merchant_id, principal, "recommendations_run", release_id,
                         {"channels": len(rows), "advisory_only": True})
            return dict(merchant_id=merchant_id, release_id=release_id, recommendations=rows)

        return request

    return [
        ("GET", f"{prefix}/channels$", handler("channels", "read")),
        ("GET", f"{prefix}/recommendations$", handler("read", "read")),
        ("POST", f"{prefix}/recommendations/run$", handler("run", "propose")),
    ]
