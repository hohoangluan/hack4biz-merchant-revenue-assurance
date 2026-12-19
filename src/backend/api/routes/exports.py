"""Version-pinned, read-only accountant exports through the existing JSON proxy."""
from backend.governance.authz import require
from backend.presentation.accountant import dossier
from backend.presentation.dossier_export import sections
from backend.presentation.export_files import render_export
from backend.shared_state.errors import VersionConflict
from backend.shared_state.locking import merchant_lock

from . import HttpError


def routes(api):
    def export(match, query, body, principal):
        mid, key = match
        require(principal, mid, 'investigate')
        if not principal.explicit:
            raise PermissionError('named principal required')
        fields = {'format', 'release_id', 'version', 'status', 'signatures'}
        if set(query) != fields or any(len(v) != 1 for v in query.values()):
            raise HttpError(400, 'missing case binding')
        kind = query['format'][0]
        if kind not in ('print', 'xlsx', 'zip'):
            raise HttpError(400, 'unknown export format')
        ctx, release = api.binding(mid)
        store = api.workflow.store
        with merchant_lock(mid):
            store.require_active_release(mid, release.release_id)
            try:
                data = dossier(store, ctx, release, key, principal)
            except KeyError as exc:
                raise HttpError(404, 'case not found') from exc
            if (query['release_id'] != [release.release_id] or query['status'] != [data['status']]
                    or query['version'] != [str((data['proposal'] or {}).get('version', 0))]
                    or query['signatures'] != [str(len(data['approvals']))]):
                raise VersionConflict('reload the case before exporting')
            snapshot = sections(store, ctx, release, data)
        return render_export(key, snapshot, kind)

    return [('GET', r'/api/merchants/([^/]+)/cases/([^/]+)/export', export)]
