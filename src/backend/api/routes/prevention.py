"""Serve channel observations and scoped prevention advice."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from backend.agents.llm import ai_mode
from backend.common.canonical import digest, to_plain
from backend.governance.audit import record_audit
from backend.governance.authz import require
from backend.governance.identity import Principal
from backend.knowledge.retrieval import list_items
from backend.orchestrator.review_work import assign
from backend.orchestrator.suggestions import suggest, suggestions
from backend.orchestrator.strategy import strategy_version
from backend.prevention.api import PROMPT_VERSION, current_evidence, get_recommendations, recommend
from backend.prevention.artifacts import latest_run
from backend.prevention.owner import display_fields, issue_plans
from backend.prevention.vpbank import fee_reference
from backend.presentation import owner
from backend.shared_state.errors import VersionConflict
from backend.shared_state.zones import ZoneStore

from . import HttpError, Route
from ..account import DEMO_PROFILES

if TYPE_CHECKING:
    from ..server import FinoraApi


def _published(row, release_id):
    current = row['release_id'] == release_id and row.get('freshness') != 'needs_recheck'
    view = dict(row, **display_fields(row, current=current, include_accountant=True))
    view.pop('related_issues', None)
    view['issue_plans'] = issue_plans(row, current=current, include_accountant=True)
    if not current:
        view['freshness'] = 'needs_recheck'
    if row.get('process_trial'):
        view['process_trial'] = dict(row['process_trial'], recommended=view['decision'] == 'process_change')
    alt = row.get('vpbank_alternative')
    if alt and current:
        view['vpbank_alternative'] = {**alt, 'fee_reference': fee_reference(alt)}
    return view


def _owner_snapshot(api, store, ctx, release, role, query):
    mid = release.merchant_id
    jobs = getattr(api.workflow, 'preparation', None)
    status_only = query.get('status') == ['1']
    retry = not status_only and query.get('retry') == ['1']
    live = role == 'owner' and jobs is not None and ai_mode() == 'live'
    # A poll reads only the published pointer, not the per-channel narratives.
    for _ in range(2):
        version = strategy_version(store, mid)
        preview = preparing = retryable = False
        if live:
            key, context = jobs.snapshot(release)
            preparing, failed = jobs.status(key)
            run = latest_run(store, mid)
            groups = {s['channel'] for s in release.metrics['channel_baseline']['segments']}
            fingerprint = digest({ch:context.get(ch,{}) for ch in groups})
            current = (run and run.get('prompt_version') == PROMPT_VERSION
                       and run.get('release_id') == release.release_id and run.get('guard_version') == key[-1]
                       and run.get('owner_context_digest') == fingerprint and run.get('mode') == 'live'
                       and current_evidence(store, mid, run))
            preview = not current
            retryable = bool(failed or (current and run.get('retryable')))
            if not status_only and not preparing and ((preview and not failed) or (retry and retryable)):
                jobs.start(ctx, release, key=key, retry=retry)
                preparing = True
        fields = dict(merchant_id=mid, release_id=release.release_id, version=None if preview else version,
                      preparing=preparing, preview=preview, retryable=retryable and not preparing)
        if not status_only:
            temporary = recommend(store, ctx, release, None, dataset=api.dataset, preview=True) if preview else None
            result = owner.recommendations(store, release, include_assignments=role=='owner' and not preview,
                                           preview_rows=temporary)
            fields.update(result)
        if version == strategy_version(store, mid):
            store.require_active_release(mid, release.release_id)
            return fields
    raise VersionConflict('recommendations changed while reading')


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
            if operation == 'suggest':
                if query:
                    raise HttpError(400, 'invalid suggestion')
                try:
                    return suggest(store, release, principal, body)
                except ValueError as exc:
                    raise HttpError(400, 'invalid suggestion') from exc
            if operation == 'assign':
                if query or not isinstance(body.get('recipient'), str):
                    raise HttpError(400, 'invalid review assignment')
                try:
                    return assign(store, release, principal, api.principal(body['recipient']), body)
                except VersionConflict:
                    raise
                except ValueError as exc:
                    raise HttpError(400, 'invalid review assignment') from exc
            if query.get('view') == ['owner']:
                if operation == 'channels':
                    return owner.channels(release, ctx)
                if operation == 'read':
                    result = _owner_snapshot(api, store, ctx, release, role if principal.explicit else None, query)
                    if query.get('status') == ['1'] or result['preview']:
                        return result
                    if role == 'owner':
                        if principal.explicit:
                            recipients = [dict(account_id=principal.account_id, name=principal.name, self=True)]
                            for account_id in DEMO_PROFILES:
                                try:
                                    candidate = api.principal(account_id)
                                except PermissionError:
                                    continue
                                if candidate.roles.get(merchant_id) == 'accountant':
                                    recipients.append(dict(account_id=account_id, name=candidate.name))
                            result['recipients'] = recipients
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
                rows = get_recommendations(store, merchant_id)
                available = suggestions(store, release, rows) if principal.explicit and role == 'accountant' else []
                return dict(merchant_id=merchant_id, release_id=release_id, suggestions=available,
                            recommendations=[_published(row, release_id) for row in rows])
            if body or query:
                raise HttpError(400, "recommendation runs do not accept overrides")
            if ai_mode()=='live' and hasattr(api.workflow, 'preparation'):
                rows = api.workflow.preparation.start(ctx, release, retry=True).result()
            elif hasattr(api.workflow, 'recommend'):
                rows = api.workflow.recommend(ctx, release)
            else:
                rows = recommend(store, ctx, release, api.workflow.llm, dataset=api.dataset)
            store.require_active_release(merchant_id, release_id)
            record_audit(store, merchant_id, principal, "recommendations_run", release_id,
                         {"channels": len(rows), "advisory_only": True})
            return dict(merchant_id=merchant_id, release_id=release_id,
                        recommendations=[_published(row, release_id) for row in rows])

        request.model_work = operation == 'run'
        request.snapshot_read = operation in ('read', 'channels')
        return request

    return [
        ("GET", f"{prefix}/channels$", handler("channels", "read")),
        ("GET", f"{prefix}/recommendations$", handler("read", "read")),
        ("POST", f"{prefix}/recommendations/assign$", handler("assign", "select_strategy")),
        ("POST", f"{prefix}/recommendations/suggest$", handler("suggest", "propose")),
        ("POST", f"{prefix}/recommendations/run$", handler("run", "propose")),
    ]
