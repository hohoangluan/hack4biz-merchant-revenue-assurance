"""Plan a read-only consultation before writing an improvement. All returned facts are scoped."""
from dataclasses import replace
import re
from time import monotonic

from backend.agents.llm import agent_timeout
from backend.agents.pii import REDACTED, looks_personal
from backend.agents.prompts import load_prompt
from backend.agents.runner import run_agent

TOPICS = ('processing_fee', 'remittance_terms', 'service_coverage', 'switch_cost',
          'agreement_conditions', 'bank_capability')
TOOL = 'ask_policy'
PROMPT_VERSION = 2


def _schema(partners):
    def batch(follow_up):
        topic = dict(type='string', enum=list(TOPICS))
        partner = dict(type='string', enum=sorted(partners))
        fields = dict(topic=topic, partner=partner, question=dict(type='string', minLength=5, maxLength=180))
        if follow_up:
            fields.update(when_topic=topic, when_partner=partner)
        return dict(type='array', minItems=0 if follow_up else 1, maxItems=6 if follow_up else 18,
                    items=dict(type='object', properties=fields, required=list(fields), additionalProperties=False))

    return dict(type='object', properties=dict(questions=batch(False), follow_up=batch(True)),
                required=['questions'], additionalProperties=False)


def _pair(row):
    return row['topic'], row['partner']


def _validate_plan(payload, required):
    first = list({_pair(q): q for q in payload['questions']}.values())
    pairs = {_pair(q) for q in first}
    extra = [q for q in payload.get('follow_up', []) if _pair(q) not in pairs
             and (q['when_topic'], q['when_partner']) in pairs]
    errors = {}
    if required - pairs:
        errors['missing_from_initial_batch'] = [dict(topic=t, partner=p) for t, p in sorted(required - pairs)]
    for q in first + extra:
        if q['topic'] == 'bank_capability' and q['partner'] != 'VPBANK':
            errors['bank_scope'] = 'Only VPBANK can answer bank_capability.'
        if re.search(r'https?://|[<>]|\b(?:ORD|MCH|STL|CTR)-', q['question'], re.I):
            errors['unsafe_question'] = 'Omit links, markup and internal IDs.'
    return first, extra, errors


def _batch(ask, facts, questions):
    requests = []
    for q in questions:
        request = {k: q[k] for k in ('topic', 'partner')}
        # C12 resolves typed subjects. An unsafe narrative is never needed to look up contract terms.
        if not looks_personal(q['question']) and REDACTED not in q['question']:
            request['question'] = q['question']
        requests.append(request)
    answers = ask(facts, requests)
    if (not isinstance(answers, list) or len(answers) != len(questions)
            or any(not isinstance(a, dict) or a.get('status') not in ('verified', 'partial', 'unknown')
                   or _pair(a) != _pair(q) for a, q in zip(answers, questions))):
        raise ValueError('invalid policy response')
    return answers


def consult(mid, context, focus, ask, llm, mode):
    partner, method = focus['partner'], focus['method']
    facts = {k: context[k] for k in ('channel', 'window', 'channel_summary', 'case_evidence',
                                      'fee_comparisons', 'vpbank_services')}
    facts['focus'] = focus
    evidence = next(r for r in context['metrics'] if r['partner'] == partner and r['method'] == method)
    facts['signal'] = evidence.get('signal')
    comparable = {s['to_partner'] for s in facts['fee_comparisons'].values()
                  if s['method'] == method and s['from_partner'] == partner}
    partners = {partner, *comparable}
    required = {('agreement_conditions', partner)}
    if method == 'COD':
        required |= {(t, p) for t in ('processing_fee', 'remittance_terms') for p in partners}
    elif (facts['signal'] or {}).get('code') == 'FEE_NOT_ACCRUED':
        required.add(('processing_fee', partner))
    elif comparable:
        required |= {('processing_fee', p) for p in partners}
    if any(s.get('method') == method and s.get('channel') == facts['channel'] for s in facts['vpbank_services']):
        partners.add('VPBANK')
        required.add(('bank_capability', 'VPBANK'))
    plan = dict(channel=facts['channel'], focus=focus, owner_goal=context['owner_goal'],
                diagnosis=evidence.get('signal'), case_evidence=facts['case_evidence'],
                alternatives=sorted(comparable), allowed_partners=sorted(partners),
                owner_constraints=context['confirmed_owner_context'],
                services=[s for s in facts['vpbank_services'] if s['method'] == method],
                required=[dict(topic=t, partner=p) for t, p in sorted(required)])
    # One bounded correction before any policy read. Return only typed gaps,
    # never the rejected text, and keep both attempts on the same deadline.
    deadline = monotonic() + agent_timeout()
    for attempt in (1, 2):
        result = run_agent(load_prompt('prevention_policy', PROMPT_VERSION), merchant_id=mid, context=plan,
                           schema=_schema(partners), output_tool=TOOL, fallback=lambda _: {}, llm=llm, mode=mode,
                           timeout=max(.001, deadline - monotonic()))
        if result.source != 'ai':
            return replace(result, trace=dict(result.trace, policy_stage='plan', plan_attempts=attempt)), []
        first, extra, errors = _validate_plan(result.payload, required)
        if not errors:
            break
        plan['correction'] = dict(instruction='Resubmit the complete plan before any lookup.', errors=errors)
    else:
        return replace(result, payload={}, source='fallback', trace=dict(
            result.trace, stop_reason='invalid_policy_plan', policy_stage='plan',
            plan_attempts=attempt, plan_errors=sorted(errors))), []
    step = 'initial_batch'
    try:
        answers = _batch(ask, facts, first)
        missing = {_pair(a) for a in answers if a['status'] != 'verified'}
        follow = list({_pair(q): q for q in extra
                       if (q['when_topic'], q['when_partner']) in missing}.values())
        if follow:
            step = 'follow_up'
            answers.extend(_batch(ask, facts, follow))
    except (ValueError, OSError, KeyError, TypeError, PermissionError):
        return replace(result, payload={}, source='fallback', trace=dict(
            result.trace, stop_reason='policy_unavailable', policy_stage=step, plan_attempts=attempt)), []
    trace = dict(agent='prevention_policy', prompt_version=result.prompt_version, tool=TOOL,
                 plan_attempts=attempt, rounds=1 + int(bool(follow)), planned=len(first), conditional=len(extra),
                 checks=[dict(topic=a['topic'], partner=a['partner'], status=a['status'],
                              batch=1 if i < len(first) else 2) for i, a in enumerate(answers)])
    return replace(result, trace=trace, payload={}), answers
