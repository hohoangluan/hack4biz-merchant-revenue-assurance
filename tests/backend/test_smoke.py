from datetime import datetime
from importlib import import_module
from pathlib import Path
from pkgutil import walk_packages

import pytest

import backend
from backend.data_integration.models import Severity
from backend.data_integration.service import ingest_package


def test_import_all_modules():
    for module in walk_packages(backend.__path__, prefix="backend."):
        import_module(module.name)


@pytest.mark.dataset
def test_btc_package():
    root = (Path(__file__).resolve().parents[2] / "H4B S1_Round 2_Topic 2_dataset"
            / "ai-merchant-revenue-assurance")
    if not root.is_dir():
        pytest.skip("BTC dataset is not present")
    result = ingest_package(root, "smoke-intake", datetime.fromisoformat("2026-12-12T09:00:00+07:00"))
    assert len(result.snapshots) == 40
    assert sum(len(snapshot.records("sales_orders")) for snapshot in result.snapshots.values()) == 2400
    assert not [issue for issue in result.issues if issue.severity is Severity.BLOCKING]
