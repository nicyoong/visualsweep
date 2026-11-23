"""Verify single image processing and cache reuse."""
import os

from PIL import Image
from database import Database
from scanner.processing import (
    HASH_ALGORITHM_VERSION,
    needs_rescan,
    process_image,
)


def make_image(tmp_path, name="a.png", size=(16, 8)):
    path = tmp_path / name
    Image.new("RGB", size, "blue").save(path)
    return path


def test_process_and_cache_reuse(tmp_path):
    path = make_image(tmp_path)
    with Database(tmp_path / "cache.db") as db:
        first = process_image(path, db)
        second = process_image(path, db)
    assert first.outcome == "processed" and second.outcome == "cached"
    assert first.record is not None
    assert second.record == first.record
    assert (len(first.record.sha256), len(first.record.perceptual_hash)) == (64, 16)
    assert (first.record.width, first.record.height) == (16, 8)


def test_changed_file_and_hash_version_reprocess(tmp_path):
    path = make_image(tmp_path)
    with Database(tmp_path / "cache.db") as db:
        process_image(path, db)
        make_image(tmp_path, size=(8, 16))
        os.utime(path, ns=(path.stat().st_atime_ns, path.stat().st_mtime_ns + 10**9))
        changed = process_image(path, db)
        upgraded = process_image(path, db, hash_version=HASH_ALGORITHM_VERSION + 1)
    assert changed.outcome == "processed"
    assert changed.record is not None
    assert (changed.record.width, changed.record.height) == (8, 16)
    assert upgraded.record is not None
    assert upgraded.record.hash_version == HASH_ALGORITHM_VERSION + 1


def test_corrupt_and_missing_files_fail(tmp_path):
    bad = tmp_path / "bad.jpg"
    bad.write_bytes(b"not an image")
    with Database(tmp_path / "cache.db") as db:
        corrupt = process_image(bad, db)
        missing = process_image(tmp_path / "missing.jpg", db)
    assert corrupt.outcome == "failed" and corrupt.error
    assert missing.outcome == "failed"


def test_needs_rescan_tracks_cache_state(tmp_path):
    path = make_image(tmp_path)
    with Database(tmp_path / "cache.db") as db:
        assert needs_rescan(path, db) is True
        process_image(path, db)
        assert needs_rescan(path, db) is False
        assert needs_rescan(path, db, hash_version=HASH_ALGORITHM_VERSION + 1) is True
        assert needs_rescan(tmp_path / "missing.jpg", db) is True


