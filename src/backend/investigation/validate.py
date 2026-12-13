"""Translate a candidate into advice grounded in exposed evidence."""
from __future__ import annotations

import re
from dataclasses import replace
from datetime import date

from backend.agents.pii import REDACTED
from backend.contracts.models import Claim, InvestigationReport
from backend.governance.validation import validate_amounts, validate_claims

from .tools import TEXT, InvestigationTools, bounded_list, object_schema


STATUS = {'enum': ['unknown', 'suspected', 'verified']}
VALUE = {'type': ['string', 'integer', 'null', 'boolean'], 'maxLength': 180}
RELATION = {'enum': ['eq', 'gt', 'lt', 'before', 'after', 'missing', 'present']}
NARRATIVE = {'type': 'string', 'minLength': 1, 'maxLength': 900}
GAP = object_schema({'ref': TEXT, 'field': TEXT, 'what': TEXT,
                     'holder': {'enum': ['accountant', 'payment_provider', 'carrier', 'bank', 'platform']}},
                    'ref', 'field', 'what', 'holder')
AGAINST = object_schema({'kind': {'enum': ['engine_cause', 'knowledge', 'similar_case', 'expected_step']},
                         'target': TEXT}, 'kind', 'target')
CLAIM = object_schema({'statement': TEXT, 'ref': TEXT, 'field': TEXT, 'relation': RELATION,
                       'value': VALUE, 'stance': {'enum': ['supporting', 'contradicting']}, 'against': AGAINST},
                      'statement', 'ref', 'field', 'relation', 'value', 'stance')
SCHEMA = object_schema({
    'claims': bounded_list(CLAIM), 'cause_status': STATUS, 'amount_at_stake_vnd': {'type': ['integer', 'null']},
    'cause_codes': bounded_list(TEXT), 'ai_assessment': {'enum': ['agrees', 'alternative_suspected', 'insufficient']},
    'explanation': object_schema({'accountant': NARRATIVE, 'owner': NARRATIVE}, 'accountant', 'owner'),
    'missing_data': bounded_list(GAP, 5), 'knowledge_used': bounded_list(TEXT, 5),
    'similar_cases': bounded_list(TEXT, 5), 'questions_for_accountant': bounded_list(GAP, 5),
    'proposed_hypotheses': bounded_list(object_schema({'code': TEXT, 'statement': TEXT, 'refs': bounded_list(TEXT)},
                                                     'code', 'statement', 'refs'), 5),
}, 'claims')

_RELATIONS_VI = {'eq': 'bằng', 'gt': 'lớn hơn', 'lt': 'nhỏ hơn', 'before': 'trước', 'after': 'sau',
                 'missing': 'chưa có giá trị', 'present': 'có giá trị'}
_AGAINST_VI = {'engine_cause': 'nguyên nhân engine', 'knowledge': 'tri thức', 'similar_case': 'case tương tự',
               'expected_step': 'bước kỳ vọng'}

# Narrative guard: AI prose may explain, never assert an action or relabel money.
_DATE = re.compile(r'(?<![\w/])(?:(\d{4})-(\d{2})-(\d{2})|(\d{1,2})/(\d{1,2})(?:/(\d{4}))?)(?![\w/])')
_NUMBER = re.compile(r'(?<![\w/\-.,])(\d{1,3}(?:[.,]\d{3})+|\d+)(?![\w/\-]|[.,]\d)')
_SMALL = 100   # counts, days and percentages are not money facts
_ACTIONS_DONE = ('đã thu hồi', 'đã duyệt', 'đã gửi yêu cầu', 'đã gửi hồ sơ', 'đã ghi sổ', 'đã xóa nợ',
                 'finora đã', 'đã được duyệt', 'recovered', 'approved', 'has been sent')
_LOSS_WORDS = ('thất thoát', 'mất tiền', 'bị mất', 'lost money')
_PAID_WORDS = ('đã nhận đủ', 'đã trả đủ', 'đã nộp đủ', 'paid in full', 'paid everything')


def _statement(claim: Claim) -> str:
    suffix = '' if claim.relation in {'present', 'missing'} else f' {claim.value}'
    return f'{claim.ref} — {claim.field}: {_RELATIONS_VI[claim.relation]}{suffix}.'


def _facts(base: InvestigationReport, tools: InvestigationTools) -> tuple[set[int], set[tuple[int, int, int | None]]]:
    """Numbers and dates the model has seen or the engine published."""
    numbers: set[int] = set()
    dates: set[tuple[int, int, int | None]] = set()

    def add(value: object) -> None:
        if isinstance(value, bool) or value is None:
            return
        if isinstance(value, int):
            numbers.add(abs(value))
        elif isinstance(value, str):
            text = value.strip()
            if text.lstrip('-').isdigit():
                numbers.add(abs(int(text)))
            try:
                day = date.fromisoformat(text[:10])
            except ValueError:
                return
            dates.update({(day.day, day.month, day.year), (day.day, day.month, None)})
        elif isinstance(value, dict):
            for item in value.values():
                add(item)
        elif isinstance(value, (list, tuple)):
            for item in value:
                add(item)

    for fields in tools.allowed_records.values():
        add(fields)
    for step in tools.scope.trace:
        add(step.to_dict())
    add(base.amount_at_stake_vnd)
    return numbers, dates


def narrative_issue(text: str, facts: tuple[set[int], set], *, in_transit: bool, settled: bool) -> str | None:
    """Return why AI prose is unsafe to show, or None when every money/date fact is grounded."""
    numbers, dates = facts
    lowered = text.casefold()
    if any(word in lowered for word in _ACTIONS_DONE):
        return 'asserts_action_taken'
    if in_transit and any(word in lowered for word in _LOSS_WORDS):
        return 'labels_in_transit_as_loss'
    if not settled and any(word in lowered for word in _PAID_WORDS):
        return 'contradicts_engine_money_state'
    for match in _DATE.finditer(text):
        y, m, d, dd, mm, yy = match.groups()
        key = (int(d), int(m), int(y)) if y else (int(dd), int(mm), int(yy) if yy else None)
        if key not in dates:
            return 'ungrounded_date'
    for match in _NUMBER.finditer(_DATE.sub(' ', text)):
        value = int(re.sub(r'[.,]', '', match.group(1)))
        if value >= _SMALL and value not in numbers:
            return 'ungrounded_number'
    return None


def _against(item: dict, tools: InvestigationTools) -> str | None:
    """Label of the checkable proposition a contradicting claim argues against."""
    against = item.get('against') or {}
    kind, target = against.get('kind'), against.get('target')
    valid = {'engine_cause': set(tools.scope.codes), 'knowledge': set(tools.knowledge_refs),
             'similar_case': set(tools.similar_cases), 'expected_step': {step.step for step in tools.scope.trace}}
    if kind in valid and target in valid[kind]:
        return f'{_AGAINST_VI[kind]} {target}'
    return None


def _gaps(payload: list[dict], tools: InvestigationTools) -> list[dict]:
    unique = {}
    for gap in payload:
        ref, field = gap['ref'], gap['field']
        fields = tools.allowed_records.get(ref, {})
        if ref in tools.scope.records and field in fields and fields[field] is None:
            unique.setdefault((ref, field), {**gap, 'ai_what': gap['what'], 'what': f'Bổ sung {field} cho {ref}.'})
    return list(unique.values())


def checked_report(base: InvestigationReport, payload: dict, tools: InvestigationTools,
                   model: str | None) -> InvestigationReport:
    """Keep validated claims and grounded prose; drop all prose when engine facts were tampered with."""
    case = tools.scope.case
    facts = _facts(base, tools)
    guard = dict(in_transit=case.money_state == 'in_transit', settled=case.money_state == 'received')
    narrative = {}

    def prose(text: str | None, fallback: str, slot: str) -> str:
        if not text:
            return fallback
        issue = narrative_issue(text, facts, **guard)
        narrative[slot] = issue or 'ai'
        return fallback if issue else text.strip()

    candidates, targets, rejected = [], {}, []
    for item in payload['claims']:
        claim = Claim.from_dict({key: item[key] for key in ('statement', 'ref', 'field', 'relation', 'value', 'stance')})
        if claim.relation in {'present', 'missing'}:
            claim = replace(claim, value=None)
        if claim.stance == 'contradicting':
            label = _against(item, tools)
            if label is None or claim.ref not in tools.scope.records:
                rejected.append({'claim': claim.to_dict(), 'reason': 'no_validated_conflicting_proposition'})
                continue
            targets[claim] = label
        candidates.append(claim)
    allowed = {ref: {key: value for key, value in fields.items() if value != REDACTED}
               for ref, fields in tools.allowed_records.items()}
    accepted, invalid = validate_claims(candidates, allowed)
    rejected.extend(invalid)
    tampered = []
    if 'amount_at_stake_vnd' in payload and not validate_amounts(
            {'amount_at_stake_vnd': payload['amount_at_stake_vnd']},
            {'amount_at_stake_vnd': base.amount_at_stake_vnd}):
        tampered.append({'field': 'amount_at_stake_vnd', 'reason': 'engine_amount_mismatch'})
    if 'cause_status' in payload and payload['cause_status'] != base.cause_status:
        tampered.append({'field': 'cause_status', 'reason': 'engine_status_mismatch'})
    if 'cause_codes' in payload and payload['cause_codes'] != base.cause_codes:
        tampered.append({'field': 'cause_codes', 'reason': 'engine_codes_mismatch'})
    rejected.extend(tampered)
    if not accepted:
        return replace(base, rejected_claims=rejected, model=model,
                       trace={**base.trace, 'stop_reason': 'no_valid_claims'})

    # Prose is trusted only when the model left engine facts alone and most of its evidence checked out.
    trusted = not tampered and len(invalid) <= max(1, len(accepted) // 3)
    shown = []
    for claim in dict.fromkeys(accepted):
        text = prose(claim.statement if trusted else None, _statement(claim), f'claim:{claim.ref}:{claim.field}')
        if claim in targets:
            text = f'{text} (mâu thuẫn với {targets[claim]})'
        shown.append(replace(claim, statement=text))

    knowledge = sorted({tools.knowledge_refs[key] for key in payload.get('knowledge_used', [])
                        if key in tools.knowledge_refs})
    similar = [tools.similar_cases[key] for key in dict.fromkeys(payload.get('similar_cases', []))
               if key in tools.similar_cases]
    checked_refs = {claim.ref for claim in accepted}
    assessment = payload.get('ai_assessment', 'insufficient') if trusted else 'insufficient'
    hypotheses = [{**item, 'statement': prose(item['statement'], f"Kiểm tra khả năng {item['code']} dựa trên các hồ sơ liên kết.",
                                              f"hypothesis:{item['code']}")}
                  for item in payload.get('proposed_hypotheses', [])
                  if trusted and item['code'] in tools.policy.root_causes and item['refs']
                  and set(item['refs']) <= checked_refs]
    contradicts = bool(targets.keys() & set(accepted))
    if assessment == 'alternative_suspected' and not (contradicts or (hypotheses and (knowledge or similar))):
        assessment = 'insufficient'
    questions = _gaps(payload.get('questions_for_accountant', []), tools) if trusted else []
    gaps = _gaps(payload.get('missing_data', []), tools) if trusted else []
    for gap, source in [(gap, 'question') for gap in questions] + [(gap, 'gap') for gap in gaps]:
        gap['what'] = prose(gap.get('ai_what'), gap['what'], f"{source}:{gap['ref']}:{gap['field']}")
    explanation = dict(base.explanation)
    ai_explanation = payload.get('explanation') if trusted else None
    for audience in ('accountant', 'owner'):
        if ai_explanation and audience in explanation:
            explanation[audience] = prose(ai_explanation.get(audience), explanation[audience], f'explanation:{audience}')
    used_prose = any(narrative.get(f'explanation:{a}') == 'ai' for a in ('accountant', 'owner'))
    no_new = base.cause_status == 'verified' and not (contradicts or questions or gaps or hypotheses)
    if no_new and not used_prose:
        for audience, text in explanation.items():
            if 'AI không có thêm phát hiện.' not in text:
                explanation[audience] = text + ' AI không có thêm phát hiện.'
    return replace(base, source='ai', model=model, claims=shown, rejected_claims=rejected,
                   ai_assessment=assessment, explanation=explanation,
                   missing_data=base.missing_data + [{key: gap[key] for key in ('what', 'holder')} for gap in gaps],
                   knowledge_used=knowledge, similar_cases=similar, questions_for_accountant=[gap['what'] for gap in questions],
                   proposed_hypotheses=hypotheses,
                   trace={**base.trace, 'question_gaps': [{k: v for k, v in gap.items() if k != 'ai_what'}
                                                          for gap in questions], 'narrative': narrative})
