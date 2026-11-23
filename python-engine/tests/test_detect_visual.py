"""Verify visual duplicate grouping."""
from database import ImageRecord
from detection.metrics import DetectionConfig
from detection.visual import find_visual_duplicates


def synthetic(path, value, size=100, width=10, height=10):
    return ImageRecord(
        path, size, 1, path, f"{value:016x}", width, height, "JPEG", 1, 1, "hashed"
    )


def test_consistency_check_rejects_transitive_chaining():
    records = [synthetic("/a", 0), synthetic("/b", 1), synthetic("/c", 2)]
    config = DetectionConfig(strong_max=1, review_max=1, consistency="all")
    groups = find_visual_duplicates(records, config)
    assert len(groups) == 1
    assert {member.path for member in groups[0].members} == {"/a", "/b"}


def test_representative_mode_allows_a_wider_group():
    records = [synthetic("/a", 0), synthetic("/b", 1), synthetic("/c", 2)]
    config = DetectionConfig(strong_max=1, review_max=1, consistency="representative")
    groups = find_visual_duplicates(records, config)
    assert len(groups) == 1
    assert len(groups[0].members) == 3
