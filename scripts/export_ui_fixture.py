"""Export the full ``finora-ui/2`` bundle (all merchants) as the frontend test fixture.

The browser gets the same data per merchant from the backend API; this file lets the Node tests run without the
servers or the BTC dataset. Orders are left out (the API serves them; Python tests cover them).

Usage (repo root):  python -B scripts/export_ui_fixture.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.dont_write_bytecode = True

from backend.api.pipeline import DEFAULT_DATASET, run_pipeline  # noqa: E402
from backend.cli import DEFAULT_AS_OF  # noqa: E402
from backend.presentation.view_model import build_bundle  # noqa: E402

OUT = ROOT / "tests" / "frontend" / "fixtures" / "finora-data.json"
DEMO_MERCHANTS = ("MCH-018", "MCH-011")   # the case's demo merchants, listed first


def main() -> None:
    as_of = datetime.fromisoformat(DEFAULT_AS_OF)
    run = run_pipeline(DEFAULT_DATASET, as_of)
    per = {}
    for r in run.results:
        view = dict(r.view)
        view["store"] = {k: v for k, v in view["store"].items() if k != "orders"}
        per[r.merchant_id] = view
    engine = run.results[0].view["engine_version"]
    data = build_bundle(per, {r.merchant_id: r.release.release_id for r in run.results}, as_of, engine, DEMO_MERCHANTS)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(data['stores'])} merchants, {len(data['cases'])} cases, "
          f"{OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
