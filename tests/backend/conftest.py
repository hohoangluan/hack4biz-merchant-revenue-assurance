"""Root conftest for backend tests.

Keep ``src/`` free of generated files: no bytecode cache is written for the
backend package while tests run (pytest imports this file before any test
module imports ``backend``).
"""
import os
import sys
import pytest

sys.dont_write_bytecode = True
os.environ['FINORA_ALLOW_PRINCIPAL_HEADER'] = '1'


@pytest.fixture
def scripted_guard(monkeypatch):
    """Script the second model in the same tests that script the first."""
    from backend.governance import output_guard
    monkeypatch.setattr(output_guard, '_score', lambda data, questions: dict.fromkeys(questions, 0.01))
    monkeypatch.setattr(output_guard, 'ai_mode', lambda: 'live')
    monkeypatch.setenv('FINORA_DECISION2_MODE', 'enforce')
