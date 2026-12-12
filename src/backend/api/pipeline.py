"""Backend pipeline: source package -> C01 snapshots -> C02 releases -> presentation view models."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from backend.common.canonical import canonical_json
from backend.data_integration.models import NormalizedDataSnapshot
from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import ENGINE_VERSION, EvaluationContext
from backend.financial_intelligence.engine import evaluate
from backend.financial_intelligence.model import FinancialStateRelease, IntegrityFailure
from backend.policy_catalog import build_policy
from backend.presentation.view_model import SCHEMA, merchant_bundle

REPO = Path(__file__).resolve().parents[3]
DEFAULT_DATASET = REPO / "H4B S1_Round 2_Topic 2_dataset" / "ai-merchant-revenue-assurance"


@dataclass
class MerchantResult:
    merchant_id: str
    snapshot: NormalizedDataSnapshot
    release: FinancialStateRelease
    view: dict                     # merchant bundle + as_of / engine_version, stored as the database view payload


@dataclass
class PipelineRun:
    results: list[MerchantResult]
    failures: dict[str, list]      # merchant -> integrity violations (no release published)


def run_pipeline(dataset: str | Path, as_of: datetime, merchants: set[str] | None = None) -> PipelineRun:
    pkg = ingest_package(dataset, receipt_id="RCPT-API", received_at=as_of, merchants=merchants)
    results, failures = [], {}
    for mid, snap in sorted(pkg.snapshots.items()):
        ctx = EvaluationContext(snap, build_policy(snap), as_of)
        try:
            rel = evaluate(ctx)
        except IntegrityFailure as exc:
            failures[mid] = list(exc.violations)
            continue
        view = merchant_bundle(ctx, rel)
        view.update({"schema": SCHEMA, "merchant_id": mid, "release_id": rel.release_id,
                     "as_of": as_of.date().isoformat(), "engine_version": ctx.engine_version})
        results.append(MerchantResult(mid, snap, rel, view))
    return PipelineRun(results, failures)


def snapshot_body(snap: NormalizedDataSnapshot) -> dict:
    return {"snapshot_digest": snap.snapshot_digest, "semantic_digest": snap.semantic_digest,
            "payload": json.loads(canonical_json(snap))}


def release_body(rel: FinancialStateRelease) -> dict:
    return {"merchant_id": rel.merchant_id, "run_mode": rel.run_mode.value, "may_activate": rel.may_activate,
            "as_of": rel.as_of, "snapshot_digest": rel.input_versions.get("snapshot_digest", ""),
            "payload": json.loads(canonical_json(rel))}


def view_body(result: MerchantResult) -> dict:
    return {"release_id": result.release.release_id,
            "snapshot_digest": result.release.input_versions.get("snapshot_digest", ""),
            "engine_version": result.view["engine_version"], "payload": result.view}


__all__ = ["DEFAULT_DATASET", "ENGINE_VERSION", "MerchantResult", "PipelineRun", "release_body", "run_pipeline",
           "snapshot_body", "view_body"]
