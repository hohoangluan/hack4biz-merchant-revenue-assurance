"""Case-specific terms and independent review of private contract amendments."""
from __future__ import annotations

from backend.governance import agreements, policy_sources
from backend.policy_agent.library import citations
from backend.governance.authz import require
from backend.policy_agent.service import affected_cases, explain_policy, resolve_policy
from backend.policy_catalog.documents import extract
from backend.shared_state.errors import VersionConflict

from . import HttpError, Route


def routes(api) -> list[Route]:
    store = api.workflow.store

    def secured(handler):
        def handle(match, query, body, principal):
            if not principal:
                raise PermissionError('principal required')
            require(principal, match[0], 'investigate')
            try:
                return handler(*match, principal=principal, body=body)
            except KeyError as exc:
                raise HttpError(404, 'not found') from exc
            except ValueError as exc:
                raise HttpError(400, 'invalid input') from exc
        handle.model_work = handler in (explain, preview)
        return handle

    def details(mid, key, *, principal, body, explain=False):
        if body:
            raise HttpError(400, 'case and terms are server-bound')
        ctx, release = api.binding(mid)
        rows = agreements.records(store, mid)
        if explain:
            result = explain_policy(ctx, release, key, amendments=rows, llm=api.workflow.llm)
            latest = agreements.records(store, mid)
            stamp = agreements.binding(result, rows)
            if (api.binding(mid)[1].release_id != release.release_id or
                    agreements.binding(result, latest) != stamp):
                raise VersionConflict('contract changed during explanation')
            rows = latest
        else:
            result = resolve_policy(ctx, release, key, amendments=rows)
            result.update(source='records', summary=result['fallback_summary'], guard=None)
        # Never hand provider traces or prompt data to the browser.
        result.pop('trace', None)
        contracts = {contract['contract_id'] for contract in result['contracts']}
        codes = {path['code'] for path in result['resolution_paths']}
        visible = [agreements.view(row, principal, release_id=release.release_id) for row in rows if row['contract_id'] in contracts
                   and row['code'] in codes]
        scope = agreements.binding(result, rows)['policy_binding']
        linked = citations(policy_sources.records(store, mid), scope)
        return dict(result, policy_citations=linked, amendments=visible, can_propose_amendment=principal.explicit and agreements.can_propose(result),
                    can_review_source=principal.explicit and agreements.can_review_source(result),
                    references=[r for r in agreements.references(store, mid) if r['contract_id'] in contracts])

    def explain(*args, **kwargs):
        return details(*args, **kwargs, explain=True)

    def submit(mid, key, *, principal, body):
        ctx, release = api.binding(mid)
        answer = resolve_policy(ctx, release, key)
        if body.get('reference_only') is True:
            return dict(reference=agreements.save_reference(store, mid, principal, answer, body))
        row = agreements.submit(store, mid, principal, answer, body,
                                affected_cases=lambda *args: affected_cases(ctx, release, *args))
        return dict(amendment=agreements.view(row, principal))

    def preview(mid, key, *, principal, body):
        require(principal, mid, 'propose')
        if not principal.explicit:
            raise PermissionError('explicit author required')
        ctx, release = api.binding(mid)
        if body.get('release_id') != release.release_id:
            raise VersionConflict('case changed')
        rows = agreements.records(store, mid)
        answer = resolve_policy(ctx, release, key, amendments=rows)
        if not agreements.can_review_source(answer) or set(body) != {'release_id', 'content', 'format', 'source_kind'}:
            raise ValueError('invalid document request')
        return agreements.screen_extract(mid, answer, extract(body), rows, agreements.references(store, mid))

    def history(mid, *, principal, body):
        rows = sorted(agreements.records(store, mid), key=lambda item: item['proposed_at'], reverse=True)
        release_id = api.binding(mid)[1].release_id
        return dict(amendments=[agreements.view(row, principal, release_id=release_id) for row in rows])

    def decide(mid, agreement_id, *, principal, body):
        if set(body) - {'version', 'decision', 'note'}:
            raise HttpError(400, 'unexpected decision fields')
        release_id = api.binding(mid)[1].release_id if body.get('decision') == 'approve' else None
        row = agreements.decide(store, mid, principal, agreement_id, body.get('version'), body.get('decision'),
                                body.get('note', ''), release_id=release_id)
        return dict(amendment=agreements.view(row, principal))

    case = r'/api/merchants/([^/]+)/cases/([^/]+)/policy'
    pending = r'/api/merchants/([^/]+)/policy/amendments'
    return [('GET', case, secured(details)), ('POST', case + '/explain', secured(explain)),
            ('POST', case + '/amendments', secured(submit)), ('GET', pending, secured(history)),
            ('POST', pending + '/([^/]+)/decision', secured(decide)), ('POST', case + '/extract', secured(preview))]
