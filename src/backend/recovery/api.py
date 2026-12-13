"""Build, validate and publish one plan from a current C02 case."""
from __future__ import annotations

from collections.abc import Callable
from datetime import date, datetime
from importlib import import_module
from pathlib import Path

from backend.agents.llm import LLM
from backend.agents.pii import mask_pii, pii_values
from backend.api.db_client import VersionConflict
from backend.common.canonical import digest, to_plain
from backend.contracts import ResolutionProposal
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.model import FinancialStateRelease
from backend.governance.approval import approval_requirement
from backend.governance.authz import require
from backend.governance.identity import Principal
from backend.policy_catalog.parameters import get_parameter
from backend.resolution.binding import PROPOSAL_KIND, bind_proposal, blocked_scopes, ensure_can_propose
from backend.resolution.lifecycle import merchant_lock
from backend.shared_state.zones import ZoneStore

from .actions import Disposition
from .agent import select
from .checks import RATIONALES
from .context import bind_context
from .draft import render, scopes
from .policy import options_for
from .priority import priority_rank


def get_proposal(store: ZoneStore, merchant_id: str, case_key: str, version: int | None = None
                 ) -> ResolutionProposal | None:
    payload = store.get('Z5', PROPOSAL_KIND, merchant_id, case_key, version)
    return ResolutionProposal.from_dict(payload) if payload is not None else None


def _optional(module: str, name: str, *args):
    try:
        target = import_module(module)
    except ModuleNotFoundError as exc:
        if exc.name and (module == exc.name or module.startswith(exc.name + '.')):
            return None
        raise
    function = getattr(target, name, None)
    return function(*args) if function else None


def propose(store: ZoneStore, ctx: EvaluationContext, release: FinancialStateRelease, case_key: str,
            llm: LLM | None, as_of: datetime | date, *, principal: Principal | None = None,
            ensure_current: Callable[[], bool] | None = None, dataset: str | Path | None = None) -> ResolutionProposal:
    """Publish a scoped draft; no LLM output can authorize execution."""
    mid = ctx.merchant_id
    if principal is not None:
        require(principal, mid, 'propose')
    context = bind_context(ctx, release, case_key)
    if not (context.ref.finding_keys or context.ref.obligation_ids):
        raise KeyError('no lifecycle case; see the engine order state')
    day = as_of.date() if isinstance(as_of, datetime) else as_of
    if day != context.cut.date():
        raise ValueError('proposal date must match the financial cut')
    actor = principal.account_id if principal else 'recovery'
    with merchant_lock(mid):
        ensure_can_propose(store, context.ref)
        active = get_proposal(store, mid, case_key)
        if active:
            previous = store.get('Z5', PROPOSAL_KIND, mid, case_key, active.version)
            if datetime.fromisoformat(previous['release_as_of']) > context.cut:
                raise VersionConflict('cannot replace a newer financial cut')
        blocked = blocked_scopes(store, mid, case_key)
    options = options_for(ctx, context, blocked, dataset=dataset)
    report = to_plain(_optional('backend.investigation.api', 'get_report', store, mid, case_key))
    if report and (report['release_id'] != release.release_id or report['merchant_id'] != mid):
        report = None
    subject = {'code': context.ref.primary_code}
    if context.orders and len({order.channel_code for order in context.orders}) == 1:
        subject['channel'] = context.orders[0].channel_code
    sample_limit = int(get_parameter('similar_case_k'))
    knowledge = [item for item in to_plain(_optional('backend.knowledge.api', 'search_knowledge',
                 store, mid, subject, as_of, sample_limit) or []) if item['merchant_id'] == mid and item['status'] == 'active'
                 and item['tier'] in {'verified', 'observed', 'policy'}]
    similar = to_plain(_optional('backend.knowledge.api', 'find_similar_cases',
                       store, mid, context.ref, as_of, sample_limit) or [])
    known = set().union(*(pii_values(record.fields) for records in ctx.snapshot.collections.values()
                         for record in records if record.merchant_id == mid))
    option, selected = select(store, context, options, llm, ctx.policy.policy_id, report, knowledge, similar, known)
    action = option.action
    version = active.version + 1 if active else 1
    rationale = RATIONALES[selected.payload['rationale']]
    citations = list(dict.fromkeys(selected.payload['knowledge_cited']))
    if citations:
        rationale += ' Consulted merchant knowledge: ' + ', '.join(citations) + ' (context, not evidence).'
    proposal = ResolutionProposal(
        proposal_id='RPL-' + digest([mid, case_key])[:24], case_key=case_key, version=version,
        action_code=action.code, action_kind=action.kind, recheck_on=option.recheck_on.isoformat()
        if option.recheck_on else None, rationale=mask_pii(rationale, known_values=known),
        knowledge_cited=citations, responsible_party=option.responsible_party,
        evidence_checklist=list(option.checklist), recoverable_vnd=option.amount_vnd,
        amount_basis=action.basis, priority_rank=priority_rank(context.ref, option.deadline_risk),
        preconditions=list(option.preconditions), approval_requirement={}, draft_package=render(context, option, known),
        source=selected.source, valid_actions=[item.action.code for item in options],
        involves_books=action.involves_books or any(item.involves_books for item in option.obligations))
    requirement = (dict(approvers_required=0, reason='no_executable_action') if action.kind in Disposition
                   else approval_requirement(proposal))
    proposal = ResolutionProposal.from_dict({**proposal.to_dict(), 'approval_requirement': requirement})
    scope_subjects, scope_key = scopes(context, option)
    send = any(step.get('kind') == 'send' for step in option.steps)
    payload = {**proposal.to_dict(), 'family': action.family, 'scope_subjects': scope_subjects, 'scope_key': scope_key,
               'obligation_ids': [item.obligation_id for item in option.obligations],
               'obligation_kind': option.obligations[0].kind if option.obligations else None,
               'release_id': release.release_id, 'release_as_of': release.as_of, 'policy_id': ctx.policy.policy_id,
               'deadline': option.deadline.isoformat() if option.deadline else None, 'deadline_risk': option.deadline_risk,
               'steps': list(option.steps), 'evidence_refs': list(option.evidence_refs),
               'policy_sources': list(option.sources), 'workflow_owner': option.workflow_owner,
               'handoff_mode': 'send' if send and action.kind == 'claim' else 'do_elsewhere',
               'prompt_version': selected.prompt_version, 'model': selected.model, 'trace': selected.trace,
               'cache_key': selected.cache_key, 'knowledge_used': citations, 'knowledge_hypotheses': []}
    with merchant_lock(mid):
        ensure_can_propose(store, context.ref)
        if ensure_current is not None and not ensure_current():
            raise VersionConflict('financial release changed while preparing the proposal')
        if any((action.family, subject) in blocked_scopes(store, mid, case_key) for subject in scope_subjects):
            raise VersionConflict('an overlapping action is already open')
        store.put('Z5', PROPOSAL_KIND, mid, case_key, payload, 'recovery', expected_version=version - 1)
        store.audit(mid, actor, 'proposal_validated', case_key,
                    {'proposal_id': proposal.proposal_id, 'version': version, 'source': proposal.source})
        bind_proposal(store, context.ref, context.order_ids, payload, actor)
        store.emit('ResolutionPlanProposed', mid, [case_key, proposal.proposal_id],
                   {'version': version, 'release_id': release.release_id, 'source': proposal.source})
    return proposal
