"""C11 persists scoped source revisions and their reviews, never an entitlement or a signature."""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json

from backend.shared_state.errors import VersionConflict
from backend.shared_state.locking import merchant_lock
from .authz import require
from .policy_gate import is_procedure

KIND = 'policy_source'
VERIFIED = {'auto_verified', 'reviewed'}


def utcnow():
    return datetime.now(timezone.utc).isoformat()


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def records(store, mid):
    return [entry['payload'] for entry in store.list('Z9', KIND, mid)]


def state(rows, contract_id):
    return fingerprint(sorted((r['id'], r['version']) for r in rows if r['contract_id'] == contract_id))


def eligible(row, clause, scope):
    if row['contract_id'] != scope['contract_id'] or clause['code'] not in ['GENERAL', *scope['codes']]:
        return False
    terms = clause['terms']
    return terms.get('effective_from', '') <= scope['transaction_date'] <= terms.get('effective_to', '9999-12-31')


def guidance(rows, scope):
    """Only checked procedural labels. No unpublished amounts, dates or free text."""
    if not scope:
        return []
    results = []
    disputed = {ref for row in rows if row['source_kind'] == 'private_contract' and row['scope_verified']
                for c in row['clauses'] if c['status'] != 'rejected' and eligible(row, c, scope)
                for ref in c.get('conflicts', [])}
    for row in rows:
        if row['source_kind'] != 'private_contract' or not row['scope_verified'] or row['id'] in disputed:
            continue
        for c in row['clauses']:
            if (c['status'] not in VERIFIED or not eligible(row, c, scope) or c.get('conflicts')
                    or not c['period_verified'] or not c['terms'].get('effective_from') or c['financial_terms']
                    or set(c['terms']) - {'evidence', 'contact', 'effective_from', 'effective_to', 'signed_on'}):
                continue
            if not is_procedure(c) or c['decision']['verdict'] == 'block':
                continue
            tip = dict(code=c['code'], ref=f"policy_source:{row['id']}/{c['id']}@{row['version']}",
                       evidence=c['terms'].get('evidence', []))
            if c['terms'].get('contact'):
                tip['contact'] = c['terms']['contact']
            results.append(tip)
    return sorted(results, key=lambda x: x['ref'])


def stamp(rows, scope):
    return fingerprint(guidance(rows, scope))


def can_review(row, clause, principal, release_id):
    return (principal.explicit and principal.roles.get(row['merchant_id']) == 'owner'
            and row['added_by'] != principal.account_id and clause['status'] == 'needs_review'
            and principal.account_id not in row.get('authors', ())
            and row['release_id'] == release_id and row['source_kind'] == 'private_contract')


def view(row, principal, release_id):
    require(principal, row['merchant_id'], 'investigate')
    result = deepcopy(row)
    for clause in result['clauses']:
        clause['can_review'] = can_review(row, clause, principal, release_id)
    return result


def _save(store, mid, principal, row, event, detail):
    key = row['id']
    store.require_active_release(mid, row['release_id'])
    store.put('Z9', KIND, mid, key, row, 'governance', expected_version=row['version'] - 1,
              expected_release_id=row['release_id'])
    store.audit(mid, principal.account_id, event, key, dict(detail, version=row['version'], sha256=row['sha256']))
    return row


def publish(store, mid, principal, row, observed):
    require(principal, mid, 'propose')
    if not principal.explicit or row['merchant_id'] != mid or row['added_by'] != principal.account_id:
        raise PermissionError('source author outside scope')
    with merchant_lock(mid):
        if state(records(store, mid), row['contract_id']) != observed:
            raise VersionConflict('source set changed during processing')
        return _save(store, mid, principal, row, 'policy_source_indexed',
                     dict(contract_id=row['contract_id'], clauses=len(row['clauses'])))


def review(store, mid, principal, source_id, body):
    if require(principal, mid, 'approve_2') != 'owner' or not principal.explicit:
        raise PermissionError('owner required')
    if (set(body) != {'release_id', 'version', 'clause_id', 'decision'} or type(body['version']) is not int
            or body['decision'] not in ('approve', 'reject')):
        raise ValueError('invalid review')
    with merchant_lock(mid):
        row = deepcopy(store.get('Z9', KIND, mid, source_id))
        if not row:
            raise KeyError(source_id)
        if row['version'] != body['version'] or row['release_id'] != body['release_id']:
            raise VersionConflict('source changed')
        clause = next((c for c in row['clauses'] if c['id'] == body['clause_id']), None)
        if not clause:
            raise KeyError(body['clause_id'])
        if not can_review(row, clause, principal, body['release_id']):
            raise PermissionError('independent review required')
        approved = body['decision'] == 'approve'
        clause.update(status='reviewed' if approved else 'rejected', reviewed_by=principal.account_id,
                      reviewed_at=utcnow(), reasons=['Đã rà trích dẫn. Thay đổi quyền hoặc số tiền vẫn cần phụ lục.'
                                                    if approved else 'Chủ cửa hàng đã loại đoạn trích này.'])
        row['version'] += 1
        return _save(store, mid, principal, row, 'policy_clause_reviewed',
                     dict(clause_id=clause['id'], decision=body['decision']))
