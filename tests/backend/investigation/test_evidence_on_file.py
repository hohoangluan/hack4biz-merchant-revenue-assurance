"""The investigator is told what the dossier already holds, so it does not ask a partner for it again."""
import json
from datetime import datetime

import pytest

from backend.agents.fake import ScriptedLLM
from backend.api.pipeline import DEFAULT_DATASET, run_pipeline
from backend.investigation.api import run_investigation
from backend.shared_state.zones import InMemoryZoneStore

CUT = datetime.fromisoformat('2026-12-02T23:59:59+07:00')


@pytest.fixture(scope='module')
def messages():
    entry = run_pipeline(DEFAULT_DATASET, CUT, {'MCH-018'}).results[0]
    llm = ScriptedLLM({'investigation': [dict(claims=[])]}, model='cx/gpt-6.1-terra')
    run_investigation(InMemoryZoneStore(), entry.context, entry.release, 'ORD-00047', llm, CUT, mode='live')
    return llm.calls[0]['messages']


def _kind_of_gap(system):
    line = next(line for line in system.splitlines() if line.startswith('- COD_NOT_REMITTED'))
    return json.loads(line[line.index('{'):])


def test_the_tracking_number_is_listed_as_held_not_as_something_to_get(messages):
    guide = _kind_of_gap(messages[0]['content'])
    assert guide['evidence_on_file']['tracking_no'] == ['cod_shipments:SHP-000003']
    assert 'tracking_no' not in guide['evidence_checklist']
    # A delivery time is not a proof of delivery, so that one is still to be obtained.
    assert 'proof_of_delivery' in guide['evidence_checklist']


def test_the_number_itself_is_not_sent(messages):
    assert 'JNT00000002' not in json.dumps(messages, ensure_ascii=False)
