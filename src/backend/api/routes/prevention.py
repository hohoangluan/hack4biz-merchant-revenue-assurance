"""Serve channel observations and scoped prevention advice."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from backend.common.canonical import to_plain
from backend.governance.audit import record_audit
from backend.governance.authz import require
from backend.governance.identity import Principal
from backend.knowledge.retrieval import list_items
from backend.prevention.api import get_recommendations, recommend
from backend.presentation import owner
from backend.shared_state.zones import ZoneStore

from . import HttpError, Route

if TYPE_CHECKING:
    from ..server import FinoraApi


def routes(api: FinoraApi) -> list[Route]:
    prefix = r"/api/merchants/([^/]+)"
    store = ZoneStore(api.db)

    def handler(operation: str, permission: str):
        def request(match: tuple[str, ...], query: dict[str, list[str]], body: dict,
                    principal: Principal | None) -> dict:
            merchant_id, = match
            if principal is None:
                raise PermissionError("principal required")
            role = require(principal, merchant_id, permission)
            ctx, release = api.binding(merchant_id)
            release_id = release.release_id
            if query.get('view') == ['owner']:
                if operation == 'channels':
                    return owner.channels(release)
                if operation == 'read':
                    result = owner.recommendations(store, release)
                    if role == 'owner':
                        # Human reminders are displayed beside structured goals; never feed free text to the ranker.
                        rows = list_items(store, merchant_id, datetime.now(timezone.utc), tier='verified')
                        result['reminders'] = [
                            dict(statement=item['statement'], valid_to=item.get('valid_to'),
                                 confirmed_by=item['confirmed_by'])
                            for item in rows if item['usable_as_context'] and set(item['subject']) == {'topic'}
                            and item['subject']['topic'] in ('goal', 'constraint', 'business_context', 'channel_decision')
                        ]
                    return result
            if operation == "channels":
                baseline = release.metrics.get("channel_baseline")
                if baseline is None:
                    raise HttpError(409, "publish a release with channel analytics first")
                return to_plain(dict(merchant_id=merchant_id, release_id=release_id, as_of=release.as_of,
                                     coverage=release.coverage, **baseline))
            if operation == "read":
                rows = [row if row["release_id"] == release_id else {**row, "freshness": "needs_recheck"}
                        for row in get_recommendations(store, merchant_id)]
                return dict(merchant_id=merchant_id, release_id=release_id, recommendations=rows)
            if body or query:
                raise HttpError(400, "recommendation runs do not accept overrides")
            rows = recommend(store, ctx, release, api.workflow.llm, dataset=api.dataset)
            store.require_active_release(merchant_id, release_id)
            record_audit(store, merchant_id, principal, "recommendations_run", release_id,
                         {"channels": len(rows), "advisory_only": True})
            return dict(merchant_id=merchant_id, release_id=release_id, recommendations=rows)

        request.model_work = operation == 'run'
        return request

    return [
        ("GET", f"{prefix}/channels$", handler("channels", "read")),
        ("GET", f"{prefix}/recommendations$", handler("read", "read")),
        ("POST", f"{prefix}/recommendations/run$", handler("run", "propose")),
    ]
