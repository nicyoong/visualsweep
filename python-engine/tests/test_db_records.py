"""Verify image record storage and cache lookups."""
import pytest

from database.connection import Database
from database.records import ImageRecord, add_image, get_image


@pytest.fixture
def cache(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        yield db


def sample(path="/a.jpg"):
    return ImageRecord(
        path, 123, 1000, "0" * 64, "phash", 640, 480, "JPEG", 2000, 1, "hashed"
    )


def test_add_and_get_image(cache):
    record = sample()
    add_image(cache, record)
    assert get_image(cache, "/a.jpg") == record


def test_missing_image_returns_none(cache):
    assert get_image(cache, "/missing.jpg") is None


def test_add_image_replaces_existing_path(cache):
    add_image(cache, sample())
    changed = ImageRecord(
        "/a.jpg", 999, 1001, "1" * 64, "new", 10, 10, "PNG", 2001, 2, "failed"
    )
    add_image(cache, changed)
    assert get_image(cache, "/a.jpg") == changed


def test_path_values_are_bound_parameters(cache):
    path = "/a'b; DROP TABLE images;--"
    add_image(cache, sample(path))
    assert get_image(cache, path) is not None
