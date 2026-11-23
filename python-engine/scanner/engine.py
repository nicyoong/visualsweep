"""Concurrent directory scanning with bounded batching."""
from __future__ import annotations

import logging
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from database import Database, add_images, finish_scan, start_scan
from .discovery import batched, discover_images
from .models import ScanOutcome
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
) -> ScanOutcome:
    """Scan a directory into the cache using bounded parallelism."""
    if not 1 <= max_workers <= 32:
        raise ValueError("max_workers must be between 1 and 32")
    if batch_size < 1:
        raise ValueError("batch_size must be positive")

    base = Path(root)
    scan_id = start_scan(db, str(base), time.time_ns())
    found = processed = cached = failed = 0

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        for batch in batched(discover_images(base, include_subdirectories), batch_size):
            found += len(batch)
            futures = [
                pool.submit(
                    process_image, path, db,
                    hash_version=hash_version, persist=False,
                )
                for path in batch
            ]
            records = []
            for future in futures:
                result = future.result()
                if result.outcome == "processed":
                    processed += 1
                elif result.outcome == "cached":
                    cached += 1
                else:
                    failed += 1
                if result.record is not None:
                    records.append(result.record)
            add_images(db, records)

    finish_scan(db, scan_id, ended_ns=time.time_ns(), images_found=found,
                images_processed=processed + cached, images_failed=failed)
    LOGGER.info("scan_finished", extra={"scan_id": scan_id, "found": found,
                                        "outcome": "completed"})
    return ScanOutcome(scan_id, found, processed, cached, failed, False)
