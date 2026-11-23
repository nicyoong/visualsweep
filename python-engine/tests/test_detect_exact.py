"""Verify exact duplicate grouping."""
from database import ImageRecord
from detection.exact import find_exact_duplicates


def record(path, digest, size=100, width=10, height=10):
    return ImageRecord(
        path, size, 1, digest, "0" * 16, width, height, "JPEG", 1, 1, "hashed"
    )


def test_groups_identical_digests():
    records = [
        record("/b.jpg", "abc", 100, 10, 10),
        record("/a.jpg", "abc", 200, 20, 20),
        record("/c.jpg", "def"),
    ]
    groups = find_exact_duplicates(records)
    assert len(groups) == 1
    assert groups[0].suggested_keeper == "/a.jpg"
    assert groups[0].potential_recoverable_bytes == 100


def test_no_group_for_unique_files():
    records = [record("/a.jpg", "abc"), record("/b.jpg", "def")]
    assert find_exact_duplicates(records) == []


def test_grouping_is_order_independent():
    records = [record("/b.jpg", "abc"), record("/a.jpg", "abc")]
    first = find_exact_duplicates(records)
    second = find_exact_duplicates(list(reversed(records)))
    assert first == second
