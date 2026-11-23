"""Verify perceptual hash candidate retrieval."""
from database import ImageRecord
from detection.candidates import candidate_pairs
from detection.metrics import DetectionConfig


def record(path, value):
    return ImageRecord(
        path, 1, 1, path, f"{value:016x}", 4, 4, "JPEG", 1, 1, "hashed"
    )


def test_retrieves_pairs_within_review_radius():
    records = [record("/a", 0), record("/b", 1), record("/c", 1023)]
    pairs = list(candidate_pairs(records, DetectionConfig(strong_max=1, review_max=2)))
    assert [(a.path, b.path) for a, b, _, _ in pairs] == [("/a", "/b")]


def test_each_pair_is_yielded_once():
    records = [record("/a", 0), record("/b", 1)]
    pairs = list(candidate_pairs(records, DetectionConfig(strong_max=1, review_max=2)))
    assert len(pairs) == 1
    assert pairs[0][2] == 1
    assert pairs[0][3] == "strong"


def test_excluded_distance_produces_no_pair():
    records = [record("/a", 0), record("/b", 2047)]
    assert list(candidate_pairs(records, DetectionConfig(review_max=10))) == []
