"""Project current unanswered questions and record human-only dispositions."""
from __future__ import annotations

from collections.abc import Collection
from datetime import datetime, timezone
from typing import Literal

from backend.agents.pii import mask_pii
from backend.common.canonical import digest
from backend.contracts.models import CaseRef, HumanDisposition, InvestigationReport
from backend.governance.audit import record_audit
from backend.governance.authz import require
from backend.governance.identity import Principal
from backend.shared_state.zones import ZoneStore

from .api import get_report
from .scope import RECORD_FIELDS, CaseScope


DISPOSITION_KIND = 'HumanDisposition'
Disposition = Literal['confirmed', 'corrected', 'rejected']
_TASK_QUESTIONS = {
    'ambiguous_match': 'Chứng từ gốc ghi mã giao dịch nào cho khoản này?',
    'coverage_gap': 'Có thể bổ sung chứng từ cho kỳ đối soát đang thiếu không?',
    'rail_unverified': 'Biên nhận giao dịch ghi phương thức thanh toán nào?',
    'unexplained_residual': 'Bảng kê đối tác có khoản điều chỉnh nào chưa được giải thích không?',
}


def get_questions(scope: CaseScope, report: InvestigationReport | None = None) -> list[dict]:
    """Combine live engine tasks with still-unanswered AI gap hints."""
    questions: dict[tuple[str, str], dict] = {}
    for task in scope.tasks:
        fact = (task.target, task.kind)
        questions[fact] = {'question_key': task.task_key, 'task_version': task.task_version,
                           'source': 'engine', 'what': _TASK_QUESTIONS.get(task.kind, 'Chứng từ nào có thể làm rõ khoản này?'),
                           'holder': scope.responsible_party or 'accountant', 'options': ['provide', 'unknown']}
    if report and scope.case.money_state != 'in_transit' and (report.merchant_id, report.release_id, report.case_key) == (
            scope.case.merchant_id, scope.case.release_id, scope.case.case_key):
        for gap in report.trace.get('question_gaps', []):
            ref, name = gap['ref'], gap['field']
            record = scope.records.get(ref)
            if (record is None or name not in RECORD_FIELDS[record.collection].split()
                    or name not in record.fields or record.fields[name] is not None):
                continue
            questions.setdefault((ref, name), {'question_key': f'Q-{digest([scope.case.merchant_id, ref, name])[:20]}',
                                 'source': 'ai_hint', 'what': gap['what'], 'holder': gap['holder'],
                                 'options': ['provide', 'unknown']})
    return list(questions.values())


def get_disposition(store: ZoneStore, merchant_id: str, case_key: str) -> HumanDisposition | None:
    payload = store.get('Z4b', DISPOSITION_KIND, merchant_id, case_key)
    return HumanDisposition.from_dict(payload) if payload is not None else None


def record_disposition(store: ZoneStore, principal: Principal, case_key: str, disposition: Disposition,
                       corrected_code: str | None, note: str, save_as_knowledge: bool, *,
                       case: CaseRef | None = None, allowed_codes: Collection[str] | None = None,
                       known_pii: Collection[str] = ()) -> HumanDisposition:
    """Append scoped human context, never replace C02 findings or evidence."""
    if case is not None:
        mid = case.merchant_id
        role = require(principal, mid, 'dispose')
        if case.case_key != case_key:
            raise KeyError('case not found')
        release_id = case.release_id
    else:
        matches = [report for mid in principal.roles if (report := get_report(store, mid, case_key)) is not None]
        if len(matches) != 1:
            raise PermissionError('a uniquely scoped case is required')
        mid = matches[0].merchant_id
        role = require(principal, mid, 'dispose')
        release_id = matches[0].release_id
    if disposition not in ('confirmed', 'corrected', 'rejected') or type(save_as_knowledge) is not bool:
        raise ValueError('invalid disposition')
    if not isinstance(note, str) or len(note) > 2000:
        raise ValueError('note must contain at most 2000 characters')
    if disposition == 'corrected':
        if (not isinstance(corrected_code, str) or not corrected_code.isascii() or len(corrected_code) > 80
                or not corrected_code.replace('_', '').isalnum()
                or (allowed_codes is not None and corrected_code not in allowed_codes)):
            raise ValueError('correction must use a known cause code')
    elif corrected_code is not None:
        raise ValueError('corrected_code requires a corrected disposition')
    result = HumanDisposition(case_key, disposition, corrected_code, mask_pii(note.strip(), known_values=known_pii),
                              principal.account_id, datetime.now(timezone.utc).isoformat(), save_as_knowledge)
    current = store.get_entry('Z4b', DISPOSITION_KIND, mid, case_key)
    payload = {**result.to_dict(), 'release_id': release_id, 'evidence_basis': 'human_confirmed'}
    receipt = store.put('Z4b', DISPOSITION_KIND, mid, case_key, payload, 'investigation',
                        current['version'] if current else 0)
    details = {'case_key': case_key, 'release_id': release_id, 'version': receipt['version'],
               'disposition': disposition, 'corrected_code': corrected_code, 'actor': result.actor,
               'role': role, 'at': result.at, 'save_as_knowledge': save_as_knowledge, 'evidence_basis': 'human_confirmed'}
    record_audit(store, mid, principal, 'HumanDispositionRecorded', case_key, details)
    store.emit('HumanDispositionRecorded', mid, [case_key], details)
    return result
