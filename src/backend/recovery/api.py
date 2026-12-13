"""Build, validate and publish one plan from a current C02 case."""
from __future__ import annotations

from collections.abc import Callable
from datetime import date, datetime
from importlib import import_module
from pathlib import Path

from backend.agents.llm import LLM
from backend.agents.pii import mask_pii, pii_values
from backend.common.canonical import digest, to_plain
from backend.contracts import ResolutionProposal
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.model import FinancialStateRelease
from backend.governance.approval import approval_requirement
from backend.governance.authz import require
from backend.governance.identity import Principal
from backend.policy_catalog.parameters import get_parameter
from backend.policy_catalog.case_priority import priority_rank
from backend.resolution.queries import blocked_scopes, ensure_can_propose
from backend.shared_state.errors import VersionConflict
from backend.shared_state.locking import merchant_lock
from backend.shared_state.zones import ZoneStore

from .actions import Disposition
from .agent import select
from .context import bind_context
from .draft import scopes
from .policy import options_for
PROPOSAL_KIND = 'proposal'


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

def _proposal_event_exists(store: ZoneStore, mid: str, case_key: str, proposal: ResolutionProposal) -> bool:
    return any(row['subject_refs'] == [case_key, proposal.proposal_id]
               and row['attributes']['version'] == proposal.version
               for row in store.outbox(mid, 'ResolutionPlanProposed'))

def _publish_proposal(store: ZoneStore, context, proposal: ResolutionProposal, actor: str) -> None:
    mid, key = context.ref.merchant_id, context.ref.case_key
    details = {'proposal_id': proposal.proposal_id, 'version': proposal.version, 'source': proposal.source}
    if not any(row['action'] == 'proposal_validated' and row['detail'] == details
               for row in store.audit_trail(mid, key)):
        store.audit(mid, actor, 'proposal_validated', key, details)
    if not _proposal_event_exists(store, mid, key, proposal):
        store.emit('ResolutionPlanProposed', mid, [key, proposal.proposal_id],
                   {'version': proposal.version, 'release_id': context.ref.release_id, 'source': proposal.source,
                    'case_ref': context.ref.to_dict(), 'order_ids': context.order_ids, 'actor': actor})


def propose(store: ZoneStore, ctx: EvaluationContext, release: FinancialStateRelease, case_key: str,
            llm: LLM | None, as_of: datetime | date, *, principal: Principal | None = None,
            ensure_current: Callable[[], bool] | None = None, dataset: str | Path | None = None,
            option_id: str | None = None) -> ResolutionProposal:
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
        active = get_proposal(store, mid, case_key)
        if active:
            previous = store.get('Z5', PROPOSAL_KIND, mid, case_key, active.version)
            if datetime.fromisoformat(previous['release_as_of']) > context.cut:
                raise VersionConflict('cannot replace a newer financial cut')
            if previous['release_id'] == release.release_id and not _proposal_event_exists(store, mid, case_key, active):
                if ensure_current is not None and not ensure_current():
                    raise VersionConflict('financial release changed while preparing the proposal')
                if option_id and option_id != previous.get('selected_option_id'):
                    raise VersionConflict('a selected proposal is pending publication')
                _publish_proposal(store, context, active, previous.get('proposed_by', actor))
                return active
        ensure_can_propose(store, context.ref)
        blocked = blocked_scopes(store, mid, case_key)
    options = options_for(ctx, context, blocked, dataset=dataset)
    selected_options = [item for item in options if option_id is None or item.selection_id(release.release_id) == option_id]
    if not selected_options:
        raise ValueError('selected option is not eligible on this financial release')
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
    option, selected = select(store, context, selected_options, llm, ctx.policy.policy_id, report, knowledge, similar,
                              known, allow_historical_recheck=option_id is None)
    action = option.action
    version = active.version + 1 if active else 1
    rationale = selected.payload['rationale_vi']
    citations = list(dict.fromkeys(selected.payload['knowledge_cited']))
    proposal = ResolutionProposal(
        proposal_id='RPL-' + digest([mid, case_key])[:24], case_key=case_key, version=version,
        action_code=action.code, action_kind=action.kind, recheck_on=option.recheck_on.isoformat()
        if option.recheck_on else None, rationale=mask_pii(rationale, known_values=known),
        knowledge_cited=citations, responsible_party=option.responsible_party,
        evidence_checklist=list(option.checklist), recoverable_vnd=option.amount_vnd,
        amount_basis=action.basis, priority_rank=priority_rank(context.ref, option.deadline_risk),
        preconditions=list(option.preconditions), approval_requirement={}, draft_package=selected.payload['draft_package'],
        source=selected.source, valid_actions=list(dict.fromkeys(selected.payload.get(
            'valid_actions', [item.action.code for item in options]))),
        involves_books=action.involves_books or any(item.involves_books for item in option.obligations))
    requirement = (dict(approvers_required=0, reason='no_executable_action') if action.kind in Disposition
                   else approval_requirement(proposal))
    proposal = ResolutionProposal.from_dict({**proposal.to_dict(), 'approval_requirement': requirement})
    scope_subjects, scope_key = scopes(context, option)
    send = any(step.get('kind') == 'send' for step in option.steps)
    payload = {**proposal.to_dict(), 'family': action.family, 'scope_subjects': scope_subjects, 'scope_key': scope_key,
               'rejected_vi': selected.payload['rejected_vi'],
               'checklist_additions_vi': selected.payload['checklist_additions_vi'],
               'proposed_by': actor, 'selected_option_id': option.selection_id(release.release_id),
               'scoped_options': [dict(option_id=item.selection_id(release.release_id), action_code=item.action.code,
                                       counterparty=item.responsible_party, amount_vnd=item.amount_vnd,
                                       obligation_ids=[obligation.obligation_id for obligation in item.obligations])
                                  for item in options],
               'obligation_ids': [item.obligation_id for item in option.obligations],
               'obligation_kind': option.obligations[0].kind if option.obligations else None,
               'release_id': release.release_id, 'release_as_of': release.as_of, 'policy_id': ctx.policy.policy_id,
               'deadline': option.deadline.isoformat() if option.deadline else None, 'deadline_risk': option.deadline_risk,
               'deadline_basis': ('source' if option.deadline else 'review'
                                  if 'review_deadline_unknown' in option.preconditions else None),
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
        _publish_proposal(store, context, proposal, actor)
    return proposal
