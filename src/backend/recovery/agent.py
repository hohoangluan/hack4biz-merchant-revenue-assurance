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
from .checks import verify
from .context import RecoveryContext
from .fallback import fallback
from .narrative import reviewed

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
    gaps = [{key: row[key] for key in ('ref', 'field', 'holder', 'what') if key in row}
            for row in (report or {}).get('trace', {}).get('question_gaps', []) if row.get('ref') and row.get('field')]
    option_views = [dict(option_id=item.selection_id(release_id), action_code=item.action.code,
                         action_kind=item.action.kind, counterparty=item.responsible_party,
                         recoverable_vnd=item.amount_vnd, amount_basis=item.action.basis,
                         deadline=item.deadline.isoformat() if item.deadline else None,
                         deadline_basis=('source' if item.deadline else 'review'
                                         if 'review_deadline_unknown' in item.preconditions else None),
                         recheck_on=item.recheck_on.isoformat() if item.recheck_on else None,
                         evidence_checklist=list(item.checklist), preconditions=list(item.preconditions),
                         record_ids=[value for _, value in item.identifiers], evidence_refs=list(item.evidence_refs),
                         allowed_citations=[entry['item_id'] for entry in knowledge
                             if relevant_knowledge(context, item, entry)]) for item in options]
    by_id = {item.selection_id(release_id): item for item in options}
    by_knowledge = {item['item_id']: item for item in knowledge}
    schema = dict(type='object', additionalProperties=False,
                  required=['option_id', 'action_code', 'recoverable_vnd', 'amount_basis', 'knowledge_cited'],
                  properties=dict(action_code={'type': 'string'}, recoverable_vnd={'type': 'integer'},
                                  amount_basis={'type': 'string', 'enum': ['net', 'gross', 'none']},
                                  knowledge_cited={
                                      'type': 'array', 'maxItems': 5, 'items': {'type': 'string'}},
                                  option_id={'type': 'string'}, rationale_vi={}, rejected_vi={},
                                  checklist_additions_vi={}, draft_message_vi={}))
    relevant = [item for item in knowledge if any(relevant_knowledge(context, option, item) for option in options)]
    investigation = {key: report[key] for key in ('explanation', 'claims', 'cause_codes', 'cause_status',
                                                  'missing_data') if report and key in report}
    input_context = dict(case=context.ref.to_dict(), as_of=context.cut.isoformat(), order_ids=context.order_ids,
                         trace=[step.to_dict() for step in context.trace], options=option_views,
                         investigation=investigation, knowledge=relevant, similar_cases=similar,
                         investigation_gaps=gaps)
    known_pii = tuple(known_pii)
    default = fallback(options, release_id)
    result = run_agent(load_prompt('recovery', 3), merchant_id=context.ref.merchant_id, context=input_context,
                       schema=schema, fallback=lambda _: default, llm=llm, cache=AgentCache(store),
                       case_version=digest(input_context), policy_version=policy_version, known_pii=known_pii)
    option = verify(result.payload, options, set(by_knowledge), release_id)
    cited = result.payload['knowledge_cited']
    reason = None
    if result.source == 'ai':
        if result.payload['option_id'] not in by_id:
            reason = 'invalid_option_id'
        elif not set(cited) <= by_knowledge.keys():
            reason = 'invalid_citation'
        elif option is None:
            reason = 'option_facts_mismatch'
        elif (not all(relevant_knowledge(context, option, by_knowledge[key]) for key in cited)
              or ('historical_recheck' in option.preconditions and
                  not any(by_knowledge[key].get('can_suggest_wait') for key in cited))):
            reason = 'invalid_citation'
    if reason:
        result = replace(result, payload=default, source='fallback', trace={**result.trace, 'stop_reason': reason})
    if result.source == 'fallback':
        option = by_id[default['option_id']]
    return option, reviewed(context, option, by_id, result, input_context, known_pii)
