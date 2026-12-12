"""Determinism, release identity and run modes (C02 §4, review 3.7)."""
import dataclasses

import pytest

from backend.common.canonical import canonical_json
from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.financial_intelligence.model import RunMode
from backend.policy_catalog import build_policy

from .helpers import AS_OF, PKG, RECEIVED

pytestmark = pytest.mark.dataset

MERCHANT = "MCH-011"


@pytest.fixture(scope="module")
def snap():
    return ingest_package(PKG, "RCPT-A", RECEIVED, merchants={MERCHANT}).snapshots[MERCHANT]


def _eval(snap, **kw):
    return evaluate(EvaluationContext(snap, build_policy(snap), AS_OF, **kw))


def test_same_inputs_same_canonical_release(snap):
    a, b = _eval(snap), _eval(snap)
    assert canonical_json(a) == canonical_json(b)


def test_receipt_identity_does_not_change_release(snap):
    other = ingest_package(PKG, "RCPT-B", RECEIVED.replace(hour=9), merchants={MERCHANT}).snapshots[MERCHANT]
    assert _eval(snap).release_id == _eval(other).release_id


def test_current_emits_lifecycle_intents(snap):
    rel = _eval(snap)
    assert rel.may_activate
    events = [e["event"] for e in rel.event_intents]
    assert events[0] == "FindingsPublished"
    assert "FindingChanged" not in events                # no previous release
    assert ("VerificationRequired" in events) == bool(rel.verification_tasks)


def test_replay_same_release_no_events(snap):
    cur = _eval(snap)
    r1 = _eval(snap, run_mode=RunMode.REPLAY)
    r2 = _eval(snap, run_mode=RunMode.REPLAY)
    assert r1.release_id == r2.release_id != cur.release_id     # run_mode is part of the identity
    assert r1.event_intents == [] and not r1.may_activate
    assert canonical_json(dataclasses.replace(r1, release_id="", run_mode=RunMode.CURRENT, may_activate=True,
                                              event_intents=[])) == \
        canonical_json(dataclasses.replace(cur, release_id="", event_intents=[]))


def test_restatement_never_activates(snap):
    rel = _eval(snap, run_mode=RunMode.RESTATEMENT)
    assert not rel.may_activate and rel.event_intents == []


def test_finding_changed_against_previous_release(snap):
    prev = _eval(snap)
    later = _eval(snap, previous_release=prev)
    assert later.release_id != prev.release_id
    assert "FindingChanged" not in [e["event"] for e in later.event_intents]   # nothing material changed
    # a later as_of turns nothing new here, but changing as_of re-identifies the release
    moved = evaluate(EvaluationContext(snap, build_policy(snap), AS_OF.replace(day=3), previous_release=prev))
    assert moved.release_id != prev.release_id
    if {f.finding_key: f.version for f in moved.findings} != {f.finding_key: f.version for f in prev.findings}:
        assert "FindingChanged" in [e["event"] for e in moved.event_intents]
    assert "VerificationRequired" not in [e["event"] for e in later.event_intents]   # same task versions
