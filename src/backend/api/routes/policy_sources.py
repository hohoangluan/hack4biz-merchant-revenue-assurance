"""Store-level contract intake. Expensive work must not run under the global index lock."""
from __future__ import annotations

from contextlib import nullcontext
import re
from threading import BoundedSemaphore

from backend.governance import policy_sources as ledger
from backend.governance.authz import require
from backend.policy_agent import library, external, originals
from backend.shared_state.errors import VersionConflict
from backend.shared_state.locking import merchant_lock
from . import HttpError

_SLOTS = BoundedSemaphore(2)


def routes(api):
    store = api.workflow.store

    def current(principal, mid, permission):
        latest = api.principal(principal.account_id)
        if not latest.explicit or latest.account_id != principal.account_id:
            raise PermissionError('explicit session required')
        require(latest, mid, permission)
        return latest

    def describe(row):
        row['original_available'] = originals.available(row['merchant_id'], row)
        return row

    def original(mid, source_id, principal):
        current(principal, mid, 'investigate')
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', source_id):
            raise HttpError(404, 'not_found')
        with merchant_lock(mid):
            row = store.get('Z9', ledger.KIND, mid, source_id)
            if not row or row['id'] != source_id:
                raise HttpError(404, 'not_found')
            try:
                return originals.download(mid, row)
            except FileNotFoundError as exc:
                raise HttpError(404, 'not_found') from exc
            except originals.IntegrityError as exc:
                raise HttpError(409, 'original_mismatch', public={'error': 'original_mismatch'}) from exc
            except OSError as exc:
                raise HttpError(503, 'original_unavailable') from exc

    def endpoint(action):
        def run(match, query, body, principal):
            mid = match[0]
            if not principal or not principal.explicit:
                raise PermissionError('explicit session required')
            require(principal, mid, 'investigate')
            if query:
                raise HttpError(400, 'unexpected query')
            ctx, release = api.binding(mid)
            if ctx.merchant_id != mid or release.merchant_id != mid or not release.may_activate:
                raise VersionConflict('inactive release')
            if action == 'list':
                result = library.catalogue(store, ctx, release, current(principal, mid, 'investigate'))
                for source in result['sources']:
                    describe(source)
                return result
            if action == 'original':
                return original(mid, match[1], principal)
            if body.get('release_id') != release.release_id:
                raise VersionConflict('release changed')
            try:
                if action == 'review':
                    updated = ledger.review(store, mid, api.principal(principal.account_id), match[1], body)
                    return dict(source=describe(ledger.view(updated, principal, release.release_id)))
                require(principal, mid, 'propose')
                if not _SLOTS.acquire(blocking=False):
                    raise HttpError(503, 'reader_busy')
                try:
                    row, observed, duplicate = library.prepare(store, ctx, release, principal, body)
                finally:
                    _SLOTS.release()
                # The author could have been reassigned while the scanner was busy.
                with getattr(api, '_lock', nullcontext()), merchant_lock(mid):
                    latest = current(principal, mid, 'propose')
                    if api.binding(mid)[1].release_id != release.release_id:
                        raise VersionConflict('release changed')
                    if row['source_kind'] == 'private_contract' and row['format'] == 'pdf':
                        store.require_active_release(mid, release.release_id)
                        if ledger.state(ledger.records(store, mid), row['contract_id']) != observed:
                            raise VersionConflict('source changed')
                        # A repeat upload may restore an original absent from a legacy record.
                        if not duplicate or not originals.available(mid, row):
                            try:
                                originals.save(mid, row, body)
                            except (OSError, originals.IntegrityError) as exc:
                                raise HttpError(503, 'original_unavailable') from exc
                    if not duplicate:
                        ledger.publish(store, mid, latest, row, observed)
                    return dict(source=describe(ledger.view(row, latest, release.release_id)), duplicate=duplicate)
            except library.NoContent as exc:
                raise HttpError(400, 'unreadable', public={'error': str(exc)}) from exc
            except external.SourceUnavailable as exc:
                raise HttpError(502, 'source_unavailable') from exc
            except KeyError as exc:
                raise HttpError(404, 'not_found') from exc
            except ValueError as exc:
                raise HttpError(400, 'invalid input') from exc
        run.model_work = action == 'read'
        return run

    base = r'/api/merchants/([^/]+)/policy/sources'
    return [('GET', base, endpoint('list')), ('POST', base, endpoint('read')),
            ('GET', base + r'/([^/]+)/original', endpoint('original')),
            ('POST', base + r'/([^/]+)/review', endpoint('review'))]
