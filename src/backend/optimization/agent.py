"""Choose and explain an eligible strategy without granting authority."""
import re
from dataclasses import replace

from backend.agents.cache import AgentCache
from backend.agents.llm import AiMode, LLM
from backend.agents.pii import mask_pii
from backend.agents.prompts import Prompt
from backend.agents.runner import AgentResult, run_agent
from backend.governance.validation import NarrativeReview, grounded_facts, text_facts
from backend.shared_state.zones import ZoneStore

from .recommend import Candidate, owner_questions

_UNKNOWN_FEE = re.compile(r'phí[^.!?;]{0,75}(?:chưa|không (?:rõ|có|biết))|chưa[^.!?;]{0,75}\b(?:phí|báo giá)\b', re.I)
_VPBANK_RANK = re.compile(r'(?:VPBank|MerchantQR|EcomPay|SmartPOS)[^.!?;]{0,80}'
                          r'(?:rẻ nhất|tốt nhất|chắc chắn|đứng đầu|xếp hạng nhất|ưu tiên số một)', re.I)

def _metric_facts(value: object) -> list[float]:
    if isinstance(value, list):
        return [fact for item in value for fact in _metric_facts(item)]
    if not isinstance(value, dict):
        return []
    number = value.get('value')
    unit = value.get('unit')
    if type(number) in (int, float) and unit == 'bps':
        return [number / 100]
    if type(number) in (int, float) and unit in ('ratio', 'rate', 'fraction', 'fraction/year'):
        return [number * 100]
    return [fact for item in value.values() for fact in _metric_facts(item)]

def _count_ratios(metrics: list[dict]) -> set[tuple[int, int]]:
    return {(item['numerator'], item['denominator']) for segment in metrics
            for item in segment.get('metrics', {}).values()
            if item.get('unit') == 'fraction' and type(item.get('numerator')) is int
            and type(item.get('denominator')) is int and item['denominator'] > 0}

def choose(store: ZoneStore, merchant_id: str, prompt: Prompt, options: list[Candidate],
           metrics: list[dict], owner_goal: str | None, input_key: str, policy_version: str,
           llm: LLM | None, mode: AiMode, *, confirmed: dict | None = None, alerts: list[dict] | None = None,
           comparisons: list[dict] | None = None, scenarios: dict | None = None, window: dict | None = None,
           channel: str | None = None, focus_by_decision: dict | None = None) -> tuple[Candidate, str, AgentResult]:
    by_decision = {option.decision: option for option in options}
    context = dict(channel=channel, metrics=metrics, window=window, owner_goal=owner_goal,
                   confirmed_owner_context=confirmed or {}, alerts=alerts or [], scenarios_by_decision=scenarios or {},
                   focus_by_decision=focus_by_decision or {}, vpbank_comparisons=comparisons or [],
                   options=[option.payload() for option in options])
    schema = dict(type='object', additionalProperties=False, required=['decision'], properties={
        'decision': {'type': 'string', 'enum': list(by_decision)},
        'rationale_vi': {}, 'tradeoffs_vi': {}, 'questions_for_owner_vi': {}, 'vpbank_note_vi': {},
    })
    result = run_agent(prompt, merchant_id=merchant_id, context=context, schema=schema,
                       fallback=lambda _: {'decision': options[0].decision}, llm=llm,
                       cache=AgentCache(store), case_version=input_key, policy_version=policy_version, mode=mode)
    payload = dict(result.payload)
    selected = by_decision[payload['decision']]
    focus = (focus_by_decision or {}).get(selected.decision, {})
    bank = (comparisons or [None])[0]
    if focus:
        bank = next((item for item in (comparisons or []) if all(item[key] == focus[key]
                     for key in ('method', 'partner'))), bank)
    safe = mask_pii(context, authored='guard')
    evidence = [safe[key] for key in ('metrics', 'window', 'vpbank_comparisons', 'alerts')]
    evidence.append(safe['scenarios_by_decision'].get(selected.decision, []))
    numbers, dates = grounded_facts(evidence, _metric_facts(evidence))
    review = NarrativeReview(numbers, dates, True, False,
                             result.trace['stop_reason'] if result.source == 'fallback' else None,
                             count_ratios=_count_ratios(safe['metrics']))
    candidate = payload.get('rationale_vi')
    rationale = review.text('rationale_vi', candidate, f'{selected.benefit} {selected.drawback}', 700,
                            extra_issue=_bank_issue(candidate))
    payload['tradeoffs_vi'] = review.items('tradeoffs_vi', payload.get('tradeoffs_vi'), [selected.drawback], 4, 350,
                                          check=_bank_issue)
    payload['questions_for_owner_vi'] = review.items('questions_for_owner_vi', payload.get('questions_for_owner_vi'),
                                                    owner_questions(focus.get('method', '')), 4, 300, check=_bank_issue)
    note = payload.get('vpbank_note_vi')
    payload['vpbank_note_vi'] = None
    if bank:
        issue = _bank_issue(note)
        if isinstance(note, str):
            if text_facts(note)[0]:
                issue = 'unverified_vpbank_terms'
            elif not _UNKNOWN_FEE.search(note):
                issue = 'vpbank_fee_uncertainty_missing'
        fallback = ' '.join([bank.get('comparison', ''), 'Chưa có báo giá VPBank được xác minh.',
                             *bank.get('when_better', [])]).strip()
        payload['vpbank_note_vi'] = review.text('vpbank_note_vi', note, fallback, 700, extra_issue=issue)
    else:
        review.record('vpbank_note_vi', 'not_applicable')
    return selected, rationale, replace(result, payload=payload, trace={**result.trace, 'narrative': review.trace})

def _bank_issue(value: object) -> str | None:
    if isinstance(value, str) and _VPBANK_RANK.search(value):
        return 'unverified_vpbank_ranking'
    return None
