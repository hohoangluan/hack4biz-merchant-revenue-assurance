"""Use the shared agent runtime to select a scoped recovery plan."""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace

from backend.agents.cache import AgentCache
from backend.agents.llm import LLM
from backend.agents.prompts import load_prompt
from backend.agents.runner import AgentResult, run_agent
from backend.common.canonical import digest
from backend.shared_state.zones import ZoneStore

from .actions import Option
from .checks import reasons_for, verify
from .context import RecoveryContext
from .fallback import fallback


def select(store: ZoneStore, context: RecoveryContext, options: list[Option], llm: LLM | None,
           policy_version: str, report: dict | None, knowledge: list[dict], similar: list[dict],
           known_pii: Iterable[str]) -> tuple[Option, AgentResult]:
    option_views = [dict(action_code=item.action.code, action_kind=item.action.kind,
                         recoverable_vnd=item.amount_vnd, amount_basis=item.action.basis,
                         deadline=item.deadline.isoformat() if item.deadline else None,
                         recheck_on=item.recheck_on.isoformat() if item.recheck_on else None,
                         evidence_checklist=list(item.checklist), preconditions=list(item.preconditions),
                         rationale_choices=reasons_for(item)) for item in options]
    knowledge_ids = {item['item_id'] for item in knowledge}
    schema = dict(type='object', additionalProperties=False,
                  required=['action_code', 'recoverable_vnd', 'amount_basis', 'rationale', 'knowledge_cited'],
                  properties=dict(action_code={'type': 'string'}, recoverable_vnd={'type': 'integer'},
                                  amount_basis={'type': 'string', 'enum': ['net', 'gross', 'none']},
                                  rationale={'type': 'string'}, knowledge_cited={
                                      'type': 'array', 'items': {'type': 'string'}}))
    default = fallback(options)
    result = run_agent(load_prompt('recovery', 1), merchant_id=context.ref.merchant_id,
                       context=dict(case=context.ref.to_dict(), trace=[step.to_dict() for step in context.trace],
                                    options=option_views, investigation=report, knowledge=knowledge, similar_cases=similar),
                       schema=schema, fallback=lambda _: default, llm=llm, cache=AgentCache(store),
                       case_version=digest([context.ref.to_dict(), option_views, report]),
                       knowledge_snapshot_version=digest([knowledge, similar]), policy_version=policy_version,
                       known_pii=tuple(known_pii))
    option = verify(result.payload, options, knowledge_ids)
    if option is not None:
        return option, result
    result = replace(result, payload=default, source='fallback',
                     trace={**result.trace, 'stop_reason': 'recovery_validation_failed'})
    return next(item for item in options if item.action.code == default['action_code']), result
