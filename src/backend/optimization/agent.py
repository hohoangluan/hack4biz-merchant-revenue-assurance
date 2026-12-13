"""Choose and frame a recommendation without granting decision authority."""
from backend.agents.cache import AgentCache
from backend.agents.llm import AiMode, LLM
from backend.agents.prompts import Prompt
from backend.agents.runner import AgentResult, run_agent
from backend.shared_state.zones import ZoneStore

from .recommend import Candidate


def choose(store: ZoneStore, merchant_id: str, prompt: Prompt, options: list[Candidate],
           metrics: list[dict], owner_goal: str | None, input_key: str, policy_version: str,
           llm: LLM | None, mode: AiMode, *, confirmed: dict | None = None, alerts: list[dict] | None = None,
           comparisons: list[dict] | None = None) -> tuple[Candidate, str, AgentResult]:
    """Accept only offered choices and evidence-safe rationale structure."""
    by_decision = {option.decision: option for option in options}
    factors = {'acceptance': 'Confirm which methods customers must retain before changing the checkout.',
               'effort': 'Confirm staff capacity, integration effort and the acceptable migration budget.'}
    if any(row.get('effective_fee_bps', {}).get('value') is not None for row in metrics) or comparisons:
        factors['fee_quote'] = 'Request all-in pricing on comparable customer-paid volume; the baseline is not a quote.'
    if any(row.get('settlement_business_days', {}).get('value') is not None for row in metrics) or comparisons:
        factors['settlement'] = 'Request comparable receipt dates, grace rules and settlement SLA for a pilot cohort.'
    if alerts or any(row.get('exception_rate', {}).get('numerator') for row in metrics):
        factors['reconciliation'] = 'Ask for a sample export with stable transaction references to isolate the exception mechanism.'
    if comparisons:
        factors['vpbank_fit'] = 'Confirm VPBank merchant eligibility and reference exports before ranking it against the incumbent.'
    properties = {
        "decision": {"type": "string", "enum": list(by_decision)},
        "lead_with": {"type": "string", "enum": ["benefit", "drawback"]},
        "tradeoffs": {"type": "array", "maxItems": 4, "items": {"type": "string", "enum": list(factors)}},
        "compare_decisions": {"type": "array", "maxItems": 4, "items": {"type": "string", "enum": list(by_decision)}},
        "unknowns": {"type": "array", "maxItems": 4, "items": {"type": "string", "enum": list(factors)}},
    }
    schema = dict(type="object", properties=properties, required=['decision', 'lead_with'], additionalProperties=False)
    result = run_agent(prompt, merchant_id=merchant_id, context=dict(
        metrics=metrics, owner_goal=owner_goal, confirmed_owner_context=confirmed or {}, alerts=alerts or [],
        vpbank_comparisons=comparisons or [], factors=factors, options=[option.payload() for option in options]),
        schema=schema, fallback=lambda _: dict(decision=options[0].decision, lead_with="benefit"), llm=llm,
        cache=AgentCache(store), case_version=input_key, policy_version=policy_version,
        mode=mode)
    selected = by_decision[result.payload["decision"]]
    clauses = (selected.drawback, selected.benefit) if result.payload["lead_with"] == "drawback" else (
        selected.benefit, selected.drawback)
    rejected = [f'{key}: {by_decision[key].drawback}' for key in dict.fromkeys(result.payload.get('compare_decisions', []))
                if key != selected.decision]
    tradeoffs = [factors[key] for key in dict.fromkeys(result.payload.get('tradeoffs', []))]
    result.payload['owner_checks'] = [factors[key] for key in dict.fromkeys(result.payload.get('unknowns', []))]
    return selected, ' '.join([*clauses, *tradeoffs, *rejected]), result
