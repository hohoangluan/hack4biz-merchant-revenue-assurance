"""Choose and explain an eligible strategy without granting authority."""
import re
from dataclasses import replace
from time import monotonic

from backend.agents.llm import AiMode, LLM, agent_timeout
from backend.agents.pii import mask_pii
from backend.agents.prompts import Prompt
from backend.agents.runner import AgentResult, run_agent
from backend.governance.output_guard import improvement_feedback, review_output
from backend.governance.validation import NarrativeReview, grounded_facts, text_facts
from backend.shared_state.zones import ZoneStore

from .economics import fee_comparisons
from .policy_questions import consult
from .recommend import Candidate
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

_INTERNAL = re.compile(r'\b(?:submit_improvement|Gemini|Financial Intelligence|AI Prevention|Prevention Agent|'
                       r'Quality Gate|quy trình hiện tại\s*[:：]|giao diện hiển thị|đề xuất AI đã duyệt)', re.I)
OWNER_FIELDS = ('current_title', 'current', 'current_effect', 'title', 'owner', 'impact', 'comparison', 'tradeoff', 'measure')
OUTPUT_TOOL = 'submit_improvement'
MAX_REVISIONS = 3


def submission_schema(decisions):
    """The only editable fields. Evidence, approval and financial values are server-owned."""
    def text(limit):
        return dict(type='string', minLength=1, maxLength=limit)

    def items(limit):
        return dict(type='array', maxItems=4, items=text(limit))

    return dict(type='object', additionalProperties=False, required=['decision', 'rationale_vi'], properties=dict(
        decision=dict(type='string', enum=list(decisions)), rationale_vi=text(700),
        plan_vi=dict(type='object', additionalProperties=False, required=['cause_code', *OWNER_FIELDS],
                     properties=dict(cause_code=dict(type=['string', 'null']),
                                     current_title=dict(text(96), description='State exactly what went wrong, in plain language. '
                                                       'No figures. The UI places money and counts below this headline.'),
                                     current=text(360), current_effect=text(240),
                                     title=dict(text(80), description='Name the action AND the problem it prevents.'),
                                     owner=dict(text(280), description='A decision for the shop owner. Give the team rule, '
                                                'rollout scope and trigger for future orders. Leave matching steps to accountant.'),
                                     tradeoff=dict(text(240), description='One specific risk and the harm it could cause.'),
                                     impact=dict(text(240), description='Reverse the harm in current_effect. Describe what '
                                                 'changes in daily work or give a grounded financial improvement.'),
                                     comparison=text(320), measure=text(240),
                                     vpbank=dict(type=['string', 'null'], maxLength=360,
                                                 description='Optional. Omit for unrelated issues and delivery.'),
                                     emphasis=dict(type='array', maxItems=4, items=dict(type='object',
                                         additionalProperties=False, required=['field', 'text', 'style'],
                                         properties=dict(field=dict(type='string', enum=[*OWNER_FIELDS, 'vpbank', 'accountant']),
                                                         text=text(65), style=dict(type='string', enum=[
                                                             'strong', 'risk', 'note', 'highlight'])))),
                                     accountant=dict(text(240), description='For every change give a separate accounting '
                                                     'control with timing, records, matching key and exception handling.'),
                                     fee_comparison_id=dict(type=['string', 'null'], maxLength=32))),
        tradeoffs_vi=items(350), questions_for_owner_vi=items(300),
        vpbank_note_vi=dict(type=['string', 'null'], maxLength=700)))


def _impact_facts(signal, alternatives, evidence):
    """Amounts the writer may cite. An observed error is not projected cash income."""
    amounts = {}
    for option in alternatives:
        net = option.get('net_benefit_vnd')
        if option.get('eligible') and type(net) is int and net > 0 and option['decision'] != 'keep':
            amounts[option['decision']] = dict(amount=f'{net:,} đ'.replace(',', '.'), basis='scenario_net_benefit')
    if signal and type(signal.get('amount_vnd')) is int and signal['amount_vnd'] > 0:
        cases = (evidence or {}).get('investigation') or {}
        count = cases.get('case_count')
        verified_books = (signal.get('dimension') == 'accounting_adjustment'
                          and type(count) is int and count > 0 and cases.get('reviewed') == count
                          and cases.get('order_count') == signal.get('affected')
                          and cases.get('cause_status') == {'verified': count}
                          and cases.get('money_states') == {'books_only': count}
                          and cases.get('broader_scope') == cases.get('disputed') == cases.get('unavailable') == 0)
        amounts['process_change'] = dict(amount=f"{signal['amount_vnd']:,} đ".replace(',', '.'),
                                         basis='verified_book_difference' if verified_books else 'observed_exposure_only',
                                         dimension=signal.get('dimension'))
    return amounts


def _impact_issue(value, amount):
    if (value.count(amount) != 1 or re.search(r'[\d{}<>]|https?://', value.replace(amount, ''))
            or not re.search(r'[^\W\d_]', value.replace(amount, ''))):
        return 'impact_scope'
    return None


def choose(store: ZoneStore, merchant_id: str, prompt: Prompt, options: list[Candidate],
           metrics: list[dict], owner_goal: str | None, input_key: str, policy_version: str,
           llm: LLM | None, mode: AiMode, *, confirmed: dict | None = None, alerts: list[dict] | None = None,
           comparisons: list[dict] | None = None, scenarios: dict | None = None, window: dict | None = None,
           channel: str | None = None, focus_by_decision: dict | None = None,
           services: list[dict] | None = None, release_id=None, economics=(),
           summary=None, investigation_evidence=None, ask_policy=None) -> tuple[Candidate | None, str, AgentResult]:
    by_decision = {option.decision: option for option in options}
    # The model can inspect the whole channel. Each call addresses one group.
    # Keep raw event, order, and agreement identifiers inside the financial system.
    def observation(row):
        clean = {k: v for k, v in row.items() if k not in ('signals', 'signal', 'switches')}
        if signal := row.get('signal'):
            clean['signal'] = {k: v for k, v in signal.items()
                               if k not in ('order_refs', 'batch_ids', 'title', 'accountant', 'case_evidence')}
        return clean
    metrics = [observation(row) for row in metrics]
    alerts = [{**row, 'metric': {k: v for k, v in row['metric'].items() if k != 'batch_ids'}}
              if isinstance(row.get('metric'), dict) else row for row in alerts or []]
    numeric_options = [{k: v for k, v in row.items() if k not in ('summary', 'condition', 'contract_ids')}
                       for row in economics if row['eligible'] and row['decision'] in by_decision]
    # Pass facts and policy constraints, never the catalogue's presentation copy.
    bank_facts = [{k: v for k, v in row.items() if k not in ('comparison', 'when_better', 'status_reason')}
                  for row in comparisons or []]
    target = (focus_by_decision or {}).get('process_change')
    signal = next((s.get('signal') for s in metrics if target and
                   all(s.get(k) == v for k, v in target.items())), None)
    # A price replay compares costs. It cannot validate how a merchant posts fees or refunds.
    books = (signal or {}).get('dimension') == 'accounting_adjustment'
    if books and 'change_provider' not in by_decision:
        summary = dict(summary or {}, switches=[])
    fees = {key: values for focus in (focus_by_decision or {}).values()
            for key, values in fee_comparisons(summary or {}, focus).items()}
    limits = confirmed or {}
    allow_qr = (ask_policy and (signal or {}).get('code') == 'FEE_NOT_ACCRUED' and books
                and limits.get('allow_provider_change') is not False
                and 'change_provider' not in limits.get('rejected_decisions', ()))
    services = [s for s in services or [] if s.get('fit') != 'different_payment_flow'
                or (allow_qr and s['method'] == target['method'] and s['channel'] == channel)]
    context = dict(channel=channel, metrics=metrics, window=window, owner_goal=owner_goal,
                   impact_facts=_impact_facts(signal, numeric_options, investigation_evidence),
                   channel_summary=summary or {}, case_evidence=investigation_evidence or {},
                   confirmed_owner_context=confirmed or {}, alerts=alerts, scenarios_by_decision=scenarios or {},
                   focus_by_decision=focus_by_decision or {}, vpbank_comparisons=bank_facts, fee_comparisons=fees,
                   vpbank_services=services or [], options=list(by_decision), economics=numeric_options)
    research = None
    if ask_policy and mode != 'off' and any(k != 'keep' for k in by_decision):
        focus = target or next(focus_by_decision[k] for k in by_decision if k != 'keep')
        research, answers = consult(merchant_id, context, focus, ask_policy, llm, mode)
        if not answers:
            failure = dict(research.trace, stage='policy_questions', attempts=[], revisions=0)
            return None, '', replace(research, source='fallback', trace=failure, payload={})
        context['policy_answers'] = answers
        context['policy_questions'] = research.trace['checks']
    # The versioned Z7a run already reuses checked channels. Caching a draft here
    # would replay the same rejected tool arguments on a requested retry.
    def submit(revision, remaining):
        data = dict(context, revision=revision) if revision else context
        allowed = [revision['decision']] if revision else by_decision
        return run_agent(prompt, merchant_id=merchant_id, context=data, schema=submission_schema(allowed),
                         output_tool=OUTPUT_TOOL, fallback=lambda _: {}, llm=llm, timeout=remaining,
                         case_version=input_key, policy_version=policy_version, mode=mode)

    selected, reason, report = _review_submissions(submit, by_decision, mask_pii(context, authored='guard'), release_id)
    if research:
        report = replace(report, trace=dict(report.trace, policy_consultation=research.trace))
    return selected, reason, report


def _words(draft):
    """Notice changes to reviewed fields, ignoring casing, punctuation and whitespace."""
    flat = {**draft, **{'plan_vi.' + k: v for k, v in draft.get('plan_vi', {}).items()}}
    return {k: tuple(re.findall(r'\w+', str(v).casefold())) for k, v in flat.items()
            if k not in ('plan_vi', 'plan_vi.cause_code', 'decision') and v}


def _wording_feedback(trace):
    """Distinguish local money-state checks from Gemini Decision's semantic scores."""
    if trace['stop_reason'] not in ('invalid_rationale', 'incomplete_plan'):
        return []
    issues = []
    for name, check in trace.get('narrative', {}).items():
        code = check.get('reason')
        if name == 'plan_vi.current_title' and code in ('headline_scope', 'ungrounded_number'):
            issues.append(dict(code=code, fields=[name], reason='Tiêu đề phải nêu thẳng vấn đề.',
                               guidance='Viết rõ điều gì xảy ra và sai ở khâu nào. Bỏ số tiền và số đơn.'))
        if name == 'plan_vi.impact' and code in ('impact_scope', 'ungrounded_number'):
            issues.append(dict(code=code, fields=[name], reason='Lợi ích chưa giải thích đúng khoản tiền bị ảnh hưởng.',
                               guidance='Nêu thay đổi giúp giảm đúng tác hại. Nếu dùng số tiền, chỉ dùng '
                                        'impact_facts[decision].amount đúng vai trò. Không biến sai lệch thành tiền thu thêm.'))
        if code == 'unrelated_price':
            issues.append(dict(code=code, fields=[name, 'plan_vi.owner', 'plan_vi.title'],
                               reason='So giá hoặc đổi đối tác chưa giải quyết lỗi ghi sổ.',
                               guidance='Bỏ so giá. Thay đổi khâu làm sai sổ và nêu quy tắc ngăn lỗi ở các đơn sau.'))
        if code == 'missing_conditional_option':
            issues.append(dict(code=code, fields=[name], reason='Thiếu phương án thu mới đã tra được ở Policy.',
                               guidance='Nêu ngắn gọn khả năng đã xác minh, giới hạn và điều kiện kiểm tra trước khi thử.'))
        if code == 'unfinished_sentence':
            issues.append(dict(code=code, fields=[name], reason='Câu gần hết giới hạn và bị bỏ dở.',
                               guidance='Viết lại ngắn gọn bằng một câu trọn ý, kết thúc bằng dấu chấm.'))
        if code == 'missing_comparison_source':
            issues.append(dict(code=code, fields=[name, 'plan_vi.comparison'],
                               reason='Đã so sánh với đối tác có phí hợp đồng nhưng chưa gắn đúng nguồn.',
                               guidance='Chọn fee_comparison_id khớp phương thức, đối tác hiện tại và bên được so sánh. '
                                        'Đối chiếu chiều chênh lệch phí trước chi phí chuyển đổi.'))
        if code in ('wrong_comparison_scope', 'unsupported_plan_detail', 'unverified_vpbank_terms'):
            issues.append(dict(code=code, fields=[name], reason='Chi tiết vượt phạm vi chứng cứ của nhóm này.',
                               guidance='Chỉ dùng dịch vụ đúng phương thức và có tác dụng lên nguyên nhân. '
                                        'Bỏ số, liên kết và giá chưa xác minh. Chọn mã phí đúng đối tác nếu có.'))
        if code == 'private_text':
            issues.append(dict(code=code, fields=[name], reason='Trường bị ẩn vì có thể chứa dữ liệu cá nhân.',
                               guidance='Viết lại bằng số liệu tổng hợp, loại chứng từ và nhóm giao dịch. '
                                        'Không dùng tên người, địa chỉ hoặc thông tin liên hệ.'))
        if code == 'asserts_action_taken':
            issues.append(dict(code=code, fields=[name],
                               reason='Câu chữ có thể bị hiểu là báo đã thực hiện một hành động.',
                               guidance='Mô tả trạng thái trên chứng từ bằng tên nguồn và kết quả quan sát. '
                                        'Tách riêng việc cửa hàng có thể làm trong tương lai.'))
        if code in ('premature_collection', 'labels_in_transit_as_loss', 'contradicts_engine_money_state'):
            constraint = {
                'contradicts_engine_money_state': 'Không dùng “đã nhận đủ”, “đã trả đủ” hoặc “đã nộp đủ”. '
                    'Nêu riêng giao dịch khách thanh toán và khoản cửa hàng thực nhận.',
                'premature_collection': 'Chưa kết luận quá hạn hoặc yêu cầu chuyển tiền. Nêu mốc quan sát và điều còn chờ.',
                'labels_in_transit_as_loss': 'Không gọi khoản đang chờ là mất tiền hay thất thoát, kể cả trong câu phủ định.',
            }[code]
            issues.append(dict(code=code, fields=[name],
                               reason='Diễn giải chưa phân biệt đúng trạng thái tiền.',
                               guidance=constraint))
    return issues


def _review_submissions(submit, by_decision, safe, release_id):
    """One financial snapshot, one decision, at most three targeted corrections."""
    deadline = monotonic() + agent_timeout()
    attempts, rejected = [], []
    revision = last_rejection = None
    for number in range(MAX_REVISIONS + 1):
        remaining = deadline - monotonic()
        if remaining <= 0 and number:
            break
        result = submit(revision, max(remaining, .001))
        attempt = dict(attempt=number + 1, submitted=result.source == 'ai',
                       stop_reason=result.trace['stop_reason'])
        attempts.append(attempt)
        words = _words(result.payload)
        if revision and result.source == 'ai':
            previous = rejected[-1]
            changed = {k for k in previous.keys() | words.keys() if previous.get(k) != words.get(k)}
            attempt['changed_fields'] = sorted(changed)
            if words in rejected or any(not changed.intersection(issue['fields']) for issue in revision['issues']):
                # Do not shop the same answer around until a stochastic reviewer passes it.
                attempt['stop_reason'] = 'repeated_submission'
                break
        selected, rationale, checked = _checked_choice(result, by_decision, safe, release_id)
        receipt = checked.trace.get('decision_review')
        issues = improvement_feedback(receipt) if receipt else _wording_feedback(checked.trace)
        reason = checked.trace['stop_reason']
        attempt.update(stop_reason=reason, verdict=(receipt or {}).get('verdict'),
                       issues=[i['code'] for i in issues])
        if receipt and issues:
            attempt['quality_levels'] = {i['code']: i['quality_level'] for i in issues if 'quality_level' in i}
            if receipt.get('diagnostic_error'):
                attempt['diagnostic_error'] = receipt['diagnostic_error']
            last_rejection = receipt
        if selected or not issues or number == MAX_REVISIONS:
            break
        rejected.append(words)
        # Drafts remain local to this run. Only the final passing text and a
        # content-free attempt log may be published. Only calibrated levels, never raw risk scores, inform the next draft.
        revision = dict(number=number + 1, decision=result.payload['decision'], issues=issues,
                        previous=mask_pii({'narrative': result.payload}, authored='guard')['narrative'],
                        earlier_issues=sorted({code for a in attempts[:-1] for code in a['issues']}))

    trace = dict(checked.trace, attempts=attempts, revisions=len(attempts)-1, rounds=len(attempts))
    if not selected and last_rejection and not trace.get('decision_review'):
        # An unavailable correction must not erase the rejection that prompted it.
        trace['decision_review'] = last_rejection
    if attempts[-1]['stop_reason'] == 'repeated_submission':
        trace['stop_reason'] = 'repeated_submission'
    return selected, rationale, replace(checked, trace=trace)


def _checked_choice(result, by_decision, safe, release_id):
    trace = dict(result.trace)

    def unavailable(reason):
        trace['stop_reason'] = reason
        return None, '', replace(result, payload={}, source='fallback', trace=trace)

    if result.source != 'ai':
        return unavailable(trace['stop_reason'])
    payload = dict(result.payload)
    selected = by_decision[payload['decision']]
    focus = safe['focus_by_decision'].get(selected.decision, {})
    comparisons = safe['vpbank_comparisons']
    bank = (focused_comparison(comparisons, safe['channel'], focus) if focus else
            comparisons[0] if len(comparisons) == 1 else None)
    scoped = [row for row in safe['metrics'] if all(row.get(k) == v for k, v in focus.items())]

    service = next((s for s in safe['vpbank_services'] if bank and s['product'] == bank['product']
                    and s['channel'] == safe['channel'] and s['method'] == focus.get('method')), None)
    if safe['confirmed_owner_context'].get('allow_provider_change') is False:
        service = None
    if service and 'policy_answers' in safe and not any(
            a['topic'] == 'bank_capability' and a['partner'] == 'VPBANK' and a['status'] != 'unknown'
            and a.get('product') == service['product'] and a.get('capability_vi') == service['capability_vi']
            for a in safe['policy_answers']):
        service = None

    def bank_issue(value):
        if isinstance(value, str):
            if _INTERNAL.search(value):
                return 'internal_workflow'
            products = _PRODUCT.findall(value)
            if products or 'vpbank' in value.casefold():
                if not bank or any(name.casefold() not in bank['product'].casefold() for name in products):
                    return 'wrong_comparison_scope'
                if re.search(r'\d|miễn phí|tức thì', value, re.I):
                    return 'unverified_vpbank_terms'
        return _bank_issue(value)

    scenarios = safe['scenarios_by_decision'].get(selected.decision, [])
    economics = [row for row in safe['economics'] if row['decision'] == selected.decision]
    evidence = [scoped, safe['window'], bank, scenarios, economics]
    numbers, dates = grounded_facts(evidence, _metric_facts(evidence))
    review = NarrativeReview(numbers, dates, True, False, count_ratios=_count_ratios(scoped))
    trace['narrative'] = review.trace
    candidate = payload['rationale_vi']
    rationale = review.text('rationale_vi', candidate, '', 700, extra_issue=bank_issue(candidate))
    if not rationale:
        return unavailable('invalid_rationale')
    payload['rationale_vi'] = rationale
    plan = payload.pop('plan_vi', None)
    signal = scoped[0].get('signal') if len(scoped) == 1 and selected.decision == 'process_change' else None
    fee = None
    if selected.decision != 'keep':
        if not plan or len(scoped) != 1:
            return unavailable('incomplete_plan')
        code = signal.get('code') if signal else None
        if (selected.decision == 'process_change' and not code) or plan['cause_code'] != code:
            return unavailable('mismatched_cause')
        if selected.decision != 'process_change' and not economics:
            return unavailable('missing_economics')
        impact = safe['impact_facts'].get(selected.decision)
        books = (signal or {}).get('dimension') == 'accounting_adjustment'
        checked_plan = {}
        for name in (*OWNER_FIELDS, 'accountant', 'vpbank'):
            value = plan.get(name)
            issue = bank_issue(value)
            if isinstance(value, str):
                if _INTERNAL.search(value):
                    review.record('plan_vi.' + name, 'internal_workflow')
                    continue
                if name == 'current_title':
                    if re.search(r'[\d{}<>]|https?://', value) or not re.search(r'[^\W\d_]', value):
                        issue = 'headline_scope'
                elif name == 'impact' and impact and (re.search(r'\d', value) or impact['basis'] != 'observed_exposure_only'):
                    issue = issue or _impact_issue(value, impact['amount'])
                elif re.search(r'\d|https?://|[<>]', value):
                    issue = 'unsupported_plan_detail'
                limit = {'current': 360, 'owner': 280, 'comparison': 320, 'vpbank': 360}.get(name, 240)
                if len(value) >= limit - 12 and not value.rstrip().endswith(('.', '!', '?')):
                    issue = 'unfinished_sentence'
                if name == 'vpbank':
                    products = _PRODUCT.findall(value)
                    if (not service or 'vpbank' not in value.casefold() or not products
                            or not all(p.casefold() in service['product'].casefold() for p in products)):
                        issue = 'wrong_comparison_scope'
                elif _PRODUCT.search(value) or 'vpbank' in value.casefold():
                    if not service or not plan.get('vpbank') or name not in ('title', 'owner', 'impact', 'comparison', 'tradeoff'):
                        issue = 'wrong_comparison_scope'
            checked = review.text(f'plan_vi.{name}', value, '', 360, extra_issue=issue)
            if checked:
                checked_plan[name] = checked
        if (service and service.get('fit') == 'different_payment_flow' and books
                and 'vpbank' not in checked_plan):
            review.record('plan_vi.vpbank', 'missing_conditional_option')
            return unavailable('incomplete_plan')
        # A standalone irrelevant aside is omitted before review. Never approve
        # a proposal which depends on a service without its supporting evidence.
        if 'vpbank' not in checked_plan and any(_PRODUCT.search(v) or 'vpbank' in v.casefold()
                                               for v in checked_plan.values()):
            return unavailable('incomplete_plan')
        prices = fee_comparisons(safe['channel_summary'], focus)
        compared = {key for key, pair in prices.items()
                    if re.search(r'\b' + re.escape(pair['to_partner']) + r'\b', checked_plan.get('comparison', ''), re.I)}
        fee_id = plan.get('fee_comparison_id')
        if books and fee_id:
            review.record('plan_vi.fee_comparison_id', 'unrelated_price')
            return unavailable('incomplete_plan')
        if compared and fee_id not in compared:
            review.record('plan_vi.fee_comparison_id', 'missing_comparison_source')
            return unavailable('incomplete_plan')
        if fee_id:
            if fee_id not in prices or (prices[fee_id]['to_partner'] == 'VPBANK' and 'vpbank' not in checked_plan):
                review.record('plan_vi.fee_comparison_id', 'wrong_comparison_scope')
                return unavailable('incomplete_plan')
            fee = dict(prices[fee_id], id=fee_id)
            checked_plan['fee_comparison_id'] = fee_id
        if not all(k in checked_plan for k in OWNER_FIELDS):
            return unavailable('incomplete_plan')
        emphasis = []
        for mark in plan.get('emphasis', ()):
            field, quote = mark['field'], mark['text']
            if (quote.strip() and checked_plan.get(field, '').count(quote) == 1
                    and not any(m['field'] == field for m in emphasis)
                    and (mark['style'] != 'risk' or field in ('current', 'current_title', 'current_effect', 'tradeoff'))):
                emphasis.append(mark)
        if emphasis:
            checked_plan['emphasis'] = emphasis
        payload['plan_vi'] = checked_plan
        trace['plan_scope'] = dict(channel=safe['channel'], method=focus['method'], partner=focus['partner'], code=code)

    for field, limit in [('tradeoffs_vi', 350), ('questions_for_owner_vi', 300)]:
        accepted = []
        for index, value in enumerate(payload.get(field, [])):
            checked = review.text(f'{field}.{len(accepted)}', value, '', limit, extra_issue=bank_issue(value))
            if checked:
                accepted.append(checked)
            else:
                trace.setdefault('omitted', {})[f'{field}.{index}'] = review.trace.pop(f'{field}.{len(accepted)}')
        payload[field] = accepted
    note = payload.get('vpbank_note_vi')
    payload['vpbank_note_vi'] = None
    if note and selected.decision != 'keep':
        review.record('vpbank_note_vi', 'outside_plan')
    if bank and note and selected.decision == 'keep':
        issue = bank_issue(note)
        if text_facts(note)[0]:
            issue = 'unverified_vpbank_terms'
        elif not _UNKNOWN_FEE.search(note):
            issue = 'vpbank_fee_uncertainty_missing'
        payload['vpbank_note_vi'] = review.text('vpbank_note_vi', note, '', 700, extra_issue=issue) or None
    facts = dict(channel=safe['channel'], focus=focus, observations=scoped, window=safe['window'],
                 channel_summary=safe['channel_summary'], case_evidence=safe['case_evidence'],
                 release_id=release_id, decision=selected.decision, economics=economics,
                 service_reference=service, constraints=safe['confirmed_owner_context'], options=safe['options'],
                 comparison=bank, scenarios=scenarios if selected.decision not in ('keep', 'process_change') else [])
    if safe.get('policy_answers'):
        facts['policy_answers'] = safe['policy_answers']
    if fee:
        facts['fee_comparison'] = fee
    if signal:
        facts['process_signal'] = signal
    receipt = review_output('improvement', facts=facts, output=payload)
    if receipt:
        trace['decision_review'] = receipt
    if not receipt or receipt.get('mode') != 'enforce':
        return unavailable('decision_review_disabled')
    if receipt['blocking'] or receipt['verdict'] != 'pass':
        return unavailable('decision_review_' + receipt['verdict'])
    if not receipt.get('rationale_hash') or (selected.decision != 'keep' and not receipt.get('plan_hash')):
        return unavailable('incomplete_review')
    if service and (payload.get('vpbank_note_vi') or payload.get('plan_vi', {}).get('vpbank')):
        trace['service_reference'] = {k: service[k] for k in ('product', 'channel', 'method', 'source', 'as_of',
                                                               'fit', 'alternative_method', 'scope') if k in service}
    return selected, rationale, replace(result, payload=payload, trace=trace)


def _bank_issue(value: object) -> str | None:
    if isinstance(value, str) and _VPBANK_RANK.search(value):
        return 'unverified_vpbank_ranking'
    return None
