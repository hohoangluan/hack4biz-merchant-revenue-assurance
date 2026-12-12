"""C01 Data Integration (L3 implementation of docs/components/c01-data-integration.md)."""
from .service import PackageResult, apply_batch, ingest_package
from .models import (CollectionCoverage, CoverageStatus, IngestionMode, IntakeIssue, NormalizedDataSnapshot, Record,
                     Retryability, Severity, SourceRef, Window)
from .profiles import BTC_PROFILE

__all__ = [
    "PackageResult", "apply_batch", "ingest_package", "CollectionCoverage", "CoverageStatus", "IngestionMode",
    "IntakeIssue", "NormalizedDataSnapshot", "Record", "Retryability", "Severity", "SourceRef", "Window",
    "BTC_PROFILE",
]
