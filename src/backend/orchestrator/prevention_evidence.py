"""Join case investigations and policy checks to the recurring causes offered to C07."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context

from backend.financial_intelligence.matching import build_index
from backend.financial_intelligence.rail_evidence import rail_causes
from backend.governance import output_guard
from backend.governance.evidence import human_review
from backend.investigation.api import get_report, prevention_cases, prevention_policy as check_policy, run_investigation
from backend.investigation.scope import RECORD_FIELDS
from backend.shared_state.errors import VersionConflict


_WORKERS = ThreadPoolExecutor(max_workers=3, thread_name_prefix='finora-c03-prevention')


def _groups(ctx, release, groups):
    """Recheck the rail and independent event count before expanding any order references."""
    index = build_index(ctx.snapshot, frozenset(c.provider_code for c in ctx.policy.contracts), ctx.engine_config)
    cohorts = rail_causes(index, release, ctx.as_of_date)
    result = {}
    for channel, rows in groups.items():
        for row in rows:
            if row['channel'] != channel:
                continue
            method, partner = row['method'], row['partner']
            orders, causes = cohorts.get((channel, partner, method), ((), ()))
            for signal in row.get('signals') or [row.get('signal')]:
                if not signal:
                    continue
                code, refs = signal['code'], set(signal.get('order_refs') or ())
                if not 2 <= len(refs) < len(orders):
                    continue
                if not any(c.code == code and c.orders == refs and not c.ambiguous and len(c.events) >= 2
                           and c.dimension == signal.get('dimension', c.dimension) for c in causes):
                    continue
                result[channel, method, partner, code] = refs
    return result


def _reviewed(report, case):
    if (not report or report.source != 'ai' or report.merchant_id != case.merchant_id
            or report.case_key != case.case_key or report.release_id != case.release_id or not report.claims
            or report.cause_status != case.cause_status or not report.cause_codes
            or report.cause_codes[0] != case.primary_code):
        return False
    review = report.trace.get('decision_review') or {}
    return output_guard.verified_investigation(review)


def _case(store, ctx, release, case, llm, mode, retry):
    mid, key = case.merchant_id, case.case_key
    store.require_active_release(mid, release.release_id)
    report = get_report(store, mid, key)
    holds = ('disputed', 'reported_remittance')
    if not _reviewed(report, case) and human_review(store, mid, key).get('status') not in holds:
        try:
            run_investigation(store, ctx, release, key, llm, ctx.as_of, mode=mode,
                              force=retry or report is not None)
        except VersionConflict:
            # A concurrent case review can win publication. Re-read that exact committed version.
            store.require_active_release(mid, release.release_id)
        except (KeyError, ValueError, OSError):
            pass
    try:
        policy = check_policy(store, ctx, release, key)
    except (KeyError, ValueError, OSError):
        policy = None
    # get_report rechecks current human objections, agreement versions and evidence bindings.
    report = get_report(store, mid, key)
    disputed = human_review(store, mid, key).get('status') in holds
    return (report if not disputed and _reviewed(report, case) else None), policy, disputed


def _summary(code, refs, cases, evidence):
    """Project only counts and enumerated conclusions. No prompts, case IDs, free text or case amounts."""
    statuses, assessments, stages, checks = Counter(), Counter(), Counter(), Counter()
    money_states = Counter()
    paths, tests, observations = Counter(), Counter(), Counter()
    reviewed = checked = unresolved = disputed = wider = 0
    for key, (case, scoped) in cases.items():
        if key not in evidence:
            continue
        report, policy, objection = evidence[key]
        disputed += int(objection)
        if not scoped:
            wider += 1
            continue
        if policy is not None:
            checked += 1
            path = policy['review_paths'].get(code)
            if path:
                paths[path.get('agreement_status'), path.get('deadline_state'), path.get('penalty_basis')] += 1
            if not path or path.get('agreement_status') != 'resolved':
                unresolved += 1
            for test in policy['hypothesis_tests']:
                if test['code'] == code:
                    tests[test['hypothesis'], test['applicability']] += 1
        if not report or code not in report.cause_codes:
            continue
        if case.primary_code != code:
            # A mixed report cannot establish a secondary cause or another partner's order state.
            wider += 1
            continue
        reviewed += 1
        statuses[report.cause_status] += 1
        assessments[report.ai_assessment] += 1
        money_states[case.money_state] += 1
        if case.first_divergence_step:
            stages[case.first_divergence_step] += 1
        for claim in report.claims:
            source = claim.ref.partition(':')[0]
            fields = RECORD_FIELDS.get(source, '').split()
            if source == 'trace':
                fields = ('step', 'status', 'expected_vnd', 'actual_vnd', 'deduction_vnd')
            if claim.field in fields and claim.stance in ('supporting', 'contradicting'):
                checks[source, claim.field, claim.stance] += 1
        for test in report.trace.get('hypothesis_tests', ()):
            if test['code'] == code:
                observations[test['hypothesis'], test['result']] += 1
    return dict(
        investigation=dict(case_count=len(cases), order_count=len(refs), reviewed=reviewed,
                           unavailable=len(cases) - reviewed, disputed=disputed, broader_scope=wider,
                           cause_status=dict(statuses), assessments=dict(assessments), stages=dict(stages),
                           money_states=dict(money_states),
                           claim_checks=[dict(record=r, field=f, stance=s, count=n)
                                         for (r, f, s), n in checks.most_common(8)],
                           hypothesis_results=[dict(hypothesis=h, result=r, count=n)
                                               for (h, r), n in observations.items()]),
        policy=dict(checked=checked, unavailable=len(cases) - checked, no_verified_terms=unresolved,
                    paths=[dict(agreement_status=a, deadline_state=d, penalty_basis=b, count=n)
                           for (a, d, b), n in paths.items()],
                    hypotheses=[dict(hypothesis=h, applicability=a, count=n) for (h, a), n in tests.items()]))


def collect(store, ctx, release, llm, groups, *, mode, retry=False):
    """Prepare a scoped, aggregate C03/C12 view before the C07 channel jobs start."""
    if mode not in ('live', 'cached') or output_guard.mode() != 'enforce':
        return {}
    mid = release.merchant_id
    if mid != ctx.merchant_id or ctx.policy.merchant_id != mid:
        raise PermissionError('investigations outside merchant scope')
    if (not release.may_activate or release.integrity.get('status') != 'passed'
            or release.input_versions.get('snapshot_digest') != ctx.snapshot.snapshot_digest
            or release.input_versions.get('policy_id') != ctx.policy.policy_id or release.as_of != ctx.as_of.isoformat()):
        raise ValueError('case evidence does not match release')
    store.require_active_release(mid, release.release_id)
    scopes = _groups(ctx, release, groups)
    if not scopes:
        return {}
    members = prevention_cases(ctx, release, scopes)
    cases = {k: case for group in members.values() for k, (case, _) in group.items() if case}
    keys = sorted(cases)

    def read(key):
        return _case(store, ctx, release, cases[key], llm, mode, retry)

    if mode == 'live' and len(keys) > 1:
        jobs = {k: _WORKERS.submit(copy_context().run, read, k) for k in keys}
        evidence = {k: job.result() for k, job in jobs.items()}
    else:
        evidence = {k: read(k) for k in keys}
    store.require_active_release(mid, release.release_id)
    return {scope: _summary(scope[3], refs, members[scope], evidence) for scope, refs in scopes.items()}


def policy_reader(ctx, release):
    """Expose just the read-only C12 batch operation for this active assessment."""
    from backend.policy_agent.improvement import answer

    def ask(facts, questions):
        return answer(ctx, release, facts, questions)
    return ask
