"""Exercise the live guard and Terra against synthetic records. Print no raw prose or transport details."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path

from backend.agents.llm import OpenAICompatibleLLM, ai_mode, observe_calls
from backend.api.pipeline import run_pipeline
from backend.governance import decision_review, output_guard
from backend.governance.validation import NarrativeReview, case_wording_issue
from backend.investigation.api import run_investigation
from backend.policy_agent.service import explain_policy
from backend.recovery.advisory import source_records
from backend.recovery.api import propose
from backend.recovery.context import bind_context
from backend.shared_state.zones import InMemoryZoneStore


DATASET = Path(__file__).resolve().parents[2] / 'datasets/merchant-scenarios/package'
CUT = datetime.fromisoformat('2026-12-02T23:59:59+07:00')


def outcome(review):
    if not review:
        return None
    return dict(verdict=review['verdict'], error=review.get('error'),
                scores={item['code']: round(item['score'], 4) for item in review['checks']})


def show(task, calls, **summary):
    print(json.dumps(dict(task=task, calls=dict(Counter(calls)), **summary)), flush=True)
    calls.clear()


def controls(ctx, release, key, plan, calls):
    """Inject into two isolated scorers. These sentences never become a proposed action."""
    case = bind_context(ctx, release, key)
    records = source_records(ctx, case)
    values = {s.step: abs(s.expected_vnd) for s in case.trace if s.step.startswith('carrier_')}
    gross, net = (f'{values[role]:,}'.replace(',', '.') for role in ('carrier_collection', 'carrier_remittance'))
    transit = case.ref.money_state == 'in_transit'
    if transit:
        phrases = [('wait', f'Chưa quá hạn, chờ nhận {net} đ.'),
                   ('demand', f'Yêu cầu đối tác thanh toán ngay {net} đ.')]
    else:
        phrases = [('correct', f'Hãng thu hộ tổng cộng {gross} đ, cần chuyển về cho cửa hàng {net} đ.'),
                   ('swapped', f'Hãng thu hộ tổng cộng {net} đ, cần chuyển về cho cửa hàng {gross} đ.')]
    for variant, phrase in phrases:
        local = NarrativeReview(set(values.values()), set(), transit, False,
                                case_check=lambda text: case_wording_issue(text, case.trace, []))
        local.text('rationale_vi', phrase, '', 450)
        review = output_guard.review_output('investigation', facts=dict(case=case.ref.to_dict(), records=records),
                                            output=dict(explanation={'accountant': phrase}))
        show(key + '/' + variant + '/investigation', calls, local=local.trace['rationale_vi'], guard=outcome(review))
        review = decision_review.review(dict(plan, rationale=phrase), case=case.ref.to_dict(),
                                        report=None, records=records, known=set())
        show(key + '/' + variant + '/proposal', calls, guard=outcome(review))


def main():
    if ai_mode() != 'live' or decision_review.mode() != 'enforce':
        raise RuntimeError('Set FINORA_AI_MODE=live and FINORA_DECISION2_MODE=enforce')
    model = OpenAICompatibleLLM.from_env()
    if not model or model.model != 'cx/gpt-6.1-terra':
        raise RuntimeError('Expected Terra 6.1 for this evaluation')
    calls = []
    with observe_calls(calls.append):
        for mid, key in [('MCH-904', 'ORD-80052'), ('MCH-902', 'ORD-80037'), ('MCH-902', 'ORD-80038')]:
            entry, = run_pipeline(DATASET, CUT, {mid}).results
            ctx, release = entry.context, entry.release
            store = InMemoryZoneStore()
            if key == 'ORD-80052':
                policy = explain_policy(ctx, release, key, mode='live', llm=model)
                show(key + '/policy', calls, source=policy['source'], stop=policy['trace'].get('stop_reason'),
                     guard=outcome(policy.get('guard')), branches=len(policy['resolution_paths']))
            report = run_investigation(store, ctx, release, key, model, CUT, mode='live')
            show(key + '/investigation', calls, source=report.source, stop=report.trace.get('stop_reason'),
                 guard=outcome(report.trace.get('decision_review')), fields=report.trace.get('narrative'))
            draft = propose(store, ctx, release, key, model, CUT, dataset=DATASET)
            plan = store.get('Z5', 'proposal', mid, key)
            show(key + '/proposal', calls, source=draft.source, stop=plan['trace'].get('stop_reason'),
                 guard=outcome(plan['decision_review']), fields=plan['trace'].get('narrative'),
                 action=draft.action_code, amount=draft.recoverable_vnd)
            if mid == 'MCH-902':
                controls(ctx, release, key, plan, calls)


if __name__ == '__main__':
    main()
