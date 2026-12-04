"""Memory measurements using tracemalloc peaks for QA reporting."""
from __future__ import annotations

import random
import tracemalloc

import pytest

from database import ImageRecord
from detection import detect_duplicates
from image_fixtures import make_scene, save_image
from scanner.hashing import image_signature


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


@pytest.mark.scenario("14-duplicate-grouping-accuracy")
def test_detection_memory_peak_is_bounded(measurement_log):
    records = synthetic_records(5000)
    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        detect_duplicates(records)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    megabytes = peak / (1024 * 1024)
    assert megabytes < 50.0
    measurement_log.add("detection_peak_memory", megabytes, "MiB",
                        "5000 records, tracemalloc peak")


@pytest.mark.scenario("07-corrupted-image-files")
def test_image_signature_memory_peak_is_bounded(tmp_path, measurement_log):
    image = save_image(make_scene(7, (1500, 1500)), tmp_path / "large.png")
    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        image_signature(image)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    megabytes = peak / (1024 * 1024)
    assert megabytes < 100.0
    measurement_log.add("image_signature_peak_memory", megabytes, "MiB",
                        "1500x1500 RGB image, tracemalloc peak")
