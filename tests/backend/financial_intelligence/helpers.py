"""Helpers: evaluate packages end-to-end (C01 -> C02) and derive modified packages.

Derived packages are written to tmp dirs with a regenerated manifest, so every
test exercises the real intake path (bytes -> records -> snapshot -> engine).
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Callable

from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.financial_intelligence.model import RunMode
from backend.policy_catalog import build_policy

REPO = Path(__file__).resolve().parents[3]
PKG = REPO / "H4B S1_Round 2_Topic 2_dataset" / "ai-merchant-revenue-assurance"
AS_OF = datetime.fromisoformat("2026-12-02T23:59:59+07:00")
RECEIVED = datetime.fromisoformat("2026-12-03T08:00:00+07:00")

Rows = list[dict[str, str]]


def evaluate_package(root: Path, merchants: set[str] | None = None, only: set[str] | None = None,
                     run_mode: RunMode = RunMode.CURRENT, previous: dict | None = None) -> dict:
    pkg = ingest_package(root, "RCPT-TEST", RECEIVED, merchants=merchants, only=only)
    out = {}
    for mid, snap in sorted(pkg.snapshots.items()):
        ctx = EvaluationContext(snap, build_policy(snap), AS_OF, run_mode=run_mode,
                                previous_release=(previous or {}).get(mid))
        out[mid] = evaluate(ctx)
    return out


def read_rows(path: Path) -> tuple[list[str], Rows]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rd = csv.DictReader(fh)
        return list(rd.fieldnames or []), list(rd)


def derive_package(dst: Path, transforms: dict[str, Callable[[Rows], Rows]] | None = None,
                   drop: set[str] = frozenset(), src: Path = PKG) -> Path:
    """Copy ``src`` to ``dst`` applying row transforms per file (``data/x.csv``); regenerate the manifest."""
    transforms = transforms or {}
    shutil.copytree(src, dst)
    man_path = dst / "data" / "_manifest.json"
    manifest = json.loads(man_path.read_text(encoding="utf-8-sig"))
    for name in list(manifest["files"]):
        p = dst / name
        if name in drop:
            p.unlink()
            continue
        if name in transforms:
            header, rows = read_rows(p)
            rows = transforms[name](rows)
            buf = io.StringIO()
            w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
            p.write_bytes(("﻿" + buf.getvalue()).encode("utf-8"))
            manifest["files"][name]["rows"] = len(rows)
        manifest["files"][name]["md5"] = hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None
    man_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return dst


def order_state(releases: dict, order_id: str):
    for rel in releases.values():
        for s in rel.orders:
            if s.order_id == order_id:
                return rel, s
    raise KeyError(order_id)


def findings_of(rel, order_id: str):
    return [f for f in rel.findings if f.scope_type == "order" and f.scope_id == order_id]
