from datetime import datetime

import pytest

from backend.api.pipeline import DEFAULT_DATASET
from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.policy_catalog import build_policy


@pytest.fixture(scope='session')
def demo():
    if not DEFAULT_DATASET.is_dir():
        pytest.skip('BTC dataset is not present')
    cut = datetime.fromisoformat('2026-12-02T23:59:59+07:00')
    package = ingest_package(DEFAULT_DATASET, 'P1C-TEST', cut, merchants={'MCH-011', 'MCH-018'})
    contexts = {mid: EvaluationContext(snapshot, build_policy(snapshot), cut)
                for mid, snapshot in package.snapshots.items()}
    return {mid: (ctx, evaluate(ctx)) for mid, ctx in contexts.items()}
