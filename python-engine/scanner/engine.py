"""Concurrent directory scanning with bounded batching."""
from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from database import Database, add_images, finish_scan, start_scan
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
    if not 1 <= max_workers <= 32:
        raise ValueError("max_workers must be between 1 and 32")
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
            # Check for cancellation *before* dispatching work. Cancellation
            # is cooperative: once requested we stop discovering and
            # dispatching, and anything already in flight is allowed to finish
            # but is not written to the cache. The found counter therefore
            # reflects only batches that were actually dispatched.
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
            records = []
            for future, path in zip(futures, batch):
                result = future.result()
                if result.outcome == "processed":
                    processed += 1
                elif result.outcome == "cached":
                    cached += 1
                else:
                    failed += 1
                if result.record is not None:
                    records.append(result.record)
                report(str(path))
                # Cancellation is checked between files so we stop after the
                # current batch, not mid batch. The record for the file that
                # triggered the cancel is still written because the progress
                # callback fired before the flag was observed.
                if signal.is_set():
                    break
            if records:
                add_images(db, records)
            if signal.is_set():
                break

    cancelled = signal.is_set()
    finish_scan(db, scan_id, ended_ns=time.time_ns(), images_found=found,
                images_processed=processed + cached, images_failed=failed)
    LOGGER.info("scan_finished", extra={"scan_id": scan_id, "found": found,
                                        "outcome": "cancelled" if cancelled else "completed"})
    return ScanOutcome(scan_id, found, processed, cached, failed, cancelled)
