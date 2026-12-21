"""Only a reviewed change for the observed cause may reach the owner's main card."""
from dataclasses import replace
import json

import pytest

from backend.agents import gemini_decision
from backend.agents.fake import ScriptedLLM
from backend.presentation.owner import recommendations
from backend.prevention.api import recommend
from backend.shared_state.zones import InMemoryZoneStore
from test_prevention_baseline import demo_releases
from submission import submit, KEEP, SHIPPING, SWITCH


PLAN = {
    **SHIPPING['plan_vi'],
    "cause_code": "SHIPPING_OMITTED",
    "title": "Tách phí giao hàng trước khi chốt lô",
    "owner": "Đưa phí giao hàng khách đã trả vào một dòng riêng trên bảng kê OnePay.",
    "impact": "Giảm nguy cơ chuyển thiếu tiền giao hàng trong các lô sau.",
    "measure": "So tỷ lệ đơn thiếu phí giao hàng giữa các kỳ có cơ cấu đơn tương tự.",
    "accountant": "So phí giao hàng trên đơn với số tiền chuyển trong bảng kê.",
}


@pytest.fixture
def scripted_guard(monkeypatch):
    # Stub the Gemini transport while exercising the real C11 output review.
    monkeypatch.setenv("FINORA_AI_MODE", "cached")
    monkeypatch.setenv("FINORA_DECISION2_MODE", "enforce")
    reviews = []

    def score(data, questions):
        reviews.append(json.loads(data))
        return dict.fromkeys(questions, 0.01)

    monkeypatch.setattr(gemini_decision, "score_checks", score)
    return reviews


@pytest.fixture
def run(demo_releases):
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == "MCH-018")

    def evaluate(plan, decision="process_change"):
        store = InMemoryZoneStore()
        model = ScriptedLLM({"prevention": [
            submit(**KEEP),
            submit(decision=decision, plan_vi=plan,
                   rationale_vi="Các lô OnePay có dấu hiệu thiếu phí giao hàng khách đã trả."),
        ]})
        rows = recommend(store, ctx, release, model)
        for call in model.calls:
            tool, = call['tools']
            assert tool['function']['name'] == 'submit_improvement'
            fields = tool['function']['parameters']['properties']['plan_vi']
            assert set(fields['required']) == {'title', 'owner', 'impact', 'measure', 'cause_code',
                                                'current_title', 'current', 'current_effect', 'comparison', 'tradeoff'}
            assert not fields['additionalProperties']
        requests = [json.loads(call["messages"][-1]["content"]) for call in model.calls]
        assert [request["channel"] for request in requests[:2]] == ["POS", "WEB"]
        assert all(request["channel"] == "WEB" and request.get("revision") for request in requests[2:])
        return store, release, rows, requests[1]

    return evaluate


def test_owner_gets_the_reviewed_plan_from_the_exact_recurring_cause(run, scripted_guard):
    store, release, rows, request = run(PLAN)
    focus = {"method": "CARD", "partner": "ONEPAY"}
    assert set(request['options']) == {'keep', 'process_change'}
    assert request["focus_by_decision"]["process_change"] == focus
    segment = next(row for row in request["metrics"] if all(row[k] == v for k, v in focus.items()))
    signal = segment["signal"]
    assert (signal["code"], signal["amount_vnd"], signal["affected"], signal["events"]) == (
        "SHIPPING_OMITTED", 70_000, 2, 2)
    assert not {"title", "accountant", "order_refs", "batch_ids"}.intersection(signal)
    assert signal["diagnosis"]["customer_payments_matching_order_total"] == 2
    assert signal["diagnosis"]["obligations"] == ["collect_from_partner"]
    assert "settlement_lines" in signal["diagnosis"]["records"]
    assert "ORD-" not in str(signal["diagnosis"])
    reviewed = next(r for r in scripted_guard if r["facts"]["channel"] == "WEB")
    assert reviewed["facts"]["focus"] == focus
    assert reviewed["narrative"]["plan_vi"]["impact"] == PLAN["impact"]

    items = {i["channel"]: i for i in recommendations(store, release)["items"]}
    assert items["POS"]["verified_plan"] is None
    web = items["WEB"]
    assert web["source"] == "ai" and web["decision"] == "process_change"
    plan = web["verified_plan"]
    assert plan["channel"] == "WEB" and plan["code"] == web["process_trial"]["code"] == PLAN["cause_code"]
    assert all(plan[k] == v for k, v in focus.items())
    for name in ("title", "owner", "impact", "measure"):
        assert plan[name] == PLAN[name]
        assert web["narrative"][f"plan_vi.{name}"]["source"] == "ai"
    assert "accountant" not in plan and "order_refs" not in plan

    preview = recommendations(store, release, preview_rows=rows)
    stale = recommendations(store, replace(release, release_id="REL-newer"))
    assert all(i["verified_plan"] is None for i in preview["items"] + stale["items"])


@pytest.mark.parametrize("patch,decision", [
    ({"cause_code": "STALE_FEE_SCHEDULE"}, "process_change"),
    ({"cause_code": None}, "process_change"),
    ({"impact": None}, "process_change"),
    ({"impact": "EcomPay giảm phí thẻ."}, "process_change"),
    ({}, "keep"),
])
def test_incomplete_or_mismatched_plan_cannot_be_attached_to_the_shipping_issue(run, patch, decision):
    plan = {k: v for k, v in {**PLAN, **patch}.items() if v is not None}
    store, release, _, _ = run(plan, decision)
    web = next(i for i in recommendations(store, release)["items"] if i["channel"] == "WEB")
    assert web["process_trial"]["code"] == "SHIPPING_OMITTED"
    assert web["verified_plan"] is None
    if decision != "keep":
        assert web["decision"] is None and not web["plan_vi"] and not web["process_trial"]["recommended"]


def test_blocking_review_cannot_relabel_a_rule_as_a_verified_plan(run, monkeypatch):
    # The model echoes the correct code but actually suggests negotiating card fees.
    unrelated = dict(PLAN, title="Thương lượng lại mức phí thẻ",
                     owner="Xin mức phí thẻ thấp hơn cho các giao dịch trên website.",
                     impact="Có thể giảm chi phí thanh toán.")

    def score(data, questions):
        scores = dict.fromkeys(questions, 0.01)
        if json.loads(data)["facts"]["channel"] == "WEB":
            scores["cause_fit"] = 0.99
        return scores

    monkeypatch.setattr(gemini_decision, "score_checks", score)
    store, release, rows, _ = run(unrelated)
    web = next(row for row in rows if row["channel"] == "WEB")
    review = web["trace"]["decision_review"]
    assert review["verdict"] == "block" and review["blocking"] and web["source"] == "fallback"
    item = next(i for i in recommendations(store, release)["items"] if i["channel"] == "WEB")
    assert item["decision"] is None and item["verified_plan"] is None
    assert not item["process_trial"]["recommended"] and not item["plan_vi"]
    assert unrelated["title"] not in str(item)


@pytest.mark.parametrize("change", ["words", "decision", "amount", "release", "review", "origin"])
def test_projected_card_cannot_mix_review_and_other_content(run, scripted_guard, change):
    from backend.api.routes.prevention import _published
    from backend.prevention.owner import display_fields
    _, release, rows, _ = run(PLAN)
    web = next(r for r in rows if r['channel'] == 'WEB')
    raw = _published(web, release.release_id)
    assert raw['verified_plan']['accountant'] == PLAN['accountant']
    assert raw['approved_rationale'] == web['rationale']
    if change == "words":
        web['plan_vi']['impact'] = 'Lời hứa mới chưa qua kiểm tra.'
    elif change == "decision":
        web['decision'] = 'keep'
    elif change == "amount":
        web['process_trial']['amount_vnd'] += 1
    elif change == "release":
        web['release_id'] = 'new'
    elif change == "review":
        web['trace']['decision_review']['checks'].pop()
    else:
        web['trace']['tools'] = []
    for data in (display_fields(web, current=True), _published(web, release.release_id)):
        assert data['verified_plan'] is data['approved_rationale'] is data['decision'] is None
        assert data['source'] == 'fallback' and not data['plan_vi'] and not data['rationale']


def test_economic_change_is_authored_only_by_agent(demo_releases, scripted_guard):
    from backend.prevention.owner import apply_owner_context
    ctx, release = next(pair for pair in demo_releases if pair[0].merchant_id == 'MCH-018')
    store = InMemoryZoneStore()
    apply_owner_context(store, ctx.merchant_id, {'POS': dict(allow_provider_change=True, economics=dict(
        release_id=release.release_id, equivalent_service=True, switching_cost_vnd=1000))})
    model = ScriptedLLM({'prevention': [submit(**SWITCH), submit(**KEEP)]})
    recommend(store, ctx, release, model)
    pos, web = recommendations(store, release)['items']
    assert pos['verified_plan']['code'] is None and pos['verified_plan']['partner'] == 'MOMO'
    assert pos['verified_plan']['owner'] == SWITCH['plan_vi']['owner']
    assert pos['benefit'] == SWITCH['plan_vi']['impact']
    assert web['verified_plan'] is None and web['approved_rationale'] == KEEP['rationale_vi']
    assert not web['process_trial']['recommended']
    evidence = next(r['facts'] for r in scripted_guard if r['facts']['channel'] == 'POS')
    assert evidence['decision'] == 'change_provider' and evidence['economics'][0]['net_benefit_vnd'] == 622
    assert 'summary' not in evidence['economics'][0]
