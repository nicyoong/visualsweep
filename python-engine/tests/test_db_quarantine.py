"""Verify quarantine history persistence."""
import pytest

from database.connection import Database
from database.quarantine import QuarantineRecord, list_quarantine, mark_restored, record_quarantine


@pytest.fixture
def cache(tmp_path):
    with Database(tmp_path / "cache.db") as db:
        yield db


def sample():
    return QuarantineRecord(
        "/dup.jpg", "/photos/dup.jpg", "/quarantine/dup.jpg", 123, 1000, False
    )


def test_record_and_list_quarantine(cache):
    record = sample()
    record_quarantine(cache, record)
    assert list_quarantine(cache) == [record]


def test_mark_restored_hides_entry_by_default(cache):
    record_quarantine(cache, sample())
    assert mark_restored(cache, "/quarantine/dup.jpg") is True
    assert list_quarantine(cache) == []
    assert list_quarantine(cache, include_restored=True)[0].restored is True


def test_mark_missing_entry_returns_false(cache):
    assert mark_restored(cache, "/missing") is False
