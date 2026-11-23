"""Verify image record storage and cache lookups."""
import pytest

from database.connection import Database
from database.records import (
    ImageRecord,
    add_image,
    add_images,
    get_image,
    lookup_cache,
    remove_image,
    update_image,
)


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


def test_add_images_writes_batch(cache):
    records = [sample(f"/a{index}.jpg") for index in range(5)]
    assert add_images(cache, records) == 5
    assert all(get_image(cache, f"/a{index}.jpg") for index in range(5))


def test_add_images_accepts_empty_batch(cache):
    assert add_images(cache, []) == 0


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


def test_update_image_changes_selected_columns(cache):
    add_image(cache, sample())
    assert update_image(cache, "/a.jpg", status="failed", file_size=5)
    stored = get_image(cache, "/a.jpg")
    assert (stored.status, stored.file_size, stored.hash_version) == ("failed", 5, 1)


def test_update_image_rejects_unknown_column(cache):
    with pytest.raises(ValueError):
        update_image(cache, "/a.jpg", bogus=1)


def test_remove_image(cache):
    add_image(cache, sample())
    assert remove_image(cache, "/a.jpg") is True
    assert remove_image(cache, "/a.jpg") is False
    assert get_image(cache, "/a.jpg") is None


def test_cache_lookup_requires_matching_metadata(cache):
    add_image(cache, sample())
    valid = lookup_cache(
        cache, path="/a.jpg", modified_ns=1000, hash_version=1, file_size=123,
    )
    assert valid is not None
    assert lookup_cache(
        cache, path="/a.jpg", modified_ns=1000, hash_version=1, file_size=124,
    ) is None
    assert lookup_cache(
        cache, path="/a.jpg", modified_ns=1001, hash_version=1, file_size=123,
    ) is None
    assert lookup_cache(
        cache, path="/a.jpg", modified_ns=1000, hash_version=2, file_size=123,
    ) is None
