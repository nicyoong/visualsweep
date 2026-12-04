"""Processing throughput measurements for scan and detection calls."""
from __future__ import annotations

import random
import time

import pytest

from database import Database, ImageRecord
from detection import detect_duplicates
from image_fixtures import make_scene, save_image
from scanner.engine import scan_directory


def synthetic_records(count: int) -> list[ImageRecord]:
    rng = random.Random(2026)
    return [
        ImageRecord(
            path=f"/synthetic/image{index:05d}.png",
            file_size=1024,
            modified_ns=index,
            sha256=f"{index:064x}",
            perceptual_hash=f"{rng.getrandbits(64):016x}",
            width=256,
            height=256,
            image_format="PNG",
            last_scanned_ns=index,
            hash_version=1,
            status="hashed",
        )
        for index in range(count)
    ]


@pytest.mark.scenario("16-concurrent-processing")
def test_scan_throughput_is_measured(tmp_path, measurement_log):
    total = 48
    for index in range(total):
        save_image(make_scene(300 + index, (128, 128)), tmp_path / f"image{index:02d}.png")
    with Database(tmp_path / "cache.db") as db:
        started = time.perf_counter()
        outcome = scan_directory(db, tmp_path, max_workers=4, batch_size=8)
        elapsed = time.perf_counter() - started
    assert outcome.images_processed == total
    assert outcome.images_failed == 0
    rate = total / elapsed
    assert rate > 1.0
    measurement_log.add("scan_throughput", rate, "images/s",
                        f"{total} generated images, 4 workers")


@pytest.mark.scenario("14-duplicate-grouping-accuracy")
def test_detection_throughput_is_measured(measurement_log):
    records = synthetic_records(2000)
    started = time.perf_counter()
    groups = detect_duplicates(records)
    elapsed = time.perf_counter() - started
    assert groups == []
    rate = len(records) / elapsed
    assert rate > 100.0
    measurement_log.add("detection_throughput", rate, "records/s",
                        f"{len(records)} synthetic records")
