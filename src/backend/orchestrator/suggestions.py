"""An accountant can flag one reviewed C07 plan for this shop's owner."""
from datetime import datetime, timezone

from backend.common.canonical import digest
from backend.governance.audit import record_audit
from backend.governance.authz import require
from backend.prevention.api import get_recommendations
from backend.prevention.artifacts import RUN_KEY, RUN_KIND
from backend.prevention.owner import issue_plans, recommendation_options, verified_plan
from backend.shared_state.errors import VersionConflict
from backend.shared_state.locking import merchant_lock

KIND = 'ImprovementSuggestion'


def _candidates(store, release, rows, options=None):
    """Bind the sender's endorsement to the reviewed wording, scope and financial release."""
    if not rows:
        return
    mid = release.merchant_id
    if options is None:
        options = recommendation_options(store, release, rows)
    for row in rows:
        if (row.get('merchant_id') != mid or row.get('release_id') != release.release_id
                or row.get('freshness') == 'needs_recheck' or row.get('status') == 'blocked'
                or not row.get('focus_segment')):
            continue
        allowed = options.get(row['channel'], ())
        cards = issue_plans(row, current=True, include_accountant=True) if 'process_change' in allowed else []
        if row['decision'] in ('add', 'drop', 'change_provider') and row['decision'] in allowed:
            plan = verified_plan(row, include_accountant=True)
            if plan:
                cards.append(dict(verified_plan=plan, decision=row['decision'], approved_rationale=row['rationale']))
        for card in cards:
            plan = card['verified_plan']
            key = digest([mid, release.release_id, card['decision'], plan, card['approved_rationale'],
                          card.get('process_trial')])
            yield dict(id=key, decision=card['decision'],
                       **{field: plan[field] for field in ('channel', 'method', 'partner', 'code')})


def _view(candidate, payload):
    sent = {k: payload[k] for k in ('author_name', 'at', 'note', 'seen_at')} if payload else None
    return dict(candidate, sent=sent)


def suggestions(store, release, rows, *, sent_only=False, options=None):
    candidates = list(_candidates(store, release, rows, options))
    if not candidates:
        return []
    saved = {entry['key']: entry['payload'] for entry in store.list('Z7c', KIND, release.merchant_id)}
    return [_view(item, saved.get(item['id'])) for item in candidates if not sent_only or item['id'] in saved]


def suggest(store, release, principal, body):
    mid = release.merchant_id
    action = body.get('action')
    fields = {'action', 'id', 'release_id'}
    if action == 'send':
        fields.add('note')
    if (action not in ('send', 'seen') or set(body) != fields
            or any(not isinstance(body[k], str) for k in fields)
            or not body['id'] or not body['release_id']):
        raise ValueError('invalid suggestion')
    role = require(principal, mid, 'propose')
    if not principal.explicit or role != ('accountant' if action == 'send' else 'owner'):
        raise PermissionError('invalid suggestion role')
    note = body.get('note', '').strip()
    if len(note) > 500 or any((ord(c) < 32 and c not in '\n\r\t') or 0xd800 <= ord(c) <= 0xdfff for c in note):
        raise ValueError('invalid suggestion note')
    with merchant_lock(mid):
        run = store.get_entry('Z7a', RUN_KIND, mid, RUN_KEY)
        if not run or body['release_id'] != release.release_id:
            raise VersionConflict('stale recommendation')
        store.require_active_release(mid, release.release_id)
        rows = get_recommendations(store, mid)
        item = next((r for r in _candidates(store, release, rows) if r['id'] == body['id']), None)
        if not item:
            raise VersionConflict('suggestion no longer available')
        key = item['id']
        entry = store.get_entry('Z7c', KIND, mid, key)
        saved = entry['payload'] if entry else None
        now = datetime.now(timezone.utc).isoformat()
        if action == 'send':
            if saved:
                if saved['actor'] == principal.account_id and saved['note'] == note:
                    return _view(item, saved)
                raise VersionConflict('suggestion already sent')
            payload = dict(item, merchant_id=mid, release_id=release.release_id, run_version=run['version'],
                           actor=principal.account_id, author_name=principal.name, at=now, note=note, seen_at=None)
        else:
            if not saved:
                raise VersionConflict('suggestion not sent')
            if saved['seen_at']:
                return _view(item, saved)
            payload = dict(saved, seen_at=now, seen_by=principal.account_id)
        guard = dict(zone='Z7a', kind=RUN_KIND, key=RUN_KEY, version=run['version'])
        receipt = store.put('Z7c', KIND, mid, key, payload, 'orchestrator', entry['version'] if entry else 0,
                            expected_release_id=release.release_id, active_guard=guard)
        event = 'improvement_sent' if action == 'send' else 'improvement_seen'
        record_audit(store, mid, principal, event, key,
                     dict(release_id=release.release_id, channel=item['channel'], version=receipt['version']))
        return _view(item, payload)
