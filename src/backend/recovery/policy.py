"""Apply C12 descriptors without promoting policy hints to financial facts."""
from __future__ import annotations

import os
from datetime import date, datetime
from pathlib import Path

from backend.data_integration.models import Record
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.model import Finding, Obligation
from backend.policy_catalog.actions import ActionSpec, actions_for, get_action
from backend.policy_catalog.case_priority import policy_day as _day, response_deadline
from backend.policy_catalog.parameters import get_parameter
from backend.policy_catalog.partners import load_partner_profiles
from backend.policy_catalog.playbooks import Playbook, load_playbooks

from .actions import Action, Basis, Option, deadline_at_risk, eligible_options, obligation_groups, permitted
from .checks import unique_options
from .context import RecoveryContext


def _action(spec: ActionSpec) -> Action:
    return Action(spec.action_code, spec.action_kind, spec.family, spec.amount_basis, spec.involves_books)


def _basis(kind: str) -> Basis:
    return 'gross' if kind in {'refund_customer', 'collect_from_customer'} else 'net'


def _steps(playbook: Playbook | None, action_code: str) -> tuple[dict, ...]:
    return tuple(dict(step) for step in playbook['steps'] if step['action_code'] == action_code) if playbook else ()


def deadline_review(code: str) -> str:
    return ('Hạn phản hồi của ngân hàng chưa xác minh — xác nhận hạn với ngân hàng và trình hồ sơ sớm.'
            if code == 'CHARGEBACK' else
            'Hạn khiếu nại của sàn chưa xác minh — xác nhận hạn với sàn và trình hồ sơ sớm.')

def _prerequisites(code: str, action: Action, context: RecoveryContext, findings: tuple[Finding, ...],
                   records: tuple[Record, ...], obligations: tuple[Obligation, ...]) -> bool:
    if action.kind == 'request_data':
        return True
    if not records or not findings:
        return False
    if code in {'COD_NOT_REMITTED', 'SETTLEMENT_LATE'}:
        if not all((due := _day(finding.details.get('due_with_grace'))) is not None and due < context.cut.date()
                   for finding in findings):
            return False
        codes = {finding.code for finding in context.findings}
        if codes & {'PROVIDER_HOLD', 'IN_TRANSIT', 'CHARGEBACK', 'PAYOUT_NETTING', 'DUPLICATE_CAPTURE',
                    'CANCEL_NOT_REFUNDED', 'TRANSFER_UNMATCHED', 'ORDER_MAPPING_ERROR'}:
            return False
    if code == 'COD_NOT_REMITTED':
        return all(any(row.collection == 'cod_shipments' and row.get('order_id') == finding.scope_id
                       and row.get('carrier') == obligations[0].counterparty and row.get('tracking_no')
                       and row.get('delivered_at') and row.get('cod_amount_vnd', 0) > 0 for row in records)
                   for finding in findings)
    if code in {'PAYOUT_NETTING', 'CHARGEBACK'} and any(
            day is not None and day < context.cut.date()
            for day, _ in (response_deadline((finding,)) for finding in findings)):
        return False
    if code == 'CHARGEBACK':
        return any(row.collection == 'bank_statement' for row in records)
    return True


def options_for(ctx: EvaluationContext, context: RecoveryContext, blocked: set[tuple[str, str]], *,
                dataset: str | Path | None = None) -> list[Option]:
    """Read process steps from the sandbox policy and bind verified references."""
    from backend.common.paths import DEFAULT_DATASET

    root = dataset or os.environ.get('FINORA_DATASET') or DEFAULT_DATASET
    try:
        playbooks = load_playbooks(root)
    except FileNotFoundError:
        playbooks = {}
    try:
        partners = load_partner_profiles(root)
    except FileNotFoundError:
        partners = {}
    case = context.ref
    deadline, tracked = response_deadline(context.findings)
    risk = deadline_at_risk(deadline, context.cut.date(), ctx.policy.calendar, tracked=tracked)
    no_action = _action(get_action('no_action'))
    primary = playbooks.get(case.primary_code)
    review = None
    if tracked and deadline is None and case.primary_code == 'CHARGEBACK':
        notice_dates = [_day(item.details.get('notice_at')) for item in context.findings if item.code == 'CHARGEBACK']
        notice = min((day for day in notice_dates if day is not None), default=None)
        if notice is not None:
            review = ctx.policy.calendar.add_business_days(notice, int(get_parameter(
                'chargeback_assumed_response_business_days')))
    no_action_option = Option(no_action, recheck_on=review, deadline=deadline, deadline_risk=risk,
                              checklist=primary['evidence_checklist'] if primary else (),
                              preconditions=('requires_verified_engine_evidence',))
    if case.money_state == 'in_transit':
        watch = tuple(item for item in context.obligations if item.kind == 'watch')
        wait = Option(_action(get_action('wait_and_recheck')), watch,
                      watch[0].counterparty if len(watch) == 1 else None, context.recheck_on,
                      checklist=primary['evidence_checklist'] if primary else (),
                      preconditions=primary['preconditions'] if primary else (),
                      steps=_steps(primary, 'wait_and_recheck'))
        idle = Option(no_action, watch, recheck_on=context.recheck_on)
        return [wait, idle] if context.recheck_on else [idle]

    choices: list[Option] = []
    if case.customer_money:
        choices.append(Option(Action('review_customer_refund_evidence', 'request_data', 'customer_evidence_review',
                                     'none', False), checklist=('confirmed_customer_capture', 'refund_status',
                                                                'customer_amount_to_return'),
                              preconditions=('resolve_customer_obligation_first',), workflow_owner='accountant'))
    if any(item.code == 'CHARGEBACK' and response_deadline((item,))[0] is None for item in context.findings):
        choices.append(Option(Action('verify_chargeback_deadline', 'request_data', 'chargeback_review', 'none', False),
                              recheck_on=review, deadline_risk=True, workflow_owner='accountant',
                              checklist=('dated_acquirer_notice', 'verified_response_deadline')))
    channel_by_order = {order.order_id: order.channel_code for order in context.orders}
    rails_by_order = {order.order_id: order.expected.rail_code for order in context.orders}
    available_refs = {ref for item in context.findings for ref in item.evidence}
    scoped_records = {f'{row.collection}:{row.key}': row for rows in ctx.snapshot.collections.values() for row in rows
                      if (row.merchant_id == case.merchant_id or row.merchant_id is None)
                      and f'{row.collection}:{row.key}' in available_refs}
    for code, kind, obligations in obligation_groups(context):
        playbook = playbooks.get(code)
        if not playbook:
            continue
        finding_keys = {key for obligation in obligations for key in obligation.finding_keys}
        findings = tuple(item for item in context.findings if item.finding_key in finding_keys)
        action_deadline, action_tracked = response_deadline(findings)
        action_risk = deadline_at_risk(action_deadline, context.cut.date(), ctx.policy.calendar, tracked=action_tracked)
        refs = tuple(sorted({ref for item in findings for ref in item.evidence if ref in scoped_records}))
        if code == 'ORDER_MAPPING_ERROR' and sum(ref.startswith('payments:') for ref in refs) < len(obligations):
            continue
        records = tuple(scoped_records[ref] for ref in refs)
        edges = {(rails_by_order.get(item.scope_id), channel_by_order.get(item.scope_id)) for item in findings}
        party = obligations[0].counterparty
        method_codes = {row.get('method_code') for row in records if row.collection == 'payments'
                        and row.get('provider_code') == party and row.get('method_code')}
        if code == 'COD_NOT_REMITTED':
            method_codes = {'COD'}
        profile = partners.get((party, next(iter(method_codes)))) if len(method_codes) == 1 else None
        for spec in actions_for(code):
            if (spec.action_kind in {'no_action', 'wait_and_recheck'} or spec.action_code not in playbook['action_codes']
                    or any((spec.rails and rail not in spec.rails) or (spec.channels and channel not in spec.channels)
                           for rail, channel in edges)):
                continue
            action = _action(spec)
            steps = _steps(playbook, spec.action_code)
            if (not steps or not permitted(action, kind, context, _basis(kind), action_deadline)
                    or not _prerequisites(code, action, context, findings, records, obligations)):
                continue
            checklist = tuple(dict.fromkeys(playbook['evidence_checklist'] + (profile.required_ids if profile else ())))
            deadline_checks = ('review_deadline_unknown',) if action_tracked and action_deadline is None else ()
            if deadline_checks:
                checklist += (deadline_review(code),)
            if review:
                deadline_checks += ('recheck_on_is_assumption_not_partner_deadline',)
            checks = playbook['preconditions'] + deadline_checks
            identifiers = tuple(sorted({(field, str(value)) for row in records for field in
                                        ('tracking_no', 'expected_remit_date', 'provider_txn_id', 'settlement_id')
                                        if (value := row.get(field)) is not None}))
            sources = playbook['sources'] + ((profile.source,) if profile else ())
            choices.append(Option(action, obligations, party, recheck_on=review, deadline=action_deadline,
                                  deadline_risk=action_risk,
                                  evidence_refs=refs, checklist=checklist, preconditions=checks,
                                  steps=steps, contact=profile.contact_channel if profile else None,
                                  identifiers=identifiers, sources=sources,
                                  workflow_owner=playbook['responsible_party']))
    return unique_options(eligible_options(context, choices, blocked)) or [no_action_option]
