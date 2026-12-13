"""Run bounded C03 reasoning over the case evidence gateway."""
from __future__ import annotations

from dataclasses import replace

from backend.agents.llm import AiMode, LLM
from backend.agents.prompts import Prompt
from backend.agents.runner import run_agent
from backend.contracts.models import InvestigationReport

from .fallback import fallback_report
from .tools import RECORD_FIELDS, InvestigationTools
from .validate import SCHEMA, checked_report


def investigate(tools: InvestigationTools, prompt: Prompt, report_id: str, key: str, llm: LLM | None,
                mode: AiMode, *, force_fallback: bool = False) -> InvestigationReport:
    """Run a candidate through C11 before constructing the report."""
    scope = tools.scope
    result = run_agent(prompt, merchant_id=scope.case.merchant_id, llm=llm, mode=mode,
                       context={'case': scope.case.to_dict(), 'cause_codes': scope.codes,
                                'allowed_source_fields': RECORD_FIELDS,
                                'contract_ids': sorted({order.expected.contract_id for order in scope.orders
                                                        if order.expected.contract_id}),
                                'task_kinds': sorted({task.kind for task in scope.tasks})},
                       schema=SCHEMA, fallback=lambda reason: {}, tools=tools.definitions(),
                       known_pii=tools.sensitive, timeout=15.0)
    trace = {**result.trace, 'tools': [*tools.calls, *result.trace['tools'][len(tools.calls):]]}
    if tools.calls and tools.calls[-1]['status'] == 'tool_limit':
        trace['stop_reason'] = 'tool_limit'
    if force_fallback:
        trace['stop_reason'] = 'ablation'
    playbook = tools.playbook(scope.case.primary_code) or {}
    cause = tools.policy.root_causes.get(scope.case.primary_code)
    base = fallback_report(scope, report_id, prompt.prompt_version, key, trace, cause.name_vi if cause else None, playbook)
    if result.source != 'ai':
        return replace(base, model=result.model, trace={**trace, 'source': 'fallback'})
    report = checked_report(base, result.payload, tools, result.model)
    return replace(report, trace={**report.trace, 'source': report.source})
