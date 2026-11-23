"""Typed results shared by the scanning engine."""
from __future__ import annotations

from dataclasses import dataclass

from database import ImageRecord


@dataclass(frozen=True)
class FileResult:
    """Outcome of processing one candidate file."""

    path: str
    record: ImageRecord | None
    outcome: str
    error: str | None = None


@dataclass(frozen=True)
class ScanProgress:
    """Counters published while a scan runs."""

    found: int
    processed: int
    cached: int
    failed: int
    current: str


@dataclass(frozen=True)
class ScanOutcome:
    """Final counters for a completed or cancelled scan."""

    scan_id: int
    images_found: int
    images_processed: int
    images_cached: int
    images_failed: int
    cancelled: bool
