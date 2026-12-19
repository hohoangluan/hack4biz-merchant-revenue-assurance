"""Choose and explain an eligible strategy without granting authority."""
import re
from dataclasses import replace

from backend.agents.board import VERSION, board_prompt, checked_board
from backend.agents.cache import AgentCache
from backend.agents.llm import AiMode, LLM
from backend.agents.pii import mask_pii
from backend.agents.prompts import Prompt
from backend.agents.runner import AgentResult, run_agent
from backend.governance.output_guard import review_output
from backend.governance.validation import NarrativeReview, grounded_facts, text_facts
from backend.shared_state.zones import ZoneStore

from .recommend import Candidate, owner_questions
from .vpbank import focused_comparison

_UNKNOWN_FEE = re.compile(r'phí[^.!?;]{0,75}(?:chưa|không (?:rõ|có|biết))|chưa[^.!?;]{0,75}\b(?:phí|báo giá)\b', re.I)
_VPBANK_RANK = re.compile(r'(?:VPBank|MerchantQR|EcomPay|SmartPOS)[^.!?;]{0,80}'
                          r'(?:rẻ nhất|tốt nhất|chắc chắn|đứng đầu|xếp hạng nhất|ưu tiên số một)', re.I)
_PRODUCT = re.compile(r'\b(?:MerchantQR|EcomPay|SmartPOS|SoftPOS)\b', re.I)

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
    # Order references stay in Z7a for inspection, outside both model requests.
    metrics = [{**row, "signal": {k: v for k, v in row['signal'].items() if k != 'order_refs'}}
               if row.get('signal') else row for row in metrics]
    context = dict(channel=channel, metrics=metrics, window=window, owner_goal=owner_goal,
                   confirmed_owner_context=confirmed or {}, alerts=alerts or [], scenarios_by_decision=scenarios or {},
                   focus_by_decision=focus_by_decision or {}, vpbank_comparisons=comparisons or [],
                   options=[option.payload() for option in options])
    schema = dict(type='object', additionalProperties=False, required=['decision'], properties={
        'decision': {'type': 'string', 'enum': list(by_decision)}, 'board': {},
        'rationale_vi': {}, 'plan_vi': {}, 'tradeoffs_vi': {}, 'questions_for_owner_vi': {}, 'vpbank_note_vi': {},
    })
    result = run_agent(board_prompt(prompt, channel=True), merchant_id=merchant_id, context=context, schema=schema,
                       fallback=lambda _: {'decision': options[0].decision}, llm=llm,
                       cache=AgentCache(store), case_version=input_key, policy_version=policy_version, mode=mode)
    safe = mask_pii(context, authored='guard')
    return _checked_choice(result, by_decision, safe)


def _checked_choice(result, by_decision, safe):
    payload = dict(result.payload)
    selected = by_decision[payload['decision']]
    focus = safe['focus_by_decision'].get(selected.decision, {})
    comparisons = safe['vpbank_comparisons']
    bank = (focused_comparison(comparisons, safe['channel'], focus) if focus else
            comparisons[0] if len(comparisons) == 1 else None)
    scoped = [row for row in safe['metrics'] if all(row.get(k) == v for k, v in focus.items())]
    def bank_issue(value):
        if isinstance(value, str):
            products = _PRODUCT.findall(value)
            if products or 'vpbank' in value.casefold():
                if not bank or any(name.casefold() not in bank['product'].casefold() for name in products):
                    return 'wrong_comparison_scope'
                if re.search(r'\d|miễn phí|tức thì', value, re.I):
                    return 'unverified_vpbank_terms'
        return _bank_issue(value)

    evidence = [scoped, safe['window'], bank, safe['alerts']]
    evidence.append(safe['scenarios_by_decision'].get(selected.decision, []))
    numbers, dates = grounded_facts(evidence, _metric_facts(evidence))
    review = NarrativeReview(numbers, dates, True, False,
                             result.trace['stop_reason'] if result.source == 'fallback' else None,
                             count_ratios=_count_ratios(scoped))
    candidate = payload.get('rationale_vi')
    rationale = review.text('rationale_vi', candidate, f'{selected.benefit} {selected.drawback}', 700,
                            extra_issue=bank_issue(candidate))
    # Optional prose belongs only to this decision. A rejected step must not become a canned instruction.
    plan = payload.get('plan_vi')
    payload['plan_vi'] = {}
    if result.source == 'ai' and isinstance(plan, dict):
        for name in ('title', 'owner', 'accountant', 'measure'):
            value = plan.get(name)
            issue = bank_issue(value)
            if isinstance(value, str) and re.search(r'\d|https?://|[<>]|\b(?:VPBank|MerchantQR|EcomPay|SmartPOS)\b', value, re.I):
                issue = 'unsupported_plan_detail'
            checked = review.text(f'plan_vi.{name}', value, '', 80 if name == 'title' else 240, extra_issue=issue)
            if checked:
                payload['plan_vi'][name] = checked
    payload['tradeoffs_vi'] = review.items('tradeoffs_vi', payload.get('tradeoffs_vi'), [selected.drawback], 4, 350,
                                          check=bank_issue)
    payload['questions_for_owner_vi'] = review.items('questions_for_owner_vi', payload.get('questions_for_owner_vi'),
                                                    owner_questions(focus.get('method', '')), 4, 300, check=bank_issue)
    note = payload.get('vpbank_note_vi')
    payload['vpbank_note_vi'] = None
    if bank:
        issue = bank_issue(note)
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
    payload['rationale_vi'] = rationale
    payload['board'], status = checked_board(payload.get('board'), selected.decision, result.source)
    trace = {**result.trace, VERSION: status, 'narrative': review.trace}
    if result.source == 'ai':
        facts = dict(channel=safe['channel'], focus=focus, observations=scoped, window=safe['window'],
                     constraints=safe['confirmed_owner_context'], options=safe['options'], comparison=bank,
                     scenarios=safe['scenarios_by_decision'].get(selected.decision, []))
        receipt = review_output('improvement', facts=facts, output=payload)
        if receipt:
            trace['decision_review'] = receipt
            if receipt['blocking']:
                # Recompute every field and the scope from the first rule-eligible option.
                trace.update(stop_reason='decision_review_' + receipt['verdict'])
                fallback = replace(result, payload={'decision': next(iter(by_decision))}, source='fallback', trace=trace)
                return _checked_choice(fallback, by_decision, safe)
    return selected, rationale, replace(result, payload=payload, trace=trace)

def _bank_issue(value: object) -> str | None:
    if isinstance(value, str) and _VPBANK_RANK.search(value):
        return 'unverified_vpbank_ranking'
    return None
