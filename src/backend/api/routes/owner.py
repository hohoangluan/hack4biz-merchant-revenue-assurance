"""Owner dashboard, independent approval, strategy and consent commands."""
from backend.governance.authz import require
from backend.governance.consent import ConsentRequired, require_active
from backend.shared_state.locking import merchant_lock
from backend.governance.audit import record_audit
from backend.knowledge.bank_credits import classify_credit
from backend.prevention.advice import advise
from backend.orchestrator.strategy import strategy_version
from backend.presentation import owner
from backend.shared_state.errors import VersionConflict

from ..account import DEMO_ACCOUNTANTS
from . import HttpError


def routes(api):
    store = api.workflow.store

    def owner_directory(principal):
        return [{key: row[key] for key in ('id', 'name', 'location', 'access')} for row in api.account(principal)['stores']
                if row['access'] == 'owner']

    def dashboard_or_inbox(operation):
        def read(match, query, body, principal):
            directory = owner_directory(principal)
            if not directory:
                raise PermissionError('owner required')
            mid = query.get('merchant_id', [None])[0]
            selected = [row for row in directory if mid is None or row['id'] == mid]
            if not selected:
                raise PermissionError('merchant outside owner scope')
            if operation == 'inbox':
                return owner.inbox(api, selected, principal)
            period = query.get('period', ['28d'])[0]
            if period not in {'90d', '28d', '7d', '3d', '1d'}:
                raise HttpError(400, 'invalid period')
            return owner.dashboard(api, directory, selected, period, principal, DEMO_ACCOUNTANTS)
        return read

    def step_two(match, query, body, principal):
        mid, key = match
        if principal.roles.get(mid) != 'owner':
            raise PermissionError('owner approval required')
        require(principal, mid, 'approve_2')
        ctx, release = api.binding(mid)
        version, decision, note = body.get('proposal_version'), body.get('decision'), body.get('note', '')
        if (set(body) - {'proposal_id', 'proposal_version', 'decision', 'note'} or type(version) is not int or
                not isinstance(body.get('proposal_id'), str) or decision not in ('approve', 'reject') or
                not isinstance(note, str) or (decision == 'reject' and not note.strip())):
            raise HttpError(400, 'invalid approval')
        try:
            return api.workflow.decide_step_two(release, principal, key, body['proposal_id'], version, decision, note,
                                                resolve_approver=api.principal)
        except KeyError as exc:
            raise HttpError(404, 'case not found') from exc
        except ValueError as exc:
            raise VersionConflict('approval state changed') from exc

    def strategy(operation):
        def write(match, query, body, principal):
            mid, = match
            require(principal, mid, 'select_strategy')
            ctx, release = api.binding(mid)
            expected = body.get('expected_version')
            if type(expected) is not int:
                raise HttpError(400, 'invalid expected version')
            try:
                if operation == 'context':
                    result = api.workflow.change_context(ctx, release, principal, expected, body.get('answers'))
                    jobs = api.workflow.preparation
                    if jobs.status(jobs.key(release))[0]:
                        result['preparing'] = True
                    return result
                return api.workflow.select_strategy(ctx, release, principal, expected, body.get('channel'),
                                                    body.get('decision'))
            except ValueError as exc:
                raise HttpError(400, 'invalid strategy input') from exc
        write.model_work = operation == 'context'
        return write

    def consent_read(match, query, body, principal):
        mid, = match
        require(principal, mid, 'consent')
        purposes, history = [], []
        for name in ('financing_share', 'bank_service_offer'):
            entries = store.history('Z9', 'consent', mid, name)
            active = max(entries, key=lambda row: row['version'], default=None)
            purposes.append(dict(purpose=name, version=active['version'] if active else 0,
                                 record=active['payload'] if active else None))
            for row in entries:
                record = row['payload']
                actor = record.get('revoked_by') if record['revoked_at'] else record['granted_by']
                history.append(dict(purpose=name, actor=api.principal(actor).name if actor else None,
                                    action='revoke' if record['revoked_at'] else 'grant',
                                    at=record['revoked_at'] or record['granted_at']))
        head = api.db.active_release(mid) if hasattr(api.db, 'active_release') else None
        return dict(merchant_id=mid, purposes=purposes, release_id=head['release_id'] if head else None,
                    history=sorted(history, key=lambda row: row['at'], reverse=True))

    def consent_write(match, query, body, principal):
        mid, = match
        require(principal, mid, 'consent')
        purpose, action, expected = body.get('purpose'), body.get('action'), body.get('expected_version')
        if (purpose not in ('financing_share', 'bank_service_offer') or action not in ('grant', 'revoke') or
                type(expected) is not int or expected < 0):
            raise HttpError(400, 'invalid consent')
        ctx, release = api.binding(mid)
        return api.workflow.change_consent(ctx, release, principal, purpose, action, expected)

    def preview(match, query, body, principal):
        mid, = match
        require(principal, mid, 'consent')
        purpose, version, rid = body.get('purpose'), body.get('expected_version'), body.get('release_id')
        if (set(body) != {'purpose', 'expected_version', 'release_id'} or type(version) is not int
                or version < 0 or not isinstance(rid, str) or not rid):
            raise HttpError(400, 'invalid consent preview')
        if purpose not in ('financing_share', 'bank_service_offer'):
            raise HttpError(403, 'consent_required')
        with merchant_lock(mid):
            try:
                require_active(store, mid, principal, purpose, version)
                store.require_active_release(mid, rid)
                _, release = api.binding(mid)
                if release.release_id != rid:
                    raise VersionConflict('release changed')
                # A field preview only. Cash receipts are not verified revenue.
                result = dict(merchant_id=mid, purpose=purpose, version=version, release_id=rid,
                              as_of=release.as_of, fields=['merchant_id', 'as_of', 'verified_revenue_vnd'],
                              shared=False, simulated=True)
                require_active(store, mid, principal, purpose, version)
                store.require_active_release(mid, rid)
            except ConsentRequired as exc:
                raise HttpError(403, 'consent_required') from exc
            record_audit(store, mid, principal, 'consent_preview', purpose, dict(version=version, release_id=rid))
            return result

    def advice(match, query, body, principal):
        mid, = match
        if principal is None or principal.roles.get(mid) != 'owner':
            raise PermissionError('owner required')
        require(principal, mid, 'read')
        brief = body.get('brief', '')
        expected = body.get('expected_version')
        if (query or set(body) - {'brief', 'release_id', 'expected_version'} or
                not isinstance(brief, str) or len(brief) > 4000 or type(expected) is not int or
                not isinstance(body.get('release_id'), str)):
            raise HttpError(400, 'invalid owner brief')

        def snapshot():
            ctx, release = api.binding(mid)
            if release.release_id != body['release_id'] or strategy_version(store, mid) != expected:
                raise VersionConflict('owner context changed')
            return ctx, release

        with api._lock:
            ctx, release = snapshot()
        result = advise(store, ctx, release, api.workflow.llm, brief.strip(), expected_version=expected)
        with api._lock:
            snapshot()
            record_audit(store, mid, principal, 'owner_advice_requested', release.release_id,
                         dict(source=result['source'], plan_count=len(result['plans']), advisory_only=True))
        return dict(result, version=expected)

    advice.snapshot_read = True

    def credit_source(match, query, body, principal):
        mid, statement_id = match
        if require(principal, mid, 'investigate') != 'owner' or not principal.explicit:
            raise PermissionError('explicit owner required')
        if query:
            raise HttpError(400, 'invalid credit source')
        with merchant_lock(mid):
            ctx, release = api.binding(mid)
            try:
                return classify_credit(store, ctx, release, principal, statement_id, body)
            except KeyError as exc:
                raise HttpError(404, 'no editable credit') from exc
            except ValueError as exc:
                raise HttpError(400, 'invalid credit source') from exc

    def history(match, query, body, principal):
        mid, = match
        if not any(shop['id'] == mid for shop in owner_directory(principal)):
            raise PermissionError('merchant outside owner scope')
        return owner.history(store, mid)

    prefix = r'/api/merchants/([^/]+)'
    return [('GET', '/api/owner/dashboard', dashboard_or_inbox('dashboard')),
            ('GET', '/api/owner/approvals', dashboard_or_inbox('inbox')),
            ('GET', f'{prefix}/owner-history', history),
            ('POST', f'{prefix}/owner-advice', advice),
            ('POST', f'{prefix}/bank-credits/([^/]+)/source', credit_source),
            ('POST', f'{prefix}/cases/([^/]+)/approvals/step-2', step_two),
            ('POST', f'{prefix}/context', strategy('context')),
            ('POST', f'{prefix}/strategy/select', strategy('select')),
            ('POST', f'{prefix}/consent/preview', preview),
            ('GET', f'{prefix}/consent', consent_read), ('POST', f'{prefix}/consent', consent_write)]
