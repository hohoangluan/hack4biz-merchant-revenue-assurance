"""Read-only C07 advice across one merchant's observed business."""
import re

from backend.agents.cache import AgentCache
from backend.agents.llm import LLM, ai_mode
from backend.agents.pii import mask_pii, pii_values
from backend.agents.prompts import load_prompt
from backend.agents.runner import run_agent
from backend.common.canonical import digest
from backend.financial_intelligence.owner_metrics import MONEY
from backend.governance.output_guard import guard_version, review_output
from backend.governance.validation import NarrativeReview, grounded_facts
from backend.knowledge.retrieval import list_alerts, profile_at
from backend.shared_state.zones import ZoneStore

from .agent import _bank_issue, _count_ratios, _metric_facts
from .api import channel_metrics
from .owner import owner_context


def _observations(store, ctx, baseline):
    mid = ctx.merchant_id
    alerts = [
        dict(type=item.type,
             subject={k: v for k, v in item.subject.items() if k in ('code', 'step', 'channel', 'responsible_party')},
             metric={k: v for k, v in item.metric.items() if k in (
                 'case_count', 'window_start', 'orders', 'exception_orders', 'amount_vnd', 'customer_money')})
        for item in list_alerts(store, mid, ctx.as_of) if item.merchant_id == mid
    ]
    daily = baseline.get('daily', [])
    return dict(window=baseline['window'], segments=baseline['segments'], alerts=alerts,
                totals={key: sum(row.get(key, 0) for row in daily) for key in MONEY} if daily else {},
                non_sales_credits=baseline.get('non_sales_credits', {}))


_BANK = re.compile(r'\b(?:VPBank|MerchantQR|EcomPay|SmartPOS|ngân hàng)\b', re.I)
_TERMS = re.compile(r'\d|miễn phí|miễn lãi|miễn toàn bộ|cam kết|rẻ nhất|thấp nhất|tốt nhất|lấy tiền ngay|tức thì', re.I)
_UNSUPPORTED = re.compile(r'\b(?:đã (?:thanh toán|phê duyệt|chuyển tiền|ký hợp đồng|đổi kênh|liên hệ|áp dụng)|'
                          r'đảm bảo (?:sẽ|tăng|giảm)|chắc chắn (?:sẽ|tăng|giảm))\b|'
                          r'\d\s*(?:triệu|tỷ|nghìn|ngàn|tr\b|k\b|nhân viên|cửa hàng|chi nhánh)|'
                          r'https?://|<[^>]+>', re.I)
_PERCENT = re.compile(r'(\d+(?:[.,]\d+)?)\s*%')
_LIST_PREFIX = re.compile(r'^(\s*(?:[-*+]|\d{1,3}[.)])\s+)(.*)$')


class _Review(NarrativeReview):
    def __init__(self, observed):
        self.filtered = False
        # An order count cannot substantiate an identically numbered percentage.
        self.percentages = {round(n, 8) for n in _metric_facts(observed)}
        numbers, dates = grounded_facts(observed, list(self.percentages))
        super().__init__(numbers, dates, True, False, count_ratios=_count_ratios(observed['segments']))

    def checked(self, value, limit=8000):
        if not isinstance(value, str):
            return ''
        # Check rendered text so Markdown emphasis cannot split a claim or its units.
        plain = re.sub(r'[*_~\x60]', '', value).strip()
        issue = _bank_issue(plain)
        if _UNSUPPORTED.search(plain) or (_BANK.search(plain) and _TERMS.search(plain)):
            issue = 'unsupported_claim'
        if any(float(raw.replace(',', '.')) not in self.percentages for raw in _PERCENT.findall(plain)):
            issue = 'ungrounded_percentage'
        if self.text('advice', plain, '', limit, extra_issue=issue):
            return value.strip()
        if plain:
            self.filtered = True
        return ''


def _sections(value, depth=0):
    """Keep the author's headings and order if the response uses sections instead of prose."""
    if depth > 8:
        return ''
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        return '\n'.join(('- ' if isinstance(part, str) else '') + text
                         for part in value if (text := _sections(part, depth + 1)))
    if isinstance(value, dict):
        blocks = []
        for key, content in value.items():
            text = _sections(content, depth + 1)
            if not text:
                continue
            if key in ('body', 'content', 'text', 'markdown', 'sections', 'plan', 'advice'):
                blocks.append(text)
            elif key in ('heading', 'title', 'name'):
                blocks.append('## ' + text)
            else:
                label = str(key).strip().replace('_', ' ')
                blocks.append('## ' + label[:1].upper() + label[1:] + '\n' + text)
        return '\n\n'.join(blocks)
    return ''


def _plan(item, review):
    if isinstance(item, str):
        item = {'body': item}
    if not isinstance(item, dict):
        return None
    title = review.checked(item.get('title') or item.get('heading') or item.get('name'), 240)
    summary = review.checked(item.get('summary'), 600)
    # Keep the older free-form response readable. Structured steps are reviewed separately.
    body = _sections({k: v for k, v in item.items() if k not in ('title', 'heading', 'name', 'summary', 'actions')})
    # One bad sentence should not discard other initiatives or the rest of a plan.
    lines = []
    for line in body.splitlines():
        if not line.strip():
            lines.append('')
            continue
        marker = _LIST_PREFIX.match(line)
        prefix, content = marker.groups() if marker else ('', line)
        kept = ' '.join(part for sentence in re.split(r'(?<=[.!?])\s+', content)
                        if (part := review.checked(sentence)))
        if kept:
            lines.append(prefix + kept)
    text = '\n'.join(lines).strip()
    if not title and text.startswith('#') and '\n' in text:
        heading, text = text.split('\n', 1)
        title = heading.lstrip('# ').strip()
        text = text.strip()
    if not text or not any(line.strip() and not line.startswith('#') for line in text.splitlines()):
        return None
    plan = dict(title=title or 'Đề xuất kinh doanh', body=text)
    if summary:
        plan['summary'] = summary
    actions = item.get('actions')
    if isinstance(actions, dict):
        checked = {key: value for key in ('owner', 'accountant', 'measure', 'stop')
                   if (value := review.checked(actions.get(key), 220))}
        if checked:
            plan['actions'] = checked
    return plan


def _brief_topics(brief):
    # Project user input onto fixed advisory topics. No arbitrary prose or figures enter the prompt.
    topics = ('giảm thời gian chờ', 'giảm phí', 'giảm chi phí', 'dòng tiền', 'tăng doanh thu',
              'tăng trưởng', 'tồn kho', 'đối soát', 'giao ca', 'hoàn tiền', 'công nợ', 'thanh toán')
    return ', '.join(topic for topic in topics if topic in brief.casefold())


def advise(store: ZoneStore, ctx, release, llm: LLM | None, brief: str = '') -> dict:
    """Offer optional plans. Neither the brief nor a response changes owner decisions."""
    baseline = channel_metrics(ctx, release)
    if not release.may_activate or release.integrity.get('status') != 'passed':
        raise ValueError('only current, integrity-checked releases support advice')

    def fallback(reason):
        return dict(source='fallback', reason=reason, plans=[], release_id=release.release_id)

    try:
        mode = ai_mode()
    except (OSError, ValueError):
        return fallback('invalid_model_config')
    if mode == 'off':
        return fallback('disabled')
    if not baseline['segments']:
        return fallback('no_observations')

    mid = ctx.merchant_id
    sensitive = set()
    for records in ctx.snapshot.collections.values():
        for record in records:
            if record.merchant_id == mid:
                sensitive.update(pii_values(record.fields))
    profile = profile_at(store, mid, ctx.as_of) or {}
    observed = mask_pii(_observations(store, ctx, baseline), known_values=sensitive, authored='guard')
    context = dict(observed=observed, confirmed_owner_context=owner_context(store, mid),
                   business_type=profile.get('business_type') if profile.get('merchant_id') == mid else None,
                   unverified_owner_brief=_brief_topics(brief))
    result = run_agent(load_prompt('owner_advice', version=2), merchant_id=mid, context=context,
                       schema={'type': 'object'}, fallback=lambda _: {'plans': []}, llm=llm, mode=mode,
                       known_pii=sensitive, policy_version=ctx.policy.policy_id,
                       cache=None if brief else AgentCache(store), case_version=digest([guard_version(), release.release_id, context]))
    if result.source != 'ai':
        return fallback(result.trace['stop_reason'])
    # Never ground a model claim in the free-form brief, even if it contains numbers.
    review = _Review(observed)
    items = result.payload.get('plans', result.payload.get('recommendations', result.payload))
    plans = [plan for item in (items if isinstance(items, list) else [items]) if (plan := _plan(item, review))]
    if not plans:
        return fallback('validation_failed')
    facts = dict(window=observed['window'], totals=observed['totals'], alerts=observed['alerts'],
                 constraints=context['confirmed_owner_context'],
                 segments=[dict(channel=row['channel'], method=row['method'], partner=row['partner'],
                                metrics={k: m.get('value') for k, m in row['metrics'].items()})
                           for row in observed['segments']])
    receipt = review_output('advice', facts=facts, output={'plans': plans}, known=sensitive)
    response = dict(source='ai', reason='', plans=plans, filtered=review.filtered, release_id=release.release_id)
    if receipt:
        if receipt['blocking']:
            response = fallback('decision_review_' + receipt['verdict'])
        response['trace'] = {'decision_review': {k: v for k, v in receipt.items() if k != 'checked_at'}}
    return response
