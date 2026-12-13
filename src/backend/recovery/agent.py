"""Use the shared agent runtime to select a scoped recovery plan."""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace
from datetime import timedelta

from backend.agents.cache import AgentCache
from backend.agents.llm import LLM
from backend.agents.prompts import load_prompt
from backend.agents.runner import AgentResult, run_agent
from backend.common.canonical import digest
from backend.shared_state.zones import ZoneStore

from .actions import Action, Option
from .checks import reasons_for, verify
from .context import RecoveryContext
from .fallback import fallback

def relevant_knowledge(context: RecoveryContext, option: Option, item: dict) -> bool:
    subject = item.get('subject', {})
    channels = {row.channel_code for row in context.orders}
    case_codes = {context.ref.primary_code, *(row.code for row in context.findings)}
    party = option.responsible_party
    if subject.get('code') is not None and subject['code'] not in case_codes:
        return False
    if subject.get('partner') is not None and subject['partner'] != party:
        return False
    if subject.get('channel') is not None and channels != {subject['channel']}:
        return False
    if subject.get('step') is not None and subject['step'] != context.ref.first_divergence_step:
        return False
    return bool(subject.get('code') or (party and subject.get('partner') == party))


def select(store: ZoneStore, context: RecoveryContext, options: list[Option], llm: LLM | None,
           policy_version: str, report: dict | None, knowledge: list[dict], similar: list[dict],
           known_pii: Iterable[str], *, allow_historical_recheck: bool = True) -> tuple[Option, AgentResult]:
    release_id = context.ref.release_id
    claims = [item for item in options if item.action.kind == 'claim']
    if (allow_historical_recheck and context.ref.money_state == 'short' and context.ref.cause_status == 'verified'
            and not context.ref.customer_money and len(claims) == 1 and not claims[0].deadline_risk
            and claims[0].deadline is None):
        claim = claims[0]
        proven = [item for item in knowledge if relevant_knowledge(context, claim, item)
                  and item.get('can_suggest_wait') and item.get('median_arrival_business_days') is not None]
        due_dates = {row.expected.due_with_grace for row in context.orders}
        if proven and len(due_dates) == 1 and (due := next(iter(due_dates))) and any(
                item['median_arrival_business_days'] >= (context.cut.date() - due).days for item in proven):
            options = [*options, replace(claim, action=Action('wait_and_recheck', 'wait_and_recheck', 'watch', 'none', False),
                                         recheck_on=context.cut.date() + timedelta(days=1),
                                         preconditions=('historical_recheck',), steps=())]
    gaps = {f"{row['ref']}:{row['field']}": row for row in (report or {}).get('trace', {}).get('question_gaps', [])
            if row.get('ref') and row.get('field')}
    option_views = [dict(option_id=item.selection_id(release_id), action_code=item.action.code,
                         action_kind=item.action.kind, counterparty=item.responsible_party,
                         recoverable_vnd=item.amount_vnd, amount_basis=item.action.basis,
                         deadline=item.deadline.isoformat() if item.deadline else None,
                         recheck_on=item.recheck_on.isoformat() if item.recheck_on else None,
                         evidence_checklist=list(item.checklist), preconditions=list(item.preconditions),
                         rationale_choices=reasons_for(item), allowed_citations=[entry['item_id'] for entry in knowledge
                             if relevant_knowledge(context, item, entry)]) for item in options]
    by_id = {item.selection_id(release_id): item for item in options}
    by_knowledge = {item['item_id']: item for item in knowledge}
    schema = dict(type='object', additionalProperties=False,
                  required=['action_code', 'recoverable_vnd', 'amount_basis', 'rationale', 'knowledge_cited'],
                  properties=dict(action_code={'type': 'string'}, recoverable_vnd={'type': 'integer'},
                                  amount_basis={'type': 'string', 'enum': ['net', 'gross', 'none']},
                                  rationale={'type': 'string'}, knowledge_cited={
                                      'type': 'array', 'maxItems': 5, 'items': {'type': 'string'}},
                                  option_id={'type': 'string', 'enum': list(by_id)}, gap_ids={
                                      'type': 'array', 'maxItems': 5, 'items': {'type': 'string'}},
                                  considered_option_ids={'type': 'array', 'maxItems': 12, 'items': {'type': 'string'}}))
    default = fallback(options, release_id)
    result = run_agent(load_prompt('recovery', 2), merchant_id=context.ref.merchant_id,
                       context=dict(case=context.ref.to_dict(), trace=[step.to_dict() for step in context.trace],
                                    options=option_views, investigation=report, knowledge=knowledge, similar_cases=similar,
                                    investigation_gaps=gaps),
                       schema=schema, fallback=lambda _: default, llm=llm, cache=AgentCache(store),
                       case_version=digest([context.ref.to_dict(), option_views, report]),
                       knowledge_snapshot_version=digest([knowledge, similar]), policy_version=policy_version,
                       known_pii=tuple(known_pii))
    option = verify(result.payload, options, set(by_knowledge), release_id)
    cited = result.payload['knowledge_cited']
    gap_ids = result.payload.get('gap_ids', [])
    compared = result.payload.get('considered_option_ids', [])
    if (option is not None and all(relevant_knowledge(context, option, by_knowledge[key]) for key in cited)
            and set(gap_ids) <= gaps.keys() and set(compared) <= by_id.keys()
            and ('historical_recheck' not in option.preconditions or
                 any(by_knowledge[key].get('can_suggest_wait') for key in cited))):
        followups = tuple(f"Verify {gaps[key]['field']} on {gaps[key]['ref']} ({gaps[key]['holder']})."
                          for key in dict.fromkeys(gap_ids))
        alternatives = [f"{other.action.code} ({other.responsible_party or 'internal'}): " +
                        ('would leave the next review unscheduled.' if other.action.kind == 'no_action' else
                         'would escalate before the checked recheck window.' if option.action.kind == 'wait_and_recheck' else
                         'would defer evidence follow-up.' if other.action.kind == 'wait_and_recheck' else
                         'requires a separate decision for its own obligation and evidence.')
                        for key in dict.fromkeys(compared) if (other := by_id[key]) != option]
        payload = {**result.payload, 'alternatives': alternatives, 'valid_actions': [item.action.code for item in options]}
        return replace(option, checklist=option.checklist + followups), replace(result, payload=payload)
    result = replace(result, payload=default, source='fallback',
                     trace={**result.trace, 'stop_reason': 'recovery_validation_failed'})
    return by_id[default['option_id']], result
