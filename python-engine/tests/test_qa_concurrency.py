"""QA scenario 16: concurrent scanning and shared database writes."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pytest

from database import Database, get_image
from image_fixtures import make_scene, save_image
from scanner.engine import scan_directory
from scanner.processing import process_image


def image_count(db: Database) -> int:
    with db.read() as connection:
        return int(connection.execute("SELECT count(*) FROM images").fetchone()[0])


@pytest.mark.scenario("16-concurrent-processing")
def test_parallel_scan_processes_every_image_exactly_once(tmp_path):
    total = 24
    for index in range(total):
        save_image(make_scene(100 + index), tmp_path / f"image{index:02d}.png")
    with Database(tmp_path / "cache.db") as db:
        outcome = scan_directory(db, tmp_path, max_workers=6, batch_size=4)
        assert image_count(db) == total
    assert outcome.images_found == total
    assert outcome.images_processed == total
    assert outcome.images_cached == 0
    assert outcome.images_failed == 0
    assert outcome.cancelled is False


@pytest.mark.scenario("16-concurrent-processing")
def test_shared_database_handles_parallel_single_file_writes(tmp_path):
    paths = [
        save_image(make_scene(200 + index), tmp_path / f"image{index:02d}.png")
        for index in range(40)
    ]
    with Database(tmp_path / "cache.db") as db:
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda path: process_image(path, db), paths))
        assert image_count(db) == len(paths)
        assert get_image(db, str(paths[0])) is not None
    assert all(result.outcome == "processed" for result in results)
    assert all(result.record is not None for result in results)
    assert len({result.record.sha256 for result in results}) == len(paths)
