"""Verify deterministic duplicate group results."""
from database import ImageRecord
from detection.results import build_group, make_member, rank_members


def record(path, size, width, height):
    return ImageRecord(
        path, size, 1, "0" * 64, "0" * 16, width, height, "JPEG", 1, 1, "hashed"
    )


def member(path, size, width, height, distance=0):
    return make_member(record(path, size, width, height), distance=distance,
                       band="identical", category="exact")


def test_member_carries_record_metadata():
    entry = member("/a.jpg", 100, 20, 10)
    assert (entry.file_size, entry.width, entry.height) == (100, 20, 10)


def test_ranking_prefers_resolution_then_size():
    small = member("/a.jpg", 500, 10, 10)
    large = member("/b.jpg", 100, 20, 20)
    assert rank_members([small, large])[0].path == "/b.jpg"


def test_group_id_and_keeper_are_deterministic():
    small = member("/b.jpg", 500, 10, 10)
    large = member("/a.jpg", 100, 20, 20, distance=1)
    first = build_group([small, large])
    second = build_group([large, small])
    assert first == second
    assert first.suggested_keeper == "/a.jpg"
    assert first.potential_recoverable_bytes == 500


def test_single_member_is_not_a_group():
    assert build_group([member("/a.jpg", 1, 1, 1)]) is None
