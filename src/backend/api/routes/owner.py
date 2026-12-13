"""Owner dashboard, independent approval, strategy and consent commands."""
from backend.governance.authz import require
from backend.presentation import owner
from backend.shared_state.errors import VersionConflict

from . import HttpError


def routes(api):
    store = api.workflow.store

    def owner_directory(principal):
        return [{'id': row['id'], 'name': row['name']} for row in api.account(principal)['stores']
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
            if period not in {'28d', '7d'}:
                raise HttpError(400, 'invalid period')
            return owner.dashboard(api, directory, selected, period, principal)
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
            return api.workflow.decide_step_two(release, principal, key, body['proposal_id'], version, decision, note)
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
                    return api.workflow.change_context(ctx, release, principal, expected, body.get('answers'))
                return api.workflow.select_strategy(ctx, release, principal, expected, body.get('channel'),
                                                    body.get('decision'))
            except ValueError as exc:
                raise HttpError(400, 'invalid strategy input') from exc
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
                history.append(dict(purpose=name, actor=api.principal(record['granted_by']).name,
                                    action='revoke' if record['revoked_at'] else 'grant',
                                    at=record['revoked_at'] or record['granted_at']))
        return dict(merchant_id=mid, purposes=purposes, history=sorted(history, key=lambda row: row['at'], reverse=True))

    def consent_write(match, query, body, principal):
        mid, = match
        require(principal, mid, 'consent')
        purpose, action, expected = body.get('purpose'), body.get('action'), body.get('expected_version')
        if (purpose not in ('financing_share', 'bank_service_offer') or action not in ('grant', 'revoke') or
                type(expected) is not int or expected < 0):
            raise HttpError(400, 'invalid consent')
        ctx, release = api.binding(mid)
        return api.workflow.change_consent(ctx, release, principal, purpose, action, expected)

    prefix = r'/api/merchants/([^/]+)'
    return [('GET', '/api/owner/dashboard', dashboard_or_inbox('dashboard')),
            ('GET', '/api/owner/approvals', dashboard_or_inbox('inbox')),
            ('POST', f'{prefix}/cases/([^/]+)/approvals/step-2', step_two),
            ('POST', f'{prefix}/context', strategy('context')),
            ('POST', f'{prefix}/strategy/select', strategy('select')),
            ('GET', f'{prefix}/consent', consent_read), ('POST', f'{prefix}/consent', consent_write)]
