"""QA scenarios 7 to 9: corrupt files, unsupported files and empty trees."""
from __future__ import annotations

import pytest

from database import Database, get_image, list_scans
from image_fixtures import make_scene, save_image, write_corrupt_image, write_unsupported_file
from scanner.discovery import discover_images
from scanner.engine import scan_directory
from scanner.processing import needs_rescan, process_image


@pytest.mark.scenario("07-corrupted-image-files")
def test_corrupt_image_is_counted_as_failure_and_not_cached(tmp_path):
    corrupt = write_corrupt_image(tmp_path / "broken.png")
    with Database(tmp_path / "cache.db") as db:
        outcome = scan_directory(db, tmp_path)
        assert (outcome.images_found, outcome.images_processed) == (1, 0)
        assert (outcome.images_cached, outcome.images_failed) == (0, 1)
        assert get_image(db, str(corrupt)) is None
        assert needs_rescan(corrupt, db) is True

    result = process_image(corrupt, Database(tmp_path / "cache.db"))
    assert result.outcome == "failed"
    assert result.record is None
    assert result.error


@pytest.mark.scenario("07-corrupted-image-files")
def test_process_image_reports_failure_for_truncated_png(tmp_path):
    truncated = tmp_path / "truncated.png"
    truncated.write_bytes(make_scene(7).tobytes()[:64])
    with Database(tmp_path / "cache.db") as db:
        result = process_image(truncated, db)
    assert result.outcome == "failed"
    assert result.record is None


@pytest.mark.scenario("08-unsupported-image-files")
def test_discovery_skips_unsupported_extensions_and_accepts_uppercase(tmp_path):
    write_unsupported_file(tmp_path / "notes.txt")
    write_unsupported_file(tmp_path / "vector.gif", b"GIF89a")
    write_unsupported_file(tmp_path / "document.pdf", b"%PDF-1.7")
    save_image(make_scene(7), tmp_path / "photo.png")
    save_image(make_scene(11), tmp_path / "photo.JPG")

    found = {path.name for path in discover_images(tmp_path)}

    assert found == {"photo.png", "photo.JPG"}


@pytest.mark.scenario("08-unsupported-image-files")
def test_scan_ignores_unsupported_files(tmp_path):
    write_unsupported_file(tmp_path / "notes.txt")
    save_image(make_scene(7), tmp_path / "photo.png")
    with Database(tmp_path / "cache.db") as db:
        outcome = scan_directory(db, tmp_path)
    assert (outcome.images_found, outcome.images_processed, outcome.images_failed) == (1, 1, 0)


@pytest.mark.scenario("09-empty-directories")
def test_empty_directory_scan_produces_zero_work_and_one_history_row(tmp_path):
    (tmp_path / "nested" / "deeper").mkdir(parents=True)
    assert list(discover_images(tmp_path)) == []
    with Database(tmp_path / "cache.db") as db:
        outcome = scan_directory(db, tmp_path)
        scans = list_scans(db)
    assert outcome.images_found == 0
    assert outcome.images_processed == 0
    assert outcome.images_failed == 0
    assert outcome.cancelled is False
    assert len(scans) == 1
    assert scans[0].images_found == 0


@pytest.mark.scenario("09-empty-directories")
def test_missing_directory_and_non_recursive_mode_yield_nothing(tmp_path):
    assert list(discover_images(tmp_path / "does-not-exist")) == []
    save_image(make_scene(7), tmp_path / "nested" / "inner.png")
    assert list(discover_images(tmp_path, include_subdirectories=False)) == []
    assert len(list(discover_images(tmp_path))) == 1
