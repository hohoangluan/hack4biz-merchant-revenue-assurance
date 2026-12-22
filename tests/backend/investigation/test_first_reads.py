"""Check the Terra first turn against the synthetic split-payment case P06."""
import json
from datetime import datetime
from pathlib import Path

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import run_pipeline
from backend.governance import output_guard
from backend.investigation.api import run_investigation
from backend.investigation.tools import MAX_TOOL_CALLS, InvestigationTools
from backend.shared_state.zones import InMemoryZoneStore

CASE = "ORD-80006"
PAYMENT = "payments:PAY-800014"
TERRA = "cx/gpt-6.1-terra"


@pytest.fixture(scope="module")
def entry():
    package = Path(__file__).resolve().parents[3] / "datasets/merchant-scenarios/package"
    return run_pipeline(package, datetime.fromisoformat("2026-12-02T23:59:59+07:00"), {"MCH-901"}).results[0]


def _claim(ref=PAYMENT, field="amount_vnd", value=500000):
    return dict(ref=ref, field=field, value=value, relation="eq", stance="supporting",
                statement="Đã đối chiếu chứng từ.")


def _read(name, **args):
    return {"tool_calls": [dict(id="read", type="function", function=dict(name=name, arguments=json.dumps(args)))]}


def _run(entry, *replies, model=TERRA, mode="live"):
    llm = ScriptedLLM({"investigation": list(replies)}, model=model)
    report = run_investigation(InMemoryZoneStore(), entry.context, entry.release, CASE, llm,
                               entry.context.as_of, mode=mode)
    return report, [json.loads(call["messages"][1]["content"]) for call in llm.calls]


def test_terra_first_turn_exposes_only_masked_claimable_reads(entry):
    report, (request,) = _run(entry, {"claims": [
        _claim(), _claim("trace:1", "status", "ok"),
        _claim("payments:PAY-800016"), _claim(field="payer_name", value="x"),
    ]})
    reads = request["tool_results"]
    assert request["remaining_tool_calls"] == MAX_TOOL_CALLS - 2
    assert {"sales_orders:ORD-80006", "payments:PAY-800012", "payments:PAY-800013", PAYMENT} <= set(reads["case_file"])
    assert reads["case_file"][PAYMENT]["amount_vnd"] == 500000
    assert reads["case_file"][PAYMENT]["person"] == reads["case_file"]["sales_orders:ORD-80006"]["person"] == "Người A"
    assert "payer_name" not in reads["case_file"][PAYMENT]
    assert "Khách mô phỏng 80006" not in json.dumps(request, ensure_ascii=False)
    assert report.source == "ai" and report.trace["rounds"] == 1
    assert {claim.ref for claim in report.claims} == {PAYMENT, "trace:1"}
    assert {row["reason"] for row in report.rejected_claims} == {"ref_not_allowed", "field_not_allowed"}
    assert [call["tool"] for call in report.trace["tools"]] == ["read_trace", "read_case_file"]
    assert all(call["prefetched"] and call["status"] == "ok" for call in report.trace["tools"])


@pytest.mark.parametrize("extra,source,stop", [(0, "ai", "completed"), (1, "fallback", "tool_limit")])
def test_first_reads_consume_two_calls_of_the_budget(entry, extra, source, stop):
    count = MAX_TOOL_CALLS - 2 + extra
    fields = ["amount_vnd", "fee_vnd", "net_vnd", "status", "method_code", "provider_code", "initiated_at"]
    reads = [_read("read_records", ref_list=[PAYMENT], fields=[name])["tool_calls"][0] for name in fields[:count]]
    turns = [{"tool_calls": reads[:6]}, *([{"tool_calls": reads[6:]}] if reads[6:] else [])]
    report, _ = _run(entry, *turns, {"claims": [_claim()]})
    assert (report.source, report.trace["stop_reason"]) == (source, stop)
    calls = report.trace["tools"]
    assert len(calls) == 2 + count
    assert sum(call["status"] == "ok" for call in calls) == MAX_TOOL_CALLS
    assert all(not call.get("prefetched") for call in calls[2:])


def test_repeating_a_first_read_points_to_it_without_spending_budget(entry):
    report, _ = _run(entry, *[_read("read_trace", case_key=CASE)] * 5, {"claims": [_claim()]})
    assert report.source == "ai" and report.trace["stop_reason"] == "completed"
    calls = report.trace["tools"]
    assert [call["status"] for call in calls] == ["ok"] * 2 + ["repeated"] * 5
    assert all(call["refs"] == calls[0]["refs"] for call in calls[2:])


def test_out_of_scope_read_still_blocks_after_first_reads(entry):
    report, _ = _run(entry, _read("read_trace", case_key="ORD-80007"))
    assert report.source == "fallback" and report.trace["stop_reason"] == "scope_denied"
    assert [call["status"] for call in report.trace["tools"]] == ["ok", "ok", "denied"]


@pytest.mark.parametrize("reason", ["oversized", "denied"])
def test_discarded_bundle_cannot_authorize_even_the_first_read(entry, monkeypatch, reason):
    original = InvestigationTools.read_case_file

    def read_case_file(self, case_key):
        if reason == "denied":
            raise PermissionError("record unavailable")
        return {**original(self, case_key), "padding": "đ" * 20000}

    monkeypatch.setattr(InvestigationTools, "read_case_file", read_case_file)
    report, (request,) = _run(entry, {"claims": [_claim(), _claim("trace:1", "status", "ok")]})
    assert "tool_results" not in request and request["remaining_tool_calls"] == MAX_TOOL_CALLS
    assert not report.trace["tools"]
    assert report.source == "fallback" and report.trace["stop_reason"] == "no_valid_claims"
    assert [r["reason"] for r in report.rejected_claims] == ["ref_not_allowed"] * 2
    recovered, _ = _run(entry, _read("read_trace", case_key=CASE), {"claims": [_claim("trace:1", "status", "ok")]})
    assert recovered.source == "ai" and len(recovered.trace["tools"]) == 1
    assert not recovered.trace["tools"][0].get("prefetched")


def test_unrecognized_tool_after_first_reads_stays_in_audit(entry):
    report, _ = _run(entry, _read("unknown_tool"))
    assert report.source == "fallback" and report.trace["stop_reason"] == "scope_denied"
    calls = report.trace["tools"]
    assert len(calls) == 3 and calls[-1]["tool"] == "unknown" and calls[-1]["status"] == "denied"


def test_review_retry_reloads_first_reads_without_inheriting_extra_fields(entry, monkeypatch):
    scores = iter([0.4, 0.01])
    monkeypatch.setattr(output_guard, "_score", lambda data, questions: dict.fromkeys(questions, next(scores)))
    extra = _read("search_link_candidates", case_key=CASE)
    answer = {"claims": [_claim(), _claim("link:1", "status", "confirmed")]}
    report, requests = _run(entry, extra, answer, answer)
    assert len(requests) == 3 and requests[-1]["review_feedback"]
    assert requests[-1]["tool_results"] == requests[0]["tool_results"]
    assert report.source == "ai" and report.trace["decision_review"]["verdict"] == "pass"
    assert [c.field for c in report.claims] == ["amount_vnd"]
    assert [r["reason"] for r in report.rejected_claims] == ["ref_not_allowed"]
    assert len(report.trace["tools"]) == 2


def test_other_models_and_ablation_do_not_receive_first_reads(entry):
    report, (request,) = _run(entry, {"claims": [_claim()]}, model="scripted")
    assert "tool_results" not in request and report.trace["stop_reason"] == "no_valid_claims"
    ablation, requests = _run(entry, mode="fallback")
    assert not requests and not ablation.trace["tools"] and ablation.trace["stop_reason"] == "ablation"
