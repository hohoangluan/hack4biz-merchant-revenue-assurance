"""Case-bound report generation, durable cache, and precomputation."""
from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime
from uuid import uuid4

from backend.agents.cache import cache_key
from backend.agents.llm import AiMode, LLM, OpenAICompatibleLLM, ai_mode
from backend.agents.prompts import load_prompt
from backend.common.canonical import digest, to_plain
from backend.contracts.cases import BOOKS_CODES, case_order_ids, case_refs
from backend.contracts.models import InvestigationReport
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.model import FinancialStateRelease
from backend.governance import agreements, evidence
from backend.governance.output_guard import guard_version
from backend.shared_state.locking import merchant_lock
from backend.shared_state.zones import ZoneStore

from backend.policy_agent import service as policy_agent
from backend.policy_agent.projections import investigation_view, investigation_playbook as _playbook
from .agent import EVIDENCE_PROFILE, investigate
from .scope import CaseScope
from .tools import InvestigationTools, KnowledgeReads, snapshot_pii


REPORT_KIND = 'InvestigationReport'
AsOf = date | datetime | str


def prevention_cases(ctx, release, subjects):
    """Resolve C02 order groups to C03's order or shared-books cases without splitting a report."""
    if ctx.merchant_id != release.merchant_id or ctx.policy.merchant_id != release.merchant_id:
        raise PermissionError('investigations outside merchant scope')
    cases = {c.case_key: c for c in case_refs(release, ctx) if c.merchant_id == release.merchant_id}
    result = {}
    for scope, refs in subjects.items():
        code = scope[-1]
        keys = [f'BOOKS-{code}'] if code in BOOKS_CODES else sorted(refs)
        result[scope] = {k: (cases.get(k), k in cases and set(case_order_ids(cases[k], release)) <= refs)
                         for k in keys}
    return result


def prevention_policy(store, ctx, release, case_key):
    """Recheck C12 for C07 without exposing agreement IDs, deadlines, passages or private contacts."""
    answer = policy_agent.test_hypothesis(store, ctx, release, case_key)
    return dict(review_paths={code: {k: path[k] for k in ('agreement_status', 'deadline_state', 'penalty_basis')
                                     if k in path} for code, path in answer['review_paths'].items()},
                hypothesis_tests=[{k: test[k] for k in ('code', 'hypothesis', 'applicability')}
                                  for test in answer['hypothesis_tests']])


def get_report(store: ZoneStore, merchant_id: str, case_key: str) -> InvestigationReport | None:
    """Read the latest committed normal-mode report; no model is called."""
    payload = store.get('Z4a', REPORT_KIND, merchant_id, case_key)
    if payload:
        binding = payload['trace'].get('review_binding', {})
        if (evidence.stale(store, merchant_id, dict(binding, case_key=case_key))
                or agreements.stale(store, merchant_id, binding)):
            return None
    return InvestigationReport.from_dict(payload) if payload is not None else None


def _knowledge_reads(store: ZoneStore, scope: CaseScope, as_of: AsOf,
                     ctx: EvaluationContext, release: FinancialStateRelease) -> KnowledgeReads:
    from backend.knowledge.api import case_subject, find_similar_cases, list_alerts, search_knowledge

    mid = scope.case.merchant_id
    bound = case_subject(ctx, release, scope.case.case_key)

    def search(subject: dict) -> list[dict]:
        if not bound or any(bound.get(name) != value for name, value in subject.items()):
            return []
        return search_knowledge(store, mid, bound, as_of, 5)

    return KnowledgeReads(search,
                          lambda: find_similar_cases(store, mid, scope.case, as_of, 5),
                          lambda: [row for row in list_alerts(store, mid, as_of)
                                   if row.merchant_id == mid and scope.case.case_key in row.case_keys])


def _knowledge_version(store: ZoneStore, merchant_id: str) -> str:
    entries = [entry for kind in ('item', 'release_view', 'negative_transfer')
               for entry in store.list('Z11', kind, merchant_id)]
    entries.extend(store.list('Z9', 'contract_amendment', merchant_id))
    return digest(['scoped-context-v3', sorted((item['kind'], item['key'], item['version'], item['digest'])
                                               for item in entries)])


def run_investigation(store: ZoneStore, ctx: EvaluationContext, release: FinancialStateRelease, case_key: str,
                      llm: LLM | None, as_of: AsOf, *, mode: AiMode | str | None = None,
                      force: bool = False, use_knowledge: bool = True) -> InvestigationReport:
    """Publish one C03 report for a trusted, pinned C02 release."""
    scope = CaseScope(ctx, release, case_key)
    prompt = load_prompt('investigation', 6)
    mid = scope.case.merchant_id
    policy = policy_agent.test_hypothesis(store, ctx, release, case_key)
    scope.review_binding = dict(policy['binding'],
                                human_review=evidence.human_review(store, mid, case_key), case_key=case_key)
    scope.policy_paths = policy['review_paths']
    scope.check_hypotheses(policy['hypothesis_tests'], ctx.as_of)
    ablation = mode == 'fallback'
    if ablation:
        mode = 'off'
    elif mode is None:
        mode = 'live' if llm is not None else ai_mode()
    if mode not in ('off', 'live', 'cached'):
        raise ValueError('invalid investigation mode')
    requested_mode = mode
    if mode != 'off' and llm is None:
        try:
            llm = OpenAICompatibleLLM.from_env()
        except (ValueError, OSError):
            mode = 'off'
    model = llm.model if llm is not None and mode != 'off' else 'none'
    knowledge_version = _knowledge_version(store, mid) if use_knowledge else 'unavailable'
    case_version = digest([mid, case_key, release.release_id, sorted((item.finding_key, item.version)
                           for item in scope.findings), to_plain(as_of)])
    policy_version = digest([ctx.policy.policy_id, [_playbook(code) for code in scope.codes],
                             guard_version(), 'counterevidence-v2', 'amount-roles-v2', scope.review_binding])
    if scope.hypothesis_tests:
        policy_version = digest([policy_version, scope.hypothesis_tests])
    if model == 'cx/gpt-6.1-terra':
        policy_version = digest([policy_version, EVIDENCE_PROFILE])
    key = cache_key(prompt.agent, case_version, knowledge_version, policy_version, prompt.prompt_version, model)
    artifact_key = case_key if not ablation else f'{case_key}/fallback'
    current = store.get_entry('Z4a', REPORT_KIND, mid, artifact_key)
    if current is not None and not force and (requested_mode != 'live' or ablation):
        report = InvestigationReport.from_dict(current['payload'])
        stable_fallback = report.trace.get('stop_reason') in ('disabled', 'ablation', 'no_valid_claims')
        if report.cache_key == key and (report.source == 'ai' or stable_fallback):
            return report
    reads = _knowledge_reads(store, scope, as_of, ctx, release) if use_knowledge else KnowledgeReads(
        lambda subject: [], lambda: [], lambda: [])
    tools = InvestigationTools(scope, investigation_view(ctx, scope), reads, _playbook,
                               snapshot_pii(scope, ctx.snapshot))
    report = investigate(tools, prompt, f'INV-{uuid4().hex}', key, llm, mode, force_fallback=ablation)
    if policy['guidance']:
        # Local evidence reminders never become model input, findings or financial facts.
        report.trace['policy_evidence'] = policy['guidance']
    with merchant_lock(mid):
        agreements.require_current(store, mid, scope.review_binding)
        store.put('Z4a', REPORT_KIND, mid, artifact_key, report.to_dict(), 'investigation',
                  current['version'] if current is not None else 0)
    if not ablation:
        store.emit('InvestigationCompleted', mid, [case_key, report.report_id], {
            'case_key': case_key, 'report_id': report.report_id, 'release_id': release.release_id,
            'proposed_hypotheses': report.proposed_hypotheses,
        })
    return report


def precompute(store: ZoneStore, ctx: EvaluationContext, release: FinancialStateRelease,
               case_keys: Iterable[str]) -> list[InvestigationReport]:
    """Generate configured-mode reports for the given cases."""
    return [run_investigation(store, ctx, release, case_key, None, ctx.as_of)
            for case_key in dict.fromkeys(case_keys)]
