"""Concurrent directory scanning with bounded batching."""
from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from database import Database, add_image, add_images, finish_scan, start_scan
from .discovery import batched, discover_images
from .models import ScanOutcome, ScanProgress
from .processing import HASH_ALGORITHM_VERSION, process_image

LOGGER = logging.getLogger("visualsweep.scanner.engine")


def scan_directory(
    db: Database,
    root: str | Path,
    *,
    include_subdirectories: bool = True,
    max_workers: int = 4,
    batch_size: int = 64,
    hash_version: int = HASH_ALGORITHM_VERSION,
    cancel: threading.Event | None = None,
    progress: Callable[[ScanProgress], None] | None = None,
) -> ScanOutcome:
    """Scan a directory into the cache using bounded parallelism."""
    # The Rust shell caps scans at MAX_SCAN_THREADS (20). A direct sidecar
    # invocation must not exceed that, so the engine enforces the same bound.
    if not 1 <= max_workers <= 20:
        raise ValueError("max_workers must be between 1 and 20")
    if batch_size < 1:
        raise ValueError("batch_size must be positive")

    base = Path(root)
    scan_id = start_scan(db, str(base), time.time_ns())
    signal = cancel or threading.Event()
    found = processed = cached = failed = 0

    def report(current: str) -> None:
        if progress is not None:
            progress(ScanProgress(found, processed, cached, failed, current))

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        for batch in batched(discover_images(base, include_subdirectories), batch_size):
            # Cancellation is cooperative and checked *before* dispatching a
            # batch. Once the flag is set we stop discovering and submitting
            # new work, so found reflects only batches actually dispatched.
            if signal.is_set():
                break
            found += len(batch)
            futures = [
                pool.submit(
                    process_image, path, db,
                    hash_version=hash_version, persist=False,
                )
                for path in batch
            ]
            # Drain the whole batch so its results are collected together.
            results = [future.result() for future in futures]
            for result, path in zip(results, batch):
                if result.outcome == "processed":
                    processed += 1
                elif result.outcome == "cached":
                    cached += 1
                else:
                    failed += 1
                report(str(path))
            # Persist the batch that just completed *before* observing the
            # cancel flag, so the file that triggered a mid-scan cancel is
            # still written and the found / processed / persisted counts
            # agree regardless of thread scheduling. Cancellation therefore
            # stops *after* the current batch, never in the middle of it.
            for result in results:
                if result.record is not None:
                    add_image(db, result.record)
            if signal.is_set():
                break

    cancelled = signal.is_set()
    finish_scan(db, scan_id, ended_ns=time.time_ns(), images_found=found,
                images_processed=processed + cached, images_failed=failed)
    LOGGER.info("scan_finished", extra={"scan_id": scan_id, "found": found,
                                        "outcome": "cancelled" if cancelled else "completed"})
    return ScanOutcome(scan_id, found, processed, cached, failed, cancelled)
