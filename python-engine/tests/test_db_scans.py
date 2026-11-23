"""Verify scan history persistence."""
import pytest

from database.connection import Database
from database.scans import finish_scan, list_scans, start_scan


@pytest.fixture
def cache(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        yield db


def test_start_and_finish_scan(cache):
    scan_id = start_scan(cache, "/photos", 1000)
    assert finish_scan(
        cache, scan_id, ended_ns=2000,
        images_found=10, images_processed=9, images_failed=1,
    )
    record = list_scans(cache)[0]
    assert (record.scan_id, record.root_directory, record.ended_ns) == (
        scan_id, "/photos", 2000,
    )
    assert (record.images_found, record.images_processed, record.images_failed) == (
        10, 9, 1,
    )


def test_finish_missing_scan_returns_false(cache):
    result = finish_scan(
        cache, 999, ended_ns=1, images_found=0, images_processed=0, images_failed=0,
    )
    assert result is False


def test_list_scans_respects_limit(cache):
    for index in range(3):
        start_scan(cache, f"/photos/{index}", index)
    assert len(list_scans(cache, limit=2)) == 2
