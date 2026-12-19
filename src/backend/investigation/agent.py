"""Run bounded C03 reasoning over the case evidence gateway."""
from __future__ import annotations

from dataclasses import replace

from backend.agents.llm import AiMode, LLM
from backend.agents.prompts import Prompt
from backend.agents.runner import run_agent
from backend.contracts.models import InvestigationReport
from backend.governance.output_guard import review_output

from .fallback import fallback_report
from .tools import RECORD_FIELDS, InvestigationTools
from .validate import SCHEMA, checked_report


def investigate(tools: InvestigationTools, prompt: Prompt, report_id: str, key: str, llm: LLM | None,
                mode: AiMode, *, force_fallback: bool = False, retry: dict | None = None) -> InvestigationReport:
    """Run a candidate through C11 before constructing the report."""
    scope = tools.scope
    result = run_agent(prompt, merchant_id=scope.case.merchant_id, llm=llm, mode=mode,
                       context={'case': scope.case.to_dict(), 'cause_codes': scope.codes,
                                'review_feedback': retry['reasons'] if retry else [],
                                'allowed_source_fields': RECORD_FIELDS,
                                'contract_ids': sorted({order.expected.contract_id for order in scope.orders
                                                        if order.expected.contract_id}),
                                'task_kinds': sorted({task.kind for task in scope.tasks})},
                       schema=SCHEMA, fallback=lambda reason: {}, tools=tools.definitions(),
                       known_pii=tools.sensitive)
    trace = {**result.trace, 'tools': [*tools.calls, *result.trace['tools'][len(tools.calls):]]}
    if retry:
        trace['previous_review'] = retry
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
    if report.source == 'ai':
        facts = dict(case={k: getattr(scope.case, k) for k in ('primary_code', 'cause_status', 'money_state',
                                                              'amount_at_stake_vnd')},
                     records={ref: row for ref, row in tools.allowed_records.items()
                              if not ref.startswith('contract:')})
        output = dict(explanation=report.explanation, assessment=report.ai_assessment,
                      statements=[c.statement for c in report.claims], questions=report.questions_for_accountant,
                      hypotheses=report.proposed_hypotheses, missing=report.missing_data)
        receipt = review_output('investigation', facts=facts, output=output, known=tools.sensitive)
        if receipt and receipt['blocking']:
            if receipt['verdict'] == 'review' and not retry:
                # Fresh gateway: a correction must read and substantiate its own evidence.
                return investigate(replace(tools), prompt, report_id, key, llm, mode, retry=receipt)
            return replace(base, model=result.model, trace={**trace, 'source': 'fallback',
                           'stop_reason': 'decision_review_' + receipt['verdict'], 'decision_review': receipt})
        if receipt:
            report = replace(report, trace={**report.trace, 'decision_review': receipt})
    return replace(report, trace={**report.trace, 'source': report.source})
