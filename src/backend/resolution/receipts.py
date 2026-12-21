"""Finish a release-bound C06 receipt only after both audit and outbox are durable."""
from backend.shared_state.errors import VersionConflict

from .api import CASE_KIND, evaluate_outcomes, sync_cases
from .lifecycle import repair_transition_audit


def _ensure_outcomes(store, mid, task):
    """A resolved lifecycle without its matching event is still unfinished."""
    rid = task['release_id']
    closed = {entry['key']: entry for entry in store.list('Z6', CASE_KIND, mid)
              if entry['payload']['status'] == 'resolved'
              and (entry['payload'].get('outcome') or {}).get('release_id') == rid}
    if not set(task['settled_orders']).issubset(closed):
        raise VersionConflict('receipt did not close all settled refunds')
    if not closed:
        return
    events = store.outbox(mid, 'CaseOutcomeRecorded')
    for key, entry in closed.items():
        repair_transition_audit(store, entry)
        outcome = entry['payload']['outcome']
        matches = [row for row in events if row['subject_refs'] == [key] and row['attributes'].get('release_id') == rid]
        if not matches:
            matches = [store.emit('CaseOutcomeRecorded', mid, [key], outcome)]
        if len(matches) != 1 or not matches[0] or matches[0]['attributes'] != outcome:
            raise VersionConflict('missing or inconsistent case outcome')


def project_receipt(store, previous, release, ctx, task, expected_version):
    """Apply a publication under the merchant lock and leave incomplete projections retryable."""
    mid, rid = release.merchant_id, release.release_id
    if (previous.merchant_id != mid or previous.release_id != task['base_release_id']
            or rid != task['release_id']):
        raise VersionConflict('receipt bound to another base')
    sync_cases(store, previous)
    evaluate_outcomes(store, release, ctx=ctx, receipt=task)
    sync_cases(store, release)
    _ensure_outcomes(store, mid, task)
    store.put('Z6', 'ReceiptProjection', mid, rid, dict(task, pending=False), 'resolution',
              expected_version, expected_release_id=rid)
