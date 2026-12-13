"""Translate a candidate into advice grounded in exposed evidence."""
from __future__ import annotations

import re
from dataclasses import replace

from backend.agents.pii import REDACTED
from backend.contracts.models import Claim, InvestigationReport
from backend.governance.validation import no_status_upgrade, validate_amounts, validate_claims

from .tools import TEXT, InvestigationTools, bounded_list, object_schema


STATUS = {'enum': ['unknown', 'suspected', 'verified']}
VALUE = {'type': ['string', 'integer', 'null', 'boolean'], 'maxLength': 180}
RELATION = {'enum': ['eq', 'gt', 'lt', 'before', 'after', 'missing', 'present']}
GAP = object_schema({'ref': TEXT, 'field': TEXT, 'what': TEXT,
                     'holder': {'enum': ['accountant', 'payment_provider', 'carrier', 'bank', 'platform']}},
                    'ref', 'field', 'what', 'holder')
CLAIM = object_schema({'statement': TEXT, 'ref': TEXT, 'field': TEXT, 'relation': RELATION,
                       'value': VALUE, 'stance': {'enum': ['supporting', 'contradicting']}},
                      'statement', 'ref', 'field', 'relation', 'value', 'stance')
SCHEMA = object_schema({
    'claims': bounded_list(CLAIM), 'cause_status': STATUS, 'amount_at_stake_vnd': {'type': ['integer', 'null']},
    'cause_codes': bounded_list(TEXT), 'ai_assessment': {'enum': ['agrees', 'alternative_suspected', 'insufficient']},
    'explanation': object_schema({'accountant': TEXT, 'owner': TEXT}, 'accountant', 'owner'),
    'missing_data': bounded_list(GAP, 5), 'knowledge_used': bounded_list(TEXT, 5),
    'similar_cases': bounded_list(TEXT, 5), 'questions_for_accountant': bounded_list(GAP, 5),
    'proposed_hypotheses': bounded_list(object_schema({'code': TEXT, 'statement': TEXT, 'refs': bounded_list(TEXT)},
                                                     'code', 'statement', 'refs'), 5),
}, 'claims')

_RELATIONS_VI = {'eq': 'bằng', 'gt': 'lớn hơn', 'lt': 'nhỏ hơn', 'before': 'trước', 'after': 'sau',
                 'missing': 'chưa có giá trị', 'present': 'có giá trị'}


def _statement(claim: Claim) -> str:
    suffix = '' if claim.relation in {'present', 'missing'} else f' {claim.value}'
    return f'{claim.ref} — {claim.field}: {_RELATIONS_VI[claim.relation]}{suffix}.'


def _gaps(payload: list[dict], tools: InvestigationTools) -> list[dict]:
    unique = {}
    for gap in payload:
        ref, field = gap['ref'], gap['field']
        fields = tools.allowed_records.get(ref, {})
        if ref in tools.scope.records and field in fields and fields[field] is None:
            unique.setdefault((ref, field), gap)
    return list(unique.values())


def checked_report(base: InvestigationReport, payload: dict, tools: InvestigationTools,
                   model: str | None) -> InvestigationReport:
    """Keep validated claims; discard drafts that depend on rejected claims."""
    candidates = []
    for item in payload['claims']:
        claim = Claim.from_dict(item)
        if claim.relation in {'present', 'missing'}:
            claim = replace(claim, value=None)
        candidates.append(replace(claim, statement=_statement(claim)))
    allowed = {ref: {key: value for key, value in fields.items() if value != REDACTED}
               for ref, fields in tools.allowed_records.items()}
    accepted, rejected = validate_claims(candidates, allowed)
    unsafe = bool(rejected)
    if 'amount_at_stake_vnd' in payload and not validate_amounts(
            {'amount_at_stake_vnd': payload['amount_at_stake_vnd']},
            {'amount_at_stake_vnd': base.amount_at_stake_vnd}):
        rejected.append({'field': 'amount_at_stake_vnd', 'reason': 'engine_amount_mismatch'})
        unsafe = True
    if 'cause_status' in payload and not no_status_upgrade(base.cause_status, payload['cause_status']):
        rejected.append({'field': 'cause_status', 'reason': 'engine_status_upgrade'})
        unsafe = True
    if 'cause_codes' in payload and payload['cause_codes'] != base.cause_codes:
        rejected.append({'field': 'cause_codes', 'reason': 'engine_codes_mismatch'})
        unsafe = True
    if not accepted:
        return replace(base, rejected_claims=rejected, model=model,
                       trace={**base.trace, 'stop_reason': 'no_valid_claims'})

    knowledge = sorted({tools.knowledge_refs[key] for key in payload.get('knowledge_used', [])
                        if key in tools.knowledge_refs})
    similar = [tools.similar_cases[key] for key in dict.fromkeys(payload.get('similar_cases', []))
               if key in tools.similar_cases]
    checked_refs = {claim.ref for claim in accepted}
    assessment = payload.get('ai_assessment', 'insufficient') if not unsafe else 'insufficient'
    hypotheses = [item for item in payload.get('proposed_hypotheses', [])
                  if not unsafe and item['code'] in tools.policy.root_causes and item['refs']
                  and set(item['refs']) <= checked_refs]
    contradicts = any(claim.stance == 'contradicting' for claim in accepted)
    if assessment == 'alternative_suspected' and not (contradicts or (hypotheses and (knowledge or similar))):
        assessment = 'insufficient'
    questions = _gaps(payload.get('questions_for_accountant', []), tools) if not unsafe else []
    gaps = _gaps(payload.get('missing_data', []), tools) if not unsafe else []
    explanation = dict(base.explanation)
    no_new = base.cause_status == 'verified' and not (contradicts or questions or gaps or hypotheses)
    if no_new:
        for audience, text in explanation.items():
            if 'AI không có thêm phát hiện.' not in text:
                explanation[audience] = text + ' AI không có thêm phát hiện.'
    elif not unsafe and tools.scope.case.money_state not in ('in_transit', 'books_only'):
        for audience, text in payload.get('explanation', {}).items():
            if not re.search(r'\d', text):
                explanation[audience] = explanation[audience].replace(' AI không có thêm phát hiện.', '')
                explanation[audience] += f' Nhận định AI cần kiểm tra: {text}'
    return replace(base, source='ai', model=model, claims=list(dict.fromkeys(accepted)), rejected_claims=rejected,
                   ai_assessment=assessment, explanation=explanation,
                   missing_data=base.missing_data + [{key: gap[key] for key in ('what', 'holder')} for gap in gaps],
                   knowledge_used=knowledge, similar_cases=similar, questions_for_accountant=[gap['what'] for gap in questions],
                   proposed_hypotheses=hypotheses, trace={**base.trace, 'question_gaps': questions})
