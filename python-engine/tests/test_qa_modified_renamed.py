"""QA scenarios 11 and 12: modifications and renames after scanning."""
from __future__ import annotations

import os

import pytest

from database import Database, get_image
from image_fixtures import make_scene, save_image
from scanner.engine import scan_directory
from scanner.processing import needs_rescan


@pytest.mark.scenario("11-files-modified-after-first-scan")
def test_modified_file_is_reprocessed_and_record_updated(tmp_path):
    target = tmp_path / "photo.png"
    first_scene = make_scene(7)
    save_image(first_scene, target)
    with Database(tmp_path / "cache.db") as db:
        first = scan_directory(db, tmp_path)
        original = get_image(db, str(target))
        assert original is not None
        assert first.images_processed == 1

        save_image(make_scene(99).resize((300, 300)), target)
        os.utime(target, ns=(original.modified_ns + 1_000_000_000,
                             original.modified_ns + 1_000_000_000))
        assert needs_rescan(target, db) is True
        second = scan_directory(db, tmp_path)
        updated = get_image(db, str(target))

    assert second.images_processed == 1
    assert second.images_cached == 0
    assert updated.sha256 != original.sha256
    assert updated.modified_ns == original.modified_ns + 1_000_000_000
    assert updated.width == 300


@pytest.mark.scenario("12-files-renamed-after-scanning")
@pytest.mark.known_gap("Renaming leaves the old path cached because there is no cache garbage collection")
def test_renamed_file_is_processed_at_new_path_and_old_record_is_stale(tmp_path):
    old_path = tmp_path / "before.png"
    new_path = tmp_path / "after.png"
    save_image(make_scene(7), old_path)
    with Database(tmp_path / "cache.db") as db:
        first = scan_directory(db, tmp_path)
        old_record = get_image(db, str(old_path))
        assert old_record is not None
        assert first.images_processed == 1

        old_path.rename(new_path)
        assert needs_rescan(old_path, db) is True
        assert needs_rescan(new_path, db) is True
        second = scan_directory(db, tmp_path)
        new_record = get_image(db, str(new_path))
        stale_record = get_image(db, str(old_path))

    assert second.images_found == 1
    assert second.images_processed == 1
    assert second.images_cached == 0
    assert new_record is not None
    assert new_record.sha256 == old_record.sha256
    assert stale_record is not None
    assert stale_record.path == str(old_path)
