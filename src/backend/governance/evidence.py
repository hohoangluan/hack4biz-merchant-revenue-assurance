"""Hold any executable plan contradicted by a named reviewer. Notes are never ledger input."""
import hashlib
import json

from backend.shared_state.errors import VersionConflict


STALE = 'Ý kiến đối chiếu đã thay đổi. Kiểm tra chứng từ và lập lại đề xuất trước khi ký hoặc bàn giao.'


def human_review(store, mid, key):
    # A new cut does not by itself resolve an open contradiction. An explicit
    # review can lift the hold but cannot change a shipment, payment or balance.
    return review_state(store.get_entry('Z4b', 'HumanDisposition', mid, key))


def review_state(row):
    if not row:
        return {}
    data = row['payload']
    state = data.get('evidence_status')
    if not state and data['disposition'] in ('corrected', 'rejected'):
        state = 'disputed'
    return dict(version=row['version'], status=state) if state else {}


def stale(store, mid, payload):
    key = payload.get('case_key')
    if not key:
        return False
    if (payload.get('action_code') == 'claim_cod' and 'policy_binding' in payload
            and 'human_review' not in payload):
        return True  # Recheck pre-gate COD proposals against the shipment before signing.
    return human_review(store, mid, key) != payload.get('human_review', {})


def require_current(store, mid, payload):
    if stale(store, mid, payload):
        raise VersionConflict(STALE)


def prevention_stamp(store, mid, keys):
    """Bind advisory cards to their source reports, objections and current policy versions."""
    if not keys:
        return None
    relevant = set(keys)
    versions = [(kind, entry['key'], entry['version'], entry['digest'])
                for zone, kind in (('Z4a', 'InvestigationReport'), ('Z4b', 'HumanDisposition'),
                                   ('Z9', 'contract_amendment'), ('Z9', 'policy_source'))
                for entry in store.list(zone, kind, mid)
                if zone == 'Z9' or entry['key'] in relevant]
    return hashlib.sha256(json.dumps(sorted(versions), separators=(',', ':')).encode()).hexdigest()
