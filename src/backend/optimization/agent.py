"""Choose and frame a recommendation without granting decision authority."""
from backend.agents.cache import AgentCache
from backend.agents.llm import AiMode, LLM
from backend.agents.prompts import Prompt
from backend.agents.runner import AgentResult, run_agent
from backend.shared_state.zones import ZoneStore

from .recommend import Candidate


def choose(store: ZoneStore, merchant_id: str, prompt: Prompt, options: list[Candidate],
           metrics: list[dict], owner_goal: str | None, input_key: str, policy_version: str,
           llm: LLM | None, mode: AiMode) -> tuple[Candidate, str, AgentResult]:
    """Accept only offered choices and evidence-safe rationale structure."""
    by_decision = {option.decision: option for option in options}
    properties = {
        "decision": {"type": "string", "enum": list(by_decision)},
        "lead_with": {"type": "string", "enum": ["benefit", "drawback"]},
    }
    schema = dict(type="object", properties=properties, required=list(properties), additionalProperties=False)
    result = run_agent(prompt, merchant_id=merchant_id, context=dict(
        metrics=metrics, owner_goal=owner_goal, options=[option.payload() for option in options]),
        schema=schema, fallback=lambda _: dict(decision=options[0].decision, lead_with="benefit"), llm=llm,
        cache=AgentCache(store), case_version=input_key, policy_version=policy_version,
        mode=mode, timeout=10.0)
    selected = by_decision[result.payload["decision"]]
    clauses = (selected.drawback, selected.benefit) if result.payload["lead_with"] == "drawback" else (
        selected.benefit, selected.drawback)
    return selected, " ".join(clauses), result
