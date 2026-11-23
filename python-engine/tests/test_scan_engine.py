"""Verify concurrent directory scanning."""
import threading

import pytest
from PIL import Image
from database import Database, list_scans
from scanner.engine import scan_directory
from scanner.models import ScanProgress


def make_images(tmp_path, count=6):
    for index in range(count):
        Image.new("RGB", (8, 8), "red").save(tmp_path / f"a{index}.png")


def test_scan_processes_images_and_records_history(tmp_path):
    make_images(tmp_path)
    with Database(tmp_path / "cache.db") as db:
        outcome = scan_directory(db, tmp_path, max_workers=3, batch_size=2)
    assert (outcome.images_found, outcome.images_processed, outcome.images_failed) == (6, 6, 0)
    assert outcome.cancelled is False
    with Database(tmp_path / "cache.db") as db:
        assert list_scans(db)[0].images_found == 6


def test_scan_uses_cache_on_second_run(tmp_path):
    make_images(tmp_path, 3)
    with Database(tmp_path / "cache.db") as db:
        first = scan_directory(db, tmp_path)
        second = scan_directory(db, tmp_path)
    assert first.images_processed == 3 and second.images_cached == 3


def test_worker_limits_are_validated(tmp_path):
    with Database(tmp_path / "cache.db") as db, pytest.raises(ValueError):
        scan_directory(db, tmp_path, max_workers=0)


def test_progress_reports_each_file(tmp_path):
    make_images(tmp_path, 4)
    seen = []
    with Database(tmp_path / "cache.db") as db:
        scan_directory(db, tmp_path, progress=seen.append)
    assert len(seen) == 4
    assert all(isinstance(item, ScanProgress) for item in seen)


def test_cancellation_stops_before_processing(tmp_path):
    make_images(tmp_path, 8)
    event = threading.Event()
    event.set()
    with Database(tmp_path / "cache.db") as db:
        outcome = scan_directory(db, tmp_path, cancel=event, batch_size=2)
    assert outcome.cancelled is True
    assert outcome.images_processed == 0
