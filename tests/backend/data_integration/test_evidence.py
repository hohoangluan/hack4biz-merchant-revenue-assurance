from datetime import timedelta

import pytest

from backend.data_integration.evidence import EvidenceBinding, MAX_BYTES, prepare_evidence
from backend.shared_state.evidence_store import InMemoryEvidenceStore


class Verifier:
    def __init__(self, entries):
        self.entries = entries

    def verify(self, token, at):
        return self.entries.get(token)


@pytest.mark.parametrize(("token", "name", "data", "code"), [
    ("unknown", "proof.pdf", b"file", "BINDING_INVALID"),
    ("expired", "proof.pdf", b"file", "BINDING_INVALID"),
    ("foreign", "proof.pdf", b"file", "BINDING_SCOPE_MISMATCH"),
    ("valid", "proof.exe", b"file", "EVIDENCE_TYPE_NOT_ALLOWED"),
    ("valid", "../proof.pdf", b"file", "EVIDENCE_TYPE_NOT_ALLOWED"),
    ("valid", "proof.pdf", b"", "EVIDENCE_SIZE_INVALID"),
    ("valid", "proof.pdf", None, "EVIDENCE_SIZE_INVALID"),
])
def test_evidence_rejections(received_at, token, name, data, code):
    verifier = Verifier({
        "valid": EvidenceBinding("valid", "tenant-a", "target", "outcome", received_at + timedelta(days=1)),
        "expired": EvidenceBinding("expired", "tenant-a", "target", "outcome", received_at),
        "foreign": EvidenceBinding("foreign", "tenant-b", "private-target", "outcome"),
    })
    payload = b"a" * (MAX_BYTES + 1) if data is None else data
    issue = prepare_evidence("tenant-a", name, payload, token, verifier, "receipt", received_at)
    assert issue.code == code and issue.severity and issue.retryability and issue.remediation
    assert "private-target" not in issue.detail


def test_binding_scoped_evidence_identity_and_outbox(received_at):
    verifier = Verifier({
        "one": EvidenceBinding("binding-one", "tenant-a", "target-one", "outcome"),
        "two": EvidenceBinding("binding-two", "tenant-a", "target-two", "verification_answer"),
    })

    def prepare(token, receipt):
        return prepare_evidence("tenant-a", "proof.csv", b"same bytes", token, verifier, receipt, received_at)

    one, repeat, two = prepare("one", "initial"), prepare("one", "retry"), prepare("two", "other")
    assert one.evidence.artifact.sha256 == two.evidence.artifact.sha256
    assert one.evidence.evidence_id == repeat.evidence.evidence_id != two.evidence.evidence_id
    assert [intent.event for intent in one.intents] == ["OutcomeEvidenceReceived"]
    assert two.intents == ()
    store = InMemoryEvidenceStore()
    assert not store.outbox and not store.items
    assert store.commit(one)
    assert store.outbox == list(one.intents) and len(store.items) == 1
    assert not store.commit(repeat)
    assert store.commit(two)
    assert store.outbox == list(one.intents) and len(store.items) == 2
