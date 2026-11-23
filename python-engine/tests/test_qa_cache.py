"""QA scenario 13: cache reuse and invalidation triggers."""
from __future__ import annotations

import os

import pytest

from database import Database, lookup_cache
from image_fixtures import make_scene, save_image
from scanner.processing import needs_rescan, process_image


@pytest.mark.scenario("13-cache-invalidation")
def test_valid_cache_is_reused_without_reprocessing(tmp_path):
    image = save_image(make_scene(7), tmp_path / "photo.png")
    with Database(tmp_path / "cache.db") as db:
        first = process_image(image, db)
        assert first.outcome == "processed"
        assert first.record is not None
        assert needs_rescan(image, db) is False
        second = process_image(image, db)
    assert second.outcome == "cached"
    assert second.record == first.record


@pytest.mark.scenario("13-cache-invalidation")
def test_mtime_change_invalidates_cache(tmp_path):
    image = save_image(make_scene(7), tmp_path / "photo.png")
    with Database(tmp_path / "cache.db") as db:
        original = process_image(image, db)
        assert original.record is not None
        original_ns = original.record.modified_ns
        os.utime(image, ns=(original_ns + 2_000_000_000, original_ns + 2_000_000_000))
        assert needs_rescan(image, db) is True
        refreshed = process_image(image, db)
    assert refreshed.outcome == "processed"
    assert refreshed.record.modified_ns == original_ns + 2_000_000_000


@pytest.mark.scenario("13-cache-invalidation")
def test_size_mismatch_and_hash_version_change_invalidate_cache(tmp_path):
    image = save_image(make_scene(7), tmp_path / "photo.png")
    with Database(tmp_path / "cache.db") as db:
        processed = process_image(image, db)
        assert processed.record is not None
        assert lookup_cache(
            db, path=str(image), modified_ns=processed.record.modified_ns,
            file_size=processed.record.file_size + 1, hash_version=1,
        ) is None
        assert needs_rescan(image, db, hash_version=2) is True
        upgraded = process_image(image, db, hash_version=2)
        assert needs_rescan(image, db, hash_version=2) is False
    assert upgraded.outcome == "processed"
    assert upgraded.record.hash_version == 2
    assert upgraded.record.sha256 == processed.record.sha256
