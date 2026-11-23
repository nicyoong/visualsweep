"""Verify combined duplicate detection."""
from PIL import Image

from database import ImageRecord
from detection.metrics import DetectionConfig
from detection.service import detect_duplicates


def record(path, digest, value, size=100, width=10, height=10):
    return ImageRecord(
        path, size, 1, digest, f"{value:016x}", width, height,
        "JPEG", 1, 1, "hashed",
    )


def test_groups_never_share_a_path():
    records = [
        record("/a", "same", 0), record("/b", "same", 0),
        record("/c", "other", 1), record("/d", "other", 1),
    ]
    groups = detect_duplicates(records)
    paths = [member.path for group in groups for member in group.members]
    assert len(paths) == len(set(paths))
    assert len(groups) == 2


def test_detection_does_not_remove_files(tmp_path):
    path = tmp_path / "a.png"
    Image.new("RGB", (32, 32), "red").save(path)
    detect_duplicates([record(str(path), "x", 0)], DetectionConfig(crop_enabled=True))
    assert path.is_file()
