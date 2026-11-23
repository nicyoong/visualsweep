"""Verify single image processing and cache reuse."""
from PIL import Image
from database import Database
from scanner.processing import process_image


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


